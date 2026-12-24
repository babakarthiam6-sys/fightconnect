// Personnages en blocs dessinés par nous (aucun élément repris de Roblox) + nombres lumineux
import * as T from 'three';
import {RoundedBoxGeometry as RB} from 'three/addons/geometries/RoundedBoxGeometry.js';
export const lerp=(a,b,u)=>a+(b-a)*u,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=u=>{u=cl(u);return u*u*(3-2*u)},out=u=>1-Math.pow(1-cl(u),3),
rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)},
kf=(t,...k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<=k[i][0])return lerp(k[i-1][1],k[i][1],ss((t-k[i-1][0])/(k[i][0]-k[i-1][0])));return k.at(-1)[1]},
rebond=u=>u<=0?0:u>=.45?1:1-Math.exp(-u*13)*Math.cos(u*21);
export function mat(c,o={},U=null){
  const m=new T.MeshStandardMaterial({color:c,roughness:o.r??.6,metalness:o.m??0,emissive:o.e??0,emissiveIntensity:o.ei??1,transparent:!!o.tr});
  if(o.map)m.map=o.map;if(o.em)m.emissiveMap=o.em;if(o.side)m.side=o.side;
  if(U){m.onBeforeCompile=s=>{s.uniforms.uP=U;
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;varying vec3 vLp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;vLp=transformed;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uP;varying vec3 vWp;varying vec3 vLp;float h3(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}')
     .replace('#include <color_fragment>',`#include <color_fragment>
      float bz=h3(floor(vLp*8.+3.))*.16;float pi_=1.-smoothstep(uP-.03,uP+.03,vWp.y+bz);
      vec3 st=vec3(.50,.51,.545)*(.84+.22*h3(floor(vLp*22.+7.)));${o.face?'st*=.42;':''}
      diffuseColor.rgb=mix(diffuseColor.rgb,st,pi_);`)
     .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
      float bd=1.-smoothstep(0.,.09,abs(vWp.y+bz-uP));totalEmissiveRadiance=mix(totalEmissiveRadiance,vec3(0.),pi_)+vec3(1.,.72,.3)*bd*1.6*step(-1.,uP);`)};
    m.customProgramCacheKey=()=>'p'+(o.face?1:0)+(o.map?1:0)}
  return m}
const _g={};export const rb=(w,h,d,r=.05)=>_g[[w,h,d,r]]??=new RB(w,h,d,3,Math.min(r,w/2.02,h/2.02,d/2.02));
export function bx(w,h,d,m,x=0,y=0,z=0,p=null,r=.05,om=true){const o=new T.Mesh(rb(w,h,d,r),typeof m=='string'?mat(m):m);o.position.set(x,y,z);o.castShadow=om;o.receiveShadow=true;p?.add(o);return o}
export function toile(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;const x=new T.CanvasTexture(c);x.colorSpace=T.SRGBColorSpace;x.anisotropy=4;return{c,g:c.getContext('2d'),x}}
const FT='In,"Inter Display Black","Inter Display",Inter,sans-serif';
// ---- nombre lumineux
const COL={blanc:['#ffffff','#58b6ff'],or:['#ffd84a','#ff9a00'],rouge:['#ff5140','#ff1500'],orange:['#ffb03b','#ff6a00'],gris:['#9aa0aa','#30343c']};
export function sprite(w,h,ech){const t=toile(w,h),s=new T.Sprite(new T.SpriteMaterial({map:t.x,transparent:true,depthWrite:false,toneMapped:false}));s.userData={t,k:'',ech,r:w/h};s.scale.set(ech*w/h,ech,1);s.renderOrder=5;return s}
export function ecrire(s,txt,c='blanc',pop=1,al=1,taille=1){const{t,k,ech,r}=s.userData,q=txt+c;
  if(k!==q){s.userData.k=q;const g=t.g,W=t.c.width,H=t.c.height;g.clearRect(0,0,W,H);let f=H*.62;g.font=`900 ${f}px ${FT}`;const m=g.measureText(txt).width;if(m>W*.84){f*=W*.84/m;g.font=`900 ${f}px ${FT}`}
    g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';const[a,b]=COL[c];g.shadowColor=b;g.shadowBlur=H*.17;g.strokeStyle='rgba(8,10,22,.92)';g.lineWidth=f*.17;g.strokeText(txt,W/2,H/2);g.shadowBlur=H*.1;g.fillStyle=a;g.fillText(txt,W/2,H/2);g.shadowBlur=0;g.fillText(txt,W/2,H/2);t.x.needsUpdate=true}
  s.material.opacity=al;s.visible=al>.01;s.scale.set(ech*r*pop*taille,ech*pop*taille,1)}
export function bulle(txt,ech=.5){const s=sprite(512,220,ech),{t}=s.userData,g=t.g;g.fillStyle='#fff';g.strokeStyle='#1b1430';g.lineWidth=10;g.beginPath();g.roundRect(14,14,484,150,60);g.fill();g.stroke();g.beginPath();g.moveTo(200,158);g.lineTo(180,212);g.lineTo(262,160);g.fill();g.beginPath();g.moveTo(200,163);g.lineTo(180,212);g.lineTo(262,163);g.stroke();
  g.fillStyle='#1b1430';g.textAlign='center';g.textBaseline='middle';let f=92;g.font=`900 ${f}px ${FT}`;const m=g.measureText(txt).width;if(m>420){f*=420/m;g.font=`900 ${f}px ${FT}`}g.fillText(txt,256,92);t.x.needsUpdate=true;return s}
// ---- visage
export function visage(P,e={}){const q=JSON.stringify(e);if(P.v.k===q)return;P.v.k=q;const g=P.v.g,F=P.o.femme;g.clearRect(0,0,256,256);
  const{o=1,b='sourire',ov=0,s=0,rx=0,ry=0,larme=0,clos=0}=e,el=(x,y,a,c)=>{g.beginPath();g.ellipse(x,y,a,Math.max(.5,c),0,0,7);g.fill()};
  for(const d of[-1,1]){const x=128+d*45,y=104;
    if(clos||o<.12){g.strokeStyle='#24150f';g.lineWidth=7;g.lineCap='round';g.beginPath();clos==2?g.arc(x,y+10,17,Math.PI*1.12,Math.PI*1.88):g.arc(x,y-8,17,.35,Math.PI-.35);g.stroke()}
    else{g.save();g.beginPath();g.ellipse(x,y,21,27*o,0,0,7);g.fillStyle='#fff';g.fill();g.clip();g.fillStyle=P.o.iris??'#3a2116';el(x+rx*8,y+ry*8+1,15,19);g.fillStyle='#120a08';el(x+rx*8,y+ry*8+1,8.5,11);g.fillStyle='#fff';el(x+rx*8+5,y+ry*8-7,5.5,6.5);g.fillStyle='rgba(255,255,255,.55)';el(x+rx*8-5,y+ry*8+8,3,3.5);
      if(larme>0){g.fillStyle=`rgba(150,215,255,${.75*larme})`;g.fillRect(x-24,y+27*o-9*larme,48,30)}g.restore();
      g.strokeStyle='#24150f';g.lineCap='round';g.lineWidth=F?6.5:4.5;g.beginPath();g.ellipse(x,y,21.5,27*o,0,Math.PI*1.08,Math.PI*1.92);g.stroke();
      if(F){g.lineWidth=5;for(const a of[0,1]){g.beginPath();g.moveTo(x+d*(19-a*4),y-14*o-a*6);g.lineTo(x+d*(29-a*4),y-20*o-a*9);g.stroke()}}}
    g.strokeStyle=P.o.sourcil??'#24150f';g.lineWidth=F?6:9;g.lineCap='round';g.beginPath();const yb=y-41-(o>1?(o-1)*26:0);g.moveTo(x-d*17,yb-s*9);g.lineTo(x+d*17,yb+s*7);g.stroke()
    if(larme>.6){g.fillStyle='rgba(160,220,255,.95)';const c=cl((larme-.6)/.4);el(x+d*8,y+30+c*34,5,8);g.fillRect(x+d*8-1.5,y+26,3,c*30)}}
  if(P.o.joues!==0){g.fillStyle='rgba(255,90,90,.20)';el(66,150,15,9);el(190,150,15,9)}
  const x=128,y=176;g.strokeStyle='#3a1512';g.fillStyle='#3a1512';g.lineWidth=7;g.lineCap='round';
  if(b=='parle'&&ov>.06){const h=7+ov*21,w=23-ov*3;el(x,y,w,h);g.save();g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.clip();g.fillStyle='#e0574f';el(x,y+h*.85,w*.8,h*.62);g.fillStyle='#fff';g.fillRect(x-14,y-h,28,Math.min(7,h*.4));g.restore()}
  else if(b=='rire'){const h=20+ov*18;g.beginPath();g.moveTo(x-34,y-12);g.quadraticCurveTo(x,y-20,x+34,y-12);g.quadraticCurveTo(x+30,y+h,x,y+h);g.quadraticCurveTo(x-30,y+h,x-34,y-12);g.fill();g.save();g.clip();g.fillStyle='#fff';g.fillRect(x-30,y-20,60,14);g.fillStyle='#e0574f';el(x,y+h,20,14);g.restore()}
  else if(b=='o'){el(x,y,10+ov*4,12+ov*8)}
  else if(b=='scotch'){g.fillStyle='#f3dcb8';g.strokeStyle='#b98f5e';g.lineWidth=5;g.beginPath();g.roundRect(x-46,y-17,92,34,10);g.fill();g.stroke();g.fillStyle='#e6c596';g.fillRect(x-14,y-14,28,28);g.fillStyle='#b98f5e';for(const i of[-34,-24,24,34])for(const j of[-7,6]){g.beginPath();g.arc(x+i,y+j,2.4,0,7);g.fill()}}
  else{g.beginPath();if(b=='triste')g.arc(x,y+22,24,Math.PI*1.22,Math.PI*1.78);else if(b=='plat'||b=='parle'){g.moveTo(x-17,y);g.lineTo(x+17,y)}else g.arc(x,y-20,26,.42,Math.PI-.42);g.stroke()}
  if(P.o.lunettes){g.strokeStyle='#4b1f5e';g.lineWidth=7;for(const d of[-1,1]){g.beginPath();g.roundRect(128+d*45-29,70,58,64,20);g.stroke()}g.beginPath();g.moveTo(112,98);g.lineTo(144,98);g.stroke()}
  P.v.x.needsUpdate=true}
// ---- corps
export const ACT=[];
export function perso(o){const g=new T.Group(),U={value:-9},M=(c,q)=>mat(c,q,U),P={g,U,o};
  const peau=M(o.peau),haut=M(o.haut),bas=M(o.bas),ch=M(o.chaussure??'#2a2a35'),chev=M(o.cheveux??'#1a1210',{r:.8});
  const ba=P.ba=new T.Group();g.add(ba);
  const jambe=x=>{const q=new T.Group();q.position.x=x;ba.add(q);
    bx(.47,.84,.5,o.jupe?peau:bas,0,-.40,0,q,.07);bx(.49,.2,.6,ch,0,-.9,.04,q,.06);return q};P.jG=jambe(.25);P.jD=jambe(-.25);
  const tr=P.tr=new T.Group();ba.add(tr);bx(1,1.02,.54,haut,0,.5,0,tr,.09);
  if(o.jupe)bx(1.12,.62,.74,haut,0,-.16,0,ba,.12);
  if(o.detail)o.detail(tr,M);
  const bras=x=>{const q=new T.Group();q.position.set(x,.93,0);tr.add(q);bx(.41,.6,.45,haut,0,-.22,0,q,.08);bx(.4,.44,.44,peau,0,-.7,0,q,.08);return q};P.bG=bras(.72);P.bD=bras(-.72);
  const c=P.co=new T.Group();c.position.y=1.03;tr.add(c);c.scale.setScalar(o.tete??1);bx(.88,.82,.82,peau,0,.42,0,c,.17);
  const t=toile(256,256);P.v={...t,k:'',g:t.g};const f=new T.Mesh(new T.PlaneGeometry(.82,.78),M('#fff',{map:t.x,tr:true,face:1,r:.5}));f.position.set(0,.41,.4135);c.add(f);
  const H=(w,h,d,x,y,z,r=.08)=>bx(w,h,d,chev,x,y,z,c,r),k=o.coiffe??'court';
  if(k!='chauve'&&k!='haute'){H(.96,.26,.92,0,.82,-.01,.12);H(.96,.56,.2,0,.58,-.38,.09);H(.13,.4,.62,.44,.66,-.12,.06);H(.13,.4,.62,-.44,.66,-.12,.06)}
  if(k=='court'){H(.3,.16,.2,-.28,.74,.36);H(.3,.2,.2,.02,.76,.37);H(.28,.14,.2,.3,.74,.36);H(.34,.16,.4,.1,.98,.05);H(.3,.14,.34,-.2,.96,-.12)}
  if(k=='chignon'){H(.44,.17,.2,-.24,.78,.36);H(.44,.13,.2,.24,.79,.36);H(.46,.44,.46,0,1.08,-.24,.2)}
  if(k=='long'){H(1.02,.95,.24,0,.32,-.40,.1);H(.17,.8,.5,.47,.36,-.14);H(.17,.8,.5,-.47,.36,-.14);H(.5,.16,.2,-.2,.78,.36);H(.3,.12,.2,.3,.79,.36)}
  if(k=='pics')for(let i=0;i<5;i++){const q=H(.2,.3,.2,-.36+i*.18,1,.06+(i%2)*.1,.05);q.rotation.z=(2-i)*.22}
  if(k=='couettes'){H(.5,.16,.2,-.22,.78,.36);H(.4,.12,.2,.26,.79,.36);for(const d of[-1,1])H(.24,.5,.26,d*.6,.55,-.1,.1)}
  if(k=='haute'){const n=M('#16131c',{r:.35});bx(1.14,.09,1.1,n,0,.83,0,c,.04);bx(.76,.58,.72,n,0,1.14,0,c,.06);bx(.78,.13,.74,M('#d9a520',{r:.3,m:.5}),0,.94,0,c,.03);H(.94,.4,.18,0,.6,-.38)}
  if(k=='casquette'){const n=M(o.casq??'#d33b3b');bx(.96,.28,.92,n,0,.84,0,c,.12);bx(.72,.08,.4,n,0,.76,.55,c,.04)}
  if(o.moustache)for(const d of[-1,1]){const q=H(.24,.09,.08,d*.13,.29,.44,.04);q.rotation.z=-d*.25}
  if(o.echarpe){const e=P.ec=new T.Group();c.add(e);const m=mat(o.echarpe,{r:.9}),m2=mat(o.echarpe2??'#1c5fb8',{r:.9});P.ecM=[m,m2];
    P.ecT=new T.Group();e.add(P.ecT);bx(1.0,.2,.96,m,0,.10,0,P.ecT,.09);bx(1.03,.2,.99,m2,0,.26,0,P.ecT,.09);bx(.98,.14,.95,m,0,-.05,0,P.ecT,.07);
    const q=P.ecQ=new T.Group();q.position.set(.3,.02,.47);e.add(q);bx(.26,.34,.1,m,0,-.18,0,q,.04);P.ecQ2=new T.Group();P.ecQ2.position.y=-.34;q.add(P.ecQ2);bx(.25,.32,.09,m2,0,-.15,0,P.ecQ2,.04);for(const x of[-.08,0,.08])bx(.045,.1,.05,m,x,-.35,0,P.ecQ2,.02)}
  g.scale.setScalar(o.ech??1);const n=P.nb=sprite(768,200,.62);n.position.set(0,1.02+1.03+(k=='haute'?1.55:k=='chignon'?1.42:1.12)*(o.tete??1)+.26,0);n.userData.y=n.position.y;g.add(n);P.val=(x,c,pop=1,al=1,ta=1)=>ecrire(n,x,c,pop,al,ta/(o.ech??1));
  ACT.push(P);return P}
export function repos(){for(const P of ACT){P.g.visible=false;P.g.position.set(0,0,0);P.g.rotation.set(0,0,0);P.U.value=-9;P.ba.position.set(0,1,0);P.ba.rotation.set(0,0,0);P.tr.rotation.set(0,0,0);P.co.rotation.set(0,0,0);for(const k of['jG','jD','bG','bD'])P[k].rotation.set(0,0,0);P.nb.visible=false;P.nb.position.y=P.nb.userData.y;P.nb.position.x=0;if(P.ec){P.ecT.position.set(0,.02,0);P.ecT.scale.set(1,1,1);P.ecQ.rotation.set(0,0,0);P.ecQ2.rotation.set(0,0,0)}}}
export const marche=(P,ph,a=.62)=>{const s=Math.sin(ph);P.jG.rotation.x=s*a;P.jD.rotation.x=-s*a;P.bG.rotation.x=-s*a*.75;P.bD.rotation.x=s*a*.75;P.ba.position.y=1+Math.abs(Math.cos(ph))*.05-.02;P.tr.rotation.y=s*.07};
export const assis=(P,h=.62)=>{P.ba.position.y=h;P.jG.rotation.x=P.jD.rotation.x=-1.5};
export const vent=(P,t,f=1)=>{if(P.ec){P.ecQ.rotation.x=-.12-f*.22-Math.sin(t*3.1)*.1*f;P.ecQ.rotation.z=Math.sin(t*2.3)*.09*f;P.ecQ2.rotation.x=-f*.2-Math.sin(t*3.1-.9)*.17*f;P.ecQ2.rotation.z=Math.sin(t*2.3-.8)*.13*f}};
export const clin=(t,s=0)=>{const p=2.7+rnd(s)*1.6,q=((t+rnd(s+5)*p)%p);return q<.13?Math.abs(q-.065)/.065:1};
