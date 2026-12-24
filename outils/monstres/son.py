# Son du film « Tu deviens lequel ? » : tout est fabriqué ici (aucun morceau pris ailleurs). Temps = grille de 0,825 s.
import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000;B=.825;FIN=17.325;N=int((FIN+.4)*SR);rng=np.random.default_rng(7)
EVO,LOUP,GOLEM,DRAG,CHOIX=2.475,3.3,6.6,9.9,14.025
sec=np.zeros((N,2));rev=np.zeros((N,2));duck=np.ones(N)
def T(d):return np.arange(int(d*SR))/SR
def pose(x,t,g=1,p=0,r=.25):
    i=int(t*SR);x=np.asarray(x,float);j=min(N,i+len(x));
    if i<0 or i>=N:return
    x=x[:j-i];L=np.cos((p+1)*np.pi/4)*1.2;R=np.sin((p+1)*np.pi/4)*1.2
    for c,k in((0,L),(1,R)):sec[i:j,c]+=x*g*k;rev[i:j,c]+=x*g*k*r
def filt(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'bandpass',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'highpass',fs=SR,output='sos')
    else:s=butter(o,hi,'lowpass',fs=SR,output='sos')
    return sosfilt(s,x)
def filt_var(x,f,q=1.2,mode='bp'):
    # filtre dont la fréquence bouge (état variable)
    y=np.zeros_like(x);lo=ba=0.;F=2*np.sin(np.pi*np.minimum(f,SR/7)/SR);D=1/q
    for i in range(len(x)):
        lo+=F[i]*ba;h=x[i]-lo-D*ba;ba+=F[i]*h;y[i]=ba if mode=='bp' else lo
    return y
def ph(f):return 2*np.pi*np.cumsum(f)/SR
def saw(f):p=np.cumsum(f)/SR;return 2*(p%1)-1
def env(t,a,d,k=4):return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)*k/d)
def bruit(d):return rng.standard_normal(int(d*SR))
sat=lambda x,k:np.tanh(x*k)/np.tanh(k)
def coup(d=1.6,f0=120,f1=38,cl=.5):t=T(d);f=f1+(f0-f1)*np.exp(-t*22);return sat(np.sin(ph(f))*np.exp(-t*3.2),3.4)*.85+.30*sat(np.sin(2*ph(f)+.4)*np.exp(-t*6),6)+cl*filt(bruit(d),260,3200)*(np.exp(-t*38)*.55+np.exp(-t*9)*.24)
def taiko(g=1,f=92):t=T(.7);fr=f*.62+f*.55*np.exp(-t*26);return g*(np.sin(ph(fr))*np.exp(-t*8.5)+.34*np.sin(2.4*ph(fr))*np.exp(-t*13)+.42*filt(bruit(.7),300,2200)*np.exp(-t*30))
def cuivre(notes,d=1.5):
    t=T(d);x=sum(saw(np.full(len(t),n*(1+k))) for n in notes for k in(-.006,0,.0055));f=180+1500*np.exp(-t*3.2)*np.minimum(1,t/.03);return filt_var(x*.10,f,.9,'lp')*np.minimum(1,t/.012)*np.exp(-t*1.7)
def nappe(notes,d,b=900):t=T(d);x=sum(saw(np.full(len(t),n*(1+k))) for n in notes for k in(-.004,.0035));return filt(x*.05,None,b)*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.25)
def cloche(f,d=1.2):t=T(d);return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*5)+.22*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*14))*np.exp(-t*4.2)*np.minimum(1,t/.002)
def souffle(d,f0,f1,pic=.5,q=1.1):t=T(d);u=t/d;e=np.where(u<pic,(u/pic)**2,((1-u)/(1-pic))**1.6);return filt_var(bruit(d)*.5,f0*(f1/f0)**u,q)*e
def mip(d=.20,f0=700,f1=1250,g=1):t=T(d);f=f0+(f1-f0)*np.sin(np.pi*np.minimum(1,t/d*1.1)/2);v=1+.02*np.sin(2*np.pi*22*t);return g*(np.sin(ph(f*v))+.35*np.sin(2*ph(f*v))+.12*np.sin(3*ph(f*v)))*np.sin(np.pi*t/d)**.7
D2,F2,G2,A2,Bb2,D3,F3,A3,Bb3,D4,F4,A4,D5=73.42,87.31,98,110,116.54,146.83,174.61,220,233.08,293.66,349.23,440,587.33
# --- la larve : petite boîte à musique, petits bonds, petite voix
for i,f in enumerate([587.33,739.99,880,739.99,987.77,880]):pose(cloche(f*1.0,1.0),i*B/2,.15,(-.35,.35)[i%2],.5)
pose(nappe([D3,D3*1.26,D3*1.5],2.6,1200),0,.35,0,.3)
for k in range(4):
    t0=k/1.5+.12
    if t0<EVO:t=T(.16);pose(np.sin(ph(190+260*t/.16))*np.sin(np.pi*t/.16)**1.2,t0,.18,0,.15)
pose(mip(.17,760,1300),.32,.30,-.1,.3);pose(mip(.13,900,1500),1.42,.26,.1,.3);pose(mip(.24,1250,760),1.60,.28,.1,.3)
# --- l'évolution : montée
t=T(LOUP-EVO);u=t/t[-1];pose(np.sin(ph(140*(6.5**u)))*u**1.5*.22+np.sin(ph(210*(6.5**u)))*u**1.5*.12,EVO,.9,0,.5);pose(filt_var(bruit(LOUP-EVO)*.5,300*(20**u),1.6)*u**2,EVO,.85,0,.4)
for k in range(9):pose(taiko(.5,110+k*7),EVO+.10+ (1-(1-k/9)**1.6)*.66,.35+.05*k,(-.4,.4)[k%2],.3)
pose(mip(.3,800,2100),EVO+.04,.24,0,.5)
# --- cœur : tambours + basse, un accord par monstre
HAR={LOUP:([D2/2,D2,A2],[D3,F3,A3]),GOLEM:([Bb2/4,Bb2/2,F2],[Bb2,D3,F3]),DRAG:([D2/2,D2,A2],[D3,F3,A3,D4])}
for t0,(ba,ac) in HAR.items():
    nb=5 if t0==DRAG else 4
    pose(coup(2.0,150,36,.8),t0,1.05,0,.35);pose(cuivre(ba+[ac[0]],1.9),t0,1.25,0,.35);pose(souffle(.9,3800,500,.06),t0,.55,0,.5)
    pose(nappe([a*2 for a in ac],nb*B,1100),t0,.55,0,.4)
    d=nb*B;t=T(d);g=saw(np.full(len(t),ba[1]))*.5+saw(np.full(len(t),ba[1]*1.005))*.5;pose(filt(g,None,240)*(.45+.55*np.maximum(0,np.cos(2*np.pi*t/(B/4)))**2)*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05),t0,.42,0,.05)
    for k in range(nb*4):
        a=t0+k*B/4
        if k%4==0 and k:pose(taiko(1,96),a,.62,0,.25)
        elif k%4==2:pose(taiko(1,128),a,.38,.3,.25)
        elif k%8 in(3,7):pose(taiko(1,150),a,.26,-.35,.25)
        pose(filt(bruit(.05),6000)*np.exp(-T(.05)*90),a,.10 if k%2 else .16,.2,.05)
# --- le hurlement du loup
d=2.15;t=T(d);u=t/d;f=np.interp(u,[0,.10,.28,.62,.85,1],[235,330,455,440,360,265])*(1+.012*np.sin(2*np.pi*5.4*t)*np.clip((u-.2)*4,0,1));p=ph(f);h=sum(a*np.sin(k*p+k) for k,a in((1,1),(2,.55),(3,.20),(4,.10),(5,.05)));h=filt(h,220,2200,1)+.10*filt(bruit(d),500,2600)
e=np.interp(u,[0,.09,.3,.7,1],[0,.75,1,.72,0]);pose(h*e,LOUP+.80,.46,-.1,.9)
d=1.9;t=T(d);u=t/d;f=np.interp(u,[0,.2,.6,1],[300,520,505,330])*(1+.012*np.sin(2*np.pi*5*t));p=ph(f);pose(filt(np.sin(p)+.4*np.sin(2*p),250,1500,1)*np.sin(np.pi*u)**1.2,LOUP+1.35,.12,.75,1.4)
d=.7;t=T(d);g=filt(saw(62+9*np.sin(2*np.pi*27*t))*(.6+.4*np.sin(2*np.pi*31*t))+.3*bruit(d),90,900);pose(g*np.sin(np.pi*t/d)**.8,LOUP+.12,.40,-.1,.3)
# --- le colosse : la pierre qui frotte, les poings, les gravats
def pierre(d,g=1):
    t=T(d);x=filt(bruit(d),110,900)*(.5+.5*np.abs(filt(bruit(d),None,14))*9);c=np.zeros(len(t))
    for _ in range(int(d*46)):
        i=rng.integers(0,len(t)-900);n=rng.integers(200,900);c[i:i+n]+=filt(rng.standard_normal(n),500,3200)*np.exp(-np.arange(n)/n*6)*rng.uniform(.2,1)
    return g*(x*.95+c*1.15)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.12)
pose(pierre(.85),GOLEM+.30,1.05,0,.25);pose(souffle(.34,300,1600,.85),GOLEM+1.02,.55,0,.2)
pose(coup(2.4,170,30,1.2),GOLEM+1.34,1.55,0,.45);pose(pierre(.42),GOLEM+1.33,1.9,0,.5);pose(sat(filt(bruit(.5),180,1500)*np.exp(-T(.5)*11),2.5),GOLEM+1.34,.75,0,.5);pose(filt(bruit(1.6),40,260)*np.exp(-T(1.6)*2.6),GOLEM+1.34,.9,0,.3)
for k in range(26):
    q=rng.uniform(0,1)**1.4*1.35;n=int(rng.uniform(.02,.07)*SR);x=filt(rng.standard_normal(n),rng.uniform(300,900),rng.uniform(1500,4200))*np.exp(-np.arange(n)/n*5);pose(x,GOLEM+1.44+q,rng.uniform(.8,1.9)*(1-q*.5),rng.uniform(-.8,.8),.35)
d=1.0;t=T(d);g=filt(saw(44+6*np.sin(2*np.pi*3*t))+.6*bruit(d)*(.5+.5*np.sin(2*np.pi*24*t)),60,620);pose(g*np.sin(np.pi*t/d),GOLEM+1.75,.42,0,.4)
# --- le dragon : ailes, inspiration, rugissement et feu
pose(souffle(.55,180,900,.35,.8),DRAG+.25,1.9,-.5,.3);pose(souffle(.55,170,850,.35,.8),DRAG+.29,1.9,.5,.3)
pose(filt_var(bruit(.62)*.5,np.linspace(500,2400,int(.62*SR)),1.4)*np.linspace(0,1,int(.62*SR))**1.6,DRAG+.52,.55,0,.3)
d=2.15;t=T(d);u=t/d;am=.55+.45*np.sin(ph(np.full(len(t),29.))+1.5*np.sin(2*np.pi*3.1*t));f=np.interp(u,[0,.08,.5,1],[88,132,104,62])*(1+.05*filt(bruit(d),None,30)*3);r=saw(f)+.7*saw(f*1.503)+.6*bruit(d);r=(filt(r,140,520)*1.0+filt(r,650,1300)*.65+filt(r,2000,3400)*.22)*am;e=np.interp(u,[0,.04,.55,1],[0,1,.75,0]);pose(sat(r*e*1.3,1.8),DRAG+1.06,.74,0,.6)
d=2.35;t=T(d);u=t/d;x=filt(bruit(d),70,1500)*(.75+.25*np.abs(filt(bruit(d),None,22))*8)+.35*filt(bruit(d),2200,7000)*(.5+.5*rng.random(len(t)));pose(x*np.interp(u,[0,.07,.72,1],[0,1,.8,0]),DRAG+1.12,.42,-.25,.3)
pose(coup(1.4,140,40,.6),DRAG+1.12,.8,0,.3)
# --- le choix : trois têtes, trois coups, puis une question
for i,(b,n) in enumerate(((.12,D4),(.28,F4),(.44,A4))):pose(coup(.7,150+20*i,52,.7),CHOIX+b,.62,(-.3,0,.3)[i],.25);pose(cloche(n*2,1.1),CHOIX+b,.20,(-.3,0,.3)[i],.6);pose(souffle(.22,900,3800,.8),CHOIX+b-.16,.35,(-.5,.5,-.5)[i],.2)
pose(coup(2.0,150,36,.8),CHOIX,.75,0,.35);pose(nappe([D3,G2*2,A3,D4],FIN-CHOIX,1300),CHOIX,.62,0,.4)
for k in range(1,8):pose(taiko(1,120),CHOIX+.825+k*B/4,.10+.035*k,(-.3,.3)[k%2],.25)
pose(mip(.13,820,1200),CHOIX+2.36,.26,0,.4);pose(mip(.26,900,1750),CHOIX+2.56,.30,0,.5);t=T(FIN-CHOIX-2.4);pose(filt_var(bruit(FIN-CHOIX-2.4)*.5,np.linspace(400,3000,len(t)),1.3)*(t/t[-1])**2,CHOIX+2.4,.30,0,.2)
# --- pièce + niveau
t=T(2.2);im=np.stack([filt(rng.standard_normal(len(t)),180,5200)*np.exp(-t*3.1) for _ in(0,1)],1);im/=np.sqrt((im**2).sum(0));R=np.stack([fftconvolve(rev[:,c],im[:,c])[:N] for c in(0,1)],1)
x=sec+R*.55;g_=np.stack([filt(np.tanh(filt(x[:,c],None,130)*3.2),230,1100) for c in(0,1)],1);x=x+g_*.62;x=np.stack([filt(x[:,c],28) for c in(0,1)],1);x=x[:int(FIN*SR)];f=int(.03*SR);x[-f:]*=np.linspace(1,0,f)[:,None]
x*=1/np.percentile(np.abs(x),99.2);x=np.tanh(x*1.25)/np.tanh(1.25)*.84
w=wave.open('son_brut.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close();print('ok',len(x)/SR)
