# mesures d'une voix : hauteur, mélodie, souffle, débit, clarté
import sys,subprocess,numpy as np,pyworld as pw
from faster_whisper import WhisperModel
M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
lis=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
for f in sys.argv[1:]:
    y=lis(f);x=y.astype(float);f0,t=pw.harvest(x,16000,f0_floor=60,f0_ceil=400,frame_period=10);ap=pw.d4c(x,f0,t,16000);v=f0>0;st=12*np.log2(f0[v]/np.median(f0[v]))
    W=[w for s in M.transcribe(y,language='es',word_timestamps=True)[0] for w in s.words]
    print(f"{f.split('/')[-1]:10s} {len(x)/16000:5.1f}s | {np.median(f0[v]):4.0f} Hz | mélodie {st.std():.1f} | souffle {np.mean(ap[v][:,64:260]):.2f} | clarté {np.mean([w.probability for w in W]):.2f} | {len(W)/(W[-1].end-W[0].start):.2f} mots/s | {' '.join(w.word.strip() for w in W)[-60:]}",flush=True)
