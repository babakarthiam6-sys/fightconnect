#!/usr/bin/env python3
"""Clip vertical 1080x1920 prêt à poster, depuis une source 16:9.
- plusieurs morceaux assemblés (--segments "a-b,c-d") pour sauter un juron ou un temps mort ;
- recadrage automatique sur les visages, plan par plan (--mode visage), ou centre (plein), ou bandes floues (flou) ;
- sous-titres mot à mot (mot prononcé en jaune), calés sur la voix ; texte corrigé à la main (--texte) ;
- titre GROS pendant les 3 premières secondes (--titre), rien à la fin ;
- zones floutées (--flou "t1-t2:y:h", plusieurs séparées par ;) pour cacher du sang ou un texte ;
- son à -14 LUFS, crête ≤ -1,5 dB, petit fondu de 0,06 s au début et à la fin (coupe nette).
Usage : couper.py SOURCE --segments "97.4-108.8,112.4-118.1" --nom ep3 [--titre "..."] [--texte t.txt]
                  [--mode visage|plein|flou] [--flou "11.3-15.2:1395:200"] [--vocabulaire "Shepherd Makarov"] [--sortie DIR]"""
import argparse, json, os, re, subprocess, sys, tempfile, difflib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcrire import transcrire

FONT = "Inter Display Black"
W, H = 1080, 1920

def run(cmd): subprocess.run(cmd, check=True)
def probe(v):
    r = json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height,codec_type:format=duration","-of","json",v],capture_output=True,text=True).stdout)
    vs = [s for s in r["streams"] if s.get("codec_type")=="video"][0]
    return vs["width"], vs["height"], float(r["format"]["duration"])

def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)

# ---------- recadrage sur les visages ----------
def plans(src, a, b, seuil=0.06):
    """Changements de plan. Seuil bas (0,06) : à 0,3 les scènes sombres passaient inaperçues (Ép. 5 : 3 plans vus sur 18)."""
    r = subprocess.run(["ffmpeg","-hide_banner","-ss",str(a),"-t",str(b-a),"-i",src,"-vf",f"select='gt(scene\\,{seuil})',showinfo","-an","-f","null","-"],capture_output=True,text=True)
    t = [0.0]
    for x in (float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)):
        if x - t[-1] >= 0.3 and x < b-a-0.05: t.append(x)
    return t

def cible(src, t, prec):
    """Centre (0-1) du visage à suivre : le plus grand ; à taille proche, celui le plus près du cadre précédent.
    Sans visage : le sujet éclairé (scènes très sombres)."""
    from visages import visages, sujet_eclaire
    v = visages(src, t)
    if not v: return sujet_eclaire(src, t), False
    v.sort(key=lambda z: -z[1]); top = [z for z in v if z[1] >= v[0][1]/2.0]
    if prec is not None and len(top) > 1: top.sort(key=lambda z: abs(z[0]-prec))
    return top[0][0], True

def expr_x(src, a, b, iw, ih, mode):
    """Position x du cadre 9:16, image par image : un point tous les 0,5 s par plan, suivi doux à l'intérieur d'un plan,
    saut net aux changements de plan. Le visage reste toujours entier dans le cadre."""
    cw = int(ih*9/16)//2*2
    if mode != "visage": return cw, str((iw-cw)//2)
    cuts = plans(src, a, b) + [b-a]; pts = []; prec = None
    def px(c): return int(min(max(c*iw - cw/2, 0), iw-cw))
    for i in range(len(cuts)-1):
        t0, t1 = cuts[i], cuts[i+1]
        n = max(2, int((t1-t0)/0.5)+1)
        ech = [t0+0.1+(t1-t0-0.2)*k/(n-1) for k in range(n)] if t1-t0 > 0.3 else [(t0+t1)/2]
        vals = []
        for t in ech:
            c, vu = cible(src, a+t, prec); vals.append((t, c, vu)); prec = c
        if any(v[2] for v in vals):   # on ignore le repli « éclairé » s'il y a des visages dans le plan
            vals = [v for v in vals if v[2]] or vals
        cs = sorted(v[1] for v in vals); med = cs[len(cs)//2]
        if cs[-1]-cs[0] < 0.08:       # plan fixe : une seule position, pas de tremblement
            pts.append((t0, px(med), t1))
        else:                          # caméra qui bouge : on suit, lissé
            sm = [vals[0][1]] 
            for v in vals[1:]: sm.append(0.6*sm[-1]+0.4*v[1])
            for k, v in enumerate(vals):
                pts.append((t0 if k == 0 else v[0], px(sm[k]), t1 if k == len(vals)-1 else vals[k+1][0]))
    # expression : morceaux constants, transitions linéaires de 0,25 s à l'intérieur d'un plan
    e = str(pts[-1][1])
    for i in range(len(pts)-2, -1, -1):
        t0, x, t1 = pts[i]; nx = pts[i+1][1]; meme_plan = abs(pts[i+1][0]-t1) < 1e-6 and t1 not in cuts
        if meme_plan and nx != x:
            e = f"if(lt(t\\,{t1-0.25:.3f})\\,{x}\\,if(lt(t\\,{t1:.3f})\\,{x}+({nx}-{x})*(t-{t1-0.25:.3f})/0.25\\,{e}))"
        else:
            e = f"if(lt(t\\,{t1:.3f})\\,{x}\\,{e})"
    return cw, e

# ---------- sous-titres ----------
def aligner(entendus, texte):
    """Donne à chaque mot du texte corrigé le temps du mot entendu correspondant."""
    if not texte: return [dict(m) for m in entendus]
    corr = texte.split()
    A = [norm(m["mot"]) for m in entendus]; B = [norm(w) for w in corr]
    t = [None]*len(corr)
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(j2-j1): m = entendus[i1+k]; t[j1+k] = (m["debut"], m["fin"])
        elif op == "replace" and i2 > i1:
            # mots corrigés : on les pose sur le temps des mots entendus à leur place (jamais sur un silence)
            s0, e0 = entendus[i1]["debut"], entendus[i2-1]["fin"]; n = j2-j1; pas = max((e0-s0)/n, 0.1)
            for k in range(n): t[j1+k] = (s0+pas*k, s0+pas*(k+1))
    # mots ajoutés sans équivalent entendu : juste après le voisin, 0,3 s chacun au plus
    for i in range(len(corr)):
        if t[i] is None:
            g = next((t[j] for j in range(i-1,-1,-1) if t[j]), None); d = next((t[j] for j in range(i+1,len(corr)) if t[j]), None)
            s = g[1] if g else (d[0]-0.3 if d else 0); e = d[0] if d else s+0.35
            n = 1; j = i+1
            while j < len(corr) and t[j] is None: n += 1; j += 1
            pas = min(max((e-s)/n, 0.12), 0.3); t[i] = (s, s+pas)
            for k in range(1, n): t[i+k] = (s+pas*k, s+pas*(k+1))
    return [{"mot": w, "debut": round(a,2), "fin": round(b,2)} for w,(a,b) in zip(corr, t)]

def ass_temps(s):
    s = max(s, 0); h = int(s//3600); m = int(s%3600//60); return f"{h}:{m:02d}:{s%60:05.2f}"

def ecrire_ass(mots, titre, duree, chemin, y_mots=1340):
    L = ["[Script Info]","ScriptType: v4.00+",f"PlayResX: {W}",f"PlayResY: {H}","WrapStyle: 0","",
         "[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         f"Style: Mots,{FONT},92,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1",
         f"Style: Titre,{FONT},84,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,3,22,0,5,70,70,0,1",
         "","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    if titre:
        L.append(f"Dialogue: 1,{ass_temps(0)},{ass_temps(min(3.0,duree))},Titre,,0,0,0,,{{\\pos(540,470)\\fad(0,250)}}{titre.upper()}")
    # groupes de 1 à 3 mots, coupés à la ponctuation
    groupes, g = [], []
    for m in mots:
        g.append(m)
        if len(g) >= 3 or len(" ".join(x["mot"] for x in g)) > 16 or re.search(r"[.!?…,;:]$", m["mot"]):
            groupes.append(g); g = []
    if g: groupes.append(g)
    for gi, g in enumerate(groupes):
        fin_g = groupes[gi+1][0]["debut"] if gi+1 < len(groupes) else min(g[-1]["fin"]+0.4, duree)
        fin_g = min(fin_g, g[-1]["fin"]+0.8)
        for k, m in enumerate(g):
            a = m["debut"]; b = g[k+1]["debut"] if k+1 < len(g) else fin_g
            if b <= a: b = a+0.1
            txt = " ".join(("{\\c&H00FFFF&}"+x["mot"].upper()+"{\\c&HFFFFFF&}") if j==k else x["mot"].upper() for j,x in enumerate(g))
            L.append(f"Dialogue: 0,{ass_temps(a)},{ass_temps(b)},Mots,,0,0,0,,{{\\pos(540,{y_mots})}}{txt}")
    open(chemin,"w").write("\n".join(L)+"\n")

# ---------- principal ----------
def main():
    p = argparse.ArgumentParser()
    p.add_argument("source"); p.add_argument("--segments", required=True); p.add_argument("--nom", required=True)
    p.add_argument("--titre", default=""); p.add_argument("--texte", default=None)
    p.add_argument("--sans-mots", action="store_true", help="pas de sous-titres (combats : commentaires inaudibles)")
    p.add_argument("--mode", default="visage", choices=["visage","plein","flou"])
    p.add_argument("--flou", default=""); p.add_argument("--vocabulaire", default=None)
    p.add_argument("--modele", default="large-v3-turbo"); p.add_argument("--sortie", default=None)
    p.add_argument("--pas-ajuster", action="store_true", help="ne pas recaler les bords sur les silences")
    o = p.parse_args()
    out = o.sortie or os.path.join(os.path.dirname(os.path.abspath(o.source)), "clips"); os.makedirs(out, exist_ok=True)
    iw, ih, _ = probe(o.source)
    segs = [tuple(float(x) for x in s.split("-")) for s in o.segments.split(",")]
    # L'OUÏE vérifie chaque bord de morceau : si quelqu'un parle à cet instant, on se cale sur le silence le plus proche.
    if not o.pas_ajuster:
        from ecouter import coupe_sure
        ok = []
        for a, b in segs:
            na, nb = a, b
            for nom, t in (("début", a), ("fin", b)):
                sur, t2 = coupe_sure(o.source, t)
                if not sur:
                    if t2 is None: print(f"⚠️ {nom} {t:.2f} s coupe quelqu'un et aucun silence proche : à revoir à la main")
                    else:
                        print(f"🔧 {nom} {t:.2f} s coupait quelqu'un → déplacé sur le silence à {t2:.2f} s")
                        if nom == "début": na = t2
                        else: nb = t2
            ok.append((na, nb))
        segs = ok
    tmp = tempfile.mkdtemp(); parts = []; mots = []; decal = 0.0
    for i, (a, b) in enumerate(segs):
        cw, ex = expr_x(o.source, a, b, iw, ih, o.mode)
        f = os.path.join(tmp, f"p{i}.mp4")
        if o.mode == "flou":
            vf = f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2[bg];[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,fps=30"
        else:
            vf = f"crop={cw}:{ih}:'{ex}':0,scale={W}:{H}:flags=lanczos,fps=30,setsar=1"
        run(["ffmpeg","-loglevel","error","-y","-ss",str(a),"-t",str(b-a),"-i",o.source,"-filter_complex",vf,
             "-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p","-c:a","pcm_s16le","-ar","48000","-ac","2",f])
        r = transcrire(o.source, o.modele, "fr", a, b, o.vocabulaire)
        for m in r["mots"]:
            if m["debut"] < b - 0.02:
                mots.append({"mot": m["mot"], "debut": round(m["debut"]-a+decal,2), "fin": round(min(m["fin"],b)-a+decal,2)})
        decal += b - a; parts.append(f)
    duree = decal
    texte = open(o.texte).read().strip() if o.texte else None
    ali = aligner(mots, texte)
    ass = os.path.join(out, o.nom + ".ass"); ecrire_ass([] if o.sans_mots else ali, o.titre, duree, ass)
    json.dump({"entendus": mots, "affiches": ali}, open(os.path.join(out, o.nom+"_mots.json"),"w"), ensure_ascii=False, indent=1)
    lst = os.path.join(tmp, "l.txt"); open(lst,"w").write("".join(f"file '{x}'\n" for x in parts))
    # flous + sous-titres + son
    fc = "[0:v]null[v0]"; k = 0
    for z in [z for z in o.flou.split(";") if z.strip()]:
        tr, y, h = z.split(":"); t1, t2 = tr.split("-")
        fc += f";[v{k}]split[m{k}][c{k}];[c{k}]crop={W}:{h}:0:{y},boxblur=25:3[b{k}];[m{k}][b{k}]overlay=0:{y}:enable='between(t,{t1},{t2})'[v{k+1}]"; k += 1
    assp = ass.replace("\\","/").replace(":","\\:")
    fc += f";[v{k}]ass='{assp}'[vf];[0:a]loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.7:level=disabled,afade=t=in:d=0.03,afade=t=out:st={max(duree-0.06,0):.3f}:d=0.06[af]"
    final = os.path.join(out, o.nom + ".mp4")
    run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",lst,"-filter_complex",fc,"-map","[vf]","-map","[af]",
         "-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-r","30","-movflags","+faststart","-c:a","aac","-b:a","192k","-ar","44100",final])
    print(f"Clip : {final} ({os.path.getsize(final)/1e6:.1f} Mo, {duree:.1f} s, mode {o.mode})")
    print("Mots entendus :", " ".join(m["mot"] for m in mots))

if __name__ == "__main__": main()
