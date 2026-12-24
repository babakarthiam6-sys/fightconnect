import onnx_asr,sys,subprocess,numpy as np
m=onnx_asr.load_model('nemo-parakeet-tdt-0.6b-v3',quantization='int8',cpu_preprocessing=True) if False else onnx_asr.load_model('nemo-parakeet-tdt-0.6b-v3',quantization='int8')
f,dec=sys.argv[1],float(sys.argv[2])
for a in sys.argv[3:]:
    d,t=map(float,a.split('-'))
    for n,af in (('nette','pan=mono|c0=0.5*c0+0.5*c1,dynaudnorm=f=150:g=9'),('brute','pan=mono|c0=0.5*c0+0.5*c1')):
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(d-dec),'-t',str(t-d),'-i',f,'-af',af,'-ar','16000','-f','f32le','-'],capture_output=True).stdout
        print(a,n,':',m.recognize(np.frombuffer(r,np.float32),sample_rate=16000),flush=True)
