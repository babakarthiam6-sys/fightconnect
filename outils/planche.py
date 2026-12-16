#!/usr/bin/env python3
"""Planche d'images : le début puis une image par changement de plan (max N), avec l'instant écrit dessous.
Usage : planche.py <video> <sortie.jpg> [--max 12] [--colonnes 4] [--seuil 0.3]"""
import argparse, json, subprocess, re, os, tempfile
from PIL import Image, ImageDraw, ImageFont

def duree(v):
    return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v],capture_output=True,text=True).stdout.strip() or 0)

def plans(v, seuil):
    r = subprocess.run(["ffmpeg","-hide_banner","-i",v,"-vf",f"select='gt(scene\\,{seuil})',showinfo","-an","-f","null","-"],capture_output=True,text=True)
    return [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]

def faire(v, sortie, maxi=12, cols=4, seuil=0.3, instants=None):
    d = duree(v)
    if instants is None:
        t = [0.5] + plans(v, seuil)
        if len(t) < maxi:  # compléter régulièrement
            t += [d*i/(maxi-len(t)+1) for i in range(1, maxi-len(t)+1)]
        t = sorted(set(round(x,1) for x in t if x < d-0.05))
        if len(t) > maxi:
            pas = len(t)/maxi; t = [t[int(i*pas)] for i in range(maxi)]
    else:
        t = instants
    tmp = tempfile.mkdtemp(); ims = []
    for i, x in enumerate(t):
        f = os.path.join(tmp, f"{i}.jpg")
        subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",str(x),"-i",v,"-frames:v","1","-vf","scale=360:-2",f])
        if os.path.exists(f): ims.append((x, Image.open(f).convert("RGB")))
    if not ims: return []
    w, h = ims[0][1].size; bande = 34
    rows = (len(ims)+cols-1)//cols
    P = Image.new("RGB", (cols*w, rows*(h+bande)), (30,30,34))
    dr = ImageDraw.Draw(P)
    try: font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 22)
    except Exception: font = ImageFont.load_default()
    for k, (x, im) in enumerate(ims):
        c, r = k % cols, k // cols
        P.paste(im.resize((w, h)), (c*w, r*(h+bande)))
        dr.text((c*w+8, r*(h+bande)+h+5), f"{k:02d} · {x:.1f} s", fill=(235,235,235), font=font)
    P.save(sortie, quality=85)
    return [x for x, _ in ims]

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("video"); a.add_argument("sortie")
    a.add_argument("--max", type=int, default=12); a.add_argument("--colonnes", type=int, default=4); a.add_argument("--seuil", type=float, default=0.3)
    o = a.parse_args(); t = faire(o.video, o.sortie, o.max, o.colonnes, o.seuil)
    print("instants :", ", ".join(f"{x:.1f}" for x in t))
