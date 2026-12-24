# Après le rendu : vrais rayons de soleil dans la brume (carte d'ombre + marche le long du regard), nappe de brume au sol, halo, grain. Sortie en EXR linéaire puis vernis.py (AgX).
import sys,os,math,json,numpy as np,cv2,OpenEXR
sys.path.insert(0,'/root/travail/roblox/art/valbrume');import sol
E=os.environ.get;F=lambda k,d:float(E(k,d))
def lire(f):
    with OpenEXR.File(f,separate_channels=True) as e:
        R={k:np.array(v.pixels,np.float32) for q in e.parts for k,v in q.channels.items()}
    return R
def choisir(R,fin):return next(R[k] for k in R if k.endswith(fin))
f_im,f_om,sortie=sys.argv[1:4];R=lire(f_im);im=np.dstack([choisir(R,'Combined.'+c) for c in 'RGB']);z=[R[k] for k in R if 'Depth' in k][0];mi=[R[k] for k in R if 'Mist' in k][0];H,W=z.shape
M=json.load(open(f_om+'.json'));O=lire(f_om);zo=[O[k] for k in O if 'Depth' in k][0];C=json.load(open(f_im+'.json')) if os.path.exists(f_im+'.json') else M['camera']
z=np.where(z>1e4,400.,z);d_=np.where(mi<.999,mi*100.,np.minimum(z,400.));z=np.where(np.abs(d_-z)<.25*z,d_,z)              # bords adoucis
# --- regard de chaque pixel (à demi-taille : les rayons sont doux) ---
k=max(1,round(W/540));w,h=W//k,H//k;zp=cv2.resize(z,(w,h),interpolation=cv2.INTER_AREA);R3=np.array(C['rot']);P0=np.array(C['pos']);ty=.5*36/C['focale'];tx=ty*W/H;u=((np.arange(w)+.5)/w*2-1)*tx;v=(1-(np.arange(h)+.5)/h*2)*ty;U,V=np.meshgrid(u,v);D=np.stack([U,V,-np.ones_like(U)],-1);n=np.linalg.norm(D,axis=-1);D=(D/n[...,None])@R3.T;dist=zp*1.0
S=np.array(M['soleil']);ex,ey=np.array(M['ex']),np.array(M['ey']);Oc=np.array(M['centre']);lw,lh=M['largeur'],M['hauteur'];ho,wo=zo.shape
def soleil(P):
    q=P-Oc;a=(q@ex/lw+.5)*wo;b=(.5-q@ey/lh)*ho;p=-(q@S);r=0.                                                             # p : profondeur depuis la caméra du soleil
    for da,db in((-.7,-.4),(.5,-.8),(.8,.5),(-.4,.8)):
        i=np.clip((b+db*F('FLOU',1.2)).astype(np.int32),0,ho-1);j=np.clip((a+da*F('FLOU',1.2)).astype(np.int32),0,wo-1);r=r+(p<zo[i,j]+.25)
    ok=(a>0)&(a<wo-1)&(b>0)&(b<ho-1);return np.where(ok,r/4,.6)
B=sol.Bruit(91);B_=sol.Bruit(92)
def dens(P):
    x,y,zz=P[...,0],P[...,1],P[...,2];return (1.12-.45*sol.ss(.2,14,zz))*(1+.38*B(x*.13+zz*.05,y*.13+zz*.09,2))
def sol_brume(P):
    x,y,zz=P[...,0],P[...,1],P[...,2];b=B_(x*.16,y*.16,3);b2=B(x*.6+zz*.8,y*.6,2);return np.clip(.55+.75*b+.35*b2,0,None)*np.exp(-np.clip(zz-.15,0,None)/(.55+.55*np.clip(b,0,1)))*sol.ss(3.5,11,y+9.3)
g=F('G_',.62);cs=D@S;ph=(1-g*g)/np.power(1+g*g-2*g*cs,1.5)/(4*math.pi);sg=F('SIG',.028);sb=F('NAPPE',.055);N=int(F('PASN',110));t0,t1=.6,95.;e=t0*(t1/t0)**(np.linspace(0,1,N+1));r=np.random.default_rng(1);jit=r.random((h,w)).astype(np.float32);L=np.zeros((h,w),np.float32);T=np.ones((h,w),np.float32);LG=np.zeros((h,w),np.float32);TG=np.ones((h,w),np.float32)
cache=sortie+'.marche.npz'
if os.path.exists(cache) and not E('REFAIRE'):
    q_=np.load(cache);L,LG,TG=q_['L'],q_['LG'],q_['TG'];N=0
for i in range(N):
    a,b=e[i],e[i+1];t=a+(b-a)*jit;ok=(t<dist);dt=(b-a)
    if not ok.any():break
    P=P0+D[ok]*t[ok][:,None];s=dens(P)*sg;V_=soleil(P);Tk=T[ok];L[ok]+=V_*s*ph[ok]*Tk*dt;T[ok]=Tk*np.exp(-s*dt)
    if P[:,2].min()<4:sb_=sol_brume(P)*sb;Tg=TG[ok];LG[ok]+=sb_*Tg*dt*(.55+.45*V_);TG[ok]=Tg*np.exp(-sb_*dt)
if N:np.savez(cache,L=L,LG=LG,TG=TG)
for A in(L,):cv2.GaussianBlur(A,(0,0),F('DOUX',1.1),dst=A)
LG=cv2.GaussianBlur(LG,(0,0),1.6);TG=cv2.GaussianBlur(TG,(0,0),1.1);gr=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);L,LG,TG=gr(L),gr(LG),gr(TG)
sc=np.array([1.,.80,.53]);am=np.array([float(x) for x in E('COUL_NAPPE','.47,.385,.255').split(',')])
im=im*TG[...,None]+LG[...,None]*am+L[...,None]*sc*F('RAYONS',9.2)
# --- halo de l'objectif ---
ha=np.maximum(im-F('SEUIL_H',.9),0);h_=sum(cv2.GaussianBlur(ha,(0,0),s_*W/1080)*q for s_,q in((6,.30),(22,.22),(70,.18)));im=im+h_*F('HALO',.55)
yy,xx=np.mgrid[0:H,0:W];vi=1-F('VIGNETTE',.30)*np.clip(((xx/W-.5)/.62)**2+((yy/H-.46)/.68)**2,0,1.6)**1.3*.9;im=im*vi[...,None]
gn=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32),(0,0),.7);im=im*(1+gn*F('GRAIN',.020))[...,None]
im=np.maximum(im,0).astype(np.float32);OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':im}).write(sortie);print('rayons',L.max().round(4),'nappe',LG.max().round(3),'image',np.percentile(im,[5,50,95,99.5]).round(3))
