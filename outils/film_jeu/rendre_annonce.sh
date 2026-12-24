#!/bin/bash
# calcul final, UN seul Blender à la fois (deux en même temps = 3x plus lent). Plans lents : 1 image sur 2, l'autre est fabriquée par flux.py. Reprend où il s'était arrêté.
cd /root/travail/monstres/film
export SPP=6 LX=540 CPU=4
B=/root/outils/blender/bin/python
r(){ $B annonce.py rendre "$@" || echo "ERREUR $*"; }
r N 0 42 2; r N 41 42
r K 0 58
r R 0 22 2; r R 22 34; r R 34 98 2; r R 97 98
r V 0 64 2; r V 63 64
r C 8 71
r D 0 37
echo "TOUT CALCULE"
