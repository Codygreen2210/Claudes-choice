# Sample 2: pastel town square - a cartoon kid waves, balloons drift up, fountain splashes. Usage: python3 town.py OUTDIR [F0 F1] [--scale S] [--samples N]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
out = sys.argv[1]; F0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; F1 = int(sys.argv[3]) if len(sys.argv) > 3 else 150
sc = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 1.0
s = reset()
if '--samples' in sys.argv: s.cycles.samples = int(sys.argv[sys.argv.index('--samples') + 1])
s.render.resolution_x = int(1080 * sc); s.render.resolution_y = int(1920 * sc)
sky('#a9d8f5', '#fde2d0'); sun((math.radians(60), 0, math.radians(-26)), 3.0)

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    if parent: e.parent = parent
    return e
def kid(o, parent):
    o.parent = parent; return o

# ground + paving rings
prim('cyl', (0, 6, -0.1), (40, 40, 0.1), mat=toon('ground', '#f4e7d3'), outline=False, seg=64)
prim('cyl', (0, 5, 0.005), (5.2, 5.2, 0.01), mat=toon('plaza', '#e9d6f2'), outline=False, seg=64)

# houses along the back
HC = ['#f7b6c8', '#b5e4c7', '#ffe39f', '#cdb8f0', '#ffc9a8', '#a9d4f5']
RC = ['#f08f9b', '#7fb7e6', '#f2a08f', '#9fd0a4', '#c49be8', '#f2a08f']
x = -15.5
for i in range(7):
    w = [4.2, 3.6, 4.6, 3.8, 4.4, 3.6, 4.2][i]; h = [5.2, 6.6, 4.8, 7.0, 5.6, 6.2, 5.0][i]
    cx = x + w / 2; y = 14 + (i % 2) * 0.8
    prim('cube', (cx, y, h / 2), (w / 2, 2.2, h / 2), mat=toon('house%d' % (i % 6), HC[i % 6]), w=0.07)
    r = h + 2.0
    mesh_obj('roof', [(cx - w / 2 - 0.25, y - 2.5, h), (cx + w / 2 + 0.25, y - 2.5, h), (cx + w / 2 + 0.25, y + 2.5, h), (cx - w / 2 - 0.25, y + 2.5, h), (cx, y - 2.5, r), (cx, y + 2.5, r)],
             [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], toon('roof%d' % (i % 6), RC[i % 6]), w=0.07)
    for row in range(int((h - 1.2) // 1.7)):
        for col in (-1, 1):
            if w < 4 and col == 1 and row == 0: continue
            prim('cube', (cx + col * w * 0.24, y - 2.22, 2.4 + row * 1.7), (0.36, 0.04, 0.45), mat=toon('win', '#7d8fd1', amb=0.9), w=0.05)
    prim('cube', (cx + (0.9 if i % 2 else -0.9), y - 2.22, 0.85), (0.45, 0.04, 0.85), mat=toon('door', '#b08ad6' if i % 2 else '#8fbfa0'), w=0.05)
    x += w + 0.05

# trees
for tx, ty in ((-6.5, 9), (6.8, 9.5)):
    prim('cyl', (tx, ty, 1.0), (0.22, 0.22, 1.0), mat=toon('trunk', '#c9a37f'), w=0.05)
    for dx, dz, r in ((0, 2.6, 1.3), (-0.8, 2.1, 0.9), (0.85, 2.2, 0.95), (0.1, 3.3, 0.9)):
        prim('sphere', (tx + dx, ty, dz), (r, r, r * 0.92), mat=toon('leaf', '#9fdca4'), w=0.06, seg=28)

# fountain
FX, FY = 2.6, 6.5
prim('cyl', (FX, FY, 0.35), (1.6, 1.6, 0.35), mat=toon('basin', '#c8bdf0'), w=0.05)
prim('cyl', (FX, FY, 0.66), (1.42, 1.42, 0.05), mat=toon('water', '#9fe0ec', amb=0.9), w=0.03, outline=False)
prim('cyl', (FX, FY, 1.2), (0.18, 0.18, 0.6), mat=toon('basin', '#c8bdf0'), w=0.04)
prim('cyl', (FX, FY, 1.82), (0.6, 0.6, 0.08), mat=toon('basin', '#c8bdf0'), w=0.04)
drops = [prim('sphere', (FX, FY, 2), (0.09, 0.09, 0.09), mat=toon('water', '#9fe0ec', amb=0.9), w=0.02, seg=12) for _ in range(14)]

# balloons
balloons = []
for i, (bx, by, hc) in enumerate(((-2.8, 7, '#f7a6c1'), (-1.9, 8.2, '#ffe39f'), (-3.6, 8.8, '#a9d4f5'), (4.6, 9.5, '#c4a8f2'))):
    b = empty('balloon')
    prim('sphere', (0, 0, 0), (0.42, 0.42, 0.52), mat=toon('bal%d' % i, hc), w=0.035, seg=28).parent = b
    prim('cyl', (0, 0, -0.95), (0.012, 0.012, 0.42), mat=toon('string', '#7a7090'), w=0.0, outline=False, seg=6).parent = b
    balloons.append((b, bx, by, i))

# the kid (root at feet)
K = empty('kid', (0, 0, 0))
body = empty('body', (0, 0, 0), K)
for side in (-1, 1):
    kid(prim('cyl', (side * 0.14, 0, 0.32), (0.11, 0.11, 0.28), mat=toon('pants', '#8fa0e0'), w=0.025), body)
    kid(prim('sphere', (side * 0.14, -0.06, 0.06), (0.13, 0.19, 0.08), mat=toon('shoe', '#f08f9b'), w=0.025), body)
kid(prim('sphere', (0, 0, 0.86), (0.34, 0.27, 0.42), mat=toon('shirt', '#ffb8cc'), w=0.028), body)
head = empty('head', (0, 0, 1.22), body)
kid(prim('sphere', (0, 0, 0.36), (0.42, 0.40, 0.40), mat=toon('skin', '#ffdcc6'), w=0.028), head)
for hp in (kid(prim('sphere', (0, 0.06, 0.52), (0.45, 0.42, 0.33), mat=toon('hair', '#a7826f'), w=0.028), head),
           kid(prim('sphere', (0.0, -0.3, 0.62), (0.3, 0.14, 0.12), rot=(math.radians(-20), 0, 0), mat=toon('hair', '#a7826f'), w=0.025), head)):
    hp.visible_shadow = False
eyes = []
for side in (-1, 1):
    e = kid(prim('sphere', (side * 0.15, -0.37, 0.36), (0.055, 0.03, 0.085), mat=toon('eye', '#2b2440', amb=1.0), w=0.0, outline=False, seg=20), head)
    kid(prim('sphere', (side * 0.15 + 0.018, -0.395, 0.39), (0.018, 0.01, 0.022), mat=toon('shine', '#ffffff', amb=1.2), outline=False, seg=10), head)
    kid(prim('sphere', (side * 0.25, -0.33, 0.25), (0.07, 0.02, 0.04), rot=(0, 0, side * math.radians(-25)), mat=toon('blush', '#ff9fb4', amb=1.0), outline=False, seg=16), head)
    eyes.append(e)
kid(prim('sphere', (0, -0.395, 0.21), (0.06, 0.02, 0.035), mat=toon('mouth', '#d86a85', amb=1.0), outline=False, seg=16), head)
arms = {}
for side in (-1, 1):
    sh = empty('shoulder', (side * 0.33, 0, 1.08), body)
    kid(prim('cyl', (0, 0, -0.27), (0.075, 0.075, 0.27), mat=toon('shirt', '#ffb8cc'), w=0.022), sh)
    kid(prim('sphere', (0, 0, -0.58), (0.105, 0.105, 0.105), mat=toon('skin', '#ffdcc6'), w=0.022), sh)
    arms[side] = sh

cam = camera(38)

def frame(f):
    t = f / 30.0
    # kid: bounce, lean, wave
    body.location = (0, 0, 0.025 * abs(math.sin(3.1 * t)))
    body.rotation_euler = (0, math.radians(3 * math.sin(1.6 * t)), 0)
    head.rotation_euler = (math.radians(4 * math.sin(1.2 * t)), math.radians(-7 + 6 * math.sin(1.6 * t + 0.5)), math.radians(5 * math.sin(0.9 * t)))
    arms[1].rotation_euler = (0, math.radians(-128 + 24 * math.sin(7.5 * t)), 0)
    arms[-1].rotation_euler = (math.radians(6 * math.sin(2 * t)), math.radians(12 + 4 * math.sin(1.7 * t)), 0)
    blink = 0.12 if (t % 2.4) < 0.12 else 1.0
    for e in eyes: e.scale = (0.055, 0.03, 0.085 * blink)
    # balloons drift up
    for b, bx, by, i in balloons:
        z = 1.4 + (0.9 + 0.12 * i) * t + i * 0.6
        b.location = (bx + 0.35 * math.sin(1.3 * t + i), by, z)
        b.rotation_euler = (0, math.radians(8 * math.sin(1.7 * t + i)), 0)
    # fountain drops arc out and fall
    for i, d in enumerate(drops):
        ph = (t * 0.9 + i / len(drops)) % 1.0
        a = i * 2 * math.pi / len(drops)
        rr = 0.55 + 0.85 * ph
        d.location = (FX + rr * math.cos(a), FY + rr * math.sin(a), 1.95 + 1.1 * ph - 2.4 * ph * ph)
        d.hide_render = d.location.z < 0.66
    k = ss(0, 5.0, t)
    look(cam, (0.9 - 1.3 * k, -5.6 + 1.1 * k, 1.75 - 0.05 * k), (0.15 - 0.2 * k, 3.0, 2.05 - 0.15 * k))

for f in range(F0, F1):
    frame(f)
    s.frame_current = f
    s.render.filepath = os.path.join(out, 'f_%05d.png' % f)
    bpy.ops.render.render(write_still=True)
