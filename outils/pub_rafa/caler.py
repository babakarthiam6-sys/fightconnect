# Cale la nouvelle voix sur l'animation d'origine : mots (Whisper) + vrais silences → lignes2.json, warp.json, duree.json. python3 caler.py VOIX.wav [vitesse]
import sys,json,re,subprocess,difflib,numpy as np
from faster_whisper import WhisperModel
F=sys.argv[1];S=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
subprocess.run(['ffmpeg','-v','error','-y','-i',F,'-af',(f'atempo={S},' if S!=1 else '')+'aresample=48000','-ac','1','voice_entiere.wav'],check=True)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voice_entiere.wav','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32);DUR=len(x)/16000
M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
W=[(w.word.strip(),w.start,w.end,w.probability) for s in M.transcribe(x,language='es',word_timestamps=True,beam_size=5)[0] for w in s.words]
L0=json.load(open('../rafa4/lignes2.json'));A0=json.load(open('../rafa4/warp.json'));T=[w[0] for l in L0 for w in l]
net=lambda s:re.sub(r'[^\wáéíóúñü]','',s.lower());a=[net(w) for w in T];b=[net(w[0]) for w in W]
st=[None]*len(T);en=[None]*len(T);ok=0
for m in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_matching_blocks():
    for k in range(m.size):st[m.a+k],en[m.a+k]=W[m.b+k][1],W[m.b+k][2];ok+=1
print('mots entendus',ok,'/',len(T),'| manquants :',[T[i] for i in range(len(T)) if st[i] is None]);print('entendu :',' '.join(w[0] for w in W))
c=[i for i in range(len(T)) if st[i] is not None]
for i in range(len(T)):
    if st[i] is None:st[i]=float(np.interp(i,c,[st[j] for j in c]));en[i]=float(np.interp(i,c,[en[j] for j in c]))
# silences réels : niveau de la voix par pas de 5 ms
h=80;e=np.sqrt(np.convolve(x**2,np.ones(320)/320,'same')[::h]+1e-12);s=20*np.log10(e/np.percentile(e,95));cal=s<-32
sil=[];i=0
while i<len(cal):
    if cal[i]:
        j=i
        while j<len(cal) and cal[j]:j+=1
        if (j-i)*h/16000>=.10:sil.append((i*h/16000,j*h/16000))
        i=j
    else:i+=1
O=[A0[2*i][1] for i in range(18)];E=[A0[2*i+1][1] for i in range(18)];n=0;L=[];D=[]
for i,l in enumerate(L0):
    k=len(l);t0,t1=st[n],en[n+k-1]
    av=[z for z in sil if z[0]-.25<t0<z[1]+.35 or (n and z[0]>=en[n-1]-.25 and z[1]<=t0+.35)]
    if n==0:av=[z for z in sil if z[0]<.02] or [(0,0)]
    q=max(av,key=lambda z:z[1]-z[0]) if av else (t0,t0);D.append([q[1],None,q[0],q[1]-q[0]]);L.append([[w[0],st[n+j],en[n+j]] for j,w in enumerate(l)]);n+=k
for i in range(18):D[i][1]=D[i+1][2] if i<17 else max([z[0] for z in sil if z[0]>L[17][-1][1]] or [DUR])
A=[]
for i in range(18):A+=[[round(D[i][0],3),O[i]],[round(D[i][1],3),E[i]]]
for p,q in zip(A,A[1:]):
    if q[0]<=p[0]+.02:q[0]=round(p[0]+.02,3)
for i,l in enumerate(L):
    l[0][1]=D[i][0]
    for j in range(1,len(l)):
        w=l[j]
        for z0,z1 in sil:
            if z0-.05<=w[1]<z1-.03 and z1<D[i][1]:w[1]=z1
        w[1]=max(w[1],l[j-1][1]+.06)
    for w in l:w[1]=round(float(w[1]),3)
r=[round((q[1]-p[1])/(q[0]-p[0]),2) for p,q in zip(A,A[1:])]
print('durée',round(DUR,2),'| phrases :');
for i,l in enumerate(L):print(f"{D[i][0]:6.2f}-{D[i][1]:6.2f} pause avant {D[i][3]:.2f} | vitesse image {r[2*i]:.2f} | {' '.join(w[0] for w in l)}")
json.dump(L,open('lignes2.json','w'),ensure_ascii=False);json.dump(A,open('warp.json','w'));json.dump(dict(voix=round(D[17][1],3),total=round(D[17][1]+1.75,2)),open('duree.json','w'))
