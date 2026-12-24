// Recibe las solicitudes del formulario y las guarda en la base privada D1 (Unión Europea).
// GET con ?key=LEADS_KEY devuelve las solicitudes guardadas (solo para nosotros).
const LIMITES = { nombre: [2, 80], negocio: [2, 120], tipo: [0, 40], ciudad: [0, 80], contacto: [5, 120], sellos: [0, 2], regalo: [0, 200], mensaje: [0, 1000], motivo: [0, 40] };
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
const huella = async t => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)));
const iguales = async (a, b) => { const [x, y] = await Promise.all([huella(a), huella(b)]); let d = 0; for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i]; return d === 0; };

async function recibir({ request, env }) {
  const texto = await request.text();
  if (texto.length > 20000) return json({ ok: false, error: 'tamano' }, 413);
  let body;
  try { body = JSON.parse(texto); } catch { return json({ ok: false, error: 'formato' }, 400); }
  if (!body || typeof body !== 'object' || Array.isArray(body)) return json({ ok: false, error: 'formato' }, 400);
  if (body._honey) return json({ ok: true });
  const datos = {};
  for (const [campo, [min, max]] of Object.entries(LIMITES)) {
    const v = typeof body[campo] === 'string' ? body[campo].trim() : '';
    if (v.length < min || v.length > max) return json({ ok: false, error: 'campo', campo }, 400);
    datos[campo] = v;
  }
  if (body.acepta !== true) return json({ ok: false, error: 'privacidad' }, 400);
  const ahora = new Date(), limite = new Date(ahora); limite.setUTCMonth(limite.getUTCMonth() - 12);
  await env.DB.batch([
    env.DB.prepare('INSERT INTO solicitudes (fecha, datos) VALUES (?1, ?2)').bind(ahora.toISOString(), JSON.stringify(datos)),
    env.DB.prepare('DELETE FROM solicitudes WHERE fecha < ?1').bind(limite.toISOString())   // lo que promete la política de privacidad: 12 meses como máximo
  ]);
  return json({ ok: true });
}

async function leer({ request, env }) {
  const key = new URL(request.url).searchParams.get('key');
  if (!env.LEADS_KEY || !key || !(await iguales(key, env.LEADS_KEY))) return json({ ok: false }, 404);
  const { results } = await env.DB.prepare('SELECT fecha, datos FROM solicitudes ORDER BY fecha DESC, id DESC LIMIT 200').all();
  return json({ ok: true, total: results.length, solicitudes: results.map(r => ({ fecha: r.fecha, ...JSON.parse(r.datos) })) });
}

export async function onRequest(ctx) {
  const m = ctx.request.method;
  try {
    if (m === 'POST') return await recibir(ctx);
    if (m === 'GET') return await leer(ctx);
  } catch (e) { console.error('solicitud', e && e.message); return json({ ok: false, error: 'servidor' }, 500); }
  return json({ ok: false, error: 'metodo' }, 405);
}
