#!/usr/bin/env python3
"""Quand whisper hésite : un 2e modèle (wav2vec2 français, lettre par lettre) dit ce qu'il entend VRAIMENT, puis note des phrases candidates.
Usage : mots_flous.py VOIX.wav DECALAGE A-B "candidate 1" "candidate 2" …   (VOIX = sortie d'isoler_voix.py, DECALAGE = seconde de départ)"""
import sys,subprocess,numpy as np,torch,re,unicodedata
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
N='bofenghuang/asr-wav2vec2-ctc-french'
f,dec,ab,*C=sys.argv[1:];a,b=map(float,ab.split('-'));dec=float(dec)
r=subprocess.run(['ffmpeg','-v','error','-ss',str(a-dec),'-t',str(b-a),'-i',f,'-af','pan=mono|c0=0.5*c0+0.5*c1,dynaudnorm=f=150:g=9','-ar','16000','-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(r,np.float32);P=Wav2Vec2Processor.from_pretrained(N);M=Wav2Vec2ForCTC.from_pretrained(N).eval()
i=P(x,sampling_rate=16000,return_tensors='pt')
with torch.no_grad():L=M(**i).logits.log_softmax(-1)[0]
ids=L.argmax(-1).tolist();V=P.tokenizer.convert_ids_to_tokens(range(L.shape[1]));bl=P.tokenizer.pad_token_id
o='';p=None
for k,t in enumerate(ids):
    if t!=p and t!=bl:o+=V[t].replace('|',' ')
    p=t
print('entendu :',o)
for c in C:
    s=c.lower().replace('’',"'");s=re.sub(r"[^\w' -]",'',s).replace(' ','|');t=[V.index(ch) for ch in s if ch in V]
    l=torch.nn.functional.ctc_loss(L[:,None],torch.tensor([t]),torch.tensor([L.shape[0]]),torch.tensor([len(t)]),blank=bl,reduction='sum').item()
    print(f'{l:8.1f}  ({l/len(t):.2f}/lettre)  {c}')
