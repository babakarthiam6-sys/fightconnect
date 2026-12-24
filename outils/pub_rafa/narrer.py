# Toute la narration avec NOTRE voix (g11 = voix inventée par description, personne de réel). Qwen3-TTS Base, Apache-2.0
import sys,os,time,glob,torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
REF="Este kebab regalaba un döner por cada diez compras, pero casi nadie conseguía el premio. Otro se la dejó olvidada en casa."
G=["Este kebab regalaba un dóner por cada diez compras, pero casi nadie conseguía el premio. Rafa seguía usando tarjetas de cartón.",
"Un cliente metió la suya en la lavadora, junto con el pantalón. Otro se la dejó olvidada en casa. Y otro apareció con cuatro tarjetas, y ninguna estaba completa.",
"Así que Rafa decidió cambiar las reglas. Un código QR en el mostrador. El cliente lo escanea y lleva su tarjeta de fidelidad directamente en el móvil, sin tarjetas de cartón, sin olvidos, sin complicaciones.",
"Y después de diez compras, un kebab gratis. ¿Tú también tienes un negocio? Una barbería, una peluquería, una cafetería o una tienda de cosmética.",
"Sello Fidelidad funciona para todo tipo de comercios. Prueba gratis tu propia tarjeta digital, personalizada con el nombre de tu negocio. Sello Fidelidad, para que tus clientes vuelvan."]
H='/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-'
m=Qwen3TTSModel.from_pretrained(glob.glob(H+'Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa');print('charge',flush=True)
x,sr=sf.read('casting/g11.wav');P=m.create_voice_clone_prompt(ref_audio=(x.astype(np.float32),sr),ref_text=REF)
for s in map(int,sys.argv[1].split(',')):
    for i,g in enumerate(G):
        f=f'vq/R{i}_{s}.wav'
        if os.path.exists(f):continue
        t=time.time();torch.manual_seed(s);w,r=m.generate_voice_clone(text=g,language='Spanish',voice_clone_prompt=P,max_new_tokens=300);sf.write(f,w[0],r);print(f,round(len(w[0])/r,2),'s en',round(time.time()-t),'s',flush=True)
print('FINI',flush=True)
