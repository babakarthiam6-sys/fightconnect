# Le bébé mille-pattes et l'œuf qui s'ouvre (exécuté par film.py, après decor, heros et la bête)
KB=.19;NBB=11;BB={}
SOLP=lambda p:float(hsol(p[0]*KB,p[1]*KB))/KB
def copie_mat(n,teinte,force=.55,emi=None):
    """même matière que la mère, plus claire (jeune)"""
    m=MAT[n].copy();m.name='bb_'+n;t=m.node_tree;pb=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');e=pb.inputs['Base Color'];src=e.links[0].from_socket if e.links else tuple(e.default_value)[:3];lk(t,mix_(t,force,src,teinte),e)
    if emi is not None:
        for l in list(pb.inputs['Emission Strength'].links):t.links.remove(l)
        pb.inputs['Emission Strength'].default_value=emi
    MAT['bb_'+n]=m
for n,te,fo in(('plaque',(.30,.42,.16),.62),('ventre',(.62,.55,.34),.62),('peau',(.55,.42,.26),.6),('patte',(.62,.44,.16),.62),('griffe',(.60,.50,.32),.6),('poil',(.5,.45,.3),.5),('chair',(.55,.20,.16),.4),('dent',(.8,.75,.6),.3)):copie_mat(n,te,fo)
m,t,pb=nm('bb_oeil');pb.inputs['Base Color'].default_value=(.004,.012,.007,1);pb.inputs['Roughness'].default_value=.05;pb.inputs['Coat Weight'].default_value=1;pb.inputs['Coat Roughness'].default_value=.02;c_=nd(t,'LayerWeight');c_.inputs[0].default_value=.35;pb.inputs['Emission Color'].default_value=(.16,1.,.50,1);lk(t,math_(t,'MULTIPLY',math_(t,'POWER',c_.outputs[1],3.),1.6),pb.inputs['Emission Strength']);MAT['bb_oeil']=m
for n in[x for x in MAT if x.startswith('bb_')]:embrumer(MAT[n],.6 if n=='bb_oeil' else 1.)
ECLAT=[]
for s in(-1,1):
    for k_,(r_) in enumerate((.0085,.0042)):
        me=bpy.data.meshes.new('e');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=r_);bm.to_mesh(me);bm.free();me.materials.append(MAT['h_blanc']);o=bpy.data.objects.new(f'bb_eclat{s}{k_}',me);COL.objects.link(o);o.visible_shadow=False;ECLAT.append((o,s,k_))
def montrer_bebe(par):
    """par : C = points du dos en mètres (de la queue à la tête), F = direction de la tête, T, op, marche, pas…"""
    if par is None:
        for o in BB.values():o.hide_render=True
        for o,_,_ in ECLAT:o.hide_render=True
        return None
    q=dict(NS=NBB,effile=.92,geye=2.7,gman=.42,gbou=.42,bave=0.,op=.1,ma=.0,ant=.0,bras=.62,haut=0.);q.update(par);q['C']=[(x/KB,y/KB,z/KB) for x,y,z in par['C']];q['sol']=SOLP;G,inf=bete_anim.bete(q)
    for n,b in G.items():
        if n=='bave':continue
        V_=np.concatenate(b['v']).astype(np.float32)
        if n not in BB:
            Fq=np.concatenate(b['f']);K_=np.concatenate(b['k']);tri=Fq[:,2]==Fq[:,3];fl=[a[:3] if z else a for a,z in zip(Fq.tolist(),tri)]
            me=bpy.data.meshes.new('bb_'+n);me.from_pydata(V_.tolist(),[],fl);me.attributes.new('k','FLOAT','POINT').data.foreach_set('value',K_.astype(np.float32));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[n!='poil']*len(me.polygons));o=bpy.data.objects.new('BB_'+n,me);COL.objects.link(o);me.materials.append(MAT['bb_'+n]);o.scale=(KB,)*3;BB[n]=o;CH_.objects.link(o)
        else:me=BB[n].data;me.vertices.foreach_set('co',V_.ravel());me.update()
        BB[n].hide_render=False
    H,F_,Uh,Sd=[np.asarray(inf[k],float) for k in('H','F','Uh','Sd')];cl=max(0.,min(1.,par.get('cligne',0.)))
    for o,s,k_ in ECLAT:                                   # petits reflets blancs dans les gros yeux : c'est ce qui le rend vivant
        er=.047*2.7;c_=H+Sd*.222*s+F_*(.182+.017)+Uh*(.060+.022+.036*1.7);d=nz(F_*.86+Sd*(.16+.10*s)+Uh*.52) if k_==0 else nz(F_*.9+Sd*(-.20+.10*s)-Uh*.10);o.location=((c_+d*er*.97)*KB).tolist();o.hide_render=cl>.5
    if 'oeil' in BB and cl>0:                               # clin d'œil : on écrase l'œil principal verticalement
        me=BB['oeil'].data;v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float)
        for s in(-1,1):
            c_=H+Sd*.222*s+F_*.199+Uh*(.082+.0612);i_=np.linalg.norm(v-c_,axis=1)<.047*2.7*1.04;w_=v[i_]-c_;v[i_]=c_+w_-np.outer(w_@Uh,Uh)*cl*.92
        me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.update()
    return dict(H=H*KB,F=F_,Uh=Uh,Sd=Sd)
# ---------- la coquille : même œuf, coupé par un bord en dents de scie ----------
m,t,pb=nm('coque');uv=nd(t,'TexCoord').outputs['Object'];lk(t,mix_(t,noise_(t,uv,14,5,.6),(.34,.46,.36),(.62,.70,.56)),pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.55;pb.inputs['Emission Color'].default_value=(.16,1.,.50,1);COQE=nd(t,'Value');COQE.outputs[0].default_value=.10;lk(t,COQE.outputs[0],pb.inputs['Emission Strength']);MAT['coque']=m;embrumer(m,1.)
rz=np.random.default_rng(9);NL=112;zz=np.array([.16+.13*(1 if i%2 else -1)*rz.uniform(.45,1.) for i in range(18)])
def coquille(haut):
    lo=np.linspace(0,2*np.pi,NL,endpoint=False);bord=np.arccos(np.interp(lo/(2*np.pi)*18,np.arange(19),np.r_[zz,zz[:1]]));n=26;A_=(bord[None]*np.linspace(0,1,n)[:,None]) if haut else (np.pi+(bord[None]-np.pi)*np.linspace(0,1,n)[:,None]);L_=np.broadcast_to(lo,A_.shape)
    def surf(e):z=np.cos(A_);r_=np.sin(A_)*(1-.20*z)*(1+.02*np.sin(L_*3+z*4));return np.stack([r_*np.cos(L_)*(.5*.74-e),r_*np.sin(L_)*(.5*.74-e),z*(.5-e)],-1)*.27
    ex,inn=surf(0.),surf(.022);P=np.concatenate([ex,inn[::-1]]).reshape(-1,3);i_=np.arange(2*n-1)[:,None];j_=np.arange(NL)[None];p_=i_*NL+j_;q_=i_*NL+(j_+1)%NL;f=np.stack([p_,p_+NL,q_+NL,q_],-1).reshape(-1,4)
    me=bpy.data.meshes.new('coq');me.from_pydata(P.tolist(),[],f.tolist());bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.materials.append(MAT['oeuf']);me.materials.append(MAT['coque']);mi=np.zeros(len(me.polygons),int);mi[NL*(n-1):]=1;me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('coq_h' if haut else 'coq_b',me);COL.objects.link(o);o.hide_render=True;return o
COQH,COQB=coquille(True),coquille(False);CH_.objects.link(COQH);CH_.objects.link(COQB)
def poser(o,p,x=(1,0,0),y=(0,1,0),z=(0,0,1),k=1.):o.matrix_world=M4(np.asarray(x,float)*k,np.asarray(y,float)*k,np.asarray(z,float)*k,np.asarray(p,float));o.hide_render=False
def chapeau(inf,recul=.42,lev=0.):
    """le haut de la coquille posé sur la tête du bébé, penché en arrière"""
    F_,U,S_d=inf['F'],inf['Uh'],inf['Sd'];z=nz(U*math.cos(recul)-F_*math.sin(recul));y=nz(np.cross(z,S_d));poser(COQH,inf['H']+U*(.030+lev)-F_*(.030),S_d,y,z)
def oeuf_ouvert(oui):
    OEUF.hide_render=oui;COQH.hide_render=COQB.hide_render=not oui
