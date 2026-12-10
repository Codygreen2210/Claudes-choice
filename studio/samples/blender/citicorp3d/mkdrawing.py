# the engineer's drawing on the drafting board: pencil elevation of the tower (V braces), the floor plan with the stilts at mid-side, and wind arrows.
# draw_0.png plain, draw_1.png wind straight at a face, draw_2.png wind at a corner (red pencil), draw_3.png + his hand math   (2048 x 1448, paper)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math, random
W, H = 2048, 1448
def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
rng = np.random.default_rng(4)
paper = (np.array([238, 234, 222], np.float32)[None, None] + rng.normal(0, 3, (H, W, 1))).clip(0, 255).astype(np.uint8)
base = Image.fromarray(paper.repeat(1, 2) if paper.shape[2] == 1 else paper)
base = Image.fromarray(np.repeat(paper, 3, axis=2)[:, :, :3]) if paper.shape[2] == 1 else base
d = ImageDraw.Draw(base); PEN = (70, 72, 80); RED = (190, 40, 30)
def wob(p, q, w=3, col=PEN):
    # a slightly wobbly pencil line
    n = 6; pts = [(p[0] + (q[0] - p[0]) * i / n + random.uniform(-1.2, 1.2), p[1] + (q[1] - p[1]) * i / n + random.uniform(-1.2, 1.2)) for i in range(n + 1)]
    d.line(pts, fill=col, width=w)
random.seed(2)
# border and title block
d.rectangle((40, 40, W - 40, H - 40), outline=PEN, width=4); d.rectangle((W - 640, H - 220, W - 40, H - 40), outline=PEN, width=3)
d.text((W - 610, H - 205), 'CITICORP CENTER', fill=PEN, font=font(48)); d.text((W - 610, H - 140), 'STRUCTURAL FRAME', fill=PEN, font=font(36)); d.text((W - 610, H - 92), 'ELEVATION + PLAN', fill=PEN, font=font(30))
# the elevation (left): stilts, body, sloped top, six tiers of V's
ex0, ex1 = 180, 620; ez0, ez1 = 1300, 160                # ground .. top of the high side
s_ = (ez0 - ez1) / 279.0
def Z(z): return ez0 - z * s_
wob((ex0 - 80, Z(0)), (ex1 + 80, Z(0)), 3)
cx = (ex0 + ex1) / 2
for x_ in (cx - 20, cx + 20): wob((x_, Z(0)), (x_, Z(35)), 3)
wob((ex0, Z(35)), (ex1, Z(35)), 3); wob((ex0, Z(35)), (ex0, Z(231)), 3); wob((ex1, Z(35)), (ex1, Z(279)), 3); wob((ex0, Z(231)), (ex1, Z(279)), 3)
for k in range(6):
    zb = 35 + 30.4 * k; zt = zb + 30.4
    wob((ex0 + 6, Z(zt)), (cx, Z(zb)), 4); wob((ex1 - 6, Z(zt)), (cx, Z(zb)), 4); wob((cx, Z(zb)), (cx, Z(zt)), 2)
d.text((ex0 - 20, Z(0) + 20), 'ELEVATION', fill=PEN, font=font(36))
# the plan (right): the square, the core, stilts at mid-side
px0, py0, ps = 1000, 330, 560
d.rectangle((px0, py0, px0 + ps, py0 + ps), outline=PEN, width=4); d.rectangle((px0 + ps * 0.33, py0 + ps * 0.33, px0 + ps * 0.67, py0 + ps * 0.67), outline=PEN, width=3)
for (u, v) in ((0.5, 0.0), (0.5, 1.0), (0.0, 0.5), (1.0, 0.5)):
    c = (px0 + u * ps, py0 + v * ps); d.rectangle((c[0] - 40, c[1] - 40, c[0] + 40, c[1] + 40), fill=(60, 62, 70))
d.text((px0, py0 + ps + 30), 'PLAN', fill=PEN, font=font(36))
base.save('draw_0.png')
def arrow(img, p, q, col, w=10, label=None, lp=None, fs=40):
    dd = ImageDraw.Draw(img); dd.line([p, q], fill=col, width=w); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for s in (-1, 1): dd.line([q, (q[0] - 46 * math.cos(a + s * 0.45), q[1] - 46 * math.sin(a + s * 0.45))], fill=col, width=w)
    if label: dd.text(lp, label, fill=col, font=font(fs))
im1 = base.copy()
for k in range(3): arrow(im1, (px0 - 330, py0 + 140 + 140 * k), (px0 - 40, py0 + 140 + 140 * k), PEN, 8)
ImageDraw.Draw(im1).text((px0 - 340, py0 + 40), 'WIND', fill=PEN, font=font(44))
im1.save('draw_1.png')
im2 = im1.copy()
for k in (-1, 0, 1):                                  # three parallel arrows at 45 degrees: onto the top face, the corner, the right face
    sx, sy = px0 + ps + 280 + k * 90, py0 - 280 + k * 90
    hits = []
    t1 = py0 - sy
    if t1 > 0 and px0 <= sx - t1 <= px0 + ps: hits.append(t1)
    t2 = sx - (px0 + ps)
    if t2 > 0 and py0 <= sy + t2 <= py0 + ps: hits.append(t2)
    tt = min(hits) - 14
    arrow(im2, (sx, sy), (sx - tt, sy + tt), RED, 10)
ImageDraw.Draw(im2).text((px0 + ps + 30, py0 + 380), 'CORNER WIND?', fill=RED, font=font(46))
im2.save('draw_2.png')
im3 = im2.copy(); d3 = ImageDraw.Draw(im3); f = font(42)
for i, ln in enumerate(['wind on 2 faces at once', 'braces: load up', 'joints: BOLTED', 'check  ->  ???']):
    d3.text((1000, 1000 + 62 * i), ln, fill=RED if i >= 2 else PEN, font=f)
d3.ellipse((1170, 1112, 1370, 1182), outline=RED, width=5)
im3.save('draw_3.png')
print('ok')
