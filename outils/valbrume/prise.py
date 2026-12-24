# ---------- l'humain, les lumières, la caméra, le rendu ----------
def humain():
    with bpy.data.libraries.load('/root/travail/roblox/art/heros_vrai.blend',link=False) as (a,b):b.collections=['humain']
    H=bpy.data.collections['humain'];S_.collection.children.link(H);so=bpy.data.objects.new('socle',None);S_.collection.objects.link(so)
    for o in list(H.objects):
        if o.parent is None:o.parent=so
        if o.type=='MESH' and any(m.type=='COLLISION' for m in o.modifiers):o.hide_render=True;[o.modifiers.remove(m) for m in list(o.modifiers) if m.type=='COLLISION']
    c_=bpy.data.objects['corps'];mr=next(m for m in c_.modifiers if m.type=='MULTIRES');mr.levels=0;mr.render_levels=2;so.location=(HX,HY,float(np.median(hauteur(HX+np.array([-.1,.1,0]),HY+np.array([0,.1,-.2]))))-.012);so.rotation_euler=(0,0,math.radians(float(E('CAP',182))));L=bpy.data.objects['l_lum'];L.data.energy=float(E('LAN',30));dire('humain');return H,L
def lampe(ty,loc,to,en_,col_,sz):
    l_=bpy.data.lights.new('l',ty);l_.energy=en_;l_.color=col_
    if ty=='SUN':l_.angle=sz
    elif ty=='AREA':l_.size=sz
    else:l_.shadow_soft_size=sz
    o=bpy.data.objects.new('l_'+ty,l_);COL.objects.link(o);o.location=loc
    if ty!='POINT':o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def lumieres():
    wd=bpy.data.worlds.new('w');S_.world=wd;wd.use_nodes=True;t=wd.node_tree;bg=next(n for n in t.nodes if n.type=='BACKGROUND');en=nd(t,'TexEnvironment');en.image=bpy.data.images.load(R+'t/misty_pines.hdr');mp=nd(t,'Mapping');mp.inputs['Rotation'].default_value=(0,0,float(E('HDR',1.2)));lk(t,nd(t,'TexCoord').outputs['Generated'],mp.inputs[0]);lk(t,mp.outputs[0],en.inputs[0]);lk(t,mix_(t,1.,en.outputs[0],(1.,.93,.80),'MULTIPLY'),bg.inputs[0]);bg.inputs[1].default_value=float(E('CIELF',.30))
    b2=nd(t,'Background');lk(t,ciel_(t),b2.inputs[0]);ms=nd(t,'MixShader');lk(t,nd(t,'LightPath').outputs['Is Camera Ray'],ms.inputs[0]);lk(t,bg.outputs[0],ms.inputs[1]);lk(t,b2.outputs[0],ms.inputs[2]);lk(t,ms.outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_WORLD').inputs[0])
    f=lampe('AREA',(-4.5,-7.5,8.5),(.4,6.5,6.),float(E('FACE',2300)),(.74,.84,1.),6.);f.visible_glossy=False;f.visible_camera=False
    k=lampe('AREA',(8.5,10.5,10.5),(.3,5.2,5.6),float(E('KICK',3200)),(1.,.74,.44),3.);k.visible_camera=False          # liseré chaud sur la carapace
    s=lampe('SUN',(SOLEIL*60).tolist(),(0,0,0),float(E('SUN',6.)),(1.,.80,.55),.012);return s
def camera():
    cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);COL.objects.link(c);S_.camera=c;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_end=400;cd.clip_start=.05;c.location=CAMP[:3];c.rotation_euler=(Vector(CAMP[3:6])-Vector(CAMP[:3])).to_track_quat('-Z','Y').to_euler();cd.lens=CAMP[6];cd.dof.use_dof=True;cd.dof.focus_distance=float(np.linalg.norm(np.array([HX,HY,1.2])-CAMP[:3]))*1.12;cd.dof.aperture_fstop=float(E('DIA',2.0));return c
def ecran(p):
    from bpy_extras.object_utils import world_to_camera_view as w
    v=w(S_,S_.camera,Vector(np.asarray(p,float).tolist()));return round(v.x,3),round(v.y,3)
def reglage_rendu(lx,ly,spp):
    S_.render.engine='CYCLES';c=S_.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=float(E('SEUIL',.03));c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=4;c.transparent_max_bounces=14;c.volume_bounces=0;c.sample_clamp_indirect=3;c.caustics_reflective=c.caustics_refractive=False;S_.render.resolution_x=lx;S_.render.resolution_y=ly;S_.render.resolution_percentage=100;S_.render.threads_mode='FIXED';S_.render.threads=int(E('CPU',4));vl=S_.view_layers[0];vl.use_pass_mist=True;vl.use_pass_z=True;vl.pass_alpha_threshold=.4;S_.world.mist_settings.start=0.;S_.world.mist_settings.depth=100.;S_.world.mist_settings.falloff='LINEAR';S_.render.image_settings.media_type='MULTI_LAYER_IMAGE';S_.render.image_settings.file_format='OPEN_EXR_MULTILAYER';S_.render.image_settings.color_depth='16';S_.render.film_transparent=False
BL='/root/travail/roblox/art/valbrume/valbrume.blend'
def construire():
    faire_sol();eau();feuilles_mortes();foret()
    if int(E('BETE',1)):BO,inf=rampant()
    else:inf=dict(H=np.array([.2,4.6,9.3]))
    H,L=humain();lumieres();camera()
    for m in list(bpy.data.materials):
        if m.use_nodes and m.name not in('flamme','verre') and not m.name.startswith('Dots'):embrumer(m,.30 if m.name=='r_oeil' else 1.)
    bpy.context.view_layer.update();sx=ecran(np.array(CAMP[:3])+SOLEIL*300);print(json.dumps(dict(tete=ecran(inf['H']),humain_pied=ecran((HX,HY,0)),humain_tete=ecran((HX,HY,1.75)),lampe=ecran(L.matrix_world.translation),soleil=sx)),flush=True)
    for t in(BR,S_.world.node_tree):
        for n in t.nodes:
            if n.name=='lunex':n.outputs[0].default_value=sx[0]
            if n.name=='luney':n.outputs[0].default_value=sx[1]
    reglage_rendu(1080,1920,64)
if __name__=='__main__' and len(sys.argv)>1:
    if sys.argv[1]=='construire':
        construire();bpy.ops.wm.save_as_mainfile(filepath=BL,compress=False);dire('enregistre',round(os.path.getsize(BL)/1e6),'Mo')
        if len(sys.argv)>2:
            k=int(E('LX',360));reglage_rendu(k,k*16//9,int(E('SPP',6)));S_.render.filepath=sys.argv[2];bpy.ops.render.render(write_still=True);dire('RENDU FINI')
