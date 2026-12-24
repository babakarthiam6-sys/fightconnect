import sys,glob
from PIL import Image,ImageDraw
L=sorted(glob.glob('pl/*.jpg'));w=int(sys.argv[1]);c=int(sys.argv[2]);S=sys.argv[3];a,b=(int(x) for x in sys.argv[4].split('-'));L=[l for l in L if a<=int(l[3:-4].split('_')[0])<=b];h=w*16//9;r=-(-len(L)//c);I=Image.new('RGB',(w*c,h*r))
for i,l in enumerate(L):
    m=Image.open(l).resize((w,h),Image.LANCZOS);d=ImageDraw.Draw(m);d.rectangle((0,0,60,26),fill=(0,0,0));d.text((6,6),l[3:-4],fill=(255,255,0));I.paste(m,((i%c)*w,(i//c)*h))
I.save(S,quality=87)
