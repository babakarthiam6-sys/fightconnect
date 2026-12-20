#!/usr/bin/env python3
"""L'OUÏE. Écoute une vidéo ou un son, sur la machine (rien n'est envoyé en ligne).
Ce qu'elle entend :
  - les mots, au mot près (faster-whisper) ;
  - les PHRASES, avec leur vrai début et leur vraie fin mesurés sur la voix (pas sur l'estimation de whisper,
    qui avance ou retarde la fin des mots : c'est ce qui coupait les gens au milieu d'une phrase) ;
  - les POINTS DE COUPE SÛRS : les silences entre deux phrases, là où on peut couper sans couper personne ;
  - QUI parle (voix A, B, C…), par empreinte de voix (WavLM) ;
  - les SONS : parole, musique, coups de feu, explosions, rires, cris, moteurs… (AST, AudioSet) ;
  - le TYPE de passage : dialogue (clip 30-45 s) ou combat (clip 10-15 s) ;
  - les MOMENTS FORTS (pics de volume).
Usage : ecouter.py SOURCE [--debut A --fin B] [--langue fr] [--modele small] [--sortie DIR] [--sans-voix] [--sans-sons]
Fonction pour les autres outils : from ecouter import coupe_sure  →  coupe_sure(src, t) dit si couper à t coupe quelqu'un."""
import argparse, json, os, sys, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcrire import extraire, transcrire

SR = 16000; PAS = 0.01  # enveloppe toutes les 10 ms

# ---------- énergie de la voix ----------
def enveloppe(x):
    from scipy.signal import butter, sosfiltfilt
    sos = butter(4, [250, 3800], btype="band", fs=SR, output="sos")
    v = sosfiltfilt(sos, x) if len(x) > 100 else x
    n = int(SR*PAS); k = len(v)//n
    rms = np.sqrt((v[:k*n].reshape(k, n)**2).mean(axis=1) + 1e-12)
    db = 20*np.log10(rms + 1e-9)
    return db

def seuil_voix(db):
    plancher = np.percentile(db, 10); haut = np.percentile(db, 90)
    return plancher + max(6.0, (haut - plancher)*0.25)

def vraie_fin(db, s, t, lim=0.7, tenue=0.15):
    """Premier instant après t où la voix reste sous le seuil pendant `tenue` secondes."""
    i = int(t/PAS); j_max = min(len(db), int((t+lim)/PAS)); need = int(tenue/PAS)
    while i < j_max:
        if (db[i:i+need] < s).all(): return i*PAS
        i += 1
    return j_max*PAS

def vrai_debut(db, s, t, lim=0.5, tenue=0.1):
    i = int(t/PAS); j_min = max(0, int((t-lim)/PAS)); need = int(tenue/PAS)
    while i > j_min:
        if (db[max(0, i-need):i] < s).all(): return i*PAS
        i -= 1
    return j_min*PAS

# ---------- phrases ----------
def phrases(mots, db, s, decal):
    out, cur = [], []
    for k, m in enumerate(mots):
        cur.append(m)
        nxt = mots[k+1] if k+1 < len(mots) else None
        gap = (nxt["debut"] - m["fin"]) if nxt else 9
        if gap >= 0.35 or (re.search(r"[.!?…]$", m["mot"]) and gap >= 0.04) or not nxt:
            out.append(cur); cur = []
    res = []
    for ph in out:
        a = ph[0]["debut"]-decal; b = ph[-1]["fin"]-decal
        res.append({"debut": round(vrai_debut(db, s, a)+decal, 2), "fin": round(vraie_fin(db, s, b)+decal, 2),
                    "texte": " ".join(m["mot"] for m in ph).replace(" '", "'").replace(" -", "-")})
    # deux phrases ne se chevauchent pas
    for i in range(1, len(res)):
        if res[i]["debut"] < res[i-1]["fin"]:
            mid = round((res[i]["debut"]+res[i-1]["fin"])/2, 2); res[i-1]["fin"] = mid; res[i]["debut"] = mid
    return res

def coupes(ph, db, s, decal, a, b):
    """Silences entre phrases = points de coupe sûrs (milieu du creux le plus bas)."""
    pts = []
    bornes = [(a, ph[0]["debut"])] if ph else [(a, b)]
    bornes += [(ph[i]["fin"], ph[i+1]["debut"]) for i in range(len(ph)-1)]
    if ph: bornes.append((ph[-1]["fin"], b))
    for x, y in bornes:
        if y - x < 0.08: continue
        i, j = int((x-decal)/PAS), int((y-decal)/PAS)
        seg = db[i:j] if j > i else db[i:i+1]
        k = int(np.argmin(seg)) if len(seg) else 0
        pts.append({"t": round(decal + (i+k)*PAS, 2), "silence": round(y-x, 2)})
    return pts

# ---------- qui parle ----------
def voix(x, ph, decal):
    import torch
    from transformers import AutoFeatureExtractor, WavLMForXVector
    fe = AutoFeatureExtractor.from_pretrained("microsoft/wavlm-base-plus-sv"); m = WavLMForXVector.from_pretrained("microsoft/wavlm-base-plus-sv").eval()
    emb, idx = [], []
    for i, p in enumerate(ph):
        a, b = int((p["debut"]-decal)*SR), int((p["fin"]-decal)*SR)
        if b - a < int(0.7*SR): continue
        with torch.no_grad():
            e = m(**fe(x[a:b], sampling_rate=SR, return_tensors="pt")).embeddings[0].numpy()
        emb.append(e/np.linalg.norm(e)); idx.append(i)
    if not emb: return
    if len(emb) == 1: ph[idx[0]]["voix"] = "A"; return
    from sklearn.cluster import AgglomerativeClustering
    lab = AgglomerativeClustering(n_clusters=None, distance_threshold=0.25, metric="cosine", linkage="average").fit_predict(np.array(emb))
    ordre = {}
    for l in lab: ordre.setdefault(l, "ABCDEFGHIJ"[len(ordre)])
    for i, l in zip(idx, lab): ph[i]["voix"] = ordre[l]

# ---------- sons ----------
SONS = {"Speech": "parole", "Music": "musique", "Gunshot, gunfire": "coups de feu", "Machine gun": "rafale", "Explosion": "explosion",
        "Laughter": "rires", "Screaming": "cris", "Shout": "cris", "Applause": "applaudissements", "Siren": "sirène",
        "Vehicle": "véhicule", "Helicopter": "hélicoptère", "Engine": "moteur", "Footsteps": "pas", "Glass": "verre",
        "Silence": "silence", "Wind": "vent", "Rain": "pluie", "Crowd": "foule", "Sound effect": "effet sonore", "Telephone": "téléphone"}
def sons(x, decal):
    import torch
    from transformers import ASTFeatureExtractor, ASTForAudioClassification
    nom = "MIT/ast-finetuned-audioset-10-10-0.4593"
    fe = ASTFeatureExtractor.from_pretrained(nom); m = ASTForAudioClassification.from_pretrained(nom).eval()
    labels = m.config.id2label; res = []
    for k in range(0, max(1, int(np.ceil(len(x)/SR))), 1):
        w = x[k*SR:(k+2)*SR]
        if len(w) < SR//2: break
        with torch.no_grad():
            p = torch.sigmoid(m(**fe(w, sampling_rate=SR, return_tensors="pt")).logits[0]).numpy()
        vus = sorted({SONS[labels[i]] for i in np.argsort(-p)[:12] if p[i] >= 0.15 and labels[i] in SONS})
        res.append({"t": round(decal+k, 1), "sons": vus})
    return res

def type_passage(sn, ph, duree):
    mots_s = sum(len(p["texte"].split()) for p in ph)/max(duree, 1)
    if not sn: return ("dialogue", "clip LONG : 30-45 s, un seul morceau, coupes entre deux phrases") if mots_s > 1.2 else ("inconnu", "")
    n = len(sn); f = lambda *ks: sum(1 for s in sn if any(k in s["sons"] for k in ks))/n
    combat = f("coups de feu", "rafale", "explosion", "cris"); parole = f("parole")
    mots_s = sum(len(p["texte"].split()) for p in ph)/max(duree, 1)
    if combat >= 0.25 and combat > parole*0.6: return "combat", "clip COURT : 10-15 s"
    if parole >= 0.4 or mots_s > 1.2: return "dialogue", "clip LONG : 30-45 s, un seul morceau, coupes entre deux phrases"
    if f("musique") >= 0.5: return "musique / ambiance", "clip court, sur le rythme"
    return "mixte", "selon le moment fort"

def forts(db, decal, n=3):
    lis = np.convolve(db, np.ones(50)/50, mode="same"); lis[:100] = -999; lis[-100:] = -999; res = []
    for i in np.argsort(-lis):
        t = decal + i*PAS
        if all(abs(t-r) > 3 for r in res): res.append(round(t, 1))
        if len(res) >= n: break
    return sorted(res)

# ---------- pour les autres outils ----------
def coupe_sure(src, t, modele="large-v3-turbo"):
    """Dit si couper à t coupe quelqu'un. Renvoie (sur, meilleur_t).
    Un point sûr = voix sous le seuil ET hors de tout mot (transcription précise autour de t).
    1) vrai silence de 0,24 s ; 2) respiration de 0,1 s ; 3) frontière entre deux mots, au creux de voix le plus bas."""
    a = max(0, t-1.5); b = t+1.5
    x = extraire(src, a, b); db = enveloppe(x); s = seuil_voix(db); n = len(db)
    ms = transcrire(src, modele, None, a, b)["mots"]
    if ms and ms[0]["debut"] < a - 0.5:
        for m in ms: m["debut"] += a; m["fin"] += a
    ms = [m for m in ms if re.search(r"\w", m["mot"])]
    dans = np.zeros(n, bool)
    for m in ms:
        dans[max(0, int((m["debut"]+0.03-a)/PAS)):max(0, int((m["fin"]-0.03-a)/PAS))] = True
    i = int((t-a)/PAS)
    def ok(j, mg):
        m = int(mg/PAS); return 0 <= j-m and j+m < n and (db[j-m:j+m] < s).all() and not dans[j-m:j+m].any()
    def fin_phrase(tt):
        """Le mot juste avant tt finit-il une phrase ?"""
        av = [m for m in ms if m["fin"] <= tt-0.08]   # 0,08 s de marge : whisper se trompe de ± 0,1 s sur la fin des mots
        return bool(av) and bool(re.search(r"[.!?…]$", av[-1]["mot"])) and not any(m["debut"] < tt < m["fin"] for m in ms)
    cands = []  # (score, t)
    for j in range(n):
        tt = a + j*PAS
        if abs(tt-t) > 1.4: continue
        if ok(j, 0.12): cands.append((abs(tt-t) + (0 if fin_phrase(tt) else 0.6), tt))
        elif ok(j, 0.05): cands.append((abs(tt-t) + 0.2 + (0 if fin_phrase(tt) else 0.6), tt))
    # phrases collées : frontière après un mot qui finit une phrase, au creux de voix le plus bas
    for k in range(len(ms)-1):
        if not re.search(r"[.!?…]$", ms[k]["mot"]): continue
        x0, x1 = ms[k]["fin"]-0.05, ms[k+1]["debut"]+0.05
        if ms[k+1]["fin"] - ms[k+1]["debut"] < 0.06: x1 += 0.25   # mot « écrasé » par whisper : son vrai début est plus tard
        u, v = max(0, int((x0-a)/PAS)), min(n-1, int((x1-a)/PAS))
        if v <= u: continue
        q = u + int(np.argmin(db[u:v+1])); tt = max(a+q*PAS, ms[k]["fin"]+0.08)
        if abs(tt-t) <= 1.4: cands.append((abs(tt-t) + 0.3, tt))
    if not cands: return False, None
    sc, tt = min(cands)
    return bool(abs(tt-t) < 0.03), round(float(tt), 2)

def fmt(t): return f"{int(t//60):02d}:{t%60:05.2f}"

def main():
    import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import file_lourde; file_lourde.attendre(_o.path.basename(__file__))
    p = argparse.ArgumentParser(); p.add_argument("source"); p.add_argument("--debut", type=float, default=None); p.add_argument("--fin", type=float, default=None)
    p.add_argument("--langue", default=None); p.add_argument("--modele", default="small"); p.add_argument("--sortie", default=None)
    p.add_argument("--sans-voix", action="store_true"); p.add_argument("--sans-sons", action="store_true")
    o = p.parse_args()
    a = o.debut or 0.0; x = extraire(o.source, o.debut, o.fin); b = a + len(x)/SR
    db = enveloppe(x); s = seuil_voix(db)
    tr = transcrire(o.source, o.modele, o.langue, o.debut, o.fin)
    mots = tr["mots"]
    if mots and o.debut and mots[0]["debut"] < a - 0.5:  # transcrire a rendu des temps relatifs
        for m in mots: m["debut"] += a; m["fin"] += a
    ph = phrases(mots, db, s, a) if mots else []
    cp = coupes(ph, db, s, a, a, b)
    if ph and not o.sans_voix: voix(x, ph, a)
    sn = [] if o.sans_sons else sons(x, a)
    typ, conseil = type_passage(sn, ph, b-a)
    fo = forts(db, a)
    out = o.sortie or os.path.dirname(os.path.abspath(o.source))
    r = {"source": o.source, "debut": a, "fin": round(b, 2), "langue": tr["langue"], "phrases": ph, "coupes_sures": cp,
         "sons": sn, "type": typ, "conseil": conseil, "moments_forts": fo}
    json.dump(r, open(os.path.join(out, "ecoute.json"), "w"), ensure_ascii=False, indent=1)
    L = [f"OUÏE — {os.path.basename(o.source)} [{fmt(a)} → {fmt(b)}] · langue {tr['langue']}",
         f"Type : {typ} → {conseil}", f"Moments forts (volume) : {', '.join(fmt(t) for t in fo)}", "", "PHRASES (vrai début → vraie fin, qui parle) :"]
    for q in ph: L.append(f"  [{fmt(q['debut'])} → {fmt(q['fin'])}] {q.get('voix','?')} : « {q['texte']} »")
    L += ["", "COUPES SÛRES (personne ne parle) :", "  " + " · ".join(f"{fmt(c['t'])} ({c['silence']} s)" for c in cp)]
    if sn:
        L += ["", "SONS (par seconde) :"]
        prev = None
        for z in sn:
            k = ", ".join(z["sons"]) or "—"
            if k != prev: L.append(f"  {fmt(z['t'])} {k}"); prev = k
    txt = "\n".join(L); open(os.path.join(out, "ecoute.txt"), "w").write(txt + "\n"); print(txt)

if __name__ == "__main__": main()
