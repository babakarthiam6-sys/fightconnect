from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
def f(s):return ImageFont.truetype(F,s)
G=(31,61,51);C=(251,248,243);O=(217,154,43)
for k in('10','7','7g'):
    W,H=720,1440;im=Image.new('RGB',(W,H),(238,232,222));d=ImageDraw.Draw(im);n=k[:2] if k=='10' else '7'
    d.text((60,62),'9:41',font=f(44),fill=(30,30,30),anchor='lm')
    d.rounded_rectangle((40,250,680,1130),50,fill=G)
    d.text((360,345),'Café de Paco',font=f(76),fill=C,anchor='mm')
    a,b=f(92),f(46);t1=n+' sellos';w=d.textlength(t1,font=a)
    d.text((360,452),t1,font=a,fill=(246,214,140),anchor='mm')
    if k=='7g':d.rounded_rectangle((80,930,640,1075),40,fill=O);d.text((360,1002),'¡Bocata gratis!',font=f(70),fill=G,anchor='mm')
    else:
        d.text((360,965 if k=='7' else 1000),'= 1 bocata gratis',font=f(56),fill=C,anchor='mm')
        if k=='7':d.text((360,1050),'1 sello al día',font=f(46),fill=(205,220,210),anchor='mm')
    im.save(f'tex/tel{k}.png')
im=Image.new('RGB',(850,550),(250,243,228));d=ImageDraw.Draw(im)   # carte en papier
d.rounded_rectangle((18,18,831,531),30,outline=G,width=8)
d.text((425,95),'Café de Paco',font=f(84),fill=G,anchor='mm');d.text((425,180),'10 sellos = 1 bocata gratis',font=f(46),fill=(150,96,30),anchor='mm')
for i in range(10):
    x=425+(i%5-2)*145;y=290+(i//5)*140;d.ellipse((x-56,y-56,x+56,y+56),outline=G,width=6);d.text((x,y),str(i+1),font=f(46),fill=(120,140,130),anchor='mm')
im.save('tex/papel.png')
im=Image.new('RGB',(900,560),(38,34,32));d=ImageDraw.Draw(im)
d.text((450,120),'CAFÉ DE PACO',font=f(92),fill=(246,214,140),anchor='mm')
for i,t in enumerate(['Bocata de tortilla','Tostada','Café con leche']):d.text((450,255+i*100),t,font=f(66),fill=(235,230,220),anchor='mm')
im.save('tex/menu.png')
