# the king's letter (a plane in the water, line 10): old paper, a few handwritten lines, a red wax seal.  python3 mkletter.py -> letter.png
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, random
W, H = 900, 1200; rnd = np.random.default_rng(4)
base = np.zeros((H, W, 3)); base[:] = (0.86, 0.77, 0.58)
n = rnd.normal(0, 1, (H // 8, W // 8)); n = np.array(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)) / 255.0
yy, xx = np.mgrid[0:H, 0:W]; edge = np.minimum.reduce([xx, yy, W - xx, H - yy]) / 90.0
base *= (0.86 + 0.18 * n[..., None]) * np.clip(0.75 + 0.25 * edge, 0.7, 1.0)[..., None]
im = Image.fromarray((np.clip(base, 0, 1) * 255).astype('uint8')); d = ImageDraw.Draw(im)
fi = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
f1 = ImageFont.truetype(fi, 74); f2 = ImageFont.truetype(fi, 52)
ink = (40, 26, 14)
d.text((90, 150), 'Anno 1628', font=f2, fill=ink)
for k, line in enumerate(['Find the', 'guilty man.']):
    d.text((110, 380 + k * 120), line, font=f1, fill=ink)
d.text((430, 820), 'Gustavus', font=f2, fill=ink)
d.line([(430, 900), (800, 880)], fill=ink, width=4)
cx, cy = 230, 960; d.ellipse([cx - 85, cy - 85, cx + 85, cy + 85], fill=(130, 18, 14)); d.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], outline=(95, 10, 8), width=6)
d.text((cx - 22, cy - 40), 'G', font=f1, fill=(95, 10, 8))
im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save('letter.png'); print('letter.png')
