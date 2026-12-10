# Hurricane Ella from above: a spiral of cloud bands round a clear eye (RGBA, white with alpha) -> hurricane.png; the strike sign -> strike.png
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math
N = 2048; yy, xx = np.mgrid[0:N, 0:N]; x = (xx / N - 0.5) * 2; y = (0.5 - yy / N) * 2
r = np.sqrt(x * x + y * y) + 1e-6; th = np.arctan2(y, x)
rng = np.random.default_rng(5)
def fbm(oct=6, base=3, seed=0):
    g = np.random.default_rng(seed); o = np.zeros((N, N), np.float32); w = 0
    for k in range(oct):
        n = 2 ** (k + base); a = g.random((n + 1, n + 1)).astype(np.float32)
        o += np.array(Image.fromarray((a * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), np.float32) / 255 / (1.8 ** k); w += 1 / (1.8 ** k)
    return o / w
n1 = fbm(7, 3, 1); n2 = fbm(7, 4, 2)
# log-spiral bands wound counter-clockwise (northern hemisphere), arms trail outward
arms = 0.5 + 0.5 * np.cos(2.0 * (th + 2.2 * np.log(r / 0.05)) + 2.0 * n1)
dense = np.exp(-((r - 0.16) / 0.13) ** 2) * 1.1 + np.exp(-((r - 0.08) / 0.05) ** 2) * 1.4          # the central dense overcast and the eyewall
a = dense + np.clip(arms * 1.4 - 0.45, 0, 1) * np.clip(1.15 - r, 0, 1) * (0.7 + 0.6 * n2)
a = a * np.clip((r - 0.035) / 0.03, 0, 1)                                                        # the eye
a = a * (0.75 + 0.5 * n2) * np.clip((1.0 - r) / 0.25, 0, 1)
a = np.clip(a, 0, 1) ** 0.9
shade = np.clip(0.8 + 0.25 * n1 - 0.15 * np.exp(-((r - 0.06) / 0.04) ** 2), 0, 1)
rgba = np.dstack([shade * 255, shade * 255, (shade * 0.98 + 0.02) * 255, a * 255]).astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save('hurricane.png')
# the newsstand sign
def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
im = Image.new('RGB', (1024, 512), (238, 232, 214)); d = ImageDraw.Draw(im)
d.rectangle((12, 12, 1012, 500), outline=(30, 30, 30), width=10)
for i, (t, s, c) in enumerate((('NO PAPERS', 150, (20, 20, 20)), ('NEWSPAPER STRIKE', 92, (180, 25, 20)))):
    w = d.textlength(t, font=font(s)); d.text(((1024 - w) / 2, 60 + 220 * i), t, fill=c, font=font(s))
im.save('strike.png'); print('ok')
