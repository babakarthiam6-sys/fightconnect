# à partir de valbrume.blend : ombre SORTIE | rendre SORTIE LX SPP [cadre x0 x1 y0 y1] | vernis ENTREE.exr SORTIE.png
import bpy,sys,json,math,os,numpy as np
from mathutils import Vector,Matrix
E=os.environ.get;m=sys.argv[1]
if m=='vernis':
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.view_settings.view_transform='AgX';S.view_settings.look=E('LOOK','AgX - Medium High Contrast');S.view_settings.exposure=float(E('EXPO','0'));S.view_settings.gamma=float(E('GAMMA','1'))
    i=bpy.data.images.load(sys.argv[2]);i.colorspace_settings.name='Linear Rec.709';S.render.image_settings.file_format='PNG';i.save_render(sys.argv[3],scene=S);print('VERNIS OK');sys.exit()
bpy.ops.wm.open_mainfile(filepath='/root/travail/roblox/art/valbrume/valbrume.blend',use_scripts=False);S=bpy.context.scene;S.render.threads=int(E('CPU',4));c=S.camera
def cam_json():return dict(pos=list(c.location),rot=[list(r) for r in c.rotation_euler.to_matrix()],focale=c.data.lens)
if m=='ombre':
    J=cam_json();so=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN');d=so.matrix_world.to_3x3()@Vector((0,0,1));d.normalize();cd=bpy.data.cameras.new('s');q=bpy.data.objects.new('s',cd);S.collection.objects.link(q);cd.type='ORTHO';cd.clip_end=400;q.rotation_euler=d.to_track_quat('Z','Y').to_euler();ce=Vector((1.5,24,6))+d*150;q.location=ce;bpy.context.view_layer.update();R=q.matrix_world.to_3x3();lw,lh=56.,74.;cd.sensor_fit='VERTICAL';cd.ortho_scale=lh;S.camera=q;S.render.resolution_x=int(lw/lh*2600);S.render.resolution_y=2600;S.cycles.samples=1;S.cycles.use_denoising=False;S.cycles.max_bounces=0;S.cycles.transparent_max_bounces=60;S.cycles.use_adaptive_sampling=False
    json.dump(dict(soleil=list(d),ex=list(R.col[0]),ey=list(R.col[1]),centre=list(ce),largeur=lh*S.render.resolution_x/S.render.resolution_y,hauteur=lh,camera=J),open(sys.argv[2]+'.exr.json','w'))
else:
    W=int(sys.argv[3]);S.render.resolution_x=W;S.render.resolution_y=int(E('HAUT',W*16//9));S.cycles.samples=int(sys.argv[4]);json.dump(cam_json(),open(sys.argv[2]+'.exr.json','w'))
    if len(sys.argv)>5:S.render.use_border=True;S.render.use_crop_to_border=False;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=[float(v) for v in sys.argv[5:9]]
S.render.filepath=sys.argv[2];bpy.ops.render.render(write_still=True);print('FINI',flush=True)
