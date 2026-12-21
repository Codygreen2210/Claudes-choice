# ---------------------------------------------------------------- mission control, Houston (its own floor is z = 0; the big map is on the far wall, +y)
HO = []
def M_(o): o.location = Vector(o.location) + H; HO.append(o); return o
FLOOR = M_(prim('cube', (0, 1, -0.05), (8, 8, 0.05), mat=toon('hfloor', '#c9c6e6'), outline=False))
for loc, sc in (((0, 7.1, 2.8), (8, 0.1, 2.9)), ((-7.2, 1, 2.8), (0.1, 8, 2.9)), ((7.2, 1, 2.8), (0.1, 8, 2.9))): M_(noshadow(prim('cube', loc, sc, mat=toon('hwall', '#aeb4e0', amb=0.86), outline=False)))
M_(noshadow(prim('cube', (0, 1, 5.75), (8, 8, 0.05), mat=toon('hceil', '#dcdff4', amb=0.9), outline=False)))
for y in (-2.0, 1.0, 4.0):
    for x in (-3.4, 0, 3.4): M_(noshadow(prim('cube', (x, y, 5.68), (1.2, 0.18, 0.02), mat=toon('tube', '#ffffff', amb=1.0, glow=0.3), outline=False)))
def map_m(N, L):
    o = N.new('ShaderNodeOutputMaterial'); im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, '..', 'atlas', 'earth_pastel.png')); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'uv'
    e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = 0.95; L.new(uv.outputs[0], im.inputs['Vector']); L.new(im.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
MW, MH, MZ = 4.2, 2.1, 3.2; MY = 6.93
mp = mesh_obj('map', [(-MW, MY, MZ - MH), (MW, MY, MZ - MH), (MW, MY, MZ + MH), (-MW, MY, MZ + MH)], [(0, 1, 2, 3)], simple('map', map_m), outline=False)
uvl = mp.data.uv_layers.new(name='uv'); [setattr(uvl.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; M_(noshadow(mp))
GR = toon('grid', '#5f8fd0', amb=1.0)
for i in range(1, 12): M_(noshadow(prim('cube', (-MW + 2 * MW * i / 12, MY - 0.01, MZ), (0.008, 0.004, MH), mat=GR, outline=False)))
for i in range(1, 6): M_(noshadow(prim('cube', (0, MY - 0.01, MZ - MH + 2 * MH * i / 6), (MW, 0.004, 0.008), mat=GR, outline=False)))
for z in (MZ - MH - 0.07, MZ + MH + 0.07): M_(noshadow(prim('cube', (0, MY - 0.03, z), (MW + 0.14, 0.05, 0.07), mat=toon('mframe', '#6d73ad'), w=0.02)))
for x in (-MW - 0.07, MW + 0.07): M_(noshadow(prim('cube', (x, MY - 0.03, MZ), (0.07, 0.05, MH), mat=toon('mframe', '#6d73ad'), w=0.02)))
BLIPM = toon('blip', '#ff4a5c', amb=1.0, glow=0.6)
BLIP = M_(noshadow(prim('sphere', (0, 0, 0), (0.13, 0.03, 0.13), mat=BLIPM, w=0.02, seg=20)))
BRING = [M_(noshadow(prim('cyl', (0, 0, 0), (1, 1, 0.004), rot=(D2R(90), 0, 0), mat=see_through('bring%d' % i, '#ff4a5c', 0.3), outline=False, seg=36))) for i in range(2)]
BTR = [M_(noshadow(prim('sphere', (0, 0, 0), (0.045, 0.02, 0.045), mat=BLIPM, outline=False, seg=10))) for _ in range(14)]
BT0, BT1 = WA - 0.1, VO[3][1] + 0.4
def blip_p(t):
    k = min(1.0, max(0.0, (t - BT0) / (BT1 - BT0))); k = k ** 0.8
    return H + V(-1.25 + 0.9 * k + 0.25 * math.sin(2.6 * k), MY - 0.06, MZ + 1.85 - 3.1 * k)
DESK = toon('desk', '#8f96cc'); DTOP = toon('desktop', '#d9dcf2'); CON = toon('console', '#b9bee4'); SCR = toon('scr', '#5c78b8', amb=1.0)
def desk(y, x0, x1, z=0.0, screens=()):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    M_(prim('cube', (cx, y + 0.36, z + 0.76), (hw, 0.36, 0.02), mat=DTOP, w=0.01)); M_(prim('cube', (cx, y + 0.62, z + 0.37), (hw - 0.02, 0.05, 0.37), mat=DESK, w=0.01))
    for x in screens:
        M_(prim('cube', (x, y + 0.6, z + 0.96), (0.3, 0.11, 0.18), mat=CON, w=0.012)); M_(prim('cube', (x - 0.09, y + 0.485, z + 0.98), (0.16, 0.008, 0.12), mat=SCR, w=0.006))
        for i in range(3):
            c = ('#ee7a7a', '#f4cf6a', '#8fe0b0')[i]; M_(prim('cyl', (x + 0.18, y + 0.483, z + 1.06 - 0.07 * i), (0.02, 0.02, 0.008), rot=(D2R(90), 0, 0), mat=toon('btn' + c, c, amb=0.95), w=0.004, seg=12))
DY = 1.35
desk(DY, -3.4, 3.4, screens=(-2.25, -1.4, -0.15, 1.75, 2.6))
desk(4.4, -4.0, 4.0, screens=(-3, -1, 1, 3))
SPK = V(0.75, DY + 0.36, 0.78 + 0.21)                                                        # the loudspeaker on the desk
M_(prim('cube', SPK, (0.2, 0.13, 0.2), mat=toon('spkbox', '#e8b98a'), w=0.012)); M_(prim('cyl', SPK + V(0, -0.132, 0.01), (0.155, 0.155, 0.01), rot=(D2R(90), 0, 0), mat=toon('spkring', '#6d5a78'), w=0.008, seg=40))
CONE = M_(prim('cyl', SPK + V(0, -0.146, 0.01), (0.135, 0.135, 0.004), rot=(D2R(90), 0, 0), mat=toon('spkcone', '#4b4466'), outline=False, seg=40)); CAPS = M_(prim('cyl', SPK + V(0, -0.152, 0.01), (0.06, 0.06, 0.003), rot=(D2R(90), 0, 0), mat=toon('spkcap', '#17152a', amb=1.0), outline=False, seg=32))
LED = M_(prim('sphere', SPK + V(0.155, -0.13, 0.165), (0.018,) * 3, mat=toon('led', '#ff5a6a', amb=1.0, glow=0.8), w=0.004, seg=12))
WAVES = []
for i in range(4):
    t_ = Tube('wave', 40, toon('wave', '#ffe07a', amb=1.0, glow=0.2), w=0.0, nring=8, outline=False); t_.set([V(math.cos(D2R(-18 + 216 * k / 40)), 0, math.sin(D2R(-18 + 216 * k / 40))) for k in range(41)], [0.035] * 41); WAVES.append(M_(noshadow(t_.obj)))
CAP = Controller('cap', '#5e4b3c', tie='#d8606c'); LEFT = Controller('left', '#2e2a36', shirt='#dcebfb', tie='#4a5a9e', glasses=True); RIGHT = Controller('right', '#c08a4e', shirt='#fff0d6', tie='#3c8a72')
ROW2 = [Controller('b%d' % i, h, shirt=c) for i, (h, c) in enumerate((('#5e4b3c', '#fbfbff'), ('#2e2a36', '#dcebfb'), ('#7a5a44', '#fbfbff'), ('#8a8798', '#fff0d6')))]
for c in [CAP, LEFT, RIGHT] + ROW2: HO += c.objs
MUG = [M_(prim('cyl', (-0.62, DY + 0.2, 0.835), (0.04, 0.04, 0.055), mat=toon('mug', '#ee7a7a'), w=0.007, seg=20)), M_(prim('cyl', (-0.62, DY + 0.2, 0.889), (0.033, 0.033, 0.002), mat=toon('coffee', '#6b4a3a'), outline=False, seg=20))]
BUB = empty('bubble'); BUBO = []
def B_(o): o.parent = BUB; BUBO.append(noshadow(o)); return o
bp = []
for k in range(64):
    a = 2 * math.pi * k / 64; c, s_ = math.cos(a), math.sin(a); bp.append((0.66 * abs(c) ** 0.55 * (1 if c > 0 else -1), 0.0, 0.3 * abs(s_) ** 0.55 * (1 if s_ > 0 else -1)))
def slab(nm, pts, y0, y1, mat, w):
    m = len(pts); vs = [(p[0], y0, p[2]) for p in pts] + [(p[0], y1, p[2]) for p in pts]
    return cmesh(nm, vs, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(k, k + m, (k + 1) % m + m, (k + 1) % m) for k in range(m)], mat, w=w)
BW_ = toon('bubw', '#ffffff', amb=1.0)
B_(slab('bub', bp, 0, 0.02, BW_, 0.02)); B_(slab('tail', [(0.12, 0, -0.27), (-0.1, 0, -0.27), (-0.02, 0, -0.5)], 0.0, 0.02, BW_, 0.02)); B_(prim('cube', (0.01, -0.004, -0.262), (0.093, 0.002, 0.028), mat=BW_, outline=False))
for i, tx in enumerate(("YOU'RE", 'TOO MUCH!')):
    o = B_(flat_text(tx, 0.2, toon('bubink', '#e4505f', amb=1.0))); o.rotation_euler = (D2R(90), 0, 0); o.location = (0, -0.012, 0.1 - 0.2 * i)

# poses in the chair's space: ((right hand), (left hand)), each (palm, fingers, back of hand, elbow pole)
def P2(f): return [f(-1), f(1)]
TYPE = P2(lambda d: (V(0.585, d * 0.15, 0.815), V(1, -d * 0.15, 0), V(0, 0, 1), V(-0.2, d * 0.5, -1)))
SHRUG = P2(lambda d: (V(0.27, d * 0.47, 0.95), V(0.45, d * 1.0, 0.12), V(-0.45, 0, -0.9), V(-0.3, d * 0.2, -1)))
CHIN = [(V(0.33, -0.12, 0.70), V(0.1, 1, 0), V(0.9, 0, 0.4), V(-0.3, -0.6, -1)), (V(0.245, 0.1, 0.955), V(-0.05, -0.5, 0.85), V(1, 0.3, 0.1), V(0.1, 0.5, -1))]
BELLY = [(V(0.215, -0.06, 0.70), V(0, 1, 0), V(1, 0, 0.1), V(-0.3, -1, -0.5)), (V(0.25, 0.07, 0.79), V(0, -1, 0), V(1, 0, 0.1), V(-0.3, 1, -0.5))]
RADIO = [(V(0.02, -0.262, 1.235), V(0.05, 0.02, 1), V(0.1, -1, 0), V(0.35, -0.8, -0.8)), (V(0.33, 0.33, 0.93), V(0.9, 0.45, 0.35), V(-0.3, 0, 1), V(-0.2, 0.4, -1))]
LAP = P2(lambda d: (V(0.38, d * 0.115, 0.66), V(1, -d * 0.1, 0), V(0, 0, 1), V(-0.2, d * 0.6, -0.6)))
OH_ = P2(lambda d: (V(0.29, d * 0.30, 1.02), V(0.12, -d * 0.05, 1), V(-0.9, d * 0.3, 0.1), V(0.1, d * 0.5, -1)))
PULL = P2(lambda d: (V(0.33, d * 0.17, 0.875), V(1, -d * 0.1, 0.12), V(0, 0, 1), V(-0.2, d * 0.7, -1)))
SIDE = [(V(0.24, -0.38, 1.02), V(0.2, 0.05, 1), V(0.1, -1, 0), V(0.0, -0.9, -0.9)), (V(0.36, 0.22, 0.85), V(0.9, 0.2, 0.2), V(-0.1, 0, 1), V(-0.2, 0.6, -1))]
def mixp(a, b, k): return [tuple(lerp(x, y, k) for x, y in zip(p, q)) for p, q in zip(a, b)]
def keyp(t, keys):
    for (t0, p0), (t1, p1) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1: return mixp(p0, p1, ss(t0, t1, t))
    return keys[0][1] if t < keys[0][0] else keys[-1][1]
def keyv(t, keys):
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1: return a + (b - a) * ss(t0, t1, t)
    return keys[0][1] if t < keys[0][0] else keys[-1][1]

# ---------------------------------------------------------------- flight paths
def spline(keys):
    ts = [k[0] for k in keys]; ps = [k[1] for k in keys]
    def f(t):
        if t <= ts[0]: v = (ps[1] - ps[0]) / (ts[1] - ts[0]); return ps[0] + v * (t - ts[0])
        if t >= ts[-1]: v = (ps[-1] - ps[-2]) / (ts[-1] - ts[-2]); return ps[-1] + v * (t - ts[-1])
        i = max(j for j in range(len(ts) - 1) if ts[j] <= t); h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h
        def tan(j):
            if j == 0: return (ps[1] - ps[0]) / (ts[1] - ts[0])
            if j == len(ts) - 1: return (ps[-1] - ps[-2]) / (ts[-1] - ts[-2])
            return (ps[j + 1] - ps[j - 1]) / (ts[j + 1] - ts[j - 1])
        m0, m1 = tan(i) * h, tan(i + 1) * h; u2, u3 = u * u, u * u * u
        return ps[i] * (2 * u3 - 3 * u2 + 1) + m0 * (u3 - 2 * u2 + u) + ps[i + 1] * (-2 * u3 + 3 * u2) + m1 * (u3 - u2)
    return f
ORB0 = spline([(-1.6, V(9.5, -6.0, 7.5)), (-0.7, V(4.6, -2.9, 4.3)), (0.0, V(1.95, -1.05, 2.1)), (0.55, V(0.9, 0.45, 2.15)), (1.0, V(-1.6, 2.2, 2.4)), (1.55, V(-4.3, 1.6, 3.3)), (2.05, V(-4.0, -1.5, 3.4)), (2.6, V(-0.6, -2.0, 2.4)), (3.05, V(1.7, -0.9, 2.0)), (3.45, V(2.7, 0.9, 1.6)), (4.0, V(3.4, 4.6, -0.6)), (4.8, V(4.5, 14, -9))])
T6 = VO[6][0]; POP = T6 + 1.45                                                         # "pretending": the light turns into the sleigh
SLED1 = spline([(T6 - 0.6, V(38, 44, 19)), (T6 + 0.5, V(19, 14, 7.4)), (POP, V(12.6, 6.6, 5.0)), (T6 + 2.35, V(8.8, 2.4, 3.9)), (T6 + 3.05, V(6.4, 0.4, 3.7)), (WB + 0.1, V(2.6, -2.2, 3.4)), (WB + 1.0, V(-8, -9, -2))])
T8 = VO[8][0]
SLED2 = spline([(T8 - 0.6, V(-32, -11, 2.2)), (T8 + 0.9, V(-24.5, 1.5, 5.0)), (T8 + 2.3, V(-17.0, 11.5, 6.6)), (T8 + 3.6, V(-9, 21, 6.4)), (T8 + 5.0, V(4, 38, 4.5))])
_ARC = {}
def ahead(path, t, dist):
    if id(path) not in _ARC:
        t0 = (T6 if path is SLED1 else T8) - 1.0; ts = [t0 + 0.02 * i for i in range(420)]; L = [0.0]
        for a, b in zip(ts[:-1], ts[1:]): L.append(L[-1] + (path(b) - path(a)).length)
        _ARC[id(path)] = (ts, L)
    ts, L = _ARC[id(path)]; import bisect
    x = (t - ts[0]) / 0.02; i = max(0, min(len(L) - 2, int(x))); want = L[i] + (L[i + 1] - L[i]) * (x - i) + dist; j = max(1, min(len(L) - 1, bisect.bisect_left(L, want)))
    return ts[j - 1] + 0.02 * (want - L[j - 1]) / max(1e-6, L[j] - L[j - 1])
def sled_place(path, t, sc=1.0):
    e = 0.02
    v = (path(t + e) - path(t - e)) / (2 * e); spd = max(0.5, v.length)
    def frame_(tt):
        p = path(tt); d = (path(tt + e) - path(tt - e)).normalized(); y = V(0, 0, 1).cross(d).normalized(); z = d.cross(y); a = (path(tt + 0.2) - path(tt)).normalized(); bank = max(-0.5, min(0.5, 1.6 * d.cross(a).z))
        y2 = y * math.cos(bank) + z * math.sin(bank); z2 = d.cross(y2); return p, Matrix((d, y2, z2)).transposed()
    p, R = frame_(t); SL.matrix_world = Matrix.Translation(p) @ R.to_4x4() @ Matrix.Diagonal((sc, sc, sc, 1)); SL.rotation_mode = 'XYZ'
    pts = [[], []]
    bpy.context.view_layer.update()
    for i, D_ in enumerate(DEER):
        row, side = i // 2, (-1, 1)[i % 2]; lead = 2.35 + 1.5 * row
        q, Rd = frame_(ahead(path, t, lead * sc)); D_.run(t); bob = 0.05 * math.sin(9.0 * t + i * 0.9)
        D_.e.matrix_world = Matrix.Translation(q + Rd @ V(0, side * 0.36 * sc, (0.62 + bob) * sc)) @ Rd.to_4x4() @ Matrix.Diagonal((sc, sc, sc, 1))
        pts[i % 2].append(q + Rd @ V(0.17 * sc, side * (0.36 - 0.215) * sc, (0.68 + bob) * sc))
    bpy.context.view_layer.update()
    M = SL.matrix_world
    # Santa: one mitten on the reins, the other waving
    for i, sd in enumerate((-1, 1)):
        sh = SAN.matrix_world @ V(0.02, sd * 0.25, 0.4)
        if sd == -1: w = SAN.matrix_world @ V(0.42, -0.13, 0.34); x = V(1, 0.1, 0.05); zb = V(0, 0, 1); pole = V(-0.2, -1, -0.6)
        else:
            wv = math.sin(11 * t); w = SAN.matrix_world @ V(0.10, 0.52 + 0.05 * wv, 0.80); x = V(0.0, 0.2 + 0.45 * wv, 1); zb = V(-0.3, -1, 0); pole = V(-0.2, 1, -0.8)
        x = (R @ x).normalized(); el, w2 = ik(sh, w - x * 0.06 * sc, 0.29 * sc, 0.28 * sc, R @ pole)
        SARM[i].set(bez((sh, el, w2), 12), [(0.098 - 0.036 * k / 12) * sc for k in range(13)]); SMIT[i].at(w2 + x * 0.06 * sc, x, R @ zb); SMIT[i].e.scale = (1.35 * sc,) * 3; SCUF[i].location = w2; SCUF[i].rotation_euler = x.to_track_quat('Z', 'Y').to_euler()
    hand = SMIT[0].e.matrix_world @ V(0.09, 0, -0.012)
    for i, sd in enumerate((-1, 1)): REIN[i].set([hand + R @ V(0, sd * 0.02, 0) * sc] + [lerp(hand, pts[i][0], 0.5) - V(0, 0, 0.05 * sc)] + pts[i], [0.011 * sc] * 6)
    SHD.face('grin', happy=(int(t * 1.7) % 4 == 0)); SHD.e.rotation_euler = (0, 0, 0.95 if t < WB else -0.75)
    return p

# ---------------------------------------------------------------- camera: (time, position, target, lens, shift)
cam = camera(34); cam.data.clip_end = 4000; cam.data.clip_start = 0.004
TFACE = V(0.21, -0.46, 0.70); TDIR = V(0.62, -0.13, 0.52).normalized()
SLOT = V(0.27, 0.46, 0.63)
A0 = (V(4.6, -1.5, 3.65), V(0.42, -0.06, 0.78), 34)
CK1 = [(0.0, *A0, -0.05), (1.6, V(4.3, -1.05, 3.45), V(0.42, 0.0, 0.8), 34, -0.05), (VO[1][0] + 0.2, V(4.15, -0.75, 3.3), V(0.4, 0.0, 0.75), 34, -0.05),
       (VO[1][0] + 1.7, V(3.6, -6.2, 2.6), V(-1.45, 0.0, 0.35), 32, -0.06), (VO[1][0] + 2.9, V(3.9, -5.8, 2.8), V(-1.35, 0.0, 0.4), 32, -0.06),
       (VO[2][0] - 0.05, TFACE + TDIR * 0.80, TFACE, 32, -0.03), (VO[2][0] + 1.2, TFACE + TDIR * 0.72, TFACE + V(0, 0, 0.0), 32, -0.03),
       (WA + 0.05, V(3.4, -2.6, 1.4), V(-2.0, -9.0, -12), 26, 0.0)]
CK2 = [(WA - 0.05, H + V(0.2, -5.4, 2.6), H + V(-0.35, 6, 2.55), 27, -0.05), (VO[2][1] - 0.1, H + V(0.1, -4.2, 2.35), H + V(-0.45, 6, 2.45), 28, -0.05),
       (VO[3][0] + 0.35, H + V(0.1, -2.5, 1.72), H + V(0.0, 0.8, 1.2), 24, -0.05), (VO[3][1] + 0.1, H + V(0.16, -2.3, 1.7), H + V(0.02, 0.8, 1.2), 24, -0.05),
       (VO[4][0] + 1.0, H + V(0.75, -1.25, 1.52), H + V(0.75, 1.5, 1.0), 27, -0.05), (MUS + 0.1, H + V(0.75, -0.95, 1.42), H + V(0.75, 1.5, 1.0), 28, -0.05),
       (KB, H + SPK + V(0, -0.21, 0.012), H + SPK + V(0, 0, 0.012), 40, 0.0)]
CK3 = [(KB, SLOT + V(0.045, 0, 0), SLOT, 42, 0.0), (KB + 1.15, V(2.12, 0.0, 0.82), V(0, 0.0, 0.52), 25, -0.05), (VO[5][0], V(2.0, 0.04, 0.82), V(0, 0.0, 0.52), 25, -0.05),
       (VO[5][0] + 1.0, V(1.02, 0.53, 0.72), V(0.2, 0.495, 0.63), 38, -0.05), (VO[5][0] + 2.15, V(0.98, 0.53, 0.71), V(0.2, 0.495, 0.63), 38, -0.05),
       (VO[5][0] + 3.0, V(1.45, -0.38, 0.72), V(0.2, -0.40, 0.55), 33, -0.05), (VO[5][1] - 0.18, V(1.38, -0.36, 0.7), V(0.2, -0.40, 0.55), 33, -0.05),
       (T6 + 0.75, V(5.2, -5.6, 1.9), SLED1(T6 + 0.75), 27, -0.02), (POP + 0.1, V(5.4, -6.4, 1.9), SLED1(POP + 0.1) + V(-1.8, -1.0, -1.0), 27, -0.03), (T6 + 2.5, V(5.4, -6.6, 1.9), SLED1(T6 + 2.5) + V(-1.0, -0.4, -0.5), 30, -0.03),
       (WB - 0.35, V(5.3, -6.7, 1.9), SLED1(WB - 0.35) + V(-0.4, 0, -0.3), 36, -0.03), (WB + 0.05, V(4.0, -7.4, 1.0), V(-6.0, -8.0, -5), 26, 0.0)]
CK4 = [(WB - 0.05, H + V(0.5, -3.4, 1.95), H + V(0, 0.8, 1.35), 23, -0.05), (VO[7][0] + 1.3, H + V(0.2, -2.6, 1.72), H + V(0.0, 0.8, 1.42), 23, -0.05), (WC - 0.35, H + V(0.1, -2.2, 1.72), H + V(0.0, 0.8, 1.47), 23, -0.05),
       (WC + 0.05, H + V(0.1, -1.6, 2.9), H + V(0, 5, 4.4), 26, 0.0)]
C8 = V(7.2, -4.4, 0.75)
CK5 = [(WC - 0.05, C8 + V(1.6, -1.2, 0.3), V(-1.5, 0.7, 1.6), 30, -0.04), (T8 + 0.9, C8, V(-1.5, 0.75, 1.5), 32, -0.04), (VO[8][1] - 0.1, C8 + V(-0.5, 0.35, 0.1), V(-1.5, 0.75, 1.45), 32, -0.04),
       (VO[9][0] + 0.75, A0[0] + V(0.06, -0.1, 0.03), A0[1], 35, -0.05), (TOTAL, *A0, -0.05)]
def cam_at(t):
    CK = CK1 if t < WA else CK2 if t < KB else CK3 if t < WB else CK4 if t < WC else CK5
    for a, b in zip(CK[:-1], CK[1:]):
        if a[0] <= t <= b[0]:
            k = ss(a[0], b[0], t)
            if CK is CK2 and b is CK2[-1]: k = ((t - a[0]) / (b[0] - a[0])) ** 2.6
            if CK is CK3 and a is CK3[0]: k = 1 - (1 - (t - a[0]) / (b[0] - a[0])) ** 3
            p_ = lerp(a[1], b[1], k)
            if CK is CK3 and abs(b[0] - (T6 + 0.75)) < 1e-6:                                  # leaving the cabin: look away first, back off after, so the cutaway front never shows
                p_ = lerp(a[1], b[1], ss(a[0] + 0.42 * (b[0] - a[0]), b[0], t)); k = ss(a[0], a[0] + 0.72 * (b[0] - a[0]), t)
            da, db_ = a[2] - a[1], b[2] - b[1]
            if da.angle(db_) > 0.6 and CK in (CK1, CK3):                                       # a big turn: swing the view evenly instead of sliding the aim point past the lens
                q = Quaternion().slerp(da.rotation_difference(db_), k); L_a, L_b = da.length, db_.length
                return p_, p_ + (q @ da.normalized()) * (L_a + (L_b - L_a) * k), a[3] + (b[3] - a[3]) * k, a[4] + (b[4] - a[4]) * k
            return p_, lerp(a[2], b[2], k), a[3] + (b[3] - a[3]) * k, a[4] + (b[4] - a[4]) * k
    a = CK[-1] if t > CK[-1][0] else CK[0]; return a[1], a[2], a[3], a[4]

# ---------------------------------------------------------------- per frame
TALK = [(VO[2][0] + 0.15, WA)]
def flap(t, sp=1.0): return 0.25 + 0.75 * abs(math.sin(9.5 * sp * t) * math.sin(4.3 * sp * t + 0.7))
def blinks(t, off=0.0): return max(0.0, 1 - abs(((t + off) % 3.1) - 1.5) / 0.08)
def shown(objs, on):
    for o in objs: o.hide_render = not on
HULL_OUT = [(VO[2][0] - 0.12, WA), (KB, T6 + 0.35)]
def frame(f):
    t = f / FPS; tl = t if t < TOTAL - 2.0 else t - TOTAL
    sp_ = in_space(t)
    ex = 0.0
    for w_ in (WA, WB, WC): ex = max(ex, 6.5 * max(0.0, 1 - abs(t - w_) / 0.27) ** 2)
    if abs(t - KB) < 0.3: ex = -14.0 * max(0.0, 1 - abs(t - KB) / (0.16 if t < KB else 0.24)) ** 1.5
    s.view_settings.exposure = ex
    shown(SP + BACK, sp_); shown(HO, not sp_); shown(BUBO, False) if sp_ else None
    hull_on = sp_ and not any(a <= t < b for a, b in HULL_OUT)
    shown(FRONT, hull_on); shown(GLASS, hull_on and not (VO[2][0] - 0.75 < t < VO[2][0]))
    shown(CAB, sp_)
    SUN.rotation_euler = (D2R(38), D2R(12), D2R(35)) if sp_ else (D2R(50), 0, D2R(-28))
    cp, ct, lens, sh = cam_at(t); look(cam, cp, ct); cam.data.lens = lens; cam.data.shift_y = sh
    music = MUS - 0.02 <= t <= MUS + 16 * BEAT; b_ = (t - MUS) / BEAT
    playing = any(a <= b_ < a + d * 0.92 for a, d in NOTES)
    playing2 = KB <= t < T6 + 0.2                                                      # they keep going under the narration
    if sp_:
        we = 0.03; ang = we * (t if t < 20 else t - TOTAL); EARTH.rotation_euler = (0.3, -ang, 0.9)
        # ---- the light / the sleigh
        orbp = ORB0(tl) if tl < 4.8 else (SLED1(t) if T6 - 0.6 < t < POP + 0.12 else None)
        on = orbp is not None and (tl > -1.6)
        path = ORB0 if tl < 4.8 else SLED1
        r = 0.115 if tl < 4.8 else 0.34 * (1 + 0.5 * ss(POP - 0.4, POP, t)) * (1 - ss(POP, POP + 0.12, t) + 0.001)
        if tl < 4.8: r *= 1 + 0.12 * math.sin(21 * t)
        ORB.hide_render = not on
        for o in OH + TRAIL: o.hide_render = not on
        if on:
            ORB.location = orbp; ORB.scale = (r,) * 3
            for k, o in enumerate(OH): o.location = orbp; o.scale = (r * (1.5 + 0.65 * k),) * 3
            for k, o in enumerate(TRAIL):
                u = (k + 1) * 0.016; j = V(math.sin(12.9 * k + 3), math.sin(7.7 * k + 1), math.sin(5.1 * k)) * r * 0.55 * min(1, u * 3); o.location = path((tl if path is ORB0 else t) - u) + j; q = r * 0.62 * (1 - (k + 1) / 45); o.scale = (max(1e-4, q),) * 3
        sl1 = POP - 0.02 <= t < WB; sl2 = WC <= t < VO[9][0] + 0.55
        shown(SLO, sl1 or sl2)
        if sl1 or sl2:
            path = SLED1 if sl1 else SLED2; gs = ss(POP - 0.02, POP + 0.25, t); g = (max(0.02, gs) * (1 + 0.25 * math.sin(math.pi * gs))) if sl1 else 1.45
            sled_place(path, t, g)
            for k, o in enumerate(TRAIL):                                                # gold dust behind the runners
                u = 0.05 + (k + 1) * 0.02; j = V(math.sin(12.9 * k + 3), math.sin(7.7 * k + 1), math.sin(5.1 * k)) * 0.28 * g * (0.3 + u); o.hide_render = False
                o.location = path(t - u) + j + V(0, 0, 0.1); q = 0.055 * g * (1 - (k + 1) / 45) * (0.7 + 0.5 * math.sin(20 * t + k)); o.scale = (max(1e-4, q),) * 3
        # ---- thruster puffs as the ship turns for home
        for k, o in enumerate(PUFF):
            u = ((t - VO[1][0]) * 1.4 + k / 8) % 1.0; act = VO[1][0] + 1.2 < t < VO[1][1] - 0.4; o.hide_render = not act; o.location = V(-1.5 + 0.22 * math.sin(k * 2.4) * u, -0.15 * (1.82 + 1.3 * u), 0.989 * (1.82 + 1.3 * u)); o.scale = (0.2 * (0.4 + 1.6 * u) * (1 - u),) * 3
        # ---- the crew
        lk = ORB0(tl) if tl < 4.7 else None
        ty, wy, tp, wp = 0.0, 0.0, 0.42, 0.42
        if lk is not None:
            k = 1 - ss(3.9, 4.6, tl) if tl > 0 else ss(-1.4, -0.7, tl)
            for nm in ('t', 'w'):
                hp_ = V(0, -0.46 if nm == 't' else 0.46, 0.72); d = lk - hp_; y_ = max(-0.75, min(0.75, math.atan2(d.y, max(0.35, d.x)))) * k
                if nm == 't': ty = y_
                else: wy = y_
        if VO[2][0] - 0.6 < t < WA: tp = 0.42
        if KB <= t < T6 + 0.4: tp = 0.10 + 0.05 * math.sin(2 * math.pi * b_ / 2); wp = 0.06 + 0.04 * math.sin(2 * math.pi * b_ / 2)
        if WC <= t < VO[9][0] + 0.2: tp = wp = 0.25; ty = 0.15; wy = -0.1
        roll = 0.09 * math.sin(math.pi * b_ / 2) if playing2 or (WC <= t < VO[9][0]) else 0.0
        TOM.head(tp, ty, roll); WALLY.head(wp, wy, -roll * 0.5)
        talk = any(a <= t < b for a, b in TALK)
        exc = -1.0 < tl < 3.9
        if talk: TOM.H.face('talk', flap(t), blinks(t), brow=0.5)
        elif exc: TOM.H.face('talk', 0.7, 0, brow=1.0)
        elif KB <= t: TOM.H.face('grin', 0, blinks(t), brow=0.5, happy=(3.0 < (b_ % 8) < 5.0))
        else: TOM.H.face('line', 0, blinks(t))
        WALLY.H.face('none' if KB <= t < T6 + 0.5 else 'talk' if exc else 'grin' if t > WC else 'line', 0.55, blinks(t, 1.1), brow=1.0 if exc else 0.6 if t >= KB else 0.1, look=(-0.3, 0) if talk else (0, 0))
        band = KB - 0.01 <= t < VO[9][0] + 0.3                                               # instruments out (off before the loop)
        shown(HP + WH.objs + BP + TB.objs, band); shown(WF.objs + TF.objs, not band)
        bpy.context.view_layer.update()
        nkm = WALLY.neck.matrix_world; nr = nkm.to_3x3()
        if band:
            sl = 0.014 * math.sin(2 * math.pi * b_ / 4)
            hc = nkm @ V(0.271, sl, 0.13); HARM.matrix_world = Matrix.Translation(hc) @ nr.to_4x4()
            pd = nr @ V(0, -1, 0); palm = hc - pd * 0.0925 - nr @ V(0.005, 0, 0); WH.at(palm, pd, nr @ V(0, 0, -1))
            WALLY.arm(1, palm - pd * 0.045 - nr @ V(0, 0, 0.014), None, V(-0.1, 1.0, -0.8))
            shk = math.cos(2 * math.pi * b_) if t < T6 else math.cos(2 * math.pi * b_)
            bc = V(0.40, -0.30, 0.43 + 0.022 * shk); BELLS.location = bc; SW.rotation_euler = (0.10 * math.sin(2 * math.pi * b_ + 0.6), 0.32 * math.sin(2 * math.pi * b_ - 0.7), 0)
            tilt = 0.18 * math.sin(2 * math.pi * b_); xh = V(math.cos(tilt), 0, math.sin(tilt)); zh = V(-math.sin(tilt), 0, math.cos(tilt))
            pp = bc - xh * TB.grip.x - zh * TB.grip.z; TB.at(pp, xh, zh); TOM.arm(0, pp - xh * 0.042, None, V(-0.3, -1.0, -0.7))
        else:
            WF.at(V(0.44, 0.58, 0.1175), V(1, 0, -0.1), V(0.1, 0, 1)); WALLY.arm(1, V(0.40, 0.58, 0.1215), None, V(-0.3, 1, 0.1))
            tm = TOM.neck.matrix_world; tr = tm.to_3x3()                                         # his hand pressed to the side of the helmet, on the radio
            k = ss(VO[2][0] - 1.0, VO[2][0] - 0.3, t) if t < 20 else 0.0
            p0, x0, z0 = V(0.44, -0.58, 0.1175), V(1, 0, -0.1), V(0.1, 0, 1); p1, x1, z1 = tm @ V(0.06, -0.262, 0.10), tr @ V(0.10, 0.08, 1), tr @ V(0.1, -1, 0.05)
            pm = lerp(p0, p1, k) + V(0.16, -0.05, 0) * math.sin(math.pi * k); xm = lerp(x0, x1, k).normalized(); zm = lerp(z0, z1, k)
            TF.at(pm, xm, zm); TOM.arm(0, pm - xm * 0.042, None, lerp(V(-0.3, -1, 0.1), V(0.4, -0.7, -0.9), k))
        tap = 0.018 * max(0.0, math.sin(2 * math.pi * b_)) if KB <= t < T6 else 0.0
        WR.at(V(0.44, 0.34, 0.1175 + tap), V(1, 0, -0.1), V(0.1, 0, 1)); WALLY.arm(0, V(0.40, 0.34, 0.1215 + tap * 0.6), None, V(-0.3, -0.35, -0.6))
        TL.at(V(0.44, -0.34 , 0.1175), V(1, 0, -0.1), V(0.1, 0, 1)); TOM.arm(1, V(0.40, -0.34, 0.1215), None, V(-0.3, 0.35, -0.6))
        FLOAT[0].location = V(0.10, 0.02 + 0.02 * math.sin(0.8 * t), 1.02 + 0.03 * math.sin(1.1 * t)); FLOAT[0].rotation_euler = (0.25 + 0.2 * math.sin(0.6 * t), 0.1, 0.2 * math.sin(0.5 * t))
        FLOAT[1].location = V(0.30, 0.03, 0.30 + 0.02 * math.sin(1.3 * t)); FLOAT[1].rotation_euler = (0.9 * t % 6.283, 0.6, 0.3)
        # ---- notes
        for i, N_ in enumerate(NOTE): N_.set(V(0, 0, 0), 0, cp)
        if KB + 0.3 < t < T6 + 0.3:                                                            # out of the harmonica, up past their heads
            for i in range(7):
                u = ((t - KB) * 0.55 + i / 7) % 1.0; age = (t - KB) - u / 0.55
                if age < 0.1: continue
                sd = (-1) ** i; p = V(0.36 + 0.10 * u, 0.40 - 0.38 * u + 0.05 * math.sin(6 * u + i), 0.80 + 0.42 * u); NOTE[i].set(p, 0.034 * math.sin(math.pi * min(1, u * 1.15)) ** 0.6 if u < 0.87 else 0.0, cp, 0.3 * math.sin(4 * t + i))
        if WC <= t < VO[9][0] + 0.6:                                                              # streaming off the ship
            for i in range(14):
                u = ((t - WC) * 0.42 + i / 14 + 0.4) % 1.0; sd = (-1) ** i
                p = win_pt(sd, 0, 0, 0.25) + V(0.5 + 2.2 * u, sd * (0.15 + 0.5 * u) + 0.2 * math.sin(5 * u + i), 0.15 + 1.9 * u); NOTE[i].set(p, 0.16 * math.sin(math.pi * u) ** 0.7, cp, 0.3 * math.sin(4 * t + i))
    else:
        shown(SLO + [ORB] + OH + TRAIL + PUFF, False)
        one = t < KB
        # ---- the map: a red dot dropping from north to south
        bon = one
        shown([BLIP] + BRING + BTR, bon)
        if bon:
            p = blip_p(t); BLIP.location = p; k = 1 + 0.25 * math.sin(10 * t); BLIP.scale = (0.13 * k, 0.03, 0.13 * k)
            for i, o in enumerate(BRING): u = (t * 1.1 + i / 2) % 1.0; o.location = p + V(0, 0.02 + 0.004 * i, 0); q = 0.15 + 0.55 * u; o.scale = (q * (1 - u * u) + 0.001,) * 2 + (0.004,)
            for i, o in enumerate(BTR): q = blip_p(BT0 + (BT1 - BT0) * i / 14); o.location = q; o.hide_render = q.z < p.z + 0.12
        # ---- the loudspeaker
        amp = (0.5 + 0.5 * math.sin(2 * math.pi * 11 * t)) if (VO[4][0] + 0.2 < t < VO[4][1] or (one and t > MUS and playing)) else 0.0
        CONE.scale = (0.135 * (1 + 0.03 * amp),) * 2 + (0.004,); CAPS.scale = (0.06 * (1 + 0.12 * amp),) * 2 + (0.003,); LED.hide_render = not (int(t * 3) % 2 == 0 or t > MUS)
        for i, o in enumerate(WAVES):
            u = (t * 1.6 + i / 4) % 1.0; act = VO[4][0] + 0.9 < t < KB - 0.25; o.hide_render = not act or u < 0.05; q = 0.14 + 0.40 * u; o.location = H + SPK + V(0, -0.17 - 0.35 * u, 0.01); o.scale = (q * 1.0, q, q); 
        for N_ in NOTE: N_.set(V(0, 0, 0), 0, cp)
        if MUS < t < KB:
            for i in range(4):
                u = (t - MUS - i * BEAT) / 0.95
                if 0 < u < 1: NOTE[i].set(H + SPK + V((-1) ** i * (0.12 + 0.18 * u), -0.3 - 0.5 * u, 0.15 + 0.42 * u), 0.05 * math.sin(math.pi * u) ** 0.6, cp, 0.4 * math.sin(5 * t + i))
        # ---- people
        T3, T4, T7 = VO[3][0], VO[4][0], VO[7][0]
        nod = 0.03 * math.sin(2.1 * t)
        if one:
            yaw = keyv(t, [(T3 - 0.25, 90), (T3 + 0.45, -90 + 6), (T3 + 1.35, -84), (T4 + 0.75, 62)])          # spins to us, shrugs, turns back to the speaker
            hk = keyp(t, [(T3 - 0.62, TYPE), (T3 - 0.38, PULL), (T3 - 0.16, LAP), (T3 + 0.3, LAP), (T3 + 0.62, SHRUG), (T3 + 1.3, SHRUG), (T4 + 0.1, LAP)])
            sg = ss(T3 + 0.3, T3 + 0.6, t) * (1 - ss(T3 + 1.3, T3 + 1.6, t)); lis = ss(T4 + 0.6, T4 + 1.1, t)
            CAP.pose(H + V(0, 0.80, 0.02 * sg), D2R(yaw), lean=0.05 + 0.12 * lis, head=(0.28 * (1 - ss(T3 - 0.3, T3, t)) + 0.06 * lis, 0.12 * sg * math.sin(5 * t) - 0.35 * lis, 0.16 * sg), hands=hk)
            CAP.H.face('line' if sg < 0.5 else 'talk', 0.15, blinks(t), brow=1.0 * sg + 0.6 * lis, tilt=0.35 * sg)
            ch = ss(T3 - 0.2, T3 + 0.4, t); ty_ = 90 - 38 * ch * (1 - lis) - 30 * lis
            LEFT.pose(H + V(-1.2, 0.80, 0), D2R(ty_), lean=0.06, head=(0.25 * (1 - ch) + nod, -0.5 * ch, 0.08 * ch), hands=keyp(t, [(T3 - 0.5, TYPE), (T3 - 0.24, PULL), (T3 + 0.0, LAP), (T3 + 0.45, CHIN)])); LEFT.H.face('line', 0, blinks(t, 0.8), brow=0.7 * ch, tilt=0.2 * ch)
            RIGHT.pose(H + V(1.3, 0.80, 0), D2R(90 + 30 * ch + 12 * lis), lean=0.06 + 0.1 * lis, head=(0.25 * (1 - ch) + nod, 0.55 * ch, -0.08 * ch), hands=keyp(t, [(T3 - 0.5, TYPE), (T3 - 0.24, PULL), (T3 + 0.0, LAP)])); RIGHT.H.face('talk', 0.05, blinks(t, 2.0), brow=0.9 * ch)
        else:
            lf = ss(T7 + 0.95, T7 + 1.4, t); sayit = ss(T7 + 1.75, T7 + 2.05, t)
            shake_ = 0.05 * math.sin(16 * t) * lf
            CAP.pose(H + V(0, 0.80, 0), D2R(-88), lean=0.03 + shake_ * (1 - sayit), head=(0.05 + 0.10 * lf * (1 - sayit), 0.1 * math.sin(2 * t), 0.1 * lf), hands=keyp(t, [(T7 + 0.75, OH_), (T7 + 1.15, BELLY), (T7 + 1.5, BELLY), (T7 + 1.8, SIDE), (T7 + 2.08, RADIO)]))
            CAP.H.face('talk' if lf < 0.4 else 'grin', 0.8, 0 if lf < 0.4 else blinks(t), brow=1.2 * (1 - lf) + 0.5, happy=(0.4 < lf and sayit < 0.5))
            LEFT.pose(H + V(-1.2, 0.80, 0), D2R(-62), lean=0.05 + 0.06 * math.sin(15 * t + 1) * lf, head=(0.05 + 0.22 * lf, 0.1, 0.1 * lf), hands=keyp(t, [(T7 + 0.85, LAP), (T7 + 1.3, BELLY)])); LEFT.H.face('talk' if lf < 0.5 else 'grin', 0.6, 0, brow=1.0, happy=lf > 0.5)
            RIGHT.pose(H + V(1.3, 0.80, 0), D2R(-118), lean=0.05 + 0.06 * math.sin(17 * t + 2) * lf, head=(0.05 + 0.18 * lf, -0.1, -0.1 * lf), hands=keyp(t, [(T7 + 0.8, OH_), (T7 + 1.25, BELLY)])); RIGHT.H.face('talk' if lf < 0.5 else 'grin', 0.7, 0, brow=1.0, happy=lf > 0.5)
        for i, c in enumerate(ROW2): c.pose(H + V((-3, -1, 1, 3)[i], 3.86, 0), D2R(90 if one else 90 + 0 * i), lean=0.05, head=(0.2 + 0.03 * math.sin(1.7 * t + i), 0.25 * math.sin(0.9 * t + 2 * i), 0), hands=TYPE); c.H.face('line')
        k = ss(T7 + 2.0, T7 + 2.3, t); BUB.location = H + V(-0.02, 0.62, 1.92); sq = k * (1 + 0.22 * math.sin(math.pi * k)); BUB.scale = (max(0.001, sq),) * 3; shown(BUBO, k > 0 and not one)

# ---------------------------------------------------------------- contact check: things that must never pass through each other
from mathutils.bvhtree import BVHTree
def tree(objs, dg):
    vs = []; fs = []
    for o in objs:
        if o.hide_render or o.type != 'MESH': continue
        mods = [m for m in o.modifiers]; m = o.matrix_world; b = len(vs); vs += [m @ v.co for v in o.data.vertices]; fs += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs) if fs else None
def check(f):
    t = f / FPS; msg = []; bpy.context.view_layer.update()
    def hit(a, b, nm):
        A_, B__ = tree(a, None), tree(b, None)
        if A_ and B__:
            n = len(A_.overlap(B__))
            if n: msg.append('%s x%d' % (nm, n))
    if in_space(t):
        head = lambda A: [A.shell, A.rim.obj] + A.H.objs[:1]
        hit(BP, head(TOM) + [TOM.chest, TOM.mic.obj] + [l.obj for l in TOM.legs] + CONSOLE_, 'bells/body'); hit(TB.objs, head(TOM) + [TOM.chest] + [l.obj for l in TOM.legs], 'bellhand/body'); hit(TB.objs, BP, 'hand/bells')
        hit(HP, head(WALLY) + [WALLY.mic.obj], 'harmonica/face'); hit(WH.objs, HP, 'hand/harmonica'); hit(WH.objs, [WALLY.shell], 'harphand/shell'); hit(WH.objs, [WALLY.rim.obj], 'harphand/rim'); hit(WH.objs, WALLY.H.objs[:1], 'harphand/skin'); hit(WH.objs, [WALLY.mic.obj], 'harphand/mic')
        hit(TF.objs, head(TOM), 'radiohand/helmet'); hit([TOM.arms[0].obj], head(TOM), 'arm/helmet T'); hit([WALLY.arms[1].obj], head(WALLY), 'arm/helmet W')
        for h, l, n in ((WR, WALLY.legs[0], 'WR'), (WF, WALLY.legs[1], 'WF'), (TL, TOM.legs[1], 'TL'), (TF, TOM.legs[0], 'TF')): hit(h.objs, [l.obj], n + '/thigh')
        hit([o for A in (TOM, WALLY) for o in [A.shell] + [x.obj for x in A.legs + A.arms]] + WH.objs + TB.objs + TF.objs + BP, FRONT[:1], 'crew/hull'); hit(CAB, FRONT, 'cabin/hull')
        hit(SLO, FRONT + BACK, 'sleigh/ship'); hit([ORB], FRONT + BACK, 'light/ship')
        if not SLO[0].hide_render:
            for i in range(8):
                hit(DEER[i].o, SLO[:40], 'deer%d/sleigh' % i)
                for j in range(i + 1, 8): hit(DEER[i].o, DEER[j].o, 'deer%d/%d' % (i, j))
        hit([o for N_ in NOTE for o in N_.o], FRONT + [TOM.shell, WALLY.shell] + TOM.H.objs[:1] + WALLY.H.objs[:1], 'note/things')
        hit(FLOAT, [o for A in (TOM, WALLY) for o in A.objs] + CONSOLE_, 'float/crew')
    else:
        desks = [o for o in HO if o.name.startswith('o') and any(m in (DESK, DTOP, CON) for m in o.data.materials)] if not hasattr(check, 'd') else check.d; check.d = desks
        for c in (CAP, LEFT, RIGHT):
            hd = c.H.objs[:1] ; hd2 = [o for o in c.objs if o.name.startswith(c.nm + 'mic') or o.name.startswith(c.nm + 'band')]
            for i in (0, 1): hit(c.hands[i].objs, hd + hd2 + [c.H.objs[0]], '%s hand%d/head' % (c.nm, i)); hit(c.hands[i].objs, [c.H.objs[0]] + c.torso_, '%s hand%d/torso' % (c.nm, i)); hit(c.hands[i].objs, desks, '%s hand%d/desk' % (c.nm, i)); hit([c.arms[i].obj], desks + hd, '%s arm%d/desk,head' % (c.nm, i))
            hit(c.hands[0].objs, c.hands[1].objs, c.nm + ' hands'); hit(c.objs[:40], desks, c.nm + ' body/desk')
            if c.err > 0.02: msg.append('%s reach %.3f' % (c.nm, c.err))
        hit(CAP.objs, LEFT.objs + RIGHT.objs, 'neighbours')
    return msg
CONSOLE_ = [o for o in CAB if o.data and o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'panel' and abs(o.location.z + 0.14) < 0.01]
for c in (CAP, LEFT, RIGHT): c.torso_ = [o for o in c.objs if o.type == 'MESH' and o.data.materials[0].name in (c.nm + 'shirt', 'slacks') and not o.name.startswith(c.nm + 'arm')]

frames = ONLY if ONLY else range(F0, F1, arg('--step', 1))
for f in frames:
    frame(f)
    if CHECK:
        mm = check(f)
        if mm: print('CHECK', f, round(f / FPS, 2), mm, flush=True)
        continue
    s.frame_current = f; s.render.filepath = os.path.join(out, 'f_%05d.png' % f)
    bpy.ops.render.render(write_still=True); print('frame', f, flush=True)
