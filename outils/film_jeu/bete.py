# Monstre RÉEL et SAUVAGE (Mbaye, 24/12 : « plus proche de la réalité, plus sauvage, pas un dessin pour enfants »)
# Mille-pattes géant dressé, vraie forêt (scans Poly Haven, CC0), rendu Cycles. Tout est calculé ici : rien n'est copié.
import bpy,bmesh,math,os,sys,numpy as np
from mathutils import Vector
R='/root/travail/untrusted/scans/';rng=np.random.default_rng(4);E=os.environ.get
T=float(E('T',0));B={}
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def add(m,V,F,K=None):
    b=B.setdefault(m,dict(v=[],f=[],k=[],n=0));V=np.asarray(V,float).reshape(-1,3);b['v'].append(V);b['f'].append(np.asarray(F,int)+b['n']);b['k'].append(np.zeros(len(V)) if K is None else np.asarray(K,float).ravel());b['n']+=len(V)
def grid(m,P,K=None,close=False):
    a,n=P.shape[:2];i=np.arange(a-1)[:,None];j=np.arange(n if close else n-1)[None];p=i*n+j;q=i*n+(j+1)%n
    add(m,P,np.stack([p,q,q+n,p+n],-1).reshape(-1,4),K)
def shell(m,top,bot,K):  # plaque épaisse : dessus + dessous, bords fermés
    P=np.concatenate([top,bot[::-1]],0);k=np.concatenate([K,K[::-1]],0);grid(m,P.transpose(1,0,2),k.T,True)
def cr(P,n):
    P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None];a,b,c,d=Q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
def frames(p,d0):
    t=nz(np.gradient(p,axis=0));D=np.zeros_like(p);d=np.asarray(d0,float)
    for i in range(len(p)):
        d=d-t[i]*d.dot(t[i]);d=d/max(np.linalg.norm(d),1e-9);D[i]=d
    return t,D,np.cross(t,D)
def tube(m,p,r,n=12,K=None,d0=(.13,.2,1.)):
    p=np.asarray(p,float);r=np.broadcast_to(np.asarray(r,float),(len(p),));t,D,S=frames(p,d0);a=np.linspace(0,2*np.pi,n,endpoint=False)
    P=p[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*D[:,None]+np.sin(a)[None,:,None]*S[:,None])
    grid(m,P,None if K is None else np.repeat(np.asarray(K,float)[:,None],n,1),True);return P
def cones(m,o,d,l,r,k=0):
    o=np.asarray(o,float);d=nz(np.asarray(d,float));N=len(o);h=np.where(np.abs(d[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]);x=nz(np.cross(d,h));y=np.cross(d,x);r=np.broadcast_to(r,(N,))[:,None];l=np.broadcast_to(l,(N,))[:,None]
    V=np.stack([o+x*r,o-.5*x*r+.87*y*r,o-.5*x*r-.87*y*r,o+d*l],1).reshape(-1,3);b=np.arange(N)[:,None]*4
    add(m,V,np.concatenate([b+[[0,1,3,3]],b+[[1,2,3,3]],b+[[2,0,3,3]]],0),np.full(4*N,k))
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
# ---------- colonne : vient du fond, se dresse face à nous ----------
w=.05*math.sin(T*2.1);w2=.04*math.sin(T*1.3+1)
C=[(1.75,5.4,.16),(.95,4.1,.22),(-.55,3.1,.26),(-.95,2.0,.29),(-.25,1.15,.33),(.28,.78,.62),(.33+w*.4,.62,1.12),(.20+w*.8,.38,1.62),(.05+w,.02,1.98+w2),(-.02+w,-.36,2.04+w2)]
p=cr(C,60);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];L=s[-1];g=np.linspace(0,L,900);p=np.stack([np.interp(g,s,p[:,i]) for i in range(3)],1);t,D,S=frames(p,(0,0,1))
cib=nz(np.array([float(E('TORS',-.30)),1.,.15]));k=(sm(.55,.72,g/L)*(1-sm(.93,1.0,g/L)))[:,None];D=D*(1-k)+cib*k;D=nz(D-t*(D*t).sum(1,keepdims=True));S=np.cross(t,D)
def at(x):
    i=np.clip(np.asarray(x)/L*(len(g)-1),0,len(g)-1);a=i.astype(int);b=np.minimum(a+1,len(g)-1);f=(i-a)[...,None];q=lambda M:M[a]*(1-f)+M[b]*f
    return q(p),nz(q(t)),nz(q(D)),nz(q(S))
wid=lambda x:.10+.20*sm(0,.5,x/L)+.035*sm(.55,.85,x/L)-.07*sm(.9,1,x/L)
SP=.262;cs=np.arange(.2,L-.06,SP);NS=len(cs)
# peau continue entre les plaques
x=np.linspace(.02,L-.02,700);P0,T0,D0,S0=at(x);a=np.linspace(0,2*np.pi,72,endpoint=False);W=wid(x)*(.93-.075*np.abs(np.cos(np.pi*(x-.2)/SP))**6)
grid('peau',P0[:,None]+W[:,None,None]*(np.sin(a)[None,:,None]*S0[:,None]+.72*np.cos(a)[None,:,None]*D0[:,None]),None,True)
el=lambda q,e:np.sign(q)*np.abs(q)**(2/e)
for i,c in enumerate(cs):
    W=float(wid(c));dr=float(sm(.62,.74,c/L))  # dr = partie dressée
    # plaque du dos
    u=np.linspace(-1,1,61);v=np.linspace(0,1,22);U,Vv=np.meshgrid(u,v);xs=c+SP*(.52-1.06*Vv-.30*Vv*np.abs(U)**5);P1,T1,D1,S1=at(xs);th=U*np.radians(104)
    lift=.010+.050*Vv**1.5+.016*sm(.86,1,Vv)+.03*np.exp(-(U/.06)**2)*(.25+.75*Vv)-.011*np.exp(-((np.abs(U)-.43)/.028)**2)+.022*sm(.80,1,np.abs(U))
    lift=lift*(1-.6*sm(.93,1,np.abs(U)))
    sh=lambda e:P1+(el(np.sin(th),2.35)*(W+e))[...,None]*S1+(el(np.cos(th),2.35)*(.70*W+e))[...,None]*D1
    K=np.maximum(sm(.80,1,Vv),sm(.86,1,np.abs(U)));shell('plaque',sh(lift),sh(lift-.026*(1-U**8)*(.35+.65*(1-np.abs(2*Vv-1)**6))),K)
    # plaque du ventre
    u=np.linspace(-1,1,33);v=np.linspace(0,1,14);U,Vv=np.meshgrid(u,v);xs=c+SP*(.46-.93*Vv);P1,T1,D1,S1=at(xs);th=np.pi+U*np.radians(60);lift=.004+.020*Vv**1.4-.010*np.exp(-(U/.05)**2)
    sh=lambda e:P1+(np.sin(th)*(W*.95+e))[...,None]*S1+(np.cos(th)*(.70*W+e))[...,None]*D1;shell('ventre',sh(lift),sh(lift-.016*(1-U**8)),np.maximum(sm(.78,1,Vv),sm(.85,1,np.abs(U))))
    n=26;uu=rng.uniform(-1,1,n);uu=np.sign(uu)*(.62+.36*np.abs(uu));q1,q2,q3,q4_=at(c+SP*rng.uniform(-.42,.38,n));aa=np.pi+uu*np.radians(60);nn_=np.sin(aa)[:,None]*q4_+np.cos(aa)[:,None]*q3;cones('griffe',q1+np.sin(aa)[:,None]*(W*.95+.004)*q4_+np.cos(aa)[:,None]*(.70*W+.004)*q3,nn_-q2*.8,rng.uniform(.012,.034,n),rng.uniform(.004,.008,n),.3)
    P1,T1,D1,S1=[q[0] for q in at(np.array([c-SP*.55]))];Pc,Tc,Dc,Sc=[q[0] for q in at(np.array([c]))]
    for sg in(-1,1):
        # épines des côtés
        o=P1+sg*S1*(W+.02)-D1*.10*W;l=.10+.05*rng.random()+.05*dr;q=np.array([o,o+sg*S1*l*.45-T1*l*.25,o+sg*S1*l*.75-T1*l*.85+D1*.02]);q=cr(q,5);tube('griffe',q,np.linspace(.026,.001,len(q)),8,np.linspace(.6,0,len(q)))
        # pattes
        ph=math.sin(i*1.15+(0 if sg>0 else 1.7)+T*5);b=np.radians(112);o=Pc+sg*Sc*math.sin(b)*W*.93+Dc*math.cos(b)*W*.66
        if dr<.5:
            q1=o+sg*Sc*.21+np.array([0,0,.11])+Tc*.08*ph;q2=o+sg*Sc*.40+Tc*.15*ph;q2[2]=.15;q3=o+sg*Sc*.50+Tc*.19*ph;q3[2]=.035;q4=q3+sg*Sc*.055+Tc*.03;q4[2]=-.01
        else:
            up=sm(.74,.97,c/L);q1=o+sg*Sc*(.23+.05*ph)-Dc*.05+Tc*(.10+.10*up);q2=o+sg*Sc*(.43+.03*ph)-Dc*(.17+.04*ph)+Tc*(.10+.17*up);q3=o+sg*Sc*(.45-.05*up)-Dc*(.36+.05*ph)+Tc*(.02+.12*up);q4=o+sg*Sc*(.37-.05*up)-Dc*(.47+.05*ph)+Tc*(-.05+.06*up)
        J=[o,q1,q2,q3,q4];pt=[];ra=[];kk=[]
        for j in range(4):
            z=np.linspace(0,1,9);r0=[.047,.037,.028,.017][j]*(.75+.25*W/.3);A,Bb=J[j],J[j+1];bow=np.cross(Bb-A,Tc);bow=bow/max(np.linalg.norm(bow),1e-6)*(.012 if j<3 else .02)*sg
            pt.append(A+(Bb-A)*z[:,None]*.985+bow*np.sin(np.pi*z)[:,None]);ra.append(r0*(.70+.42*z**.8)*(1-.45*sm(.93,1,z)) if j<3 else r0*(1-z)**.8+.0008);kk.append(sm(.55,1,z)*.9 if j<3 else 1.4+0*z)
        Q=np.vstack(pt);ra=np.hstack(ra);kk=np.hstack(kk);tube('patte',Q,ra,14,kk)
        n=46;ii=rng.integers(1,len(Q)-6,n);d=nz(rng.normal(size=(n,3)));tg=nz(np.gradient(Q,axis=0))[ii];d=nz(d-tg*(d*tg).sum(1,keepdims=True));cones('poil',Q[ii]+d*ra[ii][:,None]*.9,d+tg*.8,rng.uniform(.012,.034,n),.0011)
        e=[8,17,26];d=nz(-np.cross(nz(np.gradient(Q,axis=0))[e],Tc)*sg);cones('griffe',Q[e]+d*ra[e][:,None]*.7,d+nz(np.gradient(Q,axis=0))[e]*.7,[.045,.036,.028],[.009,.007,.005],.2)
# ---------- tête ----------
H,F,Uh,Sd=[q[0] for q in at(np.array([L]))];F=nz(np.array([-.05+w*1.2,-1,-.30]));Uh=nz(np.array([0,0,1.])-F*F[2]);Sd=np.cross(F,Uh);H=H+F*.05
hp=lambda x,y,z:H+np.multiply.outer(x,Sd)+np.multiply.outer(y,F)+np.multiply.outer(z,Uh)
la=np.linspace(-np.pi/2,np.pi/2,70);lo=np.linspace(0,2*np.pi,120,endpoint=False);LA,LO=np.meshgrid(la,lo,indexing='ij');X=np.cos(LA)*np.sin(LO);Y=np.cos(LA)*np.cos(LO);Z=np.sin(LA)
hx=el(X,2.3)*(.335-.05*Y);hy=el(Y,2.2)*(.30+.03*np.cos(2*LO));hz=np.where(Z>0,Z*.165,Z*.05)
hz=hz+.040*np.exp(-((np.abs(X)-.62)/.16)**2-((Y-.42)/.30)**2)*(Z>-.1)-.022*np.exp(-(X/.045)**2)*sm(-.9,.6,Y)*(Z>0)-.014*np.exp(-((np.abs(X)-.34)/.035)**2)*(Z>0)*sm(.5,-.2,Y)+.02*np.exp(-((Y+.78)/.10)**2)*(Z>0)
hy=hy-.045*np.exp(-(X/.16)**2)*sm(.55,1,Y)
grid('plaque',hp(hx,hy,hz+.02),np.clip(sm(.80,1,np.abs(Y))*.9+sm(.88,1,np.abs(X))*.8,0,1),True)
# dessous de la tête, lèvre, gorge, dents
grid('ventre',hp(el(X,2.2)*.285,Y*.25-.03,np.where(Z>0,Z*.05,Z*.17)-.05),.3*np.ones_like(X),True)
op=.5+.5*math.sin(T*3.1+.6);mr=.118+.018*op;mc=np.array([0,.235,-.105]);ax=nz(np.array([0,1,-.42]));au=nz(np.array([0,.42,1]))
def bo(r,a,dp):  # anneau de la bouche : rayon, angle, profondeur
    q=np.multiply.outer(np.cos(a)*r*1.12,[1.,0,0])+np.multiply.outer(np.sin(a)*r,au)-np.multiply.outer(dp*np.ones_like(a),ax)+mc;return H+q[...,0:1]*Sd+q[...,1:2]*F+q[...,2:3]*Uh
a=np.linspace(0,2*np.pi,96,endpoint=False);rows=[];kk=[]
for r,dp,k in[(1.62,.075,0),(1.50,.030,.1),(1.32,-.004,.2),(1.15,-.016,.35),(1.02,-.004,.5),(.93,.030,.6),(.84,.075,.75),(.72,.13,.9),(.55,.20,1),(.30,.27,1),(.02,.30,1)]:
    rows.append(bo(mr*r*(1+.035*np.sin(a*9)+.02*np.sin(a*23+1)),a,dp));kk.append(np.full(96,k))
grid('chair',np.stack(rows),np.stack(kk),True)
for r,dp,n,l in[(1.03,.004,19,.075),(.88,.055,17,.066),(.72,.115,13,.055)]:
    for j in range(n):
        q=2*np.pi*(j+.5*rng.random())/n+dp*9;ln=l*rng.uniform(.75,1.15);b=np.array([q]);A=bo(mr*r,b,dp)[0];M=bo(mr*r*.80,b,dp-ln*.55)[0];Z_=bo(mr*r*.42,b,dp-ln*.50)[0];q=cr([A,M,Z_],5);tube('dent',q,np.linspace(.0105,.0006,len(q)),7,np.linspace(1,0,len(q)))
# crocs-pinces (les deux grandes faucilles)
for sg in(-1,1):
    o=.045*op;q=np.array([(.17,-.06,-.13),(.335,.05,-.17),(.425+o,.24,-.215),(.375+o,.46,-.285),(.225+o*.9,.60,-.355),(.075+o*.8,.64,-.42)]);q=cr(q*[sg,1,1],12);Q=hp(q[:,0],q[:,1],q[:,2]) if False else H+q[:,:1]*Sd+q[:,1:2]*F+q[:,2:3]*Uh
    z=np.linspace(0,1,len(Q));r=np.interp(z,[0,.12,.3,.5,.75,.92,1],[.095,.135,.112,.076,.040,.015,.0008])*(1+.05*np.sin(z*30)*(z<.5));tube('patte',Q,r,26,.25+1.6*sm(.30,.66,z),d0=(0,0,1.))
    tg=nz(np.gradient(Q,axis=0));inn=nz(np.cross(tg,Uh)*(-sg));ii=np.linspace(30,54,8).astype(int);cones('griffe',Q[ii]+inn[ii]*r[ii][:,None]*.8,inn[ii]+tg[ii]*.25,np.linspace(.05,.018,8),np.linspace(.014,.005,8),0)
    n=150;ii=rng.integers(3,42,n);d=nz(rng.normal(size=(n,3)));d=nz(d-tg[ii]*(d*tg[ii]).sum(1,keepdims=True));cones('poil',Q[ii]+d*r[ii][:,None]*.95,d+tg[ii]*.6,rng.uniform(.015,.045,n),.0012)
    # palpes
    q=cr(np.array([(.12,.12,-.17),(.19,.27,-.25),(.145,.40,-.235),(.07,.43,-.20)])*[sg,1,1],8);z=np.linspace(0,1,len(q));tube('patte',H+q[:,:1]*Sd+q[:,1:2]*F+q[:,2:3]*Uh,(.034-.024*z)*(1+.18*np.abs(np.sin(z*3*np.pi))),12,z)
    # yeux
    for ex,ey,ez,er in[(.222,.182,.060,.047),(.285,.098,.044,.038),(.158,.236,.034,.029),(.312,.012,.034,.027),(.268,.150,.004,.024)]:
        c=H+Sd*ex*sg+F*ey+Uh*(ez+.022);la2=np.linspace(-np.pi/2,np.pi/2,18);lo2=np.linspace(0,2*np.pi,28,endpoint=False);A,O=np.meshgrid(la2,lo2,indexing='ij');n=np.stack([np.cos(A)*np.sin(O),np.cos(A)*np.cos(O),np.sin(A)],-1);grid('oeil',c+er*n,None,True)
        z=np.linspace(0,2*np.pi,30);d1=nz(np.cross(nz(Sd*sg*.8+F*.6+Uh*.3),Uh));d2=np.cross(d1,nz(Sd*sg*.8+F*.6+Uh*.3));tube('plaque',c-nz(Sd*sg*.8+F*.6+Uh*.3)*er*.25+er*1.08*(np.cos(z)[:,None]*d1+np.sin(z)[:,None]*d2),er*.22,8,.3+0*z)
    # antennes
    k=.05*math.sin(T*4+sg);q=cr(np.array([(.10,.25,.05),(.20,.40,.20),(.40,.50,.40+k),(.66,.40,.50+k),(.80+k,.20,.36),(.86+k,.05,.12)])*[sg,1,1],34);z=np.linspace(0,1,len(q));tube('patte',H+q[:,:1]*Sd+q[:,1:2]*F+q[:,2:3]*Uh,(.017-.0135*z)*(.72+.42*np.abs(np.sin(z*24*np.pi))),10,.15+.8*z)
# bave
for x0,x1,k in[(.05,.02,.9),(-.06,-.10,.75),(.10,.13,.55)]:
    A=bo(mr*1.1,np.array([-np.pi/2+x0*4]),-.01)[0];Bb=A+np.array([x1*.2,-.02,-.20*k]);z=np.linspace(0,1,26);tube('bave',A+(Bb-A)*z[:,None],.0016+.0032*np.exp(-((z-.97)/.05)**2)+.002*(1-z)**6,8)
json_n={k:v['n'] for k,v in B.items()};print('sommets',json_n,sum(json_n.values()),flush=True)
if __name__=='__main__':
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'foret.py')).read())
