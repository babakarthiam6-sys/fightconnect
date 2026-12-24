# cherche les passages SANS voix et avec du son (musique/ambiance) pour servir de lit sonore
import subprocess,numpy as np
from faster_whisper.vad import get_speech_timestamps,VadOptions
for s in ['dmz','worldbuilder','saison1','coree','histoire','ricochet','briefing','culling','tgs']:
    r=subprocess.run(['ffmpeg','-v','error','-i',f'/root/travail/untrusted/{s}/source.mp4','-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.float32)
    if not len(x):print(s,'pas de son');continue
    sp=get_speech_timestamps(x,VadOptions(threshold=.35,min_silence_duration_ms=300,speech_pad_ms=100))
    t=0;out=[]
    for a in sp+[dict(start=len(x),end=len(x))]:
        g=(a['start']-t)/16000
        if g>=3.5:
            y=x[t:a['start']];n=8000;k=len(y)//n;e=20*np.log10(np.sqrt((y[:k*n].reshape(k,n)**2).mean(1))+1e-6)
            out.append(f"{t/16000:.1f}-{a['start']/16000:.1f} ({g:.0f}s, {np.median(e):.0f} dB, ecart {np.percentile(e,90)-np.percentile(e,10):.0f})")
        t=a['end']
    print(s,round(len(x)/16000),'s :',' | '.join(out))
