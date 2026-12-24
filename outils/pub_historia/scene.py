from mains import main_mesh
import bpy,bmesh,math,json,os,sys,random,time
import numpy as np
from mathutils import Vector as V,Euler,Matrix
sys.path.insert(0,'.')
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;COL=S.collection
FPS=24
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in c)+(1,)
_m={}
def mat(h,r=.55,sss=0,em=0,metal=0,img=None):
    k=(h,r,sss,em,metal,img)
    if k in _m:return _m[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=lin(h);I['Roughness'].default_value=r;I['Metallic'].default_value=metal
    if 0:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.06,.025,.015)
    if em:I['Emission Color'].default_value=lin(h);I['Emission Strength'].default_value=em
    if img:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(img))
        m.node_tree.links.new(t.outputs[0],I['Base Color'])
        if em:m.node_tree.links.new(t.outputs[0],I['Emission Color'])
    _m[k]=m;return m
def obj(me,m,p=None,loc=(0,0,0),smooth=True,name='o'):
    o=bpy.data.objects.new(name,me);COL.objects.link(o);o.location=loc;o.parent=p
    if m:me.materials.append(m)
    if smooth:
        for f in me.polygons:f.use_smooth=True
    return o
def empty(p=None,loc=(0,0,0)):
    o=bpy.data.objects.new('e',None);COL.objects.link(o);o.parent=p;o.location=loc;return o
def bmo(fn,m,p=None,loc=(0,0,0),scale=(1,1,1),smooth=True):
    b=bmesh.new();fn(b);bmesh.ops.scale(b,vec=scale,verts=b.verts);me=bpy.data.meshes.new('x');b.to_mesh(me);b.free();return obj(me,m,p,loc,smooth)
def sph(r,m,p=None,loc=(0,0,0),scale=(1,1,1),u=32,v=20,cut=None,bis=None):
    def fn(b):
        bmesh.ops.create_uvsphere(b,u_segments=u,v_segments=v,radius=r)
        if bis:bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=V(bis[0])*r,plane_no=V(bis[1]),clear_outer=True)
        if cut:bmesh.ops.delete(b,geom=[x for x in b.verts if cut(x.co/r)],context='VERTS')
    return bmo(fn,m,p,loc,scale)
def cyl(r1,r2,h,m,p=None,loc=(0,0,0),bev=.012,seg=40):
    def fn(b):
        bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=h)
    o=bmo(fn,m,p,loc)
    if bev:
        q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3;q.limit_method='ANGLE'
    return o
def box(x,y,z,m,p=None,loc=(0,0,0),bev=.02):
    o=bmo(lambda b:bmesh.ops.create_cube(b,size=1),m,p,loc,(x,y,z))
    if bev:
        q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=4
    return o
def plane(w,h,m,p=None,loc=(0,0,0)):   # face vers -y, image à l'endroit
    me=bpy.data.meshes.new('pl');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
    uv=me.uv_layers.new();
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=c
    return obj(me,m,p,loc,False)
def lathe(prof,m,p=None,loc=(0,0,0),sy=1,n=36):
    vs=[(r*math.cos(a),r*math.sin(a)*sy,z) for r,z in prof for a in[2*math.pi*i/n for i in range(n)]]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    fs+=[tuple(range(n))[::-1],tuple((len(prof)-1)*n+i for i in range(n))]
    me=bpy.data.meshes.new('l');me.from_pydata(vs,[],fs);o=obj(me,m,p,loc);q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=1;return o
def tube(r,m,p=None,n=3):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;c.resolution_u=10
    s=c.splines.new('BEZIER');s.bezier_points.add(n-1);c.materials.append(m);o=bpy.data.objects.new('t',c);COL.objects.link(o);o.parent=p;return o
def settube(o,pts,rad=None):
    for i,(b,q) in enumerate(zip(o.data.splines[0].bezier_points,pts)):
        b.co=q;b.handle_left_type=b.handle_right_type='AUTO'
        if rad:b.radius=rad[i]
def remesh(o,vs,fs):
    me=o.data;me.clear_geometry();me.from_pydata(vs,[],fs);me.update()
    for f in me.polygons:f.use_smooth=True

# ---------- personnage ----------
HA,HB,HC=.30,.285,.325   # demi-axes de la tête
def surf(x,z,e=0):return -HB*math.sqrt(max(.02,1-(x/HA)**2-(z/HC)**2))-e
class Perso:
    def __init__(s,peau,haut,cheveux,style,bas='3B4A63',tablier=None,moustache=None,lunettes=False,cils=False,taille=1,iris='5B3A21'):
        P=mat(peau,.45,.12);H=mat(haut,.85);s.r=empty();s.r.scale=(taille,)*3;s.b=empty(s.r,(0,0,.52));s.cils=cils
        lathe([(.10,-.05),(.215,0),(.25,.1),(.24,.28),(.205,.45),(.13,.55),(.075,.60)],H,s.b,sy=.8)
        lathe([(.07,.52),(.07,.72)],P,s.b)
        cyl(.135,.115,.05,H,s.b,(0,0,.565),bev=.02)
        if tablier:
            T=mat(tablier,.7);o=lathe([(.225,.02),(.262,.1),(.253,.28),(.232,.38),(.216,.46)],T,s.b,(0,-.012,0),sy=.83)
            b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if len(f.verts)>5 or (f.calc_center_median().z>.29 and f.calc_center_median().y>-.10)],context='FACES');b.to_mesh(o.data);b.free()
            for x in(-1,1):t=tube(.016,T,s.b);settube(t,[(x*.095,-.176,.44),(x*.105,-.115,.55),(x*.09,.02,.61)])
            box(.17,.02,.10,T,s.b,(0,-.222,.14),.01);sph(.028,mat('D99A2B',.3),s.b,(.0,-.205,.34),(1,.4,1))
        s.leg=[]
        for x in(-1,1):
            l=empty(s.r,(x*.11,0,.55));cyl(.075,.085,.46,mat(bas,.8),l,(0,0,-.24));sph(.1,mat('F3EDE4',.5),l,(0,-.045,-.485),(.85,1.35,.55));s.leg.append(l)
        s.arm=[];s.ep=[];s.hand=[];s.mains=[]
        for x in(-1,1):
            s.arm.append(tube(.066,H,s.r));s.ep.append(sph(.072,H,s.r));h=empty(s.r);s.hand.append(h)
            s.mains.append({f:obj(main_mesh(f,x).copy(),P,h) for f in('ouverte','repos','tient','uno')})
        s.h=empty(s.b,(0,0,.68));k=empty(s.h,(0,0,.27));s.k=k
        sph(1,P,k,(0,0,0),(HA,HB,HC),48,32)
        for x in(-1,1):sph(.062,P,k,(x*.295,.02,-.02),(.5,.9,1.15))
        # joues
        sph(.045,P,k,(0,surf(0,-.045,.012),-.045),(1.05,1,.95))
        s.eye=[];s.lid=[];s.low=[];s.brow=[];s.br2=[];W=mat('FFFFFF',.12);IR=mat(iris,.2);PU=mat('0B0909',.08);HL=mat('FFFFFF',.2,0,3)
        for x in(-1,1):
            e=empty(k,(x*.108,surf(.108,.045,-.05),.045));e.rotation_euler=(0,0,x*.16);sph(.088,W,e,(0,0,0),(.95,.95,1.12))
            g=empty(e);c=lambda q:q.y>-.86
            sph(.0925,IR,g,(0,0,0),(.95,.97,1.1),40,40,None,((0,-.84,0),(0,1,0)));sph(.0945,PU,g,(0,0,0),(.95,.97,1.1),40,40,None,((0,-.945,0),(0,1,0)))
            sph(.013,HL,g,(-.024,-.082,.034),(1,.6,1));sph(.007,HL,g,(.022,-.088,-.026),(1,.6,1));s.eye.append(g)
            L=empty(e);sph(.106,P,L,(0,0,0),(.97,.98,1.13),32,24,None,((0,0,-.01),(0,0,-1)));s.lid.append(L)
            if cils:
                q=tube(.0085,mat('1B1210',.5),L);settube(q,[(-.093,-.02,0),(0,-.107,-.002),(.093+.018*x if x>0 else .093,-.02,0)] if x>0 else [(-.111,-.018,.014),(0,-.107,-.002),(.093,-.02,0)])
            M=empty(e);sph(.101,P,M,(0,0,0),(.97,.98,1.13),32,24,None,((0,0,.01),(0,0,1)));s.low.append(M)
            s.brow.append(tube(.0165 if cils else .024,mat(cheveux,.8),k));s.br2.append(sph(.0163 if cils else .0238,mat(cheveux,.8),k,u=16,v=12))
        s.mo=obj(bpy.data.meshes.new('m'),mat('4A1015',.5),k);s.te=obj(bpy.data.meshes.new('t'),mat('FFFFFF',.25),k);s.to=obj(bpy.data.meshes.new('l'),mat('D8606A',.4),k);s.li=tube(.0085,mat({'F':'B5524A'}.get('F') if cils else '8E5040',.5),k,9);s.li.data.splines[0].use_cyclic_u=False
        s.li2=tube(.0085,mat('B5524A' if cils else '8E5040',.5),k,9)
        C=mat(cheveux,.75);s.bun=None
        if style=='rizos':
            n=230
            for i in range(n):
                z=1-2*(i+.5)/n;a=i*2.39996;r=math.sqrt(1-z*z);x,y=r*math.cos(a),r*math.sin(a)
                if y<-.25 and z<.93-.30*abs(x):continue
                if z<-.55 or (y<.1 and z<.1 and abs(x)<.9):continue
                R=random.uniform(.05,.075);sph(R,C,k,(x*HA*1.08,y*HB*1.1+.015,z*HC*1.08+.01),u=14,v=10)
            s.bun=empty(k,(0,.10,.34))
            for i in range(46):
                z=1-2*(i+.5)/46;a=i*2.4;r=math.sqrt(1-z*z);sph(.055,C,s.bun,(r*math.cos(a)*.105,r*math.sin(a)*.105,.07+z*.1),u=14,v=10)
            tk=bpy.data.meshes.new('q');cyl(.085,.085,.04,mat('E9B23C',.5),s.bun,(0,0,-.015))
        elif style=='corto':
            sph(1.035,C,k,(0,.006,.006),(HA,HB,HC),48,40,lambda q:q.z<(.62 if q.y<-.45 else .62-(q.y+.45)*1.5) if q.y<.25 else q.z<-.42)
            for i in range(9):sph(.062,C,k,((i-4)*.047,-.165-.015*math.cos(i-4)+abs(i-4)*.016,.262-abs(i-4)*.012),(1.1,1,.8),18,12)
        elif style=='liso':
            sph(1.09,C,k,(0,.02,.012),(HA,HB,HC),48,40,lambda q:(q.z<.5+.2*q.x if q.y<-.35 else q.z<-.95))
            lathe([(.27,-.42),(.33,-.3),(.335,0)],C,k,(0,.07,0),sy=.72)
        elif style=='gorro':
            sph(1.09,mat('C8432F',.9),k,(0,.01,.02),(HA,HB,HC),48,40,lambda q:q.z<.38);cyl(.315,.305,.07,mat('A93424',.9),k,(0,.01,.155),bev=.03);sph(.06,mat('F3EDE4',.9),k,(0,.01,.385))
        elif style=='gorra':
            K1=mat('E0A02E',.75);K2=mat('B97F1E',.8);sph(1.035,C,k,(0,.012,.004),(HA,HB,HC),160,120,lambda q:q.z<(.56 if q.y<-.40 else .56-(q.y+.40)*1.7) if q.y<.25 else q.z<-.30)
            N_=96;M_=14;rim=lambda a:.50-.34*(-.82*math.cos(a)+.2);vs=[];fs=[]
            for i in range(N_):
                a=2*math.pi*i/N_;a_=(a+math.pi)%(2*math.pi)-math.pi;z0=min(.93,rim(a_)+.205*math.sqrt(max(0,1-(a_/.50)**2)));f0=math.asin(z0)
                for j in range(M_):f_=f0+(math.pi/2*.985-f0)*(j/(M_-1));vs.append((math.cos(f_)*math.sin(a_)*1.115*HA,-math.cos(f_)*math.cos(a_)*1.115*HB+.014,math.sin(f_)*1.115*HC+.012))
            fs=[(i*M_+j,((i+1)%N_)*M_+j,((i+1)%N_)*M_+j+1,i*M_+j+1) for i in range(N_) for j in range(M_-1)]+[tuple(i*M_+M_-1 for i in range(N_))]
            me=bpy.data.meshes.new('cas');me.from_pydata(vs,[],fs);o=obj(me,K1,k);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.012;q.offset=-1
            bd=tube(.0135,K2,k,9);pt=[]
            for i in range(9):
                a=math.radians(-78+156*i/8);X=math.sin(a);Y=-math.cos(a);z=.50-.34*(Y*.82+.2);rr=math.sqrt(max(.05,1-z*z));pt.append((X*rr*1.118*HA,Y*rr*1.118*HB+.014,z*1.115*HC+.012))
            settube(bd,pt)
            sph(.022,K2,k,(0,.014,HC*1.115+.014),(1,1,.5),16,10)
            vs=[];n=13
            for j in range(4):
                for i in range(n):
                    a=math.radians(-58+116*i/(n-1));z=.50-.34*(.82*math.cos(a)+.2);rr=math.sqrt(max(.05,1-z*z));L_=.15*(j/3)*(.55+.45*math.cos(a*1.35));vs.append((math.sin(a)*(rr*1.11*HA+L_*.35),math.cos(a)*rr*1.11*HB+.014+L_,z*1.115*HC+.012-L_*.55-.02*(j/3)))
            me=bpy.data.meshes.new('vis');me.from_pydata(vs,[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(3) for i in range(n-1)]);o=obj(me,K2,k);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.014;q=o.modifiers.new('u','SUBSURF');q.levels=q.render_levels=1
            # capuche, cordons, écusson « tampon » (rond doré + coche)
            HD=mat(haut,.85);cp=tube(.052,HD,s.b,7);settube(cp,[(.135*math.sin(a)*1.05,.03-.135*math.cos(a)*(.62 if math.cos(a)>0 else .95),.565+.028*(1-math.cos(a))) for a in[2*math.pi*(i+.5)/7-math.pi for i in range(7)]]);cp.data.splines[0].use_cyclic_u=True
            for x in(-1,1):t=tube(.0075,mat('F6EFDF',.8),s.b);settube(t,[(x*.045,-.165,.515),(x*.052,-.196,.455),(x*.050,-.208,.385)]);sph(.012,mat('F6EFDF',.8),s.b,(x*.050,-.209,.378))
            ec=empty(s.b,(0,-.2035,.275));ec.rotation_euler=(-.06,0,0);c_=cyl(.082,.082,.016,mat('E0A02E',.35),ec,bev=.004);c_.rotation_euler=(math.pi/2,0,0);c_=cyl(.068,.068,.020,mat('FBF8F3',.6),ec,bev=.003);c_.rotation_euler=(math.pi/2,0,0)
            t=tube(.0105,mat('1F3D33',.5),ec);settube(t,[(-.032,-.013,.002),(-.008,-.013,-.024),(.036,-.013,.030)])
            for q_ in t.data.splines[0].bezier_points:q_.handle_left_type=q_.handle_right_type='VECTOR'
        if moustache:
            B=mat(moustache,.85)
            for x in(-1,1):
                for i in range(6):
                    u=i/5;X=x*(.02+.115*u);Z=-.105-.03*u*u+.018*math.sin(u*3);sph(.036*(1-.55*u*u),B,k,(X,surf(X,Z,.008),Z),(1.25,.8,.95),16,12)
        if lunettes:
            Q=mat('2A2320',.3)
            for x in(-1,1):
                t=tube(.009,Q,k,13);settube(t,[(x*.112+.1*math.cos(a),-.325-.0*a,.045+.1*math.sin(a)) for a in[2*math.pi*i/12 for i in range(13)]])
        s.sty=style;s.p={}
        s.pose()
    def show(s,v):
        st=[s.r]
        while st:
            o=st.pop();o.hide_render=not v;st+=list(o.children)
    def pose(s,x=0,y=0,z=0,rot=0,lean=0,side=0,twist=0,hp=0,hy=0,hr=0,ex=0,ey=0,lid=.12,low=0,blink=0,bh=0,bs=0,bin=0,op=0,sm=.4,w=1,hl=None,hrr=None,sh=0,walk=None,sq=0,bun=(0,0),mn=('repos','repos'),rl=(0,0),tl=(0,0)):
        # bs : + = triste/surpris (intérieur monte), - = fâché ; hl/hrr : mains gauche/droite (repère du perso)
        s.r.location=(x,y,z);s.r.rotation_euler=(0,0,rot);s.b.location=(0,0,.52);s.b.rotation_euler=(lean,side,twist);s.b.scale=(1+sq*.5,1+sq*.5,1-sq)
        s.h.rotation_euler=(hp-lean*.6,hr,hy)
        if s.bun:s.bun.rotation_euler=(bun[0],bun[1],0)
        for g in s.eye:g.rotation_euler=(ey,0,ex)
        for i,X in enumerate((-1,1)):
            c=max(lid,blink);s.lid[i].rotation_euler=(-.62+1.02*c+.0,0,0) if False else (math.radians(-62+88*c),math.radians(X*bs*9),0)
            s.low[i].rotation_euler=(math.radians(52-46*low),0,0)
            bz=(.172+bh*.022 if s.sty=='rizos' else .175+bh*.05);tilt=bs*(.042 if s.sty=='rizos' else .034);pts=[]
            for u in(-1,0,1):
                bx=X*(.108+u*.064);zz=bz+(-u)*tilt+(.014 if u==0 else 0)-(.012 if u==1 else 0);pts.append((bx,surf(bx,zz,.012),zz))
            settube(s.brow[i],pts,[1,1.1,.55]);s.br2[i].location=pts[0]
        # bouche
        op=max(0,min(1,op));W=.082*w*(1+.18*sm-.12*op);n=9;zc=-.172 if s.sty!='corto' else -.185;up=[];lo=[]
        for i in range(n):
            u=-1+2*i/(n-1);X=u*W;cur=sm*.034*(u*u-.45);a=(1-u*u)**.6 if abs(u)<1 else 0
            up.append((X,zc+cur+op*.026*a));lo.append((X,zc+cur-op*.082*a-.001))
        P3=lambda q,e:(q[0],surf(q[0],q[1],e),q[1])
        m_=7;vs=[P3((up[i][0],up[i][1]+(lo[i][1]-up[i][1])*r/(m_-1)),.004) for r in range(m_) for i in range(n)]      # 7 rangées : le fond de la bouche suit l'arrondi du visage (avec 2, la peau passait à travers quand la bouche s'ouvre grand)
        remesh(s.mo,vs,[(r*n+i,r*n+i+1,(r+1)*n+i+1,(r+1)*n+i) for r in range(m_-1) for i in range(n-1)])
        s.creux=max((-surf(up[i][0],up[i][1]+(lo[i][1]-up[i][1])*q,0))-(-(surf(*up[i],.004)*(1-q)+surf(*lo[i],.004)*q)) for i in range(1,n-1) for q in(.3,.4,.5,.6,.7))      # > 0 : l'ancienne version montrait la peau
        def band(a,b,e,o):
            v=[];
            for i in range(n):
                zt,zb=up[i][1],lo[i][1];v.append(P3((up[i][0],zt+(zb-zt)*a),e))
            for i in range(n):
                zt,zb=up[i][1],lo[i][1];v.append(P3((up[i][0],zt+(zb-zt)*b),e))
            remesh(o,v[1:n-1]+v[n+1:2*n-1],[(i,i+1,n-2+i+1,n-2+i) for i in range(n-3)])
        band(0,.26,.010,s.te);band(.68,1,.008,s.to)
        settube(s.li,[P3(q,.009) for q in up],[.5]+[1]*7+[.5]);settube(s.li2,[P3(q,.009) for q in lo],[.5]+[1]*7+[.5]);
        # bras : épaule → coude → main
        R=Euler((lean,side,twist)).to_matrix()
        for i,X in enumerate((-1,1)):
            sh0=V((0,0,.52))+R@V((X*.20,0,(.47+sh*.06)*(1-sq)));t=(hl if i==0 else hrr) or (X*.30,-.05,.50);t=V(t);d=t-sh0;L=d.length;l=.25
            if L>.49:t=sh0+d*(.49/L);d=t-sh0;L=.49
            pole=V((X*.75,.45,-.75)).normalized();perp=(pole-d.normalized()*pole.dot(d.normalized())).normalized();el=sh0+d*.5+perp*math.sqrt(max(0,l*l-L*L/4))
            a=sh0+R@V((-X*.05,0,-.01));s.ep[i].location=sh0+R@V((-X*.03,0,-.012));settube(s.arm[i],[a,el,t-d.normalized()*.03],[1.12,1,.82]);s.hand[i].location=t
            f=(t-el).normalized();s.hand[i].rotation_euler=(f.to_track_quat('-Z','Y')@Euler((0,0,math.radians(rl[i]))).to_quaternion()@Euler((math.radians(tl[i]),0,0)).to_quaternion()).to_euler()
            for k_,o_ in s.mains[i].items():o_.hide_render=k_!=mn[i]
        for i,l in enumerate(s.leg):l.rotation_euler=(0 if walk is None else math.sin(walk+i*math.pi)*.55,0,0)

# ---------- décor ----------
WOOD=mat('9A6238',.5);WOOD2=mat('6E4326',.55);WALL=mat('2C5A4B',.9);CRE=mat('F3E6D0',.9);MET=mat('C9CCD0',.22,0,0,1);LAMP=mat('FFD9A0',.4,0,9)
box(14,14,.1,mat('B98A5E',.6),loc=(0,0,-.05),bev=0)
for i in range(15):box(.012,14,.004,mat('8F6540',.8),loc=(-7+i,0,.001),bev=0)
box(9,.1,5,WALL,loc=(0,2.0,2.5),bev=0);box(12,.1,5,CRE,loc=(0,-6.2,2.5),bev=0);box(.1,9,5,CRE,loc=(-4.4,-2,2.5),bev=0);box(.1,9,5,CRE,loc=(4.4,-2,2.5),bev=0)
box(9,.05,.9,WOOD2,loc=(0,-6.12,.45),bev=.01)
cpt=box(3.4,.50,.92,mat('274E41',.7),loc=(0,0,.46));box(3.6,.62,.07,WOOD,loc=(0,0,.95),bev=.025)
for i in range(9):box(.035,.03,.78,mat('1F3D33',.7),loc=(-1.6+i*.4,-.255,.46),bev=.01)
# étagères
CUP=[mat(c,.35) for c in('F3EDE4','D99A2B','C8432F','7FB5A0')]
for z in(1.55,2.08):
    box(2.6,.24,.045,WOOD,loc=(.0,1.83,z),bev=.01)
    for i in range(11):
        if z<2 and abs(-1.15+i*.23)<.2:continue
        random.choice([0,1]);cyl(.05,.066,.12,CUP[(i*7+int(z*3))%4],loc=(-1.15+i*.23,1.82,z+.085))
plane(1.15,.72,mat('FFFFFF',.8,0,.25,0,'tex/menu.png'),loc=(-.0,1.93,2.62))
# machine à café
mc=empty(None,(1.05,1.35,.98));box(1.0,1.0,.98,WOOD2,mc,(0,.1,-.49));box(.72,.42,.42,mat('C8432F',.25),mc,(0,0,.27),.05);box(.76,.46,.05,MET,mc,(0,0,.50));box(.6,.3,.03,MET,mc,(0,-.2,.03))
for x in(-.16,.16):cyl(.045,.045,.07,MET,mc,(x,-.24,.25));cyl(.045,.055,.09,CUP[0],mc,(x,-.24,.09))
for x in(-.2,0,.2):cyl(.045,.055,.1,CUP[0],mc,(x,0,.575))
sph(.035,mat('F6E7C8',.2,0,2),mc,(.27,-.21,.42),(1,.4,1))
# lampes
lam=[]
for x,y in((-1.0,-.1),(1.0,-.1),(-1.7,-3),(1.7,-3)):
    cyl(.012,.012,2,mat('222222'),loc=(x,y,3.45),bev=0);cyl(.24,.07,.2,mat('D99A2B',.4),loc=(x,y,2.42));sph(.085,LAMP,loc=(x,y,2.33))
# fenêtre + porte côté client
SKY=mat('CFE6F5',.5,0,1.7)
for x in(-2.35,):
    box(1.9,.06,1.9,SKY,loc=(x,-6.1,1.95),bev=0)
    for a in(-.98,0,.98):box(.09,.1,2.0,WOOD2,loc=(x+a,-6.05,1.95))
    for b in(.95,2.95):box(2.06,.1,.09,WOOD2,loc=(x,-6.05,b))
box(1.25,.06,2.5,WOOD2,loc=(1.6,-6.1,1.25));box(.9,.08,1.5,SKY,loc=(1.6,-6.08,1.55));sph(.05,mat('D99A2B',.2,0,0,1),loc=(1.12,-6.0,1.1))
def plante(x,y,s=1):
    cyl(.15*s,.2*s,.32*s,mat('C9714A',.8),loc=(x,y,.16*s))
    for i in range(16):
        a=i*2.4;l=sph(.17*s,mat(random.choice(['3E7D53','4F9163','2F6843']),.6),None,(x+.17*s*math.cos(a),y+.17*s*math.sin(a),.55*s+i*.035*s),(.4,.13,1.2),16,10);l.rotation_euler=(.7*math.sin(a),-.7*math.cos(a)*-1,a)
plante(3.4,-5.2,1.5);plante(-3.7,-3.4,1.4);plante(-2.05,1.3,1.6)
def table(x,y):
    cyl(.42,.42,.04,WOOD,loc=(x,y,.72));cyl(.03,.03,.7,mat('2A2320'),loc=(x,y,.36));cyl(.2,.22,.03,mat('2A2320'),loc=(x,y,.02));cyl(.045,.06,.1,CUP[0],loc=(x+.1,y,.79))
table(-2.6,-4.2);table(2.75,-3.5)
# cloche à gâteaux
gl=bpy.data.materials.new('g');gl.use_nodes=True;q=gl.node_tree.nodes['Principled BSDF'].inputs;q['Transmission Weight'].default_value=1;q['Roughness'].default_value=.02;q['IOR'].default_value=1.1
gat=empty(None,(.98,.0,.985));cyl(.2,.2,.03,mat('F3EDE4',.4),gat,(0,0,.03))
for i,(a,b) in enumerate(((-.07,.02),(.08,.03),(0,-.08))):cyl(.05,.065,.07,mat('8A5A34',.8),gat,(a,b,.08));sph(.068,mat(['E9A9A0','F3E6D0','6E4326'][i],.6),gat,(a,b,.125),(1,1,.7));sph(.018,mat('C8432F',.3),gat,(a,b,.18))
# panneau QR
sig=empty();sg=empty(sig);sg.rotation_euler=(-.16,0,0);box(.36,.025,.48,mat('1F3D33',.4),sg,(0,0,.245),.012);plane(.34,.4533,mat('FFFFFF',.6,0,.12,0,'tex/qr.png'),sg,(0,-.0145,.245));box(.38,.12,.03,WOOD,sig,(0,.02,.015))
# téléphone
tel=empty();box(.40,.032,.80,mat('1B1B1E',.25),tel,(0,0,0),.03)
TX={k:plane(.37,.74,mat('FFFFFF',.35,0,.55,0,f'tex/tel{k}.png'),tel,(0,-.0168,0)) for k in('10','7','7g')}
cyl(.03,.03,.012,mat('333333'),tel,(.12,.018,.32)).rotation_euler=(math.pi/2,0,0)
def px(x,y):return ((x/720-.5)*.37,(.5-y/1440)*.74)
P10=[px(360+(i%5-2)*116,620+(i//5)*140) for i in range(10)];P7=[px(360+(i-1.5)*146,640) for i in range(4)]+[px(360+(i-5)*146,800) for i in range(4,7)]
anx=[];tam=[]
for i in range(10):
    e=empty(tel);me=bpy.data.meshes.new('an');b_=bmesh.new();n_=36
    for R_,Y_ in((.0262,-.001),(.0262,-.0035),(.0215,-.0035),(.0215,-.001)):
        for j in range(n_):b_.verts.new((R_*math.cos(2*math.pi*j/n_),Y_,R_*math.sin(2*math.pi*j/n_)))
    b_.verts.ensure_lookup_table()
    for q_ in range(4):
        for j in range(n_):b_.faces.new((b_.verts[q_*n_+j],b_.verts[q_*n_+(j+1)%n_],b_.verts[(q_+1)%4*n_+(j+1)%n_],b_.verts[(q_+1)%4*n_+j]))
    b_.to_mesh(me);b_.free();obj(me,mat('8FB5A4',.4,0,.25),e);anx.append(e)
for i in range(7):
    e=empty(tel);gold=i==6;q_=1.25
    c=cyl(.0265*q_,.0265*q_,.012,mat('F2B73A' if gold else 'F6E7C8',.3,0,.25 if gold else .1),e,bev=.004);c.rotation_euler=(math.pi/2,0,0)
    t=tube(.0042,mat('1F3D33',.5),e);settube(t,[(-.014,-.0085,.001),(-.004,-.0085,-.011),(.016,-.0085,.013)])
    for h_ in t.data.splines[0].bezier_points:h_.handle_left_type=h_.handle_right_type='VECTOR'
    tam.append(e)
# cartes en papier de Paco
PAP=mat('FFFFFF',.75,0,.05,0,'tex/papel.png');PV=mat('F6EBD6',.8);car=[]
for i in range(9):e=empty();box(.255,.004,.165,PV,e,(0,0,0),.001);plane(.255,.165,PAP,e,(0,-.0026,0));car.append(e)
# petites pièces-tampons dorées qui jaillissent avec Sello
eto=[]
for i in range(26):
    e=empty();c=cyl(.030,.030,.010,mat('F2B73A' if i%3 else 'FBF8F3',.3,0,.6 if i%3 else .3),e,bev=.003);c.rotation_euler=(math.pi/2,0,0);eto.append(e)
# le bocata
boc=empty();PN=mat('D8964A',.55);PM=mat('F3DDB0',.8);LE=mat('6FA844',.6);TO=mat('D9402E',.35);TR=mat('F1C24A',.55)
sph(.1,PN,boc,(0,0,.032),(1.75,.72,.62),32,20,lambda q:q.z>.12);sph(.1,PN,boc,(0,0,.066),(1.75,.72,.78),32,20,lambda q:q.z<-.02)
box(.31,.128,.012,PM,boc,(0,0,.040),.006);box(.30,.142,.026,TR,boc,(0,-.004,.056),.012)
for i in range(5):c=cyl(.030,.030,.012,TO,boc,(-.112+i*.056,-.052,.073),bev=.004)
for i in range(9):l=sph(.034,LE,boc,(-.128+i*.032,-.064+.007*(i%2),.046),(1.05,.45,.28),14,8);l.rotation_euler=(.5,0,i)
for i in(-1,0,1):l=tube(.0055,PM,boc);settube(l,[(i*.075-.018,-.045,.1255-abs(i)*.012),(i*.075,0,.1455-abs(i)*.013),(i*.075+.018,.045,.1255-abs(i)*.012)],[.4,1.2,.4])
sv=lathe([(.03,-.030),(.19,-.020),(.205,-.004),(.19,.002),(.03,-.004)],mat('F3EDE4',.4),boc,(0,0,-.012),sy=.62)
# tasse offerte + vapeur
tas=empty();cyl(.062,.085,.13,mat('F3EDE4',.35),tas,(0,0,.075));cyl(.077,.077,.006,mat('5A3218',.3),tas,(0,0,.136),bev=0);cyl(.12,.13,.018,mat('F3EDE4',.35),tas,(0,0,.005));t=tube(.014,mat('F3EDE4',.35),tas,5);settube(t,[(.075,0,.11),(.12,0,.11),(.13,0,.075),(.11,0,.045),(.07,0,.04)])
hea=empty(tas,(0,-.082,.08));
for x in(-1,1):sph(.016,mat('C8432F',.4),hea,(x*.0105,0,.006),(1,.4,1))
q=cyl(.0235,.001,.03,mat('C8432F',.4),hea,(0,0,-.0125),bev=0);q.rotation_euler=(math.pi,0,0);q.scale=(1,.35,1)
vm=bpy.data.materials.new('v');vm.use_nodes=True;q=vm.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(1,1,1,1);q['Alpha'].default_value=.16;q['Emission Color'].default_value=(1,1,1,1);q['Emission Strength'].default_value=.4
vap=[tube(.007,vm,tas,5) for _ in range(3)]
# sac + papiers
sac=empty();box(.34,.17,.25,mat('B5482F',.6),sac,(0,0,0),.05);box(.35,.05,.13,mat('9A3A24',.6),sac,(0,-.075,.06),.02);sph(.02,mat('D99A2B',.2,0,0,1),sac,(0,-.105,.01))
pap=[]
def _o():e=empty();pap.append(e);return e
_e=_o();cyl(.020,.020,.05,mat('D99A2B',.25,0,0,1),_e,(0,0,-.02),bev=.004);cyl(.016,.016,.03,mat('C8432F',.4),_e,(0,0,.018),bev=.006)            # rouge à lèvres
_e=_o();_t=tube(.0055,mat('C9CCD0',.22,0,0,1),_e,5);settube(_t,[(.028*math.cos(a),0,.028*math.sin(a)+.02) for a in(0,1.6,3.14,4.7,6.27)]);box(.012,.006,.075,mat('D99A2B',.25,0,0,1),_e,(0,0,-.045),.002);box(.022,.006,.010,mat('D99A2B',.25,0,0,1),_e,(.012,0,-.075),.002);box(.018,.006,.010,mat('D99A2B',.25,0,0,1),_e,(.010,0,-.055),.002)   # clé
for _ in range(2):_e=_o();q=cyl(.030,.030,.009,mat('E8B53A',.2,0,0,1),_e,(0,0,0),bev=.003);q.rotation_euler=(math.pi/2,0,0)   # pièces
_e=_o();box(.10,.035,.062,mat('5FA8C9',.55),_e,(0,0,0),.012);box(.055,.037,.022,mat('FFFFFF',.7),_e,(0,0,.006),.004)   # mouchoirs
conf=[box(.03,.004,.02,mat(c,.5),bev=0) for c in ['D99A2B','C8432F','7FB5A0','F6E7C8','2F7A5B']*14]
# personnages
SE=Perso('8A5636','3FAE86','17110F','gorra',bas='2B3A55',iris='3E2415',taille=1.0)
PA=Perso('E3A982','F3EDE4','3A302B','corto',tablier='1F3D33',moustache='3A302B',bas='2B2B33')
LU=Perso('B97850','E9B23C','2B1711','rizos',cils=True,bas='3E5C86',taille=.97,iris='3E2415')
Q1=Perso('F0C3A2','6C86A8','7A5230','gorro',taille=1.05,bas='4A4038',lunettes=False)
Q2=Perso('8A5636','A65D7B','17110F','liso',cils=True,taille=.95,bas='2D3340')
# lumières
def area(loc,to,e,size,col=(1,1,1)):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.size=size;d.color=col;o=bpy.data.objects.new('a',d);COL.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
KEY=area((-2,-2,3),(0,0,1.4),100,1.6,(1,.86,.70));RIM=area((2,2,3),(0,0,1.4),80,1,(1,.8,.6));FIL=area((2,-2,2),(0,0,1.3),30,2.5,(.75,.87,1))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.72,.70,1);BG=w.node_tree.nodes['Background'].inputs[1]
cd=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',cd);COL.objects.link(CAM);S.camera=CAM;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.dof.use_dof=True
def cam(p,to,f,roll=0,fs=2.2,foc=None):
    CAM.location=p;d=V(to)-V(p);CAM.rotation_euler=(d.to_track_quat('-Z','Y')@Euler((0,0,roll)).to_quaternion()).to_euler();cd.lens=f;cd.dof.focus_distance=(V(foc or to)-V(p)).length;cd.dof.aperture_fstop=fs
def light(face,cote,k=1,rim=1,bg=.38):
    """face = où est le visage, cote = +1 caméra côté cuisine, -1 caméra côté salle"""
    f=V(face);
    for o,l,e in((KEY,(-1.3,cote*1.5,1.3),46*k),(RIM,(1.2,-cote*1.1,1.5),42*rim),(FIL,(1.6,cote*1.8,.2),14*k)):
        o.location=f+V(l);o.rotation_euler=(-V(l)).to_track_quat('-Z','Y').to_euler();o.data.energy=e
    BG.default_value=bg
ECR=area((0,0,0),(0,0,1),0,.25,(1,.78,.42))
for m in bpy.data.materials:
    if m not in(LAMP,SKY):m.cycles.emission_sampling='NONE'
exec(open('jeu.py').read())
def fusion():
    fixe=set(conf+list(TX.values()));
    for P in(PA,LU,Q1,Q2,SE):fixe|={P.mo,P.te,P.to,*P.br2,*P.ep,*P.mains[0].values(),*P.mains[1].values()}
    g={}
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in list(COL.objects):
        if o.type=='MESH' and not o.children and o not in fixe:g.setdefault(o.parent,[]).append(o)
    for p,l in g.items():
        if len(l)<2:continue
        ms=[];b=bmesh.new();uv=b.loops.layers.uv.new('UVMap')
        for o in l:
            ev=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev);me.transform(o.matrix_basis);mt=o.data.materials[0]
            if mt not in ms:ms.append(mt)
            if not me.uv_layers:me.uv_layers.new(name='UVMap')
            else:me.uv_layers[0].name='UVMap'
            n=len(b.faces);b.from_mesh(me);b.faces.ensure_lookup_table()
            for f in b.faces[n:]:f.material_index=ms.index(mt)
        me=bpy.data.meshes.new('j');b.to_mesh(me);b.free()
        for m in ms:me.materials.append(m)
        n=bpy.data.objects.new('j',me);COL.objects.link(n);n.parent=p
        for o in l:bpy.data.objects.remove(o)
fusion();print('objets',len(COL.objects))
c=S.cycles;S.render.engine='CYCLES';c.samples=int(os.environ.get('SPP',4));c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1;c.transmission_bounces=2;c.transparent_max_bounces=6;c.caustics_reflective=c.caustics_refractive=False;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.seed=3;S.render.threads_mode='FIXED' if os.environ.get('TH') else 'AUTO';S.render.threads=int(os.environ.get('TH',4));S.render.use_persistent_data=True
R=S.render;R.resolution_x=int(os.environ.get('LX',540));R.resolution_y=R.resolution_x*16//9;R.image_settings.file_format='JPEG';R.image_settings.quality=95
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.7
a=sys.argv[1:]
if a[0]=='prof':
    R.resolution_x=540;R.resolution_y=960
    def go(n,t=5.7):
        ts=[]
        for q in(t,t+1/24):
            t0=time.time();jouer(q);t1=time.time();R.filepath=os.path.abspath(f'prof_{n}.jpg');bpy.ops.render.render(write_still=True);ts.append((round(t1-t0,2),round(time.time()-t1,2)))
        print('PROF',n,ts,flush=True)
    c.samples=8;go('base8')
    for m in _m.values():m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=0
    go('sansSSS')
    c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1;c.transmission_bounces=2;go('reb1')
    c.samples=4;go('spp4')
    c.use_denoising=False;go('sansdenoise');sys.exit()
if a[0]=='essai':
    for t in a[1].split(','):
        t0=time.time();jouer(float(t));R.filepath=os.path.abspath(f'essai_{t}.jpg');bpy.ops.render.render(write_still=True);print('IMG',t,round(time.time()-t0,1),flush=True)
elif a[0]=='anim':
    k,n=int(a[1]),int(a[2])
    for i in range(k,int(FIN*4),n):jouer(i/4+.02);R.filepath=os.path.abspath(f'anim/{i:04d}.jpg');bpy.ops.render.render(write_still=True)
elif a[0]=='bouches':      # quelles images déjà faites avaient la peau dans la bouche ?
    import glob
    D_=[]
    for f_ in sorted(glob.glob('img/*.jpg')):
        i=int(f_[4:8]);jouer(i/FPS)
        for n_,g_ in(('SE',SE),('PA',PA),('LU',LU),('Q1',Q1),('Q2',Q2)):
            if not g_.r.hide_render and g_.creux>-.0004:D_.append((i,n_,round(g_.creux,4)))
    json.dump(D_,open('bouches.json','w'));print('BOUCHES',len({d[0] for d in D_}),'images sur',len(glob.glob('img/*.jpg')),sorted({d[1] for d in D_}),flush=True)
else:   # video K N : images K, K+N, ...
    k,n=int(a[1]),int(a[2])
    for i in range(k,int(FIN*FPS),n):
        p=os.path.abspath(f'img/{i:04d}.jpg')
        if os.path.exists(p):continue
        jouer(i/FPS);R.filepath=p;bpy.ops.render.render(write_still=True)
