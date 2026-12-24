import json
P=[
 dict(s='d',a=310.267,b=310.617,v=.5,cle=[[310.267,1040,540,880],[310.617,1085,470,740]],gamma=1.12),   # 0 masque d'acier qui tire, ralenti
 dict(s='d',a=304.884,b=306.20,cle=[[304.884,800,480,800],[305.05,760,480,800],[306.2,700,500,780]],gamma=1.55),   # 1 tireurs
 dict(s='w',a=35.62,b=36.95,cle=[[35.62,950,440,730],[36.95,1030,440,730]],gamma=1.25),   # 2 patrouille vue d'en haut
 dict(s='w',a=112.85,b=114.60,cle=[[112.85,860,560,800],[114.6,880,570,700]],gamma=1.55),   # 3 lampes la nuit
 dict(s='w',a=73.56,b=74.76,cle=[[73.56,960,440,730],[74.76,1090,440,730]],gamma=1.15),   # 4 hélico
 dict(s='d',a=309.42,b=309.85,cle=[[309.42,930,540,890],[309.85,965,520,860]],gamma=1.35),   # 5 blindé à genoux
 dict(s='d',a=309.85,b=310.25,cle=[[309.85,1080,540,880],[310.25,1000,540,860]],gamma=1.2),   # 6 son arme
 dict(s='w',a=86.34,b=87.60,cle=[[86.34,1010,465,772],[87.60,960,465,772]],gamma=1.1),   # 7 masque à gaz
 dict(s='d',a=124.75,b=127.15,cle=[[124.75,1000,580,750],[125.5,1080,580,750],[127.15,950,580,740]],gamma=1.15),   # 8 couloir vert
 dict(s='w',a=85.38,b=86.32,cle=[[85.38,880,540,860],[86.32,860,500,760]],gamma=1.25),   # 9 à travers le viseur
 dict(s='w',a=37.24,b=38.90,cle=[[37.24,860,465,772],[38.90,800,465,772]],gamma=1.2),   # 10 caché au dessus de la patrouille
 dict(s='w',a=75.68,b=77.46,cle=[[75.68,915,455,755],[77.46,935,455,740]],gamma=1.15)]   # 11 hélico + silhouette
n=[round((q['b']-q['a'])/q.get('v',1)*30) for q in P];b=[0]
for k in n:b.append(b[-1]+k)
b=[round(x/30,3) for x in b];print(b)
O='{\\c&H0080FF&}';Bl='{\\c&HFFFFFF&}';J='{\\c&H00E5FF&}'
haut=[
 dict(a=0,b=b[2],t='POURQUOI IL TE\\N*CHASSE EN DMZ ?*',maxi=104),
 dict(a=b[2],b=b[4],t='TROP DE BRUIT :\\N*LA MENACE MONTE.*'),
 dict(a=b[4],b=b[5],t='ILS ENVOIENT\\N*DES HÉLICOS…*'),
 dict(a=b[5],b=b[7],t='*…DES BLINDÉS…*',maxi=110),
 dict(a=b[7],b=b[8],t='*…ET ÇA EMPIRE.*',maxi=110),
 dict(a=b[8],b=b[8]+1.15,t='REGARDE\\N*TA JAUGE.*',maxi=104),
 dict(a=b[8]+1.15,b=b[9],t='BLANC… '+J+'JAUNE…',maxi=110),
 dict(a=b[9],b=b[10],t=O+'ORANGE ?',maxi=128),
 dict(a=b[10],b=b[11],t='COUCHE-TOI\\N*OU CACHE-TOI.*',maxi=104),
 dict(a=b[11],b=b[12],t='TU JOUES *DISCRET*\\NOU *BOURRIN ?*')]
v0=b[1]+.18-174.18   # source (ascenseur) -> temps du clip ; avant 174.10 on entend la fin d'une autre phrase : ne pas la prendre
D=[dict(a=b[1]+.03,b=v0+175.92,t='Vous faites beaucoup\\Nde bruit, les gars.'),
   dict(a=v0+175.93,b=v0+176.80,t='Soyez vigilants.'),
   dict(a=v0+176.86,b=v0+178.80,t='Plus d’ennemis\\Nvous traquent.'),
   dict(a=b[10]+.04,b=b[10]+1.05,t='Baissez-vous !')]
sons=[dict(s='d',a=310.267,b=310.617,lufs=-15,av=0,ap=.35),
 dict(s='d',a=174.18,b=178.80,lufs=-16,p=1,retard=.18,av=.04,ap=.06),
 dict(s='d',a=304.884,b=306.20,lufs=-27,p=1,av=0,ap=.25,eq='highpass=f=60'),
 dict(s='w',a=130.9,b=141.15,lufs=-16,p=4,retard=-.25,av=.2,ap=.1),
 dict(s='d',a=303.24,b=303.84,lufs=-13,p=10,retard=.05,av=.02,ap=.05)]   # musique de la bande-annonce officielle, sans voix, d'un seul tenant
json.dump(dict(sortie='/root/travail/2412/bruit/bruit_v7',format='doc',sources=dict(d='/root/travail/untrusted/dmz/source.mp4',w='/root/travail/untrusted/worldbuilder/source.mp4'),plans=P,sons=sons,haut=haut,D=D),open('clip.json','w'),ensure_ascii=False,indent=1)
