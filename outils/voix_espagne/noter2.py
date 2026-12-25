# 2e juge (ECAPA) sur les phrases coupées par noter_l1.py (notes_l1.json)
import sys,json,subprocess,numpy as np
sys.path.insert(0,'/root/outils/lid');from juge2 import note
def lis(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
R=json.load(open('/root/travail/voix/espagne/notes_l1.json'));O=[]
for r in R:
    y=lis(r['f'])[int(r['a']*16000):int(r['b']*16000)];N=[note(np.concatenate([np.zeros(int(q*16000),np.float32),y,np.zeros(int(w*16000),np.float32)])) for q in(.05,.1) for w in(.05,.12,.2)];es=float(np.mean([n['es'] for n in N]));ib=float(np.mean([sum(n.get(k,0) for k in('es','ca','gl','eu','ast','an')) for n in N]));m={k:np.mean([n[k] for n in N]) for k in N[0]};r['j2']=es;O.append((r['p']+es,r['p'],es,ib,r['f'].split('/')[-1],r['b']-r['a'],sorted(((round(float(v),2),k) for k,v in m.items()),reverse=True)[:3]))
for o in sorted(O,reverse=True):print('somme %.2f  whisper %.2f  juge2 %.2f (Espagne %.2f)  %s %.2f s %s'%o)
json.dump(R,open('/root/travail/voix/espagne/notes_l1.json','w'))
