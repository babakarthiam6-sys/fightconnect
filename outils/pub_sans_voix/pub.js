// « ¿Quién hace volver al cliente? » — 4 vitrines en accordéon, aucune voix
const FIN=27.2,W=1080,TB=350;
const H=[t=>kf(t,[2.35,392.5],[2.95,950],[7.35,950],[7.8,140],[16.25,140],[16.8,0]),t=>kf(t,[2.35,392.5],[2.95,205],[7.35,205],[7.95,950],[12.25,950],[12.75,140],[16.25,140],[16.8,0]),t=>kf(t,[2.35,392.5],[2.95,205],[7.35,205],[7.95,240],[12.25,240],[12.85,950],[16.2,950],[16.75,0]),t=>1570-H[0](t)-H[1](t)-H[2](t)];
const ech=h=>h<=140?.46:h<392?lerp(.46,1.06,(h-140)/252):h<950?lerp(1.06,1.72,(h-392)/558):1.72;
const FAIL=[7.0,12.0,15.95];
const ETI=['TARJETA DE CARTÓN','UNA APP','DESCUENTOS','SELLO FIDELIDAD'],MUR=['#f6cfa4','#bcdcf2','#f5bdb6','#cfe6d2'],MU2=['#f0be8b','#a6cde9','#efa89f','#bbdabf'],SOL=['#b97a4a','#5f86a8','#a9574f','#2c5a4b'];
const STAMP=[18.35,18.95,19.45,19.85,20.2,20.5,20.75,20.97,21.17,21.85];
function comptoir(k,y,xw,h,c1,c2){T(0,y,k,0,()=>{rr(-40,-h,xw+40,h+30,10,c1);rr(-40,-h-16,xw+58,24,10,c2);g.strokeStyle='rgba(0,0,0,.16)';g.lineWidth=5;for(let i=1;i<4;i++){g.beginPath();g.moveTo(i*xw/4,-h+18);g.lineTo(i*xw/4,10);g.stroke()}})}
function etagere(x,y,k,s){T(x,y,k,0,()=>{rr(0,0,240,13,5,'#a8703f',INK,5);const K=['#d9452f','#fff3dc','#f0b030','#2f7a5b','#3e7cb1'];for(let i=0;i<5;i++)rr(14+i*45,-32+rnd(s+i)*6,30,31-rnd(s+i)*6,6,K[(i+s)%5],INK,5)})}
function croix(x,y,u){if(u<=0)return;const k=u<1?lerp(2.6,1,ou(u)):1;g.globalAlpha=cl(u*2.2);T(x,y,k,-.12,()=>{for(const[c,l]of[[INK,48],[RO,32]]){g.strokeStyle=c;g.lineWidth=l;g.lineCap='round';g.beginPath();g.moveTo(-52,-52);g.lineTo(52,52);g.moveTo(52,-52);g.lineTo(-52,52);g.stroke()}});g.globalAlpha=1}
function etiquette(i,t,y0,h,k){const gr=kf(t,[2.35,0],[2.95,1]),ouv=cl((h-420)/500),z=lerp(56,h<170?42:lerp(44,64,ouv),gr),y=lerp(y0+h*.62,h<170?y0+h/2:lerp(y0+h*.5,y0+92,ouv),gr),x=lerp(730,lerp(690,W/2,ouv),gr),u=bo(t,.2+i*.14,.6);if(u<=0)return;g.font=F(z);const w=g.measureText(ETI[i]).width+z*1.2;T(x,y,u,0,()=>{rr(-w/2,-z*.68,w,z*1.36,z*.68,'#fff');tx(ETI[i],0,z*.07,z,INK)})}
// --- objets
function carteCarton(x,y,k,r,n,mou=0){T(x,y,k,r,()=>{if(mou>0){g.beginPath();g.moveTo(-34,-20);g.quadraticCurveTo(0,-26,34,-18);g.quadraticCurveTo(40,10+mou*22,30,20+mou*26);g.quadraticCurveTo(18,8+mou*12,8,24+mou*30);g.quadraticCurveTo(-6,10+mou*14,-20,22+mou*22);g.quadraticCurveTo(-38,14,-34,-20);g.fillStyle='#cdb98f';g.strokeStyle=INK;g.lineWidth=5;g.fill();g.stroke();g.globalAlpha=.45;for(const[a,b]of[[-16,-6],[2,-4],[18,2]])el(a,b+mou*4,7,9,'#b0503c');g.globalAlpha=1;for(let i=0;i<3;i++)el(-14+i*15,40+((mou*70+i*17)%46),4,6,'#7fc3ee',INK,3)}
 else{rr(-36,-23,72,46,7,'#fff6de',INK,5);for(let i=0;i<10;i++){const X=-24+(i%5)*12,Y=-6+(i/5|0)*15;i<n?el(X,Y,5,5,RO):el(X,Y,4.4,4.4,null,'#b9a988',2.4)}}})}
function machine(x,y,k,t,on,ouv){const sh=on?Math.sin(t*61)*3.2:0;T(x+sh*k,y,k,on?Math.sin(t*47)*.014:0,()=>{el(0,2,92,10,'rgba(20,35,30,.2)');rr(-82,-190,164,188,16,'#f4f7f8');rr(-82,-190,164,38,14,'#d5dee3');el(-52,-171,9,9,GO,INK,4);el(-26,-171,9,9,'#8aa0ab',INK,4);rr(8,-181,56,20,6,'#25382f',INK,4);tx(on?'00:0'+Math.max(0,3-Math.floor((t-4.75)*2.4)):t>5?'FIN':'- - -',36,-170,15,'#7dffb0',{w:700});
 el(0,-82,62,62,'#aebcc4',INK,6);g.save();g.beginPath();g.arc(0,-82,48,0,7);g.clip();g.fillStyle=ouv>.5?'#3d4b52':'#8fcdf0';g.fillRect(-60,-150,120,140);if(t>4.7&&ouv<.5){const a=on?t*11:9.4;T(Math.cos(a)*18,-82+Math.sin(a)*18,1,a,()=>{rr(-30,-17,60,34,12,'#3c5a86',INK,5);T(18,-15,.5,.4,()=>carteCarton(0,0,1,0,1))});g.fillStyle='rgba(255,255,255,.75)';for(let i=0;i<9;i++){const b=a*.7+i*1.9;el(Math.cos(b)*34,-82+Math.sin(b*1.3)*34,6+i%3*3,6+i%3*3,'rgba(255,255,255,.8)')}}g.restore();el(0,-82,48,48,null,INK,5);if(ouv>0)T(-60,-82,[1-ouv*.55,1],0,()=>{el(-46*ouv,0,46,50,'rgba(200,230,245,.45)','#8a9aa2',12);el(-46*ouv,0,52,56,null,INK,4)});g.strokeStyle='rgba(255,255,255,.8)';g.lineWidth=7;g.lineCap='round';if(ouv<.5){g.beginPath();g.arc(0,-82,38,3.6,4.4);g.stroke()}})}
function fenetre(x,y,k,ro,f){if(k<=.02)return;T(x,y,k,ro,()=>{rr(-128,-62,256,124,14,'#fff');rr(-128,-62,256,30,14,'#3e7cb1');for(let i=0;i<3;i++)el(104-i*19,-47,6,6,['#ff7a66','#ffd05c','#8fe08a'][i],INK,3);f()})}
function billet(x,y,k,r){T(x,y,k,r,()=>{el(0,0,17,17,GO,INK,5);tx('€',0,2,21,'#8a5a10')})}
// carte Sello sur le téléphone : même dessin que la vraie carte
function carteSello(x,y,k,t){const n=STAMP.filter(s=>t>=s).length;T(x,y,k,0,()=>{rr(-430,-232,860,464,54,GR,INK,9);tx('Café de Paco',0,-168,62,CR);tx('9 cafés y el 10.º, gratis',0,-112,36,'#bfe0cc',{w:700});
 for(let i=0;i<10;i++){const X=-312+(i%5)*156,Y=-18+(i/5|0)*142,u=(t-STAMP[i])/.3,on=u>=0,z=on?(u<1?lerp(1.9,1,ou(u)):1):1;el(X,Y,58,58,i==9?'rgba(240,176,48,.16)':'rgba(255,255,255,.07)',i==9?GO:'rgba(255,248,234,.45)',6);if(!on)tx(i==9?'GRATIS':String(i+1),X,Y+3,i==9?25:40,i==9?GO:'rgba(255,248,234,.55)',{w:700});
  else T(X,Y,z,-.12+rnd(i)*.25,()=>{if(i==9)etoile(0,0,72,GO,Math.sin(t*2)*.1,10);else el(0,0,55,55,CR,'#d8c39a',5);const c=i==9?'#7a4c0c':GR;g.fillStyle=c;g.strokeStyle=c;g.beginPath();g.roundRect(-23,-15,38,33,[4,4,14,14]);g.fill();g.lineWidth=6;g.beginPath();g.arc(18,-1,9,-1.3,1.4);g.stroke();g.lineWidth=4;for(const q of[-12,1]){g.beginPath();g.moveTo(q,-22);g.quadraticCurveTo(q+5,-28,q,-35);g.stroke()}})}})}
function qr(x,y,k){T(x,y,k,0,()=>{rr(-46,-118,92,118,9,GR);rr(-36,-94,72,72,6,'#fff',null,0);g.fillStyle=INK;for(let i=0;i<9;i++)for(let j=0;j<9;j++){const c=(i<3&&j<3)||(i>5&&j<3)||(i<3&&j>5);if(!c&&rnd(i*9+j)>.5)g.fillRect(-31.5+i*7,-89.5+j*7,7,7)}for(const[a,b]of[[0,0],[6,0],[0,6]]){g.fillStyle=INK;g.fillRect(-31.5+a*7,-89.5+b*7,21,21);g.fillStyle='#fff';g.fillRect(-28+a*7,-86+b*7,14,14);g.fillStyle=INK;g.fillRect(-25+a*7,-83+b*7,8,8)}tx('TU TARJETA',0,-105,13,CR);tx('ESCANÉAME',0,-11,13,GO)})}
function tel(x,y,k,r,al=1){T(x,y,k,r,()=>{rr(-15,-26,30,52,7,'#22302b',INK,5);rr(-11,-21,22,40,4,al?'#dff5e6':'#7f8e88',null,0)})}
// --- scènes (repère : pied du mur, coordonnées en unités k)
const visage=(t,s,e)=>{const p=2.6+rnd(s)*1.3,q=(t+rnd(s+4)*p)%p;return q<.12?{...e,o:Math.min(e.o??1,Math.abs(q-.06)/.06)}:e};
function patron(i,k,y,t,o){bonhomme(105*k,y-26*k,k*.98,{...[{peau:'#e9b489',coiffe:'chauve',haut:'#f7f2e6',tab:'#b5563a'},{peau:'#c98e62',coiffe:'court',haut:'#4b8fc4',tab:'#24476b'},{peau:'#f3c79e',coiffe:'court',chev:'#a9632e',haut:'#f2d25c',tab:'#a9443a',lun:1},{peau:'#eeb78d',coiffe:'paco',haut:'#fff8ea',tab:GR}][i],...o})}
function client(i,x,y,k,o){bonhomme(x,y,k*.98,{...[{peau:'#a9683f',coiffe:'long',chev:'#2b1a16',haut:'#e8804a',bas:'#3c5a86'},{peau:'#f1c29a',coiffe:'casq',chev:'#d9452f',haut:'#6bb36b',bas:'#4a4f63'},{peau:'#d9a273',coiffe:'court',chev:'#23201f',haut:'#8e6bc0',bas:'#39465e'},{peau:'#9c5f3a',coiffe:'lucia',haut:GO,bas:'#3f5f8a'}][i],...o})}
function scene(i,t,y0,h){if(h<4)return;const k=ech(h),y=y0+h-(i==3?kf(t,[16.3,34],[16.95,365]):Math.max(24,k*26)),R=W/k,uN=t>2.35?1:0;
 g.save();g.beginPath();g.rect(0,y0,W,h);g.clip();g.fillStyle=MUR[i];g.fillRect(0,y0,W,h);g.fillStyle=MU2[i];for(let a=0;a<14;a++)g.fillRect(a*160+20,y0,70,h);g.fillStyle=SOL[i];g.fillRect(0,y,W,h);g.fillStyle='rgba(0,0,0,.14)';g.fillRect(0,y,W,8);
 if(h>300){if(i<3)etagere(W-300*k*.9-20,y-262*k,k*.9,i*3);etagere(16,y-300*k,k*.8,i*5+2)}
 const marche=(a,b,xa,xb)=>{const u=seg(t,a,b);return{x:lerp(xa,xb,ss(u)),ph:t*15,av:u>0&&u<1?Math.sin(Math.min(1,Math.min(u,1-u)*7)*Math.PI/2):0}};
 const px=q=>q*k; // unités → écran
 const pose=(q,o)=>client(i,px(q.x),y+(o.dy??0)*k,k,{ph:q.ph,av:q.av,...o});
 // entrée commune
 const ent=marche(-.35-i*.12,1.35+i*.12,(R>900?760:620)-i*20,268);
 if(i==0){ // CARTÓN
  const don=seg(t,3.35,3.75),va=marche(3.85,4.5,268,392),q=t<3.8?ent:va,jete=seg(t,4.42,4.78),fini=t>6.15;
  const mx=px(lerp(R+140,R-118,bo(t,3.6,.6)));
  patron(0,k,y,t,{e:visage(t,1,fini?{b:'triste',s:-1,rx:.8}:{b:t>2.9&&t<3.6?'rire':'sourire',rx:.9,ry:t>2.8&&t<3.4?.8:0}),hA:t>2.75&&t<3.85?[78,kf(t,[2.75,-40],[2.98,-96],[3.1,-14],[3.4,-26],[3.6,-52],[3.85,-20])]:fini?[72,-64,30,10]:mainRepos(1,t),hB:fini?[-72,-64,-30,10]:mainRepos(-1,t),inc:fini?0:.03});
  comptoir(k,y,170,92,'#c98a55','#f3dcb5');
  if(t<3.38)carteCarton(px(150),y-118*k,k*.95,coup(t,3.1)*.06,t>3.1?1:0);
  if(t>2.75&&t<3.4)T(px(188),y+kf(t,[2.75,-150],[2.98,-205],[3.1,-128],[3.4,-160])*k,k,0,()=>{rr(-13,-46,26,32,8,'#7a3b22');rr(-24,-16,48,18,5,'#4b2415')});
  if(t>3.6)machine(mx,y+4*k,k,t,t>4.78&&t<6.0,bo(t,6.05,.3));
  const e=t<2.9?{b:'sourire',rx:-.9}:t<4.8?{b:'rire',rx:t<3.8?-.8:.8}:t<6.05?{b:'sourire',rx:1,ry:.3}:t<6.35?{b:'o',o:1.25,s:-.6,rx:1}:{b:'triste',s:-1.1,rx:.5,ry:.6,o:1.05};
  const h0=t<3.35?mainRepos(1,t):t<4.42?[66,-58+Math.sin(t*4)*3]:t<4.8?[lerp(30,96,jete),lerp(-60,-96,jete)]:fini?[74,-96+Math.sin(t*9)*2]:mainRepos(1,t);
  pose(q,{d:t<3.8?-1:1,e:visage(t,3,e),hA:h0,hB:fini?[-40,-146,-34,10]:mainRepos(-1,t),dy:-Math.abs(coup(t,3.75,.4))*22,sq:coup(t,6.2,.4)*.12});
  if(don>0&&don<1)carteCarton(px(lerp(150,215,don)),y+lerp(-118,-112,don)*k-Math.sin(don*Math.PI)*70*k,k*.95,don*6.28,1);
  if(t>=3.75&&t<4.42)carteCarton(px(q.x)+66*k,y-(118+Math.sin(t*4)*3)*k,k*.9,.12,1);
  if(jete>0&&jete<1)T(lerp(px(480),mx,jete),lerp(y-150*k,y-86*k,jete)-Math.sin(jete*Math.PI)*90*k,k,jete*5,()=>{rr(-30,-17,60,34,12,'#3c5a86',INK,5);T(18,-15,.55,.4,()=>carteCarton(0,0,1,0,1))});
  if(fini)carteCarton(px(q.x)+74*k,y-148*k,k*1.25,Math.sin(t*5)*.1,1,.35+.65*seg(t,6.15,6.7));
  bulle('¡Mi tarjeta!',px(q.x)-20*k,y-292*k,58,bo(t,6.3,.4)*(1-inn(seg(t,7.3,7.5))),{dx:-70});}
 if(i==1){ // APP
  const sort=marche(11.35,12.15,268,R+120),q=t<11.3?ent:sort,fat=seg(t,8.6,11);
  patron(1,k,y,t,{e:visage(t,7,t>11.4?{b:'triste',s:-.8,rx:1}:{b:t>7.7&&t<9.2?'rire':'sourire',rx:.9}),hA:t>7.8&&t<11.3?[74,-118+Math.sin(t*9)*6]:mainRepos(1,t),hB:mainRepos(-1,t,2)});
  comptoir(k,y,170,92,'#4f81aa','#dceffb');
  const b=seg(t,9.0,10.9);
  const fw=[[8.35,478,-258,'d'],[8.85,452,-384,'c'],[9.3,190,-388,'p'],[9.75,484,-134,'s'],[10.2,196,-62,'k']],de=(f,j)=>{const a=f[0],tom=Math.max(0,t-11.25-j*.05);fenetre(px(f[1]),y+(f[2]+tom*tom*2300)*k,k*.86*bo(t,a,.4),(rnd(j+2)-.5)*.16+tom*(j%2?1.4:-1.2),()=>{const s=f[3];
    if(s=='d'){tx('Descargando…',0,-8,29);rr(-104,20,208,24,12,'#e6edf2',INK,4);rr(-104,20,24,24,12,G2,null,0);tx('3 %',0,33,20,INK,{w:700})}
    if(s=='c'){tx('Crea una cuenta',0,-8,29);rr(-100,16,200,30,8,'#f1f4f6','#9fb0ba',4);tx('Correo…',-60,32,19,'#8295a0',{w:700})}
    if(s=='p'){tx('Contraseña',0,-10,29);tx('mínimo 12 caracteres',0,22,20,RO,{w:700});tx('••••',0,44,26,INK)}
    if(s=='s'){tx('Código SMS',0,-8,29);for(let n=0;n<4;n++)rr(-86+n*46,14,34,36,6,'#f1f4f6','#9fb0ba',4)}
    if(s=='k'){tx('¿Aceptas cookies?',0,-6,27);rr(-70,16,140,32,14,G2,INK,4);tx('Aceptar',0,33,20,'#fff',{w:700})}})};
  if(t>9.3)de(fw[2],2);
  const e=t<8.2?{b:'sourire',rx:-.9}:t<9.2?{b:'sourire',rx:.7,ry:-.2}:t<10.2?{b:'plat',s:-.4,rx:.6,p:.35*fat}:{b:t>10.9?'triste':'plat',s:-.7,rx:t>11?-.6:.2,ry:.5,p:.5};
  pose(q,{d:t>11.3?1:t<8.3?-1:1,e:visage(t,9,e),barbe:b,hA:t<11.3?[62,-92+Math.sin(t*(t>8.4&&t<10.5?22:3))*2]:mainRepos(1,t),hB:mainRepos(-1,t),inc:fat*.06,ty:fat*6});
  if(t<11.4||t>0)tel(px(q.x)+(t>11.3?64:62)*k,y-(t>11.3?84:158)*k,k,.1);
  if(t>10.45&&t<11.4){const u=seg(t,10.45,10.9);g.strokeStyle='rgba(255,255,255,.95)';g.lineWidth=3.4*k;const X=px(q.x)+52*k,Y=y-262*k;for(let a=0;a<4;a++){g.beginPath();g.moveTo(X,Y);g.lineTo(X+Math.cos(a*.5+.1)*92*k*u,Y-Math.sin(a*.5+.1)*92*k*u);g.stroke()}for(let r=1;r<4;r++){g.beginPath();for(let a=0;a<4;a++){const f=r*24*k*u,X2=X+Math.cos(a*.5+.1)*f,Y2=Y-Math.sin(a*.5+.1)*f;a?g.quadraticCurveTo(X+Math.cos(a*.5-.15)*f*.86,Y-Math.sin(a*.5-.15)*f*.86,X2,Y2):g.moveTo(X2,Y2)}g.stroke()}}
  fw.forEach((f,j)=>j!=2&&t>f[0]&&de(f,j));
  bulle('¡Descarga la app!',px(165),y-300*k,54,bo(t,7.75,.4)*(1-inn(seg(t,9.15,9.3))),{dx:-70});
  bulle('Otro día…',px(q.x)+20*k,y-(t>11.3?300:296)*k,58,bo(t,10.95,.35)*(1-inn(seg(t,11.9,12.05))),{q:1,dx:-10});}
 if(i==2){ // DESCUENTOS
  const p=t<13.1?'−20 %':t<13.75?'−50 %':'−70 %',fl=[12.75,13.1,13.75].reduce((a,b)=>a+coup(t,b,.4),0),ton=bo(t,14.85,.45),reste=Math.max(0,Math.round(300*(1-seg(t,12.9,14.7))));
  patron(2,k,y,t,{e:visage(t,11,t<12.9?{b:'sourire',rx:.9}:t<14.8?{b:'grimace',s:-.9,rx:.8,o:1.15}:{b:'triste',s:-1.1,rx:.7}),sueur:t>13.1?t:0,tonneau:ton,haut:ton>.5?'#f3c79e':'#f2d25c',tab:ton>.5?null:'#a9443a',hA:t>12.9&&t<14.7?[70,-100+Math.sin(t*16)*14]:ton>.5?[74,-92,30,6]:mainRepos(1,t),hB:t>12.9&&t<14.7?[-66,-104+Math.cos(t*16)*14]:ton>.5?[-74,-92,-30,6]:mainRepos(-1,t),sq:coup(t,14.9,.4)*.14});
  comptoir(k,y,170,92,'#b8564b','#ffe3d8');
  T(px(168),y-108*k,k,0,()=>{rr(-34,-46,70,46,7,'#58616e');rr(-26,-38,54,20,4,'#1f2a26',INK,3);tx(reste+' €',1,-27,17,reste?'#7dffb0':'#ff7a66',{w:700});rr(-38,-6,78,18,5,'#7a8494')});
  if(h>300&&t>12.3){const f=Math.max(0,t-14.75);T(708+f*30,y-374*k+Math.max(0,f-.45)**2*3600,[k*.86*(1+coup(t,12.75)*.1),k*.86*Math.max(.06,1-Math.abs(fl)*.9)],f>0?bo(t,14.75,.5)*.34+Math.max(0,f-.45)*1.5:Math.sin(t*2)*.02,()=>{rr(-150,-62,300,124,20,RO);tx(p,0,8,92,'#fff')})}
  const N=[[12.95,1],[13.45,0],[13.95,3]];
  if(t<12.95){pose(ent,{d:-1,e:visage(t,13,{b:'sourire',rx:-.8}),hA:mainRepos(1,t),hB:mainRepos(-1,t)})}
  else{const X=marche(12.95,14.35,268,R+140);client(2,px(X.x),y,k,{ph:X.ph,av:X.av,e:{b:'rire',rx:.8},hA:[60,-118+Math.sin(t*14)*8],hB:[-60,-118-Math.sin(t*14)*8]});
   for(const[a,c]of[[13.15,1],[13.6,0]]){const Z=marche(a,a+1.75,R+110,R+300),u=seg(t,a,a+1.7),xx=lerp(R+110,-0,0),q=u<.5?lerp(R+120,330,ss(u*2)):lerp(330,R+140,ss(u*2-1));if(u>0&&u<1)client(c,px(q),y,k*.96,{ph:t*17,av:1,d:u<.5?-1:1,e:{b:'rire',rx:u<.5?-.8:.8},hA:[58,-112+Math.sin(t*15+a)*10],hB:[-58,-112-Math.sin(t*15+a)*10]})}}
  for(let n=0;n<22;n++){const a=12.95+n*.082,u=(t-a)/.85;if(u>0&&u<1)billet(px(lerp(168,300+rnd(n)*340,u)),y+(lerp(-150,-90-rnd(n+7)*160,u)-Math.sin(u*Math.PI)*(150+rnd(n+3)*120))*k,k*1.05,u*9)}
  if(t>14.7&&t<15.15){const u=seg(t,14.7,15.15);for(let n=0;n<7;n++){const a=n/7*6.28;g.globalAlpha=1-u;el(px(105)+Math.cos(a)*u*130*k,y-120*k+Math.sin(a)*u*110*k,(34-u*16)*k,(30-u*14)*k,'#fff',INK,4)}g.globalAlpha=1}
  bulle('¿Y yo qué gano?',px(168),y-300*k,58,bo(t,15.05,.4)*(1-inn(seg(t,16.1,16.25))),{dx:-90});}
 if(i==3){ // SELLO
  const n=STAMP.filter(s=>t>=s).length,j=t<17.2?1:0,q=marche(16.75,17.35,R+70,372),fini=t>21.85,ad=t>23.7;
  if(h>700){const wx=934,wy=y-268*k,nuit=t>18.4&&t<21.6?(n%2?1:0):0,z=T(wx,wy,k*.8,0,()=>{rr(-78,-86,156,172,16,nuit?'#22356b':'#a9dcf8',INK,8);g.save();g.beginPath();g.roundRect(-74,-82,148,164,13);g.clip();const s=STAMP.filter(s=>t>=s).at(-1)??17,u=ou(seg(t,s,s+.3));el(20,lerp(70,-34,u),24,24,nuit?'#fff6d6':'#ffd04a',null);if(nuit)for(let a=0;a<6;a++)el(-60+rnd(a)*120,-70+rnd(a+9)*90,3,3,'#fff');else{el(-34,-30,20,11,'#fff');el(-18,-38,17,13,'#fff')}el(-30,92,70,40,nuit?'#1c4a3c':'#7cc07a');el(50,96,60,36,nuit?'#17402f':'#68b06a');g.restore();g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.moveTo(0,-84);g.lineTo(0,84);g.moveTo(-76,0);g.lineTo(76,0);g.stroke()})}
  const saut=STAMP.reduce((a,s)=>{const u=(t-s)/.26;return a+(u>0&&u<1?Math.sin(u*Math.PI):0)},0);
  patron(3,k,y,t,{e:visage(t,17,{b:t>18.3&&!ad?'rire':'sourire',rx:ad?0:.9,ry:ad?0:-.1,joie:1}),hA:fini||ad?[78,-128+Math.sin(t*9)*12]:t>17.1&&t<18.2?[84,-62]:mainRepos(1,t),hB:fini&&!ad?[-70,-128-Math.sin(t*9)*12]:mainRepos(-1,t),sq:-saut*.03});
  comptoir(k,y,206,92,'#2f6b55','#f6e7c8');qr(px(206),y-108*k,k*(.92+coup(t,17.0,.4)*.1));
  client(3,px(q.x),y-saut*(n==10?60:26)*k,k,{ph:q.ph,av:q.av,d:ad?1:-1,derriere:0,e:visage(t,19,t<17.7?{b:'sourire',rx:-.8}:fini?{b:'rire',joie:1,o:t<23.5?.05:1}:{b:n?'rire':'o',rx:-.5,ry:n?-.6:0,o:n?1:1.2}),hA:ad?[72,-126+Math.sin(t*10)*14]:fini?[84,-88]:mainRepos(-1,t),hB:ad||fini?mainRepos(ad?-1:1,t):[lerp(-60,-70,seg(t,17.35,17.6)),kf(t,[17.3,-30],[17.65,-100])],...(ad||fini?{}:{hA:[-kf(t,[17.3,60],[17.65,78]),kf(t,[17.3,-30],[17.65,-104])],hB:[62,-20+Math.sin(t*3)*3]}),sq:-saut*.05});
  if(!fini&&t>17.2)tel(px(q.x)-kf(t,[17.3,60],[17.65,78])*k,y+(kf(t,[17.3,-88],[17.65,-164])-saut*26)*k,k*1.05,-.1);
  if(t>17.7&&t<18.25){const u=seg(t,17.7,18.25);g.globalAlpha=.55*Math.sin(u*Math.PI);g.fillStyle='#8dffc4';g.beginPath();g.moveTo(px(q.x-84),y-170*k);g.lineTo(px(166),y-218*k);g.lineTo(px(166),y-118*k);g.closePath();g.fill();g.globalAlpha=1;g.strokeStyle='#eafff3';g.lineWidth=5;const yy=y-lerp(212,130,(u*2)%1)*k;g.beginPath();g.moveTo(px(170),yy);g.lineTo(px(242),yy);g.stroke()}
  if(fini){const u=bo(t,21.95,.5),cx=px(q.x)+(ad?0:98)*k,cy=y-(ad?0:150)*k;if(!ad)T(cx,cy,k*u*1.35,Math.sin(t*3)*.05,()=>{rr(-24,-26,44,44,[6,6,18,18],'#fff',INK,6);g.beginPath();g.arc(24,-6,11,-1.4,1.5);g.strokeStyle=INK;g.lineWidth=7;g.stroke();el(-2,-24,19,5,'#6b3f22',INK,4);tx('♥',-2,2,26,RO);for(const q of[-10,6]){g.strokeStyle='rgba(255,255,255,.9)';g.lineWidth=5;g.beginPath();const v=t*4+q;g.moveTo(q,-36);g.quadraticCurveTo(q+Math.sin(v)*9,-48,q,-60);g.stroke()}})}
  // rideau « ? »
  const rv=inn(seg(t,16.35,16.8));if(rv<1){const yy=y0-rv*(h+60);g.fillStyle=GR;g.fillRect(0,yy,W,h+4);g.fillStyle='#2c5a4b';for(let a=0;a<9;a++)g.fillRect(a*124+14,yy,56,h+4);g.fillStyle=GO;for(let a=0;a<19;a++){g.beginPath();g.arc(a*60,yy+h+2,30,0,Math.PI);g.fill()}T(W/2,yy+h/2,1+Math.sin(t*5)*.06,Math.sin(t*3)*.09,()=>tx('?',0,8,Math.min(210,h*.72),GO,{s:INK,l:20}))}}
 if(i<3){const f=seg(t,FAIL[i],FAIL[i]+.22);if(f>0){g.globalAlpha=.62*f;g.fillStyle='#8d9694';g.globalCompositeOperation='saturation';g.fillRect(0,y0,W,h);g.globalCompositeOperation='multiply';g.fillStyle='#b9c0be';g.fillRect(0,y0,W,h);g.globalCompositeOperation='source-over';g.globalAlpha=1}}
 if(i<3)etiquette(i,t,y0,h,k);
 if(i<3){const q=seg(t,FAIL[i]+.3,FAIL[i]+.7),u=seg(t,FAIL[i],FAIL[i]+.2);if(u>0)T(lerp(W/2,330,q),y0+h*lerp(.46,.5,q),lerp(2.1,.72,q),0,()=>croix(0,0,u))}
 g.restore();g.fillStyle=INK;g.fillRect(0,y0-4,W,8)}
function confettis(t,a){if(t<a||t>a+3.2)return;const u=t-a;for(let i=0;i<90;i++){const A=-Math.PI/2+(rnd(i)-.5)*2.5,v=900+rnd(i+30)*1100,x=W/2+Math.cos(A)*v*u*(1-u*.16),y=860+Math.sin(A)*v*u+u*u*980;if(y>1950)continue;T(x,y,1,u*(rnd(i+5)*14-7),()=>{g.fillStyle=[GO,RO,'#fff','#8fd0a8','#5fa8dc'][i%5];g.globalAlpha=cl((3.2-u)/.6);g.fillRect(-13,-8*Math.abs(Math.cos(u*9+i)),26,16*Math.abs(Math.cos(u*9+i))+2);g.globalAlpha=1})}}
const temps=t=>t<1?t:t<1.9?1+(t-1)*1.5:t+.45;
function dessine(t0){const t=temps(t0);g.setTransform(1,0,0,1,0,0);g.fillStyle=CR;g.fillRect(0,0,W,1920);
 const sec=coup(t,3.1,.3)*7+FAIL.reduce((a,f)=>a+coup(t,f+.1,.35)*9,0)+coup(t,21.87,.4)*10;g.save();g.translate(sec,sec*.6);
 let y=TB;for(let i=0;i<4;i++){const h=H[i](t);scene(i,t,y,h+(i==3?20:0));y+=h}
 // bandeau titre
 const v=seg(t,16.35,16.7);g.fillStyle=CR;g.fillRect(-20,-20,W+40,TB+16);if(v>0){g.fillStyle=GO;g.fillRect(-20,-20,(W+40)*ou(v),TB+16)}g.fillStyle=INK;g.fillRect(-20,TB-8,W+40,8);
 const a=1+.0*t;if(t<16.5){T(W/2,236,.8+.2*Math.min(1.1,bo(t+.3,0,.5)),0,()=>{tx('¿Quién hace',0,-40,94);tx('volver al cliente?',0,52,94,RO)})}
 else T(W/2,236,.7+.3*bo(t,16.6,.5),0,()=>{tx('La tarjeta que',0,-40,94);tx('no se pierde',0,52,94,GR)});
 rr(W/2-119,88,238,42,21,'rgba(28,47,41,.86)',null,0);tx('Historia inventada',W/2,111,25,'#fff',{w:700});
 // carte tampons
 if(t>17.95&&t<24.2){const u=bo(t,17.98,.55)*(1-inn(seg(t,23.6,23.85))),z=1+coup(t,21.87,.45)*.12;if(u>.02)carteSello(W/2,632,.93*u*z,t);const l=t<21.8?['Un sello por visita',18.45]:['¡El 10.º, gratis!',21.95],q=bo(t,l[1],.45)*(1-inn(seg(t,23.5,23.7)));if(q>.02)T(W/2,908,q,0,()=>{g.font=F(66);const w=g.measureText(l[0]).width+70;rr(-w/2,-50,w,100,50,t<21.8?'#fff':RO);tx(l[0],0,5,66,t<21.8?INK:'#fff')})}
 // carte de fin
 if(t>23.7){const u=bo(t,23.8,.55),b=1+.035*Math.sin(t*6)+coup(t,25.55,.35)*-.09;T(W/2,712,u,0,()=>{rr(-440,-270,880,560,56,'#fff',INK,9);tx('Sello Fidelidad',0,-178,96,GR);T(0,-22,b,0,()=>{rr(-385,-76,770,152,76,GO,INK,8);tx('Crea tu demo gratis',0,8,76,INK)});tx('Sin app',0,118,62,G2);tx('Enlace en el perfil',0,204,62,INK)});
  const p=kf(t,[24.9,0],[25.5,1]);if(p>0)T(lerp(1130,905,p),lerp(1180,742,p)+coup(t,25.55,.3)*26,1.45,-.5,()=>{rr(-15,-20,30,86,15,'#fff',INK,7);rr(-34,34,82,72,26,'#fff',INK,7);g.fillStyle='#fff';g.fillRect(-11,20,22,50)})}
 g.restore();confettis(t,21.9);
 // jauge du temps très fine
 }
window.image=t=>{dessine(t);return C.toDataURL('image/jpeg',.94).split(',')[1]};
document.fonts.ready.then(()=>Promise.all([document.fonts.load('800 90px Ba','¿Quién?€'),document.fonts.load('700 30px Ba','x')])).then(()=>window.PRET=1);
