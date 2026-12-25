#!/usr/bin/env python3
"""L'EXAMEN du contrôleur : attrape-t-il ce que Mbaye a vu, et laisse-t-il passer ce qu'il a accepté ?
  examen.py                → passe tout (≈ 6 min, à lancer détaché) ; code 0 si tout est juste ; historique dans /root/travail/examen/notes.txt
  examen.py --seul mot     → seulement les vidéos dont le nom contient ce mot
  examen.py --ajouter FICHIER.mp4 --commit HASH --doit "Nom du contrôle" --vu "JJ/MM : sa remarque" [--source X] [--type T]
     À FAIRE à CHAQUE remarque de Mbaye sur une vidéo : elle devient une question définitive.
Une question ratée = améliorer controle.py, JAMAIS effacer la question."""
import argparse, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
F = "/root/outils/examen.json"; W = "/root/travail/examen"; DEPOT = "/home/user/fightconnect"
p = argparse.ArgumentParser()
for k in ("seul", "ajouter", "commit", "vu", "source", "plans", "langue"): p.add_argument("--"+k)
p.add_argument("--doit", action="append", default=[]); p.add_argument("--type", default="dialogue"); o = p.parse_args(); L = json.load(open(F))
if o.ajouter:
    L.append({k: v for k, v in dict(clip=os.path.basename(o.ajouter), commit=o.commit, source=o.source, type=o.type, plans=o.plans, langue=o.langue, doit=o.doit, vu=o.vu).items() if v is not None})
    open(F, "w").write("[\n "+",\n ".join(json.dumps(x, ensure_ascii=False) for x in L)+"\n]\n"); sys.exit(print(f"{len(L)} questions"))
def une(q):
    f = f"{W}/{q['clip'][:-4]}_{q['commit']}.mp4"; os.makedirs(W, exist_ok=True)
    if not os.path.exists(f):
        with open(f, "wb") as z: subprocess.run(["git", "-C", DEPOT, "show", f"{q['commit']}:clips/{q['clip']}"], stdout=z, check=True)
    a = [sys.executable, "/root/outils/controle.py", f, "--type", q.get("type", "dialogue")]; s = f"/root/travail/untrusted/{q.get('source')}/source.mp4"
    if q.get("source"):
        if not os.path.exists(s): return q, None, "source absente : à retélécharger"
        a += ["--source", s]
    if q.get("plans"): a += ["--plans", q["plans"]]
    if q.get("langue"): a += ["--langue", q["langue"]]
    j = f[:-4]+"_controle.json"; os.path.exists(j) and os.remove(j); r = subprocess.run(a, capture_output=True, text=True); open(f[:-4]+"_res.txt", "w").write(r.stdout+r.stderr[-3000:])
    if not os.path.exists(j): return q, False, "plantage : "+r.stderr.strip()[-200:]
    g = json.load(open(j))["graves"]; n = [x[1] for x in g]
    if q["doit"]: return q, any(d in n for d in q["doit"]), "vu : "+", ".join(n) if n else "RIEN VU"
    return q, not n, "accepté" if not n else "FAUSSE ALARME : "+" ; ".join(f"{x[1]} ({x[2][:110]})" for x in g)
Q = [q for q in L if not o.seul or o.seul in q["clip"]]; R = []
for q, b, t in ThreadPoolExecutor(2).map(une, Q):
    R.append(b); print("✅" if b else "❔" if b is None else "❌", q["clip"], "—", q["vu"], "→", t, flush=True)
juste = sum(1 for b in R if b); fait = sum(1 for b in R if b is not None); n = f"{time.strftime('%d/%m %H:%M')} · {juste}/{fait} justes, {len(R)-fait} pas testées"
print("NOTE :", n); o.seul or open("/root/travail/examen/notes.txt", "a").write(n+"\n"); sys.exit(0 if juste == fait else 1)
