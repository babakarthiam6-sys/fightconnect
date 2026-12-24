import subprocess,numpy as np,sys
from faster_whisper import WhisperModel
f=sys.argv[1];dec=float(sys.argv[2]);mod=sys.argv[3];lang=sys.argv[4]
M=WhisperModel(mod,device='cpu',compute_type='int8',cpu_threads=2)
def lire(d,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(d-dec),'-t',str(t-d),'-i',f,'-af','pan=mono|c0=0.5*c0+0.5*c1,dynaudnorm=f=150:g=9','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32)
for a in sys.argv[5:]:
    d,t=map(float,a.split('-'))
    sg,i=M.transcribe(lire(d,t),language=lang,word_timestamps=True,condition_on_previous_text=False,vad_filter=False,beam_size=5)
    print(f'{mod} [{a}]',' | '.join(' '.join(f'{w.word.strip()}({d+w.start:.2f}-{d+w.end:.2f},{w.probability:.2f})' for w in q.words) for q in sg),flush=True)
