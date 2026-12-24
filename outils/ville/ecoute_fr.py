import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(np.pad(a,3200),language='fr',beam_size=3,word_timestamps=True);s=list(s);W=[w for x in s for w in x.words]
    print(f.split('/')[-1],round(len(a)/16000,1),'s',round(sum(w.probability for w in W)/max(1,len(W)),2),'|',' / '.join(x.text.strip() for x in s),flush=True)
