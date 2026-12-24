import sys,time;sys.path.insert(0,'/root/outils')
import loupe as l
f,m=sys.argv[1:3];t=time.time();ips=l.cadence(f);Q=l.mesures(l.images(f,fps=ips));x=l.son(f);L=l.ecoute(x)+l.analyse_image(f,Q,ips);print('avant',[(a['nom'],a['t'][:4]) for a in L]);M=l.Montage(m);R=l.voulu(L,M,x,Q,ips);print('après',[(a['nom'],a['t'][:4]) for a in R],round(time.time()-t),'s')
from PIL import Image
