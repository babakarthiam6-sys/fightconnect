import subprocess,numpy as np,soundfile as sf,json
from faster_whisper import WhisperModel
SR=48000;M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
def lis(f,sr=SR):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
net=lambda s:''.join(c for c in s.lower() if c.isalnum())
def mots(f):return [w for s in M.transcribe(lis(f,16000),language='es',word_timestamps=True,beam_size=3)[0] for w in s.words]
def morceau(f,a,b):
    W=mots(f);i=next(i for i,w in enumerate(W) if net(w.word).startswith(a));j=next(j for j in range(i,len(W)) if net(W[j].word).startswith(b))
    x=lis(f);e=np.convolve(np.abs(x),np.ones(960)/960,'same');s=.02*np.percentile(e,97)
    # bords : on recule / avance jusqu'au vrai silence, sans dépasser la moitié du trou
    t0=W[i].start+.05;p=int(t0*SR);lim=int((W[i-1].end+.02 if i else 0)*SR)
    while p>lim and e[p]>s:p-=48
    q=int((W[j].end-.02)*SR);lim=int(W[j+1].start*SR) if j+1<len(W) else len(x)
    while q<lim-1 and e[q]>s:q+=48
    y=x[max(0,p-int(.03*SR)):q+int(.05*SR)];n=int(.01*SR);y=y.copy();y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);v=y[np.abs(y)>.02];return y*.13/np.sqrt((v**2).mean())
O=[];T=[];t=.0
for k in(1,2,3):
    a=morceau(f'L{k}.wav','mi','perdido');b=morceau(f'P{k}.wav','mira','escane');T.append((t,len(a)/SR,len(b)/SR));O+=[np.zeros(int(.45*SR)),a,np.zeros(int(.30*SR)),b,np.zeros(int(.35*SR))];t=sum(len(o) for o in O)/SR
    sf.write(f'choix/L{k}.wav',a,SR);sf.write(f'choix/P{k}.wav',b,SR)
x=np.clip(np.concatenate(O),-.98,.98);sf.write('choix/son.wav',x,SR);json.dump(T,open('choix/temps.json','w'));print(T,t)
