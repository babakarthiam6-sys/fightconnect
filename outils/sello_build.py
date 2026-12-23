#!/usr/bin/env python3
"""Pone la misma cabecera y el mismo pie en todas las páginas de Sello y
rellena los datos del titular (titular.json). Sin datos = 'Pendiente de publicar'.
Uso: python3 sello_build.py DIR_SITIO [titular.json]"""
import json, pathlib, re, sys
d = pathlib.Path(sys.argv[1])
t = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
MAIL = "sellofidelidad@gmail.com"
LINKS = [("/#como-funciona", "Cómo funciona", "inicio"), ("/demo", "Demo gratis", "demo"),
         ("/#precio", "Precio", "precio"), ("/nosotros", "Sobre nosotros", "nosotros"), ("/contacto", "Contacto", "contacto")]
def header(cur):
    a = "".join(f'<a class="lk{" cur" if k == cur else ""}" href="{h}">{n}</a>' for h, n, k in LINKS)
    b = "".join(f'<a class="{"cur" if k == cur else ""}" href="{h}">{n}</a>' for h, n, k in LINKS)
    return ('<header class="bar" id="bar"><div class="w"><a class="marca" href="/" aria-label="Sello Fidelidad, inicio"><i></i>Sello<span class="fid">Fidelidad</span></a>'
            f'<nav class="nav" aria-label="Principal">{a}<a class="btn p s" href="/contacto#solicitar">Solicitar mi tarjeta</a></nav></div>'
            f'<div class="w sub"><nav class="nav2" aria-label="Secciones">{b}</nav></div></header>')
FOOTER = ('<footer><div class="w">'
  '<div style="max-width:34ch"><a class="marca" href="/" style="font-size:18px"><i style="width:22px;height:22px"></i>Sello<span class="fid">Fidelidad</span></a>'
  '<p style="margin-top:8px">Tarjetas de fidelidad digitales para pequeños comercios. Proyecto independiente gestionado personalmente por su responsable. Zona de referencia: Alicante, España.</p>'
  '<p style="margin-top:8px">✓ Atención por escrito · ✓ Demo gratis sin registro · ✓ Pagas solo si te gusta · ✓ Sin permanencia</p>'
  f'<p style="margin-top:8px">Sitio oficial: <b>sello-fidelidad.vercel.app</b><br>Email: <span class="mail">{MAIL}</span></p></div>'
  '<nav aria-label="Sello Fidelidad"><a href="/demo">Demo gratis</a><a href="/nosotros">Sobre Sello Fidelidad</a><a href="/contacto">Contacto</a><a href="/#precio">Precio</a></nav>'
  '<nav aria-label="Por negocio"><a href="/barberia">Barberías</a><a href="/bar">Bares</a><a href="/cafeteria">Cafeterías</a><a href="/panaderia">Panaderías</a><a href="/kebab">Kebabs</a><a href="/restaurante">Restaurantes</a></nav>'
  '<nav aria-label="Legal"><a href="/aviso-legal"><b>Aviso legal</b></a><a href="/privacidad">Privacidad</a><a href="/condiciones">Condiciones</a><a href="/cookies">Cookies</a></nav>'
  '</div></footer>')
CUR = {"index": "inicio", "demo": "demo", "nosotros": "nosotros", "contacto": "contacto"}
def fill(m):
    k = m.group(1); v = (t.get(k) or "").strip()
    return f'<span class="pend" data-t="{k}">Pendiente de publicar</span>' if not v else f'<span data-t="{k}">{v}</span>'
for f in sorted(d.glob("*.html")):
    s = f.read_text()
    s = re.sub(r"<header\b[\s\S]*?</header>", lambda m: header(CUR.get(f.stem, "")), s, count=1)
    s = re.sub(r"<footer\b[\s\S]*?</footer>", lambda m: FOOTER, s, count=1)
    s = re.sub(r'<span (?:class="pend" )?data-t="(\w+)">[^<]*</span>', fill, s)
    if 'id="bar"' in s and "bar.classList" not in s:
        s = s.replace("</body>", '<script>(function(){var b=document.getElementById("bar");addEventListener("scroll",function(){b.classList.toggle("on",scrollY>8)},{passive:true})})()</script>\n</body>', 1)
    f.write_text(s)
    print("ok", f.name)
