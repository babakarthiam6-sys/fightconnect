# Páginas por negocio de Sello Fidelidad. Reglas: nada de datos inventados, sin alcohol, precios sin tocar (29 € / 9,90 €).
import re,json,os
S='/root/travail/gh_medias/sites/sello/';D='https://sello-fidelidad.vercel.app/';IMP='/tarjeta-de-fidelidad-para-imprimir'
esc=lambda t:t
O=[
dict(id='barberia',pl='barberías',menu='Barberías',tu='tu barbería',mi='mi barbería',
 lede='Tu cliente se corta el pelo cada 3 a 5 semanas. Si un día pasa por delante de otra barbería con hueco libre, puede no volver. Una tarjeta de sellos le da una razón para esperarte a ti.',
 n='5 o 6 cortes',por='Con 10 cortes, tu cliente esperaría casi un año para su regalo. Con 5 o 6 lo ve cerca.',
 reg=['El 6.º corte gratis','Un arreglo de barba','Un producto de peinado'],
 cuando='Un sello por corte, no por producto. Dáselo justo al cobrar, cuando se acaba de mirar en el espejo.',
 error='Pedir 10 cortes. La tarjeta se queda a medias y el cliente se olvida de ella.',
 faq=[('¿Y si un cliente viene con sus hijos?','Suma un sello por corte, aunque pague una sola persona. Completa antes la tarjeta y vuelve toda la familia.'),
      ('¿Sirve si trabajo con cita previa?','Sí. El sello se da al terminar el servicio, venga con cita o sin ella.'),
      ('¿Puedo poner dos regalos, corte y barba?','Empieza con uno solo. Una tarjeta con una regla se entiende en dos segundos.')]),
dict(id='peluqueria',pl='peluquerías',menu='Peluquerías',tu='tu peluquería',mi='mi peluquería',
 lede='Entre una visita y la siguiente pasan semanas, y en medio hay ofertas por todas partes. La tarjeta recuerda a tus clientes que les falta poco para su regalo contigo.',
 n='5 o 6 visitas',por='Quien viene cada mes completa 6 sellos en medio año. Con más, se hace eterno.',
 reg=['Un tratamiento hidratante','Un peinado','Un corte de puntas'],
 cuando='Un sello por visita. Es la regla más fácil de explicar, tanto para un corte como para un color.',
 error='Regalar un descuento pequeño. «Un tratamiento de regalo» se recuerda; «un 5 %», no.',
 faq=[('¿Doy lo mismo por un corte que por un color?','Tú decides. Lo más sencillo es un sello por visita. Si quieres premiar los servicios largos, en la tarjeta de papel puedes poner dos sellos.'),
      ('¿Me ayuda a llenar los días flojos?','Puede ayudar: prueba con doble sello los martes en la tarjeta de papel y anúncialo en el mostrador. Mira un mes si notas diferencia.'),
      ('¿Qué regalo me cuesta menos?','Uno que te lleve poco tiempo y se note mucho, como una hidratación en el lavacabezas.')]),
dict(id='cafeteria',pl='cafeterías',menu='Cafeterías',tu='tu cafetería',mi='mi cafetería',
 lede='Un café se toma casi cada día. Si la cafetería de enfrente regala uno de vez en cuando y tú no, tus clientes lo notan.',
 n='8 a 10 cafés',por='Quien viene a diario completa 10 sellos en unas dos semanas. El regalo llega pronto y vuelve a empezar.',
 reg=['El 10.º café gratis','Un dulce con el café','Una tostada'],
 cuando='Un sello por café, también si es para llevar. Ten el sello o el móvil al lado de la caja: si hay que buscarlo en hora punta, no se da.',
 error='Dar el sello solo a partir de cierto importe. Quien toma un café cada mañana es de tus mejores clientes.',
 faq=[('¿Y si un cliente paga los cafés de toda la mesa?','Un sello por café pagado. Es justo y anima a invitar.'),
      ('¿No frena la cola en hora punta?','Son unos segundos. Si hay mucha gente, dalo mientras sale el café.'),
      ('¿Cuento cafés o desayunos?','Elige una sola regla. Si vendes sobre todo desayunos, un sello por desayuno.')]),
dict(id='bar',pl='bares',menu='Bares',tu='tu bar',mi='mi bar',
 lede='La gente del barrio entra, toma algo y se va. Nada le recuerda que tu bar es su sitio. La tarjeta sí.',
 n='8 visitas',por='Los clientes de un bar vuelven a menudo: 8 visitas llegan rápido.',
 reg=['Una tapa a elegir','Un café','Una ración para compartir'],
 cuando='Un sello por visita y persona, no por bebida. Así premias que vuelvan, no que beban más.',
 error='Guardar las tarjetas en un cajón. Déjalas a la vista en la barra, con el cartel al lado.',
 faq=[('¿Una tarjeta por mesa o por persona?','Por persona: cada una tiene su propia razón para volver.'),
      ('¿Y los que vienen a comer el menú?','Cuenta el menú como una visita, igual que un café o una tapa. Una sola regla para todos.'),
      ('¿Qué hago con los clientes mayores que no usan el móvil?','Ten unas tarjetas de papel. Las puedes crear gratis aquí con el mismo regalo.')]),
dict(id='panaderia',pl='panaderías',menu='Panaderías',tu='tu panadería',mi='mi panadería',
 lede='El pan se compra cada día, pero muchas veces donde queda más cerca. Una tarjeta les da un motivo para elegir la tuya.',
 n='10 compras',por='La compra es diaria y de poco importe: 10 sellos se completan en unas dos semanas.',
 reg=['Una barra gratis','Un bollo','Una bolsa de rosquillas'],
 cuando='Un sello por compra, no por barra. Quien se lleva tres barras ya es buen cliente; lo que quieres es que vuelva mañana.',
 error='Un regalo que se acaba a media mañana. Elige algo que tengas siempre, también a última hora.',
 faq=[('¿No es mucho regalo para un producto barato?','Una barra por cada 10 compras equivale, como mucho, a un 10 % de descuento. Y a ti te cuesta lo que cuesta hacerla, no lo que vale en la tienda.'),
      ('¿Sirve si también tengo cafetería?','Sí. Un sello por compra, sea pan, café o bollería. Una sola tarjeta para todo el local.'),
      ('¿Y los que compran para toda la semana?','Vienen menos, así que tardan más. Si son muchos, baja a 8 sellos.')]),
dict(id='kebab',pl='kebabs',menu='Kebabs',tu='tu kebab',mi='mi kebab',
 lede='Hay otro kebab a dos calles. El cliente vuelve al que le da una razón.',
 n='6 a 8 menús',por='Si alguien pide una o dos veces por semana, con 6 a 8 sellos el regalo llega en un mes o poco más.',
 reg=['Un menú gratis','Una bebida','Unas patatas grandes'],
 cuando='Un sello por menú, también en los pedidos para llevar: mete la tarjeta en la bolsa con el primer sello puesto.',
 error='Olvidarte de los que piden para llevar. Son los que menos ven tu cartel.',
 faq=[('¿Y los pedidos de las apps de reparto?','Cada app tiene sus normas: míralas antes de meter publicidad en la bolsa. En los pedidos que te hacen directamente a ti no hay problema.'),
      ('¿Doy sello por una bebida suelta?','Mejor no. Un sello por menú se entiende a la primera y protege tu margen.'),
      ('¿Cómo la pongo en el mostrador?','Con el cartel a la vista, junto a la caja: ahí es donde la gente espera su pedido.')]),
dict(id='restaurante',pl='restaurantes',menu='Restaurantes',tu='tu restaurante',mi='mi restaurante',
 lede='Un cliente contento no siempre vuelve: se le olvida. Una tarjeta en su cartera o en su móvil se lo recuerda.',
 n='5 o 6 visitas',por='A un restaurante se va menos que a una cafetería: 5 o 6 sellos mantienen el regalo a la vista.',
 reg=['Un postre','Un menú del día','Un entrante para compartir'],
 cuando='Al traer la cuenta. Es el momento en que ya saben si les ha gustado.',
 error='Pedir 10 visitas. Para muchos clientes sería más de un año.',
 faq=[('¿Un sello por mesa o por comensal?','Por mesa si vienen familias. Por comensal si haces menú del día y cada uno paga lo suyo.'),
      ('¿Se puede combinar con otras ofertas?','Lo decides tú, pero dilo claro: «No acumulable con otras ofertas» cabe en la letra pequeña de la tarjeta.'),
      ('¿Sirve para turistas?','Poco: están de paso. Está pensada para la gente del barrio y para quien trabaja cerca.')]),
dict(id='heladeria',pl='heladerías',menu='Heladerías',tu='tu heladería',mi='mi heladería',
 lede='En verano hay cola; en octubre, silencio. La tarjeta da a los de la cola un motivo para volver cuando baja el calor.',
 n='8 helados',por='En verano se repite a menudo, así que 8 sellos se completan en la misma temporada.',
 reg=['Un cucurucho de dos bolas','Un topping','Un granizado'],
 cuando='Un sello por helado, no por familia. Los niños serán los primeros en querer completar la tarjeta.',
 error='Que la tarjeta caduque en septiembre. Deja que la terminen: así vuelven fuera de temporada.',
 faq=[('¿Me sirve si abro solo por temporada?','Sí. Si cierras en invierno, pon en la letra pequeña que los sellos valen también la temporada siguiente.'),
      ('¿Y si mis clientes están de vacaciones?','Baja a 5 sellos: en una semana de playa da tiempo a completarla.'),
      ('¿Cuento los batidos y granizados?','Sí, si quieres una regla fácil: un sello por cada cosa fría.')]),
dict(id='estetica',pl='centros de uñas y estética',menu='Uñas y estética',tu='tu centro',mi='mi centro',
 lede='Una manicura dura dos o tres semanas. Después, tu clienta decide si vuelve contigo o prueba otro sitio. La tarjeta le recuerda lo que ya lleva ganado.',
 n='5 o 6 servicios',por='Con una visita cada tres semanas, 6 sellos son unos cuatro meses. Más es demasiado lejos.',
 reg=['Un diseño de uñas','Una hidratación de manos','Un diseño de cejas'],
 cuando='Al terminar, junto con la próxima cita: sale por la puerta con fecha y con un sello más.',
 error='Regalar el servicio más largo. Elige uno corto: tu tiempo es tu mayor gasto.',
 faq=[('¿Doy sello por un servicio pequeño?','Puedes poner un mínimo, por ejemplo «a partir de 15 €». Escríbelo en la letra pequeña de la tarjeta.'),
      ('¿Cómo la combino con los bonos?','El bono se paga antes; la tarjeta premia volver. Si usas los dos, da el sello solo en servicios sueltos y dilo claro.'),
      ('¿Y si comparto local con otra profesional?','Una tarjeta para todo el centro es más fácil para la clienta. Acordad antes quién paga el regalo.')]),
dict(id='lavadero',pl='lavaderos de coches',menu='Lavaderos',tu='tu lavadero',mi='mi lavadero',
 lede='El coche se ensucia solo, pero dónde lavarlo se decide casi por casualidad. Con tu tarjeta en la guantera, piensan primero en ti.',
 n='5 o 6 lavados',por='Quien viene una vez al mes completa 6 sellos en medio año. Con 10 tardaría casi un año.',
 reg=['Un lavado gratis','Un aspirado interior','Un encerado'],
 cuando='Un sello por lavado, aunque sea el más barato. Propón guardarla en la guantera: así siempre está en el coche.',
 error='Regalar solo el lavado más básico a quien siempre paga el completo. Regala el mismo que ha estado comprando o un extra.',
 faq=[('¿Vale para un autolavado sin personal?','No. Alguien tiene que dar el sello, en papel o desde el móvil. Si no hay nadie en el local, este sistema no te sirve.'),
      ('¿Y para taxis o furgonetas de reparto?','Vienen mucho más a menudo. Hazles una tarjeta aparte, de otro color y con más sellos.'),
      ('¿El papel aguanta en un coche?','Con cartulina de 300 g, sí. Evita dejarla al sol en el salpicadero: la tinta pierde color.')]),
dict(id='mascotas',pl='peluquerías caninas y mascotas',menu='Mascotas',tu='tu negocio',mi='mi negocio',
 lede='Un perro necesita baño y corte cada cierto tiempo. Si su dueño no recuerda dónde fue la última vez, busca otro sitio. Tu tarjeta le ayuda a acordarse de ti.',
 n='5 o 6 visitas',por='Entre un baño y otro pasan semanas. Con 5 o 6 sellos, el regalo no queda lejos.',
 reg=['Un baño gratis','Un corte de uñas','Una bolsa de premios'],
 cuando='Un sello por animal y por visita. Escribe su nombre en la tarjeta: cuesta mucho tirar una tarjeta con el nombre de tu perro.',
 error='Un regalo que no tenga que ver con el animal. El premio es para él.',
 faq=[('¿Sirve para la venta de pienso?','Sí. Por ejemplo: un sello por saco y, al completar 10, un saco pequeño de regalo.'),
      ('Tengo peluquería y tienda, ¿hago dos tarjetas?','Una sola para empezar. Si ves que hace falta, las separas con dos colores.'),
      ('¿Y si el cliente tiene dos perros?','Dos sellos por visita, uno por animal. Se completa antes y vuelve antes.')]),
]
CSS='''.dos{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:stretch}.dos>div{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:26px;display:flex;flex-direction:column;gap:14px;min-width:0}.dos .et{font-size:13px;font-weight:600;color:var(--brand2)}.dos h3{font-size:22px}.dos p{color:var(--soft)}.dos .fin{margin-top:auto;display:flex;flex-wrap:wrap;gap:10px;padding-top:6px}.hero2{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:44px;align-items:center}.hero2 img{display:block;width:100%;height:auto;border-radius:14px;border:1px solid var(--line);box-shadow:0 26px 50px -30px rgba(26,20,17,.5);transform:rotate(-1.6deg)}.regs{display:flex;flex-wrap:wrap;gap:10px;margin-top:4px}.regs span{background:var(--gold-soft);border-radius:10px;padding:9px 14px;font-weight:600}.cons{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.cons>div{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;display:grid;gap:8px;align-content:start}.cons p{color:var(--soft)}.otros{display:flex;flex-wrap:wrap;gap:8px}.otros a{border:1px solid var(--line);border-radius:10px;padding:11px 14px;min-height:44px;text-decoration:none;color:var(--ink);background:var(--card);font-size:15px}
@media (max-width:820px){.hero2,.dos,.cons{grid-template-columns:1fr;gap:18px}.hero2{gap:28px}}'''
b=open(S+'solucion.html').read()
HEAD=b[:b.index('<title>')];ICON=re.search(r'<link rel="icon"[^>]*>',b).group(0)
HDR=re.search(r'<header\b[\s\S]*?</header>',b).group(0).replace('class="lk cur"','class="lk"').replace('<a class="cur" href="/solucion">','<a class="" href="/solucion">')
NAV='<nav aria-label="Por negocio">'+''.join(f'<a href="/{o["id"]}">{o["menu"]}</a>' for o in O)+'</nav>'
def pie(s):
    f=re.search(r'<footer\b[\s\S]*?</footer>',s).group(0);g=re.sub(r'<nav aria-label="Por negocio">[\s\S]*?</nav>',NAV,f)
    if IMP not in g: g=g.replace('<a href="/demo">Demo gratis</a>','<a href="/demo">Demo gratis</a><a href="'+IMP+'">Tarjeta para imprimir</a>',1)
    return s.replace(f,g)
b=pie(b);FTR=re.search(r'<footer\b[\s\S]*?</footer>',b).group(0)
def pagina(o):
    i=o['id'];U=D+i;ti=f'Tarjeta de fidelidad para {o["pl"]}'+(': papel o móvil' if len(o['pl'])<22 else '')
    de=f'Tarjeta de sellos para {o["pl"]}: cuántos sellos poner, qué regalar y dos opciones: imprimir gratis en PDF o llevarla en el móvil por 29 €.'
    faq=o['faq']+[('¿Mis clientes necesitan descargar una app?','No. En la versión para el móvil escanean un código QR y la tarjeta queda guardada en su teléfono.'),
      ('¿Cuánto cuesta?','La de papel la creas gratis en esta web y la imprimes tú. La del móvil cuesta 29 € una sola vez; el seguimiento de 9,90 € al mes es opcional.')]
    ld={"@context":"https://schema.org","@graph":[{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]},
      {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Sello Fidelidad","item":D},{"@type":"ListItem","position":2,"name":o['menu'],"item":U}]}]}
    return HEAD+f'''<title>{ti}</title>
<meta name="description" content="{de}">
<link rel="canonical" href="{U}">
<meta name="theme-color" content="#fbf8f3">
<meta property="og:type" content="website"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="Sello Fidelidad">
<meta property="og:title" content="{ti}"><meta property="og:description" content="{de}"><meta property="og:url" content="{U}">
<meta property="og:image" content="https://raw.githubusercontent.com/babakarthiam6-sys/fightconnect/medias-clips/sites/sello/og.png">
{ICON}
<link rel="preconnect" href="https://fonts.bunny.net">
<link rel="stylesheet" href="https://fonts.bunny.net/css?family=fraunces:600,800|inter:400,500,600,700&display=swap">
<link rel="stylesheet" href="/estilo.css">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False,separators=(',',':'))}</script>
</head>
<body>
{HDR}
<main>
  <section class="hero" style="padding-top:52px"><div class="w hero2">
    <div style="display:grid;gap:18px">
      <h1 style="font-size:clamp(34px,4.6vw,54px)">Tarjeta de fidelidad para {o["pl"]}</h1>
      <p class="lede">{o["lede"]}</p>
      <p style="display:flex;flex-wrap:wrap;gap:12px"><a class="btn p" href="{IMP}#{i}">Crear la mía gratis (PDF)</a><a class="btn g" href="#movil">Verla en el móvil</a></p>
    </div>
    <img src="/tarjetas/{i}.webp" width="1020" height="660" alt="Ejemplo de tarjeta de fidelidad para {o["pl"]} con sellos y regalo">
  </div></section>
  <section class="alt"><div class="w">
    <div class="head"><h2>¿Cuántos sellos y qué regalo?</h2></div>
    <div class="cons">
      <div><h3>Nuestra recomendación: {o["n"]}</h3><p>{o["por"]}</p></div>
      <div><h3>Ideas de regalo</h3><div class="regs">{''.join(f'<span>{x}</span>' for x in o["reg"])}</div></div>
      <div><h3>Cuándo dar el sello</h3><p>{o["cuando"]}</p></div>
      <div><h3>El error que debes evitar</h3><p>{o["error"]}</p></div>
    </div>
  </div></section>
  <section id="movil"><div class="w">
    <div class="head"><h2>Dos formas de tenerla en {o["tu"]}</h2></div>
    <div class="dos">
      <div><span class="et">Para empezar hoy</span><h3>De papel, gratis</h3><p>Escribes el nombre y el regalo, y descargas un PDF con 10 tarjetas por hoja A4. También el cartel para el mostrador. Sin registro.</p><p>Pagas solo el papel y la tinta.</p><div class="fin"><a class="btn p" href="{IMP}#{i}">Crear mi tarjeta gratis</a></div></div>
      <div><span class="et">Para que no se pierda</span><h3>En el móvil, 29 €</h3><p>Tu cliente escanea un cartel con un QR y guarda la tarjeta en su móvil, sin instalar ninguna app. Tú sumas los sellos desde el tuyo y ves cuántos clientes tienes.</p><p>Un solo pago. Lo dejamos todo preparado y pagas cuando lo recibes.</p><div class="fin"><a class="btn p" href="/contacto#solicitar">La quiero para {o["mi"]}</a><a class="btn g" href="/demo">Probar la demo</a></div></div>
    </div>
  </div></section>
  <section class="alt"><div class="w"><div class="head c"><h2>Preguntas frecuentes</h2></div>
    <div class="faq">{''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq)}</div>
  </div></section>
  <section><div class="w"><div class="head"><h2>Otros negocios</h2></div><div class="otros">{''.join(f'<a href="/{x["id"]}">{x["menu"]}</a>' for x in O if x["id"]!=i)}</div></div></section>
</main>
{FTR}
<script defer src="/_vercel/insights/script.js"></script>
<script>(function(){{var b=document.getElementById("bar");addEventListener("scroll",function(){{b.classList.toggle("on",scrollY>8)}},{{passive:true}})}})()</script>
</body>
</html>
'''
for o in O: open(S+o['id']+'.html','w').write(pagina(o))
# pie de página igual en todo el sitio
for f in sorted(os.listdir(S)):
    if f.endswith('.html') and f[:-5] not in [o['id'] for o in O]:
        s=open(S+f).read()
        if '<nav aria-label="Por negocio">' in s:
            t=pie(s)
            if t!=s: open(S+f,'w').write(t);print('pie',f)
urls=['','tarjeta-de-fidelidad-para-imprimir','demo','solucion']+[o['id'] for o in O]+['contacto','nosotros','aviso-legal','privacidad','condiciones','cookies']
open(S+'sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{D}{u}</loc></url>\n' for u in urls)+'</urlset>\n')
print(len(O),'páginas',len(urls),'urls')
