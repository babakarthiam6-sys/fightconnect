#!/bin/bash
# brouillon animé : petites images, 1 sur 2, pour vérifier les mouvements
cd /root/travail/monstres/film
for P in ${1:-A B C D E F G}; do DOS=/root/travail/monstres/film/mouv/ SPP=4 LX=270 CPU=${CPU:-3} SUB=0 /root/outils/blender/bin/python film.py rendre $P 0 999 2; done
echo TOUT_FINI
