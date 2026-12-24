// Petite boîte à dessin 2D maison : bonhommes, bulles, textes, élans
const C=document.getElementById('c'),g=C.getContext('2d',{willReadFrequently:false});
const INK='#1c2f29',CR='#fff8ea',GO='#f0b030',GR='#1f3d33',G2='#2f7a5b',RO='#d9452f';
const lerp=(a,b,u)=>a+(b-a)*u,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=u=>{u=cl(u);return u*u*(3-2*u)},ou=u=>1-Math.pow(1-cl(u),3),inn=u=>Math.pow(cl(u),3),
rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)},seg=(t,a,b)=>cl((t-a)/(b-a)),
kf=(t,...k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<=k[i][0])return lerp(k[i-1][1],k[i][1],ss((t-k[i-1][0])/(k[i][0]-k[i-1][0])));return k.at(-1)[1]},
bo=(t,a,d=.5)=>{const u=(t-a)/d;return u<=0?0:u>=1?1:1-Math.exp(-u*6.5)*Math.cos(u*12)},   // arrive avec un rebond
coup=(t,a,d=.35)=>{const u=(t-a)/d;return u<0||u>1?0:Math.sin(u*Math.PI*3)*Math.exp(-u*3.2)};
const F=(z,w=800)=>`${w} ${z}px Ba`;
function rr(x,y,w,h,r,f,s=INK,l=6){g.beginPath();g.roundRect(x,y,w,h,Array.isArray(r)?r:Math.min(r,w/2,h/2));if(f){g.fillStyle=f;g.fill()}if(s&&l){g.strokeStyle=s;g.lineWidth=l;g.lineJoin='round';g.stroke()}}
function el(x,y,a,b,f,s=null,l=6,ro=0){g.beginPath();g.ellipse(x,y,Math.max(.1,a),Math.max(.1,b),ro,0,7);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=l;g.stroke()}}
function tr(p,w,c,o=6){g.lineCap='round';g.lineJoin='round';g.beginPath();p();if(o){g.strokeStyle=INK;g.lineWidth=w+o*2;g.stroke()}g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function tx(s,x,y,z,c=INK,o={}){g.font=F(z,o.w??800);let k=1;if(o.max){const m=g.measureText(s).width;if(m>o.max){z*=o.max/m;g.font=F(z,o.w??800)}}g.textAlign=o.a??'center';g.textBaseline='middle';if(o.s){g.strokeStyle=o.s;g.lineWidth=o.l??z*.2;g.lineJoin='round';g.strokeText(s,x,y)}g.fillStyle=c;g.fillText(s,x,y)}
const T=(x,y,s,r,f)=>{g.save();g.translate(x,y);if(r)g.rotate(r);if(s!==1)Array.isArray(s)?g.scale(s[0],s[1]):g.scale(s,s);f();g.restore()};
function bulle(s,x,y,z,k,o={}){if(k<=.02)return;const L=s.split('|');g.font=F(z);const w=Math.max(...L.map(q=>g.measureText(q).width))+z*1.1,h=L.length*z*1.02+z*.62,q=o.q??-1;T(x,y,k,o.r??0,()=>{const X=-w/2-(o.dx??0),Y=-h-z*.55;
  g.beginPath();g.moveTo(q*z*.15,-z*.75);g.lineTo(q*z*.55,z*.12);g.lineTo(q*z*.75+z*.35*-q+z*.5,-z*.75);g.closePath();g.strokeStyle=INK;g.lineWidth=12;g.lineJoin='round';g.stroke();rr(X,Y,w,h,z*.6,o.f??'#fff',INK,6);g.fillStyle=o.f??'#fff';g.beginPath();g.moveTo(q*z*.15-2,-z*.75);g.lineTo(q*z*.55,z*.06);g.lineTo(q*z*.75+z*.35*-q+z*.5+2,-z*.75);g.closePath();g.fill();L.forEach((l,i)=>tx(l,X+w/2,Y+z*.86+i*z*1.02,z,o.c??INK))})}
// ---- bonhomme : pieds en (0,0). o: haut,bas,peau,coiffe,tab,ph,av,e{o,b,s,rx,ry},hG,hD(mains),inc,sq,barbe,tonneau,d
function bonhomme(x,y,k,o){const d=o.d??1,ph=o.ph??0,av=o.av??0,bob=Math.abs(Math.sin(ph))*7*av,e=o.e??{},sq=o.sq??0,peau=o.peau??'#f0bf94';
 el(x,y+3*k,58*k,9*k,'rgba(20,35,30,.20)');
 T(x,y,[k*(1+sq*.5),k*(1-sq)],0,()=>{
  for(const s of[-1,1]){const p=ph+(s>0?Math.PI:0),fx=s*22+Math.sin(p)*30*av,ly=-Math.max(0,Math.cos(p))*18*av;tr(()=>{g.moveTo(s*21,-58-bob);g.quadraticCurveTo(s*21+Math.sin(p)*12*av+d*4*av,-32+ly,fx,-10+ly)},22,o.bas??'#3c5a86');g.save();g.translate(fx+d*7,-8+ly);rr(-20,-9,40,19,9,o.pied??'#2c2a33');g.restore()}
  T(0,-bob-52,1,(o.inc??0),()=>{
   const epaule=s=>[s*44,-84],bras=(s,h)=>{if(!h)return;const[ex,ey]=epaule(s),mx=(ex+h[0])/2+s*Math.abs(h[2]??20),my=(ey+h[1])/2+(h[3]??22);tr(()=>{g.moveTo(ex,ey);g.quadraticCurveTo(mx,my,h[0],h[1])},22,o.haut);el(h[0],h[1],15,15,peau,INK,6)};
      rr(-52,-104,104,112,38,o.haut);
   if(o.logo){g.fillStyle=o.logo;g.beginPath();g.arc(0,-52,15,0,7);g.fill()}
   if(o.tab){g.fillStyle=o.tab;g.beginPath();g.roundRect(-36,-72,72,78,14);g.fill();g.strokeStyle=o.tab;g.lineWidth=8;g.beginPath();g.moveTo(-28,-70);g.lineTo(-24,-101);g.moveTo(28,-70);g.lineTo(24,-101);g.stroke();rr(-17,-38,34,24,6,null,'rgba(255,255,255,.35)',4)}
   if(o.tonneau>0)T(0,(1-o.tonneau)*-300,1,0,()=>{rr(-66,-78,132,92,20,'#b9793f');for(const x of[-34,0,34]){g.strokeStyle='#8d5829';g.lineWidth=5;g.beginPath();g.moveTo(x,-76);g.lineTo(x*1.1,12);g.stroke()}rr(-69,-66,138,13,5,'#8a96a0');rr(-69,-12,138,13,5,'#8a96a0');for(const s of[-1,1]){g.strokeStyle='#6d4422';g.lineWidth=9;g.beginPath();g.moveTo(s*40,-78);g.lineTo(s*30,-104);g.stroke()}});
   // tête
   T(0,-164+(o.ty??0),1,o.tete??0,()=>{const h=o.coiffe;
    if(h=='lucia'){for(const[a,b,r]of[[0,-88,30],[-24,-74,24],[24,-74,24],[0,-66,26]])el(a,b,r,r,'#3a241c',INK,6);for(const[a,b,r]of[[0,-88,28],[-24,-74,22],[24,-74,22],[0,-64,30]])el(a,b,r-2,r-2,'#3a241c');for(let i=0;i<9;i++){const a=Math.PI*(1.02+i*.12);el(Math.cos(a)*72,Math.sin(a)*66+4,22,22,'#3a241c',INK,6)}for(let i=0;i<9;i++){const a=Math.PI*(1.02+i*.12);el(Math.cos(a)*70,Math.sin(a)*64+4,20,20,'#3a241c')}}
    if(h=='long'){rr(-84,-66,168,142,52,o.chev??'#c96a2f')}
    el(-d*72,8,13,17,peau,INK,6);rr(-74,-68,148,138,64,peau);
    if(h=='lucia'){g.save();g.beginPath();g.roundRect(-71,-65,142,132,62);g.clip();for(let i=0;i<7;i++)el(-62+i*21,-60+Math.abs(i-3)*3.4,19,17,'#3a241c');g.restore()}
    if(h=='paco'){g.save();g.beginPath();g.roundRect(-72,-66,144,134,62);g.clip();g.fillStyle='#4a3527';g.beginPath();g.moveTo(-80,-20);g.quadraticCurveTo(-62,-34,-44,-36);g.quadraticCurveTo(0,-56,46,-38);g.quadraticCurveTo(66,-30,80,-18);g.lineTo(80,-90);g.lineTo(-80,-90);g.fill();g.restore()}
    if(h=='court'){g.save();g.beginPath();g.roundRect(-72,-66,144,134,62);g.clip();g.fillStyle=o.chev??'#2d2320';g.fillRect(-80,-80,160,44);g.beginPath();g.moveTo(-80,-40);g.lineTo(80,-40);g.lineTo(80,-24);g.quadraticCurveTo(10,-42,-80,-14);g.fill();g.restore()}
    if(h=='casq'){g.fillStyle=o.chev??'#d9452f';g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.moveTo(-76,-24);g.quadraticCurveTo(-72,-84,0,-84);g.quadraticCurveTo(72,-84,76,-24);g.closePath();g.fill();g.stroke();rr(d>0?20:-104,-38,84,18,9,o.chev??'#d9452f')}
    if(h=='chauve'){for(const s of[-1,1])el(s*66,-2,12,20,'#8b8f96',INK,5)}
    if(h=='long'){g.save();g.beginPath();g.roundRect(-72,-66,144,134,62);g.clip();g.fillStyle=o.chev??'#c96a2f';g.beginPath();g.moveTo(-80,-10);g.quadraticCurveTo(-30,-20,-6,-52);g.quadraticCurveTo(30,-18,80,-14);g.lineTo(80,-90);g.lineTo(-80,-90);g.fill();g.restore()}
    // visage
    const O=e.o??1,rx=e.rx??0,ry=e.ry??0,S=e.s??0,dx=d*12;
    if(o.barbe>0){const B=o.barbe;g.fillStyle='#8a5a34';g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.moveTo(-70,14);g.quadraticCurveTo(-68,50+B*34,-30,58+B*74);g.quadraticCurveTo(0,70+B*110,30,58+B*74);g.quadraticCurveTo(68,50+B*34,70,14);g.quadraticCurveTo(40,30,24,20);g.quadraticCurveTo(0,12,-24,20);g.quadraticCurveTo(-40,30,-70,14);g.closePath();g.fill();g.stroke()}
    for(const s of[-1,1]){const X=dx+s*27,Y=-8;if(O<.14){g.strokeStyle=INK;g.lineWidth=7;g.lineCap='round';g.beginPath();e.b=='rire'||e.joie?g.arc(X,Y+8,13,Math.PI*1.1,Math.PI*1.9):g.arc(X,Y-6,13,.3,Math.PI-.3);g.stroke()}
     else{el(X,Y,18,22*O,'#fff',INK,5);g.save();g.beginPath();g.ellipse(X,Y,17,21*O,0,0,7);g.clip();el(X+rx*7+d*2,Y+ry*7+2,9.5,11.5,'#1c1410');el(X+rx*7+d*2+3.5,Y+ry*7-3,3.4,3.8,'#fff');if(e.p){g.fillStyle=peau;g.fillRect(X-20,Y-24,40,24*O*e.p);}g.restore()}
     g.strokeStyle=o.sourc??'#2a1a14';g.lineWidth=8;g.lineCap='round';g.beginPath();const yb=Y-34-Math.max(0,O-1)*24;g.moveTo(X-s*13,yb+S*8);g.lineTo(X+s*14,yb-S*7);g.stroke();
     if(e.j!==0)el(X+s*20,20,11,7,'rgba(230,80,60,.26)')}
    el(dx+d*9,14,8,7,'rgba(150,70,40,.35)');
    const mx=dx+d*2,my=38,b=e.b??'sourire';g.strokeStyle=o.barbe>.45?'#ffe2cc':INK;g.lineWidth=6;g.lineCap='round';g.beginPath();
    if(b=='sourire'){g.arc(mx,my-13,17,.35,Math.PI-.35);g.stroke()}else if(b=='rire'){g.moveTo(mx-25,my-9);g.quadraticCurveTo(mx,my-3,mx+25,my-9);g.quadraticCurveTo(mx+20,my+24,mx,my+24);g.quadraticCurveTo(mx-20,my+24,mx-25,my-9);g.fillStyle='#7a1f1c';g.fill();g.save();g.clip();el(mx,my+22,14,10,'#ef7a6d');g.restore();g.stroke()}
    else if(b=='triste'){g.arc(mx,my+17,17,Math.PI*1.2,Math.PI*1.8);g.stroke()}else if(b=='o'){el(mx,my+2,10,14,'#7a1f1c',INK,6)}else if(b=='grimace'){rr(mx-24,my-9,48,19,8,'#fff');g.lineWidth=4;for(const q of[-10,0,10]){g.beginPath();g.moveTo(mx+q,my-8);g.lineTo(mx+q,my+9);g.stroke()}}else{g.moveTo(mx-14,my+3);g.lineTo(mx+14,my+3);g.stroke()}
    if(h=='paco'){g.fillStyle='#4a3527';g.strokeStyle=INK;g.lineWidth=5;g.beginPath();g.moveTo(mx,20);g.quadraticCurveTo(mx+14,12,mx+34,30);g.quadraticCurveTo(mx+16,36,mx,29);g.quadraticCurveTo(mx-16,36,mx-34,30);g.quadraticCurveTo(mx-14,12,mx,20);g.fill();g.stroke()}
    if(o.lun){for(const s of[-1,1])rr(dx+s*27-23,-32,46,46,20,'rgba(255,255,255,.12)',INK,6);g.beginPath();g.moveTo(dx-4,-12);g.lineTo(dx+4,-12);g.stroke()}
    if(o.sueur)for(let i=0;i<3;i++){const u=(o.sueur*1.6+i*.33)%1;g.globalAlpha=1-u;el(-d*(58+i*13),-62-u*30+i*18,5,8,'#8fd0f5',INK,3);g.globalAlpha=1}
   });
   for(const h of[o.hB,o.hA])if(h)bras(h[0]<0?-1:1,h);
  })})}
const mainRepos=(d,t,k=0)=>[d*64,-20+Math.sin(t*3+k)*3];
function etoile(x,y,r,c,ro=0,n=5){g.beginPath();for(let i=0;i<n*2;i++){const a=ro+i*Math.PI/n-Math.PI/2,q=i%2?r*.48:r;g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath();g.fillStyle=c;g.strokeStyle=INK;g.lineWidth=5;g.lineJoin='round';g.fill();g.stroke()}
