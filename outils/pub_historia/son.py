# Voix + bruitages + petite musique, tout fabriqué ici (droits à nous). Chaque bruit est posé sur un geste de jeu.py
import json,wave,numpy as np
from scipy.signal import butter,sosfilt
SR=48000;P=json.load(open('plan.json'));VO=json.load(open('voces.json'));FIN=P['FIN'];REP=P['REP'];ST=P['STAMPS'];SEPT=P['SEPT'];C=dict(zip(P['ORD'],P['CUT']));N=int(FIN*SR);fx=np.zeros((N,2));mu=np.zeros((N,2));vo=np.zeros(N);rg=np.random.default_rng(3)
B=lambda k,i,j=0:REP[k]+VO[k]['bouts'][i][j]
def T(d):return np.arange(int(d*SR))/SR
def pose(b,s,t,g=1,pan=0):
    i=int(t*SR)
    if i<0:s=s[-i:];i=0
    s=s[:max(0,N-i)].copy();k=min(len(s),400)
    if not k:return
    s[-k:]*=np.linspace(1,0,k);b[i:i+len(s),0]+=s*g*(1-max(0,pan));b[i:i+len(s),1]+=s*g*(1+min(0,pan))
def bruit(d,a,b,q=.35):
    n=rg.standard_normal(int(d*SR));o=np.zeros_like(n);m=8
    for j in range(m):c=a*(b/a)**(j/(m-1));f=sosfilt(butter(2,[c*(1-q),min(c*(1+q),SR*.45)],'band',fs=SR,output='sos'),n);o+=f*np.exp(-((np.arange(len(n))/len(n)-j/(m-1))*m)**2)
    return o/abs(o).max()
def marim(f,d=.8):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.minimum(1,t/.002)
def pizz(f,d=.45):t=T(d);return sum(np.sin(2*np.pi*f*k*t)/k**1.6*np.exp(-t*(7+3*k)) for k in range(1,6))*np.minimum(1,t/.003)
def toc(f,d=.14):t=T(d);return np.sin(2*np.pi*f*(1+1.2*np.exp(-t*90))*t)*np.exp(-t*30)
def nappe(f,d):t=T(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2*t+.3)+.3*np.sin(2*np.pi*f*1.003*t))*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.45)
def papier(d=.12,f=3000):return bruit(d,f,f*1.7)*np.exp(-T(d)*26)
def bip(f,d=.11):return np.sin(2*np.pi*f*T(d))*np.minimum(1,(d-T(d))/.03)*np.minimum(1,T(d)/.004)
def glis(a,b,d):t=T(d);return np.sin(2*np.pi*np.cumsum(a*(b/a)**(t/d))/SR)*np.sin(np.pi*t/d)**.7
n=lambda m:440*2**((m-69)/12)
def tapis(b,a,l,m,g):       # pluie de petites notes brillantes
    for i in range(m):pose(b,marim(rg.uniform(2500,5200),.3),a+rg.uniform(0,l),g,rg.uniform(-.8,.8))
# A : clochette, pas rapides, mains sur le comptoir, doigt levé
for f,g in((2093,.07),(2637,.05)):pose(fx,marim(f,1.2),0,g,-.4)
for i in range(3):pose(fx,toc(105,.10),.03+i*.10,.26,-.2)
pose(fx,toc(150,.12),.31,.42);pose(fx,toc(142,.12),.335,.34);pose(fx,marim(n(88),.7),B('l1',1)-.05,.12,.2)
# B : fouille dans le sac, objets qui volent, puis le vide
h=B('l2',2)-.05
i=0
while C['B']+.05+i*.17<h-.15:pose(fx,bruit(.13,1500,4200)*np.exp(-T(.13)*17),C['B']+.05+i*.17,.10,rg.uniform(-.5,.5));i+=1
for i,(x,f) in enumerate(((.18,1900),(.55,2900),(.95,3300),(1.30,3600),(1.62,700))):pose(fx,(marim(f,.35) if f>1000 else bruit(.12,600,900)),C['B']+x,.055,.3-.15*i)
pose(fx,bruit(.16,900,250),h-.16,.12);pose(mu,pizz(n(45),.8),h+.02,.26)
# C : épaules qui montent
pose(fx,bruit(.28,350,900),C['C']+.05,.05)
# D : elle baisse la tête
pose(fx,bruit(.35,700,260),C['D']+.12,.05)
# D2 : pas lourds, clochette
for i in range(4):pose(fx,toc(88,.13)+.15*bruit(.13,800,450)[:len(T(.13))],C['D2']+.06+i*.41,.30*(1-i*.14),-.25)
for f,g in((1976,.07),(2489,.05)):pose(fx,marim(f,1.4),C['D2']+1.15,g,-.4)
# E : cartes en main, puis elles tombent
for i in range(5):pose(fx,papier(.10,3400),C['E']+.10+i*.33,.06,rg.uniform(-.3,.3))
ch=B('p2',2)+.10
for i in range(9):pose(fx,papier(.09,2600)+.5*np.pad(toc(210,.06),(0,int(.09*SR)-int(.06*SR))),ch+i*.045+.40,.12,-.35+.09*i)
pose(fx,bruit(.40,3800,1500),ch,.08)
# F : il tape, il envoie
h=B('p3',1);i=0
while C['F']+.09+i*.37<h-.12:pose(fx,toc(1450,.04),C['F']+.09+i*.37,.12,.1);i+=1
for i,m in enumerate((72,79)):pose(fx,marim(n(m),.7),h+.45+i*.09,.13)
pose(fx,glis(420,1250,.42),C['G']-.40,.05)
# G : Sello sort du téléphone, atterrit
g0=C['G'];pose(fx,toc(330,.16),g0+.04,.50);pose(fx,bruit(.30,700,5200),g0+.02,.18);tapis(fx,g0+.05,.8,24,.035)
for i,m in enumerate((67,72,76,79,84)):pose(fx,marim(n(m),1.0),g0+.05+i*.055,.17)
pose(fx,toc(92,.2),g0+.39,.62);pose(fx,bruit(.08,1600,700)*np.exp(-T(.08)*45),g0+.39,.16)
# H : élan, panneau posé
im=B('s2',1)-.10;pose(fx,bruit(.24,500,2600),im-.30,.12);pose(fx,toc(120,.2),im,.78);pose(fx,bruit(.06,2500,1200)*np.exp(-T(.06)*60),im,.28);pose(fx,marim(n(84),.9),im+.16,.13)
# I : la carte apparaît sur le téléphone, puis les cartes en papier s'envolent
i0=C['I'];pose(fx,bip(1175,.09),i0+1.40,.10,.3);pose(fx,bip(1568,.12),i0+1.51,.10,.3);pose(fx,marim(n(79),.8),i0+1.62,.13,.3)
v=REP['s4']+.08;pose(fx,bruit(.45,900,3600),v-.10,.17,-.3)
for i in range(10):pose(fx,papier(.10,2800+90*i),v+.02+i*.055,.08*(1-i*.06),-.3-.05*i)
# J : le lendemain
pose(fx,bruit(.45,400,3500),C['J']-.22,.15)
for i,m in enumerate((76,79,84)):pose(fx,marim(n(m),.9),C['J']+.04+i*.09,.12)
# K : scan
for a,f in((.34,1175),(.46,1568)):pose(fx,bip(f),C['K']+a,.13)
# L : 3 ronds tombent, 7 restent, tampons, victoire
ch=SEPT-.62;pose(fx,bruit(.3,500,4000),C['L']-.15,.11)
for j in range(3):pose(fx,toc(620-120*j,.10),ch+j*.10+.02,.26);pose(fx,glis(900-120*j,300,.28),ch+j*.10+.03,.035)
pose(fx,marim(n(79),.9),ch+.42,.20);pose(fx,toc(300,.10),ch+.42,.25)
for i,s in enumerate(ST[:6]):pose(fx,toc(170,.12),s,.45);pose(fx,marim(n((60,64,67,72,76,79)[i]),.6),s,.24)
for i,m in enumerate((72,76,79,84,88)):pose(fx,marim(n(m),1.6),ST[6]+i*.06,.26)
tapis(fx,ST[6]+.12,1.2,26,.03)
# M : la fête (Paco applaudit)
m0=C['M'];pose(fx,bruit(.35,3500,500),m0-.2,.10);pose(fx,toc(300,.1),m0+.28,.18)
for i in range(1,7):
    a=m0+i*np.pi/11
    if a<C['N']-.05:pose(fx,bruit(.035,1500,2300)*np.exp(-T(.035)*95),a,.13,-.4)
# N : trois petits « clics » de choix, carte de fin
a1=B('s5',1)
for i in range(6):pose(fx,toc(900+90*i,.05),a1+.02+i*.20,.10,.2)
for i,m in enumerate((79,84)):pose(fx,marim(n(m),1.2),REP['s6']-.02+i*.12,.15)
# musique : curieuse → vide → triste → espoir → joyeuse
b=60/112;h=B('l2',2)-.05;i=0
while i*b/2<h-.1:pose(mu,pizz(n([57,64,60,64,56,64,59,64][i%8])),i*b/2,.14,(-.3 if i%2 else .3));i+=1
t=C['C']+.1;ac=[(57,60,64),(53,57,60),(50,53,57),(52,56,59)];j=0
while t<C['F']-.4:
    for m in ac[j%4]:pose(mu,nappe(n(m),2.35),t,.048)
    pose(mu,marim(n((76,72,69,64)[j%4]),1.4),t+.25,.07);t+=1.95;j+=1
for m in(55,59,62):pose(mu,nappe(n(m),C['G']-C['F']+.1),C['F'],.05)
for i in range(6):pose(mu,pizz(n(55+[0,4,7,12,16,19][i]),.35),C['F']+.25+i*.27,.06+.015*i,.2)
PR=[(48,64,67,72),(45,60,64,69),(53,60,65,69),(55,62,67,71)];b=60/116;t0=C['G']+.39;i=0
while t0+i*b/2<FIN-1.6:
    t=t0+i*b/2;c=PR[(i//8)%4]
    if i%4==0:pose(mu,pizz(n(c[0]-(12 if c[0]>50 else 0)),.6),t,.30)
    if i%2:[pose(mu,pizz(n(m),.3),t,.065,.25) for m in c[1:]]
    if t>C['J'] and i%2==0:pose(fx,bruit(.04,6000,8000)*np.exp(-T(.04)*90),t+b/4,.030,.4)
    if (i%8) in(0,3,6):pose(mu,marim(n(c[1+(i%3)]+12),.6),t,.085,-.3)
    i+=1
for m in(48,60,64,67,72):pose(mu,marim(n(m),1.8),FIN-1.5,.13)
for k,t in REP.items():
    w=wave.open(f'voz/{k}.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;i=int(t*SR);vo[i:i+len(x)]+=x[:N-i]
e=np.convolve(np.abs(vo),np.ones(9600)/9600,'same');duck=1-.72*np.clip(e/.03,0,1)
a=np.cumsum(rg.standard_normal((N,2)),0);a-=np.stack([np.convolve(a[:,j],np.ones(2001)/2001,'same') for j in(0,1)],1);a=a/abs(a).max()*.012
x=vo[:,None]*1.0+mu*duck[:,None]*.85+fx*(1-.45*np.clip(e/.03,0,1))[:,None]*.8+a
x=np.tanh(x*1.05);x[-int(.45*SR):]*=np.linspace(1,0,int(.45*SR))[:,None];x*=.85/abs(x).max()
q=sosfilt(butter(2,[120,6000],'band',fs=SR,output='sos'),rg.standard_normal((N,2)),axis=0);x=x+q*10**(-62/20)/q.std()          # l'air de la pièce : jamais de silence numérique entre deux phrases
w=wave.open('son.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());print('son.wav',FIN)
