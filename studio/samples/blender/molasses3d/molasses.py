# The Great Boston Molasses Flood (Jan 15, 1919). Pastel cel-shaded Short, one continuous shot.
#   python3 molasses.py OUTDIR F0 F1 [--scale S] [--samples N] [--only f1,f2,...] [--check]
# Layout (metres): Commercial Street runs along y at x=0 under an elevated railway; the tank sits east of it at (20, 40);
# row houses line the west side (x < -7.5); the harbour is east of x = 36.  Frame one is mid-flood; after a white flash
# the shot jumps back to 1918 (leaking tank, kids with cups, a painter hiding the leaks).
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pastel_toon'))
from toonlib import *
import random
import numpy as np

out = sys.argv[1]; F0 = int(sys.argv[2]); F1 = int(sys.argv[3])
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
SC = arg('--scale', 1.0); CHECK = '--check' in sys.argv
ONLY = [int(x) for x in arg('--only', '').split(',') if x]
s = reset(); s.cycles.samples = arg('--samples', 12)
s.render.resolution_x = int(1080 * SC); s.render.resolution_y = int(1920 * SC)
FPS = 30
TM = json.load(open(os.path.join(HERE, 'times.json'))); TOTAL = TM['total']; VO = TM['voice']
W1 = (VO[4][1] + VO[5][0]) / 2          # white flash: 1919 -> 1918
TX, TY, TR, TH = 20.0, 40.0, 13.7, 15.2  # the tank: 90 ft across, 50 ft tall
TC = V(TX, TY, 0)

sky('#b4d3f2', '#f6e2ec')
SUNL = sun((math.radians(50), 0, math.radians(-35)), 3.0)
rnd = random.Random(7)

# ---------------------------------------------------------------- the flood (one height field)
def r_of(x, y):
    return np.hypot(x - TX, y - TY) - TR
FS = 55.3                                # front at t=0: across the street at y = -26
def front(t):
    """Front distance from the tank wall: 7 m/s while it is a wall, then slowing to a crawl as the cold thickens it."""
    if t < 4.5: return FS + 7.5 * t
    return FS + 33.75 + 12.0 * (1 - math.exp(-(t - 4.5) / 6.0))
def crest_amp(t):
    F = front(t)
    return max(0.0, 7.6 * min(1.0, FS / F) ** 5 * (1 - 0.35 * ss(5, 12, t)))
def pool(t):
    return 1.3 + (0.9 - 1.3) * ss(1.0, 8.0, t)
def tank_level(t):
    return 9.0 - 5.0 * ss(0, 20, t)
def amod(ang, t):
    return 1 + 0.22 * np.sin(6 * ang + 1.3 * t) + 0.12 * np.sin(15 * ang - 2.1 * t)
def depth(x, y, t):
    """Molasses depth (m) at ground point(s) x, y."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    r = r_of(x, y); F = front(t); A = crest_amp(t)
    Wf = 1.4 + 1.4 * ss(5, 12, t)
    base = pool(t) * (1.0 + 1.5 * np.exp(-np.maximum(r, 0) / 25.0)) * (1 - 0.25 * np.clip(r / F, 0, 1))
    ang = np.arctan2(y - TY, x - TX)
    crest = A * (1 - 0.3 * ss(1.0, 2.2, A)) * amod(ang, t) * np.exp(-((F - r) / 6.0) ** 2)
    d = np.maximum(base, crest)
    act = 1 - ss(6, 14, t)
    d = d + (0.12 * np.sin(0.9 * x + 4.1 * t) * np.sin(0.8 * y + 3.3 * t) + 0.07 * np.sin(2.1 * x - 1.7 * y + 6 * t)) * act * np.clip(d, 0, 1)
    edge = np.clip((F - r) / Wf, 0, 1); edge = edge * edge * (3 - 2 * edge)
    d = d * (0.25 + 0.75 * edge) * (r < F)
    inside = r < 0
    lv = tank_level(t)
    d = np.where(inside, np.maximum(d, lv * np.clip(-r / 1.2, 0, 1) + d * np.clip(1 + r / 1.2, 0, 1)), d)
    return d
def surf(x, y, t):
    d = float(depth(x, y, t)); return d if d > 0.02 else 0.0
def front_y(x, F):
    """Where the front crosses the street line at x (moving -y)."""
    q = (F + TR) ** 2 - (x - TX) ** 2
    return TY - math.sqrt(max(q, 0.0))

GX0, GX1, GY0, GY1, GD = -7.5, 37.0, -76.0, 64.0, 0.45
NX = int((GX1 - GX0) / GD) + 1; NY = int((GY1 - GY0) / GD) + 1
gx = np.linspace(GX0, GX1, NX); gy = np.linspace(GY0, GY1, NY)
GXX, GYY = np.meshgrid(gx, gy, indexing='ij')
fverts = [(float(GXX[i, j]), float(GYY[i, j]), 0.0) for i in range(NX) for j in range(NY)]
ffaces = [(i * NY + j, (i + 1) * NY + j, (i + 1) * NY + j + 1, i * NY + j + 1) for i in range(NX - 1) for j in range(NY - 1)]
def toon_gloss(name, hexc, spec, amb=0.82, size=0.12):
    """Toon diffuse plus a hard cel highlight, so the syrup reads wet."""
    m = toon(name, hexc, amb=amb)
    N = m.node_tree.nodes; L = m.node_tree.links
    out_ = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    last = out_.inputs[0].links[0].from_node
    g = N.new('ShaderNodeBsdfToon'); g.component = 'GLOSSY'; g.inputs['Size'].default_value = size; g.inputs['Smooth'].default_value = 0.02
    g.inputs['Color'].default_value = (*hexcol(spec), 1)
    a = N.new('ShaderNodeAddShader'); L.new(last.outputs[0], a.inputs[0]); L.new(g.outputs[0], a.inputs[1]); L.new(a.outputs[0], out_.inputs[0])
    return m
MOL = toon_gloss('molasses', '#7a4528', '#3a2010', size=0.04)
FLOOD = mesh_obj('flood', fverts, ffaces, MOL, w=0.05, sm=True)
FLOOD.visible_shadow = True
_co = np.zeros(NX * NY * 3, dtype=np.float32)
LIP = Tube('lip', 90, toon('lip', '#c98d55', amb=0.9), w=0.04, nring=10)
def set_lip(t):
    F = front(t); A = crest_amp(t); Wf = 1.4 + 1.4 * ss(5, 12, t)
    if A < 0.45: LIP.obj.hide_render = True; return
    LIP.obj.hide_render = False
    rr = F - 0.75 * Wf + TR
    # the arc of the front that lies in the street/wharf (x from the house fronts to the harbour edge)
    angs = [a for a in np.linspace(-math.pi, math.pi, 1440) if GX0 + 0.2 < TX + rr * math.cos(a) < GX1 - 0.5 and GY0 < TY + rr * math.sin(a) < TY]
    if len(angs) < 2: LIP.obj.hide_render = True; return
    a0, a1 = min(angs), max(angs)
    pts = []; rad = []
    for k in range(91):
        a = a0 + (a1 - a0) * k / 90
        x = TX + rr * math.cos(a); y = TY + rr * math.sin(a)
        z = float(depth(x, y, t))
        pts.append(V(x, y, z + 0.02)); rad.append(min(0.45, 0.06 * A + 0.05))
    LIP.set(pts, rad)
# the breaking face: one cross-section (radial u, height z, both in units of the crest height) swept along the front
WPROF = [(-1.7, 0.62), (-1.0, 0.86), (-0.45, 1.0), (-0.05, 1.06), (0.22, 0.98), (0.4, 0.8), (0.42, 0.66), (0.3, 0.6),
         (0.12, 0.66), (0.0, 0.58), (-0.06, 0.42), (-0.02, 0.24), (0.06, 0.1), (0.14, 0.0)]
NWA = 120; NWP = len(WPROF)
wv = [(0.0, 0.0, -9.0)] * (NWA * NWP)
wf = [(i * NWP + j, (i + 1) * NWP + j, (i + 1) * NWP + j + 1, i * NWP + j + 1) for i in range(NWA - 1) for j in range(NWP - 1)]
WAVE = mesh_obj('wave', wv, wf, MOL, w=0.06, sm=True)
_wco = np.zeros(NWA * NWP * 3, dtype=np.float32)
def set_wave(t):
    F = front(t); A = crest_amp(t)
    on = A > 1.15
    WAVE.hide_render = not on
    if not on: return []
    Wf = 1.4 + 1.4 * ss(5, 12, t)
    rr = F + TR - 0.2 * Wf
    angs = [a for a in np.linspace(-math.pi, 0, 1800) if GX0 + 0.05 < TX + rr * math.cos(a) < GX1 - 0.3 and GY0 < TY + rr * math.sin(a)]
    if len(angs) < 2: WAVE.hide_render = True; return []
    a0, a1 = min(angs), max(angs)
    k = 0; lips = []
    for i in range(NWA):
        a = a0 + (a1 - a0) * i / (NWA - 1)
        Al = A * float(amod(a, t))
        c, sn = math.cos(a), math.sin(a)
        roll = 0.05 * math.sin(9 * a + 6 * t)
        for j, (u, z) in enumerate(WPROF):
            uu = u + (roll if z > 0.5 else 0.0)
            R_ = rr + uu * Al * 0.9
            _wco[k] = TX + R_ * c; _wco[k + 1] = TY + R_ * sn; _wco[k + 2] = z * Al; k += 3
        lips.append((V(TX + (rr + 0.4 * Al * 0.9) * c, TY + (rr + 0.4 * Al * 0.9) * sn, 0.8 * Al), Al))
    WAVE.data.vertices.foreach_set('co', _wco); WAVE.data.update()
    return lips
SPRAY = [prim('sphere', (0, 0, -9), (1, 1, 1), mat=MOL, w=0.012, seg=12) for _ in range(110)]
for d in SPRAY: d.visible_shadow = False
def set_curl(t):
    A = crest_amp(t)
    lips = set_wave(t)
    # spray: blobs thrown up off the crest, mostly in the street
    n = len(SPRAY)
    for i, d in enumerate(SPRAY):
        if A < 1.6: d.location = (0, 0, -9); continue
        per = 0.9 + 0.3 * ((i * 37) % 7) / 7
        u = ((t + i * 0.137) / per) % 1.0
        t0 = t - u * per; F0 = front(t0); A0 = crest_amp(t0)
        x = -7.0 + 22.0 * ((i * 53) % n) / n
        y0 = front_y(x, F0) - 0.3 * A0
        z0 = 0.95 * A0 * float(amod(math.atan2(y0 - TY, x - TX), t0))
        vy = -(4.0 + 3.0 * ((i * 17) % 5) / 5); vz = 2.5 + 0.7 * A0 * (0.3 + 0.7 * ((i * 29) % 5) / 5)
        tt = u * per
        z = z0 + vz * tt - 4.9 * tt * tt
        if z < 0.05: d.location = (0, 0, -9); continue
        r = (0.1 + 0.06 * A0 * ((i * 11) % 4) / 4) * (1 - 0.5 * u)
        d.location = (x + 0.3 * math.sin(i), y0 + vy * tt, z); d.scale = (r, r, r * 1.25)
def set_flood(t):
    d = depth(GXX, GYY, t)
    z = np.where(d > 0.02, d, -0.12)
    _co[0::3] = GXX.ravel(); _co[1::3] = GYY.ravel(); _co[2::3] = z.ravel()
    FLOOD.data.vertices.foreach_set('co', _co); FLOOD.data.update()

# ---------------------------------------------------------------- street, houses, harbour
GROUND = prim('cyl', (0, 0, -0.1), (600, 600, 0.1), mat=toon('ground', '#ddd6ea', amb=0.88), outline=False, seg=64)
prim('cube', (21, -10, -0.05), (15.5, 72, 0.055), mat=toon('wharf', '#e8dcc8', amb=0.88), outline=False)
WATER = prim('cube', (90, 0, -0.35), (54, 300, 0.3), mat=toon('harbor', '#a6d4ee', amb=0.92), outline=False)
prim('cube', (-6.75, 0, 0.07), (0.75, 140, 0.07), mat=toon('walk', '#efe9f4'), w=0.02)
for y0 in range(-60, 66, 9):
    prim('sphere', (-6.3, y0 + rnd.uniform(-2, 2), 0.1), (0.35, rnd.uniform(0.8, 1.5), 0.2), mat=toon('snow', '#ffffff', amb=0.95), w=0.02, seg=16)
HOUSE_C = ['#f2b3a0', '#f5c9a8', '#e9b8c9', '#f0bfae', '#e6c3d6', '#f4cfb5']
y = -70.0; k = 0
while y < 75:
    wdt = rnd.uniform(8, 12); hgt = rnd.uniform(9, 15); col = HOUSE_C[k % len(HOUSE_C)]
    cy = y + wdt / 2
    prim('cube', (-13.25, cy, hgt / 2), (5.75, wdt / 2 - 0.05, hgt / 2), mat=toon('house%d' % (k % 6), col), w=0.05)
    prim('cube', (-7.4, cy, hgt + 0.15), (0.35, wdt / 2, 0.15), mat=toon('cornice', '#fbf3ea'), w=0.03)
    prim('cube', (-13.25, cy, hgt + 0.12), (5.6, wdt / 2 - 0.2, 0.12), mat=toon('snow', '#ffffff', amb=0.95), w=0.03)
    nf = int((hgt - 1) // 3)
    for fl in range(nf):
        for c in range(3):
            wy = cy - wdt / 2 + wdt * (c + 0.5) / 3
            if fl == 0 and c == 1:
                prim('cube', (-7.47, wy, 1.2), (0.04, 0.6, 1.2), mat=toon('door', '#9d7fc9'), w=0.02)
            else:
                prim('cube', (-7.47, wy, 1.9 + 3 * fl), (0.04, 0.55, 0.75), mat=toon('win', '#7d8fd1', amb=0.9), w=0.02)
    y += wdt; k += 1
# far side: warehouses beyond the tank and down the wharf
for bx, by, sx, sy, sz, c in ((30, 72, 8, 6, 6, '#f5d6b5'), (12, 74, 6, 7, 9, '#e9b8c9'), (-2, 80, 7, 6, 12, '#f2b3a0'),
                              (26, -48, 7, 9, 5, '#f5d6b5'), (16, -58, 5, 6, 4.5, '#e6c3d6'), (30, 8, 4, 5, 4, '#f0bfae')):
    prim('cube', (bx, by, sz), (sx, sy, sz), mat=toon('ware', c), w=0.05)
    prim('cube', (bx, by, 2 * sz + 0.1), (sx - 0.2, sy - 0.2, 0.1), mat=toon('snow', '#ffffff', amb=0.95), w=0.03)
for cx, cy, cz, kk in ((-30, 160, 48, 1.0), (30, 190, 60, 1.3), (80, 150, 40, 0.9)):
    for i in range(5):
        r = kk * (6 + (i * 37 % 3))
        prim('sphere', (cx + kk * (i - 2) * 7.5, cy, cz - abs(i - 2) * 1.6 * kk), (r, r * 0.8, r * 0.75), mat=toon('cloud', '#ffffff', amb=0.92), w=0.5, seg=24)
# a little boat in the harbour
prim('cube', (52, 10, 0.6), (2.0, 6.0, 0.9), mat=toon('boat', '#7fb7e6'), w=0.05)
prim('cube', (52, 11, 2.0), (1.4, 2.4, 0.7), mat=toon('cabin', '#fbf3ea'), w=0.04)

LAMP_M = toon('lamp', '#6f6a9a'); GLOBE = toon('globe', '#fff3c4', amb=1.0)
LAMPS = []
for ly in range(-70, 66, 14):
    for lx in (-6.6, 6.6):
        if lx > 0 and ly > -36: continue
        LAMPS.append(prim('cyl', (lx, ly, 2.0), (0.07, 0.07, 2.0), mat=LAMP_M, w=0.012, seg=10))
        LAMPS.append(prim('sphere', (lx, ly, 4.15), (0.2, 0.2, 0.26), mat=GLOBE, w=0.012, seg=14))
for rx in (-1.9, -0.9, 0.9, 1.9):
    prim('cube', (rx, -5, 0.015), (0.05, 72, 0.015), mat=toon('rail', '#c9c1db'), outline=False)
for cy_ in range(-74, 66, 3):
    prim('cube', (-4.0 + 1.3 * ((cy_ * 7) % 5), cy_ + 0.7, 0.006), (0.45, 0.3, 0.006), mat=toon('cobble', '#cfc6df'), outline=False)
    prim('cube', (3.0 - 1.1 * ((cy_ * 3) % 4), cy_ - 0.6, 0.006), (0.4, 0.28, 0.006), mat=toon('cobble', '#cfc6df'), outline=False)
def beam(o, p, q):
    """Point a unit cube (scaled in x/z by its own scale) along p->q; y-scale is half the length."""
    d = q - p
    o.location = (p + q) / 2
    o.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    o.scale = (o.scale[0], d.length / 2, o.scale[2])

# ---------------------------------------------------------------- the elevated railway over Commercial Street
EL_M = toon('steel', '#8fa0c8'); EL_H = 6.2
POST_Y = list(range(-60, 66, 8))
POSTS = []           # (y, [left obj, right obj], cross beam, tilt params)
for py in POST_Y:
    objs = [prim('cube', (sx * 3.2, py, EL_H / 2), (0.22, 0.22, EL_H / 2), mat=EL_M, w=0.03) for sx in (-1, 1)]
    cross = prim('cube', (0, py, EL_H + 0.25), (3.5, 0.25, 0.25), mat=EL_M, w=0.03)
    rq = float(r_of(0.0, float(py)))
    hit = (rq - FS) / 7.5
    bend = math.radians(rnd.uniform(16, 23)) if -30 <= py <= -8 else 0.0
    POSTS.append(dict(y=py, objs=objs, cross=cross, hit=hit, bend=bend))
GIRD = []            # longitudinal girders and a deck slab per span
for i in range(len(POSTS) - 1):
    g = [prim('cube', (0, 0, 0), (0.18, 1, 0.35), mat=EL_M, w=0.03) for _ in range(2)]
    deck = [prim('cube', (0, 0, 0), (0.75, 1, 0.08), mat=toon('deck', '#b9a7d6'), w=0.03) for _ in range(2)]
    GIRD.append((g, deck))
def post_tilt(P, t, flood):
    if not flood or P['bend'] == 0.0: return 0.0
    return P['bend'] * (ss(P['hit'], P['hit'] + 0.7, t) * 0.75 + 0.25 * ss(10.4, 12.8, t))
def post_top(P, sx, th):
    """World top of a post leaning by th away from the tank (toward -y, a little -x)."""
    base = V(sx * 3.2, P['y'], 0)
    d = V(-0.25, -1, 0).normalized()
    return base + V(0, 0, EL_H * math.cos(th)) + d * (EL_H * math.sin(th))
def set_el(t, flood):
    tops = []
    for P in POSTS:
        th = post_tilt(P, t, flood)
        tl, tr_ = post_top(P, -1, th), post_top(P, 1, th)
        for o, sx, tp in zip(P['objs'], (-1, 1), (tl, tr_)):
            beam(o, V(sx * 3.2, P['y'], 0), tp); o.scale = (0.22, o.scale[1], 0.22)
        c = (tl + tr_) / 2 + V(0, 0, 0.25); P['cross'].location = c
        P['cross'].rotation_euler = (0, 0, 0); P['cross'].scale = (3.5, 0.25, 0.25)
        tops.append((tl, tr_))
    for (g, deck), (a, b) in zip(GIRD, zip(tops[:-1], tops[1:])):
        for o, sx, ia, ib in ((g[0], -1, a[0], b[0]), (g[1], 1, a[1], b[1])):
            beam(o, ia + V(sx * -0.95, 0, 0.6 + 0.35), ib + V(sx * -0.95, 0, 0.6 + 0.35)); o.scale = (0.18, o.scale[1], 0.35)
        ca = (a[0] + a[1]) / 2 + V(0, 0, 0.58); cb = (b[0] + b[1]) / 2 + V(0, 0, 0.58)
        for dk, sx in zip(deck, (-1, 1)):
            beam(dk, ca + V(sx * 1.45, 0, 0), cb + V(sx * 1.45, 0, 0)); dk.scale = (0.75, dk.scale[1], 0.08)
    return tops
def deck_z(y, tops):
    """Deck top height and the x drift at street y (between post tops)."""
    ys = [P['y'] for P in POSTS]
    for i in range(len(ys) - 1):
        if ys[i] <= y <= ys[i + 1]:
            k = (y - ys[i]) / (ys[i + 1] - ys[i])
            a = (tops[i][0] + tops[i][1]) / 2; b = (tops[i + 1][0] + tops[i + 1][1]) / 2
            p = lerp(a, b, k); return p.z + 0.66, p.x, p.y
    return EL_H + 0.66, 0.0, y
# the train: one pastel car on the west track
TRAIN = []
TR_M = toon('train', '#9fd9b9'); TRW = toon('trainwin', '#fff6d8', amb=1.0)
TRAIN_ROOT = empty('train')
TRAIN.append(prim('cube', (0, 0, 1.45), (1.25, 7.0, 1.3), mat=TR_M, w=0.04))
TRAIN.append(prim('cube', (0, 0, 2.85), (1.1, 6.8, 0.18), mat=toon('trainroof', '#7fbfa0'), w=0.03))
for k_ in range(6):
    for sx in (-1, 1):
        TRAIN.append(prim('cube', (sx * 1.26, -5.4 + 2.15 * k_, 1.85), (0.03, 0.7, 0.5), mat=TRW, w=0.015))
for wy in (-5.2, -3.8, 3.8, 5.2):
    for sx in (-1, 1):
        TRAIN.append(prim('cyl', (sx * 0.95, wy, 0.28), (0.28, 0.28, 0.08), rot=(0, math.radians(90), 0), mat=toon('wheel', '#6f6a9a'), w=0.015, seg=16))
for o in TRAIN: o.parent = TRAIN_ROOT
TRAIN_X, TRAIN_Y = -1.45, -17.0

# ---------------------------------------------------------------- the tank
BROWN = toon('tankbrown', '#c08a66')
GRAY = toon('tankgray', '#b3bdd3')
ROOF_M = toon('roof', '#8a5a40')
NP = 24
def panel_mesh(phi_w=2 * math.pi / NP, na=4, nz=6):
    vs = []; fs = []
    for i in range(na + 1):
        a = -phi_w / 2 + phi_w * i / na
        # local frame: x tangent, y inward, origin on the wall at the panel's middle
        px = TR * math.sin(a); py = TR * (1 - math.cos(a))
        for j in range(nz + 1):
            vs.append((px, py, TH * j / nz))
    for i in range(na):
        for j in range(nz):
            fs.append((i * (nz + 1) + j, (i + 1) * (nz + 1) + j, (i + 1) * (nz + 1) + j + 1, i * (nz + 1) + j + 1))
    return vs, fs
PANELS = []
BREAK_DIR = math.atan2(-60, -20)
for j in range(NP):
    phi = 2 * math.pi * (j + 0.5) / NP
    piv = empty('pv%d' % j, (TX + TR * math.cos(phi), TY + TR * math.sin(phi), 0))
    piv.rotation_euler = (0, 0, phi + math.pi / 2)
    o = mesh_obj('panel%d' % j, *panel_mesh(), mat=BROWN, w=0.05); o.parent = piv
    dphi = math.atan2(math.sin(phi - BREAK_DIR), math.cos(phi - BREAK_DIR))
    tilt = 0.0
    if abs(dphi) < math.radians(40): tilt = math.radians(rnd.uniform(70, 86))
    elif abs(dphi) < math.radians(60): tilt = math.radians(rnd.uniform(18, 34))
    PANELS.append(dict(piv=piv, obj=o, phi=phi, tilt=tilt, twist=rnd.uniform(-0.25, 0.25)))
ROOF = prim('cyl', (TX, TY, TH + 1.3), (TR + 0.3, TR + 0.3, 1.3), mat=ROOF_M, w=0.06, top=0.08, seg=48)
RIM = prim('cyl', (TX, TY, TH - 0.1), (TR + 0.12, TR + 0.12, 0.12), mat=ROOF_M, w=0.03, seg=48)
TANK_I = prim('cyl', (TX, TY, TH / 2), (TR, TR, TH / 2), mat=GRAY, w=0.06, seg=64)
SEAMS = [prim('cyl', (TX, TY, z), (TR + 0.04, TR + 0.04, 0.06), mat=toon('seam', '#97a2bd'), w=0.015, seg=64) for z in (2.5, 5.0, 7.5, 10.0, 12.5)]
# paint: an open band whose top edge rises with the painter
NPS = 96
pverts = [(TX + (TR + 0.08) * math.cos(2 * math.pi * k / NPS), TY + (TR + 0.08) * math.sin(2 * math.pi * k / NPS), z) for k in range(NPS) for z in (0.0, 1.0)]
pfaces = [(2 * k, 2 * ((k + 1) % NPS), 2 * ((k + 1) % NPS) + 1, 2 * k + 1) for k in range(NPS)]
PAINT = mesh_obj('paint', pverts, pfaces, BROWN, w=0.03, sm=True)
_pco = np.array([c for v in pverts for c in v], dtype=np.float32)
def set_paint(h):
    _pco[5::6] = max(0.02, h); PAINT.data.vertices.foreach_set('co', _pco); PAINT.data.update()
# leak streaks (1918): dark runs down the wall from the seams
STREAKS = []
for phi_deg, z0, z1 in ((-150, 9.5, 1.05), (-139, 7.6, 1.05), (-128, 11.0, 2.6), (-118, 6.0, 0.4), (-160, 5.2, 1.6), (-109, 12.1, 4.8), (-170, 10.0, 3.0)):
    phi = math.radians(phi_deg); nrm = V(math.cos(phi), math.sin(phi), 0)
    p = TC + nrm * (TR + 0.03)
    vs = []; fs = []
    nz_ = 14
    for k_ in range(nz_ + 1):
        z = z0 + (z1 - z0) * k_ / nz_; wdt = 0.05 + 0.09 * (k_ / nz_) ** 1.5
        da = 0.005 * math.sin(1.3 * z + phi * 5)
        for sd in (-1, 1):
            a_ = phi + da + sd * wdt / TR
            vs.append((TX + (TR + 0.02) * math.cos(a_), TY + (TR + 0.02) * math.sin(a_), z))
    for k_ in range(nz_):
        fs.append((2 * k_, 2 * k_ + 1, 2 * k_ + 3, 2 * k_ + 2))
    o = mesh_obj('streak', vs, fs, MOL, outline=False, sm=True)
    blob = prim('sphere', tuple(TC + nrm * (TR + 0.07) + V(0, 0, z1)), (0.13, 0.09, 0.15), mat=MOL, w=0.012, seg=16)
    STREAKS.append(dict(o=o, blob=blob, phi=phi, z1=z1))
DRIPS = [prim('sphere', (0, 0, -9), (0.06, 0.06, 0.085), mat=MOL, w=0.01, seg=12) for _ in range(4)]

# ---------------------------------------------------------------- people
SKIN = toon('skin', '#f7c9a8'); PANTS = toon('pants', '#6f6a9a'); SHOE = toon('shoe', '#4b4466')
COATS = [toon('coat%d' % i, c) for i, c in enumerate(('#c9a8e8', '#f39fb6', '#8fc7e8', '#f4c48f', '#9fd9b9', '#e8a8a8'))]
HAT = toon('hat', '#5e587e'); EYE = toon('eye', '#2b2440', amb=1.0)
BREATH = toon('breath', '#ffffff', amb=1.0)
class Person:
    def __init__(self, name, coat, kid=False, cap=True):
        self.root = empty(name)
        self.S = 0.72 if kid else 1.0
        self.hip = empty(name + 'h', (0, 0, 0.95), self.root)
        self.torso = empty(name + 't', (0, 0, 0), self.hip)
        P = lambda *a, par=None, **k: setattr(prim(*a, **k), 'parent', par) or None
        self.objs = []
        def add(o, par): o.parent = par; self.objs.append(o); return o
        add(prim('sphere', (0, 0, 0.3), (0.23, 0.17, 0.36), mat=coat, w=0.014, seg=20), self.torso)
        add(prim('cyl', (0, 0, -0.08), (0.25, 0.19, 0.16), mat=coat, w=0.014, top=0.85, seg=20), self.torso)
        self.head = empty(name + 'hd', (0, 0, 0.78), self.torso)
        add(prim('sphere', (0, 0, 0), (0.15, 0.15, 0.16), mat=SKIN, w=0.013, seg=20), self.head)
        if cap:
            add(prim('cyl', (0, 0.01, 0.1), (0.16, 0.16, 0.05), mat=HAT, w=0.012, seg=20), self.head)
            add(prim('cube', (0, -0.15, 0.07), (0.11, 0.07, 0.015), mat=HAT, w=0.01), self.head)
        for sd in (-1, 1):
            add(prim('sphere', (sd * 0.055, -0.135, 0.02), (0.022, 0.012, 0.03), mat=EYE, outline=False, seg=10), self.head)
        self.legs = []
        for sd in (-1, 1):
            pv = empty(name + 'l', (sd * 0.1, 0, 0.95), self.root)
            add(prim('cyl', (0, 0, -0.45), (0.075, 0.075, 0.45), mat=PANTS, w=0.012, seg=12), pv)
            add(prim('sphere', (0, -0.05, -0.9), (0.08, 0.13, 0.06), mat=SHOE, w=0.01, seg=12), pv)
            self.legs.append(pv)
        self.arms = []
        for sd in (-1, 1):
            pv = empty(name + 'a', (sd * 0.27, 0, 0.56), self.torso)
            add(prim('cyl', (0, 0, -0.25), (0.062, 0.062, 0.25), mat=coat, w=0.012, seg=12), pv)
            add(prim('sphere', (0, 0, -0.53), (0.065, 0.065, 0.065), mat=SKIN, w=0.01, seg=12), pv)
            self.arms.append(pv)
        self.puffs = [prim('sphere', (0, 0, -9), (0.1, 0.1, 0.1), mat=BREATH, w=0.008, seg=12) for _ in range(3)]
        self.all = self.objs + self.puffs
    def hide(self, h):
        for o in self.all: o.hide_render = h
    def place(self, loc, yaw=0.0):
        self.root.location = loc; self.root.rotation_euler = (0, 0, yaw); self.root.scale = (self.S,) * 3
    def run(self, t, ph=0.0, amt=1.0):
        c = math.sin(9.5 * t + ph) * amt
        self.legs[0].rotation_euler = (math.radians(42 * c), 0, math.radians(-4 * amt)); self.legs[1].rotation_euler = (math.radians(-42 * c), 0, math.radians(4 * amt))
        # arms pump high and wide so the run reads from the front too
        self.arms[0].rotation_euler = (math.radians(-55 * c - 35 * amt), 0, math.radians(-8 - 30 * amt * max(0, c)))
        self.arms[1].rotation_euler = (math.radians(55 * c - 35 * amt), 0, math.radians(8 + 30 * amt * max(0, -c)))
        self.hip.location = (0, 0, 0.95 + 0.09 * abs(c))
        self.torso.rotation_euler = (math.radians(-16 * amt), math.radians(9 * c), math.radians(10 * c))
        look_back = amt * ss(0.3, 0.8, math.sin(1.1 * t + ph))
        self.head.rotation_euler = (math.radians(8 * amt), 0, math.radians(70 * look_back))
    def stuck(self, t, ph, k):
        """Waist-deep: legs planted, torso heaving, arms clawing. k (0..1) = how much fight is left."""
        self.legs[0].rotation_euler = (math.radians(6), 0, 0); self.legs[1].rotation_euler = (math.radians(-6), 0, 0)
        self.hip.location = (0, 0, 0.95 - 0.08 * (1 - k))
        w = math.sin(3.1 * t + ph)
        self.torso.rotation_euler = (math.radians(-10 + 12 * k * w), math.radians(9 * k * math.sin(2.3 * t + ph)), math.radians(14 * k * math.sin(1.7 * t + ph)))
        self.head.rotation_euler = (math.radians(-12 + 6 * w * k), 0, math.radians(20 * k * math.sin(1.1 * t + ph)))
        for i, (a, sd) in enumerate(zip(self.arms, (-1, 1))):
            reach = 0.5 + 0.5 * math.sin(2.6 * t + ph + i * 2.2)
            a.rotation_euler = (math.radians(-30 - 70 * reach * k), 0, sd * math.radians(25 + 30 * k * reach))
    def breathe(self, t, ph, on):
        for i, p in enumerate(self.puffs):
            if not on: p.location = (0, 0, -9); continue
            u = ((t + ph) * 0.9 + i / 3) % 1.0
            m = self.head.matrix_world
            p.location = m @ V(0.02 * i, -0.2 - 0.45 * u, -0.05 + 0.25 * u)
            r = 0.05 + 0.13 * u
            p.scale = (r, r, r * 0.8) if u < 0.85 else (r * (1 - (u - 0.85) / 0.15),) * 3
RUNNERS = []
for i, (x0, y0, v, c) in enumerate(((-4.6, -38.5, 3.5, 0), (-1.9, -36.0, 3.8, 1), (1.6, -39.5, 3.4, 2), (4.4, -37.0, 3.6, 3))):
    RUNNERS.append(dict(p=Person('run%d' % i, COATS[c]), x=x0, y0=y0, v=v, ph=1.3 * i))
def runner_state(R, t):
    """Run until the front catches you, then you're stuck where you stand."""
    tc = None
    for k in range(0, 400):
        tt = k * 0.02
        if front_y(R['x'], front(tt)) <= R['y0'] - R['v'] * tt + 0.35: tc = tt; break
    R['tc'] = tc
    if tc is None or t < tc: return R['y0'] - R['v'] * t, False
    yc = R['y0'] - R['v'] * tc
    return yc - 0.35 * ss(tc, tc + 0.4, t), True
KIDS = [dict(p=Person('kid%d' % i, COATS[4 + i], kid=True), phi=math.radians(ph)) for i, ph in enumerate((-150, -139))]
CUP_M = toon('cup', '#fbf3ea')
for K in KIDS:
    a = K['p'].arms[1]
    cup = prim('cyl', (0, 0, -0.62), (0.08, 0.08, 0.08), mat=CUP_M, w=0.01, seg=16); cup.parent = a; K['cup'] = cup; K['p'].objs.append(cup); K['p'].all.append(cup)
PAINTER = Person('painter', toon('overalls', '#9fb8e8'))
PLANK = prim('cube', (0, 0, 0), (1.5, 0.28, 0.06), mat=toon('plank', '#e8c49a'), w=0.02)
ROPES = [prim('cyl', (0, 0, 0), (0.025, 1, 0.025), mat=toon('rope', '#c9a37f'), w=0.006, seg=8) for _ in range(2)]
POLE = prim('cube', (0, 0, 0), (0.025, 1, 0.025), mat=toon('pole', '#c9a37f'), w=0.008)
ROLLER = prim('cyl', (0, 0, 0), (0.07, 0.07, 0.25), mat=toon('roller', '#7a4a30'), w=0.01, seg=12)
PAINT_PHI = math.radians(-126)
PAINTER_SET = [PLANK, POLE, ROLLER] + ROPES

# ---------------------------------------------------------------- debris on the wave
WOOD = toon('wood', '#d9a26b'); WOODD = toon('woodd', '#b9825a')
WAGON = empty('wagon')
WAGON_P = [prim('cube', (0, 0, 0.55), (0.8, 1.5, 0.25), mat=WOOD, w=0.02), prim('cube', (0, 0, 0.85), (0.8, 1.5, 0.06), mat=WOODD, w=0.015)]
for wx, wy in ((-0.85, -1.0), (0.85, -1.0), (-0.85, 1.0), (0.85, 1.0)):
    WAGON_P.append(prim('cyl', (wx, wy, 0.42), (0.42, 0.42, 0.05), rot=(0, math.radians(90), 0), mat=toon('wwheel', '#c98a5a'), w=0.015, seg=18))
for o in WAGON_P: o.parent = WAGON
BARRELS = []
for x0, y0 in ((-6.1, -12.0), (6.2, -9.0), (9.5, -4.0), (12.5, -26.0)):
    b = empty('barrel')
    bo = [prim('cyl', (0, 0, 0), (0.33, 0.33, 0.45), mat=WOOD, w=0.015, seg=16)]
    for z in (-0.3, 0.3): bo.append(prim('cyl', (0, 0, z), (0.345, 0.345, 0.04), mat=toon('hoop', '#6f6a9a'), w=0.008, seg=16))
    for o in bo: o.parent = b
    BARRELS.append(dict(e=b, objs=bo, x=x0, y=y0, ph=rnd.uniform(0, 6)))
DEBRIS = [dict(e=WAGON, objs=WAGON_P, x=-0.2, y=-8.0, ph=0.4, r=0.9, lag=1.6)] + [dict(e=B['e'], objs=B['objs'], x=B['x'], y=B['y'], ph=B['ph'], r=0.4, lag=0.8) for B in BARRELS]
def debris_at(D, t):
    """Sitting still until the front reaches it, then carried along -y just behind the crest, bobbing and tumbling."""
    F = front(t); yF = front_y(D['x'], F) + D['lag']
    if yF > D['y']: return V(D['x'], D['y'], 0), (0, 0, D['ph'])
    y = yF; x = D['x']
    z = surf(x, y, t)
    k = 1 - ss(5, 11, t)
    rot = (0.35 * math.sin(2.3 * t + D['ph']) * k + (D['y'] - y) * 0.06 * k, 0.4 * math.sin(1.7 * t + D['ph']) * k, D['ph'] + 0.08 * (D['y'] - y))
    return V(x, y, max(0.0, z - 0.45 * D['r'])), rot

# ---------------------------------------------------------------- firehouse and the shed that goes flat
FH = empty('firehouse', (13.0, -16.0, 0))
FH_P = [prim('cube', (0, 0, 3.6), (3.5, 4.5, 3.6), mat=toon('fire', '#f4a6a0'), w=0.05),
        prim('cube', (0, 0, 7.35), (3.7, 4.7, 0.18), mat=toon('cornice', '#fbf3ea'), w=0.03),
        prim('cube', (-3.52, 0, 1.6), (0.05, 1.6, 1.6), mat=toon('firedoor', '#c45a5a'), w=0.02),
        prim('cube', (-3.53, 0, 4.4), (0.04, 1.9, 0.45), mat=toon('sign', '#fff1c2'), w=0.015),
        prim('cube', (0, 0, 7.6), (3.4, 4.4, 0.1), mat=toon('snow', '#ffffff', amb=0.95), w=0.02)]
for wy in (-3.0, 3.0):
    FH_P.append(prim('cube', (-3.52, wy, 4.4), (0.04, 0.6, 0.8), mat=toon('win', '#7d8fd1', amb=0.9), w=0.015))
for o in FH_P: o.parent = FH
FH_HIT = (float(r_of(9.5, -16.0)) - FS) / 7.5
SHED = empty('shed', (8.6, -31.0, 0))
SH_WALL = prim('cube', (0, 0, 1.3), (1.6, 2.2, 1.3), mat=WOOD, w=0.03); SH_WALL.parent = SHED
SH_ROOF = prim('cube', (0, 0, 2.75), (1.9, 2.5, 0.12), mat=toon('shroof', '#9d7fc9'), w=0.03); SH_ROOF.parent = SHED
SH_DOOR = prim('cube', (-1.62, 0, 0.9), (0.03, 0.55, 0.9), mat=WOODD, w=0.015); SH_DOOR.parent = SHED
SH_HIT = (float(r_of(7.0, -31.0)) - FS) / 7.5
SHED_P = [SH_WALL, SH_ROOF, SH_DOOR]

cam = camera(24); cam.data.clip_end = 3000

# ---------------------------------------------------------------- camera
CK = [
    (0.0, V(-0.3, -48.0, 1.3), V(0.6, -24.0, 4.0), 30),
    (1.8, V(-0.3, -51.0, 1.6), V(0.6, -28.0, 3.2), 30),
    (3.8, V(-0.2, -60.0, 3.6), V(0.8, -38.0, 1.6), 28),
    (VO[1][0] + 0.2, V(-3.0, -57.0, 12.0), V(20.0, 40.0, 5.5), 50),
    (VO[1][1] - 0.1, V(-2.4, -56.5, 12.6), V(20.0, 40.0, 5.0), 52),
    (VO[2][0] + 0.7, V(17.0, -42.0, 6.0), V(1.5, -19.0, 4.3), 28),
    (VO[2][1], V(16.4, -41.0, 5.6), V(1.5, -19.0, 4.0), 28),
    (VO[3][0] + 0.6, V(0.3, -57.5, 2.3), V(0.0, -48.0, 1.0), 30),
    (VO[3][1], V(0.2, -56.0, 2.1), V(0.0, -48.0, 1.05), 32),
    (W1 - 0.01, V(0.1, -54.8, 1.9), V(0.0, -48.0, 1.1), 34),
    (W1 + 0.01, V(5.8, 27.2, 1.35), V(8.9, 32.2, 1.0), 28),
    (VO[5][1] + 0.1, V(5.8, 27.0, 1.45), V(9.2, 32.0, 1.15), 28),
    (VO[6][0] + 1.4, V(3.0, 15.0, 5.0), V(12.5, 30.0, 5.5), 26),
    (VO[6][1], V(0.5, 10.5, 9.0), V(14.0, 34.0, 7.5), 24),
    (TOTAL + 0.2, V(-1.0, 8.0, 10.5), V(14.5, 36.0, 7.8), 24),
]
def cam_at(t):
    for a, b in zip(CK[:-1], CK[1:]):
        if a[0] <= t <= b[0]:
            k = ss(a[0], b[0], t)
            return lerp(a[1], b[1], k), lerp(a[2], b[2], k), a[3] + (b[3] - a[3]) * k
    a = CK[-1]; return a[1], a[2], a[3]
def white_k(t):
    return max(0.0, 1 - abs(t - W1) / 0.3) ** 2

# ---------------------------------------------------------------- per frame
def set_tank(t, flood):
    if flood:
        for P in PANELS:
            P['obj'].hide_render = False
            P['piv'].rotation_euler = (P['tilt'], P['twist'] * (P['tilt'] > 0.5), P['phi'] + math.pi / 2)
        ROOF.location = (TX + 1.5, TY + 2.0, TH - 2.6); ROOF.rotation_euler = (math.radians(-9), math.radians(13), 0)
        RIM.hide_render = True
        TANK_I.hide_render = True; PAINT.hide_render = True
        for o in SEAMS: o.hide_render = True
        for S in STREAKS: S['o'].hide_render = True; S['blob'].hide_render = True
    else:
        for P in PANELS: P['obj'].hide_render = True
        ROOF.location = (TX, TY, TH + 1.3); ROOF.rotation_euler = (0, 0, 0); RIM.hide_render = False
        groan = ss(VO[7][0], VO[7][0] + 0.6, t)
        wob = 1 + 0.004 * groan * math.sin(11 * t)
        TANK_I.hide_render = False; TANK_I.scale = (TR * wob, TR * wob, TH / 2)
        h = 0.0 if t < VO[6][0] else 0.3 + (TH - 0.3) * ss(VO[6][0] + 0.1, VO[6][1] + 0.3, t)
        for o in SEAMS: o.hide_render = h > o.location.z + 0.15
        PAINT.hide_render = h <= 0.0
        if h > 0: set_paint(h); PAINT.scale = (wob, wob, 1.0); PAINT.location = (TX * (1 - wob), TY * (1 - wob), 0)
        for S in STREAKS: S['o'].hide_render = False; S['blob'].hide_render = h > S['z1'] - 0.2
        return h
    return None

def frame(f):
    t = f / FPS
    flood = t < W1
    s.view_settings.exposure = 7.0 * white_k(t)
    FLOOD.hide_render = not flood
    LIP.obj.hide_render = True
    if flood: set_flood(t); set_curl(t)
    else:
        WAVE.hide_render = True
        for d in SPRAY: d.location = (0, 0, -9)
    ph = set_tank(t, flood)
    tops = set_el(t, flood)
    # the train on the el: rides the deck, tips as the posts give way
    zf, _, _ = deck_z(TRAIN_Y - 6.0, tops); zb, _, _ = deck_z(TRAIN_Y + 6.0, tops); zc, xc, _ = deck_z(TRAIN_Y, tops)
    TRAIN_ROOT.location = (TRAIN_X + xc, TRAIN_Y, (zf + zb) / 2 + 0.02)
    roll = -0.6 * sum(post_tilt(P, t, flood) for P in POSTS if abs(P['y'] - TRAIN_Y) < 9)
    TRAIN_ROOT.rotation_euler = (math.atan2(zb - zf, 12.0), roll * 0.5, 0)
    # firehouse shoved off its footing toward the harbour; the shed goes flat
    fk = (ss(FH_HIT, FH_HIT + 1.4, t) * 0.45 + 0.55 * ss(10.3, 13.0, t)) if flood else 0.0
    FH.location = (13.0 + 4.5 * fk, -16.0 - 1.2 * fk, 0); FH.rotation_euler = (0, math.radians(-7 * fk), math.radians(-9 * fk))
    sk = ss(SH_HIT, SH_HIT + 0.6, t) if flood else 0.0
    SHED.location = (8.6 + 1.2 * sk, -31.0 - 2.5 * sk, 0); SHED.rotation_euler = (math.radians(-12 * sk), 0, math.radians(20 * sk))
    SH_WALL.scale = (1.6, 2.2, 1.3 * (1 - 0.82 * sk)); SH_WALL.location = (0, 0, 1.3 * (1 - 0.82 * sk))
    SH_ROOF.location = (0.3 * sk, 0, 2.75 - 2.13 * sk); SH_ROOF.rotation_euler = (0, math.radians(-10 * sk), 0)
    SH_DOOR.hide_render = sk > 0.3
    # debris
    for D in DEBRIS:
        p, rot = debris_at(D, t) if flood else (V(D['x'], D['y'], 0), (0, 0, D['ph']))
        D['e'].location = p + (V(0, 0, 0.45) if D['r'] < 0.5 else V(0, 0, 0)); D['e'].rotation_euler = rot
        if not flood and D['x'] < 6.5 and D is not DEBRIS[0]: D['e'].location = V(D['x'], D['y'], 0.45)
    # the runners: flat out, then stuck waist-deep
    for R in RUNNERS:
        P = R['p']; P.hide(not flood)
        if not flood: continue
        y, caught = runner_state(R, t)
        P.place(V(R['x'], y, 0), 0.0)
        if not caught:
            P.run(t, R['ph'], 1.0); P.breathe(t, R['ph'], False)
        else:
            tc = R['tc']; blend = ss(tc, tc + 0.5, t)
            fight = 1.0 - 0.55 * ss(VO[3][0] + 0.5, VO[4][1], t)
            P.run(t, R['ph'], 1 - blend)
            if blend > 0.5: P.stuck(t, R['ph'], fight)
            P.breathe(t, R['ph'], t > VO[3][0] + 0.3)
    # 1918: kids catching the drips, the painter hiding the leaks
    for K in KIDS:
        P = K['p']; P.hide(flood)
        if flood: continue
        nrm = V(math.cos(K['phi']), math.sin(K['phi']), 0)
        P.place(TC + nrm * (TR + 0.72), K['phi'] - math.pi / 2)
        P.run(t, 0, 0.0); P.hip.location = (0, 0, 0.95)
        P.torso.rotation_euler = (math.radians(4), 0, 0)
        P.arms[1].rotation_euler = (math.radians(-78), 0, math.radians(-4))
        P.arms[0].rotation_euler = (math.radians(-6 * math.sin(2 * t + K['phi'])), 0, math.radians(6))
        P.head.rotation_euler = (math.radians(-18), 0, 0)
    bpy.context.view_layer.update()
    for i, d in enumerate(DRIPS):
        d.hide_render = flood or i >= len(KIDS) * 2
        if d.hide_render: continue
        K = KIDS[i // 2]; S = min(STREAKS, key=lambda S_: abs(S_['phi'] - K['phi']))
        cup = K['cup'].matrix_world.translation
        top = TC + V(math.cos(S['phi']), math.sin(S['phi']), 0) * (TR + 0.08) + V(0, 0, S['z1'] - 0.1)
        u = ((t * 1.4) + 0.5 * (i % 2)) % 1.0
        d.location = lerp(top, cup + V(0, 0, 0.06), u * u)
    paint_on = (not flood) and t > VO[6][0] - 0.25
    for o in PAINTER_SET: o.hide_render = not paint_on
    PAINTER.hide(not paint_on)
    if paint_on:
        h = ph if ph else 0.3
        nrm = V(math.cos(PAINT_PHI), math.sin(PAINT_PHI), 0); tan = V(-nrm.y, nrm.x, 0)
        pz = max(0.0, h - 1.75)
        base = TC + nrm * (TR + 0.75)
        PLANK.location = base + V(0, 0, pz - 0.06 if pz > 0 else -0.2); PLANK.rotation_euler = (0, 0, PAINT_PHI + math.pi / 2)
        PLANK.hide_render = pz <= 0.0
        for o, sd in zip(ROPES, (-1, 1)):
            beam(o, base + tan * (sd * 1.35) + V(0, 0, pz), TC + nrm * (TR + 0.75) + tan * (sd * 1.35) + V(0, 0, TH + 0.4)); o.scale = (0.025, o.scale[1], 0.025)
            o.hide_render = pz <= 0.0
        PAINTER.place(base + V(0, 0, pz), PAINT_PHI - math.pi / 2)
        PAINTER.run(t, 0, 0.0); PAINTER.hip.location = (0, 0, 0.95)
        stroke = math.sin(7.0 * t)
        PAINTER.torso.rotation_euler = (math.radians(-6), 0, 0)
        PAINTER.arms[0].rotation_euler = (math.radians(-120 - 12 * stroke), 0, math.radians(8))
        PAINTER.arms[1].rotation_euler = (math.radians(-120 - 12 * stroke), 0, math.radians(-8))
        PAINTER.head.rotation_euler = (math.radians(-22), 0, 0)
        bpy.context.view_layer.update()
        hand = (PAINTER.arms[0].matrix_world @ V(0, 0, -0.53) + PAINTER.arms[1].matrix_world @ V(0, 0, -0.53)) / 2
        tip = TC + nrm * (TR + 0.2) + V(0, 0, max(0.35, h - 0.12 + 0.12 * stroke))
        beam(POLE, hand, tip); POLE.scale = (0.025, POLE.scale[1], 0.025)
        ROLLER.location = tip; ROLLER.rotation_euler = (0, math.radians(90), PAINT_PHI + math.pi / 2)
    cp, ct, lens = cam_at(t)
    look(cam, cp, ct); cam.data.lens = lens

def check(f):
    """Contact checks: runners vs posts and each other and debris, debris on the surface, train on the deck, cups under drips, pole tip on the wall."""
    t = f / FPS; msgs = []
    flood = t < W1
    if flood:
        for R in RUNNERS:
            p = R['p'].root.location
            for P in POSTS:
                for sx in (-1, 1):
                    q = P['objs'][0 if sx < 0 else 1].matrix_world.translation
                    if math.hypot(p.x - q.x, p.y - q.y) < 0.55 and abs(P['y'] - p.y) < 2: msgs.append('runner %s into post y=%d' % (R['p'].root.name, P['y']))
            for D in DEBRIS:
                q = D['e'].location
                if math.hypot(p.x - q.x, p.y - q.y) < 0.35 + D['r'] + 0.35: msgs.append('debris hits %s' % R['p'].root.name)
        for i, a in enumerate(RUNNERS):
            for b in RUNNERS[i + 1:]:
                if (a['p'].root.location - b['p'].root.location).length < 0.7: msgs.append('runners overlap')
        for D in DEBRIS:
            q = D['e'].location
            if q.z < -0.05: msgs.append('debris below ground')
            for P in POSTS:
                if abs(q.y - P['y']) < D['r'] + 0.3 and min(abs(q.x - 3.2), abs(q.x + 3.2)) < D['r'] + 0.25: msgs.append('debris into post')
        bot = TRAIN_ROOT.matrix_world @ V(0, 0, 0)
        zc, _, _ = deck_z(TRAIN_Y, set_el(t, flood))
        if abs(bot.z - zc) > 0.35: msgs.append('train off the deck by %.2f' % (bot.z - zc))
    else:
        for K in KIDS:
            c = K['cup'].matrix_world.translation; r = (V(c.x, c.y, 0) - TC).length - TR
            if r < 0.1: msgs.append('cup into tank %.2f' % r)
            if r > 0.45: msgs.append('cup far from wall %.2f' % r)
            hr = (V(K['p'].root.location.x, K['p'].root.location.y, 0) - TC).length - TR
            if hr < 0.35: msgs.append('kid into tank')
        if not PLANK.hide_render or not POLE.hide_render:
            r = (V(PLANK.location.x, PLANK.location.y, 0) - TC).length - TR
            if r < 0.4: msgs.append('plank into tank')
            pr = (V(PAINTER.root.location.x, PAINTER.root.location.y, 0) - TC).length - TR
            if pr < 0.45: msgs.append('painter into tank %.2f' % pr)
    return msgs

frames = ONLY if ONLY else range(F0, F1)
for f in frames:
    frame(f)
    if CHECK:
        bpy.context.view_layer.update()
        m = check(f)
        if m: print('CHECK', f, m, flush=True)
        continue
    s.frame_current = f
    s.render.filepath = os.path.join(out, 'f_%05d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('frame', f, flush=True)
