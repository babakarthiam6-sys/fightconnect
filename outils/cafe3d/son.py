import numpy as np,json,wave
SR=44100;c=json.load(open('cale.json'));N=int(16*SR);x=np.zeros((N,2));rg=np.random.default_rng(3)
def pose(s,t,g=1,pan=0):
    i=int(t*SR)
    if i<0 or i>=N:return
    s=s.copy();k=min(len(s),400);s[-k:]*=np.linspace(1,0,k);s=s[:N-i]*g;x[i:i+len(s),0]+=s*(1-max(0,pan));x[i:i+len(s),1]+=s*(1+min(0,pan))
def T(d):return np.arange(int(d*SR))/SR
def bois(f,d=.09):t=T(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*55)
def marim(f,d=.7):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))
def souffle(d,a,b):
    t=T(d);n=rg.standard_normal(len(t));o=np.zeros_like(n);y=z=0
    fc=a*(b/a)**(t/d);k=1-np.exp(-2*np.pi*fc/SR)
    for i in range(len(n)):
        y+=k[i]*(n[i]-y);z+=k[i]*.35*(y-z);o[i]=y-z
    return o*np.sin(np.pi*t/d)**1.5
st=np.array(c['starts'])+.46;st=st[(st>.02)&(st<5.3)]
der=0
for s in st:   # un « toc » par paquet de cubes, de plus en plus aigu
    if s-der<.045:continue
    der=s;pose(bois(330*2**(s/5*1.25)*rg.choice([1,1.122,1.26,1.498])),s,.13,rg.uniform(-.5,.5))
for i,f in enumerate([523,659,784,1047]):pose(marim(f,1.2),4.7+i*.07,.2)      # le café s'allume
pose(souffle(.7,300,3500),5.3,1.1)
g=[523,587,659,784,880,1047,1175,1319,1568]
for i,s in enumerate(c['tamp']):
    t=T(.16);pose(np.sin(2*np.pi*(150*np.exp(-t*18)+55)*t)*np.exp(-t*22),s,.55);pose(rg.standard_normal(900)*np.exp(-np.arange(900)/140),s,.12);pose(marim(g[i]),s+.01,.3)
pose(souffle(.5,400,6000),c['TCAD']-.4,1.0)
for i,f in enumerate([784,988,1175,1568,1976]):pose(marim(f,1.6),c['TCAD']+.1+i*.075,.3)
for k in range(26):pose(marim(rg.uniform(2400,5200),.3),c['TCAD']+.35+rg.uniform(0,1.2),.035,rg.uniform(-.8,.8))
pose(souffle(.8,2500,250),c['FIN']-.55,1.0)
for f in (262,330,392,523):pose(marim(f,2.2),c['FIN']+.3,.2)
for i in range(5):pose(bois(900*2**(i/6)),c['FIN']+.55+i*.1,.2)
pose(marim(1047,1.4),c['FIN']+1.0,.25)
# air léger + nappe chaude très basse : jamais de trou de silence
t=np.arange(N)/SR;b=np.cumsum(rg.standard_normal((N,2)),0);b-=np.stack([np.convolve(b[:,j],np.ones(2001)/2001,'same') for j in(0,1)],1);x+=b/abs(b).max()*.012
for f in(130.8,196,261.6):x+=(np.sin(2*np.pi*f*t)*(.6+.4*np.sin(t*.8+f)))[:,None]*.016*np.minimum(1,t/.4)[:,None]
x=np.tanh(x*1.5);x*=.8/abs(x).max();x[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]
w=wave.open('son.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
