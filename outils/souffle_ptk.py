# souffle_ptk.py : mesure l'« accent anglais » dans p, t, k : temps entre l'explosion de la lèvre/langue et le début de la voix (VOT).
# Un Espagnol : 5 à 35 ms. Un Anglais ou un Américain : 50 à 90 ms (souffle « pʰ »). Usage : python3 souffle_ptk.py FICHIER.wav [langue]
import sys,subprocess,re,numpy as np
sys.path.insert(0,'/root/outils');import accent
SR=16000
def lis(f,sr=SR):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def voise(y,n=int(.024*SR),h=int(.002*SR)):   # périodicité (autocorrélation normalisée 70-350 Hz) toutes les 2 ms, sur le son filtré sous 900 Hz
    from scipy.signal import butter,sosfiltfilt
    z=sosfiltfilt(butter(4,[70,900],'band',fs=SR,output='sos'),y);R=[];L0,L1=SR//350,SR//70
    for i in range(0,len(z)-n-L1,h):
        a=z[i:i+n];na=np.dot(a,a)
        if na<1e-7:R.append(0);continue
        b=np.lib.stride_tricks.sliding_window_view(z[i+L0:i+n+L1],n);nb=(b*b).sum(1);R.append(float(np.max((b@a)/np.sqrt(na*nb+1e-12))))
    return np.array(R),n/2/SR,h/SR
def vot(y,lg='es'):
    from scipy.signal import butter,sosfiltfilt
    s,_=accent.modele().transcribe(y,language=lg,word_timestamps=True);W=[(w.word.strip().lower(),w.start,w.end) for q in s for w in q.words];v,o,h=voise(y);hf=sosfiltfilt(butter(4,1500,'high',fs=SR,output='sos'),y);e=np.sqrt(np.convolve(hf**2,np.ones(48)/48,'same'));full=np.sqrt(np.convolve(y**2,np.ones(80)/80,'same'));mx=np.percentile(full,95);O=[]
    # une occlusive sourde = un creux (silence) puis une explosion brutale : on cherche tous les creux d'au moins 25 ms DANS les mots
    q=full<.10*mx;i=0
    while i<len(q):
        if not q[i]:i+=1;continue
        j=i
        while j<len(q) and q[j]:j+=1
        if (j-i)/SR>=.025 and j<len(q)-SR//50:
            k0=max(i,j-int(.012*SR));k1=min(len(y),j+int(.02*SR));d=np.diff(np.log(e[k0:k1]+1e-5*1),prepend=np.log(e[k0]+1e-5));w=int(.002*SR);dd=np.array([np.log(e[min(len(e)-1,k+w)]+3e-5)-np.log(e[max(0,k-w)]+3e-5) for k in range(k0,k1)]);b=k0+int(np.argmax(dd))
            m=int(((b/SR)-o)/h);vv=next((t for t in range(max(0,m),min(len(v)-3,m+70)) if v[t:t+4].min()>.80 and full[int((t*h+o)*SR)]>.12*mx),None)
            if vv is not None:
                t=b/SR;mot=next((w_[0] for w_ in W if w_[1]-.05<=t<=w_[2]+.03),'?');O.append((round(t,3),mot,round(1000*(vv*h+o-t)),round(1000*(j-i)/SR)))
        i=j
    return O
if __name__=='__main__':
    for f in sys.argv[1:]:
        y=lis(f);O=vot(y);print(f.split('/')[-1],' '.join(f'{m}@{t:.2f}={v}ms' for t,m,v,_ in O),'| moyenne %.0f'%(np.mean([x[2] for x in O]) if O else -1))
