import json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
F=lambda s,b='Black':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{b}.otf',s)
T=json.load(open('choix/temps.json'));IMG='/root/travail/fidelite/video/dibujo/img/%04d.jpg';FPS=24;N=int(26.0*FPS)
C=[(217,69,47),(47,122,91),(62,124,177)]
def badge(k):
    im=Image.new('RGBA',(1080,420));d=ImageDraw.Draw(im);d.rounded_rectangle((240,130,840,390),70,fill=C[k]+(255,),outline=(255,255,255,255),width=12);d.text((540,258),f'VOIX {k+1}',font=F(150),fill=(255,255,255,255),anchor='mm');return im
def barre(k):
    im=Image.new('RGBA',(1080,170))
    d=ImageDraw.Draw(im)
    for i in range(3):d.ellipse((400+i*110,40,480+i*110,120),fill=C[i]+(255,) if i==k else (255,255,255,110));d.text((440+i*110,81),str(i+1),font=F(52),fill=(255,255,255,255) if i==k else (40,40,40,255),anchor='mm')
    return im
def txt(s):
    im=Image.new('RGBA',(1080,150));d=ImageDraw.Draw(im);d.text((540,75),s,font=F(74),fill=(255,255,255,255),stroke_width=9,stroke_fill=(20,18,16,255),anchor='mm');return im
B=[badge(k) for k in range(3)];R=[barre(k) for k in range(3)];TX=[txt('¡Mi tarjeta!'),txt('Ahora va en el móvil')]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-i','choix/son.wav','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','choix/choix_voix.mp4'],stdin=subprocess.PIPE)
for i in range(N):
    t=i/FPS;k=max(j for j in range(3) if t>=T[j][0]);a=t-T[k][0]-.45;l,q=T[k][1],T[k][2];b=a-l-.30
    if b<-.15:f=np.clip(a/l,0,1)*47;w=0
    else:f=275+np.clip(b/q,0,1)*(384-275);w=1
    im=Image.open(IMG%int(f)).resize((1080,1920),Image.LANCZOS).convert('RGB');u=min(1,(t-T[k][0])/.22);s=.6+.4*(1-(1-u)**3) if u<1 else 1;bd=B[k] if s==1 else B[k].resize((int(1080*s),int(420*s)));im.paste(bd,(540-bd.width//2,250-bd.height//2+20),bd);im.paste(R[k],(0,455),R[k])
    im.paste(TX[w],(0,1290),TX[w]);p.stdin.write(im.tobytes())
p.stdin.close();p.wait()
