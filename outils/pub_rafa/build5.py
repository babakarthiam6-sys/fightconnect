# même page que rafa4 (dessin inchangé) : seuls changent les instants des mots, le calage et la durée
import json,re
h=open('../rafa4/pub.html').read();L=json.load(open('lignes2.json'));A=json.load(open('warp.json'));T=json.load(open('duree.json'))['total']
def rem(p,n):
    global h
    h,k=re.subn(p,lambda m:n,h,count=1,flags=re.S);assert k==1,p[:40]
rem(r'const LN=\[.*?\]\]\];','const LN='+json.dumps(L,ensure_ascii=False)+';');rem(r'const WP=\[.*?\]\];','const WP='+json.dumps(A)+';');rem(r'const TOTAL=[\d.]+','const TOTAL='+str(T))
a='>sello-fidelidad.vercel.app</div>';assert h.count(a)==1;h=h.replace(a,'>Enlace en el perfil</div>')      # l'adresse va changer (Cloudflare) : une vidéo postée ne se corrige plus
def une(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a);h=h.replace(a,b)
# 1re image : tout est déjà là (avant, l'écran était presque vide) + une accroche, comme les autres scènes ont leur titre
une("a0:[-1,3.2,'B',card('c0',0,730,740)]","a0:[-1,3.2,'B','<div class=\"h\">La tarjeta que<br>acabó en la lavadora.</div>'+card('c0',0,730,800)]")
une("cd('c0',(1-eo(u/.6))*500","cd('c0',(1-eo((u+.40)/.6))*500")
une('window.render=function(vt){const t=warp(vt);','window.render=function(vt){const t=Math.max(0,warp(vt));')
une("if(inn=='g')dx=-(1-eo(u/.6))*520","if(inn=='g')dx=-(1-eo((u+.40)/.6))*520")
une('<div class="counter" style="height:320px">','<div class="counter" style="height:240px">')      # le sous-titre ne touche plus le comptoir
une("$('sh').style.left=(-160+cl((u-.6)/.9)*760)+'px';","{const x=-160+cl((u-.6)/.9)*760,W=$('lg').offsetWidth;$('sh').style.left=x+'px';$('sh').style.opacity=cl((x-10)/70)*cl((W-140-x)/70)}")   # le reflet s'éteint avant le bord : plus de rectangle
une("im.src='../perso/pose'+n+'.png'","im.src='pose/pose'+n+'.png'")      # dessins détourés proprement (detourer.py)
# 24/12, contrôle : rien d'important sous la légende (y > 1570) ni sous les boutons de TikTok (x > 930)
def tout(a,b,n):
    global h
    assert h.count(a)==n,(h.count(a),a);h=h.replace(a,b)
une(".sub{position:absolute;left:70px;right:70px;top:1430px;",".sub{position:absolute;left:55px;right:165px;top:1335px;")
h,k=re.subn(r"(,\d+),1392,(\d+)",lambda m:m[1]+",1290,"+("640" if m[2]=="700" else m[2]),h);assert k==9,k
une("top:1300px;text-align:center;font:800 40px Inter;color:#17402f","top:1234px;text-align:center;font:800 38px Inter;color:#17402f")
une('id="ph3" style="left:280px"','id="ph3" style="left:280px;top:212px"')
une('id="gr" style="position:absolute;left:585px;top:560px;','id="gr" style="position:absolute;left:575px;top:440px;')
une("top:${440+i*200}px","top:${400+i*165}px")
une('left:70px;right:70px;top:800px;text-align:center','left:45px;right:155px;top:790px;text-align:center')
tout("width:410px;padding:30px 20px","width:372px;padding:28px 14px",2);tout("font:800 80px Fraunces","font:800 74px Fraunces",2)
h=h.replace("font:700 28px Inter","font:700 25px Inter")
une("card('c0',0,730,800)","card('c0',0,730,725)")
# plus d'écran presque vide entre le panneau QR et le téléphone, ni au début de la carte de fin
une("const i=hard||id=='a0'?1:eo((u-.14)/.32),o=cut?0:cl((t-b)/.14);","const i=hard||id=='a0'?1:id=='b2'?eo(u/.22):eo((u-.14)/.32),o=cut?0:id=='b1'?cl((t-b-.08)/.14):cl((t-b)/.14);")
une("const u=t-V3[0]-.25;","const u=(t-V3[0]-.18)*1.6;")
open('pub.html','w').write(h);print('durée',T,'s |',len(h),'octets')
