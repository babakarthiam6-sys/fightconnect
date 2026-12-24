#!/usr/bin/env python3
"""Signale les pages de Sello aux moteurs IndexNow (Bing, Yandex, Seznam, Naver ; PAS Google). À lancer après chaque mise en ligne.
  indexnow.py [url ...]   sans rien = toutes les pages du sitemap"""
import json,re,sys,urllib.request as u
H="sello-fidelidad.vercel.app";K="03e10b2806f35061e087d5fe6f310642"
L=sys.argv[1:] or re.findall(r"<loc>(.*?)</loc>",u.urlopen(f"https://{H}/sitemap.xml",timeout=20).read().decode())
assert u.urlopen(f"https://{H}/{K}.txt",timeout=20).read().decode().strip()==K,"clé absente du site"
r=u.urlopen(u.Request("https://api.indexnow.org/indexnow",json.dumps(dict(host=H,key=K,keyLocation=f"https://{H}/{K}.txt",urlList=L)).encode(),{"Content-Type":"application/json; charset=utf-8"}),timeout=30)
print(len(L),"pages envoyées, réponse",r.status)
