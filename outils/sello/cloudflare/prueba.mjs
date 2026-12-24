// Prueba de la copia de Cloudflare: node prueba.mjs http://127.0.0.1:8788 CLAVE [dominio esperado]
import fs from 'node:fs';
const [B, K, DOM = 'https://sello-fidelidad.pages.dev'] = process.argv.slice(2); let mal = 0, n = 0;
const ok = (c, t) => { n++; if (!c) { mal++; console.log('✗', t); } else console.log('✓', t); };
const pide = (p, o = {}) => fetch(B + p, { redirect: 'manual', ...o });
const envia = d => pide('/api/solicitud', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: typeof d === 'string' ? d : JSON.stringify(d) });
const bien = { nombre: 'Prueba Local', negocio: 'Panadería de prueba', tipo: 'Panadería', ciudad: 'Polop', contacto: 'prueba@example.com', sellos: '7', regalo: 'Un café', mensaje: 'Ñandú, «acentos» y emojis 🥐', motivo: 'tarjeta', acepta: true };
const lista = async () => (await (await pide('/api/solicitud?key=' + encodeURIComponent(K))).json());

// 1. las páginas
const mapa = fs.readFileSync(new URL('./rutas.txt', import.meta.url), 'utf8').trim().split('\n');
for (const r of mapa) {
  const x = await pide(r), t = await x.text();
  ok(x.status === 200 && t.includes('<title>'), `${r} abre (${x.status})`);
  if (/vercel/i.test(t.replace(/https:\/\/crea-tu-asistente\.vercel\.app/g, ''))) ok(false, `${r} todavía menciona Vercel: ` + t.replace(/https:\/\/crea-tu-asistente\.vercel\.app/g, '').match(/.{30}vercel.{30}/i)?.[0]);
  const c = t.match(/rel="canonical" href="([^"]+)"/); if (c) ok(c[1] === DOM + (r === '/' ? '/' : r), `${r} dirección oficial ${c[1]}`);
}
for (const [a, b] of [['/sobre', '/nosotros'], ['/quienes-somos', '/nosotros'], ['/contacto.html', '/contacto']]) { const x = await pide(a); ok([301, 302, 307, 308].includes(x.status) && new URL(x.headers.get('location'), B).pathname === b, `${a} lleva a ${b} (${x.status} ${x.headers.get('location')})`); }
ok((await pide('/no-existe-esta-pagina')).status === 404, 'una página que no existe da 404');
const sm = await (await pide('/sitemap.xml')).text(); ok((sm.match(/<loc>/g) || []).length === mapa.length && !/vercel/i.test(sm), 'sitemap completo y con la dirección nueva');
ok((await pide('/robots.txt')).status === 200 && (await pide('/03e10b2806f35061e087d5fe6f310642.txt')).status === 200 && (await pide('/estilo.css')).status === 200 && (await pide('/og.png')).status === 200, 'robots, clave de IndexNow, estilo e imagen');
for (const p of ['/schema.sql', '/wrangler.toml', '/functions/api/solicitud.js', '/LEEME.md', '/package.json', '/vercel.json', '/api/solicitud.js']) { const x = await pide(p); ok(x.status === 404 || x.status === 405 || !(await x.text()).match(/CREATE TABLE|database_id|onRequest|cleanUrls|dependencies/), `${p} no se puede leer desde fuera (${x.status})`); }

// 2. el formulario
const antes = (await lista()).total;
let r = await envia(bien), j = await r.json(); ok(r.status === 200 && j.ok === true, 'una solicitud buena entra');
let L = await lista(); ok(L.ok && L.total === antes + 1 && L.solicitudes[0].mensaje === bien.mensaje && L.solicitudes[0].sellos === '7' && !!L.solicitudes[0].fecha, 'se guarda entera, con acentos, y sale la primera');
for (const [t, d] of [['sin nombre', { ...bien, nombre: '' }], ['nombre de 1 letra', { ...bien, nombre: 'A' }], ['contacto corto', { ...bien, contacto: 'abc' }], ['mensaje de 1001 letras', { ...bien, mensaje: 'x'.repeat(1001) }], ['sin aceptar la privacidad', { ...bien, acepta: false }], ['acepta escrito como texto', { ...bien, acepta: 'true' }], ['no es JSON', '{roto'], ['JSON vacío', 'null'], ['una lista', '[]']]) { r = await envia(d); ok(r.status === 400, `rechazada: ${t} (${r.status})`); }
r = await envia({ ...bien, _honey: 'robot' }); ok(r.status === 200, 'al robot se le dice que sí…'); ok((await lista()).total === antes + 1, '…pero no se guarda nada de lo malo');
r = await envia({ ...bien, nombre: "Robert'); DROP TABLE solicitudes;--" }); ok(r.status === 200 && (await lista()).total === antes + 2, 'un nombre con código no rompe nada');
r = await envia({ ...bien, mensaje: 'y'.repeat(60000) }); ok(r.status === 400 || r.status === 413, `demasiado grande: rechazada (${r.status})`);

// 3. la lectura privada
for (const [t, p] of [['sin clave', ''], ['clave mala', '?key=mala'], ['clave vacía', '?key=']]) { const x = await pide('/api/solicitud' + p); ok(x.status === 404 && !(await x.text()).includes('Prueba'), `lectura ${t}: 404`); }
const h = (await pide('/api/solicitud?key=' + encodeURIComponent(K))).headers; ok(/no-store/.test(h.get('cache-control') || ''), 'la lista no se queda en ninguna caché');
for (const m of ['PUT', 'DELETE']) { const x = await pide('/api/solicitud', { method: m }); ok(x.status === 405, `${m} no permitido (${x.status})`); }
console.log(mal ? `\n${mal} fallo(s) de ${n}` : `\nTODO BIEN: ${n} de ${n}`); process.exit(mal ? 1 : 0);
