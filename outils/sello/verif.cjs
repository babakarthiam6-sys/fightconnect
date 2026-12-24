// Vérifie tout le site : liens internes, débordements, erreurs JS, images, titres
const {chromium,devices}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const R='/root/travail/gh_medias/sites/sello',O='/root/travail/fidelite/paginas/vues/';fs.mkdirSync(O,{recursive:true});
const BASE=process.argv[2]||'http://localhost:8769';
const M={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.webp':'image/webp','.png':'image/png'};
const s=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u==='/')u='/index';let f=path.join(R,u);if(!path.extname(f))f+='.html';fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);r.end('no');return}r.writeHead(200,{'content-type':M[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(8769);
(async()=>{const b=await chromium.launch();const P=['/','/tarjeta-de-fidelidad-para-imprimir','/demo','/solucion','/barberia','/peluqueria','/cafeteria','/bar','/panaderia','/kebab','/restaurante','/heladeria','/estetica','/lavadero','/mascotas','/contacto','/nosotros','/aviso-legal','/privacidad','/condiciones','/cookies'];
 const E=[],L=new Set(),T={};
 for(const [n,o] of [['movil',{...devices['iPhone 13']}],['pc',{viewport:{width:1280,height:850}}]]){const c=await b.newContext(o);const p=await c.newPage();let cur='';
  p.on('pageerror',e=>E.push(n+' '+cur+' JS '+e.message));p.on('response',r=>{if(r.status()>=400&&!/insights/.test(r.url()))E.push(n+' '+cur+' '+r.status()+' '+r.url())});
  for(const u of P){cur=u;await p.goto(BASE+u,{waitUntil:'load'});await p.waitForTimeout(150);
   const d=await p.evaluate(()=>({over:document.documentElement.scrollWidth-innerWidth,h1:[...document.querySelectorAll('h1')].length,t:document.title,de:(document.querySelector('meta[name=description]')||{}).content||'',can:(document.querySelector('link[rel=canonical]')||{}).href,links:[...document.querySelectorAll('a[href^="/"],a[href^="#"]')].map(a=>a.getAttribute('href')),img:[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src),petit:[...document.querySelectorAll('main a.btn,main button')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&r.height<40}).map(x=>x.textContent.trim().slice(0,30)+Math.round(x.getBoundingClientRect().height))}));
   if(d.over>0)E.push(n+' '+u+' déborde '+d.over);if(d.h1!==1)E.push(u+' h1='+d.h1);if(d.img.length)E.push(u+' image vide '+d.img);if(d.petit.length)E.push(n+' '+u+' petit '+d.petit);
   d.links.forEach(l=>L.add(l.startsWith('#')?u+l:l));if(n==='pc')T[u]=[d.t.length,d.de.length,d.t];
   if(['/','/peluqueria','/mascotas','/tarjeta-de-fidelidad-para-imprimir'].includes(u)){await p.screenshot({path:O+n+(u==='/'?'_index':u.replace('/','_'))+'.png',fullPage:true})}}
  await c.close()}
 const c=await b.newContext();const p=await c.newPage();
 for(const l of L){const [a,h]=l.split('#');const r=await p.goto(BASE+(a||'/'),{waitUntil:'domcontentloaded'});if(!r||r.status()>=400)E.push('lien mort '+l);else if(h&&!/^\/tarjeta/.test(a)&&!(await p.$('#'+h)))E.push('ancre absente '+l)}
 console.log(L.size+' liens');for(const k in T)console.log(k,T[k][0],T[k][1],T[k][2]);
 const vals=Object.values(T).map(x=>x[2]);if(new Set(vals).size!==vals.length)E.push('titres en double');
 console.log(E.length?'PROBLÈMES\n'+E.join('\n'):'AUCUN PROBLÈME');await b.close();s.close()})();
