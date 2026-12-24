# Assemble les 5 morceaux en une seule narration : bords propres, pauses raccourcies (jamais au milieu d'un mot), même niveau. python3 assembler.py 3,3,3,3,3
import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfiltfilt
S=sys.argv[1].split(',');SR=48000;O=[];PMAX=float(sys.argv[2]) if len(sys.argv)>2 else .52
for i,s in enumerate(S):
    x,r=sf.read(f'vq/R{i}_{s}.wav');x=resample_poly(x,SR//1000,r//1000);x=sosfiltfilt(butter(2,65,'high',fs=SR,output='sos'),x)
    h=240;e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')[::h]+1e-14);d=20*np.log10(e/np.percentile(e,95));on=d>-38
    k=np.where(on)[0];a=max(0,k[0]*h-int(.03*SR));b=len(x) if len(x)-k[-1]*h<.45*SR else k[-1]*h+int(.45*SR);x=x[a:b];on=on[a//h:b//h+1]
    # pauses internes : gardées, mais plafonnées à PMAX
    j=0;P=[]
    while j<len(on):
        if not on[j]:
            q=j
            while q<len(on) and not on[q]:q+=1
            if (q-j)*h/SR>PMAX and j>0 and q<len(on):P.append((j*h,q*h))
            j=q
        else:j+=1
    y=[];p=0;n=int(.012*SR);f=np.linspace(0,1,n)
    for u,v in P:
        m=int(PMAX*SR/2);A=x[p:u+m].copy();B0=v-m;A[-n:]*=f[::-1];y.append(A);p=B0;x[p:p+n]*=f
    y.append(x[p:]);x=np.concatenate(y);v=x[np.abs(x)>.02];x=x*.13/np.sqrt((v**2).mean());x[:n]*=f;m2=int(.10*SR);x[-m2:]*=np.linspace(1,0,m2)**1.5
    O+=[x,np.zeros(int((.26 if i<4 else .02)*SR))];print(i,s,round(len(x)/SR,2),'s, pauses raccourcies :',[(round(u/SR,2),round((v-u)/SR,2)) for u,v in P])
x=np.concatenate([np.zeros(int(.10*SR))]+O);x*=min(1,.92/np.abs(x).max());sf.write('voix_notre.wav',x,SR);print('total',round(len(x)/SR,2),'s')
