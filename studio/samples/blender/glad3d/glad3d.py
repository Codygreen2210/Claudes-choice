# Priscus and Verus and the thumbs-down myth, as a round museum room. Frame one is right on the swords in a little Colosseum; the finger
# rule; the long fight and the crowd begging; the emperor Titus; every movie: thumbs down, the loser dies; but both lifted a finger at once;
# a tie - wooden swords and palms; Martial's poem; "turned thumb" - which way?; the 1872 painting. Then back round to the swords (a loop).
#   python3 glad3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
import sys, os, math, json, argparse, random
import numpy as np
import bpy, bmesh, addon_utils
from mathutils import Vector, Matrix, Euler, Quaternion, noise as mnoise
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('f0', type=int); ap.add_argument('f1', type=int)
ap.add_argument('--samples', type=int, default=32); ap.add_argument('--scale', type=float, default=1.0); ap.add_argument('--only', default='')
ap.add_argument('--blend', default='')
a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
def asset(n): return next(p_ for p_ in (os.path.join(HERE, n), os.path.join(HERE, 'assets', n), os.path.join('/root/vt/n38/g9', n), os.path.join('/root/vt/assets', n)) if os.path.exists(p_))
TM = json.load(open(os.path.join(HERE, 'times.json'))); B, DUR, TOTAL = TM['starts'], TM['durs'], TM['total']
FPS = 30
STRIDE = json.load(open(os.path.join(HERE, 'stride.json'))) if os.path.exists(os.path.join(HERE, 'stride.json')) else None
REDO = json.load(open(os.path.join(HERE, 'redo.json'))) if os.path.exists(os.path.join(HERE, 'redo.json')) else None
def beat_at(t):
    for i in range(len(B) - 1, -1, -1):
        if t >= B[i]: return i
    return 0
clamp = lambda x, lo, hi: max(lo, min(hi, x))
sm = lambda x: x * x * (3 - 2 * x)
def smooth(e0, e1, x): return sm(clamp((x - e0) / (e1 - e0), 0, 1))
lerp = lambda p, q, k: p + (q - p) * k
def h1(n): return (math.sin(n * 127.1 + 311.7) * 43758.5453) % 1.0
def wob(t, f, seed=0.0): return mnoise.noise(Vector((t * f, seed, seed * 1.7)))
R = math.radians
V3 = lambda *p: Vector(p)

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('cycles', default_set=False)
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.render.fps = FPS
S.render.resolution_x = int(1080 * a.scale); S.render.resolution_y = int(1920 * a.scale); S.render.resolution_percentage = 100
C = S.cycles; C.device = 'CPU'; C.samples = a.samples; C.use_denoising = os.environ.get('NODN') is None; C.denoiser = 'OPENIMAGEDENOISE'
C.max_bounces = 6; C.diffuse_bounces = 2; C.glossy_bounces = 2; C.transmission_bounces = 5; C.volume_bounces = 0; C.transparent_max_bounces = 14
C.volume_step_rate = 2.5; C.volume_max_steps = 160
C.use_adaptive_sampling = True; C.adaptive_threshold = 0.05; C.adaptive_min_samples = 8
C.caustics_reflective = False; C.caustics_refractive = False; C.sample_clamp_indirect = 1.5; C.sample_clamp_direct = 12.0; C.blur_glossy = 0.6
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = 0.0

# ---------------------------------------------------------------- materials
def mat(name, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, trans=0.0, ior=1.45, coat=0.0, emit=None, estr=0.0, alpha=1.0, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior; b.inputs['Coat Weight'].default_value = coat; b.inputs['Alpha'].default_value = alpha
    b.inputs['Sheen Weight'].default_value = sheen
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m
def N(m): return m.node_tree.nodes
def L(m, a_, b_): m.node_tree.links.new(a_, b_)
def noisy(m, scale=40.0, amt=0.15, rough_amt=0.1, coord='Object'):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6; nt.links.new(tc.outputs[coord], nz.inputs['Vector'])
    base = b.inputs['Base Color'].default_value[:]; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = base; mx.inputs['B'].default_value = tuple(c * (1 - amt) for c in base[:3]) + (1,)
    nt.links.new(nz.outputs['Fac'], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    r0 = b.inputs['Roughness'].default_value; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = max(0, r0 - rough_amt); mr.inputs['To Max'].default_value = r0 + rough_amt
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness']); return m
def emis(name, col, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*col, 1); e_.inputs['Strength'].default_value = strength
    nt.links.new(e_.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface']); return m
def objattr(nt, name):
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = name; return at.outputs['Fac']
def math_(nt, op, a_, b_=None, c_=None):
    m_ = nt.nodes.new('ShaderNodeMath'); m_.operation = op
    for i, v in enumerate((a_, b_, c_)):
        if v is None: continue
        if isinstance(v, (int, float)): m_.inputs[i].default_value = v
        else: nt.links.new(v, m_.inputs[i])
    return m_.outputs['Value']

# ---------------------------------------------------------------- geometry helpers
def obj(name, me, m=None, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.location = loc
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def mesh(name, vs, fs, m=None, parent=None, smooth_=True, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate(); me.update()
    if smooth_:
        for p in me.polygons: p.use_smooth = True
    return obj(name, me, m, loc, parent)
def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def prim(kind, name, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=(0, 0, 0), **kw); o = bpy.context.active_object; o.name = name
    o.scale = scale; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = rot
    if m: o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o
def bevel(o, w, seg=3):
    md = o.modifiers.new('bv', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'; return o
def subsurf(o, lv=2):
    md = o.modifiers.new('ss', 'SUBSURF'); md.levels = lv; md.render_levels = lv; return o
def box(name, size, loc, m, bv=0.0, rot=(0, 0, 0), parent=None, ss=0):
    o = prim('cube', name, m, parent, loc=loc, rot=rot, size=1, scale=size)
    if bv: bevel(o, bv, 4)
    if ss: subsurf(o, ss)
    return o
def tube(name, pts, r, m, parent=None, seg=16, caps=True):
    pts = [Vector(p) for p in pts]; n = len(pts); rings = []; T0 = (pts[1] - pts[0]).normalized()
    up = Vector((0, 0, 1)) if abs(T0.z) < 0.9 else Vector((1, 0, 0)); Nn = T0.cross(up).normalized(); Bn = T0.cross(Nn)
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
        rr = r(i / (n - 1)) if callable(r) else r
        rings.append([pts[i] + (Nn * math.cos(2 * math.pi * k / seg) + Bn * math.sin(2 * math.pi * k / seg)) * rr for k in range(seg)])
    vs = [p for ring in rings for p in ring]; fs = []
    for i in range(n - 1):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    if caps: fs.append(tuple(range(seg))[::-1]); fs.append(tuple((n - 1) * seg + k for k in range(seg)))
    return mesh(name, vs, fs, m, parent)
def lathe(name, prof, seg=48, m=None, parent=None, loc=(0, 0, 0)):
    """profile (r, z) turned about local z"""
    vs = [(r_ * math.cos(2 * math.pi * k / seg), r_ * math.sin(2 * math.pi * k / seg), z_) for r_, z_ in prof for k in range(seg)]; fs = []
    for i in range(len(prof) - 1):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    return mesh(name, vs, fs, m, parent, loc=loc)

# ---------------------------------------------------------------- compositor: a soft bloom round bright things (the Sun, the vent, glows)
GLARE = None
try:
    ct_ = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); S.compositing_node_group = ct_
    rl_ = ct_.nodes.new('CompositorNodeRLayers'); GLARE = ct_.nodes.new('CompositorNodeGlare'); GLARE.inputs['Type'].default_value = 'Bloom'
    for k_, v_ in (('Threshold', 1.2), ('Strength', 0.35), ('Size', 0.6)):
        try: GLARE.inputs[k_].default_value = v_
        except Exception: pass
    out_ = ct_.nodes.new('NodeGroupOutput'); ct_.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    ct_.links.new(rl_.outputs['Image'], GLARE.inputs['Image']); ct_.links.new(GLARE.outputs['Image'], out_.inputs[0]); print('glow on')
except Exception as e_: print('glow skipped', e_)
def bloom(strength=0.35, thresh=1.2):
    if GLARE is None: return
    try: GLARE.inputs['Strength'].default_value = strength; GLARE.inputs['Threshold'].default_value = thresh
    except Exception: pass

# ---------------------------------------------------------------- fast primitives (bmesh, no bpy.ops): this scene has thousands of parts
def prim(kind, name, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    bm = bmesh.new()
    if kind == 'cube': bmesh.ops.create_cube(bm, size=kw.get('size', 2.0))
    elif kind == 'uv_sphere': bmesh.ops.create_uvsphere(bm, u_segments=kw.get('segments', 32), v_segments=kw.get('ring_count', 16), radius=kw.get('radius', 1.0))
    elif kind == 'ico_sphere': bmesh.ops.create_icosphere(bm, subdivisions=kw.get('subdivisions', 2), radius=kw.get('radius', 1.0))
    elif kind == 'plane':
        h = kw.get('size', 2.0) / 2; vs_ = [bm.verts.new((x_ * h, y_ * h, 0)) for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm.faces.new(vs_)
    elif kind == 'cylinder':
        r_ = kw.get('radius', 1.0); bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=kw.get('vertices', 32), radius1=r_, radius2=r_, depth=kw.get('depth', 2.0))
    elif kind == 'cone':
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=kw.get('vertices', 32), radius1=kw.get('radius1', 1.0), radius2=kw.get('radius2', 0.0), depth=kw.get('depth', 2.0))
    elif kind == 'circle':
        bmesh.ops.create_circle(bm, cap_ends=kw.get('fill_type', 'NOTHING') != 'NOTHING', segments=kw.get('vertices', 32), radius=kw.get('radius', 1.0))
    else: raise ValueError(kind)
    for v in bm.verts: v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    smooth_ = kind in ('uv_sphere', 'ico_sphere')
    for p in me.polygons: p.use_smooth = smooth_
    o = obj(name, me, m, loc, parent); o.rotation_euler = rot; return o

# ================================================================ helpers
def light_at(name, kind, loc, target, energy, col, size=0.3):
    lt = bpy.data.lights.new(name, kind); lt.energy = energy; lt.color = col
    if kind == 'AREA': lt.size = size
    else: lt.shadow_soft_size = size
    o = bpy.data.objects.new(name, lt); S.collection.objects.link(o); o.location = loc
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y'); return o
def mixc(nt, fac, a_, b_):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    if isinstance(fac, (int, float)): mx.inputs['Factor'].default_value = fac
    else: nt.links.new(fac, mx.inputs['Factor'])
    for k, v in (('A', a_), ('B', b_)):
        if isinstance(v, tuple): mx.inputs[k].default_value = v if len(v) == 4 else (*v, 1)
        else: nt.links.new(v, mx.inputs[k])
    return mx.outputs['Result']
def ramp(nt, fac, stops, interp='LINEAR'):
    r_ = nt.nodes.new('ShaderNodeValToRGB'); el = r_.color_ramp.elements; r_.color_ramp.interpolation = interp
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1); el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p_, c_ in stops[1:-1]: e_ = el.new(p_); e_.color = (*c_, 1)
    nt.links.new(fac, r_.inputs['Fac']); return r_.outputs['Color']
def coord(nt, kind='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); return tc.outputs[kind]
def sepz(nt, vec):
    sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(vec, sx.inputs[0]); return sx
def tnoise(nt, vec, scale, detail=6.0, dist=0.0):
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    nz.inputs['Distortion'].default_value = dist; nt.links.new(vec, nz.inputs['Vector']); return nz.outputs['Fac']
def star_shader(nt, base, dens_scale=180.0, thresh=0.985, power=40.0):
    e_ = nt.nodes.new('ShaderNodeEmission'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = dens_scale
    nt.links.new(coord(nt, 'Generated'), vo.inputs['Vector']); vo2 = nt.nodes.new('ShaderNodeTexVoronoi'); vo2.inputs['Scale'].default_value = dens_scale * 0.37
    nt.links.new(coord(nt, 'Generated'), vo2.inputs['Vector'])
    s1 = math_(nt, 'POWER', math_(nt, 'MAXIMUM', math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', vo.outputs['Distance'], 9.0)), 0.0), power)
    s2 = math_(nt, 'POWER', math_(nt, 'MAXIMUM', math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', vo2.outputs['Distance'], 7.0)), 0.0), power * 0.6)
    st = math_(nt, 'ADD', math_(nt, 'MULTIPLY', s1, 2.5), math_(nt, 'MULTIPLY', s2, 6.0))
    col = base if not isinstance(base, tuple) else None
    c_ = mixc(nt, math_(nt, 'MINIMUM', st, 1.0), base, (1.0, 0.97, 0.92))
    nt.links.new(c_, e_.inputs['Color']); e_.inputs['Strength'].default_value = 1.0
    nt.links.new(e_.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])

def emis_mix(name, col, strength, alpha_attr=None):
    """emission over transparent; object property alpha_attr (0..1) fades it"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); m.blend_method = 'BLEND'
    e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*col, 1); e_.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    if alpha_attr: nt.links.new(objattr(nt, alpha_attr), mx.inputs['Fac'])
    else: mx.inputs['Fac'].default_value = 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e_.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(CAM); S.camera = CAM
CAM.data.sensor_width = 36; CAM.data.dof.use_dof = True; CAM.data.clip_start = 0.03; CAM.data.clip_end = 1e6
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
def look(cp, ct, lens=35, fstop=8.0, focus=None, up=None, roll=0.0):
    CAM.location = cp; d = Vector(ct) - Vector(cp); CAM.rotation_mode = 'QUATERNION'
    if up is None: q = d.to_track_quat('-Z', 'Y')
    else:
        z = -d.normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x); q = Matrix((x, y, z)).transposed().to_quaternion()
    if roll: q = q @ Quaternion((0, 0, 1), roll)
    CAM.rotation_quaternion = q; CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fstop
    CAM.data.dof.focus_distance = (Vector(focus) - Vector(cp)).length if focus is not None else d.length
def shake(t, amt, seed=0.0, f=7.0): return Vector((wob(t, f, seed), wob(t, f, seed + 3.3), wob(t, f, seed + 6.1))) * amt
def show(objs, on):
    for o in objs: o.hide_render = not on
W_ = bpy.data.worlds.new('world'); S.world = W_; W_.use_nodes = True; WBG = W_.node_tree.nodes['Background']
WBG.inputs['Color'].default_value = (0, 0, 0, 1); WBG.inputs['Strength'].default_value = 0.0

def ramp_v(nt, fac, a_, b_):
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = a_; mr.inputs['From Max'].default_value = b_
    mr.interpolation_type = 'SMOOTHSTEP'; nt.links.new(fac, mr.inputs['Value']); return mr.outputs['Result']

# ================================================================ props: figures and small helpers
def slab_xz(name, pts, y0, th, m, parent, smooth_=False):
    """a flat outline in the local x-z plane (pts in order, counter-clockwise seen from -y), th thick toward +y from y0"""
    n = len(pts); vs = [(x_, y0, z_) for x_, z_ in pts] + [(x_, y0 + th, z_) for x_, z_ in pts]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=smooth_)


def slab_xy(name, pts, z0, th, m, parent):
    """a flat outline in the local x-y plane (counter-clockwise seen from above), th thick upward from z0"""
    n = len(pts); vs = [(x_, y_, z0) for x_, y_ in pts] + [(x_, y_, z0 + th) for x_, y_ in pts]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=False)


def notch_pts(w, h, r, top=True, seg=18):
    """a board outline w x h (x-z, bottom edge on z=0) with a half-round notch of radius r cut into the middle of its top (or bottom) edge"""
    if top:
        arc = [(r * math.cos(-math.pi * k / seg), h + r * math.sin(-math.pi * k / seg)) for k in range(seg + 1)]
        return [(-w / 2, 0), (w / 2, 0), (w / 2, h)] + arc + [(-w / 2, h)]
    arc = [(-r * math.cos(math.pi * k / seg), r * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
    return [(-w / 2, 0)] + arc + [(w / 2, 0), (w / 2, h), (-w / 2, h)]


def beam_between(name, p0, p1, w, d, m, parent, bv=0.0):
    """a square timber from p0 to p1 (w x d section)"""
    p0, p1 = Vector(p0), Vector(p1); c = (p0 + p1) / 2; L_ = (p1 - p0).length
    o = box(name, (w, d, L_), tuple(c), m, bv=bv, parent=parent)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (p1 - p0).to_track_quat('Z', 'Y'); return o


def figure(name, kind, m, loc, s=1.0, parent=None, rz=0.0):
    """a painted museum figurine about 0.14 tall, base on z = 0, facing -y; m is the dress or coat.
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), doctor (black coat, white wig, no hat), gw (Washington: a doctor with a black hair bow),
    robber (dark coat, flat cap), vampire (black suit, pale, slicked hair, a red-lined cape with a high collar)"""
    rt = empty(name, parent or HALL, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    def sph(n_, loc_, r_, mm, sc=(1, 1, 1)): return prim('uv_sphere', name + n_, mm, rt, loc=loc_, segments=18, ring_count=10, radius=r_, scale=sc)
    if kind == 'lady':
        lathe(name + '_sk', [(0.0, 0.0), (0.036, 0.0), (0.036, 0.006), (0.03, 0.03), (0.019, 0.06), (0.0, 0.062)], 28, m, rt)
        lathe(name + '_bd', [(0.0, 0.055), (0.018, 0.058), (0.015, 0.075), (0.017, 0.086), (0.011, 0.093), (0.0, 0.094)], 20, m, rt)
        box(name + '_ap', (0.026, 0.006, 0.05), (0, -0.026, 0.032), M_CAP, rot=(R(-14), 0, 0), parent=rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.018 * sx, 0.0, 0.088), (0.024 * sx, -0.004, 0.066), (0.02 * sx, -0.012, 0.05)], 0.0055, m, rt, seg=8)
        sph('_h', (0, 0, 0.11), 0.0175, M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.112), 0.0026, M_HAT)
        sph('_cp', (0, 0.004, 0.115), 1.0, M_CAP, (0.0195, 0.0195, 0.0175))
        lathe(name + '_fr', [(0.017, -0.002), (0.021, -0.002), (0.021, 0.002), (0.017, 0.002)], 20, M_CAP, rt, loc=(0, 0.003, 0.112)).rotation_euler = (R(-35), 0, 0)
    else:
        coat = m
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_STOCK if kind in ('doctor', 'gw') else M_TROUS, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_PALE if kind == 'vampire' else M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        if kind in ('doctor', 'gw'):
            sph('_wg', (0, 0.004, 0.113), 1.0, M_WIG, (0.0192, 0.019, 0.016))
            if kind == 'gw':                                                        # Washington: the tied-back hair with a black bow
                sph('_pt', (0, 0.019, 0.102), 1.0, M_WIG, (0.006, 0.007, 0.012))
                for sx in (-1, 1): sph(f'_bw{sx}', (0.005 * sx, 0.022, 0.1), 1.0, M_HAT, (0.005, 0.003, 0.004))
            for sx in (-1, 1): sph(f'_wc{sx}', (0.0165 * sx, 0.004, 0.1), 1.0, M_WIG, (0.006, 0.009, 0.006))
            box(name + '_cr', (0.012, 0.004, 0.012), (0, -0.019, 0.087), M_WHITE, parent=rt)
        elif kind == 'robber':
            sph('_cp', (0, -0.003, 0.121), 1.0, M_CAPR, (0.021, 0.024, 0.008))
        elif kind == 'vampire':
            sph('_hr', (0, 0.003, 0.114), 1.0, M_HAT, (0.0185, 0.0185, 0.014))
            def cape(n_, r0, r1, z0, z1, mm, a0=0.55):
                vs, fs, NA = [], [], 16
                for j, (r_, z_) in enumerate(((r0, z0), (r1, z1))):
                    for k in range(NA + 1):
                        a_ = a0 + (2 * math.pi - 2 * a0) * k / NA; vs.append((r_ * math.sin(a_), -r_ * math.cos(a_), z_))
                for k in range(NA): fs.append((k, k + 1, NA + 2 + k, NA + 1 + k))
                return mesh(name + n_, vs, fs, mm, rt, smooth_=True)
            cape('_cpo', 0.03, 0.05, 0.096, 0.004, M_HAT); cape('_cpi', 0.028, 0.047, 0.094, 0.006, M_RED)
            cape('_col', 0.022, 0.03, 0.098, 0.132, M_HAT, 0.9)
        else:
            hz = 0.12; hh = 0.042 if kind == 'official' else 0.024
            prim('cylinder', name + '_br', M_HAT, rt, loc=(0, 0, hz), vertices=24, radius=0.027, depth=0.004)
            prim('cylinder', name + '_cr', M_HAT, rt, loc=(0, 0, hz + hh / 2), vertices=24, radius=0.0155, depth=hh)
        if kind == 'official':
            lathe(name + '_ch', [(0.016, -0.0015), (0.019, -0.0015), (0.019, 0.0015), (0.016, 0.0015)], 20, M_GOLD, rt, loc=(0, -0.004, 0.084)).rotation_euler = (R(-28), 0, 0)
    return rt




def low_z(root):
    """lowest point of a prop (all its meshes, modifiers applied) in the root's own frame, as built"""
    bpy.context.view_layer.update(); inv = root.matrix_world.inverted(); z = 1e9
    for o in [root] + list(root.children_recursive):
        if o.type != 'MESH': continue
        mw = inv @ o.matrix_world
        dg = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = dg.to_mesh()
        for v in me.vertices: z = min(z, (mw @ v.co).z)
        dg.to_mesh_clear()
    return z


# ================================================================ set: a round museum room, Priscus and Verus and the thumbs-down myth in 10 exhibits round the wall
N_EX = 10
def brick_mat(name, c1, c2, mortar, scale=1.0, rough=0.85, plane='xz', bump=0.6, row=0.5, w=0.5, mortar_w=0.02, seed=0.0):
    m = mat(name, c1, rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(coord(nt, 'Object'), mp.inputs['Vector'])
    if plane == 'xz': mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0)
    mp.inputs['Location'].default_value = (seed, seed * 0.7, 0)
    br = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = mortar_w; br.inputs['Brick Width'].default_value = w; br.inputs['Row Height'].default_value = row
    br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1); br.inputs['Mortar'].default_value = (*mortar, 1)
    br.inputs['Mortar Smooth'].default_value = 0.3; br.offset = 0.5
    nz = tnoise(nt, mp.outputs['Vector'], 6.0, 8.0); dirt = tnoise(nt, mp.outputs['Vector'], 1.3, 4.0)
    col = mixc(nt, math_(nt, 'MULTIPLY', nz, 0.45), br.outputs['Color'], tuple(c * 0.55 for c in c2))
    col = mixc(nt, ramp_v(nt, dirt, 0.45, 0.75), col, tuple(c * 0.6 for c in c1))
    nt.links.new(col, b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.02
    nt.links.new(math_(nt, 'ADD', math_(nt, 'MULTIPLY', br.outputs['Fac'], -1.0), math_(nt, 'MULTIPLY', tnoise(nt, mp.outputs['Vector'], 25.0, 6.0), 0.25)), bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return m


def text3d(name, body, size, loc, rot, m, parent=None, extrude=0.004, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    try: cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')
    except Exception: pass
    o = bpy.data.objects.new(name, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    if parent: o.parent = parent
    return o


# ---------------------------------------------------------------- materials
M_WOODF = brick_mat('woodfloor', (0.30, 0.17, 0.08), (0.24, 0.13, 0.06), (0.12, 0.06, 0.03), 1.0, rough=0.35, plane='xy', bump=0.25, row=0.16, w=1.8, mortar_w=0.006, seed=2.0)
M_WOODF.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.35
M_PLASTER = noisy(mat('plaster', (0.50, 0.47, 0.43), 0.8), 3.0, 0.12)
M_WAINS = noisy(mat('wains', (0.13, 0.05, 0.035), 0.6, coat=0.06), 20.0, 0.15)
M_CEIL = noisy(mat('ceil', (0.30, 0.29, 0.27), 0.9), 2.0, 0.1)
M_BRASS = mat('brass', (0.78, 0.55, 0.22), 0.28, 1.0)
M_WOOD = noisy(mat('wood', (0.26, 0.14, 0.065), 0.55, coat=0.15), 14.0, 0.3)
M_WOODDK = noisy(mat('wooddk', (0.08, 0.045, 0.025), 0.5, coat=0.12), 14.0, 0.3)
M_PAPER = noisy(mat('paper', (0.80, 0.74, 0.60), 0.8), 8.0, 0.08)
M_PARCH = noisy(mat('parch', (0.72, 0.6, 0.4), 0.85), 6.0, 0.18)
M_INK = mat('ink', (0.01, 0.01, 0.012), 0.3); M_GREY = mat('greyink', (0.22, 0.22, 0.22), 0.6)
M_GOLD = mat('gold', (0.85, 0.62, 0.25), 0.25, 1.0)
M_PLAQ = mat('plaq', (0.06, 0.05, 0.045), 0.5); M_GILT = mat('gilt', (0.9, 0.7, 0.32), 0.3, 1.0)
M_BLACK = mat('blackm', (0.02, 0.02, 0.02), 0.6); M_IRON = noisy(mat('iron', (0.06, 0.06, 0.065), 0.55, 0.8), 30.0, 0.3)
M_RED = mat('red', (0.55, 0.04, 0.04), 0.6); M_WHITE = mat('white', (0.85, 0.84, 0.80), 0.6)
M_STAMP = mat('stamp', (0.75, 0.04, 0.03), 0.6)
M_GREENINK = mat('greenink', (0.02, 0.32, 0.07), 0.5)
M_REDV = noisy(mat('redv', (0.42, 0.02, 0.03), 0.8, sheen=0.5), 40.0, 0.2)
M_STEEL = mat('steel', (0.6, 0.61, 0.63), 0.25, 1.0); M_LEATHER = noisy(mat('leather', (0.16, 0.08, 0.035), 0.45, coat=0.2), 40.0, 0.2)
M_EYE = mat('eye', (0.01, 0.01, 0.01), 0.05, coat=1.0); M_HOLE = emis('hole', (0, 0, 0), 0.0)
M_MARBLE = noisy(mat('marble', (0.82, 0.8, 0.76), 0.3, coat=0.2), 5.0, 0.08)
M_STONE = noisy(mat('stone', (0.2, 0.18, 0.16), 0.85), 9.0, 0.3)
M_LAND2 = noisy(mat('land2', (0.55, 0.5, 0.42), 0.8), 7.0, 0.12)
M_SEA = noisy(mat('sea', (0.08, 0.22, 0.38), 0.5), 4.0, 0.15); M_LAND = noisy(mat('land', (0.68, 0.56, 0.36), 0.8), 7.0, 0.15)
M_BLUEP = noisy(mat('bluep', (0.03, 0.12, 0.32), 0.7), 5.0, 0.12); M_CHALK = mat('chalk', (0.85, 0.9, 0.95), 0.6)
M_SQ1 = mat('sq1', (0.75, 0.68, 0.52), 0.4); M_SQ2 = mat('sq2', (0.16, 0.09, 0.05), 0.4)
M_PAWNW = mat('pawnw', (0.82, 0.78, 0.68), 0.35, coat=0.3); M_PAWNB = noisy(mat('pawnb', (0.35, 0.2, 0.09), 0.4, coat=0.3), 20.0, 0.3)
M_FLAME = emis('flame', (1.0, 0.16, 0.0), 1.8); M_FLAME2 = emis('flame2', (1.0, 0.42, 0.02), 2.4)
M_STEAM = mat('steam', (0.85, 0.85, 0.85), 0.95, alpha=0.14); M_STEAM.blend_method = 'BLEND'
M_RING = emis_mix('ringm', (1.0, 0.75, 0.35), 6.0, 'fade')
M_WATER = mat('water', (0.06, 0.25, 0.32), 0.04, trans=0.15, ior=1.33, coat=0.6)
_wnt = M_WATER.node_tree; _wb = _wnt.nodes['Principled BSDF']; WATER_MAP = _wnt.nodes.new('ShaderNodeMapping'); _wnt.links.new(coord(_wnt, 'Object'), WATER_MAP.inputs['Vector'])
_wbp = _wnt.nodes.new('ShaderNodeBump'); _wbp.inputs['Strength'].default_value = 0.3; _wbp.inputs['Distance'].default_value = 0.01
_wnt.links.new(tnoise(_wnt, WATER_MAP.outputs['Vector'], 7.0, 3.0, 1.5), _wbp.inputs['Height']); _wnt.links.new(_wbp.outputs['Normal'], _wb.inputs['Normal'])
M_RIPPLE = mat('ripple', (0.8, 0.9, 0.95), 0.1, alpha=0.5); M_RIPPLE.blend_method = 'BLEND'

# ---------------------------------------------------------------- the museum rotunda: a round room with the exhibits round its wall. The camera
# turns once round the room (to the right, like reading), so the last frame is the first frame again: a seamless loop.
RR = 5.2; RE = 4.15                                   # wall radius; each exhibit's origin sits at radius RE (its back wall is at local y = WALLY)
WALLY = RR - RE
HALL = empty('hall')
prim('cylinder', 'hfloor', M_WOODF, HALL, loc=(0, 0, -0.1), vertices=128, radius=RR + 0.35, depth=0.2)
lathe('hwall', [(RR, -0.05), (RR, 6.05), (RR + 0.3, 6.05), (RR + 0.3, -0.05), (RR, -0.05)], 128, M_PLASTER, HALL)
lathe('hwains', [(RR - 0.06, 0.0), (RR - 0.06, 1.0), (RR + 0.01, 1.0), (RR + 0.01, 0.0), (RR - 0.06, 0.0)], 128, M_WAINS, HALL)
lathe('hrail', [(RR - 0.09, 0.995), (RR - 0.09, 1.045), (RR + 0.01, 1.045), (RR + 0.01, 0.995), (RR - 0.09, 0.995)], 128, M_GILT, HALL)
prim('cylinder', 'hceil', M_CEIL, HALL, loc=(0, 0, 6.15), vertices=128, radius=RR + 0.35, depth=0.3)
for k_ in range(12):                                  # ceiling beams like spokes, and a round boss in the middle
    a_ = 2 * math.pi * (k_ + 0.5) / 12
    box(f'beam{k_}', (RR, 0.3, 0.35), (RR / 2 * math.cos(a_), RR / 2 * math.sin(a_), 5.83), M_WOOD, bv=0.01, rot=(0, 0, a_), parent=HALL)
prim('cylinder', 'hboss', M_WOOD, HALL, loc=(0, 0, 5.8), vertices=48, radius=0.6, depth=0.4)
EXA = [-2 * math.pi * k_ / N_EX for k_ in range(N_EX)]      # clockwise seen from above: the camera pans right from one exhibit to the next
EX = []
for k_, a_ in enumerate(EXA):
    e_ = empty(f'ex{k_}', HALL, loc=(RE * math.cos(a_), RE * math.sin(a_), 0.0)); e_.rotation_euler = (0, 0, a_ - math.pi / 2); EX.append(e_)


def LW(k, x, y, z):
    """exhibit k's local point (x right, y toward its wall, z up) -> world"""
    a_ = EXA[k] - math.pi / 2; c_, s_ = math.cos(a_), math.sin(a_); o_ = EX[k].location
    return Vector((o_.x + x * c_ - y * s_, o_.y + x * s_ + y * c_, z))


MUSEUM_LIGHTS = []                                  # (light, base energy)
SPOTS = {}
def track_spot(key_, k, target, e=900, size=0.12, ang=46, back=1.3):
    """a ceiling spot for exhibit k; target is a point in the exhibit's own frame"""
    p = LW(k, 0.0, -back, 5.45); tg = LW(k, *target)
    can = prim('cylinder', f'can{key_}', M_BLACK, HALL, loc=p, vertices=16, radius=0.07, depth=0.22)
    can.rotation_mode = 'QUATERNION'; can.rotation_quaternion = (tg - p).to_track_quat('-Z', 'Y')
    lt = light_at(f'spot{key_}', 'SPOT', p, tg, e, (1.0, 0.92, 0.80), size); lt.data.spot_size = R(ang); lt.data.spot_blend = 0.6
    MUSEUM_LIGHTS.append((lt, e)); SPOTS[key_] = (lt, e); return lt
for k_ in range(5):
    a_ = 2 * math.pi * k_ / 5 + 0.3
    MUSEUM_LIGHTS.append((light_at(f'amb{k_}', 'AREA', (2.3 * math.cos(a_), 2.3 * math.sin(a_), 5.7), (2.3 * math.cos(a_), 2.3 * math.sin(a_), 0), 140, (1.0, 0.93, 0.84), 2.5), 140))


def wall_sign(name, k, x, z, body, w=1.6, h=0.42, size=0.2, m_bg=None, m_txt=None, y=None):
    P_ = empty(name, EX[k], loc=(x, WALLY - 0.16 if y is None else y, z))
    box(name + 'b', (w, 0.02, h), (0, 0, 0), m_bg or M_PLAQ, bv=0.006, parent=P_)
    box(name + 'f', (w + 0.05, 0.016, h + 0.05), (0, 0.006, 0), M_GILT, bv=0.006, parent=P_)
    text3d(name + 't', body, size, (0, -0.012, 0), (R(90), 0, 0), m_txt or M_GILT, P_, extrude=0.003); return P_


def tent_card(name, k, loc, body, size, m_txt, w=0.24, h=0.12, rz=0.0, m_card=None, fwd=0.009):
    """a little folded card standing on a table in exhibit k, text on its front (-y) face; pivot at its base"""
    c_ = empty(name, EX[k], loc=loc); c_.rotation_euler = (0, 0, rz)
    for s_ in (-1, 1): box(f'{name}{s_}', (w, 0.004, h), (0, s_ * h * 0.2, h * 0.48), m_card or M_PAPER, rot=(R(-12 * s_), 0, 0), parent=c_)
    text3d(name + 't', body, size, (0, -h * 0.2 - fwd, h * 0.47), (R(78), 0, 0), m_txt, c_, extrude=0.001); return c_


PLAT_Z = 0.12
M_PLATM = noisy(mat('platm', (0.10, 0.06, 0.04), 0.5, coat=0.2), 10.0, 0.2)
def platform(k, w, d=1.5, y=0.0):
    box(f'plat{k}', (w, d, PLAT_Z), (0, y, PLAT_Z / 2), M_PLATM, bv=0.01, parent=EX[k])


def puffs(name, n, m=None):
    return [prim('uv_sphere', f'{name}{k}', m or M_STEAM, HALL, loc=(0, 0, -50), segments=14, ring_count=8, radius=1.0) for k in range(n)]

def flat_poly(name, pts, m, parent, y=-0.014, th=0.008):
    """a flat island shape on a wall map (local x-z plane), standing out toward -y"""
    vs = [(x_, y, z_) for x_, z_ in pts] + [(x_, y + th, z_) for x_, z_ in pts]; n = len(pts)
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=False)
def flat_xy(name, pts, m, parent, z=0.006, th=0.006):
    vs = [(x_, y_, z) for x_, y_ in pts] + [(x_, y_, z + th) for x_, y_ in pts]; n = len(pts)
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=False)

M_BUSTG = noisy(mat('bustg', (0.62, 0.6, 0.57), 0.55), 6.0, 0.06)        # the display head (fades see-through for the tongue plate)
M_IRONB = noisy(mat('ironb', (0.075, 0.07, 0.068), 0.42, 0.85), 60.0, 0.35, 0.12); M_LOCKIRON = noisy(mat('lockiron', (0.11, 0.09, 0.075), 0.5, 0.8), 40.0, 0.3)
M_TONGUE = mat('tongue', (0.55, 0.28, 0.28), 0.5)
M_BUBBLE = mat('bubble', (0.92, 0.91, 0.88), 0.5)
M_PORC = mat('porc', (0.86, 0.84, 0.8), 0.3, coat=0.4); M_FIGW = noisy(mat('figw', (0.3, 0.17, 0.08), 0.45, coat=0.3), 20.0, 0.3)
M_FIGD = noisy(mat('figd', (0.07, 0.06, 0.06), 0.45, coat=0.3), 20.0, 0.3)
def paintm(n_, c_): return mat(n_, c_, 0.55, coat=0.25)
M_SKIN = paintm('skin', (0.78, 0.6, 0.48)); M_CAP = paintm('cap', (0.88, 0.86, 0.8)); M_HAT = paintm('hat', (0.03, 0.03, 0.035)); M_TROUS = paintm('trous', (0.1, 0.09, 0.08))
M_SCOLD = paintm('dress_scold', (0.16, 0.22, 0.34))
M_DRESS = [paintm(f'dress{k}', c_) for k, c_ in enumerate(((0.42, 0.12, 0.1), (0.2, 0.3, 0.16), (0.45, 0.34, 0.16), (0.3, 0.16, 0.28), (0.12, 0.26, 0.3)))]
M_COAT = [paintm(f'coat{k}', c_) for k, c_ in enumerate(((0.28, 0.16, 0.08), (0.16, 0.16, 0.18), (0.34, 0.25, 0.13), (0.2, 0.12, 0.1)))]
M_OFFC = paintm('offcoat', (0.42, 0.05, 0.05)); M_BEADC = paintm('beadcoat', (0.08, 0.12, 0.3))
M_COBBLE = brick_mat('cobble', (0.33, 0.31, 0.29), (0.25, 0.24, 0.22), (0.12, 0.11, 0.1), 6.0, rough=0.8, plane='xy', bump=0.5, row=0.5, w=0.7, mortar_w=0.06, seed=4.0)
M_ROOF = noisy(mat('roof', (0.28, 0.1, 0.06), 0.7), 30.0, 0.25); M_WALLW = noisy(mat('wallw', (0.72, 0.66, 0.55), 0.8), 10.0, 0.1)
M_GLASS = mat('glass', (0.9, 0.95, 0.95), 0.03, trans=1.0, ior=1.45); M_SAND = mat('sand', (0.8, 0.62, 0.32), 0.9)
M_THROW = noisy(mat('throw', (0.25, 0.3, 0.08), 0.7), 30.0, 0.4); M_THROW2 = noisy(mat('throw2', (0.35, 0.2, 0.06), 0.7), 30.0, 0.4)
M_AWN = brick_mat('awn', (0.6, 0.06, 0.05), (0.85, 0.82, 0.75), (0.85, 0.82, 0.75), 1.0, rough=0.8, plane='xy', bump=0.0, row=2.0, w=0.08, mortar_w=0.0, seed=0.0)


def table(name, k, x, y, w, d, h=0.78):
    box(name + 'l', (w - 0.06, d - 0.06, h - 0.02), (x, y, (h - 0.02) / 2), M_WOODDK, bv=0.012, parent=EX[k])
    box(name + 't', (w, d, 0.03), (x, y, h - 0.005), M_WOOD, bv=0.006, parent=EX[k]); return h + 0.01


def stamp_text(name, body, size, loc, rot, m, parent, rz=0.0):
    st = empty(name, parent, loc=loc); st.rotation_euler = rot
    text3d(name + 't', body, size, (0, 0, 0), (0, 0, rz), m, st, extrude=0.002); st.scale = (1e-4,) * 3; return st


M_GWOOD = noisy(mat('gwood', (0.30, 0.055, 0.04), 0.5, coat=0.12), 18.0, 0.25)          # the replica, painted ox-blood red like the French ones
M_OLDW = noisy(mat('oldw', (0.24, 0.15, 0.08), 0.7), 18.0, 0.3)                          # the old British machines, bare oak
M_BLADE = mat('blade', (0.78, 0.79, 0.8), 0.14, 1.0)
M_ROPE = noisy(mat('rope', (0.5, 0.4, 0.25), 0.9), 120.0, 0.3)
M_HARP = noisy(mat('harp', (0.06, 0.16, 0.1), 0.35, coat=0.4), 10.0, 0.15); M_SOUND = noisy(mat('soundb', (0.75, 0.6, 0.38), 0.5), 12.0, 0.2)
M_WIG = mat('wig', (0.86, 0.85, 0.82), 0.8); M_STOCK = mat('stock', (0.85, 0.84, 0.8), 0.6)
M_POP = noisy(mat('pop', (0.95, 0.86, 0.6), 0.8), 60.0, 0.25); M_TICKET = noisy(mat('ticket', (0.85, 0.3, 0.12), 0.6), 10.0, 0.1)
M_REEL = mat('reel', (0.7, 0.71, 0.73), 0.3, 1.0); M_FILM = mat('film', (0.03, 0.025, 0.02), 0.25)
M_GRAVE = noisy(mat('grave', (0.45, 0.44, 0.42), 0.85), 14.0, 0.25)
M_VELVET = noisy(mat('velvet', (0.4, 0.02, 0.03), 0.8, sheen=0.6), 40.0, 0.2)
M_DUST = mat('dust', (0.7, 0.65, 0.55), 0.95, alpha=0.22); M_DUST.blend_method = 'BLEND'


def easel(name, x, y, w, h, zc):
    """a wooden easel with a board (w x h) centred at height zc; returns the board's front empty (text goes on its -y face)"""
    rt = empty(name, HALL, loc=(x, y, 0))
    for sx in (-1, 1): beam_between(f'{name}_l{sx}', (0.22 * sx * w / 0.5, -0.06, 0.0), (0.06 * sx, 0.02, zc + h / 2 + 0.12), 0.03, 0.03, M_WOOD, rt)
    beam_between(name + '_b', (0, 0.4, 0.0), (0, 0.05, zc + h / 2 + 0.1), 0.03, 0.03, M_WOOD, rt)
    box(name + '_sh', (w + 0.08, 0.06, 0.03), (0, -0.07, zc - h / 2 - 0.02), M_WOOD, parent=rt)
    bd = empty(name + '_bd', rt, loc=(0, -0.05, zc)); bd.rotation_euler = (R(-8), 0, 0)
    box(name + '_p', (w, 0.012, h), (0, 0, 0), M_PAPER, bv=0.003, parent=bd)
    box(name + '_f', (w + 0.03, 0.01, h + 0.03), (0, 0.006, 0), M_WOODDK, parent=bd)
    return bd


def chalk_line(name, p0, p1, parent, m=None, th=0.004):
    """a line drawn on a board (local x-z): a pivot at p0 whose +x runs to p1; scale x 0 -> 1 draws it"""
    p0, p1 = Vector((p0[0], 0, p0[1])), Vector((p1[0], 0, p1[1])); d = p1 - p0
    pv = empty(name, parent, loc=tuple(p0)); pv.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
    box(name + 'l', (d.length, 0.002, th), (d.length / 2, 0, 0), m or M_CHALK, parent=pv); pv.scale = (1e-4, 1, 1); return pv


M_SOIL = noisy(mat('soil', (0.13, 0.085, 0.05), 0.95), 25.0, 0.35); M_GRASS = noisy(mat('grass', (0.12, 0.2, 0.06), 0.9), 40.0, 0.4)
M_BONE = noisy(mat('bone', (0.78, 0.72, 0.6), 0.55, coat=0.15), 18.0, 0.12)
M_SCREEN = noisy(mat('screen', (0.92, 0.93, 0.95), 0.3, emit=(0.92, 0.93, 0.95), estr=0.35), 2.0, 0.02)
M_PALE = paintm('pale', (0.82, 0.8, 0.78)); M_CAPR = paintm('capr', (0.2, 0.17, 0.14))
M_LAMP = emis('lamp', (1.0, 0.62, 0.25), 6.0); M_MOON = emis('moon', (0.85, 0.9, 1.0), 2.2)
M_NIGHT = noisy(mat('night', (0.015, 0.03, 0.07), 0.9), 3.0, 0.2); M_SACK = noisy(mat('sack', (0.5, 0.4, 0.26), 0.95), 90.0, 0.3)
M_SHEET = mat('sheet', (0.86, 0.85, 0.82), 0.8); M_CHALKB = noisy(mat('chalkb', (0.06, 0.09, 0.07), 0.85), 4.0, 0.2)
M_NEWS = noisy(mat('news', (0.82, 0.79, 0.7), 0.85), 8.0, 0.06); M_COIN = mat('coin', (0.85, 0.62, 0.25), 0.3, 1.0)
M_TAG = mat('tag', (0.86, 0.78, 0.55), 0.7); M_PIT = mat('pit', (0.025, 0.017, 0.012), 0.95)
M_CASEG = mat('caseg', (0.92, 0.95, 0.95), 0.04, alpha=0.04, coat=0.15); M_CASEG.blend_method = 'BLEND'
def hide(o): o.scale = (1e-4,) * 3; return o

# ================================================================ props for the gladiator story: gladiators, big hands, a crowd, an emperor, scrolls, wooden swords, palms
M_FLAMEY = emis('flamey', (1.0, 0.72, 0.28), 4.5)
M_SPARK = emis('spark', (1.0, 0.85, 0.45), 9.0)
M_BRONZE = noisy(mat('bronze', (0.62, 0.42, 0.18), 0.3, 1.0), 30.0, 0.25)
M_STEELB = noisy(mat('steelb', (0.55, 0.56, 0.58), 0.25, 1.0), 40.0, 0.2)
M_GRILL = noisy(mat('grill', (0.04, 0.04, 0.045), 0.45, 0.8), 80.0, 0.3)
M_CLOTH = mat('cloth', (0.86, 0.84, 0.78), 0.8, sheen=0.3)
M_SAND2 = noisy(mat('sand2', (0.78, 0.62, 0.38), 0.95), 30.0, 0.15)
M_TRAV = noisy(mat('trav', (0.8, 0.74, 0.62), 0.8), 8.0, 0.12)               # travertine, the Colosseum's stone
M_TRAVD = noisy(mat('travd', (0.58, 0.5, 0.4), 0.85), 8.0, 0.12)
M_REDC = paintm('redc', (0.7, 0.06, 0.05)); M_BLUEC = paintm('bluec', (0.08, 0.2, 0.55)); M_GREENC = paintm('greenc', (0.1, 0.45, 0.15))
M_SHR = paintm('shr', (0.6, 0.08, 0.06)); M_SHB = paintm('shb', (0.12, 0.25, 0.55))
M_TOGA = paintm('toga', (0.9, 0.88, 0.82)); M_PURPLE = paintm('purple', (0.22, 0.03, 0.2)); M_LAUREL = paintm('laurel', (0.2, 0.45, 0.12))
M_HAND = mat('hand', (0.8, 0.6, 0.47), 0.45, coat=0.15, sheen=0.2); M_NAIL = mat('nail', (0.9, 0.74, 0.66), 0.25, coat=0.5)
M_RUDIS = noisy(mat('rudis', (0.55, 0.36, 0.17), 0.55, coat=0.2), 30.0, 0.3)
M_PALM = noisy(mat('palm', (0.18, 0.42, 0.1), 0.6), 30.0, 0.25)
M_SEPIA = noisy(mat('sepia', (0.78, 0.68, 0.5), 0.85), 7.0, 0.12); M_SEPINK = mat('sepink', (0.2, 0.13, 0.07), 0.7)
M_CROWD = [paintm(f'crowd{k}', c_) for k, c_ in enumerate(((0.75, 0.7, 0.6), (0.55, 0.15, 0.12), (0.2, 0.3, 0.55), (0.6, 0.5, 0.2), (0.35, 0.45, 0.25), (0.8, 0.78, 0.72), (0.45, 0.25, 0.4)))]
M_REDL = emis('redl', (1.0, 0.1, 0.06), 2.0)


def gladiator(name, parent, loc, s=1.0, rz=0.0, kind='murm', m_sh=None):
    """a gladiator about 0.3 tall at s = 1, feet on z = 0, facing -y. kind 'murm' (wide-brim helmet, tall shield, straight sword) or
    'thraex' (griffin crest, small square shield, curved sword, two greaves). returns dict root, hips (rotation x leans him),
    arm_r / arm_l (shoulder pivots: rotation x < 0 raises the arm forward), sword, shield"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    m_sh = m_sh or (M_SHR if kind == 'murm' else M_SHB)
    for sx, dy in ((-1, -0.03), (1, 0.025)):                                 # legs: left one forward
        tube(f'{name}_lg{sx}', [(0.018 * sx, dy, 0.012), (0.017 * sx, dy * 0.6, 0.07), (0.02 * sx, dy * 0.2, 0.135)], 0.0125, M_SKIN, rt, seg=10)
        box(f'{name}_ft{sx}', (0.022, 0.04, 0.012), (0.018 * sx, dy - 0.008, 0.006), M_LEATHER, bv=0.004, parent=rt)
        if sx == -1 or kind == 'thraex':
            tube(f'{name}_gr{sx}', [(0.018 * sx, dy, 0.018), (0.017 * sx, dy * 0.7, 0.068)], 0.0145, M_BRONZE, rt, seg=10)
    hp = empty(name + '_hp', rt, loc=(0, 0, 0.135))
    lathe(name + '_lc', [(0.0, -0.03), (0.034, -0.03), (0.036, -0.01), (0.032, 0.012), (0.0, 0.012)], 24, M_CLOTH, hp)      # loincloth
    lathe(name + '_bt', [(0.033, 0.006), (0.036, 0.006), (0.036, 0.022), (0.033, 0.022)], 24, M_BRONZE, hp)                     # belt
    lathe(name + '_to', [(0.0, 0.0), (0.03, 0.0), (0.033, 0.04), (0.038, 0.075), (0.036, 0.095), (0.02, 0.105), (0.0, 0.108)], 24, M_SKIN, hp)
    hd = empty(name + '_hd', hp, loc=(0, 0, 0.13))
    prim('uv_sphere', name + '_hl', M_STEELB, hd, loc=(0, 0, 0.0), segments=24, ring_count=14, radius=1.0, scale=(0.027, 0.03, 0.03))
    prim('uv_sphere', name + '_gl', M_GRILL, hd, loc=(0, -0.018, -0.002), segments=16, ring_count=10, radius=1.0, scale=(0.02, 0.014, 0.019))
    if kind == 'murm':
        lathe(name + '_br', [(0.024, -0.012), (0.04, -0.016), (0.04, -0.012), (0.024, -0.006)], 32, M_STEELB, hd)
        box(name + '_cr', (0.006, 0.05, 0.03), (0, 0.004, 0.036), M_REDC, bv=0.003, parent=hd)
    else:
        tube(name + '_cr', [(0, 0.03, 0.02), (0, 0.005, 0.042), (0, -0.02, 0.044), (0, -0.032, 0.032)], 0.006, M_BLUEC, hd, seg=8)
        lathe(name + '_br', [(0.024, -0.012), (0.032, -0.014), (0.032, -0.01), (0.024, -0.006)], 32, M_STEELB, hd)
    AR = {}
    for sx in (-1, 1):
        ar = empty(f'{name}_ar{sx}', hp, loc=(0.042 * sx, 0, 0.092))
        m_arm = M_GRILL if sx == 1 else M_SKIN                                 # the sword arm wears a padded guard (manica)
        tube(f'{name}_ua{sx}', [(0, 0, 0), (0.004 * sx, -0.004, -0.04), (0.003 * sx, -0.02, -0.07)], 0.0105, M_SKIN if sx == -1 else M_CLOTH, ar, seg=10)
        tube(f'{name}_fa{sx}', [(0.003 * sx, -0.02, -0.07), (0.002 * sx, -0.05, -0.085)], 0.0095, M_SKIN if sx == -1 else M_CLOTH, ar, seg=10)
        prim('uv_sphere', f'{name}_hn{sx}', M_SKIN, ar, loc=(0.002 * sx, -0.057, -0.088), segments=12, ring_count=8, radius=0.011)
        AR[sx] = ar
    sw = empty(name + '_sw', AR[1], loc=(0.002, -0.057, -0.088))                # the sword points on from the hand (-y)
    box(name + '_sg', (0.006, 0.026, 0.006), (0, 0.01, 0.0), M_LEATHER, parent=sw)
    box(name + '_sx', (0.024, 0.004, 0.008), (0, -0.004, 0.0), M_BRONZE, parent=sw)
    if kind == 'murm': box(name + '_sb', (0.012, 0.075, 0.003), (0, -0.043, 0), M_STEELB, parent=sw)
    else:
        box(name + '_sb', (0.01, 0.045, 0.003), (0, -0.028, 0), M_STEELB, parent=sw)
        b2 = box(name + '_sb2', (0.009, 0.035, 0.003), (0, -0.062, -0.007), M_STEELB, parent=sw); b2.rotation_euler = (R(-25), 0, 0)
    sh = empty(name + '_sh', AR[-1], loc=(-0.004, -0.065, -0.085))
    if kind == 'murm':
        o = prim('cylinder', name + '_sc', m_sh, sh, loc=(0, 0, 0), rot=(0, 0, 0), vertices=24, radius=1.0, depth=1.0); o.scale = (0.05, 0.012, 0.075)
        prim('uv_sphere', name + '_bs', M_BRONZE, sh, loc=(0, -0.012, 0.0), segments=12, ring_count=8, radius=0.012)
    else:
        box(name + '_sc', (0.07, 0.01, 0.075), (0, 0, 0), m_sh, bv=0.004, parent=sh)
        prim('uv_sphere', name + '_bs', M_BRONZE, sh, loc=(0, -0.007, 0.0), segments=12, ring_count=8, radius=0.009)
    return dict(root=rt, hips=hp, arm_r=AR[1], arm_l=AR[-1], sword=sw, shield=sh, head=hd)


def big_hand(name, parent, loc, s=1.0, rod=True, m=None):
    """a giant sculpted fist about 0.12 tall at s = 1 on a rod from behind (+y). root rotation y: 0 thumb up, 90 thumb to our left, 180 thumb down.
    returns dict root, thumb (pivot), index (pivot: scale it up to lift the finger)"""
    m = m or M_HAND
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    if rod:
        ro = tube(name + '_rod', [(0, 0.02, 0), (0, 0.3, 0)], 0.008, M_BLACK, parent, seg=10); ro.location = loc; ro.scale = (s, s, s)
    hd = empty(name + '_hd', rt, loc=(0, 0, 0))
    box(name + '_pm', (0.075, 0.05, 0.08), (0, 0.006, 0.0), m, bv=0.02, parent=hd)
    for j in range(4):                                                      # the curled fingers, knuckles toward us
        z_ = 0.027 - 0.018 * j
        o = prim('cylinder', f'{name}_f{j}', m, hd, loc=(0.004, -0.02, z_), rot=(0, R(90), 0), vertices=16, radius=1.0, depth=1.0); o.scale = (0.0105, 0.0105, 0.07)
        for sx in (-1, 1): prim('uv_sphere', f'{name}_fe{j}{sx}', m, hd, loc=(0.004 + 0.035 * sx, -0.02, z_), segments=12, ring_count=8, radius=0.0105)
    th = empty(name + '_th', hd, loc=(-0.03, -0.006, 0.03))
    tube(name + '_t1', [(0, 0, 0), (-0.004, -0.002, 0.03), (-0.002, -0.004, 0.052)], 0.0125, m, th, seg=12)
    prim('uv_sphere', name + '_tt', m, th, loc=(-0.002, -0.004, 0.052), segments=12, ring_count=8, radius=0.0125)
    prim('uv_sphere', name + '_tn', M_NAIL, th, loc=(-0.002, -0.014, 0.048), segments=10, ring_count=6, radius=1.0, scale=(0.008, 0.003, 0.009))
    ix = empty(name + '_ix', hd, loc=(0.03, -0.018, 0.034)); ix.scale = (1e-4,) * 3
    tube(name + '_i1', [(0, 0, 0), (0.0, 0.0, 0.06)], 0.0105, m, ix, seg=12)
    prim('uv_sphere', name + '_it', m, ix, loc=(0, 0, 0.06), segments=12, ring_count=8, radius=0.0105)
    prim('uv_sphere', name + '_in', M_NAIL, ix, loc=(0, -0.009, 0.056), segments=10, ring_count=6, radius=1.0, scale=(0.007, 0.003, 0.008))
    tube(name + '_wr', [(0.0, 0.01, -0.035), (0.0, 0.012, -0.075)], 0.026, m, hd, seg=16)
    lathe(name + '_cf', [(0.028, -0.07), (0.034, -0.07), (0.034, -0.1), (0.028, -0.1)], 24, M_TOGA, hd, loc=(0, 0.012, 0.0))
    return dict(root=rt, thumb=th, index=ix, hand=hd)


def fan(name, parent, loc, m, s=1.0):
    """a tiny spectator about 0.04 tall: a body and a head; returns its root (bob its z)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cone', name + '_b', m, rt, loc=(0, 0, 0.012), vertices=10, radius1=0.011, radius2=0.007, depth=0.024)
    prim('uv_sphere', name + '_h', M_SKIN, rt, loc=(0, 0, 0.03), segments=10, ring_count=6, radius=0.0068)
    return rt


def arena(name, parent, loc, s=1.0, n_fans=(22, 26, 30), arc=(R(-20), R(200)), seed=0):
    """a little Colosseum: sand floor, the arena wall, three tiers of seats round the back with fans, arches on the outside.
    returns dict root, fans [(root, base z, phase)], cloth list (empty)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rr = random.Random(seed)
    prim('cylinder', name + '_sd', M_SAND2, rt, loc=(0, 0, 0.005), vertices=64, radius=0.26, depth=0.01)
    def ring_seg(nm, r0, r1, z0, z1, m_, a0, a1, n=40):
        vs, fs = [], []
        for i in range(n + 1):
            a_ = a0 + (a1 - a0) * i / n; c_, s_ = math.cos(a_), math.sin(a_)
            vs += [(r0 * c_, r0 * s_, z0), (r1 * c_, r1 * s_, z0), (r1 * c_, r1 * s_, z1), (r0 * c_, r0 * s_, z1)]
        for i in range(n):
            b0, b1 = 4 * i, 4 * (i + 1)
            for q in range(4): fs.append((b0 + q, b0 + (q + 1) % 4, b1 + (q + 1) % 4, b1 + q))
        fs.append((0, 1, 2, 3)); fs.append((4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n))
        return mesh(nm, vs, fs, m_, rt, smooth_=False)
    ring_seg(name + '_pd', 0.26, 0.29, 0.0, 0.05, M_TRAV, 0, 2 * math.pi, 64)                          # the podium wall round the sand
    tiers = [(0.29, 0.35, 0.05, 0.075), (0.35, 0.41, 0.075, 0.1), (0.41, 0.47, 0.1, 0.125)]
    FANS = []
    for ti, (r0, r1, z0, z1) in enumerate(tiers):
        ring_seg(f'{name}_t{ti}', r0, r1, 0.0, z1, M_TRAVD if ti % 2 else M_TRAV, arc[0], arc[1], 40)
        n = n_fans[ti]
        for j in range(n):
            a_ = arc[0] + (arc[1] - arc[0]) * (j + 0.5 + 0.3 * rr.uniform(-1, 1)) / n; rm = (r0 + r1) / 2 + 0.008
            f_ = fan(f'{name}_f{ti}_{j}', rt, (rm * math.cos(a_), rm * math.sin(a_), z1), M_CROWD[rr.randrange(len(M_CROWD))], 1.0 + 0.15 * rr.random())
            f_.rotation_euler = (0, 0, a_ + math.pi / 2); FANS.append((f_, z1, rr.uniform(0, 6.28)))
    ring_seg(name + '_ow', 0.47, 0.5, 0.0, 0.2, M_TRAV, arc[0], arc[1], 40)                               # the outer wall with arches
    for j in range(16):
        a_ = arc[0] + (arc[1] - arc[0]) * (j + 0.5) / 16
        o = box(f'{name}_ac{j}', (0.035, 0.012, 0.06), (0.502 * math.cos(a_), 0.502 * math.sin(a_), 0.07), M_PIT, parent=rt); o.rotation_euler = (0, 0, a_ + math.pi / 2)
        o = box(f'{name}_ac2{j}', (0.03, 0.012, 0.045), (0.502 * math.cos(a_), 0.502 * math.sin(a_), 0.15), M_PIT, parent=rt); o.rotation_euler = (0, 0, a_ + math.pi / 2)
    return dict(root=rt, fans=FANS)


def roman(name, parent, loc, s=1.0, rz=0.0, m_toga=None, laurel=False, m_trim=None):
    """a Roman in a toga about 0.15 tall at s = 1 (feet on z = 0, facing -y); laurel = a gold-green wreath. returns dict root, arm_r"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    lathe(name + '_tg', [(0.0, 0.0), (0.03, 0.0), (0.026, 0.04), (0.022, 0.08), (0.02, 0.1), (0.012, 0.108), (0.0, 0.11)], 28, m_toga or M_TOGA, rt)
    if m_trim: tube(name + '_tr', [(-0.02, -0.012, 0.1), (0.0, -0.022, 0.06), (0.024, -0.016, 0.01)], 0.004, m_trim, rt, seg=8)
    prim('uv_sphere', name + '_h', M_SKIN, rt, loc=(0, 0, 0.125), segments=18, ring_count=10, radius=0.017)
    prim('uv_sphere', name + '_hr', M_TROUS, rt, loc=(0, 0.004, 0.131), segments=14, ring_count=8, radius=1.0, scale=(0.0175, 0.0175, 0.012))
    for sx in (-1, 1): prim('uv_sphere', f'{name}_e{sx}', M_HAT, rt, loc=(0.006 * sx, -0.016, 0.127), segments=8, ring_count=6, radius=0.0024)
    if laurel: lathe(name + '_lr', [(0.016, -0.003), (0.021, -0.003), (0.021, 0.003), (0.016, 0.003)], 24, M_LAUREL, rt, loc=(0, 0.002, 0.135))
    ar = empty(name + '_ar', rt, loc=(0.022, 0, 0.096))
    tube(name + '_a', [(0, 0, 0), (0.006, -0.01, -0.03), (0.004, -0.03, -0.045)], 0.0065, m_toga or M_TOGA, ar, seg=8)
    prim('uv_sphere', name + '_hn', M_SKIN, ar, loc=(0.004, -0.034, -0.047), segments=10, ring_count=6, radius=0.0065)
    return dict(root=rt, arm_r=ar)


def scroll(name, parent, loc, w=0.4, s=1.0, rz=0.0, m_txt=None, title=None, lines=6):
    """a parchment scroll lying open on a table: a left rod fixed, a right rod that rolls out; returns dict root, sheet (scale x 0..1), rod (move it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    tube(name + '_r0', [(-w / 2, -0.09, 0.012), (-w / 2, 0.09, 0.012)], 0.012, M_WOODDK, rt, seg=12)
    sh = empty(name + '_sh', rt, loc=(-w / 2, 0, 0.003))
    box(name + '_p', (w, 0.16, 0.003), (w / 2, 0, 0), M_PARCH, parent=sh)
    if title: text3d(name + '_tt', title, 0.022, (w / 2, 0.045, 0.002), (0, 0, 0), m_txt or M_SEPINK, sh, extrude=0.0006)
    for j in range(lines):
        box(f'{name}_l{j}', (w * (0.75 - 0.1 * (j % 3)), 0.006, 0.0008), (w / 2, 0.015 - 0.018 * j, 0.002), M_SEPINK, parent=sh)
    rd = empty(name + '_rd', rt, loc=(w / 2, 0, 0.012))
    tube(name + '_r1', [(0, -0.09, 0), (0, 0.09, 0)], 0.014, M_WOODDK, rd, seg=12)
    return dict(root=rt, sheet=sh, rod=rd, w=w)


def rudis(name, parent, loc, s=1.0, rot=(0, 0, 0)):
    """the wooden sword a gladiator got with his freedom, about 0.3 long at s = 1, lying flat (blade along +x)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = rot
    box(name + '_b', (0.22, 0.03, 0.008), (0.06, 0, 0), M_RUDIS, bv=0.003, parent=rt)
    prim('cone', name + '_p', M_RUDIS, rt, loc=(0.18, 0, 0), rot=(0, R(90), 0), vertices=4, radius1=0.021, radius2=0.0, depth=0.04).scale = (0.4, 1.0, 1.0)
    box(name + '_g', (0.012, 0.06, 0.012), (-0.055, 0, 0), M_RUDIS, bv=0.003, parent=rt)
    tube(name + '_h', [(-0.06, 0, 0), (-0.12, 0, 0)], 0.008, M_LEATHER, rt, seg=8)
    prim('uv_sphere', name + '_k', M_RUDIS, rt, loc=(-0.125, 0, 0), segments=10, ring_count=6, radius=0.012)
    return rt


def palm(name, parent, loc, s=1.0, rot=(0, 0, 0)):
    """a palm branch (the winner's prize) about 0.35 long at s = 1, lying flat along +x"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = rot
    tube(name + '_st', [(-0.17, 0, 0), (0.0, 0.0, 0.004), (0.17, 0.01, 0.0)], 0.004, M_PALM, rt, seg=6)
    for j in range(14):
        x_ = -0.1 + 0.019 * j; ln = 0.07 * (1 - abs(j - 6) / 9)
        for sy in (-1, 1):
            o = prim('cone', f'{name}_l{j}{sy}', M_PALM, rt, loc=(x_ + 0.02, sy * ln / 2, 0.003), rot=(R(90) * sy, 0, R(25) * sy), vertices=4, radius1=0.006, radius2=0.0, depth=ln)
            o.scale = (1.0, 0.3, 1.0)
    return rt


def hourglass(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    for z_ in (0.0, 0.14): prim('cylinder', f'{name}_e{z_}', M_WOODDK, rt, loc=(0, 0, z_), vertices=24, radius=0.045, depth=0.012)
    for j in range(3):
        a_ = 2 * math.pi * j / 3; tube(f'{name}_p{j}', [(0.038 * math.cos(a_), 0.038 * math.sin(a_), 0.0), (0.038 * math.cos(a_), 0.038 * math.sin(a_), 0.14)], 0.004, M_WOODDK, rt, seg=6)
    lathe(name + '_g', [(0.0, 0.006), (0.03, 0.01), (0.032, 0.03), (0.006, 0.07), (0.032, 0.11), (0.03, 0.13), (0.0, 0.134)], 24, M_CASEG, rt)
    sb = lathe(name + '_sb', [(0.0, 0.007), (0.028, 0.012), (0.02, 0.035), (0.0, 0.045)], 20, M_SAND2, rt)
    stp = lathe(name + '_st', [(0.0, 0.07), (0.006, 0.072), (0.026, 0.1), (0.027, 0.12), (0.0, 0.125)], 20, M_SAND2, rt)
    return dict(root=rt, bottom=sb, top=stp)


def clapper(name, parent, loc, s=1.0, rz=0.0):
    """a film clapperboard about 0.2 wide at s = 1; returns the top stick's pivot (rotation y opens it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_b', (0.2, 0.012, 0.14), (0, 0, 0.07), M_HAT, bv=0.003, parent=rt)
    for j in range(3): box(f'{name}_ln{j}', (0.17, 0.002, 0.004), (0, -0.007, 0.03 + 0.03 * j), M_WHITE, parent=rt)
    pv = empty(name + '_pv', rt, loc=(-0.1, 0, 0.145))
    box(name + '_s', (0.2, 0.014, 0.025), (0.1, 0, 0.0125), M_HAT, bv=0.002, parent=pv)
    for j in range(5): box(f'{name}_st{j}', (0.018, 0.003, 0.026), (0.02 + 0.04 * j, -0.007, 0.0125), M_WHITE, rot=(0, R(30), 0), parent=pv)
    return pv


def sparks(name, parent, n=10):
    return [prim('uv_sphere', f'{name}{k}', M_SPARK, parent, loc=(0, 0, -50), segments=6, ring_count=4, radius=1.0) for k in range(n)]


def sparks_frame(SP, centre, t, t0, seed=0, spread=0.12, dur=0.35):
    """a burst of sparks from `centre` (a Vector in the parent's frame) starting at t0"""
    u = (t - t0) / dur
    for k, o in enumerate(SP):
        if u <= 0 or u >= 1: o.location = (0, 0, -50); o.scale = (1e-4,) * 3; continue
        a_ = 2.4 * k + seed; el = 0.6 + 0.5 * h1(k + seed); v = spread * (0.6 + 0.6 * h1(k * 3 + seed))
        d_ = Vector((math.cos(a_) * math.cos(el), math.sin(a_) * math.cos(el) * 0.5, math.sin(el)))
        o.location = centre + d_ * v * u - Vector((0, 0, 0.12 * u * u)); o.scale = ((0.004 * (1 - u)) + 1e-4,) * 3
# ---------------------------------------------------------------- exhibit helpers (everything in an exhibit's own frame: x right, y toward its wall, z up)
def plate(name, k, x, y, z, body, w=0.5, size=0.03, h=0.075):
    box(name, (w, 0.012, h), (x, y, z), M_GILT, bv=0.003, parent=EX[k])
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, EX[k], extrude=0.001)


def pedestal(name, k, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, EX[k], loc=(x, y, 0))
    return h


def plinth(name, k, w, d, h, x=0.0, y=0.1):
    box(name, (w, d, h), (x, y, h / 2), M_WOODDK, bv=0.012, parent=EX[k])
    box(name + 't', (w + 0.03, d + 0.03, 0.025), (x, y, h + 0.012), M_WOOD, bv=0.006, parent=EX[k]); return h + 0.025


def stand(name, k, x, y, h, m=None):
    """a thin black stand from the floor up to height h (a big hand sits on top of it)"""
    prim('cylinder', name + '_b', M_BLACK, EX[k], loc=(x, y, 0.01), vertices=24, radius=0.12, depth=0.02)
    tube(name + '_p', [(x, y, 0.02), (x, y, h)], 0.012, M_BLACK, EX[k], seg=10)


# ================================================================ exhibit 0: the clash in a little Colosseum (frame one is right on the swords)
K0 = 0
TOP0 = plinth('pl0b', K0, 1.25, 1.15, 0.85, y=0.12)
AR0 = arena('ar0', EX[K0], (0, 0.12, TOP0), 1.12, n_fans=(24, 28, 32), seed=1)
G0 = TOP0 + 0.011
PR0 = gladiator('pr0', EX[K0], (-0.085, 0.1, G0), 0.52, rz=R(90), kind='murm')
VE0 = gladiator('ve0', EX[K0], (0.085, 0.1, G0), 0.52, rz=R(-90), kind='thraex')
SP0 = sparks('sp0', EX[K0], 12)
plate('pl0', K0, 0, -0.47, 0.72, 'THE COLOSSEUM, 80 AD', 0.56, 0.03)
wall_sign('sg0', K0, 0, 2.3, 'OPENING DAY', 1.5, 0.4, 0.17)
track_spot('e0', K0, (0, 0.1, 1.0), 900, ang=42)

# ================================================================ exhibit 1: Priscus and Verus; the rule - lift a finger to quit
K1 = 1
for j, (x_, nm, kd) in enumerate(((-0.34, 'PRISCUS', 'murm'), (0.34, 'VERUS', 'thraex'))):
    tp = pedestal(f'pd1{j}', K1, x_, 0.05, 0.9, 0.2)
    g_ = gladiator(f'st1{j}', EX[K1], (x_, 0.05, tp), 0.95, rz=R(14 if j == 0 else -14), kind=kd)
    plate(f'pl1{j}', K1, x_, -0.16, 0.75, nm, 0.3, 0.032)
    if j == 0: ST1A = g_
    else: ST1B = g_
stand('sd1', K1, 0, 0.05, 1.22)
BH1 = big_hand('bh1', EX[K1], (0, 0.05, 1.32), 1.5, rod=False)
SG1 = wall_sign('sg1', K1, 0, 2.15, 'LIFT A FINGER = I QUIT', 1.7, 0.36, 0.13); hide(SG1)
track_spot('e1', K1, (0, 0.05, 1.2), 950, ang=46)

# ================================================================ exhibit 2: they fight so long the crowd begs for both to go free
K2 = 2
TOP2 = plinth('pl2b', K2, 1.2, 0.95, 0.85, y=0.12)
AR2 = arena('ar2', EX[K2], (0, 0.15, TOP2), 1.05, n_fans=(22, 26, 30), arc=(R(10), R(170)), seed=7)
G2 = TOP2 + 0.011
CL2 = []                                               # white cloths waved by the crowd
for j, (f_, z0, ph) in enumerate(AR2['fans']):
    if j % 2: continue
    pv = empty(f'cl2{j}', f_, loc=(0.0, -0.004, 0.04)); o = box(f'cl2b{j}', (0.016, 0.002, 0.012), (0.008, 0, 0.006), M_CLOTH, parent=pv)
    pv.scale = (1e-4,) * 3; CL2.append((pv, ph))
PR2 = gladiator('pr2', EX[K2], (-0.08, 0.08, G2), 0.48, rz=R(90), kind='murm')
VE2 = gladiator('ve2', EX[K2], (0.08, 0.08, G2), 0.48, rz=R(-90), kind='thraex')
HG2 = hourglass('hg2', EX[K2], (0.33, -0.24, TOP2), 1.3)
plate('pl2', K2, 0, -0.38, 0.72, 'HOURS OF FIGHTING', 0.5, 0.03)
track_spot('e2', K2, (0, 0.1, 1.0), 950, ang=44)

# ================================================================ exhibit 3: the emperor Titus must choose; every movie shows the same thing
K3 = 3
TOP3 = plinth('pl3b', K3, 0.75, 0.6, 0.95, x=-0.12, y=0.12)
box('dr3', (0.78, 0.02, 0.35), (-0.12, -0.195, TOP3 - 0.2), M_PURPLE, bv=0.004, parent=EX[K3])                # purple drape on the box
for j in range(5): box(f'dr3g{j}', (0.78, 0.022, 0.012), (-0.12, -0.196, TOP3 - 0.05 - 0.07 * j), M_GOLD, parent=EX[K3]) if j == 0 else None
TI3 = roman('ti3', EX[K3], (-0.12, 0.15, TOP3), 2.1, m_toga=M_TOGA, laurel=True, m_trim=M_PURPLE)
stand('sd3', K3, 0.34, 0.0, 1.22)
BH3 = big_hand('bh3', EX[K3], (0.34, 0.0, 1.32), 1.5, rod=False)
TOP3b = table('tab3', K3, 0.36, -0.15, 0.4, 0.3, 0.8)
CLP3 = clapper('cp3', EX[K3], (0.36, -0.15, TOP3b), 1.0, rz=R(-15)); hide(CLP3.parent)
plate('pl3', K3, -0.12, -0.21, 0.6, 'EMPEROR TITUS', 0.45, 0.032)
track_spot('e3', K3, (0.05, 0.05, 1.3), 950, ang=46)

# ================================================================ exhibit 4: the myth - thumbs down, and the loser dies
K4 = 4
HANDS4 = []
for j in range(5):
    x_ = -0.5 + 0.25 * j
    HANDS4.append(big_hand(f'bh4{j}', EX[K4], (x_ * 0.8, WALLY - 0.4, 1.8 + 0.06 * ((j + 1) % 2)), 1.45))
TOP4 = plinth('pl4b', K4, 0.95, 0.65, 0.8, y=0.0)
box('sd4', (0.8, 0.5, 0.012), (0, 0.0, TOP4 + 0.006), M_SAND2, parent=EX[K4])
LO4 = gladiator('lo4', EX[K4], (0.12, 0.02, TOP4 + 0.012 + 0.03), 0.75, kind='thraex'); LO4['root'].rotation_euler = (R(-90), 0, R(90))
WI4 = gladiator('wi4', EX[K4], (-0.2, 0.0, TOP4 + 0.012), 0.75, rz=R(70), kind='murm')
REDL4 = light_at('redl4', 'AREA', LW(K4, 0, -0.9, 2.4), LW(K4, 0, 0.3, 1.4), 0.0, (1.0, 0.12, 0.08), 1.5)
plate('pl4', K4, 0, -0.34, 0.6, 'THUMBS DOWN = DEATH?', 0.6, 0.03)
track_spot('e4', K4, (0, 0.2, 1.4), 900, ang=50)

# ================================================================ exhibit 5: not what happened - both lifted a finger at the same time
K5 = 5
TOP5 = plinth('pl5b', K5, 0.95, 0.6, 0.85, y=0.05)
box('sd5', (0.85, 0.5, 0.012), (0, 0.05, TOP5 + 0.006), M_SAND2, parent=EX[K5])
PR5 = gladiator('pr5', EX[K5], (-0.16, 0.05, TOP5 + 0.012), 0.8, rz=R(70), kind='murm')
VE5 = gladiator('ve5', EX[K5], (0.16, 0.05, TOP5 + 0.012), 0.8, rz=R(-70), kind='thraex')
BH5 = [big_hand(f'bh5{j}', EX[K5], (x_, WALLY - 0.34, 1.72), 1.15) for j, x_ in enumerate((-0.3, 0.3))]
STAMP5 = stamp_text('stamp5', 'NOPE', 0.17, (0, WALLY - 0.22, 2.02), (R(90), 0, 0), M_STAMP, EX[K5], rz=R(-8)); hide(STAMP5)
plate('pl5', K5, 0, -0.26, 0.72, 'EQUAL THEY YIELDED', 0.5, 0.03)
track_spot('e5', K5, (0, 0.1, 1.3), 950, ang=46)

# ================================================================ exhibit 6: a tie - both won, both free: two wooden swords and two palms
K6 = 6
TOP6 = pedestal('pd6', K6, 0, 0.05, 1.0, 0.36)
box('cu6', (0.5, 0.4, 0.05), (0, 0.05, TOP6 + 0.025), M_VELVET, bv=0.02, parent=EX[K6])
C6 = TOP6 + 0.052
RU6 = [rudis('ru6a', EX[K6], (0.02, 0.0, C6 + 0.01), 1.2, rot=(0, 0, R(30))), rudis('ru6b', EX[K6], (-0.02, 0.0, C6 + 0.022), 1.2, rot=(0, 0, R(150)))]
PA6 = [palm('pa6a', EX[K6], (0.0, 0.14, C6 + 0.006), 1.0, rot=(0, 0, R(12))), palm('pa6b', EX[K6], (0.0, 0.12, C6 + 0.012), 1.0, rot=(0, 0, R(168)))]
for o in RU6 + PA6: hide(o)
FR6 = tent_card('fr6', K6, (0.0, -0.18, C6 - 0.02), 'FREE', 0.05, M_STAMP, w=0.2, h=0.09); hide(FR6)
plate('pl6', K6, 0, -0.32, 0.8, 'BOTH WON', 0.36, 0.034)
track_spot('e6', K6, (0, 0.05, 1.1), 950, ang=36)

# ================================================================ exhibit 7: the only fight ever written down in detail - Martial's poem
K7 = 7
TOP7 = table('tab7', K7, 0, 0.0, 0.85, 0.5, 0.88)
SC7 = scroll('sc7', EX[K7], (0.0, -0.02, TOP7), 0.6, 1.0, title='MARTIAL, 80 AD', lines=6)
SC7['sheet'].scale = (1e-4, 1, 1); SC7['rod'].location.x = -0.3
QU7 = empty('qu7', EX[K7], loc=(0.34, 0.14, TOP7))
lathe('qu7i', [(0.0, 0.0), (0.03, 0.0), (0.032, 0.03), (0.02, 0.045), (0.0, 0.045)], 20, M_INK, QU7)
tube('qu7s', [(0.01, 0, 0.03), (0.05, 0.03, 0.22)], 0.003, M_WHITE, QU7, seg=6)
prim('uv_sphere', 'qu7f', M_WHITE, QU7, loc=(0.04, 0.025, 0.17), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
wall_sign('sg7', K7, 0, 2.0, 'THE ONLY ONE', 1.4, 0.38, 0.16)
plate('pl7', K7, 0, -0.26, 0.82, 'A POEM BY MARTIAL', 0.45, 0.03)
track_spot('e7', K7, (0, 0.0, 1.0), 950, ang=40)

# ================================================================ exhibit 8: old Roman books only say "turned thumb" - nobody knows which way
K8 = 8
TOP8 = table('tab8', K8, 0, -0.05, 0.9, 0.5, 0.82)
SC8 = scroll('sc8', EX[K8], (-0.2, -0.05, TOP8), 0.36, 1.0, title='POLLICE VERSO', lines=4)
TC8 = tent_card('tc8', K8, (0.24, -0.12, TOP8), '= TURNED THUMB', 0.026, M_STAMP, w=0.3, h=0.08)
stand('sd8', K8, 0.05, 0.25, 1.38)
BH8 = big_hand('bh8', EX[K8], (0.05, 0.25, 1.48), 1.7, rod=False)
QM8 = []
for j in range(3):
    o = text3d(f'qm8{j}', '?', 0.11, (0, 0, 0), (R(90), 0, 0), M_STAMP, EX[K8], extrude=0.006); hide(o); QM8.append(o)
track_spot('e8', K8, (0, 0.1, 1.25), 950, ang=46)

# ================================================================ exhibit 9: the twist - a painting from 1872 made thumbs down famous
K9 = 9
PA9 = empty('pa9', EX[K9], loc=(0, WALLY - 0.15, 1.72))
box('pa9c', (1.0, 0.02, 0.66), (0, 0, 0), M_SEPIA, parent=PA9); box('pa9f', (1.1, 0.016, 0.76), (0, 0.008, 0), M_GILT, bv=0.01, parent=PA9)
box('pa9w', (1.0, 0.012, 0.22), (0, -0.012, 0.18), M_TRAVD, parent=PA9)                                      # the stands behind
for j in range(26):                                                                                           # the crowd, flat, thumbs down
    x_ = -0.46 + 0.0368 * j; z_ = 0.12 + 0.07 * (j % 3) * 0.5
    o = prim('uv_sphere', f'pa9h{j}', M_SEPINK, PA9, loc=(x_, -0.02, z_ + 0.06), segments=8, ring_count=6, radius=1.0, scale=(0.012, 0.004, 0.012))
    box(f'pa9t{j}', (0.005, 0.004, 0.02), (x_ + 0.01, -0.02, z_ + 0.02), M_FLAME2 if j % 4 == 0 else M_SEPINK, parent=PA9)
g9a = gladiator('pg9a', PA9, (-0.08, -0.02, -0.3), 1.15, kind='murm'); g9a['root'].scale = (1.15, 0.06, 1.15)
g9b = gladiator('pg9b', PA9, (0.12, -0.02, -0.3), 1.0, kind='thraex'); g9b['root'].rotation_euler = (0, R(-85), 0); g9b['root'].scale = (1.0, 0.06, 1.0)
plate('pl9', K9, 0, WALLY - 0.15, 1.27, 'POLLICE VERSO', 0.45, 0.03)
STAMP9 = stamp_text('stamp9', '1872', 0.26, (0, -0.08, 0.0), (R(90), 0, 0), M_STAMP, PA9, rz=R(-8)); hide(STAMP9)
TOP9 = pedestal('pd9', K9, 0.0, -0.25, 0.9, 0.22)
BH9 = big_hand('bh9', EX[K9], (0.0, -0.25, TOP9 + 0.1), 1.1, rod=False); BH9['root'].rotation_euler = (0, R(180), 0)
track_spot('e9', K9, (0, 0.4, 1.55), 1000, ang=42)
# ================================================================ moving bits: event times (each pinned to its word; see events.py / events.json)
EV = json.load(open(os.path.join(HERE, 'events.json')))
globals().update({'T_' + k: v for k, v in EV.items()})
bpy.context.view_layer.update()
def wpos(o, off=(0, 0, 0)): return o.matrix_world @ Vector(off)
# ================================================================ animation and the one continuous camera move
def key(t, p, q, lens): return (t, Vector(p), Vector(q), lens)
def interp(keys, t):
    if t <= keys[0][0]: k0 = k1 = keys[0]; u = 0.0
    elif t >= keys[-1][0]: k0 = k1 = keys[-1]; u = 0.0
    else:
        i = max(j for j in range(len(keys)) if keys[j][0] <= t); k0, k1 = keys[i], keys[i + 1]; u = sm((t - k0[0]) / (k1[0] - k0[0]))
    c0, c1 = k0[1], k1[1]; a0, a1 = k0[2], k1[2]
    d0 = (a0 - c0).normalized(); d1 = (a1 - c1).normalized(); cp = c0.lerp(c1, u); dr = d0.slerp(d1, u) if d0.dot(d1) > -0.99 else d1
    fl = lerp((a0 - c0).length, (a1 - c1).length, u)
    return cp, cp + dr * fl, lerp(k0[3], k1[3], u)
def pop(t, t0, dur=0.25, over=0.3):
    u = clamp((t - t0) / dur, 0, 1); return max(1e-4, u + over * math.sin(math.pi * u)) if u > 0 else 1e-4


def unpop(t, t0, dur=0.25):
    return max(1e-4, 1 - smooth(t0, t0 + dur, t))


def slam(t, t0):
    """stamp scale: 2.4x down to 1 in 0.12 s, a squash wobble after; 1e-4 before"""
    u = clamp((t - t0) / 0.12, 0, 1)
    if u <= 0: return (1e-4,) * 3
    d = t - t0 - 0.12; sq = 0.1 * math.exp(-d * 16) * math.cos(d * 40) if d > 0 else 0.0
    s = 2.4 - 1.4 * u * u; return (s * (1 + sq), s, s * (1 - sq))


def hop(t, t0, h=0.02, n=1.0):
    d = t - t0; return h * abs(math.sin(d * 9)) * math.exp(-d * 3.5) if 0 < d < 1.6 * n else 0.0


def snap_ang(t, t0, a_open, wob_=0.06):
    """open at a_open, slams shut at t0 with a little bounce"""
    if t < t0 - 0.12: return a_open * (1 - 0.3 * t / (t0 - 0.12))                  # already creeping shut at frame one
    if t < t0: u = (t - (t0 - 0.12)) / 0.12; return 0.7 * a_open * (1 - u * u)
    d = t - t0; return wob_ * abs(math.sin(d * 20)) * math.exp(-d * 9)


def spring_ang(t, t0, a_):
    """closed, then springs open at t0 with an overshoot"""
    if t < t0: return 0.0
    d = t - t0; return a_ * (1 - math.exp(-d * 9) * math.cos(d * 18))



def spill(objs, src_pt, rest_fn, t, t0, t1, seed=0):
    """bits fly out of src_pt between t0 and t1 (staggered) and land at rest_fn(k)"""
    for k, (o, r_) in enumerate(objs):
        ts = t0 + (t1 - t0) * k / max(1, len(objs) - 1)
        u = clamp((t - ts) / 0.45, 0, 1)
        if t < ts: o.scale = (1e-4,) * 3; continue
        a = src_pt; b = rest_fn(k, r_)
        p = a.lerp(b, u); p.z = a.z + (b.z - a.z) * u * u + 0.12 * math.sin(math.pi * u) * (1 - u)
        o.location = p; o.scale = (1.0,) * 3




def CKL(t, k, p, q, lens):
    """a camera key in exhibit k's own frame"""
    return key(t, LW(k, *p), LW(k, *q), lens)


def wrap_t(t):
    """time measured from the loop seam (... -1, 0, 1 ... across the end and the start), so anything driven by it matches at the seam"""
    return t if t < TOTAL / 2 else t - TOTAL


C0 = ((0.035, -0.2, G0 + 0.1), (0.0, 0.1, G0 + 0.085), 30)            # frame one: right on the swords (and the loop's last frame)
CK = [
    CKL(0.0, K0, *C0),
    CKL(T_COLOSSEUM, K0, (0.08, -0.75, G0 + 0.28), (0.0, 0.14, G0 + 0.08), 29),                       # ease back: the arena and its crowd
    CKL(B[1] - 0.42, K0, (0.12, -1.25, G0 + 0.48), (0.0, 0.18, G0 + 0.08), 28),
    CKL(B[1] + 0.4, K1, (0.0, -1.25, 1.42), (0.0, 0.05, 1.22), 30),                                  # Priscus and Verus; the finger rule
    CKL(T_LIFTS - 0.2, K1, (0.0, -1.1, 1.42), (0.0, 0.05, 1.28), 30),
    CKL(B[2] - 0.42, K1, (0.0, -1.1, 1.42), (0.0, 0.05, 1.38), 31),
    CKL(B[2] + 0.4, K2, (0.03, -0.85, 1.2), (0.0, 0.12, 0.95), 30),                                # the long fight; the crowd begs
    CKL(B[3] - 0.42, K2, (0.02, -0.72, 1.16), (0.0, 0.12, 0.95), 30),
    CKL(B[3] + 0.4, K3, (0.06, -1.15, 1.38), (0.06, 0.05, 1.2), 30),                                # the emperor; every movie
    CKL(T_MOVIE - 0.3, K3, (0.12, -1.08, 1.36), (0.12, 0.0, 1.15), 30),
    CKL(B[4] - 0.3, K3, (0.2, -1.25, 1.35), (0.25, -0.05, 1.05), 30),
    CKL(B[4] + 0.4, K4, (0.0, -0.95, 1.78), (0.0, 0.3, 1.78), 26),                                 # thumbs down ...
    CKL(T_DOWN4 + 0.1, K4, (0.0, -0.9, 1.72), (0.0, 0.3, 1.72), 26),
    CKL(T_LOSER, K4, (0.0, -1.3, 1.4), (0.0, 0.1, 1.05), 30),                                       # ... and the loser dies
    CKL(B[5] - 0.25, K4, (0.0, -1.25, 1.38), (0.0, 0.1, 1.05), 30),
    CKL(B[5] + 0.4, K5, (0.0, -1.25, 1.45), (0.0, 0.15, 1.38), 30),                                   # NOPE: both lift a finger
    CKL(B[6] - 0.42, K5, (0.0, -1.12, 1.42), (0.0, 0.15, 1.36), 30),
    CKL(B[6] + 0.4, K6, (0.04, -0.6, 1.5), (0.0, 0.05, 1.06), 32),                                # wooden swords and palms
    CKL(B[7] - 0.42, K6, (0.02, -0.52, 1.46), (0.0, 0.05, 1.06), 32),
    CKL(B[7] + 0.4, K7, (0.0, -0.75, 1.32), (0.0, 0.0, 0.9), 30),                                   # Martial's poem
    CKL(B[8] - 0.42, K7, (0.0, -0.66, 1.28), (0.0, 0.0, 0.9), 30),
    CKL(B[8] + 0.4, K8, (0.0, -1.35, 1.4), (0.0, 0.05, 1.15), 30),                                  # turned thumb - which way?
    CKL(T_NOBODY - 0.2, K8, (0.0, -1.2, 1.42), (0.03, 0.1, 1.25), 30),
    CKL(B[9] - 0.42, K8, (0.0, -1.05, 1.45), (0.05, 0.2, 1.42), 30),
    CKL(B[9] + 0.4, K9, (0.0, -1.6, 1.6), (0.0, 0.4, 1.55), 30),                                    # the 1872 painting
    CKL(B[10] - 0.25, K9, (0.0, -1.45, 1.6), (0.0, 0.4, 1.58), 30),
    CKL(B[10] + 0.6, K0, (0.12, -1.25, G0 + 0.48), (0.0, 0.18, G0 + 0.08), 28),                     # back round to the arena ...
    CKL(TOTAL, K0, *C0),                                                                              # ... and in on the swords: frame one again
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


P0 = 0.9                                                  # one sword blow every 0.9 s in the opening clash
def duel(A, Bd, t, period, off, hit_lean=True):
    """two gladiators facing each other trade blows: returns the time of the last strike (sparks start there)"""
    n = math.floor((t + off) / period); ph = ((t + off) / period) % 1.0; ts = n * period - off
    att, dfn = (A, Bd) if n % 2 == 0 else (Bd, A)
    if ph < 0.15: a_up = 0.0
    elif ph < 0.8: a_up = smooth(0.15, 0.8, ph)
    else: a_up = 1 - smooth(0.8, 1.0, ph)
    att['arm_r'].rotation_euler = (-R(72) - R(85) * a_up, 0, 0)
    blk = max(1 - smooth(0.0, 0.3, ph), smooth(0.75, 1.0, ph))
    dfn['arm_l'].rotation_euler = (-R(45) - R(40) * blk, R(10) * blk, 0)
    att['arm_l'].rotation_euler = (-R(40), 0, 0); dfn['arm_r'].rotation_euler = (-R(55) - R(10) * math.sin(t * 3), 0, 0)
    if hit_lean:
        att['hips'].rotation_euler = (-R(10) * (1 - a_up), 0, 0); dfn['hips'].rotation_euler = (R(6) * blk, 0, 0)
    return ts


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); tw = wrap_t(t)
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the clash (driven by the seam time, so the end runs into frame one); sparks; the crowd jumps up
    ts = duel(PR0, VE0, tw, P0, 0.08)
    sparks_frame(SP0, Vector((0.0, 0.085, G0 + 0.11)), tw, ts + 0.0, seed=int(ts * 7) % 13, spread=0.1)
    for g_, x_ in ((PR0, -0.085), (VE0, 0.085)): g_['root'].location.x = x_ + 0.006 * math.sin(tw * 2.3 + x_ * 40)
    up = smooth(T_JUMPS - 0.2, T_JUMPS + 0.12, tw)
    for f_, z0, ph in AR0['fans']: f_.location.z = z0 + 0.016 * up + 0.004 * abs(math.sin(tw * 6 + ph)) * (0.3 + up)
    # ---- exhibit 1: the statues turn a touch on their names; the big hand lifts a finger; the rule sign
    ST1A['root'].rotation_euler = (0, 0, R(14) - R(14) * math.sin(math.pi * clamp((t - T_PRISCUS) / 0.6, 0, 1)))
    ST1B['root'].rotation_euler = (0, 0, R(-14) + R(14) * math.sin(math.pi * clamp((t - T_VERUS) / 0.6, 0, 1)))
    BH1['index'].scale = (pop(t, T_LIFTS - 0.05, 0.22, 0.3),) * 3; BH1['thumb'].rotation_euler = (R(85) * smooth(T_LIFTS - 0.15, T_LIFTS + 0.05, t), 0, 0)
    BH1['root'].rotation_euler = (0, 0, R(6) * math.sin(t * 2))
    SG1.scale = (pop(t, T_FINGER1 + 0.1, 0.25, 0.3),) * 3
    # ---- exhibit 2: the long fight; the hourglass flips; the crowd waves white cloths
    duel(PR2, VE2, t, 1.25, 0.3)
    th_ = R(180) * smooth(T_LONG - 0.3, T_LONG + 0.15, t); h_ = 0.14 * 1.3
    HG2['root'].rotation_euler = (th_, 0, 0); HG2['root'].location = (0.33, -0.24 + h_ / 2 * math.sin(th_), TOP2 + h_ / 2 - h_ / 2 * math.cos(th_))
    on2 = smooth(T_BEGGING - 0.3, T_BEGGING, t)
    for pv, ph in CL2: pv.scale = (max(1e-4, on2),) * 3; pv.rotation_euler = (0, R(40) * math.sin(t * 9 + ph), 0)
    for f_, z0, ph in AR2['fans']: f_.location.z = z0 + 0.012 * on2 + 0.004 * abs(math.sin(t * 7 + ph)) * on2
    # ---- exhibit 3: Titus lifts his hand; the big thumb wobbles side to side (deciding); the clapperboard pops and claps
    TI3['arm_r'].rotation_euler = (-R(95) * smooth(T_CHOOSE - 0.3, T_CHOOSE + 0.1, t), 0, 0)
    BH3['root'].rotation_euler = (0, R(90) + R(28) * math.sin(t * 3.6), 0)
    CLP3.parent.scale = (pop(t, T_MOVIE - 0.15, 0.25, 0.3),) * 3
    CLP3.rotation_euler = (0, -R(28) * (1 - smooth(T_MOVIE + 0.25, T_MOVIE + 0.33, t)), 0)
    # ---- exhibit 4: five big hands turn thumbs down one after another; red light; the winner stands over the loser
    for j, h_ in enumerate(HANDS4):
        u = smooth(T_TURNS + 0.09 * j, T_TURNS + 0.09 * j + 0.3, t); ov = 0.1 * math.sin(math.pi * clamp((t - T_TURNS - 0.09 * j - 0.3) / 0.25, 0, 1))
        h_['root'].rotation_euler = (0, R(180) * (u + ov) + R(10) * math.sin(t * 2 + j) * (1 - u), 0)
    REDL4.data.energy = 140.0 * smooth(T_DOWN4 - 0.2, T_DOWN4 + 0.2, t)
    WI4['arm_r'].rotation_euler = (-R(150) * smooth(T_LOSER - 0.6, T_LOSER - 0.2, t) * (1 - smooth(T_DIES - 0.05, T_DIES + 0.1, t)) - R(35) * smooth(T_DIES - 0.05, T_DIES + 0.1, t), 0, 0)
    # ---- exhibit 5: NOPE; they stop fighting, lower their weapons; both big hands lift a finger at the same moment
    STAMP5.scale = slam(t, T_NOTWHAT + 0.05)
    if t < T_BOTH5 - 0.1: duel(PR5, VE5, t, 1.1, 0.2)
    else:
        k_ = smooth(T_BOTH5 - 0.1, T_BOTH5 + 0.3, t)
        for g_ in (PR5, VE5):
            g_['arm_r'].rotation_euler = (-R(20) * k_ - R(60) * (1 - k_), 0, 0); g_['arm_l'].rotation_euler = (-R(30), 0, 0); g_['hips'].rotation_euler = (R(8) * k_, 0, 0)
    for h_ in BH5: h_['index'].scale = (pop(t, T_LIFTED, 0.22, 0.3),) * 3; h_['thumb'].rotation_euler = (R(85) * smooth(T_LIFTED - 0.1, T_LIFTED + 0.1, t), 0, 0)
    # ---- exhibit 6: two palms, two wooden swords, FREE
    for j, o in enumerate(PA6): o.scale = (pop(t, T_TIE + 0.1 + 0.15 * j, 0.25, 0.25),) * 3
    for j, o in enumerate(RU6): o.scale = (1.2 * pop(t, T_WIN - 0.25 + 0.2 * j, 0.25, 0.3),) * 3
    FR6.scale = (pop(t, T_FREEDOM, 0.25, 0.3),) * 3
    # ---- exhibit 7: the scroll rolls open
    u7 = smooth(B[7] + 0.25, T_WRITTEN, t); w7 = SC7['w']
    SC7['sheet'].scale = (max(1e-4, u7), 1, 1); SC7['rod'].location.x = -w7 / 2 + w7 * u7; SC7['rod'].rotation_euler = (0, u7 * 18.0, 0)
    QU7.rotation_euler = (0, 0, 0.12 * math.sin(t * 8) * smooth(B[7], B[7] + 0.3, t))
    # ---- exhibit 8: the big thumb swings up, sideways, down and back - nobody knows which way; question marks
    BH8['root'].rotation_euler = (0, R(180) * (0.5 - 0.5 * math.cos(2 * math.pi * max(0.0, t - B[8] - 0.3) / 2.4)), 0)
    for j, o in enumerate(QM8):
        o.location = Vector((-0.2 + 0.2 * j, 0.12, 1.75 + 0.05 * (j % 2) + 0.015 * math.sin(t * 4 + j)))
        o.scale = (pop(t, T_NOBODY - 0.1 + 0.15 * j, 0.22, 0.35),) * 3
    # ---- exhibit 9: 1872 slams onto the painting; the thumbs-down hand turns slowly on its pedestal
    STAMP9.scale = slam(t, T_Y1872 + 0.05)
    BH9['root'].rotation_euler = (0, R(180), R(20) * math.sin(t * 0.9))
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.002, 1.0, 1.3)
    for tn, a_ in ((T_NOTWHAT + 0.05, 0.005), (T_Y1872 + 0.05, 0.006), (T_DOWN4, 0.004)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
# ================================================================ real motion blur: Cycles only blurs keyframed motion, and this scene is moved by code,
# so each frame keys every object that moves (its spot at f - 1/4, f + 1/4 and f) for a 180-degree shutter
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
try: S.render.motion_blur_position = 'CENTER'
except Exception: pass
ALL_OBJS = [o for o in S.objects]
def _snap(): return {o.name: (tuple(o.location), tuple(o.rotation_euler), tuple(o.rotation_quaternion), tuple(o.scale)) for o in ALL_OBJS}
def _rot_path(o): return 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler'
_KEYED = []
def frame_blur(f):
    for o in _KEYED: o.animation_data_clear()
    _KEYED.clear()
    snaps = []
    for sub in (-0.25, 0.25, 0.0):
        frame(f + sub); snaps.append(_snap())
    movers = [o for o in ALL_OBJS if not (snaps[0][o.name] == snaps[1][o.name] == snaps[2][o.name])]
    for sub, sn in zip((-0.25, 0.25, 0.0), snaps):
        for o in movers:
            l_, re_, rq_, sc_ = sn[o.name]; o.location = l_; o.rotation_euler = re_; o.rotation_quaternion = rq_; o.scale = sc_
            for path in ('location', _rot_path(o), 'scale'): o.keyframe_insert(path, frame=f + sub)
    for o in movers:
        _KEYED.append(o)
        ad = o.animation_data
        if ad and ad.action:
            try: fcs = ad.action.fcurves
            except Exception: fcs = [fc for ly in ad.action.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
            for fc in fcs:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    S.frame_set(int(f)); frame(f)
    return len(movers)
# ================================================================ CAMCHECK=1: fly the camera through every frame and report any frame where it comes within 6 cm of a prop's box
if os.environ.get('CAMCHECK'):
    N_ = int(round(TOTAL * FPS)); skip = ('hfloor', 'hback', 'hfront', 'hleft', 'hright', 'hceil', 'hwains', 'hrail', 'rail')
    hits = {}
    for f in range(N_):
        frame(f); cp = CAM.matrix_world.translation
        for o in S.objects:
            if o.type not in ('MESH', 'FONT') or o.name in skip or o.name.startswith('beam') or o.hide_render: continue
            if o.matrix_world.translation.z < -20: continue
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))); hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
            if all(lo[i] - 0.06 < cp[i] < hi[i] + 0.06 for i in range(3)): hits.setdefault(o.name, []).append(f)
    for k_, v_ in hits.items(): print('CAMHIT', k_, v_[0], v_[-1], len(v_))
    print('CAMCHECK done', len(hits)); sys.exit(0)
# ================================================================ render
if __name__ == '__main__':
    if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    os.makedirs(a.out, exist_ok=True)
    N_ = int(round(TOTAL * FPS))
    if a.only: todo = [int(x) for x in a.only.split(',')]; names = todo
    elif REDO:
        job = a.f0 // REDO['ch']; todo = REDO['frames'][job::REDO['jobs']]; names = [a.f0 + i for i in range(len(todo))]
    elif STRIDE:
        J = STRIDE['jobs']; job = a.f0 // STRIDE['ch']; todo = list(range(job, N_, J)); names = [a.f0 + i for i in range(len(todo))]
    else: todo = list(range(a.f0, min(a.f1, N_))); names = todo
    for f, nm in zip(todo, names):
        frame_blur(f); S.render.filepath = os.path.join(a.out, f'f_{nm:05d}.png'); bpy.ops.render.render(write_still=True); print('frame', f, '->', nm, flush=True)

