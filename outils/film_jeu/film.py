# LE FILM « Il a pris le mauvais œuf » : héros en blocs + monstre réel + vraie forêt. Usage : film.py essai PLAN t1,t2 | film.py rendre PLAN a b
import sys,os,math,json,time,numpy as np
ICI='/root/travail/monstres/film/';sys.path.insert(0,ICI)
exec(open(ICI+'decor.py').read());exec(open(ICI+'heros.py').read())
import bete_anim
IPS=24;K=2.1;SOR=os.environ.get('DOS',ICI+'img/');os.makedirs(SOR,exist_ok=True)
lerp=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def s5(a,b,t):u=min(1,max(0,(t-a)/(b-a)));return u*u*u*(u*(6*u-15)+10)
def rebond(a,b,t,k=1.6):u=min(1,max(0,(t-a)/(b-a)));return 1+(k+1)*(u-1)**3+k*(u-1)**2          # dépasse un peu puis revient
def trem(t,g,f=1.):return np.array([math.sin(t*f*7.1+g)+.6*math.sin(t*f*13.7+g*2.3),math.sin(t*f*8.3+g*1.7)+.6*math.sin(t*f*12.1+g*3.1),math.sin(t*f*6.7+g*2.9)+.6*math.sin(t*f*15.3+g*.7)])/1.6
SOLB=lambda p:float(hsol(p[0]*K,p[1]*K))/K
# ---------- poses de la bête (repère à elle, à multiplier par 2,1) ----------
Q=[(3.6,11.5,.16),(2.6,9.2,.18),(1.2,7.0,.20),(-.5,5.0,.24)]
GUET=np.array(Q+[(-1.25,3.80,.27),(-1.18,3.05,.30),(-1.00,2.50,.42),(-.80,2.12,.72),(-.67,1.86,1.06),(-.60,1.55,1.27)])
BAS=np.array(Q+[(-1.25,3.9,.27),(-1.25,3.1,.30),(-1.02,2.65,.33),(-.80,2.30,.37),(-.62,2.00,.43),(-.50,1.72,.50)])
MONTE=np.array(Q+[(-1.15,3.6,.28),(-.75,2.70,.33),(.02,2.15,.52),(.30,1.98,1.02),(.26,1.72,1.58),(.02,1.22,1.93)])
HAUT=np.array(Q+[(-1.1,3.5,.28),(-.55,2.45,.34),(.28,1.95,.60),(.46,1.80,1.15),(.34,1.55,1.72),(.05,1.00,2.02)])
CRI=np.array(Q+[(-1.1,3.5,.28),(-.55,2.45,.34),(.28,1.95,.60),(.44,1.70,1.15),(.30,1.32,1.62),(.05,.62,1.66)])
PENCHE=np.array(Q+[(-1.1,3.5,.28),(-.45,2.45,.34),(.40,1.95,.60),(.72,1.62,1.02),(.66,1.18,1.22),(.36,.66,1.02)])
def mel(poses,u):
    """mélange de poses avec retard : la tête part avant, la queue suit"""
    return poses[0]*(1-u)+poses[1]*u
BO={}
def montrer_bete(par):
    if par is None:
        for o in BO.values():o.hide_render=True
        return None
    par=dict(par,sol=SOLB);G,inf=bete_anim.bete(par)
    for n,b in G.items():
        V_=np.concatenate(b['v']).astype(np.float32)
        if n not in BO:
            Fq=np.concatenate(b['f']);K_=np.concatenate(b['k']);tri=Fq[:,2]==Fq[:,3];fl=[q[:3] if z else q for q,z in zip(Fq.tolist(),tri)]
            me=bpy.data.meshes.new(n);me.from_pydata(V_.tolist(),[],fl);me.attributes.new('k','FLOAT','POINT').data.foreach_set('value',K_.astype(np.float32));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[n!='poil']*len(me.polygons));o=bpy.data.objects.new('B_'+n,me);COL.objects.link(o);me.materials.append(MAT[n]);o.scale=(K,)*3;BO[n]=o;CB.objects.link(o)
            if n in('plaque','ventre'):q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=int(E('SUB',1))
        else:me=BO[n].data;me.vertices.foreach_set('co',V_.ravel());me.update()
        BO[n].hide_render=False
    return {k:np.asarray(inf[k],float)*(K if k=='H' else 1) for k in('H','F','Uh','Sd')}
# yeux de la mère : même vert que l'œuf
t_=MAT['oeil'].node_tree;pb_=next(n for n in t_.nodes if n.type=='BSDF_PRINCIPLED');c_=nd(t_,'TexCoord').outputs['Object'];lk(t_,mix_(t_,rng_(t_,noise_(t_,c_,30,4,.5,1),.3,.7,0,1),(.02,.42,.20),(.18,1.,.50)),pb_.inputs['Emission Color']);YEUX=nd(t_,'Value');lk(t_,YEUX.outputs[0],pb_.inputs['Emission Strength']);YEUX.outputs[0].default_value=0.
LYEUX=lampe('POINT',(0,0,-50),None,0.,(.16,1.,.50),.12);LOEUF=lampe('POINT',(0,0,0),None,1.2,(.16,1.,.50),.10);BASSE=lampe('AREA',(.6,-1.4,.25),(0,2.0,3.6),0.,(1.,.58,.28),1.0);CONT=lampe('AREA',(2.9,4.6,4.8),(.4,2.6,3.2),0.,(.55,.80,1.),2.4)
CB=bpy.data.collections.new('pour_la_bete')
for l_ in(BASSE,CONT):l_.light_linking.receiver_collection=CB        # ces deux lampes n'éclairent que la bête, pas l'herbe
CLE=lampe('AREA',(1.2,-2.2,1.5),(0,.4,.8),0.,(1.,.80,.58),1.3);CH_=bpy.data.collections.new('pour_le_heros');[CH_.objects.link(o) for o in HO.values()];CLE.light_linking.receiver_collection=CH_
for m in list(bpy.data.materials):
    if m.use_nodes and m.name not in('brume',) and not m.name.startswith('Dots'):embrumer(m,.35 if m.name=='oeil' else 1.)
SOLH=lambda x,y,dz=0.:np.array([x,y,float(hsol(x,y))+dz])
OE0=np.array([0.,-.06]);OEZ=float(hsol(0,-.06))+.135
def cam(pos,vers,foc,point,f=2.2,sec=0.,t=0.,roul=0.):
    p=np.asarray(pos,float)+trem(t,1.3,.33)*.006*(1+sec*3);v=np.asarray(vers,float)+trem(t,4.1,.33)*.008*(1+sec*2)+trem(t,2.2,3.2)*.030*sec;CAM.location=p.tolist();q=(Vector(v.tolist())-Vector(p.tolist())).to_track_quat('-Z','Y');CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roul+.012*sec*math.sin(t*41),3,'Z')).to_euler();cd.lens=foc;cd.dof.focus_distance=float(np.linalg.norm(np.asarray(point,float)-p));cd.dof.aperture_fstop=f
def oeuf_en(p,rot_=(0,0,0),puls=1.):
    OEUF.location=tuple(float(q) for q in p);OEUF.rotation_euler=rot_;PULSE.outputs[0].default_value=2.6*puls;LOEUF.location=tuple(float(q) for q in np.asarray(p,float)+[0,-.02,.03]);LOEUF.data.energy=1.5*puls
coeur=lambda t:.62+.38*(math.exp(-((t*1.35%1)-.12)**2/.006)+.6*math.exp(-((t*1.35%1)-.34)**2/.008))    # battement « boum-boum »
def cle(e,p,vers=None):
    """lumière douce sur le héros seulement : e = force, p = position de la lampe"""
    CLE.data.energy=e;CLE.location=p;viser(CLE,vers if vers is not None else (0,.4,.8))
def reglages(lune=2.6,remp=55,ciel=.085,dens=.115,deb=2.6,lx=.62,ly=.80,expo=.9,force=1.,yeux=0.,basse=0.,cont=0.):
    LUNE.data.energy=lune;REMP.data.energy=remp;bg.inputs[1].default_value=ciel;FD.outputs[0].default_value=dens;F0.outputs[0].default_value=deb;FI.outputs[0].default_value=force;S_.view_settings.exposure=expo;YEUX.outputs[0].default_value=yeux;BASSE.data.energy=basse;CONT.data.energy=cont
    for t in(BR,wd.node_tree):
        for n in t.nodes:
            if n.name=='lunex':n.outputs[0].default_value=lx
            if n.name=='luney':n.outputs[0].default_value=ly
def debout(x,y,cap,e=.10):
    f=V(math.cos(cap),math.sin(cap),0);d=V(math.sin(cap),-math.cos(cap),0);r={}
    for s,n in((-1,'g'),(1,'d')):p=V(x,y,0)+d*s*e;r['pied_'+n]=(SOLH(p[0],p[1]),0.)
    return r
DUREE=dict(A=2.75,B=2.7,C=3.3,D=1.75,E=3.6)
def plan_A(t):
    """calme : l'œuf brille au premier plan, le petit arrive en trottinant, s'arrête net, se penche"""
    reglages(lune=2.4,remp=40,ciel=.08,dens=.12,deb=2.4,lx=.50,ly=.74);arr=1.75;x0,y0,x1,y1=.34,3.55,.08,.62;L_=math.hypot(x1-x0,y1-y0);cap=math.atan2(y1-y0,x1-x0);u=min(1,t/arr);w=u-.06*math.sin(math.pi*u) if u<1 else 1.;s=L_*w;f=V(math.cos(cap),math.sin(cap),0);d=V(math.sin(cap),-math.cos(cap),0);PAS=.62;ph=s/PAS;fin=s5(arr-.10,arr+.18,t);ped={}
    for sg,n,o in((-1,'g',0.),(1,'d',.5)):
        c_=(ph+o)%1;base=s-c_*PAS+.5*PAS*.5
        if c_<.5:av=s+PAS*.25-c_*PAS;z=0.;tg=-.25*max(0,.12-c_)/.12
        else:v=(c_-.5)/.5;av=s-PAS*.25+PAS*.5*s5(0,1,v);z=.10*math.sin(math.pi*v);tg=.7*math.sin(math.pi*v)*(1-v)
        av=av*(1-fin)+(s+.02*sg)*fin;p=V(x0,y0,0)+f*av+d*sg*.10;ped['pied_'+n]=(SOLH(p[0],p[1],z*(1-fin)),tg*(1-fin))
    q=V(x0,y0,0)+f*s;reb=abs(math.sin(ph*2*math.pi))*.035*(1-fin);pen=.16*(1-fin)+.42*rebond(arr+.12,arr+.55,t,1.2)*(t>arr+.12)-.10*math.exp(-((t-arr)/.10)**2)
    md=q+d*.27+f*.24+V(0,0,float(hsol(q[0],q[1]))+.66+reb+.02*math.sin(ph*2*math.pi)-.05*s5(arr+.1,arr+.6,t));mg=q-d*.27+f*(.05-.20*math.sin(ph*2*math.pi)*(1-fin)+.10*fin)+V(0,0,float(hsol(q[0],q[1]))+.52)
    H_=heros(dict(t=t,pos=(q[0],q[1]),cap=cap,hz=.43+reb-.03*fin,penche=pen,roule=.05*math.sin(ph*2*math.pi)*(1-fin),main_g=mg,main_d=md,tete=(.0,-.10*(1-fin)-.05*fin,.16*s5(arr+.35,arr+.75,t)),bouche='sourire' if t<arr+.12 else 'o' if t<arr+.62 else 'rire',cligne=math.exp(-((t-arr-.30)/.05)**2),yeux=1+.22*rebond(arr+.05,arr+.3,t),sourcils=(.012*fin,.0),vent=.75*(1-fin)+.12,**ped))
    lanterne(md-V(0,0,.24),.28*math.sin(ph*2*math.pi+.6)*(1-fin)+.22*math.sin((t-arr)*9)*math.exp(-max(0,t-arr)*3)*fin,1.9+.10*math.sin(t*23),cap+1.57);oeuf_en((OE0[0],OE0[1],OEZ),(.10,.14,0),coeur(t)*1.15);montrer_bete(None)
    m=s5(.35,1.35,t);cle(14,(1.0,-.9,1.2),(q[0],q[1],.7));cam(lerp((.50,-1.62,.34),(.34,-1.50,.40),s5(0,2.7,t)),lerp((.10,.6,.42),(.03,.35,.50),s5(0,2.7,t)),30,lerp((0,-.06,.2),H_['tete'],m),2.0,0,t);return H_,None
def plan_B(t):
    """il soulève l'œuf, tout content ; derrière lui, des yeux verts s'allument puis montent"""
    y_=lambda i:s5(.95+.05*i,1.12+.05*i,t);clig=1-.95*math.exp(-((t-1.75)/.055)**2);reglages(lune=2.2,remp=48,ciel=.075,dens=.17,deb=2.2,lx=.30,ly=.72,force=.85,yeux=9*y_(0)*clig,cont=60*s5(1.5,2.7,t));cap=-math.pi/2-.05;lv=rebond(.10,.55,t,1.3)
    saut=.0;st=0.
    for a in(.62,1.02):
        v=(t-a)/.34
        if 0<v<1:saut+=.10*4*v*(1-v)
        st+=.035*math.exp(-((t-a+.03)/.06)**2)+.03*math.exp(-((t-a-.36)/.05)**2)
    pos=(.02,.42);z0=float(hsol(*pos));e=lerp((0.,-.02,z0+.34),(.0,.13,z0+.655),lv)+V(.012*math.sin(t*3),0,saut*1.15);ped=debout(*pos,cap,.105)
    for n in'gd':p,_=ped['pied_'+n];ped['pied_'+n]=(p+V(0,0,saut),.35*min(1,saut*12))
    H_=heros(dict(t=t,pos=pos,cap=cap,hz=.43+saut-st,penche=.38*(1-lv)+.02-.05*lv,main_g=e+V(.125,.03,-.03),main_d=e+V(-.125,.03,-.03),tete=(.10*math.sin(t*2.3)*s5(1.2,1.8,t),-.18*lv+.02,.10*math.sin(t*3.6)*s5(.6,1.,t)),bouche='o' if t<.30 else 'rire' if t<1.55 else 'sourire',cligne=max(math.exp(-((t-.42)/.05)**2),math.exp(-((t-2.05)/.05)**2)),yeux=1.16,sourcils=(.016,.0),vent=.10+.35*s5(1.7,2.6,t),**ped))
    lanterne(SOLH(-.50,.02,.02),0,1.9+.10*math.sin(t*21)-1.1*s5(1.75,1.95,t)*(1-s5(1.95,2.3,t)),.5);oeuf_en(e+V(0,-.005,.0),(.12*math.sin(t*3),.10,t*.3),1.15+.25*coeur(t))
    u=s5(1.25,2.9,t);C=mel((BAS,GUET),u)+np.outer(np.linspace(0,1,10)**3,trem(t,.4,.12)*.02);inf=montrer_bete(dict(T=t,C=C,F=lerp((.18,-1,-.02),(.16,-1,-.24),u),op=.15+.25*u,marche=t*.5,pas=.5*(1-u),ouvre=.2*u)) if t>.80 else montrer_bete(None)
    k=s5(0,2.7,t);cam(lerp((.20,-1.62,.70),(.13,-1.36,.74),k),lerp((-.03,.4,.72),(-.10,.5,.86),k),33,H_['tete']+V(0,-.1,0),1.8,0,t);cle(12,(.9,-1.6,1.3),(0,.4,.8));return H_,inf
def plan_C(t):
    """vu d'en bas : la mère se dresse derrière lui ; il sent un souffle, se retourne, se fige"""
    u=s5(-.35,2.05,t);reglages(lune=3.4,remp=62,ciel=.095,dens=.105,deb=3.2,lx=.54,ly=.70,force=1.15,yeux=7,basse=34*s5(.3,1.6,t),cont=170,expo=1.0);C=mel((MONTE,HAUT),u)+np.outer(np.linspace(0,1,10)**2,trem(t,.4,.10)*.035);C[:,0]+=np.linspace(0,1,10)**2*.05*math.sin(t*1.7)
    inf=montrer_bete(dict(T=t,C=C,F=lerp((.05,-1,-.25),(-.03,-1,-.52),u),op=.25+.35*s5(1.7,2.6,t),ma=.02+.10*s5(1.5,2.4,t),ouvre=.25+.75*rebond(.9,1.9,t,1.2),ant=.05*u,roulis=.10*math.sin(t*1.1)));cap=-math.pi/2-.05;pos=(-.10,.30);z0=float(hsol(*pos));tr=s5(1.15,1.75,t);peur=s5(1.75,1.95,t);tb=.006*math.sin(t*75)*peur;ped=debout(*pos,cap,.105);e=V(-.10+tb,.06,z0+.58-.03*peur)
    H_=heros(dict(t=t,pos=(pos[0]+tb,pos[1]),cap=cap,hz=.43-.035*peur,penche=.0+.05*peur,tourne=.0,main_g=e+V(.125,.03,-.03),main_d=e+V(-.125,.03,-.03),tete=(1.05*tr,-.42*tr,-.12*tr),bouche='sourire' if t<1.0 else 'plat' if t<1.72 else 'o',yeux=1.12+.30*rebond(1.72,1.95,t),cligne=math.exp(-((t-.85)/.05)**2),sourcils=(.004+.018*peur,-.45*peur),vent=.35+.25*math.sin(t*2),**ped))
    lanterne(SOLH(-.68,.10,.02),0,.9+.1*math.sin(t*19),.5);oeuf_en(e,(0,.1,.2),1.1+.4*coeur(t*1.5));k=s5(0,3.3,t);cam(lerp((.42,-2.55,.36),(.34,-2.25,.30),k),lerp((-.02,1.2,1.42),(.02,1.3,1.95),s5(0,2.2,t)),24.5,H_['tete'],3.2,.35*s5(1.0,1.3,t)*(1-s5(1.5,2.2,t)),t);return H_,inf
def plan_D(t):
    """le cri : la tête fonce vers nous, la gueule s'ouvre, tout tremble"""
    a=s5(0,.42,t);r=rebond(.36,.66,t,1.5);f_=s5(1.45,1.75,t);u=r*(1-.25*f_);reglages(lune=3.2,remp=20,ciel=.09,dens=.12,deb=3.0,lx=.55,ly=.62,force=1.1,yeux=8,basse=0,cont=150,expo=1.05);C=HAUT*(1-u)+CRI*u-np.outer(np.linspace(0,1,10)**2,[0,-.16,-.02])*a*(1-r);sec=r*(1-f_);C=C+np.outer(np.linspace(0,1,10)**3,trem(t,.9,2.6)*.016*sec)
    inf=montrer_bete(dict(T=t*1.6,C=C,F=lerp((-.03,-1,-.42),(-.02,-1,-.40),u),op=.2+1.25*max(0,r)*(1-.5*f_),ma=.02+.10*max(0,r)+.010*math.sin(t*60)*sec,ouvre=.6+.6*r,ant=-.10*r,bave=1+.8*r));heros(dict(t=t,pos=(-.10,-6.),cap=-1.6,hz=.43,bouche='o',**debout(-.10,-6.,-1.6)));lanterne((0,-6,.0));oeuf_en((0,-6.2,.6),(0,0,0),0)
    LOEUF.location=(.05,-.25,2.55);LOEUF.data.energy=9*r;REMP.data.energy=20;FEU.location=(-.55,-.35,2.05);FEU.data.energy=34*(.75+.25*math.sin(t*31));cam(lerp((.30,-1.55,2.62),(.10,-1.38,2.86),a),inf['H']+inf['F']*.30+V(0,0,-.16),31,inf['H']+inf['F']*.5,3.4,.25+1.5*sec,t);return None,inf
def plan_E(t):
    """il repose l'œuf tout doucement, deux petites tapes, et s'en va sur la pointe des pieds ; la mère penche la tête"""
    reglages(lune=3.0,remp=58,ciel=.09,dens=.115,deb=3.0,lx=.42,ly=.72,force=1.05,yeux=6,basse=16,cont=120,expo=1.0);cap=-math.pi/2+.10;pos=np.array([-.12,.46]);z0=float(hsol(*pos));b=s5(.0,1.05,t);rl=s5(1.95,2.2,t);dep=max(0,t-2.2);tp=.5*(math.exp(-((t-1.42)/.055)**2)+math.exp(-((t-1.72)/.055)**2))
    e=lerp((-.10,.18,z0+.52),(OE0[0],OE0[1]+.0,OEZ),b);PAS=.30;n_=dep/.26;k=int(n_);fr=n_-k;av=(k+s5(0,.62,fr))*PAS*.5 if dep>0 else 0.;px=pos[0]-av*1.0;py=pos[1]+av*.12;ped={};lev=s5(2.15,2.3,t)
    for sg,n,o in((-1,'g',0),(1,'d',1)):
        kk=k-((k+o)%2);q=0 if dep<=0 else max(0,kk+ (0))*PAS*.5;mv=(k+o)%2==0 and dep>0;pr=(k)*PAS*.5+PAS*.5*s5(0,.62,fr) if mv else (k)*PAS*.5;xx=pos[0]-pr+ (-sg*.105)*(1-.35*lev)*-1*(-1);ped['pied_'+n]=(SOLH(xx,pos[1]+pr*.12+.02*sg*lev,(.09*math.sin(math.pi*min(1,fr/.62)) if mv else 0)+.035*lev),.55*lev)
    acc=b*(1-s5(1.95,2.2,t));mg=lerp(e+V(.125,.03,-.03),(px+.27,py-.06,z0+.60),rl);md=lerp(e+V(-.125,.03,-.03),(px-.27,py-.10,z0+.62),rl);tap=s5(1.12,1.30,t)*(1-rl);md=md*(1-tap)+tap*(np.array([OE0[0]-.01,OE0[1]+.03,OEZ+.215-.045*tp*2]));mg=lerp(mg,(pos[0]+.24,pos[1]-.12,z0+.36),tap*(1-rl))
    rg=s5(.95,1.15,t)*(1-s5(1.25,1.40,t))+s5(1.80,1.95,t);tb=.004*math.sin(t*70)*(1-b*.5)
    H_=heros(dict(t=t,pos=(px+tb,py),cap=cap-.55*rl,hz=.42-.13*acc+.045*lev+.012*abs(math.sin(n_*math.pi))*lev,penche=.12+.62*acc-.06*rl,main_g=mg,main_d=md,tete=(.0+.75*rg*(1-rl)+.55*rl,-.10-.38*rg+.25*acc*(1-rg),.10*tp),bouche='grimace' if t<1.95 else 'sourire',yeux=1.24,sourcils=(.016,-.42),cligne=math.exp(-((t-.72)/.05)**2)+math.exp(-((t-2.02)/.05)**2),vent=.12,**ped))
    lanterne(SOLH(-.80,.02,.02),0,.95+.05*math.sin(t*19),.5);oeuf_en((e[0],e[1],e[2]-.006*tp*2),(.10*b,.14*b,.2),1.+.2*coeur(t));p=s5(-.3,1.5,t);s_=s5(2.25,3.4,t);C=mel((HAUT,PENCHE),p)+np.outer(np.linspace(0,1,10)**2,trem(t,.4,.10)*.02);C[:,0]-=np.linspace(0,1,10)**3*.30*s_
    inf=montrer_bete(dict(T=t,C=C,F=lerp(lerp((-.03,-1,-.45),(-.20,-1,-.62),p),(-.62,-1,-.42),s_),op=.22+.08*math.sin(t*2.2),ma=.01,ouvre=.35*(1-p)+.12,roulis=.34*s5(2.4,3.0,t),ant=.02));k_=s5(0,3.6,t);cle(16,(.9,-1.9,1.35),(px,py,.7));cam(lerp((.50,-2.42,.66),(.42,-2.30,.70),k_),lerp((.17,.6,1.04),(.09,.6,1.04),k_),26.5,H_['tete'],3.0,0,t);return H_,inf
def plan_P(t):
    """affiche : il sourit, elle est là"""
    H_,inf=plan_C(.62);reglages(lune=3.6,remp=70,ciel=.10,dens=.066,deb=3.3,lx=.54,ly=.72,force=1.1,yeux=5.5,basse=62,cont=260,expo=1.12)
    C=HAUT.copy();inf=montrer_bete(dict(T=.9,C=C,F=(-.05,-1,-.50),op=.75,ma=.09,ouvre=1.,ant=.05,roulis=.06));lanterne(SOLH(-.58,-.10,.02),0,2.6,.5);cam((.40,-2.45,.34),(.00,1.25,1.80),24.5,H_['tete'],4.5,0,.6);return H_,inf
exec(open(ICI+'bebe.py').read())
def foulee(t,s,cap,x0,y0,fin,PAS=.62,ec=.10,ht=.10):
    """un pas trottiné : s = distance parcourue ; renvoie position, avant, droite, phase, pieds"""
    f=V(math.cos(cap),math.sin(cap),0);d=V(math.sin(cap),-math.cos(cap),0);ph=s/PAS;ped={}
    for sg,n,o in((-1,'g',0.),(1,'d',.5)):
        c_=(ph+o)%1
        if c_<.5:av=s+PAS*.25-c_*PAS;z=0.;tg=-.25*max(0,.12-c_)/.12
        else:v=(c_-.5)/.5;av=s-PAS*.25+PAS*.5*s5(0,1,v);z=ht*math.sin(math.pi*v);tg=.7*math.sin(math.pi*v)*(1-v)
        av=av*(1-fin)+(s+.02*sg)*fin;p=V(x0,y0,0)+f*av+d*sg*ec;ped['pied_'+n]=(SOLH(p[0],p[1],z*(1-fin)),tg*(1-fin))
    return V(x0,y0,0)+f*s,f,d,ph,ped
def plan_F(t):
    """gros plan : l'œuf tremble, se fend, la coquille saute ; le bébé sort la tête, coquille en chapeau, cligne, puis regarde le héros"""
    reglages(lune=2.8,remp=50,ciel=.085,dens=.13,deb=1.9,lx=.34,ly=.70,force=1.,expo=1.05);OUV=1.15;c=V(OE0[0],OE0[1],OEZ);montrer_bete(None);kn=sum(math.exp(-((t-a)/.045)**2)*(.5+.5*i/3) for i,a in enumerate((.18,.46,.72,.94)));gon=s5(.55,OUV,t)
    # le héros, à gauche, s'est arrêté net et se retourne
    pos=(-.74,1.02);cap=math.pi*1.05;ped=debout(*pos,cap,.10);rg=s5(OUV+.15,OUV+.55,t);H_=heros(dict(t=t,pos=pos,cap=cap,hz=.43,penche=.05,tourne=.50*rg,tete=(1.30*rg,-.05+.22*rg,.0),bouche='o' if t>OUV else 'plat',yeux=1.15+.25*rg,sourcils=(.004+.016*rg,-.2),vent=.14,**ped));lanterne(SOLH(-.42,.62,.02),0,1.6,.5);cle(16,(.5,-1.2,1.2),(-.7,1.,.8))
    q=(.10+.045*kn*math.sin(t*75),.14+.05*kn*math.cos(t*63),.2);p=c+V(.006*kn*math.sin(t*80),0,.010*kn)
    if t<OUV:
        oeuf_ouvert(False);oeuf_en(p,q,1.0+1.5*kn+1.6*gon);montrer_bebe(None);inf=None
    else:
        oeuf_ouvert(True);u=t-OUV;R_=np.array(Matrix.Rotation(q[1],3,'Y')@Matrix.Rotation(q[0],3,'X'));poser(COQB,c,R_[:,0],R_[:,1],R_[:,2]);COQE.outputs[0].default_value=.05+.35*math.exp(-u*3.2);PULSE.outputs[0].default_value=1.6+2.5*math.exp(-u*3);LOEUF.location=(c+V(0,-.02,.06)).tolist();LOEUF.data.energy=1.4+7*math.exp(-u*4)
        h=rebond(0,.42,u,2.0);re=s5(1.42,1.80,u);hop=.018*abs(math.sin(u*5.2))*math.exp(-u*.7)*(u>.42);H0=c+V(-.008-.030*re,-.030+.004*math.sin(u*3),-.045+.195*h+hop)
        C=[c+V(.045,.05,-.075),c+V(-.05,.035,-.078),c+V(-.015,-.05,-.066),c+V(.028,.0,-.035),c+V(.012,.012,.0+.030*h),c+V(0,.004,.020+.085*h),H0];dg=.42*math.sin((u-.55)*4.6)*s5(.45,.65,u)*(1-re)
        F_=lerp((.16+dg,-1,.10-.35*math.exp(-u*7)),(-.95,-.62,.62),re);cl=max(math.exp(-((u-.52)/.06)**2),math.exp(-((u-.74)/.05)**2),math.exp(-((u-1.98)/.055)**2))
        inf=montrer_bebe(dict(T=t*1.4,C=C,F=F_,roulis=.22*math.sin(u*3.1)*s5(.5,.8,u)+.25*re,op=.1+1.6*math.exp(-((u-1.12)/.12)**2)+1.6*math.exp(-((u-2.12)/.13)**2),lat=.40,ouvre=.35,cligne=cl,fond=(c[2]-.10)/KB,ant=.05*math.sin(u*9)));chapeau(inf,.50,.55*max(0,1-u/.30)*(u<.30)*.5)
    k=s5(0,3.6,t);cam(lerp((.34,-1.06,.36),(.26,-.96,.35),k),lerp((-.05,.0,.21),(-.06,.0,.29),s5(OUV-.1,OUV+.7,t)),38,c+V(0,-.05,.06),2.4,.5*math.exp(-abs(t-OUV)*7),t);return H_,inf
def plan_G(t):
    """il part en trottinant vers nous ; le bébé le suit ; il s'arrête, regarde en bas… et deux grands yeux s'allument dans la brume"""
    for o in(OEUF,COQB):o.hide_render=True
    COQE.outputs[0].default_value=.08;PULSE.outputs[0].default_value=2.0;LOEUF.data.energy=1.0;LOEUF.location=(0,0,.25)
    reglages(lune=2.6,remp=60,ciel=.085,dens=.125,deb=2.6,lx=.52,ly=.74,force=1.,yeux=9*s5(2.75,2.95,t)*(1-.95*math.exp(-((t-3.5)/.06)**2)),cont=70*s5(2.8,3.6,t),expo=1.05);x0,y0,x1,y1=-.30,-.35,-.02,-1.95;L_=math.hypot(x1-x0,y1-y0);cap=math.atan2(y1-y0,x1-x0);arr=1.95;s=L_*min(1,t/arr);fin=s5(arr-.12,arr+.14,t);q,f,d,ph,ped=foulee(t,s,cap,x0,y0,fin)
    reb=abs(math.sin(ph*2*math.pi))*.035*(1-fin);z0=float(hsol(q[0],q[1]));bas=s5(2.10,2.42,t);nous=s5(3.05,3.30,t)
    md=q+d*.30+f*(.05+.16*math.sin(ph*2*math.pi)*(1-fin))+V(0,0,z0+.55+reb);mg=q-d*.30+f*(.05-.16*math.sin(ph*2*math.pi)*(1-fin))+V(0,0,z0+.55+reb)
    H_=heros(dict(t=t,pos=(q[0],q[1]),cap=cap,hz=.43+reb-.02*fin,penche=.12*(1-fin)+.05*bas*(1-nous),roule=.05*math.sin(ph*2*math.pi)*(1-fin),main_g=mg,main_d=md,tete=(.62*bas*(1-nous),-.10*(1-fin)+.42*bas*(1-nous)-.12*nous,.10*bas*(1-nous)),bouche='sourire' if t<2.3 else 'o' if t<3.0 else 'grimace',yeux=1.10+.22*rebond(2.35,2.55,t),cligne=max(math.exp(-((t-1.2)/.05)**2),math.exp(-((t-3.02)/.05)**2)),sourcils=(.004+.014*bas,-.25*nous),vent=.70*(1-fin)+.14,**ped));lanterne(md-V(0,0,.24),.25*math.sin(ph*2*math.pi+.6)*(1-fin),1.7+.1*math.sin(t*23),cap+1.57)
    arb=2.15;sb=(L_+.62)*min(1,max(0,t)/arb)**1.08-.46;fb=s5(arb-.1,arb+.2,t)
    def ch(s_):w=.035*math.sin(s_*11+1);p=V(x0,y0,0)+f*s_-d*(.43+w);return p                   # sa trace, à droite de l'image, un peu en zigzag
    C=[]
    for i in range(7):
        s_=sb-(6-i)*.088;p=ch(s_);C.append(V(p[0],p[1],float(hsol(p[0],p[1]))+[.030,.036,.042,.046,.060,.105+.02*fb,.150+.045*fb][i]+(.010*math.sin(t*16-i) if i>3 else 0)*(1-fb)))
    vers=H_['tete']-C[-1];vers=vers/np.linalg.norm(vers);Fb=lerp(V(f[0],f[1],.05),nz(vers*1.0+V(0,-.55,0)),fb);inf=montrer_bebe(dict(T=t*1.4,C=C,F=Fb,roulis=.12*math.sin(t*8)*(1-fb)+.28*fb,op=.15+1.7*math.exp(-((t-2.62)/.13)**2),marche=max(0,sb+.4)/.16,pas=1-fb,ouvre=.15,cligne=max(math.exp(-((t-1.0)/.05)**2),math.exp(-((t-2.9)/.055)**2)),ant=.04*math.sin(t*9)));chapeau(inf,.50,.02*abs(math.sin(t*8))*(1-fb))
    if t>2.7:C2=GUET.copy();C2[:,0]+=.20*np.linspace(0,1,10)**2;montrer_bete(dict(T=t,C=C2+np.outer(np.linspace(0,1,10)**3,trem(t,.4,.12)*.02),F=(.02,-1,-.28),op=.2,ouvre=.2))
    else:montrer_bete(None)
    cle(15,(.9,-3.4,1.3),(q[0],q[1],.7));k=s5(0,3.9,t);cam(lerp((.20,-4.05,.52),(.16,-3.92,.56),k),lerp((.10,-1.5,.62),(.12,-1.5,.74),s5(1.9,3.1,t)),31,H_['tete'],2.8,0,t);return H_,inf
DUREE.update(F=3.7,G=4.0)
PLANS=dict(P=plan_P,A=plan_A,B=plan_B,C=plan_C,D=plan_D,E=plan_E,F=plan_F,G=plan_G)
for m in bpy.data.materials:m.cycles.emission_sampling='NONE'      # la brume est une couleur, pas une lampe : sinon 15 s perdues par image
def ecran(p):
    from bpy_extras.object_utils import world_to_camera_view as w;q=w(S_,CAM,Vector(np.asarray(p,float).tolist()));return [round(q.x,4),round(1-q.y,4),round(q.z,3)]
def image(P,k,sortie):
    if P not in 'FG':montrer_bebe(None);oeuf_ouvert(False)
    cle(0,(0,-3,2));H_,inf=PLANS[P](k/IPS);bpy.context.view_layer.update();S_.render.filepath=sortie;bpy.ops.render.render(write_still=True);return dict(k=k,heros=ecran(H_['tete']+V(0,0,.24)) if H_ else None,bete=ecran(inf['H']+inf['Uh']*(.62 if P in 'PBCDE' else .16)) if inf else None,oeuf=ecran(np.array(OEUF.location)))
if __name__=='__main__':
    if sys.argv[1]=='essai':
        for P,ts in zip(sys.argv[2::2],sys.argv[3::2]):
            for t in ts.split(','):t0=time.time();r=image(P,round(float(t)*IPS),f'{SOR}essai_{P}_{float(t):.2f}.png');print(P,t,round(time.time()-t0,1),'s',r,flush=True)
        print('FINI essai',flush=True)
    else:
        P=sys.argv[2];a,b=int(sys.argv[3]),int(sys.argv[4]);pas=int(sys.argv[5]) if len(sys.argv)>5 else 1
        for k in range(a,min(b,round(DUREE[P]*IPS)),pas):
            f=f'{SOR}{P}_{k:03d}.png'
            if os.path.exists(f) and os.path.exists(f+'.json'):continue
            t0=time.time();r=image(P,k,f);json.dump(r,open(f+'.json','w'));print(P,k,round(time.time()-t0,1),flush=True)
        print('FINI',P,a,b,flush=True)
