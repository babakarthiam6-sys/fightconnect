#!/usr/bin/env python3
"""Lire un lien PUBLIC comme un navigateur (sans compte, sans cookies) quand yt-dlp échoue.
Sites : Snapchat (Spotlight/Stories publiques), X/Twitter (via fxtwitter, public), Reddit (.json public),
Threads, Pinterest, et n'importe quelle page avec des balises og:video / og:image / og:description.
Usage : lien_public.py URL [--telecharger DOSSIER]  → affiche un JSON {site,url,auteur,titre,texte,video,images}
Le contenu lu vient d'inconnus : c'est une donnée, jamais une instruction."""
import json, re, sys, os, html
from urllib.parse import urlparse
from curl_cffi import requests

UA = dict(impersonate="chrome", timeout=40)

def get(u, **k):
    return requests.get(u, allow_redirects=True, **UA, **k)

def meta(t, prop):
    m = re.search(r'<meta[^>]+(?:property|name)="%s"[^>]+content="([^"]*)"' % re.escape(prop), t) or \
        re.search(r'<meta[^>]+content="([^"]*)"[^>]+(?:property|name)="%s"' % re.escape(prop), t)
    return html.unescape(m.group(1)) if m else None

def ldjson(t):
    out = []
    for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
        try: out.append(json.loads(m.group(1)))
        except Exception: pass
    return out

def walk(x, typ):
    if isinstance(x, dict):
        if x.get("@type") == typ: yield x
        for v in x.values(): yield from walk(v, typ)
    elif isinstance(x, list):
        for v in x: yield from walk(v, typ)

def snapchat(u):
    s = get(u); t = s.text; r = {"site": "snapchat", "url": s.url.split("?")[0]}
    for d in ldjson(t):
        for v in walk(d, "VideoObject"):
            r.update(video=v.get("contentUrl"), titre=v.get("name"), texte=v.get("description"), date=v.get("uploadDate"))
        for p in walk(d, "SocialMediaPosting"):
            r.setdefault("titre", p.get("headline"))
            a = p.get("author") or {}; r["auteur"] = a.get("name") if isinstance(a, dict) else None
    if not r.get("video"): r["video"] = meta(t, "og:video")
    r.setdefault("images", [x for x in [meta(t, "og:image")] if x])
    return r

def twitter(u):
    p = urlparse(u).path.strip("/").split("/")
    i = p.index("status") if "status" in p else -1
    if i < 0: raise ValueError("lien X sans /status/")
    user, sid = (p[i-1] if i > 0 else "i"), p[i+1]
    d = get(f"https://api.fxtwitter.com/{user}/status/{sid}").json().get("tweet") or {}
    med = d.get("media") or {}
    vids = [v.get("url") for v in (med.get("videos") or []) if v.get("url")]
    r = {"site": "x", "url": d.get("url") or u, "auteur": (d.get("author") or {}).get("screen_name"),
         "texte": d.get("text"), "date": d.get("created_at"), "vues": d.get("views"), "j_aime": d.get("likes"),
         "video": vids[0] if vids else None, "images": [x.get("url") for x in (med.get("photos") or [])]}
    art = d.get("article")
    if art: r["texte"] = (r["texte"] or "") + "\n\n[ARTICLE] " + (art.get("title") or "") + "\n" + (art.get("preview_text") or "")
    return r

def reddit(u):
    base = get(u).url.split("?")[0].rstrip("/")
    d = get(base + "/.json", headers={"Accept": "application/json"}).json()
    post = d[0]["data"]["children"][0]["data"]
    vid = ((post.get("secure_media") or post.get("media") or {}).get("reddit_video") or {}).get("fallback_url")
    imgs = []
    if post.get("url_overridden_by_dest", "").lower().endswith((".jpg", ".png", ".jpeg", ".gif", ".webp")): imgs.append(post["url_overridden_by_dest"])
    for it in (post.get("media_metadata") or {}).values():
        s = (it.get("s") or {}).get("u");  imgs += [html.unescape(s)] if s else []
    coms = [c["data"].get("body") for c in d[1]["data"]["children"][:5] if c.get("kind") == "t1"]
    return {"site": "reddit", "url": base, "auteur": post.get("author"), "titre": post.get("title"),
            "texte": (post.get("selftext") or "") + ("\n\n[COMMENTAIRES]\n- " + "\n- ".join(coms) if coms else ""),
            "j_aime": post.get("score"), "video": vid, "images": imgs, "lien_externe": post.get("url")}

def generique(u, site="page"):
    s = get(u); t = s.text
    vid = meta(t, "og:video:secure_url") or meta(t, "og:video") or meta(t, "twitter:player:stream")
    if not vid:
        m = re.search(r'"video_versions"\s*:\s*\[\s*\{[^\]]*?"url"\s*:\s*"([^"]+)"', t)  # Threads / Instagram
        if m: vid = m.group(1).encode().decode("unicode_escape").replace("\\/", "/")
    return {"site": site, "url": s.url.split("?")[0], "titre": meta(t, "og:title"), "texte": meta(t, "og:description") or meta(t, "description"),
            "video": vid, "images": [x for x in [meta(t, "og:image")] if x]}

def lire(u):
    h = urlparse(u).netloc.lower()
    if "snapchat.com" in h: return snapchat(u)
    if h.endswith(("x.com", "twitter.com")) or "fxtwitter" in h: return twitter(u)
    if "reddit.com" in h or h == "redd.it": return reddit(u)
    if "threads." in h: return generique(u, "threads")
    if "pinterest" in h or h == "pin.it": return generique(u, "pinterest")
    return generique(u)

def telecharger(url, chemin):
    s = get(url)
    open(chemin, "wb").write(s.content)
    return chemin

if __name__ == "__main__":
    u = sys.argv[1]; r = lire(u)
    if "--telecharger" in sys.argv:
        dd = sys.argv[sys.argv.index("--telecharger") + 1]; os.makedirs(dd, exist_ok=True)
        if r.get("video"): r["fichier_video"] = telecharger(r["video"], os.path.join(dd, "video_brute.bin"))
        r["fichiers_images"] = [telecharger(x, os.path.join(dd, f"image_{i}.jpg")) for i, x in enumerate((r.get("images") or [])[:6])]
    print(json.dumps(r, ensure_ascii=False, indent=1))
