PJ=json.load(open('plan.json'));ORD=PJ['ORD'];CUT=PJ['CUT'];FIN=PJ['FIN'];REP=PJ['REP'];STAMPS=PJ['STAMPS'];SEPT=PJ['SEPT'];C=dict(zip(ORD,CUT))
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
def B(k,i,j=0):return REP[k]+VO[k]['bouts'][i][j]      # instant où commence (0) ou finit (1) le morceau i de la phrase k
def sm(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)));return u*u*u*(u*(6*u-15)+10)
def lerp(a,b,u):return tuple(x+(y-x)*u for x,y in zip(a,b))
def ress(t,t0,f=3.2,am=7):
    u=t-t0
    return 0 if u<=0 else 1-math.exp(-am*u)*math.cos(2*math.pi*f*u)
def amo(t,t0,am=8,w=22):return math.exp(-(t-t0)*am)*math.sin((t-t0)*w) if t>t0 else 0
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
        if hum<0:P.pose(x=x,y=y,rot=math.pi+(-.12 if i else .12),hp=.03,hy=.25*math.sin(t*1.5+i),hr=.08,lid=.42,bs=-.5,bh=-.5,sm=-.7,ex=.25*(1 if i else -1),hl=(-.12,-.25,.86) if i else None,hrr=(.12,-.25,.80) if i else (.1,-.27,1.14+.03*abs(math.sin(t*6))),lean=b*.5,blink=bli(t,[4.4,8.0,9.1]))
        else:
            j=abs(math.sin(t*5+i*1.3))*.06*(hum>1);P.pose(x=x,y=y,z=j,rot=math.pi+(-.12 if i else .12),hy=.06*math.sin(t*2+i),lid=.05,bh=.6,sm=.9,op=.35 if hum>1 else 0,low=.35,hl=(-.33,-.18,1.42+.05*math.sin(t*9)) if hum>1 else None,hrr=(.33,-.18,1.42-.05*math.sin(t*9)) if hum>1 else None,mn=('ouverte','ouverte') if hum>1 else ('repos','repos'),blink=bli(t,[1.2,2.6,C['K']+.4,C['K']+1.0]))
PAN=(.33,.10,.985)      # place du panneau sur le comptoir
def panneau(h=0,ry=0):mont(sig);sig.scale=(.82,)*3;sig.location=(PAN[0],PAN[1],PAN[2]+h);sig.rotation_euler=(0,ry,-.10)
AU=[(-.30+.075*((i*5)%9),-.20+.05*((i*7)%5),.9885+.0045*i,(i*1.9)%1.3-.65) for i in range(9)]      # où les cartes en papier tombent
def cartes(t,t0=None,vol=None):
    """t0 : instant de la chute (None = déjà tombées) ; vol : instant où Sello les chasse"""
    for i,e in enumerate(car):
        x,y,z,r=AU[i];mont(e);e.scale=(1,)*3
        if vol is not None and t>vol+i*.018:
            a=t-vol-i*.018;e.location=(x-(.95+.09*i)*a,y-.30*a,z+(1.30+.11*((i*4)%7))*a-1.25*a*a);e.rotation_euler=(-math.pi/2+a*(7+i),a*(5-i),r+a*6)
        elif t0 is None or t>=t0+i*.045+.40:e.location=(x,y,z);e.rotation_euler=(-math.pi/2,0,r)
        elif t>t0+i*.045:
            u=(t-t0-i*.045)/.40;h=tenue(i,t);e.location=(h[0]+(x-h[0])*u,h[1]+(y-h[1])*u,h[2]+(z-h[2])*u*u+.10*math.sin(math.pi*u)*(1-u));e.rotation_euler=(h[3]*(1-u)-math.pi/2*u,2.4*math.sin(math.pi*u)*(1 if i%2 else -1),h[4]*(1-u)+r*u)
        else:h=tenue(i,t);e.location=h[:3];e.rotation_euler=(h[3],0,h[4]);e.rotation_euler=(h[3],h[4],0)
def tenue(i,t):q=(i-4)*.115;return (.0+.075*math.sin(q)+.004*math.sin(t*3+i),.215-.0045*i,1.075+.055*math.cos(q),-.12,q)
def fusee(e,i,t,p,v0=1):
    a=t
    if a<=0:cach(e);return
    an=i*2.39996;v=(.85+.85*((i*37)%11)/11)*v0;mont(e);e.location=(p[0]+math.cos(an)*v*a*.95,p[1]-.10-.25*((i*5)%7)/7*a,p[2]+(math.sin(an)*v+.45)*a-1.25*a*a);e.rotation_euler=(a*7+i,a*5,i);z=max(0,min(1,a/.10));e.scale=(z*(.75+.5*((i*3)%5)/5),)*3
def ecran(k,n10=1,n7=0):
    for q,o in TX.items():o.hide_render=q!=k
def anneaux(t,chute):
    for i,e in enumerate(anx):
        mont(e)
        if i<7:u=sm(chute+.30,chute+.62,t);x,z=lerp(P10[i],P7[i],u);s=1+.25*u;e.location=(x,-.0205-.02*math.sin(math.pi*u),z);e.rotation_euler=(0,0,0);e.scale=(s,1,s)
        else:
            x,z=P10[i];a=t-chute-(9-i)*.10
            if a<=0:e.location=(x,-.0205,z);e.rotation_euler=(0,0,0);e.scale=(1,)*3
            elif a>.9:cach(e)
            else:e.location=(x+.10*(i-8)*a,-.0205-.55*a,z+.55*a-3.4*a*a);e.rotation_euler=(a*8,0,a*5*(i-8));e.scale=(1,)*3
def fond(t,hum=1):pass
def jouer(t):
    n=max(i for i in range(len(ORD)) if t>=CUT[i]-1e-6);k_=ORD[n];d=t-CUT[n];u=d/(CUT[n+1]-CUT[n])
    for P in(PA,LU,Q1,Q2,SE):P.show(False)
    SE.r.scale=(1,)*3;ECR.data.energy=0
    cach(sig,tel,tas,sac,boc,*pap,*conf,*car,*eto,*anx,*tam);br=math.sin(t*2.4)*.012
    if k_=='A':
        file(t,0);LU.show(True);e=sm(0,.30,d);pl=sm(.12,.32,d);h=B('l1',1)-C['A'];fg=sm(h-.12,h+.08,d);p=parle('L',t,.85);cg=amo(d,.30,6,16)*.10
        LU.pose(y=-1.10+.46*e,z=.07*math.sin(math.pi*min(1,d/.30)),rot=math.pi,lean=.14*pl*(1-.6*fg)+cg,hp=-.05*fg+.05*(1-fg)-cg*.6,hy=.08*math.sin(d*3.0),hr=.05*math.sin(d*2.2)*(1-fg)+.10*fg,lid=.02,low=.12,bh=.5+.45*fg,bs=.1,sq=.05*amo(d,.28,9,24),
            hl=lerp((-.30,-.14,.72),(-.25,-.35,1.035),pl),hrr=lerp(lerp((.30,-.14,.72),(.25,-.35,1.035),pl),(.225,-.36,1.185+.018*math.sin(d*12)),fg),sh=.35*fg,mn=('repos','uno' if fg>.4 else 'repos'),tl=(0,48*fg),bun=(-.35*amo(d,.24,5,15),.14*math.sin(d*7)*math.exp(-d*.8)),blink=bli(d,[1.25,2.75]),**p)
        cam(lerp((.05,1.86,1.46),(.0,1.56,1.43),sm(0,3.2,d)),(-.02,-.66,1.27),50,foc=(0,-.40,1.37));light((0,-.66,1.4),1)
    elif k_=='B':
        file(t,-1 if d>1.2 else 0);mont(sac);LU.show(True);h=B('l2',2)-C['B']
        g=sm(h-.18,h+.06,d);r=math.sin(d*13)*(1-g);p=parle('L',t,-.5);tr=math.sin(d*23)*.006*g;f0=(-.215,-.44,1.17+.055*math.sin(d*15));f1=(.215,-.42,1.13+.04*math.sin(d*15+2))
        LU.pose(y=-.78,rot=math.pi,lean=.10*(1-g)-.02*g,hp=.20*(1-g)-.04*g,hy=(-.22+.10*math.sin(d*6))*(1-g)+.12*math.sin(d*16)*g,hr=.05*r*.5,lid=.10*(1-g),bh=.55+.45*g,bs=1,ey=.30*(1-g),ex=.30*(1-g),
            hl=lerp(f0,(-.262+tr,-.215,1.265),g),hrr=lerp(f1,(.262+tr,-.215,1.265),g),sh=.2+.5*g,mn=('ouverte','ouverte') if g>.3 else ('tient','tient'),blink=bli(d,[h+.55]),bun=(.1*math.sin(d*5.2-1),.18*math.sin(d*5.2-.9)),**p)
        sac.scale=(.74,)*3;sac.location=(.205+.006*r,-.235,1.075+.008*abs(r));sac.rotation_euler=(-.10+.05*r,.05*r,.12)
        for i,q in enumerate(pap):
            a=d-[.18,.55,.95,1.30,1.62][i]
            if 0<a<.95:mont(q);q.scale=(1.25,)*3;vx=[.16,.30,.05,.24,.12][i];q.location=(.21+vx*a,-.20+.10*(i%3)*a,1.16+[1.35,1.05,1.5,1.2,1.4][i]*a-2.6*a*a);q.rotation_euler=(a*4+i,a*3,a*5+i)
        cam(lerp((.05,1.50,1.42),(.02,1.20,1.41),sm(0,3.2,d)),(.02,-.78,1.29),50,foc=(0,-.5,1.35));light((0,-.78,1.4),1)
    elif k_=='C':
        PA.show(True);s=sm(.05,.4,d)*(1-.35*sm(1.7,2.2,d));p=parle('P',t,-.55)
        PA.pose(y=.72,lean=-.03+br,hp=.05+.05*s,hy=.10*math.sin(d*2.2),hr=.13*s,lid=.22,bh=.3,bs=.95,hl=(-.40,-.26,.84+.24*s),hrr=(.40,-.26,.84+.24*s),sh=s*1.1,mn=('ouverte','ouverte'),rl=(150,-150),blink=bli(d,[0.35,1.6]),ey=.02,**p)
        cam((.12,-1.45,1.50),(0,.72,1.33),50,foc=(0,.45,1.45));light((0,.72,1.45),-1)
    elif k_=='D':
        file(t,-1);LU.show(True);mont(sac);tr=sm(.05,.75,d);p=parle('L',t,-.7)
        LU.pose(y=-.80,rot=math.pi,lean=.02+.14*tr,hp=.02+.26*tr,hy=.05*math.sin(d*3.2)*(1-tr)-.04*tr,hr=-.12*tr,lid=.06+.36*tr,bh=.85-.45*tr,bs=1,ey=.26*tr,hl=lerp((-.25,-.30,1.02),(-.24,-.27,.90),tr),hrr=lerp((.25,-.30,1.02),(.24,-.27,.90),tr),sh=.3-1.0*tr,blink=bli(d,[.45,1.5]),bun=(.22*tr-.10*amo(d,.7,4,10),0),**p)
        sac.scale=(.74,)*3;sac.rotation_euler=(-.05,0,.12);sac.location=(.215,-.235,1.073)
        cam((-.03,1.16,1.40),(0,-.78,1.29),50,foc=(0,-.5,1.38));light((0,-.78,1.4),1,1-.2*tr)
    elif k_=='D2':
        PA.show(True);LU.show(True);wk=d*7.6;yy=-1.20-1.35*d;xx=-.06-.40*d;p=parle('P',t,-.7)
        LU.pose(x=xx,y=yy,rot=-.27,z=.03*abs(math.sin(wk)),walk=wk,lean=.12,hp=.24+.03*math.sin(wk*2),hr=.06*math.sin(wk),lid=.45,bs=1,bh=.2,sm=-.9,ey=.2,sh=-1,hl=(-.27,-.05+.13*math.sin(wk),.50),hrr=(.27,-.05-.13*math.sin(wk),.50),bun=(.12*math.sin(wk*2-1),.1*math.sin(wk-1)),blink=bli(d,[0.5]))
        PA.pose(y=.72,lean=.06+br,hp=.03,hy=-.20,hr=.04,ex=-.25,lid=.26,bh=.2,bs=1,sh=-.7,hl=(-.30,-.37,.93),hrr=(.30,-.37,.93),blink=bli(d,[0.7]),**p)
        q=sm(.1,1.5,d);cam(lerp((.34,-4.3,1.42),(.24,-3.3,1.44),q),lerp((-.05,.3,1.18),(0,.72,1.24),q),46,fs=3.2,foc=lerp((-.3,-1.6,1.3),(0,.5,1.4),sm(.35,1.0,d)));g2=sm(.4,1.0,d);light(lerp((-.40,-2.0,1.35),(0,.72,1.45),g2),-1,1.0,1,.36)
    elif k_=='E':
        PA.show(True);p=parle('P',t,-.75);h=B('p2',2)-C['E']+.10;ch=C['E']+h;l=sm(h,h+.30,d);re=sm(h-.34,h-.10,d)
        PA.pose(y=.72,lean=.07*(1-l)+br,hp=.20*(1-re)+.02,hy=.05*math.sin(d*2.2),hr=.05+.07*l,ey=.34*(1-re),lid=.24+.05*l,bh=.25+.35*l,bs=1,sh=-.4+1.2*l,hl=lerp((-.085,-.46,1.035),(-.36,-.33,1.10),l),hrr=lerp((.085,-.46,1.035),(.36,-.33,1.10),l),mn=('ouverte','ouverte') if l>.5 else ('tient','tient'),rl=(150*l,-150*l),blink=bli(d,[.5,h-.2,h+.7]),**p)
        cartes(t,ch);cam(lerp((.10,-1.62,1.55),(.05,-1.42,1.52),sm(0,3,d)),lerp((0,.55,1.27),(0,.50,1.235),l),47,fs=4,foc=(0,.30,1.3));light((0,.60,1.42),-1,1.08)
    elif k_=='F':
        PA.show(True);cartes(t);mont(tel);ecran('10');cach(*anx,*tam);p=parle('P',t,-.35);h=B('p3',1)-C['F'];up=sm(h-.12,h+.12,d);tap=.022*max(0,math.sin(d*17))*(1-up);gl=sm(h+.45,CUT[n+1]-C['F'],d)
        PA.pose(y=.72,x=.02,lean=.05+br-.03*up,hp=.13*(1-up)-.02*up,hy=-.05+.04*math.sin(d*3),hr=-.05+.09*up,ey=.30*(1-up)+.16*up*gl,lid=.13-.09*up,bh=.35+.6*up,bs=1,sh=.2+.5*up,hl=(-.13,-.40,1.045),hrr=lerp((.065,-.445,1.15-tap),(.24,-.37,1.10),up),mn=('tient','uno' if up<.5 else 'repos'),tl=(0,18*(1-up)),blink=bli(d,[.35,h+.3]),**p)
        tel.scale=(.40,)*3;tel.location=(-.055,.275,1.105+.004*amo(d,h+.45,3,60));tel.rotation_euler=(-.42,.05*amo(d,h+.45,2,70),math.pi+.10)
        cam(lerp((.16,-1.52,1.50),(.10,-1.22,1.47),sm(0,2.0,d)),(0,.62,1.33),48,fs=3.2,foc=(0,.42,1.42));light((0,.70,1.45),-1,.85,1,.34)
        ECR.location=(-.03,.30,1.22);ECR.rotation_euler=(V((0,.70,1.46))-V((-.03,.30,1.22))).to_track_quat('-Z','Y').to_euler();ECR.data.color=lerp((.80,.90,1),(1,.60,.16),gl);ECR.data.energy=.9+2.6*gl
    elif k_=='G':
        PA.show(True);SE.show(True);cartes(t);mont(tel);ecran('10');ps=(-.06,.36,1.20);q=sm(.05,.40,d);z=.05+.95*(sm(.02,.40,d)+.10*amo(d,.34,8,20));la=.38;p=parle('S',t,.95);o=sm(.30,.48,d);wv=.02*math.sin(d*10)
        SE.pose(x=ps[0]+(.36-ps[0])*q,y=ps[1]+(.70-ps[1])*q,z=1.15*(1-q)**1.2+.20*math.sin(math.pi*min(1,q)),rot=-6.283*(1-sm(.02,.40,d)),lean=-.02+.10*amo(d,la,7,18),hp=-.03,hy=-.10*o,hr=.06*o,lid=.0,low=.20,bh=.8,bs=.15,sq=.20*amo(d,la,8,21),hl=lerp((-.16,-.18,1.50),(-.44,-.22,1.10+wv),o),hrr=lerp((.16,-.18,1.50),(.44,-.22,1.12-wv),o),sh=.4,mn=('ouverte','ouverte'),rl=(100*o,-100*o),blink=bli(d,[1.05]),**p)
        SE.r.scale=(z,)*3
        e=sm(.02,.18,d);PA.pose(x=-.40,y=.80,lean=-.10*e+.05*sm(.6,.9,d),hp=-.03,hy=.34*sm(.10,.34,d),hr=-.10*e,ex=.22,lid=0,bh=1,bs=.45,sm=.25+.6*sm(.7,1.0,d),op=.75*e*(1-.55*sm(.7,1.1,d)),sh=.9*e,hl=(-.33,-.32,1.20),hrr=(.24,-.40,1.08),mn=('ouverte','tient'),rl=(100,0))
        tel.scale=(.40,)*3;tel.location=(-.155,.375,1.12);tel.rotation_euler=(-.9,.10,math.pi)
        for i,x in enumerate(eto):fusee(x,i,d-.05,ps)
        cam(lerp((-.02,-2.05,1.44),(-.02,-2.72,1.44),1-math.exp(-d*9)),(-.02,.66,1.25),46,fs=4,foc=(.1,.5,1.4));fl=math.exp(-max(0,d-.03)*7);light(lerp(ps,(.30,.62,1.42),q),-1,1.05+1.5*fl,1+fl,.40+.5*fl)
        ECR.location=ps;ECR.rotation_euler=(V((-.40,.80,1.45))-V(ps)).to_track_quat('-Z','Y').to_euler();ECR.data.color=(1,.62,.20);ECR.data.energy=.8+7*fl
    elif k_=='H':
        PA.show(True);SE.show(True);cartes(t);im=B('s2',1)-C['H']-.10;a=sm(0,.22,d);b=sm(im-.13,im,d);an=sm(im-.34,im-.14,d);h=(.13+.17*an)*a*(1-b)-.55*(1-a);bo=.040*abs(math.sin((d-im)*14))*math.exp(-(d-im)*7) if d>im else 0;panneau(h+bo,-.10*a*(1-b)+.05*amo(d,im,6,22))
        l=sm(im+.12,im+.36,d);p=parle('S',t,.9);H=.30+h
        SE.pose(x=-.03,y=.56,lean=.12*(1-l)*a+.05*amo(d,im,8,18),hp=.05*(1-l),hy=.22*(1-l)-.03*l,hr=.05-.10*l,ex=.10*(1-l),lid=.02,low=.20,bh=.45+.4*l,bs=.1,sq=.06*amo(d,im,9,22),hl=lerp((-.36,-.36,1.02+.05*an*(1-b)),(-.38,-.30,1.12),l),hrr=lerp((.42,-.34,.985+max(-.2,h)+.07),(.40,-.30,1.42),l),sh=.3,mn=('ouverte','ouverte') if l>.5 else ('repos','tient'),rl=(110*l,-110*l),blink=bli(d,[.7,im+.5]),**p)
        PA.pose(x=-.56,y=.98,lean=.02+br,hy=.24,hr=-.05,ex=.28,ey=.10*(1-l),lid=.02,bh=.75,bs=.35,sm=.55+.4*l,op=.12+.2*math.exp(-abs(d-im-.1)*8),hl=(-.30,-.30,.90),hrr=(.18,-.33,1.12+.02*math.sin(d*8)),mn=('repos','repos'),blink=bli(d,[im+.04,1.9]))
        cam((-.02,-2.48+.06*u,1.44),(-.02,.45,1.23),46,fs=4.5,foc=(.0,.2,1.3));light((.08,.52,1.42),-1,1.12,1,.42)
    elif k_=='I':
        PA.show(True);SE.show(True);panneau();v=REP['s4']-.02-C['I'];m=C['I']+v+.10;sc=.62;ph=sm(sc+.75,sc+1.02,d);bal=sm(v-.10,v+.16,d)*(1-sm(v+.62,v+.90,d));fin=sm(v+.85,v+1.15,d);cartes(t,None,m);p=parle('S',t,.9)
        dg=1-sm(sc+.55,sc+.80,d)
        SE.pose(x=-.10,y=.56,lean=.05+.06*bal,hp=.02,hy=.20*dg-.10*ph*(1-bal)-.38*bal,hr=.05*math.sin(d*2.6)-.07*fin,ex=.18*dg*sm(0,.2,d)-.25*bal,lid=.02,low=.20,bh=.55+.3*fin,bs=.1,twist=-.25*bal,
            hl=lerp(lerp((-.30,-.34,1.03),(.02,-.44,1.08),sm(v-.16,v+.02,d)*(1-sm(v+.02,v+.20,d))),(-.44,-.20,1.26),sm(v+.02,v+.20,d)*(1-sm(v+.62,v+.90,d))),
            hrr=lerp((.36,-.36,1.44+.014*math.sin(d*10)),(.30,-.36,1.17+.05*amo(d,sc+.98,6,16)),ph),sh=.2,mn=('ouverte' if d>v-.2 else 'repos','uno' if ph<.4 else 'tient'),tl=(0,-62*(1-ph)),blink=bli(d,[.45,2.1,v+.3,v+1.3]),**p)
        if ph>.02:
            mont(tel);ecran('7');cach(*tam);anneaux(1e3,0);z=.56*(1-(1-ph)**3)+.10*.56*amo(d,sc+.95,6,18);tel.scale=(max(.01,z),)*3;tel.location=(.235,.075,1.235);tel.rotation_euler=(-.10,.05*math.sin(d*2.4),.16)
            for e in anx[7:]:cach(e)
        PA.pose(x=-.62,y=1.00,lean=.02+br,hy=.30-.75*bal,hr=-.06,ex=.28-.5*bal,lid=.02,bh=.8,bs=.3,sm=.8,op=.2+.45*bal,hl=(-.30,-.30,.92),hrr=(.20,-.32,1.10),blink=bli(d,[1.2,v+1.0]))
        cam(lerp((-.02,-2.30,1.44),(-.01,-2.02,1.43),sm(0,4.4,d)),(-.02,.45,1.245),46,fs=4.5,foc=(.0,.2,1.35));light((.02,.50,1.42),-1,1.12,1,.42)
    elif k_=='J':
        PA.show(True);panneau();h=B('p4',1)-C['J'];g=sm(h-.14,h+.06,d);p=parle('P',t,.9);wv=math.sin(d*13)*.055*(1-g)
        PA.pose(y=.66,x=-.13,lean=.03+br+.04*g,hp=-.02,hy=-.22*(1-g)+.10*g,hr=-.07+.10*g,lid=.02,low=.40,bh=.95,bs=.2,ex=-.18*(1-g)+.10*g,hl=lerp((-.36+wv,-.24,1.36),(-.34,-.34,1.03),g),hrr=lerp((.30,-.34,1.03),(.385,-.36,1.43+.014*math.sin(d*12)),g),sh=.4*(1-g),mn=('ouverte','uno' if g>.4 else 'repos'),rl=(100*(1-g),0),tl=(0,-62*g),blink=bli(d,[.35,1.95]),**p)
        cam((-.02,-2.02+.10*u,1.44),(-.02,.5,1.245),46,fs=4,foc=(-.05,.25,1.35));light((-.08,.66,1.45),-1,1.15,1,.45)
    elif k_=='K':
        file(t,0);LU.show(True);mont(tel);panneau();sig.location=(.47,-.12,.985);ecran('10');s=sm(.0,.34,d);k=sm(.44,.74,d);p=parle('L',t,.35+.3*k)
        LU.pose(y=-.80,rot=math.pi,lean=.10*s*(1-k)+br,hp=.24*s*(1-k)-.05*k,hy=.06+.05*math.sin(d*3),hr=.14*k,ey=.25*(1-k)+.10*k,lid=.02,bh=.5+.5*k,bs=.4*k,low=.2,hl=(-.22,-.28,.86),hrr=lerp((.20,-.36,1.0),(.21,-.33,1.10),k),sh=.5*k,mn=('repos','tient'),blink=bli(d,[0.62]),bun=(-.15*math.sin(d*9)*math.exp(-d*2),0),**p)
        tel.scale=(.42,)*3;h=LU.hand[1].location;tel.location=V((-h.x*.97,-.80-h.y*.97+.098,h.z*.97+.075));tel.rotation_euler=(-1.0+.65*k,0,math.pi);anneaux(0,1e3);cach(*tam)
        cam(lerp((.12,1.45,1.52),(.08,1.27,1.48),u),(.05,-.75,1.24),50,fs=3,foc=(0,-.5,1.35));light((0,-.80,1.4),1,1.1+1.1*max(0,1-abs(d-.36)/.12))
    elif k_=='L':
        PA.show(True);PA.pose(y=.9,x=-.02,lid=.02,low=.4,bh=.7,sm=1,op=.25*sm(4.6,4.9,d),hp=.05,hl=(-.3,-.35,.95),hrr=(.3,-.35,.95),blink=bli(d,[1.1,3.4]))
        mont(tel);ch=SEPT-.62;j=t>=STAMPS[6];ecran('7g' if j else '7' if t>=ch+.42 else '10');anneaux(t,ch)
        kick=sum(math.exp(-(t-s)*16)*math.sin((t-s)*40) for s in STAMPS+[ch+.42] if t>s);b=ress(t,STAMPS[6],2.4,4) if j else 0
        ap=1-sm(0,.3,d);tel.scale=(1,)*3;tel.location=(0,-.95+kick*.006,1.42-.55*ap);tel.rotation_euler=(-.05+kick*.02,.03*math.sin(d*2.2)-.04+.02*b,.10*math.cos(d*1.7))
        for i,e in enumerate(tam):
            a=t-STAMPS[i]
            if a<=0:cach(e)
            else:mont(e);z=1+(1.4 if i==6 else .9)*math.exp(-a*13)*math.cos(a*20);e.location=(P7[i][0],-.021,P7[i][1]);e.scale=(z*(1.12 if i==6 else 1),)*3;e.rotation_euler=(0,.5*math.exp(-a*9)*math.cos(a*22),0)
        if j:
            a=t-STAMPS[6]
            for i,q in enumerate(conf):an=i*2.4;v=.35+.5*((i*37)%11)/11;mont(q);q.location=(math.cos(an)*v*a*1.15,-1.0-.12*math.sin(i)*a,1.42+(.25+math.sin(an)*v+.45)*a-1.15*a*a);q.rotation_euler=(a*9+i,a*7,i)
        H=empty_main;mont(H);H.location=tel.location+V((0,.035,-.33));H.rotation_euler=tel.rotation_euler
        cam(lerp((0,-2.42,1.44),(0,-2.14,1.43),sm(0,5.4,d)),(0,-.95,1.40),46,fs=2.0,foc=(0,-.96,1.42));light((0,-.95,1.45),-1,.62,1,.5)
    elif k_=='M':
        PA.show(True);LU.show(True);mont(boc);panneau();s=sm(.02,.36,d);j=.09*max(0,math.sin((d-.30)*9))*(d>.30)*math.exp(-(d-.30)*.9);p=parle('L',t,1)
        LU.pose(x=.12,y=-.95,z=j,rot=-.12,lean=-.03,hp=-.04,hy=.05*math.sin(d*5)-.05,hr=.09*math.sin(d*4.5),lid=0,low=.45,bh=.9,bs=.2,hl=lerp((-.12,-.32,.92),(-.14,-.36,1.075),s),hrr=(.36,-.12,1.22+.12*s+.03*math.sin(d*12)),sh=.6,mn=('tient','ouverte'),blink=bli(d,[0.3,1.8]),bun=(-j*2.5,.15*math.sin(d*4.5-1)),**p)
        cl=abs(math.sin(d*11))*.13;PA.pose(x=-.50,y=.72,lean=br,hp=.02,hy=.16,hr=-.08*math.sin(d*4),lid=.03,low=.5,bh=.8,sm=1,op=.25,ex=.1,hl=(-.035-cl,-.40,1.13),hrr=(.035+cl,-.40,1.13),mn=('ouverte','ouverte'),rl=(90,-90),blink=bli(d,[1.4]))
        h=LU.hand[0].location;boc.location=LU.r.matrix_basis@V((h.x-.045,h.y-.11,h.z+.035));boc.rotation_euler=(.16,0,.12);boc.scale=(1.05,)*3
        for i,q in enumerate(conf):a=d+.25;mont(q);q.location=(((i*53)%100/50-1)*.95,-1.35+((i*31)%100)/100*1.6,2.65+((i*17)%100)/100*.9-.62*a);q.rotation_euler=(a*5+i,a*4+i,i)
        cam(lerp((-.02,-3.05,1.50),(-.03,-3.42,1.50),sm(0,2.3,d)),(-.0,-.4,1.26),48,fs=4,foc=(.1,-1.1,1.4));light((0,-.9,1.45),-1,1.25,1,.45)
    else:
        SE.show(True);PA.show(True);LU.show(True);panneau();mont(boc);p=parle('S',t,.95);a1=B('s5',1)-C['N'];a2=B('s6',0)-C['N'];a3=B('s6',1)-C['N'];q1=sm(.0,.22,d)*(1-sm(a1-.14,a1+.06,d));q2=sm(a1-.14,a1+.10,d)*(1-sm(a2-.12,a2+.10,d));q3=sm(a2-.12,a2+.10,d)*(1-sm(a3-.12,a3+.10,d));q4=sm(a3-.12,a3+.10,d);wv=math.sin(d*6)*.018
        rep=(.30,-.30,.98);dr=(0,0,0)
        for w_,c_ in((q1,(.13,-.47,1.12)),(q2,(.40,-.32,1.13+wv)),(q3,(.27,-.36,1.24+wv)),(q4,(.24,-.42,1.02+.03*math.sin(d*11)))):dr=tuple(x+w_*y for x,y in zip(dr,c_))
        w_=max(0,1-q1-q2-q3-q4);dr=tuple(x+w_*y for x,y in zip(dr,rep))
        SE.pose(x=0,y=-1.10,z=.0,lean=.05+.03*q1+br,hp=.02+.06*q4,hy=.06*math.sin(d*2.1),hr=.07*math.sin(d*1.6)+.05*q2,ey=.10*q4*math.exp(-abs(d-a3-.3)*3),lid=.02,low=.20,bh=.55+.35*(q1+q3),bs=.12,hl=lerp((-.30,-.30,.98),(-.40,-.32,1.11-wv),q2),hrr=dr,sh=.25*q2,mn=('ouverte' if q2>.3 else 'repos','uno' if q1+q4>.4 else 'ouverte' if q2+q3>.4 else 'repos'),rl=(-110*q2 if 0 else 110*q2,-110*(q2+q3*.8)),tl=(0,-30*q4+10*q1),blink=bli(d,[.7,2.2,3.7,5.2]),**p)
        PA.pose(x=-.62,y=.72,hy=.30,hr=.05*math.sin(d*2),lid=.05,low=.5,bh=.6,sm=1,op=.15+.15*math.sin(d*7)**2,hl=(-.30,-.36,1.02),hrr=(.30,-.36,1.08),blink=bli(d,[1.1,3.1]))
        LU.pose(x=.66,y=-.42,rot=-.45,lean=.04,hy=-.05,hr=.06*math.sin(d*2.4+1),lid=.05,low=.5,bh=.6,sm=1,op=.10+.12*math.sin(d*8)**2,hl=(-.18,-.34,1.12),hrr=(.16,-.34,1.12),mn=('tient','tient'),blink=bli(d,[.9,2.9]))
        boc.location=LU.r.matrix_basis@V((-.01,-.43,1.115));boc.rotation_euler=(.10,0,-.45);boc.scale=(.95,)*3
        cam(lerp((0,-3.92,1.47),(0,-3.60,1.44),sm(0,5.2,d)),(0,-1.0,1.19),46,fs=1.8,foc=(0,-1.35,1.42));light((0,-1.10,1.42),-1,1.18,1,.42)
# main de Lucía qui tient le téléphone (plan L)
empty_main=empty();_p=mat('B97850',.45,.12)
from mains import main_tel
obj(main_tel().copy(),_p,empty_main)
_t=tube(.112,mat('E9B23C',.85),empty_main);settube(_t,[(.0,.10,-.255),(.02,.12,-.45),(.06,.13,-.80)],[.92,1.06,1.15])
_j=jouer
def jouer(t):
    cach(empty_main);_j(t)
    if os.environ.get('CAMX'):cam(*eval(os.environ['CAMX']))
    bpy.context.view_layer.update()
