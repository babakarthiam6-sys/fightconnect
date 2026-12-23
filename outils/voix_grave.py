#!/usr/bin/env python3
"""Voix espagnole/française grave et posée, gratuite, sur la machine (Kokoro, licence Apache 2.0 : pub autorisée).
Mélange de voix livrées avec Kokoro. Rien ne vient de Henry / ElevenLabs.
Usage : voix_grave.py "texte" sortie.wav [recette 1|2|3] [vitesse]"""
import sys,os,subprocess,numpy as np,soundfile as sf
M='/root/outils/modeles/kokoro/'
R={'1':({'em_alex':1},-1.0),'2':({'em_alex':.6,'am_onyx':.25,'bm_george':.15},-1.0),'3':({'em_alex':.4,'em_santa':.35,'am_michael':.25},-1.5)}
def lire(txt,sortie,rec='2',vit=.94,langue='es'):
    from kokoro_onnx import Kokoro
    global K
    try:K
    except NameError:K=Kokoro(M+'kokoro-v1.0.onnx',M+'voices-v1.0.bin')
    mel,demi=R[rec];st=sum(K.get_voice_style(v)*p for v,p in mel.items())
    x,sr=K.create(txt.replace('QR','cu erre'),voice=st,speed=vit,lang=langue)
    t=sortie+'.brut.wav';sf.write(t,x,sr);r=2**(demi/12)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',t,'-af',f'rubberband=pitch={r:.4f}:formant=shifted,bass=g=2.5:f=130,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5','-ar','48000',sortie],check=True);os.remove(t)
if __name__=='__main__':
    a=sys.argv
    if len(a)<3:sys.exit(__doc__)
    lire(a[1],a[2],a[3] if len(a)>3 else '2',float(a[4]) if len(a)>4 else .94);print('Voix :',a[2])
