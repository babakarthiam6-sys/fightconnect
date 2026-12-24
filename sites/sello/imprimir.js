/* Tarjeta de fidelidad para imprimir · Sello Fidelidad.
   Todo se dibuja y se convierte en PDF en el propio dispositivo: no se envía nada. */
(function(){
"use strict";
var $=function(i){return document.getElementById(i)},MW=85,MH=55;
var I={
 cafe:["M17 8h1a4 4 0 0 1 0 8h-1","M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z","M7 2v2M11 2v2M15 2v2"],
 tijeras:["M3 6a3 3 0 1 0 6 0a3 3 0 1 0-6 0","M3 18a3 3 0 1 0 6 0a3 3 0 1 0-6 0","M8.1 8.1 12 12M20 4 8.1 15.9M14.8 14.8 20 20"],
 pan:["M4 10.500a4 4 0 0 1 4-4h8a4 4 0 0 1 2 7.460V18.500a1.500 1.500 0 0 1-1.500 1.500h-9A1.500 1.500 0 0 1 6 18.500v-4.540A4 4 0 0 1 4 10.500Z","M10 10.500v2.500M14 10.500v2.500"],
 kebab:["M12 1.500V5M12 19.500v3","M6 5h12l-1.200 4.500H7.200Z","M7.200 9.500h9.600L15.800 14H8.200Z","M8.200 14h7.600l-1 3.500H9.200Z"],
 cubiertos:["M3 2v7a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V2","M7 2v20","M21 15V2a5 5 0 0 0-5 5v6a2 2 0 0 0 2 2h3Zm0 0v7"],
 tapa:["M3 11.500h18a9 9 0 0 1-5.500 7.800V21h-7v-1.700A9 9 0 0 1 3 11.500Z","M9 3.500c-1.200 1.500 1.200 2.500 0 4.200M14 3.500c-1.200 1.500 1.200 2.500 0 4.200"],
 helado:["M7.200 11.500 12 22l4.800-10.500","M6 11.500h12","M17 11.300A5 5 0 0 0 16 5.500a4.200 4.200 0 0 0-8 0A5 5 0 0 0 7 11.300"],
 brillo:["m12 3-1.900 5.800a2 2 0 0 1-1.300 1.300L3 12l5.800 1.900a2 2 0 0 1 1.300 1.300L12 21l1.900-5.800a2 2 0 0 1 1.300-1.300L21 12l-5.800-1.900a2 2 0 0 1-1.300-1.300Z"],
 coche:["M19 17h2a1 1 0 0 0 1-1v-3a2 2 0 0 0-1.500-1.900L16 10l-2.200-2.300A2.500 2.500 0 0 0 12 7H5a1.600 1.600 0 0 0-1.400.9l-1.400 2.900A3.700 3.700 0 0 0 2 12v4a1 1 0 0 0 1 1h2","M5 17a2 2 0 1 0 4 0a2 2 0 1 0-4 0","M15 17a2 2 0 1 0 4 0a2 2 0 1 0-4 0","M9 17h6"],
 pata:["M9 4a2 2 0 1 0 4 0a2 2 0 1 0-4 0","M16 8a2 2 0 1 0 4 0a2 2 0 1 0-4 0","M18 16a2 2 0 1 0 4 0a2 2 0 1 0-4 0","M9 10a5 5 0 0 1 5 5v3.500a3.500 3.500 0 0 1-6.840 1.045Q6.520 17.480 4.460 16.840A3.500 3.500 0 0 1 5.500 10Z"],
 bolsa:["M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z","M3 6h18","M16 10a4 4 0 0 1-8 0"],
 regalo:["M3 8.500h18v3.500H3Z","M12 8.500V21M19 12v7.500a1.500 1.500 0 0 1-1.500 1.500h-11A1.500 1.500 0 0 1 5 19.500V12","M7.500 8.500a2.500 2.500 0 0 1 0-5C10 3.500 12 8.500 12 8.500s2-5 4.500-5a2.500 2.500 0 0 1 0 5"]};
var T={
 cafeteria:["Cafetería","cafe",10,"un café gratis","#1f3d33"],
 barberia:["Barbería","tijeras",6,"un corte gratis","#1c2733"],
 peluqueria:["Peluquería","tijeras",6,"un corte gratis","#6d2f4a"],
 panaderia:["Panadería","pan",10,"una barra gratis","#7a4318"],
 bar:["Bar","tapa",8,"una tapa gratis","#7d2a22"],
 restaurante:["Restaurante","cubiertos",6,"un postre gratis","#233a5e"],
 kebab:["Kebab","kebab",8,"un menú gratis","#9c3b12"],
 heladeria:["Heladería","helado",8,"un helado gratis","#a83a63"],
 estetica:["Uñas y estética","brillo",6,"un regalo sorpresa","#5b3a78"],
 lavadero:["Lavadero","coche",6,"un lavado gratis","#155a7a"],
 mascotas:["Mascotas","pata",6,"un baño gratis","#2f6b3c"],
 tienda:["Tienda","bolsa",10,"5 € de descuento","#2b2b33"]};
var COL=["#1f3d33","#233a5e","#155a7a","#5b3a78","#a83a63","#7d2a22","#9c3b12","#2b2b33"];
var E={tipo:"cafeteria",nombre:"",regalo:"",n:10,color:"#1f3d33",estilo:"clasica",caras:1,extra:"",firma:true,logo:null},tocado={};
var F1='Fraunces,Georgia,serif',F2='Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';

/* ---------- color ---------- */
function rgb(h){return[1,3,5].map(function(i){return parseInt(h.substr(i,2),16)})}
function mezcla(a,b,t){a=rgb(a);b=rgb(b);return"#"+a.map(function(v,i){return("0"+Math.round(v+(b[i]-v)*t).toString(16)).slice(-2)}).join("")}
function luz(h){var c=rgb(h).map(function(v){v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]}
function sobre(h){return luz(h)>.36?"#1a1411":"#ffffff"}
function claro(h){return luz(h)>.36}
function oscuro(h){var k=0;while(luz(h)>.17&&k++<12)h=mezcla(h,"#000000",.14);return h}

/* ---------- dibujo (unidades: milímetros) ---------- */
function icono(c,k,x,y,t,col,g){c.save();c.translate(x-t/2,y-t/2);c.scale(t/24,t/24);c.strokeStyle=col;c.lineWidth=g||1.8;c.lineCap=c.lineJoin="round";I[k].forEach(function(p){c.stroke(new Path2D(p))});c.restore()}
function circulo(c,x,y,r){c.beginPath();c.arc(x,y,r,0,Math.PI*2)}
function cabe(c,t,f,p,max,a,b){var s=a;for(;s>b;s-=.1){c.font=p+" "+s+"px "+f;if(c.measureText(t).width<=max)break}c.font=p+" "+s+"px "+f;return s}
function lineas(c,t,f,p,max,a,b,m){
  for(var s=a;s>=b;s-=.1){c.font=p+" "+s+"px "+f;var W=t.split(/\s+/),L=[],l="";
    for(var i=0;i<W.length;i++){var q=l?l+" "+W[i]:W[i];if(c.measureText(q).width>max&&l){L.push(l);l=W[i]}else l=q}
    if(l)L.push(l);
    if(L.length===2){var mej=null;for(i=1;i<W.length;i++){var a1=W.slice(0,i).join(" "),b1=W.slice(i).join(" "),wa=c.measureText(a1).width,wb=c.measureText(b1).width,d=Math.abs(wa-wb);if(wa<=max&&wb<=max&&(!mej||d<mej.d))mej={d:d,L:[a1,b1]}}if(mej)L=mej.L}
    if(L.length<=m&&L.every(function(z){return c.measureText(z).width<=max}))return{s:s,L:L}}
  c.font=p+" "+b+"px "+f;L=[t];while(c.measureText(L[0]+"…").width>max&&L[0].length>1)L[0]=L[0].slice(0,-1);return{s:b,L:[L[0]===t?t:L[0].trim()+"…"]}}
function insignia(c,x,y,r,fondo,tinta){
  c.save();circulo(c,x,y,r);c.fillStyle=E.logo?"#ffffff":fondo;c.fill();
  if(E.logo){c.clip();var g=E.logo,k=Math.max(2*r/g.width,2*r/g.height);if(Math.max(g.width/g.height,g.height/g.width)>1.25)k=Math.min(1.5*r/g.width,1.5*r/g.height);c.drawImage(g,x-g.width*k/2,y-g.height*k/2,g.width*k,g.height*k)}
  else icono(c,T[E.tipo][1],x,y,r*1.16,tinta);c.restore()}
function rejilla(n){return n<=6?[n,1]:[Math.ceil(n/2),2]}
function sellos(c,y0,y1,tinta,fondo,oro,enOro){
  var g=rejilla(E.n),W=MW-11,d=Math.min(g[1]>1?12.6:13.2,(W-(g[0]-1)*2)/g[0],(y1-y0-(g[1]-1)*2.2)/g[1]);
  var gx=g[0]>1?Math.min(6,(W-g[0]*d)/(g[0]-1)):0,gy=g[1]>1?Math.min(3,y1-y0-g[1]*d):0,w=g[0]*d+(g[0]-1)*gx,h=g[1]*d+(g[1]-1)*gy,x0=(MW-w)/2,yy=y0+(y1-y0-h)/2;
  for(var i=0;i<E.n;i++){var fila=Math.floor(i/g[0]),q=Math.min(g[0],E.n-fila*g[0]),x=x0+(i%g[0]+(g[0]-q)/2)*(d+gx)+d/2,y=yy+fila*(d+gy)+d/2,fin=i===E.n-1;
    circulo(c,x,y,d/2-.2);c.fillStyle=fin?oro:fondo;c.fill();c.lineWidth=.35;c.strokeStyle=fin?oro:tinta;c.stroke();
    if(fin)icono(c,"regalo",x,y,d*.56,enOro,1.9);else icono(c,T[E.tipo][1],x,y,d*.46,mezcla(tinta,"#ffffff",.7),1.5)}}
function txt(){var t=T[E.tipo];return{nombre:E.nombre.trim()||"Tu "+t[0].toLowerCase().replace("uñas y estética","centro de estética").replace("mascotas","tienda de mascotas"),regalo:(E.regalo.trim()||t[3])}}
function pie(c,col){
  c.fillStyle=col;c.textBaseline="alphabetic";var y=MH-(E.estilo==="tinta"?3.700:2.700),f=E.firma?"Hecha gratis con Sello Fidelidad":"",e=E.extra.trim();
  if(f){c.font="500 1.75px "+F2;c.globalAlpha=.75;c.textAlign=e?"right":"center";c.fillText(f,e?MW-5.5:MW/2,y);c.globalAlpha=1}
  if(e){c.textAlign=f?"left":"center";cabe(c,e,F2,"500",f?MW-11-29:MW-11,2.2,1.6);c.fillText(e,f?5.5:MW/2,y)}}
function tarjeta(c,esc,cara){
  var o=txt(),k=E.color,cl=claro(k)&&E.estilo!=="tinta",oro=cl?oscuro(k):"#e3a63a",enOro=cl?"#ffffff":oscuro(k),st=E.estilo;c.save();c.scale(esc,esc);c.beginPath();c.rect(0,0,MW,MH);c.clip();
  if(cara==="delante"){
    var m=st==="tinta",b=m?"#ffffff":k,t=m?oscuro(k):sobre(k);c.fillStyle=b;c.fillRect(0,0,MW,MH);
    c.save();c.globalAlpha=m?.07:.09;icono(c,T[E.tipo][1],MW-13,MH-9,46,t,1.1);c.restore();
    insignia(c,MW/2,16.5,8,m?oscuro(k):oro,m?"#ffffff":enOro);
    var L=lineas(c,o.nombre,F1,"800",MW-14,7.6,4,2),y=L.L.length>1?31.500:34.500;c.fillStyle=t;c.textAlign="center";c.textBaseline="alphabetic";c.font="800 "+L.s+"px "+F1;L.L.forEach(function(z,i){c.fillText(z,MW/2,y+i*L.s*1.08)});
    var y2=y+(L.L.length-1)*L.s*1.08+5.600;c.font="600 2.700px "+F2;c.globalAlpha=.85;if("letterSpacing" in c)c.letterSpacing=".25px";c.fillText("TARJETA DE FIDELIDAD",MW/2,y2);if("letterSpacing" in c)c.letterSpacing="0px";c.globalAlpha=1;
    if(m){c.strokeStyle=oscuro(k);c.lineWidth=.45;c.strokeRect(1.500,1.500,MW-3,MH-3)}
    if(E.extra.trim()){c.fillStyle=t;cabe(c,E.extra.trim(),F2,"500",MW-14,2.500,1.700);c.fillText(E.extra.trim(),MW/2,MH-4.600)}
  }else{
    var una=rejilla(E.n)[1]===1,cab=una?19:15.5,m2=st==="tinta",tC=m2?oscuro(k):sobre(k),premio="Junta "+E.n+" sellos y llévate "+o.regalo;
    c.fillStyle=st==="color"?k:m2?"#ffffff":"#fdfaf5";c.fillRect(0,0,MW,MH);
    if(st==="clasica"){c.fillStyle=k;c.fillRect(0,0,MW,cab)}
    var r=una?5.6:4.900,cy=cab/2+(st==="clasica"?0:una?.6:.7);
    insignia(c,5.500+r,cy,r,m2?oscuro(k):oro,m2?"#ffffff":enOro);
    var x=5.500+2*r+3,W=MW-x-5.500;c.textAlign="left";c.textBaseline="alphabetic";
    var tit=lineas(c,o.nombre,F1,"800",W,una?6:5.300,2.700,1);c.fillStyle=tC;c.font="800 "+tit.s+"px "+F1;c.fillText(tit.L[0],x,cy+.35);
    var sub=una?"Tarjeta de fidelidad":premio;cabe(c,sub,F2,"500",W,2.900,1.800);c.globalAlpha=.92;c.fillText(sub,x,cy+4.400);c.globalAlpha=1;
    var y0=cab+(st==="clasica"?1.8:.6),y1=MH-(m2?6.8:6);
    if(una){var q=lineas(c,premio,F1,"800",MW-13,4.600,2.600,2),y9=cab+(st==="clasica"?6.800:4.600)+(q.L.length>1?-.6:.4);
      c.textAlign="center";c.fillStyle=st==="color"?sobre(k):oscuro(k);c.font="800 "+q.s+"px "+F1;q.L.forEach(function(z,i){c.fillText(z,MW/2,y9+i*q.s*1.12)});y0=y9+(q.L.length-1)*q.s*1.12+1.800}
    sellos(c,y0,y1,st==="color"?mezcla(k,"#ffffff",.35):oscuro(k),"#ffffff",oro,enOro);
    if(m2){c.strokeStyle=oscuro(k);c.lineWidth=.45;c.strokeRect(1.500,1.500,MW-3,MH-3)}
    pie(c,st==="color"?sobre(k):mezcla(oscuro(k),"#8b7e74",.35));
  }c.restore()}
function cartel(c,esc){
  var W=210,H=297,o=txt(),k=E.color,t=sobre(k),cl=claro(k),oro=cl?oscuro(k):"#e3a63a",enOro=cl?"#ffffff":oscuro(k);c.save();c.scale(esc,esc);
  c.fillStyle="#fdfaf5";c.fillRect(0,0,W,H);c.fillStyle=k;c.fillRect(0,0,W,182);
  c.save();c.globalAlpha=.08;icono(c,T[E.tipo][1],172,40,120,t,1);c.restore();
  insignia(c,W/2,32,15,oro,enOro);c.textAlign="center";c.textBaseline="alphabetic";c.fillStyle=t;
  var n=lineas(c,o.nombre,F1,"800",170,13,7,1);c.font="800 "+n.s+"px "+F1;c.fillText(n.L[0],W/2,63);
  c.font="600 9px "+F2;c.globalAlpha=.9;c.fillText("Junta "+E.n+" sellos y llévate",W/2,88);c.globalAlpha=1;
  var r=o.regalo.charAt(0).toUpperCase()+o.regalo.slice(1),g=lineas(c,r,F1,"800",178,r.length>26?20:29,11,r.length>26?3:2);c.fillStyle=oro;c.font="800 "+g.s+"px "+F1;var y=124+g.s*.32-(g.L.length-1)*g.s*.51;g.L.forEach(function(z,i){c.fillText(z,W/2,y+i*g.s*1.02)});
  var a=document.createElement("canvas");a.width=MW*8*1.32;a.height=MH*8*1.32;var ca=E.caras;tarjeta(a.getContext("2d"),8*1.32,"sellos");E.caras=ca;
  c.save();c.translate(W/2,199);c.rotate(-.05);c.shadowColor="rgba(26,20,17,.35)";c.shadowBlur=9*esc;c.shadowOffsetY=4*esc;c.fillStyle="#fff";c.fillRect(-MW*1.32/2,-MH*1.32/2,MW*1.32,MH*1.32);c.shadowColor="transparent";c.drawImage(a,-MW*1.32/2,-MH*1.32/2,MW*1.32,MH*1.32);c.restore();
  c.fillStyle=oscuro(k);c.font="800 13px "+F1;c.fillText("Pide aquí tu tarjeta",W/2,261);c.fillStyle="#62564d";c.font="500 7px "+F2;c.fillText("Es gratis. Un sello en cada compra.",W/2,272);
  if(E.firma){c.font="500 3.400px "+F2;c.fillStyle="#8b7e74";c.fillText("Hecho gratis con Sello Fidelidad",W/2,289)}
  c.restore()}

/* ---------- PDF mínimo: imágenes JPEG + marcas de corte ---------- */
function bytes(s){var u=new Uint8Array(s.length);for(var i=0;i<s.length;i++)u[i]=s.charCodeAt(i)&255;return u}
function pdf(P){ /* P=[{w,h,ops,img:{jpg,w,h}}] en puntos */
  var B=[],len=0,off=[0],id=1;function w(x){x=typeof x==="string"?bytes(x):x;B.push(x);len+=x.length}
  function obj(n,f){off[n]=len;w(n+" 0 obj\n");f();w("\nendobj\n")}
  w("%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");var K=P.map(function(_,i){return 3+i*3});
  obj(1,function(){w("<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /PrintScaling /None >> >>")});
  obj(2,function(){w("<< /Type /Pages /Count "+P.length+" /Kids ["+K.map(function(k){return k+" 0 R"}).join(" ")+"] >>")});
  P.forEach(function(p,i){var a=K[i];
    obj(a,function(){w("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 "+p.w.toFixed(2)+" "+p.h.toFixed(2)+"] /Contents "+(a+1)+" 0 R /Resources << /XObject << /T "+(a+2)+" 0 R >> >> >>")});
    obj(a+1,function(){w("<< /Length "+p.ops.length+" >>\nstream\n"+p.ops+"\nendstream")});
    obj(a+2,function(){w("<< /Type /XObject /Subtype /Image /Width "+p.img.w+" /Height "+p.img.h+" /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length "+p.img.jpg.length+" >>\nstream\n");w(p.img.jpg);w("\nendstream")})});
  var n=3+P.length*3,x=len;w("xref\n0 "+n+"\n0000000000 65535 f \n");for(var i=1;i<n;i++)w(("0000000000"+off[i]).slice(-10)+" 00000 n \n");
  w("trailer\n<< /Size "+n+" /Root 1 0 R >>\nstartxref\n"+x+"\n%%EOF\n");return new Blob(B,{type:"application/pdf"})}
function jpeg(w,h,f){return new Promise(function(ok,no){var c=document.createElement("canvas");c.width=Math.round(w);c.height=Math.round(h);f(c.getContext("2d"));c.toBlob(function(b){if(!b)return no(new Error("imagen"));b.arrayBuffer().then(function(a){ok({jpg:new Uint8Array(a),w:c.width,h:c.height});c.width=c.height=0},no)},"image/jpeg",.93)})}
var PT=72/25.4;
function hoja(img){var o="",x0=20,y0=11,m=function(v){return(v*PT).toFixed(3)};
  for(var f=0;f<5;f++)for(var c=0;c<2;c++)o+="q "+m(MW)+" 0 0 "+m(MH)+" "+m(x0+c*MW)+" "+m(297-y0-(f+1)*MH)+" cm /T Do Q\n";
  o+="0.45 G 0.4 w\n";for(c=0;c<3;c++){var x=x0+c*MW;o+=m(x)+" "+m(297-3)+" m "+m(x)+" "+m(297-9)+" l S\n"+m(x)+" "+m(3)+" m "+m(x)+" "+m(9)+" l S\n"}
  for(f=0;f<6;f++){var y=297-y0-f*MH;o+=m(8)+" "+m(y)+" m "+m(18)+" "+m(y)+" l S\n"+m(192)+" "+m(y)+" m "+m(202)+" "+m(y)+" l S\n"}
  return{w:210*PT,h:297*PT,ops:o,img:img}}
function fuentes(){if(!document.fonts||!document.fonts.load)return Promise.resolve();return Promise.race([new Promise(function(k){setTimeout(k,4000)}),Promise.all(["800 20px Fraunces","500 20px Inter","600 20px Inter"].map(function(f){return document.fonts.load(f,"Añé€")}))]).catch(function(){})}
function hacerTarjetas(){var s=22,W=MW*s,H=MH*s;return fuentes().then(function(){return jpeg(W,H,function(c){tarjeta(c,s,"sellos")})}).then(function(a){
  if(E.caras!==2)return pdf([hoja(a)]);return jpeg(W,H,function(c){tarjeta(c,s,"delante")}).then(function(b){return pdf([hoja(b),hoja(a)])})})}
function hacerCartel(){var s=9;return fuentes().then(function(){return jpeg(210*s,297*s,function(c){cartel(c,s)})}).then(function(a){return pdf([{w:210*PT,h:297*PT,ops:"q "+(210*PT).toFixed(3)+" 0 0 "+(297*PT).toFixed(3)+" 0 0 cm /T Do Q",img:a}])})}

/* ---------- pantalla ---------- */
function limpio(){return(E.nombre.trim()||T[E.tipo][0]).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"").slice(0,40)||"negocio"}
function lienzo(id,w,h,f){var c=$(id),r=c.getBoundingClientRect().width||320,d=Math.min(3,window.devicePixelRatio||1);c.width=Math.round(r*d);c.height=Math.round(r*d*h/w);f(c.getContext("2d"),c.width/w)}
var pend=0;function pinta(){if(pend)return;pend=requestAnimationFrame(function(){pend=0;
  $("lDelante").hidden=E.caras!==2;$("cDelante").hidden=E.caras!==2;
  if(E.caras===2)lienzo("cDelante",MW,MH,function(c,s){tarjeta(c,s,"delante")});
  lienzo("cSellos",MW,MH,function(c,s){tarjeta(c,s,"sellos")});lienzo("cCartel",210,297,cartel);
  var o=txt();$("cSellos").setAttribute("aria-label","Vista previa: tarjeta de "+o.nombre+", "+E.n+" sellos, premio: "+o.regalo);
  $("resumen").textContent=E.caras===2?"El PDF tiene 2 páginas: imprime a doble cara.":"El PDF tiene 1 página con 10 tarjetas."})}
function marca(sel,v){document.querySelectorAll(sel).forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.v===String(v)))})}
function todo(){marca("#tipos button",E.tipo);marca("#ns button",E.n);marca("#estilos button",E.estilo);marca("#caras button",E.caras);marca("#colores button",E.color);$("color").value=E.color;$("regalo").placeholder="Ej.: "+T[E.tipo][3];pinta()}
function elegir(t){if(!T[t])return;E.tipo=t;if(!tocado.n)E.n=T[t][2];if(!tocado.color)E.color=T[t][4];todo()}
function grupo(id,f){$(id).addEventListener("click",function(e){var b=e.target.closest("button");if(b){f(b.dataset.v);todo()}})}
function boton(c,v,h){var b=document.createElement("button");b.type="button";b.dataset.v=v;b.innerHTML=h;c.appendChild(b);return b}
function mide(p){try{(window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)})("pageview",{path:p})}catch(e){}}
function baja(b,n){var u=URL.createObjectURL(b),a=document.createElement("a");a.href=u;a.download=n;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u)},60000)}
function accion(id,hacer,nombre,ruta){$(id).addEventListener("click",function(){var b=this,t=b.textContent;b.disabled=true;b.textContent="Preparando…";$("aviso").className="estado";
  hacer().then(function(p){var n=nombre+"-"+limpio()+".pdf";baja(p,n);ultimo=new File([p],n,{type:"application/pdf"});mide(ruta);$("aviso").className="estado ok";$("aviso").textContent="Listo: "+n+" está en tus descargas. Imprímelo al 100 % (tamaño real).";
    if(navigator.canShare&&navigator.canShare({files:[ultimo]}))$("compartir").hidden=false}).catch(function(){$("aviso").className="estado err";$("aviso").textContent="No se ha podido crear el PDF en este navegador. Prueba con Safari o Chrome actualizado."}).then(function(){b.disabled=false;b.textContent=t})})}
var ultimo=null;
Object.keys(T).forEach(function(k){boton($("tipos"),k,'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">'+I[T[k][1]].map(function(p){return'<path d="'+p+'"/>'}).join("")+"</svg>"+T[k][0])});
[5,6,7,8,10,12].forEach(function(n){boton($("ns"),n,String(n)).setAttribute("aria-label",n+" sellos")});
COL.forEach(function(c){var b=boton($("colores"),c,"");b.style.background=c;b.setAttribute("aria-label","Color "+c)});
(function(){var l=document.createElement("label");l.title="Otro color";l.innerHTML='<input id="color" type="color" aria-label="Elegir otro color">';$("colores").appendChild(l)})();
grupo("tipos",elegir);grupo("ns",function(v){E.n=+v;tocado.n=1});grupo("estilos",function(v){E.estilo=v});grupo("caras",function(v){E.caras=+v});grupo("colores",function(v){E.color=v;tocado.color=1});
$("color").addEventListener("input",function(){E.color=this.value;tocado.color=1;todo()});
[["nombre","nombre"],["regalo","regalo"],["extra","extra"]].forEach(function(a){$(a[0]).addEventListener("input",function(){E[a[1]]=this.value;pinta()})});
$("firma").addEventListener("change",function(){E.firma=this.checked;pinta()});
$("logo").addEventListener("change",function(){var f=this.files&&this.files[0];if(!f)return;var u=URL.createObjectURL(f),i=new Image();i.onload=function(){var m=Math.min(1,900/Math.max(i.naturalWidth,i.naturalHeight)),c=document.createElement("canvas");c.width=Math.max(1,Math.round(i.naturalWidth*m));c.height=Math.max(1,Math.round(i.naturalHeight*m));c.getContext("2d").drawImage(i,0,0,c.width,c.height);E.logo=c;URL.revokeObjectURL(u);$("quitar").hidden=false;pinta()};i.onerror=function(){URL.revokeObjectURL(u);$("aviso").className="estado err";$("aviso").textContent="No puedo leer esa imagen. Prueba con un JPG o un PNG."};i.src=u});
$("quitar").addEventListener("click",function(){E.logo=null;$("logo").value="";this.hidden=true;pinta()});
accion("pdf",hacerTarjetas,"tarjetas","/tarjeta-de-fidelidad-para-imprimir/pdf");accion("pdfCartel",hacerCartel,"cartel","/tarjeta-de-fidelidad-para-imprimir/cartel");
$("compartir").addEventListener("click",function(){if(ultimo)navigator.share({files:[ultimo],title:"Tarjetas de fidelidad"}).catch(function(){})});
$("fi").addEventListener("submit",function(e){e.preventDefault()});
addEventListener("resize",pinta,{passive:true});
function ancla(){var h=location.hash.slice(1);if(T[h])elegir(h)}addEventListener("hashchange",ancla);
elegir("cafeteria");ancla();fuentes().then(pinta);
})();
