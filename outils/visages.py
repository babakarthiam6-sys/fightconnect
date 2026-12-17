#!/usr/bin/env python3
"""Détecteur de visages robuste (MTCNN, marche dans les scènes sombres) + repli « sujet éclairé ».
visages(src, t) -> liste de (cx_relatif, aire_relative, proba) ; sujet_eclaire(src, t) -> cx relatif."""
import subprocess, numpy as np
_m = None
def _mtcnn():
    global _m
    if _m is None:
        from facenet_pytorch import MTCNN
        _m = MTCNN(keep_all=True, device="cpu", min_face_size=24, thresholds=[0.6,0.7,0.8])
    return _m
def image(src, t, w=640):
    raw = subprocess.run(["ffmpeg","-loglevel","error","-ss",f"{t:.3f}","-i",src,"-frames:v","1","-vf",f"scale={w}:-2","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    if not raw: return None
    h = len(raw)//(w*3); return np.frombuffer(raw,np.uint8)[:w*h*3].reshape(h,w,3)
def eclaircir(img):
    m = img.mean()
    if m >= 70: return img
    g = np.clip(70/max(m,4), 1, 6)   # remonte les scènes sombres pour que le détecteur voie
    return np.clip(img.astype(np.float32)*g, 0, 255).astype(np.uint8)
def visages(src, t):
    img = image(src, t)
    if img is None: return []
    h, w = img.shape[:2]; res = []
    for im in (img, eclaircir(img)) if img.mean() < 70 else (img,):
        b, p = _mtcnn().detect(im)
        if b is not None:
            for (x1,y1,x2,y2), pr in zip(b, p):
                if pr >= 0.9: res.append(((x1+x2)/2/w, (x2-x1)*(y2-y1)/(w*h), float(pr)))
        if res: break
    return res
def sujet_eclaire(src, t):
    img = image(src, t, 320)
    if img is None: return 0.5
    y = img.mean(axis=2); y = np.where(y > np.percentile(y, 85), y, 0)
    col = y.sum(axis=0)
    return float((col*np.arange(len(col))).sum()/max(col.sum(),1)/len(col)) if col.sum() else 0.5
