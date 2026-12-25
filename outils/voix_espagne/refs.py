# Références : vrais Espagnols. Dave = domaine public (CC0, voix donnée pour la synthèse) ; Sharvard F = CC BY 3.0. On les transforme (hauteur + timbre) : personne de réel n'est imité.
import subprocess,glob,os,numpy as np,soundfile as sf,pyworld as pw,json
D='/root/travail/untrusted/voix_es/'
def lis(f,sr=24000,af=None):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def coupe(x,sr=24000):
    e=np.convolve(np.abs(x),np.ones(480)/480,'same');k=np.flatnonzero(e>.006);return x[max(0,k[0]-1200):k[-1]+2400] if len(k) else x[:0]
def f0(x):
    f,t=pw.harvest(x.astype(np.float64),24000,f0_floor=70,f0_ceil=500,frame_period=10);f=f[f>0];return (np.median(f),np.std(12*np.log2(f/np.median(f)))) if len(f)>20 else (0,0)
def note(f):
    x=coupe(lis(f));d=len(x)/24000;m,s=f0(x);e=np.sort(np.abs(x));return x,d,m,s
import sys
T={}
for g,pat in (('exc','0000000001_0_02*'),('que','0000000001_0_01*'),('gen','0000000001_0*General*'),('tous','*')):
    F=sorted(glob.glob(D+'dave_x/'+pat+'.webm'));T[g]=F
print({k:len(v) for k,v in T.items()},sorted({os.path.basename(f)[:20] for f in T['tous']})[:12])
R=[]
for f in T['exc'][:70]:
    x,d,m,s=note(f)
    if 1.6<d<4.6:R.append((round(float(s),2),round(float(m)),round(d,1),os.path.basename(f),open(f[:-5]+'.txt',encoding='utf8').read().strip()))
R.sort(reverse=True)
for r in R[:12]:print(r)
S=[]
for i in range(1,60):
    f=D+f'sh_f/s{i:03d}.wav';x,d,m,s=note(f);S.append((round(float(s),2),round(float(m)),round(d,1),i))
S.sort(reverse=True);print(S[:12])
