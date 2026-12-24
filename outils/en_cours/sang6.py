"""Réapprendre avec les bonnes étiquettes : les taches du clip tourniquet v5 sont du VRAI sang."""
import sys,pickle,numpy as np,cv2,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'/root/outils')
import loupe as l
def crops(f,a=None,d=None,fps=6,l_=540,h_=960):
    R=[]
    for i,im in enumerate(l.images(f,a,d,f"fps={fps},scale=540:960:flags=area",540,960)):
        for t,x,y,w,h in l.zones_rouges(im):
            c=max(110,2.2*max(w,h));x0,y0=int(max(0,min(540-c,x+w/2-c/2))),int(max(0,min(960-c,y+h/2-c/2)));R.append(((a or 0)+i/fps,y+h/2,im[y0:int(y0+c),x0:int(x0+c)]))
    return R
B='/root/travail/2412/';z=np.load('/root/outils/sang_modele.npz')
def sens(X):q=100*X@z['mots'].T;q=np.exp(q-q.max(1,keepdims=True));return q[:,:int(z['n'])].sum(1)/q.sum(1)
P=[r for r in crops(B+'tourniquet/tourniquet_v5.mp4',3.8,.9,12) if r[1]>330]+[r for r in crops(B+'tourniquet/tourniquet_v5.mp4',10.2,2.5,8) if r[1]>430]
X=l._embed([r[2] for r in P]);q=sens(X);k=[i for i in range(len(P)) if q[i]>.5];print('candidats',len(P),'gardés',len(k));S=[]
for i in k[:60]:c=cv2.resize(P[i][2],(110,110));cv2.putText(c,f'{P[i][0]:.1f} {q[i]:.2f}',(2,12),0,.36,(0,255,255),1);S.append(c)
S+=[np.zeros((110,110,3),np.uint8)]*(-len(S)%15);cv2.imwrite('sang6.jpg',np.vstack([np.hstack(S[i:i+15]) for i in range(0,len(S),15)]));pickle.dump((X[k],[P[i][0] for i in k]),open('sang6_pos.pkl','wb'))
