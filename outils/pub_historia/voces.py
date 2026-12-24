# Coupe les phrases dans les prises (pauses intérieures resserrées), nettoie, met au même volume → voz/*.wav + voces.json
import json,subprocess,wave,numpy as np,sys,os
LU=json.load(open('lucia.json')) if os.path.exists('lucia.json') else dict(src='vq/L_b.wav',l1=[(1.43,2.92),(3.05,4.92)],l2=[(5.0,5.72),(5.78,7.05),(7.30,8.45)],l3=[(8.72,9.40),(9.76,10.76)],l4=[(10.85,11.82)],l5=[(11.84,14.10)])
P='vq/P_a.wav';S='vq/S_a.wav'
L=[('l1','L','¡Paco, ponme un bocata! ¡Hoy me sale gratis!' if 'c' in LU else '¡Ponme un bocata! ¡Hoy me sale gratis!',LU['src'],LU['l1'],.05),
('l2','L','Espera… ¿Y mi tarjeta? ¡No está!',LU['src'],LU['l2'],.14),
('p1','P','Lo siento, Lucía… Sin la tarjeta, no puedo.',P,[(1.16,2.36),(3.02,4.58)],.20),
('l3','L','Jo… Pues nada.',LU['src'],LU['l3'],.16),
('p2','P','Madre mía… Me gasté dinero en estas tarjetas… ¡y se pierden!',P,[(5.31,6.24),(6.81,8.84),(9.26,10.04)],.24),
('p3','P','Sello… ¡necesito ayuda!',P,[(10.70,11.26),(11.82,12.92)],.22),
('s1','S','¡Aquí estoy!',S,[(.14,1.04)],0),
('s2','S','Este cartel aquí… ¡y listo!',S,[(1.54,2.92),(3.42,4.24)],.24),
('s3','S','Tus clientes lo escanean, y ya tienen la tarjeta en el móvil.',S,[(4.76,8.02)],0),
('s4','S','Sin papel y sin app.',S,[(8.42,10.14)],0),
('p4','P','¡Lucía, ven! Escanea esto.',P,[(13.41,14.12),(14.42,15.28)],.14),
('l4','L','¿Y esto qué es?' if 'c' in LU else '¿Qué es?',LU['src'],LU['l4'],0),
('p5','P','Tu tarjeta nueva. Ya no son diez sellos, son siete. Uno al día.',P,[(15.92,16.82),(17.28,19.30),(19.82,20.62)],.20),
('p6','P','Y te devuelvo los que tenías.',P,[(22.47,23.96)],0),
('l5','L','¡Ahora sí me sale gratis!',LU['src'],LU['l5'],0),
('s5','S','¿Y en tu negocio? Tú eliges cuántos sellos.',S,[(10.86,11.78),(12.42,13.92)],.18),
('s6','S','Crea tu demo gratis. Enlace en el perfil.',S,[(14.38,15.66),(16.18,17.42)],.20)]
def lire(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4')/32768;return x,w.getframerate()
EQ={'P':'highpass=f=70','L':'highpass=f=130,equalizer=f=320:t=q:w=1:g=-1.5,equalizer=f=3600:t=q:w=1:g=1.5','S':'highpass=f=80,equalizer=f=280:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=1:g=1.5'}
VT={'P':1.08,'L':1.05,'S':1.08}   # un peu plus vif, même hauteur de voix
o={}
for k,q,t,src,bt,pa in L:
    x,sr=lire(src);m=[];bornes=[];n=0
    for i,(a,b) in enumerate(bt):
        y=x[int(a*sr):int(b*sr)].copy();f=int(.012*sr);y[:f]*=np.linspace(0,1,f);y[-3*f:]*=np.linspace(1,0,3*f)
        y=y*min(1.6,max(.62,.09/(np.sqrt(np.mean(np.sort(y**2)[len(y)//2:]))+1e-6)))     # même force d'un bout à l'autre, sans compresseur
        if i:m.append(np.zeros(int(pa*sr)));n+=int(pa*sr)
        bornes.append((round(n/sr,3),round((n+len(y))/sr,3)));m.append(y);n+=len(y)
    y=np.concatenate(m);w=wave.open('voz/b.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
    f=EQ[q]+f',atempo={VT[q]}'
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i','voz/b.wav','-af',f+',apad=pad_dur=3,ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float([z for z in r.splitlines() if 'I:' in z][-1].split()[1])
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voz/b.wav','-af',f+f',volume={-16-I:.2f}dB,alimiter=limit=.86:attack=4:release=60:level=0','-ar','48000','-ac','1',f'voz/{k}.wav'],check=True)
    z,_=lire(f'voz/{k}.wav');o[k]=dict(qui=q,txt=t,d=round(len(z)/48000,3),bouts=[(round(a/VT[q],3),round(b/VT[q],3)) for a,b in bornes]);print(k,o[k]['d'],round(-16-I,1),t)
json.dump(o,open('voces2.json','w'),ensure_ascii=False,indent=1);print('total',round(sum(v['d'] for v in o.values()),1))
