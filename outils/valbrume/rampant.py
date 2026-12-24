# ---------- LE RAMPANT : même corps que la mère du film, mais 9 mètres de haut, carapace usée, boue, mousse, poils, filaments ----------
sys.path.insert(0,'/root/travail/monstres/film')
import bete_anim
COLONNE=np.array([(3.6,11.5,.16),(2.6,9.2,.18),(1.2,7.0,.20),(-.5,5.0,.24),(-1.1,3.5,.28),(-.55,2.45,.34),(.28,1.95,.60),(.46,1.80,1.15),(.34,1.55,1.72),(.05,1.00,2.02)])
SOLB=lambda p:float(macro(np.array([p[0]*KB]),np.array([p[1]*KB]))[0])/KB
def spline(P,n=200):
    t=np.linspace(0,len(P)-1.001,n);i=t.astype(int);u=(t-i)[:,None];g=lambda k:P[np.clip(i+k,0,len(P)-1)];return .5*((2*g(0))+(-g(-1)+g(1))*u+(2*g(-1)-5*g(0)+4*g(1)-g(2))*u*u+(-g(-1)+3*g(0)-3*g(1)+g(2))*u**3)
EPINE=spline(COLONNE)[:,:2]*KB
def libre(x,y,r):return np.hypot(EPINE[:,0]-x,EPINE[:,1]-y).min()>1.75+r
def carapace(n,sombre,clair,bord,rug,mousse_=1.,boue_=1.,manteau=.3,plis=0.,sss=0.,veine=0.):
    m,t,pb=nm('r_'+n);ob=nd(t,'TexCoord').outputs['Object'];mp=nd(t,'Mapping');mp.inputs['Scale'].default_value=(KB,)*3;lk(t,ob,mp.inputs[0]);c=mp.outputs[0];k=attr(t,'k');G=nd(t,'NewGeometry');no=nd(t,'SeparateXYZ');lk(t,G.outputs['Normal'],no.inputs[0]);po=nd(t,'SeparateXYZ');lk(t,G.outputs['Position'],po.inputs[0]);pt=G.outputs['Pointiness']
    g1=noise_(t,c,.9,8,.62,.5);g2=noise_(t,c,7.,8,.66,.3);g3=noise_(t,c,48.,6,.65)
    col=mix_(t,rng_(t,g1,.33,.68,0,1),sombre,clair);col=mix_(t,math_(t,'MULTIPLY',rng_(t,k,.10,1.05,0,1),rng_(t,g2,.28,.62,.35,1.)),col,bord);col=mix_(t,rng_(t,g2,.40,.70,0,.55),col,tuple(v*.35 for v in sombre))
    if veine:e_=vor(t,mix_(t,.10,c,noise_(t,c,2.2,4,.6)),2.6,'DISTANCE_TO_EDGE');ve=rng_(t,e_,.0,.035,1,0);col=mix_(t,math_(t,'MULTIPLY',ve,veine),col,tuple(v*.30 for v in sombre))
    # rayures : bruit étiré, dans deux sens
    ry=[]
    for sc,ro in(((2.2,34.,2.2),(.2,.3,.5)),((30.,2.6,2.6),(.1,.6,-.4))):
        q=nd(t,'Mapping');q.inputs['Scale'].default_value=sc;q.inputs['Rotation'].default_value=ro;lk(t,c,q.inputs[0]);ry.append(rng_(t,noise_(t,q.outputs[0],1.,3,.5,.15),.655,.70,0,1))
    ra=math_(t,'MULTIPLY',math_(t,'MAXIMUM',*ry),rng_(t,g1,.42,.60,0,1));col=mix_(t,math_(t,'MULTIPLY',ra,.55),col,tuple(min(1,v*1.7+.035) for v in clair))
    us=rng_(t,pt,.505,.56,0,1);cr=rng_(t,pt,.495,.44,0,1);col=mix_(t,math_(t,'MULTIPLY',us,rng_(t,g2,.3,.6,.1,.75)),col,tuple(min(1,v*1.5+.02) for v in clair))
    sa=math_(t,'MAXIMUM',math_(t,'MULTIPLY',cr,.9),math_(t,'MULTIPLY',rng_(t,po.outputs[2],.25,3.6,1.,.22),rng_(t,noise_(t,c,2.6,8,.68,.7),.40,.60,0,1)));sa=math_(t,'MULTIPLY',sa,boue_);col=mix_(t,sa,col,mix_(t,g3,(.022,.016,.010),(.085,.062,.040)))
    mo=math_(t,'MULTIPLY',math_(t,'MULTIPLY',rng_(t,no.outputs[2],.05,.75,0,1),rng_(t,noise_(t,c,1.7,7,.66,.6),.47,.60,0,1)),mousse_);mo=math_(t,'MULTIPLY',mo,rng_(t,g3,.22,.5,.3,1.));col=mix_(t,mo,col,mix_(t,g3,(.014,.020,.005),(.080,.092,.026)));lk(t,col,pb.inputs['Base Color'])
    r_=rng_(t,g2,.3,.72,rug[0],rug[1]);r_=mix_(t,ra,r_,(.75,.75,.75));r_=mix_(t,sa,r_,(.58,.58,.58));r_=mix_(t,mo,r_,(.96,.96,.96));lk(t,r_,pb.inputs['Roughness']);pro=math_(t,'SUBTRACT',1.,math_(t,'MAXIMUM',sa,mo));lk(t,math_(t,'MULTIPLY',pro,manteau),pb.inputs['Coat Weight']);pb.inputs['Coat Roughness'].default_value=.16;pb.inputs['Specular IOR Level'].default_value=.5
    if sss:pb.inputs['Subsurface Weight'].default_value=sss;pb.inputs['Subsurface Radius'].default_value=(.05,.02,.010)
    b_=bump_(t,noise_(t,c,2.4,10,.70,.8),.85,.055);b_=bump_(t,vor(t,c,13.),.45,.014,b_);b_=bump_(t,g3,.5,.005,b_);b_=bump_(t,math_(t,'SUBTRACT',1.,ra),.7,.006,b_)
    if plis:q=nd(t,'Mapping');q.inputs['Scale'].default_value=(1.2,1.2,6.);lk(t,c,q.inputs[0]);b_=bump_(t,noise_(t,q.outputs[0],1.5,7,.68,1.1),plis,.05,b_)
    if veine:b_=bump_(t,ve,-.6,.012,b_)
    b_=bump_(t,math_(t,'MAXIMUM',sa,mo),.7,.02,b_);lk(t,b_,pb.inputs['Normal']);MAT[n]=m;return m,t,pb,c
carapace('plaque',(.0085,.0060,.0048),(.040,.024,.0155),(.135,.062,.024),(.24,.62),1.15,1.,.35)
carapace('patte',(.030,.0185,.0115),(.150,.098,.058),(.016,.0105,.0075),(.28,.60),.55,1.05,.22,0.,.05)
carapace('griffe',(.0060,.0045,.0038),(.030,.019,.013),(.090,.050,.024),(.16,.42),.25,.8,.55)
carapace('ventre',(.034,.0205,.014),(.120,.078,.054),(.034,.018,.012),(.34,.70),.25,.9,.16,.95,.10,.75)
carapace('peau',(.040,.021,.015),(.135,.076,.053),(.05,.026,.018),(.26,.55),.1,.7,.45,.8,.22,.5)
carapace('chair',(.016,.0038,.0034),(.062,.017,.013),(.026,.007,.005),(.12,.36),0.,.60,.65,.6,.20,.7)     # chair sombre et mouillée (avant : aplats rouges)
def oeil_r():
    m,t,pb=nm('r_oeil');c=nd(t,'TexCoord').outputs['Object'];fa=nd(t,'LayerWeight');fa.inputs[0].default_value=.5;f=math_(t,'SUBTRACT',1.,fa.outputs['Facing']);pb.inputs['Base Color'].default_value=(.0025,.0040,.0025,1);pb.inputs['Roughness'].default_value=.07;pb.inputs['Coat Weight'].default_value=1.;pb.inputs['Coat Roughness'].default_value=.015
    v=noise_(t,c,70,5,.65,1.2);e_=math_(t,'MULTIPLY',math_(t,'POWER',rng_(t,f,.66,1.,0,1),1.9),rng_(t,v,.30,.66,.45,1.));lk(t,mix_(t,rng_(t,f,.80,1.,0,1),(.010,.17,.060),(.26,.86,.34)),pb.inputs['Emission Color']);lk(t,math_(t,'MULTIPLY',e_,float(E('YEUX',1.0))),pb.inputs['Emission Strength']);lk(t,bump_(t,vor(t,c,260),.10,.0006),pb.inputs['Normal']);MAT['oeil']=m
oeil_r();q=next(n for n in MAT['poil'].node_tree.nodes if n.type=='BSDF_PRINCIPLED');q.inputs['Base Color'].default_value=(.020,.012,.007,1)
def aplat(o):
    me=o.data;co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);nn=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('normal',nn);return co.reshape(-1,3),nn.reshape(-1,3)
def brins(nom,A,DIR,L,r0,mat,seg=5,cote=3,courbe=0.,tombe=0.,g=0):
    """petits tubes effilés : A départ, DIR direction, L longueur (mètres, repère du monde)"""
    r=np.random.default_rng(g);n=len(A);s=np.linspace(0,1,seg+1);q=np.cross(DIR,[.31,.17,.93]);q/=np.linalg.norm(q,axis=1)[:,None]+1e-9;w=np.cross(DIR,q);al=r.uniform(0,6.28,n);lat=q*np.cos(al)[:,None]+w*np.sin(al)[:,None];P=A[:,None]+DIR[:,None]*(L[:,None]*s)[...,None]+lat[:,None]*(courbe*L[:,None]*s**2)[...,None]+np.array([0,0,-1.])*(tombe*L[:,None]*s**2)[...,None]
    an=np.linspace(0,2*np.pi,cote,endpoint=False);rr=(r0*(np.ones(n) if np.isscalar(r0) else 1))[:,None]*(1-.92*s**1.2);V=P[:,:,None]+rr[...,None,None]*(q[:,None,None]*np.cos(an)[None,None,:,None]+w[:,None,None]*np.sin(an)[None,None,:,None]);i=np.arange(seg)[:,None];j=np.arange(cote)[None];a=i*cote+j;b=i*cote+(j+1)%cote;f=np.stack([a,b,b+cote,a+cote],-1).reshape(-1,4);F=(f[None]+np.arange(n)[:,None,None]*(seg+1)*cote).reshape(-1,4);return maille(nom,V.reshape(-1,3),F,mat)
def rampant():
    C=COLONNE.copy()
    for i in range(6):C[i,2]+=SOLB(C[i])
    par=dict(T=1.3,C=C,F=(-.13,-1,float(E('REG','-.70'))),op=float(E('GUE',.80)),ma=.10,ouvre=1.,ant=.05,roulis=.09,sol=SOLB);G,inf=bete_anim.bete(par);BO={}
    for n,b in G.items():
        V_=np.concatenate(b['v']).astype(np.float32);Fq=np.concatenate(b['f']);K_=np.concatenate(b['k']);tri=Fq[:,2]==Fq[:,3];fl=[q[:3] if z else q for q,z in zip(Fq.tolist(),tri)];me=bpy.data.meshes.new(n);me.from_pydata(V_.tolist(),[],fl);me.attributes.new('k','FLOAT','POINT').data.foreach_set('value',K_.astype(np.float32));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[n!='poil']*len(me.polygons));o=bpy.data.objects.new('B_'+n,me);COL.objects.link(o);me.materials.append(MAT[n]);o.scale=(KB,)*3;BO[n]=o
        if n in('plaque','ventre','patte','peau','griffe'):
            q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=int(E('SUB',2 if n in('plaque','ventre') else 1))
            for ta,fo in((.16,.020 if n in('plaque','ventre') else .006),(.045,.0055 if n!='patte' else .0025)):x_=bpy.data.textures.new(f'{n}{ta}','CLOUDS');x_.noise_scale=ta;x_.noise_depth=4;d=o.modifiers.new('d','DISPLACE');d.texture=x_;d.texture_coords='LOCAL';d.strength=fo;d.mid_level=.5
        print('  ',n,len(V_),end='')
    print();bpy.context.view_layer.update()
    # poils raides sur les pattes, filaments (racines, soie, mousse) qui pendent
    r=np.random.default_rng(5);co,no=aplat(BO['patte']);co=co*KB;k=r.choice(len(co),int(E('NPO',5200)));d=no[k]+r.normal(0,.35,(len(k),3))+np.array([0,0,-.25]);d/=np.linalg.norm(d,axis=1)[:,None];brins('poils',co[k],d,r.uniform(.05,.20,len(k)),.0024,MAT['poil'],4,3,.25,.12,1)
    m,t,pb=nm('filament');c=nd(t,'NewGeometry').outputs['Position'];lk(t,mix_(t,rng_(t,noise_(t,c,9,5,.6),.4,.6,0,1),(.012,.009,.006),(.055,.050,.022)),pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.5;pb.inputs['Coat Weight'].default_value=.3
    AA=[];LL=[]
    for n,nb,l0,l1 in(('patte',150,.25,1.7),('griffe',26,.25,1.1),('ventre',46,.2,.9),('peau',16,.2,.7)):
        co,no=aplat(BO[n]);co=co*KB;ok=np.where((no[:,2]<-.25)&(co[:,2]>1.9)&(co[:,1]<14))[0]
        if len(ok):k=r.choice(ok,nb);AA.append(co[k]-no[k]*.01);LL.append(r.uniform(0,1,nb)**1.7*(l1-l0)+l0)
    A=np.concatenate(AA);L=np.concatenate(LL);L=np.minimum(L,A[:,2]-.5);n=len(A);DIR=np.tile([0,0,-1.],(n,1))+r.normal(0,.035,(n,3));DIR/=np.linalg.norm(DIR,axis=1)[:,None];brins('filaments',A,DIR,L,r.uniform(.004,.013,n),m,9,5,.05,0,2)
    kk=r.choice(n,70);brins('filaments2',A[kk]+DIR[kk]*(L[kk]*r.uniform(.1,.7,70))[:,None],(lambda q:q/np.linalg.norm(q,axis=1)[:,None])(DIR[kk]+r.normal(0,.5,(70,3))),r.uniform(.08,.35,70),.004,m,5,3,.3,.4,3)
    dire('rampant',{k:np.round(np.asarray(v,float)*(KB if k=='H' else 1),2).tolist() for k,v in inf.items() if k!='L'});return BO,{k:np.asarray(inf[k],float)*(KB if k=='H' else 1) for k in('H','F','Uh','Sd')}
