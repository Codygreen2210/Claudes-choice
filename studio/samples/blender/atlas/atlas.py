# How strong would Atlas need to be to hold up the world? Pastel cel-shaded Short.
#   python3 atlas.py OUTDIR F0 F1 [--scale S] [--samples N] [--only f1,f2,...] [--check]
# Places: A = meadow (origin), S1/S2 = space (x 20000), G = Greek temple (y 6000).
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pastel_toon'))
from toonlib import *
import random

out = sys.argv[1]; F0 = int(sys.argv[2]); F1 = int(sys.argv[3])
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
SC = arg('--scale', 1.0); CHECK = '--check' in sys.argv
ONLY = [int(x) for x in arg('--only', '').split(',') if x]
s = reset(); s.cycles.samples = arg('--samples', 12)
s.render.resolution_x = int(1080 * SC); s.render.resolution_y = int(1920 * SC)
FPS = 30
TM = json.load(open(os.path.join(HERE, 'times.json'))); TOTAL = TM['total']; VO = TM['voice']
W1, W2 = 31.61, 42.33; W3 = VO[15][0] - 0.15
SP = V(20000, 0, 0); SP2 = SP + V(0, 700, 0); G = V(0, 6000, 0)

sky('#a9d8f5', '#fbd6e3')
SUNL = sun((math.radians(52), 0, math.radians(-30)), 3.0)

def toon_img(name, path, amb=0.8, proj='SPHERE', glow=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out_ = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, path)); im.projection = proj
    im.interpolation = 'Linear'
    L.new(tc.outputs['Object'], im.inputs['Vector'])
    mulS = N.new('ShaderNodeVectorMath'); mulS.operation = 'MULTIPLY'
    sh = tuple(amb * (0.55 + 0.45 * c) for c in SHADOW_TINT)
    mulS.inputs[1].default_value = sh
    L.new(im.outputs['Color'], mulS.inputs[0])
    mulL = N.new('ShaderNodeVectorMath'); mulL.operation = 'MULTIPLY'
    mulL.inputs[1].default_value = tuple(max(0.0, 1 - x) for x in sh)
    L.new(im.outputs['Color'], mulL.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.0 + glow
    L.new(mulS.outputs[0], em.inputs['Color'])
    tb = N.new('ShaderNodeBsdfToon'); tb.component = 'DIFFUSE'; tb.inputs['Size'].default_value = 0.74; tb.inputs['Smooth'].default_value = 0.0
    L.new(mulL.outputs[0], tb.inputs['Color'])
    add = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], add.inputs[0]); L.new(tb.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out_.inputs[0])
    return m

def ik(base, target, a, b, pole):
    d = target - base; Ld = d.length
    Ld = min(max(Ld, abs(a - b) + 1e-3), a + b - 1e-4)
    dr = d.normalized()
    ca = (a * a + Ld * Ld - b * b) / (2 * a * Ld); sa = math.sqrt(max(0.0, 1 - ca * ca))
    pn = pole - dr * pole.dot(dr)
    pn = pn.normalized() if pn.length > 1e-6 else dr.orthogonal().normalized()
    el = base + dr * (a * ca) + pn * (a * sa)
    return el, base + dr * Ld

def limb_pts(a, m, b, n=16):
    h = n // 2
    return [lerp(a, m, k / h) for k in range(h)] + [lerp(m, b, k / (n - h)) for k in range(n - h + 1)]

def prof(u, keys):
    for (u0, r0), (u1, r1) in zip(keys[:-1], keys[1:]):
        if u0 <= u <= u1:
            k = (u - u0) / (u1 - u0); k = k * k * (3 - 2 * k); return r0 + (r1 - r0) * k
    return keys[-1][1]
ARM_P = [(0, 0.15), (0.24, 0.175), (0.5, 0.1), (0.66, 0.125), (1.0, 0.08)]
LEG_P = [(0, 0.19), (0.2, 0.2), (0.5, 0.13), (0.66, 0.15), (1.0, 0.09)]

TORSO_BLOBS = [((0, 0, 0.2), (0.3, 0.25, 0.27)), ((0, 0.02, 0.47), (0.43, 0.3, 0.3))] + \
    [((sd * 0.15, -0.21, 0.5), (0.17, 0.1, 0.13)) for sd in (-1, 1)] + [((sd * 0.42, 0.02, 0.6), (0.165, 0.165, 0.165)) for sd in (-1, 1)]
def blob_exit(p0, d):
    """How far a ray from inside the torso travels before it leaves the last chest/belly/shoulder blob."""
    best = 0.0
    for c, a in TORSO_BLOBS:
        q = [p0[i] - c[i] for i in range(3)]
        A = sum((d[i] / a[i]) ** 2 for i in range(3)); B = 2 * sum(q[i] * d[i] / a[i] ** 2 for i in range(3)); C = sum((q[i] / a[i]) ** 2 for i in range(3)) - 1
        disc = B * B - 4 * A * C
        if disc > 0:
            r = (-B + math.sqrt(disc)) / (2 * A)
            if r > best: best = r
    return best
def sash_ribbon(n=96, half_w=0.055, lift=0.016):
    """A closed band from the left shoulder across the chest to the right hip and round the back, in spine space."""
    c = V(0, 0.01, 0.42); u = V(-0.6, 0, 0.48).normalized(); yv = V(0, 1, 0); nrm = u.cross(yv).normalized()
    verts = []
    for k in range(n):
        th = 2 * math.pi * k / n
        d = u * math.cos(th) + yv * math.sin(th)
        for w in (-half_w, half_w):
            p0 = c + nrm * w
            verts.append(tuple(p0 + d * (blob_exit(p0, d) + lift)))
    faces = [(2 * k, 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1, 2 * k + 1) for k in range(n)]
    return verts, faces

class Puppet:
    """A chunky cartoon body: primitives on a root/pelvis/spine/head chain, limbs are world-space tubes solved by two-bone IK."""
    def __init__(self, name, skin, cloth, hair, beard=True, toga=True, belt=False, marble=False):
        S_ = toon(name + '_skin', skin); C_ = toon(name + '_cloth', cloth); H_ = toon(name + '_hair', hair)
        if marble: S_ = C_ = H_ = toon('marble', '#f4f0fb', amb=0.82)
        self.objs = []
        def P(*a, **k):
            o = prim(*a, **k); self.objs.append(o); return o
        def E(nm, loc, par):
            e = empty(name + nm, loc, par); self.objs.append(e); return e
        self.root = E('_root', (0, 0, 0), None)
        self.pel = E('_pelvis', (0, 0, 1.0), self.root)
        self.spine = E('_spine', (0, 0, 0.05), self.pel)
        self.head = E('_head', (0, -0.02, 0.78), self.spine)
        P('sphere', (0, 0, 0), (0.28, 0.22, 0.2), mat=C_, w=0.02).parent = self.pel
        if toga:
            # a flared knee-length skirt (a round lump here read as a diaper)
            P('cyl', (0, 0, -0.2), (0.37, 0.3, 0.23), mat=C_, w=0.02, top=0.7).parent = self.pel
            P('cyl', (0, 0, 0.02), (0.29, 0.235, 0.035), mat=C_ if marble else toon(name + '_sash', '#c9b8ee'), w=0.012).parent = self.pel
        if belt:
            P('cyl', (0, 0, 0.12), (0.3, 0.25, 0.06), mat=toon(name + '_belt', '#6f6a9a'), w=0.015).parent = self.pel
        body = S_ if toga else C_
        P('sphere', (0, 0, 0.2), (0.3, 0.25, 0.27), mat=body, w=0.02).parent = self.spine
        P('sphere', (0, 0.02, 0.47), (0.43, 0.3, 0.3), mat=body, w=0.02).parent = self.spine
        for sd in (-1, 1):
            P('sphere', (sd * 0.15, -0.21, 0.5), (0.17, 0.1, 0.13), mat=S_ if (toga or marble) else C_, w=0.015).parent = self.spine
            P('sphere', (sd * 0.42, 0.02, 0.6), (0.165, 0.165, 0.165), mat=S_, w=0.018).parent = self.spine
        if toga:
            # the sash: a ribbon laid on the torso's own surface (ray-cast against the chest blobs), so it never cuts in or sticks out
            sash = mesh_obj(name + '_sash', *sash_ribbon(), mat=C_, w=0.01, sm=True); sash.parent = self.spine; self.objs.append(sash)
        P('cyl', (0, 0, 0.7), (0.1, 0.1, 0.08), mat=S_, w=0.012).parent = self.spine
        hd = self.head
        P('sphere', (0, 0, 0.12), (0.19, 0.2, 0.21), mat=S_, w=0.018).parent = hd
        P('sphere', (0, 0.03, 0.23), (0.2, 0.21, 0.13), mat=H_, w=0.015).parent = hd
        if beard:
            P('sphere', (0, -0.1, 0.0), (0.17, 0.12, 0.15), mat=H_, w=0.015).parent = hd
        else:
            P('sphere', (0, -0.18, 0.05), (0.08, 0.03, 0.025), mat=H_, w=0.01).parent = hd
        P('sphere', (0, -0.205, 0.1), (0.035, 0.03, 0.035), mat=S_, w=0.01).parent = hd
        EYE = toon('eye', '#2b2440', amb=1.0) if not marble else S_
        self.eyes = []
        for sd in (-1, 1):
            e = P('sphere', (sd * 0.07, -0.185, 0.15), (0.028, 0.012, 0.038), mat=EYE, outline=False, seg=12); e.parent = hd; self.eyes.append(e)
        self.brows = []
        for sd in (-1, 1):
            b = P('cube', (sd * 0.075, -0.195, 0.205), (0.05, 0.012, 0.013), mat=H_, w=0.008); b.parent = hd; self.brows.append((b, sd))
        P('sphere', (0, -0.198, 0.035), (0.05, 0.012, 0.02), mat=toon('mouth', '#a8566e', amb=1.0) if not marble else S_, outline=False, seg=12).parent = hd
        self.arms = [Tube(name + '_arm%d' % i, 16, S_, w=0.018, nring=10) for i in range(2)]
        self.legs = [Tube(name + '_leg%d' % i, 16, C_ if (belt and not toga) else S_, w=0.018, nring=10) for i in range(2)]
        self.hands = [P('sphere', (0, 0, 0), (0.11, 0.11, 0.11), mat=S_, w=0.016, seg=20) for _ in range(2)]
        FOOT = toon(name + '_foot', '#b98c6e') if not marble else S_
        self.feet = [P('sphere', (0, 0, 0), (0.11, 0.2, 0.075), mat=FOOT, w=0.016, seg=20) for _ in range(2)]
        self.tubes = self.arms + self.legs
        self.objs += [t.obj for t in self.tubes]
        self.S = 1.0
        self.arm_pr = [None, None]; self.leg_pr = [None, None]
    def hide(self, h):
        for o in self.objs: o.hide_render = h
    def place(self, loc, yaw=0.0, S=1.0, squash=(1, 1, 1)):
        self.root.location = loc; self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (S * squash[0], S * squash[1], S * squash[2]); self.S = S
    def body(self, pelvis_z=1.0, lean=0.0, side=0.0, head_bow=0.0, head_turn=0.0, brow=0.0, blink=1.0):
        self.pel.location = (0, 0, pelvis_z)
        self.spine.rotation_euler = (-lean, side, 0)
        self.head.rotation_euler = (-head_bow, 0, head_turn)
        for b, sd in self.brows: b.rotation_euler = (0, sd * brow, 0)
        for e in self.eyes: e.scale = (0.028, 0.012, 0.038 * blink)
    def W(self, obj, local):
        return obj.matrix_world @ V(*local)
    def limbs(self, hands_w, feet_local, elbow_pole=None, knee_pole=None):
        bpy.context.view_layer.update()
        S = self.S; R = self.root.matrix_world
        Rr = R.to_3x3().normalized()
        for i, sd in enumerate((-1, 1)):
            sh = self.W(self.spine, (sd * 0.42, 0.02, 0.6))
            pole = Rr @ (elbow_pole(sd) if elbow_pole else V(sd * 1.0, 0.6, -0.4))
            el, hw = ik(sh, hands_w[i], 0.39 * S, 0.37 * S, pole)
            pts = limb_pts(sh, el, hw)
            rad = [prof(k / 16, ARM_P) * S for k in range(17)]
            self.arms[i].set(pts, rad); self.arms[i].obj.modifiers['outline'].thickness = 0.018 * S
            self.arm_pr[i] = (pts, rad)
            self.hands[i].location = hw; self.hands[i].scale = (0.11 * S, 0.11 * S, 0.11 * S)
            hip = self.W(self.pel, (sd * 0.15, 0, -0.05))
            ft = R @ V(*feet_local[i])
            kp = Rr @ (knee_pole(sd) if knee_pole else V(sd * 0.35, -1.0, 0.0))
            kn, fw = ik(hip, ft, 0.47 * S, 0.45 * S, kp)
            pts = limb_pts(hip, kn, fw)
            rad = [prof(k / 16, LEG_P) * S for k in range(17)]
            self.legs[i].set(pts, rad); self.legs[i].obj.modifiers['outline'].thickness = 0.018 * S
            self.leg_pr[i] = (pts, rad)
            self.feet[i].location = fw + Rr @ V(0, -0.08 * S, -0.0); self.feet[i].rotation_euler = self.root.rotation_euler
            self.feet[i].scale = (0.11 * S, 0.2 * S, 0.075 * S)
        return [h.location.copy() for h in self.hands]

# ---------------------------------------------------------------- materials, props
EARTH_M = toon_img('earth', 'earth_pastel.png', amb=0.8)
SKY_M = toon_img('skyball', 'sky.png', amb=0.9)     # the sky Atlas really held: the air, a blue ball with clouds
def ball(name, mat, R):
    o = prim('sphere', (0, 0, 0), (R, R, R), mat=mat, w=0.02, seg=48); o.name = name
    return o
EARTH = ball('earthA', EARTH_M, 1.0)          # scaled per scene
STARB = ball('skyball', SKY_M, 1.0)
SWEAT = [prim('sphere', (0, 0, -99), (0.04, 0.04, 0.055), mat=toon('sweat', '#bfe9f6', amb=1.0), w=0.006, seg=12) for _ in range(12)]

# meadow
GROUND_M = toon('grass', '#bfe8b5', amb=0.86)
A_OBJS = []
def A(o): A_OBJS.append(o); return o
A(prim('cyl', (0, 0, -0.1), (500, 500, 0.1), mat=GROUND_M, outline=False, seg=64))
for hx, hy, r in ((-120, 260, 60), (60, 300, 80), (200, 240, 55), (-260, 200, 70)):
    A(prim('sphere', (hx, hy, -r * 0.55), (r * 1.6, r, r * 0.8), mat=toon('hill', '#a9dfa8'), w=0.5, seg=40))
for tx, ty in ((-7, 8), (6.5, 9), (-12, 16), (10, 18)):
    A(prim('cyl', (tx, ty, 1.0), (0.22, 0.22, 1.0), mat=toon('trunk', '#c9a37f'), w=0.04))
    for dx, dz, r in ((0, 2.6, 1.3), (-0.8, 2.1, 0.9), (0.85, 2.2, 0.95), (0.1, 3.3, 0.9)):
        A(prim('sphere', (tx + dx, ty, dz), (r, r, r * 0.92), mat=toon('leaf', '#9fdca4'), w=0.05, seg=28))
for cx, cy, cz, k in ((-40, 150, 38, 1.0), (10, 170, 52, 1.3), (55, 140, 30, 0.9)):
    for i in range(5):
        r = k * (5 + (i * 37 % 3))
        A(prim('sphere', (cx + k * (i - 2) * 6.5, cy, cz - abs(i - 2) * 1.5 * k), (r, r * 0.8, r * 0.75), mat=toon('cloud', '#ffffff', amb=0.9), w=0.5, seg=24))
# bathroom scale
SCX, SCY = 2.7, 0.5
SCALE_P = []
SCALE_P.append(A(prim('cube', (SCX, SCY, 0.12), (0.85, 0.85, 0.12), mat=toon('scale', '#fbfbff'), w=0.03)))
SCALE_P.append(A(prim('cube', (SCX, SCY, 0.255), (0.78, 0.78, 0.02), mat=toon('scaletop', '#d6e4f7'), w=0.02)))
SCALE_P.append(A(prim('cyl', (SCX, SCY - 0.86, 0.14), (0.3, 0.3, 0.02), rot=(math.radians(90), 0, 0), mat=toon('dial', '#fff6d8'), w=0.02)))
NEEDLE = A(prim('cube', (SCX, SCY - 0.89, 0.14), (0.015, 0.012, 0.24), mat=toon('needle', '#f08f9b', amb=1.0), w=0.01))
# cottage for the growth beat
HX, HY = -4.6, 2.5
A(prim('cube', (HX, HY, 1.1), (1.4, 1.2, 1.1), mat=toon('house', '#f7b6c8'), w=0.04))
A(mesh_obj('roof', [(HX - 1.6, HY - 1.4, 2.2), (HX + 1.6, HY - 1.4, 2.2), (HX + 1.6, HY + 1.4, 2.2), (HX - 1.6, HY + 1.4, 2.2), (HX - 1.6, HY, 3.3), (HX + 1.6, HY, 3.3)],
           [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], toon('roofc', '#7fb7e6'), w=0.04))
A(prim('cube', (HX + 0.5, HY - 1.22, 0.6), (0.3, 0.03, 0.6), mat=toon('door', '#b08ad6'), w=0.02))
A(prim('cube', (HX - 0.6, HY - 1.22, 1.4), (0.3, 0.03, 0.28), mat=toon('win', '#7d8fd1', amb=0.9), w=0.02))

# the strongman and his barbell
STRONG = Puppet('sm', '#f5c3a0', '#ff9fbf', '#7a6070', beard=False, toga=False, belt=True)
SMX, SMY = -2.9, 0.9
BAR = []
BAR.append(prim('cyl', (0, 0, 0), (0.028, 0.028, 0.95), rot=(0, math.radians(90), 0), mat=toon('bar', '#c9c4dc'), w=0.008, seg=12))
for sd in (-1, 1):
    for k, (r, c) in enumerate(((0.23, '#7fb7e6'), (0.19, '#ffe39f'))):
        BAR.append(prim('cyl', (0, 0, 0), (r, r, 0.04), rot=(0, math.radians(90), 0), mat=toon('plate%d' % k, c), w=0.012, seg=28))
BAR_OFF = [0.0] + [sd * (0.62 + 0.09 * k) for sd in (-1, 1) for k in range(2)]
def bar_at(p, objs=BAR, offs=BAR_OFF, sc=1.0):
    for o, dx in zip(objs, offs):
        o.location = p + V(dx * sc, 0, 0); o.scale = (o.scale[0], o.scale[1], o.scale[2])

# crowd figures (shared meshes)
def mini_template():
    parts = []
    parts.append(('body', prim('sphere', (0, 0, 1.0), (0.24, 0.17, 0.38), mat=toon('mini_shirt0', '#ff9fbf'), w=0.012, seg=16)))
    parts.append(('head', prim('sphere', (0, 0, 1.52), (0.15, 0.15, 0.16), mat=toon('mini_skin', '#f7c9a8'), w=0.012, seg=16)))
    for sd in (-1, 1):
        parts.append(('leg', prim('cyl', (sd * 0.1, 0, 0.36), (0.075, 0.075, 0.36), mat=toon('mini_pants', '#8fa0e0'), w=0.01, seg=10)))
    arm = prim('cyl', (0, 0, -0.27), (0.06, 0.06, 0.27), mat=toon('mini_skin', '#f7c9a8'), w=0.01, seg=10)
    for o in [p for _, p in parts] + [arm]: o.hide_render = True
    return parts, arm
MINI_PARTS, MINI_ARM = mini_template()
SHIRTS = [toon('mini_shirt%d' % i, c) for i, c in enumerate(('#ff9fbf', '#ffe39f', '#9fe6b8', '#c4a8f2', '#a9d4f5', '#ffbf8f'))]
def make_mini(i, strong=False):
    root = empty('mini%d' % i)
    body = empty('minib', (0, 0, 0.55), root)
    objs = [root, body]
    for nm, src in MINI_PARTS:
        me = src.data
        if nm == 'body':
            me = src.data.copy(); me.materials[0] = (toon('mini_strong', '#ff9fbf') if strong else SHIRTS[i % 6])
        o = bpy.data.objects.new('mp', me); link(o); o.location = src.location - (V(0, 0, 0.55) if nm != 'leg' else V(0, 0, 0)); o.scale = src.scale; o.rotation_euler = src.rotation_euler
        line_shared(o, 0.012); o.parent = body if nm != 'leg' else root
        objs.append(o)
    arms = []
    for sd in (-1, 1):
        piv = empty('ma', (sd * 0.27, 0, 0.78), body); objs.append(piv)
        o = bpy.data.objects.new('ma', MINI_ARM.data); link(o); o.location = MINI_ARM.location; o.scale = MINI_ARM.scale; line_shared(o, 0.01); o.parent = piv
        objs.append(o); arms.append((piv, sd))
    return dict(root=root, body=body, arms=arms, objs=objs)
STRONGS = []
for r in range(12):
    for c in range(17):
        m = make_mini(r * 17 + c, strong=True)
        m['pos'] = V(-16 + 2.0 * c + (r % 2) * 1.0, 3.0 + 2.6 * r, 0)
        m['ph'] = 0.13 * c + 0.31 * r
        STRONGS.append(m)
MBAR_SRC = BAR
MBARS = []
for m in STRONGS:
    objs = []
    for o in BAR:
        b = bpy.data.objects.new('mb', o.data); link(b); b.rotation_euler = o.rotation_euler; b.scale = o.scale; line_shared(b, 0.008); objs.append(b)
    MBARS.append(objs)
PEOPLE = []
rnd = random.Random(3)
EC = V(0, 24, 0)          # the giant Earth over the crowd
ER_BIG = 9.0
for r in range(13):
    for c in range(19):
        x = -18 + 2.0 * c + rnd.uniform(-0.3, 0.3); y = 12 + 2.0 * r + rnd.uniform(-0.3, 0.3)
        m = make_mini(1000 + r * 19 + c); m['pos'] = V(x, y, 0); m['ph'] = rnd.uniform(0, 6.28)
        PEOPLE.append(m)

ATLAS = Puppet('at', '#f2b896', '#f3eefc', '#9a7a68', beard=True, toga=True)

# ---------------------------------------------------------------- space
def backdrop(center, R):
    m = bpy.data.materials.new('space'); m.use_nodes = True
    try: m.emission_sampling = 'NONE'
    except Exception: pass
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out_ = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'stars_bg.png')); im.projection = 'SPHERE'
    L.new(tc.outputs['Object'], im.inputs['Vector'])
    em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = 0.85
    L.new(im.outputs['Color'], em.inputs['Color']); L.new(em.outputs[0], out_.inputs[0])
    o = prim('sphere', tuple(center), (R, R, R), mat=m, outline=False, seg=64)
    o.visible_shadow = False
    for p in o.data.polygons: p.use_smooth = True
    return o
SPACE = backdrop(SP + V(0, 350, 0), 1500)
SUNB = prim('sphere', (0, 0, 0), (1, 1, 1), mat=toon('sunball', '#ffe08a', amb=1.0, glow=1.6), w=0.0, outline=False, seg=48)
SUNB.visible_shadow = False
SUNG = prim('sphere', (0, 0, 0), (1, 1, 1), mat=None, outline=False, seg=32)
_gm = bpy.data.materials.new('sunglow'); _gm.use_nodes = True
_n = _gm.node_tree.nodes; _l = _gm.node_tree.links; _n.clear()
_o = _n.new('ShaderNodeOutputMaterial'); _t = _n.new('ShaderNodeBsdfTransparent'); _e = _n.new('ShaderNodeEmission'); _e.inputs[0].default_value = (1.0, 0.85, 0.45, 1); _e.inputs[1].default_value = 1.0
_mx = _n.new('ShaderNodeMixShader'); _mx.inputs[0].default_value = 0.22; _l.new(_t.outputs[0], _mx.inputs[1]); _l.new(_e.outputs[0], _mx.inputs[2]); _l.new(_mx.outputs[0], _o.inputs[0])
SUNG.data.materials.append(_gm); SUNG.visible_shadow = False
HALO = prim('sphere', (0, 0, 0), (1, 1, 1), mat=None, outline=False, seg=32)
_hm = _gm.copy(); _hm.node_tree.nodes['Emission'].inputs[0].default_value = (0.75, 0.9, 1.0, 1); HALO.data.materials.append(_hm); HALO.visible_shadow = False
MOON = prim('sphere', (0, 0, 0), (1, 1, 1), mat=toon('moon', '#dcd8ec'), w=0.02, seg=40)
CRAT = [prim('sphere', (0, 0, 0), (1, 1, 1), mat=toon('crater', '#c1bcd8'), outline=False, seg=16) for _ in range(5)]
EARTH2 = ball('earth2', EARTH_M, 1.0)
DOTS = [prim('sphere', (0, 0, 0), (1, 1, 1), mat=toon('dot', '#fff6c8', amb=1.2), outline=False, seg=10) for _ in range(40)]
for d in DOTS: d.visible_shadow = False
S_OBJS = [SPACE, SUNB, SUNG, MOON, EARTH2, HALO] + CRAT + DOTS

# ---------------------------------------------------------------- Greek temple
MAR = toon('marbleT', '#f6f2fb', amb=0.84)
G_OBJS = []
def Gp(o): G_OBJS.append(o); return o
Gp(prim('cyl', tuple(G + V(0, 0, -0.1)), (300, 300, 0.1), mat=toon('ggrass', '#c9eab0', amb=0.86), outline=False, seg=64))
for k in range(3):
    Gp(prim('cube', tuple(G + V(0, 9, 0.15 + 0.3 * k)), (8.2 - 0.4 * k, 4.6 - 0.4 * k, 0.15), mat=MAR, w=0.04))
for row in (5.6, 12.4):
    for i in range(6):
        x = -5.5 + 2.2 * i
        Gp(prim('cyl', tuple(G + V(x, row, 0.9 + 2.9)), (0.42, 0.42, 2.9), mat=MAR, w=0.04, top=0.86))
        Gp(prim('cube', tuple(G + V(x, row, 6.85)), (0.55, 0.55, 0.14), mat=MAR, w=0.03))
Gp(prim('cube', tuple(G + V(0, 9, 7.35)), (6.8, 4.1, 0.4), mat=MAR, w=0.05))
Gp(mesh_obj('ped', [tuple(G + V(-7, 4.9, 7.75)), tuple(G + V(7, 4.9, 7.75)), tuple(G + V(7, 13.1, 7.75)), tuple(G + V(-7, 13.1, 7.75)), tuple(G + V(0, 4.9, 9.6)), tuple(G + V(0, 13.1, 9.6))],
            [(0, 1, 4), (2, 3, 5), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)], toon('pedi', '#ffd9c2'), w=0.05))
for tx, ty in ((-11, 6), (11, 7)):
    Gp(prim('cyl', tuple(G + V(tx, ty, 2.2)), (0.25, 0.25, 2.2), mat=toon('trunk', '#c9a37f'), w=0.04))
    Gp(prim('sphere', tuple(G + V(tx, ty, 5.2)), (0.9, 0.9, 2.2), mat=toon('cypress', '#8fd49a'), w=0.05))
STORM = [Gp(prim('sphere', tuple(G + V(-4 + dx, 2 + dy, 13 + dz)), (r, r * 0.8, r * 0.7), mat=toon('storm', '#a9a3c9'), w=0.06, seg=24))
         for dx, dy, dz, r in ((0, 0, 0, 2.2), (2.2, 0.4, -0.3, 1.7), (-2.1, 0.3, -0.4, 1.8), (0.8, -0.2, 1.0, 1.5))]
BOLT = Tube('bolt', 24, toon('bolt', '#fff1a0', amb=1.0, glow=2.0), w=0.03, nring=6)
G_OBJS.append(BOLT.obj)
BOLT_PTS = [G + V(-3.6, 1.6, 12.0)]
for k in range(8):
    p = BOLT_PTS[-1]; BOLT_PTS.append(p + V(0.55 if k % 2 else -0.45, -0.05, -1.45))
def bolt_curve():
    pts = []
    for a, b in zip(BOLT_PTS[:-1], BOLT_PTS[1:]):
        for j in range(3): pts.append(lerp(a, b, j / 3))
    pts.append(BOLT_PTS[-1])
    return pts[:25]

cam = camera(26); cam.data.clip_end = 9000
_mark = []

# ---------------------------------------------------------------- poses
def hold_targets(P, C, R):
    """Hands on the lower front-sides of a ball of radius R centred at C (world)."""
    Rr = P.root.matrix_world.to_3x3().normalized()
    out_ = []
    for sd in (-1, 1):
        u = (Rr @ V(sd * 0.8, -0.35, -0.5)).normalized()
        out_.append(C + u * (R + 0.1 * P.S))
    return out_
def ball_center(P):
    return P.spine.matrix_world @ V(0, 0.9, 1.32)
BALL_R = 0.7

def strain_body(P, t, k=1.0, relax=0.0):
    j = k * (0.012 * math.sin(37 * t) + 0.008 * math.sin(53 * t + 1))
    P.body(pelvis_z=0.86 + 0.1 * relax + j, lean=math.radians(16 - 11 * relax + 2 * k * math.sin(5.3 * t)), side=math.radians(3 * k * math.sin(7.1 * t)),
           head_bow=math.radians(34 - 26 * relax + 3 * k * math.sin(9 * t)), brow=math.radians(24 - 32 * relax), blink=1.0 if (t % 2.7) > 0.12 else 0.15)
SQUAT_FEET = [(-0.34, -0.02, 0.08), (0.34, -0.02, 0.08)]
STAND_FEET = [(-0.22, 0.0, 0.08), (0.22, 0.0, 0.08)]

def atlas_hold(P, t, loc, S, ballobj, k=1.0, squash=(1, 1, 1), yaw=0.0, relax=0.0):
    P.place(loc, yaw, S, squash)
    strain_body(P, t, k, relax)
    bpy.context.view_layer.update()
    C = ball_center(P); R = BALL_R * S
    ballobj.location = C; ballobj.scale = (R, R, R); ballobj.rotation_euler = (math.radians(15), 0, 0.25 * t)
    P.limbs(hold_targets(P, C, R), SQUAT_FEET)
    return C, R

def sweat(on, head_obj, t, S=1.0):
    for i, d in enumerate(SWEAT):
        if not on: d.hide_render = True; continue
        ph = (t * 1.3 + i / len(SWEAT)) % 1.0
        sd = -1 if i % 2 else 1
        base = head_obj.matrix_world @ V(sd * 0.16, -0.1, 0.22)
        d.location = base + V(sd * 0.5 * ph, -0.15 * ph, 0.35 * ph - 0.9 * ph * ph) * S
        r = (1 - ph) * 0.9 + 0.2
        d.scale = (0.04 * r * S, 0.04 * r * S, 0.055 * r * S); d.hide_render = False

# ---------------------------------------------------------------- camera
CK = [
    (0.0, V(1.55, -3.5, 0.85), V(0.05, 0.25, 1.75), 24),
    (5.3, V(1.25, -3.8, 1.05), V(0.05, 0.25, 1.7), 24),
    (6.9, V(1.7, -5.2, 1.5), V(1.25, 0.3, 1.0), 26),
    (9.7, V(1.6, -5.4, 1.55), V(1.3, 0.3, 0.95), 26),
    (11.0, V(-2.1, -3.2, 1.1), V(-2.9, 0.7, 0.8), 28),
    (13.7, V(-2.3, -3.4, 1.2), V(-2.9, 0.7, 0.85), 28),
    (15.6, V(-1.0, -8.5, 5.5), V(0, 12, 0.5), 26),
    (17.8, V(0, -11, 9.5), V(0, 14, 0.5), 26),
    (18.6, V(0, -7, 3.2), V(0, 22, 7.0), 24),
    (24.1, V(1.5, -8.5, 3.8), V(0, 22, 6.5), 24),
    (24.3, V(0.9, -4.4, 1.4), V(0, 0, 1.3), 26),
    (26.8, V(0.9, -4.6, 1.45), V(-0.3, 0, 1.3), 26),
    (29.9, V(8, -36, 10), V(-1, 0, 10), 26),
    (W1 - 0.01, V(8.5, -38, 11), V(-1, 0, 10.5), 26),
    (W1 + 0.01, 'E1', (V(26, -42, 4), V(0, 0, -6)), 26),
    (34.2, SP + V(70, -235, 74), SP + V(-8, 0, 70), 24),
    (W2 - 0.01, SP + V(62, -245, 70), SP + V(-8, 0, 64), 24),
    (W2 + 0.01, G + V(1.5, -3.7, 1.0), G + V(0, 0.3, 1.7), 24),
    (45.9, G + V(1.6, -3.9, 1.1), G + V(0, 0.3, 1.7), 24),
    (46.7, G + V(2.4, -7.6, 2.4), G + V(-1.2, 0.5, 4.5), 24),
    (49.5, G + V(2.2, -7.2, 2.2), G + V(-0.8, 0.5, 4.0), 24),
    (VO[13][0] + 0.3, G + V(1.9, -6.6, 2.0), G + V(-0.6, 0.4, 3.4), 24),
    (VO[13][1], G + V(1.2, -3.6, 1.9), G + V(0, 0.3, 2.2), 26),
    (VO[14][0] + 0.4, G + V(1.1, -3.5, 1.9), G + V(0, 0.3, 2.15), 26),
    (W3 - 0.01, G + V(1.5, -4.4, 1.4), G + V(0, 0.3, 1.9), 24),
    (W3 + 0.01, SP2 + V(72, -300, 100), SP2 + V(72, 0, 96), 24),
    (TOTAL + 0.2, SP2 + V(62, -322, 98), SP2 + V(68, 0, 95), 24),
]
ANCH = {'E1': SP + V(0, 5.5, 128)}
def cam_at(t):
    def res(p, which):
        if isinstance(p, str):
            return None
        return p
    for i in range(len(CK) - 1):
        a, b = CK[i], CK[i + 1]
        if a[0] <= t <= b[0]:
            k = ss(a[0], b[0], t)
            pa, ta = (ANCH[a[1]] + a[2][0], ANCH[a[1]] + a[2][1]) if isinstance(a[1], str) else (a[1], a[2])
            pb, tb = (ANCH[b[1]] + b[2][0], ANCH[b[1]] + b[2][1]) if isinstance(b[1], str) else (b[1], b[2])
            return lerp(pa, pb, k), lerp(ta, tb, k), a[3] + (b[3] - a[3]) * k
    a = CK[-1]; return a[1], a[2], a[3]
def white_k(t):
    return max([max(0.0, 1 - abs(t - w) / 0.32) ** 2 for w in (W1, W2, W3)])

# ---------------------------------------------------------------- per frame
S1_S = 55.0; S2_S = 51.0
def frame(f):
    t = f / FPS
    place = 'A' if t < W1 else ('S1' if t < W2 else ('G' if t < W3 else 'S2'))
    hide(A_OBJS, place != 'A'); hide(S_OBJS, place not in ('S1', 'S2')); hide(G_OBJS, place != 'G')
    s.view_settings.exposure = 7.0 * white_k(t) + (1.6 if 46.55 < t < 46.75 or 46.85 < t < 46.95 else 0.0)
    for o in (EARTH, STARB, EARTH2): o.hide_render = True
    ATLAS.hide(True); STRONG.hide(True)
    for o in BAR: o.hide_render = True
    for m in STRONGS + PEOPLE:
        for o in m['objs']: o.hide_render = True
    for objs in MBARS:
        for o in objs: o.hide_render = True
    sweat(False, ATLAS.head, t)
    for o in SCALE_P + [NEEDLE]: o.hide_render = not (place == 'A' and 5.6 < t < 14.0)
    if place == 'A':
        # --- Atlas: holding (hook), setting the Earth on the scale, resting, then growing
        a_on = t < 14.0 or 24.2 < t
        if a_on:
            ATLAS.hide(False)
            if t < 5.75:
                C, R = atlas_hold(ATLAS, t, V(0, 0, 0), 1.0, EARTH); EARTH.hide_render = False
                sweat(True, ATLAS.head, t)
            elif t < 14.0:
                ATLAS.place(V(0, 0, 0), math.radians(-6) if t < 7 else math.radians(-20), 1.0)
                k = ss(5.75, 6.7, t)
                ATLAS.body(pelvis_z=0.86 + 0.12 * k, lean=math.radians(16 - 14 * k), head_bow=math.radians(34 - 30 * k), head_turn=math.radians(-25 * ss(9.6, 10.6, t)),
                           brow=math.radians(24 - 30 * k), blink=1.0 if (t % 3.1) > 0.12 else 0.15)
                bpy.context.view_layer.update()
                C0 = ball_center(ATLAS)
                Cs = V(SCX, SCY, 0.27 + 0.7)
                arc = lerp(C0, Cs, k) + V(0, 0, 0.8 * math.sin(math.pi * k))
                EARTH.hide_render = False; EARTH.location = arc; EARTH.scale = (0.7, 0.7, 0.7 - 0.06 * ss(6.6, 6.75, t) * (1 - ss(6.75, 7.1, t)))
                EARTH.rotation_euler = (math.radians(15), 0, 0.25 * t)
                if k < 1:
                    hands = hold_targets(ATLAS, arc, 0.7)
                else:
                    wipe = ss(7.2, 7.6, t) * (1 - ss(8.6, 9.0, t))
                    Rm = ATLAS.root.matrix_world
                    rest = [Rm @ V(-0.5, -0.12, 0.68), Rm @ V(0.5, -0.12, 0.68)]
                    brow_pt = ATLAS.head.matrix_world @ V(0.0, -0.26, 0.22)
                    hands = [rest[0], lerp(rest[1], brow_pt + V(0.12, 0, 0) * math.sin(12 * t), wipe)]
                    hands = [lerp(hold_targets(ATLAS, Cs, 0.7)[i], hands[i], ss(6.7, 7.2, t)) for i in range(2)]
                ATLAS.limbs(hands, [(-0.3 + 0.08 * k, 0, 0.08), (0.3 - 0.08 * k, 0, 0.08)])
                NEEDLE.rotation_euler = (0, math.radians(-40 + 3000 * ss(6.6, 9.4, t) + 8 * math.sin(30 * t) * (t > 6.6)), 0)
            else:
                g = ss(27.3, 29.8, t)
                Sg = 1.0 + 9.0 * g
                ATLAS.place(V(0, 0, 0), 0.0, Sg)
                flex = ss(28.9, 29.6, t)
                ATLAS.body(pelvis_z=1.0, lean=math.radians(-3 * flex), head_bow=math.radians(-6 * flex), brow=math.radians(-10), blink=1.0 if (t % 2.9) > 0.12 else 0.15)
                bpy.context.view_layer.update()
                Rm = ATLAS.root.matrix_world
                down = [Rm @ V(-0.52, -0.1, 0.66), Rm @ V(0.52, -0.1, 0.66)]
                up = [Rm @ V(-0.78, -0.15, 1.9), Rm @ V(0.78, -0.15, 1.9)]
                hands = [lerp(down[i], up[i], flex) for i in range(2)]
                ATLAS.limbs(hands, STAND_FEET, elbow_pole=lambda sd: V(sd * 0.6, 0.2, -1.0) if flex < 0.5 else V(sd * 0.3, 0.3, 1.0))
        # --- the strongman's deadlift
        if 9.6 < t < 14.0:
            STRONG.hide(False)
            for o in BAR: o.hide_render = False
            up = ss(10.6, 11.6, t) * (1 - ss(13.0, 13.35, t))
            STRONG.place(V(SMX, SMY, 0), math.radians(10), 1.0)
            STRONG.body(pelvis_z=0.58 + 0.4 * up, lean=math.radians(-63 * (1 - up)), head_bow=math.radians(-14 * (1 - up)), brow=math.radians(22 * (1 - up) + 10 * up))
            bpy.context.view_layer.update()
            Rm = STRONG.root.matrix_world
            bot = [Rm @ V(-0.2, -0.47, 0.23), Rm @ V(0.2, -0.47, 0.23)]
            top = [Rm @ V(-0.24, -0.41, 0.86), Rm @ V(0.24, -0.41, 0.86)]
            tg = [lerp(bot[i], top[i], up) for i in range(2)]
            hw = STRONG.limbs(tg, [(-0.42, 0.04, 0.08), (0.42, 0.04, 0.08)], elbow_pole=lambda sd: V(sd * 0.5, 0.6, 0), knee_pole=lambda sd: V(sd * 1.0, 0.15, 0))
            bc = (hw[0] + hw[1]) / 2
            if t > 13.0 and up < 0.98:
                bc = V(bc.x, bc.y, max(0.23, bc.z))
            for o, dx in zip(BAR, BAR_OFF):
                o.location = bc + (Rm.to_3x3().normalized() @ V(dx, 0, 0)); o.rotation_euler = (0, math.radians(90), math.radians(10))
        # --- the crowd of strongest men
        if 13.6 < t < 18.2:
            for m, bar in zip(STRONGS, MBARS):
                pop = ss(13.6 + 0.004 * STRONGS.index(m) if False else 13.6 + m['ph'] * 0.12, 14.2 + m['ph'] * 0.12, t)
                if pop <= 0.001: continue
                for o in m['objs']: o.hide_render = False
                for o in bar: o.hide_render = False
                ph = 0.5 - 0.5 * math.cos(2.6 * t + m['ph'])
                m['root'].location = m['pos']; m['root'].scale = (pop, pop, pop)
                m['body'].rotation_euler = (math.radians(-55 * (1 - ph)), 0, 0)
                for piv, sd in m['arms']: piv.rotation_euler = (math.radians(-0 + 55 * (1 - ph) * 0.0), 0, 0)
                bz = m['pos'] + V(0, -0.36 * pop, 0) + V(0, 0, (0.23 + 0.5 * ph) * pop)
                for o, dx in zip(bar, BAR_OFF):
                    o.location = bz + V(dx * pop, 0, 0); o.scale = (BAR[BAR.index(bar[0]) if False else 0].scale[0] * 0 + o.scale[0], o.scale[1], o.scale[2])
                    o.rotation_euler = (0, math.radians(90), 0)
        # --- 8 billion people under a giant Earth
        if 17.9 < t < 24.3:
            EARTH.hide_render = False
            sink = 0.35 * ss(21.6, 22.6, t)
            EARTH.location = EC + V(0, 0, 2.05 + ER_BIG - sink); EARTH.scale = (ER_BIG, ER_BIG, ER_BIG)
            EARTH.rotation_euler = (math.radians(15), 0, 0.05 * t)
            for m in PEOPLE:
                pop = ss(17.9 + 0.3 * (m['ph'] / 6.28), 18.4 + 0.3 * (m['ph'] / 6.28), t)
                if pop <= 0.001: continue
                for o in m['objs']: o.hide_render = False
                d = (m['pos'] - EC); d.z = 0; r_ = d.length
                surf = EC.z + 2.05 + ER_BIG - sink - math.sqrt(max(0.0, ER_BIG ** 2 - r_ ** 2)) if r_ < ER_BIG else 99
                reach = surf < 2.3
                duck = ss(21.6, 22.6, t) if reach else 0.0
                m['root'].location = m['pos'] + V(0, 0, -0.25 * duck); m['root'].scale = (pop, pop, pop * (1 - 0.18 * duck))
                m['body'].rotation_euler = (math.radians(4 * math.sin(6 * t + m['ph'])), 0, 0)
                for piv, sd in m['arms']:
                    piv.rotation_euler = (0, sd * math.radians(-160 + 8 * math.sin(7 * t + m['ph'])), 0)
    elif place == 'S1':
        ATLAS.hide(False); EARTH.hide_render = False
        crush = ss(40.0, 41.4, t)
        sq = (1 + 0.28 * crush + 0.05 * math.sin(14 * t) * crush, 1 + 0.28 * crush, 1 - 0.42 * crush - 0.04 * math.sin(14 * t) * crush)
        ATLAS.place(SP, 0.0, S1_S, sq)
        strain_body(ATLAS, t, 1.0 + 2 * crush)
        bpy.context.view_layer.update()
        hc = ATLAS.spine.matrix_world @ V(0, 0.1, 1.42)
        er = 2.6
        EARTH.location = hc; EARTH.scale = (er, er, er); EARTH.rotation_euler = (math.radians(15), 0, 0.3 * t)
        ANCH['E1'] = hc.copy()
        HALO.hide_render = False; HALO.location = hc; HALO.scale = (6.5, 6.5, 6.5)
        Rr = ATLAS.root.matrix_world.to_3x3().normalized()
        hands = [hc + Rr @ V(-0.17, -0.02, -0.07) * S1_S, hc + Rr @ V(0.17, -0.02, -0.07) * S1_S]
        ATLAS.limbs(hands, SQUAT_FEET)
        sweat(crush > 0.2, ATLAS.head, t, S1_S)
        sunp = SP + V(62, 62, 22)
        SUNB.location = sunp; SUNB.scale = (9, 9, 9); SUNG.location = sunp; SUNG.scale = (16, 16, 16)
        n = len(DOTS)
        for i, d in enumerate(DOTS):
            u = (i + 0.5) / n
            d.location = lerp(hc + (sunp - hc).normalized() * 7, sunp - (sunp - hc).normalized() * 17, u); d.scale = (1.4, 1.4, 1.4)
            d.hide_render = not (ss(34.2, 36.4, t) * n > i)
        MOON.hide_render = True; EARTH2.hide_render = True
        for c in CRAT: c.hide_render = True
    elif place == 'G':
        ATLAS.hide(False)
        swap = t >= 44.55
        ball_ = STARB if swap else EARTH
        ball_.hide_render = False
        relax = ss(VO[14][0] + 1.6, VO[14][0] + 2.6, t)        # "a million times lighter": he straightens up, no sweat
        atlas_hold(ATLAS, t, G, 1.0, ball_, k=0.6 * (1 - 0.85 * relax), relax=relax)
        sweat(relax < 0.4, ATLAS.head, t)
        BOLT.obj.hide_render = not (46.55 < t < 46.98)
        if not BOLT.obj.hide_render:
            jit = [p + V(0.15 * math.sin(40 * t + i), 0, 0) for i, p in enumerate(bolt_curve())]
            BOLT.set(jit, [0.12 - 0.003 * i for i in range(25)])
    else:  # S2: standing on the Earth, holding the sky, halfway to the Moon
        ATLAS.hide(False); EARTH2.hide_render = False; STARB.hide_render = False
        ER = 10.0
        EARTH2.location = SP2; EARTH2.scale = (ER, ER, ER); EARTH2.rotation_euler = (math.radians(15), 0, 0.2 * t)
        ATLAS.place(SP2 + V(0, 0, 8.0 - 0.08 * S2_S), 0.0, S2_S)
        strain_body(ATLAS, t, 0.5)
        bpy.context.view_layer.update()
        C = ball_center(ATLAS); R_ = BALL_R * S2_S
        STARB.location = C; STARB.scale = (R_, R_, R_); STARB.rotation_euler = (math.radians(15), 0, 0.2 * t)
        ATLAS.limbs(hold_targets(ATLAS, C, R_), [(-0.12, 0.0, 0.08), (0.12, 0.0, 0.08)], knee_pole=lambda sd: V(sd * 1.0, -0.5, 0))
        mp = SP2 + V(170, 20, 165)
        MOON.hide_render = False; MOON.location = mp; MOON.scale = (12, 12, 12)
        for i, c in enumerate(CRAT):
            a = i * 1.7; c.hide_render = False
            c.location = mp + V(9.5 * math.cos(a), -6.6 - 0.8 * (i % 2), 5.0 * math.sin(a * 1.3)); c.scale = (2.2, 0.8, 2.2)
        n = len(DOTS)
        for i, d in enumerate(DOTS):
            u = (i + 0.5) / n
            d.location = lerp(SP2 + (mp - SP2).normalized() * 10.5, mp - (mp - SP2).normalized() * 12.5, u); d.scale = (1.7, 1.7, 1.7) if abs(u - 0.5) > 0.02 else (4.0, 4.0, 4.0)
            d.hide_render = not (ss(VO[15][0] + 0.62, VO[15][0] + 2.62, t) * n > i)
        SUNB.hide_render = True; SUNG.hide_render = True; HALO.hide_render = True
    cp, ct, lens = cam_at(t)
    look(cam, cp, ct); cam.data.lens = lens

def check(f):
    """Contact checks: ball vs head/chest, bar vs legs, hands on the ball."""
    t = f / FPS
    msgs = []
    def d_obj(a, b):
        return (a.matrix_world.translation - b.matrix_world.translation).length
    for P, ballobj, nm in ((ATLAS, EARTH, 'atlas/earth'), (ATLAS, STARB, 'atlas/sky')):
        if ballobj.hide_render or P.hands[0].hide_render: continue
        R = ballobj.scale[0]
        hc = P.head.matrix_world @ V(0, 0, 0.12); hr = 0.21 * P.root.scale[2]
        dh = (ballobj.location - hc).length - R - hr
        if dh < 0 and (ballobj.location - P.hands[0].location).length < R * 1.6: msgs.append('%s head into ball by %.3f' % (nm, -dh))
        for h in P.hands:
            gap = (h.location - ballobj.location).length - R - h.scale[0]
            if gap < -0.6 * h.scale[0] and (ballobj.location - P.hands[0].location).length < R * 1.6: msgs.append('%s hand into ball %.3f' % (nm, gap))
    # the strongman: barbell and plates vs legs and belly, arms vs legs
    if not STRONG.hands[0].hide_render and STRONG.leg_pr[0]:
        X = (BAR[1].location - BAR[0].location).normalized(); bc = BAR[0].location
        def near_bar(p, r):
            q = p - bc; a = q.dot(X); rad = (q - X * a).length
            if abs(a) < 0.95 and rad < r + 0.028: return 'bar'
            for off, R in ((0.62, 0.23), (0.71, 0.19)):
                for sd in (-1, 1):
                    if abs(a - sd * off) < 0.04 + r and rad < R + r: return 'plate'
            return None
        Ri = STRONG.root.matrix_world.inverted()
        if '--dbg' in sys.argv: print('DBG bar', tuple(round(x, 2) for x in Ri @ bc), 'shoulder', tuple(round(x, 2) for x in Ri @ STRONG.W(STRONG.spine, (-0.42, 0.02, 0.6))), 'knee', tuple(round(x, 2) for x in Ri @ STRONG.leg_pr[0][0][8]))
        for nm, prs in (('leg', STRONG.leg_pr), ('arm', STRONG.arm_pr)):
            for side, (pts, rad) in enumerate(prs):
                for j, (p, r) in enumerate(zip(pts, rad)):
                    if nm == 'arm' and (p - STRONG.hands[side].location).length < 0.2: continue     # the grip itself
                    hit = near_bar(p, r * 0.9)
                    if hit: msgs.append('strongman %s%d pt%d through %s at %s' % (nm, side, j, hit, tuple(round(x, 2) for x in Ri @ p))); break
        inv = STRONG.spine.matrix_world.inverted()
        for k in range(-10, 11):
            q = inv @ (bc + X * (0.045 * k))
            for c, a in TORSO_BLOBS[:4]:
                if sum(((q[i] - c[i]) / (a[i] + 0.028)) ** 2 for i in range(3)) < 1: msgs.append('bar into strongman body'); break
        for (pa, ra) in STRONG.arm_pr:
            for (pl, rl) in STRONG.leg_pr:
                d = min(((x - y).length - 0.85 * (r1 + r2)) for x, r1 in list(zip(pa, ra))[1:-3] for y, r2 in list(zip(pl, rl))[1:-1])
                if d < 0: msgs.append('strongman arm into leg %.3f' % -d)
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
