#!/usr/bin/env python3
"""LA VUE. Regarde une vidéo plan par plan, sur la machine.
Pour chaque plan : début/fin, visages (nombre, position, taille), luminosité, quantité de mouvement (action ou calme),
rouge suspect (sang possible → à flouter), texte écrit à l'écran (OCR), cadre 9:16 conseillé.
Sortie : vue.txt (lisible), vue.json, vue.jpg (une vignette annotée par plan : cadre 9:16 en jaune, visages en vert).
Usage : voir.py SOURCE [--debut A --fin B] [--sortie DIR] [--sans-texte]"""
import argparse, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from visages import visages, image
from couper import plans

def probe(v):
    r = json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height,codec_type:format=duration","-of","json",v],capture_output=True,text=True).stdout)
    s = [x for x in r["streams"] if x.get("codec_type") == "video"][0]; return s["width"], s["height"], float(r["format"]["duration"])

def mouvement(src, t0, t1):
    """Différence moyenne entre images (0 = figé, > 12 = action)."""
    n = max(2, min(6, int((t1-t0)/0.25)))
    ims = [image(src, t0 + (t1-t0)*k/(n), 160) for k in range(n)]
    ims = [i.astype(np.float32).mean(axis=2) for i in ims if i is not None]
    if len(ims) < 2: return 0.0
    return float(np.mean([np.abs(ims[k+1]-ims[k]).mean() for k in range(len(ims)-1)]))

def rouge(img):
    r, g, b = [img[..., k].astype(np.int16) for k in range(3)]
    m = (r > 110) & (r > 1.8*g) & (r > 1.8*b)
    return float(m.mean())

def texte(src, t):
    img = image(src, t, 1280)
    if img is None: return ""
    from PIL import Image
    import tempfile
    f = tempfile.mktemp(suffix=".png"); Image.fromarray(img).save(f)
    r = subprocess.run(["tesseract", f, "-", "-l", "fra+eng+spa", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
    os.remove(f); mots = []
    for l in r.splitlines()[1:]:
        c = l.split("\t")
        if len(c) == 12 and c[11].strip() and float(c[10]) >= 75 and len(c[11].strip()) >= 3 and any(ch.isalpha() for ch in c[11]):
            mots.append(c[11].strip())
    return " ".join(mots)

def fmt(t): return f"{int(t//60):02d}:{t%60:05.2f}"

def main():
    import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import file_lourde; file_lourde.attendre(_o.path.basename(__file__))
    p = argparse.ArgumentParser(); p.add_argument("source"); p.add_argument("--debut", type=float, default=0.0); p.add_argument("--fin", type=float, default=None)
    p.add_argument("--sortie", default=None); p.add_argument("--sans-texte", action="store_true")
    o = p.parse_args(); iw, ih, dur = probe(o.source); a = o.debut; b = o.fin or dur
    out = o.sortie or os.path.dirname(os.path.abspath(o.source))
    cuts = [a + c for c in plans(o.source, a, b)] + [b]
    cw = ih*9/16/iw; res = []; vign = []
    from PIL import Image, ImageDraw
    for i in range(len(cuts)-1):
        t0, t1 = cuts[i], cuts[i+1]; tm = (t0+t1)/2
        img = image(o.source, tm, 640)
        if img is None: continue
        v = visages(o.source, tm)
        mv = mouvement(o.source, t0+0.05, t1-0.05) if t1-t0 > 0.3 else 0.0
        lum = float(img.mean()); rg = rouge(img)
        tx = "" if o.sans_texte else texte(o.source, tm)
        if v:
            v.sort(key=lambda z: -z[1]); cx = v[0][0]
        else: cx = 0.5
        x0 = min(max(cx - cw/2, 0), 1-cw)
        genre = "action" if mv > 12 else ("dialogue" if v and mv < 6 else "plan large / ambiance" if not v else "mouvement")
        d = {"debut": round(t0, 2), "fin": round(t1, 2), "visages": [{"x": round(c, 2), "taille": round(s, 3)} for c, s, _ in v],
             "mouvement": round(mv, 1), "lumiere": round(lum), "rouge": round(rg, 3), "texte": tx, "genre": genre, "cadre_x": round(x0, 2)}
        if rg > 0.02: d["alerte"] = "rouge vif : sang possible → vérifier / flouter"
        if lum < 25: d["sombre"] = True
        res.append(d)
        im = Image.fromarray(img); dr = ImageDraw.Draw(im); h = img.shape[0]
        dr.rectangle([x0*640, 0, (x0+cw)*640, h-1], outline=(255, 212, 0), width=4)
        for c, s, _ in v:
            w = (s*640*h)**0.5; dr.rectangle([c*640-w/2, h*0.2, c*640+w/2, h*0.2+w], outline=(0, 230, 90), width=3)
        lab = f"{fmt(t0)} {genre} mv{mv:.0f}" + (" ROUGE" if rg > 0.02 else "") + (" TXT" if tx else "")
        dr.rectangle([0, h-28, 640, h], fill=(0, 0, 0)); dr.text((6, h-24), lab, fill=(255, 255, 255))
        vign.append(im)
    if vign:
        cols = 4; W, H = vign[0].size; rows = (len(vign)+cols-1)//cols
        pl = Image.new("RGB", (cols*W, rows*H), (20, 20, 20))
        for k, im in enumerate(vign): pl.paste(im.resize((W, H)), ((k % cols)*W, (k//cols)*H))
        pl.thumbnail((2400, 2400)); pl.save(os.path.join(out, "vue.jpg"), quality=85)
    json.dump({"source": o.source, "plans": res}, open(os.path.join(out, "vue.json"), "w"), ensure_ascii=False, indent=1)
    L = [f"VUE — {os.path.basename(o.source)} [{fmt(a)} → {fmt(b)}] · {len(res)} plans · {iw}x{ih}"]
    for d in res:
        vz = ", ".join(f"{z['x']:.0%}" for z in d["visages"]) or "aucun"
        L.append(f"  [{fmt(d['debut'])} → {fmt(d['fin'])}] {d['genre']:22s} visages: {vz:18s} mouvement {d['mouvement']:4.1f} lumière {d['lumiere']:3d}"
                 + (f"  ⚠️ {d['alerte']}" if "alerte" in d else "") + (f"  texte: « {d['texte'][:60]} »" if d["texte"] else ""))
    L.append(f"Planche annotée : {os.path.join(out, 'vue.jpg')} (cadre 9:16 en jaune, visages en vert)")
    txt = "\n".join(L); open(os.path.join(out, "vue.txt"), "w").write(txt + "\n"); print(txt)

if __name__ == "__main__": main()
