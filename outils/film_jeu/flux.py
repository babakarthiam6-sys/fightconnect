# Fabrique les images qui manquent entre deux images calculées (mouvement estimé dans les deux sens). flux.py PLAN a b -> annonce/PLAN_iii_f.png ; flux.py test PLAN i (compare avec la vraie image i)
import sys,os,cv2,numpy as np
IM='/root/travail/monstres/film/annonce/'
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(0);D.setGradientDescentIterations(40);D.setVariationalRefinementIterations(8)
def flot(a,b):return D.calc(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),None)
def milieu(a,b,t=.5):
    h,w=a.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));f01=flot(a,b);f10=flot(b,a)
    t0=-(1-t)*t*f01+t*t*f10;t1=(1-t)**2*f01-t*(1-t)*f10;w_=lambda im,f:cv2.remap(im,X+f[...,0].astype(np.float32),Y+f[...,1].astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    A,B=w_(a,t0).astype(np.float32),w_(b,t1).astype(np.float32);e=np.abs(A-B).mean(2);e=cv2.GaussianBlur(e,(0,0),2)
    # là où les deux ne sont pas d'accord (chose cachée puis visible) : prendre celle dont le mouvement est cohérent
    c01=np.linalg.norm(f01+w_(f10,f01),axis=2);c10=np.linalg.norm(f10+w_(f01,f10),axis=2);ca=w_(c01.astype(np.float32),t0);cb=w_(c10.astype(np.float32),t1);wa=1/(.3+ca);wb=1/(.3+cb);k=(wa/(wa+wb));k=cv2.GaussianBlur(k,(0,0),1.5);m=np.clip((e-8)/18,0,1);k=.5*(1-m)+k*m;k=k[...,None]
    return np.clip(A*k+B*(1-k),0,255).astype(np.uint8),float(e.mean()),float((e>25).mean()*100)
lit=lambda p,i:cv2.imread(IM+f'{p}_{i:03d}.png')
if __name__=='__main__':
    if sys.argv[1]=='test':
        p,i=sys.argv[2],int(sys.argv[3]);a,b,v=lit(p,i-1),lit(p,i+1),lit(p,i);m,e,o=milieu(a,b);d=np.abs(m.astype(int)-v).mean(2);print('écart moyen',round(d.mean(),2),'sur 255 ; pixels très faux',round((d>40).mean()*100,2),'% ; écart entre les deux voisines',round(np.abs(a.astype(int)-b).mean(),2))
        cv2.imwrite(sys.argv[4],np.hstack([a,m,v,cv2.applyColorMap(np.clip(d*4,0,255).astype(np.uint8),cv2.COLORMAP_INFERNO)]))
    else:
        p,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R=[i for i in range(a,b) if os.path.exists(IM+f'{p}_{i:03d}.png')];n=0;pire=(0,0)
        for i in range(a,b):
            if i in R:continue
            g=[r for r in R if r<i];d=[r for r in R if r>i]
            if not g or not d:print('bord manquant',i);continue
            g,d=g[-1],d[0];m,e,o=milieu(lit(p,g),lit(p,d),(i-g)/(d-g));cv2.imwrite(IM+f'{p}_{i:03d}_f.png',m);n+=1;pire=max(pire,(round(o,2),i))
        print(p,n,'images fabriquées ; pire désaccord',pire)
