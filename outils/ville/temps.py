# Calage : durée de chaque voix, début de chaque morceau de sous-titre (whisper), ouverture de bouche image par image → temps.json
import json,subprocess,sys,re,numpy as np
from texte import L
FPS=30;SR=48000
def lis(f,sr=SR):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
W=None
if '-rapide' not in sys.argv:
    from faster_whisper import WhisperModel;W=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
def recale(x,T):
    n=int(.01*SR);e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);vide=e<.07*e.max();G=[];i=0
    while i<len(vide):
        if vide[i]:
            j=i
            while j<len(vide) and vide[j]:j+=1
            if j-i>=7:G.append((i*.01,j*.01))
            i=j
        else:i+=1
    R=[0]
    for a in T[1:]:
        c=[g for g in G if g[0]<=a+.17 and g[1]>=a-.12 and g[1]-a<.75];R.append(max(0,c[0][1]-.03) if c else a)
    return R
t=.15;O={'L':{},'C':[]}
for k,q,tx,av,st in L:
    x=lis(f'vo/{k}.wav');d=len(x)/SR;t+=av;n=int(d*FPS)+1;e=np.array([np.sqrt((x[int(i*SR/FPS):int((i+1)*SR/FPS)]**2).mean()+1e-9) if int(i*SR/FPS)<len(x) else 0 for i in range(n)]);e=np.clip(e/(np.percentile(e,92)+1e-6),0,1)
    B=st.split('|');nb=[len(re.findall(r"[\w€]+(?:['’][\w]+)?",b)) or 1 for b in B];T=None
    if W is not None and len(B)>1:
        ws=[w for s in W.transcribe(np.pad(lis(f'vo/{k}.wav',16000),3200),language='fr',word_timestamps=True,beam_size=3)[0] for w in s.words]
        if ws:
            c=np.cumsum([0]+[len(b) for b in B[:-1]])/sum(len(b) for b in B);lw=np.cumsum([0]+[len(w.word) for w in ws]);lw=lw/lw[-1]
            T=[0]+[max(0,ws[int(np.argmin(abs(lw[:-1]-c[j])))].start-.2) for j in range(1,len(B))]
            T=recale(x,T)
            if any(b-a<.12 for a,b in zip(T,T[1:])):T=None
    if T is None:T=[d*sum(len(b) for b in B[:j])/sum(len(b) for b in B) for j in range(len(B))]
    O['L'][k]={'t':round(t,3),'d':round(d,3),'e':[round(float(v),2) for v in e]}
    for j,b in enumerate(B):O['C'].append([round(t+T[j],3),round(t+(T[j+1] if j+1<len(B) else d+.18),3),b,q])
    t+=d
for a,b in zip(O['C'],O['C'][1:]):a[1]=min(a[1],b[0])
O['fin']=round(t+1.5,2);json.dump(O,open('temps.json','w'),ensure_ascii=False);print('durée',O['fin']);
if '-v' in sys.argv:
    for c in O['C']:print(c)
