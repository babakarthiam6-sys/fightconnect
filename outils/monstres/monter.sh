#!/bin/bash
# bash monter.sh SORTIE.mp4 : images + son, niveau -14 LUFS
set -e;cd "$(dirname "$0")";ffmpeg -v error -y -framerate 30 -i img/%05d.jpg -i son_brut.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -color_range tv -vf "scale=in_range=full:out_range=tv" -c:a aac -b:a 192k -movflags +faststart -shortest "$1";ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
