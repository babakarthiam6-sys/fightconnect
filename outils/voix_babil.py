#!/usr/bin/env python3
"""Voix de dessin animé sans mots (même recette que Cubito) pour plusieurs personnages : garde le rythme et l'émotion d'une prise de voix, remplace les mots par des petits sons.
babil(x, sr, texte, bouts, role) -> (son 48 kHz mono, même durée). Rôles : L (femme), P (homme mûr), S (jeune homme), C (Cubito, réglages d'origine)."""
import sys,re,unicodedata,numpy as np
from scipy.signal import lfilter,resample_poly,butter,sosfilt
SR=48000
F={'a':(950,1650),'e':(620,2350),'i':(400,2900),'o':(650,1150),'u':(430,980)}
ROLE={'L':(395,1.10,.30),'P':(150,.74,.42),'S':(232,.90,.36),'C':(300,1.,.32)}          # hauteur, taille de la bouche, largeur d'impulsion
def res(s,f,bw):r=np.exp(-np.pi*bw/SR);o=lfilter([1],[1,-2*r*np.cos(2*np.pi*f/SR),r*r],s);return o/(abs(o).max()+1e-9)
def voyelles(t):
    r=[]
    for x in re.findall(r'[^aeiouáéíóúü\s]*[aeiouáéíóúü]+',t.lower()):
        v=[c for c in unicodedata.normalize('NFD',x) if c in 'aeiou'];c=re.match(r'[^aeiouáéíóúü]*',x).group(0);r.append((v[0],c[-1:] ))
    return r
def babil(x,sr,texte,bouts,role):
    import pyworld as pw
    base,K,imp=ROLE[role];n=int(len(x)*SR/sr);o=np.zeros(n+SR//4);y=resample_poly(x,16000,sr).astype(np.float64);f0,t=pw.harvest(y,16000,f0_floor=70,f0_ceil=600,frame_period=5);v=f0>0;med=np.median(f0[v]);r=np.interp(t,t[v],np.log2(f0[v]/med));r=np.convolve(np.pad(r,12,'edge'),np.ones(25)/25,'valid')
    e=np.sqrt(np.convolve(y*y,np.ones(320)/320,'same'))[::80];te=np.arange(len(e))*.005;P=[p for p in re.split(r'(?<=[.!?…])\s+(?=[¡¿A-ZÁÉÍÓÚa-z])',texte) if p.strip()]
    if len(P)!=len(bouts):P=[' '.join(P)] if len(bouts)==1 else P[:len(bouts)-1]+[' '.join(P[len(bouts)-1:])]
    S=[]
    for p,(a,b) in zip(P,bouts):
        V=voyelles(p);pas=(b-a-.05)/max(1,len(V))
        while pas<.105 and len(V)>2:V=[w for i,w in enumerate(V) if i%4!=2];pas=(b-a-.05)/len(V)      # trop vite : on saute quelques syllabes
        for i,(w,c) in enumerate(V):
            q=a+.02+i*pas;k=(te>=q)&(te<=q+pas);S.append((q,pas,w,c,float(e[k].max()) if k.any() else 0.))
    m=max(s[4] for s in S)
    for k,(q,pas,w,c,amp) in enumerate(S):
        d=min(.21,pas*.92)+.03;N=int(d*SR);T=np.arange(N)/SR;fr=base*2**(1.15*np.interp(q+T,t,r))*(1+.035*np.sin(k*2.3))*(1+.05*np.sin(np.pi*T/d));ph=np.cumsum(fr)/SR
        src=np.diff(((ph%1)<imp).astype(float),prepend=0)+.25*np.sin(2*np.pi*ph);a_,b_=F[w];z=(res(src,a_*K,110)+.5*res(src,b_*K,160)+.35*np.sin(2*np.pi*ph))*np.minimum(1,T/.012)*np.minimum(1,(d-T)/.035)
        g=.30*(.45+.55*min(1,amp/m));i=int(q*SR)
        if c in 'ptkcqbdg' and c:z*=np.clip((T-.018)/.008,0,1)                    # petite fermeture : p, t, k…
        if c in 'szcjf' and c:u=sosfilt(butter(2,[3500,9000],'band',fs=SR,output='sos'),np.random.default_rng(k).standard_normal(N))*np.exp(-((T-.02)/.016)**2);z=z*np.clip((T-.03)/.012,0,1)+.22*u/abs(u).max()
        j=min(len(o),i+N);o[i:j]+=z[:j-i]*g
    o=np.tanh(o*1.6)[:n];return o*.62/abs(o).max()
