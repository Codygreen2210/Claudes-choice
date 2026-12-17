# The St. Francis Dam (March 12, 1928). Pastel cel-shaded Short, one continuous shot.
#   python3 dam.py OUTDIR F0 F1 [--scale S] [--samples N] [--only f1,f2,...] [--check]
# Layout (metres): San Francisquito Canyon runs down -y from the dam at y = 0; the dam (205 ft tall, ~1,300 ft long) arcs across it.
# Night: cracks, the wings burst (the middle stands), the wave runs down the canyon past Powerhouse No. 2 and onto the valley houses.
# A white flash jumps to that morning: the dam keeper finds a muddy leak at the west end; the builder looks at it and calls it safe.
# A quick day-to-night time-lapse lands back on frame one (the loop).
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pastel_toon'))
from toonlib import *
from mathutils import Matrix
import kit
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
W1 = (VO[3][1] + VO[4][0]) / 2          # white flash: midnight -> that morning
TB = (VO[0][1] + VO[1][0]) / 2          # the wings burst, right after "...split apart" (between lines, so the boom doesn't cover the voice)
DUSK0, DUSK1 = VO[6][0] - 0.3, VO[7][0] + 0.5   # time-lapse back to night
rnd = random.Random(11)

sky('#9fd0f5', '#f8e3ec')
SUN = sun((math.radians(48), 0, math.radians(-30)), 3.0)
WORLD_RAMP = [n for n in s.world.node_tree.nodes if n.type == 'VALTORGB'][0]

# ---------------------------------------------------------------- terrain
def floor_z(y):
    y = np.asarray(y, float)
    return np.where(y >= 0, -10.0, 0.012 * y)
def cx_of(y):
    y = np.asarray(y, float)
    return np.where(y < -300, 40.0 * np.sin((y + 300) / 500.0), 0.0)
def halfw(y):
    y = np.asarray(y, float)
    return 30.0 + np.maximum(0.0, -y - 900.0) * 0.25
def gz(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    d = np.maximum(0.0, np.abs(x - cx_of(y)) - halfw(y))
    z = floor_z(y) + 0.36 * np.minimum(d, 170.0) + 0.9 * np.maximum(0.0, d - 170.0)
    z = z + 2.5 * np.sin(x / 37.0) * np.sin(y / 53.0) * np.minimum(1.0, d / 20.0)
    return z
def gzf(x, y): return float(gz(x, y))
def P(x, y, dz=0.0): return V(x, y, gzf(x, y) + dz)

TX_ = np.arange(-900, 901, 12.0)
TY_ = np.concatenate([np.arange(600, 200, -20.0), np.arange(200, -1700, -6.0), np.arange(-1700, -4840, -40.0)])
tv = [(float(x), float(y), gzf(x, y)) for x in TX_ for y in TY_]
NTY = len(TY_)
tf = [(i * NTY + j, (i + 1) * NTY + j, (i + 1) * NTY + j + 1, i * NTY + j + 1) for i in range(len(TX_) - 1) for j in range(NTY - 1)]
TERRAIN = mesh_obj('terrain', tv, tf, toon('dirt', '#e7cfb3', amb=0.86), outline=False, sm=True)
OCEAN = prim('cube', (0, -5600, -55.6), (3000, 1000, 0.5), mat=toon('ocean', '#8fc8ea', amb=0.9), outline=False)
TREE_M = [toon('tree%d' % i, c) for i, c in enumerate(('#9fd9a8', '#b5e3a1', '#8fcf9f'))]
TRUNK = toon('trunk', '#c49a7a')
TREES = []
for i in range(150):
    y = rnd.uniform(-1650, -250); x = float(cx_of(y)) + rnd.uniform(-1, 1) * (float(halfw(y)) + 60)
    z = gzf(x, y); r = rnd.uniform(3, 6)
    a_ = prim('cyl', (x, y, z + r * 0.5), (0.5, 0.5, r * 0.5), mat=TRUNK, w=0.05, seg=8)
    b_ = prim('sphere', (x, y, z + r * 1.3), (r, r, r * 0.9), mat=TREE_M[i % 3], w=0.12, seg=14)
    TREES.append(dict(o=(a_, b_), x=x, y=y, top=z + r * 2.2))
for i in range(60):   # chaparral on the slopes
    x = rnd.uniform(-400, 400); y = rnd.uniform(-1200, 300)
    if abs(x - float(cx_of(y))) < float(halfw(y)) + 15 or (y > -40 and abs(x) < 230): continue
    z = gzf(x, y); r = rnd.uniform(2, 4)
    prim('sphere', (x, y, z + r * 0.4), (r, r, r * 0.6), mat=TREE_M[(i + 1) % 3], w=0.1, seg=12)

ROCK_M = [toon('rock%d' % i, c) for i, c in enumerate(('#cfc8df', '#bdb5d3', '#d8cfe4'))]
for i in range(170):
    y = rnd.uniform(-1650, -60); x = float(cx_of(y)) + rnd.uniform(-1, 1) * (float(halfw(y)) + 120)
    r = rnd.uniform(0.8, 3.2)
    prim('sphere', (x, y, gzf(x, y) + r * 0.25), (r * rnd.uniform(1, 1.6), r, r * 0.6), rot=(0, 0, rnd.uniform(0, 3)), mat=ROCK_M[i % 3], w=0.06, seg=10)
ROAD_Y = np.arange(-60.0, -1660.0, -8.0)
def road_x(y): return float(cx_of(y)) + float(halfw(y)) * 0.45 + 6.0
rv_ = []
for y in ROAD_Y:
    for sd in (-1, 1):
        x = road_x(y) + sd * 3.2; rv_.append((x, float(y), gzf(x, y) + 0.12))
rf_ = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(ROAD_Y) - 1)]
ROAD = mesh_obj('road', rv_, rf_, toon('road', '#f3e2c8', amb=0.9), outline=False, sm=True)
POLE_M = toon('pole', '#a98a74'); WIRE_M = toon('wire', '#5c5a8a', amb=1.0)
POLES = []
for y in np.arange(-80.0, -1640.0, -48.0):
    x = road_x(y) + 5.0; z = gzf(x, y)
    pv = empty('pole', (x, float(y), z))
    a_ = prim('cyl', (0, 0, 5.0), (0.22, 0.22, 5.0), mat=POLE_M, w=0.04, seg=8); a_.parent = pv
    b_ = prim('cube', (0, 0, 9.3), (1.6, 0.12, 0.12), mat=POLE_M, w=0.03); b_.parent = pv
    POLES.append(dict(pv=pv, y=float(y), x=x, z=z, tilt=rnd.uniform(1.0, 1.4) * (1 if rnd.random() < 0.5 else -1)))
WIRES = []
for A_, B_ in zip(POLES[:-1], POLES[1:]):
    for sd in (-1.4, 1.4):
        tb_ = Tube('wire', 10, WIRE_M, outline=False, nring=5)
        p0 = V(A_['x'] + sd, A_['y'], A_['z'] + 9.45); p1 = V(B_['x'] + sd, B_['y'], B_['z'] + 9.45)
        pts_ = [lerp(p0, p1, k / 10) - V(0, 0, 1.2 * math.sin(math.pi * k / 10)) for k in range(11)]
        tb_.set(pts_, [0.05] * 11)
        WIRES.append(dict(o=tb_.obj, y=min(A_['y'], B_['y'])))
COT = empty('cottage')
COT_X, COT_Y = -14.0, -112.0
COT_P = [prim('cube', (0, 0, 2.6), (4.2, 3.4, 2.6), mat=toon('cot', '#f5d6b5'), w=0.06),
         prim('cyl', (0, 0, 6.4), (5.3, 4.3, 1.3), mat=toon('cotroof', '#c98a8a'), w=0.06, top=0.05, seg=4),
         prim('cube', (2.4, 1.0, 6.6), (0.4, 0.4, 1.5), mat=toon('chim', '#c9a7a0'), w=0.03),
         prim('cube', (0, -3.9, 0.3), (2.6, 0.6, 0.3), mat=toon('porch', '#e8c49a'), w=0.03)]
COT_P[1].rotation_euler = (0, 0, math.radians(45))
COT_W = [prim('cube', (wx, -3.43, 2.9), (0.7, 0.05, 0.7), mat=toon('window', '#ffe7a3', amb=1.0, glow=1.6), w=0.03) for wx in (-2.0, 2.0)]
for o in COT_P + COT_W: o.parent = COT
COT_Z = gzf(COT_X, COT_Y)

# ---------------------------------------------------------------- the dam: an arc of concrete blocks
DAM_M = toon('concrete', '#e3deef'); DAM_TOP = toon('crest', '#f4f1fa')
LIFT_M = toon('lift', '#cbc3e0'); RAIL_M = toon('rail', '#8f88b8')
def beam(o, p, q):
    d = q - p
    o.location = (p + q) / 2
    o.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    o.scale = (o.scale[0], d.length / 2, o.scale[2])
CREST = 62.0
def yd(x): return 22.0 * (1 - (x / 210.0) ** 2)
NC = 18; XS = np.linspace(-205, 205, NC + 1)
BLOCKS = []
for j in range(NC):
    xa, xb = float(XS[j]), float(XS[j + 1]); xc = (xa + xb) / 2
    zg = min(gzf(xa, 0), gzf(xb, 0)) - 2.0
    if zg > CREST - 3: continue
    for zlo, zhi in ((zg, (zg + CREST) / 2), ((zg + CREST) / 2, CREST)):
        vs = []
        for x in (xa, xb):
            for z in (zlo, zhi):
                up = yd(x); dn = up - 5.0 - 0.3 * (CREST - z)
                vs += [(x - xc, up, z), (x - xc, dn, z)]
        # vs order per x: (lo up, lo dn, hi up, hi dn)
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (2, 3, 7, 6), (0, 4, 5, 1)]
        piv = empty('blk', (xc, 0, 0))
        o = mesh_obj('blk', vs, f, DAM_M if zhi < CREST else DAM_TOP, w=0.25); o.parent = piv
        lines_ = []
        for zl in np.arange(zlo + 3.2, zhi - 1.0, 4.6):
            pv_ = []
            for x in (xa + 0.05, xb - 0.05):
                up = yd(x); dn = up - 5.0 - 0.3 * (CREST - zl)
                pv_ += [(x - xc, dn - 0.12, zl - 0.22), (x - xc, dn - 0.12, zl + 0.22)]
            lo = mesh_obj('lift', pv_, [(0, 1, 3, 2)], LIFT_M, outline=False); lo.parent = piv; lines_.append(lo)
        if zhi >= CREST:
            for x in np.arange(xa + 1.0, xb, 3.8):
                pst = prim('cube', (x - xc, yd(x) - 4.7, CREST + 0.6), (0.12, 0.12, 0.6), mat=RAIL_M, w=0.03); pst.parent = piv
            r0 = V(xa - xc, yd(xa) - 4.7, CREST + 1.15); r1 = V(xb - xc, yd(xb) - 4.7, CREST + 1.15)
            rl = prim('cube', (0, 0, 0), (0.1, 1, 0.08), mat=RAIL_M, w=0.03); beam(rl, r0, r1); rl.scale = (0.1, rl.scale[1], 0.08); rl.parent = piv
        brk = abs(xc) > 30
        dl = (abs(xc + 34.2) / 70.0) if xc < 0 else (0.35 + (xc - 34.2) / 70.0)
        toe = V(xc, yd(xc) - 5.0 - 0.3 * (CREST - zlo), zlo)
        BLOCKS.append(dict(piv=piv, o=o, x=xc, zlo=zlo, zhi=zhi, brk=brk, d=rnd.uniform(140, 330), tum=rnd.uniform(-0.9, 0.9),
                           spin=rnd.uniform(-0.5, 0.5), delay=dl + (0.12 if zhi < CREST else 0.0), toe=toe, ymid=yd(xc) - 12.0,
                           h=zhi - zlo))
def block_pose(B, t, night1):
    """Shoved out by the water behind it: tips forward on its toe, then rides the flood down the canyon and settles."""
    if not night1 or not B['brk'] or t < TB + B['delay']:
        jig = 0.0
        if night1 and B['brk'] and t > TB - 1.2: jig = 0.15 * math.sin(40 * t + B['x']) * ss(TB - 1.2, TB, t)
        return V(B['x'] + jig, 0, 0), (0, 0, 0)
    ts = TB + B['delay']
    th = math.radians(55) * ss(ts, ts + 0.8, t)
    Rm = Matrix.Rotation(th, 3, 'X')                 # +x rotation tips the top toward -y (downstream)
    toe_l = B['toe'] - V(B['x'], 0, 0)
    off = toe_l - Rm @ toe_l
    if t <= ts + 0.8:
        return V(B['x'], 0, 0) + off, (th, 0, 0)
    # riding: carried just behind the front until it has gone its distance, then it settles on the bed
    D0 = front_d(ts + 0.8)
    run = min(B['d'], 0.8 * (front_d(t) - D0))
    yc = B['ymid'] - run
    settle = ss(B['d'] * 0.85, B['d'], run)
    zc_now = B['zlo'] + 0.5 * B['h'] * math.cos(th)
    float_z = float(surface_z(yc, t)) - 0.35 * B['h']
    bed_z = gzf(B['x'], yc) + 0.3 * B['h']
    zc = float_z * (1 - settle) + bed_z * settle
    zc = max(zc, gzf(B['x'], yc) + 0.25 * B['h'])
    k = min(1.0, run / 60.0)
    rot = (th + B['tum'] * k, B['spin'] * k, 0.3 * B['spin'] * k)
    return V(B['x'] * (1 - 0.15 * k), -run, zc - zc_now) + off, rot

# cracks and jets on the face of the wings before they go
CRACK_M = toon('crack', '#4b4570', amb=1.0)
CRACKS = []
for sx in (-1, 1):
    for k in range(3):
        pts = []
        x = sx * rnd.uniform(21, 24) if sx < 0 else rnd.uniform(22, 25); z = rnd.uniform(4, 10) + 15 * k
        for i in range(24):
            pts.append((x, z)); x += sx * rnd.uniform(0.8, 3.6); z += rnd.uniform(-0.6, 2.6)
        CRACKS.append(dict(tube=Tube('crack', 23, CRACK_M, outline=False, nring=6), pts=pts, k=k))
def face_pt(x, z, off=0.6):
    up = yd(x); dn = up - 5.0 - 0.3 * (CREST - z)
    return V(x, dn - off, z)
JET_M = toon('jet', '#e9f6ff', amb=1.0)
JETS = [prim('sphere', (0, 0, -99), (1, 1, 1), mat=JET_M, w=0.04, seg=10) for _ in range(70)]
for d in JETS: d.visible_shadow = False
def crack_amt(t, night1):
    if night1: return 0.45 + 0.55 * ss(0.0, TB - 0.2, t)
    return 0.45 * ss(DUSK1 + 0.4, TOTAL, t)
def set_cracks(t, night1, day):
    c = crack_amt(t, night1)
    broken = night1 and t > TB
    for C in CRACKS:
        n = max(2, int(len(C['pts']) * min(1.0, c * 1.2 - C['k'] * 0.12)))
        vis = (not day) and c > 0.02 and not broken and n > 2
        C['tube'].obj.hide_render = not vis
        if vis:
            pts = [face_pt(x, z) for x, z in C['pts'][:n]]
            pts = [lerp(pts[0], pts[-1], 0)] if len(pts) < 2 else pts
            while len(pts) < 24: pts.append(pts[-1] + V(0.001, 0, 0.001))
            C['tube'].set(pts, [1.0 + 0.6 * c] * 24)
    for i, d in enumerate(JETS):
        C = CRACKS[i % len(CRACKS)]
        n = int(len(C['pts']) * min(1.0, c * 1.2 - C['k'] * 0.12))
        if day or broken or n < 4 or c < 0.25: d.location = (0, 0, -99); continue
        x0, z0 = C['pts'][(i * 7) % n]
        u = ((t * 1.3 + i * 0.173) % 1.0)
        p = face_pt(x0, z0, 0.8)
        sp = 10.0 + 16.0 * c
        d.location = p + V(0.3 * math.sin(i), -sp * u, -9.8 * 0.5 * (u * 0.9) ** 2 * 3)
        r = (1.0 + 1.6 * c) * (0.6 + 0.7 * u)
        d.scale = (r, r * 1.6, r)

# ---------------------------------------------------------------- reservoir and flood
GUSH = []
for B in [B_ for B_ in BLOCKS if B_['brk'] and B_['zhi'] >= CREST]:
    xs_ = [B['x'] - 10.8, B['x'] + 10.8]; n_ = 14
    vs = [(0.0, 0.0, 0.0)] * (2 * (n_ + 1))
    fs = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_)]
    o = mesh_obj('gush', vs, fs, None, w=0.2, sm=True)
    GUSH.append(dict(o=o, B=B, xs=xs_, n=n_, co=np.zeros(2 * (n_ + 1) * 3, dtype=np.float32)))
WATER = kit.toon('water', '#73b8de', amb=0.85)
_wn = WATER.node_tree.nodes; _wl = WATER.node_tree.links
_wout = [n for n in _wn if n.type == 'OUTPUT_MATERIAL'][0]; _wlast = _wout.inputs[0].links[0].from_node
_g = _wn.new('ShaderNodeBsdfToon'); _g.component = 'GLOSSY'; _g.inputs['Size'].default_value = 0.05; _g.inputs['Smooth'].default_value = 0.02
_g.inputs['Color'].default_value = (0.35, 0.45, 0.55, 1)
_a = _wn.new('ShaderNodeAddShader'); _wl.new(_wlast.outputs[0], _a.inputs[0]); _wl.new(_g.outputs[0], _a.inputs[1]); _wl.new(_a.outputs[0], _wout.inputs[0])
FOAM = toon('foam', '#ffffff', amb=0.95)
for G in GUSH: G['o'].data.materials.clear(); G['o'].data.materials.append(WATER)
def set_gush(t, night1):
    WL = res_level(t, night1)
    for G in GUSH:
        B = G['B']; ts = TB + B['delay']
        on = night1 and t > ts + 0.1 and WL > 8
        G['o'].hide_render = not on
        if not on: continue
        grow = ss(ts + 0.1, ts + 0.9, t)
        reach = 34.0 * grow
        k = 0
        for i in range(G['n'] + 1):
            u = i / G['n']
            for x in G['xs']:
                xx = x + (1 if x > B['x'] else -1) * 3.0 * u
                y0 = yd(xx) - 1.0
                y = y0 - reach * (0.35 * u + 0.65 * u * u) - 4.0 * u
                gnd = gzf(xx, y)
                z = WL - 2.0 - (WL - 2.0 - gnd) * (u ** 1.4) + 3.0 * math.sin(math.pi * u) * grow
                z = max(z, gnd + 0.4)
                G['co'][k] = xx; G['co'][k + 1] = y; G['co'][k + 2] = z; k += 3
        G['o'].data.vertices.foreach_set('co', G['co']); G['o'].data.update()
RES = prim('cube', (0, 450, 0), (500, 450, 0.3), mat=WATER, outline=False)
def res_level(t, night1):
    if night1 and t > TB: return 60.0 - 34.0 * ss(TB, TB + 11.0, t)
    return 60.0
# front: distance down the canyon from the dam toe
_TT = np.arange(0, 40, 0.01)
def _v(t):
    if t < TB + 0.7: return 0.0
    v = 30.0
    v += (VMAX - 30.0) * ss(9.7, 10.5, t)
    v -= (VMAX - 25.0) * ss(13.6, 14.8, t)
    return v
VMAX = 200.0
_DD = np.cumsum([_v(t) * 0.01 for t in _TT])
def front_d(t): return float(np.interp(t, _TT, _DD)) + (6.0 if t > TB + 0.7 else 0.0)
def front_h(t):
    D = front_d(t); return 40.0 * math.exp(-D / 300.0) + 6.0
GX = np.arange(-264, 265, 4.0); GY = np.arange(6.0, -1702.0, -4.0)
GXX, GYY = np.meshgrid(GX, GY, indexing='ij')
GZ = gz(GXX, GYY); NGY = len(GY)
fv = [(0.0, 0.0, 0.0)] * (len(GX) * NGY)
ff = [(i * NGY + j, (i + 1) * NGY + j, (i + 1) * NGY + j + 1, i * NGY + j + 1) for i in range(len(GX) - 1) for j in range(NGY - 1)]
FLOOD = mesh_obj('flood', fv, ff, WATER, w=0.3, sm=True)
_fco = np.zeros(len(GX) * NGY * 3, dtype=np.float32); _fco[0::3] = GXX.ravel(); _fco[1::3] = GYY.ravel()
def surface_z(y, t):
    """Water surface height along the canyon (flat across it)."""
    y = np.asarray(y, float)
    D = front_d(t); H = front_h(t); yF = -D
    WL = res_level(t, True)
    u = np.clip(y / min(-1.0, yF), 0.0, 1.0)
    z = floor_z(y) + H * (0.5 + 0.5 * u * u)          # a bore: tallest at the front, lower behind it (the gushes fill in at the dam)
    z = z + 0.22 * H * np.exp(-((y - yF) / 30.0) ** 2) + 0.9 * np.sin(y / 9.0 + 3 * t) * np.sin(y / 23.0)
    return z
def set_flood(t):
    D = front_d(t); yF = -D
    z = surface_z(GYY, t)
    WL = res_level(t, True)
    z = np.minimum(z, WL - 1.0)
    wet = (GYY > yF) & (z > GZ + 0.2) & ~((np.abs(GXX) < 24.0) & (GYY > -16.0))
    zz = np.where(wet, z, GZ - 1.5)
    _fco[2::3] = zz.ravel()
    FLOOD.data.vertices.foreach_set('co', _fco); FLOOD.data.update()
# breaking face swept across the canyon at the front
WPROF = [(-2.2, 0.80), (-1.2, 0.95), (-0.5, 1.04), (-0.05, 1.08), (0.25, 1.0), (0.42, 0.84), (0.44, 0.7), (0.32, 0.64),
         (0.14, 0.7), (0.02, 0.62), (-0.05, 0.45), (-0.02, 0.26), (0.05, 0.1), (0.12, 0.0)]
NWX = 150; NWP = len(WPROF)
wf = [(i * NWP + j, (i + 1) * NWP + j, (i + 1) * NWP + j + 1, i * NWP + j + 1) for i in range(NWX - 1) for j in range(NWP - 1)]
WAVE = mesh_obj('wave', [(0, 0, -99)] * (NWX * NWP), wf, WATER, w=0.35, sm=True)
WAVE.data.materials.append(FOAM)
for p in WAVE.data.polygons:
    j = p.index % (NWP - 1)
    p.material_index = 1 if j <= 4 else 0
_wco = np.zeros(NWX * NWP * 3, dtype=np.float32)
FOAMS = [prim('sphere', (0, 0, -99), (1, 1, 1), mat=FOAM, w=0.08, seg=10) for _ in range(90)]
for d in FOAMS: d.visible_shadow = False
def wave_span(yF, top):
    xs = np.linspace(-300, 300, 1201)
    g = gz(xs, np.full_like(xs, yF))
    ok = xs[g < top - 2.0]
    if len(ok) < 2: return None
    return float(ok.min()), float(ok.max())
DEB = []
for i in range(34):
    if i % 3 == 0:
        o = prim('cyl', (0, 0, 0), (0.5, 0.5, 4.5), rot=(0, 0, 0), mat=TRUNK, w=0.04, seg=8)
    else:
        o = prim('cube', (0, 0, 0), (0.25, 2.6, 0.12), mat=toon('plank', '#e8c49a'), w=0.03)
    DEB.append(dict(o=o, fx=rnd.uniform(0.05, 0.95), lag=rnd.uniform(6, 60), ph=rnd.uniform(0, 6)))
FOAMP = [prim('sphere', (0, 0, -99), (1, 1, 1), mat=FOAM, outline=False, seg=10) for _ in range(46)]
FOAMP_K = [(rnd.uniform(0.05, 0.95), rnd.uniform(4, 140), rnd.uniform(2, 6)) for _ in range(46)]
def set_debris(t, on):
    if not on or t < TB + 0.6:
        for d in DEB: d['o'].hide_render = True
        for d in FOAMP: d.location = (0, 0, -99)
        return
    D = front_d(t); yF = -D
    for d in DEB:
        y = yF + d['lag'] * (1 + 0.3 * math.sin(d['ph']))
        top = float(surface_z(y, t))
        sp = wave_span(y, top)
        if sp is None or y > -10: d['o'].hide_render = True; continue
        d['o'].hide_render = False
        x = sp[0] + (sp[1] - sp[0]) * d['fx']
        d['o'].location = (x, y, top + 0.2)
        d['o'].rotation_euler = (1.57 + 0.4 * math.sin(2 * t + d['ph']), 0.3 * math.sin(1.3 * t + d['ph']), d['ph'] + 0.6 * t)
    for d, (fx_, lag, r) in zip(FOAMP, FOAMP_K):
        y = yF + lag
        top = float(surface_z(y, t)); sp = wave_span(y, top)
        if sp is None or y > -10: d.location = (0, 0, -99); continue
        d.location = (sp[0] + (sp[1] - sp[0]) * fx_, y, top + 0.15); d.scale = (r, r * 1.8, 0.12)
def set_wave(t, on):
    if not on or t < TB + 0.9:
        WAVE.hide_render = True
        for d in FOAMS: d.location = (0, 0, -99)
        return
    D = front_d(t); yF = -D; H = front_h(t)
    top = float(floor_z(yF)) + H
    sp = wave_span(yF, top)
    if sp is None: WAVE.hide_render = True; return
    WAVE.hide_render = False
    x0, x1 = sp; k = 0
    for i in range(NWX):
        x = x0 + (x1 - x0) * i / (NWX - 1)
        roll = 0.05 * math.sin(x / 13.0 + 5 * t)
        for (u, zf) in WPROF:
            yy = yF - (u + (roll if zf > 0.5 else 0.0)) * H * 0.9
            base = gzf(x, yF)
            zz = max(base, top - (1.0 - zf) * (top - base)) if zf < 1.0 else top + (zf - 1.0) * H
            if zf >= 0.6: zz = top - (1.0 - zf) * H
            _wco[k] = x; _wco[k + 1] = yy; _wco[k + 2] = zz; k += 3
    WAVE.data.vertices.foreach_set('co', _wco); WAVE.data.update()
    n = len(FOAMS)
    for i, d in enumerate(FOAMS):
        per = 1.0 + 0.4 * ((i * 37) % 7) / 7
        u = ((t + i * 0.131) / per) % 1.0; tt = u * per; t0 = t - tt
        if t0 < TB + 0.3: d.location = (0, 0, -99); continue
        D0 = front_d(t0); y0 = -D0 - 0.3 * front_h(t0); top0 = float(floor_z(-D0)) + front_h(t0)
        sp0 = wave_span(-D0, top0)
        if sp0 is None: d.location = (0, 0, -99); continue
        x = sp0[0] + (sp0[1] - sp0[0]) * ((i * 53) % n) / n
        vy = -(6 + 5 * ((i * 17) % 5) / 5); vz = 2 + 3 * ((i * 29) % 5) / 5
        z = top0 + vz * tt - 4.9 * tt * tt
        if z < top0 - 3 or t > 9.8: d.location = (0, 0, -99); continue
        r = (0.35 + 0.35 * ((i * 11) % 4) / 4) * (1 - 0.6 * u)
        d.location = (x, y0 + vy * tt, z); d.scale = (r, r, r * 0.9)

# ---------------------------------------------------------------- powerhouse, valley homes, lights
CONC = toon('powerhouse', '#d9d3ea'); ROOFP = toon('phroof', '#b9a7d6')
PH_X, PH_Y = -2.0, -520.0
PH = []
for dx, dy, sx, sy, sz in ((0, 0, 14, 9, 7), (0, 0, 14.5, 9.5, 0.6), (-9, 4, 4, 4, 11)):
    o = prim('cube', (0, 0, 0), (sx, sy, sz), mat=CONC if sz != 0.6 else ROOFP, w=0.2)
    PH.append(dict(o=o, dx=dx, dy=dy, sz=sz, tum=rnd.uniform(-1, 1)))
PH_Z = gzf(PH_X, PH_Y)
GLOW = toon('window', '#ffe7a3', amb=1.0, glow=1.6); DARKW = toon('darkwin', '#5c5a8a', amb=0.9)
HOUSE_C = ['#f5c9a8', '#e9b8c9', '#f2b3a0', '#cfe3f2', '#f4d9a6', '#d8c4ef']
HOMES = []
for i, (hx, hy) in enumerate(((-62, -1005), (-34, -1018), (0, -1000), (-77, -1040), (-17, -1052), (16, -1036), (-47, -1070))):
    root = empty('home%d' % i)
    col = toon('home%d' % i, HOUSE_C[i % 6])
    parts = [prim('cube', (0, 0, 3.0), (5.0, 4.0, 3.0), mat=col, w=0.08),
             prim('cyl', (0, 0, 7.4), (6.2, 4.8, 1.4), rot=(0, 0, 0), mat=toon('homeroof', '#9d7fc9'), w=0.08, top=0.05, seg=4)]
    parts[1].rotation_euler = (0, 0, math.radians(45))
    parts.append(prim('cube', (2.6, 1.2, 8.0), (0.45, 0.45, 1.6), mat=toon('chim', '#c9a7a0'), w=0.03))
    parts.append(prim('cube', (0, -4.7, 0.25), (3.2, 0.7, 0.25), mat=toon('porch', '#e8c49a'), w=0.03))
    for fx_ in np.arange(-6.0, 6.1, 1.0):
        parts.append(prim('cube', (fx_, -7.6, 0.55), (0.07, 0.07, 0.55), mat=toon('fence', '#fbf3ea'), w=0.015))
    parts.append(prim('cube', (0, -7.6, 0.75), (6.0, 0.05, 0.06), mat=toon('fence', '#fbf3ea'), w=0.015))
    wins = []
    for wx in (-2.6, 2.6):
        for wy in (-4.03, 4.03):
            wins.append(prim('cube', (wx, wy, 3.4), (0.9, 0.05, 0.9), mat=GLOW, w=0.03))
    dwins = [prim('cube', (wx, wy, 3.4), (0.9, 0.05, 0.9), mat=DARKW, w=0.03) for wx in (-2.6, 2.6) for wy in (-4.03, 4.03)]
    for o in parts + wins + dwins: o.parent = root
    HOMES.append(dict(root=root, x=hx, y=hy, z=gzf(hx, hy), wins=wins, dwins=dwins, yaw=rnd.uniform(-0.3, 0.3), ph=rnd.uniform(0, 6)))
ORCH = []
for gx_ in np.arange(-150.0, 90.0, 9.0):
    for gy_ in np.arange(-940.0, -1130.0, -9.0):
        if any(abs(gx_ - hx) < 11 and abs(gy_ - hy) < 13 for hx, hy in ((-62, -1005), (-34, -1018), (0, -1000), (-77, -1040), (-17, -1052), (16, -1036), (-47, -1070), (44, -1090))): continue
        if abs(gx_ - float(cx_of(gy_))) > float(halfw(gy_)) + 30: continue
        z = gzf(gx_, gy_)
        a_ = prim('cyl', (gx_, gy_, z + 0.7), (0.18, 0.18, 0.7), mat=TRUNK, w=0.02, seg=6)
        b_ = prim('sphere', (gx_, gy_, z + 2.2), (1.7, 1.7, 1.4), mat=toon('citrus', '#9fd9a8'), w=0.05, seg=10)
        ORCH.append(dict(o=(a_, b_), y=gy_, top=z + 3.6))
BARN = [prim('cube', (44, -1090, gzf(44, -1090) + 4.0), (6.0, 8.0, 4.0), mat=toon('barn', '#e89a9a'), w=0.08),
        prim('cyl', (44, -1090, gzf(44, -1090) + 9.6), (7.2, 9.2, 1.8), mat=toon('barnroof', '#9d7fc9'), w=0.08, top=0.05, seg=4)]
BARN[1].rotation_euler = (0, 0, math.radians(45))
LIGHTS = []
for i in range(90):
    y = rnd.uniform(-980, -250) if i < 60 else rnd.uniform(-4300, -1100)
    x = float(cx_of(y)) + rnd.uniform(-1, 1) * float(halfw(y)) * 0.8
    o = prim('sphere', (x, y, gzf(x, y) + 2.5), (1.2, 1.2, 1.2), mat=GLOW, outline=False, seg=8)
    o.visible_shadow = False
    LIGHTS.append(dict(o=o, y=y))

# ---------------------------------------------------------------- night sky
MOON = prim('sphere', (-900, -2600, 900), (60, 60, 60), mat=toon('moon', '#fff6dc', amb=1.0, glow=1.2), outline=False, seg=24)
STAR = toon('star', '#ffffff', amb=1.0, glow=2.0)
STARS = []
for i in range(160):
    a = rnd.uniform(-2.4, 0.9); e = rnd.uniform(0.12, 1.2)
    d = 3000
    STARS.append(prim('sphere', (d * math.cos(e) * math.sin(a), -d * math.cos(e) * math.cos(a) + 400, 60 + d * math.sin(e)), (6, 6, 6), mat=STAR, outline=False, seg=6))
for o in STARS + [MOON]: o.visible_shadow = False

# ---------------------------------------------------------------- people (that morning)
SKIN = toon('skin', '#f7c9a8'); PANTS = toon('pants', '#6f6a9a'); SHOE = toon('shoe', '#4b4466'); EYE = toon('eye', '#2b2440', amb=1.0)
class Person:
    def __init__(self, name, coat, hatc, mustache=False, brim=False):
        self.root = empty(name)
        self.hip = empty(name + 'h', (0, 0, 0.95), self.root)
        self.torso = empty(name + 't', (0, 0, 0), self.hip)
        self.objs = []
        def add(o, par): o.parent = par; self.objs.append(o); return o
        add(prim('sphere', (0, 0, 0.3), (0.23, 0.17, 0.36), mat=coat, w=0.014, seg=20), self.torso)
        add(prim('cyl', (0, 0, -0.08), (0.24, 0.18, 0.16), mat=coat, w=0.014, top=0.9, seg=20), self.torso)
        self.head = empty(name + 'hd', (0, 0, 0.78), self.torso)
        add(prim('sphere', (0, 0, 0), (0.15, 0.15, 0.16), mat=SKIN, w=0.013, seg=20), self.head)
        H = toon(name + 'hat', hatc)
        if brim:
            add(prim('cyl', (0, 0, 0.1), (0.26, 0.26, 0.018), mat=H, w=0.01, seg=20), self.head)
            add(prim('cyl', (0, 0, 0.17), (0.15, 0.15, 0.08), mat=H, w=0.01, seg=20), self.head)
        else:
            add(prim('cyl', (0, 0.01, 0.1), (0.16, 0.16, 0.05), mat=H, w=0.012, seg=20), self.head)
            add(prim('cube', (0, -0.15, 0.07), (0.11, 0.07, 0.015), mat=H, w=0.01), self.head)
        for sd in (-1, 1):
            add(prim('sphere', (sd * 0.055, -0.135, 0.02), (0.022, 0.012, 0.03), mat=EYE, outline=False, seg=10), self.head)
        if mustache:
            add(prim('sphere', (0, -0.14, -0.05), (0.08, 0.03, 0.025), mat=toon('stache', '#f4f1fa'), w=0.006, seg=12), self.head)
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
    def hide(self, h):
        for o in self.objs: o.hide_render = h
    def place(self, loc, yaw):
        self.root.location = loc; self.root.rotation_euler = (0, 0, yaw); self.root.scale = (1.0, 1.0, 1.0)
    def rest(self):
        for a in self.legs: a.rotation_euler = (0, 0, 0)
        self.arms[0].rotation_euler = (0, 0, math.radians(-6)); self.arms[1].rotation_euler = (0, 0, math.radians(6))
        self.hip.location = (0, 0, 0.95); self.torso.rotation_euler = (0, 0, 0); self.head.rotation_euler = (0, 0, 0)
    def walk(self, t, amt):
        c = math.sin(7.5 * t) * amt
        self.legs[0].rotation_euler = (math.radians(28 * c), 0, 0); self.legs[1].rotation_euler = (math.radians(-28 * c), 0, 0)
        self.arms[0].rotation_euler = (math.radians(-22 * c), 0, math.radians(-6)); self.arms[1].rotation_euler = (math.radians(22 * c), 0, math.radians(6))
        self.hip.location = (0, 0, 0.95 + 0.03 * abs(c))
def yaw_to(a, b):
    d = b - a; return math.atan2(d.y, d.x) + math.pi / 2
KEEPER = Person('keeper', toon('keepercoat', '#9fb8e8'), '#6f6a9a')
BUILDER = Person('builder', toon('suit', '#5e587e'), '#4b4466', mustache=True, brim=True)
LEAK_P = P(-40.0, -1.4, 0.25)
KEEP_P = P(-38.4, -3.3)
BLD_FROM = P(-47.0, -14.0); BLD_TO = P(-41.9, -3.9)
CAR = empty('car')
CARB = toon('carbody', '#3f3b5e'); CARW = toon('carwheel', '#2b2440')
for o in [prim('cube', (0, 0, 0.75), (0.85, 1.9, 0.35), mat=CARB, w=0.03), prim('cube', (0, 0.35, 1.4), (0.8, 0.95, 0.4), mat=CARB, w=0.03),
          prim('cube', (0, 0.35, 1.82), (0.86, 1.05, 0.05), mat=CARB, w=0.02), prim('cube', (0, -1.25, 1.0), (0.7, 0.6, 0.2), mat=CARB, w=0.02),
          prim('cube', (0, 0.35, 1.45), (0.82, 0.6, 0.22), mat=toon('carglass', '#bfe3f5', amb=0.95), w=0.015)] + \
         [prim('cyl', (sx * 0.9, wy, 0.42), (0.42, 0.42, 0.1), rot=(0, math.radians(90), 0), mat=CARW, w=0.02, seg=16) for sx in (-1, 1) for wy in (-1.25, 1.25)] + \
         [prim('sphere', (sx * 0.5, -1.92, 1.0), (0.14, 0.06, 0.14), mat=toon('lamp', '#fff1c2', amb=1.0), w=0.01, seg=10) for sx in (-1, 1)]:
    o.parent = CAR
CAR_P = P(-50.0, -19.0)
CAR.location = CAR_P
_dx = gzf(-49.0, -19.0) - gzf(-51.0, -19.0); _dy = gzf(-50.0, -18.0) - gzf(-50.0, -20.0)
CAR.rotation_euler = (math.atan2(_dy, 2.0), -math.atan2(_dx, 2.0), math.radians(38))
for B_ in (KEEPER, BUILDER):
    B_.objs.append(prim('cube', (0, -0.165, 0.02), (0.2, 0.02, 0.035), mat=toon('belt', '#4b4466'), w=0.006)); B_.objs[-1].parent = B_.torso
TIE = prim('cube', (0, -0.172, 0.32), (0.035, 0.015, 0.17), mat=toon('tie', '#e86f7a'), w=0.006); TIE.parent = BUILDER.torso; BUILDER.objs.append(TIE)
COLLAR = prim('cube', (0, -0.15, 0.6), (0.09, 0.03, 0.05), mat=toon('collar', '#fbf3ea'), w=0.006); COLLAR.parent = BUILDER.torso; BUILDER.objs.append(COLLAR)
BADGE = prim('sphere', (0.1, -0.17, 0.42), (0.04, 0.015, 0.04), mat=toon('badge', '#f4d36b', amb=1.0), w=0.005, seg=8); BADGE.parent = KEEPER.torso; KEEPER.objs.append(BADGE)
MUD = toon('mud', '#b07a52', amb=0.9)
LEAKS = [prim('sphere', (0, 0, -99), (1, 1, 1), mat=MUD, w=0.03, seg=10) for _ in range(48)]
for d in LEAKS: d.visible_shadow = False
RUN = []   # the muddy run down the slope from the leak
pts = [LEAK_P + V(0, 0, -0.3)]
for i in range(20):
    q = pts[-1] + V(0.75, -0.25 + 0.1 * math.sin(i), 0); q.z = gzf(q.x, q.y) + 0.05; pts.append(q)
RUN_T = Tube('mudrun', 20, MUD, w=0.03, nring=8); RUN_T.set([q + V(0, 0, -0.1) for q in pts], [0.14 - 0.003 * i for i in range(21)])
PUDDLE = prim('cyl', tuple(LEAK_P + V(0.5, -0.8, -0.26)), (0.7, 0.5, 0.02), mat=MUD, w=0.01, seg=20)

cam = camera(26); cam.data.clip_end = 9000

# ---------------------------------------------------------------- day / night
_DAYCOL = {}
NIGHT_SKIP = {'window', 'moon', 'star', 'jet', '_outline'}
for m in bpy.data.materials:
    if not m.use_nodes or m.name in NIGHT_SKIP: continue
    ns = [n for n in m.node_tree.nodes if n.type in ('EMISSION', 'BSDF_TOON')]
    _DAYCOL[m.name] = [(n, tuple(n.inputs[0].default_value)) for n in ns]
NIGHT_T = (0.52, 0.58, 0.9)
def set_daylight(nf):
    """nf = 0 day .. 1 night."""
    tint = tuple(1 + (c - 1) * nf for c in NIGHT_T)
    for name, lst in _DAYCOL.items():
        for n, c in lst:
            n.inputs[0].default_value = (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2], c[3])
    top = Vector(hexcol('#9fd0f5')).lerp(Vector(hexcol('#20286a')), nf); hor = Vector(hexcol('#f8e3ec')).lerp(Vector(hexcol('#5b5aa8')), nf)
    WORLD_RAMP.color_ramp.elements[0].color = (*hor, 1); WORLD_RAMP.color_ramp.elements[1].color = (*top, 1)
    SUN.data.energy = 3.0 - 1.1 * nf
    SUN.data.color = tuple(1 + (c - 1) * nf for c in (0.75, 0.82, 1.0))
    SUN.rotation_euler = (math.radians(48 + 8 * nf), 0, math.radians(-30 - 60 * nf))
    for o in STARS + [MOON]: o.hide_render = nf < 0.5
def night_f(t):
    if t < W1: return 1.0
    return ss(DUSK0, DUSK1, t)

# ---------------------------------------------------------------- camera
CK = [
    (0.0, P(-40, -34, 3.5), V(-28, 8, 24), 22),
    (TB - 0.1, P(-40, -37, 3.6), V(-28, 6, 23), 22),
    (TB + 0.7, P(-44, -50, 20.0), V(-30, 2, 20), 22),
    (VO[1][0] + 1.6, P(-34, -95, 36.0), V(-24, -10, 18), 22),
    (VO[1][1] - 0.6, P(4, -200, 40.0), V(-14, -105, 10), 24),
    (VO[3][0] + 0.5, P(40, -1080, 11.0), V(15, -1036, 4.0), 30),
    (W1 - 0.01, P(38, -1077, 10.5), V(15, -1036, 3.5), 32),
    (W1 + 0.01, P(-44.5, -10.5, 1.5), P(-40.2, -1.8, 0.9), 34),
    (VO[4][1], P(-44.3, -10.2, 1.5), P(-40.2, -1.8, 0.9), 34),
    (VO[5][1] - 0.3, P(-45.6, -11.6, 1.6), P(-40.8, -2.6, 1.1), 32),
    (DUSK1 + 0.4, P(-40, -37, 3.6), V(-28, 6, 23), 22),
    (TOTAL + 0.2, P(-40, -34, 3.5), V(-28, 8, 24), 22),
]
def chase(t):
    yF = -front_d(t)
    return V(110, yF + 240, 135), V(-15, yF - 250, 0), 26
def cam_at(t):
    c0, c1 = VO[2][0] - 0.3, VO[3][0] - 0.2
    if c0 <= t <= c1:
        cp, ct, cl = chase(t)
        if t < c0 + 0.9:
            a = keys_at(c0); k = ss(c0, c0 + 0.9, t); return lerp(a[0], cp, k), lerp(a[1], ct, k), a[2] + (cl - a[2]) * k
        if t > c1 - 0.7:
            k = ss(c1 - 0.7, c1, t); b = keys_at(VO[3][0] + 0.5)
            return lerp(cp, b[0], k), lerp(ct, b[1], k), cl + (b[2] - cl) * k
        return cp, ct, cl
    if c1 < t < VO[3][0] + 0.5:
        return keys_at(VO[3][0] + 0.5)
    return keys_at(t)
def keys_at(t):
    for a, b in zip(CK[:-1], CK[1:]):
        if a[0] <= t <= b[0]:
            k = ss(a[0], b[0], t)
            return lerp(a[1], b[1], k), lerp(a[2], b[2], k), a[3] + (b[3] - a[3]) * k
    a = CK[-1]; return a[1], a[2], a[3]
def white_k(t): return max(0.0, 1 - abs(t - W1) / 0.3) ** 2

# ---------------------------------------------------------------- per frame
def frame(f):
    t = f / FPS
    night1 = t < W1
    day = (not night1) and night_f(t) < 0.5
    set_daylight(night_f(t))
    s.view_settings.exposure = 7.0 * white_k(t)
    RES.location = (0, 450, res_level(t, night1) - 0.3)
    for B in BLOCKS:
        loc, rot = block_pose(B, t, night1)
        B['piv'].location = loc; B['piv'].rotation_euler = rot
    set_cracks(t, night1, day)
    set_gush(t, night1)
    flood_on = night1 and t > TB + 0.75
    FLOOD.hide_render = not flood_on
    if flood_on: set_flood(t)
    set_wave(t, flood_on); set_debris(t, flood_on)
    yF = -front_d(t) if flood_on else 1e9
    # powerhouse crushed as the wave reaches it
    hk = ss(-PH_Y - 10, -PH_Y + 60, front_d(t)) if night1 else 0.0
    for p in PH:
        p['o'].location = (PH_X + p['dx'] + 0 * hk, PH_Y + p['dy'] - 70 * hk, PH_Z + p['sz'] * (1 - 0.7 * hk) + (0.6 if p['sz'] == 0.6 else 0) * 0)
        if p['sz'] == 0.6: p['o'].location = (PH_X, PH_Y - 70 * hk, PH_Z + 14 * (1 - 0.7 * hk) + 0.6)
        p['o'].rotation_euler = (p['tum'] * hk, 0.6 * p['tum'] * hk, 0)
    for H in HOMES:
        wet = night1 and yF < H['y'] + 4
        if wet:
            zs = float(surface_z(H['y'], t))
            k = ss(H['y'] + 4, H['y'] - 60, yF)
            lift = max(0.0, zs - 3.5 - H['z'])
            H['root'].location = (H['x'] + 4 * k * math.sin(H['ph']), H['y'] - 55 * k, H['z'] + lift)
            H['root'].rotation_euler = (0.25 * k * math.sin(H['ph']), 0.3 * k * math.cos(H['ph']), H['yaw'] + 0.8 * k)
        else:
            H['root'].location = (H['x'], H['y'], H['z']); H['root'].rotation_euler = (0, 0, H['yaw'])
        lit = night_f(t) > 0.5 and not wet
        for o in H['wins']: o.hide_render = not lit
        for o in H['dwins']: o.hide_render = lit
    for T_ in TREES + ORCH:
        sub = flood_on and yF < T_['y'] and float(surface_z(T_['y'], t)) > T_['top'] - 1.0
        for o in T_['o']: o.hide_render = bool(sub)
    cd_ = front_d(t) if flood_on else 0.0
    hit = night1 and flood_on and (-cd_) < COT_Y + 6
    if hit:
        run = (cd_ - (-COT_Y - 6))
        cy = COT_Y - 0.85 * run
        cz = max(COT_Z, float(surface_z(cy, t)) - 3.2)
        k = min(1.0, run / 40.0)
        COT.location = (COT_X + 3 * k, cy, cz); COT.rotation_euler = (0.35 * k, -0.25 * k, 0.7 * k)
    else:
        COT.location = (COT_X, COT_Y, COT_Z); COT.rotation_euler = (0, 0, 0)
    for o in COT_W: o.hide_render = night_f(t) < 0.5 or hit
    for Pl in POLES:
        pk = ss(-Pl['y'] - 3, -Pl['y'] + 20, cd_) if night1 else 0.0
        Pl['pv'].rotation_euler = (-1.3 * pk, 0.3 * Pl['tilt'] * pk, 0)
    for Wr in WIRES: Wr['o'].hide_render = bool(night1 and flood_on and yF < Wr['y'] + 40)
    for L in LIGHTS:
        L['o'].hide_render = night_f(t) < 0.5 or (night1 and yF < L['y'])
    # that morning
    show = not night1 and t < DUSK1 + 0.2
    KEEPER.hide(not show); BUILDER.hide(not show)
    for o in CAR.children: o.hide_render = night1
    for d in LEAKS: d.hide_render = night1 or night_f(t) > 0.6
    RUN_T.obj.hide_render = night1; PUDDLE.hide_render = night1
    if show:
        KEEPER.rest()
        tb = VO[5][0] - 0.1
        look_k = ss(tb, tb + 0.6, t)
        KEEPER.place(KEEP_P, yaw_to(KEEP_P, LEAK_P))
        # crouched at the leak, pointing down at it; stands and looks up at the builder when he arrives
        cr = 1 - ss(VO[5][0] + 0.9, VO[5][0] + 1.4, t)
        KEEPER.hip.location = (0, 0, 0.95 - 0.38 * cr)
        KEEPER.legs[0].rotation_euler = (math.radians(-55 * cr), 0, 0); KEEPER.legs[1].rotation_euler = (math.radians(-40 * cr), 0, 0)
        KEEPER.torso.rotation_euler = (math.radians(-20 * cr), 0, 0)
        pt = ss(VO[4][0] + 0.9, VO[4][0] + 1.3, t) * cr
        KEEPER.arms[1].rotation_euler = (math.radians(-55 * pt), 0, math.radians(-6 * pt))
        KEEPER.head.rotation_euler = (math.radians(-25 * cr), 0, 0)
        if look_k > 0: KEEPER.root.rotation_euler = (0, 0, yaw_to(KEEP_P, lerp(LEAK_P, BUILDER.root.location, look_k)))
        wk = ss(VO[5][0], VO[5][0] + 1.4, t)
        bp = lerp(BLD_FROM, BLD_TO, wk); bp.z = gzf(bp.x, bp.y)
        BUILDER.rest()
        BUILDER.place(bp, yaw_to(bp, LEAK_P) if wk > 0.95 else yaw_to(BLD_FROM, BLD_TO))
        if 0.02 < wk < 0.98: BUILDER.walk(t, 1.0)
        # he bends right over the leak to look, straightens, and brushes it off with a flat wave of his hand: "it's safe"
        bend = ss(VO[5][0] + 1.45, VO[5][0] + 1.8, t) * (1 - ss(VO[5][0] + 2.55, VO[5][0] + 2.85, t))
        BUILDER.torso.rotation_euler = (math.radians(-38 * bend), 0, 0)
        BUILDER.head.rotation_euler = (math.radians(-20 * bend), 0, 0)
        wave = ss(VO[5][0] + 2.8, VO[5][0] + 3.05, t)
        BUILDER.arms[1].rotation_euler = (math.radians(-40 * wave), 0, math.radians(8 + 28 * wave * math.sin(8 * t)))
        for i, d in enumerate(LEAKS):
            u = ((t * 1.1 + i * 0.211) % 1.0)
            d.location = LEAK_P + V(0.5 * u + 0.08 * math.sin(i), -0.9 * u, 0.9 * u - 1.4 * u * u)
            r = (0.06 + 0.04 * ((i * 7) % 3) / 3) * (1 - 0.3 * u)
            d.scale = (r, r, r)
    cp, ct, lens = cam_at(t)
    look(cam, cp, ct); cam.data.lens = lens

def check(f):
    """Contact: people on the ground and apart, homes apart, dam blocks not sinking below ground."""
    t = f / FPS; m = []
    if not KEEPER.objs[0].hide_render:
        for Pp in (KEEPER, BUILDER):
            r = Pp.root.location
            if abs(r.z - gzf(r.x, r.y)) > 0.12: m.append('%s off ground %.2f' % (Pp.root.name, r.z - gzf(r.x, r.y)))
        if (KEEPER.root.location - BUILDER.root.location).length < 1.6: m.append('keeper/builder overlap')
        if (V(KEEPER.root.location.x, KEEPER.root.location.y, 0) - V(LEAK_P.x, LEAK_P.y, 0)).length < 2.0: m.append('keeper in the leak')
        for Pp in (KEEPER, BUILDER):
            q = Pp.root.location
            if (V(q.x, q.y, 0) - V(CAR_P.x, CAR_P.y, 0)).length < 2.6: m.append('%s into the car' % Pp.root.name)
    for i, a in enumerate(HOMES):
        for b in HOMES[i + 1:]:
            if (a['root'].location - b['root'].location).length < 11: m.append('homes overlap')
    for B in BLOCKS:
        if B['brk'] and B['piv'].location.z + B['zlo'] < gzf(B['piv'].location.x, B['piv'].location.y) - 25: m.append('block underground')
    return m

frames = ONLY if ONLY else range(F0, F1)
for f in frames:
    frame(f)
    if CHECK:
        bpy.context.view_layer.update()
        mm = check(f)
        if mm: print('CHECK', f, mm, flush=True)
        continue
    s.frame_current = f
    s.render.filepath = os.path.join(out, 'f_%05d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('frame', f, flush=True)
