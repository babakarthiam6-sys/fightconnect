# (python du système) reliefs et boîtes des feuilles, pour Blender qui n'a ni cv2 ni scipy
import cv2,numpy as np,json
from scipy.ndimage import label,find_objects
D='/root/travail/untrusted/foret2/';T='/root/travail/untrusted/scans/t/';R={}
def g(f,n=2048):
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED).astype(np.float32);a=a if a.ndim==2 else a[...,0];a=a/a.max()
    return cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA) if a.shape[0]!=n else a
for k,f in dict(boue=D+'boue3/Displacement.png',f2=D+'feuilles2/disp.png',f3=D+'feuilles3/disp.png').items():a=g(f);R[k]=((a-a.mean())/a.std()).astype(np.float32)
for k,f in dict(pin=T+'pine_bark_Displacement.jpg',saule=T+'bark_willow_Displacement.jpg').items():R[k]=g(f,1024)
B={}
for num in('011','012','030'):
    a=cv2.imread(D+f'feuilles/{num}/LeafSet{num}_1K-JPG_Opacity.jpg',0)>128;h,w=a.shape;l,n=label(a);B[num]=[]
    for i,s in enumerate(find_objects(l)):
        dy,dx=s[0].stop-s[0].start,s[1].stop-s[1].start;ar=(l[s]==i+1).sum()
        if ar>2500 and min(dy,dx)>30 and ar>.35*dy*dx:B[num].append((s[1].start/w,1-s[0].stop/h,s[1].stop/w,1-s[0].start/h,dx/w,dy/h))
np.savez('prep.npz',**R);json.dump(B,open('feuilles.json','w'));print({k:v.shape for k,v in R.items()},{k:len(v) for k,v in B.items()})
