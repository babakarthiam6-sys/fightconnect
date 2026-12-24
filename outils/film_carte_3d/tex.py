from PIL import Image,ImageDraw,ImageFont
import qrcode
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
def f(s):return ImageFont.truetype(F,s)
G=(31,61,51);C=(251,248,243);O=(217,154,43)
q=qrcode.QRCode(border=2,box_size=16);q.add_data('https://sello-fidelidad.vercel.app');q.make();qi=q.make_image(fill_color=G,back_color='white').convert('RGB').resize((560,560),0)
im=Image.new('RGB',(720,960),G);d=ImageDraw.Draw(im)
d.text((360,95),'TU TARJETA',font=f(84),fill=C,anchor='mm');d.rounded_rectangle((60,175,660,775),40,fill='white');im.paste(qi,(80,195))
d.text((360,868),'¡Escanéame!',font=f(88),fill=(246,214,140),anchor='mm');im.save('tex/qr.png')
for k in(0,1):
    W,H=720,1440;im=Image.new('RGB',(W,H),(238,232,222));d=ImageDraw.Draw(im)
    d.text((60,62),'9:41',font=f(44),fill=(30,30,30),anchor='lm')
    d.rounded_rectangle((40,250,680,1130),50,fill=G)
    d.text((360,345),'Café de Paco',font=f(76),fill=C,anchor='mm')
    d.text((360,440),'9 cafés y el 10.º, gratis',font=f(42),fill=(205,220,210),anchor='mm')
    for i in range(10):
        x=360+(i%5-2)*118;y=640+(i//5)*150;d.ellipse((x-48,y-48,x+48,y+48),outline=(120,150,138),width=5)
        d.text((x,y),str(i+1),font=f(38),fill=(120,150,138),anchor='mm')
    if k:
        d.rounded_rectangle((80,930,640,1075),40,fill=O);d.text((360,1002),'¡Café gratis!',font=f(74),fill=G,anchor='mm')
    else:d.text((360,1002),'Un sello por café',font=f(48),fill=C,anchor='mm')
    im.save(f'tex/tel{k}.png')
im=Image.new('RGB',(900,560),(38,34,32));d=ImageDraw.Draw(im)
d.text((450,120),'CAFÉ DE PACO',font=f(92),fill=(246,214,140),anchor='mm')
for i,t in enumerate(['Café con leche','Cortado','Tostada']):d.text((450,255+i*100),t,font=f(66),fill=(235,230,220),anchor='mm')
im.save('tex/menu.png')
