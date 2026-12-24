#!/usr/bin/env python3
"""LE MONTEUR (24/12). Assemble un clip vertical 1080x1920 à partir d'un plan écrit (JSON) : images + sons + textes, au centième.
Sert aux ASTUCES (format « plein ») et aux EXPLICATIONS d'histoire (format « doc » : bande de titre en haut, image 4:5 nette dessous).
Usage : monteur.py clip.json [--brouillon] [--planche] [--son video.mp4 = refaire seulement le son]     → SORTIE.mp4, SORTIE.ass, SORTIE.txt, SORTIE_planche.jpg
JSON : {
 "sortie": "/root/travail/…/nom", "format": "plein"|"doc",
 "sources": {"dmz": "/root/travail/untrusted/dmz/source.mp4"},
 "plans": [{"s":"dmz","a":12.0,"b":14.0,"cle":[[t_source, centre_x, centre_y, largeur], …], "gamma":1.1, "gris":[[x0,y0,x1,y1]], "v":0.5}],   # v = vitesse (0.5 = ralenti propre si la source est à 60 i/s)
      cle = trajet de la caméra (repère de la source, en secondes de la source ; entre deux clés : glissé doux). "gris" = zones où le rouge (sang) devient gris.
 "sons": [{"s":"dmz","a":12.0,"b":14.0,"lufs":-19,"av":0.05,"ap":0.05}],   # av/ap = petit débord fondu avant/après ; "p":2 = commence avec le plan 2
 "titre":[…], "haut":[…], "K":[…], "D":[…]     # textes : {"p":0,"a":t_source,"b":t_source,"t":"…"} ou {"a":t_clip,"b":t_clip,"t":"…"}
}   titre = gros titre encadré (plein) ; haut = phrase dans la bande du haut (doc) ; K = explication blanche ; D = sous-titre jaune (voix du jeu, mot pour mot)."""
import json,subprocess,sys,re,os,wave
import numpy as np,cv2
J=json.load(open(sys.argv[1]));BR='--brouillon' in sys.argv;O=J['sortie'];F=J.get('format','plein');S=J['sources'];FPS=30;W,H=1080,1920
os.makedirs(os.path.dirname(O),exist_ok=True)
P=J['plans'];V=lambda p:p.get('v',1);n=[round((p['b']-p['a'])/V(p)*FPS) for p in P];B=[0]
for k in n:B.append(B[-1]+k)
B=[b/FPS for b in B];DUR=B[-1]
Y0,HI=(390,1300) if F=='doc' else (0,1920)          # zone image
R=W/HI
def doux(u):return u*u*(3-2*u)
def cam(p,t):
    c=p['cle']
    if t<=c[0][0]:return c[0][1:]
    for u,v in zip(c,c[1:]):
        if t<=v[0]:
            k=doux((t-u[0])/max(1e-6,v[0]-u[0]));return [q+(r-q)*k for q,r in zip(u[1:],v[1:])]
    return c[-1][1:]
def taille(f):
    q=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','json',f],capture_output=True,text=True).stdout)['streams'][0];return q['width'],q['height']
T={k:taille(v) for k,v in S.items()}
def images(p,k):
    w,h=T[p['s']]
    q=subprocess.Popen(['ffmpeg','-v','error','-ss',f"{p['a']:.4f}",'-i',S[p['s']],'-vf',f"setpts=(PTS-STARTPTS)/{p.get('v',1)},fps={FPS}",'-frames:v',str(k),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=w*h*3)
    d=None
    for _ in range(k):
        r=q.stdout.read(w*h*3)
        if len(r)==w*h*3:d=np.frombuffer(r,np.uint8).reshape(h,w,3)
        yield d
    q.stdout.close();q.wait()
def sans_rouge(im,z):
    im=im.copy()
    for x0,y0,x1,y1 in z:
        c=im[y0:y1,x0:x1];b,g,r=[c[...,i].astype(np.float32) for i in range(3)];m=np.clip((r-np.maximum(g,b)*1.18-6)/16,0,1);m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),5)[...,None]
        y=np.minimum(g,b)*1.03;im[y0:y1,x0:x1]=(c*(1-m)+np.dstack([y,y,y])*m).clip(0,255).astype(np.uint8)
    return im
# ---------- textes ----------
def tc(e):
    if 'p' in e:
        i=e['p'];return B[i]+(e['a']-P[i]['a'])/V(P[i]),min(B[i+1] if not e.get('deborde') else 1e9,B[i]+(e['b']-P[i]['a'])/V(P[i]))
    return e['a'],e['b']
h_=lambda x:f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
yk=J.get('y_texte',1430 if F=='doc' else 1225)
ass=f'''[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,ScaleX,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: T,Inter Display Black,66,&H00FFFFFF,&H00000000,&H00000000,-1,100,3,15,0,8,60,60,300
Style: H,Inter Display Black,{J.get('taille_haut',64)},&H00FFFFFF,&H00000000,&H90000000,-1,108,1,5,2,5,40,40,0
Style: K,Inter Display Black,78,&H00FFFFFF,&H00000000,&H90000000,-1,122,1,6,3,5,60,60,0
Style: D,Inter Display Black,{J.get('taille_d',72)},&H0000E5FF,&H00000000,&H90000000,-1,118,1,6,3,5,60,60,0
[Events]
Format: Layer,Start,End,Style,MarginL,MarginR,MarginV,Text
'''
def pop(y):return "{\\pos(540,%d)\\alpha&H60&\\t(0,70,\\alpha&H00&)}"%y
_f=None
def ajuste(t,maxi=92,larg=985):
    global _f
    from PIL import ImageFont
    if _f is None:
        import struct;q='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf';d=open(q,'rb').read();T_={}
        for i in range(struct.unpack('>H',d[4:6])[0]):r=d[12+16*i:28+16*i];T_[r[:4]]=struct.unpack('>I',r[8:12])[0]
        u=struct.unpack('>H',d[T_[b'head']+18:T_[b'head']+20])[0];a,b=struct.unpack('>HH',d[T_[b'OS/2']+74:T_[b'OS/2']+78])
        _f=(ImageFont.truetype(q,1000),u/(a+b))
    w=max(_f[0].getlength(re.sub(r'\{.*?\}','',l).replace('*','')) for l in t.split('\\N'))/1000*1.08*_f[1]
    return int(min(maxi,larg/w))
def coul(t):return re.sub(r'\*(.+?)\*',r'{\\c&H00E5FF&}\1{\\c&HFFFFFF&}',t)
for e in J.get('titre',[]):a,b=tc(e);ass+=f"Dialogue: 0,{h_(a)},{h_(b)},T,0,0,0,{e['t']}\n"
for k,e in enumerate(J.get('haut',[])):a,b=tc(e);ass+=f"Dialogue: 0,{h_(a)},{h_(b)},H,0,0,0,"+("{\\pos(540,278)}" if a<.05 else pop(278))+"{\\fs%d}"%e.get('taille',ajuste(e['t'],e.get('maxi',92)))+coul(e['t'])+"\n"
for e in J.get('K',[]):a,b=tc(e);ass+=f"Dialogue: 1,{h_(a)},{h_(b)},K,0,0,0,{pop(e.get('y',yk))}{coul(e['t'])}\n"
for e in J.get('D',[]):a,b=tc(e);ass+=f"Dialogue: 1,{h_(a)},{h_(b)},D,0,0,0,{pop(e.get('y',yk))}{e['t']}\n"
for e in J.get('dessins',[]):a,b=tc(e);ass+=f"Dialogue: 2,{h_(a)},{h_(b)},K,0,0,0,{e['t']}\n"
open(O+'.ass','w').write(ass)
open(O+'.txt','w').write(' '.join(re.sub(r'\{.*?\}','',e['t']).replace('\\N',' ').replace('*','') for c in ('K','D') for e in J.get(c,[])))
# ---------- son ----------
SR=48000;mix=np.zeros((int((DUR+120)*SR),2),np.float64);pos=0.0;bs=[]
VOIX='highpass=f=80,equalizer=f=200:t=q:w=1:g=-3,equalizer=f=2700:t=q:w=0.8:g=4.5'   # éclaircit la voix du jeu quand la musique la couvre (aucun son ajouté)
def lire(s,a,d,eq=None):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{a:.4f}','-t',f'{d:.4f}','-i',S[s],'-vn','-af',VOIX if eq=='voix' else (eq or 'anull'),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
def lufs(s,a,d):
    r=subprocess.run(['ffmpeg','-hide_banner','-ss',str(a),'-t',str(max(d,.5)),'-i',S[s],'-vn','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
for e in J['sons']:
    if 'p' in e:pos=B[e['p']]+e.get('retard',0)
    d=e['b']-e['a'];av,ap=e.get('av',.03),e.get('ap',.03)
    if pos<av:av=pos
    x=lire(e['s'],e['a']-av,d+av+ap,e.get('eq'))*10**((e['lufs']-lufs(e['s'],e['a'],d))/20);m=len(x)
    f=np.ones(m);k=max(1,int((av or .004)*SR));f[:k]=np.sin(np.linspace(0,np.pi/2,k));k=max(1,int(ap*SR));f[-k:]*=np.cos(np.linspace(0,np.pi/2,k))
    i=int((pos-av)*SR);mix[i:i+m]+=x*f[:,None];bs.append(round(pos,2));pos+=d
mix=mix[:int(DUR*SR)];k=int(.05*SR);mix[-k:]*=np.linspace(1,0,k)[:,None]
def ecrire(f,x):
    w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32767).astype('<i2').tobytes());w.close()
def niveau(f):return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
def limiter(x,c=.72,w=960):   # limiteur doux : regarde 20 ms devant et derrière, aucun craquement
    from scipy.ndimage import minimum_filter1d,convolve1d
    g=minimum_filter1d(np.minimum(1,c/np.maximum(np.abs(x).max(1),1e-9)),2*w+1);h=np.hanning(2*w+1);return x*convolve1d(g,h/h.sum(),mode='nearest')[:,None]
mix*=.5/max(np.abs(mix).max(),1e-9)
for _ in range(3):ecrire(O+'_son.wav',mix);mix=limiter(mix*10**((-14.4-niveau(O+'_son.wav'))/20))   # volume TikTok, sans jamais saturer
ecrire(O+'_son.wav',mix)
def poser_son(video,sortie,coupe=None):   # colle le son, puis RÉÉCOUTE le fichier fini : l'encodeur AAC invente parfois un pic (vu le 24/12 : +7 dB)
    for br,opt in (('192k',[]),('224k',[]),('192k',['-aac_coder','fast']),('256k',['-aac_coder','fast'])):
        subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-i',O+'_son.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a',br]+opt+['-t',f'{DUR:.3f}','-movflags','+faststart',sortie],check=True)
        y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sortie,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
        if np.abs(y).max()<.93:break
    print('son : volume',niveau(sortie),'LUFS | pic',round(float(np.abs(y).max()),2),'|',br,*opt)
if '--son' in sys.argv:   # refaire SEULEMENT le son : monteur.py clip.json --son video_deja_montee.mp4
    v=sys.argv[sys.argv.index('--son')+1];poser_son(v,O+'.mp4');print('durée',round(DUR,2),'| bornes son',bs[1:]);sys.exit()
# ---------- image ----------
sc=.5 if BR else 1
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-filter_complex',
   f"[0:v]ass={O}.ass"+(',scale=540:960' if BR else '')+",format=yuv420p[v]",'-map','[v]','-c:v','libx264','-crf','24' if BR else '18','-preset','veryfast' if BR else 'medium','-t',f'{DUR:.3f}',O+'_image.mp4'],stdin=subprocess.PIPE)
for i,p in enumerate(P):
    lut=((np.arange(256)/255)**(1/p.get('gamma',1))*255).round().astype(np.uint8) if p.get('gamma',1)!=1 else None
    for j,im in enumerate(images(p,n[i])):
        if im is None:raise SystemExit(f'plan {i} : pas d\'image à {p["a"]}')
        cx,cy,lw=cam(p,p['a']+j/FPS*V(p));z=W/lw
        if p.get('gris'):im=sans_rouge(im,p['gris'])
        M=np.float32([[z,0,W/2-cx*z],[0,z,HI/2-cy*z]]);v=cv2.warpAffine(im,M,(W,HI),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if lut is not None:v=cv2.LUT(v,lut)
        fl=cv2.GaussianBlur(v,(0,0),1.6);v=cv2.addWeighted(v,1.45,fl,-.45,0)
        if F=='doc':
            f=cv2.resize(v,(54,96),interpolation=cv2.INTER_AREA);f=cv2.resize(cv2.GaussianBlur(f,(0,0),4),(W,H),interpolation=cv2.INTER_CUBIC);f=(f*.38).astype(np.uint8)
            f[Y0:Y0+HI]=v;v=f
        enc.stdin.write(v.tobytes())
enc.stdin.close();enc.wait();poser_son(O+'_image.mp4',O+'.mp4');os.remove(O+'_image.mp4')
print('durée',round(DUR,2),'| bornes image',[round(b,2) for b in B[1:-1]],'| bornes son',bs[1:])
if '--planche' in sys.argv or not BR:
    c=int(np.ceil(DUR*2/10));subprocess.run(['ffmpeg','-v','error','-y','-i',O+'.mp4','-vf',f"fps=2,scale=270:-2,drawtext=text='%{{pts\\:flt}}':x=5:y=5:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=10x{c}",'-frames:v','1',O+'_planche.jpg'])
