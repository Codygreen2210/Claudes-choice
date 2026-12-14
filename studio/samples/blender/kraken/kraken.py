# How big would the Kraken need to be to grab the biggest cruise ship? Pastel cel-shaded Short.
#   python3 kraken.py OUTDIR F0 F1 [--scale S] [--samples N] [--only f1,f2,...]
# Places: A = the cruise ship (origin), B = the 1752 legend (x -5000), C = the deep (y 5000, z -200).
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pastel_toon'))
from kit import *
from mathutils import Matrix, Quaternion

out = sys.argv[1]; F0 = int(sys.argv[2]); F1 = int(sys.argv[3])
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
SC = arg('--scale', 1.0)
ONLY = [int(x) for x in arg('--only', '').split(',') if x]
s = reset(); s.cycles.samples = arg('--samples', 12)
s.render.resolution_x = int(1080 * SC); s.render.resolution_y = int(1920 * SC)
FPS = 30
TM = json.load(open(os.path.join(HERE, 'times.json')))
TOTAL = TM['total']
W1, W2, W3, W4 = 7.05, 17.78, 28.1, 60.3
B = Vector((-5000, 0, 0)); C = Vector((0, 5000, -200))

sky('#a9d8f5', '#fbd6e3')
SUN = sun((math.radians(56), 0, math.radians(-34)), 3.0)

def V(*a): return Vector(a)
def lerp(a, b, k): return a + (b - a) * k
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    if parent: e.parent = parent
    return e
def fix_normals(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
def cmesh(name, verts, faces, mat, w=0.06, outline=True, sm=False):
    o = mesh_obj(name, verts, faces, mat, outline=False, sm=sm); fix_normals(o)
    if sm: smooth(o)
    if outline: line(o, w)
    return o
def lathe(name, prof, mat, w=0.05, n=24, axis='x'):
    """prof: [(x, r)] along +x, closed with end points on the axis."""
    vs = []; fs = []
    for x, r in prof:
        for j in range(n):
            a = 2 * math.pi * j / n
            vs.append((x, r * math.cos(a), r * math.sin(a)))
    m = len(prof)
    for i in range(m - 1):
        for j in range(n):
            fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    vs.append((prof[0][0], 0, 0)); vs.append((prof[-1][0], 0, 0)); c0, c1 = len(vs) - 2, len(vs) - 1
    for j in range(n):
        fs.append((c0, (j + 1) % n, j)); fs.append((c1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n))
    return cmesh(name, vs, fs, mat, w=w, sm=True)
def hide(objs, h):
    for o in objs:
        o.hide_render = h

class Tube:
    """A tapered tube whose spine is reset every frame (arms, tentacles, slides)."""
    def __init__(self, name, nseg, mat, w=0.04, nring=10, outline=True, data=None):
        self.n = nseg + 1; self.r = nring
        if data is None:
            vs = []
            for k in range(self.n):
                for j in range(nring):
                    a = 2 * math.pi * j / nring
                    vs.append((k * 1.0, 0.3 * math.cos(a), 0.3 * math.sin(a)))
            fs = [(k * nring + j, (k + 1) * nring + j, (k + 1) * nring + (j + 1) % nring, k * nring + (j + 1) % nring) for k in range(nseg) for j in range(nring)]
            vs += [(0, 0, 0), (nseg, 0, 0)]; c0, c1 = len(vs) - 2, len(vs) - 1
            for j in range(nring):
                fs.append((c0, (j + 1) % nring, j)); fs.append((c1, nseg * nring + j, nseg * nring + (j + 1) % nring))
            self.obj = cmesh(name, vs, fs, mat, w=w, sm=True, outline=outline)
        else:
            self.obj = bpy.data.objects.new(name, data); link(self.obj)
            if outline: line_shared(self.obj, w)
        self.data = self.obj.data
    def set(self, pts, rad):
        n = self.n; R = self.r
        T = []
        for k in range(n):
            a = pts[max(0, k - 1)]; b = pts[min(n - 1, k + 1)]
            d = b - a; T.append(d.normalized() if d.length > 1e-9 else Vector((1, 0, 0)))
        up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((0, 1, 0))
        N = T[0].cross(up).normalized()
        co = []
        for k in range(n):
            if k:
                N = (N - T[k] * N.dot(T[k]))
                N = N.normalized() if N.length > 1e-9 else T[k].orthogonal().normalized()
            Bn = T[k].cross(N)
            p = pts[k]; r = rad[k]
            for j in range(R):
                a = 2 * math.pi * j / R
                q = p + (N * math.cos(a) + Bn * math.sin(a)) * r
                co += (q.x, q.y, q.z)
        co += tuple(pts[0]) + tuple(pts[-1])
        self.data.vertices.foreach_set('co', co); self.data.update()

def line_shared(o, w):
    mod = o.modifiers.new('outline', 'SOLIDIFY')
    mod.thickness = w; mod.offset = 1.0; mod.use_flip_normals = True
    mod.use_even_offset = False; mod.use_rim = False
    mod.material_offset = len(o.data.materials) - 1

def spine(p0, d0, bend_axis, L, nseg, bend):
    """Integrate a spine from p0 along d0, rotating about bend_axis by bend(u) rad per unit u."""
    pts = [p0.copy()]; d = d0.normalized(); ds = L / nseg
    for k in range(nseg):
        u = (k + 0.5) / nseg
        d = (Quaternion(bend_axis, bend(u) / nseg) @ d).normalized()
        pts.append(pts[-1] + d * ds)
    return pts

# ---------------------------------------------------------------- sea (follows the camera)
NG = 150; CELL = 5.0
gv = [(CELL * (i - NG / 2), CELL * (j - NG / 2), 0) for j in range(NG + 1) for i in range(NG + 1)]
gf = [(j * (NG + 1) + i, j * (NG + 1) + i + 1, (j + 1) * (NG + 1) + i + 1, (j + 1) * (NG + 1) + i) for j in range(NG) for i in range(NG)]
SEA_M = toon('sea', '#8fd6e3', amb=0.86)
SEA = mesh_obj('sea', gv, gf, SEA_M, outline=False, sm=True)
FAR = prim('cyl', (0, 0, -0.35), (9000, 9000, 0.3), mat=SEA_M, outline=False, seg=64)
SEA_BASE = [tuple(v.co) for v in SEA.data.vertices]
def wave(x, y, t, amp=1.0):
    return amp * (0.32 * math.sin(0.11 * x + 1.3 * t) + 0.22 * math.sin(0.15 * y - 1.0 * t + 0.03 * x) + 0.08 * math.sin(0.5 * x - 0.7 * y + 2.2 * t))
def sea_update(cx, cy, t):
    ox = round(cx / CELL) * CELL; oy = round(cy / CELL) * CELL
    SEA.location = (ox, oy, 0)
    co = []
    for x, y, _ in SEA_BASE:
        co += (x, y, wave(x + ox, y + oy, t))
    SEA.data.vertices.foreach_set('co', co); SEA.data.update()

# ---------------------------------------------------------------- the cruise ship (Icon class: Legend of the Seas)
SHIP = empty('ship')
HL = 182.0; HB = 24.25; DRAFT = 9.25; HULL_TOP = 14.0
def half_w(x):
    if x > 120: return max(0.4, HB * math.sqrt(max(0.0, 1 - ((x - 120) / 64) ** 2)))
    if x < -170: return HB * (0.94 + 0.06 * (x + 182) / 12)
    return HB
def rake(x, z):
    return 9.0 * ss(110, 182, x) * (z + DRAFT) / (HULL_TOP + DRAFT)
ZS = [HULL_TOP, 9.0, 4.0, 0.0, -3.0, -6.0, -8.2, -DRAFT]
WHITE = toon('white', '#fbfbff'); NAVY = toon('navy', '#6f8fd8'); RED = toon('boot', '#e08a98')
def build_hull():
    xs = [-HL + i * 2.0 for i in range(int(2 * HL / 2.0) + 1)]
    ring = []
    for z in ZS:
        ring.append(z)
    vs = []; fs = []; mats = []
    nz = len(ZS); nr = 2 * nz
    for x in xs:
        W = half_w(x)
        for k, z in enumerate(ZS):
            f = 1.0 if z >= -3 else math.sqrt(max(0.02, 1 - ((-3 - z) / (DRAFT - 2.6)) ** 2))
            flare = 1.0 + 0.0 * (z + 3)
            if x > 120: f = f * (1 + 0.35 * ss(120, 182, x) * max(0, z) / HULL_TOP)
            vs.append((x + rake(x, z), -min(W * f, HB * 1.02) if x <= 120 else -W * f, z))
        for k, z in reversed(list(enumerate(ZS))):
            f = 1.0 if z >= -3 else math.sqrt(max(0.02, 1 - ((-3 - z) / (DRAFT - 2.6)) ** 2))
            if x > 120: f = f * (1 + 0.35 * ss(120, 182, x) * max(0, z) / HULL_TOP)
            vs.append((x + rake(x, z), min(W * f, HB * 1.02) if x <= 120 else W * f, z))
    for i in range(len(xs) - 1):
        for j in range(nr):
            a = i * nr + j; b = i * nr + (j + 1) % nr
            fs.append((a, b, b + nr, a + nr))
            zc = (vs[a][2] + vs[b][2]) / 2
            mats.append(0 if zc > 8.5 else (1 if zc > -0.6 else 2))
    # end caps
    for i in (0, len(xs) - 1):
        c = len(vs); vs.append((sum(vs[i * nr + j][0] for j in range(nr)) / nr, 0, (HULL_TOP + -DRAFT) / 2))
        for j in range(nr):
            fs.append((i * nr + j, i * nr + (j + 1) % nr, c)); mats.append(0)
    me = bpy.data.meshes.new('hull'); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new('hull', me); link(o)
    for m in (WHITE, NAVY, RED): me.materials.append(m)
    for p, m in zip(me.polygons, mats): p.material_index = m
    fix_normals(o); line(o, 0.35); o.parent = SHIP
    return o
build_hull()

def plan(xs_, xe_, hw, front=34.0, back=6.0, n=26):
    """Deck outline: straight sides, rounded front, slightly rounded back."""
    pts = []
    for i in range(n + 1):
        a = math.pi / 2 * i / n
        pts.append((xe_ - front + front * math.sin(a), -hw * math.cos(a)))
    pts = pts[:-1] + [(xe_, 0.0)]
    right = [(x, -y) for x, y in reversed(pts[:-1])]
    back_pts = []
    for i in range(1, n):
        a = math.pi / 2 * i / n
        back_pts.append((xs_ + back - back * math.sin(a), hw * math.cos(a)))
    side = [(xs_ + back, -hw)] + pts + right + [(xs_ + back, hw)]
    back_l = [(xs_ + back - back * math.sin(math.pi / 2 * i / n), hw * math.cos(math.pi / 2 * i / n)) for i in range(1, n)]
    back_r = [(x, -y) for x, y in reversed(back_l)]
    poly = side + back_l + [(xs_, 0.0)] + back_r
    return poly
def prism(name, poly, z0, z1, mat, w=0.15, outline=True, parent=SHIP):
    n = len(poly)
    vs = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range(n, 2 * n)))
    o = cmesh(name, vs, fs, mat, w=w, outline=outline)
    o.parent = parent
    return o
GLASS = toon('glass', '#9fb6e2', amb=0.92); DOME = toon('dome', '#bfe9f2', amb=0.95)
DECKH = 3.0; ND = 13
def deck_xe(k): return 150 - 3.0 * k
def deck_xs(k): return -176 + (3.5 * (k - 8) if k > 8 else 0)
for k in range(ND):
    z = HULL_TOP + DECKH * k
    hw = 24.6
    prism('deck%d' % k, plan(deck_xs(k), deck_xe(k), hw), z, z + DECKH, WHITE, w=0.14)
    if k < ND - 1:
        prism('balc%d' % k, plan(deck_xs(k) - 0.3, deck_xe(k) + 0.3, hw + 0.45, front=34.3), z + 0.7, z + 2.35, GLASS, outline=False)
TOPZ = HULL_TOP + DECKH * ND
# bridge with wings
BRX = deck_xe(7) - 10
prism('bridge', plan(BRX - 9, BRX + 2, 31.5, front=6, back=2), HULL_TOP + DECKH * 7, HULL_TOP + DECKH * 8, WHITE, w=0.14)
prism('bridgewin', plan(BRX - 8.6, BRX + 2.35, 31.8, front=6, back=2), HULL_TOP + DECKH * 7 + 0.9, HULL_TOP + DECKH * 7 + 2.2, toon('dark', '#5b6aa8', amb=0.95), outline=False)
# top deck things
prism('topdeck', plan(deck_xs(ND - 1) + 2, deck_xe(ND - 1) - 2, 23.5), TOPZ, TOPZ + 0.6, toon('teak', '#f3dcc0'), w=0.12)
for px, py, lx, ly in ((10, -10, 9, 5), (10, 10, 9, 5), (-30, 0, 7, 9), (-95, 0, 8, 6)):
    p = prim('cube', (px, py, TOPZ + 0.65), (lx, ly, 0.08), mat=toon('pool', '#7fdcec', amb=1.0), w=0.1); p.parent = SHIP
dome = prim('sphere', (deck_xe(ND - 1) - 26, 0, TOPZ), (25, 21, 14), mat=DOME, w=0.25, seg=48); dome.parent = SHIP
for a in range(-2, 3):
    rib = prim('sphere', (deck_xe(ND - 1) - 26, a * 8.4, TOPZ), (25.3, 0.35, 14.3) if a else (25.3, 0.4, 14.3), mat=WHITE, w=0.0, outline=False, seg=40)
    rib.parent = SHIP
    if abs(a) == 2: rib.scale = (21.0, 0.35, 11.0)
funnel = prism('funnel', plan(-82, -50, 6.5, front=10, back=8), TOPZ, TOPZ + 15, WHITE, w=0.18)
prism('funtop', plan(-80.5, -51.5, 6.7, front=10, back=8), TOPZ + 13, TOPZ + 15.2, toon('fun', '#7f9be0'), w=0.12)
mast = prim('cyl', (deck_xe(ND - 1) - 60, 0, TOPZ + 9), (0.7, 0.7, 9), mat=WHITE, w=0.12, top=0.5); mast.parent = SHIP
yard = prim('cube', (deck_xe(ND - 1) - 60, 0, TOPZ + 14), (0.5, 6, 0.4), mat=WHITE, w=0.1); yard.parent = SHIP
# waterslides around a tower at the stern
TWX = -146
tw = prim('cyl', (TWX, 0, TOPZ + 10), (4, 4, 10), mat=WHITE, w=0.16); tw.parent = SHIP
twc = prim('cyl', (TWX, 0, TOPZ + 20.5), (6, 6, 0.6), mat=toon('twtop', '#ffb8cc'), w=0.14); twc.parent = SHIP
SLIDES = []
for i, (hc, r0, turns, ph) in enumerate((('#ff9fbf', 8, 2.2, 0.0), ('#ffe08a', 11, 1.6, 1.6), ('#9fe6b8', 14, 1.3, 3.1), ('#c4a8f2', 9.5, 2.6, 4.4), ('#ffbf8f', 17, 1.0, 5.4))):
    tb = Tube('slide%d' % i, 80, toon('slide%d' % i, hc), w=0.12, nring=10); tb.obj.parent = SHIP
    pts = []
    for k in range(81):
        u = k / 80
        a = ph + turns * 2 * math.pi * u
        rr = r0 * (1 - 0.15 * u)
        pts.append(V(TWX + rr * math.cos(a) * 0.9, rr * math.sin(a) * 0.95, TOPZ + 20.5 - 19 * u + 0.8))
    tb.set(pts, [1.1] * 81)
    SLIDES.append(tb)
# lifeboats in a row on both sides
for side in (-1, 1):
    for i in range(24):
        x = -118 + i * 10
        lb = prim('sphere', (x, side * 24.9, 11.2), (4.4, 1.5, 1.3), mat=toon('lifeboat', '#ffbf7a'), w=0.1, seg=20); lb.parent = SHIP
        cv = prim('sphere', (x, side * 24.9, 11.9), (4.0, 1.3, 0.9), mat=WHITE, w=0.0, outline=False, seg=20); cv.parent = SHIP
for side in (-1, 1):
    an = prim('cyl', (165, side * 14.5, 8), (1.3, 1.3, 0.2), rot=(math.radians(90), 0, 0), mat=toon('dark', '#5b6aa8'), w=0.08); an.parent = SHIP
SHIP_OBJS = [o for o in bpy.data.objects if o.parent == SHIP] + [SHIP]
TALL = ((-82, -50, 6.7, TOPZ + 15.2), (-164, -128, 18.5, TOPZ + 21.2), (72, 124, 21.5, TOPZ + 14.3), (50, 58, 6.5, TOPZ + 18.5))
def ship_clear(pts, rad, Ms):
    """Push tube points out of the ship (hull, lifeboats, decks, funnel, slides, dome) so nothing passes through it."""
    Mi = Ms.inverted(); out = []
    for p, r in zip(pts, rad):
        q = Mi @ p; x, y, z = q.x, q.y, q.z; m = r + 0.5
        if -HL - 2 < x < HL + 10 and z < TOPZ + 0.6 + m:
            if z < HULL_TOP: hw = half_w(x) * (1 + 0.35 * ss(120, 182, x) * max(0, z) / HULL_TOP)
            else: hw = 25.1 if x < 150 else half_w(x) + 3
            if -122 < x < 116 and 8.5 < z < 14.5: hw = max(hw, 26.4)
            if 108 < x < 123 and 34 < z < 39: hw = max(hw, 31.8)
            hw += m
            if abs(y) < hw: y = math.copysign(hw, y if abs(y) > 1e-6 else -1.0)
        for x0, x1, yw, zt in TALL:
            if x0 - m < x < x1 + m and abs(y) < yw + m and z < zt + m:
                z = zt + m
        out.append(Ms @ V(x, y, z))
    return out

# ---------------------------------------------------------------- squid (shared meshes for the 28 copies)
SQ_M = toon('squid', '#f39ca3'); SQ_ARM = toon('squidarm', '#f6aeb3')
EYE_W = toon('eyew', '#ffffff', amb=0.95); EYE_P = toon('eyep', '#2b2440', amb=1.0)
MANTLE_L = 2.6
def make_squid(name, template=None):
    root = empty(name)
    parts = []
    if template is None:
        prof = [(0.0, 0.0), (0.02, 0.33), (0.25, 0.42), (0.9, 0.44), (1.6, 0.36), (2.2, 0.2), (2.55, 0.06), (MANTLE_L, 0.0)]
        m = lathe(name + '_mantle', prof, SQ_M, w=0.03)
        parts.append(m)
        for side in (-1, 1):
            f = prim('sphere', (2.15, side * 0.32, 0.0), (0.42, 0.55, 0.05), rot=(0, 0, side * math.radians(25)), mat=SQ_M, w=0.025, seg=24); parts.append(f)
        h = prim('sphere', (-0.15, 0, 0), (0.36, 0.34, 0.33), mat=SQ_M, w=0.03, seg=28); parts.append(h)
        for side in (-1, 1):
            parts.append(prim('sphere', (-0.12, side * 0.3, 0.05), (0.17, 0.12, 0.17), mat=EYE_W, w=0.02, seg=24))
            parts.append(prim('sphere', (-0.14, side * 0.39, 0.06), (0.105, 0.05, 0.11), mat=EYE_P, outline=False, seg=20))
            parts.append(prim('sphere', (-0.17, side * 0.435, 0.11), (0.03, 0.01, 0.03), mat=EYE_W, outline=False, seg=12))
        arms = [Tube(name + '_arm%d' % i, 24, SQ_ARM, w=0.02, nring=8) for i in range(8)]
        tents = [Tube(name + '_tent%d' % i, 40, SQ_ARM, w=0.018, nring=8) for i in range(2)]
    else:
        for p in template['parts']:
            o = bpy.data.objects.new(name + '_p', p.data); link(o)
            o.location = p.location; o.rotation_euler = p.rotation_euler; o.scale = p.scale
            if p.modifiers: line_shared(o, p.modifiers[0].thickness)
            parts.append(o)
        arms = [Tube(name + '_arm', 24, SQ_ARM, w=0.02, nring=8, data=a.data) for a in template['arms']]
        tents = [Tube(name + '_tent', 40, SQ_ARM, w=0.018, nring=8, data=a.data) for a in template['tents']]
    for p in parts: p.parent = root
    for tb in arms + tents: tb.obj.parent = root
    return dict(root=root, parts=parts, arms=arms, tents=tents, objs=[root] + parts + [t.obj for t in arms + tents])

ARM_L = 3.0; TENT_L = 10.4   # 2.6 m mantle + 10.4 m tentacles ~= 13 m (43 ft)
def arm_base(i):
    a = 2 * math.pi * (i + 0.5) / 8
    r = V(0, math.cos(a), math.sin(a))
    return V(-0.38, 0, 0) + r * 0.2, r
def squid_pose(sq, t, swim=1.0, spread=0.25, curl=1.0, tent_curl=0.6):
    for i, tb in enumerate(sq['arms']):
        p0, r = arm_base(i)
        d0 = (V(-1, 0, 0) + r * spread).normalized()
        ax = d0.cross(r).normalized()
        ph = i * 0.8
        bend = lambda u, ph=ph: curl * (0.5 * math.sin(2.4 * t * swim + ph - 3 * u) + 0.9 * u * u)
        pts = spine(p0, d0, ax, ARM_L, 24, bend)
        tb.set(pts, [0.085 * (1 - 0.85 * k / 24) + 0.012 for k in range(25)])
    for i, tb in enumerate(sq['tents']):
        side = -1 if i == 0 else 1
        p0 = V(-0.4, side * 0.08, -0.05)
        d0 = V(-1, side * 0.06, -0.02).normalized()
        ax = V(0, 0, 1) if side > 0 else V(0, 0, -1)
        bend = lambda u, side=side: tent_curl * (0.25 * math.sin(1.7 * t * swim + side - 4 * u) + 0.15 * u)
        pts = spine(p0, d0, ax, TENT_L, 40, bend)
        rad = [0.045 if k < 34 else 0.045 + 0.05 * math.sin(math.pi * (k - 34) / 6) for k in range(41)]
        tb.set(pts, rad)

# the real squid in the deep (C), the 28 at the ship (A); the Kraken is LINE[0] grown up
SQC = make_squid('sqc')
LINE = [make_squid('sqa0')]
for i in range(1, 28):
    LINE.append(make_squid('sqa%d' % i, template=LINE[0]))
KR = LINE[0]
# hook tentacles (world space, rising beside the ship)
HOOK_M = toon('hookt', '#f39ca3')
HOOKT = [Tube('hook%d' % i, 40, HOOK_M, w=0.25, nring=12) for i in range(3)]
# kraken wrap is done with its own arms/tentacles (LINE[0] meshes are shared, so the wrap uses separate tubes)
KW_ARMS = [Tube('kw_arm%d' % i, 30, HOOK_M, w=0.3, nring=10) for i in range(8)]
KW_TENT = [Tube('kw_tent%d' % i, 60, HOOK_M, w=0.3, nring=10) for i in range(2)]

# ---------------------------------------------------------------- splashes
FOAM_M = toon('foam', '#ffffff', amb=1.0)
SPL = [prim('ico', (0, 0, -50), (1, 1, 1), mat=FOAM_M, w=0.1, sub=2) for _ in range(40)]
FOAMP = [prim('sphere', (0, 0, -50), (7.5, 2.4, 0.25), mat=FOAM_M, w=0.12, seg=20) for _ in range(28)]

# ---------------------------------------------------------------- B: 1752 legend
GAL = empty('galleon')
gh = lathe('gal_hull', [(-11, 0), (-10.8, 2.6), (-8, 3.4), (0, 3.6), (7, 3.0), (10.5, 1.6), (12, 0)], toon('galhull', '#d4a383'), w=0.12, n=20)
gh.scale = (1, 1, 0.85); gh.location = (0, 0, 0.6); gh.parent = GAL
gd = prim('cube', (0, 0, 2.6), (10.5, 2.9, 0.25), mat=toon('galdeck', '#f0d3b0'), w=0.1); gd.parent = GAL
gc = prim('cube', (-8.5, 0, 3.8), (2.6, 2.7, 1.3), mat=toon('galhull', '#d4a383'), w=0.1); gc.parent = GAL
for mx, mh in ((-4, 15), (2, 18), (7.5, 13)):
    m = prim('cyl', (mx, 0, 2.6 + mh / 2), (0.25, 0.25, mh / 2), mat=toon('galmast', '#b88b6a'), w=0.08); m.parent = GAL
    for k, (sz, sw) in enumerate(((0.36, 5.0), (0.66, 3.8))):
        sl = prim('cube', (mx + 0.35, 0, 2.6 + mh * sz + 2.0), (0.12, sw, 2.2 - 0.4 * k), mat=toon('galsail', '#fff4e0'), w=0.08); sl.parent = GAL
flg = prim('cube', (2.2, 0, 2.6 + 18.9), (1.2, 0.05, 0.5), mat=toon('galflag', '#c7a6f2'), w=0.05); flg.parent = GAL
GAL_OBJS = [GAL] + [o for o in bpy.data.objects if o.parent == GAL]
ISL = empty('island', B + V(0, 45, 0))
isl = prim('sphere', (0, 0, -6), (62, 46, 12), mat=toon('sand', '#f1d9ae'), w=0.3, seg=48); isl.parent = ISL
for k, (dx, dy, r) in enumerate(((-20, -8, 9), (8, -14, 7), (22, 6, 10), (-6, 12, 8), (-34, 10, 6))):
    b = prim('sphere', (dx, dy, 3.5), (r, r * 0.8, r * 0.45), mat=toon('bush', '#a9e0b2'), w=0.2); b.parent = ISL
for k, (dx, dy, r) in enumerate(((-12, -20, 6), (16, -22, 5), (30, -6, 4))):
    g = prim('sphere', (dx, dy, 4.4), (r, r * 0.7, 0.9), mat=toon('weed', '#a9e0b2'), w=0.15); g.parent = ISL
for tx, ty in ((-26, -18), (12, -24)):
    tr = prim('cyl', (tx, ty, 9), (0.6, 0.6, 5.5), rot=(math.radians(-8), 0, 0), mat=toon('palm', '#c9a37f'), w=0.1, top=0.6); tr.parent = ISL
    for k in range(5):
        lf = prim('sphere', (tx + 3.2 * math.cos(k * 1.26), ty + 3.2 * math.sin(k * 1.26) - 0.8, 14.3), (3.6, 1.1, 0.3), rot=(0, math.radians(-18), k * 1.26), mat=toon('leaf', '#8fd49a'), w=0.08); lf.parent = ISL
ISL_EYE = empty('isl_eye', (-6, -40, 3), ISL)
e1 = prim('sphere', (0, 0, 0), (4.2, 2.2, 3.4), mat=EYE_W, w=0.12); e1.parent = ISL_EYE
e2 = prim('sphere', (0, -1.6, 0.2), (2.2, 0.9, 2.6), mat=EYE_P, outline=False); e2.parent = ISL_EYE
ISL_LID = prim('sphere', (0, 0, 0.3), (4.4, 2.4, 3.6), mat=toon('sand', '#f1d9ae'), w=0.12); ISL_LID.parent = ISL_EYE
ISL_OBJS = [ISL] + [o for o in bpy.data.objects if o.parent in (ISL, ISL_EYE)] + [ISL_EYE]
BARMS = [Tube('barm%d' % i, 30, toon('krakarm', '#e7a0c0'), w=0.16, nring=10) for i in range(6)]
SWIRL = [Tube('swirl%d' % i, 40, FOAM_M, w=0.0, nring=6, outline=False) for i in range(9)]
GC = B + V(0, -40, 0)   # whirlpool centre

# ---------------------------------------------------------------- C: the deep
def backdrop():
    m = bpy.data.materials.new('deep'); m.use_nodes = True
    try: m.emission_sampling = 'NONE'
    except Exception: pass
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1.0; mr.inputs['From Max'].default_value = 1.0
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*hexcol('#2f4a8f'), 1); ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[1].color = (*hexcol('#8fd3ea'), 1); ramp.color_ramp.elements[1].position = 0.9
    em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.0
    L.new(tc.outputs['Generated'], sep.inputs[0])
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
    L.new(sep.outputs['Z'], mr.inputs['Value']); L.new(mr.outputs['Result'], ramp.inputs[0]); L.new(ramp.outputs[0], em.inputs[0])
    L.new(em.outputs[0], out.inputs[0])
    o = prim('sphere', tuple(C), (420, 420, 420), mat=m, outline=False, seg=48)
    for p in o.data.polygons: p.use_smooth = True
    o.visible_shadow = False
    return o
DEEP = backdrop()
RAY_M = bpy.data.materials.new('ray'); RAY_M.use_nodes = True
_n = RAY_M.node_tree.nodes; _l = RAY_M.node_tree.links; _n.clear()
_o = _n.new('ShaderNodeOutputMaterial'); _t = _n.new('ShaderNodeBsdfTransparent'); _e = _n.new('ShaderNodeEmission'); _e.inputs[0].default_value = (1, 1, 1, 1); _e.inputs[1].default_value = 1.0
_m = _n.new('ShaderNodeMixShader'); _m.inputs[0].default_value = 0.05; _l.new(_t.outputs[0], _m.inputs[1]); _l.new(_e.outputs[0], _m.inputs[2]); _l.new(_m.outputs[0], _o.inputs[0])
RAYS = []
for i in range(6):
    r = prim('cube', tuple(C + V(-60 + i * 26, 30 + (i % 3) * 14, 60)), (1.6 + i % 2 * 1.2, 1.0, 90), rot=(math.radians(10), math.radians(-18 + i * 3), 0), mat=RAY_M, outline=False)
    r.visible_shadow = False; RAYS.append(r)
MOTES = [prim('sphere', (0, 0, 0), (0.06, 0.06, 0.06), mat=toon('mote', '#e6f7ff', amb=1.1), outline=False, seg=8) for _ in range(70)]
import random
RND = random.Random(7)
MOTE_P = [V(RND.uniform(-25, 25), RND.uniform(-30, 12), RND.uniform(-10, 10)) for _ in MOTES]
# diver for scale
DIV = empty('diver')
SUIT = toon('suit', '#ffd98a'); TANK = toon('tank', '#b9b3dc')
for o in (prim('sphere', (0, 0, 0), (0.55, 0.21, 0.19), mat=SUIT, w=0.02),
          prim('sphere', (0.66, 0, 0.04), (0.17, 0.17, 0.17), mat=DOME, w=0.02),
          prim('cyl', (0.05, 0, 0.24), (0.11, 0.11, 0.33), rot=(0, math.radians(90), 0), mat=TANK, w=0.02)):
    o.parent = DIV
DIV_LEGS = []
for side in (-1, 1):
    piv = empty('leg', (-0.45, side * 0.1, 0), DIV)
    prim('cyl', (-0.38, 0, 0), (0.075, 0.075, 0.38), rot=(0, math.radians(90), 0), mat=SUIT, w=0.018).parent = piv
    prim('cube', (-0.88, 0, 0), (0.17, 0.09, 0.02), mat=toon('fin', '#7f9be0'), w=0.015).parent = piv
    DIV_LEGS.append(piv)
    prim('cyl', (0.4, side * 0.2, 0), (0.06, 0.06, 0.25), rot=(math.radians(90), 0, math.radians(20) * side), mat=SUIT, w=0.018).parent = DIV
DIV_OBJS = [DIV] + [o for o in bpy.data.objects if o.parent == DIV or (o.parent and o.parent.parent == DIV)]
# sperm whale
SPW = empty('spermwhale')
SPW_M = toon('sperm', '#a39dca')
sb = lathe('spw_body', [(-8, 0), (-7.6, 0.5), (-5, 1.5), (-1, 2.3), (2, 2.6), (5.5, 2.65), (7.6, 2.6), (8.2, 2.2), (8.45, 1.2), (8.5, 0)], SPW_M, w=0.06, n=24)
sb.scale = (1, 0.9, 1.12); sb.parent = SPW
for side in (-1, 1):
    fl = prim('sphere', (-8.4, side * 1.6, 0), (1.3, 1.9, 0.14), rot=(0, 0, side * math.radians(-20)), mat=SPW_M, w=0.04); fl.parent = SPW
    pf = prim('sphere', (3.2, side * 2.4, -1.2), (0.9, 0.35, 0.12), rot=(math.radians(-30) * side, 0, 0), mat=SPW_M, w=0.03); pf.parent = SPW
    ey = prim('sphere', (4.6, side * 2.28, -0.4), (0.12, 0.05, 0.1), mat=EYE_P, outline=False); ey.parent = SPW
SPW_JAW = empty('jaw', (5.2, 0, -1.6), SPW)
jw = prim('cyl', (1.4, 0, 0), (0.25, 0.25, 1.5), rot=(0, math.radians(90), 0), mat=toon('spermjaw', '#e8e4f7'), w=0.03, top=0.5); jw.parent = SPW_JAW
SPW_OBJS = [SPW, SPW_JAW] + [o for o in bpy.data.objects if o.parent in (SPW, SPW_JAW)]
INK = [prim('sphere', (0, 0, 0), (1, 1, 1), mat=toon('ink', '#5d4f86', amb=1.0), w=0.03, seg=16) for _ in range(14)]

# ---------------------------------------------------------------- 120 blue whales
BW_M = toon('bluewhale', '#8fb3e8')
bw0 = lathe('bw', [(-13.5, 0), (-12.8, 0.35), (-8, 1.3), (-2, 2.1), (4, 2.3), (9, 2.0), (12.5, 1.2), (13.5, 0)], BW_M, w=0.1, n=18)
bw0.scale = (1, 1, 0.8)
bwf = prim('sphere', (-14, 0, 0), (1.4, 3.2, 0.14), mat=BW_M, w=0.08, seg=20)
WHALES = []
for i in range(120):
    root = empty('bw%d' % i)
    for src in (bw0, bwf):
        o = bpy.data.objects.new('bwp', src.data); link(o); o.location = src.location; o.scale = src.scale
        line_shared(o, src.modifiers[0].thickness); o.parent = root
    WHALES.append(root)
for o in (bw0, bwf): o.hide_render = True
WHALE_OBJS = WHALES + [o for o in bpy.data.objects if o.parent in WHALES]

# ---------------------------------------------------------------- camera
cam = camera(28)
def SQC_pos(t):
    if t < 40:
        return C + V(-4 + 0.7 * (t - W2), 0, 0)
    x = 0.7 * (t - W4)
    if t > 63.3:
        u = t - 63.3
        x += 9.0 * min(u, 1.2) + (36.0 * (1 - math.exp(-0.25 * (u - 1.2))) if u > 1.2 else 0.0)
    return C + V(-6 + x, 0, 0)
CK = [
    (0.0, V(78, -110, 3.0), V(36, -26, 30), 22, 'w'),
    (3.6, V(66, -120, 6), V(32, -24, 34), 22, 'w'),
    (W1 - 0.01, V(56, -132, 9), V(28, -24, 36), 22, 'w'),
    (W1 + 0.01, B + V(-58, -122, 13), B + V(-2, -8, 3), 28, 'w'),
    (12.9, B + V(-34, -108, 17), B + V(0, -6, 3), 28, 'w'),
    (W2 - 0.01, B + V(-18, -96, 30), B + V(0, -38, 0), 28, 'w'),
    (W2 + 0.01, V(-5, -13, 2.5), V(-2.5, 0, 0), 28, 'q'),
    (20.7, V(-4, -12, 2), V(-2.5, 0, 0), 28, 'q'),
    (24.8, V(-4.5, -18, 2), V(-4.5, 0, 0), 28, 'q'),
    (25.7, V(-1.4, -5.6, 0.8), V(-0.12, -0.3, 0.05), 30, 'q'),
    (W3 - 0.01, V(-0.7, -3.4, 0.45), V(-0.12, -0.3, 0.05), 30, 'q'),
    (W3 + 0.01, V(218, -52, 5), V(182, 0, 22), 22, 'w'),
    (31.8, V(262, -118, 30), V(95, 0, 24), 24, 'w'),
    (35.9, V(205, -195, 42), V(-20, 0, 20), 24, 'w'),
    (36.5, V(196, -40, 3.2), V(120, -28, 0.5), 24, 'w'),
    (38.7, V(28, -24, 330), V(26, -24, 0), 24, 'w'),
    (39.9, V(28, -24, 336), V(26, -24, 0), 24, 'w'),
    (42.7, V(176, -40, 58), V(174.5, -40, 0), 26, 'w'),
    (44.8, V(112, -46, 230), V(110.5, -46, 0), 24, 'w'),
    (46.4, V(60, -60, 330), V(58.5, -60, 0), 24, 'w'),
    (48.4, V(290, -420, 130), V(30, -40, 10), 26, 'w'),
    (51.2, V(240, -470, 150), V(10, -40, 10), 26, 'w'),
    (52.0, V(260, -480, 155), V(60, -60, 5), 26, 'w'),
    (55.9, V(330, -470, 170), V(0, -150, 0), 24, 'w'),
    (57.6, V(240, -380, 90), V(10, -20, 20), 24, 'w'),
    (W4 - 0.01, V(60, -260, 22), V(0, 0, 34), 24, 'w'),
    (W4 + 0.01, V(-15, -27, 3), V(-4, 0, 0), 28, 'q'),
    (63.2, V(-11, -24, 2), V(-2, 0, 0), 28, 'q'),
    (66.0, V(-9, -24, 2.5), V(1, 0, 0), 28, 'q'),
    (TOTAL + 0.2, V(-7, -21, 3), V(2, 0, 0), 28, 'q'),
]
def to_w(p, space, t):
    if space == 'q': return SQC_pos(t) + p
    return p
def cam_at(t):
    for i in range(len(CK) - 1):
        a, b = CK[i], CK[i + 1]
        if a[0] <= t <= b[0]:
            k = ss(a[0], b[0], t)
            pa, pb = to_w(a[1], a[4], t), to_w(b[1], b[4], t)
            ta, tb = to_w(a[2], a[4], t), to_w(b[2], b[4], t)
            return lerp(pa, pb, k), lerp(ta, tb, k), a[3] + (b[3] - a[3]) * k
    a = CK[-1]; return to_w(a[1], a[4], t), to_w(a[2], a[4], t), a[3]

def white_k(t):
    return max([max(0.0, 1 - abs(t - w) / 0.32) ** 2 for w in (W1, W2, W3, W4)])

# ---------------------------------------------------------------- per-frame
LINE_X0 = HL - MANTLE_L   # head of the bow-most squid
def line_pos(i):
    return V(LINE_X0 - 13.1 * i, -40.0, 0.62)

def frame(f):
    t = f / FPS
    place = 'A' if (t < W1 or W3 <= t < W4) else ('B' if t < W2 else 'C')
    inA, inB, inC = place == 'A', place == 'B', place == 'C'
    hide(SHIP_OBJS, not inA)
    hide(GAL_OBJS + ISL_OBJS + [b.obj for b in BARMS] + [w.obj for w in SWIRL], not inB)
    hide([DEEP] + RAYS + MOTES + SQC['objs'] + SPW_OBJS + INK + DIV_OBJS, not inC)
    hide([SEA, FAR], inC)
    s.view_settings.exposure = 7.0 * white_k(t)
    cp, ct, lens = cam_at(t)
    look(cam, cp, ct); cam.data.lens = lens
    if not inC:
        fwd = (ct - cp); fwd.z = 0
        fwd = fwd.normalized() if fwd.length > 1e-6 else V(0, 1, 0)
        c = cp + fwd * min(320, max(60, 1.2 * cp.z + 120))
        sea_update(c.x, c.y, t)
    # ship roll (hook and the wrap)
    roll = 1.2 * math.sin(1.1 * t) * (1 - ss(5, 7, t)) if t < W1 else 0.0
    if 56.6 <= t < W4: roll = -7.5 * ss(57.2, 59.6, t) + 0.8 * math.sin(2.4 * t)
    SHIP.rotation_euler = (math.radians(roll), 0, 0)
    SHIP.location = (0, 0, 0.25 * math.sin(0.6 * t))
    # ---- hook tentacles
    hook_on = t < W1
    for i, tb in enumerate(HOOKT):
        tb.obj.hide_render = not hook_on
        if not hook_on: continue
        x0 = [58, 30, 2][i]; rise = ss(-1.2 + 0.45 * i, 2.8 + 0.45 * i, t)
        p0 = V(x0, -66 + 6 * i, -14)
        L = 36 + 54 * rise
        d0 = V(0.08 * (i - 1), 0.12, 1).normalized()
        bend = lambda u, i=i, rise=rise: (1.2 + 2.8 * rise) * (0.8 * math.sin(1.7 * t + i * 1.3 - 4.0 * u) + 2.0 * u * u) * (1 if i != 1 else -0.8)
        pts = spine(p0, d0, V(1, 0, 0) if i != 1 else V(-1, 0, 0), L, 40, bend)
        rad = [3.6 * (1 - 0.86 * k / 40) + 0.25 for k in range(41)]
        tb.set(ship_clear(pts, rad, Matrix.LocRotScale(SHIP.location, SHIP.rotation_euler, (1, 1, 1))), rad)
    # ---- splashes: hook (around the tentacles at the water), then at the 28 squid pops
    for j, sp in enumerate(SPL):
        sp.hide_render = True
    if hook_on:
        for j, sp in enumerate(SPL[:30]):
            i = j % 3; ph = ((t * 0.9 + j * 0.137) % 1.0)
            a = j * 2.39
            x0 = [58, 30, 2][i]
            sp.location = V(x0 + 6 * math.cos(a) * (0.5 + ph), -66 + 6 * i + 6 * math.sin(a) * (0.5 + ph), 14 * ph - 18 * ph * ph)
            r = 1.6 * (1 - ph) + 0.4; sp.scale = (r, r, r); sp.hide_render = sp.location.z < -0.5
    # ---- B: galleon, island, arms, whirlpool
    if inB:
        tb_ = t - W1
        k2 = ss(13.2, 17.4, t)
        ang = -math.pi / 2 + 3.4 * k2 * k2
        rad = 34 * (1 - 0.92 * k2) if t >= 13.2 else 34
        if t < 13.2:
            gp = GC + V(-30 + 2.2 * tb_, -34 + 0.0, 0)
            yaw = 0.0
        else:
            gp0 = GC + V(-30 + 2.2 * (13.2 - W1), -34, 0)
            gp = lerp(gp0, GC + V(rad * math.cos(ang), rad * math.sin(ang), 0), ss(13.2, 13.9, t))
            yaw = ang + math.pi / 2
        GAL.location = gp + V(0, 0, wave(gp.x, gp.y, t) * 0.6 - 9 * ss(15.6, 17.5, t))
        GAL.rotation_euler = (math.radians(3 * math.sin(1.4 * t) + 24 * ss(14.8, 17.0, t)), math.radians(2 * math.sin(1.1 * t)), yaw)
        eo = ss(11.4, 12.3, t); blink = 1.0 if not (12.9 < t < 13.05) else 0.1
        ISL_EYE.scale = (eo, eo, eo)
        ISL_LID.scale = (4.4, 2.4, 3.6 * (1 - 0.92 * eo * blink) + 0.0)
        ISL_LID.location = (0, 0, 0.3 + 2.6 * eo * blink)
        for i, tb in enumerate(BARMS):
            a = math.pi * (0.06 + 0.88 * i / 5)
            base = GC + V(40 * math.cos(a), 34 * math.sin(a), -6)
            rise = ss(13.3 + 0.2 * i, 14.6 + 0.2 * i, t)
            tb.obj.hide_render = rise <= 0.001
            L = 6 + 56 * rise
            idle = spine(base, V(0, 0, 1), V(math.sin(a), -math.cos(a), 0), L, 30, lambda u, i=i: 0.6 * math.sin(2 * t + i - 3 * u) + 1.2 * u * u)
            k = ss(14.3 + 0.2 * i, 15.7 + 0.2 * i, t)
            gyaw = GAL.rotation_euler.z; ly = V(-math.sin(gyaw), math.cos(gyaw), 0); lx = V(math.cos(gyaw), math.sin(gyaw), 0)
            side = 1.0 if (base - GAL.location).dot(ly) > 0 else -1.0
            tgt = GAL.location + lx * (-8 + 3.2 * i) + ly * side * 5.0 + V(0, 0, 1.6)
            ctrl = lerp(base, tgt, 0.5) + V(0, 0, 34)
            pts = []
            for j in range(31):
                u = j / 30
                bz = (1 - u) ** 2 * base + 2 * (1 - u) * u * ctrl + u * u * tgt
                pts.append(lerp(idle[j], bz, k))
            tb.set(pts, [2.6 * (1 - 0.85 * j / 30) + 0.2 for j in range(31)])
        sw = ss(13.4, 15.0, t)
        for i, tb in enumerate(SWIRL):
            tb.obj.hide_render = sw <= 0.001
            r0 = 10 + 7 * i
            a0 = -3.0 * t * (1.6 - 0.1 * i) + i * 1.7
            pts = [GC + V(r0 * (1 - 0.18 * u) * math.cos(a0 + 2.2 * u), r0 * (1 - 0.18 * u) * math.sin(a0 + 2.2 * u), 0.55 + 0.2 * math.sin(u * 6 + t)) for u in [k / 40 for k in range(41)]]
            tb.set(pts, [0.9 * sw * math.sin(math.pi * k / 40) + 0.05 for k in range(41)])
    # ---- C: real squid, diver, sperm whale
    if inC:
        sp = SQC_pos(t)
        SQC['root'].location = sp
        SQC['root'].rotation_euler = (math.radians(4 * math.sin(1.3 * t)), math.radians(3 * math.sin(0.9 * t)), 0)
        jet = ss(63.2, 63.6, t) * (1 - ss(64.6, 66, t)) if t > 40 else 0
        squid_pose(SQC, t, swim=1.0 + 1.5 * jet, spread=0.22 - 0.15 * jet, curl=1.0 - 0.6 * jet, tent_curl=0.6 - 0.4 * jet)
        for o, p in zip(MOTES, MOTE_P):
            q = p + V(-0.3 * t, 0, 0.12 * t)
            q = V(((q.x + 25) % 50) - 25, q.y, ((q.z + 10) % 20) - 10)
            o.location = sp + q
        DIV.hide_render = not (t < 25.3)
        for o in DIV_OBJS: o.hide_render = not (t < 25.3)
        if t < 40:
            DIV.location = sp + V(-1.0 + 0.3 * math.sin(0.7 * t), -2.6, -1.2 + 0.2 * math.sin(1.1 * t))
            DIV.rotation_euler = (0, math.radians(8), 0)
            for k, piv in enumerate(DIV_LEGS):
                piv.rotation_euler = (0, math.radians(18 * math.sin(5 * t + k * math.pi)), 0)
        whale_on = t > 40
        for o in SPW_OBJS: o.hide_render = not whale_on
        if whale_on:
            wx = -46 + 7.4 * (t - W4) + 2.2 * max(0, t - 63.6)
            SPW.location = C + V(-6 - 23 + 5.7 * (t - W4) - 0.6 * max(0, t - 63.3), 6.5, -5.2 - 3.0 * ss(62.5, 65.0, t) + 0.4 * math.sin(0.8 * t))
            SPW.rotation_euler = (math.radians(2 * math.sin(1.2 * t)), math.radians(-3 + 4 * math.sin(1.6 * t)), math.radians(4 * math.sin(1.6 * t)))
            SPW_JAW.rotation_euler = (0, math.radians(-26 * ss(61.6, 62.8, t) * (1 - ss(66, 67, t))), 0)
        for j, ik in enumerate(INK):
            age = t - 63.35 - j * 0.04
            ik.hide_render = not (age > 0 and t > 40)
            if age > 0:
                r = 0.4 + 2.6 * (1 - math.exp(-age * 1.5))
                ik.location = C + V(-6 + 0.7 * (63.35 - W4) - 0.8 * j - 1.5 * age, 0.6 * math.sin(j * 2.1), 0.5 * math.cos(j * 1.7) + 0.2 * age)
                ik.scale = (r, r * 0.9, r * 0.85)
    # ---- A: the 28 squid, the growing kraken, the whales, the wrap
    line_on = inA and 36.4 <= t < W4
    for i, sq in enumerate(LINE):
        pop = ss(36.6 + 0.075 * i, 36.9 + 0.075 * i, t)
        gone = 1 - ss(40.4 + 0.02 * i, 41.4 + 0.02 * i, t) if i else 1.0
        show = line_on and pop > 0.001 and gone > 0.001
        for o in sq['objs']: o.hide_render = not show
        if not show: continue
        if i == 0:
            gx = 1 + 27 * ss(43.3, 44.9, t); gy = 2 + 26 * ss(45.0, 46.5, t); gz = 2 + 26 * ss(46.7, 48.2, t)
            sc = V(gx, gy, gz) * pop
            pos = V(HL - MANTLE_L * gx, -38.5 - 0.75 * gy, 0.12 * gz + 0.5 + 0.3 * math.sin(0.9 * t))
            sq['root'].location = pos; sq['root'].scale = sc
            sq['root'].rotation_euler = (math.radians(2 * math.sin(0.8 * t)), 0, 0)
        else:
            p = line_pos(i); s_ = pop * gone
            sq['root'].location = p + V(0, 0, 0.1 * math.sin(1.3 * t + i) - 1.2 * (1 - gone))
            sq['root'].scale = (s_, 2 * s_, 2 * s_)
    for i, fp in enumerate(FOAMP):
        pop = ss(36.6 + 0.075 * i, 36.9 + 0.075 * i, t)
        gone = 1 - ss(40.4 + 0.02 * i, 41.4 + 0.02 * i, t) if i else 1 - ss(42.9, 43.6, t)
        fp.hide_render = not (line_on and pop * gone > 0.001)
        if not fp.hide_render:
            fp.location = line_pos(i) + V(-3.0, 0, -0.2); fp.scale = (6.0 * pop * gone, 1.9 * pop * gone, 0.25)
    if line_on:
        squid_pose(LINE[0], t, swim=0.6, spread=0.35, curl=0.6, tent_curl=0.35)
    # wrap tubes replace the kraken's own arms from 56.4
    wrap_on = inA and 56.4 <= t < W4
    kr = LINE[0]
    if wrap_on:
        for tb in kr['arms'] + kr['tents']: tb.obj.hide_render = True
    for tb in KW_ARMS + KW_TENT: tb.obj.hide_render = not wrap_on
    if wrap_on:
        Mk = kr['root'].matrix_world if False else Matrix.LocRotScale(kr['root'].location, kr['root'].rotation_euler, kr['root'].scale)
        Ms = Matrix.LocRotScale(SHIP.location, SHIP.rotation_euler, (1, 1, 1))
        for i, tb in enumerate(KW_ARMS):
            p0l, r = arm_base(i)
            base = Mk @ p0l
            hx = 100 - 17 * i
            hz = 6 + 10 * (i % 3)
            target = Ms @ V(hx, -29.6, hz)
            k = ss(56.7 + 0.12 * i, 58.4 + 0.12 * i, t)
            ctrl = lerp(base, target, 0.5) + V(0, -18, 22)
            n = 31; pts = []
            idle = spine(base, (Mk.to_3x3() @ V(-1, 0, 0) + r * 0.3).normalized(), V(0, 0, 1), 84, 30, lambda u: 0.3 * math.sin(1.4 * t + i - 2 * u))
            for j in range(n):
                u = j / (n - 1)
                bz = (1 - u) ** 2 * base + 2 * (1 - u) * u * ctrl + u * u * target
                pts.append(lerp(idle[j], bz, k))
            rad = [2.4 * (1 - 0.8 * j / 30) + 0.4 for j in range(n)]
            tb.set(ship_clear(pts, rad, Ms), rad)
        for i, tb in enumerate(KW_TENT):
            base = Mk @ V(-0.4, (-1 if i == 0 else 1) * 0.08, -0.05)
            xw = 12 - 46 * i
            path = [base, Ms @ V(xw, -46, 18), Ms @ V(xw, -31, TOPZ + 4.6), Ms @ V(xw, 0, TOPZ + 4.8), Ms @ V(xw, 31, TOPZ + 4.6), Ms @ V(xw, 31.5, 14), Ms @ V(xw, 30, -4)]
            seg = []
            for a_, b_ in zip(path[:-1], path[1:]):
                for j in range(10): seg.append(lerp(a_, b_, j / 10))
            seg.append(path[-1])
            k = ss(56.9 + 0.3 * i, 59.3 + 0.3 * i, t)
            m = len(seg); npt = 61
            reach = max(2, int(k * (m - 1)))
            pts = []
            for j in range(npt):
                u = j / (npt - 1) * reach
                a_ = int(u); b_ = min(m - 1, a_ + 1)
                pts.append(lerp(seg[a_], seg[b_], u - a_))
            rad = [1.7 if j < 50 else 1.7 + 1.6 * math.sin(math.pi * (j - 50) / 11) for j in range(npt)]
            tb.set(ship_clear(pts, rad, Ms), rad)
    # whales
    wh = inA and 51.5 <= t < 57.6
    for i, w in enumerate(WHALES):
        r_, c_ = divmod(i, 12)
        pop = ss(51.9 + 0.022 * i, 52.25 + 0.022 * i, t) * (1 - ss(56.4 + 0.005 * i, 57.3 + 0.005 * i, t))
        on = wh and pop > 0.001
        w.hide_render = not on
        for o in w.children: o.hide_render = not on
        if on:
            w.location = V(-170 + 33 * c_, -100 - 15 * r_, 0.4 + 0.4 * math.sin(1.2 * t + i) - 3 * (1 - pop))
            w.scale = (pop, pop, pop)
            w.rotation_euler = (math.radians(3 * math.sin(t + i)), 0, math.radians(2 * math.sin(0.7 * t + i)))

frames = ONLY if ONLY else range(F0, F1)
for f in frames:
    frame(f)
    s.frame_current = f
    s.render.filepath = os.path.join(out, 'f_%05d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('frame', f, flush=True)
