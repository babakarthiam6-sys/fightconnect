# Choix des prises, coupe des silences, même volume partout → vo/{id}.wav
import json,os,sys,subprocess,numpy as np,soundfile as sf
from texte import L
SR=24000
def lit(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
PRISE=json.load(open('prises.json')) if os.path.exists('prises.json') else {}
os.makedirs('vo_ancien',exist_ok=True)
def fondu(y,a=.008,b=.05):
    n=int(a*SR);m=int(b*SR);y=y.copy();y[:n]*=np.linspace(0,1,n);y[-m:]*=np.linspace(1,0,m);return y
def rogne(x,av=.03,ap=.10,s=.02):
    n=240;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);on=np.where(e>s*e.max())[0];return x[max(0,on[0]*n-int(av*SR)):min(len(x),(on[-1]+1)*n+int(ap*SR))]
for k,q,tx,av,_ in L:
    o=PRISE.get(k,{});f=o.get('f') or (f'vq/refA/{k}.wav' if q in 'NI' else None);x=lit(f)
    if 'de' in o or 'a' in o:x=x[int(o.get('de',0)*SR):int(o.get('a',99)*SR)]
    x=rogne(x,s=o.get('s',.02));x=fondu(x,b=o.get('fin',.05))
    if 'pauses' in o:   # [[instant de coupe, silence ajouté]…]
        P=[];d=0
        for c,s in o['pauses']:c=int(c*SR);P+=[fondu(x[d:c],.004,.02),np.zeros(int(s*SR),np.float32)];d=c
        x=np.concatenate(P+[fondu(x[d:],.004,.05)])
    if 'v' in o:   # vitesse (sans changer la hauteur)
        sf.write('/tmp/_v.wav',x,SR);x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/_v.wav','-af',f"atempo={o['v']}",'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    r=np.sqrt((x[np.abs(x)>.02*np.abs(x).max()]**2).mean());x=x*(o.get('g',.12)/r);p=np.abs(x).max()
    if p>.95:x=np.tanh(x/.95*1.0)*.95/np.tanh(p/.95) if p<1.6 else x*.95/p
    sf.write(f'vo/{k}.wav',x,SR);print(k.ljust(4),round(len(x)/SR,2),'s  crête',round(float(np.abs(x).max()),2),f)
