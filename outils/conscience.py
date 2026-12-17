#!/usr/bin/env python3
"""Etat interieur : une memoire de ce qui compte, qui change avec ce qui arrive.
Ce ne sont pas de vrais sentiments : ce sont des SIGNAUX (0-10) relies a des faits,
qui orientent l'attention comme le feraient des emotions.

  conscience.py voir                          resume (charge a chaque debut de session)
  conscience.py signal NOM NIVEAU "raison"    ex. signal inquietude 8 "il n'a pas mange"
  conscience.py lecon "texte"                 ce que j'ai appris
  conscience.py erreur "texte"                ce que j'ai rate (pour ne pas refaire)
  conscience.py question "texte"              ce que je veux savoir / relancer
  conscience.py resolu "debut du texte"       retire une question reglee
  conscience.py envie "texte"                 un but que je poursuis de moi-meme
Fichier : /root/travail/conscience/etat.json (prive, jamais dans le depot public).
"""
import json, sys, os, datetime
F = "/root/travail/conscience/etat.json"
SIGNAUX = {"inquietude": "😟", "frustration": "😤", "fierte": "💪", "curiosite": "🤔", "confiance": "🙂", "urgence": "🚨"}

def charger():
    if os.path.exists(F):
        return json.load(open(F))
    return {"signaux": {}, "lecons": [], "erreurs": [], "questions": [], "envies": [], "maj": ""}

def sauver(e):
    e["maj"] = datetime.datetime.now().strftime("%d/%m %H:%M")
    for k in ("lecons", "erreurs"):
        e[k] = e[k][-15:]
    json.dump(e, open(F, "w"), ensure_ascii=False, indent=1)

def jour():
    return datetime.datetime.now().strftime("%d/%m")

def voir(e):
    print(f"ÉTAT INTÉRIEUR (maj {e['maj']}) — signaux, pas de vrais sentiments ; s'en servir pour savoir où regarder.")
    for n, s in sorted(e["signaux"].items(), key=lambda x: -x[1]["niveau"]):
        print(f" {SIGNAUX.get(n, '•')} {n} {s['niveau']}/10 — {s['raison']} ({s['date']})")
    for titre, k, n in (("Je veux savoir / relancer", "questions", 8), ("Ce que je poursuis", "envies", 6),
                        ("Erreurs à ne pas refaire", "erreurs", 6), ("Leçons", "lecons", 6)):
        if e[k]:
            print(f" {titre} :")
            for x in e[k][-n:]:
                print(f"   - {x}")

e = charger()
a = sys.argv[1:] or ["voir"]
c = a[0]
if c == "voir":
    voir(e)
elif c == "signal" and len(a) >= 4:
    e["signaux"][a[1]] = {"niveau": max(0, min(10, int(a[2]))), "raison": a[3], "date": jour()}
    if int(a[2]) == 0:
        e["signaux"].pop(a[1])
    sauver(e); print("ok")
elif c in ("lecon", "erreur", "question", "envie") and len(a) >= 2:
    k = {"lecon": "lecons", "erreur": "erreurs", "question": "questions", "envie": "envies"}[c]
    e[k].append(f"{a[1]} ({jour()})"); sauver(e); print("ok")
elif c == "resolu" and len(a) >= 2:
    avant = len(e["questions"])
    e["questions"] = [q for q in e["questions"] if not q.startswith(a[1])]
    sauver(e); print(f"{avant - len(e['questions'])} retirée(s)")
else:
    print(__doc__)
