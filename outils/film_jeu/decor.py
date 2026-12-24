# Forêt du film : mêmes scans réels (Poly Haven, CC0) que la première image, mais de nuit, avec brume calculée dans les matières (rapide et sans grain)
import bpy,bmesh,math,os,sys,numpy as np
from mathutils import Vector,Matrix
R='/root/travail/untrusted/scans/';E=os.environ.get;B={}
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
S0=open('/root/travail/monstres/reel/foret.py').read()
i=S0.index("for n,b in B.items():");j=S0.index("# ---------- forêt ----------");k=S0.index("for x,y,r in[(-1.75,3.6,.27)")
P1_,P2_=S0[:i],S0[j:k];exec(P1_);exec(P2_)
VERT=(.10,1.0,.50)
# ---------- arbres ----------
for x,y,r in[(-2.75,3.3,.46),(3.35,4.5,.52),(1.45,7.6,.42),(-4.3,6.2,.52),(3.6,9.2,.45),(-3.7,10.8,.45),(-1.3,13.4,.40),(1.1,15.2,.40),(5.4,7.2,.52),(5.7,12.4,.46),(-6.2,9.2,.5),(-5.6,14.2,.45),(3.1,17.5,.40),(-3.1,18.4,.42),(.1,20.5,.40),(6.7,17.3,.45),(-7.2,17.2,.45),(1.9,23,.4),(-1.6,25,.4)]:tronc(x,y,r,int(rs.integers(2)))
for o_ in [o for o in COL.objects if o.name.startswith('tronc')]:o_.scale=(1,1,2.6)   # sinon on voit le haut des troncs, comme des poteaux
pose_('tree_stump_01',-1.75,1.55,1.05,.6);pose_('dead_tree_trunk',2.7,1.9,2.6,1.9);pose_('rock_moss_set_01',1.45,.55,.75,1.1,0,-.05);pose_('rock_moss_set_02',-1.25,.35,.60,2.2,1,-.05);pose_('namaqualand_boulder_02',-3.2,2.0,1.6,.4,0,-.15);pose_('root_cluster_01',-2.5,2.6,2.0,.3);pose_('root_cluster_01',3.1,3.7,2.3,2.3)
pose_('dry_branches_medium_01',1.05,-.55,.9,.4);pose_('dry_branches_medium_01',-1.0,-.35,.8,2.6);pose_('single_root',1.9,.2,1.3,2.5)
for x,y,ta in[(-1.12,-.9,.62),(1.18,-.75,.60),(-1.45,.9,.85),(1.75,1.2,.90),(-2.0,1.6,.95),(2.3,.6,.9),(-1.9,3.4,.8),(1.9,3.0,.75),(-1.0,-1.6,.45),(1.02,-1.65,.42)]:pose_('fern_02',x,y,ta,dz=-.02)
for k_ in range(30):x,y=rs.uniform(-1.4,1.4),rs.uniform(-1.8,2.4);pose_('bark_debris_01',x,y,rs.uniform(.08,.24),dz=-.006)
CH=np.array([(4.8,14.7),(2.9,11.8),(-.6,9.2),(-2.1,6.9),(-1.2,4.8),(.73,3.7),(1.1,3.0),(0,1.2),(0,0),(0,-3)],float);CH=np.concatenate([np.linspace(a,b,12,endpoint=False) for a,b in zip(CH[:-1],CH[1:])])
libre=lambda x,y,m:np.hypot(CH[:,0]-x,CH[:,1]-y).min()>m
for a_,n_,(x0,x1),(y0,y1),(s0,s1),mg in[('fern_02',40,(-7,7),(1.6,15),(.6,1.25),1.3),('moss_01',60,(-2.4,2.4),(-1.8,4),(.2,.45),.25),('grass_medium_02',34,(-3.4,3.4),(-1.6,7),(.22,.42),.8),('nettle_plant',10,(-5,5),(2.5,10),(.5,.9),1.3),('rock_moss_set_01',12,(-6,6),(1.5,12),(.3,1.0),1.3),('rock_moss_set_02',10,(-6,6),(1.5,12),(.25,.8),1.3),('dry_branches_medium_01',12,(-4,4),(-.5,9),(.5,1.3),1.),('shrub_04',14,(-7,7),(4,16),(.7,1.6),1.5)]:
    k_=0
    while k_<n_:
        x,y=rs.uniform(x0,x1),rs.uniform(y0,y1)
        if libre(x,y,mg):pose_(a_,x,y,rs.uniform(s0,s1),dz=-.02);k_+=1
# ---------- nid ----------
rn=np.random.default_rng(3)
for k_ in range(26):
    a_=rn.uniform(0,6.28);r_=rn.uniform(.17,.27);pose_('bark_debris_01' if k_%3 else 'dry_branches_medium_01',r_*math.cos(a_),-.05+r_*math.sin(a_),rn.uniform(.14,.26),a_+1.57+rn.uniform(-.4,.4),None,rn.uniform(.0,.05),rn.uniform(-.25,.25),rn.uniform(-.2,.2))
for k_ in range(9):
    a_=rn.uniform(0,6.28);pose_('moss_01',.16*math.cos(a_),-.05+.16*math.sin(a_),rn.uniform(.16,.24),dz=-.01)
m,t,pb=nm('oeuf');uv=nd(t,'TexCoord').outputs['Object'];n1=noise_(t,uv,9,6,.6,1.2);v1=nd(t,'TexVoronoi',feature='DISTANCE_TO_EDGE');v1.inputs['Scale'].default_value=11;lk(t,mix_(t,.10,uv,n1),v1.inputs['Vector']);ve=rng_(t,v1.outputs[0],.0,.055,1,0)
lk(t,mix_(t,rng_(t,n1,.35,.7,0,1),(.018,.030,.022),(.060,.085,.050)),pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.28;pb.inputs['Coat Weight'].default_value=.7;pb.inputs['Coat Roughness'].default_value=.12
em=mix_(t,ve,(.010,.12,.055),(.16,1.,.52));lk(t,em,pb.inputs['Emission Color']);PULSE=nd(t,'Value');PULSE.outputs[0].default_value=2.5;lk(t,math_(t,'MULTIPLY',PULSE.outputs[0],math_(t,'ADD',.16,ve)),pb.inputs['Emission Strength']);b_=bump_(t,ve,.55,.006);b_=bump_(t,noise_(t,uv,60,6,.6),.25,.002,b_);lk(t,b_,pb.inputs['Normal']);MAT['oeuf']=m
def oeuf(n,ta):
    a_=np.linspace(0,np.pi,40);l_=np.linspace(0,2*np.pi,56,endpoint=False);A_,L_=np.meshgrid(a_,l_,indexing='ij');z=np.cos(A_);r_=np.sin(A_)*(1-.20*z)*(1+.02*np.sin(L_*3+z*4));P_=np.stack([r_*np.cos(L_)*.5*.74,r_*np.sin(L_)*.5*.74,z*.5],-1).reshape(-1,3)*ta;i_=np.arange(39)[:,None];j_=np.arange(56)[None];p_=i_*56+j_;q_=i_*56+(j_+1)%56
    me=bpy.data.meshes.new(n);me.from_pydata(P_.tolist(),[],np.stack([p_,p_+56,q_+56,q_],-1).reshape(-1,4).tolist());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(MAT['oeuf']);o=bpy.data.objects.new(n,me);COL.objects.link(o);return o
OEUF=oeuf('oeuf',.27);o_=oeuf('oeuf2',.22);o_.location=(-.15,.10,float(hsol(-.15,.10))+.07);o_.rotation_euler=(.5,-.6,.4);o_=oeuf('oeuf3',.20);o_.location=(.17,.06,float(hsol(.17,.06))+.05);o_.rotation_euler=(-.3,.7,1.)
# ---------- devant le nid : le sol continue vers nous (plan où il s'en va) ----------
nappe(-4,4,-7.5,-3.38,420,300,msol);rg_=np.random.default_rng(21)
for x,y,ta in[(-1.05,-2.55,.55),(1.25,-2.35,.60),(-1.35,-1.95,.75),(1.55,-3.0,.7),(-1.6,-3.1,.7)]:pose_('fern_02',x,y,ta,rg_.uniform(0,6),0,dz=-.02)
for k_ in range(22):x,y=rg_.uniform(-1.5,1.5),rg_.uniform(-3.9,-1.8);pose_('bark_debris_01',x,y,rg_.uniform(.08,.22),rg_.uniform(0,6),k_,dz=-.006)
# ---------- brume : couleur selon la distance, plus dense au sol, plus claire autour de la lune ----------
BR=bpy.data.node_groups.new('brume','ShaderNodeTree');BR.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');q=BR.interface.new_socket('k',in_out='INPUT',socket_type='NodeSocketFloat');q.default_value=1.;BR.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
gi=nd(BR,'Group') if 0 else BR.nodes.new('NodeGroupInput');go=BR.nodes.new('NodeGroupOutput');cam_=nd(BR,'CameraData');geo=nd(BR,'NewGeometry');xyz=nd(BR,'SeparateXYZ');lk(BR,geo.outputs['Position'],xyz.inputs[0])
FD=nd(BR,'Value',name='densite');FD.outputs[0].default_value=.115;F0=nd(BR,'Value',name='debut');F0.outputs[0].default_value=2.6
d_=math_(BR,'MAXIMUM',math_(BR,'SUBTRACT',cam_.outputs['View Distance'],F0.outputs[0]),0.);hz=rng_(BR,xyz.outputs[2],.1,5.5,1.25,.72);nz_=noise_(BR,geo.outputs['Position'],.33,3,.5);d_=math_(BR,'MULTIPLY',d_,math_(BR,'MULTIPLY',hz,rng_(BR,nz_,.25,.75,.72,1.28)))
f_=math_(BR,'SUBTRACT',1.,math_(BR,'EXPONENT',math_(BR,'MULTIPLY',math_(BR,'MULTIPLY',d_,FD.outputs[0]),-1.),0.));f_=math_(BR,'MULTIPLY',f_,gi.outputs['k']);f_=math_(BR,'MINIMUM',f_,1.)
def ciel_(t):
    w_=nd(t,'TexCoord').outputs['Window'];s_=nd(t,'SeparateXYZ');lk(t,w_,s_.inputs[0]);lx=nd(t,'Value',name='lunex');lx.outputs[0].default_value=.62;ly=nd(t,'Value',name='luney');ly.outputs[0].default_value=.80
    a_=math_(t,'SUBTRACT',s_.outputs[0],lx.outputs[0]);b_=math_(t,'MULTIPLY',math_(t,'SUBTRACT',s_.outputs[1],ly.outputs[0]),1.55);r_=math_(t,'SQRT',math_(t,'ADD',math_(t,'MULTIPLY',a_,a_),math_(t,'MULTIPLY',b_,b_)),0.)
    g_=rng_(t,r_,.0,.95,1,0);g_=math_(t,'MULTIPLY',g_,g_);return mix_(t,g_,(.0075,.0145,.0205),(.150,.255,.300))
em_=nd(BR,'Emission');lk(BR,ciel_(BR),em_.inputs[0]);FI=nd(BR,'Value',name='force');FI.outputs[0].default_value=1.;lk(BR,FI.outputs[0],em_.inputs[1])
lp=nd(BR,'LightPath');f_=math_(BR,'MULTIPLY',f_,lp.outputs['Is Camera Ray']);mx=nd(BR,'MixShader');lk(BR,f_,mx.inputs[0]);lk(BR,gi.outputs['S'],mx.inputs[1]);lk(BR,em_.outputs[0],mx.inputs[2]);lk(BR,mx.outputs[0],go.inputs['S'])
def embrumer(m,k=1.):
    t=m.node_tree;o=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if o is None or not o.inputs['Surface'].links or any(n.type=='GROUP' and n.node_tree==BR for n in t.nodes):return
    s_=o.inputs['Surface'].links[0].from_socket;alpha=None;pb=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
    g_=t.nodes.new('ShaderNodeGroup');g_.node_tree=BR;g_.inputs['k'].default_value=k
    if pb and pb.inputs['Alpha'].links:           # feuilles découpées : la brume ne doit pas remplir les trous
        al=pb.inputs['Alpha'].links[0].from_socket;t.links.remove(pb.inputs['Alpha'].links[0]);pb.inputs['Alpha'].default_value=1.;lk(t,s_,g_.inputs['S']);tr=nd(t,'BsdfTransparent');mm=nd(t,'MixShader');lk(t,al,mm.inputs[0]);lk(t,tr.outputs[0],mm.inputs[1]);lk(t,g_.outputs[0],mm.inputs[2]);lk(t,mm.outputs[0],o.inputs['Surface'])
    else:lk(t,s_,g_.inputs['S']);lk(t,g_.outputs[0],o.inputs['Surface'])
# ---------- ciel et lampes ----------
wd=bpy.data.worlds.new('w');S_.world=wd;wd.use_nodes=True;t=wd.node_tree;bg=next(n for n in t.nodes if n.type=='BACKGROUND');en=nd(t,'TexEnvironment');en.image=bpy.data.images.load(R+'t/misty_pines.hdr');lk(t,nd(t,'TexCoord').outputs['Generated'],en.inputs[0]);lk(t,mix_(t,1.,en.outputs[0],(.42,.70,1.),'MULTIPLY'),bg.inputs[0]);bg.inputs[1].default_value=float(E('CIELF',.085))
b2=nd(t,'Background');lk(t,ciel_(t),b2.inputs[0]);ms=nd(t,'MixShader');lk(t,nd(t,'LightPath').outputs['Is Camera Ray'],ms.inputs[0]);lk(t,bg.outputs[0],ms.inputs[1]);lk(t,b2.outputs[0],ms.inputs[2]);lk(t,ms.outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_WORLD').inputs[0])
def lampe(ty,loc,to,en_,col_,sz):
    l_=bpy.data.lights.new('l',ty);l_.energy=en_;l_.color=col_
    if ty=='SUN':l_.angle=sz
    elif ty=='AREA':l_.size=sz
    else:l_.shadow_soft_size=sz
    o=bpy.data.objects.new('l',l_);COL.objects.link(o);o.location=loc
    if ty!='POINT':o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def viser(o,to):o.rotation_euler=(Vector(to)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
LUNE=lampe('SUN',(4.5,11,10),(0,0,1.2),2.6,(.62,.82,1),.03);REMP=lampe('AREA',(-3.0,-3.4,3.4),(0,.6,1.2),55,(.45,.70,1),2.2)
cd=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',cd);COL.objects.link(CAM);S_.camera=CAM;cd.dof.use_dof=True;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_end=200
S_.render.engine='CYCLES';c=S_.cycles;c.device='CPU';c.samples=int(E('SPP',20));c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=4;c.diffuse_bounces=1;c.glossy_bounces=2;c.transmission_bounces=3;c.transparent_max_bounces=8;c.volume_bounces=0;c.sample_clamp_indirect=3;c.sample_clamp_direct=0;c.caustics_reflective=c.caustics_refractive=False;c.use_fast_gi=False
LX=int(E('LX',540));S_.render.resolution_x=LX;S_.render.resolution_y=LX*16//9;S_.view_settings.view_transform='AgX';S_.view_settings.look='AgX - Medium High Contrast';S_.view_settings.exposure=float(E('EXPO',.9));S_.render.threads_mode='FIXED';S_.render.threads=int(E('CPU',4));S_.render.use_persistent_data=True;S_.render.image_settings.file_format='PNG';S_.render.image_settings.compression=30
