#!/usr/bin/env python3
"""Recale une nouvelle voix sur une ancienne (même texte, autre personne), syllabe par syllabe, pour garder les bouches déjà dessinées (24/12).
caler(neuf, ancien, sr) → son de la même durée que l'ancien. DTW sur le spectre + étirement WSOLA (hauteur de voix inchangée)."""
import numpy as np
from scipy.signal import stft, resample_poly
def _traits(x, sr, h=.01):
    y = resample_poly(x, 16000, sr) if sr != 16000 else x
    f, t, S = stft(np.pad(y, 200), 16000, nperseg=400, noverlap=400-int(h*16000), nfft=512); P = np.abs(S)**2
    m = 2595*np.log10(1+f/700); c = np.linspace(m[2], m[-1], 28); B = np.maximum(0, 1-np.abs(m[None]-c[:, None])/(c[1]-c[0])); L = np.log(B@P+1e-7)
    e = np.log(P.sum(0)+1e-7); act = e > np.percentile(e, 95)-5.5
    L = (L-L[:, act].mean(1, keepdims=True))/(L[:, act].std(1, keepdims=True)+.3); e = np.clip((e-np.percentile(e, 95))/3, -2.2, .3)
    d = np.gradient(L, axis=1); return np.vstack([L*.55, d*.9, e[None]*5.0, np.gradient(e)[None]*9]).T
def chemin(A, B, coin=.12):
    """A = ancien (temps de sortie), B = neuf. Renvoie pour chaque pas de A la position dans B."""
    n, m = len(A), len(B); C = np.sqrt(((A[:, None]-B[None])**2).sum(2)); i, j = np.mgrid[0:n, 0:m]; C = C+18*np.maximum(0, np.abs(i/n-j/m)-coin)
    D = np.full((n+2, m+2), np.inf); D[1, 1] = 0; K = np.zeros((n+2, m+2), int)
    for a in range(2, n+2):
        c = C[a-2]
        for b in range(2, m+2):
            o = (D[a-1, b-1], D[a-2, b-1]+.6*C[a-3, b-2]+.25 if a > 2 else np.inf, D[a-1, b-2]+.6*c[b-3]+.25 if b > 2 else np.inf); k = int(np.argmin(o)); D[a, b] = o[k]+c[b-2]; K[a, b] = k
    a, b = n+1, m+1; P = []
    while a > 1 and b > 1:
        P.append((a-2, b-2)); k = K[a, b]; a, b = ((a-1, b-1), (a-2, b-1), (a-1, b-2))[k]
    P = np.array(P[::-1], float); return np.interp(np.arange(n), P[:, 0], P[:, 1])
def caler(neuf, ancien, sr, vmin=.78, vmax=1.32, lissage=13):
    A, B = _traits(ancien, sr), _traits(neuf, sr); p = chemin(A, B); q = np.convolve(np.pad(p, lissage, mode="reflect", reflect_type="odd"), np.hanning(2*lissage+1)/np.hanning(2*lissage+1).sum(), "valid")
    v = np.clip(np.gradient(q), vmin, vmax); q = q[0]+np.concatenate([[0], np.cumsum(v[:-1])]); q *= min(1.0, (len(B)-1)/max(q[-1], 1))   # vitesse bornée : jamais d'accéléré ridicule
    return etirer(neuf, q, len(ancien), sr), v
def etirer(neuf, q, N, sr):
    """q[i] = où lire dans neuf (en centièmes de seconde) au centième i de la sortie."""
    F = int(.032*sr)//2*2; H = F//2; W = np.hanning(F+1)[:F]; R = int(.009*sr); x = np.pad(np.asarray(neuf, float), (F+R, 2*F+2*R)); o = np.zeros(N+2*F); w = np.zeros(N+2*F); prev = None
    for k in range(0, N+H, H):
        c = min(len(x)-F-R-2, int(round(np.interp(k/sr*100, np.arange(len(q)), q)*sr/100))+F+R-H)
        if prev is None: d = 0
        else:
            t = x[prev+H:prev+H+F]; s = np.lib.stride_tricks.sliding_window_view(x[c-R:c+R+F], F)[::3]; z = (s@t)/(np.sqrt((s**2).sum(1))+1e-6); d = 3*int(np.argmax(z))-R
        c = max(0, min(len(x)-2*F, c+d)); fini = prev is not None and c <= prev; o[k:k+F] += 0 if fini else x[c:c+F]*W; w[k:k+F] += W; prev = c   # au bout du son : silence, jamais une répétition
    return (o/np.maximum(w, .2))[H:H+N].astype(np.float32)
def caler_mots(neuf, ancien, sr, ancres, vmin=.7, vmax=1.45):
    """ancres = [(temps dans l'ancien, temps dans le neuf)...] : débuts de mots. Pour les phrases où le spectre ne suffit pas."""
    n = int(np.ceil(len(ancien)/sr*100)); A = [(0., 0.)]+[a for a in ancres if a[0] > .03]+[(len(ancien)/sr, len(neuf)/sr)]; A = np.array(A)*100
    q = np.interp(np.arange(n), A[:, 0], A[:, 1]); k = np.hanning(13); q = np.convolve(np.pad(q, 6, mode="reflect", reflect_type="odd"), k/k.sum(), "valid"); v = np.clip(np.gradient(q), vmin, vmax)
    return etirer(neuf, q[0]+np.concatenate([[0], np.cumsum(v[:-1])]), len(ancien), sr), v
