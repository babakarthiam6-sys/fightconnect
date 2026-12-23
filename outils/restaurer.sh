#!/usr/bin/env bash
# Réinstalle les outils de clips sur une machine neuve (à lancer depuis le dépôt) :
#   git fetch origin medias-clips && git show origin/medias-clips:outils/restaurer.sh | bash
set -e
DEPOT="${DEPOT:-/home/user/fightconnect}"; cd "$DEPOT"; git fetch -q origin medias-clips
mkdir -p /root/outils /root/travail/untrusted /root/.claude/skills
for f in $(git ls-tree -r --name-only origin/medias-clips outils/); do mkdir -p "/root/$(dirname "$f")"; git show "origin/medias-clips:$f" > "/root/$f"; done
chmod +x /root/outils/*.sh /root/outils/*.py
for s in regarder-videos faire-clips; do mkdir -p /root/.claude/skills/$s; cp /root/outils/SKILL_$s.md /root/.claude/skills/$s/SKILL.md; done
pip3 install -q --upgrade "yt-dlp[default,curl-cffi]" faster-whisper "opencv-python-headless<5" 2>&1 | grep -v -i warning || true
# animations : Remotion, Motion Canvas, Lottie, anime.js, Motion, Konva, two.js, gifenc, shifty, lume, TweenJS, ola (+ UI Moments) et Manim
(cd /root/outils/animation && npm install --no-fund --no-audit >/dev/null 2>&1 && echo "animations npm : ok")
[ -d /root/outils/animation/depots/ui-moments ] || git clone -q --depth 1 https://github.com/guanmo-ai/ui-moments.git /root/outils/animation/depots/ui-moments 2>/dev/null || true
(apt-get install -y -q libcairo2-dev libpango1.0-dev pkg-config >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q libcairo2-dev libpango1.0-dev pkg-config >/dev/null 2>&1)) || true
python3 -c "import manim" 2>/dev/null || { pip3 install -q --ignore-installed wheel setuptools >/dev/null 2>&1; pip3 install -q manim >/dev/null 2>&1; }
# capacités en plus (17/12) : lecture de texte dans les images (OCR fr/es), voix (Piper fr/es), détourage d'image (rembg)
(apt-get install -y -q tesseract-ocr tesseract-ocr-fra tesseract-ocr-spa >/dev/null 2>&1) || true
pip3 install -q piper-tts "rembg[cpu]" >/dev/null 2>&1 || true
echo "Outils restaurés dans /root/outils ; skills regarder-videos et faire-clips installés."
# détecteur de visages MTCNN (poids inclus dans le paquet, re-sauvés au format récent de torch)
pip3 install -q --no-deps facenet-pytorch torchvision || true
python3 - <<'P' || true
import torch, glob, os, facenet_pytorch
for f in glob.glob(os.path.join(os.path.dirname(facenet_pytorch.__file__), "data", "*.pt")):
    try: torch.load(f)
    except Exception:
        sd = torch.load(f, weights_only=False)
        if isinstance(sd, dict): torch.save(sd, f)
P
# OUÏE (ecouter.py) : sons AudioSet (AST) + empreinte de voix (WavLM) ; les modèles se téléchargent au 1er usage
pip3 install -q transformers scikit-learn soundfile || true
# voix grave gratuite (voix_grave.py) : Kokoro, licence Apache 2.0
pip3 install -q kokoro-onnx soundfile >/dev/null 2>&1 || true; mkdir -p /root/outils/modeles/kokoro
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s /root/outils/modeles/kokoro/$f ] || curl -sL -o /root/outils/modeles/kokoro/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f || true; done
# Blender (moteur 3D, sans fenêtre) : /root/outils/blender/bin/python script.py
[ -x /root/outils/blender/bin/python ] || { python3 -m venv /root/outils/blender && /root/outils/blender/bin/pip install -q bpy==5.3.1 >/dev/null 2>&1 || true; }
