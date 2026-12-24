---
name: faire-clips
description: Faire un clip vertical 1080x1920 prêt à poster depuis une source officielle 16:9 : morceaux assemblés, recadrage sur les visages, sous-titres mot à mot calés sur la voix, gros titre 3 s, flou, son -14 LUFS ; puis vérification et mise en ligne publique pour Buffer. À utiliser pour chaque clip de campagne.
---
1. Transcrire pour choisir le moment : `python3 /root/outils/transcrire.py SOURCE sortie.json --modele large-v3-turbo --langue fr --debut A --fin B`.
2. Écrire le texte corrigé à la main (noms propres justes) dans un .txt.
3. `python3 /root/outils/couper.py SOURCE --segments "a-b,c-d" --nom NOM --titre "TITRE" --texte texte.txt [--mode visage|plein|flou] [--flou "t1-t2:y:h"] [--vocabulaire "Noms"]`
   → `clips/NOM.mp4`, `.ass`, `_mots.json`. Plusieurs morceaux pour sauter un juron ou un temps mort. Couper AU MILIEU d'une révélation, rien à la fin.
4. `python3 /root/outils/controle.py CLIP --source SRC --ass F`, regarder SOI-MÊME `_telephone.jpg`, `_histoire.jpg`, `_bizarre.jpg`, puis signer (`--signer "ce que j'ai vu" --note N`). Sans signature, envoyer_github.sh refuse. Chaque remarque de Mbaye sur une vidéo → `examen.py --ajouter`.
5. `/root/outils/envoyer_github.sh clips/NOM.mp4:JJMM_nom.mp4` → lien public raw.githubusercontent pour Buffer (assets [{video:{url}}]).
6. Titre ANIMÉ (Remotion, « pop » + soulignement jaune, 2,5 s) : faire le clip avec `--titre ""` puis `/root/outils/animation/titre_anime.sh clips/NOM.mp4 "TITRE" "Ép. N"`. Compteur animé (ex. 300 → 90) : composition `Compteur` dans `/root/outils/animation/src/Racine.tsx` (`npx remotion render src/index.ts Compteur out.webm --codec=vp9 --pixel-format=yuva420p --props='{"de":300,"a":90}'`).
7. Autres outils installés dans /root/outils/animation : Motion Canvas, Lottie, anime.js, Motion, Konva, two.js, gifenc, shifty, lume, TweenJS, ola, UI Moments (36 micro-animations de boutons, pour les sites) ; Manim (python) pour animer chiffres et schémas.
8. En plus : `voix.sh "texte" sortie.mp3 fr|es` (voix sur la machine, Piper) ; `tesseract image.png - -l fra` (lire le texte d'une image ou d'une capture) ; `python3 -c "from rembg import remove"` (détourer une image : miniatures, démos de l'agence).

## Les sens (17/12)
- OUÏE : `python3 /root/outils/ecouter.py SOURCE --debut A --fin B --langue fr` → phrases avec vrai début/fin, QUI parle (voix A/B/C), COUPES SÛRES, sons (parole, musique, coups de feu, explosions…), type dialogue/combat + durée conseillée, moments forts. Choisir les bords d'un clip UNIQUEMENT parmi les COUPES SÛRES.
- `couper.py` vérifie tout seul chaque bord (coupe_sure) et le recale sur le silence le plus proche (🔧 dans la sortie). `--pas-ajuster` pour l'empêcher.
- VUE : `python3 /root/outils/voir.py SOURCE --debut A --fin B` → chaque plan : visages, mouvement (action/calme), lumière, rouge suspect (sang → flouter), texte à l'écran, planche annotée vue.jpg (cadre 9:16 jaune).
- Toujours vérifier la fin du clip final : la dernière phrase entendue doit être entière.

## Leçons du 20/12 (problèmes trouvés et éliminés)
- Machine = 4 cœurs. Les outils lourds (ecouter, voir, mouvement) passent par file_lourde.py : 2 à la fois max, chacun limité à sa part de cœurs. Avant : 6 en même temps → charge 23, 40 min perdues, puis tout coupé par la limite de temps.
- Lancer les longues analyses DÉTACHÉES : `setsid nohup python3 … > DOSSIER/log.txt 2>&1 < /dev/null &` (sinon la limite de 30 min d'une commande en fond tue tout).
- Ne pas rediriger la sortie d'ecouter.py vers ecoute.txt : il écrit déjà ce fichier (sinon doublon).
- Bandes-annonces avec musique : couper.py croit que la musique « parle » et déplace les bords (Corée : fin poussée sur l'écran noir du logo ; Saison 1 : début reculé vers du sang). → vérifier chaque 🔧, et utiliser --pas-ajuster quand il n'y a pas de voix.
- voir.py « rouge vif » : souvent du feu ou un texte rouge. Toujours extraire 3-4 images du passage et regarder. Saison 1 50,3-51,8 s = VRAI sang (jamais l'utiliser).
- titre_anime.sh et envoyer_github.sh acceptent maintenant les chemins relatifs (bug corrigé).
- Buffer : upload_asset refusé (droits) → create_post marche avec assets [{video:{url}}] direct.

## FORMAT ASTUCE / HISTOIRE (24/12, à utiliser pour tous les clips MW4)
- `python3 /root/outils/monteur.py clip.json [--brouillon] [--planche]` : un clip = un fichier JSON (plans, sons, textes). Modèles prêts : `/root/outils/clips/modele_{bruit,tourniquet,armurerie}.py` et `modele_ghost_price.json` (copier, changer les temps, lancer `python3 ecrire.py` puis monteur). `--son VIDEO.mp4` = refaire seulement le son.
- "format":"doc" : bande du haut (2 lignes courtes, 1re blanche, 2e jaune), image nette dessous. 1re image = la plus forte + QUESTION ; 1 étape = 1 plan de 1,5 à 2 s ; vraies voix du jeu sous-titrées en jaune (mot pour mot) ; UNE musique officielle continue sans voix ; dernière image = question. 15 à 22 s. Rien après.
- Trouver les images : `/root/outils/clips/pl.py SOURCE sortie.jpg COLONNES LARGEUR t1 t2 …` ; changements de plan : `coupes.py source,début,fin` ; musique sans voix : `lits.py` ; mots exacts : `mots.py clé,début,fin` ; voix sous la musique : `/root/venv_son/bin/python /root/outils/isoler_voix.py SOURCE A B sortie.wav` (écoute seulement).
- VÉRIFIER le fait à la source (guide officiel callofduty.com, dmztracker, allthings.how) avant d'écrire. Pas de nombre discuté, pas de « garanti ».
- Contrôle : `controle.py X.mp4 --source SRC --type explication --ass X.ass --langue en --plans "t1,t2" --sons "t1,t2" --legende "$(cat legende.txt)"` (des TEMPS, pas des phrases). Un ❌ « voix coupée » sur de la batterie = isoler la voix pour vérifier, puis `--excuse`.
- Noter chaque passage utilisé dans `/root/travail/moments.json` et l'astuce dans `/root/travail/astuces/liste.json` (champ statut).
- Interdits : Warzone, sang, vidéos de créateurs, Mads Mikkelsen (tgs 126-147), musique ou IA ajoutée, « abonne-toi ».
