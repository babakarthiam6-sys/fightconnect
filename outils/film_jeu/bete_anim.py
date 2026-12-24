# La bête de bete.py, mais ANIMÉE : même corps, même matière ; les plaques glissent le long de la colonne comme un vrai corps qui avance.
import re,numpy as np
SRC=open('/root/travail/monstres/reel/bete.py').read()
SRC=SRC[SRC.index("rng=np.random.default_rng(4)")-0:SRC.index("json_n=")]
SRC="import math,os\nimport numpy as np\n"+SRC.replace("rng=np.random.default_rng(4);E=os.environ.get","rng=np.random.default_rng(4);E=os.environ.get;PR=PAR")
def rep(a,b,n=1):
    global SRC
    assert SRC.count(a)>=1,a
    SRC=SRC.replace(a,b)
rep("T=float(E('T',0));B={}","T=PR['T'];B={}")
i=SRC.index("w=.05*math.sin(T*2.1)");j=SRC.index("p=cr(C,60)");SRC=SRC[:i]+"w=PR.get('w',0.);w2=0.;C=PR['C']\n"+SRC[j:]
rep("cib=nz(np.array([float(E('TORS',-.30)),1.,.15]));k=(sm(.55,.72,g/L)*(1-sm(.93,1.0,g/L)))[:,None]","cib=nz(np.array([PR.get('tors',-.30),1.,.15]));k=(sm(.55,1.0,p[:,2])*(1-sm(L-.42,L-.02,g)))[:,None]")
rep("wid=lambda x:.10+.20*sm(0,.5,x/L)+.035*sm(.55,.85,x/L)-.07*sm(.9,1,x/L)","NS=PR.get('NS',26);EF=PR.get('effile',0.);GE=PR.get('geye',1.);GM=PR.get('gman',1.);GB=PR.get('gbou',1.);wid=lambda x:(lambda q:.335-.07*sm(.55,0,q)-.10*sm(3.2,6.6,q))(L-np.asarray(x))*(1-EF*(1-sm(0,1.5,np.asarray(x)-(L-SP*NS-.05))))")
rep("SP=.262;cs=np.arange(.2,L-.06,SP);NS=len(cs)","SP=.262;cs=L-.07-SP*np.arange(NS)[::-1]")
rep("x=np.linspace(.02,L-.02,700)","x=np.linspace(max(.02,L-SP*NS-.05),L-.02,700)")
rep("(x-.2)/SP","(x-cs[0])/SP")
rep("dr=float(sm(.62,.74,c/L))","dr=float(sm(.40,.80,at(np.array([c]))[0][0][2]))")
# pattes : au sol quand le corps est bas, levées quand il se dresse, sans saut entre les deux
i=SRC.index("        if dr<.5:\n");j=SRC.index("        J=[o,q1,q2,q3,q4]")
SRC=SRC[:i]+'''        PI=math.pi;qc=(L-c);wl=math.sin(PR.get('marche',0.)*2*PI-qc*3.1+(0 if sg>0 else PI));wu=max(0.,math.cos(PR.get('marche',0.)*2*PI-qc*3.1+(0 if sg>0 else PI)))*PR.get('pas',0.)
        LA=PR.get('lat',1.);solz=PR['sol'](Pc+sg*Sc*.5) if 'fond' not in PR else PR['fond'];ph=ph*(1-PR.get('pas',0.))+wl*PR.get('pas',0.)
        a1=o+sg*Sc*.21*LA+np.array([0,0,.11])+Tc*.08*ph;a2=o+sg*Sc*.40*LA+Tc*.15*ph;a2[2]=solz+.17+.07*wu;a3=o+sg*Sc*.50*LA+Tc*.19*ph;a3[2]=solz+.035+.09*wu;a4=a3+sg*Sc*.055+Tc*.03;a4[2]=solz-.012+.09*wu
        up=float(sm(1.7,.35,qc))*PR.get('haut',1.);ou=PR.get('ouvre',0.);sp=(1+.22*ou)*(LA if LA<1 else 1.)
        b1=o+sg*Sc*(.23+.05*ph)*sp-Dc*.05+Tc*(.10+.10*up);b2=o+sg*Sc*(.43+.03*ph)*sp-Dc*(.17+.04*ph-.12*ou)+Tc*(.10+.17*up+.10*ou);b3=o+sg*Sc*(.45-.05*up+.12*ou)*sp-Dc*(.36+.05*ph-.16*ou)+Tc*(.02+.12*up+.16*ou);b4=o+sg*Sc*(.37-.05*up+.18*ou)*sp-Dc*(.47+.05*ph-.18*ou)+Tc*(-.05+.06*up+.18*ou)
        if 'bras' in PR:kb=PR['bras']*(1-.45*float(sm(1.3,.2,qc)));b1,b2,b3,b4=[o+(v-o)*kb for v in(b1,b2,b3,b4)]      # bébé : petits bras courts, le visage reste dégagé
        q1,q2,q3,q4=[u*(1-dr)+v*dr for u,v in((a1,b1),(a2,b2),(a3,b3),(a4,b4))]
'''+SRC[j:]
rep("bow=np.cross(Bb-A,Tc);bow=bow/max(np.linalg.norm(bow),1e-6)*(.012 if j<3 else .02)*sg","bow=np.cross(Bb-A,Tc);bow=bow/max(np.linalg.norm(bow),1e-6)*(.012 if j<3 else .02)*sg")
rep("F=nz(np.array([-.05+w*1.2,-1,-.30]));Uh=nz(np.array([0,0,1.])-F*F[2])","F=nz(np.asarray(PR['F'],float));Uh=nz(np.array([PR.get('roulis',0.),0,1.])-F*(F@np.array([PR.get('roulis',0.),0,1.])))")
rep("op=.5+.5*math.sin(T*3.1+.6);mr=.118+.018*op","op=PR.get('op',.5);mr=(.112+.030*op)*GB")
rep("o=.045*op;q=np.array","o=PR.get('ma',.045*op);q=np.array")
rep("k=.05*math.sin(T*4+sg);q=cr(","k=.06*math.sin(T*3.3+sg)+PR.get('ant',0.);q=cr(")
rep("Bb=A+np.array([x1*.2,-.02,-.20*k])","Bb=A+np.array([x1*.2+.015*math.sin(T*2.6+x0*30),-.02,-.20*k*PR.get('bave',1.)])")
rep("ln=l*rng.uniform(.75,1.15)","ln=l*GB*rng.uniform(.75,1.15)")
rep("np.linspace(.0105,.0006,len(q)),7","np.linspace(.0105*GB,.0006,len(q)),7")
rep("q=cr(q*[sg,1,1],12);Q=hp","q=(q-q[0])*GM+q[0];q=cr(q*[sg,1,1],12);Q=hp")
rep("tube('patte',Q,r,26,","r=r*(.3+.7*GM);tube('patte',Q,r,26,")
rep("c=H+Sd*ex*sg+F*ey+Uh*(ez+.022)","er=er*(GE if er>.045 else 1. if GE==1 else .62);c=H+Sd*ex*sg+F*(ey+.010*(GE-1))+Uh*(ez+.022+.036*(GE-1)*(er>.045))")
# BOUT : les petits bras de la bouche et les antennes étaient des tubes ouverts (petit trou noir au bout) : on les ferme en arrondi
rep("(.034-.024*z)*(1+.18*np.abs(np.sin(z*3*np.pi)))","(.034-.024*z)*(1+.18*np.abs(np.sin(z*3*np.pi)))*np.sqrt(np.clip((1-z)/.12,1e-7,1))")
rep("(.017-.0135*z)*(.72+.42*np.abs(np.sin(z*24*np.pi)))","(.017-.0135*z)*(.72+.42*np.abs(np.sin(z*24*np.pi)))*np.sqrt(np.clip((1-z)/.03,1e-7,1))")
CODE=compile(SRC,'bete_anim','exec')
def bete(par):
    ns={'PAR':par};exec(CODE,ns);return ns['B'],dict(H=ns['H'],F=ns['F'],Uh=ns['Uh'],Sd=ns['Sd'],L=ns['L'])
if __name__=='__main__':
    import time
    C=[(1.75,5.4,.16),(.95,4.1,.22),(-.55,3.1,.26),(-.95,2.0,.29),(-.25,1.15,.33),(.28,.78,.62),(.33,.62,1.12),(.20,.38,1.62),(.05,.02,1.98),(-.02,-.36,2.04)]
    t=time.time();B,i=bete(dict(T=0.,C=C,F=(-.05,-1,-.3),sol=lambda p:0.));print({k:v['n'] for k,v in B.items()},'L',round(i['L'],2),round(time.time()-t,2),'s')
