# Assemble la bande-annonce : images calculées (540x960) -> 1080x1920, textes, étiquettes de jeu, son. monter_annonce.py essai t1,t2 | monter_annonce.py SORTIE.mp4 [fr|en]
import sys,os,json,math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ICI='/root/travail/monstres/film/';IM=ICI+'annonce/';IPS=24
LANG=sys.argv[2] if len(sys.argv)>2 and sys.argv[1]!='essai' else os.environ.get('LG','fr')
SEQ=[('K',0,58),('N',0,42),('C',8,71),('D',0,37),(None,0,5),('R',0,98),('V',0,64)]
plan=[];t=0
for n,a,b in SEQ:plan.append((n,a,b,t));t+=b-a
NB=t;FIN=NB/IPS
P={n:(a,b,d) for n,a,b,d in plan if n}
TX=dict(fr=dict(k=['« Roblox, c’est un jeu','pour enfants »'],ke='🍼',n=['Le jeu en question :'],ne='💀',toi='TOI',mere='LA MÈRE',niv='NIV.',mont='MONTURE DÉBLOQUÉE',ms='La Mère · niv. 99',v=['ET LA','PROCHAINE ?'],d='DRAGON',l='LOUP',vote='Vote en commentaire',cre='jeu en création'),
        en=dict(k=['“Roblox is just','a kids game”'],ke='🍼',n=['The kids game:'],ne='💀',toi='YOU',mere='THE MOTHER',niv='LVL',mont='MOUNT UNLOCKED',ms='The Mother · lvl 99',v=['WHO’S','NEXT?'],d='DRAGON',l='WOLF',vote='Vote in the comments',cre='game in the making'))[LANG]
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/{n}.otf' if os.path.exists(f'/usr/share/fonts/opentype/inter/{n}.otf') else subprocess.run(['fc-match','-f','%{file}',n.replace('-',':style=')],capture_output=True,text=True).stdout,s)
EMO=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
def emoji(c,t):
    im=Image.new('RGBA',(136,128),(0,0,0,0));ImageDraw.Draw(im).text((0,0),c,font=EMO,embedded_color=True);bb=im.getbbox();im=im.crop(bb);return im.resize((round(im.width*t/im.height),t),Image.LANCZOS)
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def reb(a,b,x,k=1.7):u=min(1,max(0,(x-a)/(b-a)));return 1+(k+1)*(u-1)**3+k*(u-1)**2
def lignes(L,em,taille,y,ech=1.,alpha=1.,coul=(255,255,255),bord=9,fnt='Inter-ExtraBold',cx=540):
    """texte blanc à bord noir, comme les textes TikTok ; l'émoji suit la dernière ligne"""
    c=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(c);f=F(fnt,taille);yy=y
    for i,l in enumerate(L):
        w=d.textlength(l,font=f);e=emoji(em,int(taille*1.02)) if em and i==len(L)-1 else None;tot=w+(e.width+18 if e else 0);x=cx-tot/2;d.text((x,yy),l,font=f,fill=coul,stroke_width=bord,stroke_fill=(8,8,10))
        if e:c.alpha_composite(e,(int(x+w+18),int(yy+taille*.12)))
        yy+=int(taille*1.22)
    if ech!=1.:
        cy=(y+yy)/2;w2,h2=round(1080*ech),round(1920*ech);g=c.resize((max(1,w2),max(1,h2)),Image.BICUBIC);c=Image.new('RGBA',(1080,1920),(0,0,0,0));c.paste(g,(round(cx-cx*ech),round(cy-cy*ech)))
    if alpha<1:c.putalpha(c.getchannel('A').point(lambda v:int(v*alpha)))
    return c
def etiquette(nom,niv,x,y,coul,plein,larg=300,ech=1.,alpha=1.):
    """petite étiquette de jeu : nom, niveau, barre de vie"""
    c=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(c);f=F('Inter-ExtraBold',34);f2=F('Inter-Bold',30);x0=x-larg/2;d.rounded_rectangle((x0,y,x0+larg,y+92),16,fill=(6,12,14,178),outline=(*coul,235),width=3);d.text((x0+18,y+12),nom,font=f,fill=(255,255,255));w=d.textlength(niv,font=f2);d.text((x0+larg-18-w,y+15),niv,font=f2,fill=coul)
    d.rounded_rectangle((x0+18,y+62,x0+larg-18,y+76),7,fill=(40,48,50,255));d.rounded_rectangle((x0+18,y+62,x0+18+(larg-36)*plein,y+76),7,fill=(*coul,255))
    if ech!=1.:
        cy=y+46;w2,h2=round(1080*ech),round(1920*ech);g=c.resize((max(1,w2),max(1,h2)),Image.BICUBIC);c=Image.new('RGBA',(1080,1920),(0,0,0,0));c.paste(g,(round(x-x*ech),round(cy-cy*ech)))
    if alpha<1:c.putalpha(c.getchannel('A').point(lambda v:int(v*alpha)))
    return c
def bandeau(t):
    """« monture débloquée » : la récompense, comme dans un jeu"""
    c=Image.new('RGBA',(1080,1920),(0,0,0,0));u=reb(0,.28,t);al=sm(0,.10,t);w=int(760*max(.02,u));d=ImageDraw.Draw(c);y=1318;d.rounded_rectangle((540-w/2-40,y,540+w/2-40,y+176),26,fill=(20,14,4,214),outline=(255,199,64,255),width=5)
    if t>.12:
        a=sm(.12,.26,t);k=Image.new('RGBA',(1080,1920),(0,0,0,0));dk=ImageDraw.Draw(k);f=F('Inter-Black',58);l=TX['mont'];wl=dk.textlength(l,font=f);dk.text((500-wl/2,y+22),l,font=f,fill=(255,214,92));f2=F('Inter-Bold',42);wl=dk.textlength(TX['ms'],font=f2);dk.text((500-wl/2,y+104),TX['ms'],font=f2,fill=(240,244,242))
        x=540-w/2-40+((t-.2)/.55)*(w+200)-100
        if .2<t<.8:
            lu=Image.new('L',(1080,1920),0);ImageDraw.Draw(lu).polygon([(x,y+5),(x+70,y+5),(x+20,y+171),(x-50,y+171)],fill=95);lu=lu.filter(ImageFilter.GaussianBlur(14));ma=Image.new('L',(1080,1920),0);ImageDraw.Draw(ma).rounded_rectangle((540-w/2-36,y+4,540+w/2-44,y+172),24,fill=255);k.alpha_composite(Image.merge('RGBA',(Image.new('L',lu.size,255),Image.new('L',lu.size,232),Image.new('L',lu.size,170),Image.fromarray((np.asarray(lu,float)*np.asarray(ma,float)/255).astype(np.uint8)))))
        k.putalpha(k.getchannel('A').point(lambda v:int(v*a)));c.alpha_composite(k)
    if al<1:c.putalpha(c.getchannel('A').point(lambda v:int(v*al)))
    return c
def carte(nom,x,y,coul,u):
    c=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(c);f=F('Inter-Black',76);w=d.textlength(nom,font=f)+74;d.rounded_rectangle((x-w/2,y,x+w/2,y+128),24,fill=(8,10,12,205),outline=(*coul,255),width=6);d.text((x-w/2+37,y+17),nom,font=f,fill=coul);e=max(.02,reb(0,1,u,2.));cy=y+64
    if u<1:w2,h2=round(1080*e),round(1920*e);g=c.resize((w2,h2),Image.BICUBIC);c=Image.new('RGBA',(1080,1920),(0,0,0,0));c.paste(g,(round(x-x*e),round(cy-cy*e)))
    return c
def image(i):
    for n,a,b,d in plan:
        if d<=i<d+(b-a):break
    k=a+i-d;t=(i-d)/IPS
    if n is None:return Image.new('RGB',(1080,1920),(0,0,0))
    f=IM+f'{n}_{k:03d}.png'
    if not os.path.exists(f):f=IM+f'{n}_{k:03d}_f.png'
    essai=not os.path.exists(f)
    if essai:
        import glob;L=sorted(glob.glob(IM+f'{n}_*.png')) or sorted(glob.glob(IM+f'essai_{n}_*.png')) or sorted(glob.glob(ICI+f'mouv/{n}_*.png'));f=min(L,key=lambda q:abs((float(q.split('_')[-1][:-4]) if 'essai' in q else int(q.split('_')[-1][:-4])/24)-k/24))
    im=Image.open(f).convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2)).convert('RGBA')
    if n=='K':
        im.alpha_composite(lignes(TX['k'],TX['ke'],74,1362,1.))
    if n=='N':
        im.alpha_composite(lignes(TX['n'],TX['ne'],78,1380,.86+.14*reb(0,.20,t),sm(-.02,.04,t)))
    if n=='C' and t>1.15:
        im.alpha_composite(etiquette(TX['mere'],TX['niv']+' 99',705,128,(255,82,70),1.,350,reb(1.15,1.38,t),sm(1.15,1.25,t)))
        if t>1.55:im.alpha_composite(etiquette(TX['toi'],TX['niv']+' 1',300,1010,(120,255,170),.18,240,reb(1.55,1.78,t),sm(1.55,1.65,t)))
    if n=='R' and t>1.42:
        r=t-1.42;im.alpha_composite(bandeau(r) if r<2.3 else bandeau(2.3))
    if n=='V':
        im.alpha_composite(lignes(TX['v'],None,76,196,.86+.14*reb(0,.2,t),sm(-.02,.05,t),cx=752))
        if t>.36:im.alpha_composite(carte(TX['d'],300,1290,(255,92,112),(t-.36)/.22))
        if t>1.06:im.alpha_composite(carte(TX['l'],752,1290,(110,236,255),(t-1.06)/.22))
        if t>1.40:im.alpha_composite(lignes([TX['vote']],'👇',52,1458,1.,sm(1.40,1.55,t),bord=7))
    return im.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='essai':
        T_=[float(x) for x in sys.argv[2].split(',')];o=Image.new('RGB',(360*len(T_),640));[o.paste(image(min(NB-1,round(t*IPS))).resize((360,640),Image.LANCZOS),(360*i,0)) for i,t in enumerate(T_)];o.save(sys.argv[3],quality=92);print('durée',round(FIN,3),{n:(round(d/IPS,3),round((d+b-a)/IPS,3)) for n,a,b,d in plan})
    elif sys.argv[1]=='plan':
        json.dump(dict(fin=round(FIN,4),revele=1.30,v_dragon=.32,v_loup=1.02,plans=[dict(n=n,a=round(d/IPS,4),b=round((d+b-a)/IPS,4),t0=round(a/IPS,4)) for n,a,b,d in plan if n]),open(ICI+'annonce_plan.json','w'));print(open(ICI+'annonce_plan.json').read())
    else:
        out=sys.argv[1];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(IPS),'-i','-','-i',ICI+'annonce_son.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{FIN:.4f}','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for i in range(NB):p.stdin.write(image(i).tobytes())
        p.stdin.close();print('code',p.wait(),out)
