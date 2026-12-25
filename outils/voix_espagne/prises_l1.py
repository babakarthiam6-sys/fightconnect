# D'autres prises de la 1re phrase de Lucía (24/12 23h41) : même voix, même texte, ponctuation différente
import glob,time,os,sys,torch,soundfile as sf
sys.argv=['x'];from cloner import ref
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
x,t=ref('L');m=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa');P=m.create_voice_clone_prompt(ref_audio=(x,24000),ref_text=t);print('pret',flush=True)
V={'A':'Paco, ponme un bocata. ¡Hoy me sale gratis!','B':'¡Paco! Ponme un bocata. ¡Hoy me sale gratis!','C':'Paco, ponme un bocata, que hoy me sale gratis.'}
for s in(21,22,23,24):
    for v in 'AB':
        f=f'brut/l1_{v}{s}.wav'
        if os.path.exists(f):continue
        a=time.time();torch.manual_seed(s*7+ord(v));w,sr=m.generate_voice_clone(text=V[v],language='Spanish',voice_clone_prompt=P,max_new_tokens=110);sf.write(f,w[0],sr);print(f,round(len(w[0])/sr,2),'s en',round(time.time()-a),'s',flush=True)
print('FINI',flush=True)
