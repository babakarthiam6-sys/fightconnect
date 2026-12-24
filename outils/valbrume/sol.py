# VALBRUME : le sol, en vrais mètres. Boue scannée au milieu, feuilles et mousse sur les côtés, flaques, empreintes, feuilles mortes.
import numpy as np,math,os
import json
ICI=os.path.dirname(os.path.abspath(__file__))+'/'
def map_coordinates(T,c,order=1,mode=None):
    """lecture lissée d'un tableau qui se répète (remplace scipy, absent de Blender)"""
    h,w=T.shape;y,x=[np.asarray(v,float) for v in c];y0=np.floor(y).astype(np.int64);x0=np.floor(x).astype(np.int64);v=(y-y0).astype(np.float32);u=(x-x0).astype(np.float32)
    if order==1:
        a,b=y0%h,(y0+1)%h;p,q=x0%w,(x0+1)%w;return (T[a,p]*(1-u)+T[a,q]*u)*(1-v)+(T[b,p]*(1-u)+T[b,q]*u)*v
    k=lambda t:((1-t)**3/6,(3*t**3-6*t*t+4)/6,(-3*t**3+3*t*t+3*t+1)/6,t**3/6);ku,kv=k(u),k(v);r=0.          # courbe B-spline : très lisse
    for j in range(4):
        yy=(y0+j-1)%h
        for i in range(4):r=r+T[yy,(x0+i-1)%w]*(ku[i]*kv[j])
    return r
PR=np.load(ICI+'prep.npz');BF=json.load(open(ICI+'feuilles.json'))
D='/root/travail/untrusted/foret2/'
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
class Bruit:
    """bruit lisse et continu, valeurs ≈ -1..1"""
    def __init__(s,g,n=64):s.n=n;s.t=np.random.default_rng(g).uniform(-1,1,(n,n))
    def __call__(s,x,y,oct=1,r=.5):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));q=0.;a=1.;t=0.
        for i in range(oct):q=q+a*map_coordinates(s.t,[np.asarray(y)*2**i+17.3*i,np.asarray(x)*2**i+9.1*i],order=3,mode='grid-wrap');t+=a*a;a*=r
        return q/math.sqrt(t)*2.1
B1,B2,B3,B4,B5=[Bruit(i) for i in(3,14,25,36,47)]
xc=lambda y:.55*np.sin(np.asarray(y)*.21+.9)-.35+.10*np.sin(np.asarray(y)*.83)      # le milieu du sentier
EAU=-.105                                                                            # niveau de l'eau
FLAQUES=[(.55,-5.35,1.05,.80,.150),(-1.75,-4.0,.62,.95,.120),(1.75,-2.7,.85,1.25,.135),(-.25,.35,1.35,.62,.120),(1.55,3.1,1.3,1.1,.13),(-2.1,2.9,.9,.8,.12),(.2,-7.45,.7,.42,.12),(-.6,6.6,1.4,.9,.12)]
def larg(y):return 1.75+.35*B5(np.asarray(y)*.35,3.3)
def boue(x,y):
    """0 = feuilles, 1 = boue du sentier"""
    d=np.abs(x-xc(y))+.42*B2(x*.9,y*.9,3);return 1-ss(larg(y)*.72,larg(y)*1.32,d)
def macro(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);d=np.abs(x-xc(y));b=boue(x,y)
    z=.34*B1(x*.10,y*.10,2)*ss(1.5,6,d)+.10*B2(x*.38,y*.38,2)*ss(.8,3,d)+.32*ss(1.4,4.2,d)+.75*ss(5,16,d)-.055*b+.030*B3(x*1.35,y*1.35,3)
    for px,py,rx,ry,p in FLAQUES:
        q=np.hypot((x-px)/rx,(y-py)/ry)+.20*B4(x*1.7+px,y*1.7,3);z=z-p*(1-ss(.35,1.12,q))
    return z
def lire(T,x,y,t,rot=0.):
    c,s=math.cos(rot),math.sin(rot);u=(x*c-y*s)/t;v=(x*s+y*c)/t;h,w=T.shape;return map_coordinates(T,[((-v)%1)*h,(u%1)*w],order=1,mode='grid-wrap')      # v vers le haut
TT={}
def rel(n):
    if n not in TT:TT[n]=PR[n]
    return TT[n]
TUI=dict(boue=(1.6,.35),f2=(3.0,-.5),f3=(2.3,1.1))
def melange(x,y):
    b=boue(x,y);m=ss(-.15,.55,B4(x*.42,y*.42,3)+.25*ss(1.2,3.5,np.abs(x-xc(y))));return b,m             # m : mousse et brindilles (f2) contre litière sombre (f3)
# empreintes : les bottes de l'humain (il vient de nous) et les pointes du Rampant
def empreintes(hx,hy):
    L=[];y=-9.6;i=0
    while y<hy-.25:
        k=1 if i%2 else -1;x=hx+(xc(y)-xc(hy))*.55+.10*k+.03*math.sin(i*2.1);L.append((x,y,.06*math.sin(i),k));y+=.66+.05*math.sin(i*1.7);i+=1
    return L
def botte(u,v,k):
    """creux d'une botte ; u en travers, v vers l'avant (mètres)"""
    c=.012*k*np.sin(np.clip(v/.15,-1,1)*1.2);w=np.where(v>-.02,.050,.040)+.008*np.cos(v*20);d=np.hypot((u-c)/w,np.where(v>0,v/.165,v/.135));cr=(.72+.28*np.sign(np.sin(v*190)))*(np.abs(v+.045)>.016)
    return -.030*(1-ss(.78,1.02,d))*(.75+.25*cr)+.011*np.exp(-((d-1.17)/.13)**2)
PAS=[]
TROUS=[]
def hauteur(x,y,fin=True):
    x=np.asarray(x,float);y=np.asarray(y,float);z=macro(x,y);b,m=melange(x,y)
    if fin:
        z=z+b*.0135*lire(rel('boue'),x,y,*TUI['boue'])+(1-b)*(m*.017*lire(rel('f2'),x,y,*TUI['f2'])+(1-m)*.0125*lire(rel('f3'),x,y,*TUI['f3']))
        for px,py,a,k in PAS:
            q=(np.abs(x-px)<.3)&(np.abs(y-py)<.35)
            if q.any():c,s=math.cos(a),math.sin(a);u=(x[q]-px)*c+(y[q]-py)*s;v=-(x[q]-px)*s+(y[q]-py)*c;z[q]+=botte(u,v,k)*(.25+.75*b[q])
        for px,py,r,p in TROUS:
            q=np.hypot(x-px,y-py);z=z-p*(1-ss(.25,1.,q/r))+p*.30*np.exp(-((q/r-1.25)/.25)**2)
    return z
def feuilles(n,g,boite,dens,taille=(.055,.105)):
    """positions au hasard selon une densité dens(x,y) dans 0..1"""
    r=np.random.default_rng(g);P=[]
    while sum(len(p) for p in P)<n:
        x=r.uniform(boite[0],boite[1],n*2);y=r.uniform(boite[2],boite[3],n*2);k=r.uniform(0,1,n*2)<dens(x,y);P.append(np.stack([x[k],y[k]],1))
    P=np.concatenate(P)[:n];return P,r.uniform(*taille,n),r.uniform(0,2*np.pi,n),r
decoupe=lambda num:BF[num]            # chaque feuille d'une planche : u0,v0,u1,v1,largeur,hauteur
if __name__=='__main__':
    X,Y=np.meshgrid(np.linspace(-6,6,900),np.linspace(-10,10,1500));PAS=empreintes(-.95,-2.2);Z=hauteur(X.copy(),Y.copy());print('z',Z.min().round(3),Z.max().round(3),'eau %',round(float((Z<EAU).mean()*100),1));print({k:len(decoupe(k)) for k in('011','012','030')})
    import cv2
    im=np.clip((Z+.3)/.8,0,1);im=np.dstack([im]*3);im[Z<EAU]=(.7,.45,.2);im[...,1]*=1-.4*melange(X,Y)[0];cv2.imwrite('/tmp/claude-0/s/372812643381/scratchpad/sol_plan.jpg',(im[::-1]*255).astype(np.uint8))
