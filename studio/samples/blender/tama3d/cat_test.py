# Turnaround of the Tama model: python3 cat_test.py OUTDIR
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pastel_toon')); sys.path.insert(0, HERE)
from toonlib import *
import cat as C
out = sys.argv[1]
s = reset(); s.cycles.samples = 16
s.render.resolution_x = 600; s.render.resolution_y = 600
sky('#cfe6f7', '#fbe9ef'); sun((math.radians(50), 0, math.radians(-30)), 3.0)
prim('cyl', (0, 0, -0.02), (3, 3, 0.02), mat=toon('floor', '#ece4f4'), outline=False, seg=64)
T = C.Cat('tama'); T.pose(0.4, look=(0.15, -0.05), blink=0.0)
cam = camera(50)
for i, (az, el, d, tgt) in enumerate(((0, 10, 1.05, 0.25), (35, 12, 1.05, 0.25), (90, 8, 1.1, 0.22), (180, 15, 1.1, 0.22), (0, 4, 0.5, 0.34), (-35, 18, 1.05, 0.25))):
    a = math.radians(az); e = math.radians(el)
    look(cam, V(-d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), tgt + d * math.sin(e)), V(0, 0, tgt))
    s.render.filepath = os.path.join(out, 'v%d.png' % i); bpy.ops.render.render(write_still=True)
