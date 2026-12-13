# Sample 1: pastel harbor - boat bobbing, lighthouse, gulls. Usage: python3 harbor.py OUTDIR [F0 F1] [--scale S]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
out = sys.argv[1]; F0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; F1 = int(sys.argv[3]) if len(sys.argv) > 3 else 150
sc = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 1.0
s = reset()
if '--samples' in sys.argv: s.cycles.samples = int(sys.argv[sys.argv.index('--samples') + 1])
s.render.resolution_x = int(1080 * sc); s.render.resolution_y = int(1920 * sc)
sky('#a9d8f5', '#fbd6e3'); sun((math.radians(54), 0, math.radians(-38)), 3.0)

# sea
NX, NY = 110, 110; W, H = 150, 170; Y0 = -30
verts = [(-W / 2 + W * i / NX, Y0 + H * j / NY, 0) for j in range(NY + 1) for i in range(NX + 1)]
faces = [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)]
sea = mesh_obj('sea', verts, faces, toon('sea', '#8fd6e3', amb=0.86), outline=False, sm=True)
def wave(x, y, t):
    return 0.22 * math.sin(0.42 * x + 1.7 * t) + 0.16 * math.sin(0.55 * y - 1.3 * t + 0.6 * x * 0.2) + 0.06 * math.sin(1.3 * x - 2.1 * y + 2.6 * t)

# island + lighthouse
IX, IY = 16, 34
prim('ico', (IX, IY, -0.6), (10, 7.5, 3.6), mat=toon('rock', '#bdb6dc'), w=0.22, sub=3)
prim('sphere', (IX, IY, 2.05), (8.4, 6.2, 1.5), mat=toon('grass', '#a9e0b2'), w=0.22)
TB = 3.2
prim('cyl', (IX + 1, IY + 0.5, TB + 4.5), (1.35, 1.35, 4.5), mat=toon('tower', '#fffaf2'), w=0.2, top=0.72)
for k, z in enumerate((1.6, 4.4, 7.0)):
    r = 1.35 * (1 - 0.28 * z / 9) + 0.04
    prim('cyl', (IX + 1, IY + 0.5, TB + z), (r, r, 0.55), mat=toon('stripe', '#f5a3b6'), w=0.2, top=(r - 0.08) / r)
prim('cyl', (IX + 1, IY + 0.5, TB + 9.1), (1.35, 1.35, 0.14), mat=toon('gallery', '#9db8ea'), w=0.18)
prim('cyl', (IX + 1, IY + 0.5, TB + 9.95), (0.72, 0.72, 0.75), mat=toon('lamp', '#fff0a0', glow=0.9), w=0.18)
dome = prim('sphere', (IX + 1, IY + 0.5, TB + 10.7), (0.85, 0.85, 0.7), mat=toon('dome', '#f5a3b6'), w=0.18)
prim('cube', (IX - 3.5, IY - 0.5, 3.6), (1.6, 1.4, 1.2), mat=toon('cottage', '#b9e6d0'), w=0.18)
mesh_obj('roof', [(IX - 5.4, IY - 2.1, 4.8), (IX - 1.6, IY - 2.1, 4.8), (IX - 1.6, IY + 1.1, 4.8), (IX - 5.4, IY + 1.1, 4.8), (IX - 5.4, IY - 0.5, 6.4), (IX - 1.6, IY - 0.5, 6.4)],
         [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], toon('roofc', '#f2a08f'), w=0.18)
prim('cube', (IX - 3.5, IY - 1.93, 3.2), (0.35, 0.05, 0.6), mat=toon('door', '#a98bd0'), w=0.12)

# clouds
import random; R = random.Random(4)
for cx, cy, cz, k in ((-40, 150, 38, 1.0), (10, 170, 52, 1.3), (55, 140, 30, 0.9), (-15, 120, 22, 0.7)):
    for i in range(5):
        r = k * R.uniform(5, 8)
        prim('sphere', (cx + k * (i - 2) * 6.5, cy + R.uniform(-2, 2), cz + R.uniform(-1, 3) - abs(i - 2) * 1.5 * k), (r, r * 0.8, r * 0.75),
             mat=toon('cloud', '#ffffff', amb=0.9), w=0.6, seg=24)

# boat (parented to a root empty)
root = bpy.data.objects.new('boat', None); link(root)
def part(o):
    o.parent = root; return o
part(prim('sphere', (0, 0, -0.18), (3.3, 1.35, 1.05), mat=toon('hull', '#f7a493'), w=0.09))
part(prim('cyl', (0, 0, 0.84), (3.15, 1.3, 0.07), mat=toon('deck', '#fff3cf'), w=0.07))
part(prim('cube', (-0.7, 0, 1.45), (0.95, 0.8, 0.6), mat=toon('cabin', '#fff1b8'), w=0.08))
part(prim('cube', (-0.7, 0, 2.12), (1.1, 0.95, 0.09), mat=toon('cabroof', '#9fc4f0'), w=0.08))
for x in (-1.25, -0.15):
    part(prim('cyl', (x, -0.81, 1.5), (0.22, 0.22, 0.03), rot=(math.radians(90), 0, 0), mat=toon('win', '#6f86c8', amb=0.9), w=0.05))
part(prim('cyl', (0.7, 0, 4.0), (0.09, 0.09, 3.2), mat=toon('mast', '#c9a37f'), w=0.06))
th = 0.05
sail_v = [(0.82, -th, 1.3), (0.82, -th, 6.9), (3.0, -th, 1.3), (0.82, th, 1.3), (0.82, th, 6.9), (3.0, th, 1.3)]
part(mesh_obj('sail', sail_v, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 5, 2)], toon('sail', '#fffaf3'), w=0.07))
flag = mesh_obj('flag', [(0, -0.03, 0), (0, -0.03, 0.5), (1.1, -0.03, 0.25), (0, 0.03, 0), (0, 0.03, 0.5), (1.1, 0.03, 0.25)],
                [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 5, 2)], toon('flag', '#c7a6f2'), w=0.05)
flag.parent = root; flag.location = (0.72, 0, 7.15)

# gulls
gulls = []
for g in range(3):
    gr = bpy.data.objects.new('gull%d' % g, None); link(gr); gr.scale = (1.6, 1.6, 1.6)
    prim('sphere', (0, 0, 0), (0.42, 0.16, 0.16), mat=toon('gull', '#ffffff', amb=0.85), w=0.05).parent = gr
    prim('sphere', (0.4, 0, 0.05), (0.07, 0.05, 0.05), mat=toon('beak', '#ffc56e'), w=0.03).parent = gr
    wings = []
    for side in (-1, 1):
        piv = bpy.data.objects.new('wp', None); link(piv); piv.parent = gr; piv.location = (0, side * 0.1, 0.05)
        wv = [(-0.15, 0, 0), (0.2, 0, 0), (0, side * 1.0, 0.0), (-0.15, 0, 0.04), (0.2, 0, 0.04), (0, side * 1.0, 0.04)]
        wo = mesh_obj('wing', wv, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)], toon('gull', '#ffffff', amb=0.85), w=0.035)
        wo.parent = piv; wings.append((piv, side))
    gulls.append((gr, wings, g))

cam = camera(30)

def frame(f):
    t = f / 30.0
    # sea
    me = sea.data
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        v.co.z = wave(x, y, t)
    me.update()
    bx = -1.0 + 0.55 * t
    root.location = (bx, 6.0, wave(bx, 6.0, t) * 0.8 + 0.05)
    root.rotation_euler = (math.radians(5 * math.sin(1.35 * t)), math.radians(2.5 * math.sin(1.05 * t + 1)), math.radians(-12))
    flag.rotation_euler = (0, 0, math.radians(-25 + 14 * math.sin(6 * t)))
    for gr, wings, g in gulls:
        a = 0.45 * t + g * 2.1
        R0 = 7 + g * 2.5
        gr.location = (IX + 1 + R0 * math.cos(a), IY + R0 * 0.7 * math.sin(a), 14 + g * 1.6 + 0.4 * math.sin(2 * t + g))
        gr.rotation_euler = (math.radians(-18), 0, a + math.pi / 2)
        for piv, side in wings:
            piv.rotation_euler = (side * math.radians(28 * math.sin(7 * t + g)), 0, 0)
    k = ss(0, 5.0, t)
    pos = Vector((-7.0 + 2.6 * k, -4.6 - 1.0 * k, 3.4 - 0.3 * k))
    tgt = Vector((bx + 4.2 + 1.0 * k, 12 + 3 * k, 4.9 + 0.4 * k))
    look(cam, pos, tgt)

for f in range(F0, F1):
    frame(f)
    s.frame_current = f
    s.render.filepath = os.path.join(out, 'f_%05d.png' % f)
    bpy.ops.render.render(write_still=True)
