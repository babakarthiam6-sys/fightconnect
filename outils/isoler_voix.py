#!/root/venv_son/bin/python
"""Sépare la VOIX du reste (musique, tirs) sur la machine, gratuit (Demucs, licence MIT). Sert à écouter juste, pas à publier.
Usage : isoler_voix.py SOURCE DEBUT FIN sortie_voix.wav"""
import subprocess,sys,numpy as np,torch,wave
from demucs.pretrained import get_model
from demucs.apply import apply_model
s,d,f,o=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
r=subprocess.run(['ffmpeg','-v','error','-ss',str(d),'-t',str(f-d),'-i',s,'-vn','-ac','2','-ar','44100','-f','f32le','-'],capture_output=True).stdout
x=torch.from_numpy(np.frombuffer(r,np.float32).reshape(-1,2).T.copy())
torch.set_num_threads(4);M=get_model('htdemucs');M.eval();ref=x.mean(0);z=(x-ref.mean())/(ref.std()+1e-8)
with torch.no_grad():y=apply_model(M,z[None],device='cpu',shifts=1,overlap=.25)[0]
v=y[M.sources.index('vocals')]*(ref.std()+1e-8)+ref.mean()
b=(v.numpy().T.clip(-1,1)*32767).astype('<i2')
with wave.open(o,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes(b.tobytes())
print(o,round(len(b)/44100,2),'s')
