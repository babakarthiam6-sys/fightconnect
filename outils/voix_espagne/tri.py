# Note chaque prise : langue reconnue (doit être espagnol), mots entendus, souffle, durée voulue
import sys,os,glob,json,re,unicodedata,difflib,subprocess,numpy as np,pyworld as pw
sys.path.insert(0,'/root/outils');sys.path.insert(0,'/root/travail/voix/espagne')
import accent;from faster_whisper import WhisperModel
from cloner import T
V=json.load(open('/root/travail/fidelite/video/historia/voces2.json'));W=accent.modele()
def lis(f,sr):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
nr=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).split()
def souffle(f):
    x=lis(f,24000).astype(np.float64);f0,t=pw.dio(x,24000,f0_floor=70,f0_ceil=600,frame_period=10);f0=pw.stonemask(x,f0,t,24000);v=f0>0
    if v.sum()<8:return 1
    ap=pw.d4c(x,f0,t,24000);k=ap.shape[1];h=np.linspace(0,12000,k);b=(h>312)&(h<3125);return float(ap[v][:,b].mean())
J='tri.json';R=json.load(open(J)) if os.path.exists(J) else {}
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else 'brut/*.wav')):
    if f in R:continue
    k=os.path.basename(f).split('_')[0];x=lis(f,16000);e=np.convolve(np.abs(x),np.ones(320)/320,'same');i=np.flatnonzero(e>.01)
    if len(i)<1000:R[f]=dict(ligne=k,es=0,mots=0,souffle=1,d=0,dit='');continue
    y=x[max(0,i[0]-600):i[-1]+1200];l=accent.langue(y);s,_=W.transcribe(y,language='es',beam_size=2);dit=' '.join(z.text.strip() for z in s)
    q=difflib.SequenceMatcher(None,nr(T[k]),nr(dit)).ratio();R[f]=dict(ligne=k,es=round(l.get('es',0),2),autre=max((z for z in l if z!='es'),key=l.get),mots=round(q,2),souffle=round(souffle(f),3),d=round((i[-1]-i[0])/16000,2),voulu=round(V[k]['d'],2) if 'd' in V[k] else None,dit=dit)
    json.dump(R,open(J,'w'),ensure_ascii=False,indent=0)
json.dump(R,open(J,'w'),ensure_ascii=False,indent=0)
for f,r in sorted(R.items()):print(f.split('/')[-1][:-4].ljust(7),'es',r['es'],r.get('autre',''),'mots',r['mots'],'souffle',r['souffle'],'d',r['d'],'/',r.get('voulu'),r['dit'][:70])
