#!/usr/bin/env python3
"""Images d'un carrousel TikTok public (post /photo/…), sans compte. usage : tiktok_photos.py URL DOSSIER"""
import sys,re,json,os
from curl_cffi import requests as r
u,d=sys.argv[1:3];os.makedirs(d,exist_ok=True);s=r.Session(impersonate='chrome')
def cherche(o):
    if isinstance(o,dict):
        if 'imagePost' in o:return o
        for v in o.values():
            q=cherche(v)
            if q:return q
    elif isinstance(o,list):
        for v in o:
            q=cherche(v)
            if q:return q
it=None
for v in(u,u.replace('/photo/','/video/')):
    h=s.get(v,timeout=25).text
    for m in re.finditer(r'<script[^>]+type="application/json"[^>]*>(.*?)</script>',h,re.S):
        try:it=cherche(json.loads(m.group(1)))
        except Exception:pass
        if it:break
    if it:break
if not it:sys.exit('pas d images dans la page publique')
json.dump(it,open(f'{d}/post.json','w'),ensure_ascii=False)
print('texte :',it.get('desc'));print('chiffres :',it.get('stats') or it.get('statsV2'))
for i,im in enumerate(it['imagePost']['images']):
    b=s.get(im['imageURL']['urlList'][0],timeout=25,headers={'referer':'https://www.tiktok.com/'}).content;open(f'{d}/photo_{i+1:02d}.jpg','wb').write(b);print(f'photo_{i+1:02d}.jpg',len(b))
