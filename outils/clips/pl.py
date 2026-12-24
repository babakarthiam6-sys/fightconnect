import subprocess,sys,cv2,numpy as np
# pl.py source sortie colonnes largeur t1 t2 … : images exactes, avec règle des x (tous les 200 px)
s,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);T=[float(t) for t in sys.argv[5:]];I=[]
g=1.0
for t in T:
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.4f}','-i','/root/travail/untrusted/'+s+'/source.mp4','-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
    i=cv2.imdecode(np.frombuffer(r,np.uint8),1);H,W=i.shape[:2]
    if W/H>1.5 and i[:100].mean()<4:i=i[132:948]
    if i.mean()<45:i=cv2.LUT(i,((np.arange(256)/255)**(1/1.6)*255).astype(np.uint8))
    for x in range(0,W,200):cv2.line(i,(x,0),(x,14 if x%1000 else 30),(0,255,255),3);cv2.putText(i,str(x),(x+4,44),0,.9,(0,255,255),2)
    cv2.putText(i,f'{t:.2f}',(W-190,i.shape[0]-20),0,1.6,(0,255,0),4);I.append(cv2.resize(i,(w,int(i.shape[0]*w/W)),interpolation=cv2.INTER_AREA))
h=max(i.shape[0] for i in I);R=(len(I)+c-1)//c;S=np.zeros((R*h,c*w,3),np.uint8)
for k,i in enumerate(I):y,x=(k//c)*h,(k%c)*w;S[y:y+i.shape[0],x:x+w]=i
cv2.imwrite(o,S,[1,88]);print(o,S.shape)
