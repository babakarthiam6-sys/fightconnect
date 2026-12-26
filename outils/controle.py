#!/usr/bin/env python3
"""LE COLLÈGUE. Contrôle une vidéo comme Mbaye la regarde, avant qu'il la voie. Remplace verifier.py.
Deux temps, et les deux sont obligatoires :
 1) la MACHINE :  controle.py CLIP [--source SRC] [--type dialogue|explication|combat|pub] [--ass F] [--legende "texte du post"]
    Chaque contrôle vient d'une vraie remarque de Mbaye (la date est écrite à côté).
    --montage = le clip.json de monteur.py : la loupe compare alors chaque image et chaque son au film d'origine.
    --source = la vidéo d'origine. TOUJOURS la donner pour un clip : c'est elle qui dit si le gars parlait encore
    après la coupe, si on a sauté une phrase, si un visage est sorti du cadre.
 2) MES YEUX :    regarder CLIP_telephone.jpg et CLIP_histoire.jpg, puis signer :
    controle.py CLIP --signer "ce que j'ai vu, en une phrase" --note 0-10 [--excuse "pourquoi un ❌ est voulu"]
Sans signature (ou si le fichier change après), envoyer_github.sh refuse la vidéo. Note < 7 = on refait."""
import argparse, difflib, hashlib, json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
SR = 16000
def sh(a): return subprocess.run(a, capture_output=True, text=True)
def empreinte(f): return hashlib.sha256(open(f, "rb").read()).hexdigest()
def base(f): return os.path.splitext(os.path.abspath(f))[0]
def nrm(s):
    s = unicodedata.normalize("NFD", s.lower()); return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))
FINI = re.compile(r"[.!?…][\"»”']*$")

# ---------- oreille ----------
_w = None
def ecouter(x, langue=None, decal=0.0):
    """Mots entendus, SANS filtre de voix (le filtre ratait les voix sous la musique, 23/12)."""
    global _w
    if _w is None:
        from faster_whisper import WhisperModel
        _w = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("OMP_NUM_THREADS", 4)))
    def passe(y, o):
        segs, info = _w.transcribe(y, language=langue, word_timestamps=True, vad_filter=False, beam_size=2, condition_on_previous_text=False)
        return [{"mot": w.word.strip(), "a": w.start+decal+o, "b": w.end+decal+o, "p": w.probability} for s in segs if s.no_speech_prob < .8 for w in (s.words or []) if w.word.strip()], info.language
    try: return passe(x, 0)
    except (IndexError, RuntimeError):                                   # 24/12 : whisper plante sur certains sons abîmés → on écoute par morceaux au lieu de tout perdre
        m, lg = [], langue or "fr"
        for i in range(0, len(x), 8*SR):
            try: q, lg = passe(x[i:i+8*SR], i/SR); m += q
            except (IndexError, RuntimeError): pass
        return m, lg

def voix_proba(x):
    from faster_whisper.vad import get_vad_model
    k = len(x)//512; return np.asarray(get_vad_model()(x[:k*512])).reshape(-1)

def niveau(x): return 20*np.log10(np.sqrt((x[:len(x)//80*80].reshape(-1, 80)**2).mean(1)+1e-10))   # un point toutes les 5 ms

def voix_hachee(e):
    """La voix tombe d'un coup dans le silence total : personne ne parle comme ça, c'est une coupe ratée."""
    r = []
    for i in range(6, len(e)-60):
        if e[i-6:i].mean() > -48 and e[i+2:i+10].mean() < -85 and (not r or i*.005-r[-1] > .3): r.append(round(i*.005, 2))
    return r

def suivre(x, s):
    """Retrouve chaque seconde du clip dans la source → [(t_clip, t_source)]. Un changement d'écart = un saut."""
    from scipy.signal import fftconvolve
    x, s = x[::2], s[::2]; n = SR//2; c = np.concatenate([[0], np.cumsum(s.astype(np.float64)**2)]); en = np.sqrt(np.maximum(c[n:]-c[:-n], 1e-6)); pts = []
    for i in range(0, len(x)-n+1, n//2):
        w = x[i:i+n]; nw = np.linalg.norm(w)
        if nw < .05: continue
        q = fftconvolve(s, w[::-1], mode="valid")/(nw*en[:len(s)-n+1]); j = int(np.argmax(q))
        if q[j] > .55: pts.append((i/8000, j/8000))
    return pts

def voix_soufflee(x, vad):
    """24/12, Mbaye : « Jamais pas le son de la voix ». Part de souffle dans les voyelles : voix refusées .23-.24, acceptée (Henry) .17, humaines < .19."""
    import pyworld as pw
    x = x[:SR*40].astype(np.float64); f0, t = pw.harvest(x, SR, f0_floor=70, f0_ceil=600, frame_period=10)
    k = (f0 > 0) & (np.interp(t, (np.arange(len(vad))+.5)*512/SR, vad) > .6)
    return float(pw.d4c(x, f0, t, SR)[k][:, 20:200].mean()) if k.sum() > 150 else None
def morceaux(pts):
    g = []
    for t, u in pts:
        if g and abs((u-t)-g[-1]["ecart"]) < .06: g[-1]["fin"] = t+1; g[-1]["n"] += 1
        else: g.append({"ecart": u-t, "deb": t, "fin": t+1, "n": 1})
    return [z for z in g if z["n"] >= 3]

def parlait(src, T, langue, dits=None):
    """À l'instant T de la SOURCE, quelqu'un est-il au milieu d'une phrase ? dits = derniers mots entendus dans le clip :
    on les retrouve dans la source et on regarde ce qui vient APRÈS (l'horloge de whisper se trompe de 0,3 s, les mots non)."""
    a = max(0, T-6); m, _ = ecouter(src[int(a*SR):int((T+5)*SR)], langue, a)
    m = [w for w in m if re.search(r"\w", w["mot"]) and w["p"] > .25]
    if dits:
        q = [nrm(w["mot"]) for w in dits if nrm(w["mot"])][-3:]; A = [nrm(w["mot"]) for w in m]
        k = [i+len(q) for i in range(len(A)-len(q)+1) if A[i:i+len(q)] == q and abs(m[i+len(q)-1]["b"]-T) < 1.6]
        if len(q) == 3 and k:
            k = k[-1]
            if k >= len(m) or FINI.search(m[k-1]["mot"]) or m[k]["a"]-m[k-1]["b"] > .7: return None
            return " ".join(w["mot"] for w in m[max(0, k-6):k])+" ✂ "+" ".join(w["mot"] for w in m[k:k+6])
    av = [w for w in m if (w["a"]+w["b"])/2 <= T]; ap = [w for w in m if (w["a"]+w["b"])/2 > T]
    if not av or not ap: return None
    trou = ap[0]["a"]-av[-1]["b"]
    if FINI.search(av[-1]["mot"]) or trou > .7: return None
    return " ".join(w["mot"] for w in av[-6:])+" ✂ "+" ".join(w["mot"] for w in ap[:6])

# ---------- oeil ----------
def lire(f, debut=0, duree=None, ips=None, l=360):
    a = ["ffmpeg", "-loglevel", "error"]+(["-ss", str(debut)] if debut else [])+["-i", f]+(["-t", str(duree)] if duree else [])
    w, h = map(int, sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f]).stdout.strip().split(",")[:2])
    H = int(round(l*h/w/2)*2); vf = (f"fps={ips}," if ips else "")+f"scale={l}:{H}"
    r = subprocess.run(a+["-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(r)//(l*H*3); return np.frombuffer(r, np.uint8)[:n*l*H*3].reshape(n, H, l, 3)

def une(f, t, d, l):
    for k in (.12, .4, 1.0):
        r = lire(f, max(0, min(t, d-k)), .1, None, l)
        if len(r): return r[0]
    return np.zeros((l*16//9, l, 3), np.uint8)

def visages(ims):
    from visages import _mtcnn, eclaircir
    from PIL import Image
    out = []
    for im in ims:
        b, p = _mtcnn().detect(Image.fromarray(eclaircir(im))); h, w = im.shape[:2]
        out.append([(x1/w, y1/h, x2/w, y2/h, (x2-x1)*(y2-y1)/(w*h)) for (x1, y1, x2, y2), q in zip(b, p) if q > .97] if b is not None else [])
    return out

def ocr(im, *plus):
    """Lit le texte. Le texte ajouté est blanc ou jaune vif : on ne garde que le très clair, sinon tesseract se perd dans le décor."""
    from PIL import Image
    import io
    q = im.astype(int); m = (q[..., 0] > 205) & (q[..., 1] > 185); b = io.BytesIO(); Image.fromarray(np.where(m, 0, 255).astype(np.uint8)).resize((720, 1280)).save(b, "PNG")
    try: return subprocess.run(["tesseract", "-", "-", "-l", "fra", "--psm", "11", *plus], input=b.getvalue(), capture_output=True, timeout=12, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout.decode("utf8", "ignore")
    except subprocess.TimeoutExpired: return ""

def lire_texte(im):
    return ocr(im)

def temps(t): return f"{int(t//60)}:{t%60:05.2f}" if t >= 60 else f"{t:.1f} s"

def planches(o, mots, rouges, d):
    from PIL import Image, ImageDraw, ImageFont
    P = lambda k: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", k)
    def im(t, l): return Image.fromarray(une(o.clip, t, d, l))
    # 1) comme sur SON téléphone : ce que TikTok pose par-dessus
    T = Image.new("RGB", (4*400, 800), (25, 25, 28))
    for k, t in enumerate((.05, 1.0, d/2, d-.06)):
        i = im(t, 390); z = ImageDraw.Draw(i, "RGBA"); w, h = i.size
        for q in range(5): z.ellipse((w-52, h*.44+q*52, w-12, h*.44+q*52+40), fill=(255, 255, 255, 120))
        z.rectangle((0, h-125, w-65, h), fill=(0, 0, 0, 110)); z.text((12, h-115), "@glsn2bz\nlégende du post…", font=P(15), fill="white")
        T.paste(i, (k*400+5, 40)); ImageDraw.Draw(T).text((k*400+8, 8), ("1re IMAGE", "1 seconde", "milieu", "DERNIÈRE IMAGE")[k], font=P(20), fill="white")
    T.save(base(o.clip)+"_telephone.jpg", quality=88)
    # 2) l'histoire : une image par phrase, avec ce qu'on entend + les passages rouges à regarder
    ph, c = [], []
    for k, m in enumerate(mots):
        c.append(m)
        if FINI.search(m["mot"]) or k == len(mots)-1 or mots[k+1]["a"]-m["b"] > .7 or len(c) > 12: ph.append(((c[0]["a"]+c[-1]["b"])/2, " ".join(w["mot"] for w in c))); c = []
    cases = [(t, s, 0) for t, s in ph]+[(t, "ROUGE : sang ?", 1) for t in rouges[:6]]
    trous = [t for t in np.arange(1, d, 2) if all(abs(t-z[0]) > 1.6 for z in cases)]; cases = sorted(cases+[(t, "(personne ne parle)", 0) for t in trous])[:32]
    if any(re.search(r'[\u0400-\uffff]', re.sub(r'[\u2000-\u20ff]', '', s)) for _, s, _ in cases): P = lambda k: ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf', k)
    L = 225; H = 400; R = (len(cases)+7)//8; T = Image.new("RGB", (8*L, R*(H+92)), (25, 25, 28)); z = ImageDraw.Draw(T); f = P(14)
    from concurrent.futures import ThreadPoolExecutor
    vues = list(ThreadPoolExecutor(3).map(lambda c: im(c[0], L-4), cases))
    for k, (t, s, r) in enumerate(cases):
        x, y = k % 8*L, k//8*(H+92); T.paste(vues[k].resize((L-4, H)), (x, y)); lg, cur = [], ""
        for w in s.split():
            if z.textlength(cur+" "+w, font=f) > L-14: lg.append(cur); cur = w
            else: cur = (cur+" "+w).strip()
        z.text((x+4, y+H+3), f"{t:.1f} s\n"+"\n".join((lg+[cur])[:4]), font=f, fill=(255, 90, 90) if r else (235, 235, 235))
    T.save(base(o.clip)+"_histoire.jpg", quality=85)

def bizarre(o, sus, d):
    """Chaque instant suspect en 3 images : juste avant, pendant, juste après. C'est là qu'un oeil dit « c'est quoi ça ? »."""
    from PIL import Image, ImageDraw, ImageFont
    from concurrent.futures import ThreadPoolExecutor
    f = base(o.clip)+"_bizarre.jpg"; vu = []
    for t, q in sorted(sus):
        if all(abs(t-a) > .6 for a, _ in vu): vu.append((t, q))
    if not vu:
        if os.path.exists(f): os.remove(f)
        return 0
    vu = vu[:15]; L, H = 170, 302; T = Image.new("RGB", (3*(3*L+14), ((len(vu)+2)//3)*(H+30)), (25, 25, 28)); z = ImageDraw.Draw(T); p = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 15)
    ims = list(ThreadPoolExecutor(3).map(lambda t: Image.fromarray(une(o.clip, t, d, L)), [t+k for t, _ in vu for k in (-.2, .02, .2)]))
    for k, (t, q) in enumerate(vu):
        x, y = k % 3*(3*L+14), k//3*(H+30); z.text((x+4, y+6), f"{t:.1f} s · {q}", font=p, fill=(255, 200, 60)); [T.paste(ims[3*k+j].resize((L-3, H)), (x+j*L, y+28)) for j in range(3)]
    T.save(f, quality=88); return len(vu)

def textes_mal_places(im):
    """Texte lisible coupé par le bord, ou caché sous les boutons / la légende de TikTok."""
    h, w = 1280, 720; out = []
    for l in ocr(im, "tsv").splitlines()[1:]:
        c = l.split("\t")
        if len(c) < 12 or float(c[10]) < 85 or len(re.sub(r"\W", "", c[11])) < 4: continue
        x, y, L, H = (int(k) for k in c[6:10])
        if H < .014*h or H > .08*h: continue
        if x < .012*w or x+L > .988*w: out.append((c[11], "collé au bord"))
        elif y+H > .818*h: out.append((c[11], "caché par la légende TikTok"))
        elif x+L > .885*w and .44*h < y < .80*h: out.append((c[11], "caché par les boutons TikTok"))
    return out

def machine(o):
    import file_lourde; file_lourde.attendre("controle.py")
    from concurrent.futures import ThreadPoolExecutor
    from transcrire import extraire
    import time; T0 = time.time(); chrono = lambda q: o.chrono and print(f"  {time.time()-T0:5.1f} s {q}", file=sys.stderr)
    R = []; bad = lambda *a: R.append(("❌", *a)); moy = lambda *a: R.append(("⚠️", *a)); ok = lambda *a: R.append(("✅", *a)); nsp = lambda *a: R.append(("❔", *a))
    pr = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", o.clip]).stdout); d = float(pr["format"]["duration"])
    v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]; pub = o.type == "pub"
    (ok if (v["width"], v["height"], v["codec_name"], v.get("pix_fmt")) == (1080, 1920, "h264", "yuv420p") else bad)("Format", f"{v['width']}x{v['height']} {v['codec_name']}, {d:.1f} s, {os.path.getsize(o.clip)/1e6:.0f} Mo")
    ici = os.path.dirname(os.path.abspath(__file__)); fl = base(o.clip)+"_loupe.json"; os.path.exists(fl) and os.remove(fl)   # LA LOUPE (24/12, « plus performant que mes yeux et mes oreilles ») : chaque image, chaque milliseconde
    loupe = subprocess.Popen([sys.executable, os.path.join(ici, "loupe.py"), o.clip, "--type", o.type, "--langue", o.langue or "fr", "--json", fl]+(["--montage", o.montage] if o.montage else [])+(["--ass", o.ass] if o.ass else [])+(["--chrono"] if o.chrono else []), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    x = extraire(o.clip); ex = ThreadPoolExecutor(3); lufs = ex.submit(sh, ["ffmpeg", "-hide_banner", "-nostats", "-i", o.clip, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"])
    fv = ex.submit(lire, o.clip, 0, None, None, 180); vad = voix_proba(x); e = niveau(x)
    mots, lg = ecouter(x, o.langue); mots = [m for m in mots if m["p"] > .2]
    # --- 1. couper la parole (17/12, deux fois)
    pts = []; src = None
    if o.source:
        src = extraire(o.source); g = morceaux(suivre(x, src))
        if not g: nsp("Parole coupée", "clip pas retrouvé dans la source (vitesse ou musique changée ?) : écouter la fin soi-même")
        else:
            pts = g; nb = nv = 0; sons = [float(z) for z in (o.sons or "").split(",") if z.strip()]
            for p, q in zip(g, g[1:]):
                nb += 1; pres = sorted(sons, key=lambda z: abs(z-p["fin"]))[:1]; exact = pres and abs(pres[0]-p["fin"]) < .9
                T = (pres[0] if exact else p["fin"])+p["ecart"]; s = parlait(src, T, lg)   # p["fin"] n'est juste qu'à 0,5 s près : --sons donne la coupe exacte
                if o.type == "explication" and not s and exact: nv += 1; continue   # astuce en étapes (23/12) : coupe annoncée et personne ne parlait
                (bad if o.type in ("dialogue", "explication") or s else moy)("Saut dans le son", f"vers {temps(p['fin'])} : la source saute de {T:.1f} à {q['deb']+q['ecart']:.1f} s"+(f" et ça coupe « {s} »" if s else "")+". Un dialogue = un seul morceau")
            if nv: ok("Montage en étapes", f"{nv} coupes voulues, aucune au milieu d'une phrase")
            if not nb: ok("Un seul morceau", f"continu, source {g[0]['deb']+g[0]['ecart']:.1f} → {d+g[-1]['ecart']:.1f} s")
            borne = lambda t: min([z for z in sons if abs(z-t) < .9] or [t], key=lambda z: abs(z-t))   # 24/12 : le clip peut commencer/finir par un AUTRE film officiel → on juge la vraie coupe, pas le bord du clip
            t0 = borne(g[0]["deb"]) if g[0]["deb"] > 1 else 0; t1 = borne(g[-1]["fin"]) if g[-1]["fin"] < d-1 else d
            for nom, T in (("Fin", t1+g[-1]["ecart"]), ("Début", t0+g[0]["ecart"])):
                if nom == "Début" and T > .4 and voix_proba(src[int((T-.35)*SR):int((T+.05)*SR)]).max() < .4: ok("Début du clip", "silence juste avant"); continue
                s = parlait(src, max(T, 0), lg, mots if nom == "Fin" and mots and mots[-1]["b"] > d-1.5 else None) if T > .3 and T < len(src)/SR-.3 else None
                (bad if s else ok)(f"{nom} du clip", f"on lui coupe la parole : « {s} »" if s else "entre deux phrases, personne n'est coupé")
    else:
        fin = [m for m in mots if m["b"] > d-1.2]
        if (vad[-12:-2] > .8).sum() >= 9: bad("Fin du clip", "ça parle encore quand la vidéo s'arrête")
        elif fin and not FINI.search(fin[-1]["mot"]): moy("Fin du clip", f"finit sur « {' '.join(m['mot'] for m in mots[-6:])} » : phrase finie ?")
        else: ok("Fin du clip", "phrase finie")
        if not pub: nsp("Source", "pas donnée : je ne peux pas savoir s'il parlait encore après, ni si un visage est sorti du cadre")
    chrono("paroles")
    # --- 2. la voix qui bug (22/12 « ça a coupé deux fois »)
    h = [t for t in voix_hachee(e) if t < d-.4]
    (bad if h else ok)("Voix qui bug", "coupée net à "+", ".join(map(temps, h[:6])) if h else "aucune coupure nette")
    if pub:
        s = voix_soufflee(x, vad)
        if s is not None: (bad if s > .28 else moy if s > .24 else ok)("Voix de robot", f"souffle {s:.2f} : plus que de vraies personnes (0,15 à 0,24, mesuré le 24/12), en prendre une autre" if s > .24 else f"souffle {s:.2f}, comme de vraies personnes (0,15 à 0,24)")
    # --- 2 bis. l'accent (24/12 22h57 « On dirait qu'ils parlent espagnol et anglais en même temps ») : chaque phrase doit être reconnue dans sa langue
    import accent; L = o.langue or lg; xa, ou_ = x, ""
    if o.voix:                                                                  # la musique et les bruitages trompent le test : on juge la voix seule, après avoir vérifié que c'est bien celle du film exporté
        xv = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", o.voix, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); k = min(len(x), len(xv)); m_ = np.abs(xv[:k]) > .02; dec = range(-640, 641, 8); a_ = x[:k]
        co = max(float(np.corrcoef(np.roll(xv[:k], d)[m_], a_[m_])[0, 1]) for d in dec)
        if co > .80: xa, ou_ = np.concatenate([xv, np.zeros(max(0, len(x)-len(xv)), np.float32)]), f" (jugé sur la voix seule, la même que dans le film : {co*100:.0f} % pareil)"
        else: bad("Voix seule", f"ce fichier n'est pas la voix du film ({co*100:.0f} % pareil)")
    A = accent.juger(xa, mots, L); F, D = accent.verdict(A, L, xa)
    if A: ((bad if pub else moy) if F else ok)("Accent", f"{len(F)} phrase(s) sur {len(A)} ne sonnent pas « {L} » : "+" ; ".join(f"{temps(r['a'])} « {r['texte'][:40]} » → {r['autre']}" for r in F[:4])+" → refaire ces voix" if F else f"{len(A)-len(D)} phrases sur {len(A)} reconnues « {L} »{ou_}")
    if D: moy("Accent, pas jugeable seul", " ; ".join(f"{temps(r['a'])} « {r['texte'][:40]} » : {r['p']:.2f}, et {r['etalon']:.2f} dit par 4 voix espagnoles de référence" for r in D)+" → ces mots n'ont presque aucun son typique : même les voix de référence n'y arrivent pas, donc jugée avec la phrase d'à côté ("+", ".join(f"{(r.get('avec') or 0):.2f}" for r in D)+")")
    chrono("accent")
    # --- 3. la dernière phrase manque (22/12)
    if o.texte:
        A = [nrm(m["mot"]) for m in mots]; B = [w for w in map(nrm, open(o.texte).read().split()) if w]; q = difflib.SequenceMatcher(None, B, A, autojunk=False)
        fin = sum(k.size for k in difflib.SequenceMatcher(None, B[-6:], A[-9:], autojunk=False).get_matching_blocks())
        (ok if q.ratio() > .85 else moy)("Texte dit", f"{q.ratio()*100:.0f} % du texte entendu"); (ok if fin >= 4 else bad)("Dernière phrase", "dite en entier" if fin >= 4 else f"pas entendue (je dois entendre « {' '.join(open(o.texte).read().split()[-6:])} »)")
    # --- 4. sous-titres pas dans les temps (22/12)
    if o.ass:
        S = lambda t: sum(float(k)*m for k, m in zip(t.split(":"), (3600, 60, 1))); li = []
        nc = 9
        for l in open(o.ass):
            if l.startswith("Format:") and "Text" in l: nc = l.count(",")   # le nombre de champs change d'un fichier à l'autre
            if l.startswith("Dialogue:") and "\\p1" not in l:   # \\p1 = un dessin (cercle, flèche), pas du texte
                c = l[9:].strip().split(",", nc); li.append((S(c[1]), S(c[2]), re.sub(r"\{.*?\}", "", c[nc]).replace("\\N", " "), c[3]))
        titre = [z for z in li if z[1]-z[0] > .9*d]; li = [z for z in li if z not in titre]
        vite = [z for z in li if len(z[2]) > 12 and len(z[2])/max(z[1]-z[0], .1) > 24]
        (moy if vite else ok)("Vitesse de lecture", f"trop rapide à lire : « {vite[0][2]} » à {temps(vite[0][0])}"+(f" (+{len(vite)-1})" if len(vite) > 1 else "") if vite else "on a le temps de tout lire")
        E = []; A = [nrm(m["mot"]) for m in mots]
        for a, b, s, _ in li:
            w = [z for z in map(nrm, s.split()) if z]
            c = [abs(mots[k]["a"]-a) for k in range(len(A)-1) if len(w) > 1 and A[k:k+2] == w[:2]]
            if c and min(c) < 4: E.append((min(c), a, s))
        if len(E) >= 3:
            r = [z for z in E if z[0] > .6]; (bad if len(r) > 1 else moy if r else ok)("Dans les temps", f"{len(r)} ligne(s) décalée(s), la pire de {max(r)[0]:.1f} s : « {max(r)[2]} »" if r else f"{len(E)} lignes vérifiées, toutes calées sur la voix")
        else: nsp("Dans les temps", "voix pas dans la langue des sous-titres : à vérifier avec mes yeux")
    chrono("textes")
    # --- 5. la vidéo qui bug (22/12)
    F = fv.result(); fps = len(F)/d; G = F[:, ::2, ::2].mean(3); D = np.r_[0, np.abs(np.diff(G, axis=0)).mean((1, 2))]
    sauts = [i for i in range(2, len(D)-2) if D[i] > 8 and D[i] > 4*max(np.median(D[max(0, i-4):i+5]), .3)]
    prevus = [float(x) for x in (o.plans or "").split(",") if x.strip()]   # changements de plan voulus (film, 23/12) : on ne les compte pas, tout le reste oui
    sauts = [i for i in sauts if not any(abs(i/fps-x) <= .13 for x in prevus)]
    if pub: (bad if len(sauts) > 3 else moy if sauts else ok)("Image qui saute", f"{len(sauts)} à-coups : "+", ".join(temps(i/fps) for i in sauts[:8]) if sauts else "tout glisse, aucun à-coup")
    ecl = [i for i in range(2, len(G)-6) if D[i] > 12 for k in (1, 2, 3) if np.abs(G[i+k]-G[i-1]).mean() < 2 and D[i+k] > 12]
    if ecl: moy("Image parasite", "flash de quelques images à "+", ".join(temps(i/fps) for i in sorted(set(ecl))[:5]))
    # 26/12 : un bout d'un AUTRE plan collé à la toute fin (3 clips du jour, vus par mes yeux, ratés par la machine) : le clip finit sur 1 à 9 images sans rapport
    q = [i for i in range(max(2, len(D)-18), len(D)) if D[i] > 14 and D[i] > 4*max(np.median(D[max(0, i-8):i]), .5)]
    if q and not any(abs(q[-1]/fps-x) <= .13 for x in prevus): bad("Image d'un autre plan à la fin", f"les {len(D)-q[-1]} dernières images n'ont rien à voir avec le plan d'avant : couper à {temps(q[-1]/fps)}")
    fig = []; i = 1
    while i < len(D):
        j = i
        while j < len(D) and D[j] < .05: j += 1
        if (j-i)/fps > (2.5 if pub else 1.2) and i/fps < d-3: fig.append((i/fps, j/fps))
        i = j+1
    (moy if fig else ok)("Image figée", ", ".join(f"{temps(a)} → {temps(b)}" for a, b in fig[:5]) if fig else "ça bouge tout le temps")
    noir = G.mean((1, 2)) < 9; nn = [k for k in range(len(noir)) if noir[k]]
    if len(nn)/fps > 1: moy("Trop noir", f"{len(nn)/fps:.1f} s presque noires, à partir de {temps(nn[0]/fps)}")
    # --- 6. visage coupé, cadre vide (17/12)
    rouges = []
    if not pub:
        ts = np.arange(.25, d-.1, .5); C = lire(o.clip, 0, None, 2, 432)[:len(ts)]; vc = visages(C); hors, bord = [], []
        if pts and len(pts) == 1:
            vs = visages(lire(o.source, max(0, pts[0]["ecart"]), d, 2, 640)[:len(C)])
            for k in range(min(len(vs), len(vc))):
                gros = [f for f in vs[k] if f[4] > .012]
                if gros and not vc[k]: hors.append(k/2)
        for k, fs in enumerate(vc):
            if any(s > .01 and (min(c, 1)-max(a, 0))/(c-a) < .62 for a, _, c, _, s in fs): bord.append(k/2)
        dt = lambda l: ", ".join(temps(t) for t in l[:6])
        if len(hors) >= 2: bad("Cadre", f"visage dans la source mais pas dans notre cadre à {dt(hors)}")
        elif hors: moy("Cadre", f"visage perdu à {dt(hors)}")
        if len(bord) >= 2: bad("Visage coupé", f"au bord de l'écran à {dt(bord)}")
        if not hors and len(bord) < 2: ok("Cadre", "aucun visage coupé ni perdu"+("" if pts else " (sans la source, contrôle partiel)"))
        # --- 7. sang
        q = C.astype(int); m = ((q[..., 0] > 70) & (q[..., 0] > 2.2*q[..., 1]) & (q[..., 0] > 2.2*q[..., 2])).mean((1, 2)); rouges = [k/2 for k in range(len(m)) if m[k] > .012]
        # le rouge n'est plus jugé ici : la loupe agrandit chaque tache et la compare à du vrai sang (24/12)
    chrono("visages")
    # --- 8. la 1re seconde (18/12 : 1/3 part avant 2 s) et les règles
    deb = une(o.clip, .4, d, 1080); tx = lire_texte(deb); par = [m for m in mots if m["a"] < 1.5]; bouge = D[1:int(fps*1.5)].mean()
    if not pub: (ok if "?" in tx else moy)("Accroche écrite", "question en haut dès le début" if "?" in tx else "pas de question lue à l'écran à la 1re seconde")
    (ok if par or o.type == "combat" else moy)("Ça démarre vite", "on parle dès "+temps(par[0]["a"]) if par else f"personne ne parle avant {temps(mots[0]['a']) if mots else 'la fin'}")
    if bouge < .4: moy("1re seconde", "l'image ne bouge presque pas")
    lim = {"dialogue": (25, 45), "explication": (15, 45), "combat": (10, 15), "pub": (15, 60)}[o.type]
    (ok if lim[0] <= d <= lim[1]+.5 else moy)("Durée", f"{d:.0f} s ({o.type} : {lim[0]}-{lim[1]} s)")
    if o.type == "combat": bad("Sujet", "un combat : Mbaye n'en veut plus (22/12), que des gens qui parlent")
    n = [b["b"] for b in mots]; vide = d-(max(n) if n else 0)
    if not pub and vide > 4: moy("Temps mort à la fin", f"{vide:.1f} s sans parole après la dernière phrase")
    tt = tx+" "+lire_texte(une(o.clip, d*.5, d, 1080))+" "+lire_texte(une(o.clip, d-.3, d, 1080))
    for mot, pq in (("publicit", "pas de mot PUBLICITÉ à l'écran"), ("warzone", "jamais Warzone (refus du 12/12)"), ("abonne", "rien à la fin")):
        if mot in tt.lower() and not pub: bad("Règle", pq)
    if o.legende is not None:
        l = o.legende.lower(); p = [k for k in ("#ad", "@callofdutyfr", "#mw4") if k not in l]
        if pub: p = [k for k, z in (("un mot-dièse", "#" in l), ("le lien (« enlace en el perfil »)", "enlace" in l or "link" in l or "lien" in l or "http" in l)) if not z]   # 24/12 : les règles MW4 ne valent pas pour une pub à nous
        (bad if p else ok)("Texte du post", "il manque "+", ".join(p) if p else "mot-dièse et lien présents" if pub else "#Ad, @callofdutyfr et #MW4 présents")
        cit = [c for c in re.findall(r"«\s*(.+?)\s*»", o.legende)]; tout = nrm(" ".join(m["mot"] for m in mots)+" "+(open(o.ass).read() if o.ass else "")); f = [c for c in cit if nrm(c) not in tout]
        if f: moy("Citation", f"« {f[0]} » : pas retrouvée mot pour mot dans la vidéo")
    z = lufs.result().stderr; I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", z)[-1]); K = float((re.findall(r"Peak:\s+(-?[\d.]+)", z) or [0])[-1])
    (bad if K > .5 else ok if -18 <= I <= -12.5 and K <= -.5 else moy)("Volume" if K <= .5 else "Son qui sature", f"{I:.0f} LUFS, crête {K:.1f} dB"+(" : ça craque (l'encodeur AAC peut inventer un pic, 24/12) → refaire le son" if K > .5 else ""))
    tr = [k for k in range(0, len(e)-400, 20) if (e[k:k+400] < -50).all()]
    if tr and tr[0]*.005 < d-3: moy("Silence", f"plus de 2 s sans aucun son vers {temps(tr[0]*.005)}")
    chrono("regles")
    # --- 9. ce qu'un oeil trouverait bizarre
    sus = [(t, "rouge") for t in rouges[:5]]+[(t, "voix coupée net") for t in h[:4]]+[(i/fps, "image parasite") for i in ecl[:3]]+[((a+b)/2, "figé") for a, b in fig[:3]]
    if pub: sus += [(i/fps, "à-coup") for i in sauts[:9]]
    else: sus += [(t, "visage perdu") for t in hors[:4]]+[(t, "visage coupé") for t in bord[:4]]
    vides = []; i = 0; hh = G.shape[1]; sd = G[:, int(hh*.3):int(hh*.62)].std((1, 2))   # le milieu seulement : un titre en haut ne doit pas cacher un milieu vide (23/12)
    while i < len(sd):
        j = i
        while j < len(sd) and sd[j] < 7: j += 1
        if (j-i)/fps > (.12 if i/fps < 2 else .35) and i/fps < d-.5: vides.append((i/fps, j/fps))
        i = max(j, i+1)
    if vides: (bad if vides[0][0] < 2 else moy)("Écran vide", "presque rien à voir à "+", ".join(f"{temps(a)} → {temps(b)}" for a, b in vides[:5])); sus += [((a+b)/2, "écran vide") for a, b in vides[:4]]
    mal = []
    from concurrent.futures import ThreadPoolExecutor as TP
    tq = [min((a+b)/2, d-.2) for a, b, *_ in sorted(li, key=lambda z: -len(z[2]))[:6]] if o.ass and li else [d*k/6 for k in range(1, 6)]   # les plus longs sous-titres d'abord
    for t, l in zip(tq, TP(2).map(lambda t: textes_mal_places(une(o.clip, t, d, 1080)), tq)): mal += [(t,)+z for z in l]
    (bad if o.type != "pub" and any("légende" in x[2] for x in mal) else moy if mal else ok)("Place des textes", " ; ".join(f"« {b} » {c} à {temps(a)}" for a, b, c in mal[:3]) if mal else "rien de coupé ni caché par TikTok"); sus += [(a, c) for a, b, c in mal[:3]]
    chrono("textes places")
    er = loupe.communicate()[1]; chrono("loupe"); AL = json.load(open(fl)) if os.path.exists(fl) else None
    if AL is None: bad("Loupe", "l'analyse image par image a planté, il ne faut pas signer : "+er.strip()[-160:])
    else:
        for z in AL: (bad if z["grave"] else moy)(z["nom"], z["texte"])
        if not any(z["sens"] == "son" for z in AL): ok("Loupe, son", "chaque milliseconde écoutée : ni trou, ni clic, ni bip, ni souffle, ni ronflement, les deux oreilles vont bien"+(", son calé sur l'image" if o.montage else ""))
        if not any(z["sens"] == "image" for z in AL): ok("Loupe, image", f"les {int(d*30)} images regardées une par une : rien qui clignote, gèle, saute ou soit caché")
        if o.chrono: print(er, file=sys.stderr)
    nb = bizarre(o, sus, d); planches(o, mots, rouges, d); graves = [r for r in R if r[0] == "❌"]; ordre = {"❌": 0, "⚠️": 1, "❔": 2, "✅": 3}; R.sort(key=lambda r: ordre[r[0]])
    json.dump({"empreinte": empreinte(o.clip), "graves": graves, "tout": R, "entendu": " ".join(m["mot"] for m in mots), "alertes": AL or [], "signe": None}, open(base(o.clip)+"_controle.json", "w"), ensure_ascii=False, indent=1)
    print(f"CONTRÔLE — {os.path.basename(o.clip)}"); [print(f"{a} {b} — {c}") for a, b, c in R]
    print(f"\nEntendu ({lg}) : {' '.join(m['mot'] for m in mots)}")
    print("\n"+("❌ Mbaye le verrait tout de suite : ON REFAIT." if graves else "La machine n'a rien de grave. ")+f"""
À moi maintenant : regarder {base(o.clip)}_telephone.jpg puis _histoire.jpg{f' puis _bizarre.jpg ({nb} instants suspects)' if nb else ''}{' puis _loupe.jpg (avant / pendant / après chaque alerte)' if AL and any(z["sens"] == "image" for z in AL) else ''}, et répondre franchement :
 1. Je m'arrête sur la 1re image, ou je passe ?          2. Quelqu'un qui n'y connaît rien comprend ?
 3. Les mots à l'écran : sans faute, lisibles, pas sous les boutons ?   4. Les visages et l'action sont dans le cadre ?
 5. Il se passe quelque chose, ou « un peu trop nul » ?  6. La fin donne envie de la suite ?
 7. Y a-t-il UNE chose bizarre ou moche, même petite ? (si oui : on corrige, et on l'ajoute à l'examen)
Puis signer : controle.py CLIP --signer "…" --note N""")
    return 1 if graves else 0

def signer(o):
    f = base(o.clip)+"_controle.json"
    if not os.path.exists(f): sys.exit("Pas encore contrôlé : lancer d'abord controle.py CLIP")
    r = json.load(open(f))
    if r["empreinte"] != empreinte(o.clip): sys.exit("La vidéo a changé depuis le contrôle : recontrôler")
    if o.note is None or len(o.signer) < 20: sys.exit("Il faut une note et une vraie phrase sur ce que j'ai vu")
    voix = [g for g in r["graves"] if g[1] in ("Voix de robot", "Accent", "Voix qui bug")]
    if voix: sys.exit("Voix refusée ("+", ".join(g[1] for g in voix)+") : AUCUNE excuse possible (24/12 22h57 : j'avais excusé, Mbaye a dit « les voix sont horribles »). Refaire la voix")
    if r["graves"] and not o.excuse: sys.exit("Il reste des ❌ : "+" ; ".join(g[1] for g in r["graves"])+" → refaire, ou --excuse avec la raison")
    if o.note < 7: sys.exit(f"{o.note}/10 : on ne montre pas ça à Mbaye, on refait")
    r["signe"] = {"vu": o.signer, "note": o.note, "excuse": o.excuse}; json.dump(r, open(f, "w"), ensure_ascii=False, indent=1); print(f"✅ signé {o.note}/10")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("clip")
    for k in ("source", "ass", "texte", "legende", "langue", "signer", "excuse", "plans", "sons", "montage", "voix"): p.add_argument("--"+k)
    p.add_argument("--note", type=float); p.add_argument("--type", default="dialogue", choices=("dialogue", "explication", "combat", "pub")); p.add_argument("--chrono", action="store_true"); p.add_argument("--passe", action="store_true", help="dit seulement si la vidéo est signée")
    o = p.parse_args()
    if o.passe:
        f = base(o.clip)+"_controle.json"; r = json.load(open(f)) if os.path.exists(f) else {}
        sys.exit(0 if r.get("signe") and r["empreinte"] == empreinte(o.clip) else 1)
    sys.exit(signer(o) if o.signer else machine(o))
