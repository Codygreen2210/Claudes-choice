from PIL import Image,ImageDraw,ImageFont,ImageEnhance
W,H=1920,1080; F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',s); out=Image.new('RGB',(W,H)); k=110
P=[('th_ski3d_30',1.05,(-10,-30),0),('th_coaster3d_1185',1.18,(-60,-70),1),('th_para_60',1.55,(-250,-215),2)]; xs=[0,640,1280,1920]
for n,z,(ox,oy),i in P:
    im=Image.open(f'/tmp/ck/{n}.png').convert('RGB'); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS); im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.18); L=Image.new('RGB',(W,H)); L.paste(im,(xs[i]+ox,oy)); M=Image.new('L',(W,H),0); a=xs[i]+(k/2 if i else -k); b=xs[i+1]+(k/2 if i<2 else k); ImageDraw.Draw(M).polygon([(a,0),(b,0),(b-k,H),(a-k if i else -k,H)],fill=255); out.paste(L,(0,0),M)
d=ImageDraw.Draw(out)
for i in(1,2): x=xs[i]+k/2; d.line([(x,-5),(x-k,H+5)],fill=(255,222,60),width=16)
d.text((960,970),'IT BROKE. NOW WHAT?',font=F(152),fill=(255,255,255),anchor='ms',stroke_width=16,stroke_fill=(18,12,10))
out.resize((1280,720),Image.LANCZOS).save('/root/vt/fall/3 Ways To Fall thumbnail.jpg',quality=93)
