import sys
from PIL import Image,ImageDraw
T=sys.argv[2].split(',');w=int(sys.argv[3]) if len(sys.argv)>3 else 400;c=int(sys.argv[4]) if len(sys.argv)>4 else 4
h=w*16//9;r=-(-len(T)//c);S=Image.new('RGB',(w*c,(h+4)*r))
for i,t in enumerate(T):
    im=Image.open(f'essai_{t}.jpg').resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((6,h-16),t,fill=(255,0,0));S.paste(im,((i%c)*w,(i//c)*(h+4)))
S.save(sys.argv[1],quality=88)
