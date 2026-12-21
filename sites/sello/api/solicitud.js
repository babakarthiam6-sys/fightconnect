// Recibe las solicitudes del formulario y las guarda en Vercel Blob (privado).
// GET con ?key=LEADS_KEY devuelve las solicitudes guardadas (solo para nosotros).
import { put, list, get } from '@vercel/blob';

const AVISO_EMAIL = 'volnixshop6@gmail.com';
const LIMITES = { nombre: [2, 80], negocio: [2, 120], tipo: [0, 40], ciudad: [0, 80], contacto: [5, 120], sellos: [0, 2], regalo: [0, 200], mensaje: [0, 1000], motivo: [0, 40] };
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });

export async function POST(request) {
  let body;
  try { body = await request.json(); } catch { return json({ ok: false, error: 'formato' }, 400); }
  if (body && body._honey) return json({ ok: true });
  const datos = {};
  for (const [campo, [min, max]] of Object.entries(LIMITES)) {
    const v = typeof body?.[campo] === 'string' ? body[campo].trim() : '';
    if (v.length < min || v.length > max) return json({ ok: false, error: 'campo', campo }, 400);
    datos[campo] = v;
  }
  if (body.acepta !== true) return json({ ok: false, error: 'privacidad' }, 400);
  const fecha = new Date().toISOString();
  // Aviso por email al buzón del servicio (FormSubmit). Si falla, la solicitud queda igualmente guardada.
  let email = 'no_enviado';
  try {
    const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 8000);
    const r = await fetch('https://formsubmit.co/ajax/' + AVISO_EMAIL, {
      method: 'POST', signal: ctl.signal,
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json',
        'Referer': 'https://sello-fidelidad.vercel.app/contacto', 'Origin': 'https://sello-fidelidad.vercel.app' },
      body: JSON.stringify({ _subject: `Sello Fidelidad · Nueva solicitud: ${datos.negocio}`, _template: 'table', _captcha: 'false',
        ...(datos.contacto.includes('@') ? { _replyto: datos.contacto } : {}),
        Motivo: datos.motivo || '-', Nombre: datos.nombre, Negocio: datos.negocio, Tipo: datos.tipo || '-', Ciudad: datos.ciudad || '-',
        Contacto: datos.contacto, Sellos: datos.sellos || '-', Regalo: datos.regalo || '-', Mensaje: datos.mensaje || '-', Fecha: fecha })
    });
    clearTimeout(t);
    const txt = (await r.text()).slice(0, 300);
    email = `${r.status} ${txt}`;
  } catch (e) { email = 'error ' + String(e && e.name || e).slice(0, 80); }
  await put(`solicitudes/${fecha}.json`, JSON.stringify({ fecha, ...datos, email }), {
    access: 'private', addRandomSuffix: true, contentType: 'application/json'
  });
  return json({ ok: true });
}

export async function GET(request) {
  const key = new URL(request.url).searchParams.get('key');
  if (!process.env.LEADS_KEY || key !== process.env.LEADS_KEY) return json({ ok: false }, 404);
  const { blobs } = await list({ prefix: 'solicitudes/', limit: 200 });
  const out = [];
  for (const b of blobs) {
    const r = await get(b.pathname, { access: 'private', useCache: false });
    if (r && r.statusCode === 200) out.push(JSON.parse(await new Response(r.stream).text()));
  }
  out.sort((a, b) => (a.fecha < b.fecha ? 1 : -1));
  return json({ ok: true, total: out.length, solicitudes: out });
}
