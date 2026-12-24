#!/usr/bin/env python3
"""LES PIÈGES (24/12, Mbaye : « Je veux que ton outil d'analyse soit plus performant que mes yeux et mes oreilles »).
On cache des défauts minuscules dans des vidéos PROPRES, à des moments connus, puis on regarde si controle.py les trouve.
C'est la seule preuve qui compte : pas « je crois qu'il voit bien », mais « il en a trouvé tant sur tant ».
  pieges.py fabriquer [--graine 1] [--base immeuble,x01,ville,rafa]   → /root/travail/pieges/gN/BASE_K.mp4 + .json (la vérité)
  pieges.py passer    [--graine 1] [--outil /root/outils/controle.py] [--nom nouveau]   → lance l'outil sur tout (détaché : long)
  pieges.py noter     [--graine 1] [--nom nouveau]                     → trouvés / ratés / fausses alarmes
Une autre graine = d'autres défauts, d'autres endroits, d'autres tailles : c'est le test à l'aveugle (jamais réglé dessus)."""
import argparse, json, os, random, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
T = "/root/travail"; W = T+"/pieges"; SR = 48000; FPS = 30
BASES = {
 "immeuble": dict(clip=f"{T}/2512/immeuble/immeuble_v4.mp4", type="dialogue", source=f"{T}/untrusted/dmz/source.mp4", ass=f"{T}/2512/immeuble/immeuble_v4.ass", montage=f"{T}/2512/immeuble/clip.json", langue="en", plans="0.8,18.7,21.7"),
 "x01": dict(clip=f"{T}/2512/x01/x01_v4.mp4", type="explication", source=f"{T}/untrusted/briefing/source.mp4", ass=f"{T}/2512/x01/x01_v4.ass", montage=f"{T}/2512/x01/clip.json", langue="fr",
             plans="0.93,1.93,2.87,3.87,4.9,6.8,7.9,8.73,10.07,10.93,11.77,13.2,14.4,15.5,16.13,17.6,18.93,20.47,21.2,22.07,22.87,23.6,24.07,25.93,27.07,28.67,29.87"),
 "ville": dict(clip=f"{W}/ville30.mp4", type="pub", langue="fr"),
 "rafa": dict(clip=f"{T}/fidelite/video/rafa4/sello_fidelidad_final_2.mp4", type="pub", langue="es"),
}
IMAGE = ["noir1", "intrus1", "reste", "fige4", "saccade", "flash2", "trait", "flou", "sombre", "sang", "clignote", "texte_cache", "strobo"]
SON = ["trou12", "trou40", "clic", "saut3", "oreille", "phase", "begaie", "mot", "sature", "bip", "etouffe", "couvre"]
PARTOUT = ["retard80", "ronfle"]      # sur toute la vidéo
MOTS = {"retard80": r"d[ée]cal|retard|avance|synchro", "ronfle": r"ronfl|bourdon|bruit de fond|gr[ée]sill"}

def sh(a): return subprocess.run(a, capture_output=True, text=True)
def duree(f): return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout)
def son(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64).copy()
def image(f, t): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout, np.uint8).reshape(1920, 1080, 3)

# ---------- fabriquer ----------
def coupes(f):
    """Tous les changements de plan (pour ne pas poser un défaut dessus, sauf « reste » qui se pose exprès dessus)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=48:86,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 86, 48).astype(np.float32); d = np.r_[0, np.abs(np.diff(a, axis=0)).mean((1, 2))]
    m = np.array([np.median(d[max(0, i-8):i+9]) for i in range(len(d))]); return [i for i in range(1, len(d)) if d[i] > 9 and d[i] > 4*max(m[i], .4)], d

def parole(x):
    from faster_whisper.vad import get_vad_model
    y = cv2.resize(x.mean(1).astype(np.float32).reshape(1, -1), (len(x)//3, 1), interpolation=cv2.INTER_AREA).reshape(-1); k = len(y)//512
    return np.asarray(get_vad_model()(y[:k*512])).reshape(-1)

def eclabousse(R, l):
    """Une petite éclaboussure rouge foncé, comme celles du jeu : une tache irrégulière + des gouttes."""
    m = np.zeros((l*3, l*3), np.float32); c = l*3//2
    for _ in range(9): cv2.ellipse(m, (int(c+R.gauss(0, l*.16)), int(c+R.gauss(0, l*.12))), (int(l*R.uniform(.12, .34)), int(l*R.uniform(.06, .2))), R.uniform(0, 180), 0, 360, 1, -1)
    for _ in range(14): cv2.circle(m, (int(c+R.gauss(0, l*.55)), int(c+R.gauss(0, l*.4))), max(1, int(l*R.uniform(.02, .06))), 1, -1)
    return cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]*.86

def poser(base, R, types_i, types_s, partout):
    """Choisit où et de quelle taille. Image : jamais collé à une coupe. Son : toujours pendant que quelqu'un parle."""
    f = BASES[base]["clip"]; d = duree(f); cp, mv = coupes(f); n = len(mv); V = parole(son(f)); L = []
    libre = lambda t0, t1, pris: all(t1+.75 < a or t0-.75 > b for a, b in pris)
    pris = []
    for q in types_i:
        L_ = {"noir1": 1, "intrus1": 1, "fige4": 4, "flash2": 2, "clignote": 2, "reste": 1}.get(q) or int(FPS*R.uniform(.9, 1.5)); ok = None
        for essai in range(4000):
            if q == "reste":
                if not cp: break
                i = R.choice(cp)+1
                if i+3 >= n or any(0 < abs(c+1-i) < 14 for c in cp): continue
            else:
                i = R.randrange(int(.8*FPS), n-int(.9*FPS)-L_)
                if any(i-13 < c < i+L_+13 for c in cp) and essai < 3000: continue
                if any(i-5 < c < i+L_+5 for c in cp): continue
                if q == "clignote":          # il faut un texte à cet endroit, sinon il n'y a rien à voir
                    b_ = image(f, (i+.3)/FPS)[1330:1540]
                    if np.abs(b_.astype(np.float32)-cv2.GaussianBlur(b_, (0, 0), 28)).mean() < 14: continue
                if q in ("fige4", "saccade") and np.median(mv[i-2:i+L_+3]) < 1.2: continue      # il faut que ça bouge, sinon il n'y a pas de défaut
            if libre(i/FPS, (i+L_)/FPS, pris): ok = i; break
        if ok is None: continue
        pris.append((ok/FPS, (ok+L_)/FPS)); L.append(dict(type=q, sens="image", i=ok, n=L_, t0=round(ok/FPS, 3), t1=round((ok+L_)/FPS, 3), g=R.randrange(10**6)))
    pris = []
    for q in types_s:
        D = {"trou12": .012, "trou40": .04, "clic": .001, "begaie": .36, "mot": .25, "bip": .12}.get(q) or R.uniform(.9, 1.5); ok = None
        for essai in range(6000):
            t = R.uniform(.6, d-.9-D); a, b = int((t-.05)*16000/512), int((t+D+.05)*16000/512)+1; v = V[a:b]
            if (v > .75).mean() < (.98 if D < .5 else .6 if essai < 3000 else .4): continue
            if libre(t, t+D, pris): ok = t; break
        if ok is None: continue
        pris.append((ok, ok+D)); L.append(dict(type=q, sens="son", t0=round(ok, 3), t1=round(ok+D, 3), g=R.randrange(10**6)))
    for q in partout: L.append(dict(type=q, sens="son", t0=0, t1=round(d, 2), partout=True, g=R.randrange(10**6)))
    return L

def gater_son(x, L):
    """Abîme le son. Retourne le nouveau son."""
    from scipy.signal import butter, sosfilt
    for e in L:
        if e["sens"] != "son": continue
        q = e["type"]; a, b = int(e["t0"]*SR), int(e["t1"]*SR); R = np.random.default_rng(e["g"]); niv = np.sqrt((x[max(0, a-SR//5):b+SR//5]**2).mean())+1e-6
        if q in ("trou12", "trou40"): x[a:b] = 0
        elif q == "clic": x[a] += np.sign(R.random()-.5)*max(.35, niv*5)
        elif q == "saut3": x[a:b] *= 10**(3/20)
        elif q == "oreille": x[a:b, 0] = 0
        elif q == "phase": x[a:b, 1] *= -1
        elif q == "begaie": m = (b-a)//2; x[a+m:a+2*m] = x[a:a+m]
        elif q == "mot":
            k = int(.005*SR); f = np.ones(b-a); f[:] = 0; f[:k] = np.linspace(1, 0, k); f[-k:] = np.linspace(0, 1, k); x[a:b] *= f[:, None]
        elif q == "sature": c = np.abs(x[a:b]).max(); x[a:b] = (x[a:b]*4).clip(-c, c)
        elif q == "bip": t = np.arange(b-a)/SR; x[a:b] += (.08*np.sin(2*np.pi*1000*t)*np.hanning(b-a)**.2)[:, None]
        elif q == "etouffe": x[a:b] = sosfilt(butter(4, 1200, "low", fs=SR, output="sos"), x[a:b], axis=0)
        elif q == "couvre":
            z = np.fft.rfft(R.standard_normal(b-a)); fr = np.fft.rfftfreq(b-a, 1/SR); z /= np.sqrt(np.maximum(fr, 60)); z = np.fft.irfft(z, b-a); x[a:b] += (z/z.std()*niv*1.4)[:, None]
        elif q == "ronfle": t = np.arange(len(x))/SR; x += (.012*(np.sin(2*np.pi*100*t)+.6*np.sin(2*np.pi*200*t)+.35*np.sin(2*np.pi*300*t)))[:, None]
        elif q == "retard80": x = np.concatenate([np.zeros((int(.08*SR), 2)), x])[:len(x)]
    return x.clip(-1, 1)

def gater_images(f, L, sortie, xs, d):
    """Rejoue la vidéo image par image en glissant les défauts, puis colle le son abîmé."""
    I = [e for e in L if e["sens"] == "image"]; n = int(round(d*FPS)); cp, _ = coupes(f)
    intrus = {}
    for e in I:
        if e["type"] == "intrus1":
            loin = [t for t in np.arange(1, d-1, .5) if abs(t-e["t0"]) > 4]; intrus[e["i"]] = image(f, random.Random(e["g"]).choice(loin))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=1080*1920*3)
    from wave import open as wo
    wv = sortie[:-4]+"_t.wav"; w = wo(wv, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((xs*32767).astype("<i2").tobytes()); w.close()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-i", wv, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sortie], stdin=subprocess.PIPE)
    prec = None; tenu = None; k = 0
    from PIL import Image, ImageDraw, ImageFont
    P = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 62)
    while True:
        b = dec.stdout.read(1080*1920*3)
        if len(b) < 1080*1920*3: break
        v = np.frombuffer(b, np.uint8).reshape(1920, 1080, 3); o = v
        for e in I:
            i, m, q = e["i"], e["n"], e["type"]
            if not i <= k < i+m: continue
            r = random.Random(e["g"])
            if q == "noir1": o = np.zeros_like(v)
            elif q == "intrus1": o = intrus[i]
            elif q in ("reste", "fige4"): o = tenu if tenu is not None and k > i else prec if q == "fige4" else avant
            elif q == "saccade": o = prec if (k-i) % 3 == 1 else v
            elif q == "flash2": o = np.clip(v.astype(np.float32)*1.35+12, 0, 255).astype(np.uint8)
            elif q == "trait": o = v.copy(); o[:, -3:] = 0 if v[:, -40:].mean() > 40 else 190
            elif q == "flou": o = cv2.GaussianBlur(v, (0, 0), 5)
            elif q == "sombre": o = (v*.33).astype(np.uint8)
            elif q == "strobo": o = np.clip(v.astype(np.float32)*1.5+45, 0, 255).astype(np.uint8) if (k-i)//3 % 2 == 0 else v
            elif q == "sang":
                l = r.choice((34, 46, 60)); y, x = r.randrange(520, 1300), r.randrange(120, 800); M = eclabousse(r, l); o = v.copy(); z = o[y:y+3*l, x:x+3*l]; o[y:y+3*l, x:x+3*l] = (z*(1-M)+np.float32([14, 10, 104])*M).astype(np.uint8)
            elif q == "clignote": o = v.copy(); o[1330:1540] = cv2.GaussianBlur(v[1290:1580], (0, 0), 28)[40:250]
            elif q == "texte_cache":
                g = Image.fromarray(v[..., ::-1]); z = ImageDraw.Draw(g); s = r.choice(("regarde bien ici", "mira esto ahora", "attention derrière")); z.text((90, 1650), s, font=P, fill=(255, 229, 0), stroke_width=6, stroke_fill=(0, 0, 0)); o = np.asarray(g)[..., ::-1]
        if k in [c for c in cp]: avant = prec
        enc.stdin.write(np.ascontiguousarray(o).tobytes()); prec = v if not any(e["i"] <= k < e["i"]+e["n"] and e["type"] == "fige4" for e in I) else prec; k += 1
    enc.stdin.close(); enc.wait(); dec.wait(); os.remove(wv)

def fabriquer(o):
    os.makedirs(f"{W}/g{o.graine}", exist_ok=True)
    if not os.path.exists(BASES["ville"]["clip"]): subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "30", "-i", f"{T}/ville/episode1_v3.mp4", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", BASES["ville"]["clip"]], check=True)
    for base in o.base.split(","):
        R = random.Random(f"{o.graine}-{base}"); I = [q for q in IMAGE if not (q == "sang" and BASES[base]["type"] == "pub")]; S = SON[:]; R.shuffle(I); R.shuffle(S)
        for k in range(2):
            G = [p for p in PARTOUT if not (p == "retard80" and not BASES[base].get("source"))]
            L = poser(base, R, I[k::2], S[k::2], G[k:k+1]); f = BASES[base]["clip"]; d = duree(f); s = f"{W}/g{o.graine}/{base}_{k+1}.mp4"
            gater_images(f, L, s, gater_son(son(f), L), d); json.dump(L, open(s[:-4]+".json", "w"), indent=1); print(s, len(L), "défauts :", ", ".join(f"{e['type']} {e['t0']:.1f}" for e in L), flush=True)

# ---------- passer l'outil ----------
def commande(outil, f, base):
    B = BASES[base]; a = [sys.executable, outil, f, "--type", B["type"], "--langue", B["langue"]]
    for c in ("source", "ass", "plans")+(("montage",) if "--montage" in open(outil).read() else ()):
        if B.get(c): a += ["--"+c, B[c]]
    return a

def passer(o):
    from concurrent.futures import ThreadPoolExecutor
    L = []; os.makedirs(f"{W}/propre", exist_ok=True)
    for base in o.base.split(","):
        p = f"{W}/propre/{base}.mp4"
        if not os.path.exists(p): os.symlink(BASES[base]["clip"], p)
        L += [(p, base)]+[(f"{W}/g{o.graine}/{base}_{k}.mp4", base) for k in (1, 2)]
    def un(z):
        f, base = z; j = f[:-4]+"_controle.json"; k = f[:-4]+f"_res_{o.nom}.json"
        if os.path.exists(k) and not o.refaire: return
        if os.path.exists(j): os.remove(j)
        r = subprocess.run(commande(o.outil, f, base), capture_output=True, text=True); open(f[:-4]+f"_res_{o.nom}.txt", "w").write(r.stdout+r.stderr[-2500:])
        if os.path.exists(j): os.rename(j, k)
        print("fait", os.path.basename(f), "ok" if os.path.exists(k) else "PLANTÉ "+r.stderr[-300:], flush=True)
    list(ThreadPoolExecutor(o.ensemble).map(un, L)); print("FINI", flush=True)

# ---------- noter ----------
OREILLE = re.compile(r"voix|volume|son\b|silence|parole|clip|morceau|texte dit|temps$|phrase|[ée]cho|oreille|bruit|musique|craqu|t[ée]l[ée]phone|rythme", re.I)
def alertes(j):
    """Ancien ou nouvel outil → [(sens, nom, [instants], texte)]. Pour l'ancien, on est généreux : tout nombre suivi de « s » compte."""
    if not os.path.exists(j): return []          # l'outil a planté : il n'a rien trouvé
    d = json.load(open(j)); L = []
    if "alertes" in d: L = [(a["sens"], a["nom"], [tuple(t) for t in a["t"]], a.get("texte", "")) for a in d["alertes"]]
    noms = {n for _, n, _, _ in L}
    for g, nom, m in d["tout"]:
        if g == "✅" or nom in noms: continue
        ts = [(float(a), float(a)) for a in re.findall(r"(\d+(?:\.\d+)?) s\b", m)]+[(int(a)*60+float(b),)*2 for a, b in re.findall(r"(\d+):(\d+\.\d+)", m)]
        L.append(("son" if OREILLE.search(nom) else "image", nom, ts, m))
    return L

def noter(o):
    B = {}; tot = {"image": [0, 0], "son": [0, 0]}; faux = 0; det = []; propres = 0
    for base in o.base.split(","):
        P = alertes(f"{W}/propre/{base}_res_{o.nom}.json"); np_ = [(s, n, t) for s, n, ts, _ in P for t in ts]; propres += len(P)
        print(f"\n{base} propre : {len(P)} alerte(s)"+(" → "+" · ".join(f"{n} {[round(a, 1) for a, _ in ts][:4]}" for _, n, ts, _ in P) if P else ""))
        for k in (1, 2):
            f = f"{W}/g{o.graine}/{base}_{k}"; V = json.load(open(f+".json")); A = alertes(f"{f}_res_{o.nom}.json"); vus = set()
            if not os.path.exists(f"{f}_res_{o.nom}.json"): print("  !! l'outil a PLANTÉ sur", os.path.basename(f))
            neuf = [(s, n, t, m) for s, n, ts, m in A for t in ts if t[1]-t[0] < 12 and not any(s == s2 and n == n2 and abs(t[0]-t2[0]) < .25 for s2, n2, t2 in np_)]
            glob = [(s, n, m) for s, n, ts, m in A if not any(n == n2 for _, n2, _, _ in P)]; L = []
            for e in V:
                if e.get("partout"): ok = [n for s, n, m in glob if s == e["sens"] and re.search(MOTS[e["type"]], n+" "+m, re.I)]
                else:
                    z = [i for i, (s, n, t, _) in enumerate(neuf) if s == e["sens"] and t[0] <= e["t1"]+.35 and t[1] >= e["t0"]-.35]; vus |= set(z); ok = [neuf[i][1] for i in z]
                tot[e["sens"]][1] += 1; tot[e["sens"]][0] += bool(ok); B.setdefault(e["type"], []).append(bool(ok)); L.append(("✅" if ok else "❌")+f" {e['type']} {e['t0']:.2f}"+(f" ({ok[0]})" if ok else ""))
            fx = [(n, round(t[0], 2)) for i, (s, n, t, _) in enumerate(neuf) if i not in vus]; faux += len(fx); print(f"  {base}_{k} : "+" · ".join(L)); fx and print("     en trop :", fx[:12])
    a, b = [sum(z[i] for z in tot.values()) for i in (0, 1)]; print("\npar défaut :", " · ".join(f"{q} {sum(v)}/{len(v)}" for q, v in sorted(B.items(), key=lambda z: sum(z[1])/len(z[1]))))
    n = f"graine {o.graine} · {o.nom} : {a}/{b} défauts trouvés (yeux {tot['image'][0]}/{tot['image'][1]}, oreilles {tot['son'][0]}/{tot['son'][1]}) · {faux} alerte(s) en trop · {propres} alerte(s) sur les vidéos propres"
    print("\nNOTE :", n); open(W+"/notes.txt", "a").write(__import__("time").strftime("%d/%m %H:%M ")+n+"\n")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("quoi", choices=("fabriquer", "passer", "noter")); p.add_argument("--graine", type=int, default=1); p.add_argument("--base", default=",".join(BASES))
    p.add_argument("--outil", default="/root/outils/controle.py"); p.add_argument("--nom", default="nouveau"); p.add_argument("--refaire", action="store_true"); p.add_argument("--ensemble", type=int, default=2); o = p.parse_args()
    os.makedirs(W, exist_ok=True); globals()[o.quoi](o)
