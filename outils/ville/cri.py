# « Buuuuut ! » : on prend un « But ! » bien dit et on tient la voyelle, avec la voix qui monte, vibre et redescend (WORLD)
import numpy as np,soundfile as sf,pyworld as pw
x,sr=sf.read('vq/but/b_5.wav');x=(x if x.ndim==1 else x.mean(1)).astype(np.float64);x=x[int(1.27*sr):int(2.32*sr)].copy(order='C')
P=5.;f,t=pw.harvest(x,sr,f0_floor=90,f0_ceil=800,frame_period=P);sp=pw.cheaptrick(x,f,t,sr);ap=pw.d4c(x,f,t,sr)
fq=np.arange(sp.shape[1])*sr/2/(sp.shape[1]-1);b=lambda a,c:sp[:,(fq>=a)&(fq<c)].sum(1)+1e-12
e=10*np.log10(sp.sum(1)+1e-12);u=10*np.log10(b(1500,2300)/b(550,1050));ok=(e>e.max()-10)&(u>6)&(f>0)
r=[];k=0
while k<len(ok):
    if ok[k]:
        j=k
        while j<len(ok) and ok[j]:j+=1
        r.append((j-k,k,j));k=j
    else:k+=1
n,a,z=max(r);print('voyelle',round(a*P/1000,2),'→',round(z*P/1000,2),'s, hauteur',round(np.median(f[a:z])),'Hz, u =',round(np.median(u[a:z]),1),'dB')
a0,z0=a+int(n*.25),a+int(n*.8);T=1.75;m=int(T*1000/P);s=np.arange(m)*P/1000
tri=np.abs(((np.arange(m)*.33/(z0-a0))%2)-1);ix=a0+(1-tri)*(z0-a0-1)                       # va-et-vient lent dans le milieu de la voyelle : jamais deux fois la même boucle
I=np.concatenate([np.arange(0,a0),ix,np.arange(z0,len(f))]);lo=np.floor(I).astype(int).clip(0,len(f)-1);hi=(lo+1).clip(0,len(f)-1);w=(I-lo)[:,None]
S=np.exp(np.log(sp[lo]+1e-14)*(1-w)+np.log(sp[hi]+1e-14)*w);A=ap[lo]*(1-w)+ap[hi]*w
h=np.median(f[a0:z0]);F=f[lo].copy();rg=np.random.default_rng(4);drift=np.convolve(rg.normal(0,1,m+80),np.ones(80)/80,'same')[:m]*.03
c=h*(1+.13*(1-np.exp(-s*7))-.20*np.clip((s-T+.55)/.55,0,1)**1.6+drift)*(1+.022*np.clip((s-.3)*2.5,0,1)*np.sin(2*np.pi*5.6*s+.6*np.sin(3*s)))
F[a0:a0+m]=c;q=a0+m;vo=F[q:]>0;F[q:][vo]=F[q:][vo]/max(h,1)*c[-1]
g=np.ones(len(F));g[a0:a0+m]=1+.12*np.sin(2*np.pi*5.6*s)*.5-.25*np.clip((s-T+.4)/.4,0,1)
y=pw.synthesize(np.ascontiguousarray(F),np.ascontiguousarray(S*g[:,None]**2),np.ascontiguousarray(A),sr,P);y=y/np.abs(y).max()*.9
sf.write('vq/c1_cri.wav',y,sr);print('durée',round(len(y)/sr,2),'s')
