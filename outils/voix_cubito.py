#!/usr/bin/env python3
"""VOIX OFFICIELLE DE CUBITO (gardée par Mbaye le 23/12) : petits sons de dessin animé, sans mots, toutes langues.
Usage : voix_cubito.py "texte" sortie.wav      (écrit aussi sortie.json = moments de chaque syllabe, pour bouger la bouche)
NE PAS changer les réglages ci-dessous : c'est ce qui fait que Cubito garde toujours la même voix."""
import sys,re,json,wave,unicodedata
import numpy as np
SR=44100;GRAVE,AIGU,PAS,VOLUME=265,95,.15,.26
F={'a':(950,1650),'e':(620,2350),'i':(400,2900),'o':(650,1150),'u':(430,980)}
def res(s,f,bw):
    r=np.exp(-np.pi*bw/SR);a=2*r*np.cos(2*np.pi*f/SR);b=-r*r;o=np.zeros_like(s);p=q=0.
    for i,v in enumerate(s):o[i]=v+a*p+b*q;q=p;p=o[i]
    return o/(abs(o).max()+1e-9)
def syllabes(txt,debut=.14,pas=PAS):
    s=re.findall(r'[^aeiouyáéíóúàâèêëîïôùûü\s]*[aeiouyáéíóúàâèêëîïôùûü]+',txt.lower());q='?' in txt;r=[]
    for i,x in enumerate(s):
        v=[c for c in unicodedata.normalize('NFD',x) if c in 'aeiouy'];v=next((c for c in v if c!='y'),'i')
        r.append(dict(t=round(debut+i*pas,3),v=v,h=i/len(s) if q else 1-i/len(s)*.6,d=pas*.86))
    return r
def voix(syl,fin=.35):
    if not syl:sys.exit('Texte sans voyelle : rien à dire')
    x=np.zeros(int((syl[-1]['t']+syl[-1]['d']+fin)*SR))
    for k,s in enumerate(syl):
        d=s['d']+.03;t=np.arange(int(d*SR))/SR
        f0=(GRAVE+AIGU*s['h'])*(1+.05*np.sin(k*2.3))*(1+.07*np.sin(np.pi*t/d));ph=np.cumsum(f0)/SR
        src=np.diff(((ph%1)<.32).astype(float),prepend=0)+.25*np.sin(2*np.pi*ph);a,b=F[s['v']]
        v=(res(src,a,110)+.5*res(src,b,160)+.35*np.sin(2*np.pi*ph))*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.03)
        i=int(s['t']*SR);x[i:i+len(v)]+=v*VOLUME
    x=np.tanh(x*1.6);return x*.8/abs(x).max()
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit(__doc__)
    s=syllabes(sys.argv[1]);x=voix(s);w=wave.open(sys.argv[2],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
    json.dump(s,open(sys.argv[2].rsplit('.',1)[0]+'.json','w'));print(f'Voix Cubito : {sys.argv[2]} ({len(x)/SR:.1f} s, {len(s)} syllabes)')
