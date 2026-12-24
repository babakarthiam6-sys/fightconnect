# Musique + bruitages de la pub sans voix, tout fabriqué ici (droits à nous)
import wave,numpy as np
from scipy.signal import butter,sosfilt
SR=48000;FIN=27.2;N=int(FIN*SR);fx=np.zeros((N,2));mu=np.zeros((N,2));rg=np.random.default_rng(5)
FAIL=[7.0,12.0,15.95];STAMP=[18.35,18.95,19.45,19.85,20.2,20.5,20.75,20.97,21.17,21.85]
T=lambda d:np.arange(int(d*SR))/SR
n=lambda m:440*2**((m-69)/12)
reel=lambda t:t if t<1 else 1+(t-1)/1.5 if t<2.35 else t-.45
def pose(b,s,t,g=1,pan=0):
    i=int(reel(t)*SR)
    if i<0:s=s[-i:];i=0
    s=s[:max(0,N-i)].copy();k=min(len(s),400)
    if not k:return
    s[-k:]*=np.linspace(1,0,k);b[i:i+len(s),0]+=s*g*(1-max(0,pan));b[i:i+len(s),1]+=s*g*(1+min(0,pan))
def bruit(d,a,b,q=.35):
    x=rg.standard_normal(int(d*SR));o=np.zeros_like(x);m=8
    for j in range(m):
        c=a*(b/a)**(j/(m-1));f=sosfilt(butter(2,[c*(1-q),min(c*(1+q),SR*.45)],'band',fs=SR,output='sos'),x);o+=f*np.exp(-((np.arange(len(x))/len(x)-j/(m-1))*m)**2)
    return o/abs(o).max()
marim=lambda f,d=.8:(lambda t:(np.sin(2*np.pi*f*t)*np.exp(-t*6)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.minimum(1,t/.002))(T(d))
pizz=lambda f,d=.45:(lambda t:sum(np.sin(2*np.pi*f*k*t)/k**1.6*np.exp(-t*(7+3*k)) for k in range(1,6))*np.minimum(1,t/.003))(T(d))
toc=lambda f,d=.14:(lambda t:np.sin(2*np.pi*f*(1+1.2*np.exp(-t*90))*t)*np.exp(-t*30))(T(d))
def pop(f,d=.09):t=T(d);return np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*34)*np.minimum(1,t/.002)
def piece(f):t=T(.35);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r,a,q in((1,1,16),(2.76,.6,20),(5.4,.35,28)))*np.minimum(1,t/.001)
def glisse(a,b,d,q=6):t=T(d);u=t/d;return np.sin(2*np.pi*np.cumsum(a*(b/a)**u)/SR)*np.exp(-t*q)*np.minimum(1,t/.004)
def trompette(notes,g0=.2):
    o=[]
    for m,d,vib in notes:
        t=T(d);f=n(m)*(1+vib*.022*np.sin(2*np.pi*6.2*t)*np.minimum(1,t/.18))*(1-.05*vib*np.maximum(0,t-d*.55)/d);ph=2*np.pi*np.cumsum(f)/SR
        w=.95-.75*np.sin(np.pi*np.minimum(1,t/(d*.62)))**1.2;s=sum(np.sin(k*ph)/k**.5*np.exp(-k*w*.55) for k in range(1,14))
        o.append(s*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05))
    x=np.concatenate(o);return x/abs(x).max()*g0
def souffle(t,d=.4,a=350,b=3200,g=.16):pose(fx,bruit(d,a,b),t,g)
def tampon(t,g=.75):pose(fx,toc(105,.22),t,g);pose(fx,bruit(.07,2200,900)*np.exp(-T(.07)*55),t,g*.35)
# 0 · étiquettes, pas des clients
for i,f in enumerate((420,520,640)):pose(fx,pop(f),.22+i*.14,.30,(-.2,0,.2)[i])
pose(fx,pop(300,.14),.72,.26)
for i in range(8):pose(fx,toc(92 if i%2 else 104,.1),.02+i*.17,.17,.5-i*.12)
# 1 · carton
souffle(2.33);tampon(3.1,.85);souffle(3.36,.36,700,2600,.10);souffle(4.42,.34,500,2200,.13)
pose(fx,toc(140,.18),4.78,.55);t=T(1.24)
eau=sosfilt(butter(2,[250,1500],'band',fs=SR,output='sos'),rg.standard_normal(len(t)));eau/=abs(eau).max()
moteur=np.sin(2*np.pi*52*t)+.5*np.sin(2*np.pi*104*t+1)
pose(fx,(moteur*.16+eau*.30*(.45+.55*np.sin(11*t)**2))*np.minimum(1,t/.12)*np.minimum(1,(1.24-t)/.12),4.8,.8,.35)
for a in(6.0,6.13):pose(fx,np.sin(2*np.pi*1760*T(.09))*np.minimum(1,(.09-T(.09))/.03),a,.10,.35)
pose(fx,bruit(.16,900,260)*np.exp(-T(.16)*16),6.22,.34,.2)
for a in(6.62,6.86,7.08):pose(fx,glisse(1500,2500,.07,30),a,.13,.25)
pose(fx,pop(330,.12),6.33,.26)
# 2 · appli
souffle(7.36);pose(fx,pop(400,.12),7.78,.26)
for i,a in enumerate((8.35,8.85,9.3,9.75,10.2)):
    pose(fx,marim(n(76+(0,2,4,5,7)[i]),.35),a,.17,(.5,.3,-.3,.5,-.3)[i]);pose(fx,pop(520+60*i),a,.24,(.5,.3,-.3,.5,-.3)[i])
for i in range(16):pose(fx,bruit(.022,3800,2600)*np.exp(-T(.022)*130),8.45+i*.115+rg.uniform(-.02,.02),.09,rg.uniform(-.1,.3))
a=8.7;d=.42;i=0
while a<11.0:pose(fx,toc((1250,980)[i%2],.05),a,.19,-.35);a+=d;d*=.93;i+=1
pose(fx,glisse(900,1500,.4,5)*(1+.6*np.sin(2*np.pi*31*T(.4))),10.5,.05,.1)
pose(fx,pop(260,.14),10.98,.26)
for i in range(9):pose(fx,toc(620-i*42,.09),11.34+i*.055,.17,rg.uniform(-.5,.5))
for i in range(4):pose(fx,toc(92,.1),11.42+i*.17,.17,.2+i*.18)
# 3 · remises
souffle(12.3)
for a,g in((12.75,.35),(13.1,.45),(13.75,.55)):
    for k in range(3):pose(fx,toc(760-120*k,.05),a+k*.05,g*.6,.1)
    pose(fx,bruit(.09,2600,1500)*np.exp(-T(.09)*40),a+.12,g*.6,.1)
for i in range(22):pose(fx,piece(rg.uniform(2300,3300)),12.95+i*.082+.5,.085,rg.uniform(-.2,.6))
for i in range(10):pose(fx,toc(96+8*(i%2),.09),13.0+i*.16,.15,(i%5)*.15-.1)
pose(fx,bruit(.3,2600,500)*np.exp(-T(.3)*7),14.7,.22,-.4)
t=T(.6);pose(fx,np.sin(2*np.pi*np.cumsum(170+90*np.sin(2*np.pi*9*t)*np.exp(-t*4))/SR)*np.exp(-t*5.5),14.9,.34,-.35)
pose(fx,glisse(300,210,.35,5)*(1+.5*np.sin(2*np.pi*23*T(.35))),14.78,.13,.2)
pose(fx,pop(330,.12),15.08,.26)
souffle(15.28,.3,1800,500,.10);pose(fx,toc(150,.3),15.62,.6,.15);[pose(fx,piece(f),15.62,.05,.15) for f in(620,910)]
# les trois ratés : croix qui tombe + trombone triste
for f,no in zip(FAIL,([(57,.19,0),(56,.19,0),(55,.55,1)],[(56,.19,0),(55,.19,0),(54,.55,1)],[(55,.17,0),(54,.17,0),(53,.17,0),(52,.62,1)])):tampon(f+.16,.8);pose(fx,trompette(no,.24),f+.24,1,0)
# 4 · le rideau : roulement puis cymbale
for i in range(30):a=16.18+i*.021;pose(fx,bruit(.05,1500,1100)*np.exp(-T(.05)*50),a,.05+.006*i,(-1)**i*.12)
t=T(1.6);cy=sosfilt(butter(3,5200,'high',fs=SR,output='sos'),rg.standard_normal(len(t)))*np.exp(-t*3.6);pose(fx,cy/abs(cy).max(),16.82,.15);tampon(16.82,.5)
pose(fx,pop(500,.1),17.02,.26,-.2)
for i in range(4):pose(fx,toc(100,.09),16.86+i*.13,.15,.4-i*.1)
for a,f in((17.78,1175),(17.93,1568)):pose(fx,np.sin(2*np.pi*f*T(.12))*np.minimum(1,(.12-T(.12))/.04)*np.minimum(1,T(.12)/.004),a,.15)
souffle(17.95,.3,600,3000,.10)
for i,s in enumerate(STAMP[:9]):pose(fx,toc(170,.12),s,.5);pose(fx,marim(n((60,62,64,67,69,72,74,76,79)[i]+12),.6),s,.24)
tampon(21.85,.9)
for i,m in enumerate((72,76,79,84,88)):pose(fx,marim(n(m),1.6),21.87+i*.06,.27)
for i in range(34):pose(fx,marim(rg.uniform(2600,5400),.3),21.95+rg.uniform(0,1.5),.028,rg.uniform(-.8,.8))
for a in(21.9,21.97,22.06):pose(fx,bruit(.12,900,3000)*np.exp(-T(.12)*28),a,.2,rg.uniform(-.6,.6))
souffle(23.62,.35);pose(fx,pop(360,.13),23.84,.34)
pose(fx,toc(900,.05),25.6,.42);pose(fx,toc(620,.06),25.68,.3);pose(fx,marim(n(84),1.2),25.66,.17);pose(fx,marim(n(88),1.2),25.76,.15)
# musique 1 : filou, à petits pas ; s'arrête net à chaque raté
b=.25;SEC=[(0,7.0,0),(7.75,12.0,1),(12.75,15.95,2)]
MEL=[69,0,72,0,71,0,69,68,69,0,76,0,75,76,0,0]
for a,z,tr in SEC:
    i=0
    while a+i*b<z-.05-(.45 if tr==0 else 0):
        t=a+i*b
        if tr==0 and t>1:t=1+(t-1)*1.5 if t<1.9 else t+.45
        bas=[45,45,52,52,44,44,52,52][(i//2)%8]+tr
        if i%2==0:pose(mu,pizz(n(bas),.5),t,.34,-.1)
        else:[pose(mu,pizz(n(m+tr),.22),t,.075,.3) for m in((57,60,64) if (i//8)%2==0 else (56,59,64))]
        m=MEL[i%16]
        if m:pose(mu,marim(n(m+tr),.4),t,.13,.15);pose(mu,pizz(n(m+tr+12),.25),t,.04,-.3)
        if i%4==2:pose(mu,bruit(.03,5200,7000)*np.exp(-T(.03)*110),t,.045,.4)
        i+=1
# musique 2 : grande ouverte, joyeuse
b=60/124/2;t0=16.84;i=0;PR=[(48,64,67,72),(55,62,67,71),(57,60,64,69),(53,60,65,69)]
M2=[79,0,76,79,0,84,0,83, 79,0,74,79,0,83,0,81, 76,0,72,76,0,81,0,79, 77,0,72,77,0,81,79,77]
while t0+i*b<26.3:
    t=t0+i*b;c=PR[(i//8)%4]
    if i%4==0:pose(mu,pizz(n(c[0]-12),.6),t,.36);pose(mu,toc(72,.16),t,.42)
    if i%4==2:pose(mu,pizz(n(c[0]-5),.4),t,.22);pose(mu,bruit(.07,1500,2300)*np.exp(-T(.07)*48),t,.17)
    if i%2:[pose(mu,pizz(n(m),.3),t+.006*j,.085,.3) for j,m in enumerate(c[1:])]
    m=M2[i%32]
    if m:pose(mu,marim(n(m),.5),t,.135,-.15)
    pose(mu,bruit(.03,6500,8500)*np.exp(-T(.03)*110),t,.035,.4);i+=1
for j,m in enumerate((48,60,64,67,72,76)):pose(mu,marim(n(m),1.4),26.35+j*.015,.2)
pose(mu,pizz(n(36),1.0),26.35,.4)
# les tampons et la musique 2 dans la même tonalité ; la musique baisse sous le trombone
env=np.ones(N)
for f in FAIL:i=int(reel(f)*SR);env[i:i+int(.75*SR)]=.0
env=np.convolve(env,np.ones(1200)/1200,'same')
x=mu*env[:,None]*.95+fx*.92
x=np.tanh(x*1.25);x[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None];x*=.86/abs(x).max()
w=wave.open('son.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
