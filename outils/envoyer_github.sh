#!/usr/bin/env bash
# Met un ou plusieurs clips .mp4 sur la branche publique « medias-clips » du dépôt et affiche le lien public
# (raw.githubusercontent.com, accepté par Buffer). Fichier < 100 Mo. Usage : envoyer_github.sh clip.mp4[:nom.mp4] ...
set -e
OLDPWD_ABS="$(pwd)"
# VERROU (23/12) : une vidéo ne part que si elle a été contrôlée ET signée (controle.py), et pas modifiée depuis.
for a in "$@"; do s="${a%%:*}"; case "$s" in *.mp4) python3 "$(dirname "$(realpath "$0")")/controle.py" "$s" --passe || { echo "⛔ $s : pas contrôlée ou pas signée → controle.py" >&2; exit 3; };; esac; done
 DEPOT="${DEPOT:-/home/user/fightconnect}"; W="${TRAVAIL:-/root/travail}/gh_medias"
cd "$DEPOT"; git fetch -q origin medias-clips
[ -d "$W/.git" ] || [ -f "$W/.git" ] || git worktree add -f "$W" origin/medias-clips -q 2>/dev/null || true
cd "$W"; git checkout -q -B medias-clips origin/medias-clips 2>/dev/null || git reset -q --hard origin/medias-clips
mkdir -p clips; L=()
for a in "$@"; do src="${a%%:*}"; nom="${a#*:}"; [ "$nom" = "$a" ] && nom=$(basename "$src"); src="$(realpath "$OLDPWD_ABS/$src" 2>/dev/null || realpath "$src")"; cp "$src" "clips/$nom"; git add "clips/$nom"; L+=("$nom"); done
git commit -q -m "Ajoute ${L[*]}" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01PAvRycLfQTSgPnE3tpUDRo" && for i in 1 2 3 4; do git push -q origin medias-clips && break || sleep $((2**i)); done
for n in "${L[@]}"; do echo "https://raw.githubusercontent.com/babakarthiam6-sys/fightconnect/medias-clips/clips/$n"; done
