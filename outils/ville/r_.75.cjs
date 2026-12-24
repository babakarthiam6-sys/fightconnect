const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [,,mode,a,b,pas]=process.argv;const M={'.js':'text/javascript','.html':'text/html','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURI(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':M[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await br.newPage({viewport:{width:400,height:400}});
p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});p.on('console',m=>m.type()=='error'&&console.log(m.text().slice(0,300)));
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?e=.75`);await p.waitForFunction('window.PRET',null,{timeout:120000});
if(mode=='plans'){const P=await p.evaluate('window.PLANS'),f=+a||.6;fs.mkdirSync(__dirname+'/pl',{recursive:true});for(let i=0;i<P.length;i++){const e=P[i+1]??P[i]+3,t=P[i]+(e-P[i])*f;fs.writeFileSync(`${__dirname}/pl/${String(i+1).padStart(2,'0')}.jpg`,Buffer.from(await p.evaluate(`image(${t})`),'base64'))}console.log(JSON.stringify(P.map(x=>+x.toFixed(2))))}
else if(mode=='essai'){for(const t of a.split(',')){const d=Date.now();fs.writeFileSync(`${__dirname}/essai_${t}.jpg`,Buffer.from(await p.evaluate(`image(${t})`),'base64'));console.log(t,Date.now()-d,'ms')}fs.writeFileSync(__dirname+'/cale.json','{}')}
else{fs.mkdirSync(__dirname+'/img',{recursive:true});for(let i=+a;i<+b;i+=+pas)fs.writeFileSync(`${__dirname}/img/${String(i).padStart(4,'0')}.jpg`,Buffer.from(await p.evaluate(`image(${i}/30)`),'base64'))}
await br.close();srv.close()});
