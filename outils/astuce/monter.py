# Astuce DMZ « vision nocturne gratuite » : images ET son = source officielle DMZ (Drive de la campagne), rien d'ajouté sauf nos textes FR
import subprocess,re,sys
SRC='/root/travail/untrusted/dmz/source.mp4';O='/root/travail/2312/astuce/astuce_vision'
# (début, durée, x du recadrage (expression), largeur, hauteur, gamma)
W,H=495,880   # 912 = on coupe les sous-titres incrustés du bas ; 607x1080 quand il n'y en a pas
V=[(69.06,1.85,"754",W,H,1.12),
   (56.80,2.33,"733+18*t",W,H,1.12),
   (208.95,2.60,"660",607,1080,1.0),
   (222.95,2.40,"790",607,1080,1.0),
   (102.05,3.10,"660+30*t",607,1080,1.08),
   (62.36,5.74,"if(lt(t,2.9),649,649+334*min(1,(t-2.9)/1.5))",W,H,1.18)]
A=[(68.12,4.05),(208.82,2.73),(222.95,2.40),(102.05,3.10),(62.36,5.74)]   # le son : phrases entières seulement ; la fin (noir, 68.10) s'enchaîne avec le début (activation, 68.12)
def lufs(s,d):
    r=subprocess.run(['ffmpeg','-hide_banner','-ss',str(s),'-t',str(d),'-i',SRC,'-vn','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
cible=[-19,-23,-23,-21,-19]   # la voix du jeu devant, les pas un peu derrière
gain=[c-lufs(*a) for c,a in zip(cible,A)];print('gains dB',[round(g,1) for g in gain])
cmd=['ffmpeg','-loglevel','error','-y'];fc=[]
for s,d,*_ in V:cmd+=['-ss',str(s),'-t',str(d),'-i',SRC]
for s,d in A:cmd+=['-ss',str(s),'-t',str(d),'-vn','-i',SRC]
for i,(s,d,x,w,h,g) in enumerate(V):
    fc.append(f"[{i}:v]fps=30,crop={w}:{h}:x='{x}':y=0,lutyuv=y='16+219*pow(clip((val-16)/219,0,1),1/{g})',scale=1080:1920:flags=lanczos,unsharp=5:5:0.5:5:5:0,setsar=1,setpts=PTS-STARTPTS[v{i}]")
n=len(V)
for k,((s,d),g) in enumerate(zip(A,gain)):
    fc.append(f"[{n+k}:a]aresample=48000,volume={g:.2f}dB,afade=t=in:d=0.02,afade=t=out:st={d-.03}:d=0.03,asetpts=PTS-STARTPTS[a{k}]")
fc.append(''.join(f'[v{i}]' for i in range(n))+f"concat=n={n}:v=1:a=0,ass={O}.ass,format=yuv420p[v]")
fc.append(''.join(f'[a{k}]' for k in range(len(A)))+f"concat=n={len(A)}:v=0:a=1,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]")
B=[0]
for s,d,*_ in V:B.append(round(B[-1]+d,3))
print('bornes',B)
TITRE=[(0,B[2],"LA VISION NOCTURNE GRATUITE\\NCACHÉE EN DMZ")]
K=[(0.0,.85,"SANS PAYER."),(.85,B[1],"SANS\\NIMPRIMANTE 3D."),
   (B[1],2.88,"1. LANCE LA MISSION"),(2.88,B[2],"DU CENTRE\\NCOMMERCIAL\\NNURIGO."),
   (B[2],B[2]+1.1,"2. RESTE DEHORS."),(B[2]+1.1,B[3],"CHERCHE LE CAMP\\NDE SOLDATS."),
   (B[3],B[3]+1.15,"FOUILLE\\NLA TENTE :"),(B[3]+1.15,B[4],"LES LUNETTES\\NSONT DEDANS."),
   (B[4],B[4]+1.0,"3. ÉQUIPE-LES."),(B[4]+1.0,B[4]+2.38,"LES AUTRES SONT\\NDANS LE NOIR."),(B[4]+2.38,B[5],"PAS TOI.")]
z=B[5]-62.36
D=[(z+62.42,z+64.05,"CET ENDROIT\\NEST IMMENSE…"),(z+64.05,z+65.1,"ET PLONGÉ\\NDANS LE NOIR."),(z+65.1,z+67.85,"C'EST POUR ÇA\\NQUE T'AS DES LUNETTES\\NDE VISION NOCTURNE.")]
h=lambda x:f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
a='''[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,ScaleX,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: T,Inter Display Black,66,&H00FFFFFF,&H00000000,&H00000000,-1,100,3,15,0,8,60,60,300
Style: K,Inter Display Black,78,&H00FFFFFF,&H00000000,&H90000000,-1,122,1,6,3,5,60,60,0
Style: D,Inter Display Black,66,&H0000E5FF,&H00000000,&H90000000,-1,118,1,6,3,5,60,60,0
[Events]
Format: Layer,Start,End,Style,MarginL,MarginR,MarginV,Text
'''
pop="{\\pos(540,1225)\\alpha&H60&\\t(0,70,\\alpha&H00&)}"
for x,y,t in TITRE:a+=f'Dialogue: 0,{h(x)},{h(y)},T,0,0,0,{t}\n'
for x,y,t in K:a+=f'Dialogue: 1,{h(x)},{h(y)},K,0,0,0,{pop}{t}\n'
for x,y,t in D:a+=f'Dialogue: 1,{h(x)},{h(y)},D,0,0,0,{pop}{t}\n'
a+=f"Dialogue: 2,{h(B[1]+.35)},{h(B[2])},K,0,0,0,"+"{\\pos(0,0)\\an7\\p1\\1a&HFF&\\3c&H00E5FF&\\4a&HFF&\\bord9\\shad0\\fscx100\\fad(90,0)}"+"m 20 985 b 20 905 240 868 450 868 b 660 868 880 905 880 985 b 880 1065 660 1102 450 1102 b 240 1102 20 1065 20 985"+"\n"
open(O+'.ass','w').write(a)
open(O+'.txt','w').write(' '.join(t.replace('\\N',' ') for *_,t in K+D))
cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',str(B[-1]),'-c:v','libx264','-crf','19','-preset',sys.argv[1] if len(sys.argv)>1 else 'medium','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',O+'.mp4']
subprocess.run(cmd,check=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',O+'.mp4','-vf',"fps=2,scale=270:-2,drawtext=text='%{pts\\:flt}':x=5:y=5:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=10x4",'-frames:v','1',O+'_planche.jpg'],check=True)
