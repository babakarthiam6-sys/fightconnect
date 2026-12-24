import subprocess,numpy as np,sys
U='/root/travail/untrusted/'
for a in sys.argv[1:]:
    s,d,f=a.split(',')[:3];d,f=float(d),float(f);src=U+s+'/source.mp4'
    fr=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().strip(',');n,m=map(int,fr.split('/'));fps=n/m
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(d),'-t',str(f-d),'-i',src,'-vf','scale=96:54,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.uint8).reshape(-1,54,96).astype(np.float32);D=np.abs(np.diff(x,axis=0)).mean((1,2));H=[np.histogram(q,32,(0,255))[0] for q in x]
    h=np.array([np.abs(H[i+1]-H[i]).sum()/5184 for i in range(len(H)-1)])
    print('##',a,round(fps,3),'images',len(x))
    for i in range(len(D)):
        loc=np.median(D[max(0,i-6):i+7])
        if D[i]>5 and D[i]>3.2*loc+1.5:print(f'   coupe à {d+(i+1)/fps:.3f}  (diff {D[i]:.1f}, histo {h[i]:.2f})')
