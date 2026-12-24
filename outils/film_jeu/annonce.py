# Bande-annonce « Roblox, c'est un jeu pour enfants » : même héros, même geste, deux mondes.
# annonce.py essai PLAN t1,t2 | annonce.py rendre PLAN a b [pas]    plans : K (monde mignon) N (la nuit, les yeux) C D (film.py) M (il la chevauche) V (vote)
import sys,os
ICI='/root/travail/monstres/film/'
src=open(ICI+'monture.py').read();src=src[:src.rindex("if __name__==")];exec(compile(src,'monture','exec'))
FORET=[o for o in bpy.data.objects if o.name not in HO and o.type in('MESH','CURVE','EMPTY')]
BASE_HIDE={o.name:o.hide_render for o in FORET}
COLK=bpy.data.collections.new('monde_enfant');bpy.context.scene.collection.children.link(COLK);KO=[]
def srgb(h):return tuple(((c/255+.055)/1.055)**2.4 if c/255>.04045 else c/255/12.92 for c in(int(h[i:i+2],16) for i in(1,3,5)))
MK={}
def plastique(h,r=.38):
    if h not in MK:
        m=bpy.data.materials.new('k_'+h);m.use_nodes=True;pb=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');pb.inputs['Base Color'].default_value=(*srgb(h),1);pb.inputs['Roughness'].default_value=r;pb.inputs['Coat Weight'].default_value=.3;m.cycles.emission_sampling='NONE';MK[h]=m
    return MK[h]
def mat_sol(h):
    m=plastique(h,.85);next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Coat Weight'].default_value=0;return m
mat_sol('#4fc62f');mat_sol('#8df062')
def bloc(p,d,h,bev=.04,rz=0.,ry=0.,parent=None):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.)
    for v in bm.verts:v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
    if bev:bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=min(bev,.45*min(d)),segments=3,affect='EDGES',profile=.6)
    me=bpy.data.meshes.new('k');bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(plastique(h));o=bpy.data.objects.new('k_bloc',me);COLK.objects.link(o);o.location=p;o.rotation_euler=(0,ry,rz);KO.append(o)
    if parent:o.parent=parent
    return o
# sol en damier de deux verts, collines en cubes, arbres-cubes, nuages-cubes, arc-en-ciel en blocs, soleil qui sourit
Z0=float(hsol(.02,.42))
for i in range(-9,10):
    for j in range(-3,22):bloc((i*1.0,j*1.0-.2,Z0-.25),(1.,1.,.5),'#4fc62f' if (i+j)%2 else '#8df062',.03)
rk=np.random.default_rng(7)
def arbre(x,y,e=1.):
    bloc((x,y,Z0+.45*e),(.34*e,.34*e,.9*e),'#8a5a34',.05);bloc((x,y,Z0+1.25*e),(1.25*e,1.25*e,.85*e),'#2fb344',.12);bloc((x,y,Z0+1.95*e),(.85*e,.85*e,.7*e),'#46cc58',.10)
for x,y,e in((-2.6,4.2,1.1),(2.55,4.6,1.2),(-3.9,7.0,1.5),(4.1,7.6,1.5),(-2.4,9.6,1.3),(2.9,10.8,1.4),(-6.,11.,2.),(6.2,12.,2.)):arbre(x,y,e)
for x,y,z,e in((-3.2,16,6.2,1.2),(2.2,18,8.0,1.5),(4.6,15,5.2,.9),(-1.0,20,9.6,1.1)):
    for dx,dz,s in((0,0,1.),(.85,-.12,.72),(-.85,-.10,.78),(.25,.42,.66)):bloc((x+dx*e,y,z+dz*e),(1.2*e*s,.8*e*s,.72*e*s),'#ffffff',.14)
for k_,h in enumerate(('#ff5a5a','#ff9f3a','#ffe04a','#58d65c','#4aa8ff','#9a6bff')):
    R_=5.6-.42*k_
    for a in np.linspace(.06,math.pi-.06,24):bloc((R_*math.cos(a)+.6,15.5,Z0+R_*math.sin(a)*1.0),(.42,.42,math.pi*R_/24*1.04),h,.03,0,-a+0.)
for x,y,h in((-1.15,1.3,'#ff6fb0'),(1.25,1.6,'#ffd23f'),(-1.7,2.6,'#6ec8ff'),(1.9,3.0,'#ff8a5c'),(.95,.75,'#ffffff'),(-.85,.55,'#ffd23f')):
    bloc((x,y,Z0+.11),(.035,.035,.22),'#2fa344',.008)
    for dx,dz in((-.06,0),(.06,0),(0,.06),(0,-.06)):bloc((x+dx,y,Z0+.25+dz),(.062,.05,.062),h,.014)
    bloc((x,y-.012,Z0+.25),(.05,.055,.05),'#ffe04a' if h!='#ffd23f' else '#ff8a3a',.014)
# œufs peints : un tenu par le héros, deux au sol
def oeuf_peint(h1,h2,r=.115):
    P=[];F=[];n,m=20,28
    for i in range(n+1):
        a=math.pi*i/n
        for j in range(m):b=2*math.pi*j/m;q=1-.16*math.cos(a);P.append((r*math.sin(a)*math.cos(b)*q,r*math.sin(a)*math.sin(b)*q,r*1.28*math.cos(a)))
    F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)];me=bpy.data.meshes.new('ko');me.from_pydata(P,[],F);me.materials.append(plastique(h1,.25));me.materials.append(plastique(h2,.25));me.materials.append(plastique('#ffffff',.25))
    for f_ in me.polygons:i=f_.index//m;j=f_.index%m;f_.material_index=1 if i in(8,9) else 2 if (i in(5,12) and (j//2)%2==0) else 0
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('k_oeuf',me);COLK.objects.link(o);KO.append(o);return o
OK1=oeuf_peint('#ff5fa8','#ffe04a');OK2=oeuf_peint('#4ab8ff','#ffffff',.10);OK3=oeuf_peint('#ffb33a','#ff5a5a',.09);OK2.location=(.30,-.28,Z0+.12);OK3.location=(-.36,-.36,Z0+.10);OK3.rotation_euler=(.2,.3,0)
# la chenille mignonne : la nôtre, version cubes
LARVE=bpy.data.objects.new('k_larve',None);COLK.objects.link(LARVE);KO.append(LARVE);TETEK=bpy.data.objects.new('k_tete',None);COLK.objects.link(TETEK);TETEK.parent=LARVE;KO.append(TETEK)
V1,V2='#b7e05a','#8fc23c'
for k_ in range(1,6):bloc((0,.62*k_,-.10*k_-.02),(.74-.05*k_,.70,.74-.05*k_),V1 if k_%2==0 else V2,.09,parent=LARVE)
bloc((0,0,0),(1.0,.92,.86),V1,.11,parent=TETEK)
YK=[]
for s in(-1,1):
    bloc((s*.235,-.455,.10),(.36,.06,.38),'#ffffff',.03,parent=TETEK);YK.append(bloc((s*.215,-.492,.085),(.17,.04,.24),'#14141c',.02,parent=TETEK));YK.append(bloc((s*.215+.04,-.515,.145),(.06,.02,.07),'#ffffff',.01,parent=TETEK))
    bloc((s*.40,-.465,-.17),(.13,.03,.06),'#ff8fa8',.012,parent=TETEK)
    q=bloc((s*.27,-.05,.62),(.07,.07,.42),V2,.02,0,s*.22,parent=TETEK);bloc((s*.33,-.05,.88),(.18,.18,.18),V2,.05,parent=TETEK)
SOU=[bloc((x,-.475,-.20+.10*abs(x)/.16-.0),(.075,.03,.05),'#14141c',.012,parent=TETEK) for x in(-.16,-.08,0,.08,.16)]
CIELK=bpy.data.worlds.new('ciel_enfant');CIELK.use_nodes=True;CIELK.node_tree.nodes['Background'].inputs[0].default_value=(.23,.62,1.,1);CIELK.node_tree.nodes['Background'].inputs[1].default_value=1.05
SOLEIL=lampe('SUN',(3,-4,6),(0,.5,.5),0.,(1.,.95,.84),.02);COLK.objects.link(SOLEIL);KO.append(SOLEIL)
WREEL=S_.world;VT=S_.view_settings.view_transform;LK=S_.view_settings.look
LAMPES=[o for o in bpy.data.objects if o.type=='LIGHT' and o is not SOLEIL];LAMPK={}
def monde(enfant):
    COLK.hide_render=not enfant;S_.world=CIELK if enfant else WREEL
    for o in FORET:o.hide_render=True if enfant else BASE_HIDE.get(o.name,False)
    S_.view_settings.view_transform='Standard' if enfant else VT
    if not enfant:S_.view_settings.look=LK
    else:
        S_.view_settings.look='None';S_.view_settings.exposure=-.18
    SOLEIL.data.energy=3.1 if enfant else 0
    for l_ in LAMPES:l_.hide_render=enfant
def plan_K(t):
    """monde mignon : même geste que la nuit ; derrière lui la chenille cube sort la tête, toute contente"""
    H_,_=plan_B(min(t,.79)) if t<.80 else plan_B(t);montrer_bete(None);monde(True);lanterne((0,-9,0))
    OEUF.hide_render=True;o=OEUF.location;OK1.location=o;OK1.rotation_euler=OEUF.rotation_euler;SOLEIL.rotation_euler=Vector((-.42,.80,-1.0)).to_track_quat('-Z','Y').to_euler()
    m=rebond(.75,1.25,t,1.9) if t>.75 else 0.;bal=math.sin((t-1.2)*6.5)*.10*s5(1.1,1.5,t);LARVE.location=(-1.02,2.7,Z0-1.15+3.15*m+.06*abs(math.sin(t*7))*s5(1.2,1.4,t));LARVE.rotation_euler=(0,0,.10);TETEK.rotation_euler=(-.10,bal,.05)
    cl=max(.08,1-math.exp(-((t-1.62)/.05)**2)-math.exp(-((t-2.25)/.05)**2))
    for y in YK:y.scale=(1,1,cl)
    return H_,None
def plan_N(t):
    """même cadre, la vraie forêt : il sourit encore ; derrière, deux grappes d'yeux s'allument, puis montent"""
    y_=lambda i:s5(.45+.05*i,.62+.05*i,t);clig=1-.95*math.exp(-((t-1.22)/.05)**2);reglages(lune=2.3,remp=48,ciel=.075,dens=.16,deb=2.2,lx=.30,ly=.72,force=.85,yeux=9.5*y_(0)*clig,cont=70*s5(.95,1.9,t));cap=-math.pi/2-.05
    pos=(.02,.42);z0=float(hsol(*pos));e=V(.0,.13,z0+.655)+V(.010*math.sin(t*3),0,0);ped=debout(*pos,cap,.105);dou=s5(1.35,1.55,t)
    H_=heros(dict(t=t+2.5,pos=pos,cap=cap,hz=.43-.012*dou,penche=-.03,main_g=e+V(.125,.03,-.03),main_d=e+V(-.125,.03,-.03),tete=(.10*math.sin(t*2.3)*(1-dou),-.16,.0),bouche='sourire' if t<1.42 else 'plat',cligne=math.exp(-((t-1.38)/.05)**2),yeux=1.16+.16*dou,sourcils=(.016,-.25*dou),vent=.12+.5*s5(1.2,1.8,t),**ped))
    lanterne(SOLH(-.50,.02,.02),0,1.9+.10*math.sin(t*21)-1.2*s5(1.18,1.32,t)*(1-s5(1.4,1.7,t)),.5);oeuf_en(e+V(0,-.005,.0),(.12*math.sin(t*3),.10,t*.3),1.15+.25*coeur(t));OEUF.hide_render=False
    u=s5(.75,2.1,t);C=mel((BAS,GUET),u)+np.outer(np.linspace(0,1,10)**3,trem(t,.4,.12)*.02);inf=montrer_bete(dict(T=t,C=C,F=lerp((.18,-1,-.02),(.16,-1,-.24),u),op=.15+.25*u,marche=t*.5,pas=.5*(1-u),ouvre=.2*u))
    k=s5(-.3,2.0,t);cam(lerp((.155,-1.45,.725),(.10,-1.28,.75),k),lerp((-.075,.45,.82),(-.12,.52,.89),k),33,H_['tete']+V(0,-.1,0),1.8,0,t);cle(12,(.9,-1.6,1.3),(0,.4,.8));return H_,inf
def plan_R(t):
    """tout près : un œil vert, des dents… la caméra recule d'un coup : c'est lui qui la conduit"""
    monde(False);av=.24*t;H_,inf=plan_M(t+.2,av,1.);dy=V(0,-av,0);an=-.15*s5(.9,4.4,t)
    p1=V(2.36,-2.38,2.02);c0=V(.17,.90,3.02);r=p1-c0;p=c0+V(r[0]*math.cos(an)+r[1]*math.sin(an),-r[0]*math.sin(an)+r[1]*math.cos(an),r[2]-.10*s5(1.2,4.4,t))+dy
    d=nz(inf['H']-p);dx=nz(np.cross(d,V(0,0,1)));dz=np.cross(dx,d);oeil=inf['H']+dx*.03-dz*.46;u=s5(.92,1.36,t)
    cam(p,oeil*(1-u)+(c0+dy)*u,math.exp(math.log(88.)*(1-u)+math.log(35.-4.*s5(1.4,4.4,t))*u),lerp(inf['H']+inf['F']*.3,H_['tete'],u),4.+4*(1-u),.10+.5*math.exp(-((t-1.40)/.10)**2),t);return H_,inf
# ---------- V : deux silhouettes dans la brume, les yeux s'allument l'un après l'autre ----------
VM={}
def charge(n,ech,teinte):
    av=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'/root/travail/monstres/v2/{n}.glb');nv=[o for o in bpy.data.objects if o not in av];rac=bpy.data.objects.new('v_'+n,None);COL.objects.link(rac);LU=None
    for o in nv:
        if o.parent is None:o.parent=rac
        if o.type=='MESH':
            for sl in o.material_slots:
                m=sl.material
                if m and m.name not in VM:
                    m.use_nodes=True;t=m.node_tree;pb=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');tx=next(q for q in t.nodes if q.type=='TEX_IMAGE')
                    sep=nd(t,'SeparateColor',mode='HSV');lk(t,tx.outputs[0],sep.inputs[0]);h,sa,va=sep.outputs[0],sep.outputs[1],sep.outputs[2]
                    a,b=teinte;mk=math_(t,'MULTIPLY',math_(t,'MULTIPLY',math_(t,'GREATER_THAN',h,a),math_(t,'LESS_THAN',h,b)),math_(t,'GREATER_THAN',va,.62));LU=nd(t,'Value');LU.outputs[0].default_value=0.
                    lk(t,mix_(t,.80,tx.outputs[0],(.004,.005,.007)),pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.55;lk(t,tx.outputs[0],pb.inputs['Emission Color']);lk(t,math_(t,'MULTIPLY',mk,LU.outputs[0]),pb.inputs['Emission Strength']);m.cycles.emission_sampling='NONE';embrumer(m,1.);VM[m.name]=LU
                elif m:LU=VM[m.name]
    rac.scale=(ech,)*3;objs=[o for o in nv if o.type=='MESH'];bpy.context.view_layer.update();z=min((o.matrix_world@Vector(c)).z for o in objs for c in o.bound_box);return dict(rac=rac,objs=objs,lu=LU,bas=z)
VOTE={}
def plan_V(t):
    """il fait noir ; à gauche le dragon ouvre les yeux, à droite le loup"""
    monde(False)
    if not VOTE:VOTE['d']=charge('dragon',.80,(.90,.985));VOTE['l']=charge('loup',.50,(.44,.56))
    montrer_bete(None);montrer_bebe(None);OEUF.hide_render=True;oeuf_en((0,-9,0),(0,0,0),0);heros(dict(t=t,pos=(0,-9.),cap=-1.6,hz=.43,bouche='o',**debout(0,-9.,-1.6)));lanterne((0,-9,0))
    reglages(lune=4.2,remp=26,ciel=.06,dens=.085,deb=3.0,lx=.52,ly=.66,force=1.25,expo=1.05);CLE.data.energy=0;LOEUF.data.energy=0
    for k,x,y,cap_,t0 in(('d',-.98,2.55,.42,.30),('l',.98,1.35,-.50,1.0)):
        q=VOTE[k];r=q['rac'];z=float(hsol(x,y));res=1+.012*math.sin(t*2.4+(k=='l'));r.location=(x,y,z-q['bas']*res);r.rotation_euler=(0,0,cap_+.03*math.sin(t*.9+(k=='l')*2));r.scale=((.80 if k=='d' else .50),)*2+((.80 if k=='d' else .50)*res,)
        q['lu'].outputs[0].default_value=9.*rebond(t0,t0+.18,t,2.2)*(1-.95*math.exp(-((t-t0-.62)/.05)**2)) if t>t0 else 0.
        for o in q['objs']:o.hide_render=False
    k=s5(-.6,3.2,t);cam(lerp((.0,-3.15,.62),(.0,-2.80,.66),k),lerp((0,1.5,1.42),(0,1.5,1.38),k),22.5,(0,1.9,1.4),5.,.12*math.exp(-((t-.32)/.12)**2)+.12*math.exp(-((t-1.02)/.12)**2),t);return None,None
PLANS.update(K=plan_K,N=plan_N,R=plan_R,V=plan_V);DUREE.update(K=2.5,N=1.9,R=4.4,V=2.7)
if __name__=='__main__':
    os.makedirs(ICI+'annonce',exist_ok=True);mo,pl=sys.argv[1],sys.argv[2];montrer_bebe(None);oeuf_ouvert(pl in 'R');COQB.hide_render=True
    if mo=='essai':T_=[(float(t),ICI+f'annonce/essai_{pl}_{float(t):.2f}.png') for t in sys.argv[3].split(',')]
    else:T_=[(i/24,ICI+f'annonce/{pl}_{i:03d}.png') for i in range(int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]) if len(sys.argv)>5 else 1)]
    for t,f_ in T_:
        if mo!='essai' and os.path.exists(f_):continue
        t0=time.time();monde(pl=='K');H_,inf=PLANS[pl](t);bpy.context.view_layer.update();S_.render.filepath=f_;bpy.ops.render.render(write_still=True);print('FINI',pl,round(t,3),round(time.time()-t0,1),'s',ecran(H_['tete']) if H_ else '',ecran(inf['H']) if inf else '',flush=True)
    print('TOUT FINI',flush=True)
