#!/usr/bin/env bash
# Regarder une vidéo publique (lien) ou un fichier : fiche, planche d'images, transcription sur la machine.
# Usage : regarder.sh "<lien ou fichier>" [--garder] [--modele small|large-v3-turbo]
# Sortie dans $TRAVAIL/untrusted/video_<id>/ : video.info.json, planche.jpg, transcription.txt (+ mots.json)
# Codes : 0 vu · 1 erreur · 2 Instagram demande une pause · 3 réservé aux comptes · 4 c'est une image
set -u
OUT_BASE="${TRAVAIL:-/root/travail}/untrusted"; mkdir -p "$OUT_BASE"
DIR_OUTILS="$(cd "$(dirname "$0")" && pwd)"
SRC="$1"; shift || true
GARDER=0; MODELE="small"
while [ $# -gt 0 ]; do case "$1" in --garder) GARDER=1;; --modele) MODELE="$2"; shift;; esac; shift; done

if [ -f "$SRC" ]; then
  nom=$(basename "$SRC"); nom="${nom%.*}"; D="$OUT_BASE/fichier_${nom:0:40}"; mkdir -p "$D"
  cp "$SRC" "$D/video.${SRC##*.}"; V="$D/video.${SRC##*.}"
else
  URL="$SRC"
  # 1. suivre les liens courts de partage (3 sauts max), sans cookies
  for i in 1 2 3; do
    case "$URL" in *vm.tiktok.com*|*/share/*|*snapchat.com/t/*|*pin.it*|*t.co/*)
      N=$(curl -s -o /dev/null -w '%{redirect_url}' --max-time 20 -A "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)" "$URL"); [ -n "$N" ] && URL="$N" || break;;
    *) break;; esac
  done
  # 2. enlever les paramètres de partage (sauf YouTube ?v=)
  case "$URL" in *youtube.com/watch*) ;; *) URL="${URL%%\?*}";; esac
  # numéro de la vidéo : /status/N, /video/N… sinon le dernier morceau de l'adresse, sinon une empreinte (jamais un nom partagé par deux vidéos)
  ID=$(python3 -I -c "import re,sys,hashlib;u=sys.argv[1];n=re.findall(r'/(?:status|video|reel|p|shorts)/([A-Za-z0-9_-]{6,})',u);m=re.findall(r'[A-Za-z0-9_-]{6,}',u.rstrip('/').split('/')[-1] or 'x');print((n[-1] if n else m[-1] if m else 'x'+hashlib.md5(u.encode()).hexdigest()[:10])[:40])" "$URL")
  D="$OUT_BASE/video_$ID"; mkdir -p "$D"
  IMP=(); case "$URL" in *instagram.com*|*tiktok.com*|*facebook.com*|*threads.*|*x.com*|*twitter.com*|*snapchat.com*) IMP=(--impersonate chrome);; esac
  yt-dlp "${IMP[@]}" --no-playlist --skip-download --write-info-json -o "$D/video.%(ext)s" "$URL" >"$D/err.txt" 2>&1
  [ -f "$D/video.info.json" ] || true
  yt-dlp "${IMP[@]}" --no-playlist -f "b[height<=1080]/bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "$D/video.%(ext)s" "$URL" >>"$D/err.txt" 2>&1
  V=$(ls "$D"/video.* 2>/dev/null | grep -v -E '\.json$' | head -1)
  if [ -z "$V" ]; then
    # 3. extension inconnue (Snapchat) : prendre le fichier public annoncé dans la fiche
    if [ -f "$D/video.info.json" ]; then
      U=$(python3 -I -c "import json,sys;d=json.load(open(sys.argv[1]));print(d.get('url') or '')" "$D/video.info.json")
      if [ -n "$U" ]; then curl -s -L --max-time 120 -o "$D/video.bin" "$U"
        if ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$D/video.bin" 2>/dev/null | grep -q video; then mv "$D/video.bin" "$D/video.mp4"; V="$D/video.mp4"; else rm -f "$D/video.bin"; fi
      fi
    fi
  fi
  if [ -z "$V" ]; then
    # 4. lecture « comme un navigateur » sans compte : Snapchat, X, Threads, Pinterest, pages avec og:video
    if python3 "$DIR_OUTILS/lien_public.py" "$URL" --telecharger "$D" > "$D/lien_public.json" 2>>"$D/err.txt"; then
      python3 -I -c "
import json,sys;d=json.load(open(sys.argv[1]))
print('Site :',d.get('site'),'· auteur',d.get('auteur'),'· vues',d.get('vues'),'· j aime',d.get('j_aime'))
print('Titre :',(d.get('titre') or '')[:200]); print('Texte :',(d.get('texte') or '')[:1500])
print('Images :',', '.join(d.get('fichiers_images') or []))" "$D/lien_public.json"
      if [ -f "$D/video_brute.bin" ] && ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$D/video_brute.bin" 2>/dev/null | grep -q video; then
        mv "$D/video_brute.bin" "$D/video.mp4"; V="$D/video.mp4"
      else
        rm -f "$D/video_brute.bin"
        echo "(pas de vidéo : post texte ou images — regarder les images avec Read)"; echo "Dossier : $D"; exit 0
      fi
    fi
  fi
  if [ -z "$V" ]; then
    E=$(tail -c 600 "$D/err.txt")
    if echo "$E" | grep -qiE "rate-limit|too many|429|Please wait"; then echo "PAUSE Instagram : réessayer plus tard."; exit 2; fi
    if echo "$E" | grep -qiE "login|log in|private|cookies|sign in"; then echo "BLOQUÉ : réservé aux comptes connectés. Demander un enregistrement d'écran."; exit 3; fi
    if echo "$E" | grep -qiE "No video formats|image"; then echo "C'est une image : la regarder directement."; exit 4; fi
    case "$URL" in *reddit.com*|*redd.it*) echo "Reddit bloque cette machine : lire la page avec l'outil Firecrawl (firecrawl_scrape), ou demander une capture."; exit 1;; esac
    echo "BLOQUÉ : $(echo "$E" | grep -i error | tail -1)"; echo "Essayer l'outil Firecrawl (firecrawl_scrape) pour le texte, sinon demander un enregistrement d'écran."; exit 1
  fi
fi
# 4. fiche
if [ -f "$D/video.info.json" ]; then
  python3 -I -c "
import json,sys;d=json.load(open(sys.argv[1]))
print('Auteur :',d.get('uploader') or d.get('channel'),'· vues',d.get('view_count'),'· j aime',d.get('like_count'),'· commentaires',d.get('comment_count'),'· durée',d.get('duration'),'s · date',d.get('upload_date'))
print('Légende :',(d.get('description') or d.get('title') or '')[:600])" "$D/video.info.json"
fi
# 5. planche + transcription
python3 "$DIR_OUTILS/planche.py" "$V" "$D/planche.jpg" --max 12 >/dev/null 2>&1 && echo "Planche : $D/planche.jpg"
if ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$V" | grep -q audio; then
  timeout 900 python3 "$DIR_OUTILS/transcrire.py" "$V" "$D/mots.json" --modele "$MODELE" >/dev/null 2>"$D/err_whisper.txt"
  python3 -I -c "
import json,sys
r=json.load(open(sys.argv[1]))
out=[f\"Langue : {r['langue']} ({r['proba']*100:.0f} %) · modèle $MODELE\"]
for s in r['segments']:
    m,ss=divmod(int(s['debut']),60); out.append(f'[{m:02d}:{ss:02d}] '+s['texte'])
if not r['segments']: out.append('(aucune parole)')
open(sys.argv[2],'w').write('\n'.join(out)+'\n')" "$D/mots.json" "$D/transcription.txt" 2>/dev/null || echo "(transcription impossible)" > "$D/transcription.txt"
else echo "(pas de son)" > "$D/transcription.txt"; fi
cat "$D/transcription.txt"
# 6. les sens complets (OUÏE + VUE) : phrases, voix, sons, plans, visages, texte à l'écran. SENS=0 pour sauter.
if [ "${SENS:-1}" = "1" ]; then
  python3 "$DIR_OUTILS/ecouter.py" "$V" --sortie "$D" 2>/dev/null | sed -n '2,3p;/^SONS/,$p' | head -25 || true
  # la lecture de texte (tesseract) peut tourner sans fin sur une image compliquée : 1 cœur, priorité basse, 150 s au plus
  OMP_THREAD_LIMIT=1 nice -n 19 timeout 150 python3 "$DIR_OUTILS/voir.py" "$V" --sortie "$D" 2>/dev/null | tail -n +1 | head -30 || true
  python3 "$DIR_OUTILS/mouvement.py" "$V" --sortie "$D" 2>/dev/null | head -16 || true
fi
[ "$GARDER" = 1 ] || { [ -f "$SRC" ] || rm -f "$V"; }
echo "Dossier : $D"
