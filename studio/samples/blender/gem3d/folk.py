# People for the Gemini 6 Short: heads with a talking mouth, hands with real fingers, two-bone arms, astronauts and flight controllers.
# Everyone faces +x in their own space, up +z, their left is +y.
from toonlib import *
import toonlib as _tl
_prim0, _Tube0 = _tl.prim, _tl.Tube
def prim(kind, *a, **k):
    """Rounder balls and rods than the kit default: close-ups at 1080p showed the facets."""
    if kind in ('sphere', 'cyl'): k['seg'] = int(max(20, k.get('seg', 40) * 1.9)) // 2 * 2 if k.get('seg', 40) < 48 and not k.pop('coarse', False) else k.get('seg', 40)
    k.pop('coarse', None); return _prim0(kind, *a, **k)
class Tube(_Tube0):
    def __init__(self, name, nseg, mat, w=0.04, nring=10, **k): super().__init__(name, nseg, mat, w=w, nring=int(nring * 1.7), **k)

SKIN = toon('skin', '#f7c9a8'); EYE = toon('eye', '#2b2440', amb=1.0); WHITE = toon('teeth', '#ffffff', amb=0.95)
MOUTH = toon('mouthin', '#7a2f45', amb=1.0); LIP = toon('lipline', '#a8566e', amb=1.0)
SUIT = toon('suit', '#e6e6f3'); SUITD = toon('suitseam', '#a9a7c9'); HELM = toon('helmet', '#ffffff'); RING = toon('neckring', '#8f8bb6')
BLK = toon('blk', '#2d2b42', amb=0.95)

def ik(base, target, a, b, pole):
    d = target - base; Ld = min(max(d.length, abs(a - b) + 1e-3), a + b - 1e-4); dr = d.normalized()
    ca = (a * a + Ld * Ld - b * b) / (2 * a * Ld); sa = math.sqrt(max(0.0, 1 - ca * ca))
    pn = pole - dr * pole.dot(dr); pn = pn.normalized() if pn.length > 1e-6 else dr.orthogonal().normalized()
    return base + dr * (a * ca) + pn * (a * sa), base + dr * Ld

def bez(pts, n):
    """Smooth polyline through a, m, b (quadratic, passes near the elbow)."""
    a, m, b = pts; out = []
    for k in range(n + 1):
        u = k / n
        c = m * 2 - (a + b) * 0.5                      # control point so the curve goes through m at u = .5
        c = lerp(m, c, 0.45)
        out.append(a * (1 - u) ** 2 + c * (2 * u * (1 - u)) + b * u * u)
    return out

def dmouth(name, w, h, mat, y0=0.0):
    """A smiling D (flat top, round bottom) in the y-z plane, facing +x."""
    n = 14; vs = [(0, w * math.cos(math.pi * k / n), -h * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return mesh_obj(name, vs, [tuple(range(n + 1))[::-1]], mat, outline=False)

class Head:
    """Face on a ball. mouth: 'line' | 'talk' (open amount) | 'grin' | 'none'."""
    def __init__(self, nm, parent, r=0.155, hair=None, brow='#5e4b3c', loc=(0, 0, 0)):
        self.e = empty(nm + 'head', loc, parent); self.objs = []; self.r = r
        k = r / 0.155
        def add(o): o.parent = self.e; self.objs.append(o); return o
        add(prim('sphere', (0, 0, 0), (r, r, r * 1.04), mat=SKIN, w=0.008, seg=28))
        self.eyes = [add(prim('sphere', (0.138 * k, sd * 0.055 * k, 0.03 * k), (0.012 * k, 0.021 * k, 0.03 * k), mat=EYE, outline=False, seg=14)) for sd in (-1, 1)]
        self.gl = [add(prim('sphere', (0.149 * k, sd * 0.055 * k + 0.006 * k, 0.042 * k), (0.004 * k, 0.007 * k, 0.009 * k), mat=WHITE, outline=False, seg=8)) for sd in (-1, 1)]
        self.brows = [add(prim('cube', (0.132 * k, sd * 0.057 * k, 0.083 * k), (0.005 * k, 0.03 * k, 0.0075 * k), mat=toon(nm + 'brow', brow), outline=False)) for sd in (-1, 1)]
        add(prim('sphere', (0.158 * k, 0, -0.008 * k), (0.02 * k, 0.019 * k, 0.018 * k), mat=SKIN, w=0.004, seg=14))
        self.cheeks = [add(prim('sphere', (0.1235 * k, sd * 0.09 * k, -0.025 * k), (0.006 * k, 0.022 * k, 0.015 * k), rot=(0, 0, sd * 0.62), mat=toon('cheek', '#f2a48f'), outline=False, seg=10)) for sd in (-1, 1)]
        self.line = add(prim('cube', (0.1475 * k, 0, -0.063 * k), (0.004 * k, 0.026 * k, 0.0035 * k), mat=LIP, outline=False))
        self.open = add(prim('sphere', (0.143 * k, 0, -0.066 * k), (0.009 * k, 0.026 * k, 0.02 * k), mat=MOUTH, outline=False, seg=14))
        self.grin = [add(dmouth(nm + 'gr', 0.05 * k, 0.04 * k, MOUTH)), add(prim('cube', (0.1545 * k, 0, -0.054 * k), (0.0015, 0.04 * k, 0.006 * k), mat=WHITE, outline=False))]
        self.grin[0].location = (0.1525 * k, 0, -0.047 * k); self.k = k
        if hair:
            H = toon(nm + 'hair', hair)
            add(prim('sphere', (-0.022 * k, 0, 0.045 * k), (0.152 * k, 0.162 * k, 0.135 * k), mat=H, w=0.007, seg=24))
            add(prim('sphere', (0.075 * k, 0.03 * k, 0.125 * k), (0.07 * k, 0.09 * k, 0.03 * k), mat=H, w=0.006, seg=18))
            for sd in (-1, 1): add(prim('sphere', (0, sd * 0.155 * k, -0.01 * k), (0.022 * k, 0.014 * k, 0.03 * k), mat=SKIN, w=0.005, seg=12))
    def face(self, mouth='line', amt=0.0, blink=0.0, brow=0.0, tilt=0.0, look=(0, 0), happy=False):
        k = self.k
        for i, sd in enumerate((-1, 1)):
            e = self.eyes[i]; op = max(0.12, 1 - blink)
            if happy: op = 0.22
            e.scale = (0.012 * k, 0.021 * k * (1.15 if happy else 1), 0.03 * k * op)
            e.location = ((0.138 - 0.02 * abs(look[0])) * k, sd * 0.055 * k + look[0] * 0.02 * k, 0.03 * k + look[1] * 0.014 * k)
            self.gl[i].hide_render = op < 0.6 or self.eyes[i].hide_render
            self.gl[i].location = (e.location.x + 0.011 * k, e.location.y + 0.006 * k, e.location.z + 0.012 * k)
            z_ = (0.083 + 0.016 * brow) * k; self.brows[i].location.z = z_; self.brows[i].location.x = math.sqrt(max(1e-6, self.r ** 2 - (0.057 * k) ** 2 - (z_ / 1.04) ** 2)) + 0.002; self.brows[i].rotation_euler = (sd * tilt, -math.asin(min(0.95, z_ / self.r)), sd * 0.38)
        hid = self.objs[0].hide_render
        self.line.hide_render = hid or mouth != 'line'
        self.open.hide_render = hid or mouth != 'talk'
        for g in self.grin: g.hide_render = hid or mouth != 'grin'
        self.open.scale = (0.009 * k, (0.02 + 0.012 * amt) * k, (0.006 + 0.024 * amt) * k)

class Hand:
    """Palm at the origin, fingers along +x, palm side -z, thumb on the side*+y side. pose: 'fist' (round a bar along y), 'pinch', 'flat'."""
    def __init__(self, nm, mat, pose, side=1, sc=1.0):
        self.e = empty(nm + 'hand'); self.objs = []; self.pose = pose
        def add(o): o.parent = self.e; self.objs.append(o); return o
        def finger(pts, r):
            t = Tube(nm + 'f', len(pts) - 1, mat, w=0.0045, nring=8); rr = [r] * len(pts); rr[-1] = r * 0.75
            t.set(pts, rr); add(t.obj)
        F = 0.0125
        if pose == 'fist':
            add(prim('sphere', (-0.005, 0, 0.0), (0.046, 0.05, 0.024), mat=mat, w=0.005, seg=18))
            self.grip = V(0.046, 0, -0.036); R = 0.03
            for i in range(4):
                y = side * (0.0375 - 0.025 * i)
                arc = [self.grip + V(R * math.sin(math.radians(a)), 0, R * math.cos(math.radians(a))) for a in range(-10, 231, 24)]
                finger([V(0.012, y, 0.0)] + [V(p.x, y, p.z) for p in arc], F)
            tip = [self.grip + V(R * math.sin(math.radians(a)), 0, R * math.cos(math.radians(a))) for a in (-60, -95, -130, -165)]
            finger([V(-0.02, side * 0.042, -0.006)] + [V(p.x, side * 0.064, p.z) for p in tip], F * 1.1)
        elif pose == 'pinch':                                              # sandwich: index on top (z = +g), thumb below (z = -g), bar between at x ~ 0.09
            self.g = g = 0.0103; ri, rt = 0.0125, 0.0145
            add(prim('sphere', (0.0, 0, 0.018), (0.05, 0.03, 0.047), mat=mat, w=0.005, seg=18))
            finger([V(0.03, 0, 0.026), V(0.055, 0, 0.026), V(0.08, 0, g + ri + 0.001), V(0.1, 0, g + ri), V(0.118, 0, g + ri)], ri)
            for i, (z, L) in enumerate(((0.046, 0.108), (0.066, 0.096))):
                finger([V(0.02, 0, z - 0.004), V(0.055, 0, z + 0.004), V(0.08, 0, z + 0.004), V(L, 0, z)], F)
            finger([V(0.0, 0, -0.01), V(0.03, 0, -g - rt - 0.004), V(0.06, 0, -g - rt), V(0.09, 0, -g - rt), V(0.122, 0, -g - rt)], rt)
        else:
            add(prim('sphere', (0, 0, 0), (0.046, 0.044, 0.02), mat=mat, w=0.005, seg=18))
            for i in range(4):
                y = side * (0.036 - 0.024 * i)
                finger([V(0.02, y, 0), V(0.05, y * 1.1, 0), V(0.075, y * 1.18, -0.004), V((0.092, 0.1, 0.095, 0.08)[i], y * 1.25, -0.01)], F * 0.95)
            finger([V(-0.02, side * 0.03, 0), V(0.01, side * 0.062, -0.003), V(0.035, side * 0.078, -0.006)], F * 1.1)
        if sc != 1.0: self.e.scale = (sc,) * 3
    def at(self, p, x, z):
        """Put the palm at p, fingers along x, back of the hand toward z."""
        x = x.normalized(); y = z.cross(x).normalized(); z = x.cross(y)
        self.e.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()
    def hide(self, h):
        for o in self.objs: o.hide_render = h

class Astronaut:
    """Seated, facing +x. Helmet with the visor open, soft suit, neck ring, a boom mic. Root at the hip."""
    def __init__(self, nm, y, hair_brow):
        self.root = empty(nm, (0, y, 0)); self.objs = []; self.y = y
        def add(o, p=None): o.parent = p or self.root; self.objs.append(o); return o
        add(prim('sphere', (-0.03, 0, 0.0), (0.18, 0.21, 0.17), mat=SUIT, w=0.01, seg=24))
        self.chest = add(prim('sphere', (-0.03, 0, 0.26), (0.17, 0.225, 0.26), mat=SUIT, w=0.01, seg=28))
        for sd in (-1, 1): add(prim('sphere', (-0.03, sd * 0.19, 0.38), (0.095, 0.09, 0.095), mat=SUIT, w=0.009, seg=18))
        add(prim('cube', (0.142, 0.0, 0.24), (0.012, 0.045, 0.03), mat=RING, w=0.006))                         # chest connector box
        add(prim('cyl', (0.155, 0.02, 0.24), (0.014, 0.014, 0.01), rot=(0, math.radians(90), 0), mat=toon('redfit', '#ee7a7a'), w=0.004, seg=14))
        add(prim('cyl', (0.155, -0.02, 0.24), (0.014, 0.014, 0.01), rot=(0, math.radians(90), 0), mat=toon('bluefit', '#6f9fe8'), w=0.004, seg=14))
        add(prim('cyl', (0.0, 0, 0.495), (0.135, 0.135, 0.022), mat=RING, w=0.007, seg=28))
        self.neck = empty(nm + 'nk', (0.0, 0, 0.50), self.root)
        self.shell = add(prim('sphere', (-0.02, 0, 0.215), (0.225, 0.225, 0.232), mat=HELM, w=0.011, seg=36), self.neck)
        self.H = Head(nm, self.neck, r=0.165, brow=hair_brow, loc=(0.088, 0, 0.2)); self.objs += self.H.objs
        # the visor rim: a ring round the face where it comes out of the shell
        n = 40; loop = []
        c = V(-0.02, 0, 0.215); f = V(0.088, 0, 0.2)
        rr = 0.168
        self.rim = Tube(nm + 'rim', n, toon('visorrim', '#5d6391'), w=0.006, nring=8)
        pts = [f + V(0.052, rr * math.cos(2 * math.pi * k / n), rr * 1.03 * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
        self.rim.set(pts, [0.014] * (n + 1)); add(self.rim.obj, self.neck)
        self.mic = Tube(nm + 'mic', 8, BLK, w=0.004, nring=8)
        self.mic.set([lerp(V(0.13, -0.158, 0.13), V(0.27, -0.075, 0.105), k / 8) + V(0.02 * math.sin(math.pi * k / 8), 0, -0.012 * math.sin(math.pi * k / 8)) for k in range(9)], [0.0065] * 7 + [0.012, 0.012])
        add(self.mic.obj, self.neck)
        self.arms = [Tube(nm + 'arm%d' % i, 14, SUIT, w=0.009, nring=14) for i in range(2)]
        self.cuffs = [prim('cyl', (0, 0, 0), (0.044, 0.044, 0.012), mat=RING, w=0.005, seg=18) for _ in range(2)]
        self.legs = [Tube(nm + 'leg%d' % i, 14, SUIT, w=0.01, nring=14) for i in range(2)]
        for i, sd in enumerate((-1, 1)):
            a, m, b = V(0.05, y + sd * 0.1, -0.03), V(0.46, y + sd * 0.12, 0.0), V(0.6, y + sd * 0.12, -0.42)
            self.legs[i].set(bez((a, m, b), 14), [0.105 - 0.03 * k / 14 for k in range(15)])
            self.legs[i].obj.parent = None
        self.objs += [t.obj for t in self.arms + self.legs] + self.cuffs
    def hide(self, h):
        for o in self.objs: o.hide_render = h
    def head(self, pitch=0.0, yaw=0.0, roll=0.0):
        self.neck.rotation_euler = Euler((roll, -pitch, yaw))
    def arm(self, i, wrist, hand_dir, pole):
        """i: 0 right (-y), 1 left (+y). wrist in world space; the forearm arrives along the hand."""
        sd = (-1, 1)[i]
        sh = self.root.matrix_world @ V(-0.02, sd * 0.2, 0.38)
        el, w = ik(sh, wrist, 0.31, 0.30, pole)
        pts = bez((sh, el, w), 14)
        self.arms[i].set(pts, [0.082 - 0.040 * k / 14 for k in range(15)])
        d = (pts[-1] - pts[-3]).normalized()
        self.cuffs[i].location = pts[-1]; self.cuffs[i].rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        return pts, (w - wrist).length

class Controller:
    """1965 mission control: white shirt, thin dark tie, headset, on a swivel chair. Faces +x; root at the floor under the chair."""
    def __init__(self, nm, hair, shirt='#fbfbff', tie='#5c6bb5', glasses=False):
        self.root = empty(nm); self.objs = []; self.nm = nm
        def add(o, p=None): o.parent = p or self.root; self.objs.append(o); return o
        S_ = toon(nm + 'shirt', shirt); P_ = toon('slacks', '#6f6a9a'); C_ = toon('chair', '#7f86c4')
        add(prim('cyl', (0, 0, 0.03), (0.26, 0.26, 0.03), mat=C_, w=0.01, seg=20)); add(prim('cyl', (0, 0, 0.22), (0.035, 0.035, 0.18), mat=BLK, w=0.008, seg=12))
        add(prim('cyl', (0, 0, 0.43), (0.25, 0.25, 0.035), mat=C_, w=0.01, seg=24))
        add(prim('cube', (-0.27, 0, 0.78), (0.025, 0.2, 0.14), mat=C_, w=0.01)); add(prim('cube', (-0.27, 0, 0.56), (0.018, 0.03, 0.12), mat=BLK, w=0.006))
        self.sp = empty(nm + 'sp', (0, 0, 0.55), self.root)
        add(prim('sphere', (0, 0, 0.0), (0.17, 0.19, 0.095), mat=P_, w=0.01, seg=22), self.sp)
        add(prim('sphere', (0, 0, 0.24), (0.15, 0.205, 0.27), mat=S_, w=0.01, seg=26), self.sp)
        add(prim('cyl', (0, 0, 0.5), (0.055, 0.055, 0.05), mat=SKIN, w=0.007, seg=16), self.sp)
        T = toon(nm + 'tie', tie)
        t = Tube(nm + 'tie', 6, T, w=0.004, nring=8)
        zs = [0.45, 0.4, 0.34, 0.27, 0.2, 0.14, 0.09]
        t.set([V(0.15 * math.sqrt(max(0, 1 - ((z - 0.24) / 0.27) ** 2)) + 0.008, 0, z) for z in zs], [0.013, 0.012, 0.016, 0.02, 0.024, 0.026, 0.008]); add(t.obj, self.sp)
        self.nk = empty(nm + 'nk', (0.0, 0, 0.53), self.sp)
        self.H = Head(nm, self.nk, r=0.165, hair=hair, brow=hair, loc=(0.015, 0, 0.155)); self.objs += self.H.objs
        n = 16; band = Tube(nm + 'band', n, BLK, w=0.004, nring=8)
        band.set([V(-0.01, 0.182 * math.cos(math.pi * k / n), 0.165 + 0.198 * math.sin(math.pi * k / n)) for k in range(n + 1)], [0.009] * (n + 1)); add(band.obj, self.nk)
        for sd in (-1, 1): add(prim('cyl', (0.0, sd * 0.182, 0.15), (0.042, 0.042, 0.016), rot=(math.radians(90), 0, 0), mat=BLK, w=0.006, seg=18), self.nk)
        mic = Tube(nm + 'mic', 8, BLK, w=0.0035, nring=8)
        mic.set([lerp(V(0.03, -0.192, 0.13), V(0.205, -0.08, 0.075), k / 8) + V(0.03 * math.sin(math.pi * k / 8), -0.02 * math.sin(math.pi * k / 8), 0) for k in range(9)], [0.0055] * 7 + [0.011, 0.011]); add(mic.obj, self.nk)
        if glasses:
            G = toon('specs', '#2d2b42', amb=1.0)
            for sd in (-1, 1):
                g = Tube(nm + 'gl', 20, G, w=0.002, nring=6, outline=False)
                g.set([V(0.19, sd * 0.06 + 0.036 * math.cos(2 * math.pi * k / 20), 0.187 + 0.034 * math.sin(2 * math.pi * k / 20)) for k in range(21)], [0.0045] * 21); add(g.obj, self.nk)
        self.thighs = []
        for sd in (-1, 1):
            l = Tube(nm + 'leg', 12, P_, w=0.009, nring=12); l.set(bez((V(0.02, sd * 0.09, 0.545), V(0.44, sd * 0.11, 0.53), V(0.42, sd * 0.11, 0.1)), 12), [0.082 - 0.025 * k / 12 for k in range(13)]); add(l.obj)
            add(prim('sphere', (0.47, sd * 0.11, 0.055), (0.12, 0.055, 0.05), mat=BLK, w=0.007, seg=16))
        self.arms = [Tube(nm + 'arm%d' % i, 14, S_, w=0.008, nring=12) for i in range(2)]
        self.hands = [Hand(nm + 'h%d' % i, SKIN, 'flat', side=(1, -1)[i]) for i in range(2)]
        self.objs += [t.obj for t in self.arms] + [o for h in self.hands for o in h.objs]
    def hide(self, h):
        for o in self.objs: o.hide_render = h
    def pose(self, loc, yaw, lean=0.0, head=(0, 0, 0), hands=None):
        """hands: two (pos, fingers dir, back dir, elbow pole) in the chair's own space."""
        self.root.location = loc; self.root.rotation_euler = (0, 0, yaw)
        self.sp.rotation_euler = (0, lean, 0); self.nk.rotation_euler = Euler((head[2], -head[0], head[1]))
        bpy.context.view_layer.update()
        R = self.root.matrix_world; R3 = R.to_3x3()
        self.err = 0
        for i, sd in enumerate((-1, 1)):
            p, x, z, pole = hands[i]
            sh = self.sp.matrix_world @ V(0, sd * 0.185, 0.36)
            pw = R @ p; xw = (R3 @ x).normalized()
            wr = pw - xw * 0.045
            el, w = ik(sh, wr, 0.29, 0.27, R3 @ pole)
            self.arms[i].set(bez((sh, el, w), 14), [0.07 - 0.037 * k / 14 for k in range(15)])
            self.hands[i].at(w + xw * 0.045, xw, R3 @ z); self.err = max(self.err, (w - wr).length)
