# Note les prises de « Paco, ponme un bocata » : on coupe la phrase dans la prise, puis on la fait juger dans 12 fenêtres un peu décalées (une seule fenêtre peut mentir)
import sys,glob,subprocess,re,json,numpy as np
sys.path.insert(0,'/root/outils');import accent
SR=16000
def lis(f,af='anull'):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def note(y):return float(np.mean([accent.langue(np.concatenate([np.zeros(int(q*SR),np.float32),y,np.zeros(int(w*SR),np.float32)])).get('es',0) for q in(.03,.1) for w in(.05,.12,.2)]))
def coupe(y):   # bornes de « Paco … bocata », calées sur les creux d'énergie
    s,_=accent.modele().transcribe(y,language='es',word_timestamps=True);W=[(re.sub(r'[^a-zñáéíóú]','',w.word.lower()),w.start,w.end,w.probability) for q in s for w in q.words];i=next((i for i,w in enumerate(W) if w[0].startswith('paco')),None);j=next((j for j,w in enumerate(W) if w[0].startswith('boca')),None)
    if i is None or j is None:return None
    e=np.convolve(np.abs(y),np.ones(240)/240,'same');cr=lambda t,a,b:(lambda k0,k1:(k0+int(np.argmin(e[k0:k1])))/SR)(max(0,int((t+a)*SR)),min(len(e)-1,int((t+b)*SR)));a=cr(W[i][1],-.12,.06) if i else max(0,W[i][1]-.10);b=cr(W[j][2],-.04,.16);return a,b,W,e[int(a*SR)]/e.max(),e[int(b*SR)]/e.max()
if __name__=='__main__':
    R=[]
    for f in sorted(sum([glob.glob('/root/travail/voix/espagne/brut/'+p) for p in sys.argv[1:]],[])):
        y=lis(f);c=coupe(y)
        if not c:print('PAS TROUVÉ',f[-10:]);continue
        a,b,W,ea,eb=c;p=note(y[int(a*SR):int(b*SR)]);R.append((p,f,a,b,ea,eb,W));print('%.2f %s  %.2f→%.2f (%.2f s) bords %.2f %.2f  %s'%(p,f.split('/')[-1],a,b,b-a,ea,eb,' '.join(f'{w[0]}[{w[1]:.2f}-{w[2]:.2f}]' for w in W[:8])),flush=True)
    R.sort(reverse=True);json.dump([dict(p=r[0],f=r[1],a=r[2],b=r[3]) for r in R],open('/root/travail/voix/espagne/notes_l1.json','w'))
