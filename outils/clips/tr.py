import subprocess,numpy as np,sys
from faster_whisper import WhisperModel
M=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
U='/root/travail/untrusted/'
for a in sys.argv[1:]:
    s,d,f=a.split(',')[:3];d,f=float(d),float(f)
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(d),'-t',str(f-d),'-i',U+s+'/source.mp4','-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.float32)
    S,i=M.transcribe(x,word_timestamps=True,condition_on_previous_text=False,vad_filter=False,beam_size=2)
    print('##',a,i.language,round(i.language_probability,2),flush=True)
    for q in S:print(f'{d+q.start:.1f}-{d+q.end:.1f} ns{q.no_speech_prob:.2f} {q.text.strip()}',flush=True)
