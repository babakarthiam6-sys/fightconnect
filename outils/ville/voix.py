# toutes les répliques : Supertonic (voix de synthèse, licence OpenRAIL : le dire à la publication) ; hauteur changée comme un disque (rend la voix plus jeune)
import sys,json,subprocess,numpy as np,soundfile as sf
from supertonic import TTS
from texte import L,V
m=TTS(auto_download=True);only=set(sys.argv[1].split(',')) if len(sys.argv)>1 else None
for k,q,tx,av,_ in L:
    if only and k not in only:continue
    nom,debit,h=V[q];w,d=m.synthesize(tx,voice_style=m.get_voice_style(voice_name=nom),lang='fr',total_steps=14,speed=debit/h);m.save_audio(w,f'vo/{k}.wav');x,sr=sf.read(f'vo/{k}.wav');x=x if x.ndim==1 else x[:,0]
    if h!=1:n=int(len(x)/h);x=np.interp(np.arange(n)*h,np.arange(len(x)),x)
    e=np.abs(x);on=np.where(e>.012*max(e.max(),.1))[0];a=max(0,on[0]-int(.03*sr));b=min(len(x),on[-1]+int(.10*sr));y=x[a:b].copy();n=int(.012*sr);y[:n]*=np.linspace(0,1,n);y[-n*3:]*=np.linspace(1,0,n*3);y*=.12/np.sqrt((y[np.abs(y)>.02]**2).mean());sf.write(f'vo/{k}.wav',np.clip(y,-.98,.98),sr);print(k,round(len(y)/sr,2),tx,flush=True)
