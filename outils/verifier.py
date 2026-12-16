#!/usr/bin/env python3
"""Vérifie un clip AVANT envoi : format, durée, poids, volume, silences, écran noir, image figée,
paroles comparées au texte voulu, et planche de 24 images à regarder soi-même.
Usage : verifier.py CLIP [--texte texte.txt] [--max 60]"""
import argparse, json, os, re, subprocess, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcrire import transcrire
from couper import norm
import planche

def ff(args): return subprocess.run(["ffmpeg","-hide_banner","-nostats"]+args, capture_output=True, text=True).stderr

def main():
    a = argparse.ArgumentParser(); a.add_argument("clip"); a.add_argument("--texte"); a.add_argument("--max", type=float, default=60)
    o = a.parse_args(); c = o.clip; R = []; grave = False
    pr = json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",c],capture_output=True,text=True).stdout)
    v = [s for s in pr["streams"] if s["codec_type"]=="video"][0]; au = [s for s in pr["streams"] if s["codec_type"]=="audio"]
    d = float(pr["format"]["duration"]); mo = os.path.getsize(c)/1e6
    fps = eval(v.get("r_frame_rate","30/1"))
    ok = v["width"]==1080 and v["height"]==1920 and v["codec_name"]=="h264" and v.get("pix_fmt")=="yuv420p"
    R.append(("✅" if ok else "❌", f"Format — {v['width']}x{v['height']}, {fps:.0f} im/s, {v['codec_name']} {v.get('pix_fmt')}, {d:.1f} s, {mo:.1f} Mo")); grave |= not ok
    R.append(("✅" if au else "❌", "Piste son — " + (f"{au[0]['codec_name']} {au[0]['sample_rate']} Hz" if au else "aucune"))); grave |= not au
    R.append(("✅" if 5 <= d <= o.max else "⚠️", f"Durée — {d:.1f} s (max {o.max:.0f} s)"))
    R.append(("✅" if mo < 80 else "⚠️", f"Poids — {mo:.1f} Mo"))
    e = ff(["-i",c,"-af","ebur128=peak=true","-f","null","-"])
    I = re.findall(r"I:\s+(-?[0-9.]+) LUFS", e); P = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", e)
    if I:
        li, pk = float(I[-1]), float(P[-1]) if P else 0
        R.append(("✅" if -16 <= li <= -12 and pk <= -1 else "⚠️", f"Volume — {li:.1f} LUFS (cible -14), crête {pk:.1f} dB (≤ -1)"))
    s = ff(["-i",c,"-af","silencedetect=n=-45dB:d=2","-f","null","-"])
    n = len(re.findall("silence_start", s)); R.append(("✅" if n == 0 else "⚠️", f"Silences — {n} trou(s) de plus de 2 s"))
    b = ff(["-i",c,"-vf","blackdetect=d=1:pix_th=0.06","-an","-f","null","-"])
    bl = [float(x) for x in re.findall(r"black_start:([0-9.]+)", b) if float(x) < d-1.5]
    R.append(("✅" if not bl else "⚠️", "Écran noir — " + ("aucun de plus d'1 s (hors fin)" if not bl else f"à {', '.join(f'{x:.1f}' for x in bl)} s")))
    f = ff(["-i",c,"-vf","freezedetect=n=0.003:d=2","-an","-f","null","-"])
    fr = re.findall(r"freeze_start: ([0-9.]+)", f)
    R.append(("✅" if not fr else "⚠️", "Image figée — " + ("l'image bouge tout le temps" if not fr else f"figée à {', '.join(fr)} s")))
    if au:
        r = transcrire(c, "small", "fr")
        ent = [m["mot"] for m in r["mots"]]
        if o.texte and os.path.exists(o.texte):
            A = norm(" ".join(ent)); B = norm(open(o.texte).read())
            ratio = difflib.SequenceMatcher(None, A, B, autojunk=False).ratio()
            R.append(("✅" if ratio >= 0.85 else "⚠️", f"Paroles — {ratio*100:.0f} % identiques au texte voulu ({len(ent)} mots entendus)"))
        else:
            R.append(("✅", f"Paroles — {len(ent)} mots entendus"))
        R.append(("ℹ️", "Fin entendue : « … " + " ".join(ent[-6:]) + " »"))
    pl = os.path.splitext(c)[0] + "_planche.jpg"
    planche.faire(c, pl, maxi=24, cols=6, instants=[round(d*i/24+0.2,1) for i in range(24)])
    R.append(("👀", f"Planche à regarder — {pl}"))
    txt = "\n".join(f"{x} {y}" for x, y in R) + ("\n\n❌ NE PAS ENVOYER." if grave else "\n\nRien de grave.")
    open(os.path.splitext(c)[0] + "_verification.txt", "w").write(txt); print(txt)

if __name__ == "__main__": main()
