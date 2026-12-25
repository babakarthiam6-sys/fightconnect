#!/bin/bash
# Releve public du profil TikTok @glsn2bz (sans compte ni cookies). Historique : /root/travail/stats/vues_tiktok.csv
N=${1:-20}; CSV=/root/travail/stats/vues_tiktok.csv; T=$(date -u +%FT%H:%MZ)
[ -f $CSV ] || echo "releve_utc|publie_ts|vues|jaime|commentaires|id|titre" > $CSV
OUT=$(cd /tmp && timeout 100 yt-dlp --impersonate chrome --flat-playlist -I 1:$N --print "%(timestamp)s|%(view_count)s|%(like_count)s|%(comment_count)s|%(id)s|%(title).60s" "https://www.tiktok.com/@glsn2bz" 2>/dev/null | grep -E '^[0-9]+\|')
[ -z "$OUT" ] && { echo "ECHEC : profil illisible"; exit 1; }
echo "$OUT" | sed "s/^/$T|/" | tee -a $CSV
