#!/usr/bin/env python3
"""MOUVEMENT : voir une vidéo « en marche », pas en photos isolées.

Pour chaque plan (coupes détectées), sort :
  - une bande de 8 images très rapprochées (toutes les ~0,12 s), à lire de gauche à droite
    comme un flip-book : on voit le geste, pas une photo ;
  - une image « fantôme » (les 8 images superposées) + carte du mouvement en couleur ;
  - la caméra : fixe / panoramique gauche-droite / haut-bas / zoom avant-arrière (flux optique) ;
  - le rythme : durée du plan, vitesse du mouvement, moment du pic.
Sortie : DOSSIER/mouvement/plan_NN.jpg + mouvement.txt (résumé).

Usage : mouvement.py VIDEO [--sortie DOSSIER] [--max-plans 14] [--images 8] [--pas 0.12]
"""
import argparse, os, subprocess, json
import cv2
import numpy as np


def zone_active(cap, fps, dur, n=40):
    """Rectangle où l'image change (ignore bandeaux et fonds fixes)."""
    ims = []
    for k in range(n):
        im = lire(cap, dur * (k + 0.5) / n, fps)
        if im is not None:
            ims.append(cv2.cvtColor(cv2.resize(im, (160, int(160 * im.shape[0] / im.shape[1]))), cv2.COLOR_BGR2GRAY))
    if len(ims) < 3:
        return None
    sd = np.std(np.stack(ims).astype(np.float32), axis=0)
    m = sd > max(12, np.percentile(sd, 60))
    rows, cols = np.where(m.any(axis=1))[0], np.where(m.any(axis=0))[0]
    if len(rows) < 5 or len(cols) < 5:
        return None
    h, w = sd.shape
    return rows[0] / h, rows[-1] / h, cols[0] / w, cols[-1] / w


def coupes(cap, fps, dur, zone, pas=0.2):
    """Changements de plan mesurés seulement dans la zone active."""
    y0, y1, x0, x1 = zone or (0, 1, 0, 1)
    prev, diffs, ts = None, [], []
    t = 0.0
    while t < dur:
        im = lire(cap, t, fps)
        if im is None:
            break
        H, W = im.shape[:2]
        c = im[int(y0 * H):int(y1 * H) + 1, int(x0 * W):int(x1 * W) + 1]
        c = cv2.cvtColor(cv2.resize(c, (96, 54)), cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([c], [0, 1], None, [16, 8], [0, 180, 0, 256])
        cv2.normalize(hist, hist)
        if prev is not None:
            diffs.append(cv2.compareHist(prev, hist, cv2.HISTCMP_BHATTACHARYYA))
            ts.append(t)
        prev = hist
        t += pas
    if not diffs:
        return []
    d = np.array(diffs)
    seuil = max(0.25, float(np.median(d) + 4 * np.std(d)))
    out = []
    for t, v in zip(ts, d):
        if v > seuil and (not out or t - out[-1] > 0.4):
            out.append(t)
    return out


def lire(cap, t, fps):
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
    ok, im = cap.read()
    return im if ok else None


def camera(a, b):
    """Mouvement de caméra entre deux images (flux optique moyen + divergence)."""
    ga = cv2.cvtColor(cv2.resize(a, (320, int(320 * a.shape[0] / a.shape[1]))), cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(cv2.resize(b, (320, int(320 * b.shape[0] / b.shape[1]))), cv2.COLOR_BGR2GRAY)
    f = cv2.calcOpticalFlowFarneback(ga, gb, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    h, w = ga.shape
    dx, dy = float(np.median(f[..., 0])), float(np.median(f[..., 1]))
    yy, xx = np.mgrid[0:h, 0:w]
    rx, ry = xx - w / 2, yy - h / 2
    norm = np.sqrt(rx ** 2 + ry ** 2) + 1e-6
    div = float(np.mean((f[..., 0] * rx + f[..., 1] * ry) / norm))
    mag = float(np.mean(np.linalg.norm(f, axis=2)))
    return dx, dy, div, mag, f


def nom_camera(dx, dy, div, mag):
    if mag < 0.25:
        return "caméra fixe, image calme"
    parts = []
    if div > 0.35:
        parts.append("zoom avant / on avance")
    elif div < -0.35:
        parts.append("zoom arrière / on recule")
    if abs(dx) > 0.6:
        parts.append("panoramique vers la " + ("gauche" if dx > 0 else "droite"))
    if abs(dy) > 0.6:
        parts.append("mouvement vers le " + ("haut" if dy > 0 else "bas"))
    if not parts:
        parts.append("caméra fixe, ça bouge DANS l'image (personnage, objet)")
    return " + ".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--sortie", default=None)
    ap.add_argument("--max-plans", type=int, default=14)
    ap.add_argument("--images", type=int, default=8)
    ap.add_argument("--pas", type=float, default=0.12)
    a = ap.parse_args()

    out = os.path.join(a.sortie or os.path.dirname(os.path.abspath(a.video)), "mouvement")
    os.makedirs(out, exist_ok=True)
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
    zone = zone_active(cap, fps, dur)
    bords = [0.0] + [t for t in coupes(cap, fps, dur, zone) if t > 0.3] + [dur]
    plans = [(s, e) for s, e in zip(bords, bords[1:]) if e - s > 0.2]
    # trop de plans : garder les plus longs, dans l'ordre
    if len(plans) > a.max_plans:
        garde = sorted(sorted(plans, key=lambda p: p[1] - p[0], reverse=True)[:a.max_plans])
        plans = garde

    lignes = [f"MOUVEMENT — {os.path.basename(a.video)} · {dur:.1f} s · {len(bords) - 1} plans "
              f"(1 coupe toutes les {dur / max(1, len(bords) - 1):.1f} s)"]
    for i, (s, e) in enumerate(plans):
        long = e - s
        pas = min(a.pas, long / (a.images + 1))
        milieu = s + long / 2
        t0 = max(s, milieu - pas * a.images / 2)
        ts = [t0 + k * pas for k in range(a.images)]
        def rogner(x):
            if zone is None:
                return x
            H0, W0 = x.shape[:2]
            y0, y1, x0, x1 = zone
            return x[int(y0 * H0):int(y1 * H0) + 1, int(x0 * W0):int(x1 * W0) + 1]
        def rangee(temps, H=260):
            r, t_ok = [], []
            for t in temps:
                x = lire(cap, t, fps)
                if x is None:
                    continue
                x = rogner(x)
                x = cv2.resize(x, (int(H * x.shape[1] / x.shape[0]), H))
                cv2.putText(x, f"{t:.2f}s", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 3)
                cv2.putText(x, f"{t:.2f}s", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                r.append(x)
                t_ok.append(t)
            return r, t_ok
        brut = [lire(cap, t, fps) for t in ts]
        brut = [rogner(x) for x in brut if x is not None]
        if len(brut) < 2:
            continue
        geste, _ = rangee(ts)
        plan_ts = [s + long * (k + 0.5) / a.images for k in range(a.images)]
        entier, _ = rangee(plan_ts)
        H = 260
        def titre(img, txt):
            bandeau = np.full((30, img.shape[1], 3), 25, np.uint8)
            cv2.putText(bandeau, txt, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            return np.vstack([bandeau, img])
        bande = titre(np.hstack(geste), f"GESTE : 8 images en {pas * (len(geste) - 1):.2f} s (flip-book)")
        bande2 = titre(np.hstack(entier), f"PLAN ENTIER : {long:.1f} s du debut a la fin")
        W = max(bande.shape[1], bande2.shape[1])
        pad = lambda im: np.hstack([im, np.full((im.shape[0], W - im.shape[1], 3), 25, np.uint8)]) if im.shape[1] < W else im[:, :W]
        petit = [cv2.resize(x, (int(H * x.shape[1] / x.shape[0]), H)) for x in brut]
        fant = np.mean(np.stack([p.astype(np.float32) for p in petit]), axis=0).astype(np.uint8)
        dx, dy, div, mag, f = camera(brut[0], brut[-1])
        m = np.linalg.norm(f, axis=2)
        m = cv2.resize((np.clip(m / (m.max() + 1e-6), 0, 1) * 255).astype(np.uint8), (fant.shape[1], H))
        carte = cv2.addWeighted(fant, 0.55, cv2.applyColorMap(m, cv2.COLORMAP_JET), 0.45, 0)
        ys, xs = np.unravel_index(np.argmax(cv2.GaussianBlur(m, (31, 31), 0)), m.shape)
        zone_txt = ["en haut", "au milieu", "en bas"][min(2, ys * 3 // H)] + " " + \
               ["a gauche", "au centre", "a droite"][min(2, xs * 3 // m.shape[1])]
        bas = titre(np.hstack([fant, carte]), "superpose | rouge = ce qui bouge")
        bande, bande2, bas = pad(bande), pad(bande2), pad(bas)
        zone = zone
        img = np.vstack([bande, bande2, bas])
        chemin = os.path.join(out, f"plan_{i + 1:02d}.jpg")
        cv2.imwrite(chemin, img, [cv2.IMWRITE_JPEG_QUALITY, 82])
        vitesse = "rapide" if mag > 3 else "moyen" if mag > 1 else "lent"
        lignes.append(f"  Plan {i + 1:02d} [{s:6.2f} → {e:6.2f}] {long:4.1f} s · {nom_camera(dx, dy, div, mag)} · "
                      f"mouvement {vitesse} ({mag:.1f}) surtout {zone_txt} · {chemin}")
    lignes.append("Lire chaque plan_NN.jpg de gauche à droite (flip-book), puis la carte : rouge = ce qui bouge.")
    open(os.path.join(out, "mouvement.txt"), "w").write("\n".join(lignes) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
