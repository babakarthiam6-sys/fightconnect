#!/usr/bin/env python3
"""MOUVEMENT : voir une vidéo « en marche », comme un œil humain.

Passe 1 : CHAQUE image de la vidéo est analysée (30 images/s → 10 800 pour 6 min) :
  coupe de plan, quantité de mouvement, direction de la caméra (flux optique), luminosité.
Passe 2 : lecture continue (pas de sauts), on garde les images utiles pour les planches.

Sorties dans DOSSIER/mouvement/ :
  - frise.jpg      : la vidéo entière sur une ligne de temps (courbe du mouvement de chaque
                     image, coupes en rouge, pics = moments forts) + 1 vignette par seconde ;
  - plan_NN.jpg    : pour chaque plan, GESTE = 16 images à 10 images/s (flip-book),
                     PLAN ENTIER = 8 images du début à la fin, carte du mouvement ;
  - pics.jpg       : les 12 moments où ça bouge le plus, chacun en 6 images d'affilée ;
  - mouvement.txt  : résumé lisible (plans, caméra, rythme, pics).

Usage : mouvement.py VIDEO [--sortie DOSSIER] [--max-plans 14] [--geste 16] [--ips 10]
"""
import argparse, os
import cv2
import numpy as np

PW = 160  # largeur d'analyse


def petit(im):
    return cv2.resize(im, (PW, max(2, int(PW * im.shape[0] / im.shape[1]))), interpolation=cv2.INTER_AREA)


def passe1(chemin):
    """Analyse chaque image."""
    cap = cv2.VideoCapture(chemin)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    hist, mag, dx, dy, div, lum, echant = [], [], [], [], [], [], []
    prev, grille_r = None, None
    i = 0
    while True:
        ok, im = cap.read()
        if not ok:
            break
        p = petit(im)
        g = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(p, cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256])
        cv2.normalize(h, h)
        hist.append(h)
        lum.append(float(g.mean()))
        if prev is not None and prev.shape == g.shape:
            f = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 2, 11, 2, 5, 1.1, 0)
            if grille_r is None:
                H, W = g.shape
                yy, xx = np.mgrid[0:H, 0:W]
                rx, ry = xx - W / 2, yy - H / 2
                nr = np.sqrt(rx ** 2 + ry ** 2) + 1e-6
                grille_r = (rx / nr, ry / nr)
            mag.append(float(np.mean(np.linalg.norm(f, axis=2))))
            dx.append(float(np.median(f[..., 0])))
            dy.append(float(np.median(f[..., 1])))
            div.append(float(np.mean(f[..., 0] * grille_r[0] + f[..., 1] * grille_r[1])))
        else:
            mag.append(0.0); dx.append(0.0); dy.append(0.0); div.append(0.0)
        if i % max(1, int(fps)) == 0:
            echant.append(g)
        prev = g
        i += 1
    cap.release()
    return fps, i, hist, np.array(mag), np.array(dx), np.array(dy), np.array(div), np.array(lum), echant


def zone_active(echant):
    if len(echant) < 3:
        return None
    sd = np.std(np.stack(echant).astype(np.float32), axis=0)
    m = sd > max(12, np.percentile(sd, 60))
    rows, cols = np.where(m.any(axis=1))[0], np.where(m.any(axis=0))[0]
    if len(rows) < 5 or len(cols) < 5:
        return None
    h, w = sd.shape
    return rows[0] / h, (rows[-1] + 1) / h, cols[0] / w, (cols[-1] + 1) / w


def coupes(hist, fps):
    d = np.array([0.0] + [cv2.compareHist(a, b, cv2.HISTCMP_BHATTACHARYYA) for a, b in zip(hist, hist[1:])])
    seuil = max(0.22, float(np.median(d) + 5 * np.std(d)))
    out = []
    for k in np.where(d > seuil)[0]:
        if not out or k - out[-1] > 0.3 * fps:
            out.append(int(k))
    return out


def nom_camera(dx, dy, div, mag):
    if mag < 0.12:
        return "caméra fixe, image calme"
    parts = []
    if div > 0.12:
        parts.append("zoom avant / on avance")
    elif div < -0.12:
        parts.append("zoom arrière / on recule")
    if abs(dx) > 0.25:
        parts.append("panoramique vers la " + ("gauche" if dx > 0 else "droite"))
    if abs(dy) > 0.25:
        parts.append("mouvement vers le " + ("haut" if dy > 0 else "bas"))
    if not parts:
        parts.append("caméra fixe, ça bouge DANS l'image (personnage, objet)")
    return " + ".join(parts)


def passe2(chemin, voulues, zone, H=200):
    """Lecture continue ; renvoie {index: image recadrée, hauteur H}."""
    voulues = set(voulues)
    cap = cv2.VideoCapture(chemin)
    res, i, fin = {}, 0, max(voulues) if voulues else -1
    while i <= fin:
        if i in voulues:
            ok, im = cap.read()
            if not ok:
                break
            if zone:
                Hh, Ww = im.shape[:2]
                y0, y1, x0, x1 = zone
                im = im[int(y0 * Hh):int(y1 * Hh), int(x0 * Ww):int(x1 * Ww)]
            res[i] = cv2.resize(im, (int(H * im.shape[1] / im.shape[0]), H), interpolation=cv2.INTER_AREA)
        elif not cap.grab():
            break
        i += 1
    cap.release()
    return res


def etiquette(x, txt):
    x = x.copy()
    if txt:
        cv2.putText(x, txt, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv2.putText(x, txt, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    return x


def titre(img, txt):
    b = np.full((28, img.shape[1], 3), 25, np.uint8)
    cv2.putText(b, txt, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    return np.vstack([b, img])


def grille(ims, par_ligne):
    ims = list(ims)
    if not ims:
        return None
    h, w = ims[0].shape[:2]
    ims = [cv2.resize(x, (w, h)) for x in ims]
    while len(ims) % par_ligne:
        ims.append(np.full_like(ims[0], 25))
    return np.vstack([np.hstack(ims[k:k + par_ligne]) for k in range(0, len(ims), par_ligne)])


def courbe(mag, cuts, fps, W, pics):
    H = 120
    img = np.full((H, W, 3), 245, np.uint8)
    n = len(mag)
    m = mag / (np.percentile(mag, 99) + 1e-6)
    xs = (np.arange(n) * (W - 1) / (n - 1)).astype(int)
    ys = (H - 8 - np.clip(m, 0, 1) * (H - 20)).astype(int)
    for c in cuts:
        x = int(c * (W - 1) / (n - 1))
        cv2.line(img, (x, 0), (x, H), (60, 60, 230), 1)
    cv2.polylines(img, [np.stack([xs, ys], axis=1).reshape(-1, 1, 2)], False, (40, 40, 40), 1)
    for k in pics:
        cv2.circle(img, (int(k * (W - 1) / (n - 1)), int(ys[k])), 4, (0, 160, 255), -1)
    dur = n / fps
    pas = 1 if dur <= 20 else 5 if dur <= 90 else 10 if dur <= 240 else 30
    for s in np.arange(0, dur, pas):
        x = int(s * fps * (W - 1) / (n - 1))
        cv2.putText(img, f"{int(s)}s", (x + 2, H - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (90, 90, 90), 1)
    return titre(img, f"MOUVEMENT DE CHAQUE IMAGE ({n} images) - rouge = coupe - orange = pic")


def main():
    import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import file_lourde; file_lourde.attendre(_o.path.basename(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--sortie", default=None)
    ap.add_argument("--max-plans", type=int, default=14)
    ap.add_argument("--geste", type=int, default=16, help="images du flip-book par plan")
    ap.add_argument("--ips", type=float, default=10, help="images par seconde du flip-book")
    a = ap.parse_args()

    out = os.path.join(a.sortie or os.path.dirname(os.path.abspath(a.video)), "mouvement")
    os.makedirs(out, exist_ok=True)
    fps, n, hist, mag, dx, dy, div, lum, echant = passe1(a.video)
    if n < 2:
        print("Vidéo illisible.")
        return
    dur = n / fps
    zone = zone_active(echant)
    cuts = coupes(hist, fps)
    bords = [0] + [c for c in cuts if c > 0.3 * fps] + [n]
    plans = [(s, e) for s, e in zip(bords, bords[1:]) if e - s > 0.2 * fps]
    tous = len(plans)
    if len(plans) > a.max_plans:
        plans = sorted(sorted(plans, key=lambda p: p[1] - p[0], reverse=True)[:a.max_plans])

    lisse = np.convolve(mag, np.ones(5) / 5, mode="same")
    for c in cuts:
        lisse[max(0, c - 2):c + 3] = 0
    pics = []
    for k in np.argsort(lisse)[::-1]:
        if lisse[k] <= 0 or len(pics) >= 12:
            break
        if all(abs(k - p) > fps for p in pics):
            pics.append(int(k))
    pics.sort()

    pas_g = max(1, int(round(fps / a.ips)))
    sec_idx = sorted(set(min(n - 1, int(s * fps)) for s in np.arange(0, dur, 1.0)))
    voulues = set(sec_idx)
    choix = []
    for s, e in plans:
        mil = s + int(np.argmax(lisse[s:e])) if e > s else s
        g0 = max(s, min(mil - pas_g * a.geste // 2, e - pas_g * a.geste))
        geste = [k for k in range(g0, g0 + pas_g * a.geste, pas_g) if s <= k < e]
        entier = [int(s + (e - s) * (j + 0.5) / 8) for j in range(8)]
        choix.append((s, e, geste, entier))
        voulues.update(geste + entier)
    pics_im = []
    for p in pics:
        r = [min(n - 1, max(0, p + j)) for j in range(-3, 3)]
        pics_im.append(r)
        voulues.update(r)
    ims = passe2(a.video, voulues, zone)

    # frise : toute la vidéo
    pas_s = max(1, int(np.ceil(len(sec_idx) / 120)))
    sec = [(k, ims[k]) for k in sec_idx[::pas_s] if k in ims]
    vign = [etiquette(cv2.resize(x, (int(90 * x.shape[1] / x.shape[0]), 90)), f"{k / fps:.0f}s") for k, x in sec]
    g = grille(vign, 12)
    if g is not None:
        frise = np.vstack([courbe(mag, cuts, fps, g.shape[1], pics),
                           titre(g, f"1 vignette toutes les {pas_s} s")])
        cv2.imwrite(os.path.join(out, "frise.jpg"), frise, [cv2.IMWRITE_JPEG_QUALITY, 82])

    lignes = [f"MOUVEMENT — {os.path.basename(a.video)} · {dur:.1f} s · {n} images analysées une par une · "
              f"{tous} plans (1 coupe toutes les {dur / max(1, tous):.1f} s)",
              f"  Frise : {os.path.join(out, 'frise.jpg')}"]
    for i, (s, e, geste, entier) in enumerate(choix):
        gk = [k for k in geste if k in ims]
        G = [etiquette(ims[k], f"{k / fps:.2f}s") for k in gk]
        E = [etiquette(ims[k], f"{k / fps:.2f}s") for k in entier if k in ims]
        if len(G) < 2:
            continue
        mdx, mdy, mdv, mm = (float(np.mean(v[s + 1:e])) if e > s + 1 else 0.0 for v in (dx, dy, div, mag))
        bloc_g = titre(grille(G, 8), f"GESTE : {len(G)} images a {fps / pas_g:.0f} images/s "
                                     f"({(gk[-1] - gk[0]) / fps:.1f} s) - lire comme un flip-book")
        bloc_e = titre(grille(E, 8), f"PLAN ENTIER : {(e - s) / fps:.1f} s du debut a la fin")
        fr = [cv2.cvtColor(petit(ims[k]), cv2.COLOR_BGR2GRAY) for k in gk]
        fl = cv2.calcOpticalFlowFarneback(fr[0], fr[-1], None, 0.5, 3, 15, 3, 5, 1.2, 0)
        Hh = ims[gk[0]].shape[0]
        fant = np.mean(np.stack([ims[k].astype(np.float32) for k in gk]), axis=0).astype(np.uint8)
        mm_ = np.linalg.norm(fl, axis=2)
        mm_ = cv2.resize((np.clip(mm_ / (mm_.max() + 1e-6), 0, 1) * 255).astype(np.uint8), (fant.shape[1], Hh))
        carte = cv2.addWeighted(fant, 0.55, cv2.applyColorMap(mm_, cv2.COLORMAP_JET), 0.45, 0)
        ys, xs = np.unravel_index(np.argmax(cv2.GaussianBlur(mm_, (31, 31), 0)), mm_.shape)
        ou = ["en haut", "au milieu", "en bas"][min(2, ys * 3 // Hh)] + " " + \
             ["a gauche", "au centre", "a droite"][min(2, xs * 3 // mm_.shape[1])]
        bas = titre(np.hstack([fant, carte]), "superpose | rouge = ce qui bouge")
        W = max(b.shape[1] for b in (bloc_g, bloc_e, bas))
        pad = lambda im: np.hstack([im, np.full((im.shape[0], W - im.shape[1], 3), 25, np.uint8)]) if im.shape[1] < W else im
        chemin = os.path.join(out, f"plan_{i + 1:02d}.jpg")
        cv2.imwrite(chemin, np.vstack([pad(bloc_g), pad(bloc_e), pad(bas)]), [cv2.IMWRITE_JPEG_QUALITY, 82])
        vit = "rapide" if mm > 1.5 else "moyen" if mm > 0.5 else "lent"
        lignes.append(f"  Plan {i + 1:02d} [{s / fps:6.2f} → {e / fps:6.2f}] {(e - s) / fps:4.1f} s · "
                      f"{nom_camera(mdx, mdy, mdv, mm)} · mouvement {vit} ({mm:.2f}) surtout {ou} · {chemin}")
    if pics_im:
        rangs = [titre(np.hstack([etiquette(ims[k], f"{k / fps:.2f}s") for k in r if k in ims]),
                       f"PIC {j + 1} a {pics[j] / fps:.2f} s (6 images d'affilee)") for j, r in enumerate(pics_im)]
        W = max(r.shape[1] for r in rangs)
        rangs = [np.hstack([r, np.full((r.shape[0], W - r.shape[1], 3), 25, np.uint8)]) if r.shape[1] < W else r for r in rangs]
        cv2.imwrite(os.path.join(out, "pics.jpg"), np.vstack(rangs), [cv2.IMWRITE_JPEG_QUALITY, 80])
        lignes.append("  Pics de mouvement : " + ", ".join(f"{p / fps:.2f}s" for p in pics) +
                      f" · {os.path.join(out, 'pics.jpg')}")
    lignes.append(f"  Lumière : {float(np.mean(lum < 40)) * 100:.0f} % des images très sombres.")
    lignes.append("Lire frise.jpg d'abord (toute la vidéo), puis pics.jpg et les plan_NN.jpg (flip-book).")
    open(os.path.join(out, "mouvement.txt"), "w").write("\n".join(lignes) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
