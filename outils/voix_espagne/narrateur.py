# Narrateur de la pub Rafa : voix de Dave (Espagnol, domaine public CC0, donnée pour la synthèse), sans changement de timbre. python narrateur.py graines
import sys,os,time,glob,torch,numpy as np,soundfile as sf
torch.set_num_threads(4);sys.path.insert(0,'.')
from cloner import lis,coupe,D
exec(open('/root/travail/fidelite/video/rafa5/narrer.py').read().split("H='/root")[0].split('torch.set_num_threads(4)')[1])
G=[g.replace('dóner','döner').replace('Un código QR','Un código cu erre') for g in G]
N=('0200000057','0200000041','0200000069');X=[];t=[]
for k in N:
    x=coupe(lis(D+f'dave_x/0000000001_0_{k}.webm'));X+=[x*(.09/np.sqrt((x**2).mean())),np.zeros(7000,np.float32)];t.append(open(D+f'dave_x/0000000001_0_{k}.txt',encoding='utf8').read().strip())
os.makedirs('rafa',exist_ok=True)
from qwen_tts import Qwen3TTSModel
m=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
P=m.create_voice_clone_prompt(ref_audio=(np.concatenate(X[:-1]).astype(np.float32),24000),ref_text=' '.join(t));print('charge',' '.join(t),flush=True)
for s in map(int,sys.argv[1].split(',')):
    for i,g in enumerate(G):
        f=f'rafa/R{i}_{s}.wav'
        if os.path.exists(f):continue
        a=time.time();torch.manual_seed(s);w,r=m.generate_voice_clone(text=g,language='Spanish',voice_clone_prompt=P,max_new_tokens=300);sf.write(f,w[0],r);print(f,round(len(w[0])/r,2),'s en',round(time.time()-a),'s',flush=True)
print('FINI',flush=True)
