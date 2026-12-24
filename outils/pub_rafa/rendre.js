// node r4.js DIR shots t1,t2,...   |  node r4.js DIR full
const {chromium}=require('playwright');const fs=require('fs');const [,,D,mode,arg]=process.argv;
(async()=>{const b=await chromium.launch();const N=mode=='full'?4:1;const out=D+(mode=='full'?'/f':'/pk');fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const ts=mode=='full'?null:arg.split(',').map(Number);
await Promise.all([...Array(N).keys()].map(async w=>{const c=await b.newContext({viewport:{width:1080,height:1920}});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('ECHEC',r.url().slice(0,80)));
await p.goto('file://'+D+'/pub.html');await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))});await p.waitForTimeout(500);
const n=ts?ts.length:Math.round(await p.evaluate(()=>TOTAL)*30);const s=Math.floor(n*w/N),e=Math.floor(n*(w+1)/N);
for(let i=s;i<e;i++){await p.evaluate(t=>render(t),ts?ts[i]:i/30);await p.screenshot({path:`${out}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:ts?70:92})}}));await b.close()})();
