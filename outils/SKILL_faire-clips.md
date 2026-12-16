---
name: faire-clips
description: Faire un clip vertical 1080x1920 prêt à poster depuis une source officielle 16:9 : morceaux assemblés, recadrage sur les visages, sous-titres mot à mot calés sur la voix, gros titre 3 s, flou, son -14 LUFS ; puis vérification et mise en ligne publique pour Buffer. À utiliser pour chaque clip de campagne.
---
1. Transcrire pour choisir le moment : `python3 /root/outils/transcrire.py SOURCE sortie.json --modele large-v3-turbo --langue fr --debut A --fin B`.
2. Écrire le texte corrigé à la main (noms propres justes) dans un .txt.
3. `python3 /root/outils/couper.py SOURCE --segments "a-b,c-d" --nom NOM --titre "TITRE" --texte texte.txt [--mode visage|plein|flou] [--flou "t1-t2:y:h"] [--vocabulaire "Noms"]`
   → `clips/NOM.mp4`, `.ass`, `_mots.json`. Plusieurs morceaux pour sauter un juron ou un temps mort. Couper AU MILIEU d'une révélation, rien à la fin.
4. `python3 /root/outils/verifier.py clips/NOM.mp4 --texte texte.txt` puis regarder `NOM_planche.jpg` soi-même (sang → `--flou`, visage réel, texte coupé).
5. `/root/outils/envoyer_github.sh clips/NOM.mp4:JJMM_nom.mp4` → lien public raw.githubusercontent pour Buffer (assets [{video:{url}}]).
