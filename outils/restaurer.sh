#!/usr/bin/env bash
# Réinstalle les outils de clips sur une machine neuve (à lancer depuis le dépôt) :
#   git fetch origin medias-clips && git show origin/medias-clips:outils/restaurer.sh | bash
set -e
DEPOT="${DEPOT:-/home/user/fightconnect}"; cd "$DEPOT"; git fetch -q origin medias-clips
mkdir -p /root/outils /root/travail/untrusted /root/.claude/skills
for f in $(git ls-tree --name-only origin/medias-clips outils/); do git show "origin/medias-clips:$f" > "/root/$f"; done
chmod +x /root/outils/*.sh /root/outils/*.py
for s in regarder-videos faire-clips; do mkdir -p /root/.claude/skills/$s; cp /root/outils/SKILL_$s.md /root/.claude/skills/$s/SKILL.md; done
pip3 install -q --upgrade "yt-dlp[default,curl-cffi]" faster-whisper "opencv-python-headless<5" 2>&1 | grep -v -i warning || true
echo "Outils restaurés dans /root/outils ; skills regarder-videos et faire-clips installés."
