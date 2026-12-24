import json,numpy as np,subprocess,wave
ST=[27.45,28.0,28.5,28.95,29.35,33.85,34.15,34.45,34.75];CHK=[29.95,31.4,32.32];TPT=[38.88,39.76,40.70,41.98,43.7,44.1,44.5,44.9]
WP=json.load(open('warp.json'))
inv=lambda t:float(np.interp(t,[b for a,b in WP],[a for a,b in WP])) if t<WP[-1][1] else WP[-1][0]+t-WP[-1][1]
LN=json.load(open('lignes2.json'));TPT[:4]=[float(np.interp(LN[14][i][1],[a for a,b in WP],[b for a,b in WP])) for i in(1,3,5,10)]
sr=48000;tot=json.load(open('duree.json'))['total'];out=np.zeros(int(sr*tot));r=np.random.default_rng(1)
def add(t,x,g):
    i=int(inv(t)*sr);n=min(len(x),len(out)-i);out[i:i+n]+=x[:n]*g
def env(n,a,d):
    e=np.exp(-np.arange(n)/sr/d);k=int(a*sr);e[:k]*=np.linspace(0,1,k);e[-200:]*=np.linspace(1,0,200);return e
def T(s):return np.arange(int(s*sr))/sr
def thunk():t=T(.25);return (np.sin(2*np.pi*(120*t-120*t*t))*.9+r.normal(0,.25,len(t))*np.exp(-t/.012))*env(len(t),.002,.06)
def whoosh(d=.5):n=int(d*sr);x=np.convolve(r.normal(0,1,n),np.ones(40)/40,'same');return x*np.sin(np.linspace(0,np.pi,n))**2
def ding(f=1318):t=T(1.2);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t)+.25*np.sin(2*np.pi*f*2*t))*env(len(t),.003,.3)
def pop(f=1):t=T(.13);return np.sin(2*np.pi*f*(320*t+3000*t*t))*env(len(t),.002,.035)
for a in (.75,1.5,2.3):add(a,thunk(),.4)
for a in (3.2,5.45,8.02,12.3,14.9,25.5):add(a-.05,whoosh(.4),.10)
for a in (19.72,23.32,36.72,45.5,49.72):add(a,whoosh(.55),.22)
for a in (15.2,15.55,15.9,16.25):add(a,pop(.7),.14)
add(10.46,pop(1.5),.22);add(21.1,ding(1568),.09);add(24.72,ding(1760),.09)
for i,a in enumerate(ST):add(a,pop(1+i*.07),.26)
for a in CHK:add(a,pop(1.3),.16)
for a in TPT:add(a-.03,pop(1),.11)
for a in (46.95,47.85,48.75):add(a,whoosh(.35),.09)
add(35.56,thunk(),.3);add(35.58,ding(1318),.13);add(35.7,ding(1976),.09)
add(50.4,ding(1318),.08);add(51.02,pop(.9),.14);add(51.72,pop(1.1),.14)
# l'air de la pièce (-62 dB, à peine audible) : sans lui, le silence entre deux phrases est un trou noir et la fin des mots paraît coupée
from scipy.signal import butter,sosfiltfilt
q=np.cumsum(r.normal(0,1,len(out)));q=sosfiltfilt(butter(2,[120,6000],'band',fs=sr,output='sos'),q-np.linspace(q[0],q[-1],len(q)));q+=sosfiltfilt(butter(2,[400,6000],'band',fs=sr,output='sos'),r.normal(0,1,len(out)))*q.std()*1.2
q*=10**(-62/20)/q.std();b=int(.25*sr);q[:b]*=np.linspace(0,1,b);q[-b:]*=np.linspace(1,0,b);out+=q
w=wave.open('sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes());w.close()
subprocess.run(f'ffmpeg -loglevel error -y -i voice_entiere.wav -i sfx.wav -filter_complex "[0]loudnorm=I=-13.6:TP=-1.5,aresample=48000,apad=whole_dur={tot}[v];[v][1]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.88:level=0,atrim=0:{tot}[o]" -map "[o]" -ar 48000 -ac 2 mix.wav',shell=True,check=True)
