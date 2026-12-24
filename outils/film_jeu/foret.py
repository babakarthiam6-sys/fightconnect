# matières réelles + vraie forêt + lumière + rendu (exécuté par bete.py)
bpy.ops.wm.read_factory_settings(use_empty=True);S_=bpy.context.scene;COL=S_.collection
def nm(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;return m,t,next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
def nd(t,k,ins=None,**at_):
    n=t.nodes.new('ShaderNode'+k)
    for a_,v in at_.items():setattr(n,a_,v)
    for a_,v in (ins or {}).items():n.inputs[a_].default_value=v
    return n
def lk(t,a_,b_):t.links.new(a_,b_)
def noise_(t,vec,sc,det=6,ro=.55,dist=0):
    n=nd(t,'TexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=ro;n.inputs['Distortion'].default_value=dist;lk(t,vec,n.inputs['Vector']);return n.outputs[0]
def rng_(t,v,a_,b_,c_,d_):
    n=nd(t,'MapRange',interpolation_type='SMOOTHSTEP');lk(t,v,n.inputs[0])
    for i_,q_ in zip((1,2,3,4),(a_,b_,c_,d_)):n.inputs[i_].default_value=q_
    return n.outputs[0]
def mix_(t,f,a_,b_,mode='MIX'):
    n=nd(t,'Mix',data_type='RGBA',blend_type=mode)
    for i_,q_ in((0,f),(6,a_),(7,b_)):
        if isinstance(q_,(int,float)):n.inputs[i_].default_value=q_
        elif isinstance(q_,tuple):n.inputs[i_].default_value=q_+(1,)
        else:lk(t,q_,n.inputs[i_])
    return n.outputs[2]
def math_(t,op_,a_,b_):
    n=nd(t,'Math',operation=op_)
    for i_,q_ in((0,a_),(1,b_)):
        if isinstance(q_,(int,float)):n.inputs[i_].default_value=q_
        else:lk(t,q_,n.inputs[i_])
    return n.outputs[0]
def bump_(t,h,st,di,prev=None):
    n=nd(t,'Bump');n.inputs['Strength'].default_value=st;n.inputs['Distance'].default_value=di;lk(t,h,n.inputs['Height'])
    if prev:lk(t,prev,n.inputs['Normal'])
    return n.outputs[0]
def base(n):
    m,t,pb=nm(n);c=nd(t,'TexCoord').outputs['Object'];k=nd(t,'Attribute',attribute_name='k').outputs['Fac'] if 'Fac' in nd(t,'Attribute').outputs else nd(t,'Attribute',attribute_name='k').outputs[2];return m,t,pb,c,k
def vor(t,vec,sc,feat='F1'):
    n=nd(t,'TexVoronoi',feature=feat);n.inputs['Scale'].default_value=sc;lk(t,vec,n.inputs['Vector']);return n.outputs[0]
MAT={}
def chitine(n,noir,brun,feu,rug,manteau,sale):
    m,t,pb,c,k=base(n);g=noise_(t,c,5.5,8,.62,.4);f=noise_(t,c,34,6,.6)
    col=mix_(t,rng_(t,g,.36,.66,0,1),noir,brun);col=mix_(t,math_(t,'MULTIPLY',rng_(t,k,.05,1.1,0,1),rng_(t,f,.25,.6,.55,1)),col,feu)
    boue=noise_(t,c,9,8,.7,.8);z_=nd(t,'SeparateXYZ');lk(t,c,z_.inputs[0]);bas=rng_(t,z_.outputs[2],.05,1.1,1,.25)
    s_=math_(t,'MULTIPLY',rng_(t,boue,.50,.66,0,1),math_(t,'MULTIPLY',bas,sale));col=mix_(t,s_,col,(.085,.058,.036));lk(t,col,pb.inputs['Base Color'])
    r_=rng_(t,noise_(t,c,20,8,.65),.3,.72,rug[0],rug[1]);lk(t,mix_(t,s_,r_,(.85,.85,.85)),pb.inputs['Roughness'])
    pb.inputs['Coat Weight'].default_value=manteau;pb.inputs['Coat Roughness'].default_value=.09;pb.inputs['Specular IOR Level'].default_value=.6
    b_=bump_(t,vor(t,c,58),.30,.004);b_=bump_(t,noise_(t,c,150,5,.6),.22,.0016,b_);b_=bump_(t,noise_(t,c,16,9,.72,1.2),.55,.009,b_);b_=bump_(t,s_,.6,.006,b_);lk(t,b_,pb.inputs['Normal']);MAT[n]=m
    if n=='ventre':
        e_=vor(t,mix_(t,.12,c,noise_(t,c,6,4,.6)),17,'DISTANCE_TO_EDGE');fe=rng_(t,e_,.0,.05,0,1);b_=bump_(t,noise_(t,c,7,10,.68,.6),.9,.045);b_=bump_(t,fe,.55,.010,b_);b_=bump_(t,noise_(t,c,42,9,.75,1.),.8,.008,b_);b_=bump_(t,vor(t,c,120),.35,.0025,b_);lk(t,b_,pb.inputs['Normal']);col=mix_(t,rng_(t,fe,0,1,.62,0),col,(.030,.012,.006));col=mix_(t,rng_(t,noise_(t,c,3.2,9,.7,1.),.47,.66,0,.75),col,(.050,.026,.014));lk(t,col,pb.inputs['Base Color'])
    return m,t,pb
chitine('plaque',(.0045,.0022,.0016),(.030,.0085,.0035),(.26,.050,.008),(.26,.62),.22,1.0)
chitine('patte',(.22,.060,.010),(.34,.105,.016),(.040,.0075,.0030),(.22,.46),.45,.7)[2].inputs['Subsurface Weight'].default_value=.12
chitine('griffe',(.012,.0045,.0025),(.030,.009,.004),(.13,.032,.008),(.16,.34),.6,.3)
m,t,pb=chitine('ventre',(.100,.040,.017),(.185,.080,.034),(.040,.014,.006),(.30,.66),.22,1.3);pb.inputs['Subsurface Weight'].default_value=.22;pb.inputs['Subsurface Radius'].default_value=(.03,.012,.006)
m,t,pb,c,k=base('peau');col=mix_(t,rng_(t,noise_(t,c,14,8,.65,.6),.35,.68,0,1),(.060,.028,.017),(.19,.10,.060));lk(t,col,pb.inputs['Base Color']);pb.inputs['Subsurface Weight'].default_value=.35;pb.inputs['Subsurface Radius'].default_value=(.04,.014,.008);pb.inputs['Roughness'].default_value=.36;pb.inputs['Coat Weight'].default_value=.35;b_=bump_(t,noise_(t,c,45,8,.7,2.),.8,.010);b_=bump_(t,vor(t,c,95),.45,.003,b_);lk(t,b_,pb.inputs['Normal']);MAT['peau']=m
m,t,pb,c,k=base('chair');col=mix_(t,rng_(t,k,.1,1,0,1),(.23,.060,.048),(.030,.0045,.0050));col=mix_(t,rng_(t,noise_(t,c,30,8,.7,1.5),.45,.62,0,.55),col,(.34,.13,.10));lk(t,col,pb.inputs['Base Color']);pb.inputs['Subsurface Weight'].default_value=.30;pb.inputs['Subsurface Radius'].default_value=(.03,.008,.006);pb.inputs['Roughness'].default_value=.17;pb.inputs['Coat Weight'].default_value=.9;pb.inputs['Coat Roughness'].default_value=.05;b_=bump_(t,noise_(t,c,70,7,.65,1.5),.65,.005);lk(t,b_,pb.inputs['Normal']);MAT['chair']=m
m,t,pb,c,k=base('dent');col=mix_(t,k,(.62,.53,.36),(.17,.085,.035));lk(t,col,pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.22;pb.inputs['Coat Weight'].default_value=.6;pb.inputs['Subsurface Weight'].default_value=.2;pb.inputs['Subsurface Radius'].default_value=(.008,.006,.003);lk(t,bump_(t,noise_(t,c,120,5,.6),.3,.001),pb.inputs['Normal']);MAT['dent']=m
m,t,pb,c,k=base('oeil');lk(t,mix_(t,rng_(t,noise_(t,c,55,4,.5,1),.4,.65,0,1),(.0025,.0015,.0015),(.055,.013,.002)),pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.06;pb.inputs['Coat Weight'].default_value=1;pb.inputs['Coat Roughness'].default_value=.015;MAT['oeil']=m
m,t,pb=nm('bave');pb.inputs['Base Color'].default_value=(.9,.88,.8,1);pb.inputs['Transmission Weight'].default_value=1;pb.inputs['IOR'].default_value=1.33;pb.inputs['Roughness'].default_value=.02;MAT['bave']=m
m,t,pb=nm('poil');pb.inputs['Base Color'].default_value=(.10,.045,.018,1);pb.inputs['Roughness'].default_value=.4;MAT['poil']=m
for n,b in B.items():
    V=np.concatenate(b['v']);Fq=np.concatenate(b['f']);K=np.concatenate(b['k']);tri=Fq[:,2]==Fq[:,3];fl=[q[:3] if z else q for q,z in zip(Fq.tolist(),tri)]
    me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],fl);me.attributes.new('k','FLOAT','POINT').data.foreach_set('value',K.astype(np.float32));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    me.polygons.foreach_set('use_smooth',[n not in('poil',)]*len(me.polygons));ob=bpy.data.objects.new(n,me);COL.objects.link(ob);me.materials.append(MAT[n])
    if n in('plaque','ventre'):q_=ob.modifiers.new('s','SUBSURF');q_.levels=q_.render_levels=1
# ---------- forêt ----------
def img(f,nc=False):
    i_=bpy.data.images.load(R+'t/'+f,check_existing=True)
    if nc:i_.colorspace_settings.name='Non-Color'
    return i_
def pbr(n,a_,ech,bst=1.,teinte=None,ext='jpg'):
    m,t,pb=nm(n);uv=nd(t,'TexCoord').outputs['UV'];mp=nd(t,'Mapping');mp.inputs['Scale'].default_value=(ech[0],ech[1],1);lk(t,uv,mp.inputs[0])
    def im(f,nc):n_=nd(t,'TexImage');n_.image=img(f,nc);lk(t,mp.outputs[0],n_.inputs[0]);return n_.outputs[0]
    c=im(f'{a_}_Diffuse.jpg',False)
    if teinte:c=mix_(t,1.,c,teinte,'MULTIPLY')
    lk(t,c,pb.inputs['Base Color']);lk(t,im(f'{a_}_Rough.jpg',True),pb.inputs['Roughness']);nn_=nd(t,'NormalMap');nn_.inputs['Strength'].default_value=bst;lk(t,im(f'{a_}_nor_gl.jpg',True),nn_.inputs['Color']);lk(t,nn_.outputs[0],pb.inputs['Normal']);return m
def lum(f):
    i_=img(f,True);w_,h_=i_.size;q_=np.empty(w_*h_*4,np.float32);i_.pixels.foreach_get(q_);return q_.reshape(h_,w_,4)[...,0]
rs=np.random.default_rng(int(E('GR',9)));SOL=E('SOL','forrest_ground_01');DI=lum(f'{SOL}_Displacement.jpg');TU=2.6
def hsol(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);q=.10*np.sin(x*.55+1)*np.cos(y*.42)+.05*np.sin(x*1.7+y*.9)+.09*sm(1.2,4.5,np.abs(x))*(1+.6*np.sin(y*1.3+x))+.03*sm(6,14,y)*(y-6)
    h_,w_=DI.shape;u=np.floor((x/TU%1)*w_).astype(int)%w_;v=np.floor((y/TU%1)*h_).astype(int)%h_;return q*sm(.25,1.6,np.abs(x)+.25*np.abs(y-1.5))+(DI[v,u]-.5)*.075
def nappe(x0,x1,y0,y1,nx,ny,m,dz=0):
    X_,Y_=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));P_=np.stack([X_,Y_,hsol(X_,Y_)+dz],-1).reshape(-1,3);i_=np.arange(ny-1)[:,None];j_=np.arange(nx-1)[None];a_=i_*nx+j_;f_=np.stack([a_,a_+1,a_+nx+1,a_+nx],-1).reshape(-1,4)
    me=bpy.data.meshes.new('sol');me.vertices.add(len(P_));me.vertices.foreach_set('co',P_.astype(np.float32).ravel());me.loops.add(f_.size);me.loops.foreach_set('vertex_index',f_.ravel().astype(np.int32));me.polygons.add(len(f_));me.polygons.foreach_set('loop_start',np.arange(0,f_.size,4,dtype=np.int32));me.update(calc_edges=True)
    uv=me.uv_layers.new();q_=P_[f_.ravel(),:2]/TU;uv.data.foreach_set('uv',q_.astype(np.float32).ravel());me.polygons.foreach_set('use_smooth',[True]*len(f_));o_=bpy.data.objects.new('sol',me);COL.objects.link(o_);me.materials.append(m)
msol=pbr('sol',SOL,(1,1),1.2,(.70,.68,.68));nappe(-3.2,3.2,-3.4,6.5,620,900,msol);nappe(-22,22,6.45,40,360,300,msol);nappe(-22,-3.15,-3.4,6.5,150,120,msol);nappe(3.15,22,-3.4,6.5,150,120,msol)
LIB={}
def lib(a_):
    if a_ in LIB:return LIB[a_]
    av=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=R+f'm/{a_}/{a_}.gltf');new=[o for o in bpy.data.objects if o not in av];r_=[]
    for o in new:
        if o.type=='MESH':
            mw=o.matrix_world.copy();me=o.data;me.transform(mw);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);c_=np.array([(co[:,0].min()+co[:,0].max())/2,(co[:,1].min()+co[:,1].max())/2,np.percentile(co[:,2],2)]);me.vertices.foreach_set('co',(co-c_).astype(np.float32).ravel());me.update();r_.append((me,float(np.ptp(co,0).max())))
    for o in new:bpy.data.objects.remove(o)
    fa=R+f'm/{a_}/alpha.png'
    if os.path.exists(fa):
        for m_ in {m_ for me_,_s in r_ for m_ in me_.materials if m_}:
            t_=m_.node_tree;b_=next(n for n in t_.nodes if n.type=='BSDF_PRINCIPLED');i_=bpy.data.images.load(fa,check_existing=True);i_.colorspace_settings.name='Non-Color';n_=nd(t_,'TexImage');n_.image=i_;lk(t_,nd(t_,'TexCoord').outputs['UV'],n_.inputs[0]);lk(t_,n_.outputs[0],b_.inputs['Alpha']);b_.inputs['Subsurface Weight'].default_value=0;b_.inputs['Specular IOR Level'].default_value=.35
    LIB[a_]=r_;print(a_,[(round(s_,2),len(q_.polygons)) for q_,s_ in r_],flush=True);return r_
def pose_(a_,x,y,ta,rz=None,i_=None,dz=0,rx=0,ry=0):
    l_=lib(a_);me,s_=l_[rs.integers(len(l_)) if i_ is None else i_%len(l_)];o=bpy.data.objects.new(a_,me);COL.objects.link(o);k_=ta/s_;o.scale=(k_,)*3;o.location=(x,y,float(hsol(x,y))+dz);o.rotation_euler=(rx,ry,rs.uniform(0,6.28) if rz is None else rz);return o
# troncs
mtr=[pbr('ecorce1','pine_bark',(2,14),1.4),pbr('ecorce2','bark_willow',(2,12),1.3)];DE=[lum('pine_bark_Displacement.jpg'),lum('bark_willow_Displacement.jpg')]
def tronc(x,y,r,i_):
    nh,na=420,120;h_=np.linspace(-.3,24,nh);a_=np.linspace(0,2*np.pi,na+1);D_=DE[i_];H_,W_=D_.shape;u_=((a_/(2*np.pi)*2%1)*W_).astype(int)%W_;v_=((h_/3.4%1)*H_).astype(int)%H_;d_=(D_[v_][:,u_]-.5)
    ph=rs.uniform(0,6.28,4);rr=r*(1-.026*h_)[:,None]*(1+.05*np.sin(a_*2+ph[0])[None]+.03*np.sin(h_*1.3+ph[1])[:,None])+d_*r*.16;rr+=r*np.exp(-np.maximum(h_,0)/.35)[:,None]*(.55+.5*np.maximum(0,np.sin(a_*4+ph[2]))**2)[None]
    lx,ly=rs.uniform(-.05,.05,2);P_=np.stack([x+rr*np.cos(a_)[None]+lx*h_[:,None]+.05*np.sin(h_*.8+ph[3])[:,None],y+rr*np.sin(a_)[None]+ly*h_[:,None],np.repeat(h_[:,None],na+1,1)+float(hsol(x,y))],-1).reshape(-1,3);n_=na+1;i=np.arange(nh-1)[:,None];j=np.arange(na)[None];q=i*n_+j;f_=np.stack([q,q+1,q+n_+1,q+n_],-1).reshape(-1,4)
    me=bpy.data.meshes.new('tronc');me.from_pydata(P_.tolist(),[],f_.tolist());uv=me.uv_layers.new();U_,V_=np.meshgrid(a_/(2*np.pi),h_/24);uv.data.foreach_set('uv',np.stack([U_.ravel(),V_.ravel()],1)[f_.ravel()].astype(np.float32).ravel());me.polygons.foreach_set('use_smooth',[True]*len(f_));me.materials.append(mtr[i_]);o=bpy.data.objects.new('tronc',me);COL.objects.link(o)
for x,y,r in[(-1.75,3.6,.27),(2.55,4.3,.33),(-3.1,6.4,.30),(.9,8.4,.24),(-1.2,9.8,.28),(3.6,8.0,.26),(5.2,6.2,.36),(-5.0,8.4,.34),(2.2,12.5,.27),(-2.9,13.5,.30),(.2,15.0,.24),(-6.5,12,.3),(6.6,11.5,.33),(4.4,15.5,.28),(-4.6,17,.3),(1.4,19,.27),(-1.0,20,.25),(7.5,17,.3),(-8,18,.32),(3.1,21,.26)]:tronc(x,y,r,int(rs.integers(2)))
# rochers, souches, racines, fougères : placés à la main près de la bête, au hasard plus loin
pose_('tree_stump_01',-1.55,1.75,.95,.6);pose_('dead_tree_trunk',2.05,1.75,2.3,1.9);pose_('rock_moss_set_01',1.28,-.35,.62,1.1,0,-.05);pose_('rock_moss_set_02',-1.18,-.55,.55,2.2,1,-.05);pose_('namaqualand_boulder_02',-2.35,2.9,1.5,.4,0,-.15);pose_('root_cluster_01',-1.75,3.2,1.9,.3);pose_('root_cluster_01',2.5,3.9,2.2,2.3)
pose_('dry_branches_medium_01',.95,.15,1.0,.4);pose_('dry_branches_medium_01',-.8,.35,.8,2.6);pose_('bark_debris_01',-.35,-.75,.42,.4);pose_('single_root',1.7,.6,1.3,2.5)
for x,y,ta in[(-1.02,-1.18,.62),(1.05,-1.30,.60),(-1.5,.35,.85),(1.62,.95,.90),(-2.0,1.2,.95),(2.3,.2,.9),(-.95,2.9,.8),(.75,2.75,.75)]:pose_('fern_02',x,y,ta,dz=-.02)
for x,y,ta in[(-.62,-2.15,.50),(.98,-2.05,.55),(-.98,-1.75,.7)]:pose_('fern_02',x,y,ta,dz=-.06)
for k_ in range(34):x,y=rs.uniform(-1.3,1.3),rs.uniform(-2.2,.6);pose_('bark_debris_01',x,y,rs.uniform(.10,.30),dz=-.006)
def libre(x,y):return min(np.hypot(p[:,0]-x,p[:,1]-y))>.42
for a_,n_,(x0,x1),(y0,y1),(s0,s1) in[('fern_02',46,(-7,7),(1.6,15),(.6,1.25)),('moss_01',70,(-2.6,2.6),(-1.6,4),(.22,.5)),('grass_medium_02',46,(-4,4),(-1.5,8),(.25,.5)),('nettle_plant',12,(-5,5),(2.5,10),(.5,.9)),('rock_moss_set_01',14,(-6,6),(1.5,12),(.3,1.0)),('rock_moss_set_02',12,(-6,6),(1.5,12),(.25,.8)),('bark_debris_01',16,(-2.4,2.4),(-1.4,5),(.15,.4)),('dry_branches_medium_01',14,(-4,4),(-.5,9),(.5,1.3)),('shrub_04',14,(-7,7),(4,16),(.7,1.6))]:
    k_=0
    while k_<n_:
        x,y=rs.uniform(x0,x1),rs.uniform(y0,y1)
        if libre(x,y) and not(abs(x)<.55 and y<.2):pose_(a_,x,y,rs.uniform(s0,s1),dz=-.02);k_+=1
# lumière : ciel de vraie forêt + soleil derrière (contour) + douce devant
wd=bpy.data.worlds.new('w');S_.world=wd;wd.use_nodes=True;t=wd.node_tree;bg=next(n for n in t.nodes if n.type=='BACKGROUND');en=nd(t,'TexEnvironment');en.image=bpy.data.images.load(R+'t/'+E('CIEL','misty_pines')+'.hdr');mp=nd(t,'Mapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(float(E('ROT',0))));lk(t,nd(t,'TexCoord').outputs['Generated'],mp.inputs[0]);lk(t,mp.outputs[0],en.inputs[0]);lk(t,en.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=float(E('CIELF',.8))
def lampe(ty,loc,to,en_,col_,sz):
    l_=bpy.data.lights.new('l',ty);l_.energy=en_;l_.color=col_
    if ty=='SUN':l_.angle=sz
    elif ty=='AREA':l_.size=sz
    else:l_.shadow_soft_size=sz;l_.spot_size=math.radians(38);l_.spot_blend=.6
    o=bpy.data.objects.new('l',l_);COL.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
lampe('SUN',(4.5,9,8.5),(0,0,1.2),float(E('SOLEIL',5.5)),(1,.86,.66),.03);lampe('AREA',(-2.6,-3.2,3.6),(0,-.2,1.6),float(E('FACE',95)),(.80,.90,1),1.6);lampe('AREA',(2.4,-2.2,1.0),(0,-.2,1.5),float(E('COTE',28)),(1,.80,.60),1.2)
lampe('AREA',(2.7,2.6,3.0),(.15,.2,1.4),float(E('DOS',420)),(1,.80,.55),.9);lampe('AREA',(-2.5,2.4,2.7),(0,.2,1.5),float(E('DOS2',230)),(.62,.80,1),.9)
if float(E('BRUME',.028))>0:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,float(E('BY',1.0))+20,5));o=bpy.context.object;o.scale=(60,40,11);m=bpy.data.materials.new('brume');m.use_nodes=True;t=m.node_tree;[t.nodes.remove(n) for n in list(t.nodes) if n.type=='BSDF_PRINCIPLED'];v_=nd(t,'VolumeScatter');v_.inputs['Density'].default_value=float(E('BRUME',.028));v_.inputs['Anisotropy'].default_value=.55;v_.inputs['Color'].default_value=(.86,.93,1,1);lk(t,v_.outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs['Volume']);o.data.materials.append(m)
cd=bpy.data.cameras.new('c');co_=bpy.data.objects.new('c',cd);COL.objects.link(co_);S_.camera=co_;cl=tuple(float(q) for q in E('CAM','.34,-3.55,.92').split(','));ct=tuple(float(q) for q in E('VERS','.06,0,1.30').split(','));co_.location=cl;co_.rotation_euler=(Vector(ct)-Vector(cl)).to_track_quat('-Z','Y').to_euler();cd.lens=float(E('FOC',37));cd.dof.use_dof=True;cd.dof.focus_distance=float((Vector(H.tolist())+Vector(F.tolist())*.3-Vector(cl)).length);cd.dof.aperture_fstop=float(E('FS',2.4))
S_.render.engine='CYCLES';c=S_.cycles;c.device='CPU';c.samples=int(E('SPP',24));c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=8;c.volume_bounces=0;c.sample_clamp_indirect=6;c.caustics_reflective=c.caustics_refractive=False
LX=int(E('LX',540));S_.render.resolution_x=LX;S_.render.resolution_y=LX*16//9;S_.view_settings.view_transform='AgX';S_.view_settings.look=E('LOOK','AgX - Medium High Contrast');S_.view_settings.exposure=float(E('EXPO',.3));S_.render.threads_mode='FIXED';S_.render.threads=int(E('CPU',4))
S_.render.image_settings.file_format='PNG';S_.render.filepath=E('SORTIE','/root/travail/monstres/reel/essai.png')
import time;t0=time.time();bpy.ops.render.render(write_still=True);print('rendu',round(time.time()-t0),'s',S_.render.filepath,flush=True)
