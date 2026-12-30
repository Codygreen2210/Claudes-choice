import cv2,glob; from PIL import Image,ImageDraw,ImageFont,ImageEnhance
R='/root/vt/ep3/'; W,H=1920,1080; F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',s); out=Image.new('RGB',(W,H)); k=110; xs=[0,640,1280,1920]
P=[('/tmp/ck/th_t_22.png',0),('/tmp/ck/th_g_825.png',0),('/tmp/ck/th_r_561.png',0)]
for i,(f,ox) in enumerate(P):
    im=Image.open(f).convert('RGB'); im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.10)).enhance(1.20); L=Image.new('RGB',(W,H)); L.paste(im,(xs[i]-60+ox,0)); M=Image.new('L',(W,H),0); a=xs[i]+(k/2 if i else -k); b=xs[i+1]+(k/2 if i<2 else k); ImageDraw.Draw(M).polygon([(a,0),(b,0),(b-k,H),(a-k if i else -k,H)],fill=255); out.paste(L,(0,0),M)
d=ImageDraw.Draw(out)
for i in(1,2): x=xs[i]+k/2; d.line([(x,-5),(x-k,H+5)],fill=(255,222,60),width=16)
d.text((960,985),"DON'T DO THAT!",font=F(200),fill=(255,255,255),anchor='ms',stroke_width=18,stroke_fill=(18,12,10))
out.resize((1280,720),Image.LANCZOS).save(R+'What If It Breaks 3 thumbnail.jpg',quality=93)
