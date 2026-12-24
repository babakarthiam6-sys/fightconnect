# ce qu'une oreille comprend de chaque voix : mots reconnus, confiance, débit
import sys,glob,re,unicodedata,difflib,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
REF="Dans cette ville, on naît avec un nombre de mots. Moi, je suis né avec un mot. Un seul. Alors je n'ai jamais parlé. Même pas pour dire maman."
def n(s):
    s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if unicodedata.category(c)!='Mn');return re.findall(r'[a-z0-9]+',s)
for f in sys.argv[1:]:
    seg,info=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32),language='fr',beam_size=3,word_timestamps=True);seg=list(seg)
    t=' '.join(s.text.strip() for s in seg);W=[w for s in seg for w in s.words]
    r=difflib.SequenceMatcher(None,n(REF),n(t)).ratio()
    print(f,'fidélité',round(r,2),'confiance',round(sum(w.probability for w in W)/max(1,len(W)),2),'|',t,flush=True)
