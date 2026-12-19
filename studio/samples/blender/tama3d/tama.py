# Tama the stationmaster cat (Kishi Station, Japan). Pastel cel-shaded Short, one continuous shot.
#   python3 tama.py OUTDIR F0 F1 [--scale S] [--samples N] [--only f1,f2,...] [--check]
# Platform top is z = 0; the track runs along x at y = 5.5, 0.9 m below the platform. Tama sits on the ticket-gate post at the
# origin (top z = 0.95), facing -y toward the camera. The old station building stands to the left (x -8..-3).
# Frame one is the present: Tama in her cap, a train pulling in. A white flash goes back to the empty, dying station; then the
# story runs forward: she hops up, gets her hat, her pay, greets riders, draws crowds, and the station turns into a cat's face.
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pastel_toon')); sys.path.insert(0, HERE)
from toonlib import *
import kit
import random
import numpy as np
import cat as CAT

out = sys.argv[1]; F0 = int(sys.argv[2]); F1 = int(sys.argv[3])
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
SC = arg('--scale', 1.0); CHECK = '--check' in sys.argv
ONLY = [int(x) for x in arg('--only', '').split(',') if x]
s = reset(); s.cycles.samples = arg('--samples', 12)
s.render.resolution_x = int(1080 * SC); s.render.resolution_y = int(1920 * SC)
FPS = 30
TM = json.load(open(os.path.join(HERE, 'times.json'))); TOTAL = TM['total']; VO = TM['voice']
W1 = (VO[0][1] + VO[1][0]) / 2          # white flash: today -> the dying station before Tama
rnd = random.Random(5)

sky('#a9d8f5', '#fbe3ec')
SUN = sun((math.radians(52), 0, math.radians(-25)), 3.0)
WORLD_RAMP = [n for n in s.world.node_tree.nodes if n.type == 'VALTORGB'][0]

def beam(o, p, q):
    d = q - p
    o.location = (p + q) / 2
    o.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    o.scale = (o.scale[0], d.length / 2, o.scale[2])

# ---------------------------------------------------------------- countryside, track, platform
prim('cyl', (0, 0, -1.0), (400, 400, 0.1), mat=toon('field', '#bfe6b0', amb=0.88), outline=False, seg=64)
for i in range(14):   # rice paddies beyond the track
    prim('cube', (-60 + 9.5 * i, 22 + 6 * (i % 3), -0.88), (4.4, 2.8, 0.02), mat=toon('paddy%d' % (i % 2), ('#a9dcc0', '#cfe9a8')[i % 2], amb=0.9), outline=False)
for cx, cy, r, c in ((-40, 90, 38, '#a7d8a0'), (10, 110, 46, '#9fd09a'), (60, 95, 34, '#b3dfa6'), (-90, 120, 50, '#a2d39c')):
    prim('sphere', (cx, cy, -8), (r * 1.4, r, r * 0.55), mat=toon('hill', c, amb=0.88), w=0.25, seg=32)
TREE = [toon('tree%d' % i, c) for i, c in enumerate(('#9fd9a8', '#b5e3a1', '#8fcf9f'))]
for i in range(26):
    x = rnd.uniform(-40, 40); y = rnd.uniform(12, 40); r = rnd.uniform(1.4, 2.6)
    prim('cyl', (x, y, -0.9 + r * 0.5), (0.18, 0.18, r * 0.5), mat=toon('trunk', '#c49a7a'), w=0.03, seg=8)
    prim('sphere', (x, y, -0.9 + r * 1.5), (r, r, r * 0.9), mat=TREE[i % 3], w=0.06, seg=16)
prim('cube', (0, 5.5, -0.95), (60, 1.6, 0.1), mat=toon('ballast', '#d6cfe0'), outline=False)
for ry in (4.78, 6.22):
    prim('cube', (0, ry, -0.78), (60, 0.05, 0.08), mat=toon('rail', '#8f88b8'), w=0.01)
for x in np.arange(-58, 58, 1.1):
    prim('cube', (x, 5.5, -0.84), (0.13, 1.1, 0.05), mat=toon('sleeper', '#b9a48e'), outline=False)
prim('cube', (14.5, 5.5, -0.45), (0.25, 1.0, 0.45), mat=toon('bumper', '#f07a7a'), w=0.02)       # end of the line
PLAT = prim('cube', (0, 1.2, -0.46), (16, 3.6, 0.46), mat=toon('platform', '#ece6f2'), w=0.03)
prim('cube', (0, 4.65, 0.005), (16, 0.12, 0.005), mat=toon('edge', '#f6d36b'), outline=False)
# old station building, to the left (its front faces -y)
BLD = empty('bld', (-5.5, 0.2, 0))
BW = [prim('cube', (0, 0, 1.4), (2.6, 1.7, 1.4), mat=toon('bwall', '#f3e6d0'), w=0.04),
      prim('cube', (0, -1.72, 1.0), (0.55, 0.03, 1.0), mat=toon('bdoor', '#b98a66'), w=0.02)]
for wx in (-1.6, 1.6):
    BW.append(prim('cube', (wx, -1.72, 1.6), (0.5, 0.03, 0.45), mat=toon('bwin', '#9fc3e8', amb=0.95), w=0.02))
for o in BW: o.parent = BLD
OLDROOF = prim('cyl', (0, 0, 3.4), (3.9, 2.9, 0.75), rot=(0, 0, math.radians(45)), mat=toon('tile', '#7d86b8'), w=0.05, top=0.06, seg=4); OLDROOF.parent = BLD
OLDROOF.scale = (2.76, 2.05, 0.75)
# the cat-face station (2010): a thatched roof with ears, round window eyes, a little nose
NEW = empty('newroof', (0, 0, 2.7), BLD)
THATCH = toon('thatch', '#dcb987')
NR = [prim('sphere', (0, 0, 0.5), (3.3, 2.4, 1.45), mat=THATCH, w=0.05, seg=40)]
for sd in (-1, 1):
    NR.append(prim('cyl', (sd * 1.9, -0.3, 1.75), (0.8, 0.45, 0.9), rot=(0, sd * math.radians(-14), 0), mat=THATCH, w=0.04, top=0.05, seg=24))
    NR.append(prim('cyl', (sd * 1.9, -0.62, 1.7), (0.45, 0.1, 0.6), rot=(0, sd * math.radians(-14), 0), mat=toon('earin', '#f6a9b8'), outline=False, top=0.05, seg=16))
    NR.append(prim('cyl', (sd * 1.15, -2.3, 0.55), (0.55, 0.55, 0.05), rot=(math.radians(90), 0, 0), mat=toon('eyerim', '#f4cc4f'), w=0.02, seg=32))
    NR.append(prim('cyl', (sd * 1.15, -2.34, 0.55), (0.42, 0.42, 0.05), rot=(math.radians(90), 0, 0), mat=toon('eyeglass', '#43b97f', amb=0.95), w=0.0, outline=False, seg=32))
NR.append(prim('sphere', (0, -2.32, 0.05), (0.25, 0.1, 0.18), mat=toon('bnose', '#f08aa0'), w=0.02, seg=20))
for o in NR: o.parent = NEW
# ticket gate post where Tama sits, a crate beside it, a bench, the name board, lamp posts, weeds (only in the dying years)
GATE = [prim('cube', (0, 0, 0.47), (0.26, 0.21, 0.47), mat=toon('gate', '#c9c2e3'), w=0.015),
        prim('cube', (0, 0, 0.955), (0.3, 0.24, 0.025), mat=toon('gatetop', '#9b8fd0'), w=0.01)]
GATE_TOP = 0.98
CRATE_P = V(0.62, 0.05, 0.0)
CRATE = prim('cube', (0.62, 0.05, 0.36), (0.24, 0.22, 0.36), mat=toon('crate', '#e8c49a'), w=0.012)
prim('cube', (2.6, 2.0, 0.45), (1.1, 0.25, 0.06), mat=toon('bench', '#e8a1a1'), w=0.015)
for bx in (1.7, 3.5):
    prim('cube', (bx, 2.0, 0.22), (0.05, 0.22, 0.22), mat=toon('benchleg', '#8f88b8'), w=0.01)
for bx in (-1.6, 1.6):
    prim('cube', (4.0 + bx * 0.5, 3.6, 1.0), (0.05, 0.05, 1.0), mat=toon('post', '#8f88b8'), w=0.01)
prim('cube', (4.0, 3.6, 2.05), (1.05, 0.05, 0.32), mat=toon('board', '#fbf8f2'), w=0.015)
prim('cube', (4.0, 3.58, 2.05), (1.05, 0.03, 0.08), mat=toon('boardband', '#6f8fd8'), outline=False)
for lx in (-9, 8):
    prim('cyl', (lx, 3.9, 1.6), (0.06, 0.06, 1.6), mat=toon('lamppole', '#8f88b8'), w=0.01, seg=10)
    prim('sphere', (lx, 3.9, 3.3), (0.2, 0.2, 0.15), mat=toon('lampglobe', '#fff3c4', amb=1.0), w=0.01, seg=12)
WEEDS = []
for i in range(40):
    x = rnd.uniform(-12, 12); y = rnd.choice((4.5, -2.3)) + rnd.uniform(-0.05, 0.05)
    WEEDS.append(prim('cyl', (x, y, 0.12), (0.06, 0.06, 0.12 + rnd.uniform(0, 0.1)), mat=TREE[i % 3], w=0.008, top=0.05, seg=6))

# ---------------------------------------------------------------- the train (one pastel car)
TRAIN = empty('train')
TBODY = toon('trainbody', '#fbf3ea'); TSTRIPE = toon('trainstripe', '#ec7d7d'); TWIN = toon('trainwin', '#9fc3e8', amb=0.95)
TP = [prim('cube', (0, 0, 0.75), (8.0, 1.35, 1.55), mat=TBODY, w=0.04),
      prim('cube', (0, -1.36, 0.25), (8.0, 0.02, 0.15), mat=TSTRIPE, outline=False),
      prim('cube', (0, 0, 2.38), (7.8, 1.2, 0.1), mat=toon('trainroof', '#c9c2e3'), w=0.03)]
for k in range(7):
    TP.append(prim('cube', (-6.3 + 2.1 * k, -1.37, 1.15), (0.7, 0.02, 0.45), mat=TWIN, w=0.01))
TDOORS = []
for dx in (-4.2, 4.2):
    TDOORS.append(prim('cube', (dx, -1.37, 0.65), (0.55, 0.02, 0.95), mat=toon('traindoor', '#d9d2ea'), w=0.01))
for o in TP + TDOORS: o.parent = TRAIN
def train_x(t):
    if t < W1: return 7.0 * (1 - ss(0.0, 2.4, t))                               # already sliding in behind her on frame one
    if t < VO[2][0] + 0.6: return lerp(V(-24, 0, 0), V(24, 0, 0), ss(W1 + 0.05, VO[2][0] + 0.6, t)).x   # an empty train rattles past
    if t < VO[5][0] - 0.2: return 60.0                                           # gone
    return 18.0 * (1 - ss(VO[5][0] - 0.2, VO[5][0] + 1.6, t))                    # pulls in again, stops at x = 0

# ---------------------------------------------------------------- people
SKIN = toon('skin', '#f7c9a8'); PANTS = toon('pants', '#6f6a9a'); SHOE = toon('shoe', '#4b4466'); EYE = toon('eye', '#2b2440', amb=1.0)
PHONE = toon('phone', '#3b3346', amb=1.0); FLASH = toon('flash', '#ffffff', amb=1.0, glow=4.0)
class Person:
    def __init__(self, name, coat, hatc=None, cap=False, hair=None, phone=False):
        self.root = empty(name)
        self.hip = empty(name + 'h', (0, 0, 0.95), self.root)
        self.torso = empty(name + 't', (0, 0, 0), self.hip)
        self.objs = []
        def add(o, par): o.parent = par; self.objs.append(o); return o
        add(prim('sphere', (0, 0, 0.3), (0.23, 0.17, 0.36), mat=coat, w=0.012, seg=20), self.torso)
        add(prim('cyl', (0, 0, -0.08), (0.24, 0.18, 0.16), mat=coat, w=0.012, top=0.9, seg=20), self.torso)
        self.head = empty(name + 'hd', (0, 0, 0.78), self.torso)
        add(prim('sphere', (0, 0, 0), (0.15, 0.15, 0.16), mat=SKIN, w=0.011, seg=20), self.head)
        if hair: add(prim('sphere', (0, 0.02, 0.05), (0.155, 0.155, 0.13), mat=toon(name + 'hair', hair), w=0.01, seg=20), self.head)
        if cap:
            H = toon(name + 'cap', hatc)
            add(prim('cyl', (0, 0.005, 0.12), (0.16, 0.16, 0.06), mat=H, w=0.01, top=1.1, seg=20), self.head)
            add(prim('cube', (0, -0.15, 0.08), (0.12, 0.07, 0.012), mat=toon('capbrim', '#2e3050'), w=0.008), self.head)
            add(prim('sphere', (0, -0.16, 0.13), (0.025, 0.01, 0.02), mat=toon('capgold', '#f4cc4f', amb=0.95), w=0.004, seg=10), self.head)
        for sd in (-1, 1):
            add(prim('sphere', (sd * 0.055, -0.135, 0.02), (0.022, 0.012, 0.03), mat=EYE, outline=False, seg=10), self.head)
        add(prim('sphere', (0, -0.142, -0.05), (0.035, 0.012, 0.014), mat=toon('smile', '#d9707c'), outline=False, seg=10), self.head)
        self.legs = []
        for sd in (-1, 1):
            pv = empty(name + 'l', (sd * 0.1, 0, 0.95), self.root)
            add(prim('cyl', (0, 0, -0.45), (0.075, 0.075, 0.45), mat=PANTS, w=0.01, seg=12), pv)
            add(prim('sphere', (0, -0.05, -0.9), (0.08, 0.13, 0.06), mat=SHOE, w=0.008, seg=12), pv)
            self.legs.append(pv)
        self.arms = []
        for sd in (-1, 1):
            pv = empty(name + 'a', (sd * 0.27, 0, 0.56), self.torso)
            add(prim('cyl', (0, 0, -0.25), (0.062, 0.062, 0.25), mat=coat, w=0.01, seg=12), pv)
            add(prim('sphere', (0, 0, -0.53), (0.065, 0.065, 0.065), mat=SKIN, w=0.008, seg=12), pv)
            self.arms.append(pv)
        self.phone = None; self.flash = None
        if phone:
            self.phone = add(prim('cube', (0, -0.04, -0.6), (0.045, 0.012, 0.08), mat=PHONE, w=0.004), self.arms[1])
            self.flash = add(prim('sphere', (0, -0.06, -0.55), (0.03, 0.01, 0.03), mat=FLASH, outline=False, seg=8), self.arms[1])
    def hide(self, h):
        for o in self.objs: o.hide_render = h
    def place(self, loc, yaw):
        self.root.location = loc; self.root.rotation_euler = (0, 0, yaw)
    def rest(self):
        for a in self.legs: a.rotation_euler = (0, 0, 0)
        self.arms[0].rotation_euler = (0, 0, math.radians(-6)); self.arms[1].rotation_euler = (0, 0, math.radians(6))
        self.hip.location = (0, 0, 0.95); self.torso.rotation_euler = (0, 0, 0); self.head.rotation_euler = (0, 0, 0)
    def walk(self, t, amt=1.0):
        c = math.sin(7.5 * t) * amt
        self.legs[0].rotation_euler = (math.radians(26 * c), 0, 0); self.legs[1].rotation_euler = (math.radians(-26 * c), 0, 0)
        self.arms[0].rotation_euler = (math.radians(-20 * c), 0, math.radians(-6)); self.arms[1].rotation_euler = (math.radians(20 * c), 0, math.radians(6))
        self.hip.location = (0, 0, 0.95 + 0.03 * abs(c))
def yaw_to(a, b):
    d = b - a; return math.atan2(d.y, d.x) + math.pi / 2

TAMA = CAT.Cat('tama')
TAMA_P = V(0, 0, GATE_TOP)
PRES = Person('pres', toon('uniform', '#4a5a9e'), hatc='#4a5a9e', cap=True)          # the railway's president
RIDERS = [Person('r%d' % i, toon('rc%d' % i, c), hair=h, phone=ph) for i, (c, h, ph) in enumerate(
    (('#f39fb6', '#5e4b3c', False), ('#8fc7e8', '#2e2a36', True), ('#f4c48f', '#7a5a44', False), ('#9fd9b9', '#2e2a36', True),
     ('#c9a8e8', '#5e4b3c', True), ('#e8a8a8', '#2e2a36', True), ('#a8c8f0', '#7a5a44', True), ('#f6d6a0', '#2e2a36', True)))]
# where everyone stands: the riders form a loose half-ring in front of the gate (never closer than 0.9 m to it)
RING = [V(-0.95, 0.95, 0), V(1.05, 1.0, 0), V(-0.35, 1.75, 0), V(0.45, 1.85, 0), V(-1.6, 0.35, 0), V(1.75, 0.45, 0), V(-1.95, 1.35, 0), V(1.95, 1.45, 0)]

# ---------------------------------------------------------------- pay, coins
CANS = []
for i, (dx, dy, dz) in enumerate(((-0.08, -0.05, 0), (0.08, -0.05, 0), (0.0, 0.08, 0), (0.0, -0.0, 0.1), (-0.07, 0.03, 0.2), (0.07, 0.03, 0.2))):
    c = empty('can%d' % i, (CRATE_P.x + dx, CRATE_P.y + dy, 0.72 + dz))
    for o in (prim('cyl', (0, 0, 0.05), (0.07, 0.07, 0.05), mat=toon('tin', '#dcd8ea'), w=0.005, seg=20),
              prim('cyl', (0, 0, 0.05), (0.072, 0.072, 0.03), mat=toon('canlabel', '#f39fb6'), w=0.0, outline=False, seg=20),
              prim('sphere', (0, -0.07, 0.05), (0.025, 0.004, 0.012), mat=toon('canfish', '#8fc7e8'), outline=False, seg=10)):
        o.parent = c
    CANS.append(dict(e=c, t0=VO[4][0] + 0.55 + 0.11 * i, base=c.location.copy()))
COINS = []
GOLD = toon('coin', '#f4cc4f', amb=0.95, glow=0.3)
for i in range(16):
    o = prim('cyl', (0, 0, -9), (0.05, 0.05, 0.007), rot=(math.radians(90), 0, 0), mat=GOLD, w=0.004, seg=20)
    COINS.append(dict(o=o, t0=VO[6][0] + 1.6 + 0.12 * i, dx=rnd.uniform(-0.9, 0.9), vy=rnd.uniform(-0.5, -0.2), vz=rnd.uniform(2.6, 3.4), sp=rnd.uniform(8, 14)))

cam = camera(40); cam.data.clip_end = 2000

# ---------------------------------------------------------------- the dying years: a duller, cooler look
_DAYCOL = {}
SKIP = {'flash', '_outline', 'coin', 'lampglobe'}
for m in bpy.data.materials:
    if not m.use_nodes or m.name in SKIP or m.name == 'fur': continue
    ns = [n for n in m.node_tree.nodes if n.type in ('EMISSION', 'BSDF_TOON')]
    _DAYCOL[m.name] = [(n, tuple(n.inputs[0].default_value)) for n in ns]
DULL = (0.78, 0.8, 0.88)
def set_dull(k):
    g = tuple(1 + (c - 1) * k for c in DULL)
    for name, lst in _DAYCOL.items():
        for n, c in lst:
            lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
            cc = [c[i] + (lum - c[i]) * 0.45 * k for i in range(3)]
            n.inputs[0].default_value = (cc[0] * g[0], cc[1] * g[1], cc[2] * g[2], c[3])
    top = Vector(hexcol('#a9d8f5')).lerp(Vector(hexcol('#b8c2d6')), k); hor = Vector(hexcol('#fbe3ec')).lerp(Vector(hexcol('#dfe0ea')), k)
    WORLD_RAMP.color_ramp.elements[0].color = (*hor, 1); WORLD_RAMP.color_ramp.elements[1].color = (*top, 1)
    SUN.data.energy = 3.0 - 0.8 * k
def dull_k(t):
    if t < W1: return 0.0
    return 1.0 - ss(VO[3][0] - 0.2, VO[3][0] + 1.2, t)      # colour comes back when she becomes stationmaster

# ---------------------------------------------------------------- camera
CK = [
    (0.0, V(0.36, -1.08, 1.22), V(0.0, 0.3, 1.16), 40),
    (W1 - 0.01, V(0.3, -0.98, 1.21), V(0.0, 0.3, 1.16), 40),
    (W1 + 0.01, V(3.2, -6.5, 2.3), V(0.2, 2.5, 0.9), 30),
    (VO[2][0] + 1.0, V(2.9, -6.0, 2.2), V(0.2, 2.5, 0.9), 30),
    (VO[2][1] - 0.2, V(0.9, -2.5, 1.45), V(0.1, 0.3, 1.0), 34),
    (VO[3][0] + 0.5, V(0.55, -2.1, 1.5), V(-0.25, 0.25, 1.25), 34),
    (VO[3][1] - 0.1, V(0.5, -1.9, 1.45), V(-0.15, 0.2, 1.2), 36),
    (VO[4][0] + 0.3, V(0.85, -1.7, 1.35), V(0.3, 0.1, 1.0), 36),
    (VO[4][1], V(0.8, -1.65, 1.3), V(0.3, 0.1, 1.0), 38),
    (VO[5][0] + 0.6, V(1.0, -3.6, 1.7), V(0.0, 0.4, 1.05), 32),
    (VO[6][0] + 0.2, V(1.1, -4.6, 1.9), V(0.0, 0.3, 1.1), 30),
    (VO[6][1] - 0.1, V(0.9, -4.3, 1.85), V(0.0, 0.3, 1.1), 30),
    (VO[7][0] + 0.9, V(-1.5, -11.5, 3.2), V(-4.2, 0.5, 2.6), 26),
    (VO[7][1] - 0.1, V(-1.7, -11.0, 3.1), V(-4.2, 0.5, 2.6), 26),
    (VO[8][0] + 0.5, V(0.34, -1.05, 1.22), V(0.0, 0.3, 1.16), 40),
    (TOTAL + 0.2, V(0.32, -1.0, 1.21), V(0.0, 0.3, 1.16), 40),
]
def cam_at(t):
    for a, b in zip(CK[:-1], CK[1:]):
        if a[0] <= t <= b[0]:
            k = ss(a[0], b[0], t)
            return lerp(a[1], b[1], k), lerp(a[2], b[2], k), a[3] + (b[3] - a[3]) * k
    a = CK[-1]; return a[1], a[2], a[3]
def white_k(t): return max(0.0, 1 - abs(t - W1) / 0.28) ** 2

# ---------------------------------------------------------------- per frame
BLINKS = [1.1, 4.2, 7.0, 10.3, 14.9, 19.4, 21.6, 24.8, 29.2, 33.4]
def hat_on(t): return t < W1 or t > VO[3][0] + 2.4
def frame(f):
    t = f / FPS
    set_dull(dull_k(t))
    s.view_settings.exposure = 7.0 * white_k(t)
    TRAIN.location = (train_x(t), 5.5, -0.9)
    for d in TDOORS: d.hide_render = (t < W1 and t > 2.5) or (t > VO[5][0] + 1.8)        # doors open once it stops
    for w_ in WEEDS: w_.hide_render = not (W1 < t < VO[3][0] + 0.6)
    # the station turns into a cat's face
    k7 = ss(VO[7][0] + 0.4, VO[7][0] + 1.4, t)
    pop = k7 * (1 + 0.18 * math.sin(math.pi * k7) )
    OLDROOF.hide_render = k7 > 0.5
    NEW.scale = (max(0.001, pop),) * 3
    NEW.hide_render = k7 <= 0.0
    for o in NR: o.hide_render = k7 <= 0.01
    # ---- Tama
    present = t < W1
    hop = ss(VO[2][0] + 1.9, VO[2][0] + 2.5, t)                      # hops up onto the gate post
    if present or t > VO[2][0] + 2.5:
        pos = TAMA_P.copy(); vis = True
    elif t < VO[2][0] + 1.0:
        pos = V(1.3, 0.9, 0.0); vis = False
    else:
        pk = ss(VO[2][0] + 1.0, VO[2][0] + 1.9, t)                   # pads out from behind the crate, then hops
        a_ = V(1.3, 0.9, 0.0); b_ = V(0.62, 0.55, 0.0)
        pos = lerp(a_, b_, pk) if hop <= 0 else lerp(b_, TAMA_P, hop) + V(0, 0, 0.55 * math.sin(math.pi * hop))
        vis = True
    TAMA.root.location = pos
    TAMA.hide(not vis)
    yaw = 0.0
    if not present and t < VO[2][0] + 2.5: yaw = math.atan2(-(TAMA_P - pos).x, (TAMA_P - pos).y) if (TAMA_P - pos).length > 0.05 else 0.0
    TAMA.root.rotation_euler = (0, 0, yaw * (1 - ss(VO[2][0] + 2.3, VO[2][0] + 2.6, t)))
    look = (0.12 * math.sin(0.7 * t), -0.04)
    if t < W1: look = (-0.45 + 0.5 * ss(0.0, 0.7, t), -0.04 - 0.08 * math.sin(math.pi * min(1.0, t / 0.7)))   # snaps her head round to us
    happy = 0.0
    if VO[3][0] + 0.6 < t < VO[3][1] + 0.2: look = (0.35 * ss(VO[3][0] + 0.6, VO[3][0] + 1.2, t), -0.28)   # looks up at the president
    if VO[3][0] + 2.6 < t < VO[3][1]: happy = 1.0                                                      # happy squint with her new hat
    if VO[4][0] + 0.5 < t < VO[4][1] + 0.2: look = (-0.75, 0.12)                                       # eyes on the cans
    if VO[6][0] < t < VO[7][0]: look = (0.25 * math.sin(1.6 * t), -0.1)
    if t > VO[8][0]: look = (0.05, -0.02); happy = 1.0 if t > VO[8][0] + 0.9 else 0.0
    bl = CAT.blink_at(t, BLINKS)
    wave = ss(VO[5][0] + 1.6, VO[5][0] + 2.0, t) * (1 - ss(VO[5][1] - 0.2, VO[5][1] + 0.2, t)) + \
           ss(VO[8][0] + 0.3, VO[8][0] + 0.7, t)
    ear = 1.0 if (int(t * 3) % 7 == 0 or (0.0 <= t < 0.25)) else 0.0
    TAMA.pose(t, look=look, blink=bl, ear=ear, hat=True, wave=min(1.0, wave), happy=happy > 0.5)
    # ---- the hat: on in today's shot; gone in the old days; the president lowers it onto her head
    H = TAMA.hat
    rest = V(0.0, 0.01, 0.092)
    if hat_on(t):
        H.location = rest
        for o in TAMA.hat_parts: o.hide_render = not vis
    elif t > VO[3][0]:
        for o in TAMA.hat_parts: o.hide_render = False
        bpy.context.view_layer.update()
        hand = PRES.arms[1].matrix_world @ V(0, 0, -0.6)
        hl = TAMA.head.matrix_world.inverted() @ hand
        k = ss(VO[3][0] + 1.6, VO[3][0] + 2.4, t)
        H.location = lerp(hl + V(0, 0, -0.04), rest, k)
    else:
        for o in TAMA.hat_parts: o.hide_render = True
    # ---- the president: walks in with the hat, lowers it, steps back
    pres_on = VO[3][0] - 0.3 < t < VO[4][0] + 0.2
    PRES.hide(not pres_on)
    if pres_on:
        a_ = V(-3.0, -0.4, 0); b_ = V(-0.62, -0.28, 0)
        wk = ss(VO[3][0] - 0.3, VO[3][0] + 1.1, t)
        back = ss(VO[3][0] + 2.6, VO[3][1], t)
        p = lerp(a_, b_, wk) + V(-0.4 * back, -0.2 * back, 0)
        PRES.rest()
        if 0.02 < wk < 0.98: PRES.walk(t)
        PRES.place(p, yaw_to(p, TAMA_P) if wk > 0.9 else yaw_to(a_, b_))
        reach = ss(VO[3][0] + 1.0, VO[3][0] + 1.5, t) * (1 - back)
        PRES.arms[1].rotation_euler = (math.radians(-95 * reach), 0, math.radians(-25 * reach + 6))
        PRES.torso.rotation_euler = (math.radians(14 * reach), 0, 0)
        PRES.head.rotation_euler = (math.radians(14 * reach), 0, 0)
    # ---- pay: cat food cans pop onto the crate
    for c in CANS:
        k = ss(c['t0'], c['t0'] + 0.25, t)
        sq = 1 + 0.25 * math.sin(math.pi * k) if k < 1 else 1.0
        c['e'].scale = (max(0.001, k * sq), max(0.001, k * sq), max(0.001, k / sq if k > 0 else 0.001))
        c['e'].hide_render = k <= 0.0 or (W1 < t < VO[4][0]) or t < W1
    # ---- riders: off the train, past the gate, waving; later a crowd with phones
    for i, R in enumerate(RIDERS):
        R.rest()
        on = (t < W1 and i < 2) or (t > VO[5][0] + 1.2 and (i < 4 or t > VO[6][0] - 0.3)) and not (t > VO[7][0] + 1.2)
        R.hide(not on)
        if not on: continue
        start = V(-3.5 + 1.0 * i, 3.6, 0) if i < 4 else V(-6.5 if i % 2 == 0 else 6.5, (-0.4, -0.5, -1.5, -1.4)[i - 4], 0)
        t0 = (0.6 + 0.4 * i) if t < W1 else (VO[5][0] + 1.6 + 0.65 * (i % 4) if i < 4 else VO[6][0] - 0.4 + 0.55 * (i - 4))
        goal = RING[i]
        k = ss(t0, t0 + 2.2, t)
        # walk around the gate and crate, never through them: via a side point beside the gate
        way = V((1.75 if goal.x > 0 else -1.6) + (0.55 if goal.x > 0 else -0.55) * (i // 2 % 2), 0.7, 0)
        if start.y > 0.5 and goal.y < 0.5:
            p = lerp(start, way, min(1.0, k / 0.5)) if k < 0.5 else lerp(way, goal, (k - 0.5) / 0.5)
            nxt = way if k < 0.5 else goal
        else:
            p = lerp(start, goal, k); nxt = goal
        R.place(p, yaw_to(p, nxt) if k < 0.97 else yaw_to(goal, TAMA_P))
        if 0.02 < k < 0.97: R.walk(t + i)
        if k >= 0.97:
            wv = math.sin(6 * t + i)
            if R.phone is not None and t > VO[6][0]:
                R.arms[1].rotation_euler = (math.radians(-100), 0, math.radians(-10))
                R.flash.hide_render = not (int((t + 0.37 * i) * 2.5) % 3 == 0 and ((t + 0.37 * i) * 2.5) % 1 < 0.2)
            else:
                R.arms[1].rotation_euler = (math.radians(-140), 0, math.radians(20 + 18 * wv))     # waving hello
                if R.flash: R.flash.hide_render = True
        elif R.flash: R.flash.hide_render = True
    # ---- yen: coins pop up out of the crowd's pockets
    for C_ in COINS:
        u = t - C_['t0']
        if u < 0 or u > 1.2 or not (VO[6][0] < t < VO[7][0] + 0.6): C_['o'].location = (0, 0, -9); continue
        C_['o'].location = (C_['dx'] * 1.6, 1.2 - C_['vy'] * u, 1.3 + C_['vz'] * u - 4.9 * u * u)
        C_['o'].rotation_euler = (math.radians(90), C_['sp'] * u, 0)
        k_ = 1.0 if u < 1.0 else (1.2 - u) * 5
        C_['o'].scale = (0.05 * k_, 0.05 * k_, 0.007 * k_)
    cp, ct, lens = cam_at(t)
    look_(cp, ct); cam.data.lens = lens
def look_(cp, ct): look(cam, cp, ct)

def check(f):
    """Contact: Tama sits on the post; riders keep clear of the gate, the crate and each other; the hat ends on her head."""
    t = f / FPS; m = []
    bpy.context.view_layer.update()
    if not TAMA.all[0].hide_render and (t < W1 or t > VO[2][0] + 2.6):
        if abs(TAMA.root.location.z - GATE_TOP) > 0.005: m.append('tama off the post')
    for i, R in enumerate(RIDERS):
        if R.objs[0].hide_render: continue
        p = R.root.location
        if math.hypot(p.x, p.y) < 0.62: m.append('rider %d into the gate' % i)
        if math.hypot(p.x - CRATE_P.x, p.y - CRATE_P.y) < 0.55: m.append('rider %d into the crate' % i)
        for j, Q in enumerate(RIDERS[i + 1:], i + 1):
            if not Q.objs[0].hide_render and (Q.root.location - p).length < 0.55: m.append('riders %d/%d overlap' % (i, j))
    if not PRES.objs[0].hide_render:
        p = PRES.root.location
        if math.hypot(p.x, p.y) < 0.5: m.append('president into the gate')
    if hat_on(t) and (TAMA.hat.location - V(0.0, 0.01, 0.092)).length > 0.001: m.append('hat off her head')
    return m

frames = ONLY if ONLY else range(F0, F1)
for f in frames:
    frame(f)
    if CHECK:
        mm = check(f)
        if mm: print('CHECK', f, mm, flush=True)
        continue
    s.frame_current = f
    s.render.filepath = os.path.join(out, 'f_%05d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('frame', f, flush=True)
