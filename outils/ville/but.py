# Le cri du commentateur : « But ! » bien prononcé (le long « Buuuut » sortait « Bouuu »), à étirer ensuite
import time,glob,torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4);H='/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-'
m=Qwen3TTSModel.from_pretrained(glob.glob(H+'VoiceDesign/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
D="A French football commentator exploding with joy when a goal is scored. Male, forties, powerful excited voice, shouting. Standard French from France, clear French vowels."
for k,tx,S in [('d',"Butte ! Butte ! Butte !",(3,5,8)),('e',"Et buuuutte ! Quelle butte !",(3,5)),('f',"Buuuuutte !",(3,5,8)),('g',"Il tire… butte ! Butte ! Quelle butte !",(3,5))]:
    for s in S:
        t=time.time();torch.manual_seed(s);w,sr=m.generate_voice_design(text=tx,language='French',instruct=D,max_new_tokens=90);sf.write(f'vq/but/{k}_{s}.wav',w[0],sr);print(k,s,round(len(w[0])/sr,2),'s en',round(time.time()-t),'s',flush=True)
