import numpy as np,json,wave
c=json.load(open('cale.json'));SR=44100;N=int(c['FIN']*SR);x=np.zeros((N,2));rg=np.random.default_rng(4)
def pose(s,t,g=1,pan=0):
    i=int(t*SR);k=min(len(s),300);s=s.copy();s[-k:]*=np.linspace(1,0,k);s=s[:max(0,N-i)]*g
    x[i:i+len(s),0]+=s*(1-max(0,pan));x[i:i+len(s),1]+=s*(1+min(0,pan))
def T(d):return np.arange(int(d*SR))/SR
def res(s,f,bw):
    r=np.exp(-np.pi*bw/SR);a=2*r*np.cos(2*np.pi*f/SR);b=-r*r;o=np.zeros_like(s);p=q=0.
    for i,v in enumerate(s):o[i]=v+a*p+b*q;q=p;p=o[i]
    return o/(abs(o).max()+1e-9)
F={'a':(950,1650),'e':(620,2350),'i':(400,2900),'o':(650,1150),'u':(430,980)}
for k,s in enumerate(c['syl']):   # petite voix de dessin animé
    d=s['d']+.03;t=T(d);f0=(265+95*s['h'])*(1+.05*np.sin(k*2.3))*(1+.07*np.sin(np.pi*t/d));ph=np.cumsum(f0)/SR
    src=np.diff(((ph%1)<.32).astype(float),prepend=0)+.25*np.sin(2*np.pi*ph)
    a,b=F[s['v']];v=res(src,a,110)+.5*res(src,b,160)+.35*np.sin(2*np.pi*ph)
    pose(v*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.03),s['t'],.26)
def marim(f,d=.6):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*8)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*24)
def basse(f,d=.35):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*7)
b=60/126;A=[(262,330,392),(220,262,330),(175,220,262),(196,247,294)];n=0   # petite musique fabriquée ici
while n*b<c['FIN']-1.2:
    ac=A[(n//4)%4];pose(basse(ac[0]/2),n*b,.13)
    for j,q in enumerate((0,.5)):pose(marim(ac[(n+j*2)%3]*2,.4),(n+q)*b,.055,.4 if j else -.4)
    h=rg.standard_normal(1800)*np.exp(-np.arange(1800)/300);pose(np.diff(h,prepend=0),(n+.5)*b,.022);n+=1
for t0,p in c['lignes']:
    if t0>0:
        t=T(.18);pose(np.sin(2*np.pi*(300*t+1900*t*t))*np.exp(-t*14),t0,.22)
for i,s in enumerate(c['tamp']):
    t=T(.13);pose(np.sin(2*np.pi*(150*np.exp(-t*20)+60)*t)*np.exp(-t*26),s,.4);pose(marim([523,587,659,784,880,1047,1175,1319,1568][i]),s,.16)
for i,f in enumerate((784,988,1175,1568,1976)):pose(marim(f,1.2),c['TOUT']+i*.07,.2)
for i,f in enumerate((523,659,784,1047)):pose(marim(f,1.),c['FIN']-1.1+i*.05,.16)
t=np.arange(N)/SR
for f in(130.8,196):x+=(np.sin(2*np.pi*f*t))[:,None]*.01
x=np.tanh(x*1.6);x*=.82/abs(x).max();x[-9000:]*=np.linspace(1,0,9000)[:,None]
w=wave.open('son.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
