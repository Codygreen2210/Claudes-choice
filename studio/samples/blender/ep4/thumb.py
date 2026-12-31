import glob,os; from PIL import Image,ImageDraw,ImageFont,ImageEnhance
W,H=1920,1080; F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',s); f=max(glob.glob('/tmp/ck/tF_*.png'),key=os.path.getmtime); im=Image.open(f).convert('RGB'); im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.12)).enhance(1.25); d=ImageDraw.Draw(im); INK=(18,12,10)
d.text((1015,300),"DON'T",font=F(250),fill=(255,255,255),anchor='ls',stroke_width=22,stroke_fill=INK); d.text((1015,490),"SWERVE!",font=F(168),fill=(255,222,60),anchor='ls',stroke_width=22,stroke_fill=INK)
im.resize((1280,720),Image.LANCZOS).save('/root/vt/ep4/What If It Breaks 4 thumbnail.jpg',quality=93)
