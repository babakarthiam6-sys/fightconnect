#!/usr/bin/env python3
"""Vrai montage vertical 1080x1920 à partir d'un plan JSON (outil Mbaye, 20/12).

Le son = UN morceau continu d'une source officielle (le « lit »).
L'image = des plans courts pris n'importe où dans les sources, coupés SUR LES COUPS du son.
Effets : recadrage 9:16 sur le centre du mouvement, zoom « punch » à chaque coupe,
secousse sur les coups, flash blanc, ralenti, petit étalonnage.

Plan JSON :
{
  "sortie": "x.mp4", "fps": 30,
  "son": {"src": "source.mp4", "debut": 303.35, "fin": 317.6},
  "plans": [ {"src": "source.mp4", "t": 316.25, "fin_rel": 0.87,
              "vitesse": 1.0, "flash": true, "secousse": true, "zoom": 0.12, "cx": null}, ... ]
}
fin_rel = moment (dans le montage, en s) où ce plan s'arrête. cx = centre forcé 0-1 (sinon auto).
Usage : edit.py plan.json
"""
import sys, os, json, subprocess, math, random
import numpy as np, cv2

def centre_mouvement(cap, t0, duree, vitesse):
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    prev = None; acc = None
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = max(2, int(duree * vitesse * fps))
    for _ in range(n):
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (192, 108)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            d = np.abs(g - prev)
            acc = d if acc is None else acc + d
        prev = g
    if acc is None: return 0.5
    col = acc.sum(0); col = np.convolve(col, np.ones(15) / 15, 'same')
    if col.sum() <= 0: return 0.5
    x = (col * np.arange(len(col))).sum() / col.sum() / len(col)
    return float(x)

def main():
    P = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(sys.argv[1]))
    fps = P.get("fps", 30); W, H = 1080, 1920
    son = P["son"]; total = son["fin"] - son["debut"]
    sortie = os.path.join(base, P["sortie"])
    plans = P["plans"]; caps = {}
    debut_rel = 0.0
    for p in plans:
        p["debut_rel"] = debut_rel; debut_rel = p["fin_rel"]
        src = p["src"]
        if src not in caps: caps[src] = cv2.VideoCapture(src)
        if p.get("cx") is None:
            p["cx"] = centre_mouvement(caps[src], p["t"], p["fin_rel"] - p["debut_rel"], p.get("vitesse", 1.0))
    plans[-1]["fin_rel"] = total
    # Coupe EXACTE de chaque plan avec ffmpeg (OpenCV se cale mal après un saut)
    tmpd = sortie + "_plans"; os.makedirs(tmpd, exist_ok=True)
    for k, p in enumerate(plans):
        d = (p["fin_rel"] - p["debut_rel"]) * p.get("vitesse", 1.0) + 0.15
        f = os.path.join(tmpd, f"p{k:02d}.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(p["t"]), "-t", f"{d:.3f}", "-i", p["src"],
                        "-an", "-vf", "scale=-2:1080", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", f], check=True)
        p["fichier"] = f
    tmpv = sortie + ".video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "17",
                           "-preset", "medium", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    rnd = random.Random(7)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    vig = np.clip(vig, 0.6, 1)[..., None].astype(np.float32)
    nframes = int(round(total * fps)); i_plan = 0; journal = []
    cur = None; src_t = None
    for k in range(nframes):
        t = k / fps
        while i_plan < len(plans) - 1 and t >= plans[i_plan]["fin_rel"]:
            i_plan += 1
        p = plans[i_plan]
        tl = t - p["debut_rel"]
        want = tl * p.get("vitesse", 1.0)
        if cur is not p:
            cap = cv2.VideoCapture(p["fichier"]); sfps = cap.get(cv2.CAP_PROP_FPS) or 30
            cur = p; nlu = 0
            journal.append((round(p["debut_rel"], 2), p["t"], round(p["cx"], 2)))
        frame = None
        while nlu / sfps <= want:
            ok, f = cap.read()
            if not ok: break
            frame = f; nlu += 1
        if frame is None: frame = last
        last = frame
        h, w = frame.shape[:2]
        z = 1 + p.get("zoom", 0.10) * math.exp(-tl / 0.14)
        ch = h / z; cw = ch * 9 / 16
        cx = p["cx"] * w
        dx = dy = 0
        if p.get("secousse"):
            a = 18 * math.exp(-tl / 0.12)
            dx = rnd.uniform(-a, a); dy = rnd.uniform(-a, a)
        x0 = min(max(cx - cw / 2 + dx, 0), w - cw); y0 = min(max((h - ch) / 2 + dy, 0), h - ch)
        M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
        img = cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        img = img.astype(np.float32)
        img = (img - 128) * 1.10 + 128 + 4  # contraste
        img = img * vig
        if p.get("flash"):
            fa = math.exp(-tl / 0.05)
            if fa > 0.03: img = img * (1 - fa) + 255 * fa
        ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmpv, "-ss", str(son["debut"]), "-t", str(total),
                    "-i", son["src"], "-map", "0:v", "-map", "1:a", "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.02", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", sortie], check=True)
    os.remove(tmpv)
    import shutil; shutil.rmtree(tmpd, ignore_errors=True)
    print("Montage :", sortie, f"({total:.2f} s, {len(plans)} plans)")
    for j in journal: print("  à", j[0], "s ← source", j[1], "s · centre", j[2])

if __name__ == "__main__":
    import file_lourde  # noqa  (file d'attente des outils lourds)
    file_lourde.attendre(os.path.basename(__file__))
    main()
