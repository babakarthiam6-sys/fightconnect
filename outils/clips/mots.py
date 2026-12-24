import subprocess,numpy as np,sys
from faster_whisper import WhisperModel
M=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
SRC={k:'/root/travail/untrusted/'+v+'/source.mp4' for k,v in dict(dmz='dmz',wb='worldbuilder',tgs='tgs',s1='saison1',co='coree',hi='histoire',ri='ricochet',br='briefing',cu='culling').items()}
for a in sys.argv[1:]:
    s,d,f=a.split(',');d,f=float(d),float(f)
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(d),'-t',str(f-d),'-i',SRC[s],'-vn','-af','highpass=f=180,loudnorm=I=-16','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.float32);S,_=M.transcribe(x,language='en',word_timestamps=True,condition_on_previous_text=False,vad_filter=False)
    print('##',a)
    for s_ in S:print(' '.join(f'{w.word.strip()}[{d+w.start:.2f}-{d+w.end:.2f}]' for w in s_.words))
