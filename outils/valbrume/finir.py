# étalonnage de fin : ombres froides, lumières dorées, un peu plus de contraste et de netteté. python3 finir.py ENTREE.png SORTIE.png
import sys,numpy as np,cv2
a=cv2.imread(sys.argv[1]).astype(np.float32)[...,::-1]/255;L=(a@[.2126,.7152,.0722])[...,None]
h=np.clip((L-.35)/.5,0,1)**1.2;b=np.clip((.42-L)/.42,0,1)**1.1
a=a*(1+h*np.array([.060,.012,-.066]))*(1+b*np.array([-.055,.000,.035]))
a=L*(1-1.13)+a*1.13                                   # saturation
x=np.clip(a,0,1);a=x+(x*x*(3-2*x)-x)*.22              # courbe en S douce
g=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.1*a.shape[1]/1080);a=a+(a-g)*.45
cv2.imwrite(sys.argv[2],(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,::-1])
