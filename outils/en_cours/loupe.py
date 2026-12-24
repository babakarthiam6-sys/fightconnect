#!/usr/bin/env python3
"""LA LOUPE (24/12, Mbaye : « Je veux que ton outil d'analyse soit plus performant que mes yeux et mes oreilles »).
Regarde CHAQUE image et écoute CHAQUE milliseconde. Trouve ce qu'un œil ou une oreille laisse passer, et dit où (temps + endroit).
  loupe.py VIDEO [--montage clip.json] [--type dialogue|explication|combat|pub]      (controle.py la lance tout seul)
Chaque alerte = {sens: image|son, nom, t: [[début, fin]…], texte, grave}. Preuve de ce qu'elle sait faire : pieges.py (défauts cachés).
Avec --montage (la recette de monteur.py), chaque alerte est comparée au film d'origine : un éclair ou un bruit VOULU par le film n'est pas un défaut."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
SR = 48000; FPS = 30
def A(sens, nom, t, texte, grave=False, zone=None): return dict(sens=sens, nom=nom, t=[[round(float(a), 3), round(float(b), 3)] for a, b in t], texte=texte, grave=bool(grave), zone=zone)
def groupes(m, trou=0):
    """Suites de True → [(début, fin)[ ; trou = nombre de False tolérés au milieu."""
    r = []
    for k in np.flatnonzero(m):
        if r and k-r[-1][1] <= trou: r[-1][1] = k+1
        else: r.append([k, k+1])
    return [(int(a), int(b)) for a, b in r]
def dits(l, n=5): return ", ".join(f"{a:.2f} s" for a, _ in l[:n])+(f" (+{len(l)-n})" if len(l) > n else "")

# =====================================================================  OREILLES
def son(f, a=None, d=None, sr=SR): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error"]+(["-ss", f"{a:.4f}", "-t", f"{d:.4f}"] if a is not None else [])+["-i", f, "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def db(p): return 10*np.log10(np.maximum(p, 1e-13))
def filtre(x, a, b=None, ordre=4):
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(ordre, a if b is None else (a, b), "high" if b is None else "band", fs=SR, output="sos"), x, axis=0)
def puissance(x, n):
    k = len(x)//n; return (x[:k*n].reshape(k, n, *x.shape[1:])**2).mean(1)
def parle(x):
    """Probabilité de voix, une valeur toutes les 32 ms."""
    from faster_whisper.vad import get_vad_model
    from scipy.signal import resample_poly
    y = resample_poly(x.mean(1), 1, 3).astype(np.float32); k = len(y)//512; return np.asarray(get_vad_model()(y[:k*512])).reshape(-1)

def trous(x, V):
    """Le son disparaît en 1 à 3 millisecondes et revient pareil, plus bas que le fond lui-même (mot avalé, mauvais raccord). Une vraie bouche met au moins 4 ms."""
    ms = SR//1000; H = db(puissance(filtre(x, 2000), ms).mean(1)); L = db(puissance(filtre(x, 800), ms).mean(1)); n = len(H); r = []
    for a, b in groupes((H < -78) & (L < -58), 2):
        if b-a < 2 or a < 60 or b > n-60 or b-a > 900: continue
        p, q = np.flatnonzero(L[a-60:a] > -46), np.flatnonzero(L[b:b+60] > -46)
        if not len(p) or not len(q): continue
        i, j = a-60+p[-1], b+q[0]; M0, M1 = L[max(0, i-20):i+1].max(), L[j:j+21].max(); chute, monte = np.flatnonzero(L[i:i+5] < M0-30), np.flatnonzero(L[max(0, j-4):j+1] < M1-30)
        sol = np.percentile(np.r_[H[max(0, a-1500):i-60], H[j+60:j+1500], -60], 3); creux = np.percentile(H[a:b], 20)
        if len(chute) and chute[0] <= 3 and len(monte) and 4-monte[-1] <= 3 and (creux < -95 or creux < sol-15) and V[int((i/1000-.3)*31.25):int((j/1000+.3)*31.25)+1].mean() > .3 and (not r or i/1000 > r[-1][1]): r.append((i/1000, j/1000))
    return r

def clics(x):
    """Un craquement : une pointe d'un quart de milliseconde, aussi forte dans l'aigu extrême que dans le grave. Aucun vrai bruit n'est fait comme ça."""
    from scipy.ndimage import median_filter, maximum_filter1d
    y = filtre(x, 13000); r = {}
    for c in (0, 1):
        E = db(puissance(y[:, c], 24)); m = median_filter(E, 161); n = len(E)
        for i in np.flatnonzero((E > m+18) & (E > -42) & (E == maximum_filter1d(E, 21))):
            if i < 80 or i > n-80: continue
            s = int(np.argmax(np.abs(y[i*24-24:i*24+48, c])))+i*24-24; g = y[s-240:s+240, c]**2; plein = g[226:255].sum()/g.sum()
            sp = np.abs(np.fft.rfft(x[s-64:s+64, c]*np.hanning(128)))**2; fr = np.fft.rfftfreq(128, 1/SR); pente = db(sp[(fr > 2000) & (fr < 5000)].mean())-db(sp[(fr > 13000) & (fr < 18000)].mean())
            if plein > .6 and pente < 7.5 and E[i]-max(E[i-70:i-7].max(), E[i+8:i+70].max()) > 9.5: r[round(i/2000, 2)] = (i/2000, i/2000+.002)
    return sorted(r.values())

def une_oreille(x):
    """Un côté coupé (son dans une seule oreille au casque) ou les deux côtés opposés (la voix disparaît sur le haut-parleur d'un téléphone)."""
    x = filtre(x, 350); n = SR//50; P = db(puissance(x, n)); d = P[:, 0]-P[:, 1]; sourd = (np.abs(d) > 28) & (P.max(1) > -48); k = len(x)//n; q = x[:k*n].reshape(k, n, 2); u = np.ones(9)/9
    m = lambda z: np.convolve(z, u, "same"); c = m((q[..., 0]*q[..., 1]).mean(1))/np.sqrt(m((q[..., 0]**2).mean(1))*m((q[..., 1]**2).mean(1))+1e-14); oppose = (c < -.35) & (P.min(1) > -50)
    f = lambda m, mini: [(a/50, b/50) for a, b in groupes(m, 3) if m[a:b].sum() >= mini]
    return f(sourd, 5), f(oppose, 12)

def repete(x, V):
    """Un morceau de voix joué deux fois de suite (disque rayé) : même onde, au millième près, et à UN SEUL décalage (une note de musique tenue se ressemble à tous les décalages)."""
    from scipy.signal import resample_poly
    y = resample_poly(filtre(x, 350).mean(1), 1, 6); f = 8000; n = len(y); E = np.cumsum(np.r_[0, y*y]); lags = np.arange(int(.06*f), int(.62*f)); w0 = int(.06*f); pas = 80; I = np.arange(0, n-lags[-1]-int(.2*f), pas); M = np.zeros((len(I), len(lags)), np.float32)
    for j, lag in enumerate(lags):
        w = max(w0, min(lag, int(.2*f))); i = I[I < n-lag-w]; C = np.cumsum(np.r_[0, y[:n-lag]*y[lag:]]); e1 = E[i+w]-E[i]; e2 = E[i+lag+w]-E[i+lag]; M[:len(i), j] = np.where((e1/w > 10**-4.4) & (e2/w > 10**-4.4), (C[i+w]-C[i])/np.sqrt(e1*e2+1e-12), 0)
    r = []; best = M.max(1)
    for z in np.argsort(-best):
        if best[z] < .9 or len(r) > 11: break
        j = int(M[z].argmax()); t = I[z]/f; lag = lags[j]/f
        if any(abs(t-u[0]) < .7 for u in r): continue
        ailleurs = np.r_[M[z, :max(0, j-24)], M[z, j+24:]]; v = V[int(t*16000/512):int((t+2*lag)*16000/512)+1]
        if len(ailleurs) and ailleurs.max() > .82 or v.mean() < .5: continue
        a, l_, W = int(t*SR), int(lag*SR), int(max(.06, min(lag, .2))*SR); g = filtre(x, 350).mean(1) if not r else g; u = g[a:a+W]; m = max((np.corrcoef(u, g[a+l_+d:a+l_+d+W])[0, 1] for d in range(-8, 9) if a+l_+d+W <= len(g)), default=0)
        if m > .95: r.append((t, t+2*lag))
    return sorted(r)

def chante(m, n=960):
    """Part du son qui se répète exactement à chaque vibration : une voyelle ou un instrument (près de 1), pas un souffle ni un moteur (près de 0)."""
    r = []
    for i in range(0, len(m)-2*n, n):
        a = m[i:i+n]-m[i:i+n].mean(); ea = np.sqrt((a*a).sum()); best = 0
        for k in range(SR//700, SR//70, 2):
            b = m[i+k:i+k+n]; b = b-b.mean(); best = max(best, float((a*b).sum()/(ea*np.sqrt((b*b).sum())+1e-9)))
        r.append(best)
    return float(np.median(r)) if r else 0.
def etouffe_couvre(x, V):
    """Voix étouffée (plus d'aigus, comme derrière une porte) et voix couverte par un souffle qui arrive et repart d'un coup."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    n = SR//100; h = puissance(filtre(x, 2500, 8000).mean(1), n); b = puissance(filtre(x, 300, 1100).mean(1), n); H = db(maximum_filter1d(uniform_filter1d(h, 3), 35)); B = db(uniform_filter1d(b, 35)); k = len(h); v = np.interp(np.arange(k)/100, np.arange(len(V))*.032, V); d = H-B; parle_ = (B > -42) & (v > .4)
    ref = np.median(d[parle_]) if parle_.sum() > 100 else 0; et = [(i/100, j/100) for i, j in groupes((d < min(-28, ref-20)) & (B > -42), 6) if j-i >= 35 and v[i:j].mean() > .55]
    P = np.stack([db(puissance(filtre(x, lo, hi).mean(1), n)) for lo, hi in ((1500, 3500), (3500, 7000), (7000, 12000))]); w = 12; S = np.zeros((3, k))
    bas = lambda i, j: np.percentile(P[:, i:j], 25, 1)
    for i in range(w+3, k-w-3): S[:, i] = bas(i+2, i+2+w)-bas(i-2-w, i-2)
    m = S.min(0); hauts = np.flatnonzero((m > 7) & (m == maximum_filter1d(m, 25))); chutes = np.flatnonzero((-S.max(0) > 7) & (-S.max(0) == maximum_filter1d(-S.max(0), 25))); co = []
    for i in hauts:
        for j in chutes[(chutes > i+28) & (chutes < i+350)][:3]:
            z = P[:, i+4:j-4]; plat = (z-uniform_filter1d(z, 25, axis=1)).std(1); pente = np.abs(z[:, -10:].mean(1)-z[:, :10].mean(1))
            if plat[1:].max() < 1.9 and pente.max() < 5 and z[1].mean() > -45:
                if chante(filtre(x[(i+4)*n:(j-4)*n], 150, 8000).mean(1)) < .8: co.append((i/100, j/100))      # 24/12 : la fin de « bocata » n'est pas un bruit
                break
    return et, co

def ecrase(x):
    """Voix qui sature : le haut des vagues est rasé (trop d'échantillons collés au maximum) et c'est plus fort qu'ailleurs."""
    n = SR//20; k = len(x)//n; q = np.abs(x[:k*n].reshape(k, n, 2)); q = np.take_along_axis(q, q.max(1).argmax(1)[:, None, None].repeat(n, 1), 2)[..., 0]; L = []
    for i in range(0, k-3): z = q[i:i+4].reshape(-1); h = np.percentile(z, 99.7); L.append(((z > .82*h).mean(), db((z**2).mean())))
    f, p = np.array(L).T; fort = p > -30; f0 = np.median(f[fort]) if fort.any() else 0; p0 = np.median(p[fort]) if fort.any() else 0
    return [(a/20, (b+3)/20) for a, b in groupes((f > max(.1, 2.5*f0)) & (p > p0+3), 3) if b-a >= 5]

def bips(x):
    """Un « bip » pur : une seule note parfaitement droite (±1,6 Hz : aucune voix n'y arrive), qui démarre et s'arrête d'un coup."""
    from scipy.signal import stft
    from scipy.ndimage import median_filter
    h = 256; f, t, Z = stft(x.mean(1), SR, nperseg=2048, noverlap=2048-h, window="hann", padded=False, boundary=None); S = db(np.abs(Z)**2); i0, i1 = np.searchsorted(f, (320, 9000)); Z, S, f = Z[i0:i1], S[i0:i1], f[i0:i1]; P = S-median_filter(S, (25, 1)); r = []
    dph = np.angle(Z[:, 1:]*np.conj(Z[:, :-1])*np.exp(-2j*np.pi*f[:, None]*h/SR)); fi = f[:, None]+dph*SR/(2*np.pi*h); fi = np.c_[fi[:, :1], fi]
    droit = (np.abs(fi-median_filter(fi, (1, 9))) < 2.2) & (np.abs(fi-f[:, None]) < 14) & (P > 7) & (S > -60)
    for b in np.flatnonzero(droit.sum(1) >= 9):
        for a, z in groupes(droit[b], 1):
            if not 9 <= z-a <= 110 or a < 12 or z > S.shape[1]-12: continue
            m = slice(a+2, z-2); c = S[b, m].mean(); q = np.median(fi[b, m]); vo = S[max(0, b-1):b+2]
            if np.percentile(np.abs(fi[b, m]-q), 80) > 1.6 or S[b, m].std() > 1.3 or c-vo[:, a-12:a-7].max() < 12 or c-vo[:, z+7:z+12].max() < 12: continue
            r.append((t[a], t[z-1], c, q))
    r.sort(key=lambda q: -q[2]); g = []
    for a, z, c, q in r:
        if not any(a < v+.05 and z > u-.05 for u, v, *_ in g): g.append((a, z, c, q))
    return sorted(g)

def ronfle(x):
    """Un ronflement électrique (50/60 Hz et ses multiples) : on l'écoute dans les moments les plus calmes, là où il s'entend."""
    from scipy.ndimage import median_filter
    y = x.mean(1); w = np.hanning(SR); T = np.array([db(np.abs(np.fft.rfft(y[i:i+SR]*w)[:2000])**2/SR**2) for i in range(0, len(y)-SR, SR//4)])
    if len(T) < 6: return []
    P = T-median_filter(T, (1, 41)); q = np.argsort(T[:, 70:400].mean(1))[:max(4, len(T)//3)]; s, n = np.median(P[q], 0), np.median(T[q], 0)
    for base in (50, 60):
        L = [b for b in (base, 2*base, 3*base, 4*base, 6*base) if s[b] > 8 and n[b] > -65]
        if len(L) >= 2: return [(b, float(n[b])) for b in L]
    return []

def ecoute(x, vite=False):
    L = []; V = parle(x); d = len(x)/SR; V = np.r_[V, np.zeros(40)]
    t = trous(x, V); t and L.append(A("son", "Trou dans le son", t, "le son disparaît "+", ".join(f"{(b-a)*1000:.0f} ms à {a:.2f} s" for a, b in t[:5]), True))
    t = clics(x); t and L.append(A("son", "Craquement", t, "clic à "+dits(t), True))
    a, b = une_oreille(x); a and L.append(A("son", "Une seule oreille", a, "un côté est muet à "+dits(a), True)); b and L.append(A("son", "Voix qui disparaît sur téléphone", b, "les deux côtés s'annulent à "+dits(b), True))
    t = repete(x, V); t and L.append(A("son", "Son répété", t, "le même morceau de voix passe deux fois à "+dits(t), True))
    a, b = etouffe_couvre(x, V); a and L.append(A("son", "Voix étouffée", a, "plus d'aigus à "+dits(a), True)); b and L.append(A("son", "Bruit qui couvre", b, "un bruit arrive et repart d'un coup à "+dits(b), True))
    t = ecrase(x); t and L.append(A("son", "Voix qui sature", t, "les vagues sont rasées à "+dits(t), True))
    t = bips(x); t and len(t) < 5 and L.append(A("son", "Bip", [q[:2] for q in t], "note pure à "+", ".join(f"{a:.2f} s ({fr:.0f} Hz)" for a, _, _, fr in t), True))
    t = [] if vite else ronfle(x); t and L.append(A("son", "Ronflement", [(0, d)], "un bruit de fond reste tout le long : "+", ".join(f"{b} Hz" for b, *_ in t[:5]), True))
    return L

def analyse_son(f): return ecoute(son(f))

# =====================================================================  YEUX
GW, GH, NX, NY = 270, 480, 6, 12
def cadence(f):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,avg_frame_rate", "-of", "json", f], capture_output=True, text=True).stdout)["streams"][0]; q = [(lambda a, b: a/b if b else 0)(*map(float, r[k].split("/"))) for k in ("r_frame_rate", "avg_frame_rate")]
    return q[0] if 10 <= q[0] <= 61 and abs(q[0]-q[1]) < .02*q[0]+.05 else 30.
def images(f, a=None, d=None, vf=None, w=GW, h=GH, n=None, fps=None):
    c = ["ffmpeg", "-v", "error"]+(["-ss", f"{a:.4f}"] if a is not None else [])+(["-t", f"{d:.4f}"] if d else [])+["-i", f, "-vf", vf or f"fps={fps or cadence(f)},scale={w}:{h}:flags=area"]+(["-frames:v", str(n)] if n else [])+["-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    r = subprocess.run(c, capture_output=True).stdout; k = w*h*3; return np.frombuffer(r[:len(r)//k*k], np.uint8).reshape(-1, h, w, 3)

def mesures(F):
    """Tout ce qu'on mesure sur chaque image, par petites cases (12 x 6) : ce qui change, la lumière, la netteté."""
    n = len(F); G = np.stack([cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in F]); c = lambda z: cv2.resize(z, (NX, NY), interpolation=cv2.INTER_AREA)
    M = dict(G=G, n=n); D = np.zeros((5, n, NY, NX), np.float32)
    for k in range(1, 5):
        for i in range(k, n): D[k, i] = c(cv2.absdiff(G[i], G[i-k]).astype(np.float32))       # D[k,i] = différence entre i-k et i
    M["D"] = D; lin = ((np.arange(256)/255)**2.2).astype(np.float32); M["L"] = np.stack([c(cv2.LUT(g, lin)) for g in G]); M["Y"] = G.reshape(n, -1).mean(1); h, w = G.shape[1]//NY, G.shape[2]//NX; N = np.zeros((n, NY, NX), np.float32)
    for i in range(n):
        q = np.abs(cv2.Laplacian(G[i], cv2.CV_16S, ksize=1))[:h*NY, :w*NX].reshape(NY, h, NX, w).transpose(0, 2, 1, 3).reshape(NY, NX, -1); N[i] = np.partition(q, -h*w//25, axis=2)[..., -h*w//25:].mean(2)
    M["N"] = N; p = np.stack([cv2.resize(g, (27, 48), interpolation=cv2.INTER_AREA).astype(np.float32).reshape(-1) for g in G]); p -= p.mean(1, keepdims=True); p /= np.linalg.norm(p, axis=1, keepdims=True)+1e-6; M["R"] = np.r_[1, (p[1:]*p[:-1]).sum(1)]
    d = D[1].mean((1, 2)); m = np.array([np.median(d[max(0, i-8):i+9]) for i in range(n)]); M["coupes"] = [i for i in range(1, n) if d[i] > 8 and d[i] > 3.5*max(m[i], .4) and M["R"][i] < .93]; M["d"] = d; return M

_dis = None
def bouge(M, i, j, zone=None):
    """La différence entre l'image i et l'image j s'explique-t-elle par un simple déplacement ? (0 = oui, tout à fait ; 1 = pas du tout). Un ballon qui saute n'est pas un bug."""
    global _dis
    if _dis is None: _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); _dis.setFinestScale(1)
    a, b = M["G"][i], M["G"][j]; h, w = a.shape; u = _dis.calc(b, a, None); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); c = cv2.remap(a, X+u[..., 0], Y+u[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); z = slice(None), slice(None)
    if zone: x0, y0, x1, y1 = [int(v/4) for v in zone]; z = slice(y0, y1), slice(x0, x1)
    return float(cv2.absdiff(c, b)[z].mean()/max(.5, cv2.absdiff(a, b)[z].mean()))

def parent(M, i, j):
    """Deux images qui se suivent sont-elles la même scène, même avec un éclair entre les deux ? On compare les contours, case par case."""
    global _dis
    if _dis is None: _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); _dis.setFinestScale(1)
    a, b = M["G"][i], M["G"][j]; h, w = a.shape; e = cv2.createCLAHE(4., (6, 10)); u = _dis.calc(e.apply(b), e.apply(a), None); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); a = cv2.remap(a, X+u[..., 0], Y+u[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = lambda z: (lambda q: q-cv2.GaussianBlur(q, (0, 0), 4))(np.log1p(cv2.GaussianBlur(z, (0, 0), 1).astype(np.float32))); a, b = f(a), f(b); k = lambda z: cv2.resize(z, (NX, NY), interpolation=cv2.INTER_AREA); n = k(a*b)/np.sqrt(k(a*a)*k(b*b)+1e-9); return float((n[3:9] > .45).mean()) > .3

def meme_scene(M, i, j):
    """Les deux images montrent-elles le même endroit, caméra déplacée ? On suit les détails un par un (nos textes, immobiles, ne comptent pas)."""
    o = cv2.SIFT_create(700); (ka, da), (kb, db_) = [o.detectAndCompute(M["G"][k], None) for k in (i, j)]
    if da is None or db_ is None or len(ka) < 12 or len(kb) < 12: return False
    p = [(ka[u.queryIdx].pt, kb[u.trainIdx].pt) for u, *v in cv2.BFMatcher().knnMatch(da, db_, k=2) if v and u.distance < .72*v[0].distance]; p = [(a, b) for a, b in p if np.hypot(a[0]-b[0], a[1]-b[1]) > 2]
    if len(p) < 12: return False
    H, ok = cv2.findHomography(np.float32([a for a, _ in p]), np.float32([b for _, b in p]), cv2.RANSAC, 4.); return ok is not None and ok.sum() >= 12 and ok.mean() > .35

def etranges(M):
    """1 à 3 images qui n'ont rien à faire là : avant et après se ressemblent, au milieu non. Partout (image étrangère, éclair, noir) ou dans un coin (texte qui clignote)."""
    D, n = M["D"], M["n"]; g, l = [], []
    for k in (1, 2, 3):
        for i in range(1, n-k):
            am, mb, ab = D[1, i], D[1, i+k], D[k+1, i+k]; e = np.minimum(am, mb)-1.3*ab; f = e > 6
            if f.mean() >= .5 and np.minimum(am, mb).mean() > 2.2*ab.mean()+3: g.append((i, i+k, float(e.mean())))
            else:
                z = (e > 7) & (ab < .42*np.minimum(am, mb)); nb, et = cv2.connectedComponents(z.astype(np.uint8), connectivity=4)
                for q in range(1, nb):
                    if (et == q).sum() >= 2: y, x = np.where(et == q); l.append((i, i+k, float(e[et == q].mean()), (int(x.min())*180, int(y.min())*160, int(x.max()+1)*180, int(y.max()+1)*160)))
    def net(L, zone):
        r = []; vu = {}; essais = 0
        for q in sorted(L, key=lambda z: -z[2]):
            if any(q[0] < u[1]+2 and q[1] > u[0]-2 for u in r) or vu.get(q[0], 0) > 1: continue
            z = q[3] if zone else None; essais += 1; vu[q[0]] = vu.get(q[0], 0)+1
            if min(bouge(M, q[0]-1, q[0], z), bouge(M, q[1], q[1]-1, z)) > .55: r.append(q)
            if len(r) > 11 or essais > 70: break
        return sorted(r)
    g = net(g, 0); return g, net([q for q in l if not any(q[0] < u[1]+2 and q[1] > u[0]-2 for u in g)], 1)

def figees(M):
    """Images répétées : un arrêt sur image au milieu d'un mouvement (il s'arrête et repart d'un coup), ou une saccade régulière."""
    n, d = M["n"], M["d"]; fixe = M["D"][1].max((1, 2)) < .9; fixe[0] = False; arr, sac = [], []; cp = set(M["coupes"]); bords = [0]+M["coupes"]+[n]
    for a, b in groupes(fixe):
        if not 3 <= b-a <= 45 or a < 4 or b > n-4 or a in cp: continue
        i = max([c for c in cp if c <= a], default=0)+1; j = min([c for c in cp if c > b], default=n); av, ap = d[max(i, a-10):a], d[b:min(j, b+10)]
        if b in cp and not meme_scene(M, a-1, b): M.setdefault("fin", []).append((a, b)); continue      # vrai changement de plan juste après : ce n'est pas le même cas
        if len(av) >= 3 and len(ap) >= 3 and min(np.median(av), np.median(ap)) > .8 and av[-1] > .45*np.median(av) and ap[:2].max() > .45*np.median(ap) and (np.r_[av, ap] < .35).mean() < .25: arr.append((a, b))
    for u, v in zip(bords, bords[1:]):
        if v-u < 12: continue
        w = 18; s = np.zeros(v-u, bool)
        for i in range(u+1, v-w+1):
            f = fixe[i:i+w]; reste = d[i:i+w][~f]
            if 4 <= f.sum() <= 10 and len(reste) and np.median(reste) > .8 and max((b-a for a, b in groupes(f)), default=0) <= 2: s[i-u:i-u+w] = True
        for a, b in groupes(s, 3):
            q = np.flatnonzero(fixe[a+u:b+u])+a+u; a, b = int(q[0])-1, int(q[-1])+1
            if b-a >= 14: sac.append((a, b, (b-a) > .88*(v-u) and (v-u) > 40))
    return arr, sac

def lumiere(M):
    """La lumière saute d'un coup sans changement de plan ; passages trop sombres ; clignotement rapide (norme W3C : plus de 3 éclairs par seconde sur un quart de l'écran)."""
    Y, n = M["Y"], M["n"]; pas = [(i, float(Y[i]/max(Y[i-1], .5))) for i in range(1, n) if M["R"][i] > .72 and abs(Y[i]-Y[i-1]) > 7 and not .67 < Y[i]/max(Y[i-1], .5) < 1.5]; r = []
    for i, q in pas:
        j = next((k for k, p in pas if k > i+3 and (p > 1) != (q > 1) and k-i < 150), None)
        if j: r.append((i, j, q))
    L = M["L"].reshape(n, -1); ev = np.zeros((n, L.shape[1]), np.int8); ref = L[0].copy(); sens = np.zeros(L.shape[1], np.int8)
    for i in range(1, n):
        u = (L[i]-ref >= .1) & (np.minimum(L[i], ref) < .8); v = (ref-L[i] >= .1) & (np.minimum(L[i], ref) < .8); neu = np.where(u, 1, np.where(v, -1, 0)); ch = (neu != 0) & (neu != sens); ev[i] = np.where(ch, neu, 0); sens = np.where(neu != 0, neu, sens)
        ref = np.where(neu != 0, L[i], np.where(sens > 0, np.maximum(ref, L[i]), np.where(sens < 0, np.minimum(ref, L[i]), ref)))
    for c in M["coupes"]: ev[c] = 0
    A_ = np.array([(np.abs(ev[i:i+30]).sum(0) >= 7).mean() for i in range(max(1, n-10))]); st = []
    for a, b in groupes(A_ >= .25, 10):
        act = np.flatnonzero((np.abs(ev[a:min(n, b+30)]) > 0).mean(1) >= .2)+a; act.size and st.append((int(act[0]), int(act[-1])+1))
    return r, st

def floues(M):
    """Toute l'image devient floue d'un coup (même les textes) puis redevient nette."""
    N, n = M["N"], M["n"]; r = []; ch = {}
    for i in range(4, n-4):
        if any(i-3 <= c <= i+3 for c in M["coupes"]): continue
        a, b = np.median(N[i-3:i], 0), np.median(N[i:i+3], 0); t = np.maximum(a, b) > 14
        if t.sum() < 12: continue
        q = (b/np.maximum(a, 1))[t]; ch[i] = (np.mean(q < .62), np.mean(q > 1/.62), t.sum())
    bas = [i for i in ch if ch[i][0] >= .55 and ch[i][0] >= max(ch.get(i+k, (0,))[0] for k in (-2, -1, 1, 2))]; haut = [i for i in ch if ch[i][1] >= .55 and ch[i][1] >= max(ch.get(i+k, (0, 0))[1] for k in (-2, -1, 1, 2))]
    for i in bas:
        j = [k for k in haut if 4 < k-i < 120]
        if j and not any(abs(i-u) < 5 for u, _ in r): r.append((i, j[0]))
    return r

def bords(f):
    """Une ligne parasite de quelques pixels collée au bord de l'écran (cadre mal posé) : même couleur sur toute sa longueur, toujours à la même place. Regardé en taille réelle."""
    e = 14; r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-filter_complex", f"[0:v]fps=10,scale=1080:1920,format=gray,split=4[a][b][c][d];[a]crop={e}:1920:0:0,scale={e}:240:flags=area[a1];[b]crop={e}:1920:{1080-e}:0,hflip,scale={e}:240:flags=area[b1];[c]crop=1080:{e}:0:0,transpose=1,hflip,scale={e}:240:flags=area[c1];[d]crop=1080:{e}:0:{1920-e},transpose=1,scale={e}:240:flags=area[d1];[a1][b1][c1][d1]hstack=4", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    B = np.frombuffer(r[:len(r)//(e*4*240)*(e*4*240)], np.uint8).reshape(-1, 240, 4, e).astype(np.float32); L = []
    for q, nom in enumerate(("à gauche", "à droite", "en haut", "en bas")):
        z = B[:, :, q]; m = np.zeros((len(z), 9), bool)
        for j in range(1, 10): m[:, j-1] = (np.abs(z[:, :, :j].mean(2)-z[:, :, j+1:j+4].mean(2)) > 9).mean(1) > .72; m[:, j-1] &= z[:, :, :j].mean(2).std(1) < 9
        for j in range(9):
            for a, b in groupes(m[:, j], 1):
                if b-a >= 4 and not any(u[2] == nom and a/10 < u[1] and b/10 > u[0] for u in L): L.append((a/10, b/10, nom, j+1))
    return L

def analyse_image(f, M=None, ips=None):
    ips = ips or cadence(f); M = M or mesures(images(f, fps=ips)); L = []; s = lambda i: i/ips
    g, l = etranges(M); arr, sac = figees(M); saut, st = lumiere(M); fl = floues(M); bo = bords(f)
    hors = lambda a, b: not any(a < v+2 and b > u-2 for u, v in st)
    g = [q for q in g if hors(q[0], q[1])]; saut = [q for q in saut if hors(q[0], q[1])]
    g and L.append(A("image", "Image parasite", [(s(a), s(b)) for a, b, _ in g], "une image étrangère ou un éclair de moins de 0,1 s à "+", ".join(f"{s(a):.2f} s ({b-a} im.)" for a, b, _ in g[:6]), True))
    l and L.append(A("image", "Ça clignote", [(s(a), s(b)) for a, b, *_ in l], "un morceau de l'écran disparaît 1 à 3 images à "+", ".join(f"{s(a):.2f} s" for a, *_ in l[:6]), True, [z for *_, z in l]))
    c = M["coupes"]; q = [(i, j) for i, j in zip(c, c[1:]) if j-i <= 3 and i > 1 and j < M["n"]-1 and hors(i, j) and not any(i < v+1 and j > u-1 for u, v, _ in g) and not parent(M, i-1, i) and not parent(M, j-1, j)]
    q and L.append(A("image", "Bout d'un autre plan", [(s(a), s(b)) for a, b in q], "une image d'une autre scène passe entre deux plans à "+", ".join(f"{s(a):.2f} s ({b-a} im.)" for a, b in q[:6]), True))
    arr and L.append(A("image", "Image gelée", [(s(a), s(b)) for a, b in arr], "l'image s'arrête en plein mouvement : "+", ".join(f"{b-a} images à {s(a):.2f} s" for a, b in arr[:6]), True))
    q = [z for z in sac if not z[2]]; q and L.append(A("image", "Saccade", [(s(a), s(b)) for a, b, _ in q], "le mouvement avance par à-coups à "+", ".join(f"{s(a):.1f}–{s(b):.1f} s" for a, b, _ in q[:4]), True))
    saut and L.append(A("image", "Lumière qui saute", [(s(a), s(b)) for a, b, _ in saut], ", ".join(f"{'trop sombre' if r < 1 else 'trop clair'} d'un coup de {s(a):.2f} à {s(b):.2f} s" for a, b, r in saut[:4]), True))
    st and L.append(A("image", "Clignotement rapide", [(s(a), s(b)) for a, b in st], "plus de 3 éclairs par seconde à "+", ".join(f"{s(a):.1f}–{s(b):.1f} s" for a, b in st[:4])+" (fatigue les yeux, dangereux pour les épileptiques)", True))
    fl and L.append(A("image", "Flou soudain", [(s(a), s(b)) for a, b in fl], "tout devient flou de "+", ".join(f"{s(a):.2f} à {s(b):.2f} s" for a, b in fl[:4]), True))
    bo and L.append(A("image", "Ligne au bord", [(a, b) for a, b, *_ in bo], ", ".join(f"ligne de {k} px {n} de {a:.1f} à {b:.1f} s" for a, b, n, k in bo[:4]), True))
    return L

# =====================================================================  TEXTES
def textes_visibles(F, ass, ips):
    """Chaque texte prévu est-il vraiment à l'écran, image par image, avec sa bonne couleur ? (caché, clignotant, mauvaise police : tout se voit)"""
    n = len(F); r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={GW}x{GH}:r={ips}:d={n/ips+.2:.3f}", "-vf", f"ass={ass}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    T = np.frombuffer(r[:len(r)//(GW*GH*3)*(GW*GH*3)], np.uint8).reshape(-1, GH, GW, 3); n = min(n, len(T)); mal = np.zeros((n, NY), bool); prevu = np.zeros((n, NY), bool); M = [t.max(2) for t in T[:n]]; masque = [m >= 140 for m in M]
    def ecart(i, j):
        """Texte prévu à l'image j, comparé à l'image i du clip : par bande, est-ce qu'il manque ?"""
        m = masque[j]; k = m.reshape(NY, -1).sum(1); f = F[i].astype(np.int16); faux = (M[j]-f.max(2) > 60) | ((np.abs(f-T[j]).max(2) > 80) & (M[j] >= 222)); return k, ((faux & m).reshape(NY, -1).sum(1) > .5*k) & (k >= 25)
    for i in range(n):
        k, mal[i] = ecart(i, i); prevu[i] = k >= 25
        if not mal[i].any(): continue
        for j in (i-1, i+1):                                              # une image d'avance ou de retard, à l'instant où le texte change : normal
            if not 0 <= j < n: continue
            q, w = ecart(i, j); mal[i] &= ~((np.abs(q-k) > .25*np.maximum(q, k)+6) & ~w)
    L = []
    for y in range(NY):
        for a, b in groupes(mal[:, y], 1):
            if a > 0 and not prevu[a-1, y] and b-a <= 1: continue          # la toute première image du fondu
            if not any(a/ips < v and b/ips > u for u, v in L): L.append((a/ips, b/ips))
    return sorted(L)

_ocr = None
def lit(im, detail=False):
    """Lit les textes d'une image 1080x1920 → [(texte, sûreté, x0, y0, x1, y1)]"""
    global _ocr
    if _ocr is None:
        import logging; logging.disable(logging.WARNING)
        from rapidocr import RapidOCR
        _ocr = RapidOCR(params={"Det.limit_side_len": 608, "Det.limit_type": "max", "Global.use_cls": False})
    o = _ocr(im); return [] if o.boxes is None else [(t, float(c), *[int(v) for v in np.r_[b.min(0), b.max(0)]]) for t, c, b in zip(o.txts, o.scores, o.boxes)]

INTERDITS = r"warzone|battle ?royale|tiktok|capcut|kinemaster|inshot|snaptik|ssstik|youtube|twitch|fortnite|subscribe|abonne"
def mal_places(x0, y0, x1, y1):
    """Zones cachées par TikTok (légende en bas, boutons à droite) ou collé au bord."""
    if x0 < 13 or x1 > 1067: return "collé au bord"
    if y1 > 1571: return "caché par la légende de TikTok"
    if x1 > 956 and y0 > 845 and y0 < 1536: return "caché par les boutons de TikTok"

def textes_ecran(f, d, pas=.8):
    """Lit l'écran toutes les 0,8 s : textes cachés par les boutons, mots interdits, marques d'autres applis."""
    N = {}; t = pas/2
    while t < d-.05:
        im = images(f, t, .2, "scale=1080:1920", 1080, 1920, 1)
        if len(im):
            for w, c, x0, y0, x1, y1 in lit(im[0]):
                if c < .8 or len(re.sub(r"\W", "", w)) < 3: continue
                N.setdefault((re.sub(r"\W", "", w.lower()), y0//60), []).append((t, w, x0, y0, x1, y1))
        t += pas
    return N

_lt = "/root/lt/LanguageTool-6.6/languagetool-commandline.jar"
NOMS = r"dmz|x01|gorani|hajin|blix|locke|ghost|price|soap|gaz|farah|graves|makarov|mw4|cod|pov|ko|ia|qr|sello|rafa|paco|luc[ií]a|kebab|barber|scavenger|exfil|loot|spawn|uav|auav|granit|yongbyon|coldreece|pve|pvp|pnj|kits?|hélicos?|ibou|bizum|wallet|whatsapp|stickers?|top|watcher|arms|reece|shepherd|xp|simon|riley|johnny|mctavish|laswell|valeria|hassan|kyle|garrick|makarov|soap|konni|task|force"
def orthographe(lignes, langue="fr"):
    """Fautes d'orthographe et d'accord (LanguageTool, sur la machine). lignes = [(instant, texte)] → [(instant, faute, propositions, message)]"""
    if not os.path.exists(_lt) or not lignes: return []
    import tempfile; T = [re.sub(r"\{.*?\}", "", t).replace("\\N", " ").replace("*", "").replace("’", "'").strip() for _, t in lignes]; bas = [t if any(c.islower() for c in t) else t.lower().capitalize() for t in T]; pos = np.cumsum([0]+[len(t)+2 for t in bas]); g = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False); g.write("\n\n".join(bas)); g.close()
    r = subprocess.run(["java", "-Xmx900m", "-jar", _lt, "-l", {"fr": "fr", "es": "es", "en": "en-US"}[langue], "--json", g.name], capture_output=True, text=True).stdout; os.remove(g.name); L = []
    try: M = json.loads(r[r.index("{"):])["matches"]
    except ValueError: return []
    for m in M:
        o = m["offset"]; k = int(np.searchsorted(pos, o, "right"))-1; mot = bas[k][o-pos[k]:o-pos[k]+m["length"]]; reg = m["rule"]["id"]; cat = m["rule"].get("category", {}).get("id", "")
        if cat in ("TYPOGRAPHY", "PUNCTUATION", "STYLE", "REDUNDANCY", "CASING", "REGIONALISMS", "COLLOQUIALISMS", "REPETITIONS_STYLE", "CAT_REGLES_DE_BASE") and "GRAMM" not in cat or re.search(r"WHITESPACE|UPPERCASE|APOS|GUILLEMET|ESPACE|PUNCT|COMMA|VIRG|P_V_PAS|NE_PAS|INTERROG|TU_TE_VOUS|REP_|QUEST|TIRET|FRENCH_WORD_REPEAT|ELLIPS|POINTS|POINT_FIN|FIN_DE_PHRASE|PERIOD|PUNTO", reg) or "Un point est requis" in m["message"]: continue
        if "familière" in m["message"] or re.fullmatch(rf"(?i)({NOMS})(['-]?\w*)?", mot.strip()) or not mot.strip(): continue
        L.append((lignes[k][0], mot, [q["value"] for q in m["replacements"][:3]], m["message"][:110], T[k]))
    return L

# =====================================================================  SANG
_clip = None
def zones_rouges(im):
    """Zones rouge sombre et saturé d'une image 540x960 → [(taille, x, y, l, h)]"""
    b, g, r = [im[..., k].astype(np.float32) for k in range(3)]; m = ((r > 38) & (r < 205) & (r > 1.6*g+6) & (r > 1.45*b+6) & (np.abs(g-b) < .42*r)).astype(np.uint8); c = cv2.morphologyEx(cv2.dilate(m, np.ones((3, 3))), cv2.MORPH_CLOSE, np.ones((9, 9))); n, e, s, _ = cv2.connectedComponentsWithStats(c); L = []
    for q in range(1, n):
        x, y, w, h = (int(v) for v in s[q][:4]); k = m[y:y+h, x:x+w].astype(bool) & (e[y:y+h, x:x+w] == q); t = int(k.sum())
        if t < 45: continue
        rr, gg, bb = (float(im[y:y+h, x:x+w, j][k].mean()) for j in (2, 1, 0))
        if (gg-bb)/max(rr, 1) < .2: L.append((t, x, y, w, h))              # orange = feu, feuilles, peau éclairée : pas du sang
    L = sorted(L, reverse=True)[:5]; lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); A_, B_ = cv2.GaussianBlur(lab[..., 1]-128, (0, 0), 1.5), cv2.GaussianBlur(lab[..., 2]-128, (0, 0), 1.5); fond = cv2.resize(cv2.blur(cv2.resize(A_, (135, 240), interpolation=cv2.INTER_AREA), (31, 31)), (540, 960)); c = ((A_ > 7) & (A_ > 1.15*B_) & (A_-fond > 5) & (lab[..., 0] > 60)).astype(np.uint8)
    n, e, s, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(c, cv2.MORPH_CLOSE, np.ones((7, 7)))); R = []                   # taches rosées, très pâles : l'oeil les rate
    for q in range(1, n):
        x, y, w, h, t = (int(v) for v in s[q])
        if t >= 70 and not any(x < b+d and x+w > b and y < c_+e_ and y+h > c_ for _, b, c_, d, e_ in L): R.append((t, x, y, w, h))
    return L+sorted(R, reverse=True)[:3]

def _embed(I):
    """Ce que « voit » le modèle CLIP dans chaque petite image."""
    global _clip
    import torch
    if _clip is None:
        import glob, logging; logging.disable(logging.WARNING); os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TQDM_DISABLE", "1")
        from transformers import CLIPVisionModelWithProjection
        d = glob.glob("/root/.cache/huggingface/hub/models--laion--CLIP-ViT-B-32-laion2B-s34B-b79K/snapshots/*"); _clip = CLIPVisionModelWithProjection.from_pretrained(d[0] if d else "laion/CLIP-ViT-B-32-laion2B-s34B-b79K").eval()
    mu, sd = np.float32([.48145466, .4578275, .40821073]), np.float32([.26862954, .26130258, .27577711]); R = []
    for k in range(0, len(I), 32):
        X = np.stack([(cv2.cvtColor(cv2.resize(i, (224, 224), interpolation=cv2.INTER_AREA if i.shape[0] > 224 else cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB).astype(np.float32)/255-mu)/sd for i in I[k:k+32]]).transpose(0, 3, 1, 2).astype(np.float32)
        with torch.no_grad(): f = _clip(pixel_values=torch.from_numpy(X)).image_embeds
        R.append((f/f.norm(dim=1, keepdim=True)).numpy())
    return np.concatenate(R) if R else np.zeros((0, 512), np.float32)

def sang(f, pas=5):
    """Cherche du sang : chaque tache rouge est agrandie et comparée à 700 vraies taches et 3000 fausses (fleurs, habits, visages, feu)."""
    z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sang_modele.npz")); F = images(f, None, None, f"fps={pas},scale=540:960:flags=area", 540, 960); I, Q = [], []; vus = {}
    for i, im in enumerate(F):
        for t, x, y, w, h in zones_rouges(im):
            c = max(110, 2.2*max(w, h)); x0, y0 = int(max(0, min(540-c, x+w/2-c/2))), int(max(0, min(960-c, y+h/2-c/2))); k = im[y0:int(y0+c), x0:int(x0+c)]; p = cv2.resize(k, (24, 24), interpolation=cv2.INTER_AREA).astype(np.float32); cle = (x0//40, y0//40, int(c)//60)
            if cle in vus and vus[cle][0] >= i-3 and np.abs(vus[cle][1]-p).mean() < 3: vus[cle] = (i, vus[cle][1], vus[cle][2]); Q.append((i, vus[cle][2], (x, y, w, h), t)); continue
            vus[cle] = (i, p, len(I)); Q.append((i, len(I), (x, y, w, h), t)); I.append(k)
    if not I: return []
    X = _embed(I); p = 1/(1+np.exp(-(X@z["w"]+float(z["b"])))); q = 100*X@z["mots"].T; q = np.exp(q-q.max(1, keepdims=True)); q = q[:, :int(z["n"])].sum(1)/q.sum(1); p = np.where(q > .4, p, np.minimum(p, .6)); P = {}      # deux avis : mes exemples ET le sens des mots « blood… »
    for i, j, b, t in Q:
        if p[j] > P.get(i, (0,))[0]: P[i] = (float(p[j]), b)
    L = []
    for seuil, grave in ((.85, True), (.7, False)):
        m = np.array([P.get(i, (0,))[0] > seuil for i in range(len(F))])
        for a, b in groupes(m, 1):
            v = [P[i] for i in range(a, b) if i in P]; best = max(v)
            if m[a:b].sum() < 2 and best[0] < .97 or any(a/pas < k[1] and b/pas > k[0] for k in L): continue
            x, y, w, h = best[1]; L.append((a/pas, b/pas, best[0], (max(0, 2*x-60), max(0, 2*y-60), min(1080, 2*(x+w)+60), min(1920, 2*(y+h)+60)), grave))
    return sorted(L)

# =====================================================================  LE FILM D'ORIGINE (avec --montage : la recette de monteur.py)
class Montage:
    """Sait, pour chaque instant du clip, quelle image et quel son du film d'origine on devrait voir et entendre."""
    def __init__(m, f):
        J = json.load(open(f)); m.J, m.P, m.S = J, J["plans"], J["sources"]; m.v = lambda p: p.get("v", 1); B = [0]
        for p in m.P: B.append(B[-1]+round((p["b"]-p["a"])/m.v(p)*30))
        m.B = [b/30 for b in B]; m.HI, m.Y0 = (1300, 390) if J.get("format") == "doc" else (1920, 0); m.sons = []; pos = 0.; m._t = {}
        for e in J["sons"]:
            if "p" in e: pos = m.B[e["p"]]+e.get("retard", 0)
            m.sons.append((pos, pos+e["b"]-e["a"], e)); pos += e["b"]-e["a"]
    def plan(m, t): return min(max(0, int(np.searchsorted(m.B, t+1e-6, "right"))-1), len(m.P)-1)
    def cam(m, p, t):
        c = p["cle"]
        if t <= c[0][0]: return c[0][1:]
        for u, v in zip(c, c[1:]):
            if t <= v[0]: k = (t-u[0])/max(1e-6, v[0]-u[0]); k = k*k*(3-2*k); return [q+(r-q)*k for q, r in zip(u[1:], v[1:])]
        return c[-1][1:]
    def film(m, t0, t1, ips=30, plein=False):
        """Les images du film d'origine que le clip montre entre t0 et t1 (cadrées pareil, sans nos textes), même au-delà du plan."""
        i = m.plan((t0+t1)/2); p = m.P[i]; v = m.v(p); a = max(0, p["a"]+(t0-m.B[i])*v); h = m.HI//4; n = int((t1-t0)*ips)+4
        K = np.array([m.cam(p, a+k/ips*v) for k in range(n)], float); lh = K[:, 2]*m.HI/1080; x0, y0 = int(max(0, (K[:, 0]-K[:, 2]/2).min())), int(max(0, (K[:, 1]-lh/2).min())); x1, y1 = int(np.ceil((K[:, 0]+K[:, 2]/2).max())), int(np.ceil((K[:, 1]+lh/2).max())); LW, LH = m.taille(m.S[p["s"]]); x1, y1 = min(LW, x1), min(LH, y1); r = GW/K[:, 2].min(); w_, h_ = max(2, int(round((x1-x0)*r))), max(2, int(round((y1-y0)*r)))
        F = images(m.S[p["s"]], a, (t1-t0)*v+.1, f"setpts=(PTS-STARTPTS)/{v},fps={ips},crop={x1-x0}:{y1-y0}:{x0}:{y0}:exact=1,scale={w_}:{h_}:flags=area", w_, h_); rx, ry = w_/(x1-x0), h_/(y1-y0); R = []
        for k, f in enumerate(F):      # la caméra du montage (zoom, déplacement) est suivie image par image
            cx, cy, lw = K[min(k, n-1)]; u = lw/GW; R.append(cv2.warpAffine(f, np.float32([[u*rx, 0, (cx-lw/2-x0+u/2)*rx-.5], [0, u*ry, (cy-lw*m.HI/2160-y0+u/2)*ry-.5]]), (GW, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))
        F = np.stack(R) if R else np.zeros((0, h, GW, 3), np.uint8)
        if plein: return F
        Z = np.zeros((len(F), GH, GW, 3), np.uint8); Z[:, m.Y0//4:m.Y0//4+h] = F; return Z
    def taille(m, f):
        m._w = getattr(m, "_w", {})
        if f not in m._w: m._w[f] = tuple(map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", f], capture_output=True, text=True).stdout.strip().split("x")[:2]))
        return m._w[f]
    def bruit(m, t0, t1):
        """Le son du film d'origine que le clip fait entendre autour de t0-t1, et l'instant du clip où il commence."""
        for a, b, e in m.sons:
            if a-.02 <= (t0+t1)/2 <= b+.02: s = max(0, e["a"]+t0-3-a); return son(m.S[e["s"]], s, t1-t0+6), a+s-e["a"]
        return None, 0

def bruit_du_film(x, M, a, b):
    """Un claquement très court : est-il tel quel dans le film d'origine, au même endroit ? (arme qu'on recharge, porte…)"""
    from scipy.signal import correlate
    h = lambda z: filtre(z.reshape(-1, 1), 1500)[:, 0]; i, n = int((a+b)/2*SR), int(max(.003, (b-a)/2+.002)*SR)
    if i < 4800 or i+4800 > len(x): return False
    c = h(x[i-4800:i+4800].mean(1))[4800-n:4800+n]
    for u, v, e in M.sons:
        if not u-.01 <= a <= v+.01: continue
        t = e["a"]+(a+b)/2-u; y = h(son(M.S[e["s"]], max(0, t-.1), .2).mean(1))
        if len(y) > len(c) and (np.abs(correlate(y, c, "valid"))/np.sqrt(np.convolve(y*y, np.ones(len(c)), "valid")*(c*c).sum()+1e-15)).max() > .9: return True
    return False

def meme_son(x, M, a, b):
    """Le film d'origine fait-il le même bruit au même moment ? On superpose les deux sons et on compare 5 bandes, à gauche, à droite et au milieu."""
    from scipy.signal import correlate, resample_poly
    r, t = M.bruit(a, b)
    if r is None or len(r) < SR//2: return False
    i = int(max(0, t+.15)*SR); n = min(len(x)-i, int((b-a+5.4)*SR)); y = x[i:i+n]; g = lambda z: resample_poly(z.mean(1), 1, 6); c = correlate(g(r), g(y)[:max(800, len(g(y)))], "full", "fft"); d = (int(c.argmax())-len(g(y))+1)*6; j = np.arange(len(y))+d; ok = (j >= 0) & (j < len(r)); y = y[ok]; r = r[j[ok]]; t0 = (i+np.flatnonzero(ok)[0])/SR if ok.any() else 0
    if len(y) < SR: return False
    e = max(range(-8, 9), key=lambda q: float((y[100+q:len(y)-100+q, 0]*r[100:len(r)-100, 0]).sum())); y = np.roll(y, -e, 0); pas = max(48, min(480, int((b-a)*SR/3))); k = np.arange(len(y)//pas)*pas/SR+t0; ev = (k >= a-.004) & (k <= b+.002); ctx = ((k < a-.03) | (k > b+.03)) & (np.abs(k-(a+b)/2) < max(1.2, b-a))
    if ev.sum() < 1 or ctx.sum() < 8: return False
    pire = 0
    for u, v in ((y[:, 0], r[:, 0]), (y[:, 1], r[:, 1]), (y.mean(1), r.mean(1))):
        for lo, hi in ((120, 600), (600, 2000), (2000, 6000), (6000, 12000), (12500, 18500)):
            p, q = db(puissance(filtre(u, lo, hi), pas)), db(puissance(filtre(v, lo, hi), pas)); fort = np.maximum(p, q) > -68; e_, c_ = ev & fort, ctx & fort
            if e_.sum() and c_.sum() > 5: pire = max(pire, abs(np.median((p-q)[e_])-np.median((p-q)[c_])))
    return pire < 5.5

def meme_image(Q, M, nom, a, b, z, ips):
    """Le film d'origine montre-t-il la même chose au même moment ? On superpose les images une par une."""
    i = M.plan((a+b)/2); u, v = (M.B[i], M.B[i+1]) if M.B[i+1]-M.B[i] < 5 else (max(M.B[i], a-1.2), min(M.B[i+1], b+1.2)); i0, i1 = int(round(u*ips)), int(round(v*ips)); cle = (i, i0, i1); M.vus = getattr(M, "vus", {})
    if cle not in M.vus: M.vus[cle] = M.film(i0/ips+.001, i1/ips+.06, 2*ips)
    S2 = M.vus[cle]; S = S2[::2]; n = min(len(S), i1-i0)
    if n < 6: return False
    C = Q["G"][i0:i0+n].astype(np.float32); T = np.stack([cv2.cvtColor(k, cv2.COLOR_BGR2GRAY) for k in S[:n]]).astype(np.float32); y0, y1 = M.Y0//4+4, (M.Y0+M.HI)//4-4; t = (np.arange(n)+i0)/ips; ev = (t >= a-.5/ips) & (t <= b+.5/ips); ctx = ((t < a-1.5/ips) | (t > b+1.5/ips)) & (np.abs(t-(a+b)/2) < .7+(b-a)/2)
    if ctx.sum() < 3 or not ev.any(): ctx = ~ev
    if ctx.sum() < 2 or not ev.any(): return False
    zone = (slice(y0, y1), slice(0, GW))
    if nom in ("Image gelée", "Saccade"):
        d = lambda G: np.r_[0, np.array([cv2.absdiff(G[k], G[k-1])[zone].mean() for k in range(1, n)])]; ds = d(T); return np.median(ds[ev]) < .35*max(.6, np.median(ds[ctx])) if nom == "Image gelée" else (ds[ev] < .3).mean() > .15
    if nom == "Flou soudain":
        net = lambda G: np.array([np.median(np.partition(np.abs(cv2.Laplacian(k[zone], cv2.CV_32F, ksize=1)).reshape(-1), -3000)[-3000:]) for k in G]); r = net(C)/np.maximum(net(T), 1); return np.median(r[ev]) > .72*np.median(r[ctx])
    if z: zone = (slice(max(0, z[1]//4), z[3]//4), slice(z[0]//4, z[2]//4))
    c = C[(slice(None),)+zone]; R = []
    G2 = np.stack([cv2.cvtColor(k, cv2.COLOR_BGR2GRAY) for k in S2]).astype(np.float32)
    for dec in (-2, -1, 0, 1, 2):
        z_ = G2[np.clip(2*np.arange(n)+dec, 0, len(G2)-1)]; A1, B1 = z_[ctx][:, y0:y1].reshape(-1)[::11], C[ctx][:, y0:y1].reshape(-1)[::11]; q = (A1//8).astype(int); nb = np.bincount(q, minlength=32); bon = nb > 30; ce, mo = np.arange(32)[bon]*8+4, (np.bincount(q, B1, 32)[bon]/nb[bon]); z_ = z_[(slice(None),)+zone]; R.append(np.abs(c-(np.interp(z_, ce, mo) if bon.sum() > 1 else z_)))      # nos réglages de lumière sont appris sur toute l'image, juste avant et juste après
    fixe = np.abs(c[ctx]-np.median(c[ctx], 0)).mean(0) < 9; ecrit = (np.median(np.min([r[ctx] for r in R], 0), 0) > 18) & fixe      # nos mots posés par-dessus (ils ne bougent pas) : on les juge à part
    if ecrit.sum() > 25 and np.percentile(np.abs(c[ev]-np.median(c[ctx], 0))[:, ecrit].mean(1), 75) > 45: return False
    if ecrit.mean() > .75: ecrit[:] = False
    e = np.min([r[:, ~ecrit].mean(1) for r in R], 0); m = np.median(e[ctx]); return np.percentile(e[ev], 75) < 1.7*m+2.5       # pas plus différent que le reste (un texte qui disparaît : voir textes_visibles)

_ef = {}
def film_clignote(M, a, b, zone, ips):
    """Le film d'origine clignote-t-il lui-même à cet endroit, à 3 images près (coups de feu, éclairs) ?"""
    i = M.plan((a+b)/2); cle = (id(M), i)
    if cle not in _ef:
        r = []
        for d in (.001, .5/ips):                                   # deux jeux d'images : la caméra du film peut être plus rapide que la nôtre
            S = M.film(M.B[i]+d, M.B[i+1]+.05, ips)
            if len(S) < 6: continue
            m = mesures(np.asarray(S)); g, l = etranges(m); r += [(u, v, None) for u, v, _ in g]+[(u, v, z) for u, v, _, z in l]+[(u, v, None) for u, v, _ in lumiere(m)[0]]
        _ef[cle] = r
    t = M.B[i]
    return any(u/ips+t < b+3/ips and v/ips+t > a-3/ips and (z is None or zone is None or (min(z[2], zone[2]) > max(z[0], zone[0]) and min(z[3], zone[3]) > max(z[1], zone[1]))) for u, v, z in _ef[cle])

def voulu(L, M, x, Q, ips):
    """Enlève ce que le film d'origine fait lui-même exprès (éclair de tir, bip du jeu…)."""
    R = []
    for al in L:
        if al["nom"] in ("Ligne au bord", "Ronflement"): R.append(al); continue
        if al["nom"] == "Bip":
            def dans_le_film(a, b): r, t = M.bruit(a, b); return r is not None and any(q[0]+t < b+.1 and q[1]+t > a-.1 for q in bips(r))
            reste = [k for k, (a, b) in enumerate(al["t"]) if not dans_le_film(a, b)]
        elif al["nom"] == "Bout d'un autre plan": reste = [k for k, (a, b) in enumerate(al["t"]) if min(min(abs(z-a), abs(z-b)) for z in M.B[1:-1] or [9e9]) < .6/ips]
        elif al["nom"] == "Craquement": reste = [k for k, (a, b) in enumerate(al["t"]) if not (bruit_du_film(x, M, a, b) or meme_son(x, M, a, b))]
        else: reste = [k for k, (a, b) in enumerate(al["t"]) if not (meme_son(x, M, a, b) if al["sens"] == "son" else meme_image(Q, M, al["nom"], a, b, al["zone"][k] if isinstance(al["zone"], list) else None, ips) or (al["nom"] in ("Ça clignote", "Lumière qui saute") and film_clignote(M, a, b, al["zone"][k] if isinstance(al["zone"], list) else None, ips)))]
        if reste: R.append(dict(al, t=[al["t"][k] for k in reste], zone=[al["zone"][k] for k in reste] if isinstance(al["zone"], list) else al["zone"], texte=al["texte"] if len(reste) == len(al["t"]) else re.sub(r" (à|de|:) \d.*", "", al["texte"])+" à "+dits([al["t"][k] for k in reste])))
    return R

def synchro(f, M):
    """Le son est-il en face de l'image, au millième de seconde ? (dans le film d'origine, il l'est)"""
    from scipy.signal import resample_poly, correlate
    x = resample_poly(son(f).mean(1), 1, 6); S = []
    for a, b, e in M.sons:
        for t in np.arange(a+.05, max(a+.06, min(b, len(x)/8000)-1.4), 1.5):
            y = x[int(t*8000):int((t+1.4)*8000)]; s0 = e["a"]+t-a-.3; r = resample_poly(son(M.S[e["s"]], max(0, s0), 2.).mean(1), 1, 6); c = correlate(r, y, "valid", "fft"); en = np.sqrt(np.convolve(r*r, np.ones(len(y)), "valid")*(y*y).sum()+1e-12); q = c/en; k = int(q.argmax())
            if q[k] > .45: S.append((t, (.3-k/8000+(0 if s0 >= 0 else s0))*1000, float(q[k])))
    I = []; ips = cadence(f)
    for i in range(len(M.P)):
        a, b = M.B[i], M.B[i+1]
        if b-a < .5: continue
        for t in (np.linspace(a+.25, b-.25, 3) if b-a > 1.2 else [(a+b)/2]):
            i0 = int(t*ips); C = images(f, max(0, i0/ips-.0005), 1.2/ips, f"crop=1080:{M.HI}:0:{M.Y0},scale=135:{M.HI//8}:flags=area", 135, M.HI//8, 1); F = M.film(i0/ips-.2, i0/ips+.2, 60, True)
            if not len(C) or len(F) < 20: continue
            m = lambda z: (lambda g: (g-g.mean())/(g.std()+1e-3))(cv2.resize(cv2.cvtColor(z, cv2.COLOR_BGR2GRAY), (68, 81)).astype(np.float32)[4:54]); c = m(C[0]); e = np.array([np.abs(m(z)-c).mean() for z in F]); k = int(e.argmin())
            if e[k] < .4 and np.percentile(e, 80) > 1.35*e[k]: I.append((t, (.2-k/60)*1000*1))
    return S, I

def compare(x, wav):
    """Le son du fichier fini contre le son sorti du montage : tout ce qui a changé en route (volume, morceau abîmé)."""
    r = son(wav); from scipy.signal import resample_poly, correlate
    a, b = (resample_poly(z.mean(1), 1, 6) for z in (x, r)); n = min(len(a), len(b)); c = correlate(a[:n], b[:n], "full", "fft"); k = np.arange(-n+1, n); m = np.abs(k) < 4000; d = int(k[m][c[m].argmax()])*6; y = x[d:] if d >= 0 else np.r_[np.zeros((-d, 2)), x]; n = min(len(y), len(r)); y, r = y[:n], r[:n]
    j = max(range(-8, 9), key=lambda q: float((y[100+q:n-100+q, 0]*r[100:n-100, 0]).sum())); y = np.roll(y, -j, 0); from scipy.signal import butter, sosfiltfilt; f5 = butter(6, 5000, fs=SR, output="sos"); y, r = (sosfiltfilt(f5, z, axis=0) for z in (y, r)); g = (y*r).sum()/((r*r).sum()+1e-9); w = SR//100; e, p = db(puissance(y-g*r, w).sum(1)), db(puissance(g*r, w).sum(1)); ec = e-np.maximum(p, -50); u = db(puissance(y, w).sum(1))-p
    L = [(i/100, z/100) for i, z in groupes(ec > -8, 6) if z-i >= 3 and ec[i:z].mean() > -9]; return L, (d+j)/48

def planche_loupe(f, L, sortie, maxi=24):
    """Pour chaque alerte de l'image : juste avant, pendant, juste après (et la zone agrandie). C'est ce que je regarde moi-même avant de signer."""
    from PIL import Image, ImageDraw, ImageFont
    C = [(a["nom"], t, (a["zone"] or [None]*99)[k] if isinstance(a["zone"], list) and a["zone"] and isinstance(a["zone"][0], (list, tuple)) else None) for a in L if a["sens"] == "image" for k, t in enumerate(a["t"][:8])][:maxi]
    if not C: return None
    P = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 17); T = []
    for nom, (a, b), z in C:
        g = []
        for t in (a-1/FPS, (a+min(b, a+.4))/2 if b-a > .1 else a, b if b-a < .5 else b+.05):
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t+.004):.4f}", "-i", f, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-"], capture_output=True).stdout
            i = Image.frombytes("RGB", (1080, 1920), r) if len(r) == 1080*1920*3 else Image.new("RGB", (1080, 1920))
            if z: x0, y0, x1, y1 = z; m = 90; i = i.crop((max(0, x0-m), max(0, y0-m), min(1080, x1+m), min(1920, y1+m)))
            i.thumbnail((150, 266)); g.append(i)
        c = Image.new("RGB", (464, 300), (18, 18, 22)); d = ImageDraw.Draw(c); d.text((6, 4), f"{nom} {a:.2f} s"+(f" ({(b-a)*1000:.0f} ms)" if b-a < 1 else ""), font=P, fill=(255, 220, 0)); [c.paste(i, (4+k*154, 28)) for k, i in enumerate(g)]; T.append(c)
    n = min(4, len(T)); m = -(-len(T)//n); S = Image.new("RGB", (n*464, m*300)); [S.paste(c, ((k % n)*464, k//n*300)) for k, c in enumerate(T)]; S.save(sortie, quality=88); return sortie

def lignes_ass(f):
    """Lignes d'un fichier de sous-titres → [(début, fin, texte)]"""
    S = lambda t: sum(float(k)*m for k, m in zip(t.split(":"), (3600, 60, 1))); L = []; nc = 9
    for l in open(f):
        if l.startswith("Format:") and "Text" in l: nc = l.count(",")
        if l.startswith("Dialogue:") and "\\p1" not in l: c = l[9:].strip().split(",", nc); L.append((S(c[1]), S(c[2]), re.sub(r"\{.*?\}", "", c[nc]).replace("\\N", " ").strip()))
    return L

def langue_ecrite(t):
    """Langue des mots à l'écran (la voix peut être en anglais et les sous-titres en français)."""
    m = re.findall(r"[a-zà-ÿñ']+", t.lower()); V = dict(fr="le la les des un une est et tu te ton pas que qui dans sur il on nous vous pour avec c'est t'as je mais ou où du".split(), es="el los las un una es y tu tus no que quien en con para por está sin cuando pero de del más se te lo al".split(), en="the a an is and you your not that who in on with for it we are but or of to this".split())
    return max(V, key=lambda k: sum(w in V[k] for w in m)+(k == "fr")*.5)

def analyse_textes(f, d, Q, F, ass, genre, langue, ips, N):
    L = []
    if ass:
        t = textes_visibles(F, ass, ips); t and L.append(A("image", "Texte caché", t, "un texte prévu n'est pas à l'écran à "+dits(t), True, [(60, 130, 1020, 390) if u < 0 else (60, 1290, 1020, 1580) for u, _ in t]))
        for u, mot, pr, msg, ligne in orthographe([(a, x) for a, _, x in lignes_ass(ass) if x], langue_ecrite(' '.join(x for *_, x in lignes_ass(ass)))): L.append(A("image", "Faute d'écriture", [(u, u+.5)], f"« {mot} » dans « {ligne} »"+(f" → {' / '.join(pr)}" if pr else "")+f" ({msg})", False))
    mal = {}
    for (w, _), v in N.items():
        for t, mot, x0, y0, x1, y1 in v:
            q = mal_places(x0, y0, x1, y1); k = re.search(INTERDITS, mot, re.I)
            if k and genre != "pub": mal.setdefault(("Mot interdit", mot, "ce mot ne doit jamais être à l'écran"), []).append((t, (x0, y0, x1, y1)))
            if q and (len(v) > 1 or y1-y0 > 34): mal.setdefault(("Texte mal placé", mot, q), []).append((t, (x0, y0, x1, y1)))
    for (nom, mot, q), v in mal.items(): L.append(A("image", nom, [(v[0][0], v[-1][0]+.1)], f"« {mot} » {q} à {v[0][0]:.1f} s", nom == "Mot interdit" or (genre != "pub" and "légende" in q), [v[0][1]]))
    return L

def yeux(f, t, z):
    """24/12 : un personnage de dessin animé qui cligne des yeux n'est pas un défaut. Avant : 1 à 3 grands yeux (blanc autour d'un iris sombre, à la même hauteur) ; pendant : la paupière cache le blanc."""
    import cv2
    d = lambda u: images(f, max(0, u), .2, w=540, h=960, n=1)
    a, m = d(t[0]-.09), d((t[0]+t[1])/2)
    if not len(a) or not len(m): return False
    y0, y1, x0, x1 = [int(v) for v in (max(0, z[1]/2-30), z[3]/2+30, max(0, z[0]/2-30), z[2]/2+30)]
    a, m = a[0][y0:y1, x0:x1].astype(int), m[0][y0:y1, x0:x1].astype(int); blanc = lambda i: ((i.min(2) > 135) & (i.max(2)-i.min(2) < 60)).astype(np.uint8)
    B, C = blanc(a), blanc(m); n, g, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(B, np.ones((13, 13), np.uint8))); o = []
    if (st[1:, 4] > 200).sum() > 5: return False                                                              # beaucoup de petites taches blanches : du texte
    for k in range(1, n):
        q = ((g == k) & (B > 0)).astype(np.uint8)
        if q.sum() < 350: continue
        p = np.argwhere(q)[:, ::-1].astype(np.int32); H = np.zeros_like(B); cv2.fillConvexPoly(H, cv2.convexHull(p), 1); H = H > 0; h, w = np.ptp(p[:, 1])+1, np.ptp(p[:, 0])+1
        if H.sum() < 1400 or not .4 < w/h < 2.6: continue
        noir = (a.max(2)[H] < 95).mean(); pris = q.sum()/H.sum()
        if noir < .15 or not .12 < pris < .75: continue                                                       # un iris sombre au milieu du blanc
        if C[q > 0].sum() > .72*q.sum(): continue                                                             # le blanc est resté : l'œil n'a pas bougé
        o.append((p[:, 1].mean(), h, H.sum()))
    return len(o) == 1 or any(abs(p[0]-q[0]) < .8*max(p[1], q[1]) and .3 < p[2]/q[2] < 3.3 for i, p in enumerate(o) for q in o[:i])

def importance(L, N, M):
    """Un petit détail qui cligne dans le décor (des yeux, une étincelle) : à regarder. Un texte ou un gros morceau d'écran : défaut. Un « bip » sans film d'origine : peut être voulu."""
    R = []
    for al in L:
        if al["nom"] == "Bip" and not M: al = dict(al, grave=False)
        if al["nom"] == "Ça clignote" and isinstance(al["zone"], list):
            def gros(t, z): return (z[2]-z[0])*(z[3]-z[1]) >= 8*180*160 or any(abs(u-(t[0]+t[1])/2) < 1.3 and min(x1, z[2]) > max(x0, z[0]) and min(y1, z[3]) > max(y0, z[1]) for v in N.values() for u, _, x0, y0, x1, y1 in v)
            k = [gros(t, z) for t, z in zip(al["t"], al["zone"])]
            for oui in (True, False):
                q = [i for i, g in enumerate(k) if g == oui]
                if q: R.append(dict(al, t=[al["t"][i] for i in q], zone=[al["zone"][i] for i in q], grave=oui, texte=("un texte ou un grand morceau d'écran disparaît" if oui else "un petit détail change")+" 1 à 3 images à "+dits([al["t"][i] for i in q])))
            continue
        R.append(al)
    return R

def tout(f, montage=None, ass=None, genre="pub", langue="fr", chrono=False):
    import time; T0 = time.time(); dit = lambda q: chrono and print(f"  loupe {time.time()-T0:5.1f} s {q}", file=sys.stderr, flush=True)
    x = son(f); ips = cadence(f); F = images(f, fps=ips); Q = mesures(F); dit("lu"); L = ecoute(x); dit("oreilles"); L += analyse_image(f, Q, ips); dit("yeux"); M = None
    if montage:
        M = Montage(montage); L = voulu(L, M, x, Q, ips); dit("comparé au film"); S, I = synchro(f, M); wav = M.J["sortie"]+"_son.wav"; ass = ass or (M.J["sortie"]+".ass" if os.path.exists(M.J["sortie"]+".ass") else None)
        if S and I:
            s, i = float(np.median([q[1] for q in S])), float(np.median([q[1] for q in I])); d = s-i
            if abs(d) > 45: L.append(A("son", "Son décalé", [(0, M.B[-1])], f"le son arrive {abs(d):.0f} ms trop {'tard' if d > 0 else 'tôt'} par rapport à l'image", True))
        if os.path.exists(wav):
            t, d = compare(x, wav); t = [(a+d/1000, b+d/1000) for a, b in t]
            t = [q for q in t if not any(a["sens"] == "son" and any(u-.1 <= q[1] and v+.1 >= q[0] for u, v in a["t"] if v-u < 12) for a in L)]
            if t: L.append(A("son", "Son abîmé", t, "le son du fichier n'est plus celui du montage à "+dits(t), True))
            if abs(d) > 45 and not any(a["nom"] == "Son décalé" for a in L): L.append(A("son", "Son décalé", [(0, M.B[-1])], f"tout le son est décalé de {d:.0f} ms", True))
        dit("son comparé")
    for i, al in enumerate(L):                                                                                # un clin d'œil n'est pas un défaut
        if al["nom"] == "Ça clignote" and isinstance(al["zone"], list):
            q = [k for k, (t, z) in enumerate(zip(al["t"], al["zone"])) if not yeux(f, t, z)]; L[i] = dict(al, t=[al["t"][k] for k in q], zone=[al["zone"][k] for k in q])
    L = [al for al in L if al["t"]]
    N = textes_ecran(f, len(F)/ips); L = importance(L, N, M)+analyse_textes(f, len(F)/ips, Q, F, ass, genre, langue, ips, N); dit("textes")
    if genre != "pub":
        for a, b, p, z, g in sang(f): L.append(A("image", "Sang", [(a, b)], f"tache de sang à {a:.1f} s (sûr à {p*100:.0f} %)", g, [z]))
        dit("sang")
    return L

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("video"); p.add_argument("--montage"); p.add_argument("--ass"); p.add_argument("--type", default="pub"); p.add_argument("--langue", default="fr"); p.add_argument("--json"); p.add_argument("--chrono", action="store_true"); o = p.parse_args()
    L = tout(o.video, o.montage, o.ass, o.type, o.langue, o.chrono); L.sort(key=lambda a: (not a["grave"], a["t"][0][0] if a["t"] else 0))
    try: planche_loupe(o.video, L, os.path.splitext(o.video)[0]+"_loupe.jpg")
    except Exception as e: print("planche ratée :", e, file=sys.stderr)
    if o.json: json.dump(L, open(o.json, "w"), ensure_ascii=False, indent=1)
    for a in L: print("❌" if a["grave"] else "⚠️", a["nom"], "—", a["texte"])
