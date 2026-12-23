"""Pages publiques exigées par les magasins d'applications.

Pourquoi le serveur les rend lui-même
--------------------------------------

Apple et Google réclament tous deux une **adresse web publique** pour la
politique de confidentialité, et Google en réclame une seconde pour la
suppression de compte : elle doit être atteignable **sans installer
l'application**, par quelqu'un qui a désinstallé et veut effacer ses données.

Les faire vivre ici plutôt que sur un site à part évite le piège classique : une
adresse déclarée au magasin, hébergée ailleurs, qui expire ou change et fait
retirer l'application des mois plus tard sans que personne ne comprenne
pourquoi. Tant que l'API tourne, ces pages répondent.

Elles sont volontairement en HTML nu, sans dépendance ni gabarit : une page
juridique doit rester lisible même le jour où tout le reste est cassé.
"""

from __future__ import annotations

from html import escape

CONTACT = "babakarthiam6@gmail.com"

_STYLE = """
  :root { color-scheme: dark; }
  body {
    background: #0C0C0E; color: #E8E8EC; margin: 0;
    font: 16px/1.65 -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  }
  main { max-width: 46rem; margin: 0 auto; padding: 3rem 1.25rem 5rem; }
  h1 { font-size: 1.9rem; line-height: 1.2; margin: 0 0 .35rem; }
  h2 { font-size: 1.15rem; margin: 2.4rem 0 .6rem; color: #FF6B35; }
  .date { color: #8A8A94; font-size: .9rem; margin-bottom: 2rem; }
  p, li { color: #C9C9D2; }
  ul { padding-left: 1.2rem; }
  a { color: #5AA9F5; }
  .encadre {
    background: #17171B; border: 1px solid #26262D; border-radius: 12px;
    padding: 1rem 1.25rem; margin: 1.5rem 0;
  }
  footer { margin-top: 3rem; color: #8A8A94; font-size: .85rem; }
"""


def _page(titre: str, corps: str, langue: str = "fr") -> str:
    return f"""<!doctype html>
<html lang="{langue}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre} · FightConnect</title>
<style>{_STYLE}</style>
</head><body><main>{corps}
<footer>FightConnect · <a href="mailto:{CONTACT}">{CONTACT}</a> · <a href="/aviso-legal">Aviso legal</a></footer>
</main></body></html>"""


CONFIDENTIALITE_FR = _page(
    "Politique de confidentialité",
    f"""
<h1>Politique de confidentialité</h1>
<p class="date">FightConnect · dernière mise à jour : décembre 2026</p>

<p>FightConnect met en relation des personnes qui cherchent un partenaire de
sparring. Cette page dit quelles données nous conservons, pourquoi, et comment
vous pouvez les effacer.</p>

<h2>Ce que nous conservons</h2>
<ul>
  <li><strong>Votre compte</strong> : email, mot de passe et code de secours
      (chiffrés, jamais lisibles par nous), prénom et nom.</li>
  <li><strong>Votre profil sportif</strong> : discipline, niveau, catégorie de
      poids, taille, nombre de combats, années de pratique, ville, pays, tarif
      au round, présentation, liens vers vos vidéos (YouTube, TikTok,
      Instagram).</li>
  <li><strong>Vos demandes de séance</strong> : date, nombre de rounds, montant,
      état.</li>
  <li><strong>Vos messages</strong> avec les autres membres.</li>
  <li><strong>Vos avis</strong> après une séance.</li>
  <li><strong>Le jeton de notification</strong> de votre téléphone, et le nombre
      de connexions échouées, pour protéger votre mot de passe.</li>
</ul>

<h2>Ce que nous ne conservons pas</h2>
<div class="encadre">
  <p>Nous ne voyons <strong>jamais</strong> vos coordonnées bancaires. Les
  paiements passent entièrement par Stripe, qui collecte et conserve ces
  données. Nous ne recevons de sa part qu'un identifiant de transaction et un
  état : payé, remboursé, échoué.</p>
</div>
<p>Nous ne suivons pas votre position. Nous n'utilisons ni publicité, ni traceur
publicitaire, et nous ne vendons aucune donnée à personne.</p>

<h2>Pourquoi nous les conservons</h2>
<p>Pour faire fonctionner le service : vous rendre visible dans la recherche,
permettre à un partenaire de vous contacter, tenir l'historique de vos séances
et prélever la commission de la plateforme. Rien d'autre.</p>

<h2>Modération</h2>
<p>Les messages et les avis passent par un filtre automatique qui repère les
insultes et les tentatives de sortir la transaction de la plateforme. Un message
signalé n'est pas délivré. Vous pouvez signaler un contenu ou bloquer une
personne depuis l'application, à tout moment.</p>

<h2>Qui d'autre y a accès</h2>
<ul>
  <li><strong>Stripe</strong> — paiements et versements.</li>
  <li><strong>MongoDB Atlas</strong> — hébergement de la base.</li>
  <li><strong>Railway</strong> — hébergement du serveur.</li>
  <li><strong>Expo</strong> — envoi des notifications à votre téléphone.</li>
  <li><strong>OpenAI</strong> — modération des textes, lorsqu'elle est activée.
      Seul le texte à vérifier est transmis, sans votre identité.</li>
</ul>

<h2>Effacer votre compte</h2>
<p>Depuis l'application : <em>Profil → Supprimer mon compte</em>. C'est immédiat
et définitif. Votre compte, votre email et votre profil disparaissent.</p>
<p>Ce qui appartient aussi à quelqu'un d'autre — vos messages dans la
conversation d'un tiers, vos avis sur un partenaire, les séances passées — reste
en place mais devient anonyme : plus de nom, plus d'email, plus de lien vers
vous.</p>
<p>Sans l'application, écrivez à <a href="mailto:{CONTACT}">{CONTACT}</a> :
voir <a href="/suppression">la page dédiée</a>.</p>

<h2>Combien de temps</h2>
<p>Tant que votre compte existe. Les séances payées restent conservées le temps
imposé par les obligations comptables, sous forme anonyme après suppression.</p>

<h2>Vos droits</h2>
<p>Accès, rectification, effacement, portabilité, opposition : écrivez à
<a href="mailto:{CONTACT}">{CONTACT}</a>. Nous répondons sous trente jours.</p>

<h2>Âge minimum</h2>
<p>FightConnect est réservé aux personnes majeures. Les sports de combat
comportent un risque de blessure : à l'inscription, chaque membre déclare avoir
18 ans ou plus et accepte une décharge de responsabilité.</p>
""",
)


SUPPRESSION_FR = _page(
    "Supprimer mon compte",
    f"""
<h1>Supprimer mon compte</h1>
<p class="date">FightConnect</p>

<h2>Depuis l'application — immédiat</h2>
<p>Ouvrez l'application, allez dans <strong>Profil</strong>, faites défiler
jusqu'à <strong>Supprimer mon compte</strong>, puis confirmez avec votre mot de
passe. La suppression est immédiate et définitive.</p>

<h2>Sans l'application</h2>
<p>Si vous l'avez désinstallée, écrivez à
<a href="mailto:{CONTACT}?subject=Suppression%20de%20mon%20compte%20FightConnect">{CONTACT}</a>
depuis l'adresse email de votre compte. Nous supprimons sous trente jours.</p>

<h2>Ce qui est effacé</h2>
<ul>
  <li>Votre compte : email, mot de passe, code de secours, identité.</li>
  <li>Votre profil sportif et votre présentation.</li>
  <li>Le jeton de notification de votre téléphone.</li>
  <li>Vos demandes de séance à venir, qui sont annulées.</li>
  <li>Les liens vers vos vidéos et les avis que vous avez reçus.</li>
</ul>

<h2>Ce qui reste, sous forme anonyme</h2>
<ul>
  <li>Vos messages dans la conversation de l'autre personne — les effacer
      trouerait un fil dont elle est copropriétaire.</li>
  <li>Vos avis sur un partenaire — sans quoi il suffirait de supprimer son
      compte pour faire disparaître les mauvaises notes qu'on a reçues.</li>
  <li>Les séances déjà passées, dans l'historique de l'autre partie.</li>
</ul>
<p>Dans les trois cas, votre nom, votre email et tout lien vers vous sont
retirés.</p>

<div class="encadre">
  <p><strong>Vos séances payées et à venir sont remboursées</strong>, puis
  annulées, avant l'effacement. Si une banque traite encore un paiement, il faut
  attendre qu'il soit terminé.</p>
</div>
""",
)


CONFIDENTIALITE_ES = _page(
    "Política de privacidad",
    f"""
<h1>Política de privacidad</h1>
<p class="date">FightConnect · última actualización: diciembre de 2026</p>

<p>FightConnect pone en contacto a personas que buscan un compañero de sparring.
Esta página explica qué datos conservamos, por qué y cómo puedes borrarlos.</p>

<h2>Qué conservamos</h2>
<ul>
  <li><strong>Tu cuenta</strong>: correo electrónico, contraseña y código de
      recuperación (cifrados, nunca legibles para nosotros), nombre y apellidos.</li>
  <li><strong>Tu perfil deportivo</strong>: disciplina, nivel, categoría de peso,
      altura, número de combates, años de práctica, ciudad, país, precio por
      asalto, presentación y enlaces a tus vídeos (YouTube, TikTok,
      Instagram).</li>
  <li><strong>Tus solicitudes de sesión</strong>: fecha, número de asaltos,
      importe y estado.</li>
  <li><strong>Tus mensajes</strong> con los demás miembros.</li>
  <li><strong>Tus opiniones</strong> después de una sesión.</li>
  <li><strong>El identificador de notificaciones</strong> de tu teléfono y el
      número de inicios de sesión fallidos, para proteger tu contraseña.</li>
</ul>

<h2>Qué no conservamos</h2>
<div class="encadre">
  <p><strong>Nunca</strong> vemos tus datos bancarios. Los pagos pasan
  íntegramente por Stripe, que recoge y conserva esos datos. Solo recibimos un
  identificador de la operación y su estado: pagada, reembolsada o fallida.</p>
</div>
<p>No seguimos tu ubicación. No usamos publicidad ni rastreadores publicitarios
y no vendemos ningún dato a nadie.</p>

<h2>Por qué los conservamos</h2>
<p>Para que el servicio funcione: mostrarte en la búsqueda, permitir que un
compañero te contacte, guardar el historial de tus sesiones y descontar la
comisión de la plataforma. Nada más.</p>

<h2>Moderación</h2>
<p>Los mensajes y las opiniones pasan por un filtro automático que detecta los
insultos y los intentos de sacar la operación de la plataforma. Un mensaje
marcado no se entrega. Puedes denunciar un contenido o bloquear a una persona
desde la aplicación en cualquier momento.</p>

<h2>Quién más tiene acceso</h2>
<ul>
  <li><strong>Stripe</strong>: pagos y cobros.</li>
  <li><strong>MongoDB Atlas</strong>: alojamiento de la base de datos.</li>
  <li><strong>Railway</strong>: alojamiento del servidor.</li>
  <li><strong>Expo</strong>: envío de las notificaciones a tu teléfono.</li>
  <li><strong>OpenAI</strong>: moderación de los textos, cuando está activada.
      Solo se transmite el texto que se revisa, sin tu identidad.</li>
</ul>

<h2>Eliminar tu cuenta</h2>
<p>Desde la aplicación: <em>Perfil → Eliminar mi cuenta</em>. Es inmediato y
definitivo. Tu cuenta, tu correo y tu perfil desaparecen.</p>
<p>Lo que también pertenece a otra persona (tus mensajes en la conversación de un
tercero, tus opiniones sobre un compañero, las sesiones pasadas) se mantiene,
pero de forma anónima: sin nombre, sin correo y sin ningún vínculo contigo.</p>
<p>Sin la aplicación, escribe a <a href="mailto:{CONTACT}">{CONTACT}</a>:
consulta <a href="/suppression">la página dedicada</a>.</p>

<h2>Durante cuánto tiempo</h2>
<p>Mientras exista tu cuenta. Las sesiones pagadas se conservan el tiempo que
exigen las obligaciones contables, de forma anónima tras la eliminación.</p>

<h2>Tus derechos</h2>
<p>Acceso, rectificación, supresión, portabilidad y oposición: escribe a
<a href="mailto:{CONTACT}">{CONTACT}</a>. Respondemos en un plazo de treinta
días.</p>

<h2>Edad mínima</h2>
<p>FightConnect está reservado a personas mayores de edad. Los deportes de combate
conllevan un riesgo de lesión: al registrarse, cada miembro declara tener 18 años
o más y acepta un descargo de responsabilidad.</p>
""",
    langue="es",
)


SUPPRESSION_ES = _page(
    "Eliminar mi cuenta",
    f"""
<h1>Eliminar mi cuenta</h1>
<p class="date">FightConnect</p>

<h2>Desde la aplicación: inmediato</h2>
<p>Abre la aplicación, entra en <strong>Perfil</strong>, baja hasta
<strong>Eliminar mi cuenta</strong> y confirma con tu contraseña. La eliminación
es inmediata y definitiva.</p>

<h2>Sin la aplicación</h2>
<p>Si la has desinstalado, escribe a
<a href="mailto:{CONTACT}?subject=Eliminar%20mi%20cuenta%20FightConnect">{CONTACT}</a>
desde el correo de tu cuenta. La eliminamos en un plazo de treinta días.</p>

<h2>Qué se borra</h2>
<ul>
  <li>Tu cuenta: correo, contraseña, código de recuperación e identidad.</li>
  <li>Tu perfil deportivo y tu presentación.</li>
  <li>El identificador de notificaciones de tu teléfono.</li>
  <li>Tus solicitudes de sesión pendientes, que se cancelan.</li>
  <li>Los enlaces a tus vídeos y las opiniones que has recibido.</li>
</ul>

<h2>Qué se mantiene, de forma anónima</h2>
<ul>
  <li>Tus mensajes en la conversación de la otra persona, que también es
      suya.</li>
  <li>Tus opiniones sobre un compañero.</li>
  <li>Las sesiones ya pasadas, en el historial de la otra parte.</li>
</ul>
<p>En los tres casos se retiran tu nombre, tu correo y cualquier vínculo
contigo.</p>

<div class="encadre">
  <p><strong>Tus sesiones pagadas y pendientes se reembolsan</strong> y después se
  cancelan, antes del borrado. Si un banco aún está procesando un pago, hay que
  esperar a que termine.</p>
</div>
""",
    langue="es",
)


def page_publique(nom: str, langue: str, email: str) -> str:
    """Page dans la langue du navigateur ; le français sert de repli."""
    pages = {
        "confidentialite": {"fr": CONFIDENTIALITE_FR, "es": CONFIDENTIALITE_ES},
        "suppression": {"fr": SUPPRESSION_FR, "es": SUPPRESSION_ES},
    }[nom]
    return avec_contact(pages.get(langue, pages["fr"]), email)


def avec_contact(page: str, email: str) -> str:
    """Remplace l'adresse par défaut par celle de `CONTACT_EMAIL`, si elle existe."""
    email = email.strip()
    return page.replace(CONTACT, escape(email)) if email else page


_A_COMPLETER = "<em>(pendiente: variable {} sin definir)</em>"


def aviso_legal(titular: str, nif: str, domicilio: str) -> str:
    """Aviso legal exigé par l'article 10 de la loi espagnole LSSI.

    Les trois données d'identité sont personnelles : elles arrivent par
    l'environnement de l'hébergeur et ne sont jamais écrites dans le dépôt. En
    développement, une donnée absente est signalée en clair sur la page ; en
    production, l'API refuse de démarrer sans elles (voir `config.py`).

    La page est en espagnol : c'est la langue de la loi qui l'impose.
    """

    def champ(valeur: str, variable: str) -> str:
        valeur = valeur.strip()
        return escape(valeur) if valeur else _A_COMPLETER.format(variable)

    return _page(
        "Aviso legal",
        f"""
<h1>Aviso legal</h1>
<p class="date">FightConnect</p>

<h2>Titular</h2>
<p>En cumplimiento del artículo 10 de la Ley 34/2002, de servicios de la
sociedad de la información y de comercio electrónico (LSSI-CE):</p>
<ul>
  <li>Titular: {champ(titular, "LEGAL_TITULAR")}</li>
  <li>NIF / NIE: {champ(nif, "LEGAL_NIF")}</li>
  <li>Domicilio: {champ(domicilio, "LEGAL_DOMICILIO")}</li>
  <li>Correo electrónico: <a href="mailto:{CONTACT}">{CONTACT}</a></li>
</ul>

<h2>Servicio</h2>
<p>FightConnect pone en contacto a personas que practican deportes de combate
para entrenar juntas (sparring). No organiza las sesiones ni supervisa a los
participantes.</p>

<h2>Precios</h2>
<p>El precio que se muestra antes de enviar una solicitud es el total que paga
quien reserva: no se añade ningún cargo después. La comisión de la plataforma
se descuenta de la parte del compañero.</p>

<h2>Edad mínima</h2>
<p>El servicio está reservado a personas mayores de 18 años.</p>

<h2>Datos personales</h2>
<p>Consulte la <a href="/confidentialite">política de privacidad</a> y cómo
<a href="/suppression">eliminar su cuenta</a>.</p>
""",
        langue="es",
    )
