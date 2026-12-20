#!/usr/bin/env bash
# Met un ou plusieurs clips .mp4 sur la branche publique « medias-clips » du dépôt et affiche le lien public
# (raw.githubusercontent.com, accepté par Buffer). Fichier < 100 Mo. Usage : envoyer_github.sh clip.mp4[:nom.mp4] ...
set -e
OLDPWD_ABS="$(pwd)"; DEPOT="${DEPOT:-/home/user/fightconnect}"; W="${TRAVAIL:-/root/travail}/gh_medias"
cd "$DEPOT"; git fetch -q origin medias-clips
[ -d "$W/.git" ] || [ -f "$W/.git" ] || git worktree add -f "$W" origin/medias-clips -q 2>/dev/null || true
cd "$W"; git checkout -q -B medias-clips origin/medias-clips 2>/dev/null || git reset -q --hard origin/medias-clips
mkdir -p clips; L=()
for a in "$@"; do src="${a%%:*}"; nom="${a#*:}"; [ "$nom" = "$a" ] && nom=$(basename "$src"); src="$(realpath "$OLDPWD_ABS/$src" 2>/dev/null || realpath "$src")"; cp "$src" "clips/$nom"; git add "clips/$nom"; L+=("$nom"); done
git commit -q -m "Ajoute ${L[*]}" && for i in 1 2 3 4; do git push -q origin medias-clips && break || sleep $((2**i)); done
for n in "${L[@]}"; do echo "https://raw.githubusercontent.com/babakarthiam6-sys/fightconnect/medias-clips/clips/$n"; done
