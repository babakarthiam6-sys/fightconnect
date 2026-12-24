import pickle,numpy as np,warnings,sys;warnings.filterwarnings('ignore');sys.path.insert(0,'/tmp/claude-0/s/372812643381/scratchpad')
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold,cross_val_predict
import importlib.util,re
s=open('/tmp/claude-0/s/372812643381/scratchpad/sang6.py').read();exec(s[:s.index("B='/root")])
EP,GP,EN,GN,IN,IP=pickle.load(open('sang_b.pkl','rb'));XP,TP=pickle.load(open('sang6_pos.pkl','rb'));bon=[i for i,t in enumerate(TP) if i not in(15,16,18)];XP=XP[bon]
k=[i for i,g in enumerate(GN) if g not in('tourn','armurerie')];EN=EN[k];GN=[GN[i] for i in k]
B='/root/travail/2412/';A='/root/travail/2512/'
for n,f in(('tourn6',B+'tourniquet/tourniquet_v6.mp4'),('armur5',B+'armurerie/armurerie_v5.mp4')):
    C=crops(f,None,None,5);X=l._embed([c[2] for c in C]);EN=np.concatenate([EN,X]);GN+=[n]*len(X);print(n,len(X),flush=True)
z=np.load('/root/outils/sang_modele.npz');X=np.concatenate([EP]+[XP]*4+[EN]);y=np.r_[np.ones(len(EP)+4*len(XP)),np.zeros(len(EN))];G=np.array(list(GP)+['tourn5']*4*len(XP)+GN);g=np.unique(G,return_inverse=True)[1]
M=LogisticRegression(C=10,max_iter=4000,class_weight='balanced');p=cross_val_predict(M,X,y,groups=g,cv=GroupKFold(10),method='predict_proba')[:,1];q=100*X@z['mots'].T;q=np.exp(q-q.max(1,keepdims=True));q=q[:,:int(z['n'])].sum(1)/q.sum(1)
jeu=np.isin(G,['tourn6','armur5','bruit','ghost','gorani','immeuble','neutre','x01'])
for a,b in((.7,.4),(.8,.4),(.85,.4),(.9,.4),(.95,.4)):k=(p>a)&(q>b);print(f'p>{a} z>{b} : sang {k[y==1].mean():.3f} (clip de ce soir, jamais vu : {k[G=="tourn5"].mean():.2f}) | faux jeu {k[(y==0)&jeu].mean():.4f} | faux dessins {k[(y==0)&~jeu].mean():.4f}')
M.fit(X,y);np.savez('/root/outils/sang_modele.npz',w=M.coef_[0].astype(np.float32),b=np.float32(M.intercept_[0]),mots=z['mots'],n=z['n']);print('modèle enregistré')
