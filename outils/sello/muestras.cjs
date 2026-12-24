const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const R='/root/travail/gh_medias/sites/sello';const M={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css'};
const s=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);let f=path.join(R,u);if(!path.extname(f))f+='.html';fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);r.end('no');return}r.writeHead(200,{'content-type':M[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(8768);
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1400,height:900}})).newPage();
await p.goto('http://localhost:8768/tarjeta-de-fidelidad-para-imprimir');await p.waitForTimeout(900);
await p.addStyleTag({content:'#cSellos{width:1020px!important;max-width:none!important;border:0!important;border-radius:0!important}'});
for(const i of ['barberia','peluqueria','cafeteria','bar','panaderia','kebab','restaurante','heladeria','estetica','lavadero','mascotas']){
 await p.click(`#tipos button[data-v=${i}]`);await p.evaluate(()=>dispatchEvent(new Event('resize')));await p.waitForTimeout(120);
 const d=await p.evaluate(()=>{const c=document.getElementById('cSellos');return [c.width,c.height,c.toDataURL('image/webp',.86)]});
 const f=R+'/tarjetas/'+i+'.webp';fs.writeFileSync(f,Buffer.from(d[2].split(',')[1],'base64'));console.log(i,d[0],d[1],fs.statSync(f).size)}
await b.close();s.close()})();
