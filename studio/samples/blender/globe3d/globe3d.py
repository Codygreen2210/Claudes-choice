
# Columbus and the flat Earth myth, as a museum walk: the 1492 globe spins; the school book myth (flat disk, MYTH); round for centuries;
# Eratosthenes, the well and the stick; shape vs size; Columbus guessed Japan 3,000 miles (really 12,000); the critics were right - food runs out;
# the empty ocean, saved by a land; the twist - Washington Irving invented it in 1828, the same man who wrote the Headless Horseman. One shot.
#   python3 globe3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props for the Columbus story: a globe, a flat Earth, an armillary sphere, a ship, barrels, a pumpkin
def globe(name, parent, loc, s=1.0, m=None, stand=True):
    """an old globe about 0.5 wide at s = 1 on a wooden stand (floor at z = 0); returns dict root, spin (rotate z to turn it), ball centre z"""
    m = m or M_GLOBE
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); zc = 0.55 if stand else 0.0
    tilt = empty(name + '_tl', rt, loc=(0, 0, zc)); tilt.rotation_euler = (0, R(23), 0)
    sp = empty(name + '_sp', tilt)
    prim('uv_sphere', name + '_b', m, sp, loc=(0, 0, 0), segments=64, ring_count=32, radius=0.25)
    ring(name + '_mr', tilt, (0, 0, 0), 0.272, 0.012, M_BRASS, rot=(R(90), 0, R(90)))
    for sz in (-1, 1): prim('cylinder', f'{name}_ax{sz}', M_BRASS, tilt, loc=(0, 0, 0.27 * sz), vertices=12, radius=0.008, depth=0.05)
    if stand:
        ring(name + '_hz', rt, (0, 0, zc), 0.3, 0.018, M_WOOD, rot=(0, 0, 0))
        for k in range(3):
            a_ = 2 * math.pi * k / 3 + 0.5
            tube(f'{name}_lg{k}', [(0.3 * math.cos(a_), 0.3 * math.sin(a_), zc), (0.26 * math.cos(a_), 0.26 * math.sin(a_), zc * 0.5), (0.3 * math.cos(a_), 0.3 * math.sin(a_), 0.0)], 0.018, M_WOOD, rt, seg=10)
        tube(name + '_pst', [(0, 0, 0.04), (0, 0, zc - 0.27)], 0.025, M_WOOD, rt, seg=12)
        prim('cylinder', name + '_bs', M_WOOD, rt, loc=(0, 0, 0.02), vertices=32, radius=0.2, depth=0.04)
    return dict(root=rt, spin=sp, zc=zc)


def flat_earth(name, parent, loc, s=1.0):
    """the myth: a flat disk of sea and land with water pouring off the edge, a tiny ship near the rim and a sea monster; about 0.9 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_d', M_SEA, rt, loc=(0, 0, 0), vertices=64, radius=0.45, depth=0.03)
    for k, (x_, y_, r_) in enumerate(((-0.12, 0.05, 0.16), (0.15, -0.08, 0.1), (0.05, 0.2, 0.08))):
        prim('uv_sphere', f'{name}_il{k}', M_LAND, rt, loc=(x_, y_, 0.03), segments=20, ring_count=10, radius=1.0, scale=(r_, r_ * 0.8, 0.025))
    for k in range(28):                                                         # streams of sea pouring off the edge
        a_ = 2 * math.pi * k / 28; c_, s_ = math.cos(a_), math.sin(a_); ln = 0.2 + 0.12 * h1(k)
        tube(f'{name}_wf{k}', [(0.45 * c_, 0.45 * s_, 0.012), (0.48 * c_, 0.48 * s_, -0.03), (0.5 * c_, 0.5 * s_, -ln)], lambda q_: 0.014 * (1 - 0.6 * q_), M_FALL, rt, seg=6)
    sh = empty(name + '_sh', rt, loc=(0.3, -0.28, 0.035)); sh.rotation_euler = (0, 0, R(-40)); sh.scale = (0.12, 0.12, 0.12)
    box(name + '_sh_h', (0.5, 0.18, 0.12), (0, 0, 0.06), M_WOODDK, bv=0.05, parent=sh)
    tube(name + '_sh_m', [(0, 0, 0.1), (0, 0, 0.5)], 0.015, M_WOODDK, sh, seg=6); box(name + '_sh_s', (0.02, 0.28, 0.22), (0, 0, 0.33), M_SAIL, parent=sh)
    mo = empty(name + '_mo', rt, loc=(-0.38, -0.22, 0.03)); mo.rotation_euler = (0, 0, R(30))
    tube(name + '_mob', [(-0.08, 0, -0.02), (-0.05, 0, 0.06), (0.0, 0, 0.09), (0.04, 0, 0.05), (0.07, 0, -0.02)], lambda q_: 0.022 * (1 - 0.4 * q_), M_GERM, mo, seg=10)
    prim('uv_sphere', name + '_moh', M_GERM, mo, loc=(-0.09, 0, 0.0), segments=14, ring_count=8, radius=1.0, scale=(0.035, 0.028, 0.028))
    for sy in (-1, 1): prim('uv_sphere', f'{name}_moe{sy}', M_EYE, mo, loc=(-0.11, 0.015 * sy, 0.015), segments=8, ring_count=6, radius=0.006)
    return rt


def armillary(name, parent, loc, s=1.0):
    """a brass armillary sphere (nested rings round a little ball) on a stand, about 0.5 tall at s = 1; returns (root, the spinning cage)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_b', M_WOODDK, rt, loc=(0, 0, 0.02), vertices=32, radius=0.12, depth=0.04)
    tube(name + '_p', [(0, 0, 0.04), (0, 0, 0.18)], 0.015, M_BRASS, rt, seg=10)
    cg = empty(name + '_cg', rt, loc=(0, 0, 0.32))
    for k, rot in enumerate(((R(90), 0, 0), (R(90), 0, R(90)), (0, 0, 0), (R(23), 0, 0), (R(90), 0, R(45)))):
        ring(f'{name}_r{k}', cg, (0, 0, 0), 0.14 - 0.006 * k, 0.006, M_BRASS, rot=rot)
    prim('uv_sphere', name + '_e', M_GLOBE, cg, loc=(0, 0, 0), segments=24, ring_count=14, radius=0.04)
    return rt, cg


def ship(name, parent, loc, s=1.0, rz=0.0):
    """a little three-masted ship about 1 long at s = 1 along x (bow toward +x), waterline at z = 0"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    hl = box(name + '_h', (0.8, 0.26, 0.22), (0, 0, 0.04), M_WOODDK, bv=0.08, parent=rt)
    box(name + '_dk', (0.74, 0.22, 0.02), (0, 0, 0.15), M_WOOD, parent=rt)
    box(name + '_cs', (0.2, 0.24, 0.12), (-0.3, 0, 0.21), M_WOODDK, bv=0.02, parent=rt)
    box(name + '_fc', (0.14, 0.22, 0.08), (0.3, 0, 0.19), M_WOODDK, bv=0.02, parent=rt)
    tube(name + '_bs', [(0.38, 0, 0.16), (0.55, 0, 0.26)], 0.01, M_WOODDK, rt, seg=6)
    for k, (x_, h_) in enumerate(((0.22, 0.55), (-0.02, 0.7), (-0.3, 0.45))):
        tube(f'{name}_m{k}', [(x_, 0, 0.15), (x_, 0, 0.15 + h_)], 0.012, M_WOODDK, rt, seg=8)
        for j, (z_, w_) in enumerate(((0.15 + h_ * 0.45, 0.32), (0.15 + h_ * 0.8, 0.22))):
            if k == 2 and j == 1: continue
            sl = prim('uv_sphere', f'{name}_s{k}{j}', M_SAIL, rt, loc=(x_ + 0.02, 0, z_), segments=16, ring_count=10, radius=1.0, scale=(0.02, w_ / 2, h_ * 0.17))
            box(f'{name}_y{k}{j}', (0.012, w_ + 0.04, 0.012), (x_ + 0.005, 0, z_ + h_ * 0.17), M_WOODDK, parent=rt)
            if j == 0 and k < 2: box(f'{name}_cr{k}', (0.004, 0.06, 0.06), (x_ + 0.042, 0, z_), M_RED, parent=rt)
    box(name + '_fl', (0.002, 0.07, 0.045), (-0.02, 0.035, 0.87), M_RED, parent=rt)
    return rt


def barrel(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_b', [(0.0, 0.0), (0.09, 0.0), (0.11, 0.07), (0.11, 0.09), (0.09, 0.16), (0.0, 0.16)], 24, M_WOOD, rt)
    for z_ in (0.03, 0.13): lathe(f'{name}_h{z_}', [(0.0, z_ - 0.006), (0.104, z_ - 0.006), (0.104, z_ + 0.006), (0.0, z_ + 0.006)], 24, M_IRON, rt)
    return rt


def jack(name, parent, loc, s=1.0):
    """a glowing jack-o-lantern about 0.2 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    for k in range(8):
        a_ = 2 * math.pi * k / 8
        prim('uv_sphere', f'{name}_rb{k}', M_PUMP, rt, loc=(0.045 * math.cos(a_), 0.045 * math.sin(a_), 0), segments=16, ring_count=10, radius=1.0, scale=(0.065, 0.065, 0.07)).rotation_euler = (0, 0, a_)
    tube(name + '_st', [(0, 0, 0.06), (0.01, 0, 0.1)], 0.012, M_STEM, rt, seg=6)
    for sx in (-1, 1): prim('cone', f'{name}_ey{sx}', M_FIRE, rt, loc=(0.035 * sx, -0.105, 0.025), rot=(R(90), 0, 0), vertices=3, radius1=0.022, radius2=0.0, depth=0.02)
    box(name + '_mo', (0.08, 0.02, 0.02), (0, -0.105, -0.03), M_FIRE, parent=rt)
    return rt

# ================================================================ set: a museum hall (x -4..39.2), the Columbus globe story in exhibits along the back wall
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

# ---------------------------------------------------------------- the museum hall
HX0, HX1 = -4.0, 39.2; HW = HX1 - HX0; HC = (HX0 + HX1) / 2
HALL = empty('hall')
box('hfloor', (HW, 13.0, 0.2), (HC, -0.9, -0.1), M_WOODF, parent=HALL)
box('hback', (HW, 0.3, 6.0), (HC, 5.55, 3.0), M_PLASTER, parent=HALL)
box('hwains', (HW, 0.06, 1.0), (HC, 5.38, 0.5), M_WAINS, bv=0.01, parent=HALL)
box('hrail', (HW, 0.08, 0.05), (HC, 5.36, 1.02), M_GILT, parent=HALL)
box('hfront', (HW, 0.3, 6.0), (HC, -7.55, 3.0), M_PLASTER, parent=HALL)
box('hleft', (0.3, 13.0, 6.0), (HX0 - 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hright', (0.3, 13.0, 6.0), (HX1 + 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hceil', (HW, 13.4, 0.3), (HC, -0.9, 6.15), M_CEIL, parent=HALL)
for xb in range(-3, 39, 3): box(f'beam{xb}', (0.3, 13.0, 0.35), (xb + 0.5, -0.9, 5.83), M_WOOD, bv=0.01, parent=HALL)
RAIL = box('rail', (HW - 0.8, 0.08, 0.06), (HC, 0.4, 5.55), M_BLACK, parent=HALL)
MUSEUM_LIGHTS = []                                  # (light, base energy)
SPOTS = {}
def track_spot(key_, x, target, e=900, size=0.12, ang=46):
    p = Vector((x, 0.4, 5.45)); can = prim('cylinder', f'can{key_}', M_BLACK, HALL, loc=p, vertices=16, radius=0.07, depth=0.22)
    can.rotation_mode = 'QUATERNION'; can.rotation_quaternion = (Vector(target) - p).to_track_quat('-Z', 'Y')
    lt = light_at(f'spot{key_}', 'SPOT', p, target, e, (1.0, 0.92, 0.80), size); lt.data.spot_size = R(ang); lt.data.spot_blend = 0.6
    MUSEUM_LIGHTS.append((lt, e)); SPOTS[key_] = (lt, e); return lt
for k, xa in enumerate((-1.0, 5.0, 11.0, 17.0, 23.0, 29.0, 35.0, 38.5)):
    MUSEUM_LIGHTS.append((light_at(f'amb{k}', 'AREA', (xa, -2.5, 5.7), (xa, -2.5, 0), 330, (1.0, 0.93, 0.84), 3.0), 330))


def wall_sign(name, x, z, body, w=1.6, h=0.42, size=0.2, m_bg=None, m_txt=None, y=5.37):
    P_ = empty(name, HALL, loc=(x, y, z))
    box(name + 'b', (w, 0.02, h), (0, 0, 0), m_bg or M_PLAQ, bv=0.006, parent=P_)
    box(name + 'f', (w + 0.05, 0.016, h + 0.05), (0, 0.006, 0), M_GILT, bv=0.006, parent=P_)
    text3d(name + 't', body, size, (0, -0.012, 0), (R(90), 0, 0), m_txt or M_GILT, P_, extrude=0.003); return P_


def tent_card(name, loc, body, size, m_txt, w=0.24, h=0.12, rz=0.0, m_card=None, fwd=0.009):
    """a little folded card standing on a table, text on its front (-y) face; pivot at its base"""
    c_ = empty(name, HALL, loc=loc); c_.rotation_euler = (0, 0, rz)
    for s_ in (-1, 1): box(f'{name}{s_}', (w, 0.004, h), (0, s_ * h * 0.2, h * 0.48), m_card or M_PAPER, rot=(R(-12 * s_), 0, 0), parent=c_)
    text3d(name + 't', body, size, (0, -h * 0.2 - fwd, h * 0.47), (R(78), 0, 0), m_txt, c_, extrude=0.001); return c_


PLAT_Z = 0.12
M_PLATM = noisy(mat('platm', (0.10, 0.06, 0.04), 0.5, coat=0.2), 10.0, 0.2)
def platform(x, w, d=1.5, y=4.15):
    box(f'plat{x}', (w, d, PLAT_Z), (x, y, PLAT_Z / 2), M_PLATM, bv=0.01, parent=HALL)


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


def table(name, x, y, w, d, h=0.78):
    box(name + 'l', (w - 0.06, d - 0.06, h - 0.02), (x, y, (h - 0.02) / 2), M_WOODDK, bv=0.012, parent=HALL)
    box(name + 't', (w, d, 0.03), (x, y, h - 0.005), M_WOOD, bv=0.006, parent=HALL); return h + 0.01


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


# ---------------------------------------------------------------- materials for the Columbus story
def globe_mat(name, ocean_side=False):
    """an old painted globe: parchment-green sea, tan lands from noise; ocean_side keeps the +x half all sea (the empty ocean)"""
    m = mat(name, (0.2, 0.36, 0.4), 0.55, coat=0.35); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.2; nz.inputs['Detail'].default_value = 6.0
    co = coord(nt, 'Object'); nt.links.new(co, nz.inputs['Vector'])
    land = ramp_v(nt, nz.outputs['Fac'], 0.54, 0.56)
    if ocean_side:
        sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sx.inputs[0])
        land = math_(nt, 'MULTIPLY', land, ramp_v(nt, sx.outputs[0], 0.06, -0.02))
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 1.6; wv.inputs['Distortion'].default_value = 0.0
    nt.links.new(co, wv.inputs['Vector']); grid = ramp_v(nt, wv.outputs['Fac'], 0.95, 0.99)
    c_ = mixc(nt, land, (0.16, 0.33, 0.4), (0.78, 0.62, 0.34))
    c_ = mixc(nt, math_(nt, 'MULTIPLY', grid, 0.6), c_, (0.25, 0.2, 0.12))
    nt.links.new(c_, b.inputs['Base Color']); return m


def ramp_v_safe(nt, v, a, b): return ramp_v(nt, v, a, b)
M_GLOBE = globe_mat('globe'); M_GLOBEO = globe_mat('globeo', True)
M_SEA = mat('sea', (0.08, 0.28, 0.5), 0.15, coat=0.6); M_LAND = paintm('land', (0.35, 0.55, 0.22)); M_LAND2 = paintm('land2', (0.3, 0.7, 0.2))
M_FALL = mat('fall', (0.4, 0.7, 0.95), 0.1, alpha=0.5, coat=0.5); M_FALL.blend_method = 'BLEND'
M_SAIL = noisy(mat('sail', (0.88, 0.84, 0.72), 0.85), 10.0, 0.08); M_IRON = mat('iron', (0.15, 0.15, 0.16), 0.4, 0.8)
M_PUMP = paintm('pump', (0.95, 0.45, 0.05)); M_STEM = paintm('stem', (0.25, 0.35, 0.1)); M_FIRE = emis('fire', (1.0, 0.6, 0.15), 6.0)
M_GERM = paintm('germ', (0.25, 0.6, 0.15))
M_SUN = emis('sun', (1.0, 0.85, 0.4), 6.0); M_RAY = emis('ray', (1.0, 0.85, 0.35), 3.5); M_WELLG = emis('wellg', (1.0, 0.9, 0.5), 5.0)
M_EDISK = noisy(mat('edisk', (0.15, 0.32, 0.55), 0.6), 4.0, 0.25); M_ERIM = noisy(mat('erim', (0.72, 0.62, 0.42), 0.8), 12.0, 0.15)
M_RING = emis('ringred', (1.0, 0.05, 0.03), 3.0); M_GOLDL = emis('goldl', (1.0, 0.75, 0.2), 3.0)
M_PARCH = noisy(mat('parch', (0.82, 0.72, 0.52), 0.85), 6.0, 0.15); M_BOOKC = noisy(mat('bookc', (0.35, 0.06, 0.05), 0.6, coat=0.2), 30.0, 0.1)
M_BOOT = mat('boot', (0.05, 0.035, 0.025), 0.4, coat=0.4)
M_GLOVE = mat('glove', (0.1, 0.07, 0.05), 0.5, coat=0.2)
M_CAPE = mat('cape', (0.025, 0.022, 0.025), 0.5)


def ring(name, parent, loc, r, th, m, rot=(R(90), 0, 0)):
    o = lathe(name, [(r - th, -th / 2), (r + th, -th / 2), (r + th, th / 2), (r - th, th / 2), (r - th, -th / 2)], 48, m, parent, loc=loc)
    o.rotation_euler = rot; return o


def plate(name, x, y, z, body, w=0.5, size=0.03):
    box(name, (w, 0.012, 0.075), (x, y, z), M_GILT, bv=0.003, parent=HALL)
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, HALL, extrude=0.001)


def pedestal(name, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, HALL, loc=(x, y, 0))
    return h


def wall_text(name, x, z, body, size, m, parent=None):
    return text3d(name, body, size, (x, 5.32, z), (R(90), 0, 0), m, parent or HALL, extrude=0.003)


XS = 3.6
# ================================================================ exhibit 0: the 1492 globe spins in its case (x = 0)
X0, Y0 = 0.0, 4.1
box('ped0', (0.8, 0.7, 0.7), (X0, Y0, 0.35), M_WOODDK, bv=0.012, parent=HALL)
box('vel0', (0.72, 0.62, 0.03), (X0, Y0, 0.715), M_VELVET, parent=HALL)
box('case0', (0.76, 0.66, 1.0), (X0, Y0, 1.23), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case0p{sx}{sy}', (0.025, 0.025, 1.0), (X0 + 0.38 * sx, Y0 + 0.33 * sy, 1.23), M_GILT, parent=HALL)
box('case0t', (0.8, 0.7, 0.03), (X0, Y0, 1.74), M_GILT, parent=HALL)
G0 = globe('g0', HALL, (X0, Y0, 0.73), 1.15)
plate('pl0', X0, Y0 - 0.356, 0.55, 'GLOBE, 1492', 0.42, 0.032)
Y14920 = hide(wall_sign('sg0', X0, 2.55, '1492', 1.0, 0.36, 0.2))
track_spot('e0', X0, (X0, Y0, 1.3), 900, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.4, Y0 - 1.9, 2.2), (X0, Y0, 1.3), 120, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: the school book myth - a flat Earth; MYTH (x = 3.6)
X1, Y1 = XS, 4.1
TOP1 = table('tab1', X1, Y1, 1.4, 0.8)
BK1 = empty('bk1', HALL, loc=(X1 - 0.33, Y1 + 0.05, TOP1 + 0.02)); BK1.rotation_euler = (R(18), 0, 0); BK1.scale = (1.8, 1.8, 1.8)
box('bk1sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK1)
for s_ in (-1, 1):
    box(f'bk1c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_RED, bv=0.003, parent=BK1)
    box(f'bk1p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PAPER, parent=BK1)
text3d('bk1t', 'SCHOOL\nHISTORY', 0.022, (-0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
for k in range(5): box(f'bk1la{k}', (0.14, 0.006, 0.001), (-0.1, -0.02 - 0.02 * k, 0.029), M_GREY, parent=BK1)
text3d('bk1u', 'THEY THOUGHT\nTHE EARTH\nWAS FLAT!', 0.016, (0.1, 0.04, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
FE1 = flat_earth('fe1', HALL, (X1 + 0.22, Y1 + 0.05, TOP1 + 0.28), 0.5); hide(FE1)
prim('cylinder', 'fe1s', M_BRASS, HALL, loc=(X1 + 0.22, Y1 - 0.02, TOP1 + 0.03), vertices=16, radius=0.012, depth=0.06)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.034, (0.1, -0.06, 0.034), (0, 0, 0), M_STAMP, BK1, rz=R(14))
XM1 = empty('xm1', HALL, loc=(X1 + 0.22, Y1 - 0.28, TOP1 + 0.3))
for sg in (-1, 1): box(f'xm1{sg}', (0.04, 0.02, 0.6), (0, 0, 0), M_STAMP, bv=0.008, rot=(0, R(40 * sg), 0), parent=XM1)
hide(XM1)
wall_sign('sg1', X1, 2.0, 'OLD SCHOOL BOOK', 1.5, 0.32, 0.14)
track_spot('e1', X1, (X1, Y1, 1.0), 1000, ang=44)

# ================================================================ exhibit 2: smart people knew it was round long before (x = 7.2)
X2, Y2 = 2 * XS, 4.1
TOP2 = pedestal('ped2', X2 - 0.35, Y2, 1.0, 0.3)
AR2, CG2 = armillary('ar2', HALL, (X2 - 0.35, Y2, TOP2), 1.7)
MS2 = empty('ms2', HALL, loc=(X2 + 0.5, 5.33, 1.6))
box('ms2p', (0.8, 0.02, 1.0), (0, 0, 0), M_PARCH, parent=MS2); box('ms2f', (0.86, 0.016, 1.06), (0, 0.008, 0), M_WOODDK, bv=0.006, parent=MS2)
prim('cylinder', 'ms2e', M_GLOBE, MS2, loc=(0, -0.02, 0.08), rot=(R(90), 0, 0), vertices=48, radius=0.26, depth=0.01)
ring('ms2r', MS2, (0, -0.026, 0.08), 0.26, 0.008, M_INK)
for k in range(3): box(f'ms2l{k}', (0.5, 0.004, 0.012), (0, -0.012, -0.28 - 0.05 * k), M_INK, parent=MS2)
hide(MS2)
RD2 = hide(wall_sign('sg2', X2, 2.55, 'ROUND!', 1.2, 0.36, 0.2))
track_spot('e2', X2, (X2, Y2, 1.4), 1000, ang=46)

# ================================================================ exhibits 3: Eratosthenes - the well, the stick, the angle, the size (x = 10.8)
X3, Y3 = 3 * XS, 4.1
EC = Vector((X3 - 0.15, 5.3, 1.25)); ER = 0.72; AA = R(-27)                 # the wall Earth: centre, radius; Alexandria's angle from the top
ED3 = empty('ed3', HALL, loc=tuple(EC))
prim('cylinder', 'ed3d', M_EDISK, ED3, loc=(0, 0, 0), rot=(R(90), 0, 0), vertices=96, radius=ER, depth=0.03)
ring('ed3r', ED3, (0, -0.017, 0), ER, 0.02, M_ERIM)
for k, (x_, z_, r_) in enumerate(((-0.25, 0.3, 0.2), (0.2, 0.1, 0.25), (-0.1, -0.35, 0.18), (0.35, -0.3, 0.12))):
    prim('cylinder', f'ed3l{k}', M_LAND, ED3, loc=(x_, -0.018, z_), rot=(R(90), 0, 0), vertices=24, radius=r_, depth=0.006).scale = (1.0, 0.75, 1.0)
def rim(a_, h=0.0): return Vector((math.sin(a_) * (ER + h), -0.04, math.cos(a_) * (ER + h)))
WL3 = empty('wl3', ED3, loc=tuple(rim(0.0)))                                 # Syene's well at the top
lathe('wl3s', [(0.03, 0.0), (0.05, 0.0), (0.05, 0.06), (0.03, 0.06)], 24, M_STONE, WL3).rotation_euler = (R(90), 0, 0)
WG3 = prim('cylinder', 'wl3g', M_WELLG, WL3, loc=(0, 0, 0.005), rot=(R(90), 0, 0), vertices=20, radius=0.03, depth=0.004); WG3.scale = (1e-4,) * 3
text3d('wl3t', 'SYENE', 0.045, tuple(rim(0.0, 0.16) + Vector((0.0, 0, 0))), (R(90), 0, 0), M_INK, ED3, extrude=0.002)
SK3 = empty('sk3', ED3, loc=tuple(rim(AA))); SK3.rotation_euler = (0, AA, 0)    # Alexandria's stick, standing out along the rim
tube('sk3s', [(0, 0, 0), (0, 0, 0.16)], 0.008, M_WOODDK, SK3, seg=8)
SH3 = box('sk3h', (0.075, 0.01, 0.012), (-0.04, 0, 0.004), M_HOLE, parent=SK3); SH3.scale = (1e-4, 1, 1)
text3d('sk3t', 'ALEXANDRIA', 0.04, tuple(rim(AA, 0.3) + Vector((-0.05, 0, 0))), (R(90), 0, 0), M_INK, ED3, extrude=0.002)
SUN3 = prim('uv_sphere', 'sun3', M_SUN, HALL, loc=(EC.x + 0.1, 5.25, 2.75), segments=24, ring_count=14, radius=0.12); hide(SUN3)
RAYS3 = []
for k, a_ in enumerate((0.0, AA, R(-12), R(12))):
    p_ = EC + rim(a_)
    top = 2.7; o = tube(f'ray3{k}', [(0, 0, 0), (0, 0, -1)], 0.006, M_RAY, HALL, seg=6)
    o.location = (p_.x, 5.24, top); RAYS3.append((o, top - p_.z - (0.0 if k != 1 else -0.16 * math.cos(AA)))); o.scale = (1, 1, 1e-4)
ANG3 = empty('ang3', ED3, loc=tuple(rim(AA, 0.16)))
lathe('ang3a', [(0.07, -0.003), (0.08, -0.003), (0.08, 0.003), (0.07, 0.003)], 24, M_RING, ANG3).rotation_euler = (R(90), 0, 0)
text3d('ang3t', '7°', 0.07, (0.12, -0.01, 0.06), (R(90), 0, 0), M_RING, ANG3, extrude=0.002); hide(ANG3)
WED3 = empty('wed3', ED3, loc=(0, -0.05, 0))                                 # the slice between the cities, then swept all the way round
for a_ in (0.0, AA): box(f'wed3b{a_}', (0.012, 0.01, ER), (math.sin(a_) * ER / 2, 0, math.cos(a_) * ER / 2), M_GOLDL, rot=(0, a_, 0), parent=WED3)
hide(WED3)
SWP3 = empty('swp3', ED3, loc=(0, -0.055, 0)); box('swp3b', (0.014, 0.01, ER), (0, 0, ER / 2), M_GOLDL, parent=SWP3); hide(SWP3)
X503 = hide(text3d('x503', 'x 50', 0.16, (0.0, -0.06, -0.1), (R(90), 0, 0), M_GOLDL, ED3, extrude=0.003))
ERA3 = figure('era3', 'doctor', M_WHITE, (X3 + 0.6, Y3 + 0.5, 0.0), 7.0, rz=R(-35))
plate('pl3', X3 - 0.15, 5.31, 0.38, 'ERATOSTHENES, ANCIENT GREECE', 0.7, 0.026)
track_spot('e3', X3, (X3, 5.0, 1.6), 1100, ang=46)

# ================================================================ exhibit 4: not the shape - the size (x = 14.4)
X4, Y4 = 4 * XS, 4.1
TOPA4 = pedestal('ped4a', X4 - 0.42, Y4, 0.6, 0.24); TOPB4 = pedestal('ped4b', X4 + 0.42, Y4, 0.6, 0.28)
GA4 = globe('ga4', HALL, (X4 - 0.42, Y4, TOPA4 + 0.24), 0.9, stand=False)
GB4 = globe('gb4', HALL, (X4 + 0.42, Y4, TOPB4 + 0.4), 1.6, stand=False)
plate('pl4a', X4 - 0.42, Y4 - 0.25, 0.5, "COLUMBUS'S EARTH", 0.4, 0.024); plate('pl4b', X4 + 0.42, Y4 - 0.29, 0.5, 'REAL EARTH', 0.4, 0.026)
SH4 = hide(wall_sign('sg4a', X4, 2.35, 'SAME SHAPE', 1.4, 0.32, 0.15))
SZ4 = hide(wall_sign('sg4b', X4, 1.9, 'NOT THE SAME SIZE', 1.8, 0.3, 0.13))
track_spot('e4', X4, (X4, Y4, 1.2), 1000, ang=46)

# ================================================================ exhibit 5: he guessed Japan was 3,000 miles away - really 12,000 (x = 18.0)
X5, Y5 = 5 * XS, 4.1
MP5 = empty('mp5', HALL, loc=(X5 + 0.1, 5.33, 1.6))
box('mp5p', (1.7, 0.02, 1.1), (0, 0, 0), M_PARCH, parent=MP5); box('mp5f', (1.78, 0.016, 1.18), (0, 0.008, 0), M_WOODDK, bv=0.008, parent=MP5)
for k, (x_, z_, w_, h_) in enumerate(((-0.72, 0.12, 0.22, 0.45), (-0.74, -0.25, 0.18, 0.3))):
    prim('cylinder', f'mp5e{k}', M_LAND, MP5, loc=(x_, -0.014, z_), rot=(R(90), 0, 0), vertices=24, radius=1.0, depth=0.006).scale = (w_ / 2, h_ / 2, 1)
text3d('mp5s', 'SPAIN', 0.075, (-0.68, -0.02, 0.43), (R(90), 0, 0), M_INK, MP5, extrude=0.002)
JG5 = empty('jg5', MP5, loc=(-0.12, -0.018, 0.17))                           # where he thought Japan was
prim('cylinder', 'jg5l', M_LAND, JG5, loc=(0, 0, 0), rot=(R(90), 0, 0), vertices=20, radius=1.0, depth=0.006).scale = (0.05, 0.1, 1)
text3d('jg5t', 'JAPAN?', 0.075, (0, -0.004, 0.17), (R(90), 0, 0), M_STAMP, JG5, extrude=0.002); hide(JG5)
JR5 = empty('jr5', MP5, loc=(0.74, -0.018, 0.17))                            # where it really is
prim('cylinder', 'jr5l', M_LAND, JR5, loc=(0, 0, 0), rot=(R(90), 0, 0), vertices=20, radius=1.0, depth=0.006).scale = (0.05, 0.11, 1)
text3d('jr5t', 'JAPAN', 0.075, (-0.04, -0.004, 0.19), (R(90), 0, 0), M_INK, JR5, extrude=0.002); hide(JR5)
AG5 = empty('ag5', MP5, loc=(-0.6, -0.02, 0.17)); box('ag5b', (0.42, 0.006, 0.03), (0.21, 0, 0), M_STAMP, parent=AG5)
text3d('ag5t', '3,000 MILES', 0.075, (0.22, -0.004, -0.1), (R(90), 0, 0), M_STAMP, AG5, extrude=0.002); hide(AG5)
AR5 = empty('ar5', MP5, loc=(-0.6, -0.022, -0.1)); box('ar5b', (0.66, 0.006, 0.035), (0.33, 0, 0), M_GOLDL, parent=AR5)
AR5T = text3d('ar5t', '12,000 MILES', 0.085, (0.12, -0.026, -0.24), (R(90), 0, 0), M_GOLDL, MP5, extrude=0.002); hide(AR5T)
AR5.scale = (1e-4, 1, 1)
CO5 = figure('co5', 'man', M_COAT[0], (X5 - 0.78, Y5 + 0.4, 0.0), 7.5, rz=R(25))
plate('pl5', X5 - 0.78, Y5 + 0.1, 0.55, 'CHRISTOPHER COLUMBUS', 0.55, 0.026); box('pl5s', (0.04, 0.04, 0.5), (X5 - 0.78, Y5 + 0.12, 0.25), M_WOODDK, parent=HALL)
track_spot('e5', X5, (X5, 5.0, 1.5), 1100, ang=48)

# ================================================================ exhibit 6: his ships could not carry enough food and water (x = 21.6)
X6, Y6 = 6 * XS, 4.1
box('wt6b', (1.3, 0.9, 0.7), (X6 - 0.2, Y6, 0.35), M_WOODDK, bv=0.01, parent=HALL)
box('wt6w', (1.24, 0.84, 0.03), (X6 - 0.2, Y6, 0.71), M_SEA, parent=HALL)
SHP6 = ship('shp6', HALL, (X6 - 0.25, Y6, 0.72), 0.75, rz=R(-15))
BR6 = []
for k in range(6):
    bx = X6 + 0.66 + 0.12 * (k % 2) - 0.06; by = Y6 - 0.2 + 0.15 * (k // 2)
    BR6.append(barrel(f'br6{k}', HALL, (bx, by, 0.72), 0.95))
box('dk6', (0.4, 0.62, 0.72), (X6 + 0.66, Y6 - 0.05, 0.36), M_WOOD, bv=0.01, parent=HALL)
NE6 = empty('ne6', HALL, loc=(X6 + 0.62, Y6 - 0.45, 1.05)); STAMP6 = stamp_text('stamp6', 'NOT ENOUGH', 0.09, (0, 0, 0), (R(90), 0, 0), M_STAMP, NE6, rz=R(-8)); hide(STAMP6)
FD6 = hide(wall_sign('sg6a', X6 + 0.65, 1.65, 'FOOD + WATER', 1.2, 0.28, 0.12))
track_spot('e6', X6, (X6, Y6, 0.9), 1000, ang=46)

# ================================================================ exhibit 7: the empty ocean - saved by a land Europe did not know (x = 25.2)
X7, Y7 = 7 * XS, 4.1
TOP7 = pedestal('ped7', X7, Y7, 0.85, 0.35)
G7 = globe('g7', HALL, (X7, Y7, TOP7 + 0.6), 2.2, m=M_GLOBEO, stand=False)
LD7 = empty('ld7', G7['spin'], loc=(0.245, 0.0, 0.02)); LD7.rotation_euler = (0, R(90), 0)
for k, (dy, dz, r_) in enumerate(((0.0, 0.07, 0.07), (0.02, -0.05, 0.05), (-0.03, 0.0, 0.05))):
    prim('uv_sphere', f'ld7{k}', M_LAND2, LD7, loc=(dz, dy, 0.0), segments=16, ring_count=10, radius=1.0, scale=(r_, r_ * 0.7, 0.012))
hide(LD7)
AM7 = hide(wall_sign('sg7', X7, 2.55, 'AMERICA', 1.2, 0.34, 0.17))
OC7 = hide(wall_sign('sg7b', X7, 2.55, 'NOTHING BUT OCEAN', 1.8, 0.34, 0.14))
track_spot('e7', X7, (X7, Y7, 1.4), 1000, ang=42)

# ================================================================ exhibit 8: the twist - a book from 1828 (x = 28.8)
X8, Y8 = 8 * XS, 4.1
lathe('lec8', [(0.0, 0.0), (0.22, 0.0), (0.22, 0.04), (0.06, 0.06), (0.05, 0.95), (0.0, 0.95)], 28, M_WOODDK, HALL, loc=(X8, Y8, 0))
LT8 = empty('lt8', HALL, loc=(X8, Y8, 0.98)); LT8.rotation_euler = (R(22), 0, 0)
box('lt8b', (0.6, 0.42, 0.04), (0, 0, 0), M_WOODDK, bv=0.01, parent=LT8)
BK8 = empty('bk8', LT8, loc=(0, 0, 0.03)); BK8.scale = (1.9, 1.9, 1.9)
box('bk8l', (0.13, 0.19, 0.03), (-0.065, 0, 0.015), M_BOOKC, bv=0.004, parent=BK8)
CV8 = empty('cv8', BK8, loc=(0, 0, 0.03))                                    # the front cover: rotation y < 0 opens it to the left
box('cv8b', (0.13, 0.19, 0.008), (0.065, 0, 0.004), M_BOOKC, bv=0.003, parent=CV8)
text3d('cv8t', 'THE LIFE\nAND VOYAGES\nOF COLUMBUS', 0.011, (0.065, 0.035, 0.0085), (0, 0, 0), M_GILT, CV8, extrude=0.0005)
text3d('cv8w', 'W. IRVING', 0.009, (0.065, -0.05, 0.0085), (0, 0, 0), M_GILT, CV8, extrude=0.0005)
box('bk8r', (0.13, 0.19, 0.03), (0.065, 0, 0.015), M_BOOKC, bv=0.004, parent=BK8); hide(BK8)
PG8 = box('pg8', (0.12, 0.18, 0.002), (0.065, 0, 0.031), M_PAPER, parent=BK8)
text3d('pg8t', 'THEY SAID\nTHE EARTH\nWAS FLAT...', 0.01, (0.065, 0.02, 0.033), (0, 0, 0), M_INK, BK8, extrude=0.0004)
Y18288 = hide(wall_sign('sg8', X8, 2.2, '1828', 1.0, 0.36, 0.2))
track_spot('e8', X8, (X8, Y8, 1.1), 1000, ang=40)

# ================================================================ exhibit 9: Washington Irving made it up - and wrote the Headless Horseman (x = 32.4)
X9, Y9 = 9 * XS, 4.1
TOP9 = table('tab9', X9 - 0.35, Y9, 1.0, 0.65)
IR9 = figure('ir9', 'man', M_COAT[2], (X9 - 0.45, Y9 + 0.42, 0.0), 10.0, rz=R(-8))
PP9 = box('pp9', (0.34, 0.24, 0.005), (X9 - 0.35, Y9 - 0.08, TOP9 + 0.003), M_PAPER, parent=HALL)
for k in range(4): box(f'pp9l{k}', (0.24, 0.006, 0.001), (X9 - 0.35, Y9 - 0.04 - 0.03 * k, TOP9 + 0.006), M_INK, parent=HALL)
QU9 = empty('qu9', HALL, loc=(X9 - 0.15, Y9 - 0.12, TOP9 + 0.02))
tube('qu9s', [(0, 0, 0), (0.04, 0.05, 0.2)], 0.004, M_WHITE, QU9, seg=6)
prim('uv_sphere', 'qu9f', M_WHITE, QU9, loc=(0.03, 0.04, 0.16), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
STAMP9 = stamp_text('stamp9', 'MADE UP', 0.07, (X9 - 0.35, Y9 - 0.1, TOP9 + 0.02), (0, 0, 0), M_STAMP, HALL, rz=R(10)); hide(STAMP9)
plate('pl9', X9 - 0.35, Y9 - 0.34, 0.68, 'WASHINGTON IRVING', 0.5, 0.03)
HH9 = empty('hh9', HALL, loc=(X9 + 0.62, Y9 + 0.05, 0.0)); HH9.rotation_euler = (0, 0, R(-20))     # the Headless Horseman: a cape, no head, a pumpkin held high
for sx in (-1, 1):
    prim('cylinder', f'hh9bt{sx}', M_BOOT, HH9, loc=(0.1 * sx, 0, 0.2), vertices=14, radius=0.055, depth=0.4)
    tube(f'hh9lg{sx}', [(0.1 * sx, 0, 0.38), (0.11 * sx, 0, 0.8)], 0.07, M_CAPE, HH9, seg=12)
lathe('hh9c', [(0.0, 0.75), (0.22, 0.75), (0.2, 1.0), (0.21, 1.3), (0.16, 1.42), (0.0, 1.44)], 28, M_CAPE, HH9).scale = (1, 0.7, 1)
box('hh9sh', (0.56, 0.24, 0.1), (0, 0, 1.38), M_CAPE, bv=0.05, parent=HH9)
lathe('hh9k', [(0.07, 1.42), (0.1, 1.43), (0.12, 1.58), (0.105, 1.58), (0.08, 1.45)], 24, M_CAPE, HH9)
prim('cylinder', 'hh9n', M_HOLE, HH9, loc=(0, 0, 1.47), vertices=20, radius=0.075, depth=0.01)
cp9 = box('hh9cp', (0.62, 0.03, 1.25), (0, 0.16, 0.8), M_CAPE, bv=0.01, rot=(R(-8), 0, 0), parent=HH9)
for k in range(5): box(f'hh9cpf{k}', (0.05, 0.05, 1.2), (-0.26 + 0.13 * k, 0.17 + 0.012 * (k % 2), 0.78), M_CAPE, bv=0.02, rot=(R(-8), 0, 0), parent=HH9)
tube('hh9al', [(-0.27, 0, 1.36), (-0.3, -0.05, 1.08), (-0.26, -0.12, 0.86)], 0.055, M_CAPE, HH9, seg=12)
prim('uv_sphere', 'hh9gl', M_GLOVE, HH9, loc=(-0.26, -0.14, 0.82), segments=12, ring_count=8, radius=0.05)
tube('hh9a', [(0.27, 0, 1.36), (0.36, -0.06, 1.55), (0.38, -0.12, 1.74)], 0.055, M_CAPE, HH9, seg=12)
prim('uv_sphere', 'hh9gr', M_GLOVE, HH9, loc=(0.38, -0.13, 1.77), segments=12, ring_count=8, radius=0.05)
JK9 = jack('jk9', HH9, (0.38, -0.15, 1.88), 1.1)
hide(HH9)
HHS9 = hide(wall_sign('sg9', X9 + 0.55, 2.55, 'THE HEADLESS HORSEMAN', 2.0, 0.34, 0.13))
track_spot('e9', X9, (X9, Y9, 1.2), 1000, ang=48)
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




CK = [
    key(0.0, (X0 + 0.3, Y0 - 1.1, 1.5), (X0, Y0, 1.33), 30),                                      # right on the spinning globe
    key(T_Y1492 - 0.1, (X0 + 0.15, Y0 - 1.3, 1.5), (X0, Y0, 1.35), 30),
    key(T_SAILED + 0.1, (X0 + 0.22, Y0 - 1.95, 1.7), (X0, Y0, 1.5), 30),                          # ease back: the case, the plate, 1492
    key(B[1] - 0.15, (X0 + 0.2, Y0 - 2.0, 1.7), (X0, Y0, 1.52), 30),
    key(B[1] + 0.7, (X1 - 0.02, Y1 - 1.3, 1.55), (X1 - 0.02, Y1, 0.98), 24),                    # the school book; the flat Earth; MYTH
    key(B[2] - 0.15, (X1 + 0.01, Y1 - 1.25, 1.55), (X1 - 0.01, Y1, 0.98), 24),
    key(B[2] + 0.7, (X2 + 0.05, Y2 - 1.9, 1.55), (X2 + 0.05, Y2 + 0.5, 1.45), 26),               # round, long before
    key(B[3] - 0.15, (X2 + 0.08, Y2 - 1.85, 1.55), (X2 + 0.06, Y2 + 0.5, 1.45), 26),
    key(B[3] + 0.8, (EC.x + 0.15, Y3 - 1.6, 1.6), (EC.x + 0.15, 5.3, 1.55), 26),                   # Eratosthenes: the wall Earth
    key(T_NOON - 0.3, (EC.x + 0.12, Y3 - 1.55, 1.6), (EC.x + 0.13, 5.3, 1.55), 26),
    key(T_STRAIGHT + 0.3, (EC.x, 3.95, 2.25), (EC.x, 5.3, 2.05), 28),                              # in on the well
    key(T_ANOTHER - 0.1, (EC.x + 0.02, 3.98, 2.24), (EC.x + 0.01, 5.3, 2.05), 28),
    key(T_STICK + 0.3, (EC.x - 0.32, 4.0, 2.05), (EC.x - 0.36, 5.3, 1.93), 28),                   # over to the stick and its shadow
    key(T_ANGLE + 0.2, (EC.x - 0.3, 4.02, 2.04), (EC.x - 0.35, 5.3, 1.93), 28),
    key(T_BIG + 0.3, (EC.x + 0.15, Y3 - 1.65, 1.5), (EC.x + 0.15, 5.3, 1.45), 26),                  # back out: the slice swept all the way round
    key(B[6] - 0.15, (EC.x + 0.17, Y3 - 1.62, 1.5), (EC.x + 0.16, 5.3, 1.45), 26),
    key(B[6] + 0.7, (X4, Y4 - 1.5, 1.4), (X4, Y4, 1.08), 26),                                   # shape vs size
    key(T_SIZE + 0.45, (X4 + 0.03, Y4 - 1.45, 1.4), (X4 + 0.01, Y4, 1.08), 26),          # hold until the real Earth has swelled
    key(B[7] + 0.75, (X5 + 0.05, Y5 - 1.05, 1.55), (X5 + 0.05, 5.3, 1.45), 24),                     # the map: 3,000 vs 12,000 miles
    key(B[8] - 0.15, (X5 + 0.08, Y5 - 1.0, 1.55), (X5 + 0.07, 5.3, 1.45), 24),
    key(B[8] + 0.7, (X6 + 0.15, Y6 - 1.65, 1.5), (X6 + 0.15, Y6, 0.98), 26),                    # the ship; the barrels run out
    key(B[9] - 0.15, (X6 + 0.18, Y6 - 1.6, 1.5), (X6 + 0.16, Y6, 0.98), 26),
    key(B[9] + 0.7, (X7, Y7 - 2.3, 1.7), (X7, Y7, 1.5), 26),                                    # the empty ocean; America
    key(T_SAVED - 0.2, (X7 + 0.02, Y7 - 2.1, 1.65), (X7 + 0.01, Y7, 1.5), 26),
    key(B[10] - 0.15, (X7 + 0.03, Y7 - 2.05, 1.65), (X7 + 0.02, Y7, 1.5), 26),
    key(B[10] + 0.7, (X8, Y8 - 1.0, 1.55), (X8, Y8, 1.15), 26),                                    # the twist: the 1828 book
    key(B[11] - 0.15, (X8 + 0.02, Y8 - 0.96, 1.53), (X8 + 0.01, Y8, 1.15), 26),
    key(B[11] + 0.7, (X9 - 0.2, Y9 - 1.95, 1.5), (X9 - 0.2, Y9, 1.15), 26),                      # Irving at his desk
    key(T_HEADLESS - 0.3, (X9 - 0.15, Y9 - 1.95, 1.5), (X9 - 0.15, Y9, 1.15), 26),
    key(T_HORSEMAN + 0.6, (X9 + 0.35, Y9 - 2.15, 1.55), (X9 + 0.35, Y9, 1.3), 26),                # the Headless Horseman
    key(TOTAL, (X9 + 0.4, Y9 - 2.0, 1.55), (X9 + 0.38, Y9, 1.32), 26),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the globe spins fast from frame one and slows; 1492; a nudge on 'sailed'
    G0['spin'].rotation_euler = (0, 0, 14.0 * (1 - math.exp(-t / 1.6)) + 0.4 * smooth(T_SAILED - 0.1, T_SAILED + 0.4, t))
    Y14920.scale = (pop(t, T_Y1492, 0.25, 0.25),) * 3
    # ---- exhibit 1: the flat Earth pops up and turns; MYTH; the red X
    FE1.scale = (0.5 * pop(t, T_FLAT - 0.1, 0.3, 0.25),) * 3; FE1.rotation_euler = (R(38), 0, 0); FE1.rotation_mode = 'XYZ'
    STAMP1.scale = slam(t, T_NONE); XM1.scale = slam(t, T_NONE + 0.35)
    # ---- exhibit 2: the armillary turns; the old round-Earth page; ROUND!
    CG2.rotation_euler = (0, 0, t * 0.5)
    MS2.scale = (pop(t, T_SMART - 0.1, 0.3, 0.2),) * 3; RD2.scale = (pop(t, T_ROUND2, 0.25, 0.3),) * 3
    # ---- exhibit 3: Eratosthenes; the sun and its rays; the well lights up; the stick's shadow; 7 degrees; the slice swept round x 50
    ERA3.location.z = hop(t, T_GREEK, 0.03) + hop(t, T_MEASURED + 0.1, 0.02)
    SUN3.scale = (pop(t, T_NOON - 0.2, 0.3, 0.25) * (1 + 0.04 * math.sin(t * 6)),) * 3
    for k, (o, ln) in enumerate(RAYS3):
        u = smooth(T_NOON + 0.05 * k, T_NOON + 0.5 + 0.05 * k, t); o.scale = (1, 1, max(1e-4, ln * u))
    fl_w = math.exp(-((t - T_WELL3 - 0.15) / 0.18) ** 2); fl_s = math.exp(-((t - T_SHADOW3 - 0.15) / 0.18) ** 2)          # quick flashes as they're named
    WG3.scale = (max(1e-4, max(pop(t, T_STRAIGHT + 0.25, 0.2, 0.4), 1.3 * fl_w)) * (1 + 0.1 * math.sin(t * 12)),) * 3
    SH3.scale = (max(1e-4, max(smooth(T_SHADOW4 - 0.3, T_SHADOW4 + 0.2, t), fl_s)), 1, 1)
    ANG3.scale = (pop(t, T_ANGLE - 0.05, 0.25, 0.35),) * 3
    WED3.scale = (pop(t, T_BIG - 0.1, 0.2, 0.2),) * 3
    sw = smooth(T_BIG + 0.3, T_CLOSE - 0.1, t)
    SWP3.scale = ((1.0 if t > T_BIG + 0.25 else 1e-4),) * 3; SWP3.rotation_euler = (0, -2 * math.pi * sw, 0)
    X503.scale = (pop(t, T_CLOSE - 0.5, 0.25, 0.35),) * 3
    # ---- exhibit 4: SAME SHAPE; NOT THE SAME SIZE - the real Earth swells
    for g in (GA4, GB4): g['spin'].rotation_euler = (0, 0, t * 0.6)
    SH4.scale = (pop(t, T_SHAPE - 0.1, 0.25, 0.25),) * 3; SZ4.scale = (pop(t, T_SIZE - 0.1, 0.25, 0.25),) * 3
    gs = 0.9 + 0.7 * smooth(T_SIZE - 0.1, T_SIZE + 0.5, t) + 0.06 * math.sin(math.pi * clamp((t - T_SIZE - 0.3) / 0.4, 0, 1))
    GB4['root'].scale = (gs,) * 3; GB4['root'].location.z = TOPB4 + 0.4 * gs / 1.6
    # ---- exhibit 5: Columbus; JAPAN? at 3,000 miles; the real Japan at 12,000
    CO5.location.z = hop(t, T_JAPAN - 0.1, 0.03)
    JG5.scale = (pop(t, T_JAPAN - 0.05, 0.25, 0.3),) * 3
    AG5.scale = (max(1e-4, smooth(T_THREE - 0.2, T_THREE + 0.4, t)), 1, 1) if t > T_THREE - 0.2 else (1e-4,) * 3
    JR5.scale = (pop(t, T_TWELVE - 0.5, 0.25, 0.3),) * 3
    AR5.scale = (max(1e-4, 2.02 * smooth(T_TWELVE - 0.4, T_TWELVE + 0.5, t)), 1, 1)
    AR5T.scale = (pop(t, T_TWELVE + 0.2, 0.25, 0.3),) * 3
    # ---- exhibit 6: the ship bobs; FOOD + WATER; the barrels go one by one; NOT ENOUGH
    SHP6.location.z = 0.72 + 0.008 * math.sin(t * 2.2); SHP6.rotation_euler = (R(2.5) * math.sin(t * 1.7), R(1.5) * math.sin(t * 1.3), R(-15))
    FD6.scale = (pop(t, T_FOOD - 0.15, 0.25, 0.25),) * 3
    for k, b in enumerate(BR6):
        tb = T_FOOD + (T_THERE8 - T_FOOD) * k / 5; b.scale = (1.3 * unpop(t, tb, 0.18),) * 3; b.location.z = hop(t, tb - 0.25, 0.04)
    STAMP6.scale = slam(t, T_THERE8 + 0.1)
    # ---- exhibit 7: the big globe turns its empty side to us; NOTHING BUT OCEAN; a land rises - AMERICA
    rz = R(-90) - R(60) * (1 - smooth(T_LOOK - 0.2, T_OCEAN, t)) + R(4) * math.sin(t * 0.8)
    G7['spin'].rotation_euler = (0, 0, rz)
    OC7.scale = (pop(t, T_OCEAN - 0.1, 0.25, 0.25) * unpop(t, T_LAND - 0.15, 0.15),) * 3
    LD7.scale = (pop(t, T_LAND - 0.1, 0.35, 0.3),) * 3; AM7.scale = (pop(t, T_LAND + 0.05, 0.25, 0.3),) * 3
    # ---- exhibit 8: the book appears; its cover opens; 1828
    BK8.scale = (1.9 * pop(t, T_STORY - 0.3, 0.3, 0.2),) * 3
    CV8.rotation_euler = (0, R(-178) * smooth(T_BOOK10 - 0.15, T_BOOK10 + 0.35, t), 0)
    Y18288.scale = (pop(t, T_Y1828 - 0.05, 0.25, 0.25),) * 3
    # ---- exhibit 9: Irving writes; MADE UP; the Headless Horseman rises, his pumpkin flickers
    IR9.location.z = hop(t, T_IRVING, 0.03)
    sc_ = smooth(T_IRVING, T_IRVING + 0.3, t)
    QU9.location = (X9 - 0.15 + 0.03 * math.sin(t * 13) * sc_, Y9 - 0.12 + 0.015 * math.sin(t * 7) * sc_, TOP9 + 0.02 + 0.008 * abs(math.sin(t * 13)) * sc_)
    STAMP9.scale = slam(t, T_INVENTED + 0.25)
    HH9.scale = (pop(t, T_HEADLESS - 0.15, 0.35, 0.25),) * 3; HH9.location.z = hop(t, T_FOLLOW + 0.1, 0.04, 2.0)
    JK9.scale = ((1 + 0.06 * math.sin(t * 17) + 0.04 * math.sin(t * 29)),) * 3
    HHS9.scale = (pop(t, T_HORSEMAN, 0.25, 0.3),) * 3
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_NONE, 0.005), (T_THERE8 + 0.1, 0.004), (T_TWIST, 0.005), (T_INVENTED + 0.25, 0.006)):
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

