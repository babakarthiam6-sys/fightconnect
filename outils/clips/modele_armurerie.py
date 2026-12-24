import json
P=[
 dict(s='d',a=315.98,b=317.40,cle=[[315.98,662,455,460],[316.30,668,505,480],[316.85,850,520,860],[317.40,900,520,880]],gamma=1.02),      # 0 bouclier 경찰 : on part du mot, on recule
 dict(s='d',a=222.52,b=223.55,v=.55,cle=[[222.52,770,770,520],[222.8,715,735,500],[223.0,625,640,500],[223.2,575,560,500],[223.4,520,525,500],[223.55,420,480,520]],gamma=1.05),   # 1 panneau 경찰서 POLICE STATION
 dict(s='d',a=257.5,b=259.6,cle=[[257.5,1000,441,730],[258.4,980,441,730],[259.2,900,441,730],[259.6,880,441,730]],gamma=1.5,gris=[[0,0,1920,1080]]),   # 2 dedans
 dict(s='d',a=279.3,b=281.5,cle=[[279.3,1010,470,740],[280.2,960,470,740],[281.1,980,470,740],[281.5,1000,470,740]],gamma=1.45,gris=[[0,600,1920,1080]]),   # 3 l'escalier vers le haut
 dict(s='d',a=267.75,b=269.4,cle=[[267.75,1000,470,740],[268.4,1000,470,740],[269.4,900,470,740]],gamma=1.35,gris=[[0,300,1920,1080]]),   # 4 les bureaux
 dict(s='w',a=91.54,b=93.16,cle=[[91.54,1050,462,765],[93.16,1000,462,740]],gamma=1.2),   # 5 sous-sol
 dict(s='s',a=70.86,b=72.20,cle=[[70.86,640,360,560],[71.6,610,360,520],[72.20,600,360,530]],gamma=1.35),   # 6 caisse d'armes
 dict(s='s',a=84.44,b=86.30,cle=[[84.44,650,360,575],[86.30,560,360,575]],gamma=1.4),   # 7 une autre escouade
 dict(s='d',a=259.75,b=261.25,cle=[[259.75,900,470,740],[261.25,920,470,740]],gamma=1.5,gris=[[0,300,1920,1080]]),   # 8 bureau
 dict(s='d',a=316.42,b=317.40,cle=[[316.42,790,520,800],[317.40,694,545,460]],gamma=1.02)]   # 9 on revient sur le mot (la vidéo recommence sans qu'on le voie)
n=[round((q['b']-q['a'])/q.get('v',1)*30) for q in P];b=[0]
for k in n:b.append(b[-1]+k)
b=[round(x/30,3) for x in b];print(b)
T=['TU VOIS CE MOT\\N*EN DMZ ?*','ÇA VEUT DIRE\\N*POLICE.*','DEDANS :\\N*UNE ARMURERIE.*','LA CLÉ ? SOUVENT\\N*TOUT EN HAUT…*','…DANS UN\\N*PETIT BUREAU.*','LA PORTE ?\\N*AU SOUS-SOL.*','DERRIÈRE :\\N*DES ARMES.*','PAS DE CLÉ ? UNE\\N*ÉQUIPE EST PASSÉE.*','CETTE CLÉ, TU L’AS\\N*DÉJÀ TROUVÉE ?*','RETIENS\\N*CE MOT.*']
haut=[dict(a=b[i],b=b[i+1],t=t,maxi=106) for i,t in enumerate(T)]
D=[dict(a=.18,b=1.36,t='Reece, tu as un visuel ?'),
   dict(a=b[1]+.05,b=b[1]+1.35,t='Ouais, affirmatif.'),
   dict(a=b[2]+.06,b=b[2]+1.30,t='Je suis à l’intérieur.'),
   dict(p=8,a=259.76,b=260.70,t='Compris.')]
sons=[dict(s='d',a=315.98,b=317.40,lufs=-22,p=0,av=0,ap=.3),
 dict(s='d',a=217.12,b=218.01,lufs=-14.5,p=0,retard=.22,av=.03,ap=.02,eq='voix'),
 dict(s='d',a=218.03,b=219.02,lufs=-14.5,p=1,retard=.07,av=.02,ap=.06,eq='voix'),
 dict(s='d',a=219.1,b=220.0,lufs=-26,p=1,retard=1.0,av=.2,ap=.3),
 dict(s='s',a=84.2,b=97.4,lufs=-18,p=2,retard=-.1,av=.1,ap=.15),
 dict(s='d',a=256.36,b=257.32,lufs=-14.5,p=2,retard=.08,av=.03,ap=.06,eq='voix'),
 dict(s='d',a=259.62,b=260.22,lufs=-14.5,p=8,retard=.04,av=.03,ap=.06,eq='voix'),
 dict(s='d',a=316.42,b=317.40,lufs=-18,p=9,av=.05,ap=.05)]
json.dump(dict(sortie='/root/travail/2412/armurerie/armurerie_v4',format='doc',sources=dict(d='/root/travail/untrusted/dmz/source.mp4',w='/root/travail/untrusted/worldbuilder/source.mp4',s='/root/travail/untrusted/saison1/source.mp4'),plans=P,sons=sons,haut=haut,D=D),open('/root/travail/2412/armurerie/clip.json','w'),ensure_ascii=False,indent=1)
