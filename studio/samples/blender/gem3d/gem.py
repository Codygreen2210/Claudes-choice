# The Santa prank in space (Gemini 6, December 16, 1965). Pastel cel-shaded Short, one continuous shot.
#   python3 gem.py OUTDIR F0 F1 [--scale S] [--samples N] [--only f1,f2,...] [--check]
# Space: the capsule sits at the origin, nose toward +x, hatches up (+z); Earth is a ball below it. Schirra (left seat) is at +y, Stafford at -y.
# Houston: mission control at H. The camera goes window -> Stafford -> (clouds) Houston -> into the loudspeaker -> out of the harmonica ->
# space and the sleigh -> (clouds) Houston -> (clouds) space, and ends on frame one's shot, so it loops.
import sys, os, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pastel_toon')); sys.path.insert(0, HERE)
from folk import *
import kit, folk

out = sys.argv[1]; F0 = int(sys.argv[2]); F1 = int(sys.argv[3])
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
SC = arg('--scale', 1.0); CHECK = '--check' in sys.argv
ONLY = [int(x) for x in arg('--only', '').split(',') if x]
# folk.py makes its materials at import; a factory reset would drop them, so set the scene up by hand
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s = bpy.context.scene; s.render.engine = 'CYCLES'; c_ = s.cycles
c_.device = 'CPU'; c_.samples = arg('--samples', 12); c_.use_denoising = True; c_.max_bounces = 8; c_.diffuse_bounces = c_.glossy_bounces = c_.transmission_bounces = 0
c_.transparent_max_bounces = 10; c_.filter_width = 1.0; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.render.fps = 30
s.render.resolution_x = int(1080 * SC); s.render.resolution_y = int(1920 * SC)
FPS = 30
TM = json.load(open(os.path.join(HERE, 'times.json'))); TOTAL = TM['total']; VO = TM['voice']
rnd = random.Random(7)
D2R = math.radians
H = V(0, 5000, 0)
BEAT = 60 / 180.0; MUS = VO[4][1] + 0.13                                   # Jingle Bells: 180 bpm, first note here
NOTES = [(0, 1), (1, 1), (2, 2), (4, 1), (5, 1), (6, 2), (8, 1), (9, 1), (10, 1), (11, 1), (12, 4)]   # (beat, length)
WA = VO[2][0] + 2.05                                                          # clouds: space -> Houston
KB = MUS + 4 * BEAT                                                             # black: loudspeaker -> harmonica
WB = VO[7][0] - 0.12; WC = VO[8][0] - 0.12                                       # clouds: space -> Houston, Houston -> space
in_space = lambda t: t < WA or KB <= t < WB or t >= WC

sky('#28306f', '#3b4690')
SUN = sun((D2R(38), D2R(12), D2R(35)), 3.0)

def simple(name, nodes):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); nodes(nt.nodes, nt.links); return m
def see_through(name, hexc, k, strength=1.0, back_only=False):
    def f(N, L):
        o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission')
        e.inputs[0].default_value = (*hexcol(hexc), 1); e.inputs[1].default_value = strength
        mx = N.new('ShaderNodeMixShader'); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
        if back_only:
            g = N.new('ShaderNodeNewGeometry'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k
            L.new(g.outputs['Backfacing'], mu.inputs[0]); L.new(mu.outputs[0], mx.inputs[0])
        else: mx.inputs[0].default_value = k
    return simple(name, f)
def noshadow(o):
    o.visible_shadow = False; return o

# ---------------------------------------------------------------- space: stars, Earth, Moon
SP = []                                                                                # everything that only shows in space
def S(o): SP.append(o); return o
def stars_m(N, L):
    o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); im = N.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(os.path.join(HERE, '..', 'atlas', 'stars_bg.png')); im.projection = 'SPHERE'
    e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = 0.8; L.new(tc.outputs['Object'], im.inputs['Vector']); L.new(im.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
SG = [toon('starglow%d' % i, c, amb=1.0, glow=g) for i, (c, g) in enumerate((('#fff6d0', 1.0), ('#ffffff', 0.7), ('#cfe0ff', 0.5), ('#ffd9e4', 0.3)))]
_smesh = {}
for i in range(620):                                                                 # round stars at a few sizes (the old star picture smeared near the top of the sky)
    a, z = rnd.uniform(0, 6.283), rnd.uniform(-0.35, 1.0); q = math.sqrt(1 - z * z); r = rnd.choice((0.7, 0.7, 0.9, 1.1, 1.5, 2.1)); k = i % 4
    if k not in _smesh: o = prim('sphere', (0, 0, 0), (1, 1, 1), mat=SG[k], outline=False, seg=12, coarse=True); _smesh[k] = o.data
    else: o = bpy.data.objects.new('star', _smesh[k]); link(o)
    o.location = (900 * q * math.cos(a), 900 * q * math.sin(a), 900 * z); o.scale = (r,) * 3; S(noshadow(o))
ER = 300.0; EC = V(0, 0, -ER - 34)
def earth_m(N, L):
    """Ocean, land and clouds cut out of noise with hard edges, lit like the toon materials."""
    o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    def mask(scale, detail, thr, stretch=(1, 1, 1), off=0.0):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; mp.inputs['Location'].default_value = (off, off * 0.7, off * 1.3)
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = 0.5
        g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = thr
        L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], n.inputs['Vector']); L.new(n.outputs[0], g.inputs[0]); return g.outputs[0]
    def mix(fac, a, b):
        m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(fac, m.inputs[0])
        for k, x in ((6, a), (7, b)):
            if isinstance(x, str): m.inputs[k].default_value = (*hexcol(x), 1)
            else: L.new(x, m.inputs[k])
        return m.outputs[2]
    c = mix(mask(3.2, 4, 0.53), '#6fb3ee', '#9fdca0')
    c = mix(mask(3.2, 4, 0.60), c, '#f0dba6')
    c = mix(mask(7.5, 5, 0.565, (1, 1.7, 1), 4.0), c, '#ffffff')
    sh = tuple(0.8 * (0.55 + 0.45 * x) for x in kit.SHADOW_TINT)
    a = N.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = sh; L.new(c, a.inputs[0])
    b = N.new('ShaderNodeVectorMath'); b.operation = 'MULTIPLY'; b.inputs[1].default_value = tuple(max(0, 1 - x) for x in sh); L.new(c, b.inputs[0])
    e = N.new('ShaderNodeEmission'); L.new(a.outputs[0], e.inputs[0]); t = N.new('ShaderNodeBsdfToon'); t.inputs['Size'].default_value = 0.8; t.inputs['Smooth'].default_value = 0.0; L.new(b.outputs[0], t.inputs['Color'])
    ad = N.new('ShaderNodeAddShader'); L.new(e.outputs[0], ad.inputs[0]); L.new(t.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0])
EARTH = S(prim('sphere', EC, (ER,) * 3, mat=simple('earth', earth_m), outline=False, seg=160))
for k, (dr, a) in enumerate(((3.0, 0.42), (7.0, 0.22), (13.0, 0.12))):
    S(noshadow(prim('sphere', EC, (ER + dr,) * 3, mat=see_through('air%d' % k, '#a9dcff', a, 1.0, back_only=True), outline=False, seg=160)))
MOON = S(noshadow(prim('sphere', (0, 0, 0), (92,) * 3, mat=toon('moon', '#fdf4d2', amb=0.93), outline=False, seg=64)))
MOONP = V(-560, 330, 100); MOON.location = MOONP
for (a, b, r) in ((0.2, 0.3, 11), (-0.35, 0.1, 8), (0.05, -0.35, 13), (0.42, -0.12, 7), (-0.15, 0.48, 6), (-0.4, -0.35, 9)):
    d = (V(0, 0, 0) - MOONP).normalized(); u = d.cross(V(0, 0, 1)).normalized(); w = u.cross(d)
    n = (d * math.sqrt(1 - a * a - b * b) + u * a + w * b).normalized()
    S(noshadow(prim('cyl', MOONP + n * 91.5, (r * 1.48, r * 1.48, 1.4), rot=n.to_track_quat('Z', 'Y').to_euler(), mat=toon('crater', '#e9dcb4', amb=0.95), outline=False, seg=28)))

# ---------------------------------------------------------------- the capsule
K0, K1 = 1.35, 0.3125                                                                   # cabin cone: r(x) = K0 - K1 x
hr = lambda x: K0 - K1 * x
def solid_diff(a, cutters):
    for c in cutters:
        m = a.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg)); a.modifiers.clear(); a.data = me
    for c in cutters: bpy.data.objects.remove(c)
    return a
WINX = 0.50; WPHI = D2R(61)
def win_pt(sd, a, b, lift=0.0):
    """Point on the hull at the window: a along the cone toward the nose, b round it (metres), sd -1 = Stafford's side."""
    x = WINX + a * math.cos(math.atan(K1)); r = hr(x) + lift; ph = WPHI + b / hr(WINX)
    return V(x, sd * r * math.cos(ph), r * math.sin(ph))
def win_outline(g=0.0, n=40):
    """A half moon: flat edge toward the nose, round toward the back."""
    ps = []
    for k in range(n):
        th = 2 * math.pi * k / n; c, s_ = math.cos(th), math.sin(th)
        a = (0.35 + g) * (abs(c) ** (0.45 if c > 0 else 1.0)) * (1 if c > 0 else -1) * (0.62 if c > 0 else 1.0); b = (0.36 + g) * (abs(s_) ** 0.8) * (1 if s_ > 0 else -1)
        ps.append((a, b))
    return ps
DARK = toon('module', '#565d8e'); DARK2 = toon('modnose', '#474d7c'); ADP = toon('adapter', '#f7f4fc'); SEAM = toon('seam', '#2f3358', amb=1.0)
hull = lathe('hull', [(-0.8, hr(-0.8)), (1.95, hr(1.95))], DARK, n=128, w=0.0); hull.modifiers.clear(); hull.data.materials.pop()
inner = lathe('inner', [(-0.86, hr(-0.8) - 0.07), (1.98, hr(1.98) - 0.05)], DARK, n=128, w=0.0); inner.modifiers.clear(); inner.data.materials.pop()
cuts = [inner]
for sd in (-1, 1):
    ps = win_outline(); n = len(ps)
    lo = [win_pt(sd, a, b, -0.3) for a, b in ps]; hi = [win_pt(sd, a, b, 0.3) for a, b in ps]
    c = mesh_obj('cut', [tuple(p) for p in lo + hi], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], outline=False); fix_normals(c); cuts.append(c)
solid_diff(hull, cuts)
_bm = bmesh.new(); _bm.from_mesh(hull.data)                                              # the cut leaves the cutter's floor behind inside the tube: drop it
bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if math.hypot(v.co.y, v.co.z) < hr(v.co.x) - 0.12], context='VERTS'); _bm.to_mesh(hull.data); _bm.free(); line(hull, 0.022)
FRONT = [hull]                                                                        # hidden while the camera is inside
def F(o): FRONT.append(o); return o
def ringx(x, r, w, mat, name='ring'):
    t = Tube(name, 72, mat, w=0.0, nring=8, outline=False); t.set([V(x, r * math.cos(2 * math.pi * k / 72), r * math.sin(2 * math.pi * k / 72)) for k in range(73)], [w] * 73); return t.obj
def loop(pts, w, mat, name='loop'):
    t = Tube(name, len(pts), mat, w=0.0, nring=8, outline=False); t.set(pts + [pts[0]], [w] * (len(pts) + 1)); return t.obj
GLASS = []
for sd in (-1, 1):
    F(loop([win_pt(sd, a, b, 0.004) for a, b in win_outline(0.012)], 0.026, toon('winrim', '#c9cbe6')))
    F(loop([win_pt(sd, a, b, 0.012) for a, b in win_outline(0.045)], 0.008, SEAM))
    ps = win_outline(0.0); g = mesh_obj('glass', [tuple(win_pt(sd, a, b, -0.02)) for a, b in ps], [tuple(range(len(ps)))], see_through('glass', '#bfe3ff', 0.13), outline=False); GLASS.append(noshadow(g))
    for off in (-0.09, 0.0):                                                             # two glare streaks
        q = [(-0.16 + off, -0.12), (-0.10 + off, -0.16), (0.10 + off, 0.13), (0.05 + off, 0.17)]
        GLASS.append(noshadow(mesh_obj('glare', [tuple(win_pt(sd, a, b, -0.012)) for a, b in q], [(0, 1, 2, 3)], see_through('glare', '#ffffff', 0.22), outline=False)))
    hp = []                                                                                # the hatch outline
    for a, b in ((0.42, -0.45), (0.42, 0.45), (-0.95, 0.45), (-0.95, -0.45)): hp.append((a, b))
    path = []
    for (a0, b0), (a1, b1) in zip(hp, hp[1:] + hp[:1]): path += [(a0 + (a1 - a0) * k / 12, b0 + (b1 - b0) * k / 12) for k in range(12)]
    F(loop([win_pt(sd, a, b, 0.002) for a, b in path], 0.009, SEAM))
    for a in (-0.7, -0.25):                                                                   # hatch hinges
        F(prim('cube', win_pt(sd, a, -0.5, 0.02), (0.07, 0.03, 0.03), rot=(sd * -(math.pi / 2 - WPHI), 0.3, 0), mat=toon('hinge', '#9aa0cc'), w=0.01))
for x in (-0.55, 1.3): F(ringx(x, hr(x) + 0.001, 0.008, SEAM))
r2 = hr(1.95)
F(lathe('rcs', [(1.94, r2 + 0.0), (1.96, r2 + 0.03), (2.7, r2 + 0.02), (2.72, r2 - 0.05)], DARK2, w=0.02, n=64))
F(lathe('rr', [(2.7, r2 - 0.1), (2.73, r2 - 0.08), (3.5, r2 - 0.13), (3.56, r2 - 0.2)], toon('rrcan', '#8d92bd'), w=0.02, n=56))
for k in range(8):                                                                             # nose thruster ports
    a = 2 * math.pi * k / 8 + 0.2
    F(prim('cyl', (2.3, (r2 + 0.03) * math.cos(a), (r2 + 0.03) * math.sin(a)), (0.05, 0.05, 0.02), rot=V(0, math.cos(a), math.sin(a)).to_track_quat('Z', 'Y').to_euler(), mat=SEAM, outline=False, seg=16))
BACK = [lathe('adapter', [(-0.84, 1.62), (-0.9, 1.66), (-3.1, 2.1), (-3.14, 2.06)], ADP, w=0.026, n=96), ringx(-1.75, 1.83, 0.012, toon('adseam', '#b9b4d8', amb=1.0)), lathe('gold', [(-3.12, 1.98), (-3.2, 1.95), (-3.22, 1.9)], toon('gold', '#f4cf6a'), w=0.02, n=64)]
def flat_text(txt, size, mat, extr=0.004):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = txt; cu.size = size; cu.extrude = extr; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = size * 0.012
    tmp = bpy.data.objects.new('txt', cu); link(tmp); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp)
    o = bpy.data.objects.new('txtm', me); link(o); me.materials.clear(); me.materials.append(mat); return o
def on_adapter(o, x, phi, lift=0.012):
    """Lay a flat x-y thing on the white adapter: its x along the ship (reads from the tail toward the nose or back), its y round the hull."""
    sl = math.atan(0.2); r = 1.66 + 0.2 * (-0.9 - x)
    n = V(math.sin(sl), math.cos(phi) * math.cos(sl), math.sin(phi) * math.cos(sl)); ax = V(-math.cos(sl), math.cos(phi) * math.sin(sl), math.sin(phi) * math.sin(sl))
    if math.cos(phi) < 0: ax = -ax
    y = n.cross(ax); o.matrix_world = Matrix.Translation(V(x, r * math.cos(phi), r * math.sin(phi)) + n * lift) @ Matrix((ax, y, n)).transposed().to_4x4()
    BACK.append(o); return o
for ph in (D2R(35), D2R(145)):
    on_adapter(flat_text('UNITED STATES', 0.27, toon('ink', '#3a4180', amb=1.0)), -1.95, ph)
    fl = empty('flag'); on_adapter(fl, -1.95, ph + (0.24 if math.cos(ph) > 0 else -0.24), 0.02); BACK.remove(fl)
    for k in range(7): b = prim('cube', (0, 0.105 - 0.035 * k, 0), (0.19, 0.0175, 0.003), mat=toon('fr' if k % 2 == 0 else 'fw', '#ee7a7a' if k % 2 == 0 else '#ffffff'), outline=False); b.parent = fl; BACK.append(b)
    b = prim('cube', (-0.1, 0.052, 0.003), (0.085, 0.07, 0.003), mat=toon('fb', '#5c7fd0'), outline=False); b.parent = fl; BACK.append(b)
PUFF = [noshadow(prim('sphere', (0, 0, 0), (0.1,) * 3, mat=see_through('puff', '#ffffff', 0.55), outline=False, seg=16)) for _ in range(8)]

# ---------------------------------------------------------------- the cabin
CAB = []
def C(o): CAB.append(o); return o
WALL = toon('cabwall', '#cfd3ee', amb=0.82)
n = 72; vs = []; xs = (-0.74, -0.4, -0.1, 0.06)
for x in xs:
    for j in range(n): a = 2 * math.pi * j / n; r = hr(x) - 0.12; vs.append((x, r * math.cos(a), r * math.sin(a)))
C(noshadow(mesh_obj('tub', vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)], WALL, outline=False, sm=True)))
C(prim('cyl', (-0.76, 0, 0), (hr(-0.74) - 0.12, hr(-0.74) - 0.12, 0.02), rot=(0, D2R(90), 0), mat=WALL, outline=False, seg=72))
C(loop([V(0.06, (hr(0.06) - 0.12) * math.cos(2 * math.pi * k / 72), (hr(0.06) - 0.12) * math.sin(2 * math.pi * k / 72)) for k in range(72)], 0.012, toon('tubrim', '#8f94c4')))
PAN = toon('panel', '#aab0dc'); PAN2 = toon('panel2', '#8f96cc')
for (y, z, w_, h_) in ((0, 0.93, 0.2, 0.17), (0, 0.42, 0.13, 0.26), (-0.95, 0.05, 0.13, 0.3), (0.95, 0.05, 0.13, 0.3), (-0.62, 1.13, 0.2, 0.08), (0.62, 1.13, 0.2, 0.08)):
    C(prim('cube', (-0.72, y, z), (0.03, w_, h_), mat=PAN, w=0.01))
    for i in range(3):
        for j in range(max(2, int(h_ / 0.05))):
            c = rnd.choice(('#f4cf6a', '#ee7a7a', '#8fe0b0', '#ffffff', '#ffffff'))
            C(prim('cyl', (-0.685, y + (i - 1) * w_ * 0.58, z - h_ * 0.75 + 1.5 * h_ * j / max(1, int(h_ / 0.05) - 1)), (0.013, 0.013, 0.008), rot=(0, D2R(90), 0), mat=toon('btn' + c, c, amb=0.95), w=0.003, seg=12))
for y in (-0.46, 0.46):
    C(prim('cube', (-0.29, y, 0.1), (0.04, 0.25, 0.36), mat=PAN2, w=0.012)); C(prim('cube', (-0.38, y, 0.72), (0.04, 0.2, 0.17), mat=PAN2, w=0.012)); C(prim('cube', (0.08, y, -0.26), (0.36, 0.25, 0.05), mat=PAN2, w=0.012))
C(prim('cube', (0.12, 0, -0.14), (0.34, 0.095, 0.13), mat=PAN, w=0.01))
for i in range(4): C(prim('cyl', (-0.08 + 0.13 * i, 0.04 * (-1) ** i, 0.02), (0.012, 0.012, 0.03), mat=toon('lever%d' % (i % 2), ('#ee7a7a', '#ffffff')[i % 2]), w=0.004, seg=10))
DASH = [C(prim('cube', (0.80, 0, -0.38), (0.04, 0.72, 0.29), mat=toon('dash', '#9aa1d4'), w=0.012)), C(prim('cube', (0.80, 0, -0.075), (0.06, 0.74, 0.02), mat=toon('dashtop', '#6d73ad'), w=0.012))]
for y in (-0.56, -0.28, 0.0, 0.28, 0.56):
    C(prim('cyl', (0.845, y, -0.25), (0.085, 0.085, 0.008), rot=(0, D2R(90), 0), mat=toon('gauge', '#fbf8ff', amb=0.92), w=0.008, seg=28)); C(prim('cube', (0.856, y + 0.018, -0.235), (0.002, 0.006, 0.045), rot=(0.7 * y - 0.4, 0, 0), mat=toon('needle', '#ee5a6a', amb=1.0), outline=False))
    for j in range(3): c = ('#f4cf6a', '#ee7a7a', '#8fe0b0')[j]; C(prim('cyl', (0.845, y - 0.05 + 0.05 * j, -0.40), (0.015, 0.015, 0.008), rot=(0, D2R(90), 0), mat=toon('btn' + c, c, amb=0.95), w=0.003, seg=12))
WALLY = Astronaut('wally', 0.46, '#6b513c'); TOM = Astronaut('tom', -0.46, '#7a6a5c')
for o in WALLY.objs + TOM.objs: CAB.append(o)
WH = Hand('wh', SUIT, 'pinch', side=1); WR = Hand('wr', SUIT, 'flat', side=1); TB = Hand('tb', SUIT, 'fist', side=1); TF = Hand('tf', SUIT, 'flat', side=1); WF = Hand('wf', SUIT, 'flat', side=-1); TL = Hand('tl', SUIT, 'flat', side=-1)
for h in (WH, WR, TB, TL, TF, WF): CAB += h.objs
# the harmonica: a tiny Hohner, 4 cm in life; slot side faces the camera
HARM = empty('harm'); HP = [prim('cube', (0, 0, 0), (0.0085, 0.032, 0.0095), mat=toon('silver', '#cfe0f7'), w=0.003), prim('cube', (0.0083, 0, 0), (0.0008, 0.026, 0.0042), mat=toon('slot', '#17152a', amb=1.0), outline=False)]
for o in HP: o.parent = HARM; CAB.append(o)
# five little bells on a strap under a short handle
BELLS = empty('bells'); BP = []
RED = toon('ribbon', '#e4505f'); GOLD = toon('bellgold', '#f6c945'); 
BP.append(prim('cyl', (0, 0, 0), (0.0125, 0.0125, 0.1), rot=(D2R(90), 0, 0), mat=RED, w=0.004, seg=14))
SW = empty('swing', (0, 0, 0), BELLS)
for sd in (-1, 1): BP.append(prim('cube', (0, sd * 0.092, -0.06), (0.003, 0.007, 0.06), mat=RED, w=0.003))
BP.append(prim('cube', (0, 0, -0.118), (0.004, 0.105, 0.011), mat=RED, w=0.003))
for i in range(5):
    y = -0.084 + 0.042 * i
    BP += [prim('sphere', (0.0, y, -0.148), (0.0205, 0.0205, 0.0205), mat=GOLD, w=0.004, seg=20), prim('cube', (0.0195, y, -0.15), (0.0025, 0.011, 0.0016), mat=toon('slit', '#7a5a1e', amb=1.0), outline=False)]
BP[0].parent = BELLS
for o in BP[1:]: o.parent = SW
CAB += BP
FLOAT = [C(prim('cube', (0.3, 0.0, 0.95), (0.004, 0.06, 0.085), mat=toon('card', '#fff6d8'), w=0.004)), C(prim('cyl', (0.35, 0.05, 0.3), (0.006, 0.006, 0.06), mat=toon('pen', '#6f9fe8'), w=0.003, seg=10))]
for k in range(4):
    b = C(prim('cube', (0.0045, 0, 0.045 - 0.028 * k), (0.001, 0.042, 0.004), mat=toon('cardink', '#8f94c4', amb=1.0), outline=False)); b.parent = FLOAT[0]; b.scale = (0.001 / 0.004, 0.042 / 0.06, 0.004 / 0.085); b.location = (1.1, 0, (0.045 - 0.028 * k) / 0.085)

# ---------------------------------------------------------------- notes, glow
NOTEC = [toon('note%d' % i, c, amb=1.0) for i, c in enumerate(('#ffe07a', '#ff9fb6', '#9fe6c0', '#a9d4ff'))]
class Note:
    def __init__(self, i):
        self.e = empty('note'); m = NOTEC[i % 4]; self.o = [prim('sphere', (0, -0.012, 0), (0.12, 0.42, 0.32), rot=(0.4, 0, 0), mat=m, w=0.06, seg=18), prim('cube', (0, 0.34, 0.75), (0.06, 0.06, 0.78), mat=m, w=0.06), prim('cube', (0, 0.62, 1.32), (0.06, 0.32, 0.12), rot=(-0.5, 0, 0), mat=m, w=0.06)]
        for o in self.o: o.parent = self.e; noshadow(o)
    def set(self, p, sc, face, roll=0.0):
        on = sc > 0.001
        for o in self.o: o.hide_render = not on
        if on: self.e.location = p; self.e.scale = (sc,) * 3; q = (face - p).to_track_quat('X', 'Z'); self.e.rotation_euler = (q @ Quaternion((1, 0, 0), roll)).to_euler()
NOTE = [Note(i) for i in range(16)]
ORB = noshadow(prim('sphere', (0, 0, 0), (1, 1, 1), mat=toon('orb', '#fff2b0', amb=1.0, glow=1.5), outline=False, seg=24))
OH = [noshadow(prim('sphere', (0, 0, 0), (1, 1, 1), mat=see_through('oh%d' % i, '#ffd766', a), outline=False, seg=24)) for i, a in enumerate((0.45, 0.25, 0.14))]
TRAIL = [noshadow(prim('sphere', (0, 0, 0), (1, 1, 1), mat=toon('trail', '#ffdf80', amb=1.0, glow=0.6), outline=False, seg=10)) for _ in range(44)]

# ---------------------------------------------------------------- Santa, the sleigh and eight reindeer (facing +x, about 1 unit = 1 m)
SL = empty('sleigh'); SLO = []
def L_(o, p=None): o.parent = p or SL; SLO.append(o); return o
SR_ = toon('sleighred', '#e4505f'); SG_ = toon('sleighgold', '#f6c945'); FUR = toon('fur', '#ffffff')
prof_ = [(-0.75, 0.25), (0.55, 0.25), (0.85, 0.42), (0.95, 0.75), (0.8, 0.86), (0.6, 0.6), (0.1, 0.54), (-0.35, 0.68), (-0.8, 1.08), (-0.98, 1.05), (-0.92, 0.6)]
for sd in (-1, 1):
    vs = [(x, sd * 0.42, z) for x, z in prof_] + [(x, sd * 0.37, z) for x, z in prof_]; m = len(prof_)
    L_(cmesh('side', vs, [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [(k, (k + 1) % m, (k + 1) % m + m, k + m) for k in range(m)], SR_, w=0.018))
    t = Tube('trim', 5, SG_, w=0.006, nring=8); t.set([V(x, sd * 0.395, z + 0.012) for x, z in prof_[4:10]], [0.026] * 6); L_(t.obj)
    t = Tube('run', 16, SG_, w=0.008, nring=8); t.set([V(-0.95 + 1.9 * k / 11, sd * 0.36, 0.0) for k in range(12)] + [V(1.1, sd * 0.36, 0.05), V(1.22, sd * 0.36, 0.17), V(1.23, sd * 0.36, 0.31), V(1.13, sd * 0.36, 0.38), V(1.04, sd * 0.36, 0.33)], [0.027] * 17); L_(t.obj)
    for x in (-0.55, 0.0, 0.45): L_(prim('cyl', (x, sd * 0.37, 0.135), (0.02, 0.02, 0.13), mat=SG_, w=0.006, seg=10))
L_(prim('cube', (-0.1, 0, 0.29), (0.68, 0.37, 0.04), mat=SR_, w=0.012)); L_(prim('cube', (0.72, 0, 0.55), (0.03, 0.37, 0.2), rot=(0, 0.45, 0), mat=SR_, w=0.012)); L_(prim('cube', (-0.86, 0, 0.72), (0.03, 0.37, 0.36), rot=(0, -0.12, 0), mat=SR_, w=0.012))
L_(prim('cube', (-0.12, 0, 0.49), (0.18, 0.37, 0.16), mat=toon('seat', '#a83a4d'), w=0.012))
L_(prim('sphere', (-0.58, 0, 0.82), (0.24, 0.31, 0.4), mat=toon('sack', '#b98c5e'), w=0.018, seg=28))
for (x, y, z, c, r) in ((-0.55, 0.12, 1.24, '#8fc7e8', 0.09), (-0.6, -0.12, 1.22, '#9fe6b8', 0.1), (-0.66, 0.0, 1.32, '#ffe39f', 0.075)):
    g = L_(prim('cube', (x, y, z), (r, r, r), rot=(0.2, 0.15, y * 3), mat=toon('gift' + c, c), w=0.01)); b = L_(prim('cube', (0, 0, 0), (1.03, 0.2, 1.03), mat=SR_, outline=False)); b.parent = g; b = L_(prim('cube', (0, 0, 0), (0.2, 1.03, 1.04), mat=SR_, outline=False)); b.parent = g
SAN = empty('santa', (-0.08, 0, 0.66), SL)
L_(prim('sphere', (0.02, 0, 0.25), (0.25, 0.27, 0.27), mat=SR_, w=0.014, seg=28), SAN); L_(prim('cyl', (0.02, 0, 0.17), (0.262, 0.282, 0.028), mat=BLK, w=0.008, seg=32), SAN); L_(prim('cube', (0.28, 0, 0.17), (0.012, 0.045, 0.036), mat=SG_, w=0.006), SAN)
SHD = Head('sant', SAN, r=0.16, brow='#ffffff', loc=(0.06, 0, 0.64)); SLO += SHD.objs
L_(prim('sphere', (0.105, 0, -0.115), (0.095, 0.15, 0.13), mat=FUR, w=0.01, seg=24), SHD.e)
for sd in (-1, 1): L_(prim('sphere', (0.168, sd * 0.042, -0.04), (0.022, 0.05, 0.02), rot=(sd * -0.35, 0, 0), mat=FUR, w=0.006, seg=14), SHD.e); L_(prim('sphere', (0.02, sd * 0.13, -0.02), (0.07, 0.045, 0.1), mat=FUR, w=0.008, seg=16), SHD.e)
L_(prim('cyl', (-0.015, 0, 0.115), (0.168, 0.168, 0.034), rot=(0, -0.18, 0), mat=FUR, w=0.009, seg=28), SHD.e)
hat = Tube('hat', 8, SR_, w=0.01, nring=18); hat.set([V(-0.02, 0, 0.12), V(-0.03, 0, 0.19), V(-0.06, 0, 0.26), V(-0.11, 0, 0.32), V(-0.18, 0, 0.35), V(-0.25, 0, 0.345), V(-0.31, 0, 0.31), V(-0.35, 0, 0.26), V(-0.37, 0, 0.21)], [0.155, 0.142, 0.12, 0.096, 0.075, 0.055, 0.04, 0.028, 0.02]); L_(hat.obj, SHD.e)
L_(prim('sphere', (-0.375, 0, 0.19), (0.045,) * 3, mat=FUR, w=0.008, seg=16), SHD.e)
SARM = [Tube('sarm%d' % i, 12, SR_, w=0.012, nring=12) for i in range(2)]; SMIT = [Hand('smit%d' % i, toon('mitt', '#3c9a6a'), 'flat', side=(1, -1)[i], sc=1.35) for i in range(2)]; SCUF = [prim('sphere', (0, 0, 0), (0.07, 0.07, 0.045), mat=FUR, w=0.008, seg=16) for _ in range(2)]
SLO += [t.obj for t in SARM] + [o for h in SMIT for o in h.objs] + SCUF
DEERC = toon('deer', '#c39468'); DEERL = toon('deerl', '#ead2b0'); ANT = toon('antler', '#8f6a4c'); HOOF = toon('hoof', '#4b3a44')
class Deer:
    def __init__(self, i):
        self.e = empty('deer%d' % i); self.o = []; self.i = i
        def add(o, p=None): o.parent = p or self.e; self.o.append(o); return o
        add(prim('sphere', (0, 0, 0), (0.4, 0.17, 0.19), mat=DEERC, w=0.013, seg=24)); add(prim('sphere', (0.24, 0, 0.02), (0.2, 0.165, 0.2), mat=DEERC, w=0.012, seg=20)); add(prim('sphere', (0.02, 0, -0.06), (0.32, 0.14, 0.15), mat=DEERL, outline=False, seg=20))
        nk = Tube('dn', 6, DEERC, w=0.012, nring=12); nk.set([V(0.28 + 0.2 * k / 6, 0, 0.06 + 0.36 * k / 6) for k in range(7)], [0.13, 0.12, 0.105, 0.095, 0.09, 0.085, 0.075]); add(nk.obj)
        h = empty('dh', (0.52, 0, 0.48), self.e)
        add(prim('sphere', (0, 0, 0), (0.13, 0.095, 0.1), mat=DEERC, w=0.011, seg=20), h); add(prim('sphere', (0.12, 0, -0.035), (0.1, 0.065, 0.06), mat=DEERL, w=0.01, seg=18), h); add(prim('sphere', (0.215, 0, -0.02), (0.026, 0.032, 0.024), mat=HOOF, outline=False, seg=12), h)
        for sd in (-1, 1):
            add(prim('sphere', (0.055, sd * 0.08, 0.025), (0.018, 0.012, 0.024), mat=EYE, outline=False, seg=10), h); add(prim('sphere', (-0.06, sd * 0.13, 0.05), (0.03, 0.075, 0.035), rot=(sd * 0.35, 0, 0), mat=DEERC, w=0.008, seg=14), h)
            a = Tube('ant', 6, ANT, w=0.007, nring=8); a.set([V(-0.03, sd * 0.045, 0.08), V(-0.07, sd * 0.08, 0.17), V(-0.11, sd * 0.14, 0.25), V(-0.12, sd * 0.2, 0.33), V(-0.08, sd * 0.24, 0.41), V(-0.02, sd * 0.25, 0.47), V(0.03, sd * 0.24, 0.51)], [0.02, 0.019, 0.018, 0.017, 0.015, 0.012, 0.008]); add(a.obj, h)
            for (p, q) in ((V(-0.09, sd * 0.11, 0.21), V(0.04, sd * 0.12, 0.3)), (V(-0.12, sd * 0.19, 0.32), V(-0.2, sd * 0.24, 0.44))):
                a = Tube('ant', 2, ANT, w=0.006, nring=8); a.set([p, lerp(p, q, 0.5), q], [0.015, 0.013, 0.007]); add(a.obj, h)
        add(prim('sphere', (-0.4, 0, 0.08), (0.075, 0.04, 0.05), rot=(0, 0.5, 0), mat=DEERL, w=0.008, seg=14))
        r = Tube('col', 24, SR_, w=0.006, nring=8); r.set([V(0.17, 0.182 * math.cos(2 * math.pi * k / 24), 0.01 + 0.208 * math.sin(2 * math.pi * k / 24)) for k in range(25)], [0.02] * 25); add(r.obj)
        self.legs = []
        for x, sd in ((0.27, -1), (0.27, 1), (-0.27, -1), (-0.27, 1)):
            p = empty('dl', (x, sd * 0.095, -0.08), self.e); add(prim('cyl', (0, 0, -0.13), (0.05, 0.05, 0.15), mat=DEERC, w=0.009, top=1.25, seg=12), p)
            q = empty('dk', (0, 0, -0.27), p); add(prim('cyl', (0, 0, -0.12), (0.032, 0.032, 0.14), mat=DEERC, w=0.008, top=1.2, seg=12), q); add(prim('cyl', (0, 0, -0.27), (0.04, 0.04, 0.03), mat=HOOF, w=0.007, top=0.85, seg=12), q); self.legs.append((p, q, x, sd))
    def run(self, t):
        w = 9.0 * t + self.i * 0.9
        for p, q, x, sd in self.legs:
            ph = w + (0.0 if x > 0 else math.pi) + 0.5 * (sd > 0); a = math.sin(ph)
            p.rotation_euler = (0, -0.75 * a - (0.15 if x > 0 else -0.15), 0); q.rotation_euler = (0, 0.55 + 0.5 * math.cos(ph), 0)
DEER = [Deer(i) for i in range(8)]
for d in DEER: SLO += d.o
REIN = [Tube('rein%d' % i, 5, toon('rein', '#8a3a4a'), w=0.0, nring=6, outline=False) for i in range(2)]; SLO += [r.obj for r in REIN]
exec(open(os.path.join(HERE, 'gem2.py')).read())
