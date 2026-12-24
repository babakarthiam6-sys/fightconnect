# ---------- les arbres : vrais sapins scannés (Poly Haven, CC0) + vieux troncs géants + branches, racines, fougères ----------
def bibli(f,N):
    with bpy.data.libraries.load(f,link=False) as (a,b):b.objects=[n for n in a.objects if n in N]
    r=[]
    for n in N:
        o=bpy.data.objects[n];me=o.data;r.append((me,max(o.dimensions) if 0 else float(np.ptp(np.array([v for c in o.bound_box for v in c]).reshape(-1,3),0).max()),n))
    for n in N:bpy.data.objects.remove(bpy.data.objects[n])
    return r
RD='/root/travail/untrusted/scans/t/'
DE=None
def tronc_vieux(x,y,r,i_,ht=26,pen=(0,0),nh=520,na=150):
    """vieux tronc : écorce en relief, bosses, racines qui s'étalent, mousse en bas (attribut)"""
    global DE,MTR
    if DE is None:
        DE=[sol.PR['pin'],sol.PR['saule']];MTR=[mecorce('pine_bark',(1.,1.)),mecorce('bark_willow',(1.,1.))]
    h_=np.concatenate([np.linspace(-.5,3.,int(nh*.42),endpoint=False),np.linspace(3.,ht,nh-int(nh*.42))]);a_=np.linspace(0,2*np.pi,na+1);D_=DE[i_];H_,W_=D_.shape;kx=max(1,round(2*np.pi*r/1.15));tu=2*np.pi*r/kx;u_=(a_/(2*np.pi)*kx);v_=h_/tu
    d_=D_[(((-v_)%1)*H_).astype(int)%H_][:,((u_%1)*W_).astype(int)%W_]-.5;ph=rs.uniform(0,6.28,6);nr=int(rs.integers(4,7))
    A_,HH=np.meshgrid(a_,h_);rac=np.maximum(0,np.cos(A_*nr/1.+ph[2]+.5*np.sin(A_*2+ph[3])))**2.2;rr=r*(1-.017*HH)*(1+.06*np.sin(A_*2+ph[0]+HH*.12)+.045*np.sin(A_*3-HH*.35+ph[4])+.035*np.sin(HH*1.1+ph[1]))+d_*min(.16*r,.075);rr=rr+r*np.exp(-np.maximum(HH,0)/.42)*(.16+1.25*rac)+r*.22*np.exp(-np.maximum(HH,0)/1.6)*rac
    cx=x+pen[0]*h_+.10*np.sin(h_*.35+ph[3]);cy=y+pen[1]*h_+.10*np.sin(h_*.31+ph[5]);z0=float(macro(np.array([x]),np.array([y]))[0]);P=np.stack([cx[:,None]+rr*np.cos(A_),cy[:,None]+rr*np.sin(A_),HH+z0],-1);sl=macro(P[...,0].copy(),P[...,1].copy());P[...,2]=np.where(HH<1.2,P[...,2]*(HH.clip(0,1.2)/1.2)+(sl+HH*.9)*(1-HH.clip(0,1.2)/1.2),P[...,2]);n_=na+1;i=np.arange(len(h_)-1)[:,None];j=np.arange(na)[None];q=i*n_+j;F=np.stack([q,q+1,q+n_+1,q+n_],-1).reshape(-1,4);U_,V_=np.meshgrid(u_,v_)
    return maille('tronc',P.reshape(-1,3),F,MTR[i_],np.stack([U_.ravel(),V_.ravel()],1),haut=HH.ravel())
def mecorce(n,ech):
    m,t,pb=nm('ecorce_'+n);uv=nd(t,'TexCoord').outputs['UV'];im=lambda f,nc:(lambda x:(setattr(x,'image',img(RD+f'{n}_{f}.jpg',nc)),lk(t,uv,x.inputs[0]),x.outputs[0])[2])(nd(t,'TexImage'));P=nd(t,'NewGeometry');no=nd(t,'SeparateXYZ');lk(t,P.outputs['Normal'],no.inputs[0]);h=attr(t,'haut')
    c=mix_(t,1.,im('Diffuse',0),(.50,.47,.42),'MULTIPLY');br=noise_(t,P.outputs['Position'],1.6,7,.65,.4);fi=noise_(t,P.outputs['Position'],26,5,.7);mo=math_(t,'MULTIPLY',rng_(t,br,.44,.62,0,1),math_(t,'MULTIPLY',rng_(t,h,.2,6.5,1.,.10),rng_(t,no.outputs[1],-.6,.8,.25,1.)));mo=math_(t,'MULTIPLY',mo,rng_(t,fi,.25,.55,.35,1.))
    c=mix_(t,mo,c,mix_(t,rng_(t,fi,.35,.7,0,1),(.020,.028,.008),(.075,.090,.024)));lk(t,c,pb.inputs['Base Color']);lk(t,mix_(t,mo,math_(t,'MULTIPLY',im('Rough',1),.62),(.95,.95,.95)),pb.inputs['Roughness']);nn=nd(t,'NormalMap');nn.inputs['Strength'].default_value=1.3;lk(t,im('nor_gl',1),nn.inputs['Color']);b_=bump_(t,math_(t,'MULTIPLY',mo,fi),.9,.02,nn.outputs[0]);lk(t,b_,pb.inputs['Normal']);return m
def verdir(noms,c,al=2):
    """aiguilles et feuilles : un peu de lumière passe au travers"""
    for m in bpy.data.materials:
        if any(n in m.name for n in noms) and m.use_nodes and not m.get('vert'):
            t=m.node_tree;pb=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if pb is None:continue
            m['vert']=1
            if pb.inputs['Base Color'].links:s_=pb.inputs['Base Color'].links[0].from_socket;lk(t,mix_(t,1.,s_,c,'MULTIPLY'),pb.inputs['Base Color'])
            pb.inputs['Subsurface Weight'].default_value=0;pb.inputs['Specular IOR Level'].default_value=.3
def foret():
    S1=bibli(D+'sapin19/fir_tree_01_1k.blend',['fir_tree_01_a_LOD1','fir_tree_01_b_LOD1','fir_tree_01_c_LOD1']);S2=bibli(D+'sapin9/fir_sapling_medium_1k.blend',['fir_sapling_medium_a_LOD1','fir_sapling_medium_b_LOD1','fir_sapling_medium_c_LOD1'])
    print('matieres sapin',[(m.name,[n.type for n in m.node_tree.nodes][:12]) for m in S1[0][0].materials],flush=True)
    # vieux géants, choisis à la main autour du sentier
    for x,y,r,i_,pen in[(-4.1,-4.4,.74,0,(.012,.01)),(4.55,-1.6,.86,1,(-.02,.0)),(-5.4,3.9,.95,1,(.02,0)),(6.6,5.8,.90,0,(-.01,0)),(-3.9,12.5,.80,0,(-.01,.01)),(4.4,14.5,.95,1,(.015,0)),(-8.9,10.4,.9,0,(0,0)),(9.8,12.8,.85,0,(0,0)),(-6.9,19.5,.9,1,(.01,0)),(7.4,22.,.9,0,(0,0)),(-1.9,26.,.72,0,(.01,0)),(3.0,31.,.75,1,(0,0)),(-10.6,27.,.9,0,(0,0)),(12.6,27.,.9,1,(0,0))]:libre(x,y,r+.2) and tronc_vieux(x,y,r,i_,54,pen,*((520,150) if y<8 else (260,80)))
    # vrais sapins : de plus en plus serrés vers le fond, avec un couloir où passe le soleil
    k_=0;PL=[(-7.6,.6),(8.2,-.4),(-9.5,-4.8),(9.6,-5.2)]
    for x,y in PL:poser(S1,x,y,ech=rs.uniform(1.15,1.5),i_=k_);k_+=1
    co=lambda y:2.3+.075*(y-8)
    while k_<int(E('NS',74)):
        y=8+72*rs.uniform(0,1)**1.35;x=rs.uniform(-1,1)*(9+.52*y)
        if abs(x-.03*y)<co(y) and rs.uniform()<.80:continue
        if min(math.hypot(x-a,y-b) for a,b in PL)<2.4 or not libre(x,y,.5):continue
        PL.append((x,y));poser(S1,x,y,ech=rs.uniform(1.05,1.75),i_=int(rs.integers(3)),dz=-.1,rx=rs.normal(0,.02),ry=rs.normal(0,.02));k_+=1
    for x,y,e_ in[(-6.6,-2.0,.62),(6.4,-4.2,.55),(-5.9,7.6,.8),(5.2,8.4,.75),(-7.4,14,.9),(7.9,16,.9),(-3.3,18.5,.8),(3.6,20.5,.7),(-6.8,-6.3,.5),(7.1,1.9,.7)]:poser(S2,x,y,ech=e_)
    verdir(('twig','needle'),(.55,.58,.42));assombrir(('fir_tree_01_bark','fir_tree_01_trunk','fir_tree_01_dead','fir_sapling_medium_branches'),(.55,.50,.45))
    # au sol : souches, troncs couchés, racines, rochers, fougères
    TM=lib(D+'tronc_mort/dead_tree_trunk_02_2k.gltf');RA=lib(D+'racines/pine_roots_2k.gltf');R2=lib(R+'m/root_cluster_01/root_cluster_01.gltf');RO=lib(SC('rock_moss_set_01')[0])+lib(SC('rock_moss_set_02')[0]);BO=lib(SC('namaqualand_boulder_02')[0]);SO=lib(SC('tree_stump_01')[0]);BR_=lib(SC('dry_branches_medium_01')[0]);FO=lib(*SC('fern_02'));PA=lib(D+'pachira/pachira_aquatica_01_2k.gltf',(D+'pachira/alpha.png',False));SH=lib(D+'shrub_02/shrub_02_2k.gltf',(D+'shrub_02/alpha.png',True));DB=lib(SC('bark_debris_01')[0])
    o=poser(TM,3.55,1.55,ech=1.25,rz=.55,dz=.10);o=poser(TM,-6.8,9.6,ech=1.6,rz=-.7,dz=.12);poser(SO,-3.35,1.9,ech=1.5,rz=.6,dz=-.03)
    for x,y,e_,z_ in[(-2.75,-3.2,1.05,-.02),(3.1,-4.0,1.0,-.02),(2.65,.6,.9,-.02),(-2.9,.2,.95,-.02),(-3.1,-6.6,.9,-.02)]:poser(RA,x,y,ech=e_,dz=z_)
    for x,y,e_ in[(-4.3,-2.9,.85),(4.2,.6,.9),(-5.0,5.6,1.)]:poser(R2,x,y,ech=e_,dz=-.12)
    for x,y,ta in[(2.35,-6.1,.62),(2.75,-5.55,.40),(-2.45,-1.45,.55),(-2.75,-2.0,.85),(2.55,-1.0,.75),(-2.3,1.5,.7),(2.2,2.0,.6),(-1.95,-6.4,.30),(1.55,-7.3,.22),(3.1,-7.9,.6),(1.95,-.15,.28),(-1.6,-.2,.22)]:poser(RO,x,y,ta,dz=-.05)
    poser(BO,-5.2,-.4,ech=1.5,dz=-.3);poser(BO,5.6,3.6,ech=1.7,dz=-.3)
    for x,y,e_ in[(2.2,-3.9,.9),(-2.4,-5.3,.8),(1.9,1.3,1.),(-2.3,3.5,1.1),(3.9,-6.0,.9)]:poser(BR_,x,y,ech=e_,dz=.0)
    for _ in range(70):
        x,y=rs.uniform(-3.2,3.2),rs.uniform(-9.,4.);poser(DB,x,y,rs.uniform(.08,.30),dz=-.004)
    n_=0
    while n_<int(E('NFG',120)):
        y=rs.uniform(-8.5,17);x=rs.uniform(-9,9);d_=abs(x-float(xc(y)))
        if d_<2.05+.35*rs.uniform() or (y<-6.5 and d_<2.5):continue
        poser(FO,x,y,rs.uniform(.55,1.35)*(1 if d_>2.6 else .7),dz=-.03,rx=rs.normal(0,.12),ry=rs.normal(0,.12));n_+=1
    # tout près de nous : grandes feuilles sombres qui encadrent l'image
    for x,y,e_,rz,z_ in[(-1.75,-8.15,1.0,.5,-.1),(-1.35,-8.55,.75,2.4,-.1),(3.05,-7.4,1.15,1.2,-.1),(2.35,-8.35,.8,3.8,-.1)]:poser(PA,x,y,ech=e_,rz=rz,dz=z_)
    for x,y,e_ in[(-3.4,-5.0,.62),(3.7,-2.9,.7),(-3.8,.9,.8),(4.0,3.3,.8),(-4.9,-6.9,.8),(5.0,-6.6,.8)]:poser(SH,x,y,ech=e_)
    assombrir(('root_cluster',),(.27,.33,.24));assombrir(('dead_tree_trunk','pine_roots','rock_moss','namaqualand','tree_stump','dry_branches','bark_debris'),(.55,.52,.47));assombrir(('fern','pachira','shrub'),(.60,.66,.50));dire('foret',len(COL.objects))
