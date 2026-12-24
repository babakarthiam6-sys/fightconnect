# Enlève le blanc resté entre les jambes et sous les bras de Rafa, transforme l'ombre grise en vraie ombre transparente, lisse les bords (×3)
import numpy as np
from PIL import Image
from scipy import ndimage as nd
K=3;vues=[];T={i:150 for i in range(1,7)}
for n in range(1,7):
    a=np.asarray(Image.open(f'../perso/pose{n}.png').convert('RGBA')).astype(float);h,w=a.shape[:2];rgb=a[...,:3].copy();al=a[...,3]/255
    mn=rgb.min(2);sat=rgb.max(2)-mn;lab,k=nd.label((mn>232)&(sat<10)&(al>.8));trou=np.zeros((h,w),bool);L=[]
    for i in range(1,k+1):
        m=lab==i;c=int(m.sum())
        if c<14:continue
        y,x=np.where(m);yy=y.mean()/h;mo=rgb[m].mean();q=np.percentile(rgb[m].min(1),50)
        if .2<yy<.905 and q>=250 and c>100 or (n==6 and .60<yy<.80 and x.mean()/w<.34 and c>=14):trou|=m;L.append((c,round(yy,2),round(x.mean()/w,2)))
    # ombre au sol : même gris que juste sous le trou des jambes
    g=max((m for m in L),key=lambda z:z[0]);yb=np.where(trou[int(h*.8):].any(1))[0].max()+int(h*.8);xc=int(np.median(np.where(trou[yb-3])[0]));co=np.median(rgb[yb+4:yb+9,xc-6:xc+7].reshape(-1,3),0)
    om=(np.abs(rgb-co).max(2)<13)&(al>.5)&(np.arange(h)[:,None]>h*.92);lo,ko=nd.label(om);om=np.isin(lo,[i for i in range(1,ko+1) if (lo==i).sum()>=150])
    # tout le clair relié au vide ou au trou (sans traverser un trait noir) fait partie du fond ou de l'ombre : les semelles, fermées par leur trait, restent
    cl=((mn>140)&(sat<20)&(al>.3))&(np.arange(h)[:,None]>h*.90);vide=nd.binary_dilation(al<.3);lc,kc=nd.label(cl)
    for i in range(1,kc+1):
        m=lc==i
        if (m&(om|trou|vide)).any() and not (m&(np.abs(rgb-255).max(2)<14)&~trou).sum()>120:om|=m&~trou
    z=nd.binary_dilation(trou,iterations=2)&(al>.5);z|=nd.binary_dilation(om,iterations=1)&(al>.5)&(sat<14)&(mn>150)
    t=1-mn/255;A=al.copy();A[z]=t[z]*al[z];C=rgb.copy();t3=np.maximum(t,1e-3)[...,None];C[z]=np.clip((rgb-(1-t3)*255)/t3,0,255)[z]
    C[om]=0;A[om]=(1-rgb[om].mean(1)/255)
    # bord extérieur : la couleur déborde d'abord, puis on lisse seulement le contour
    ix=nd.distance_transform_edt(al<.98,return_distances=False,return_indices=True);C=np.where((al<.98)[...,None]&~z[...,None],C[ix[0],ix[1]],C)
    up=lambda M,f:np.asarray(Image.fromarray(M.astype(np.float32),'F').resize((w*K,h*K),f))
    CU=np.stack([up(C[...,j],Image.LANCZOS) for j in range(3)],2).clip(0,255);AU=up(A,Image.BICUBIC).clip(0,1);SI=nd.gaussian_filter(up(al,Image.BICUBIC).clip(0,1),1.9);SI=np.clip((SI-.5)*2.4+.42,0,1);D=nd.gaussian_filter(AU,.7)
    F=np.minimum(D,np.where(up(nd.binary_erosion(al>.5,iterations=3).astype(float),Image.BILINEAR)>.5,1,SI));o=Image.fromarray(np.dstack([CU,F*255]).round().astype('uint8'),'RGBA');o.save(f'pose/pose{n}.png');print(n,'trous',L,'| ombre',co.round(),int(om.sum()),'px')
    for bg in((240,234,224),(31,84,64)):
        v=Image.new('RGBA',o.size,bg+(255,));v.alpha_composite(o);vues.append(v.convert('RGB').resize((w,h),Image.LANCZOS))
im=Image.new('RGB',(6*360,1260));[im.paste(v,((i//2)*360,(i%2)*630)) for i,v in enumerate(vues)];im.save('/tmp/claude-0/s/372812643381/scratchpad/propres.png')
