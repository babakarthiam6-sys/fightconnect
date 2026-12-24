# Le temps : chaque plan part des vraies durées des voix → plan.json (lu par jeu.py, son.py, monter.py)
import json
V=json.load(open('voces.json'));d=lambda k:V[k]['d']
PL=[('A',[('l1',.22)],.06),('B',[('l2',.20)],.10),('C',[('p1',.04)],.08),('D',[('l3',.06)],.0),('D2',[('p2',.42)],None),('E',[],None),('F',[('p3',.22)],.10),('G',[('s1',.42)],.08),('H',[('s2',.04)],.16),('I',[('s3',.02),('s4',.06)],.18),('J',[('p4',.52)],.06),('K',[('l4',.50)],.06),('L',[('p5',.06),('p6',.08)],.62),('M',[('l5',.08)],.16),('N',[('s5',.06),('s6',.10)],.85)]
t=0;ORD=[];CUT=[];REP={}
for n,rs,q in PL:
    ORD.append(n);CUT.append(round(t,3))
    if n=='D2':REP['p2']=round(t+.42,3);t=REP['p2']+V['p2']['bouts'][1][0]-.06;continue
    if n=='E':t=REP['p2']+d('p2')+.30;continue
    for k,o in rs:REP[k]=round(t+o,3);t=REP[k]+d(k)
    t+=q
CUT=[round(round(c*24)/24,4) for c in CUT];FIN=round(round(t*24)/24,4)
a=REP['p5'];b=V['p5']['bouts'];sept=a+b[1][0]+1.30;c=REP['p6'];ST=[round(c+.10+i*.20,3) for i in range(6)];ST.append(round(c+d('p6')+.10,3))
P=dict(ORD=ORD,CUT=CUT+[FIN],FIN=FIN,REP=REP,SEPT=round(sept,3),STAMPS=ST);json.dump(P,open('plan.json','w'),indent=1);print(FIN,[(o,round(b-a,2)) for o,a,b in zip(ORD,P['CUT'],P['CUT'][1:])]);print(ST,sept)
