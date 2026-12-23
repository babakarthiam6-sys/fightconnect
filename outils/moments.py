#!/usr/bin/env python3
"""Registre des moments déjà POSTÉS (anti-doublon, 20/12 : « Tenir la ligne » posté 2 fois).
  moments.py verifier SOURCE DEBUT FIN   → dit si ça chevauche un moment déjà posté (code 1 si oui)
  moments.py ajouter SOURCE DEBUT FIN "titre" "date"  → à faire SEULEMENT quand le post est confirmé envoyé
  moments.py liste
Règle : avant de programmer, vérifier AUSSI dans Buffer (list_posts status sent) qu'aucun texte/titre identique n'est déjà parti.
"""
import json, os, sys
F = "/root/travail/moments.json"

def charger():
    return json.load(open(F)) if os.path.exists(F) else []

def main():
    a = sys.argv[1:]
    m = charger()
    if not a or a[0] == "liste":
        for x in m: print(f"{x['source']:10} {x['debut']:7.2f}-{x['fin']:7.2f}  {x['date']}  {x['titre']}")
        return
    src, d, f = a[1], float(a[2]), float(a[3])
    if a[0] == "verifier":
        chev = [x for x in m if x["source"] == src and d < x["fin"] and f > x["debut"]]
        for x in chev:
            print(f"❌ DÉJÀ POSTÉ : {src} {x['debut']}-{x['fin']} le {x['date']} « {x['titre']} »")
        if not chev: print(f"✅ {src} {d}-{f} jamais posté")
        sys.exit(1 if chev else 0)
    if a[0] == "ajouter":
        m.append({"source": src, "debut": d, "fin": f, "titre": a[4] if len(a) > 4 else "", "date": a[5] if len(a) > 5 else ""})
        json.dump(m, open(F, "w"), ensure_ascii=False, indent=1)
        print("ajouté")

if __name__ == "__main__":
    main()
