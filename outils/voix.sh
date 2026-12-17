#!/usr/bin/env bash
# Texte → voix (sur la machine, gratuit, Piper). Usage : voix.sh "texte" sortie.mp3 [fr|es]
set -e
L="${3:-fr}"; M=/root/outils/modeles/piper; case "$L" in es) V=es_ES-davefx-medium;; *) V=fr_FR-siwis-medium;; esac
[ -f "$M/$V.onnx" ] || { mkdir -p "$M"; l=${V%%-*}; for x in onnx onnx.json; do curl -s -L -o "$M/$V.$x" "https://huggingface.co/rhasspy/piper-voices/resolve/main/${l%%_*}/$l/$(echo $V|cut -d- -f2)/medium/$V.$x"; done; }
echo "$1" | python3 -m piper -m "$M/$V.onnx" -f /root/travail/voix_tmp.wav >/dev/null 2>&1
ffmpeg -loglevel error -y -i /root/travail/voix_tmp.wav -af loudnorm=I=-16 -b:a 128k "$2" && echo "Voix : $2"
