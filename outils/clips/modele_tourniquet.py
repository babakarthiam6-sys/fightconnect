import json
P=[
 dict(s='s',a=132.47,b=134.10,cle=[[132.47,590,360,585],[133.3,560,360,560],[134.1,520,360,590]],gamma=1.45),            # 0 vu du sol : un soldat au-dessus de toi
 dict(s='w',a=93.55,b=94.74,v=.55,cle=[[93.55,760,560,820],[94.74,640,560,780]],gamma=1.25),                             # 1 on s'agenouille près du blessé
 dict(s='d',a=207.55,b=209.85,cle=[[207.55,900,515,664],[208.2,960,505,664],[209.45,1090,490,690]],gamma=1.25,gris=[[480,380,1500,1000]]),   # 2 tu repars
 dict(s='s',a=102.15,b=103.50,cle=[[102.15,560,330,520],[102.6,500,330,520],[103.0,410,330,520],[103.5,560,330,520]],gamma=1.3),   # 3 ça court dans la fumée
 dict(s='d',a=310.634,b=311.10,v=.5,cle=[[310.634,1230,520,840],[311.1,1290,500,800]],gamma=1.1),                        # 4 explosion
 dict(s='d',a=264.75,b=266.55,cle=[[264.75,1000,470,780],[266.35,1080,470,760]],gamma=1.7,gris=[[500,450,1400,1000]]),     # 5 ouf, merci
 dict(s='d',a=189.45,b=192.05,cle=[[189.45,900,470,745],[190.2,830,470,745],[190.7,840,470,745],[191.1,900,470,745],[191.5,990,470,745],[192.05,960,470,745]],gamma=1.1,gris=[[520,330,1500,1000]]),   # 6 je suis là, mec
 dict(s='w',a=109.31,b=110.86,v=.65,cle=[[109.31,1000,470,770],[110.05,930,470,770],[110.86,880,470,745]],gamma=1.55)]                               # 7 le pote s'agenouille
n=[round((q['b']-q['a'])/q.get('v',1)*30) for q in P];b=[0]
for k in n:b.append(b[-1]+k)
b=[round(x/30,3) for x in b];print(b)
haut=[
 dict(a=0,b=b[1],t='À TERRE EN DMZ,\\N*SANS KIT ?*',maxi=106),
 dict(a=b[1],b=b[2],t='UTILISE\\N*LE TOURNIQUET.*',maxi=106),
 dict(a=b[2],b=b[3],t='IL TE RELÈVE…\\N*MAIS BLESSÉ.*',maxi=106),
 dict(a=b[3],b=b[5],t='TU NE TIENS\\N*PAS LONGTEMPS.*',maxi=106),
 dict(a=b[5],b=b[6],t='SOIGNE-TOI\\N*TOUT DE SUITE.*',maxi=106),
 dict(a=b[6],b=b[7],t='OU ATTENDS\\N*TON POTE…*',maxi=106),
 dict(a=b[7],b=b[8],t='TOURNIQUET\\N*OU TON POTE ?*',maxi=106)]
D=[dict(a=.04,b=1.98,t='J’espère que t’as\\Nun kit de soins.'),
   dict(p=2,a=207.62,b=208.75,t='C’est bon, on y va.'),
   dict(p=5,a=265.0,b=266.30,t='Ouf, merci.'),
   dict(p=6,a=189.62,b=190.85,t='Je suis là, mec.'),
   dict(p=6,a=191.32,b=192.05,t='Ouais !')]
sons=[dict(s='d',a=262.32,b=263.55,lufs=-16,av=0,ap=.25,eq='voix'),
 dict(s='s',a=132.47,b=134.10,lufs=-25,p=0,av=0,ap=.3),
 dict(s='d',a=311.75,b=325.3,lufs=-21,p=1,retard=-.12,av=.12,ap=.35),
 dict(s='d',a=207.50,b=209.45,lufs=-17,p=2,retard=-.05,av=.05,ap=.12,eq='voix'),
 dict(s='d',a=310.60,b=311.30,lufs=-16,p=4,av=.02,ap=.35),
 dict(s='d',a=264.80,b=266.25,lufs=-17,p=5,retard=.05,av=.05,ap=.12,eq='voix'),
 dict(s='d',a=189.45,b=192.05,lufs=-17,p=6,av=.05,ap=.15,eq='voix')]
json.dump(dict(sortie='/root/travail/2412/tourniquet/tourniquet_v5',format='doc',sources=dict(d='/root/travail/untrusted/dmz/source.mp4',w='/root/travail/untrusted/worldbuilder/source.mp4',s='/root/travail/untrusted/saison1/source.mp4'),plans=P,sons=sons,haut=haut,D=D),open('clip.json','w'),ensure_ascii=False,indent=1)
