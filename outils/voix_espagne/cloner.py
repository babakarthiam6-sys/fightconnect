# Voix des 3 personnages à partir de vrais Espagnols (Dave CC0 ; Sharvard F CC BY 3.0), timbre transformé. python cloner.py graines [lignes]
import sys,os,time,glob,re,subprocess,torch,numpy as np,soundfile as sf
torch.set_num_threads(4);D='/root/travail/untrusted/voix_es/'
def lis(f,af=None):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def coupe(x):
    e=np.convolve(np.abs(x),np.ones(480)/480,'same');k=np.flatnonzero(e>.006);return x[max(0,k[0]-900):k[-1]+1800]
sh=re.findall(r'^\s*\d+\.\s*(.+?)\s*$',open(D+'sh_txt.txt',encoding='utf8').read(),re.M)
def ref(role):
    if role=='L':c=[(D+f'sh_f/s{i:03d}.wav',sh[i-1]) for i in(13,30,24,47)];st=1.0
    else:
        n={'P':('0200000033','0200000043','0200000069'),'S':('0200000059','0200000044','0200000068')}[role];c=[(D+f'dave_x/0000000001_0_{k}.webm',open(D+f'dave_x/0000000001_0_{k}.txt',encoding='utf8').read().strip()) for k in n];st={'P':-2.0,'S':1.6}[role]
    r=2**(st/12);af=f'rubberband=pitch={r:.4f}:formant=shifted'
    X=[]
    for f,_ in c:x=coupe(lis(f,af));X+=[x*(.09/np.sqrt((x**2).mean())),np.zeros(7000,np.float32)]
    return np.concatenate(X[:-1]).astype(np.float32),' '.join(t for _,t in c)
T=dict(l1='¡Paco, ponme un bocata! ¡Hoy me sale gratis!',l2='Espera… ¿Y mi tarjeta? ¡No está!',l3='Jo… Pues nada.',l4='¿Y esto qué es?',l5='¡Ahora sí me sale gratis!',
p1='Lo siento, Lucía… Sin la tarjeta, no puedo.',p2='Madre mía… Me gasté dinero en estas tarjetas… ¡y se pierden!',p3='Sello… ¡necesito ayuda!',p4='¡Lucía, ven! Escanea esto.',p5='Tu tarjeta nueva. Ya no son diez sellos, son siete. Uno al día.',p6='Y te devuelvo los que tenías.',
s1='¡Aquí estoy!',s2='Este cartel aquí… ¡y listo!',s3='Tus clientes lo escanean, y ya tienen la tarjeta en el móvil.',s4='Sin papel y sin ap.',s5='¿Y en tu negocio? Tú eliges cuántos sellos.',s6='Crea tu demo gratis. Enlace en el perfil.')
if os.environ.get('VAR'):T.update(l3='Jooo… pues nada…',p4='¡Lucía, ven! ¡Escanea esto!')
if __name__=='__main__':
    os.makedirs('brut',exist_ok=True);os.makedirs('ref',exist_ok=True);R={}
    for r in 'LPS':x,t=ref(r);R[r]=(x,t);sf.write(f'ref/{r}.wav',x,24000);print(r,round(len(x)/24000,1),'s',t,flush=True)
    from qwen_tts import Qwen3TTSModel
    m=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa');print('charge',flush=True)
    P={r:m.create_voice_clone_prompt(ref_audio=(x,24000),ref_text=t) for r,(x,t) in R.items()}
    for s in map(int,sys.argv[1].split(',')):
        for k,t in T.items():
            if len(sys.argv)>2 and k not in sys.argv[2].split(','):continue
            f=f'brut/{k}_{s}.wav'
            if os.path.exists(f):continue
            a=time.time();torch.manual_seed(s*100+hash(k)%1 );w,sr=m.generate_voice_clone(text=t,language='Spanish',voice_clone_prompt=P[k[0].upper()],max_new_tokens=110);sf.write(f,w[0],sr);print(f,round(len(w[0])/sr,2),'s en',round(time.time()-a),'s',flush=True)
    print('FINI',flush=True)
