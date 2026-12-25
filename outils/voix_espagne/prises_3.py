# 25/12 : nouvelles prises de la 1re phrase de Lucía (phrase dite dans une vraie conversation, puis coupée), puis le narrateur de la pub Rafa — un seul chargement du modèle
import glob,time,os,sys,re,torch,numpy as np,soundfile as sf
sys.argv=['x'];import cloner
from cloner import ref,lis,coupe,D,sh
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
def dit(P,t,f,s,n):
    if os.path.exists(f):return
    a=time.time();torch.manual_seed(s);w,sr=m.generate_voice_clone(text=t,language='Spanish',voice_clone_prompt=P,max_new_tokens=n);sf.write(f,w[0],sr);print(f,round(len(w[0])/sr,2),'s en',round(time.time()-a),'s',flush=True)
def ref2(ids):
    X=[]
    for i in ids:x=coupe(lis(D+f'sh_f/s{i:03d}.wav'));X+=[x*(.09/np.sqrt((x**2).mean())),np.zeros(7000,np.float32)]
    return np.concatenate(X[:-1]).astype(np.float32),' '.join(sh[i-1] for i in ids)
R={}
x,t=ref('L');R['L']=m.create_voice_clone_prompt(ref_audio=(x,24000),ref_text=t);x,t=ref2((5,8,20,32));R['M']=m.create_voice_clone_prompt(ref_audio=(x,24000),ref_text=t);print('pret',t,flush=True)
V={'F':'Oye, Paco, ponme un bocata. ¡Hoy me sale gratis!','G':'Hola, Paco. Ponme un bocata, por favor. ¡Hoy me sale gratis!','H':'Paco, ponme un bocata. Hoy me sale gratis.','I':'Buenas, Paco, ponme un bocata, anda. ¡Hoy me sale gratis!'}
for s in(61,62):
    for r in 'LM':
        for v in V:dit(R[r],V[v],f'brut/l1_{v}{r}{s}.wav',s*7+ord(v),130)
print('L1 FINI',flush=True)
exec(open('/root/travail/fidelite/video/rafa5/narrer.py').read().split("H='/root")[0].split('torch.set_num_threads(4)')[1])
G=[g.replace('dóner','döner').replace('Un código QR','Un código cu erre') for g in G]
X=[];t=[]
for k in('0200000057','0200000041','0200000069'):
    x=coupe(lis(D+f'dave_x/0000000001_0_{k}.webm'));X+=[x*(.09/np.sqrt((x**2).mean())),np.zeros(7000,np.float32)];t.append(open(D+f'dave_x/0000000001_0_{k}.txt',encoding='utf8').read().strip())
P=m.create_voice_clone_prompt(ref_audio=(np.concatenate(X[:-1]).astype(np.float32),24000),ref_text=' '.join(t))
for s in(1,2):
    for i,g in enumerate(G):dit(P,g,f'rafa/R{i}_{s}.wav',s,300)
print('TOUT FINI',flush=True)
