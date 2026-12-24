#!/bin/bash
# images + son → épisode prêt (1080x1920, 30 i/s)
set -e; cd "$(dirname "$0")"; S=${1:-episode1_v1.mp4}
ffmpeg -v error -y -framerate 30 -i img/%04d.jpg -i son.wav -af "volume=-1.7dB,alimiter=limit=0.82:level=0" -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -profile:v high -movflags +faststart -c:a aac -b:a 192k -ar 48000 -shortest "$S"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$S"
