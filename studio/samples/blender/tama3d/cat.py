# Tama, the calico stationmaster cat, as a cute pastel-toon puppet.
# Front of the cat is -y. Sitting height about 0.45 m to the ear tips (chibi: big head, big eyes, short legs).
# Fur colour comes from a per-vertex colour ('fur') painted by PATTERN below, so the calico patches can be tuned in one place.
import math
import numpy as np
import bpy
from mathutils import Vector
def V(x, y, z): return Vector((x, y, z))
import kit
from kit import prim, mesh_obj, toon, hexcol
from toonlib import Tube, empty, lerp

WHITE, ORANGE, BLACK = hexcol('#fbf6ef'), hexcol('#ee9a45'), hexcol('#35303d')
PINK = '#f6a9b8'

def fur_mat():
    """Toon shading like kit.toon, but the colour comes from the vertex colour 'fur'."""
    if 'fur' in kit._mats: return kit._mats['fur']
    a = kit.AMB
    shk = tuple(a * (0.55 + 0.45 * t) for t in kit.SHADOW_TINT)
    m = bpy.data.materials.new('fur'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'fur'; at.attribute_type = 'GEOMETRY'
    m1 = N.new('ShaderNodeVectorMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = shk
    m2 = N.new('ShaderNodeVectorMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = tuple((1 - k) * kit.LIT_GAIN for k in shk)
    L.new(at.outputs['Vector'], m1.inputs[0]); L.new(at.outputs['Vector'], m2.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.0; L.new(m1.outputs[0], em.inputs[0])
    tb = N.new('ShaderNodeBsdfToon'); tb.component = 'DIFFUSE'; tb.inputs['Size'].default_value = 0.74; tb.inputs['Smooth'].default_value = 0.0
    L.new(m2.outputs[0], tb.inputs['Color'])
    add = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], add.inputs[0]); L.new(tb.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out.inputs[0])
    kit._mats['fur'] = m
    return m

# ---------------------------------------------------------------- the calico pattern
# Each patch: (parts it may touch, centre in cat space, radii, colour). Later patches paint over earlier ones.
# Edges get a little wobble so they read as fur patches, not perfect ovals.
PATTERN = [
    # head: an orange cap over the cat's right side and a black cap over its left side, split by a thin white blaze
    (('head', 'ear', 'cheek'), (-0.075, -0.01, 0.43), (0.11, 0.13, 0.085), ORANGE),
    (('head', 'ear', 'cheek'), (0.075, -0.01, 0.43), (0.11, 0.13, 0.085), BLACK),
    (('head', 'cheek'), (-0.105, -0.03, 0.35), (0.05, 0.07, 0.05), ORANGE),
    (('head', 'cheek'), (0.105, -0.03, 0.35), (0.05, 0.07, 0.05), BLACK),
    (('head',), (0.0, -0.06, 0.40), (0.014, 0.08, 0.05), WHITE),        # the white blaze between the eyes
    (('head',), (0.0, 0.07, 0.42), (0.06, 0.06, 0.06), BLACK),          # back of the head
    # body: a black saddle with orange islands, an orange patch on one haunch, a black one on the other
    (('body',), (0.0, 0.11, 0.24), (0.13, 0.08, 0.1), BLACK),
    (('body',), (-0.05, 0.12, 0.2), (0.05, 0.06, 0.05), ORANGE),
    (('body',), (0.06, 0.1, 0.28), (0.04, 0.05, 0.035), ORANGE),
    (('haunch', 'body'), (-0.1, 0.06, 0.08), (0.06, 0.08, 0.06), ORANGE),
    (('haunch', 'body'), (0.1, 0.07, 0.09), (0.055, 0.07, 0.05), BLACK),
    # front legs: one orange, one black mark high on the inside; together they make her heart
    (('leg',), (-0.03, -0.1, 0.11), (0.03, 0.04, 0.035), ORANGE),
    (('leg',), (0.03, -0.1, 0.11), (0.03, 0.04, 0.035), BLACK),
]
def paint(o, part, root_inv):
    me = o.data
    if 'fur' not in me.attributes: me.attributes.new('fur', 'FLOAT_COLOR', 'POINT')
    mw = root_inv @ o.matrix_world
    cols = []
    for v in me.vertices:
        p = mw @ v.co
        c = WHITE
        for parts, cen, rad, col in PATTERN:
            if part not in parts: continue
            d = math.sqrt(((p.x - cen[0]) / rad[0]) ** 2 + ((p.y - cen[1]) / rad[1]) ** 2 + ((p.z - cen[2]) / rad[2]) ** 2)
            d += 0.12 * math.sin(p.x * 90 + p.z * 70) * math.sin(p.y * 80)
            if d < 1.0: c = col
        cols += [c[0], c[1], c[2], 1.0]
    me.attributes['fur'].data.foreach_set('color', cols)

def tail_col(k):
    """Along the tail from the base (0) to the tip (1): orange with black bands, black tip."""
    if k > 0.85: return BLACK
    return BLACK if int(k * 7) % 2 == 1 else ORANGE

class Cat:
    def __init__(self, name='tama'):
        F = fur_mat()
        self.root = empty(name)
        self.bodyp = empty(name + '_b', (0, 0, 0), self.root)
        self.head = empty(name + '_h', (0, -0.035, 0.335), self.bodyp)
        self.parts = []
        def add(o, par, part=None):
            o.parent = par; self.parts.append((o, part)); return o
        W = 0.006
        add(prim('sphere', (0, 0.02, 0.15), (0.115, 0.13, 0.15), mat=F, w=W, seg=128), self.bodyp, 'body')
        add(prim('sphere', (0, -0.075, 0.2), (0.085, 0.06, 0.085), mat=F, w=W, seg=64), self.bodyp, 'body')       # chest fluff
        self.paw = empty(name + '_paw', (-0.042, -0.097, 0.15), self.bodyp)
        for sd in (-1, 1):
            add(prim('sphere', (sd * 0.085, 0.05, 0.07), (0.065, 0.1, 0.07), mat=F, w=W, seg=96), self.bodyp, 'haunch')
            par = self.paw if sd < 0 else self.bodyp
            off = V(0.042, 0.097, -0.15) if sd < 0 else V(0, 0, 0)
            add(prim('sphere', tuple(V(sd * 0.042, -0.097, 0.075) + off), (0.036, 0.036, 0.082), mat=F, w=W, seg=48), par, 'leg')
            add(prim('sphere', tuple(V(sd * 0.042, -0.112, 0.016) + off), (0.038, 0.05, 0.026), mat=F, w=W, seg=32), par, 'leg')
            add(prim('sphere', (sd * 0.11, -0.03, 0.016), (0.035, 0.055, 0.024), mat=F, w=W, seg=20), self.bodyp, 'haunch')
        # head
        add(prim('sphere', (0, 0, 0), (0.125, 0.108, 0.104), mat=F, w=W, seg=128), self.head, 'head')
        for sd in (-1, 1):
            add(prim('sphere', (sd * 0.07, -0.05, -0.04), (0.06, 0.05, 0.045), mat=F, w=W, seg=64), self.head, 'cheek')
        add(prim('sphere', (0, -0.088, -0.035), (0.042, 0.03, 0.03), mat=F, w=W, seg=24), self.head, 'cheek')     # muzzle
        self.ears = []
        PINKM = toon('catpink', PINK)
        for sd in (-1, 1):
            ep = empty(name + '_e', (sd * 0.07, 0.005, 0.07), self.head)
            ep.rotation_euler = (0, sd * math.radians(-18), sd * math.radians(-12))
            add(prim('cyl', (0, 0, 0.052), (0.05, 0.022, 0.054), mat=F, w=W, top=0.12, seg=48), ep, 'ear')
            add(prim('cyl', (0, -0.013, 0.044), (0.031, 0.01, 0.038), mat=PINKM, w=0.0, outline=False, top=0.12, seg=16), ep)
            self.ears.append(ep)
        # eyes: big emerald irises, black pupils, two highlights each; the eye group squashes to blink
        IRIS = toon('iris', '#43b97f', amb=0.95); PUP = toon('pupil', '#1e1a26', amb=1.0); HI = toon('eyehi', '#ffffff', amb=1.0)
        self.eyes = []
        for sd in (-1, 1):
            eg = empty(name + '_eye', (sd * 0.048, -0.094, 0.012), self.head)
            eg.rotation_euler = (0, 0, sd * math.radians(14))
            add(prim('sphere', (0, 0, 0), (0.033, 0.014, 0.038), mat=IRIS, w=0.004, seg=24), eg)
            add(prim('sphere', (0, -0.006, -0.002), (0.02, 0.012, 0.029), mat=PUP, w=0.0, outline=False, seg=20), eg)
            add(prim('sphere', (sd * -0.009, -0.016, 0.013), (0.009, 0.005, 0.009), mat=HI, outline=False, seg=12), eg)
            add(prim('sphere', (sd * 0.008, -0.016, -0.012), (0.005, 0.004, 0.005), mat=HI, outline=False, seg=10), eg)
            self.eyes.append(eg)
        # happy eyes: two little upside-down U arcs that replace the open eyes
        self.happy = []
        for sd in (-1, 1):
            ht = Tube(name + '_happy', 10, toon('happyeye', '#2b2440', amb=1.0), outline=False, nring=6)
            c0 = V(sd * 0.048, -0.104, 0.008)
            ht.set([c0 + V(0.026 * math.cos(math.pi * (1 - i / 10)), -0.004 * math.sin(math.pi * i / 10), 0.018 * math.sin(math.pi * i / 10)) for i in range(11)], [0.0045] * 11)
            add(ht.obj, self.head); self.happy.append(ht.obj)
        add(prim('sphere', (0, -0.118, -0.016), (0.014, 0.008, 0.01), mat=toon('catnose', '#f08aa0'), w=0.003, seg=16), self.head)
        MOUTH = toon('catmouth', '#3b3346', amb=1.0)
        mt = Tube(name + '_mouth', 8, MOUTH, outline=False, nring=6)
        pts = [V(-0.02 + 0.005 * i, -0.112 - 0.004 * math.sin(math.pi * (i % 4) / 4), -0.034 - 0.006 * abs(math.sin(math.pi * i / 4))) for i in range(9)]
        mt.set(pts, [0.0022] * 9); add(mt.obj, self.head)
        WH = toon('whisker', '#ffffff', amb=1.0)
        for sd in (-1, 1):
            for k in range(3):
                wt = Tube(name + '_wh', 4, WH, outline=False, nring=4)
                p0 = V(sd * 0.03, -0.11, -0.028 + 0.008 * (k - 1))
                wt.set([p0 + V(sd * 0.019 * i, 0.005 * i, 0.004 * i * (k - 1) - 0.0018 * i * i) for i in range(5)], [0.0015] * 5)
                add(wt.obj, self.head)
        # collar with a gold name tag
        add(prim('cyl', (0, -0.02, 0.27), (0.085, 0.075, 0.012), mat=toon('collar', '#e8636f'), w=0.003, seg=32), self.bodyp)
        add(prim('cyl', (0, -0.098, 0.255), (0.016, 0.016, 0.004), rot=(math.radians(90), 0, 0), mat=toon('tag', '#f4cc4f', amb=0.95), w=0.003, seg=16), self.bodyp)
        # tail
        self.tail = Tube(name + '_tail', 20, F, w=W, nring=12)
        self.tail_k = 0.0
        bpy.context.view_layer.update()
        for o, part in self.parts:
            if part: paint(o, part, self.root.matrix_world.inverted())
        self.set_tail(0.0)
        tm = self.tail.obj.data
        if 'fur' not in tm.attributes: tm.attributes.new('fur', 'FLOAT_COLOR', 'POINT')
        nv = len(tm.vertices); ring = nv // 21
        cols = []
        for i in range(nv):
            c = tail_col(min(1.0, (i // max(1, ring)) / 20.0)); cols += [c[0], c[1], c[2], 1.0]
        tm.attributes['fur'].data.foreach_set('color', cols)
        self.tail.obj.parent = self.bodyp
        # stationmaster's cap
        self.hat = empty(name + '_hat', (0.0, 0.01, 0.092), self.head)
        self.hat_parts = []
        NAVY = toon('cap', '#4a5a9e'); GOLD = toon('capgold', '#f4cc4f', amb=0.95); BRIM = toon('brim', '#2e3050')
        for o in (prim('cyl', (0, 0, 0.022), (0.062, 0.058, 0.026), mat=NAVY, w=0.004, top=1.15, seg=32),
                  prim('cyl', (0, 0, 0.049), (0.072, 0.067, 0.006), mat=NAVY, w=0.004, seg=32),
                  prim('cyl', (0, 0, 0.004), (0.064, 0.06, 0.006), mat=GOLD, w=0.003, seg=32),
                  prim('cyl', (0, -0.058, -0.002), (0.05, 0.03, 0.004), mat=BRIM, w=0.003, seg=24),
                  prim('sphere', (0, -0.062, 0.028), (0.014, 0.005, 0.012), mat=GOLD, w=0.002, seg=12)):
            o.parent = self.hat; self.hat_parts.append(o)
        self.all = [o for o, _ in self.parts] + [self.tail.obj] + self.hat_parts
    def set_tail(self, t, swish=1.0):
        """Tail wraps from the rump around her right side toward the front paws, the tip flicking."""
        pts = []; rad = []
        for i in range(21):
            k = i / 20
            a = math.radians(-20 - 160 * k)                  # sweep around the body from behind to the front
            r = 0.13 + 0.03 * k
            flick = swish * 0.03 * k * k * math.sin(3.2 * t)
            x = -r * math.sin(-a) * 0.95 - 0.02 + flick
            y = 0.1 * math.cos(math.radians(160 * k)) * 1.25 - 0.02 * k
            z = 0.03 + 0.012 * math.sin(math.pi * k) + 0.06 * max(0, k - 0.8) * swish * (0.5 + 0.5 * math.sin(3.2 * t))
            pts.append(V(x, y, z)); rad.append(0.027 * (1 - 0.35 * k))
        self.tail.set(pts, rad)
    _hidden = False
    def hide(self, h):
        self._hidden = h
        for o in self.all: o.hide_render = h
    def pose(self, t, look=(0, 0), blink=0.0, ear=0.0, breathe=1.0, swish=1.0, hat=True, wave=0.0, happy=False):
        """look = (yaw, pitch) of the head in radians; blink 0..1 closes the eyes."""
        self.head.rotation_euler = (look[1], 0.0, look[0])
        b = 1 + 0.015 * breathe * math.sin(2.2 * t)
        self.bodyp.scale = (b, b, 1 + 0.01 * breathe * math.sin(2.2 * t))
        for e in self.eyes:
            e.scale = (1, 1, max(0.08, 1 - blink))
            for o in e.children: o.hide_render = happy or self._hidden
        for o in self.happy: o.hide_render = (not happy) or self._hidden
        for i, ep in enumerate(self.ears):
            sd = -1 if i == 0 else 1
            ep.rotation_euler = (math.radians(-10 * ear * (i == 0)), sd * math.radians(-18), sd * math.radians(-12))
        self.set_tail(t, swish)
        # maneki-neko wave: the paw lifts up beside the face and beckons
        up = wave; bk = 0.35 * wave * math.sin(9 * t)
        self.paw.rotation_euler = (math.radians(-150 * up) + bk, 0, math.radians(-12 * up))
        for o in self.hat_parts: o.hide_render = not hat
def blink_at(t, times, dur=0.16):
    """1.0 at the middle of a blink, 0 otherwise."""
    for b in times:
        if abs(t - b) < dur / 2: return 1 - abs(t - b) / (dur / 2)
    return 0.0
