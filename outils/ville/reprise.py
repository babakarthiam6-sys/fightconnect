import sys,time,glob,torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4);H='/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-'
REF="Salut ! Moi, c'est Ibou. Dans ma ville, il se passe des trucs complètement fous. Alors écoute bien, parce que cette histoire… elle va te surprendre !"
m=Qwen3TTSModel.from_pretrained(glob.glob(H+'Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
x,sr=sf.read('vq/refA_7.wav');P=m.create_voice_clone_prompt(ref_audio=(x.astype(np.float32),sr),ref_text=REF)
for k,tx,S in [('n4',"Les rappeurs ? Tous ruinés !",(3,5)),('i1',"Je… t'aime… fort… maman.",(3,5,8)),('n5',"Le commentateur de foot, lui, ça va. Il dit qu'un seul mot.",(5,))]:
    for s in S:
        t=time.time();torch.manual_seed(s);w,sr2=m.generate_voice_clone(text=tx,language='French',voice_clone_prompt=P,max_new_tokens=140);sf.write(f'vq/refA/{k}_{s}.wav',w[0],sr2);print(k,s,round(len(w[0])/sr2,2),'s en',round(time.time()-t),'s',flush=True)
