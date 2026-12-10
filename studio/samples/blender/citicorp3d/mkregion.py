# the region map: the US east coast from Nova Scotia to the Carolinas, centred on Citicorp (lon -73.97, lat 40.76), 2000 km square, 4096 px -> region.png
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math
LON0, LAT0 = -73.97, 40.76; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 111.0
SZ = 4096; SPAN = 2000.0
def px(lon, lat): return (((lon - LON0) * KX / SPAN + 0.5) * SZ, (0.5 - (lat - LAT0) * KY / SPAN) * SZ)
main = [(-60, 55), (-60.0, 47.0), (-61.5, 46.0), (-64.0, 46.2), (-64.8, 45.6), (-66.9, 45.1), (-67.0, 44.6), (-69.0, 44.0), (-70.0, 43.7), (-70.6, 42.65), (-71.0, 42.35), (-70.6, 41.95),
        (-70.05, 42.05), (-70.2, 42.08), (-70.0, 41.8), (-69.95, 41.68), (-70.6, 41.55), (-71.4, 41.45), (-72.0, 41.3), (-73.0, 41.2), (-73.75, 40.86), (-73.93, 40.8),
        (-73.97, 40.71), (-74.02, 40.7), (-74.1, 40.64), (-74.25, 40.5), (-74.0, 40.45), (-74.05, 40.1), (-74.2, 39.7), (-74.4, 39.35), (-74.9, 38.95), (-75.1, 38.8),
        (-75.05, 38.4), (-75.3, 38.0), (-75.7, 37.5), (-75.97, 37.15), (-76.0, 36.95), (-75.95, 36.6), (-75.75, 36.2), (-75.5, 35.6), (-75.53, 35.23), (-76.0, 35.05),
        (-76.7, 34.65), (-77.8, 34.2), (-78.5, 33.85), (-79.2, 33.2), (-79.9, 32.75), (-81.0, 32.0), (-81.4, 30.7), (-81.5, 28.0), (-95, 28.0), (-95, 55)]
li = [(-74.03, 40.62), (-73.93, 40.78), (-73.75, 40.8), (-73.5, 40.9), (-73.0, 40.96), (-72.6, 40.98), (-72.3, 41.1), (-71.86, 41.07), (-72.4, 40.84), (-72.9, 40.73), (-73.5, 40.6), (-73.95, 40.57)]
ns = [(-66.2, 44.4), (-65.5, 43.7), (-64.5, 44.0), (-63.5, 44.5), (-61.5, 45.1), (-60.0, 45.8), (-61.0, 46.3), (-63.5, 45.8), (-64.4, 45.3), (-65.8, 44.9)]
mvy = [(-70.8, 41.45), (-70.45, 41.45), (-70.6, 41.35)]; nan = [(-70.2, 41.3), (-69.95, 41.27), (-70.1, 41.24)]
ches = [(-76.0, 36.95), (-75.97, 37.15), (-76.05, 37.9), (-76.3, 38.4), (-76.3, 39.2), (-76.1, 39.5), (-76.45, 39.25), (-76.4, 38.3), (-76.3, 37.8), (-76.35, 37.1)]
dela = [(-74.9, 38.95), (-75.1, 38.8), (-75.4, 39.1), (-75.55, 39.45), (-75.35, 39.45), (-75.0, 39.2)]
sound = [(-70.0, 41.62), (-70.6, 41.55), (-71.4, 41.45), (-71.5, 41.75), (-71.1, 41.7), (-70.5, 41.7)]   # Buzzards/Narragansett notch
m = Image.new('L', (SZ, SZ), 0); d = ImageDraw.Draw(m)
for poly in (main, li, ns, mvy, nan): d.polygon([px(*p) for p in poly], fill=255)
for poly in (ches, dela): d.polygon([px(*p) for p in poly], fill=0)
a = np.array(m.filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255
yy, xx = np.mgrid[0:SZ, 0:SZ]; xk = (xx / SZ - 0.5) * SPAN; yk = (0.5 - yy / SZ) * SPAN
def fbm(oct=6, seed=0, base=3):
    r = np.random.default_rng(seed); o = np.zeros((SZ, SZ), np.float32); w = 0
    for k in range(oct):
        n = 2 ** (k + base); g = r.random((n + 1, n + 1)).astype(np.float32)
        o += np.array(Image.fromarray((g * 255).astype(np.uint8)).resize((SZ, SZ), Image.BICUBIC), np.float32) / 255 / (1.7 ** k); w += 1 / (1.7 ** k)
    return o / w
n1 = fbm(7, 1); n2 = fbm(7, 2); n3 = fbm(5, 3, 6)
land = np.stack([0.055 + 0.05 * n1, 0.085 + 0.06 * n1, 0.04 + 0.02 * n2], -1) * (0.75 + 0.5 * n3[..., None])
city = np.exp(-((xk / 30) ** 2 + (yk / 26) ** 2)) + 0.45 * np.exp(-(((xk + 85) / 16) ** 2 + ((yk + 205) / 16) ** 2)) + 0.5 * np.exp(-(((xk - 207) / 18) ** 2 + ((yk - 175) / 18) ** 2))
city = np.clip(city * (0.6 + 0.8 * n3), 0, 1)
land = land * (1 - city[..., None] * 0.8) + np.array([0.2, 0.19, 0.18])[None, None] * city[..., None] * 0.8
sea = np.stack([0.006 + 0.004 * n1, 0.03 + 0.01 * n1, 0.07 + 0.015 * n2], -1)
shelf = np.array(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255   # shallow shelf water along the coast
sea = sea + np.array([0.01, 0.035, 0.04])[None, None] * shelf[..., None] * 1.5
col = land * a[..., None] + sea * (1 - a[..., None])
Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save('region.png')
print('region.png ok')
