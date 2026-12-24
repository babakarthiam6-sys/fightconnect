# Voix françaises de l'épisode, inventées à partir d'une description (Qwen3-TTS, Apache-2.0), puis gardées identiques d'une phrase à l'autre
import sys,time,json,os,glob,torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
from texte import L
while any('dessin.py' in open(p,errors='ignore').read() for p in glob.glob('/proc/[0-9]*/cmdline') if os.path.exists(p)):time.sleep(3)
torch.set_num_threads(4);H='/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-'
ch=lambda n:Qwen3TTSModel.from_pretrained(glob.glob(H+n+'/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
REF="Salut ! Moi, c'est Ibou. Dans ma ville, il se passe des trucs complètement fous. Alors écoute bien, parce que cette histoire… elle va te surprendre !"
D={'refA':("A French boy of about thirteen telling a story to his friends. Bright, warm, lively young voice. Standard French from France, natural conversational storytelling, playful and sincere, very expressive intonation, fairly quick pace. Like the young hero of an animated film.",REF),
'refB':("A young French man around twenty, a natural storyteller. Warm, close, expressive voice with a smile in it. Standard French from France, conversational, lively rhythm, small dramatic pauses, sincere emotion. Like the narrator of an animated film.",REF),
'h1':("A cheerful French man in his forties greeting a neighbour across the street. Loud, friendly, sunny. Standard French from France.","Bonjour !"),
'r1':("A pompous, snobbish French aristocrat, very pleased with himself, slightly nasal, comic cartoon character. Standard French from France.","Bla bla bla, bla bla bla, bla !"),
'c1':("A French football commentator screaming with joy when a goal is scored. Extremely excited, very long drawn-out shout.","Buuuuuuuuuut !"),
'p1':("A strict French primary school teacher, woman in her fifties, angry but comic, like a character in an animated film. Standard French from France.","Qui a cassé la fenêtre ?"),
'v1':("A sinister cartoon villain, older French man, deep gravelly voice, cold and theatrical, shouting an order. Standard French from France.","Interdit !")}
m=ch('VoiceDesign')
for k,(d,tx) in D.items():
    for s in ((7,) if k[0]=='r' and k!='r1' else (7,21)):
        t=time.time();torch.manual_seed(s);w,sr=m.generate_voice_design(text=tx,language='French',instruct=d,max_new_tokens=260);sf.write(f'vq/{k}_{s}.wav',w[0],sr);print(k,s,round(len(w[0])/sr,2),'s en',round(time.time()-t),'s',flush=True)
del m
m=ch('Base');N=[(k,tx) for k,q,tx,_,_ in L if q in 'NI']
for c in sys.argv[1:]:
    x,sr=sf.read(f'vq/{c}_7.wav');P=m.create_voice_clone_prompt(ref_audio=(x.astype(np.float32),sr),ref_text=REF);os.makedirs('vq/'+c,exist_ok=True)
    for k,tx in N:
        t=time.time();torch.manual_seed(11);w,sr2=m.generate_voice_clone(text=tx,language='French',voice_clone_prompt=P,max_new_tokens=160);sf.write(f'vq/{c}/{k}.wav',w[0],sr2);print(c,k,round(len(w[0])/sr2,2),'s en',round(time.time()-t),'s',flush=True)
