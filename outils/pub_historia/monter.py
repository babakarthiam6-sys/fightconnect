# Textes + image + son. python3 monter.py essai t1,t2 | python3 monter.py SORTIE.mp4
import json,subprocess,sys,math,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS=24;W,H=1080,1920;PJ=json.load(open('plan.json'));VO=json.load(open('voces.json'));FIN=PJ['FIN'];REP=PJ['REP'];C=dict(zip(PJ['ORD'],PJ['CUT']))
F=lambda s,b='ExtraBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf',s)
VT=1.08
BL={'l1':[(0,'¡Paco, ponme'),(0,'un bocata!'),(1,'¡Hoy me sale'),(1,'gratis!')],'l2':[(0,'Espera…'),(1,'¿Y mi tarjeta?'),(2,'¡No está!')],'p1':[(0,'Lo siento, Lucía…'),(1,'Sin la tarjeta,'),(1,'no puedo.')],'l3':[(0,'Jo…'),(1,'Pues nada.')],
'p2':[(0,'Madre mía…'),(1,'Me gasté dinero'),(1,'en estas tarjetas…'),(2,'¡y se pierden!')],'p3':[(0,'Sello…'),(1,'¡necesito ayuda!')],'s1':[(0,'¡Aquí estoy!')],'s2':[(0,'Este cartel aquí…'),(1,'¡y listo!')],
's3':[(0,'Tus clientes',0),(0,'lo escanean,',.66/VT),(0,'y ya tienen',1.44/VT),(0,'la tarjeta',2.12/VT),(0,'en el móvil.',2.70/VT)],'s4':[(0,'Sin papel'),(0,'y sin app.')],'p4':[(0,'¡Lucía, ven!'),(1,'Escanea esto.')],'l4':[(0,'¿Y esto qué es?')],
'p5':[(0,'Tu tarjeta nueva.'),(1,'Ya no son',0),(1,'diez sellos,',.44/VT),(1,'son siete.',1.32/VT),(2,'Uno al día.')],'p6':[(0,'Y te devuelvo'),(0,'los que tenías.')],'l5':[(0,'¡Ahora sí'),(0,'me sale gratis!')],'s5':[(0,'¿Y en tu negocio?'),(1,'Tú eliges'),(1,'cuántos sellos.')]}
CAP=[]
for k,b in BL.items():
    n0=len(CAP);assert ' '.join(c[1] for c in b)==VO[k]['txt'],(k,VO[k]['txt'])
    for i,q in enumerate(b):
        a,z=VO[k]['bouts'][q[0]];m=[r for r in b if r[0]==q[0]];j=m.index(q)
        t=a+(q[2] if len(q)>2 else (z-a)*sum(len(r[1]) for r in m[:j])/sum(len(r[1]) for r in m));CAP.append([REP[k]+t,None,q[1],VO[k]['qui']])
    for x,y in zip(CAP[n0:],CAP[n0+1:]):x[1]=y[0]
    CAP[-1][1]=REP[k]+VO[k]['d']+.12
for x,y in zip(CAP,CAP[1:]):x[1]=min(x[1],y[0])
for x in CAP:                                     # un sous-titre ne déborde jamais sur le plan suivant
    for t_ in PJ['CUT']:
        if x[0]<t_-.2 and t_<x[1]<t_+.3:x[1]=t_
def txt(s,f,fill,st=0,sf=(20,18,16),ombre=True):
    d=ImageDraw.Draw(Image.new('L',(1,1)));b=d.textbbox((0,0),s,font=f,stroke_width=st);im=Image.new('RGBA',(b[2]-b[0]+60,b[3]-b[1]+60));p=(30-b[0],30-b[1])
    if ombre:o=Image.new('RGBA',im.size);ImageDraw.Draw(o).text((p[0],p[1]+7),s,font=f,fill=(0,0,0,150),stroke_width=st,stroke_fill=(0,0,0,150));im=o.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(im).text(p,s,font=f,fill=fill,stroke_width=st,stroke_fill=sf);return im
G=(31,61,51);O=(242,183,58);COL={'P':(255,255,255),'L':(255,214,102),'S':(150,240,200)}
IM=[(a,b,txt(c,F(92),COL[q],9)) for a,b,c,q in CAP]
inv=Image.new('RGBA',(350,62));_d=ImageDraw.Draw(inv);_d.rounded_rectangle((0,0,349,61),31,fill=(22,30,26,238));_d.text((175,31),'Historia inventada',font=F(35,'SemiBold'),fill=(255,255,255,255),anchor='mm')
tit=[txt('¿Tus clientes pierden',F(78),(255,255,255),9),txt('la tarjeta?',F(78),O,9)]
dia=Image.new('RGBA',(760,170));d=ImageDraw.Draw(dia);d.rounded_rectangle((0,0,759,169),40,fill=(251,248,243,255));d.text((380,85),'Al día siguiente…',font=F(80),fill=G,anchor='mm')
card=Image.new('RGBA',(900,350));d=ImageDraw.Draw(card);d.rounded_rectangle((0,0,899,349),52,fill=(251,248,243,255))
d.text((450,58),'Sello Fidelidad',font=F(64),fill=G,anchor='mm');d.rounded_rectangle((45,108,855,245),44,fill=O);d.text((450,177),'Crea tu demo gratis',font=F(76),fill=G,anchor='mm');d.text((450,295),'Sin app · Enlace en el perfil',font=F(50,'Bold'),fill=G,anchor='mm')
def pop(u):return 1+.0 if u>.3 else (1-math.exp(-u*18)*math.cos(u*24))
def met(fr,im,cx,cy,s=1,al=1):
    if abs(s-1)>.004:im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
    if al<1:im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*al)))
    fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
NB=[5,6,7,8,10,12];A1=REP['s5']+VO['s5']['bouts'][1][0];CE=REP['s6']-.04      # les nombres de tampons vraiment proposés sur le site
def rond(n,on):
    im=Image.new('RGBA',(260,260));d=ImageDraw.Draw(im);d.ellipse((8,8,251,251),fill=(O if on else (251,248,243))+(255,),outline=G+(255,),width=12);d.text((130,130),str(n),font=F(124 if n<10 else 104),fill=G,anchor='mm');return im.resize((130,130),Image.LANCZOS)
RD={(n,o):rond(n,o) for n in NB for o in(0,1)}
def cadre(i,f):
    t=i/FPS;fr=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2))
    met(fr,inv,250,1509 if t<CE else 215)          # en bas : en haut elle coupait « Café con leche » et l'heure du téléphone
    for a,b,im in IM:
        if a<=t<b:met(fr,im,520,1425,.7+.3*pop(t-a) if t-a<.3 else 1)
    if C['J']<=t<C['J']+1.45:met(fr,dia,530,395,.6+.4*pop(t-C['J']),min(1,(C['J']+1.45-t)/.12))     # en haut : il ne touche plus le sous-titre
    if t<2.5:
        for j,q in enumerate(tit):met(fr,q,530,345+j*98,1,min(1,(2.5-t)/.15))
    if A1-.05<=t<CE+.02:
        u=t-A1+.05;v=int(max(0,u-.12)/.20)
        for j,n in enumerate(NB):
            q=pop(max(0,u-j*.045)) if u>j*.045 else 0;on=(j==v) if v<6 else n==7
            if q>.02:met(fr,RD[n,on],520+(j-2.5)*146,1265,q*(1.12 if on else .92))
    if t>=CE:met(fr,card,510,1372+30*max(0,1-pop(t-CE)),.75+.25*pop(t-CE))
    return fr
if __name__=='__main__':
    if sys.argv[1]=='essai':
        for q in sys.argv[2].split(','):
            i=int(float(q)*FPS);f=f'img/{i:04d}.jpg';cadre(i,f if os.path.exists(f) else sys.argv[3]).save(f'm_{q}.jpg')
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','son.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(FIN),sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(min(int(round(FIN*FPS)),len(os.listdir('img')))):p.stdin.write(cadre(i,f'img/{i:04d}.jpg').tobytes())
        p.stdin.close();p.wait()
