# Mains de dessin animé (23/12, demande de Mbaye : « tu le trouves réussi ? » → les boules, non) : une seule surface lisse, 3 doigts + pouce
import bpy,math
from mathutils import Vector as V,Euler,Quaternion
_c={}
def main_mesh(forme,X):
    """forme : 'ouverte' (salut, joue), 'repos' (posée, un peu fermée), 'tient' (téléphone, tasse). X=-1 gauche, 1 droite.
    Repère : poignet vers +Z, doigts vers -Z, paume vers -Y."""
    if (forme,X) in _c:return _c[forme,X]
    mb=bpy.data.metaballs.new('m');mb.resolution=.0085;mb.render_resolution=.0085;mb.threshold=.12;o=bpy.data.objects.new('m',mb);bpy.context.scene.collection.objects.link(o)
    def ell(co,r,sz):
        e=mb.elements.new(type='ELLIPSOID');e.co=co;e.radius=r;e.size_x,e.size_y,e.size_z=sz;e.stiffness=8
    def bal(co,r):
        e=mb.elements.new(type='BALL');e.co=co;e.radius=r;e.stiffness=8
    k=1.16
    ell((0,0,-.004),.070*k,(.92,.60,.95));bal((0,0,.045),.046*k)
    ferme={'ouverte':(4,10,10),'repos':(16,32,30),'tient':(34,62,58),'uno':(40,70,64)}[forme];ecart={'ouverte':11,'repos':5,'tient':3,'uno':2}[forme]
    def doigt(base,dirz,lg,r,plis):
        p=V(base);a=0
        for s,(l,pli) in enumerate(zip(lg,plis)):
            a+=math.radians(pli);d=V((math.sin(math.radians(dirz))*math.cos(a),-math.sin(a),-math.cos(math.radians(dirz))*math.cos(a)))
            n=6
            for i in range(n):bal(p+d*l*(i+1)/n,(r*(1-.05*(s*n+i)/n))*k)
            p=p+d*l
    for i,(x,lt) in enumerate(((-.040,.92),(0,1.04),(.040,.90))):
        doigt((x,-.004,-.046),(x/.040)*ecart,(.040,.032,.026) if forme=='uno' and i==(0 if X>0 else 2) else (.036*lt,.026*lt,.020*lt),.0245,(2,6,5) if forme=='uno' and i==(0 if X>0 else 2) else ferme)
    px=-X
    pt={'ouverte':(52,8),'repos':(34,20),'tient':(40,42),'uno':(22,58)}[forme]
    p=V((px*.040,-.012,.006));a=0
    for l,pli in((.042,pt[1]),(.030,pt[1]*.8)):
        a+=math.radians(pli);d=V((px*math.sin(math.radians(pt[0]))*math.cos(a),-math.sin(a),-math.cos(math.radians(pt[0]))*math.cos(a)))
        for i in range(6):bal(p+d*l*(i+1)/6,.0265*k*(1-.03*i/6))
        p=p+d*l
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    for f in me.polygons:f.use_smooth=True
    _c[forme,X]=me;return me

def main_tel():
    """Main de Lucía qui tient le grand téléphone (plan G) : paume derrière, 3 doigts à droite, pouce à gauche. Téléphone ≈ .37 de large."""
    if 'tel' in _c:return _c['tel']
    mb=bpy.data.metaballs.new('m');mb.resolution=mb.render_resolution=.011;mb.threshold=.12;o=bpy.data.objects.new('m',mb);bpy.context.scene.collection.objects.link(o)
    def bal(co,r):e=mb.elements.new(type='BALL');e.co=co;e.radius=r*1.16;e.stiffness=8
    def trait(pts,r0,r1,n=7):
        L=[V(p) for p in pts];tot=(len(L)-1)*n
        for i in range(len(L)-1):
            for j in range(n):t=(i*n+j)/tot;bal(L[i].lerp(L[i+1],j/n),r0+(r1-r0)*t)
        bal(L[-1],r1)
    e=mb.elements.new(type='ELLIPSOID');e.co=(.0,.10,-.12);e.radius=.15*1.16;e.size_x,e.size_y,e.size_z=.95,.40,.95;e.stiffness=8
    for z0,z1,l in((-.135,-.135,.0),(-.055,-.055,.0),(.025,.028,.0)):trait([(.10,.09,z0),(.205,.072,z1),(.243,.012,z1),(.226,-.040,z1),(.182,-.064,z1)],.038,.030,5)
    trait([(-.09,.09,-.14),(-.195,.075,-.10),(-.243,.012,-.045),(-.226,-.042,.0),(-.180,-.066,.045)],.044,.034,5)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    for f in me.polygons:f.use_smooth=True
    _c['tel']=me;return me
