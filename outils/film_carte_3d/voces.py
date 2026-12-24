# Répliques : qui, texte, voix, vitesse, demi-tons
import sys,os,json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
M='/root/outils/modeles/kokoro/';K=Kokoro(M+'kokoro-v1.0.onnx',M+'voices-v1.0.bin')
PACO={'em_alex':.6,'am_onyx':.25,'bm_george':.15};LU={'ef_dora':1}
L=[('l1','L','¡Mi tarjeta! ¡La he perdido!',LU,1.08,1),
('l2','L','¡Solo me faltaba un café para el gratis!',LU,1.04,1),
('p1','P','Uf… Pues empiezas de cero.',PACO,.98,-1),
('p2','P','Así se me van los clientes.',PACO,.92,-1),
('p3','P','¡Mira! Ahora la tarjeta va en el móvil. Sin descargar nada. Solo escaneas.',PACO,1.04,-1),
('l3','L','¿Sin descargar nada?',LU,1.03,1),
('p4','P','¡Nada!',PACO,.98,-1),
('p6','P','Y te pongo los nueve que llevabas.',PACO,1.0,-1),
('l4','L','¡Este me sale gratis!',LU,1.05,1),
('p5','P','¿Tienes un negocio? Crea tu demo gratis. Sin app. Enlace en el perfil.',PACO,.98,-1)]
o={}
for k,q,t,st,v,d in L:
    s=sum(K.get_voice_style(n)*p for n,p in st.items());x,sr=K.create(t,voice=s,speed=v,lang='es')
    a=np.abs(x);i=np.where(a>.012)[0];x=x[max(0,i[0]-800):i[-1]+2400];sf.write('voz/b.wav',x,sr)
    f=f'rubberband=pitch={2**(d/12):.4f}:formant=shifted,'+('bass=g=2:f=130,' if q=='P' else '')+'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voz/b.wav','-af',f,'-ar','48000','-ac','1',f'voz/{k}.wav'],check=True)
    n=len(sf.read(f'voz/{k}.wav')[0])/48000;o[k]={'qui':q,'txt':t,'d':round(n,2)};print(k,round(n,2),t)
json.dump(o,open('voces.json','w'),ensure_ascii=False,indent=1)
