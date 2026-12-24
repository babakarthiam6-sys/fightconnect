# dessine une voix à partir d'une description (Qwen3-TTS VoiceDesign, Apache-2.0) : dessin.py LANGUE sortie.wav "description" "texte"
import sys,time,torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4);t=time.time()
m=Qwen3TTSModel.from_pretrained('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-VoiceDesign/snapshots/5ecdb67327fd37bb2e042aab12ff7391903235d3',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa');print('charge',round(time.time()-t,1),flush=True)
import json
for l in json.load(open(sys.argv[1])):
    t=time.time();torch.manual_seed(l.get('graine',7));w,sr=m.generate_voice_design(text=l['texte'],language=l['langue'],instruct=l['voix']);sf.write(l['sortie'],w[0],sr);d=len(w[0])/sr;print(l['sortie'],round(d,2),'s en',round(time.time()-t,1),'s',flush=True)
