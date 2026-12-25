#!/usr/bin/env python3
"""ACCENT (24/12, Mbaye : « On dirait qu'ils parlent espagnol et anglais en même temps ») : chaque phrase doit être reconnue dans SA langue.
Étalonnage : 24 phrases courtes d'un vrai Espagnol = 0,79 à 1,00 (moyenne 0,99) ; la pub refusée = 6 phrases sur 17 sous 0,5 (« Sin papel y sin app » = anglais à 0,86).
accent.py FICHIER langue            → note chaque phrase. Utilisé par controle.py."""
import os, subprocess, sys
import numpy as np
SR = 16000; _m = None
def modele():
    global _m
    if _m is None:
        from faster_whisper import WhisperModel
        _m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("OMP_NUM_THREADS", 4)))
    return _m
def langue(y):
    """(probabilité de chaque langue) pour un bout de son 16 kHz."""
    return dict(modele().detect_language(y.astype(np.float32))[2])
def phrases(mots, trou=.28, maxi=6.0):
    """Regroupe les mots en phrases : nouveau groupe après un silence, une ponctuation finale, ou 6 s."""
    G = []
    for m in mots:
        if G and m["a"]-G[-1][-1]["b"] < trou and m["b"]-G[-1][0]["a"] < maxi and not G[-1][-1]["mot"].rstrip("»\"").endswith((".", "!", "?", "…")): G[-1].append(m)
        else: G.append([m])
    while len(G) > 1:                                                           # une phrase trop courte (< 0,9 s) ne prouve rien : on la colle à sa voisine la plus proche
        c = [i for i, g in enumerate(G) if g[-1]["b"]-g[0]["a"] < .9]
        if not c: break
        i = c[0]; av = G[i][0]["a"]-G[i-1][-1]["b"] if i else 9; ap = G[i+1][0]["a"]-G[i][-1]["b"] if i+1 < len(G) else 9
        if min(av, ap) > .8: G.pop(i); continue                                   # seule au milieu d'un silence : pas jugée
        j = i-1 if av <= ap else i; G[j:j+2] = [G[j]+G[j+1]]
    return G
FEN = ((.03, .05), (.1, .2), (.06, .12), (.03, .2), (.1, .05), (0., .1))
def stable(y):
    """(25/12) une seule fenêtre peut mentir : la même phrase passait de 0,26 à 0,64 selon le silence autour. Moyenne sur 6 fenêtres un peu décalées."""
    T = {}
    for q, w in FEN:
        for k, v in langue(np.concatenate([np.zeros(int(q*SR), np.float32), y, np.zeros(int(w*SR), np.float32)])).items(): T[k] = T.get(k, 0)+float(v)/len(FEN)
    return T
def juger(x, mots, lg):
    R = []
    for g in phrases(mots):
        a, b = max(0, g[0]["a"]-.12), g[-1]["b"]+.15; y = x[int(a*SR):int(b*SR)]
        if len(y) < .8*SR: continue
        d = langue(y)
        if d.get(lg, 0) < .8: d = stable(y)
        autre = max((k for k in d if k != lg), key=d.get); R.append(dict(a=a, b=b, texte=" ".join(m["mot"] for m in g), p=float(d.get(lg, 0)), autre=autre, q=float(d[autre])))
    return R
# --- étalon (24/12 23h48) : une phrase très courte peut tromper le test même dite par un vrai Espagnol (« Paco, ponme un bocata » = 0,01 à 0,93 selon la voix).
# Avant de condamner une phrase, on la fait dire par des voix de référence du pays (Piper, apprises sur de vrais Espagnols) : si elles échouent aussi, la phrase n'est pas jugeable.
ETALON = {"es": [("es_ES-davefx-medium", None), ("es_ES-sharvard-medium", 0), ("es_ES-sharvard-medium", 1), ("es_ES-carlfm-x_low", None)]}
DOSSIER = os.environ.get("PIPER", "/root/outils/piper")
def etalon(texte, lg):
    """note moyenne des voix de référence sur CE texte (None si pas de voix de référence)"""
    if lg not in ETALON or not os.path.isdir(DOSSIER): return None
    import json; cf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "etalon_cache.json"); cle = lg+"|"+" ".join(texte.lower().split()); C_ = json.load(open(cf)) if os.path.exists(cf) else {}
    if cle in C_: return C_[cle]
    try:
        import warnings; warnings.simplefilter("ignore")
        try: from piper_tts import PiperVoice, SynthesisConfig
        except Exception: from piper import PiperVoice, SynthesisConfig
        from scipy.signal import resample_poly
        import math; N = []
        for nom, sp in ETALON[lg]:
            f = f"{DOSSIER}/{nom}.onnx"
            if not os.path.exists(f): continue
            v = PiperVoice.load(f)
            for ls in (1.0, 1.2):
                C = list(v.synthesize(texte, syn_config=SynthesisConfig(speaker_id=sp, length_scale=ls))); y = np.concatenate([c.audio_float_array for c in C]); sr = C[0].sample_rate; g = math.gcd(sr, SR); y = resample_poly(y, SR//g, sr//g); N.append(float(stable(y.astype(np.float32)).get(lg, 0)))
        if not N: return None
        C_[cle] = float(np.mean(N)); json.dump(C_, open(cf, "w"), ensure_ascii=False, indent=1); return C_[cle]
    except Exception as e: print("étalon impossible :", e, file=sys.stderr); return None
def verdict(R, lg, x=None):
    """(mauvaises phrases, phrases pas jugeables seules).
    Sous 0,5 = mauvaise, SAUF si trois choses sont vraies : les voix de référence du pays échouent aussi sur ces mots (< 0,65), la nôtre fait au moins aussi bien qu'elles (90 %),
    et la même personne est bien reconnue (0,8) quand on ajoute la phrase d'à côté."""
    F, D = [], []
    for i, r in enumerate(R):
        if r["p"] >= .5: continue
        r["etalon"] = e = etalon(r["texte"], lg); r["avec"] = None
        if x is not None:
            for j in (i+1, i-1):
                if 0 <= j < len(R):
                    a, b = min(r["a"], R[j]["a"]), max(r["b"], R[j]["b"])
                    if max(r["a"], R[j]["a"])-min(r["b"], R[j]["b"]) < .9: r["avec"] = max(r["avec"] or 0, float(stable(x[int(a*SR):int(b*SR)]).get(lg, 0)))
        (D if e is not None and e < .65 and r["p"] >= .9*e and (x is None or (r["avec"] or 0) >= .8) else F).append(r)
    return F, D
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import controle
    f, lg = sys.argv[1], sys.argv[2]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    mots, _ = controle.ecouter(x, lg); R = juger(x, mots, lg)
    for r in R: print(f"{r['a']:6.2f} {r['p']:.2f} {r['autre']} {r['q']:.2f}  {r['texte'][:90]}")
    F, D = verdict(R, lg, x)
    for r in F: print("MAUVAISE", round(r["p"], 2), "référence", r["etalon"], "avec la voisine", r["avec"], r["texte"])
    for r in D: print("PAS JUGEABLE SEULE", round(r["p"], 2), "référence", round(r["etalon"], 2), "avec la voisine", round(r["avec"] or 0, 2), r["texte"])
    p = np.array([r["p"] for r in R]); print(f"{len(R)} phrases, sous 0,5 : {(p<.5).sum()}, sous 0,8 : {(p<.8).sum()}, moyenne {p.mean():.2f}")
