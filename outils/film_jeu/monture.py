# « Je monte sur la mère » : le héros à cheval sur la bête, lanterne levée, le bébé sur l'épaule.
# monture.py SORTIE t "[[camx,camy,camz,versx,versy,versz,focale],…]"
import sys,os
ICI='/root/travail/monstres/film/'
src=open(ICI+'film.py').read();src=src[:src.rindex("if __name__==")];exec(compile(src,'film','exec'))
# la mère avance vers nous, le cou en arc comme un cheval
COU=np.array(Q+[(-1.15,3.6,.28),(-.80,2.70,.36),(-.20,2.05,.66),(.16,1.55,1.02),(.20,1.02,1.26),(.08,.44,1.30)])
def plan_M(t,av=0.,vie=0.):
    """av = mètres parcourus vers nous ; vie = 1 : mâchoires, tête et cavalier bougent avec le pas"""
    reglages(lune=3.6,remp=70,ciel=.10,dens=float(E('DENS',.064)),deb=3.0,lx=.56,ly=.70,force=1.15,yeux=6.5*(1-.95*vie*(math.exp(-((t-.42)/.05)**2)+math.exp(-((t-2.9)/.05)**2))),basse=46,cont=230,expo=float(E('EXPO',1.08)))
    ph=t*1.1*2*math.pi;pasb=vie*math.sin(ph);pas2=vie*abs(math.sin(ph));k_=np.linspace(0,1,10)
    C=COU.copy();C[:,1]-=av/K;C[:,0]+=k_**2*(.04*math.sin(t*2.2)+.045*pasb);C[:,2]+=k_**2*(.03*math.sin(t*4.4)*(1-vie)+.035*pas2)
    inf=montrer_bete(dict(T=t,C=C,F=(-.12+.05*vie*math.sin(ph+.6),-1,-.20+.05*vie*math.sin(ph*2+.4)),op=.55+.35*vie*math.sin(t*2.6),ma=.06+.045*vie*math.sin(t*3.4+.5),marche=t*1.1,pas=.9,ouvre=.30+.12*vie*math.sin(t*2.6),ant=float(E('ANT',-.02))+.03*vie*math.sin(t*3),roulis=.05+.05*pasb));H,F_,U,S_d=inf['H'],inf['F'],inf['Uh'],inf['Sd']
    f=nz(V(F_[0],F_[1],0));cap=math.atan2(f[1],f[0]);dr=V(math.sin(cap),-math.cos(cap),0)
    sel=H-F_*float(E('REC',.62))+U*float(E('HAU',.47))+V(0,0,.05*vie*max(0,math.sin(ph*2-.9)));z0=float(hsol(sel[0],sel[1]));ped={}
    for s,n in((-1,'g'),(1,'d')):ped['pied_'+n]=(sel+dr*s*.36+f*.16-V(0,0,.36),-.10)
    mg=sel+f*float(E('MGF',.46))-dr*float(E('MGD',-.20))+V(0,0,float(E('MGZ',.10)));md=sel+dr*(.34+.10*vie*math.sin(t*5.2))+f*.10+V(0,0,1.02+.05*vie*math.sin(t*10.4))
    H_=heros(dict(t=t,pos=(sel[0],sel[1]),cap=cap,hz=sel[2]-z0,penche=-.06+.05*vie*math.sin(ph*2-.6),tourne=.10,roule=.05*pasb,main_g=mg,main_d=md,tete=(float(E('LACET',.40))+.08*vie*math.sin(t*1.7),float(E('TANG',-.02)),.06+.05*pasb),bouche='rire',yeux=1.16,cligne=vie*(math.exp(-((t-1.9)/.05)**2)+math.exp(-((t-3.6)/.05)**2)),sourcils=(.016,.0),vent=.85,**ped));lanterne(md-V(0,0,.24),.20+.30*vie*math.sin(t*5.2+.8),2.4,cap+1.57)
    OEUF.hide_render=True;COQE.outputs[0].default_value=.08;LOEUF.data.energy=0
    ep=H_['tete']-dr*.30+V(0,0,-.16);C2=[ep-f*.20+dr*.10-V(0,0,.36),ep-f*.24+dr*.02-V(0,0,.26),ep-f*.20-dr*.03-V(0,0,.16),ep-f*.12-dr*.05-V(0,0,.08),ep-f*.03-dr*.05-V(0,0,.02),ep+f*.05-dr*.04+V(0,0,.03),ep+f*.13-dr*.03+V(0,0,.085)]
    bb=montrer_bebe(dict(T=t*1.4,C=C2,F=(F_[0]*.9-.10,F_[1],.02+.10*vie*math.sin(t*7)),roulis=-.20+.12*vie*math.sin(t*6),op=.55+.6*vie*max(0,math.sin(t*9)),marche=0,pas=0,ouvre=.25,cligne=vie*math.exp(-((t-2.4)/.05)**2),ant=.03+.05*vie*math.sin(t*8),fond=(ep[2]-.40)/KB));chapeau(bb,.50,.0)
    cle(float(E('CLEF',48)),(sel[0]+1.1,sel[1]-2.3,sel[2]+.9),(sel[0],sel[1],sel[2]+.6));return H_,inf
PLANS['M']=plan_M;DUREE['M']=4.
if __name__=='__main__':
    t=float(sys.argv[2]) if len(sys.argv)>2 else .6;L=json.loads(sys.argv[3]) if len(sys.argv)>3 else [[1.05,-3.55,1.05,.05,.6,2.85,26]];montrer_bebe(None);oeuf_ouvert(True);COQB.hide_render=True
    H_,inf=plan_M(t);print('bete',np.round(inf['H'],2),'tete heros',np.round(H_['tete'],2),flush=True)
    for n,q in enumerate(L):
        t0=time.time();cam(q[:3],q[3:6],q[6],H_['tete'],float(E('DIA',4.)),0,.6);bpy.context.view_layer.update();S_.render.filepath=sys.argv[1].replace('.png',f'_{n}.png');bpy.ops.render.render(write_still=True);print('FINI',n,round(time.time()-t0,1),'s','tete',ecran(H_['tete']),'bete',ecran(inf['H']),flush=True)
    print('TOUT FINI',flush=True)
