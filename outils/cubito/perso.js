import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W=1080,H=1920;await Promise.all([document.fonts.load('80px Fr'),document.fonts.load('80px In')]);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lin=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,k)=>a+(b-a)*k,dx=x=>x*x*(3-2*x);
const back=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const kf=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0])return mix(k[i-1][1],k[i][1],dx(lin(t,k[i-1][0],k[i][0])));return k[k.length-1][1]};
const G='#1f5a45',CR='#fbf1df',OR='#e8a52c',ROSE='#ee5f45';
/* ---- LE TEXTE : changer ici pour une autre pub ---- */
const LIGNES=[
 {a:0,b:2.1,l:['¿Quién presenta','tu producto?'],f:'#ffb91f'},
 {a:2.1,b:4.3,l:['¡Yo! Soy Cubito'],f:'#ffb91f'},
 {a:4.3,b:5.6,l:['Una taza…'],f:'#3fb4e8',p:'taza'},
 {a:5.6,b:6.9,l:['Una gorra…'],f:'#f4735a',p:'gorra'},
 {a:6.9,b:8.2,l:['Una crema…'],f:'#9a7bea',p:'crema'},
 {a:8.2,b:10.4,l:['¡O una tarjeta','como Sello!'],f:'#1fa06f',p:'movil',pub:1},
 {a:10.4,b:14.4,l:['Cada compra, un sello','¡y llega el premio!'],f:'#1fa06f',p:'movil',pub:1},
 {a:14.4,b:17.6,l:['¿Y el tuyo?'],f:'#ffb91f',p:'caja'}];
const FIN=17.6;
const syl=[];LIGNES.forEach(L=>{const s=L.l.join(' ').toLowerCase().match(/[^aeiouáéíóú\s]*[aeiouáéíóú]+/g)||[];const q=/\?/.test(L.l.join(''));const pas=Math.min(.15,(L.b-L.a-.45)/s.length);s.forEach((x,i)=>syl.push({t:L.a+.14+i*pas,v:x.normalize('NFD').replace(/[^aeiou]/g,'')[0]||'a',h:q?i/s.length:1-i/s.length*.6,d:pas*.86}))});
const bouche=t=>{for(const s of syl)if(t>=s.t&&t<s.t+s.d)return Math.sin((t-s.t)/s.d*Math.PI)*({a:1,o:.85,e:.65,u:.5,i:.45}[s.v]);return 0};
/* ---- scène ---- */
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=.98;
const S=new T.Scene(),cam=new T.PerspectiveCamera(28,W/H,1,200);S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.34;
S.add(new T.HemisphereLight('#ffffff','#e9b58a',.8));const sol=new T.DirectionalLight('#fff2dc',2.7);sol.position.set(-7,14,12);sol.castShadow=true;sol.shadow.mapSize.set(2048,2048);Object.assign(sol.shadow.camera,{left:-9,right:9,top:12,bottom:-5,near:2,far:45});sol.shadow.radius=6;sol.shadow.bias=-.0005;sol.shadow.normalBias=.03;S.add(sol);
const contre=new T.DirectionalLight('#ffd9a8',1.3);contre.position.set(8,8,-8);S.add(contre);
const fondM=new T.MeshStandardMaterial({roughness:.95,side:T.DoubleSide});{const p=[];for(let i=0;i<=10;i++)p.push([22-i*2.2,0]);for(let i=1;i<=14;i++){const a=i/14*Math.PI/2;p.push([-Math.sin(a)*6,6-Math.cos(a)*6])}p.push([-6,45]);const g=new T.BufferGeometry(),v=[],id=[];p.forEach(([z,y])=>v.push(-45,y,z,45,y,z));for(let i=0;i<p.length-1;i++){const k=i*2;id.push(k,k+1,k+2,k+1,k+3,k+2)}g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(id);g.computeVertexNormals();const m=new T.Mesh(g,fondM);m.receiveShadow=true;S.add(m)}
const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.55,...o});
const bx=(w,h,d,c,x,y,z,g,r=.16,o)=>{const m=new T.Mesh(new RoundedBoxGeometry(w,h,d,5,Math.min(r,w/2.01,h/2.01,d/2.01)),c.isMaterial?c:mat(c,o));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;g.add(m);return m};
/* ---- CUBITO ---- */
const PEAU='#f2b06f',C=new T.Group();S.add(C);const bas=new T.Group(),haut=new T.Group(),tete=new T.Group();C.add(bas,haut);
const j=[-.55,.55].map(x=>{const p=new T.Group();p.position.set(x,1.25,0);bas.add(p);bx(.82,1.0,.9,'#2f3f5c',0,-.45,0,p);bx(.92,.42,1.2,'#fff8ea',0,-1.03,.12,p,.18);return p});
haut.position.y=1.1;bx(2.3,2.05,1.5,CR,0,1.05,0,haut,.3);
bx(1.75,1.75,.2,G,0,.85,.74,haut,.1);bx(.24,.8,.16,G,-.62,1.75,.72,haut,.07);bx(.24,.8,.16,G,.62,1.75,.72,haut,.07);
const medaille=()=>{const g=new T.Group(),o=mat('#eda92f',{roughness:.28,metalness:.4});const c=new T.Mesh(new T.CylinderGeometry(.5,.5,.14,40),o);c.rotation.x=Math.PI/2;c.castShadow=true;g.add(c);const k=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([new T.Vector3(-.22,0,0),new T.Vector3(-.06,-.17,0),new T.Vector3(.24,.18,0)],false,'catmullrom',0),20,.06,8),mat(G));k.position.z=.1;g.add(k);return g};
const med=medaille();med.position.set(0,.95,.88);med.scale.setScalar(.85);haut.add(med);
tete.position.y=2.1;haut.add(tete);bx(2.75,2.4,2.3,PEAU,0,1.2,0,tete,.5);bx(.3,.6,.6,PEAU,-1.45,1.1,0,tete,.14);bx(.3,.6,.6,PEAU,1.45,1.1,0,tete,.14);
bx(2.95,.95,2.5,ROSE,0,2.3,0,tete,.36);bx(3.05,.42,2.62,'#c9442e',0,1.92,0,tete,.18);bx(.62,.62,.62,CR,0,3.0,0,tete,.22);bx(1.5,.35,.3,'#3b2418',0,1.68,1.03,tete,.12);
const vc=document.createElement('canvas');vc.width=vc.height=512;const v=vc.getContext('2d'),vt=new T.CanvasTexture(vc);vt.colorSpace=T.SRGBColorSpace;vt.anisotropy=8;
const face=new T.Mesh(new T.PlaneGeometry(2.2,2.2),new T.MeshStandardMaterial({map:vt,transparent:true,roughness:.45}));face.position.set(0,.98,1.157);tete.add(face);
const bras=[-1,1].map(s=>{const p=new T.Group();p.position.set(s*1.25,1.75,0);haut.add(p);bx(.68,1.35,.75,CR,s*.1,-.5,0,p,.2);bx(.62,.55,.68,PEAU,s*.1,-1.35,0,p,.2);return p});
function visage(t){v.clearRect(0,0,512,512);const cli=t%2.7>2.56||(t>5.5&&t<5.6),joie=kf(t,[[0,0],[2.1,0],[2.4,1],[4.2,.6],[8.2,.5],[12.9,.5],[13.1,1],[14.4,1],[14.8,.2],[17,.8]]),q=kf(t,[[0,1],[2,1],[2.2,0],[14.4,0],[14.7,1],[16.4,1],[16.7,0]]);
 const rx=kf(t,[[0,0],[4.3,0],[4.6,16],[8,16],[8.6,14],[10.2,0],[11,14],[14.4,0]]);
 for(const s of[-1,1]){const x=256+s*98,y=212;v.fillStyle='#fff';v.beginPath();v.ellipse(x,y,50,cli?5:58,0,0,7);v.fill();if(!cli){v.fillStyle='#2b1a14';v.beginPath();v.ellipse(x+rx,y+4,31,40,0,0,7);v.fill();v.fillStyle='#fff';v.beginPath();v.arc(x+rx+11,y-13,11,0,7);v.fill();v.beginPath();v.arc(x+rx-10,y+18,5,0,7);v.fill();if(joie>.75){v.fillStyle=PEAU;v.beginPath();v.ellipse(x,y+70,60,34,0,0,7);v.fill()}}else{v.strokeStyle='#2b1a14';v.lineWidth=9;v.lineCap='round';v.beginPath();v.arc(x,y-8,36,.35,2.8);v.stroke()}
  v.strokeStyle='#3b2418';v.lineWidth=17;v.lineCap='round';v.save();v.translate(x,126-joie*8-(s>0?q*20:0));v.rotate(s*(.1+(s>0?q*.12:-.05)));v.beginPath();v.moveTo(-34,5);v.quadraticCurveTo(0,-9,34,5);v.stroke();v.restore();
  v.fillStyle='rgba(239,110,90,.38)';v.beginPath();v.ellipse(256+s*170,300,36,24,0,0,7);v.fill()}
 const m=bouche(t),w=mix(62,78,joie),h=16+m*62+joie*14;v.save();v.translate(256,318);v.beginPath();v.moveTo(-w,-12);v.quadraticCurveTo(0,8,w,-12);v.bezierCurveTo(w*.85,h*1.3,-w*.85,h*1.3,-w,-12);v.closePath();v.fillStyle='#6b1f1c';v.fill();v.save();v.clip();v.fillStyle='#ff8f86';v.beginPath();v.ellipse(0,h*1.02,w*.55,h*.4,0,0,7);v.fill();v.fillStyle='#fff';v.fillRect(-w,-8,2*w,8+Math.min(12,h*.28));v.restore();v.lineWidth=7;v.lineJoin='round';v.strokeStyle='#4b1512';v.stroke();v.restore();vt.needsUpdate=true}
/* ---- PRODUITS (sans marque, sauf Sello) ---- */
const P={};const grp=n=>{const g=new T.Group();S.add(g);P[n]=g;return g};
const tour=(pts,m,g)=>{const x=new T.Mesh(new T.LatheGeometry(pts.map(a=>new T.Vector2(...a)),56),m);x.castShadow=true;g.add(x);return x};
{const g=grp('taza'),m=mat('#fffaf0',{roughness:.22,side:T.DoubleSide});tour([[0,0],[.8,0],[.92,.1],[.95,.5],[.95,1.7],[.85,1.7],[.85,.3],[0,.2]],m,g);tour([[.955,.55],[.965,.55],[.965,1.05],[.955,1.05]],mat('#3b8fd1'),g);const a=new T.Mesh(new T.TorusGeometry(.45,.13,14,36),m);a.position.set(1.05,.85,0);a.castShadow=true;g.add(a);const c=new T.Mesh(new T.CircleGeometry(.86,40),mat('#5d3218',{roughness:.3}));c.rotation.x=-Math.PI/2;c.position.y=1.5;g.add(c)}
{const g0=grp('gorra'),g=new T.Group();g0.add(g);g.rotation.set(.3,-.65,0);g.position.y=.15;const m=mat('#2458b0',{roughness:.8});const d=new T.Mesh(new T.SphereGeometry(1.0,40,22,0,6.29,0,Math.PI/2),m);d.scale.set(1,1.02,1.08);d.castShadow=true;g.add(d);
 for(let a=0;a<3;a++){const l=new T.Mesh(new T.TorusGeometry(1.005,.018,6,60,Math.PI),mat('#1a4286'));l.rotation.y=a*Math.PI/3;l.scale.y=1.02;g.add(l)}
 const s=new T.Shape();s.moveTo(-.95,.1);s.bezierCurveTo(-1.1,-1.55,1.1,-1.55,.95,.1);s.quadraticCurveTo(0,-.75,-.95,.1);const vi=new T.Mesh(new T.ExtrudeGeometry(s,{depth:.07,bevelEnabled:true,bevelSize:.05,bevelThickness:.04,curveSegments:40}),mat('#ffc933'));vi.rotation.x=-Math.PI/2+.16;vi.position.set(0,-.02,.42);vi.castShadow=true;g.add(vi);
 const b=new T.Mesh(new T.SphereGeometry(.12,16,12),mat('#ffc933'));b.position.y=1.03;g.add(b);const e0=new T.Mesh(new T.CylinderGeometry(.3,.3,.06,32),mat('#ffc933'));e0.position.set(0,.55,.92);e0.rotation.x=Math.PI/2-.5;g.add(e0)}
{const g=grp('crema');tour([[0,0],[.95,0],[1.02,.08],[1.02,1.0],[.95,1.08],[0,1.08]],mat('#fff',{roughness:.15}),g);tour([[1.03,.3],[1.035,.3],[1.035,.75],[1.03,.75]],mat('#b18be8'),g);tour([[0,1.08],[1.06,1.08],[1.1,1.14],[1.1,1.6],[1.02,1.68],[0,1.68]],mat('#e2b04a',{metalness:.75,roughness:.25}),g)}
const ec=document.createElement('canvas');ec.width=500;ec.height=960;const e=ec.getContext('2d'),et=new T.CanvasTexture(ec);et.colorSpace=T.SRGBColorSpace;et.anisotropy=8;
const tamp=i=>10.75+i*.29,TOUT=13.35;const sl=i=>[105+(i%3)*145,330+Math.floor(i/3)*150];const pieces=[];
{const g=grp('movil');bx(2.15,4.0,.26,'#20262b',0,2.0,0,g,.13,{roughness:.3,metalness:.5});const m=new T.Mesh(new T.PlaneGeometry(1.95,3.75),new T.MeshBasicMaterial({map:et,toneMapped:false,transparent:true}));m.position.set(0,2,.135);g.add(m);
 for(let i=0;i<9;i++){const p=medaille();const[x,y]=sl(i);p.userData=[(x-250)/256.4,2+(480-y)/256];g.add(p);pieces.push(p)}}
function ecran(t){e.clearRect(0,0,500,960);e.save();e.beginPath();e.roundRect(0,0,500,960,42);e.clip();e.fillStyle='#fbf8f3';e.fillRect(0,0,500,960);e.fillStyle=G;e.fillRect(0,0,500,205);e.fillStyle='#fff';e.font='74px Fr';e.textAlign='left';e.fillText('Sello',36,135);let n=pieces.filter((_,i)=>t>=tamp(i)+.16).length;if(t>TOUT)n=10;e.textAlign='right';e.font='52px In';e.fillText(n+'/10',466,132);
 for(let i=0;i<9;i++){const[x,y]=sl(i);e.beginPath();e.arc(x,y,58,0,7);e.fillStyle='#f1e6d3';e.fill();e.lineWidth=5;e.setLineDash([11,9]);e.strokeStyle='#d8c39d';e.stroke();e.setLineDash([])}const g=t>TOUT;e.beginPath();e.roundRect(34,755,432,130,32);e.fillStyle=g?OR:'#f1e6d3';e.fill();e.fillStyle=g?'#1a1411':'#a88a52';e.textAlign='center';e.font='50px In';e.fillText('PREMIO',250,838);e.restore();et.needsUpdate=true}
{const g=grp('caja');bx(2.1,1.9,2.1,'#c98f55',0,.95,0,g,.08);bx(2.14,.06,.5,'#e8c98f',0,1.9,0,g,.03);bx(.5,.7,.03,'#e8c98f',0,1.56,1.06,g,.01);const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.font='210px Fr';x.textAlign='center';x.fillStyle='#fff8ea';x.fillText('?',128,200);const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;const m=new T.Mesh(new T.PlaneGeometry(1.35,1.35),new T.MeshBasicMaterial({map:tx,transparent:true,toneMapped:false}));m.position.set(0,.72,1.075);g.add(m)}
let sd=5;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};const conf=new T.InstancedMesh(new T.BoxGeometry(.17,.17,.04),mat('#fff'),130),cd=[],O=new T.Object3D();conf.frustumCulled=false;S.add(conf);{const c=new T.Color(),Q=[OR,ROSE,G,CR,'#3f7fd0'];for(let i=0;i<130;i++){cd.push([rnd()*6.28,2+rnd()*5,6+rnd()*7,rnd()*9,rnd()*2]);conf.setColorAt(i,c.set(Q[i%5]))}}
const F=document.createElement('canvas');F.width=W;F.height=H;const f=F.getContext('2d');const V3=new T.Vector3(),c1=new T.Color(),c2=new T.Color();
window.image=t=>{let n=LIGNES.findIndex(L=>t<L.b);if(n<0)n=LIGNES.length-1;const L=LIGNES[n],d=t-L.a,prec=LIGNES[Math.max(0,n-1)];
 fondM.color.copy(c1.set(prec.f).lerp(c2.set(L.f),dx(lin(d,0,.3))));
 const vide=0;const saut=Math.max(0,Math.sin(lin(t,2.15,2.65)*Math.PI))*1.0+Math.max(0,Math.sin(lin(t,13.35,13.8)*Math.PI))*.9;
 const resp=Math.sin(t*2.6)*.02,rebond=Math.abs(Math.sin(t*4.2))*.05*(bouche(t)>0?1:.5),ecr=(lin(t,2.62,2.7)-lin(t,2.7,2.95)+lin(t,13.78,13.86)-lin(t,13.86,14.1))*.09;
 const cx=kf(t,[[0,0],[4.2,0],[4.55,-1.4],[14.3,-1.4],[14.7,-1.3]]);C.position.set(cx,saut,0);C.scale.set(1+ecr,1-ecr,1+ecr);C.rotation.y=kf(t,[[0,-.12],[1,.12],[2.1,0],[4.3,0],[4.6,.2],[10.2,.16],[14.4,.2],[15,.05]]);
 haut.position.y=1.1+resp-rebond*.4;haut.rotation.z=Math.sin(t*2.1)*.022;tete.rotation.z=kf(t,[[0,.13],[1.9,.13],[2.2,0],[4.3,0],[5,-.08],[6,.08],[7.2,-.08],[8.4,0],[14.4,0],[14.8,.16],[17,.1]])+Math.sin(t*3.1)*.02;tete.rotation.x=-saut*.12+bouche(t)*-.05;tete.rotation.y=kf(t,[[0,0],[4.3,0],[4.6,.24],[8,.24],[9.2,0],[10.4,.1],[11,.26],[13.2,.2],[13.5,0],[14.7,.2],[15.6,0]]);
 j[0].rotation.x=-saut*.35;j[1].rotation.x=saut*.35;
 // bras : 0 = gauche écran, 1 = porte le produit
 const salut=lin(t,2.2,2.5)*(1-lin(t,3.9,4.2));bras[0].rotation.z=-mix(.16+Math.abs(Math.sin(t*4.2))*.05,2.12+Math.sin(t*13)*.3,dx(salut))-saut*.5-kf(t,[[0,.0],[8.2,0],[8.6,.5],[10.3,0],[14.3,0],[14.7,.75],[17,.6]]);bras[0].rotation.x=-kf(t,[[0,0],[8.3,0],[8.7,.7],[10.4,.2],[14.4,0]]);
 const porte=kf(t,[[0,0],[4.25,0],[4.55,1],[17.7,1]]);bras[1].rotation.z=mix(.16+(t<2.1?dx(lin(t,.1,.5))*.75:0)+saut*.8,1.85,porte)+Math.sin(t*4.2)*.03;bras[1].rotation.x=-porte*.35;
 visage(t);C.updateMatrixWorld(true);
 // produit dans la main
 V3.set(.1,-1.72,0);bras[1].localToWorld(V3);
 for(const k in P){const g=P[k],on=L.p===k,out=prec.p===k&&L.p!==k&&d<.16;g.visible=on||out;if(!g.visible)continue;const neuf=on&&prec.p!==k,s=on?(neuf?back(lin(d,.02,.42)):1):1-d/.16;const T0=k==='movil'?.98:k==='caja'?1:1.12;g.scale.setScalar(Math.max(.001,s*T0));g.position.set(V3.x+(k==='movil'?.25:.2),V3.y+(k==='movil'?-1.15:.05),V3.z+(k==='movil'?.75:.35));g.rotation.set(k==='movil'?0:.18,(neuf?(1-lin(d,0,.6))**2*-5:0)+(k==='movil'?-.2+Math.sin(t*1.6)*.07:Math.sin(t*2)*.35),k==='caja'?Math.sin(t*16)*.035*(1-lin(t,16.4,16.8)):Math.sin(t*2.6)*.03)}
 ecran(t);pieces.forEach((p,i)=>{const k=lin(t,tamp(i)-.1,tamp(i)+.16),q=1-k*k,b=t-tamp(i)-.16;p.visible=k>0;p.position.set(p.userData[0]+q*(i%2?1.2:-1.2),p.userData[1]+q*1.6,.18+q*4);p.rotation.set(q*2,q*4,0);p.scale.setScalar(.47*(b>0&&b<.18?1+Math.sin(b/.18*Math.PI)*.2:1))});
 const tc=t-13.38;conf.visible=tc>0&&tc<2.2;if(conf.visible){cd.forEach((a,i)=>{O.position.set(cx+1.3+Math.cos(a[0])*a[1]*Math.min(tc,1.2)*.8,3+a[2]*tc-5.2*tc*tc,1.2+a[4]);O.rotation.set(tc*a[3],tc*a[3]*1.3,a[0]);O.scale.setScalar(cl(tc*10));O.updateMatrix();conf.setMatrixAt(i,O.matrix)});conf.instanceMatrix.needsUpdate=true}
 const zoom=kf(t,[[0,19.5],[2.0,18.6],[2.3,21.5],[4.2,21],[4.6,24.6],[8.2,24.2],[10.4,24.8],[14.4,24.4],[17.6,23.6]]);cam.position.set(Math.sin(t*.35)*.5,5.0,zoom);cam.lookAt(0,kf(t,[[0,4.0],[2.1,4.0],[2.4,3.75]]),0);R.render(S,cam);f.drawImage(R.domElement,0,0);
 // texte
 const taille=L.l.some(x=>x.length>18)?84:L.l.length>1?104:112;L.l.forEach((l,i)=>{const at=L.a+(n===6&&i?2.1:0),k=n===0?1:lin(t,at+.02,at+.26);if(k<=0)return;const s=n===0?1+Math.sin(cl(t/.35)*Math.PI)*.04:mix(.7,1,back(k));f.save();f.globalAlpha=cl(k*3);f.translate(W/2,(L.l.length>1?262:310)+i*taille*1.12);f.scale(s,s);f.textAlign='center';f.font=taille+'px Fr';f.lineJoin='round';f.lineWidth=taille*.2;f.strokeStyle='#17382d';f.shadowColor='rgba(10,30,22,.3)';f.shadowBlur=20;f.shadowOffsetY=8;f.strokeText(l,0,0);f.shadowColor='transparent';f.fillStyle='#fff';f.fillText(l,0,0);f.restore()});
 if(L.pub){f.font='32px In';f.textAlign='left';const w=f.measureText('Publicidad · Sello').width;f.fillStyle='rgba(20,40,32,.72)';f.beginPath();f.roundRect(48,92,w+44,58,29);f.fill();f.fillStyle='#fff';f.fillText('Publicidad · Sello',70,132)}
 return F.toDataURL('image/jpeg',.94).slice(23)};
window.CALE={syl,tamp:pieces.map((_,i)=>tamp(i)+.16),TOUT,FIN,lignes:LIGNES.map(l=>[l.a,l.p||''])};window.PRET=1;
