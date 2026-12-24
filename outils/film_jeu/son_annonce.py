# Le son de la bande-annonce : comptine joyeuse (à nous) qui s'arrête net, forêt, yeux, cri, puis tambours quand il la chevauche. Tout est fabriqué ici.
import sys,json,numpy as np
sys.argv=sys.argv[:1]+sys.argv[1:]
src=open('/root/travail/monstres/film/sons.py').read();exec(compile(src[:src.index("if __name__=='__main__':")],'sons','exec'))
D=json.load(open('/root/travail/monstres/film/annonce_plan.json')) if len(sys.argv)<3 else json.load(open(sys.argv[2]))
P={p['n']:p for p in D['plans']};FIN=D['fin'];b=Bande(FIN);G=1.
q=lambda x,t,g=1.,p=0.,r=.25:b.pose(x,t,g,p,r)
def xylo(f,d=.55):t=T(d);return bords(np.sin(2*np.pi*f*t)*np.exp(-t*9)+.45*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*26)+.18*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*60)+.10*filt(bruit(d),2500,9000)*np.exp(-t*190),.001,.05)
def flute(f,d):t=T(d);v=1+.006*np.sin(2*np.pi*5.4*t)*np.minimum(1,t/.15);x=np.sin(ph(f*v*np.ones(len(t))))+.22*np.sin(2*ph(f*v*np.ones(len(t))))+.05*filt(bruit(d),1500,6000);return bords(x*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05))
def tuba(f,d=.24):t=T(d);x=filt(saw(np.full(len(t),f)),None,420);return bords(norm(x)*np.minimum(1,t/.012)*np.exp(-t*7),.003,.04)
def clap():d=.12;t=T(d);return bords(filt(bruit(d),900,4200)*(np.exp(-t*60)+.6*np.exp(-np.abs(t-.013)*240)+.5*np.exp(-np.abs(t-.026)*240)),.001,.02)
def boing(d=.42):t=T(d);f=210+240*np.exp(-t*3)*(1+.28*np.sin(2*np.pi*13*t*(1+t)));return bords(np.sin(ph(f))*np.exp(-t*5.5)+.25*np.sin(2*ph(f))*np.exp(-t*9),.002,.05)
def oiseau():
    o=[]
    for k in range(3):d=.07;t=T(d);o+=[bords(np.sin(ph(3200+1100*np.sin(np.pi*t/d)))*np.sin(np.pi*t/d)),np.zeros(int(.035*SR))]
    return np.concatenate(o)
def bande_qui_ralentit(x,d=.34):                      # la musique « tombe » comme un disque qu'on arrête
    n=int(d*SR);v=np.linspace(1,.02,n)**1.3;i=np.cumsum(v);i=i[i<len(x)-1];return np.interp(i,np.arange(len(x)),x)*np.linspace(1,.15,len(i))
def tambour(f0=92,f1=44,d=1.1,g=1.):t=T(d);f=f1+(f0-f1)*np.exp(-t*26);return bords(sat(np.sin(ph(f))*np.exp(-t*4.2),2.2)*g+.35*filt(bruit(d),160,1500)*np.exp(-t*34)+.12*filt(bruit(d),1800,6500)*np.exp(-t*90),.001,.05)
def cor(f,d,g=1.):                                    # cors graves, faits avec 5 dents de scie filtrées
    t=T(d);x=sum(saw(np.full(len(t),f*(1+k*.0021))) for k in(-2,-1,0,1,2))/5;u=np.minimum(1,t/.09)*np.minimum(1,(d-t)/.16);x=fvar(x*u,280+1500*np.minimum(1,t/.22)**.8*np.exp(-t*.55),.8,'lp');return bords(norm(x,g))
def montee(d=1.):t=T(d);u=t/d;return bords((fvar(bruit(d)*.5,300+5200*u**2,1.2)+.35*np.sin(ph(110+500*u**2)))*u**2.2,.01,.004)
def hurle(d=1.5):                                     # hurlement de loup
    t=T(d);u=t/d;f=np.interp(u,[0,.16,.30,.72,1],[250,430,560,540,330])*(1+.012*np.sin(2*np.pi*5.2*t)*np.minimum(1,u*2));x=np.sin(ph(f))+.42*np.sin(2*ph(f))+.20*np.sin(3*ph(f))+.05*filt(bruit(d),400,2600);return bords(norm(x)*np.sin(np.pi*np.minimum(1,u*1.0))**.55,.02,.15)
def dragon(d=1.35):                                   # souffle de feu + grondement
    t=T(d);u=t/d;r=saw(np.interp(u,[0,.3,1],[52,74,40]))+.8*bruit(d);g=filt(r,60,420)*(.6+.4*np.sin(2*np.pi*23*t));fe=filt(bruit(d),380,3600)*np.interp(u,[0,.25,.45,1],[0,.15,1,0])*(1+.5*filt(bruit(d),None,14)*6);return bords(norm(norm(g)*np.interp(u,[0,.08,.7,1],[0,1,.7,0])+.55*norm(fe),1.),.01,.1)
def rire():                                           # il rit : « ha ha ha », sans mot
    o=[]
    for k,f in enumerate((430,470,450,400)):
        d=.12;t=T(d);s=saw(f*(1+.10*np.exp(-t*30)))+.10*bruit(d);x=.9*filt(s,650,1050,2)+.6*filt(s,1150,1700,2)+.15*filt(s,2400,3200);o+=[bords(norm(x)*np.sin(np.pi*np.minimum(1,t/d))**.7,.006,.02),np.zeros(int(.055*SR))]
    return np.concatenate(o)
# ---------- K : comptine ----------
k0,k1=P['K']['a'],P['K']['b'];no=dict(C=523.25,D=587.33,E=659.25,F=698.46,G=783.99,A=880.,B=987.77,c=1046.5,d=1174.66,e=1318.51)
N=int((k1-k0+.6)*SR);mu=np.zeros(N)
def m(x,t,g):i=int(t*SR);j=min(N,i+len(x));mu[i:j]+=x[:max(0,j-i)]*g
BPM=.1875                                             # une croche
for i,n in enumerate('G E G c A G E G F E D G e c'.split()):m(xylo(no[n]),i*BPM,.34);m(flute(no[n]*2,.15),i*BPM,.05)
for i in range(8):m(tuba((130.81,98.)[i%2]),i*2*BPM,.40);m(clap(),(i*2+1)*BPM,.20)
cou=int((k1-k0-.30)*SR);tomb=bande_qui_ralentit(mu[cou:],.30);mu2=np.concatenate([mu[:cou],tomb]);q(mu2,k0,1.15,0,.12)
q(oiseau(),k0+.10,.07,.5,.3);q(oiseau(),k0+1.45,.06,-.6,.3);q(boing(),k0+.76,.30,-.3,.2);q(pop()[:int(.2*SR)],k0+.74,.18,-.3,.2)
for a in(.96,1.36):q(pas(.6),k0+a,.16,0,.1)
# ---------- N : le même cadre, la nuit ----------
n0=P['N']['a'];q(grave(2.2,96,30),n0,.62,0,.5);q(allume(1.5),n0+.42,.62,-.25,.5);q(tok(230,.12),n0+1.22,.24,-.4,.8);q(souffle_bete(1.0),n0+1.05,.30,-.3,.9)
for k in range(2):
    for a in(0.,.17):q(np.sin(ph(np.full(int(.18*SR),62.)))*np.exp(-T(.18)*17),n0+.30+k*.72+a,.42,0,.15)
plan(b,'C',P['C']['a']-P['C']['t0']);plan(b,'D',P['D']['a']-P['D']['t0'])
# ---------- R : tambours ----------
r0,r1=P['R']['a'],P['R']['b'];q(montee(.9),r0+.05,.34,0,.4);w=r0+D['revele'];q(grave(2.6,140,32),w,.95,0,.4);q(cliquetis(r1-r0,int(26*(r1-r0))),r0,.20,.3,.4)
TE=.30
for i in range(int((D['fin']-r0)/TE)):
    t_=r0+.02+i*TE
    if t_>FIN-.35:break
    f=(1.,0.,.55,.35,1.,0.,.75,.6)[i%8]
    if f:q(tambour(g=1.),t_,(.34 if t_<w else .62)*f,(-.15,.15)[i%2],.35)
ACC=((73.42,110.,146.83,220.),(65.41,98.,130.81,196.),(58.27,87.31,116.54,174.61),(73.42,110.,146.83,293.66))
for i,ac in enumerate(ACC):
    t_=w+i*TE*4
    if t_>FIN-.3:break
    d=min(TE*4*.98,FIN-t_-.05)
    for j,f in enumerate(ac):q(cor(f,d),t_,.15,(-.5,.3,-.2,.5)[j],.5)
for i,f in enumerate((293.66,349.23,440.,587.33)):q(cor(f,.55 if i<3 else 1.1),w+.0+i*TE,.10,.1,.6)
q(rire(),w+.55,.30,.1,.35);q(souffle_bete(1.3),r0+.2,.45,0,.4)
for k in range(int((r1-r0)/.42)):q(grave(.5,80,40),r0+.1+k*.42,.22,(-.4,.4)[k%2],.2)
# ---------- V : les deux monstres ----------
if 'V' in P:
    v0=P['V']['a'];q(grave(1.6,120,34),v0,.70,0,.4);q(dragon(),v0+D['v_dragon'],.72,-.45,.5);q(hurle(),v0+D['v_loup'],.36,.45,.8)
def finir(b,fichier,cible=-14.3,plafond=-1.7):
    """mixage final : chaque plan à son niveau, la forêt seulement dans la vraie forêt, puis volume TikTok (-14) sans saturer"""
    import subprocess,re,os
    t=T(1.5);im=np.stack([filt(rng.standard_normal(len(t)),220,4200)*np.exp(-t*4.6) for _ in(0,1)],1);im/=np.sqrt((im**2).sum(0));R=np.stack([fftconvolve(b.rev[:,c],im[:,c])[:b.N] for c in(0,1)],1)
    tt=np.arange(b.N)/SR;fo=foret(b.d)[:b.N]*np.clip((tt-P['N']['a'])/.02,0,1)[:,None];x=b.sec+R*.6+fo;x=np.stack([filt(x[:,c],32) for c in(0,1)],1)
    GP=dict(K=1.5,N=-1.5,C=.5,D=-3.2,R=-.8,V=-1.8);g=np.zeros(b.N)
    for p in D['plans']:g[int(p['a']*SR):]=GP[p['n']]
    k=np.hanning(int(.03*SR));g=np.convolve(np.pad(g,(len(k)//2,len(k)//2),'edge'),k/k.sum(),'same')[len(k)//2:][:b.N];x=x*10**(g/20)[:,None]
    x+=np.random.default_rng(5).standard_normal((b.N,1))*10**(-66/20)                       # jamais de silence numérique total
    x/=np.percentile(np.abs(x),99.5);tmp=fichier+'.tmp.wav';w=wave.open(tmp,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x*.25,-1,1)*32767).astype('<i2').tobytes());w.close()
    def mesure(f):
        r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr;r=r[r.rindex('Summary'):];return float(re.search(r'I:\s*(-?[\d.]+)',r)[1]),float(re.search(r'Peak:\s*(-?[\d.]+)',r)[1])
    gain=cible-mesure(tmp)[0]
    for _ in range(5):
        subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'volume={gain:.3f}dB,aresample=192000,alimiter=limit={10**(plafond/20):.5f}:attack=4:release=70:level=disabled,aresample={SR}','-c:a','pcm_s16le',fichier],check=True);l,pk=mesure(fichier)
        if abs(l-cible)<.12:break
        gain+=cible-l
    os.remove(tmp);w=wave.open(fichier);y=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.;print('niveau',l,'LUFS, pic',pk,'dB');return y
if __name__=='__main__':
    x=finir(b,sys.argv[1]);print('ok',round(len(x)/SR,2),'s',[(p['n'],round(float(20*np.log10(np.sqrt((x[int(p['a']*SR):int(p['b']*SR)]**2).mean())+1e-9)),1)) for p in D['plans']])
