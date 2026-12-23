import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const W=1080,H=1920;
await Promise.all([document.fonts.load('80px Fr'),document.fonts.load('80px In')]);
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lin=(t,a,b)=>cl((t-a)/(b-a));
const doux=x=>x*x*(3-2*x),out=x=>1-Math.pow(1-x,3),back=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const mix=(a,b,k)=>a+(b-a)*k;
const G='#1f5a45',CR='#fbf1df',OR='#e2a12e',ROSE='#e8735a',BOIS='#b97a45',PIER='#e9dcc6';
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
const S=new T.Scene(),cam=new T.PerspectiveCamera(35,W/H,1,400);S.add(cam);
const hemi=new T.HemisphereLight('#dff1ff','#c9a06a',1.5);S.add(hemi);
const sol=new T.DirectionalLight('#fff0d6',3.1);sol.position.set(34,46,38);sol.castShadow=true;sol.shadow.mapSize.set(2048,2048);
Object.assign(sol.shadow.camera,{left:-26,right:26,top:30,bottom:-22,near:10,far:130});sol.shadow.bias=-.0006;sol.shadow.normalBias=.05;S.add(sol);
const chaud=new T.PointLight('#ffb547',0,40,1.4);chaud.position.set(-3,5,5);S.add(chaud);

/* ---- voxels ---- */
const V=new Map(),K=(x,y,z)=>x+','+y+','+z,put=(x,y,z,c,o={})=>V.set(K(x,y,z),{x,y,z,c,...o});
const box=(x0,x1,y0,y1,z0,z1,c,o)=>{for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)put(x,y,z,typeof c=='function'?c(x,y,z):c,o)};
for(let x=-16;x<=16;x++)for(let z=-15;z<=15;z++){const r=Math.hypot(x,z*1.05);
  if(r<16.3){const dalle=z>=2&&z<=11&&Math.abs(x)<=12;put(x,0,z,dalle?((x+z)&1?PIER:'#dfcfb4'):(rnd()<.5?'#7fbf5a':'#74b552'))}
  if(r<15.6)put(x,-1,z,'#9a6a42'); if(r<14.2&&r>9)put(x,-2,z,'#865936'); if(r<12.2)put(x,-3,z,'#764c2d'); if(r<8.6)put(x,-4,z,'#653f25');}
// murs
for(let y=1;y<=10;y++)for(let x=-9;x<=9;x++)for(let z=-9;z<=1;z++){
  if(!(x==-9||x==9||z==-9||z==1))continue;
  const vit=z==1&&x>=-7&&x<=1&&y>=3&&y<=7,porte=z==1&&x>=4&&x<=6&&y<=7,cote=(x==9||x==-9)&&z>=-6&&z<=-2&&y>=4&&y<=7;
  if(vit||cote){const m=vit?(x==-3||y==3&&0):z==-4;put(x,y,z,m?CR:'#ffd98a',m?{}:{v:1});continue}
  if(porte){put(x,y,z,y>=4&&x==5?'#ffd98a':BOIS,y>=4&&x==5?{v:1}:{});continue}
  put(x,y,z,y<=2?G:((y%2&&(x+z)%4==0)?'#f1e2c8':CR));}
box(-10,10,11,11,-10,2,G);box(-9,9,12,12,-9,1,(x,y,z)=>x==-9||x==9||z==-9||z==1?G:'#cdbb9c');
// store rayé
for(let x=-9;x<=9;x++){const c=Math.floor((x+9)/2)&1?CR:ROSE;put(x,9,2,c);put(x,9,3,c);put(x,8,4,c);put(x,8,5,c);put(x,7,5,c)}
// enseigne CAFÉ
const L={C:['111','100','100','100','111'],A:['111','101','111','101','101'],F:['111','100','110','100','100'],E:['111','100','110','100','111']};
[...'CAFE'].forEach((ch,i)=>L[ch].forEach((row,j)=>[...row].forEach((b,k)=>{if(b=='1')put(-7+i*4+k,17-j,1,OR,{e:1})})));put(7,19,1,OR,{e:1});
[-6,6].forEach(x=>put(x,12,0,G));
// jardinières, tables, arbre, lampe
box(-8,2,1,1,3,3,BOIS);for(let x=-8;x<=2;x++)put(x,2,3,x%3==0?ROSE:(x%3==1||x%3==-2)?'#5aa64a':OR);
const table=(x,z,c)=>{put(x,1,z,'#5d4a3c');put(x,2,z,'#5d4a3c');box(x-1,x+1,3,3,z-1,z+1,CR);put(x,4,z,'#5d4a3c');put(x,5,z,'#5d4a3c');put(x,6,z,'#5d4a3c');
  for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++)if(Math.abs(a)+Math.abs(b)<6)put(x+a,Math.max(Math.abs(a),Math.abs(b))>1?7:8,z+b,(a+b)&1?CR:c);
  [[-3,0],[3,0]].forEach(([a])=>{put(x+a,1,z,BOIS);put(x+a,2,z,BOIS)})};
table(-8,8,ROSE);table(0,9,'#3f8d70');
box(13,13,1,5,-2,-2,'#7d5433');for(let x=-3;x<=3;x++)for(let y=-2;y<=3;y++)for(let z=-3;z<=3;z++){const r=Math.hypot(x,y*1.1,z);if(r<3.4&&r>1.8&&rnd()<.93)put(12+x+1,8+y,-2+z,rnd()<.5?'#5aa64a':'#4c9640')}
box(-13,-13,1,4,-3,-3,'#7d5433');for(let x=-2;x<=2;x++)for(let y=-2;y<=2;y++)for(let z=-2;z<=2;z++){const r=Math.hypot(x,y,z);if(r<2.6&&r>1.2)put(-13+x,6+y,-3+z,rnd()<.5?'#6cb457':'#5aa64a')}
box(11,11,1,8,5,5,'#2b3b35');put(11,9,5,'#ffe2a0',{v:1});put(11,10,5,'#2b3b35');
// on ne garde que les cubes visibles
let vox=[...V.values()].filter(v=>![[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]].every(([a,b,c])=>V.has(K(v.x+a,v.y+b,v.z+c))));
const ymin=-4,ymax=19;vox.forEach(v=>{const h=(v.y-ymin)/(ymax-ymin);v.s=(v.y<=0?-1.75+v.y*.12:-.45+4.35*Math.pow((v.y-1)/18,.8))+rnd()*.55+Math.hypot(v.x,v.z)*.012;
  let n=0;for(let a=-1;a<=1;a++)for(let b=0;b<=1;b++)for(let c=-1;c<=1;c++)if((a||b||c)&&V.has(K(v.x+a,v.y+b,v.z+c)))n++;v.ao=1-n*.016;v.r=rnd()});
const geo=new RoundedBoxGeometry(1,1,1,2,.09);
const mk=(list,mat)=>{const m=new T.InstancedMesh(geo,mat,list.length);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;const c=new T.Color();
  list.forEach((v,i)=>{c.set(v.c).multiplyScalar(v.ao*(.965+v.r*.07));m.setColorAt(i,c)});S.add(m);return{m,list}};
const matV=new T.MeshStandardMaterial({roughness:.25,emissive:'#ffb445',emissiveIntensity:0}),matE=new T.MeshStandardMaterial({roughness:.35,metalness:.25,emissive:'#ff9d1c',emissiveIntensity:.05});
const lots=[mk(vox.filter(v=>!v.v&&!v.e),new T.MeshStandardMaterial({roughness:.72})),mk(vox.filter(v=>v.v),matV),mk(vox.filter(v=>v.e),matE)];
window.INFO={cubes:vox.length,starts:vox.map(v=>v.s).sort((a,b)=>a-b)};
const O=new T.Object3D();
function batir(t){for(const{m,list}of lots){list.forEach((v,i)=>{const p=lin(t,v.s,v.s+.5),q=1-out(p);
  O.position.set(v.x+(v.r-.5)*6*q,v.y+13*q-(p>=1?0:0)+(p>.0&&p<1?Math.sin(p*Math.PI)*.0:0),v.z+(v.r*7%1-.5)*6*q);O.rotation.set(q*3*(v.r-.5),q*4*(v.r-.5),q*2);
  O.scale.setScalar(p<=0?0:Math.min(1,.25+p*1.2));O.updateMatrix();m.setMatrixAt(i,O.matrix)});m.instanceMatrix.needsUpdate=true}}
// nuages
const nu=new T.MeshStandardMaterial({color:'#fff',roughness:1,emissive:'#fff',emissiveIntensity:.25});const nuages=[];
[[-26,25,-30,1.5],[24,31,-34,1.2],[4,40,-44,1.7]].forEach(([x,y,z,s])=>{const g=new T.Group();[[0,0,0,5,2.4],[3.4,.2,0,4,1.8],[-3.4,-.1,0,4,1.7],[.8,1.6,0,3.4,1.8]].forEach(([a,b,c,w,h])=>{const m=new T.Mesh(new RoundedBoxGeometry(w,h,3,3,.6),nu);m.position.set(a,b,c);g.add(m)});g.position.set(x,y,z);g.scale.setScalar(s);S.add(g);nuages.push(g)});
/* ---- clients ---- */
const cube=(w,h,d,c,x,y,z,g)=>{const m=new T.Mesh(new RoundedBoxGeometry(w,h,d,2,.12),new T.MeshStandardMaterial({color:c,roughness:.7}));m.position.set(x,y,z);m.castShadow=true;g.add(m);return m};
const perso=(haut,bas,peau,chev)=>{const g=new T.Group();g.j1=cube(.75,1.5,.8,bas,-.42,.75,0,g);g.j2=cube(.75,1.5,.8,bas,.42,.75,0,g);cube(1.8,1.9,1.1,haut,0,2.4,0,g);
  g.b1=cube(.5,1.6,.7,haut,-1.2,2.5,0,g);g.b2=cube(.5,1.6,.7,haut,1.2,2.5,0,g);cube(1.5,1.4,1.4,peau,0,4.1,0,g);cube(1.65,.6,1.55,chev,0,4.75,-.05,g);cube(1.6,.9,.4,chev,0,4.4,-.65,g);
  cube(.2,.25,.1,'#2a1d17',-.35,4.1,.72,g);cube(.2,.25,.1,'#2a1d17',.35,4.1,.72,g);S.add(g);return g};
const gens=[perso('#3f7fd0','#2c3550','#f0c39b','#4a2d1a'),perso(OR,'#5b4636','#8a5a3a','#1d1512'),perso('#d9577a','#39424e','#f3cfae','#c98a3a'),perso('#5aa64a','#2d2d33','#c98d62','#241712')];
function marcher(t){gens.forEach((g,i)=>{const cyc=3.2,d=5.2+i*.8;let u=(t-d)/cyc;if(u<0){g.visible=false;return}u%=1;g.visible=true;
  const k=cl(u/.8),x=mix(11,5,doux(cl(k*1.15))),z=mix(12.5,2.6,k);g.position.set(x,.5,z);g.rotation.y=Math.PI+.45*(1-k);const s=u>.8?1-lin(u,.8,.9):lin(u,0,.08);g.scale.setScalar(Math.max(.001,s*.98));
  const a=Math.sin(t*13+i)*.6*(u<.8);g.j1.rotation.x=a;g.j2.rotation.x=-a;g.b1.rotation.x=-a;g.b2.rotation.x=a;g.position.y=.5+Math.abs(Math.sin(t*13+i))*.18})}
/* ---- téléphone ---- */
const tel=new T.Group();cam.add(tel);
const coque=new T.Mesh(new RoundedBoxGeometry(8.4,16.4,.8,6,.38),new T.MeshStandardMaterial({color:'#20262b',roughness:.3,metalness:.5}));tel.add(coque);
const ec=document.createElement('canvas');ec.width=780;ec.height=1580;const e=ec.getContext('2d');const tex=new T.CanvasTexture(ec);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;
const ecran=new T.Mesh(new T.PlaneGeometry(7.8,15.8),new T.MeshBasicMaterial({map:tex,toneMapped:false,transparent:true}));ecran.position.z=.42;tel.add(ecran);
const rr=(c,x,y,w,h,r)=>{c.beginPath();c.roundRect(x,y,w,h,r)};
const slot=i=>[150+(i%3)*240,408+Math.floor(i/3)*200];
const tamp=i=>6.3+(i<3?i*.62:1.86+(i-3)*.42);// 9 tampons : 6,3 → 10,3
const TCAD=11.0;
function ecranDessin(t){e.clearRect(0,0,780,1580);e.save();rr(e,0,0,780,1580,58);e.clip();e.fillStyle='#fbf8f3';e.fillRect(0,0,780,1580);e.fillStyle=G;e.fillRect(0,0,780,300);
  e.fillStyle='#fff';e.textAlign='left';e.font='72px Fr';e.fillText('Tu café',48,185);e.font='32px In';e.fillStyle='#f6d694';e.fillText('Tarjeta de sellos',50,240);
  let n=0;for(let i=0;i<9;i++)if(t>=tamp(i)+.2)n++;if(t>=TCAD)n=10;
  e.textAlign='right';e.font='74px In';e.fillStyle='#fff';e.fillText(n+'/10',734,200);
  e.fillStyle='#111';rr(e,280,24,220,44,22);e.fill();
  for(let i=0;i<9;i++){const[x,y]=slot(i);e.beginPath();e.arc(x,y,86,0,7);e.fillStyle='#f1e6d3';e.fill();e.lineWidth=6;e.setLineDash([16,12]);e.strokeStyle='#d8c39d';e.stroke();e.setLineDash([]);e.fillStyle='#cdb58b';e.textAlign='center';e.font='52px In';e.fillText(i+1,x,y+19)}
  const g=t>=TCAD?1:0;rr(e,56,928,668,150,40);e.fillStyle=g?OR:'#f1e6d3';e.fill();if(!g){e.lineWidth=6;e.setLineDash([16,12]);e.strokeStyle='#d8c39d';e.stroke();e.setLineDash([])}
  e.fillStyle=g?'#1a1411':'#b0935c';e.textAlign='center';e.font='56px In';e.fillText('10.º café gratis',390,1022);e.restore();tex.needsUpdate=true}
const or=new T.MeshStandardMaterial({color:'#eda92f',roughness:.28,metalness:.35,emissive:'#a35f00',emissiveIntensity:.25}),vert=new T.MeshStandardMaterial({color:G,roughness:.5});
const pieces=[];for(let i=0;i<9;i++){const g=new T.Group();const c=new T.Mesh(new T.CylinderGeometry(.9,.9,.3,40),or);c.rotation.x=Math.PI/2;g.add(c);const b=new T.Mesh(new T.TorusGeometry(.8,.075,10,40),or);b.position.z=.16;g.add(b);
  const p=new T.CatmullRomCurve3([new T.Vector3(-.38,.0,0),new T.Vector3(-.1,-.28,0),new T.Vector3(.42,.32,0)],false,'catmullrom',0);const k=new T.Mesh(new T.TubeGeometry(p,24,.1,8),vert);k.position.z=.2;g.add(k);
  const[x,y]=slot(i);g.userData=[(x-390)/100,(790-y)/100];tel.add(g);pieces.push(g)}
/* ---- tasse ---- */
const tasse=new T.Group();cam.add(tasse);const por=new T.MeshStandardMaterial({color:'#fffaf0',roughness:.25,side:T.DoubleSide});
const prof=[[.0,0],[.9,0],[1.0,.12],[1.55,.9],[1.85,1.9],[1.95,2.7],[1.82,2.7],[1.7,1.9],[1.4,.95],[.85,.3],[0,.3]].map(([a,b])=>new T.Vector2(a,b));
tasse.add(new T.Mesh(new T.LatheGeometry(new T.SplineCurve(prof).getPoints(60),56),por));
const caf=new T.Mesh(new T.CircleGeometry(1.8,48),new T.MeshStandardMaterial({color:'#7a4522',roughness:.35}));caf.rotation.x=-Math.PI/2;caf.position.y=2.42;tasse.add(caf);
{const s=new T.Shape();s.moveTo(0,-.75);s.bezierCurveTo(-1.5,.25,-.75,1.15,0,.45);s.bezierCurveTo(.75,1.15,1.5,.25,0,-.75);const m=new T.Mesh(new T.ShapeGeometry(s,24),new T.MeshStandardMaterial({color:'#fbe8c8',roughness:.6}));m.rotation.x=-Math.PI/2;m.position.y=2.44;tasse.add(m)}
const anse=new T.Mesh(new T.TorusGeometry(.72,.2,14,40),por);anse.position.set(2.05,1.55,0);anse.scale.set(.95,1.1,1);tasse.add(anse);
const sou=new T.Mesh(new T.LatheGeometry([[0,-.1],[1.6,-.1],[2.9,.28],[3.0,.4],[2.8,.4],[1.6,.06],[0,.06]].map(a=>new T.Vector2(...a)),56),new T.MeshStandardMaterial({color:'#2c7a5e',roughness:.35,side:T.DoubleSide}));sou.position.y=-.05;tasse.add(sou);
const vap=[];for(let i=0;i<9;i++){const m=new T.Mesh(new T.SphereGeometry(.4,16,12),new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:.4,depthWrite:false}));tasse.add(m);vap.push(m)}
const conf=new T.InstancedMesh(new T.BoxGeometry(.32,.32,.07),new T.MeshStandardMaterial({roughness:.5}),170);conf.frustumCulled=false;cam.add(conf);const cd=[];{const c=new T.Color(),P=[OR,ROSE,G,CR,'#3f7fd0'];for(let i=0;i<170;i++){cd.push({a:rnd()*6.28,v:4+rnd()*11,u:9+rnd()*12,r:rnd()*9,z:rnd()*6-3});conf.setColorAt(i,c.set(P[i%5]))}}
/* ---- ciel, textes ---- */
const cc=document.createElement('canvas');cc.width=4;cc.height=512;const cx=cc.getContext('2d'),ctex=new T.CanvasTexture(cc);ctex.colorSpace=T.SRGBColorSpace;S.background=ctex;
const hex=(a,b,k)=>'#'+new T.Color(a).lerp(new T.Color(b),k).getHexString();
const F=document.createElement('canvas');F.width=W;F.height=H;const f=F.getContext('2d');
function texte(lignes,y,taille,k,coul='#fff',police='Fr'){if(k<=0)return;f.save();f.globalAlpha=cl(k*1.6);const s=mix(.82,1,back(cl(k)));f.translate(W/2,y);f.scale(s,s);f.textAlign='center';f.font=taille+'px '+police;f.lineJoin='round';
  lignes.forEach((l,i)=>{const yy=i*taille*1.1;f.shadowColor='rgba(10,30,22,.35)';f.shadowBlur=24;f.shadowOffsetY=8;f.lineWidth=taille*.17;f.strokeStyle='#17382d';f.strokeText(l,0,yy);f.shadowColor='transparent';f.fillStyle=coul;f.fillText(l,0,yy)});f.restore()}
const FIN=12.9;
window.image=(t)=>{
  const soir=doux(lin(t,FIN-.5,FIN+.9));
  const g=cx.createLinearGradient(0,0,0,512);g.addColorStop(0,hex('#4fb0e8','#1c2f5c',soir));g.addColorStop(.55,hex('#a9dcf6','#c2698a',soir));g.addColorStop(1,hex('#fff0d2','#ffb469',soir));cx.fillStyle=g;cx.fillRect(0,0,4,512);ctex.needsUpdate=true;
  hemi.intensity=mix(1.5,.95,soir);hemi.color.set(hex('#dff1ff','#a99be0',soir));sol.intensity=mix(3.1,1.5,soir);sol.color.set(hex('#fff0d6','#ff9a5c',soir));
  const al=lin(t,4.7,5.0);matV.emissiveIntensity=.45*al+1.1*soir;matE.emissiveIntensity=.05+.35*al+.9*soir;chaud.intensity=60*al+260*soir;nu.emissiveIntensity=mix(.25,.02,soir);
  nuages.forEach((n,i)=>n.position.x+=0);nuages[0].position.x=-26+t*.5;nuages[1].position.x=24-t*.4;nuages[2].position.x=4+t*.3;
  batir(t);marcher(t);
  // caméra
  const ph=doux(lin(t,5.2,6.2))*(1-doux(lin(t,FIN-.3,FIN+.7)));
  const ang=mix(-.75,.42,out(lin(t,-.6,5.4)))+(t>5.4?(t-5.4)*.022:0)-soir*.12,dist=mix(mix(86,100,doux(lin(t,0,4.6))),128,ph)*mix(1,1.06,soir),h=mix(38,30,lin(t,0,5));
  cam.position.set(Math.sin(ang)*dist,h,Math.cos(ang)*dist);cam.lookAt(0,mix(mix(8,11,lin(t,0,4.5)),-4.6,ph)-soir*7,0);
  // téléphone
  const mt=back(lin(t,5.35,6.05)),ds=lin(t,FIN-.55,FIN);tel.visible=t>5.35&&ds<1;const choc=Math.max(0,...pieces.map((_,i)=>{const d=t-tamp(i)-.2;return d>0&&d<.18?1-d/.18:0}));
  tel.position.set(0,mix(-26,-5.0,mt)-ds*ds*24,-40-choc*.45);tel.scale.setScalar(.88);tel.rotation.set(-.1+Math.sin(t*1.3)*.012,Math.sin(t*1.1)*.09,Math.sin(t*.9)*.015);
  ecranDessin(t);pieces.forEach((p,i)=>{const k=lin(t,tamp(i)-.12,tamp(i)+.2);p.visible=k>0;const q=1-k*k;p.position.set(p.userData[0]+q*(i%2?2.4:-2.4),p.userData[1]+q*3,.62+q*11);p.rotation.set(q*2.2,q*(i%2?3.5:-3.5),(1-k)*1.5-.06+i%3*.06);const d=t-tamp(i)-.2;p.scale.setScalar(d>0&&d<.2?1+Math.sin(d/.2*Math.PI)*.12:1)});
  // tasse
  const kt=lin(t,TCAD,TCAD+.65);tasse.visible=kt>0&&ds<1;const bt=back(kt);tasse.position.set(0,mix(-9.6,-6.4,bt)+Math.sin(t*2.4)*.12-ds*ds*24,mix(-38,-31.5,bt));tasse.scale.setScalar(Math.max(.001,bt*1.12));tasse.rotation.set(.42,mix(-3.6,-.55,out(lin(t,TCAD,TCAD+1.1)))+Math.sin(t*1.2)*.12,0);
  vap.forEach((m,i)=>{const u=((t*.55+i/9)%1);m.position.set(Math.sin(u*5+i*2)*.4+(i%3-1)*.6,2.7+u*3.4,0);m.scale.setScalar(.4+u*1.1);m.material.opacity=.42*Math.sin(u*Math.PI)*cl(kt*3-2)});
  const tc=t-TCAD-.1;conf.visible=tc>0&&tc<2.6;if(conf.visible){cd.forEach((c,i)=>{O.position.set(Math.cos(c.a)*c.v*.55*Math.min(tc,1.6),-7+c.u*tc*.95-6.5*tc*tc,-30+c.z);O.rotation.set(tc*c.r,tc*c.r*1.3,c.a);O.scale.setScalar(cl(tc*8));O.updateMatrix();conf.setMatrixAt(i,O.matrix)});conf.instanceMatrix.needsUpdate=true}
  R.render(S,cam);f.drawImage(R.domElement,0,0);
  // textes
  if(t<5.1)texte(['¿Cómo haces que','tus clientes vuelvan?'],300,92,(t<.01?.99:1)*(1-lin(t,4.9,5.1)));
  else if(t<TCAD)texte(['Cada café,','un sello en su móvil'],235,88,lin(t,5.45,5.75)*(1-lin(t,TCAD-.15,TCAD)));
  else if(t<FIN)texte(['¡El 10.º, gratis!'],290,118,lin(t,TCAD+.05,TCAD+.35)*(1-lin(t,FIN-.15,FIN)),'#ffd36b');
  else{const k=lin(t,FIN+.15,FIN+.5);texte(['Sello'],360,220,k);
    for(let i=0;i<5;i++){const q=lin(t,FIN+.45+i*.1,FIN+.65+i*.1);if(q<=0)continue;f.save();f.translate(W/2+(i-2)*92,455);const s=back(q);f.scale(s,s);f.beginPath();f.arc(0,0,34,0,7);f.fillStyle=OR;f.fill();f.lineWidth=7;f.strokeStyle='#17382d';f.stroke();f.beginPath();f.moveTo(-14,1);f.lineTo(-4,12);f.lineTo(15,-11);f.lineCap=f.lineJoin='round';f.lineWidth=8;f.stroke();f.restore()}
    const b=lin(t,FIN+.8,FIN+1.15);if(b>0){f.save();f.globalAlpha=cl(b*2);f.translate(W/2,1410);const s=mix(.85,1,back(b))*(1+Math.sin(t*5)*.012);f.scale(s,s);f.shadowColor='rgba(0,0,0,.35)';f.shadowBlur=30;f.shadowOffsetY=10;rr(f,-390,-68,780,136,68);f.fillStyle=OR;f.fill();f.shadowColor='transparent';f.fillStyle='#1a1411';f.textAlign='center';f.font='56px In';f.fillText('Crea tu demo gratis',0,20);f.restore();
      texte(['Sin app · Enlace en el perfil'],1530,46,b,'#fff','In')}}
  return F.toDataURL('image/jpeg',.94).slice(23)};
window.CALE={tamp:[...Array(9)].map((_,i)=>tamp(i)+.2),TCAD,FIN};window.PRET=1;
