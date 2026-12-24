# Les sons du film, tous fabriqués ici (aucun morceau pris ailleurs). Chaque son = une fonction ; bande(scenes) les place sur les gestes.
import numpy as np,wave,sys,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rng=np.random.default_rng(11)
T=lambda d:np.arange(int(d*SR))/SR
bruit=lambda d:rng.standard_normal(int(d*SR))
ph=lambda f:2*np.pi*np.cumsum(f)/SR
saw=lambda f:2*((np.cumsum(f)/SR)%1)-1
sat=lambda x,k:np.tanh(x*k)/np.tanh(k)
def filt(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'bandpass',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'highpass',fs=SR,output='sos')
    else:s=butter(o,hi,'lowpass',fs=SR,output='sos')
    return sosfilt(s,x)
def fvar(x,f,q=1.2,mode='bp'):
    y=np.zeros_like(x);lo=ba=0.;F=2*np.sin(np.pi*np.minimum(f,SR/7)/SR);D=1/q
    for i in range(len(x)):lo+=F[i]*ba;h=x[i]-lo-D*ba;ba+=F[i]*h;y[i]=ba if mode=='bp' else lo
    return y
def bords(x,a=.004,b=.02):n,m=int(a*SR),int(b*SR);x=np.array(x,float);x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m);return x
norm=lambda x,p=1.:x/max(1e-9,np.percentile(np.abs(x),99.7))*p
# ---------- petits bruits ----------
def pas(poids=1.):                                   # un pas dans les feuilles : choc sourd + feuilles qui craquent
    d=.26;t=T(d);x=.75*np.sin(ph(62+70*np.exp(-t*50)))*np.exp(-t*24)*poids;f=filt(bruit(d),900,6500)*np.exp(-t*26)*.30
    for _ in range(9):
        i=int(rng.uniform(0,.12)*SR);n=int(rng.uniform(.004,.016)*SR);f[i:i+n]+=filt(rng.standard_normal(n),1500,7500)*np.exp(-np.arange(n)/n*5)*rng.uniform(.25,.7)
    return bords(x+f)
def petit_pas():                                     # pattes du bébé : tic-tic léger
    d=.05;t=T(d);return bords(filt(bruit(d),2200,8000)*np.exp(-t*130)*.5+np.sin(2*np.pi*rng.uniform(1500,2100)*t)*np.exp(-t*160)*.25,.001,.01)
def pizz(f):                                         # corde pincée, pour la pointe des pieds
    d=.5;t=T(d);return bords(sum(a*np.sin(2*np.pi*f*k*t*(1+.0004*k*k))*np.exp(-t*(9+5*k)) for k,a in((1,1),(2,.5),(3,.28),(4,.12))),.002,.05)
def cloche(f,d=1.4):t=T(d);return bords((np.sin(2*np.pi*f*t)+.40*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*5)+.18*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*14))*np.exp(-t*3.8),.002,.1)
def tok(f=420,d=.18):t=T(d);return bords((np.sin(ph(f*(1+.5*np.exp(-t*90))))*np.exp(-t*34)+.5*np.sin(ph(2.7*f*np.ones(len(t))))*np.exp(-t*60)+.25*filt(bruit(d),1500,6000)*np.exp(-t*120)),.001,.03)
def fissure(d=.22,g=1.):                             # coquille qui se fend : rafale de petits craquements secs
    x=np.zeros(int(d*SR)+4000)
    for _ in range(int(60*d+6)):
        i=int(rng.uniform(0,d)**1.0*SR);n=int(rng.uniform(.002,.012)*SR);b=rng.uniform(1400,4200);x[i:i+n]+=filt(rng.standard_normal(n+8),b,min(b*2.6,11000))[:n]*np.exp(-np.arange(n)/n*5)*rng.uniform(.3,1)
    return bords(norm(x,g))
def pop():                                           # la coquille saute
    d=.4;t=T(d);x=np.sin(ph(300+900*np.exp(-((t-.03)/.03)**2)+500*t))*np.exp(-t*16)*.9;x[:len(x)]+=np.r_[fissure(.10,.9),np.zeros(len(x))][:len(x)];return bords(x+.4*filt(bruit(d),800,7000)*np.exp(-t*45))
def pepie(kind='question',g=1.):                     # la petite voix du bébé
    P=dict(question=((.13,900,1350),(.24,1150,2050)),content=((.09,1250,1750),(.09,1400,1950),(.17,1500,2300)),oh=((.26,1500,900),),salut=((.12,1100,1500),(.20,1700,1300)))[kind];o=[]
    for d,a,b in P:
        t=T(d);u=t/d;f=(a+(b-a)*np.sin(np.pi*u/2)**1.4)*(1+.022*np.sin(2*np.pi*24*t));e=np.sin(np.pi*np.minimum(1,u))**.6;x=np.sin(ph(f))+.32*np.sin(2*ph(f)+.3)+.12*np.sin(3*ph(f));x=x*e*(.82+.18*np.sin(2*np.pi*46*t))+.05*filt(bruit(d),3000,8000)*e;o+=[bords(x,.006,.02),np.zeros(int(.045*SR))]
    return np.concatenate(o)*g
def deglutit():t=T(.24);return bords(np.sin(ph(210-120*np.sin(np.pi*np.minimum(1,t/.16))+60*(t>.15)))*np.exp(-((t-.09)/.055)**2)*.9+.3*filt(bruit(.24),200,900)*np.exp(-((t-.10)/.04)**2))
def oh(d=.32,f0=330,f1=470):                         # petit « oh ! » du héros : voyelle o, sans mot
    t=T(d);u=t/d;f=f0+(f1-f0)*np.sin(np.pi*np.minimum(1,u*1.2)/2);s=saw(f)+.3*saw(f*1.004);x=1.0*filt(s,380,560,2)+.55*filt(s,760,1000,2)+.10*filt(s,2300,2900);return bords(norm(x)*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.10))
# ---------- la mère ----------
def souffle_bete(d=1.2,g=1.):t=T(d);u=t/d;x=fvar(bruit(d)*.5,260+420*np.sin(np.pi*u),1.3)+.5*filt(bruit(d),60,240);return bords(norm(x*np.sin(np.pi*u)**1.3*(.8+.2*np.sin(2*np.pi*17*t)),g))
def cliquetis(d=1.5,n=34,g=1.):                      # ses dizaines de pattes : bois sec, irrégulier
    x=np.zeros(int(d*SR)+6000)
    for k in range(n):i=int(np.clip((k+rng.uniform(-.4,.4))/n,0,1)*d*SR);y=tok(rng.uniform(700,1700),.06)*rng.uniform(.3,1);x[i:i+len(y)]+=y
    return bords(norm(x,g))
def craque_corps(d=1.6,g=1.):                        # carapace qui se déplie
    t=T(d);x=filt(bruit(d),90,700)*(.4+.6*np.abs(filt(bruit(d),None,12))*8);c=np.zeros(len(t))
    for _ in range(int(d*26)):i=rng.integers(0,len(t)-2600);n=rng.integers(500,2500);c[i:i+n]+=filt(rng.standard_normal(n),300,1800)*np.exp(-np.arange(n)/n*6)*rng.uniform(.3,1)
    return bords(norm(x*.7+c*1.2,g)*np.minimum(1,t/.12)*np.minimum(1,(d-t)/.3))
def allume(d=1.3):                                   # les yeux s'allument : bourdon grave qui monte
    t=T(d);u=t/d;f=48+34*u;x=sat(saw(f)*.6+saw(f*1.006)*.6,1.5);x=fvar(x,140+900*u**1.6,1.6,'lp')*u**.7;return bords(norm(x+.35*np.sin(ph(f/2*2)),1.)*np.minimum(1,(d-t)/.25))
def grave(d=2.2,f0=150,f1=34):t=T(d);f=f1+(f0-f1)*np.exp(-t*20);return bords(sat(np.sin(ph(f))*np.exp(-t*2.6),3.)*.9+.35*filt(bruit(d),200,2400)*np.exp(-t*26))
def cri(d=1.45):                                     # rugissement : gorge + sifflement d'insecte + sous-grave
    t=T(d);u=t/d;f=np.interp(u,[0,.10,.45,1],[92,150,118,58])*(1+.05*filt(bruit(d),None,28)*3);am=.55+.45*np.sin(ph(np.full(len(t),31.))+1.4*np.sin(2*np.pi*3.3*t));r=saw(f)+.7*saw(f*1.503)+.55*saw(f*.5)+.7*bruit(d);g=(filt(r,130,480)*1.1+filt(r,620,1250)*.8+filt(r,1900,3000)*.35)*am
    s=saw(np.interp(u,[0,.12,.6,1],[900,1750,1500,760])*(1+.03*np.sin(2*np.pi*37*t)));s=filt(s+.8*bruit(d),1500,5200)*(.5+.5*np.sign(np.sin(2*np.pi*(38+14*u)*t))*.7);e=np.interp(u,[0,.05,.62,1],[0,1,.82,0])
    return bords(sat(norm(g,1.)*e*1.2+norm(s,1.)*e*.34,1.6)+.5*np.sin(ph(np.interp(u,[0,1],[62,34])))*e,.004,.08)
def curieuse(d=.75):t=T(d);u=t/d;f=np.interp(u,[0,.4,1],[58,64,104]);r=saw(f)*(.6+.4*np.sin(2*np.pi*24*t))+.25*bruit(d);return bords(norm(filt(r,90,760),1.)*np.sin(np.pi*u)**.8)      # « hmm ? » très grave
# ---------- ambiance ----------
def foret(d):
    t=T(d);v=filt(bruit(d),90,520)*(.55+.45*np.sin(2*np.pi*.17*t+1)*np.sin(2*np.pi*.071*t));a=np.zeros((len(t),2));g=norm(v,.05)
    for c in(0,1):a[:,c]+=g*(1+.15*(-1)**c)
    for k,(f,p,per) in enumerate(((4200,-.6,.62),(4750,.5,.84),(3900,.2,1.13))):   # grillons, très doux
        e=np.zeros(len(t));q=k*.21
        while q<d-.2:
            for j in range(3):i=int((q+j*.055)*SR);n=int(.036*SR);e[i:i+n]+=np.sin(np.pi*np.arange(n)/n)[:len(e[i:i+n])]
            q+=per*rng.uniform(.9,1.15)
        x=np.sin(2*np.pi*f*t)*e*.010;a[:,0]+=x*(1-p)/2;a[:,1]+=x*(1+p)/2
    return a
class Bande:
    def __init__(s,d):s.N=int(d*SR);s.sec=np.zeros((s.N,2));s.rev=np.zeros((s.N,2));s.d=d
    def pose(s,x,t,g=1.,p=0.,r=.25):
        i=int(t*SR);x=np.asarray(x,float)
        if i<0:x=x[-i:];i=0
        j=min(s.N,i+len(x));x=x[:max(0,j-i)]
        if len(x)==0:return
        for c,k in((0,np.cos((p+1)*np.pi/4)*1.2),(1,np.sin((p+1)*np.pi/4)*1.2)):s.sec[i:j,c]+=x*g*k;s.rev[i:j,c]+=x*g*k*r
    def fin(s,fichier,lufs=None):
        t=T(1.5);im=np.stack([filt(rng.standard_normal(len(t)),220,4200)*np.exp(-t*4.6) for _ in(0,1)],1);im/=np.sqrt((im**2).sum(0));R=np.stack([fftconvolve(s.rev[:,c],im[:,c])[:s.N] for c in(0,1)],1);x=s.sec+R*.6+foret(s.d)[:s.N]
        x=np.stack([filt(x[:,c],32) for c in(0,1)],1);x/=max(1e-9,np.percentile(np.abs(x),99.6))*1.02;x=np.tanh(x*1.15)/np.tanh(1.15)*.80
        w=wave.open(fichier,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close();return x
# ---------- ce qu'on entend dans chaque plan (temps comptés depuis le début du plan) ----------
def plan(b,P,t0,G=1.):
    q=lambda x,t,g=1.,p=0.,r=.25:b.pose(x,t0+t,g*G,p,r)
    coeur=[k/1.35+a for k in range(4) for a in(.089,.252)]
    if P=='A':
        L=3.0;arr=1.75
        for k in range(1,12):                        # chaque pied touche le sol tous les 0,31 m
            s=k*.31-.06
            if s<L:
                u=s/L*arr;q(pas(.7),u,.10+.30*(u/arr)**1.5,.35-.35*u/arr,.35)
        q(pas(1.),arr,.42,.05,.3)
        for a in coeur:
            if a<2.6:q(np.sin(ph(np.full(int(.18*SR),66.)))*np.exp(-T(.18)*18),a,.26,-.2,.2)
        for i,f in enumerate((587.33,880,1174.66)):q(cloche(f),1.95+i*.11,.10,-.25+.2*i,.8)
        q(oh(.26,300,520),arr+.16,.16,.1,.35)
    if P=='B':
        q(pizz(523.25),.12,.16,0,.4)
        for i,a in enumerate((.96,1.36)):q(pas(.8),a,.34,0,.3);q(cloche((1046.5,1318.5)[i],.9),a-.30,.09,.2,.7)
        q(allume(1.9),.95,.55,-.25,.5);q(tok(230,.12),1.75,.20,-.4,.8);q(souffle_bete(1.1),1.65,.22,-.3,.9)
    if P=='C':
        q(craque_corps(1.9),0,.42,.15,.5);q(cliquetis(1.8,40),.15,.26,.3,.5);q(grave(2.4,70,30),.05,.55,0,.4);q(souffle_bete(1.1),.80,.42,0,.6);q(deglutit(),1.92,.42,-.1,.2);q(souffle_bete(.9),2.25,.34,.1,.7)
    if P=='D':
        t=T(.42);q(fvar(bruit(.42)*.5,np.linspace(400,2200,len(t)),1.4)*(t/t[-1])**1.6,0,.55,0,.3);q(cri(1.45),.34,1.15,0,.55);q(grave(1.6,120,32),.34,.75,0,.3)
    if P=='E':
        q(pas(.5),.55,.10,0,.3);q(tok(300,.2),1.04,.34,0,.35);q(tok(520,.12),1.42,.30,.05,.35);q(tok(560,.12),1.72,.30,.05,.35)
        for k in range(6):q(pizz((392,440,493.88,523.25,587.33,659.25)[k]),2.22+.26*k,.15,-.1-.12*k,.45);q(pas(.25),2.22+.26*k,.08,-.1-.12*k,.3)
        q(curieuse(.85),2.35,.50,.35,.5)
    if P=='F':
        for i,a in enumerate((.18,.46,.72,.94)):q(tok(360+40*i,.14),a,.24+.07*i,0,.35);q(fissure(.07,.5+.12*i),a+.01,.30,0,.3)
        q(fissure(.34,.9),.80,.34,0,.3);q(pop(),1.15,.60,0,.35);q(tok(700,.12),1.47,.26,0,.35);q(pepie('question'),2.18,.36,.05,.45);q(pepie('content'),3.18,.34,-.05,.45)
        for i,f in enumerate((783.99,987.77,1174.66,1567.98)):q(cloche(f),1.55+i*.14,.075,(-.3,.3)[i%2],.9)
    if P=='G':
        L=1.625;arr=1.95
        for k in range(1,6):
            s=k*.31-.06
            if s<L:q(pas(.9),s/L*arr,.36,(-.1,.1)[k%2],.3)
        for k in range(26):
            a=k*.082+rng.uniform(-.012,.012)
            if a<2.1:q(petit_pas(),a,.07+.10*a/2.1,.45,.3)
        q(pas(.8),arr,.36,0,.3);q(oh(.22,360,520),2.42,.14,0,.3);q(pepie('content'),2.56,.36,.45,.4);q(allume(1.25),2.72,.60,-.1,.5);q(deglutit(),3.10,.42,0,.2);q(grave(2.0,110,30),3.55,.65,0,.4)
if __name__=='__main__':
    D=dict(A=2.75,B=2.7,C=3.3,D=1.75,E=3.6,F=3.7,G=4.0);t=0;b=Bande(sum(D.values())+.4)
    for P in sys.argv[2] if len(sys.argv)>2 else 'ABCDEFG':plan(b,P,t);t+=D[P]
    x=b.fin(sys.argv[1] if len(sys.argv)>1 else 'essai_son.wav');print('ok',round(len(x)/SR,2),'s ; niveau par plan (dB) :',end=' ');t=0
    for P in 'ABCDEFG':y=x[int(t*SR):int((t+D[P])*SR)];print(P,round(20*np.log10(np.sqrt((y**2).mean())+1e-9),1),end='  ');t+=D[P]
    print()
