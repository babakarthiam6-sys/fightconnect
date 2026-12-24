# Voix + bruitages + petite musique, tout fabriqué ici (droits à nous)
import re,json,wave,numpy as np
SR=48000;FIN=30.1;N=int(FIN*SR);fx=np.zeros((N,2));mu=np.zeros((N,2));vo=np.zeros(N);rg=np.random.default_rng(3)
src=open('jeu.py').read();REP=eval(re.search(r'REP=(\{.*?\})',src).group(1));STAMPS=eval(re.search(r'STAMPS=(.*)',src).group(1));CUT=eval(re.search(r'CUT=(\[.*?\])',src).group(1));C=dict(zip(eval(re.search(r'ORD=(\[.*?\])',src).group(1)),CUT));cD,cE,cF,cG,cH,cI=[C[k] for k in 'DEFGHI']
def T(d):return np.arange(int(d*SR))/SR
def pose(b,s,t,g=1,pan=0):
    i=int(t*SR);s=s[:max(0,N-i)].copy();k=min(len(s),400)
    if not k:return
    s[-k:]*=np.linspace(1,0,k);b[i:i+len(s),0]+=s*g*(1-max(0,pan));b[i:i+len(s),1]+=s*g*(1+min(0,pan))
def bruit(d,a,b,q=.35):
    from scipy.signal import butter,sosfilt
    n=rg.standard_normal(int(d*SR));o=np.zeros_like(n);m=8
    for j in range(m):
        c=a*(b/a)**(j/(m-1));f=sosfilt(butter(2,[c*(1-q),min(c*(1+q),SR*.45)],'band',fs=SR,output='sos'),n);o+=f*np.exp(-((np.arange(len(n))/len(n)-j/(m-1))*m)**2)
    return o/abs(o).max()
def marim(f,d=.8):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.minimum(1,t/.002)
def pizz(f,d=.45):t=T(d);return sum(np.sin(2*np.pi*f*k*t)/k**1.6*np.exp(-t*(7+3*k)) for k in range(1,6))*np.minimum(1,t/.003)
def toc(f,d=.14):t=T(d);return np.sin(2*np.pi*f*(1+1.2*np.exp(-t*90))*t)*np.exp(-t*30)
def nappe(f,d):t=T(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2*t+.3)+.3*np.sin(2*np.pi*f*1.003*t))*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.45)
n=lambda m:440*2**((m-69)/12)
# A papiers + fouille
for i in range(9):pose(fx,bruit(.13,1800,4500)*np.exp(-T(.13)*18),.02+i*.2,.10,rg.uniform(-.6,.6))
# pas + clochette de porte
for i in range(6):pose(fx,toc(95,.12)+.15*bruit(.12,900,500)[:len(T(.12))],cD+.05+i*.37,.32*(1-i*.1),-.3)
for f,g in((2093,.10),(2637,.08),(3136,.05)):pose(fx,marim(f,1.4),cD+2.5,g,-.4)
# transition + panneau posé
pose(fx,bruit(.45,400,3500),cE-.22,.16)
pose(fx,toc(120,.2),cE+.52,.8);pose(fx,bruit(.06,2500,1200)*np.exp(-T(.06)*60),cE+.52,.3)
# scan
for a,f in((cF+.38,1175),(cF+.50,1568)):pose(fx,np.sin(2*np.pi*f*T(.11))*np.minimum(1,(.11-T(.11))/.03)*np.minimum(1,T(.11)/.004),a,.13)
# tampons
g=[60,62,64,67,69,72,74,76,79]
for i,s in enumerate(STAMPS[:9]):pose(fx,toc(170,.12),s,.45);pose(fx,marim(n(g[i]),.6),s,.24)
for i,m in enumerate((72,76,79,84,88)):pose(fx,marim(n(m),1.6),STAMPS[9]+i*.06,.27)
for i in range(26):pose(fx,marim(rg.uniform(2500,5200),.3),STAMPS[9]+.15+rg.uniform(0,1.2),.03,rg.uniform(-.8,.8))
pose(fx,bruit(.3,500,4000),cG-.15,.12);pose(fx,bruit(.35,3500,500),cH-.2,.11);pose(fx,toc(300,.1),cH+.35,.2)
for i,m in enumerate((79,84)):pose(fx,marim(n(m),1.2),cI+1.72+i*.12,.16)
# musique : curieuse → triste → joyeuse
b=60/112/1
for i in range(int(cD/b*2)):
    t=i*b/2;m=[57,64,60,64,56,64,59,64][i%8];pose(mu,pizz(n(m)),t,.15,(-.3 if i%2 else .3))
for t,ac in((cD,(57,60,64)),(cD+1.45,(53,57,60))):
    for m in ac:pose(mu,nappe(n(m),1.75),t,.05)
for i,m in enumerate((76,72,69,64)):pose(mu,marim(n(m),1.3),cD+.3+i*.62,.09)
PR=[(48,64,67,72),(45,60,64,69),(53,60,65,69),(55,62,67,71)];b=60/116;t0=cE+.52;i=0
while t0+i*b/2<FIN-1.5:
    t=t0+i*b/2;c=PR[(i//8)%4]
    if i%4==0:pose(mu,pizz(n(c[0]-(12 if c[0]>50 else 0)+0),.6),t,.30)
    if i%2:[pose(mu,pizz(n(m),.3),t,.065,.25) for m in c[1:]]
    if t>cG and i%2==0:pose(fx,bruit(.04,6000,8000)*np.exp(-T(.04)*90),t+b/4,.035,.4)
    if (i%8) in(0,3,6):pose(mu,marim(n(c[1+(i%3)]+12),.6),t,.085,-.3)
    i+=1
for m in(48,60,64,67,72):pose(mu,marim(n(m),1.8),FIN-1.45,.13)
# voix + musique qui baisse dessous
for k,t in REP.items():
    w=wave.open(f'voz/{k}.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;i=int(t*SR);vo[i:i+len(x)]+=x[:N-i]
e=np.convolve(np.abs(vo),np.ones(9600)/9600,'same');duck=1-.55*np.clip(e/.03,0,1)
a=np.cumsum(rg.standard_normal((N,2)),0);a-=np.stack([np.convolve(a[:,j],np.ones(2001)/2001,'same') for j in(0,1)],1);a=a/abs(a).max()*.012
x=vo[:,None]*1.0+mu*duck[:,None]*.85+fx*(1-.3*np.clip(e/.03,0,1))[:,None]*.8+a
x=np.tanh(x*1.05);x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];x*=.85/abs(x).max()
w=wave.open('son.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
