#!/usr/bin/env python3
"""Fabrique la copie de Sello pour Cloudflare Pages à partir du site actuel (Vercel). Ne modifie JAMAIS le site d'origine.
  cloudflare.py [--dominio https://sello-fidelidad.pages.dev] [--fecha "24 de diciembre de 2026"] [--base ID_D1] [--salida DOSSIER]
Pourquoi : le forfait gratuit de Vercel interdit l'usage commercial. À faire AVANT la première vente."""
import argparse, os, re, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); VIEJO = "sello-fidelidad.vercel.app"
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--origen", default=os.path.normpath(ICI+"/../../../sites/sello")); p.add_argument("--salida", default="/root/travail/cf_test/site"); p.add_argument("--dominio", default="https://sello-fidelidad.pages.dev"); p.add_argument("--fecha"); p.add_argument("--base", default="00000000-0000-0000-0000-000000000000"); o = p.parse_args()
nuevo = o.dominio.rstrip("/").split("://")[1]; pub = o.salida+"/public"
if os.path.exists(o.salida) and not os.path.exists(o.salida+"/.hecho_por_cloudflare_py"): sys.exit("ce dossier n'a pas été fait par ce script, je n'y touche pas : "+o.salida)
if os.path.exists(o.salida): shutil.rmtree(o.salida)
shutil.copytree(o.origen, pub, ignore=shutil.ignore_patterns("api", "vercel.json", "package.json", "package-lock.json", "node_modules", ".vercel", ".gitignore")); open(o.salida+"/.hecho_por_cloudflare_py", "w").close()

# Textos que cambian: quién aloja el sitio y dónde se guardan los datos. Cada frase debe aparecer; si no, el script se detiene.
CAMBIOS = {
 "privacidad.html": [
  ("<strong>Vercel</strong>: aloja este sitio web y guarda, en un almacenamiento privado en la Unión Europea (París), las solicitudes del formulario. El formulario se procesa en servidores de Vercel que pueden estar en Estados Unidos.",
   "<strong>Cloudflare</strong>: aloja este sitio web y guarda las solicitudes del formulario en una base de datos privada situada en la Unión Europea. El formulario se procesa en el centro de datos de Cloudflare más cercano a ti."),
  ("<strong>Vercel Web Analytics</strong>: cuenta las visitas de forma anónima y agregada (páginas vistas, país, tipo de dispositivo), sin cookies y sin identificarte.",
   "<strong>Cloudflare Web Analytics</strong>: cuenta las visitas de forma anónima y agregada (páginas vistas, país, tipo de dispositivo), sin cookies y sin identificarte.")],
 "cookies.html": [("Contamos las visitas con Vercel Web Analytics,", "Contamos las visitas con Cloudflare Web Analytics,"), ("nuestro almacenamiento privado de Vercel,", "nuestra base de datos privada de Cloudflare, en la Unión Europea,")]}
faltan = []
for r, _, L in os.walk(pub):
    for n in L:
        if not n.endswith((".html", ".js", ".xml", ".txt", ".css")): continue
        f = os.path.join(r, n); s = v = open(f, encoding="utf-8").read(); rel = os.path.relpath(f, pub)
        for a, b in CAMBIOS.get(rel, []):
            if s.count(a) != 1: faltan.append((rel, a[:70], s.count(a)))
            s = s.replace(a, b)
        s = re.sub(r'\n?<script defer src="/_vercel/insights/script\.js"></script>', "", s).replace(VIEJO, nuevo)
        if o.fecha and rel in CAMBIOS: s = re.sub(r"Última actualización: [^<]+", "Última actualización: "+o.fecha, s)
        if re.search("vercel", s.replace("https://crea-tu-asistente.vercel.app", ""), re.I): faltan.append((rel, "todavía dice Vercel: "+re.search(".{0,40}vercel.{0,40}", s.replace("https://crea-tu-asistente.vercel.app", ""), re.I).group(0), 1))
        if s != v: open(f, "w", encoding="utf-8").write(s)
if faltan: sys.exit("PARADO, el sitio de origen cambió y hay que revisar estas frases :\n"+"\n".join(map(str, faltan)))

# Página 404 (sin ella, Cloudflare responde la portada a cualquier dirección)
c = open(pub+"/cookies.html", encoding="utf-8").read(); i, j = c.index('<main class="w">'), c.index("</main>")
c = c[:i]+'<main class="w"><article class="legal">\n<h1>Esta página no existe</h1>\n<p>La dirección está mal escrita o la página ha cambiado de sitio.</p>\n<p><a class="btn p" href="/">Ir al inicio</a> <a class="btn g" href="/demo">Ver la demo gratis</a></p>\n</article>'+c[j:]
c = re.sub(r"<title>.*?</title>", "<title>Página no encontrada · Sello Fidelidad</title>", c); c = c.replace('content="index,follow"', 'content="noindex,follow"'); c = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Página no encontrada.">', c); c = re.sub(r'\n<link rel="canonical"[^>]*>', "", c)
open(pub+"/404.html", "w", encoding="utf-8").write(c)
open(pub+"/_redirects", "w").write("/sobre /nosotros 307\n/quienes-somos /nosotros 307\n")
open(pub+"/_headers", "w").write("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n")
os.makedirs(o.salida+"/functions/api"); shutil.copy(ICI+"/solicitud.js", o.salida+"/functions/api/solicitud.js"); shutil.copy(ICI+"/schema.sql", o.salida)
open(o.salida+"/wrangler.toml", "w").write(f'name = "{nuevo.split(".")[0]}"\npages_build_output_dir = "./public"\ncompatibility_date = "2026-12-01"\n\n[[d1_databases]]\nbinding = "DB"\ndatabase_name = "sello-solicitudes"\ndatabase_id = "{o.base}"\n')
print("copie prête :", o.salida, "·", sum(len(L) for _, _, L in os.walk(pub)), "fichiers ·", nuevo)
