#!/bin/bash
# image finale : reconstruit, calcule la carte du soleil puis l'image 1080x1920
cd /root/travail/roblox/art/valbrume; B=/root/outils/blender/bin/python
CPU=4 $B scene.py construire > f1.log 2>&1
CPU=4 $B outils_blend.py ombre $PWD/ombre > f2.log 2>&1
CPU=4 $B outils_blend.py rendre $PWD/final 1080 ${1:-22} > f3.log 2>&1
python3 -W ignore rayons.py final.exr ombre.exr final_r.exr > f4.log 2>&1
$B outils_blend.py vernis $PWD/final_r.exr $PWD/final_r.png >> f4.log 2>&1
python3 finir.py final_r.png valbrume_v1.png >> f4.log 2>&1; echo TOUT_FINI >> f4.log
