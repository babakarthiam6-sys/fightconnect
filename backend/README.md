# FightConnect — Backend (FastAPI)

API de mise en relation de partenaires de sparring : comptes, séances, paiements
Stripe et modération des avis.

> **Si vous avez déjà un backend ailleurs**, celui-ci est indépendant : supprimez
> le dossier `backend/` et pointez simplement l'app mobile sur votre URL. Il a été
> écrit pour respecter exactement le contrat que le frontend consomme.

## Stack

FastAPI · MongoDB (motor) · JWT (PyJWT) · bcrypt (passlib) · Stripe · OpenAI
Moderation · pytest.

## Démarrer en local

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env          # renseignez au minimum MONGODB_URI et JWT_SECRET
uvicorn app.main:app --reload
```

Documentation interactive : <http://localhost:8000/docs> · sonde : `/health`.

MongoDB en local via Docker :

```bash
docker run -d -p 27017:27017 --name fightconnect-mongo mongo:7
```

## Tests

```bash
pytest
```

86 tests. Stripe n'est jamais appelé : il est remplacé par un double. Les 80
tests unitaires tournent sur une base simulée en mémoire (`mongomock-motor`) et
ne demandent aucun service.

Les 6 tests d'intégration valident sur un **vrai MongoDB** ce que le simulateur
ne fait qu'approcher, et s'ignorent d'eux-mêmes si aucun serveur n'écoute — sauf
avec `REQUIRE_MONGO=1`, que la CI pose pour qu'une panne du service fasse rougir
la CI plutôt que d'escamoter ces tests en silence :

```bash
docker run -d -p 27017:27017 --name fightconnect-mongo mongo:7
MONGODB_TEST_URI=mongodb://127.0.0.1:27017 pytest -q
```

| Fichier | Couvre |
| --- | --- |
| `test_auth.py` | inscription, doublon d'email, décharge obligatoire, connexion, jeton invalide |
| `test_partners.py` | visibilité d'un profil, filtres, fiche publique sans email |
| `test_bookings.py` | décompte, cycle de vie d'une demande, droits de chacun |
| `test_payments.py` | intention de paiement, isolation de l'historique, accès payant, webhook |
| `test_moderation.py` | droit de laisser un avis, signalement, note du partenaire, profil de risque |
| `test_revenue.py` | statistiques et commission |
| `test_config.py` | garde-fous de production et découpage des origines CORS |
| `test_throttle.py` | blocage après échecs répétés, expiration, isolation entre comptes |
| `test_integration_mongo.py` | vrai MongoDB : index uniques, requêtes, parcours complet, et dix envois simultanés d'une même demande |
| `test_chat.py` | modération des messages, cloisonnement des fils, non-lus, notifications, WebSocket de bout en bout |
| `test_payouts.py` | inscription Stripe Connect, resynchronisation, panne de Stripe |
| `test_webapp.py` | l'application web montée à la racine ne masque ni l'API, ni la documentation |

## Fixtures de contrat

Les tests du mobile vérifient qu'il sait lire ce que cette API envoie vraiment.
Après toute modification d'un schéma de sortie, régénérez les réponses de
référence, sinon le test de contrat validerait un contrat périmé :

```bash
python scripts/capture_fixtures.py
```

L'API est montée en mémoire sur une base simulée : aucun serveur à lancer,
aucun MongoDB à installer, ce qui rend la régénération possible depuis
n'importe quel poste. `--mongodb-uri` bascule sur un vrai serveur quand on veut
capturer contre le moteur réel.

Le script écrit dans `frontend/__tests__/fixtures/api-responses.json`. Les
données produites sont entièrement synthétiques.

## Endpoints

Tous préfixés par `/api/v1`.

| Méthode | Route | Auth | Rôle |
| --- | --- | :---: | --- |
| POST | `/auth/signup` | — | Créer un compte (décharge obligatoire) |
| POST | `/auth/login` | — | Se connecter |
| GET | `/auth/me` | ✅ | Profil courant |
| PATCH | `/auth/me` | ✅ | Modifier le profil sportif |
| GET | `/partners` | ✅ | Recherche filtrable (`style`, `level`, `weight_class`, `city`) |
| GET | `/partners/{id}` | ✅ | Fiche publique d'un partenaire |
| POST | `/bookings` | ✅ | Envoyer une demande (partenaire, date, rounds) |
| GET | `/bookings` | ✅ | Mes demandes (`direction=received\|sent`) |
| POST | `/bookings/{id}/accept` | ✅ | Le partenaire accepte |
| POST | `/bookings/{id}/decline` | ✅ | Le partenaire refuse |
| POST | `/bookings/{id}/cancel` | ✅ | L'une ou l'autre partie annule (remboursement d'abord) |
| POST | `/bookings/{id}/complete` | ✅ | Clore une séance passée |
| GET | `/bookings/{id}/reviews` | — | Avis d'une demande |
| POST | `/payments/create-intent` | ✅ | Créer un PaymentIntent Stripe |
| GET | `/payments/history` | ✅ | Historique personnel |
| POST | `/payments/webhook` | — | Évènements Stripe (signature vérifiée) |
| GET | `/payouts/status` | ✅ | État du compte de versement du partenaire |
| POST | `/payouts/onboarding` | ✅ | Lien d'inscription Stripe Connect |
| GET | `/revenue/stats` | ✅ | Gains, solde, note moyenne |
| POST | `/moderation/reviews` | ✅ | Publier un avis (modéré) |
| GET | `/moderation/user-risk/{id}` | ✅ | Profil de risque |
| GET | `/moderation/recommendations` | ✅ | Partenaires suggérés |
| GET | `/chat/conversations` | ✅ | Un fil par interlocuteur, non-lus compris |
| GET | `/chat/history/{id}` | ✅ | Fil avec une personne ; le lire le marque lu |
| PUT | `/chat/push-token` | ✅ | Jeton d'appareil pour les notifications |
| WS | `/chat/ws?token=…` | ✅ | Discussion temps réel |

## Choix de conception

- **Le paiement n'est possible qu'après l'accord du partenaire.** Payer une
  demande encore en attente engagerait l'argent pour une séance qui peut être
  refusée. Le statut « payée » n'est posé que par le webhook Stripe : l'écran de
  paiement ne suffit pas, l'utilisateur peut le fermer au mauvais moment.
- **La clé secrète Stripe ne sort jamais du serveur.** Le mobile ne reçoit qu'un
  `client_secret`, ce qui lui permet d'ouvrir la Payment Sheet sans manipuler de
  données de carte. Un webhook confirme le paiement ; en développement, les
  paiements en attente sont resynchronisés à la lecture de l'historique.
- **Un message signalé n'est ni enregistré ni transmis**, contrairement à un
  avis. L'asymétrie est voulue : un avis perdu se réécrit, une transaction
  sortie de la plateforme ne revient pas. La détection d'esquive de paiement est
  volontairement prudente — « je n'ai pas de liquide sur moi » suffit à alerter,
  mais un numéro de téléphone seul, dans « je t'appelle en arrivant », ne
  déclenche rien.
- **Le point d'entrée WebSocket reçoit la base par la dépendance**, jamais par un
  appel direct à `get_database()` : sinon les tests ne peuvent pas la remplacer,
  et le point d'entrée reste sans couverture.
- **Une notification part seulement si le destinataire n'est pas connecté.**
  Recevoir une alerte pour un message qu'on lit à l'écran est le meilleur moyen
  de faire couper les notifications. Aucun échec d'Expo ne remonte : un message
  enregistré et transmis ne doit pas échouer parce qu'un tiers est en panne.
- **La modération ne bloque jamais la publication d'un avis.** Si OpenAI est absent ou en
  panne, une heuristique locale prend le relais : un faux négatif vaut mieux
  qu'un avis perdu. Un avis signalé n'entre pas dans la note du partenaire,
  sinon un commentaire abusif ferait chuter sa moyenne.
- **Connexion : un seul message d'erreur.** Distinguer « email inconnu » de
  « mot de passe faux » permettrait d'énumérer les comptes existants.
- **La fiche publique est construite champ par champ**, jamais par soustraction
  d'un profil complet : une soustraction laisserait passer tout champ ajouté plus
  tard, à commencer par l'email.
- **La commission sort de la part du partenaire**, elle ne s'ajoute pas au total.
  Un supplément découvert au moment de payer est la première cause d'abandon
  d'une réservation. Le montant net est figé dans la demande à sa création :
  recalculer la commission plus tard ferait varier a posteriori ce qui a déjà
  été facturé si le taux de la plateforme changeait.
- **Le démarrage tolère une base indisponible** : l'API répond `degraded` sur
  `/health` au lieu de tomber en boucle de redémarrage.
- **L'unicité d'une demande en attente est portée par l'index**, pas par une
  lecture préalable. Un double appui sur « Envoyer » suffit à produire deux
  requêtes simultanées, qui liraient toutes deux « aucune demande en attente »
  avant que l'une n'écrive. L'index est *partiel*, restreint au statut
  « pending » : un créneau refusé ou annulé reste redemandable. Le perdant de la
  course relit le gagnant plutôt que de recevoir une erreur — sa demande est
  bel et bien partie.
- **Un organisateur doit pouvoir être payé avant qu'on encaisse.** Réserver une
  séance payante dont l'organisateur n'a pas terminé son inscription Stripe est
  refusé (409). L'inverse — encaisser puis chercher comment reverser — ferait
  accumuler des dettes sans moyen automatique de les régler.
- **L'argent va directement à l'organisateur** (charge à destination) : sa part
  arrive sur son compte Connect au moment du paiement, la commission reste à la
  plateforme. Stripe se charge ensuite du virement bancaire.
- **Annuler avant la séance rembourse**, transfert et commission compris — sans
  quoi la plateforme rembourserait de sa poche. Le remboursement est demandé
  **avant** de libérer la place : si Stripe échoue, la personne garde sa place
  plutôt que de perdre les deux.
- **Une intention de paiement encore ouverte est réutilisée** plutôt que
  dupliquée : deux intentions payables pour une même place, c'est un risque de
  double débit.
- **Les appels Stripe passent par un pool de threads.** Le SDK est synchrone ;
  appelé directement dans une coroutine, il bloquerait la boucle d'évènements
  pendant tout l'aller-retour réseau et gèlerait les autres requêtes.
- **`ENVIRONMENT=production` refuse le secret JWT par défaut.** Un secret laissé
  tel quel permettrait de forger n'importe quel jeton ; mieux vaut un démarrage
  qui échoue bruyamment.
- **CORS : `*` désactive les credentials.** Les navigateurs rejettent cette
  combinaison ; l'app mobile n'utilise que l'en-tête `Authorization`, donc elle
  n'est pas concernée.
- **La connexion est freinée après 8 échecs** (blocage 10 minutes, compteur
  remis à zéro après 30 minutes sans échec ou après une réussite). Le compteur
  vit en base et non en mémoire, pour que plusieurs instances partagent le même
  verrou. Il porte sur l'email, l'adresse IP étant peu fiable derrière un proxy
  et partagée par des utilisateurs légitimes.
- **Les statuts « complet » et « terminé » sont déduits à la lecture**, du
  remplissage et de l'horaire. Aucune tâche planifiée n'est nécessaire pour
  clore les séances passées, et les deux ne peuvent pas se désynchroniser.
  La navigation masque les séances déjà commencées ; l'historique d'un
  organisateur (`creator_id`) les conserve.

## L'application web

Quand le dossier `WEB_DIR` (par défaut `webapp/`) contient un export web du
mobile, l'API le sert à la racine : `/` rend l'application, `/api/v1/…` et
`/docs` restent inchangés. `/health` indique `"web_app": true`.

Le montage intervient **après** toutes les routes de l'API — placé avant, il les
masquerait toutes. C'est ce que vérifie `tests/test_webapp.py`.

Pour l'essayer en local :

```bash
cd ../frontend
EXPO_PUBLIC_API_BASE_URL=/api/v1 npx expo export --platform web --clear \
  --output-dir ../backend/webapp
cd ../backend && uvicorn app.main:app   # l'application est sur http://localhost:8000
```

L'adresse d'API relative supprime toute configuration côté navigateur et écarte
la question du CORS, l'application et l'API partageant la même origine.

## Déploiement

Le `Dockerfile` à la **racine du dépôt** construit les deux en une fois : une
première étape bâtit la version web, la seconde la copie dans l'image de l'API.
L'hébergeur doit donc pointer sur la racine du dépôt, pas sur `backend/`.

**La base peut vivre dans le même projet.** Ajoutez la base MongoDB proposée par
l'hébergeur : il injecte alors `MONGO_URL`, que l'API utilise sans configuration.
Aucun compte MongoDB Atlas n'est nécessaire.

Variables à définir : `ENVIRONMENT=production`, `MONGODB_URI` (inutile si
`MONGO_URL` est fourni par l'hébergeur), `MONGODB_DB`,
`JWT_SECRET`, `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`,
`STRIPE_WEBHOOK_SECRET`, et `OPENAI_API_KEY` si vous voulez la modération IA.

**Aviso legal.** La loi espagnole (LSSI, art. 10) impose d'afficher qui répond
du service. Renseignez `LEGAL_TITULAR` (nom), `LEGAL_NIF` (NIF ou NIE) et
`LEGAL_DOMICILIO` (adresse) dans l'environnement de l'hébergeur, jamais dans le
dépôt : la page `/aviso-legal` les affiche, et en production l'API refuse de
démarrer tant qu'il en manque une.
