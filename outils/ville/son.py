# Son de l'épisode : voix + musique + bruitages. Musique et bruitages fabriqués ici (droits à nous).
import json,wave,sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
import soundfile as sf
SR=48000;TP=json.load(open('temps.json'));PL=json.load(open('plans.json'));FIN=TP['fin'];N=int(FIN*SR);fx=np.zeros((N,2));mu=np.zeros((N,2));rv=np.zeros((N,2));vx=np.zeros(N);rg=np.random.default_rng(7)
X=lambda k:TP['L'][k]['t'];E=lambda k:X(k)+TP['L'][k]['d'];cst=lambda k,q:next((c[0] for c in TP['C'] if q in c[2] and X(k)-.05<=c[0]<=E(k)+.1),X(k))
T=lambda d:np.arange(int(d*SR))/SR
n=lambda m:440*2**((m-69)/12)
def pose(b,s,t,g=1,pan=0,rev=0):
    i=int(t*SR)
    if i<0:s=s[-i:];i=0
    s=s[:max(0,N-i)].copy();k=min(len(s),400)
    if not k:return
    s[-k:]*=np.linspace(1,0,k);l=s*g*(1-max(0,pan));r=s*g*(1+min(0,pan));b[i:i+len(s),0]+=l;b[i:i+len(s),1]+=r
    if rev:rv[i:i+len(s),0]+=l*rev;rv[i:i+len(s),1]+=r*rev
def bruit(d,a,b,q=.35):
    x=rg.standard_normal(int(d*SR));o=np.zeros_like(x);m=8
    for j in range(m):
        c=a*(b/a)**(j/(m-1));f=sosfilt(butter(2,[c*(1-q),min(c*(1+q),SR*.45)],'band',fs=SR,output='sos'),x);o+=f*np.exp(-((np.arange(len(x))/len(x)-j/(m-1))*m)**2)
    return o/abs(o).max()
def bande(x,a,b):y=sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x);return y/abs(y).max()
def memo(f):
    M={}
    def g(*a):
        if a not in M:M[a]=f(*a)
        return M[a]
    return g
@memo
def marim(f,d=.8):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.minimum(1,t/.002)
@memo
def pizz(f,d=.45):t=T(d);return sum(np.sin(2*np.pi*f*k*t)/k**1.6*np.exp(-t*(7+3*k)) for k in range(1,6))*np.minimum(1,t/.003)
@memo
def piano(f,d=2.6):   # feutré
    t=T(d);return sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t)*(.9**k)/k**1.25*np.exp(-t*(1.1+f/700+.55*k)) for k in range(1,9))*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.25)
@memo
def corde(f,d=2.4):   # nappe de violons
    t=T(d);o=sum(sum(np.sin(2*np.pi*f*(1+e)*k*t+k*j)/k**1.35 for k in range(1,9)) for j,e in enumerate((-.0035,.0004,.004)));return o/9*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.45)
toc=lambda f,d=.14:(lambda t:np.sin(2*np.pi*f*(1+1.2*np.exp(-t*90))*t)*np.exp(-t*30))(T(d))
def pop(f,d=.09):t=T(d);return np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*34)*np.minimum(1,t/.002)
def piece(f,d=.35):t=T(d);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r,a,q in((1,1,16),(2.76,.6,20),(5.4,.35,28)))*np.minimum(1,t/.001)
def glisse(a,b,d,q=6):t=T(d);u=t/d;return np.sin(2*np.pi*np.cumsum(a*(b/a)**u)/SR)*np.exp(-t*q)*np.minimum(1,t/.004)
def trompette(notes,g0=.2):
    o=[]
    for m,d,vib in notes:
        t=T(d);f=n(m)*(1+vib*.022*np.sin(2*np.pi*6.2*t)*np.minimum(1,t/.18))*(1-.05*vib*np.maximum(0,t-d*.55)/d);ph=2*np.pi*np.cumsum(f)/SR
        w=.95-.75*np.sin(np.pi*np.minimum(1,t/(d*.62)))**1.2;s=sum(np.sin(k*ph)/k**.5*np.exp(-k*w*.55) for k in range(1,14));o.append(s*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05))
    x=np.concatenate(o);return x/abs(x).max()*g0
def souffle(t,d=.36,a=350,b=3000,g=.13,pan=0):pose(fx,bruit(d,a,b),t,g,pan)
def boum(t,g=.8,f=62):u=T(.7);pose(fx,np.sin(2*np.pi*f*(1+1.6*np.exp(-u*28))*u)*np.exp(-u*7),t,g);pose(fx,bruit(.12,1800,400)*np.exp(-T(.12)*30),t,g*.35)
def tac(t,g=.5,f=105):pose(fx,toc(f,.2),t,g);pose(fx,bruit(.05,2200,900)*np.exp(-T(.05)*60),t,g*.3)
def caisse(t,g=.3,pan=.2,rev=0):   # « ding » d'argent dépensé
    pose(fx,piece(1980),t,g*.5,pan,rev);pose(fx,piece(2640,.5),t+.055,g*.62,pan,rev)
def pas(t,g=.12,f=96,pan=0):pose(fx,toc(f,.1),t,g,pan);pose(fx,bruit(.04,900,500)*np.exp(-T(.04)*80),t,g*.4,pan)
def foule(t,d,g=.2,hi=1):   # clameur : bandes de bruit qui respirent
    u=T(d);o=np.zeros(len(u))
    for a,b in((280,620),(620,1200),(1100,2300)):o+=bande(rg.standard_normal(len(u)),a,b)*(.7+.3*np.sin(2*np.pi*rg.uniform(.7,2.3)*u+rg.uniform(0,6)))
    pose(fx,o/3*np.minimum(1,u/.10)*np.minimum(1,(d-u)/(d*.45)),t,g)
P=PL+[FIN]
# ---------- voix
for k,v in TP['L'].items():
    x,s=sf.read(f'vo/{k}.wav');x=resample_poly(x,SR,s);i=int(v['t']*SR);x=x[:N-i];vx[i:i+len(x)]+=x*{'r1':.8,'c1':.95,'v1':1.05}.get(k,1)
vx=sosfilt(butter(2,85,'high',fs=SR,output='sos'),vx);pr=sosfilt(butter(1,[2600,6500],'band',fs=SR,output='sos'),vx);vx=vx+.28*pr
i=int(X('v1')*SR);j=int((E('v1')+.6)*SR);ir=rg.standard_normal(int(.7*SR))*np.exp(-T(.7)*7);v=vx[i:j].copy();vx[i:j]+=fftconvolve(v,ir)[:j-i]*.018   # la voix du méchant résonne
# ---------- bruitages, plan par plan
souffle(0,.3,500,2400,.10);tac(.10,.6,90)
for i in range(9):pas(.12+i*.27,.06,98+6*(i%2),(-.5,.5)[i%2])
souffle(P[1]-.12);caisse(X('h1')+.32,.42);pose(fx,glisse(700,1700,.3,5),X('h1')+.34,.07,.2)
souffle(P[2]-.12);pose(fx,pop(420,.12),X('n2')+.75,.3)
souffle(P[3]-.12)
for i in range(12):caisse(X('n3')+.55+i*(E('r1')-X('n3')-.5)/12,.17,(-.4,.4)[i%2])
souffle(P[4]-.12);z=cst('n4','ruin')
for i in range(16):pose(fx,toc(1250-i*45,.04),z+i*.036,.16,.1)
boum(z+.05,.45);tac(P[4]+.05,.4)
souffle(P[5]-.12);foule(X('c1')-.05,2.7,.42);foule(P[5],X('c1')-P[5],.05)
t=T(.5);pose(fx,np.sin(2*np.pi*(2850+90*np.sign(np.sin(2*np.pi*32*t)))*t)*np.minimum(1,t/.02)*np.minimum(1,(.5-t)/.1),X('c1')+.05,.05,-.4)
for i in range(5):pose(fx,bruit(.12,900,3000)*np.exp(-T(.12)*28),X('c1')+.02+i*.09,.14,rg.uniform(-.6,.6))
caisse(X('c1')+.35,.3)
souffle(P[6]-.12);z=cst('n6','reste')
for i in range(4):pose(fx,piece((1320,1480,1660,1980)[i],.5),z+i*.10+.04,.2,(-.3,-.1,.1,.3)[i])
pose(fx,pop(500,.12),cst('n6','4 mots'),.3)
z=P[7];souffle(z-.1,.2)
for i in range(26):pose(fx,piece(rg.uniform(2600,6200),.25),z+.02+abs(rg.normal(0,.13)),.07,rg.uniform(-.2,.8))
pose(fx,bruit(.22,4200,2500)*np.exp(-T(.22)*18),z+.01,.3,.4)
for i,a in enumerate((.42,.74,.98,1.15,1.27)):pose(fx,toc(150,.12),z+a,.3*.72**i,.4)
for i in range(5):caisse(E('p1')-.25+i*.05,.16,.3)
z=P[8]
for i in range(4):souffle(z+.22+i*.13,.16,900,2600,.13,(-.6,.6,-.3,.3)[i])
tac(z+.85,.6);pose(fx,trompette([(52,.5,0)],.10),z+.85,1)
z=cst('n9',"C'est pas");y=cst('n9',"c'est K")
for i,a in enumerate((z+.02,z+.24,z+.44,y+.02,y+.28)):pose(fx,pop(430+60*i,.1),a,.34);tac(a,.22)
z=X('n10')
for i in range(4):pose(fx,marim(n(72+(0,2,4,5)[i]),.4),z+.12+i*.13,.22)
z=cst('n10','manquait');t=T(.42)
for f in(98,147):pose(fx,np.sign(np.sin(2*np.pi*f*t))*np.minimum(1,(.42-t)/.06),z,.075)
souffle(P[11]-.1);pose(fx,(lambda y:y*np.minimum(1,(len(y)-np.arange(len(y)))/(.42*SR)))(trompette([(55,.20,0),(54,.20,0),(53,.20,0),(52,.95,1)],.18)),cst('n10','puni')-.62,1)
z=X('n11')+.25
for i,m in enumerate((79,84,88,91)):pose(fx,marim(n(m),1.4),z+i*.05,.24,0,.3)
souffle(P[13]-.1);z=P[13]
for i in range(11):pose(fx,bruit(.055,2600+500*(i%3),1900)*np.exp(-T(.055)*26),z+.05+i*.062,.15,.1)
caisse(cst('n11','gratuit'),.34,.3)
souffle(P[14]-.12);z=X('n12')+.75
for i in range(2):pose(fx,piece(1760+240*i,.5),z+.35+i*.12,.26,-.1)
z=cst('n12','et tu parles');pose(fx,pop(360,.13),z+.02,.36);tac(z+.03,.4,130);[pas(z+.1+i*.349,.12,110) for i in range(4)]
z=P[15];foule(z-.05,2.9,.20);souffle(z-.1)
for i in range(30):pose(fx,piece(1400+34*i,.18),z+.2+i*.075,.075,rg.uniform(-.6,.6))
# Monsieur Virgule
z=P[16];boum(z,.9,48);t=T(3.2);pose(fx,bande(rg.standard_normal(len(t)),40,160)*np.minimum(1,t/.3)*np.minimum(1,(3.2-t)/1),z,.20)
z=X('v1');boum(z+.02,1.0,55);caisse(z+.55,.22);pose(fx,bruit(.5,300,2600),z-.42,.15)
z=P[18]
for i in range(16):
    a=z+.02+abs(rg.normal(0,.12))+(0 if i<8 else rg.uniform(0,.3));pose(fx,toc(rg.uniform(160,520),.09),a,.30,rg.uniform(-.7,.7));pose(fx,bruit(.06,rg.uniform(1200,3200),700)*np.exp(-T(.06)*45),a,.25,rg.uniform(-.7,.7))
boum(z+.04,.8,70);[pas(z+.75+i*.45,.16*.86**i,70,.4) for i in range(5)]
z=cst('n15','laissé')
for i in range(4):
    for j,(a,g) in enumerate(((.537,.24),(.78,.12),(.95,.06))):pose(fx,piece((1980,1760,1660,1480)[i],.4),z+i*.12+a,g,(-.4,-.15,.15,.4)[i],.35)
# le soir
z=P[19];t=T(P[28-1]-z);cri=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*17*t)>0)*(np.sin(2*np.pi*.85*t)>.35);cri=np.convolve(cri,np.ones(60)/60,'same');fo=np.ones(len(t));k=int((X('i1')-.7-z)*SR);fo[k:]=.35;pose(fx,cri*fo*np.minimum(1,t/.5)*np.minimum(1,(t[-1]-t)/2),z,.045,.35)
t=T(.7);pose(fx,np.sin(2*np.pi*np.cumsum(240+120*t+35*np.sin(2*np.pi*13*t))/SR)*bande(rg.standard_normal(len(t)),200,900)*np.minimum(1,t/.1)*np.minimum(1,(.7-t)/.2),z+.05,.25,.5);tac(z+.72,.35,85)
for i in range(4):pas(z+.75+i*.34,.10,84,.35-.08*i)
z=X('n18')+.35
for i in range(4):pose(fx,toc(330,.05),z+i*.36+.29,.26,(-.25,-.08,.08,.25)[i]);pose(fx,piece((1480,1660,1760,1980)[i],.6),z+i*.36+.29,.20,(-.25,-.08,.08,.25)[i],.4)
for i,q in enumerate(("Je","t'aime",'fort','maman')):pose(fx,piece((1980,1760,1480,1320)[i],.9),cst('i1',q)+.03,.17,(-.3,-.1,.1,.3)[i],1.1);pose(fx,glisse(900,2100,.45,5),cst('i1',q)+.03,.035,(-.3,-.1,.1,.3)[i],.6)
# la boîte
z=P[24];t=T(.5);pose(fx,np.sin(2*np.pi*np.cumsum(180+160*t+28*np.sin(2*np.pi*11*t))/SR)*np.exp(-((t-.25)/.16)**2),z+.32,.10,-.2)
for i in range(34):pose(fx,marim(rg.uniform(2400,5200),.5),z+.45+abs(rg.normal(0,.5)),.035,rg.uniform(-.8,.8),.5)
z=X('n20')
for i in range(42):pose(fx,piece(rg.uniform(1500,3300),.3),z+.02+1.2*(i/42)**1.5,.07,rg.uniform(-.7,.7),.2)
pose(fx,pop(500,.12),z+1.45,.22)
z=X('n21');d=E('n22')-z
for i in range(30):pose(fx,piece(rg.uniform(1500,2700),.3),z+.1+d*i/30,.035,rg.uniform(-.7,.7),.5)
# le matin
z=P[27]
for i in range(9):
    a=z+.15+i*.55+rg.uniform(0,.25);f=rg.uniform(2700,3900);p=rg.uniform(-.8,.8)
    for j in range(rg.integers(2,5)):t=T(.085);pose(fx,np.sin(2*np.pi*np.cumsum(f*(1+.22*np.sin(np.pi*t/.085)*(1 if j%2 else -1)))/SR)*np.sin(np.pi*t/.085)**2,a+j*.105,.045,p,.3)
pose(fx,pop(330,.14),cst('n23','0 €'),.34)
z=P[28]
for a in(.35,.60,1.25,1.50):pose(fx,toc(58,.22),z+a,.5)
pose(fx,pop(520,.12),z+.36,.2)
souffle(P[29]-.12);z=cst('n25','4 mots')
for i in range(4):pose(fx,pop(430+70*i,.1),z+i*.12+.02,.32,(-.3,-.1,.1,.3)[i])
pose(fx,pop(380,.13),cst('n25','tu dirais')+.27,.3)
# ---------- musique
def theme(a,z,b,tr=0,g=1,clap=False,plein=False):   # petit air malin, pas à pas
    PR=[(48,64,67,72),(45,60,64,69),(53,60,65,69),(55,62,67,71)];M=[76,0,79,0,76,74,72,0,69,0,72,74,76,0,0,0,77,0,76,0,74,72,69,0,71,0,74,0,79,0,0,0];i=0
    while a+i*b<z-.05:
        t=a+i*b;c=PR[(i//8)%4]
        if i%4==0:pose(mu,pizz(n(c[0]-12+tr),.6),t,.32*g)
        if i%4==2:pose(mu,pizz(n(c[0]-5+tr),.4),t,.20*g)
        if i%2:[pose(mu,pizz(n(m+tr),.3),t+.006*j,.075*g,.3) for j,m in enumerate(c[1:])]
        m=M[i%32]
        if m:pose(mu,marim(n(m+tr),.5),t,.13*g,-.15);plein and pose(mu,marim(n(m+tr+12),.4),t,.05*g,.25)
        if clap and i%4==2:[pose(mu,bruit(.06,1500,2300)*np.exp(-T(.06)*50),t+e,.13*g,p) for e,p in((0,-.3),(.012,.3))]
        if plein and i%4==0:pose(mu,toc(70,.16),t,.40*g)
        pose(mu,bruit(.03,6500,8500)*np.exp(-T(.03)*110),t,.028*g,.4);i+=1
theme(.10,X('c1')-.1,.255);theme(P[6],P[11]-.45,.255)
theme(X('n11')+.35,P[15]-.1,.235,2,1.0,True);theme(P[15],P[16]-.05,.215,4,1.15,True,True)
b=.29;z=P[16]+.25;i=0      # pas du méchant
while z+i*b<X('v1')-.45:
    m=(33,0,33,36,0,35,33,0)[i%8]
    if m:pose(mu,trompette([(m+12,.17,0)],.17),z+i*b);pose(mu,pizz(n(m),.6),z+i*b,.42)
    if i%4==0:pose(mu,corde(n(57),1.3),z+i*b,.10,.3);pose(mu,corde(n(60),1.3),z+i*b,.08,-.3);pose(mu,corde(n(63),1.3),z+i*b,.07)
    i+=1
def ballade(a,z,b,suite,g=1,cordes=0,bas=1):
    i=0
    while a+i*b*8<z-.2:
        c=suite[i%len(suite)];t=a+i*b*8
        if bas:pose(mu,piano(n(c[0]),3.4),t,.30*g,-.1,.35)
        for j,k in enumerate((1,2,3,2,4,2,3,2)):
            if j and t+j*b<z and k<len(c):pose(mu,piano(n(c[k]),2.2),t+j*b,.125*g,(-.25,.25)[j%2],.45)
        if cordes:[pose(mu,corde(n(m),b*8+.5),t-.1,.075*cordes,p,.35) for m,p in zip(c[1:4],(-.4,0,.4))]
        i+=1
AM=[(45,57,60,64,69),(41,57,60,65,69),(48,55,60,64,67),(43,55,59,62,67)]
ballade(P[19]+.15,X('i1')-.75,.36,AM,.95)
[pose(mu,corde(n(m),E('i1')-X('i1')+1.8),X('i1')-.55,.05,p,.6) for m,p in((57,-.3),(64,.3))]
for i,(m,a) in enumerate(((69,.0),(67,.5),(64,1.0),(60,1.6))):pose(mu,piano(n(m),2.6),P[23]+.15+a,.26,0,.6)
pose(mu,piano(n(41),3.2),P[23]+.15,.24,0,.4)
z=P[24]+.40;MA=[(41,57,60,65,69),(48,55,64,67,72),(43,59,62,67,74),(45,57,64,69,72)]
ballade(z,P[27]-.35,.27,MA,1.0,1.25);k=0
for a,m in zip(np.arange(0,P[27]-.6-z,.54),(72,0,76,77,79,0,76,72,74,0,79,77,76,74,72,0,69,72,76,79)):
    if m:pose(mu,piano(n(m+0),2.0),z+a,.19,.1,.5)
z=P[27]+.1;ballade(z,P[29]-.2,.36,[(48,60,64,67,72),(41,57,60,65,69),(48,60,64,67,72)],.85,.9)
theme(P[29]+.05,FIN-.55,.255,0,.8);[pose(mu,marim(n(m),1.2),FIN-.62+j*.03,.16) for j,m in enumerate((67,71,74,77))]
# ---------- mélange : la musique s'efface quand on parle
ir=np.stack([rg.standard_normal(int(1.7*SR))*np.exp(-T(1.7)*3.4) for _ in 'gd'],1);ir=sosfilt(butter(2,[250,5200],'band',fs=SR,output='sos'),ir,axis=0);rv=np.stack([fftconvolve(rv[:,c],ir[:,c])[:N] for c in(0,1)],1);rv*=.02
e=np.sqrt(np.convolve(vx**2,np.ones(2400)/2400,'same'));e=np.minimum(1,e/.07);w=int(.16*SR);e=np.convolve(e,np.ones(w)/w,'same');duck=1-.60*e;duck2=1-.35*e
G=dict(v=1.0,m=.92,f=.85)
if '-solo' in sys.argv:sf.write('fond.wav',np.clip((mu*G['m']*duck[:,None]+fx*G['f']*duck2[:,None]+rv*.5),-1,1),SR)
m=vx[:,None]*G['v']*1.9+mu*G['m']*duck[:,None]+fx*G['f']*duck2[:,None]+rv*.5
m=np.tanh(m*1.05);f=int(.30*SR);m[-f:]*=np.linspace(1,0,f)[:,None];m*=.89/abs(m).max();sf.write('son.wav',m,SR)
dB=lambda a:round(20*np.log10(np.sqrt((a**2).mean())+1e-9),1);q=e>.5
print('voix',dB(vx[q]*1.9),'dB | musique sous la voix',dB((mu*G['m']*duck[:,None])[q]),'| bruitages',dB((fx*G['f']*duck2[:,None])[q]),'| musique seule',dB((mu*G['m'])[~q]))
