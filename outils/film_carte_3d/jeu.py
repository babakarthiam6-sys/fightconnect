RA=0;TA=0

ORD=['A','A2','B','C2','D','E','E2','F','G','H','I']
CUT=[0,2.0,4.45,6.75,7.7,10.55,13.72,16.0,18.65,22.2,24.6,30.1]
FIN=30.1
C=dict(zip(ORD,CUT))
REP={'l1':.12,'l2':2.1,'p1':4.57,'p2':8.2,'p3':11.45,'l3':16.55,'p4':17.85,'p6':18.75,'l4':22.65,'p5':24.9}
STAMPS=[19.05+i*.2 for i in range(9)]+[21.15]
VO=json.load(open('voces.json'));ENV={}
import wave
def _w(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4')/32768;return x,w.getframerate()
for k in REP:
    x,sr=_w(f'voz/{k}.wav');n=sr//60;e=np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');ENV[k]=np.clip(e/np.percentile(e,92),0,1.1)
def voix(q,t):
    for k,s in REP.items():
        if VO[k]['qui']==q and s-.02<=t<s+VO[k]['d']:
            i=int((t+.03-s)*60);e=ENV[k]
            if 0<=i<len(e):return float(e[i]),float(.5+.5*math.sin(i*.55+math.sin(i*.21)*2))
    return 0.,.5
def sm(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)));return u*u*u*(u*(6*u-15)+10)
def lerp(a,b,u):return tuple(x+(y-x)*u for x,y in zip(a,b))
def ress(t,t0,f=3.2,am=7):   # 0→1 avec dépassement
    u=t-t0
    return 0 if u<=0 else 1-math.exp(-am*u)*math.cos(2*math.pi*f*u)
def bli(t,l):return max([0]+[1-abs(t-x)/.09 for x in l if abs(t-x)<.09])
def cach(*o):
    for x in o:
        st=[x]
        while st:
            y=st.pop();y.hide_render=True;st+=list(y.children)
def mont(*o):
    for x in o:
        st=[x]
        while st:
            y=st.pop();y.hide_render=False;st+=list(y.children)
def parle(q,t,sm0=.3):
    e,f=voix(q,t);return dict(op=min(1,e**.8*.82),w=1-.22*f*min(1,e*2),sm=sm0*(1-.3*e))
def file(t,hum):
    for i,(P,x,y) in enumerate(((Q1,-.62,-1.75),(Q2,.62,-2.05))):
        P.show(True);b=math.sin(t*2.1+i*2)*.02
        if hum<0:P.pose(x=x,y=y,rot=math.pi+(-.12 if i else .12),hp=.03,hy=.25*math.sin(t*1.5+i),hr=.08,lid=.42,bs=-.5,bh=-.5,sm=-.7,ex=.25*(1 if i else -1),hl=(-.12,-.25,.86) if i else None,hrr=(.12,-.25,.80) if i else (.1,-.27,1.14+.03*abs(math.sin(t*6))),lean=b*.5,blink=bli(t,[1.1,5.2,3.3]))
        else:
            j=abs(math.sin(t*5+i*1.3))*.06*(hum>1);P.pose(x=x,y=y,z=j,rot=math.pi+(-.12 if i else .12),hy=.06*math.sin(t*2+i),lid=.05,bh=.6,sm=.9,op=.35 if hum>1 else 0,low=.35,hl=(-.33,-.18,1.42+.05*math.sin(t*9)) if hum>1 else None,hrr=(.33,-.18,1.42-.05*math.sin(t*9)) if hum>1 else None,mn=('ouverte','ouverte') if hum>1 else ('repos','repos'),blink=bli(t,[C['F']+.4,C['F']+2.0]))
def jouer(t):
    n=max(i for i in range(len(ORD)) if t>=CUT[i]);k_=ORD[n];d=t-CUT[n];u=d/(CUT[n+1]-CUT[n])
    if k_=='E2':d=t-C['E']
    for P in(PA,LU,Q1,Q2):P.show(False)
    cach(sig,tel,tas,sac,*pap,*conf);br=math.sin(t*2.4)*.012
    if k_=='A':
        file(t,-1);mont(sac);LU.show(True)
        g=sm(.92,1.16,t);r=math.sin(t*13)*(1-g);p=parle('L',t,-.5);tr=math.sin(t*23)*.006*g;f0=(-.215,-.44,1.17+.055*math.sin(t*15));f1=(.215,-.42,1.13+.04*math.sin(t*15+2))
        LU.pose(y=-.78,rot=math.pi,lean=.10*(1-g)-.02*g,hp=.20*(1-g)-.04*g,hy=(-.22+.10*math.sin(t*6))*(1-g)+.12*math.sin(t*16)*g,hr=.05*r*.5,lid=.10*(1-g),bh=.55+.45*g,bs=1,ey=.30*(1-g),ex=.30*(1-g),
            hl=lerp(f0,(-.262+tr,-.215,1.265),g),hrr=lerp(f1,(.262+tr,-.215,1.265),g),sh=.2+.5*g,mn=('ouverte','ouverte') if g>.3 else ('tient','tient'),rl=(RA*g,-RA*g),tl=(TA*g,TA*g),blink=bli(d,[0.86]),bun=(.1*math.sin(t*5.2-1),.18*math.sin(t*5.2-.9)),**p)
        sac.scale=(.74,)*3;sac.location=(.205+.006*r,-.235,1.075+.008*abs(r));sac.rotation_euler=(-.10+.05*r,.05*r,.12)
        for i,q in enumerate(pap):
            t0=[-.10,.10,.30,.52,.68][i];a=t-t0
            if 0<a<.95:
                mont(q);q.scale=(1.25,)*3;vx=[.16,.30,.05,.24,.12][i];q.location=(.21+vx*a,-.20+.10*(i%3)*a,1.16+[1.35,1.05,1.5,1.2,1.4][i]*a-2.6*a*a);q.rotation_euler=(a*4+i,a*3,a*5+i)
        cam(lerp((.05,1.55,1.42),(.02,1.24,1.41),sm(0,2,t)),(.02,-.78,1.29),50,foc=(0,-.5,1.35));light((0,-.78,1.4),1)
    elif k_=='B':
        PA.show(True);s=sm(.05,.4,d)*(1-.35*sm(1.7,2.2,d));p=parle('P',t,-.55)
        PA.pose(y=.72,lean=-.03+br,hp=.05+.05*s,hy=.10*math.sin(d*2.2),hr=.13*s,lid=.22,bh=.3,bs=.95,hl=(-.40,-.26,.84+.24*s),hrr=(.40,-.26,.84+.24*s),sh=s*1.1,mn=('ouverte','ouverte'),rl=(150,-150),blink=bli(d,[0.35,1.6]),ey=.02,**p)
        cam((.12,-1.45,1.50),(0,.72,1.33),50,foc=(0,.45,1.45));light((0,.72,1.45),-1)
    elif k_ in('A2','C2'):   # « solo me faltaba UN café » (doigt levé), puis elle baisse la tête
        file(t,-1);LU.show(True);mont(sac);c2=k_=='C2';tr=sm(.05,.55,d) if c2 else 0;up=1-sm(0,.28,d) if c2 else sm(0,.22,d);p=parle('L',t,-.6)
        LU.pose(y=-.80,rot=math.pi,lean=.02+.12*tr,hp=.02+.26*tr+.03*math.sin(d*6)*(1-tr),hy=.06*math.sin(d*3.2)*(1-tr),hr=.10*up-.12*tr,lid=.06+.34*tr,bh=.85-.45*tr,bs=1,ey=.24*tr,
            hl=lerp((-.25,-.30,1.02),(-.24,-.27,.90),tr),hrr=lerp((.20,-.30,.96),(.265,-.33,1.17+.02*math.sin(d*9)),up),sh=.3-1.0*tr,mn=('repos','uno' if up>.3 else 'repos'),tl=(0,48*up),blink=bli(d,[.45] if c2 else [1.25]),bun=(.15*tr,0),**p)
        sac.scale=(.74,)*3;sac.rotation_euler=(-.05,0,.12);sac.location=(.215,-.235,1.073)
        cam((-.03,1.16,1.40) if c2 else lerp((-.06,1.36,1.42),(-.04,1.22,1.40),sm(0,2.4,d)),(0,-.78,1.29),50,foc=(0,-.5,1.38));light((0,-.78,1.4),1,1-.2*tr)
    elif k_=='D':
        PA.show(True);LU.show(True);wk=d*8.5;yy=-1.15-1.55*d;xx=-.05-.42*d
        LU.pose(x=xx,y=yy,rot=-.27,z=.03*abs(math.sin(wk)),walk=wk,lean=.12,hp=.24+.03*math.sin(wk*2),hr=.06*math.sin(wk),lid=.45,bs=1,bh=.2,sm=-.9,ey=.2,sh=-1,hl=(-.27,-.05+.13*math.sin(wk),.50),hrr=(.27,-.05-.13*math.sin(wk),.50),bun=(.12*math.sin(wk*2-1),.1*math.sin(wk-1)),blink=bli(d,[0.5]))
        g=sm(.9,2.1,d);p=parle('P',t,-.7)
        PA.pose(y=.72,lean=.10+br,hp=.03+.10*sm(2.4,2.9,d),hy=-.22*(1-g)+.02,hr=.08*g,ex=-.25*(1-g),lid=.30,bh=.1,bs=1,sh=-.9,hl=(-.30,-.37,.93),hrr=(.30,-.37,.93),blink=bli(d,[0.6,2.7]),**p)
        cam(lerp((.32,-4.3,1.42),(.10,-1.75,1.47),sm(.2,2.9,d)),lerp((-.05,.3,1.18),(0,.72,1.30),sm(.2,2.9,d)),46,fs=3.2,foc=(0,.5,1.4));g2=sm(.5,1.3,d);light(lerp((-.45,-2.0,1.35),(0,.72,1.45),g2),-1,1.0,1,.36)
    elif k_ in('E','E2'):
        PA.show(True);mont(sig);im=.52;a=sm(0,.18,d);b=sm(.26,im,d);h=.42*a*(1-b)+.10*(1-a);bo=.035*abs(math.sin((d-im)*14))*math.exp(-(d-im)*7) if d>im else 0
        sig.scale=(.82,)*3;sig.location=(-.27,-.10,.985+h+bo);sig.rotation_euler=(0,.06*math.sin((d-im)*22)*math.exp(-(d-im)*6) if d>im else -.12*a*(1-b),.10)
        l=sm(im+.25,im+.55,d);sq=.06*math.sin(min(1,max(0,(d-im)/.2))*math.pi);p=parle('P',t,.95);wv=math.sin(d*9)*.02
        PA.pose(y=.72,x=.11,lean=.10*(1-l)+br,hp=.12*(1-l)-.02,hy=-.32*(1-l)+.10*math.sin(d*2.6)*l,hr=-.07*l,lid=.02,low=.35*l,bh=.4+.6*l,bs=.2,ex=-.25*(1-l),sq=sq,
            hl=lerp((-.37,-.40,.86+h+.22),(-.33,-.40,1.02+wv),l) if k_=='E' else (-.30,-.36,.95),
            hrr=lerp((.28,-.36,.92),(.34,-.30,1.26+wv),l) if k_=='E' else lerp((.17+.05*math.sin(d*15),-.40,1.13),(-.015,-.47,1.115+.012*math.sin(d*11)),sm(3.98,4.2,d)),
            sh=.4*l,mn=('tient' if l<.4 else 'ouverte','repos' if l<.4 else 'ouverte') if k_=='E' else ('repos','uno'),tl=(0,0) if k_=='E' else (0,50*(1-sm(3.98,4.2,d))),blink=bli(d,[.75,2.5,4.7]),**p)
        if k_=='E':cam((-.03,-2.05+.12*u,1.45),(-.03,.5,1.25),46,fs=3.5,foc=(-.1,.2,1.3))
        else:cam((-.09,-1.80+.10*u,1.43),(-.075,.5,1.245),46,fs=4,foc=(-.1,.2,1.3))
        light((0,.72,1.45),-1,1.15,1,.45)
    elif k_=='F':
        file(t,1);LU.show(True);mont(sig,tel);cach(T1,*tam);s=sm(.0,.38,d);k=sm(.62,1.0,d);y=sm(1.95,2.3,d);p=parle('L',t,.55+.4*y)
        LU.pose(y=-.80,rot=math.pi,lean=.10*s*(1-k)+br,hp=.24*s*(1-k)-.05*k,hy=.06+.05*math.sin(d*3),hr=.12*k,ey=.25*(1-k),lid=.02,bh=.5+.5*k,bs=.5*k*(1-y),low=.5*y,hl=(-.22,-.28,.86),hrr=lerp((.20,-.36,1.0),(.21,-.33,1.10),k),sh=.5*k,mn=('repos','tient'),blink=bli(d,[0.85,2.1]),bun=(-.15*math.sin(d*9)*math.exp(-d*2),0),**p)
        tel.scale=(.42,)*3;h=LU.hand[1].location;tel.location=V((-h.x*.97,-.80-h.y*.97+.098,h.z*.97+.075));tel.rotation_euler=(-1.0+.65*k,0,math.pi)
        sig.scale=(.82,)*3;sig.location=(.36,-.02,.985);sig.rotation_euler=(0,0,.15)
        cam(lerp((.12,1.45,1.52),(.08,1.25,1.48),u),(.05,-.75,1.24),50,fs=3,foc=(0,-.5,1.35));light((0,-.80,1.4),1,1.1+1.1*max(0,1-abs(d-.42)/.12))
    elif k_=='G':
        PA.show(True);PA.pose(y=.9,x=-.02,lid=.02,low=.4,bh=.7,sm=1,op=.3*sm(2.1,2.3,d),hp=.05,hl=(-.3,-.35,.95),hrr=(.3,-.35,.95),blink=bli(d,[1.1]))
        mont(tel);j=t>=STAMPS[9]
        if j:cach(T0)
        else:cach(T1)
        kick=sum(math.exp(-(t-s)*16)*math.sin((t-s)*40) for s in STAMPS if t>s);b=ress(t,STAMPS[9],2.4,4) if j else 0
        tel.scale=(1,)*3;ap=1-sm(0,.3,d);tel.location=(0,-.95+kick*.006,1.42-.55*ap);tel.rotation_euler=(-.05+kick*.02,.03*math.sin(d*2.2)-.04+.02*b,.10*math.cos(d*1.7))
        for i,e in enumerate(tam):
            a=t-STAMPS[i]
            if a<=0:cach(e)
            else:
                z=1+(1.4 if i==9 else .9)*math.exp(-a*13)*math.cos(a*20);e.scale=(z*(1.18 if i==9 else 1),)*3;e.rotation_euler=(0,(.5*math.exp(-a*9)*math.cos(a*22)),0)
        if j:
            a=t-STAMPS[9]
            for i,q in enumerate(conf):
                an=i*2.4;v=.35+.5*((i*37)%11)/11;mont(q);q.location=(math.cos(an)*v*a*1.15,-1.0-.12*math.sin(i)*a,1.42+(.25+math.sin(an)*v*1.0+.45)*a-1.15*a*a);q.rotation_euler=(a*9+i,a*7,i)
        H=empty_main;mont(H);H.location=tel.location+V((0,.035,-.33));H.rotation_euler=tel.rotation_euler
        cam(lerp((0,-2.42,1.44),(0,-2.18,1.43),sm(0,3.1,d)),(0,-.95,1.40),46,fs=2.0,foc=(0,-.96,1.42));light((0,-.95,1.45),-1,.62,1,.5)
    elif k_=='H':
        PA.show(True);LU.show(True);mont(tas,sig);s=sm(.05,.5,d);j=.09*max(0,math.sin((d-.45)*9))*(d>.45)*math.exp(-(d-.45)*.9);p=parle('L',t,1)
        LU.pose(x=.14,y=-.95,z=j,rot=-.12,lean=-.03,hp=-.04,hy=.05*math.sin(d*5),hr=.09*math.sin(d*4.5),lid=0,low=.45,bh=.9,bs=.2,hl=lerp((-.12,-.32,.92),(-.13,-.33,1.10),s),hrr=(.36,-.12,1.22+.12*s+.03*math.sin(d*12)),sh=.6,mn=('tient','ouverte'),blink=bli(d,[0.3,2.05]),bun=(-j*2.5,.15*math.sin(d*4.5-1)),**p)
        PA.pose(x=-.50,y=.72,lean=br,hp=.02,hy=.16,hr=-.08*math.sin(d*4),lid=.03,low=.5,bh=.8,sm=1,op=.25,ex=.1,hl=(-.36,-.2,1.32+.05*math.sin(d*13)),hrr=(.34,-.2,1.30-.05*math.sin(d*13)),mn=('ouverte','ouverte'),blink=bli(d,[1.4]))
        h=LU.hand[0].location;tas.location=LU.r.matrix_basis@V((h.x-.03,h.y-.10,h.z-.06));tas.rotation_euler=(0,0,.1);tas.scale=(.85,)*3;sig.scale=(.82,)*3;sig.location=(-.98,-.05,.985);sig.rotation_euler=(0,0,-.1)
        for i,v in enumerate(vap):settube(v,[((i-1)*.035+.018*math.sin(q*2.2+i*2-t*5)*q*.6,0,.15+q*.05) for q in range(5)],[.3,1,1.1,.8,.1])
        for i,q in enumerate(conf):
            a=d+.25;mont(q);q.location=(((i*53)%100/50-1)*.95,-1.35+((i*31)%100)/100*1.6,2.65+((i*17)%100)/100*.9-.62*a+.0);q.rotation_euler=(a*5+i,a*4+i,i)
        cam(lerp((-.02,-3.05,1.50),(-.03,-3.45,1.50),sm(0,2.6,d)),(-.0,-.4,1.26),48,fs=4,foc=(.1,-1.1,1.4));light((0,-.9,1.45),-1,1.25,1,.45)
    else:
        PA.show(True);mont(sig);p=parle('P',t,1);a=sm(.25,.6,d)*(1-sm(1.35,1.6,d));b=sm(1.5,1.85,d);e=sm(3.45,3.7,d)*(1-sm(4.8,5.0,d));wv=math.sin(d*6)*.02
        PA.pose(x=.03,y=.72,lean=.09+br,hp=.03,hy=.07*math.sin(d*2.4)-.10*e,hr=.10*a-.07*b,lid=.02,low=.4,bh=.5+.5*a,bs=.15,hl=lerp((-.30,-.38,.93),(-.36,-.36,1.0+wv),b),
            hrr=lerp(lerp(lerp((.28,-.38,.93),(.17,-.46,1.08),a),(.34,-.34,1.22+wv),b),(.33,-.40,1.20+.03*math.sin(d*12)),e),sh=.3*a,mn=('repos','uno' if e>.4 else 'ouverte' if max(a,b)>.35 else 'repos'),rl=(0,-150*a),tl=(0,48*e),blink=bli(d,[.2,1.9,3.3,5.1]),**p)
        sig.scale=tas.scale=(.8,)*3;sig.location=(-.265,-.14,.985);sig.rotation_euler=(0,0,.12);tas.location=(.30,-.16,.985);tas.rotation_euler=(0,0,-.2)
        for i,v in enumerate(vap):settube(v,[((i-1)*.035+.018*math.sin(q*2.2+i*2-t*4)*q*.6,0,.15+q*.05) for q in range(5)],[.3,1,1.1,.8,.1])
        cam(lerp((0,-2.15,1.42),(0,-1.93,1.40),sm(0,5.3,d)),(0,.6,1.13),44,fs=3.5,foc=(0,.4,1.4));light((0,.72,1.45),-1,1.15,1,.42)
# main de Lucía qui tient le téléphone (plan G)
empty_main=empty();_p=mat('B97850',.45,.12)
from mains import main_tel
obj(main_tel().copy(),_p,empty_main)
_t=tube(.112,mat('E9B23C',.85),empty_main);settube(_t,[(.0,.10,-.255),(.02,.12,-.45),(.06,.13,-.80)],[.92,1.06,1.15])
_j=jouer
def jouer(t):
    cach(empty_main);_j(t)
    bpy.context.view_layer.update()
