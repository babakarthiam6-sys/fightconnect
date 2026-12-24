# Le petit héros en blocs (dessin à nous, aucun logo) : tresses, écharpe rouge, sac à dos, épée en bois, lanterne
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix
V=lambda *a:np.array(a,float)
nz=lambda v:v/max(np.linalg.norm(v),1e-9)
def plast(n,col,r=.42,coat=.25,sub=0.,bruit=0.):
    m,t,pb=nm(n);pb.inputs['Base Color'].default_value=(*col,1);pb.inputs['Roughness'].default_value=r;pb.inputs['Coat Weight'].default_value=coat;pb.inputs['Coat Roughness'].default_value=.18
    if sub:pb.inputs['Subsurface Weight'].default_value=sub;pb.inputs['Subsurface Radius'].default_value=(.03,.012,.006)
    c=nd(t,'TexCoord').outputs['Object'];b_=bump_(t,noise_(t,c,90,4,.6),.10,.0012)
    if bruit:q=mix_(t,rng_(t,noise_(t,c,7,6,.65),.35,.7,0,1),col,tuple(x*bruit for x in col));lk(t,q,pb.inputs['Base Color'])
    lk(t,b_,pb.inputs['Normal']);MAT[n]=m;return m
plast('h_peau',(.23,.105,.048),.40,.25,.12);plast('h_pull',(.62,.27,.022),.62,.0,0,.72);plast('h_bande',(.80,.74,.62),.62,.0,0,.8);plast('h_pant',(.022,.034,.070),.66,.0,0,.7);plast('h_botte',(.060,.026,.012),.40,.35,0,.6);plast('h_chev',(.006,.005,.005),.55,.1);plast('h_noir',(.002,.002,.002),.12,.8);plast('h_blanc',(.88,.88,.86),.2,.6);plast('h_rouge',(.50,.012,.012),.68,0,0,.7);plast('h_bois',(.33,.17,.065),.55,.1,0,.6);plast('h_metal',(.05,.045,.04),.35,.2);MAT['h_metal'].node_tree.nodes['Principled BSDF' if 'Principled BSDF' in MAT['h_metal'].node_tree.nodes else 0].inputs['Metallic'].default_value=.8
MAT['h_sac']=pbr('h_sac','brown_leather',(1.2,1.2),1.,(.75,.62,.55))
m,t,pb=nm('h_flamme');pb.inputs['Base Color'].default_value=(1,.5,.1,1);pb.inputs['Emission Color'].default_value=(1,.42,.10,1);pb.inputs['Emission Strength'].default_value=26;MAT['h_flamme']=m
m,t,pb=nm('h_verre');pb.inputs['Base Color'].default_value=(1,.93,.8,1);pb.inputs['Transmission Weight'].default_value=1;pb.inputs['IOR'].default_value=1.1;pb.inputs['Roughness'].default_value=.08;MAT['h_verre']=m
HO={}
def obj(n,me,mat):
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(MAT[mat]);o=bpy.data.objects.new(n,me);COL.objects.link(o);HO[n]=o;return o
def boite(n,dx,dy,dz,mat,bev=.022,c=(0,0,0),haut=1.):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.)
    for v in bm.verts:k=haut if v.co.z>0 else 1.;v.co=Vector((v.co.x*dx*k+c[0],v.co.y*dy*k+c[1],v.co.z*dz+c[2]))
    bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=min(bev,.49*min(dx,dy,dz)),segments=3,affect='EDGES',profile=.6);uv=bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:p=l.vert.co;l[uv].uv=(p.x+p.y,p.z+p.y*.3)
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();return obj(n,me,mat)
def colle(n,parent,*a,**k):o=boite(n,*a,**k);o.parent=HO[parent];return o
W=.40;D=.215;TH=.395;AL=.205;LL=.205    # largeur, profondeur, torse, demi-bras, demi-jambe
boite('torse',W,D,TH,'h_pull',.03);colle('bande','torse',W+.006,D+.006,.055,'h_bande',c=(0,0,.045),bev=.012);colle('ceinture','torse',W+.012,D+.012,.05,'h_botte',c=(0,0,-.172),bev=.01);colle('boucle','torse',.055,.02,.042,'h_metal',c=(0,-D/2-.008,-.172),bev=.006)
colle('sac','torse',.30,.13,.30,'h_sac',c=(0,D/2+.07,.02),bev=.035);colle('rabat','torse',.285,.145,.12,'h_sac',c=(0,D/2+.072,.115),bev=.03);colle('poche','torse',.18,.05,.12,'h_sac',c=(0,D/2+.15,-.055),bev=.02);colle('rouleau','torse',.33,.085,.085,'h_rouge',c=(0,D/2+.075,.215),bev=.04)
for s in(-1,1):colle(f'bretelle{s}','torse',.04,D+.02,.36,'h_sac',c=(s*.115,0,.02),bev=.012)
o=colle('lame','torse',.045,.022,.52,'h_bois',c=(0,0,.16),bev=.01);o.location=(-.02,D/2+.165,.04);o.rotation_euler=(0,math.radians(38),0);o=colle('garde','torse',.15,.04,.035,'h_bois',c=(0,0,-.115),bev=.012);o.location=(-.02,D/2+.165,.04);o.rotation_euler=(0,math.radians(38),0)
T1=.262;boite('tete',T1,T1*.96,T1*.98,'h_peau',.052)
rh=np.random.default_rng(5)
colle('calotte','tete',T1+.014,T1+.010,.085,'h_chev',c=(0,.008,.108),bev=.035);colle('nuque','tete',T1+.012,.05,.17,'h_chev',c=(0,T1*.48-.012,.035),bev=.022)
for i in range(6):
    for j in range(6):
        h=.045+.035*rh.random()+.02*(j<2);q=colle(f'tresse{i}{j}','tete',.036,.036,h,'h_chev',bev=.013,haut=.8);q.location=(-.112+i*.045+rh.uniform(-.004,.004),-.108+j*.045,.142+h*.35);q.rotation_euler=(rh.uniform(-.25,.12)-.05*j,rh.uniform(-.2,.2)+.10*(i-2.5),0)
FY=-T1*.48-.001
def disque(n,rx,rz,mat,x,z,ep=.006,parent='tete'):
    a=np.linspace(0,2*np.pi,40,endpoint=False);P=[(0,-ep,0)]+[(rx*.80*math.cos(u),-ep*.9,rz*.80*math.sin(u)) for u in a]+[(rx*math.cos(u),0,rz*math.sin(u)) for u in a];F=[(0,1+(i+1)%40,1+i) for i in range(40)]+[(1+i,1+(i+1)%40,41+(i+1)%40,41+i) for i in range(40)]
    me=bpy.data.meshes.new(n);me.from_pydata(P,[],F);o=obj(n,me,mat);o.location=(x,FY,z);o.parent=HO[parent];return o
for s in(-1,1):
    disque(f'oeil{s}',.021,.036,'h_noir',s*.056,.012);disque(f'eclat{s}',.007,.009,'h_blanc',s*.056+.007,.026,.0085);disque(f'eclatb{s}',.0035,.0045,'h_blanc',s*.056-.007,.000,.0085)
    colle(f'sourcil{s}','tete',.052,.012,.013,'h_chev',bev=.005).location=(s*.056,FY-.002,.068)
def ruban(n,pts,r,mat):
    P=[];m=len(pts)
    for i,p in enumerate(pts):
        q=np.array(pts[min(i+1,m-1)])-np.array(pts[max(i-1,0)]);q=q/np.linalg.norm(q);no=np.array([-q[1],q[0]]);e=min(1,3*min(i,m-1-i)/m+.45)
        for u in np.linspace(0,2*np.pi,10,endpoint=False):P.append((p[0]+no[0]*r*e*math.cos(u),-abs(r*.8*math.sin(u)),p[1]+no[1]*r*e*math.cos(u)))
    F=[(i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j) for i in range(m-1) for j in range(10)];me=bpy.data.meshes.new(n);me.from_pydata(P,[],F);o=obj(n,me,mat);o.location=(0,FY,-.060);o.parent=HO['tete'];return o
u=np.linspace(-1,1,25);ruban('b_sourire',[(x*.050,.020*x*x-.010) for x in u],.0065,'h_noir');ruban('b_grimace',[(x*.045,.007*math.sin(x*7.5)) for x in u],.0060,'h_noir');ruban('b_plat',[(x*.030,.0) for x in u],.0060,'h_noir');disque('b_o',.021,.027,'h_noir',0,-.062)
g=disque('b_rire',.046,.030,'h_noir',0,-.060);g=disque('b_langue',.024,.011,'h_rouge',0,-.074,.0075)
for s in(-1,1):
    n='gd'[s>0];boite('brasH'+n,.165,.175,AL+.05,'h_pull',.028);boite('brasB'+n,.155,.165,AL-.02,'h_pull',.028);boite('main'+n,.140,.150,.10,'h_peau',.035)
    boite('jambH'+n,.185,.195,LL+.05,'h_pant',.026);boite('jambB'+n,.180,.190,LL-.03,'h_pant',.024);boite('botte'+n,.200,.262,.115,'h_botte',.030,c=(0,-.028,0));colle('semelle'+n,'botte'+n,.206,.27,.028,'h_noir',c=(0,-.028,-.052),bev=.008);colle('revers'+n,'botte'+n,.206,.216,.036,'h_sac',c=(0,0,.052),bev=.012)
boite('cou',.13,.13,.07,'h_peau',.03);boite('echarpe',.285,.262,.082,'h_rouge',.038)
# pan de l'écharpe : ruban souple recalculé à chaque image
NE=22;me=bpy.data.meshes.new('pan');me.from_pydata(np.zeros((NE*8,3)).tolist(),[],[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(NE-1) for j in range(8)]+[tuple(range(7,-1,-1)),tuple((NE-1)*8+j for j in range(8))]);obj('pan',me,'h_rouge')
def pan(o,dos,droite,vent,t):
    """o = départ (nuque), dos = direction arrière, vent = 0 (tombe) à 1 (flotte)."""
    P=[];L_=.52;p=np.array(o,float);up=V(0,0,1)
    for i in range(NE):
        s=i/(NE-1);an=-1.25*(1-vent)+.10*vent+(.22+.35*vent)*math.sin(t*(5+5*vent)-s*5.2)*s;d=dos*math.cos(an)+up*math.sin(an)+droite*(.25*math.sin(t*(3.1+3*vent)-s*3.4)*s);d=nz(d);p=p+d*(L_/(NE-1));n=nz(np.cross(droite,d));w=.046+.022*s;e=.010
        for a,b in((-w,-e),(-w*.5,-e*1.3),(w*.5,-e*1.3),(w,-e),(w,e),(w*.5,e*1.3),(-w*.5,e*1.3),(-w,e)):P.append(p+droite*a+n*b)
    me=HO['pan'].data;me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel());me.update()
# lanterne
boite('l_bas',.105,.105,.03,'h_metal',.012);HO['l_bas'].name='lanterne'
for n,a in(('l_haut',dict(dx=.105,dy=.105,dz=.03,mat='h_metal',c=(0,0,.15),bev=.012)),('l_toit',dict(dx=.07,dy=.07,dz=.035,mat='h_metal',c=(0,0,.178),bev=.015)),('l_verre',dict(dx=.082,dy=.082,dz=.12,mat='h_verre',c=(0,0,.075),bev=.012)),('l_feu',dict(dx=.030,dy=.030,dz=.055,mat='h_flamme',c=(0,0,.062),bev=.014,haut=.45))):colle(n,'l_bas',**a)
for i,(x,y) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):colle(f'l_m{i}','l_bas',.010,.010,.13,'h_metal',c=(x*.045,y*.045,.075),bev=.003)
a=np.linspace(0,np.pi,17);P=[];F=[]
for i,u in enumerate(a):
    for v in np.linspace(0,2*np.pi,6,endpoint=False):P.append(((.045+.005*math.cos(v))*math.cos(u),.005*math.sin(v),.19+(.055+.005*math.cos(v))*math.sin(u)))
F=[(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for i in range(16) for j in range(6)];me=bpy.data.meshes.new('anse');me.from_pydata(P,[],F);obj('l_anse',me,'h_metal').parent=HO['l_bas']
FEU=lampe('POINT',(0,0,0),None,16.,(1,.50,.18),.03);FEU.data.use_shadow=True
for n in('l_verre','l_feu'):HO[n].visible_shadow=False
BOU=['b_sourire','b_grimace','b_plat','b_o','b_rire','b_langue']
def M4(x,y,z,o):
    m=np.eye(4);m[:3,0]=x;m[:3,1]=y;m[:3,2]=z;m[:3,3]=o;return Matrix(m.tolist())
def rot(ax,a):
    ax=nz(ax);c,s=math.cos(a),math.sin(a);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+s*K+(1-c)*K@K
def ik(o,b,pole,l1,l2):
    d=b-o;D_=np.linalg.norm(d);D_=min(max(D_,.05),.999*(l1+l2));u=nz(d);a=(l1*l1-l2*l2+D_*D_)/(2*D_);h=math.sqrt(max(0,l1*l1-a*a));p=nz(pole-u*(pole@u));return o+u*a+p*h,o+u*D_
def seg(n,a,b,cote,lo,dec=0.):
    z=nz(a-b);x=nz(cote-z*(z@cote));y=np.cross(z,x);HO[n].matrix_world=M4(x,y,z,a-z*(lo/2-.0+dec))
def heros(p):
    """p : pos(x,y), cap (vers où il regarde), hz hanches, penche, tourne, roule ; pieds g/d (point, tangage), mains g/d (point ou None), tete (lacet, tangage, roulis), bouche, cligne, sourcils, vent"""
    h=p['cap'];f=V(math.cos(h),math.sin(h),0);dr=V(math.sin(h),-math.cos(h),0);up=V(0,0,1);x,y=p['pos'];hi=V(x,y,float(hsol(x,y))+p.get('hz',.46))
    Rp=rot(dr,-p.get('penche',0.))@rot(up,p.get('tourne',0.))@rot(f,p.get('roule',0.));tf,td,tu=Rp@f,Rp@dr,Rp@up       # avant, droite, haut du torse
    # repère local du modèle : x = sa gauche à l'image (= -droite quand il nous fait face), avant = -y
    lx,ly,lz=-td,-tf,tu;c=hi+tu*(TH/2+.01);HO['torse'].matrix_world=M4(lx,ly,lz,c)
    ne=hi+tu*(TH+.02);HO['cou'].matrix_world=M4(lx,ly,lz,ne+tu*.005);HO['echarpe'].matrix_world=M4(lx,ly,lz,ne+tu*.012)
    la,ta_,ro=p.get('tete',(0,0,0));Rt=rot(tu,la)@rot(td,-ta_)@rot(tf,ro);hf,hd,hu=Rt@nz(tf+f*.6),Rt@td,None;hd=nz(hd-hf*(hf@hd));hu=np.cross(hd,hf);tc=ne+tu*.02+hu*(T1/2+.018)
    HO['tete'].matrix_world=M4(-hd,-hf,hu,tc)
    for s,n in((-1,'g'),(1,'d')):
        ep=hi+tu*(TH-.075)+td*s*(W/2+.082);b=p.get('main_'+n);b=ep-tu*.36+tf*.05+td*s*.03 if b is None else np.asarray(b,float);pole=-tf*.55-tu*.55+td*s*.55;co,po=ik(ep,b,pole,AL,AL+.03);seg('brasH'+n,ep+nz(ep-co)*.05,co,td,AL+.05);seg('brasB'+n,co+nz(co-po)*.03,po,td,AL-.02);z=nz(co-po);xx=nz(td-z*(z@td));HO['main'+n].matrix_world=M4(xx,np.cross(z,xx),z,po+z*.03)
        ha=hi+dr*s*.102;pt,tg=p['pied_'+n];pt=np.asarray(pt,float);ch=pt+up*.10;ge,cv=ik(ha,ch,f*1.+dr*s*.12,LL,LL);seg('jambH'+n,ha+nz(ha-ge)*.045,ge,dr,LL+.05);seg('jambB'+n,ge+nz(ge-cv)*.03,cv,dr,LL-.03);Rb=rot(dr,-tg);bf,bu=Rb@f,Rb@up;HO['botte'+n].matrix_world=M4(-dr,-bf,bu,cv-bu*.040)
    bo=p.get('bouche','sourire')
    for n in BOU:HO[n].hide_render=not(n=='b_'+bo or(bo=='rire' and n=='b_langue'))
    cl=max(.06,1-p.get('cligne',0.));gr=p.get('yeux',1.);so=p.get('sourcils',(0.,0.))
    for s in(-1,1):
        HO[f'oeil{s}'].scale=(gr,1,cl*gr);HO[f'eclat{s}'].hide_render=HO[f'eclatb{s}'].hide_render=cl<.5;q=HO[f'sourcil{s}'];q.location=(s*.056,FY-.002,.068+so[0]);q.rotation_euler=(0,-s*so[1],0)
    pan(ne+tf*-.12+tu*.01+td*.05,nz(-tf+up*.05),td,p.get('vent',.15),p['t']);return dict(tete=tc,hf=hf,main=0)
def lanterne(o,bal=0.,feu=1.,cap=0.):
    c,s=math.cos(cap),math.sin(cap);b=rot(V(c,s,0),bal);HO['l_bas'].matrix_world=M4(b@V(c,s,0),b@V(-s,c,0),b@V(0,0,1),np.asarray(o,float));FEU.location=Vector((np.asarray(o,float)+b@V(0,0,.075)).tolist());FEU.data.energy=16*feu;HO['l_feu'].scale=(1,1,.85+.25*feu)
