# VALBRUME, PREMIÈRE FORÊT : la scène de référence, en vrais mètres. scene.py construire | rendre SORTIE.exr | ombre
import sys,os,math,json,time
sys.path.insert(0,'/root/travail/roblox/art/valbrume')
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
import sol
from sol import hauteur,macro,melange,boue,xc,EAU,ss,B1,B2,B3,B4,D
T0=time.time();dire=lambda *a:print('%5.1f s'%(time.time()-T0),*a,flush=True)
R='/root/travail/untrusted/scans/';E=os.environ.get;B={};sm=ss
exec(compile((lambda s:s[:s.index("for n,b in B.items():")])(open('/root/travail/monstres/reel/foret.py').read()),'outils','exec'))        # outils de matières
rs=np.random.default_rng(int(E('GR',7)))
def img(f,nc=False):
    i_=bpy.data.images.load(f,check_existing=True)
    if nc:i_.colorspace_settings.name='Non-Color'
    return i_
def maille(n,P,F,mat=None,uv=None,lisse=True,**at):
    me=bpy.data.meshes.new(n);P=np.asarray(P,np.float32);F=np.asarray(F);k=F.shape[1];me.vertices.add(len(P));me.vertices.foreach_set('co',P.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32));me.update(calc_edges=True)
    if uv is not None:me.uv_layers.new().data.foreach_set('uv',np.asarray(uv,np.float32)[F.ravel()].ravel())
    for a,v in at.items():me.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,np.float32).ravel())
    if lisse:me.polygons.foreach_set('use_smooth',[True]*len(F))
    if mat:me.materials.append(mat)
    o=bpy.data.objects.new(n,me);COL.objects.link(o);return o
def grille(xs,ys):
    X,Y=np.meshgrid(xs,ys);ny,nx=X.shape;i=np.arange(ny-1)[:,None];j=np.arange(nx-1)[None];a=i*nx+j;return X.ravel(),Y.ravel(),np.stack([a,a+1,a+nx+1,a+nx],-1).reshape(-1,4)
attr=lambda t,n:nd(t,'Attribute',attribute_name=n).outputs['Fac']
# ---------- réglages de la prise de vue ----------
HX,HY=-.95,-2.2;KB=float(E('KB',4.6));SOLEIL=np.array([float(v) for v in E('SOL_','.06,1,.66').split(',')]);SOLEIL/=np.linalg.norm(SOLEIL)
CAMP=[float(v) for v in E('CAM_','.75,-9.3,.95,.05,2,4.15,23.5').split(',')]
sol.PAS[:]=sol.empreintes(HX,HY);sol.TROUS[:]=[(float(xc(y))+s*(1.75+.2*math.sin(y*3)),y,.17,.16) for y,s in((1.2,1),(2.5,-1),(3.7,1),(-.35,-1),(4.6,-1))]
# ---------- la brume, dans les matières (la partie sans rayons) ----------
BR=bpy.data.node_groups.new('brume','ShaderNodeTree');BR.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');q=BR.interface.new_socket('k',in_out='INPUT',socket_type='NodeSocketFloat');q.default_value=1.;BR.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
gi=BR.nodes.new('NodeGroupInput');go=BR.nodes.new('NodeGroupOutput');cam_=nd(BR,'CameraData');geo=nd(BR,'NewGeometry');xyz=nd(BR,'SeparateXYZ');lk(BR,geo.outputs['Position'],xyz.inputs[0])
FD=nd(BR,'Value',name='densite');FD.outputs[0].default_value=float(E('DEN',.016));F0=nd(BR,'Value',name='debut');F0.outputs[0].default_value=float(E('DEB',7.))
d_=math_(BR,'MAXIMUM',math_(BR,'SUBTRACT',cam_.outputs['View Distance'],F0.outputs[0]),0.);hz=rng_(BR,xyz.outputs[2],.2,11.,1.30,.78);nz_=noise_(BR,geo.outputs['Position'],.11,3,.5);d_=math_(BR,'MULTIPLY',d_,math_(BR,'MULTIPLY',hz,rng_(BR,nz_,.25,.75,.72,1.28)))
f_=math_(BR,'SUBTRACT',1.,math_(BR,'EXPONENT',math_(BR,'MULTIPLY',math_(BR,'MULTIPLY',d_,FD.outputs[0]),-1.),0.));f_=math_(BR,'MULTIPLY',f_,gi.outputs['k']);f_=math_(BR,'MINIMUM',f_,1.)
OMBRE=tuple(float(v) for v in E('OMBRE','.060,.072,.066').split(','));CLAIR=tuple(float(v) for v in E('CLAIR','.56,.44,.27').split(','))
def ciel_(t):
    w_=nd(t,'TexCoord').outputs['Window'];s_=nd(t,'SeparateXYZ');lk(t,w_,s_.inputs[0]);lx=nd(t,'Value',name='lunex');lx.outputs[0].default_value=.5;ly=nd(t,'Value',name='luney');ly.outputs[0].default_value=.75
    a_=math_(t,'SUBTRACT',s_.outputs[0],lx.outputs[0]);b_=math_(t,'MULTIPLY',math_(t,'SUBTRACT',s_.outputs[1],ly.outputs[0]),1.55);r_=math_(t,'SQRT',math_(t,'ADD',math_(t,'MULTIPLY',a_,a_),math_(t,'MULTIPLY',b_,b_)),0.)
    g_=rng_(t,r_,.0,.95,1,0);g_=math_(t,'MULTIPLY',g_,g_);return mix_(t,g_,OMBRE,CLAIR)
em_=nd(BR,'Emission');lk(BR,ciel_(BR),em_.inputs[0]);FI=nd(BR,'Value',name='force');FI.outputs[0].default_value=float(E('FORCE',1.));lk(BR,FI.outputs[0],em_.inputs[1])
lp=nd(BR,'LightPath');f_=math_(BR,'MULTIPLY',f_,lp.outputs['Is Camera Ray']);mx=nd(BR,'MixShader');lk(BR,f_,mx.inputs[0]);lk(BR,gi.outputs['S'],mx.inputs[1]);lk(BR,em_.outputs[0],mx.inputs[2]);lk(BR,mx.outputs[0],go.inputs['S'])
def embrumer(m,k=1.):
    t=m.node_tree;o=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if o is None or not o.inputs['Surface'].links or any(n.type=='GROUP' and n.node_tree==BR for n in t.nodes):return
    s_=o.inputs['Surface'].links[0].from_socket;pb=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None);g_=t.nodes.new('ShaderNodeGroup');g_.node_tree=BR;g_.inputs['k'].default_value=k
    if pb and pb.inputs['Alpha'].links:
        al=pb.inputs['Alpha'].links[0].from_socket;t.links.remove(pb.inputs['Alpha'].links[0]);pb.inputs['Alpha'].default_value=1.;lk(t,s_,g_.inputs['S']);tr=nd(t,'BsdfTransparent');mm=nd(t,'MixShader');lk(t,al,mm.inputs[0]);lk(t,tr.outputs[0],mm.inputs[1]);lk(t,g_.outputs[0],mm.inputs[2]);lk(t,mm.outputs[0],o.inputs['Surface'])
    else:lk(t,s_,g_.inputs['S']);lk(t,g_.outputs[0],o.inputs['Surface'])
# ---------- le sol ----------
def msol():
    m,t,pb=nm('sol');geo=nd(t,'NewGeometry');P=geo.outputs['Position'];b=attr(t,'boue');mo=attr(t,'mousse');we=attr(t,'eau')
    def jeu(d,di,no,ru,tu,ro):
        mp=nd(t,'Mapping');mp.inputs['Scale'].default_value=(1/tu,)*3;mp.inputs['Rotation'].default_value=(0,0,ro);lk(t,P,mp.inputs[0]);r=[]
        for f,nc in((di,0),(no,1),(ru,1)):n=nd(t,'TexImage');n.image=img(D+d+f,nc);lk(t,mp.outputs[0],n.inputs[0]);r.append(n.outputs[0])
        return r
    c1,n1,r1=jeu('boue3/','Diffuse.jpg','nor_gl.jpg','Rough.jpg',*sol.TUI['boue']);c2,n2,r2=jeu('feuilles2/textures/','forest_leaves_02_diffuse_2k.jpg','forest_leaves_02_nor_gl_2k.jpg','forest_leaves_02_rough_2k.jpg',*sol.TUI['f2']);c3,n3,r3=jeu('feuilles3/textures/','forest_leaves_03_diff_2k.jpg','forest_leaves_03_nor_gl_2k.jpg','forest_leaves_03_arm_2k.jpg',*sol.TUI['f3'])
    sp=nd(t,'SeparateColor');lk(t,r3,sp.inputs[0]);r3=sp.outputs[1]
    c1=mix_(t,1.,c1,(.78,.66,.55),'MULTIPLY');c2=mix_(t,1.,c2,(.42,.44,.36),'MULTIPLY');c3=mix_(t,1.,c3,(1.15,1.0,.86),'MULTIPLY')
    c=mix_(t,b,mix_(t,mo,c3,c2),c1);n=mix_(t,b,mix_(t,mo,n3,n2),n1);r=mix_(t,b,mix_(t,mo,r3,r2),r1)
    gr=noise_(t,P,.9,5,.6);mou=math_(t,'MAXIMUM',we,math_(t,'MULTIPLY',rng_(t,gr,.32,.62,.15,.95),rng_(t,b,.2,.9,.35,1.)))        # tout est humide, la boue brille par endroits
    c=mix_(t,math_(t,'MULTIPLY',mou,.62),c,(.012,.009,.006));lk(t,c,pb.inputs['Base Color']);lk(t,mix_(t,mou,math_(t,'MULTIPLY',r,.95),math_(t,'MULTIPLY',r,.30)),pb.inputs['Roughness']);pb.inputs['Specular IOR Level'].default_value=.45
    nn=nd(t,'NormalMap');nn.space='WORLD' if 0 else 'TANGENT';nn.inputs['Strength'].default_value=.9;lk(t,n,nn.inputs['Color']);lk(t,nn.outputs[0],pb.inputs['Normal']);return m
def faire_sol():
    M=msol();n=0
    for x0,x1,y0,y1,p in((-3.4,3.4,-10.2,4.2,float(E('PAS_SOL',.0125))),(-13,-3.4,-10.2,14,.05),(3.4,13,-10.2,14,.05),(-3.4,3.4,4.2,14,.03),(-70,70,14,110,.35),(-70,-13,-10.2,14,.35),(13,70,-10.2,14,.35)):
        X,Y,F=grille(np.linspace(x0,x1,int((x1-x0)/p)+1),np.linspace(y0,y1,int((y1-y0)/p)+1));Z=hauteur(X.copy(),Y.copy(),p<.1);b,mo=melange(X,Y);hm=macro(X,Y);o=maille('sol',np.stack([X,Y,Z],1),F,M,np.stack([X,Y],1),boue=b,mousse=mo,eau=1-ss(EAU+.005,EAU+.055,Z));n+=len(F)
    dire('sol',n)
def eau():
    m,t,pb=nm('eau');P=nd(t,'NewGeometry').outputs['Position'];pb.inputs['Base Color'].default_value=(.020,.0155,.010,1);pb.inputs['Roughness'].default_value=.025;pb.inputs['IOR'].default_value=1.333;pb.inputs['Specular IOR Level'].default_value=.5;b_=bump_(t,noise_(t,P,5.5,3,.5),.05,.02);b_=bump_(t,noise_(t,P,38,2,.5),.03,.002,b_);lk(t,b_,pb.inputs['Normal'])
    pf=attr(t,'prof');tr=nd(t,'BsdfTransparent');tr.inputs[0].default_value=(.62,.52,.40,1);fr=nd(t,'Fresnel');fr.inputs[0].default_value=1.333;gl=nd(t,'BsdfGlossy');gl.inputs['Roughness'].default_value=.025;lk(t,b_,gl.inputs['Normal']);lk(t,b_,fr.inputs['Normal']);bas=nd(t,'MixShader');lk(t,fr.outputs[0],bas.inputs[0]);lk(t,tr.outputs[0],bas.inputs[1]);lk(t,gl.outputs[0],bas.inputs[2]);mm=nd(t,'MixShader');lk(t,rng_(t,pf,.004,.060,.12,.94),mm.inputs[0]);lk(t,bas.outputs[0],mm.inputs[1]);lk(t,pb.outputs[0],mm.inputs[2]);o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');lk(t,mm.outputs[0],o.inputs['Surface'])
    X,Y,F=grille(np.linspace(-3.4,3.4,340),np.linspace(-10.2,9,960));Z=hauteur(X.copy(),Y.copy());p=EAU-Z;k=(p[F]>-.01).any(1);maille('eau',np.stack([X,Y,np.full(len(X),EAU)],1),F[k],m,prof=np.maximum(p,0));dire('eau',int(k.sum()))
def feuilles_mortes():
    J=[]
    for num,k_ in(('011',.42),('012',.30),('030',.28)):
        m,t,pb=nm('feuille'+num);uv=nd(t,'TexCoord').outputs['UV'];p_=D+f'feuilles/{num}/LeafSet{num}_1K-JPG_';im=lambda f,nc:(lambda n:(setattr(n,'image',img(p_+f+'.jpg',nc)),lk(t,uv,n.inputs[0]),n.outputs[0])[2])(nd(t,'TexImage'))
        v=attr(t,'v');c=im('Color',0);c=mix_(t,1.,c,(.62,.50,.42),'MULTIPLY');c=mix_(t,rng_(t,v,0,1,.0,.85),c,mix_(t,.65,c,(.030,.022,.015)));lk(t,c,pb.inputs['Base Color']);lk(t,math_(t,'MULTIPLY',im('Roughness',1),rng_(t,v,0,1,.45,.85)),pb.inputs['Roughness']);nn=nd(t,'NormalMap');nn.inputs['Strength'].default_value=.8;lk(t,im('NormalGL',1),nn.inputs['Color']);lk(t,nn.outputs[0],pb.inputs['Normal']);lk(t,im('Opacity',1),pb.inputs['Alpha']);pb.inputs['Subsurface Weight'].default_value=0
        J.append((m,sol.decoupe(num),k_))
    def poser_f(P,T,A,r,sur_eau,jeu,nom,enl=.35):
        m,U,_=jeu;nu,nv=5,7;gu,gv=np.meshgrid(np.linspace(-.5,.5,nu),np.linspace(-.5,.5,nv));gu=gu.ravel();gv=gv.ravel();fi=np.arange(nv-1)[:,None]*nu+np.arange(nu-1)[None];fc=np.stack([fi,fi+1,fi+nu+1,fi+nu],-1).reshape(-1,4);VV=[];FF=[];UV=[];AT=[]
        zz=hauteur(P[:,0].copy(),P[:,1].copy());ex=hauteur(P[:,0]+.05,P[:,1].copy(),False);ey=hauteur(P[:,0].copy(),P[:,1]+.05,False);e0=hauteur(P[:,0].copy(),P[:,1].copy(),False)
        for i in range(len(P)):
            u=U[int(r.integers(len(U)))];ra=u[4]/u[5];h_=T[i]*(1 if ra<1 else 1/ra);w_=h_*ra;x=gu*w_;y=gv*h_;fl=sur_eau and zz[i]<EAU+.004;cu=r.uniform(-.2,1.)*(.25 if fl else 1);z=cu*(x**2*3.4+y**2*1.7)/max(T[i],.01)*.9+.0015*np.sin(gv*9+i)+r.uniform(-1,1)*x*y*4
            Q=np.stack([x,y,z],1);ti,ro=(0,0) if fl else (r.normal(0,enl),r.normal(0,enl));cz=np.array(Matrix.Rotation(A[i],3,'Z')@Matrix.Rotation(ti,3,'X')@Matrix.Rotation(ro,3,'Y'));Q=Q@cz.T
            if not fl:Q[:,2]+=Q[:,0]*(ex[i]-e0[i])/.05+Q[:,1]*(ey[i]-e0[i])/.05
            ba=EAU+.0015 if fl else zz[i]+.004;Q[:,2]+=ba-(0 if fl else np.percentile(Q[:,2],12));Q[:,0]+=P[i,0];Q[:,1]+=P[i,1]
            FF.append(fc+len(VV)*nu*nv);VV.append(Q);UV.append(np.stack([u[0]+(gu+.5)*(u[2]-u[0]),u[1]+(gv+.5)*(u[3]-u[1])],1));AT.append(np.full(nu*nv,r.uniform(0,1)**1.3))
        return maille(nom,np.concatenate(VV),np.concatenate(FF),m,np.concatenate(UV),v=np.concatenate(AT))
    N=int(E('NF',5200));g=40
    for j in J:
        P,T,A,r=sol.feuilles(int(N*j[2]),g,(-3.6,3.6,-9.6,3.2),lambda x,y:(.30+.70*ss(.6,2.1,np.abs(x-xc(y))))*np.clip(.55+.6*B4(x*.8,y*.8,2),0,1),(.060,.120));poser_f(P,T,A,r,True,j,'feuilles');g+=1
        P,T,A,r=sol.feuilles(int(N*.55*j[2]),g,(-9,9,-3,15),lambda x,y:(.2+.8*ss(.8,2.4,np.abs(x-xc(y))))*np.clip(.5+.6*B4(x*.6,y*.6,2),0,1),(.075,.15));poser_f(P,T,A,r,True,j,'feuilles_loin');g+=1
    dire('feuilles')
# ---------- objets scannés ----------
LIB={}
def lib(ch,alpha=None,garder=None):
    if ch in LIB:return LIB[ch]
    av=set(bpy.data.objects);am=set(bpy.data.materials);bpy.ops.import_scene.gltf(filepath=ch);new=[o for o in bpy.data.objects if o not in av];r_=[]
    for o in new:
        if o.type=='MESH' and (garder is None or garder(o.name)):
            mw=o.matrix_world.copy();me=o.data;me.transform(mw);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);c_=np.array([(co[:,0].min()+co[:,0].max())/2,(co[:,1].min()+co[:,1].max())/2,np.percentile(co[:,2],2)]);me.vertices.foreach_set('co',(co-c_).astype(np.float32).ravel());me.update();r_.append((me,float(np.ptp(co,0).max()),o.name))
    for o in new:bpy.data.objects.remove(o)
    if alpha:
        for m_ in {m_ for me_,_s,_n in r_ for m_ in me_.materials if m_ and ('lea' in m_.name.lower() or alpha[1])}:
            t_=m_.node_tree;b_=next(n for n in t_.nodes if n.type=='BSDF_PRINCIPLED');n_=nd(t_,'TexImage');n_.image=img(alpha[0],True);lk(t_,nd(t_,'TexCoord').outputs['UV'],n_.inputs[0]);lk(t_,n_.outputs[0],b_.inputs['Alpha']);b_.inputs['Specular IOR Level'].default_value=.4
    LIB[ch]=r_;dire(ch.split('/')[-1],[(round(s_,2),len(q_.polygons)) for q_,s_,_n in r_]);return r_
SC=lambda a:(R+f'm/{a}/{a}.gltf',(R+f'm/{a}/alpha.png',True) if os.path.exists(R+f'm/{a}/alpha.png') else None)
def poser(l_,x,y,ta=None,rz=None,i_=None,dz=0,rx=0,ry=0,ech=None):
    me,s_=l_[int(rs.integers(len(l_))) if i_ is None else i_%len(l_)][:2];o=bpy.data.objects.new(me.name,me);COL.objects.link(o);k_=ech if ech else ta/s_;o.scale=(k_,)*3;o.location=(x,y,float(hauteur(np.array([x]),np.array([y]),False)[0])+dz);o.rotation_euler=(rx,ry,rs.uniform(0,6.28) if rz is None else rz);return o
def assombrir(noms,c):
    for m in bpy.data.materials:
        if any(m.name.startswith(n) for n in noms) and m.use_nodes and not m.get('sombre'):
            t=m.node_tree;pb=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if pb and pb.inputs['Base Color'].links:
                s_=pb.inputs['Base Color'].links[0].from_socket;lk(t,mix_(t,1.,s_,c,'MULTIPLY'),pb.inputs['Base Color']);m['sombre']=1
            if pb and pb.inputs['Roughness'].links:s_=pb.inputs['Roughness'].links[0].from_socket;lk(t,math_(t,'MULTIPLY',s_,.72),pb.inputs['Roughness'])
exec(compile(open('/root/travail/roblox/art/valbrume/arbres.py').read(),'arbres','exec'))
exec(compile(open('/root/travail/roblox/art/valbrume/rampant.py').read(),'rampant','exec'))
exec(compile(open('/root/travail/roblox/art/valbrume/prise.py').read(),'prise','exec'))
