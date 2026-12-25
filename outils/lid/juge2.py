#!/usr/bin/env python3
"""2e juge de langue, indépendant de Whisper : ECAPA-TDNN VoxLingua107 (SpeechBrain, Apache-2.0). juge2.py FICHIER... ; ou depuis Python : note(y16k) -> {langue: proba}"""
import sys,os,subprocess,numpy as np
sys.path.insert(0,'/root/outils/lid/libs')
import torch
torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS','2')))
_M=None
def modele():
    global _M
    if _M is None:
        from speechbrain.lobes.models.ECAPA_TDNN import ECAPA_TDNN
        from speechbrain.lobes.features import Fbank
        from speechbrain.processing.features import InputNormalization
        D='/root/outils/lid/modele/';fb=Fbank(n_mels=60);no=InputNormalization(norm_type='sentence',std_norm=False);e=ECAPA_TDNN(input_size=60,channels=[1024,1024,1024,1024,3072],kernel_sizes=[5,3,3,3,1],dilations=[1,2,3,4,1],attention_channels=128,lin_neurons=256);e.load_state_dict(torch.load(D+'embedding_model.ckpt',map_location='cpu'));e.eval()
        from speechbrain.lobes.models.Xvector import Classifier
        c=Classifier(input_shape=[None,None,256],activation=torch.nn.LeakyReLU,lin_blocks=1,lin_neurons=512,out_neurons=107);c.load_state_dict(torch.load(D+'classifier.ckpt',map_location='cpu'));c.eval();L={}
        for l in open(D+'label_encoder.txt',encoding='utf8'):
            if '=>' in l and l.startswith("'") and not l.startswith("'starting"):k,v=l.split('=>');L[int(v)]=k.strip().strip("'").split(':')[0]
        _M=(fb,no,e,c,L)
    return _M
def note(y):
    fb,no,e,c,L=modele()
    with torch.no_grad():
        x=torch.tensor(np.asarray(y,np.float32))[None];f=no(fb(x),torch.ones(1));z=e(f,torch.ones(1));p=torch.exp(c(z)).reshape(-1).numpy()
    return {L.get(i,str(i)):float(q) for i,q in enumerate(p)}
if __name__=='__main__':
    for f in sys.argv[1:]:
        y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy();d=note(y);print(f.split('/')[-1],sorted(((round(v,3),k) for k,v in d.items()),reverse=True)[:4])
