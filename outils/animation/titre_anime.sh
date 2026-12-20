#!/usr/bin/env bash
# Rend un titre animé transparent (webm VP9 + alpha) puis le pose sur un clip.
# Usage : titre_anime.sh CLIP.mp4 "TITRE" ["SOUS-TITRE"] [SORTIE.mp4]
set -e
D="$(cd "$(dirname "$0")" && pwd)"; CLIP="$(realpath "$1")"; T="$2"; S="${3:-}"; OUT="$(realpath -m "${4:-${CLIP%.mp4}_titre.mp4}")"
NAV=$(ls /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1)
P=$(python3 -c "import json,sys;print(json.dumps({'titre':sys.argv[1],'sousTitre':sys.argv[2]}))" "$T" "$S")
cd "$D" && npx remotion render src/index.ts Titre /root/travail/titre.webm --codec=vp9 --pixel-format=yuva420p --image-format=png --props="$P" ${NAV:+--browser-executable="$NAV"} --log=error
ffmpeg -loglevel error -y -i "$CLIP" -c:v libvpx-vp9 -i /root/travail/titre.webm -filter_complex "[0:v][1:v]overlay=0:0:eof_action=pass[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
echo "Clip avec titre animé : $OUT"
