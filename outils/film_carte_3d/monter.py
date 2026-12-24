import re,json,subprocess,sys,math,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS=24;FIN=30.1;W,H=1080,1920
src=open('jeu.py').read();REP=eval(re.search(r'REP=(\{.*?\})',src).group(1));VO=json.load(open('voces.json'))
F=lambda s,b='ExtraBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf',s)
BL={'l1':['¡Mi tarjeta!','¡La he perdido!'],'l2':['¡Solo me faltaba','un café','para el gratis!'],'p1':['Uf…','Pues empiezas','de cero.'],'p2':['Así se me van','los clientes.'],'p3':['¡Mira!','Ahora la tarjeta','va en el móvil.','Sin descargar nada.','Solo escaneas.'],'l3':['¿Sin descargar','nada?'],'p4':['¡Nada!'],'p6':['Y te pongo','los nueve','que llevabas.'],'l4':['¡Este me sale','gratis!'],'p5':['¿Tienes','un negocio?']}
CUT=eval(re.search(r'CUT=(\[.*?\])',src).group(1));ORD=eval(re.search(r'ORD=(\[.*?\])',src).group(1));C=dict(zip(ORD,CUT))
CAP=[]
from faster_whisper import WhisperModel
import numpy as np
M=WhisperModel('small',compute_type='int8',cpu_threads=2)
for k,b in BL.items():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'voz/{k}.wav','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype('f4')/32768
    ws=[w for s in M.transcribe(np.pad(x,4800),language='es',word_timestamps=True)[0] for w in s.words];nb=[len(c.split()) for c in b];tot=len(VO[k]['txt'].split());i=0
    ok=len(ws)==tot or k=='p5'
    for j,c in enumerate(b):
        if ok and i<len(ws):t=max(0,ws[i].start-.3)
        else:t=VO[k]['d']*sum(len(q) for q in b[:j])/len(''.join(b))
        CAP.append([REP[k]+(0 if j==0 else t),None,c,VO[k]['qui']]);i+=nb[j]
    CAP[-1][1]=REP[k]+(VO[k]['d']+.12 if k!='p5' else 1.25)
for a,b in zip(CAP,CAP[1:]):
    if a[1] is None:a[1]=b[0]
if '-v' in sys.argv:print([(round(a,2),round(b,2),c) for a,b,c,_ in CAP])
def txt(s,f,fill,st=0,sf=(20,18,16),ombre=True):
    d=ImageDraw.Draw(Image.new('L',(1,1)));b=d.textbbox((0,0),s,font=f,stroke_width=st);im=Image.new('RGBA',(b[2]-b[0]+60,b[3]-b[1]+60));p=(30-b[0],30-b[1])
    if ombre:
        o=Image.new('RGBA',im.size);ImageDraw.Draw(o).text((p[0],p[1]+7),s,font=f,fill=(0,0,0,150),stroke_width=st,stroke_fill=(0,0,0,150));im=o.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(im).text(p,s,font=f,fill=fill,stroke_width=st,stroke_fill=sf);return im
G=(31,61,51);O=(242,183,58)
IM=[(a,b,txt(c,F(92),(255,255,255) if q=='P' else (255,214,102),9)) for a,b,c,q in CAP]
inv=Image.new('RGBA',(350,62));_d=ImageDraw.Draw(inv);_d.rounded_rectangle((0,0,349,61),31,fill=(22,30,26,238));_d.text((175,31),'Historia inventada',font=F(35,'SemiBold'),fill=(255,255,255,255),anchor='mm')
tit=txt('La tarjeta que ya no se pierde',F(62),(255,255,255),8)
dia=Image.new('RGBA',(760,170));d=ImageDraw.Draw(dia);d.rounded_rectangle((0,0,759,169),40,fill=(251,248,243,255));d.text((380,85),'Al día siguiente…',font=F(80),fill=G,anchor='mm')
card=Image.new('RGBA',(900,350));d=ImageDraw.Draw(card);d.rounded_rectangle((0,0,899,349),52,fill=(251,248,243,255))
d.text((450,58),'Sello Fidelidad',font=F(64),fill=G,anchor='mm');d.rounded_rectangle((45,108,855,245),44,fill=O);d.text((450,177),'Crea tu demo gratis',font=F(76),fill=G,anchor='mm');d.text((450,295),'Sin app · Enlace en el perfil',font=F(50,'Bold'),fill=G,anchor='mm')
def pop(u):return 1+.0 if u>.3 else (1-math.exp(-u*18)*math.cos(u*24))
def met(fr,im,cx,cy,s=1,al=1):
    if abs(s-1)>.004:im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
    if al<1:im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*al)))
    fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def cadre(i,f):
    t=i/FPS;fr=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2))
    met(fr,inv,250,215)
    for a,b,im in IM:
        if a<=t<b:met(fr,im,520,1425,.7+.3*pop(t-a) if t-a<.3 else 1)
    if C['E']<=t<C['E']+.88:met(fr,dia,520,1430,.6+.4*pop(t-C['E']),min(1,(C['E']+.88-t)/.12))
    if t<1.95:met(fr,tit,540,330,1,min(1,(1.95-t)/.15))
    ce=REP['p5']+1.36
    if t>=ce:met(fr,card,510,1410+60*max(0,1-pop(t-ce)),.75+.25*pop(t-ce))
    return fr
if __name__=='__main__':
    if sys.argv[1]=='essai':
        for q in sys.argv[2].split(','):i=int(float(q)*FPS);cadre(i,f'img/{i:04d}.jpg').save(f'm_{q}.jpg')
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','son.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(FIN),sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(int(FIN*FPS)):p.stdin.write(cadre(i,f'img/{i:04d}.jpg').tobytes())
        p.stdin.close();p.wait()
