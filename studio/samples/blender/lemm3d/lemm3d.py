# The lemming myth as a nature film that turns into an expose. A lone lemming sits at an Arctic cliff edge, an old film camera behind it (frame one and the
# last frame: a seamless loop). The cold open: a stream of lemmings pours off the cliff, then it all REWINDS. The myth told like a documentary (the plunge,
# bullet time on the fall); the truth (burrows, spreading out, one swimming a river). Then the camera pulls back out of the river shot and it was a picture on a
# projection screen in a dark evidence room: the case file (White Wilderness, 1958), the map (Alberta), the reconstruction (bought, a turntable, a riverbank),
# EXPOSED, a 1982 report on an old TV; back through the screen and a swoop to the lone lemming. "Even the lemmings were framed."
#   python3 lemm3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props for the lemming story: the lemming (real fur), an old film camera on a tripod, a turntable,
# a broom, evidence-room things (file, film can, typewriter, stamp, cork board, pins and string, a lamp, an old TV)
M_STONE2 = noisy(mat('stone2', (0.36, 0.34, 0.31), 0.85), 14.0, 0.35, 0.1)
M_STONE3 = noisy(mat('stone3', (0.27, 0.25, 0.23), 0.85), 14.0, 0.35, 0.1)
M_PINE = noisy(mat('pine', (0.07, 0.15, 0.06), 0.85), 30.0, 0.3)


def hair_mat(name, melanin, red, rough=0.38, rand=0.15, tip_light=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    hb = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    try: hb.parametrization = 'MELANIN'
    except Exception: pass
    for k_, v_ in (('Melanin', melanin), ('Melanin Redness', red), ('Roughness', rough), ('Random Color', rand), ('Random Roughness', 0.2), ('Coat', 0.15)):
        try: hb.inputs[k_].default_value = v_
        except Exception: pass
    if tip_light:                                          # lighter tips: melanin falls off along the strand
        hi = nt.nodes.new('ShaderNodeHairInfo'); nt.links.new(math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', hi.outputs['Intercept'], tip_light)), melanin), hb.inputs['Melanin'])
    nt.links.new(hb.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m


M_FURB = hair_mat('furback', 0.74, 0.38, tip_light=0.3)        # the brown lemming: warm tawny back with a darker stripe of guard hairs
M_FURD = hair_mat('furdark', 0.9, 0.35, rough=0.32)
M_FURL = hair_mat('furbelly', 0.42, 0.35, rough=0.45, tip_light=0.2)  # pale buff belly
M_SKINL = noisy(mat('lemskin', (0.42, 0.27, 0.18), 0.7, sheen=0.4), 30.0, 0.2)   # the body under the fur
M_LEYE = mat('lemeye', (0.004, 0.003, 0.003), 0.04, coat=1.0)
M_NOSE = mat('lemnose', (0.2, 0.1, 0.09), 0.35, coat=0.4); M_EAR = mat('lemear', (0.16, 0.09, 0.06), 0.6, sheen=0.4); M_PAW = noisy(mat('lempaw', (0.05, 0.035, 0.028), 0.6, sheen=0.2), 60.0, 0.15)
M_CLAW = mat('lemclaw', (0.3, 0.26, 0.2), 0.35)
M_WHISK = mat('whisk', (0.35, 0.32, 0.3), 0.3)
LEM_LEN = 0.12                                                     # nose to rump, metres (a brown lemming is about 12-15 cm)


def _lem_body(name):
    """the lemming's skin: a fat egg, rump round, head blunt and a little lower; nose toward +x, belly on z = 0.004, origin between the feet"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        hx = smooth(0.15, 0.95, x)                                     # 0 on the body, 1 at the head end
        rw = 0.031 * (1 - 0.32 * hx) * (0.92 + 0.08 * smooth(-1, -0.4, -x))   # half width
        rh = 0.029 * (1 - 0.28 * hx)                                   # half height
        X = 0.06 * x + 0.004 * hx
        Z = 0.031 + rh * z - 0.006 * hx + 0.003 * smooth(-0.6, 0.0, x) * (1 - hx) * (z > 0)
        Y = rw * y
        if z < 0: Z = 0.031 + rh * 0.85 * z - 0.006 * hx                  # a flatter belly
        v.co = Vector((X, Y, max(0.006, Z)))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _fur(o, vg, m, count, length, align, seed, dens_child=14, rad=0.00035):
    o.data.materials.append(m); mi = len(o.data.materials)
    ps_ = o.modifiers.new(f'fur{vg}', 'PARTICLE_SYSTEM'); P = o.particle_systems[-1]; st = P.settings
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True; st.emit_from = 'FACE'; st.use_emit_random = True
    k4 = 0.25; st.normal_factor = length * k4; st.object_align_factor = tuple(a_ * k4 for a_ in align); st.factor_random = length * 0.25 * k4; st.material = mi   # hair comes out 4x the velocity
    st.child_type = 'INTERPOLATED'; st.child_percent = 1; st.rendered_child_count = dens_child; st.child_length = 1.0; st.child_length_threshold = 0.25
    st.clump_factor = 0.25; st.roughness_1 = 0.002; st.roughness_2 = 0.003; st.roughness_endpoint = 0.0008; st.child_radius = 0.004
    st.radius_scale = rad; st.root_radius = 1.0; st.tip_radius = 0.15; st.display_step = 3; st.render_step = 3
    try: st.hair_step = 5
    except Exception: pass
    P.seed = seed; P.vertex_group_density = vg; return P


def lemming_parts(name, parent, pose='run', fur=True):
    """one lemming under `parent` (nose toward +x, feet on z = 0, about 12 cm long). pose: run0..run3 (a scurry cycle), sit, swim.
    Returns the body object."""
    rt = empty(name, parent)
    body = obj(name + '_b', _lem_body(name + '_bm'), M_SKINL, parent=rt)
    vgb = body.vertex_groups.new(name='back'); vgl = body.vertex_groups.new(name='belly'); vgd = body.vertex_groups.new(name='stripe')
    for v in body.data.vertices:
        zc = (v.co.z - 0.031) / 0.03; up = smooth(-0.55, 0.05, zc)
        vgb.add([v.index], up, 'REPLACE'); vgl.add([v.index], 1 - up, 'REPLACE')
        vgd.add([v.index], smooth(0.55, 0.95, zc) * smooth(-0.05, 0.0, v.co.x - 0.05) * (1 - abs(v.co.y) / 0.02 if abs(v.co.y) < 0.02 else 0), 'REPLACE')
    if fur:
        _fur(body, 'back', M_FURB, 3000, 0.008, (-0.010, 0, 0.002), 1)
        _fur(body, 'belly', M_FURL, 1200, 0.006, (-0.006, 0, -0.002), 2)
        _fur(body, 'stripe', M_FURD, 500, 0.009, (-0.012, 0, 0.002), 3, dens_child=8)
    hx, hz = 0.06, 0.026                                                     # the face
    for sy in (-1, 1):
        prim('uv_sphere', f'{name}_e{sy}', M_LEYE, rt, loc=(0.047, 0.0128 * sy, 0.036), segments=14, ring_count=8, radius=1.0, scale=(0.0042, 0.0036, 0.004))
        prim('uv_sphere', f'{name}_er{sy}', M_EAR, rt, loc=(0.03, 0.0185 * sy, 0.045), segments=12, ring_count=8, radius=1.0, scale=(0.0028, 0.0014, 0.0032))
        for k in range(6):                                                   # whiskers
            a_ = R(-30 + 12 * k)
            tube(f'{name}_w{sy}{k}', [(0.062, 0.006 * sy, 0.027), (0.07, (0.006 + 0.01) * sy, 0.028 + 0.004 * math.sin(a_)), (0.075, (0.006 + 0.022) * sy, 0.026 + 0.01 * math.sin(a_))],
                 0.00011, M_WHISK, rt, seg=4, caps=False)
    prim('uv_sphere', name + '_n', M_NOSE, rt, loc=(hx + 0.0025, 0, 0.0285), segments=12, ring_count=8, radius=1.0, scale=(0.0028, 0.0038, 0.0028))
    prim('uv_sphere', name + '_t', M_SKINL, rt, loc=(-0.061, 0, 0.026), segments=10, ring_count=6, radius=1.0, scale=(0.008, 0.005, 0.005))
    # feet: a scurry cycle (front pair and back pair swing opposite), each a little paw with claws
    ph = {'run0': 0.0, 'run1': 0.25, 'run2': 0.5, 'run3': 0.75}.get(pose)
    for k, (fx, fy) in enumerate(((0.035, 0.016), (0.035, -0.016), (-0.032, 0.02), (-0.032, -0.02))):
        if pose == 'swim': continue
        sw = 0.0; lift = 0.0
        if ph is not None:
            q = 2 * math.pi * (ph + (0.5 if k in (1, 2) else 0.0)); sw = 0.014 * math.sin(q); lift = 0.006 * max(0.0, math.cos(q))
        if pose == 'sit': fx = fx * (0.7 if k < 2 else 1.0)
        prim('uv_sphere', f'{name}_p{k}', M_PAW, rt, loc=(fx + sw, fy, 0.0035 + lift), segments=12, ring_count=8, radius=1.0, scale=(0.0085, 0.0055, 0.0035))
        for c in range(3): prim('cone', f'{name}_c{k}{c}', M_CLAW, rt, loc=(fx + sw + 0.009, fy + 0.003 * (c - 1), 0.002 + lift), rot=(0, R(95), 0), vertices=6, radius1=0.0009, radius2=0.0, depth=0.004)
    return rt


LEMPOSE = {}
def lemming_collections():
    """one collection per pose, kept out of the scene, for instancing: run0..run3, sit, swim"""
    for p in ('run0', 'run1', 'run2', 'run3', 'sit', 'swim'):
        col = bpy.data.collections.new('lem_' + p); hold = empty('lemhold_' + p); hold.location = (0, 0, 0)
        rt = lemming_parts('lem_' + p, hold, p)
        for o in [hold] + list(hold.children_recursive):
            for c_ in o.users_collection: c_.objects.unlink(o)
            col.objects.link(o)
        LEMPOSE[p] = col
    return LEMPOSE


def lem_inst(name, parent=None, pose='run0', s=1.0):
    """a lemming placed by an empty that instances a pose collection; change .instance_collection to animate the feet"""
    e_ = bpy.data.objects.new(name, None); S.collection.objects.link(e_); e_.instance_type = 'COLLECTION'; e_.instance_collection = LEMPOSE[pose]
    e_.scale = (s, s, s)
    if parent: e_.parent = parent
    return e_


def stone(name, parent, r_, seed, m=None):
    rr = random.Random(seed)
    o = prim('ico_sphere', name, m or (M_STONE2 if seed % 2 else M_STONE3), parent, loc=(0, 0, -50), subdivisions=2, radius=1.0,
             scale=(r_ * rr.uniform(1.1, 1.4), r_ * rr.uniform(0.9, 1.15), r_ * rr.uniform(0.55, 0.75)))
    me = o.data
    for v in me.vertices: v.co *= 1.0 + 0.12 * mnoise.noise(v.co * 3.0 + Vector((seed, seed * 0.3, 0)))
    for p in me.polygons: p.use_smooth = False
    return o


M_CAMB = noisy(mat('cambody', (0.06, 0.06, 0.065), 0.38, 0.75, coat=0.3), 30.0, 0.2, 0.1); M_CHROME = mat('chrome', (0.8, 0.8, 0.82), 0.12, 1.0)
M_LENS = mat('lensg', (0.02, 0.03, 0.04), 0.02, coat=1.0); M_TRIPW = noisy(mat('tripw', (0.28, 0.16, 0.07), 0.45, coat=0.3), 25.0, 0.3)
def film_camera(name, parent, loc, rz=0.0, s=1.0, tilt=-4.0, leg=1.18):
    """a 1950s studio film camera (two film magazines on top like ears, a long lens with a sunshade) on a wooden tripod, lens toward +x; about 1.7 m tall.
    returns dict root, head (pan it), reels (spin them)"""
    rt = empty(name, parent, loc=loc); rt.rotation_euler = (0, 0, rz); rt.scale = (s, s, s)
    for k in range(3):
        a_ = 2 * math.pi * k / 3 + R(30); fx, fy = 0.45 * math.cos(a_), 0.45 * math.sin(a_)
        tube(f'{name}_lg{k}', [(fx * leg / 1.18, fy * leg / 1.18, 0.0), (0.05 * math.cos(a_), 0.05 * math.sin(a_), leg)], 0.018, M_TRIPW, rt, seg=8)
        prim('cone', f'{name}_ft{k}', M_CHROME, rt, loc=(fx * leg / 1.18, fy * leg / 1.18, 0.02), rot=(0, 0, 0), vertices=8, radius1=0.012, radius2=0.018, depth=0.04)
    prim('cylinder', name + '_pl', M_CAMB, rt, loc=(0, 0, leg + 0.02), vertices=24, radius=0.1, depth=0.05)
    hd = empty(name + '_hd', rt, loc=(0, 0, leg + 0.06)); hd.rotation_euler = (0, R(tilt), 0)
    box(name + '_bd', (0.42, 0.2, 0.26), (0.0, 0, 0.15), M_CAMB, bv=0.025, parent=hd)
    box(name + '_vf', (0.22, 0.06, 0.07), (-0.08, -0.13, 0.2), M_CAMB, bv=0.012, parent=hd)
    prim('cylinder', name + '_ep', M_BLACK, hd, loc=(-0.21, -0.13, 0.2), rot=(0, R(90), 0), vertices=16, radius=0.025, depth=0.04)
    prim('cylinder', name + '_ln', M_CAMB, hd, loc=(0.29, 0, 0.13), rot=(0, R(90), 0), vertices=32, radius=0.045, depth=0.18)
    prim('cylinder', name + '_lr', M_CHROME, hd, loc=(0.37, 0, 0.13), rot=(0, R(90), 0), vertices=32, radius=0.05, depth=0.02)
    prim('cylinder', name + '_lg', M_LENS, hd, loc=(0.381, 0, 0.13), rot=(0, R(90), 0), vertices=32, radius=0.04, depth=0.004)
    box(name + '_mb', (0.02, 0.24, 0.2), (0.45, 0, 0.13), M_CAMB, parent=hd)
    for sy in (-1, 1): box(f'{name}_mbs{sy}', (0.12, 0.006, 0.2), (0.4, 0.12 * sy, 0.13), M_CAMB, parent=hd)
    reels = []
    for k, (x_, r_) in enumerate(((-0.1, 0.13), (0.1, 0.13))):
        pv = empty(f'{name}_rp{k}', hd, loc=(x_, 0, 0.42 + 0.02 * k)); pv.rotation_euler = (R(90), 0, 0)
        prim('cylinder', f'{name}_rl{k}', M_CAMB, pv, loc=(0, 0, 0), vertices=40, radius=r_, depth=0.07)
        for j in range(3): box(f'{name}_rh{k}{j}', (0.11, 0.035, 0.074), (0.05 * math.cos(j * 2.09), 0.05 * math.sin(j * 2.09), 0), M_BLACK, rot=(0, 0, j * 2.09), parent=pv)
        prim('cylinder', f'{name}_rc{k}', M_CHROME, pv, loc=(0, 0, 0.0), vertices=16, radius=0.02, depth=0.076); reels.append(pv)
    box(name + '_nk', (0.25, 0.08, 0.06), (0, 0, 0.3), M_CAMB, parent=hd)
    tube(name + '_hn', [(-0.21, 0.0, 0.05), (-0.45, 0.0, -0.05)], 0.012, M_TRIPW, hd, seg=8)
    prim('cylinder', name + '_cr', M_CHROME, hd, loc=(0.0, 0.11, 0.12), rot=(R(90), 0, 0), vertices=12, radius=0.02, depth=0.02)
    tube(name + '_ck', [(0.0, 0.12, 0.12), (0.0, 0.14, 0.12), (0.0, 0.14, 0.05)], 0.006, M_CHROME, hd, seg=6)
    return dict(root=rt, head=hd, reels=reels)

HALL = empty("hall")
# ================================================================ shared materials and small helpers (the sets are in 22_nature.py and 24_room.py)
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


def table(name, parent, x, y, w, d, h=0.78, m_top=None):
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}l{sx}{sy}', (0.05, 0.05, h - 0.03), (x + sx * (w / 2 - 0.06), y + sy * (d / 2 - 0.06), (h - 0.03) / 2), M_WOODDK, bv=0.006, parent=parent)
    box(name + 'a', (w - 0.1, d - 0.1, 0.08), (x, y, h - 0.07), M_WOODDK, bv=0.006, parent=parent)
    box(name + 't', (w, d, 0.035), (x, y, h - 0.015), m_top or M_WOOD, bv=0.006, parent=parent); return h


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

# ================================================================ the nature film: an Arctic sea cliff at a low golden sun. Metres, real size.
# The plateau (rolling tundra about 12 m up) ends in a cliff along x = edge(y) ~ 0; the sea is x > 0. Inland: a meadow with burrows round MEADOW,
# a small river along x = river_x(y) near x = -24. The sun is low in the west of the picture (-x), so the cliff shots are backlit.
H0 = 12.0
SUN_AZ = R(-40); SUN_EL = R(9.0)                       # where the sun sits (azimuth from +x); light travels the other way
MEADOW = Vector((-12.0, -11.0)); RIVER_X = -24.0; RIVER_W = 2.8; ROOM_Y = 0.0


def n2(x, y, f, seed=0.0): return mnoise.noise(Vector((x * f, y * f, seed)))
def edge(y): return 0.7 * (math.sin(y * 0.11) - 0.0) + 0.35 * (math.sin(y * 0.37 + 1.0) - math.sin(1.0)) + 0.25 * n2(0, y, 0.3, 7.0) - 0.25 * n2(0, 0, 0.3, 7.0)
def river_x(y): return RIVER_X + 0.9 * math.sin(y * 0.13 + 0.4) - 0.9 * math.sin(0.4) + 1.6 * (math.sin(y * 0.06 - 0.5) - math.sin(-0.5))


def hgt(x, y, fine=1.0):
    """tundra height at (x, y): long swells, hummocks, a lip at the cliff edge, the river channel, a flat pad where the evidence room stands"""
    h = H0 + 0.9 * n2(x, y, 0.025, 1.0) + 0.28 * n2(x, y, 0.11, 2.0) + fine * (0.07 * n2(x, y, 0.9, 3.0) + 0.025 * n2(x, y, 3.5, 4.0))
    h += 0.25 * smooth(-6.0, -0.3, x - edge(y)) * (1 - smooth(-0.3, 0.0, x - edge(y)) * 0.4)
    dr = abs(x - river_x(y)); hw = RIVER_W / 2 * (1 + 0.25 * n2(x, y, 0.4, 21.0))
    h -= (0.75 + 0.12 * n2(x, y, 1.5, 22.0)) * (1 - smooth(hw - 0.25, hw + 0.5 + 0.3 * n2(x, y, 0.8, 23.0), dr)) + 0.1 * (1 - smooth(0.0, hw, dr))
    return h
def water_z(y): return hgt(river_x(y) + RIVER_W / 2 + 1.4, y, 0.0) - 0.55


def grid_mesh(name, x0, x1, y0, y1, step, m, fine=1.0, sink=None, to_edge=False):
    """a height-field patch; to_edge: the columns map from x0 to the cliff edge for each row (so the patch ends exactly on the edge)"""
    nx = int(round((x1 - x0) / step)) + 1; ny = int(round((y1 - y0) / step)) + 1; vs = []; fs = []
    for j in range(ny):
        y = y0 + (y1 - y0) * j / (ny - 1); xe = edge(y) if to_edge else x1
        for i in range(nx):
            x = x0 + (xe - x0) * i / (nx - 1); z = hgt(x, y, fine)
            if sink and sink(x, y): z -= 0.6
            vs.append((x, y, z))
    for j in range(ny - 1):
        for i in range(nx - 1): a_ = j * nx + i; fs.append((a_, a_ + 1, a_ + nx + 1, a_ + nx))
    return mesh(name, vs, fs, m)


# ---- the sky and the sun
sky = W_.node_tree.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
for k_, v_ in (('sun_elevation', SUN_EL), ('sun_rotation', SUN_AZ - R(90)), ('altitude', 20.0), ('air_density', 1.2), ('dust_density', 3.0), ('ozone_density', 1.0)):
    try: setattr(sky, k_, v_)
    except Exception: pass
W_.node_tree.links.new(sky.outputs['Color'], WBG.inputs['Color']); WBG.inputs['Strength'].default_value = 0.11
SUN_DIR = Vector((-math.cos(SUN_AZ) * math.cos(SUN_EL), -math.sin(SUN_AZ) * math.cos(SUN_EL), -math.sin(SUN_EL)))      # the way the light travels
SUN = light_at('sun', 'SUN', (0, 0, 60), tuple(Vector((0, 0, 60)) + SUN_DIR), 3.2, (1.0, 0.7, 0.45), 0.02); SUN.data.angle = R(0.8)
NATURE = [SUN]                                         # everything outdoors (hidden while the camera is inside the evidence room, to save time)

# ---- materials: tundra (moss, lichen, dry grass, bare peat), cliff rock, sea, foam, river water
def math_c(nt, col, k):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    nt.links.new(col, mx.inputs['A']); mx.inputs['B'].default_value = (k, k, k, 1); return mx.outputs['Result']
def tundra_mat(name):
    m = mat(name, (0.2, 0.2, 0.1), 0.9); nt = m.node_tree; b = nt.nodes['Principled BSDF']; co = coord(nt, 'Object')
    big = tnoise(nt, co, 0.08, 5.0); mid = tnoise(nt, co, 0.9, 6.0); fine = tnoise(nt, co, 9.0, 8.0)
    c1 = mixc(nt, ramp_v(nt, big, 0.4, 0.62), (0.07, 0.09, 0.03), (0.2, 0.15, 0.07))          # mossy green .. dry tawny grass
    c2 = mixc(nt, ramp_v(nt, mid, 0.6, 0.68), c1, (0.3, 0.29, 0.22))                           # pale lichen patches
    c3 = mixc(nt, ramp_v(nt, fine, 0.6, 0.7), c2, (0.05, 0.035, 0.02))                         # peat showing through
    c4 = mixc(nt, ramp_v(nt, tnoise(nt, co, 2.5, 4.0), 0.66, 0.72), c3, (0.32, 0.09, 0.03))     # rusty bearberry
    mic = tnoise(nt, co, 140.0, 8.0, 0.6); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 260.0; nt.links.new(co, vo.inputs['Vector'])
    c5 = mixc(nt, ramp_v(nt, mic, 0.35, 0.7), math_c(nt, c4, 0.7), math_c(nt, c4, 1.25))                 # moss and lichen speckle up close
    c6 = mixc(nt, ramp_v(nt, tnoise(nt, co, 23.0, 5.0), 0.62, 0.68), c5, (0.38, 0.37, 0.3))              # little pale lichen crusts
    nt.links.new(c6, b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.006
    hb = math_(nt, 'ADD', math_(nt, 'MULTIPLY', fine, 0.6), math_(nt, 'ADD', math_(nt, 'MULTIPLY', mic, 0.8), math_(nt, 'MULTIPLY', vo.outputs['Distance'], -0.04)))
    nt.links.new(hb, bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_TUNDRA = tundra_mat('tundra')
def rock_mat(name):
    m = mat(name, (0.3, 0.28, 0.26), 0.85); nt = m.node_tree; b = nt.nodes['Principled BSDF']; co = coord(nt, 'Object')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 0.22; wv.inputs['Distortion'].default_value = 14.0
    wv.inputs['Detail'].default_value = 4.0; nt.links.new(co, wv.inputs['Vector'])
    c0 = mixc(nt, ramp_v(nt, tnoise(nt, co, 0.25, 6.0), 0.35, 0.65), (0.035, 0.035, 0.035), (0.1, 0.09, 0.08))
    c1 = mixc(nt, math_(nt, 'MULTIPLY', ramp_v(nt, wv.outputs['Fac'], 0.25, 0.75), 0.5), c0, (0.14, 0.12, 0.1))   # rock layers
    c2 = mixc(nt, ramp_v(nt, tnoise(nt, co, 1.2, 6.0), 0.66, 0.7), c1, (0.5, 0.25, 0.04))             # orange lichen
    st_ = nt.nodes.new('ShaderNodeMapping'); st_.inputs['Scale'].default_value = (3.0, 3.0, 0.25); nt.links.new(co, st_.inputs['Vector'])
    c3 = mixc(nt, ramp_v(nt, tnoise(nt, st_.outputs['Vector'], 1.0, 3.0), 0.68, 0.74), c2, (0.55, 0.53, 0.48))   # bird-white streaks running down
    nt.links.new(c3, b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.08
    nt.links.new(math_(nt, 'ADD', wv.outputs['Fac'], tnoise(nt, co, 6.0, 8.0)), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_ROCK = rock_mat('cliffrock')
M_FOAM = mat('foam', (0.82, 0.86, 0.88), 0.6, alpha=0.5); M_FOAM.blend_method = 'BLEND'
_fn = M_FOAM.node_tree; _fb = _fn.nodes['Principled BSDF']; FOAM_MAP = _fn.nodes.new('ShaderNodeMapping'); _fn.links.new(coord(_fn, 'Object'), FOAM_MAP.inputs['Vector'])
_fsc = _fn.nodes.new('ShaderNodeMapping'); _fsc.inputs['Scale'].default_value = (3.0, 0.6, 1.0); _fn.links.new(FOAM_MAP.outputs['Vector'], _fsc.inputs['Vector'])
_fn.links.new(math_(_fn, 'MULTIPLY', ramp_v(_fn, tnoise(_fn, _fsc.outputs['Vector'], 2.5, 8.0, 2.5), 0.5, 0.75), 0.55), _fb.inputs['Alpha'])
M_RIVER = mat('riverw', (0.015, 0.025, 0.025), 0.1, trans=0.3, ior=1.33, coat=0.15)
_rn = M_RIVER.node_tree; _rb = _rn.nodes['Principled BSDF']; RIVER_MAP = _rn.nodes.new('ShaderNodeMapping'); _rn.links.new(coord(_rn, 'Object'), RIVER_MAP.inputs['Vector'])
RIVER_MAP.inputs['Scale'].default_value = (2.0, 0.6, 2.0)
_rbp = _rn.nodes.new('ShaderNodeBump'); _rbp.inputs['Strength'].default_value = 0.45; _rbp.inputs['Distance'].default_value = 0.01
_rn.links.new(tnoise(_rn, RIVER_MAP.outputs['Vector'], 6.0, 6.0, 2.0), _rbp.inputs['Height']); _rn.links.new(_rbp.outputs['Normal'], _rb.inputs['Normal'])
M_RIVERBED = noisy(mat('riverbed', (0.14, 0.12, 0.09), 0.8), 8.0, 0.4)

# ---- the land: a wide coarse field, and fine patches where the camera gets close (the cliff top, the meadow, the river)
FINE = [(-9.0, 0.0, -6.0, 6.0, 0.035, True), (MEADOW.x - 6.0, MEADOW.x + 6.0, MEADOW.y - 6.0, MEADOW.y + 6.0, 0.06, False),
        (RIVER_X - 5.0, RIVER_X + 4.0, -7.5, 3.0, 0.05, False)]
def in_fine(x, y):
    for x0, x1, y0, y1, st_, te in FINE:
        if x0 + 0.3 < x < (edge(y) if te else x1) - 0.3 and y0 + 0.3 < y < y1 - 0.3: return True
    return False
LAND = grid_mesh('land', -170.0, 0.0, -130.0, 130.0, 0.6, M_TUNDRA, fine=0.4, sink=in_fine, to_edge=True); NATURE.append(LAND)
PATCH = []
for k_, (x0, x1, y0, y1, st_, te) in enumerate(FINE):
    PATCH.append(grid_mesh(f'patch{k_}', x0, x1, y0, y1, st_, M_TUNDRA, to_edge=te)); NATURE.append(PATCH[-1])

# ---- the cliff face: rows down from the edge to below the sea, pushed in and out by layered noise (ledges, cracks, a slight lean)
def cliff_face():
    vs = []; fs = []; ys = [y_ * 0.25 for y_ in range(-520, 521)]; nz = 70
    for j, y in enumerate(ys):
        top = hgt(edge(y), y)
        for i in range(nz + 1):
            u = i / nz; z = top * (1 - u) + (-3.0) * u
            inset = 0.9 + 2.8 * n2(y, z * 0.3, 0.06, 10.0) + 1.1 * abs(n2(y * 0.3, 0.0, 0.8, 14.0)) + 0.8 * n2(y, z, 0.2, 11.0) + 0.25 * n2(y, z, 0.9, 12.0) + 0.45 * abs(n2(y, z * 3.0, 0.3, 13.0))
            vs.append((edge(y) - inset * min(1.0, u * 9) - 0.35 * u, y, z))
    for j in range(len(ys) - 1):
        for i in range(nz): a_ = j * (nz + 1) + i; fs.append((a_, a_ + nz + 1, a_ + nz + 2, a_ + 1))
    return mesh('cliff', vs, fs, M_ROCK)
CLIFF = cliff_face(); NATURE.append(CLIFF)
rr_ = random.Random(5); ROCKS = []
for j in range(26):                                     # boulders in the surf along the foot of the cliff
    y_ = rr_.uniform(-60, 60); r0 = rr_.uniform(0.4, 2.2)
    o = prim('ico_sphere', f'boulder{j}', M_ROCK, loc=(edge(y_) + rr_.uniform(0.3, 6.0), y_, rr_.uniform(-0.6, 0.1)), subdivisions=3, radius=r0)
    o.scale = (rr_.uniform(0.9, 1.4), rr_.uniform(0.8, 1.3), rr_.uniform(0.5, 0.8))
    for v in o.data.vertices: v.co *= 1.0 + 0.18 * mnoise.noise(v.co * 1.7 + Vector((j, 0, 0)))
    ROCKS.append(o); NATURE.append(o)

# ---- the sea: an ocean tile in front of the cliff, a darker far sea out to the horizon, foam where it meets the rock
SEA = prim('plane', 'sea', None, loc=(78.0, 0.0, 0.0), size=1.0)
oc = SEA.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.repeat_x = 1; oc.repeat_y = 1; oc.size = 1.0
oc.spatial_size = 160; oc.resolution = 12; oc.wave_scale = 0.9; oc.choppiness = 1.1; oc.wind_velocity = 9.0; oc.random_seed = 7; oc.use_foam = False
SEAM = mat('seasurf', (0.02, 0.07, 0.09), 0.04, trans=0.0, coat=0.0, ior=1.333); SEA.data.materials.append(SEAM)
for p_ in SEA.data.polygons: p_.use_smooth = True
NATURE.append(SEA)
_fv = []; _ff = []
for k in range(128):
    a_ = 2 * math.pi * k / 128; _fv += [(78 + 79.0 * math.cos(a_), 79.0 * math.sin(a_), -0.05), (78 + 4000 * math.cos(a_), 4000 * math.sin(a_), -0.05)]
for k in range(128): k2 = (k + 1) % 128; _ff.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
FARSEA = mesh('farsea', _fv, _ff, mat('farsea', (0.015, 0.05, 0.065), 0.08, coat=0.5), smooth_=False); NATURE.append(FARSEA)
FOAM = []
for j in range(3):                                      # rings of foam hugging the cliff foot, drifting
    vs = []; fs = []; ys = [y_ * 0.5 for y_ in range(-170, 171)]
    for i, y in enumerate(ys):
        x_ = edge(y) + 0.1 + 0.8 * j
        vs += [(x_ - 0.4, y, 0.25 + 0.05 * j), (x_ + 1.6 + 0.6 * n2(0, y, 0.2, j), y, 0.25 + 0.05 * j)]
    for i in range(len(ys) - 1): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    FOAM.append(mesh(f'foam{j}', vs, fs, M_FOAM, smooth_=False)); NATURE.append(FOAM[-1])

# ---- the river: a water strip in the channel (stops at the evidence room's front wall), a stony bed under it
def river_strip(name, y0, y1, m, dz, half):
    vs = []; fs = []; ys = [y0 + (y1 - y0) * k / 220 for k in range(221)]
    for y in ys:
        xr = river_x(y); z = water_z(y) + dz
        vs += [(xr - half, y, z), (xr + half, y, z)]
    for i in range(len(ys) - 1): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    return mesh(name, vs, fs, m, smooth_=False)
RIVER = river_strip('river', -130.0, ROOM_Y + 0.15, M_RIVER, 0.0, RIVER_W / 2 + 0.45); NATURE.append(RIVER)
RIVERB = river_strip('riverbed', -130.0, ROOM_Y + 0.15, M_RIVERBED, -0.3, RIVER_W / 2 + 0.2); NATURE.append(RIVERB)
for j in range(40):                                     # stones in and along the river
    y_ = rr_.uniform(-9.0, -0.3); s_ = rr_.choice((-1, 1)); x_ = river_x(y_) + s_ * rr_.uniform(0.6, 1.9)
    o = stone(f'rst{j}', None, rr_.uniform(0.04, 0.16), 200 + j); z_ = min(hgt(x_, y_), water_z(y_) + 0.03)
    o.location = (x_, y_, z_); NATURE.append(o)

# ---- plants: grass tufts, cotton grass, little willow and heath cushions, scattered by geometry nodes on the land (density from a vertex group)
PLANTS = bpy.data.collections.new('plants')
M_BLADE = mat('blade', (0.16, 0.16, 0.06), 0.55, sheen=0.2, trans=0.0); M_BLADE2 = mat('blade2', (0.33, 0.25, 0.12), 0.6, sheen=0.2)
M_COTTON = mat('cotton', (0.95, 0.94, 0.9), 0.9, sheen=1.0); M_HEATH = noisy(mat('heath', (0.08, 0.12, 0.04), 0.6), 80.0, 0.4)
M_BERRY = mat('berry', (0.04, 0.03, 0.05), 0.2, coat=0.8)
def blade_tuft(name, n, h, lean, seed, m, cotton=False):
    rr = random.Random(seed); vs = []; fs = []
    for k in range(n):
        a_ = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(0, 0.02); hh = h * rr.uniform(0.6, 1.1); ln = lean * rr.uniform(0.4, 1.2); w = 0.0035 * rr.uniform(0.7, 1.2)
        base = len(vs); seg = 4
        for i in range(seg + 1):
            u = i / seg; x_ = (r0 + ln * u * u) * math.cos(a_); y_ = (r0 + ln * u * u) * math.sin(a_); z_ = hh * u
            ww = w * (1 - u * 0.9); px, py = -math.sin(a_) * ww, math.cos(a_) * ww
            vs += [(x_ - px, y_ - py, z_), (x_ + px, y_ + py, z_)]
        for i in range(seg): fs.append((base + 2 * i, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2))
    o = mesh(name, vs, fs, m, smooth_=True)
    if cotton:
        for k in range(rr.randint(2, 4)):
            a_ = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(0.005, 0.03); hh = h * rr.uniform(1.3, 1.8)
            tube(f'{name}_st{k}', [(0, 0, 0), (r0 * math.cos(a_), r0 * math.sin(a_), hh)], 0.0012, M_BLADE2, o, seg=4)
            prim('uv_sphere', f'{name}_ct{k}', M_COTTON, o, loc=(r0 * math.cos(a_), r0 * math.sin(a_), hh + 0.012), segments=10, ring_count=6, radius=1.0, scale=(0.007, 0.007, 0.01))
    return o
def heath(name, seed):
    rr = random.Random(seed); o = empty(name)
    for k in range(14):
        a_ = rr.uniform(0, 2 * math.pi); r_ = rr.uniform(0, 0.07)
        prim('ico_sphere', f'{name}_l{k}', M_HEATH, o, loc=(r_ * math.cos(a_), r_ * math.sin(a_), rr.uniform(0.005, 0.02)), subdivisions=1, radius=rr.uniform(0.008, 0.016))
    for k in range(5):
        a_ = rr.uniform(0, 2 * math.pi); r_ = rr.uniform(0, 0.06)
        prim('uv_sphere', f'{name}_b{k}', M_BERRY, o, loc=(r_ * math.cos(a_), r_ * math.sin(a_), rr.uniform(0.03, 0.05)), segments=8, ring_count=6, radius=0.006)
    return o
_pl = [blade_tuft('tuft0', 26, 0.13, 0.05, 1, M_BLADE), blade_tuft('tuft1', 18, 0.09, 0.04, 2, M_BLADE2), blade_tuft('tuft2', 34, 0.17, 0.07, 3, M_BLADE),
       blade_tuft('tuft3', 22, 0.11, 0.06, 8, M_BLADE2), blade_tuft('tuft4', 16, 0.07, 0.03, 9, M_BLADE), blade_tuft('tuft5', 30, 0.14, 0.05, 10, M_BLADE2),
       blade_tuft('cott0', 14, 0.12, 0.03, 4, M_BLADE, cotton=True), heath('heath0', 6)]
M_MOSS = mat('moss', (0.12, 0.16, 0.04), 0.85, sheen=0.6); _mn = M_MOSS.node_tree; _mb = _mn.nodes['Principled BSDF']
_mbp = _mn.nodes.new('ShaderNodeBump'); _mbp.inputs['Strength'].default_value = 0.9; _mbp.inputs['Distance'].default_value = 0.004
_mn.links.new(tnoise(_mn, coord(_mn, 'Object'), 120.0, 6.0), _mbp.inputs['Height']); _mn.links.new(_mbp.outputs['Normal'], _mb.inputs['Normal'])
_mn.links.new(mixc(_mn, ramp_v(_mn, tnoise(_mn, coord(_mn, 'Object'), 18.0, 4.0), 0.4, 0.7), (0.06, 0.09, 0.02), (0.22, 0.2, 0.06)), _mb.inputs['Base Color'])
M_LICH = noisy(mat('lichenst', (0.4, 0.39, 0.33), 0.9), 30.0, 0.35)
def moss(name, seed):
    rr = random.Random(seed); o = prim('uv_sphere', name, M_MOSS, None, segments=20, ring_count=10, radius=1.0, scale=(rr.uniform(0.06, 0.12), rr.uniform(0.05, 0.1), rr.uniform(0.02, 0.035)))
    for v in o.data.vertices: v.co *= 1.0 + 0.2 * mnoise.noise(v.co * 25.0 + Vector((seed, 0, 0)))
    return o
for j in range(4): _pl.append(moss(f'moss{j}', 30 + j))
for j in range(2):
    o = stone(f'lst{j}', None, 0.05 + 0.03 * j, 40 + j, M_LICH); o.location = (0, 0, 0); _pl.append(o)
for o in _pl:
    for c_ in [o] + list(o.children_recursive):
        for uc in c_.users_collection: uc.objects.unlink(c_)
        PLANTS.objects.link(c_)
    o.location = (0, 0, 0)


def _si(n, name):
    """the enabled input socket called name (older Blender keeps one copy per data type)"""
    c = [x for x in n.inputs if x.name == name and getattr(x, 'enabled', True)]; return c[0] if c else n.inputs[name]
def _so(n):
    c = [x for x in n.outputs if getattr(x, 'enabled', True)]; return c[0]
def scatter(o, density, seed, dens_attr=None, smin=0.6, smax=1.3):
    """geometry nodes on o: plants dropped on its faces (density per square metre, times the vertex group dens_attr if given)"""
    ng = bpy.data.node_groups.new('scat_' + o.name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    nd = ng.nodes; ln = ng.links; gi = nd.new('NodeGroupInput'); go = nd.new('NodeGroupOutput')
    dp = nd.new('GeometryNodeDistributePointsOnFaces'); dp.inputs['Density'].default_value = density; dp.inputs['Seed'].default_value = seed
    ln.new(gi.outputs[0], dp.inputs['Mesh'])
    if dens_attr:
        na = nd.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = dens_attr
        try: ln.new(na.outputs['Attribute'], dp.inputs['Density Factor'])
        except Exception: pass
    ci = nd.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = PLANTS; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ip = nd.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value = True
    ln.new(dp.outputs['Points'], ip.inputs['Points']); ln.new(ci.outputs[0], ip.inputs['Instance'])
    ri = nd.new('FunctionNodeRandomValue'); ri.data_type = 'INT'; _si(ri, 'Min').default_value = 0; _si(ri, 'Max').default_value = len(_pl) - 1; _si(ri, 'Seed').default_value = seed + 1
    ln.new(_so(ri), ip.inputs['Instance Index'])
    rv = nd.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'; _si(rv, 'Min').default_value = (R(-8), R(-8), 0); _si(rv, 'Max').default_value = (R(8), R(8), 2 * math.pi)
    _si(rv, 'Seed').default_value = seed + 2
    try:
        e2r = nd.new('FunctionNodeEulerToRotation'); ln.new(_so(rv), e2r.inputs[0]); ln.new(e2r.outputs[0], ip.inputs['Rotation'])
    except Exception: ln.new(_so(rv), ip.inputs['Rotation'])
    rs = nd.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; _si(rs, 'Min').default_value = smin; _si(rs, 'Max').default_value = smax; _si(rs, 'Seed').default_value = seed + 3
    ln.new(_so(rs), ip.inputs['Scale'])
    jg = nd.new('GeometryNodeJoinGeometry'); ln.new(gi.outputs[0], jg.inputs[0]); ln.new(ip.outputs[0], jg.inputs[0]); ln.new(jg.outputs[0], go.inputs[0])
    md = o.modifiers.new('plants', 'NODES'); md.node_group = ng; return md


def dens_group(o, fn):
    vg = o.vertex_groups.new(name='dens')
    for v in o.data.vertices: vg.add([v.index], clamp(fn(v.co.x, v.co.y, v.co.z), 0.0, 1.0), 'REPLACE')
LEM_TRAIL = lambda x, y: abs(y - 0.62 - 0.3 * math.sin(x * 0.5)) < 0.75 and x > -8.5     # a worn run where the lemmings pour to the edge
dens_group(PATCH[0], lambda x, y, z: 0.015 if LEM_TRAIL(x, y) else 0.12 + 0.88 * (1 - smooth(-2.2, -0.6, x - edge(y))))
dens_group(PATCH[1], lambda x, y, z: 0.55 + 0.45 * smooth(1.5, 4.0, (Vector((x, y)) - MEADOW).length))
dens_group(PATCH[2], lambda x, y, z: smooth(RIVER_W / 2 + 0.1, RIVER_W / 2 + 0.5, abs(x - river_x(y))))
dens_group(LAND, lambda x, y, z: 0.0 if in_fine(x, y) else 1.0)
scatter(PATCH[0], 260.0, 11, 'dens'); scatter(PATCH[1], 120.0, 12, 'dens'); scatter(PATCH[2], 150.0, 13, 'dens'); scatter(LAND, 1.2, 14, 'dens', 1.0, 2.2)
# ================================================================ the evidence room (the expose half). It stands on the river bank, right behind the river shot:
# its front wall has a tall opening that is the "projection screen" - the nature film seen through it is the real world outside.
# Room frame: x right (world x), y into the room (world +y), z up; origin on the floor at the middle of the screen wall.
if not LEMPOSE: lemming_collections()
RX0 = RIVER_X + 0.55
_fl = max(hgt(RX0 + dx * 0.25, ROOM_Y + 0.15 + dy * 0.25) for dx in range(-13, 14) for dy in range(0, 30))
RO = Vector((RX0, ROOM_Y + 0.15, _fl + 0.03))
ROOM = empty('room', None, loc=tuple(RO)); RW, RD, RH = 6.0, 7.0, 3.2
SCR_W, SCR_H, SCR_Z = 1.62, 2.72, 0.32                  # the screen opening (portrait, like the film we are making)
CAM_RIVER_Z = RO.z + 1.3
def RL(x, y, z): return RO + Vector((x, y, z))

M_RWALL = noisy(mat('rwall', (0.03, 0.036, 0.034), 0.85), 2.5, 0.25)
M_RFLOOR = brick_mat('rfloor', (0.11, 0.07, 0.045), (0.085, 0.055, 0.035), (0.03, 0.02, 0.015), 1.0, rough=0.45, plane='xy', bump=0.2, row=0.14, w=1.6, mortar_w=0.006, seed=5.0)
M_VELV = mat('velv', (0.006, 0.006, 0.006), 0.9, sheen=0.3); M_CORK = noisy(mat('cork', (0.42, 0.28, 0.15), 0.85), 160.0, 0.3, 0.1)
M_STRING = mat('string', (0.6, 0.02, 0.02), 0.6); M_PINR = mat('pinr', (0.7, 0.03, 0.03), 0.25, coat=0.6)
M_PHOTO = noisy(mat('photo', (0.82, 0.8, 0.74), 0.4, coat=0.3), 6.0, 0.05); M_MANILA = noisy(mat('manila', (0.78, 0.66, 0.42), 0.8), 10.0, 0.08)
M_TYPE = mat('typeink', (0.03, 0.03, 0.03), 0.6); M_NOTE = mat('note', (0.95, 0.85, 0.35), 0.8); M_BRASS = mat('brassr', (0.7, 0.5, 0.2), 0.3, 1.0)
M_GREENG = mat('greeng', (0.02, 0.3, 0.12), 0.1, trans=0.6, coat=1.0, emit=(0.3, 1.0, 0.5), estr=0.6)
M_BEAM = emis_mix('beam', (0.8, 0.88, 1.0), 0.06, 'fade'); M_TVG = emis('tvglow', (0.6, 0.75, 0.9), 1.6)
M_SNOW = noisy(mat('snow', (0.85, 0.88, 0.92), 0.6, sheen=0.4), 60.0, 0.05)
def mono(): return '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def typed(name, body, size, loc, rot, m, parent, align='CENTER'):
    o = text3d(name, body, size, loc, rot, m, parent, extrude=0.0006, align=align)
    try: o.data.font = bpy.data.fonts.load(mono())
    except Exception: pass
    return o
RM = []                                                 # every room object (hidden while we are out in the nature film)

# ---- shell: floor, ceiling, walls; the front wall is built round the screen opening
box('r_floor', (RW, RD, 0.1), (0, RD / 2, -0.05), M_RFLOOR, parent=ROOM); box('r_ceil', (RW, RD, 0.1), (0, RD / 2, RH + 0.05), M_RWALL, parent=ROOM)
box('r_back', (RW, 0.12, RH), (0, RD + 0.06, RH / 2), M_RWALL, parent=ROOM)
for sx in (-1, 1): box(f'r_side{sx}', (0.12, RD, RH), (sx * (RW / 2 + 0.06), RD / 2, RH / 2), M_RWALL, parent=ROOM)
fw = (RW - SCR_W) / 2
for sx in (-1, 1): box(f'r_front{sx}', (fw, 0.12, RH), (sx * (SCR_W / 2 + fw / 2), -0.06, RH / 2), M_RWALL, parent=ROOM)
box('r_frontb', (SCR_W, 0.12, SCR_Z), (0, -0.06, SCR_Z / 2), M_RWALL, parent=ROOM)
box('r_frontt', (SCR_W, 0.12, RH - SCR_Z - SCR_H), (0, -0.06, SCR_Z + SCR_H + (RH - SCR_Z - SCR_H) / 2), M_RWALL, parent=ROOM)
for sx in (-1, 1): box(f'r_bord{sx}', (0.14, 0.02, SCR_H + 0.28), (sx * (SCR_W / 2 + 0.07), 0.01, SCR_Z + SCR_H / 2), M_VELV, parent=ROOM)
for sz in (0, 1): box(f'r_bordh{sz}', (SCR_W + 0.28, 0.02, 0.14), (0, 0.01, SCR_Z - 0.07 + sz * (SCR_H + 0.14)), M_VELV, parent=ROOM)
for sx in (-1, 1): box(f'r_frm{sx}', (0.035, 0.05, SCR_H + 0.07), (sx * (SCR_W / 2 + 0.017), 0.015, SCR_Z + SCR_H / 2), M_GILT, parent=ROOM)
for sz in (0, 1): box(f'r_frmh{sz}', (SCR_W + 0.07, 0.05, 0.035), (0, 0.015, SCR_Z - 0.017 + sz * (SCR_H + 0.034)), M_GILT, parent=ROOM)
box('r_skirt', (RW, 0.04, 0.12), (0, RD - 0.02, 0.06), M_WOODDK, parent=ROOM)
# the film look on the screen: a faint flickering haze with grain and scratches over the opening (seen only from inside)
M_FILMV = bpy.data.materials.new('filmveil'); M_FILMV.use_nodes = True; M_FILMV.blend_method = 'BLEND'; _nt = M_FILMV.node_tree; _nt.nodes.remove(_nt.nodes['Principled BSDF'])
_e = _nt.nodes.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (1.0, 0.95, 0.85, 1); FILMV_STR = _e.inputs['Strength']; FILMV_STR.default_value = 0.35
_tr = _nt.nodes.new('ShaderNodeBsdfTransparent'); _mx = _nt.nodes.new('ShaderNodeMixShader'); FILMV_MAP = _nt.nodes.new('ShaderNodeMapping'); _nt.links.new(coord(_nt, 'Object'), FILMV_MAP.inputs['Vector'])
_gr = tnoise(_nt, FILMV_MAP.outputs['Vector'], 420.0, 2.0)
_sc = _nt.nodes.new('ShaderNodeMapping'); _sc.inputs['Scale'].default_value = (60.0, 1.0, 0.4); _nt.links.new(FILMV_MAP.outputs['Vector'], _sc.inputs['Vector'])
_scr = ramp_v(_nt, tnoise(_nt, _sc.outputs['Vector'], 1.0, 1.0), 0.72, 0.76)
_vig = coord(_nt, 'Generated'); _sx = sepz(_nt, _vig)
_v = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', _sx.outputs['X'], math_(_nt, 'SUBTRACT', 1.0, _sx.outputs['X'])), 4.0), math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', _sx.outputs['Z'], math_(_nt, 'SUBTRACT', 1.0, _sx.outputs['Z'])), 4.0))
_fac = math_(_nt, 'ADD', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _gr, 0.1), math_(_nt, 'MULTIPLY', _scr, 0.25)), math_(_nt, 'MULTIPLY', math_(_nt, 'SUBTRACT', 1.0, ramp_v(_nt, _v, 0.0, 0.55)), 0.55))
FILMV_FAC = _nt.nodes.new('ShaderNodeMath'); FILMV_FAC.operation = 'MULTIPLY'; _nt.links.new(_fac, FILMV_FAC.inputs[0]); FILMV_FAC.inputs[1].default_value = 1.0
_nt.links.new(FILMV_FAC.outputs[0], _mx.inputs['Fac']); _nt.links.new(_tr.outputs[0], _mx.inputs[1]); _nt.links.new(_e.outputs[0], _mx.inputs[2])
_nt.links.new(_mx.outputs[0], _nt.nodes['Material Output'].inputs['Surface'])
M_SUNSTOP = bpy.data.materials.new('sunstop'); M_SUNSTOP.use_nodes = True; _sn = M_SUNSTOP.node_tree; _sn.nodes.remove(_sn.nodes['Principled BSDF'])
_lp = _sn.nodes.new('ShaderNodeLightPath'); _st = _sn.nodes.new('ShaderNodeBsdfTransparent'); _sd = _sn.nodes.new('ShaderNodeBsdfDiffuse'); _sd.inputs['Color'].default_value = (0, 0, 0, 1)
_sm = _sn.nodes.new('ShaderNodeMixShader'); _sn.links.new(math_(_sn, 'SUBTRACT', 1.0, _lp.outputs['Is Camera Ray']), _sm.inputs['Fac']); _sn.links.new(_st.outputs[0], _sm.inputs[1]); _sn.links.new(_sd.outputs[0], _sm.inputs[2])
_sn.links.new(_sm.outputs[0], _sn.nodes['Material Output'].inputs['Surface'])
SUNSTOP = box('r_sunstop', (SCR_W + 0.02, 0.002, SCR_H + 0.02), (0, -0.03, SCR_Z + SCR_H / 2), M_SUNSTOP, parent=ROOM)   # the camera sees through it; no light (sun, sky bounce) comes in through it
FILMV = box('r_veil', (SCR_W, 0.002, SCR_H), (0, 0.004, SCR_Z + SCR_H / 2), M_FILMV, parent=ROOM)

# ---- the projector on a cart, its beam to the screen
PJ = empty('projector', ROOM, loc=(0.0, 4.6, 0.0))
table('pjc', PJ, 0, 0, 0.6, 0.45, 0.95, m_top=M_IRON)
box('pj_b', (0.24, 0.42, 0.26), (0, 0, 1.1), M_CAMB, bv=0.03, parent=PJ)
prim('cylinder', 'pj_l', M_CHROME, PJ, loc=(0, -0.28, 1.1), rot=(R(90), 0, 0), vertices=24, radius=0.05, depth=0.16)
prim('cylinder', 'pj_lg', M_LENS, PJ, loc=(0, -0.361, 1.1), rot=(R(90), 0, 0), vertices=24, radius=0.042, depth=0.004)
PJREELS = []
for k, (y_, z_) in enumerate(((-0.14, 1.48), (0.2, 1.42))):
    tube(f'pj_arm{k}', [(0, y_ * 0.5, 1.22), (0, y_, z_)], 0.012, M_CAMB, PJ, seg=6)
    pv = empty(f'pj_rp{k}', PJ, loc=(0.03, y_, z_)); pv.rotation_euler = (0, R(90), 0)
    prim('cylinder', f'pj_rl{k}', M_CHROME, pv, vertices=40, radius=0.17, depth=0.012)
    prim('cylinder', f'pj_rf{k}', M_FILM, pv, loc=(0, 0, 0.0), vertices=40, radius=0.12 - 0.05 * k, depth=0.016)
    for j in range(3): box(f'pj_sp{k}{j}', (0.3, 0.02, 0.018), (0, 0, 0), M_CHROME, rot=(0, 0, j * 1.047), parent=pv)
    PJREELS.append(pv)
_bv = []; _bf = []; _a = RL(0, 4.24, 1.1) - RO
for (x_, z_) in ((-SCR_W / 2, SCR_Z), (SCR_W / 2, SCR_Z), (SCR_W / 2, SCR_Z + SCR_H), (-SCR_W / 2, SCR_Z + SCR_H)): _bv.append((x_ * 0.98, 0.03, z_ + 0.02 * (1 if z_ < 1 else -1)))
_bv.append(tuple(_a)); _bf = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
BEAM = mesh('pj_beam', _bv, _bf, M_BEAM, ROOM, smooth_=False); BEAM['fade'] = 0.06
PJL = light_at('pj_light', 'SPOT', RL(0, 4.3, 1.1), RL(0, 0, SCR_Z + SCR_H / 2), 30, (0.85, 0.9, 1.0), 0.03); PJL.data.spot_size = R(38); PJL.data.spot_blend = 0.15

# ---- the cork evidence board on the left wall: film stills, a map, notes, red string between red pins
BD = empty('board', ROOM, loc=(-RW / 2 + 0.02, 3.3, 1.65)); BD.rotation_euler = (0, 0, R(-90))      # its front faces +x (into the room); local x runs toward the screen... flipped below
BD.rotation_euler = (0, 0, R(90))
box('bd_cork', (3.2, 0.03, 1.5), (0, 0.0, 0), M_CORK, parent=BD); box('bd_fr', (3.3, 0.02, 1.6), (0, 0.016, 0), M_WOODDK, bv=0.006, parent=BD)
def pin_card(name, x, z, w, h, m, rot=0.0, parent=None):
    c_ = empty(name, parent or BD, loc=(x, -0.02, z)); c_.rotation_euler = (0, R(rot), 0)
    box(name + '_p', (w, 0.004, h), (0, 0, 0), m, parent=c_)
    prim('uv_sphere', name + '_pin', M_PINR, c_, loc=(0, -0.01, h / 2 - 0.03), segments=10, ring_count=6, radius=0.012); return c_
def still(name, x, z, kind, rot=0.0):
    """a film still pinned up: a small painted scene on a white-bordered photo"""
    c_ = pin_card(name, x, z, 0.34, 0.26, M_PHOTO, rot); s_ = empty(name + '_s', c_, loc=(0, -0.003, 0.0))
    box(name + '_sky', (0.3, 0.002, 0.2), (0, 0, 0.0), mat(name + 'skm', (0.55, 0.6, 0.62), 0.8), parent=s_)
    if kind == 'cliff':
        slab_xz(name + '_cl', [(-0.15, -0.1), (0.02, -0.1), (0.0, 0.02), (-0.15, 0.03)], -0.004, 0.001, mat(name + 'clm', (0.12, 0.11, 0.1), 0.8), s_)
        for j in range(6): prim('uv_sphere', f'{name}_d{j}', M_TYPE, s_, loc=(-0.1 + 0.022 * j + (0.02 if j > 3 else 0), -0.005, 0.035 - (0.03 * (j - 3) if j > 3 else 0)), segments=6, ring_count=4, radius=0.007)
    elif kind == 'camera':
        box(name + '_cb', (0.07, 0.002, 0.05), (0.0, -0.004, 0.0), M_TYPE, parent=s_)
        for sx in (-1, 1): prim('cylinder', f'{name}_cr{sx}', M_TYPE, s_, loc=(0.02 * sx, -0.004, 0.045), rot=(R(90), 0, 0), vertices=16, radius=0.022, depth=0.002)
        for sx in (-1, 0, 1): box(f'{name}_tl{sx}', (0.004, 0.002, 0.08), (0.02 * sx, -0.004, -0.06), M_TYPE, rot=(0, R(15 * sx), 0), parent=s_)
    elif kind == 'lemming':
        prim('uv_sphere', name + '_lb', mat(name + 'lbm', (0.35, 0.2, 0.08), 0.8), s_, loc=(0, -0.004, -0.02), segments=16, ring_count=8, radius=1.0, scale=(0.08, 0.002, 0.05))
    return c_
STILLS = [still('st_a', -1.25, 0.38, 'cliff', -3), still('st_b', -0.82, 0.42, 'lemming', 4), still('st_c', -1.2, -0.12, 'camera', 2)]
# the map: lemming country up north (green), Alberta far to the south-west (red); a crate that slides down a dotted path
MP = pin_card('map', 0.55, 0.05, 1.5, 1.05, M_PARCH)
_mp = empty('map_s', MP, loc=(0, -0.004, 0))
slab_xz('map_land', [(-0.68, -0.48), (0.68, -0.48), (0.7, 0.12), (0.45, 0.2), (0.2, 0.15), (-0.05, 0.24), (-0.4, 0.18), (-0.7, 0.1)], -0.002, 0.001, mat('mapland', (0.72, 0.6, 0.4), 0.85), _mp)
M_RANGE = mat('range', (0.2, 0.45, 0.2), 0.8, alpha=0.75); M_RANGE.blend_method = 'BLEND'
RANGE = slab_xz('map_range', [(-0.7, 0.1), (-0.4, 0.18), (-0.05, 0.24), (0.2, 0.15), (0.45, 0.2), (0.7, 0.12), (0.69, 0.42), (-0.7, 0.44)], -0.003, 0.001, M_RANGE, _mp)
typed('map_t1', 'LEMMING COUNTRY', 0.06, (0.0, -0.006, 0.32), (R(90), 0, 0), M_TYPE, _mp)
ALB = empty('map_alb', _mp, loc=(-0.42, -0.006, -0.28))
slab_xz('map_albs', [(-0.1, -0.12), (0.1, -0.12), (0.1, 0.1), (-0.06, 0.12)], -0.002, 0.002, mat('albm', (0.75, 0.08, 0.06), 0.6), ALB)
ALBT = typed('map_t2', 'ALBERTA', 0.055, (0.0, -0.006, -0.2), (R(90), 0, 0), M_STAMP, ALB)
ALBPIN = prim('uv_sphere', 'map_pin', M_PINR, ALB, loc=(0, -0.015, 0.0), segments=12, ring_count=8, radius=0.02)
DOTS = [prim('uv_sphere', f'map_dot{j}', M_STAMP, _mp, loc=(lerp(0.15, -0.38, j / 9), -0.006, lerp(0.3, -0.22, j / 9) + 0.06 * math.sin(j * 0.6)), segments=8, ring_count=4, radius=0.012) for j in range(10)]
CRATE = empty('map_crate', _mp, loc=(0.15, -0.02, 0.3)); box('crate_b', (0.1, 0.03, 0.07), (0, 0, 0), M_WOOD, bv=0.004, parent=CRATE)
typed('crate_t', 'LIVE', 0.025, (0, -0.017, 0), (R(90), 0, 0), M_TYPE, CRATE)
NOTE1 = pin_card('note1', -0.42, -0.58, 0.42, 0.2, M_NOTE, 3, parent=_mp); typed('note1t', 'NO WILD\nLEMMINGS', 0.04, (0, -0.004, -0.01), (R(90), 0, 0), M_TYPE, NOTE1)
NOTE2 = pin_card('note2', -0.95, -0.55, 0.36, 0.2, M_NOTE, -4); typed('note2t', 'WHO\nFILMED\nTHIS?', 0.036, (0, -0.004, -0.01), (R(90), 0, 0), M_TYPE, NOTE2)
def red_string(name, p0, p1, sag=0.06, parent=None):
    p0, p1 = Vector(p0), Vector(p1); pts = [p0.lerp(p1, u / 10) - Vector((0, 0, sag * math.sin(math.pi * u / 10))) for u in range(11)]
    return tube(name, [tuple(p) for p in pts], 0.003, M_STRING, parent or BD, seg=5)
STRINGS = [red_string('rs0', (-1.25, -0.035, 0.38 + 0.1), (-0.82, -0.035, 0.42 + 0.1)), red_string('rs1', (-0.82, -0.035, 0.52), (-1.2, -0.035, -0.02), 0.03),
           red_string('rs2', (-1.2, -0.035, -0.02), (0.13, -0.035, -0.23), 0.05)]
for o in STRINGS: hide(o)
typed('bd_head', 'CASE: THE LEMMING MYTH', 0.08, (0.0, -0.02, 0.66), (R(90), 0, 0), M_TYPE, BD)

# ---- the desk on the right wall: a banker's lamp, the case file, a film can, a typewriter, the stamp
DK = empty('desk', ROOM, loc=(RW / 2 - 0.55, 2.4, 0)); DK.rotation_euler = (0, 0, R(-90))      # its front (-y local) faces -x, into the room
DKZ = table('dk', DK, 0, 0, 1.6, 0.8, 0.78, m_top=M_WOOD)
LAMP = empty('lamp', DK, loc=(0.55, 0.2, DKZ))
prim('cylinder', 'lamp_b', M_BRASS, LAMP, loc=(0, 0, 0.015), vertices=24, radius=0.08, depth=0.03); tube('lamp_p', [(0, 0, 0.02), (0, 0, 0.32)], 0.01, M_BRASS, LAMP, seg=8)
sh_ = prim('cylinder', 'lamp_s', M_GREENG, LAMP, loc=(0, -0.04, 0.36), rot=(R(90), 0, 0), vertices=24, radius=0.075, depth=0.36); sh_.scale = (1.0, 0.55, 1.0)
LAMPL = light_at('lamp_l', 'SPOT', (0, 0, 0), (0, 0, -1), 60, (1.0, 0.78, 0.5), 0.05); LAMPL.data.spot_size = R(95); LAMPL.data.spot_blend = 0.8
FILE = empty('file', DK, loc=(-0.05, -0.05, DKZ + 0.005)); FILE.rotation_euler = (0, 0, R(-6))
box('file_b', (0.48, 0.33, 0.006), (0, 0, 0.003), M_MANILA, parent=FILE)
FCOV = empty('file_cv', FILE, loc=(-0.24, 0, 0.007))
box('file_c', (0.48, 0.33, 0.004), (0.24, 0, 0.002), M_MANILA, parent=FCOV)
box('file_tab', (0.14, 0.04, 0.004), (0.34, 0.18, 0.002), M_MANILA, parent=FCOV)
typed('file_t1', 'WHITE WILDERNESS', 0.04, (0.24, 0.02, 0.0045), (0, 0, 0), M_TYPE, FCOV); typed('file_t2', 'DISNEY  -  1958', 0.03, (0.24, -0.05, 0.0045), (0, 0, 0), M_TYPE, FCOV)
typed('file_t3', 'CASE FILE', 0.022, (0.34, 0.18, 0.0045), (0, 0, 0), M_TYPE, FCOV)
_pg = empty('file_pg', FILE, loc=(0, 0, 0.007))
box('file_pp', (0.42, 0.29, 0.002), (0, 0, 0.0), M_PAPER, parent=_pg)
typed('file_p1', 'TRUE-LIFE ADVENTURE\nWON: BEST DOCUMENTARY\n\nLEMMING SCENE:\nFILMED IN ALBERTA', 0.018, (-0.18, 0.08, 0.0012), (0, 0, 0), M_TYPE, _pg, align='LEFT')
EXPOSED = stamp_text('stamp_ex', 'EXPOSED', 0.1, (0.0, -0.04, 0.004), (0, 0, R(-14)), M_STAMP, _pg)
CAN = empty('filmcan', DK, loc=(-0.55, 0.12, DKZ))
lathe('can_b', [(0.0, 0.0), (0.17, 0.0), (0.17, 0.035), (0.0, 0.035)], 48, M_REEL, CAN)
lathe('can_l', [(0.0, 0.035), (0.175, 0.035), (0.175, 0.05), (0.0, 0.05)], 48, M_REEL, CAN)
box('can_lab', (0.2, 0.06, 0.002), (0, 0, 0.051), M_PAPER, parent=CAN); typed('can_t', 'WHITE WILDERNESS\n1958', 0.018, (0, 0, 0.0525), (0, 0, 0), M_TYPE, CAN)
TW = empty('typewriter', DK, loc=(0.2, 0.15, DKZ)); TW.rotation_euler = (0, 0, R(8))
box('tw_b', (0.34, 0.26, 0.09), (0, 0, 0.045), M_CAMB, bv=0.02, parent=TW); box('tw_k', (0.3, 0.12, 0.04), (0, -0.08, 0.08), M_CAMB, bv=0.01, rot=(R(-15), 0, 0), parent=TW)
TWP = empty('tw_carr', TW, loc=(0, 0.08, 0.13)); prim('cylinder', 'tw_pl', M_BLACK, TWP, rot=(0, R(90), 0), vertices=24, radius=0.03, depth=0.42)
box('tw_pp', (0.22, 0.004, 0.16), (0, 0.01, 0.1), M_PAPER, rot=(R(-12), 0, 0), parent=TWP)
TWTXT = typed('tw_txt', '', 0.014, (-0.1, 0.004, 0.1), (R(78), 0, 0), M_TYPE, TWP, align='LEFT')
for j in range(24):
    r_, c_ = divmod(j, 8); prim('cylinder', f'tw_key{j}', M_CHROME, TW, loc=(-0.12 + 0.034 * c_ + 0.01 * r_, -0.1 + 0.035 * r_, 0.1 + 0.01 * r_), vertices=10, radius=0.011, depth=0.01)
MUG = lathe('mug', [(0.0, 0.0), (0.04, 0.0), (0.042, 0.1), (0.036, 0.1), (0.034, 0.008), (0.0, 0.008)], 24, mat('mugm', (0.7, 0.68, 0.62), 0.3, coat=0.5), DK, loc=(-0.3, -0.25, DKZ))
# ---- the old TV on a stand by the desk: static, then a reporter at a desk and 1982
TV = empty('tv', ROOM, loc=(RW / 2 - 0.5, 4.3, 0.0)); TV.rotation_euler = (0, 0, R(-66))
table('tvst', TV, 0, 0, 0.6, 0.45, 0.7, m_top=M_WOODDK)
box('tv_b', (0.6, 0.45, 0.48), (0, 0.02, 0.95), M_WOODDK, bv=0.02, parent=TV)
TVS = box('tv_s', (0.42, 0.01, 0.32), (-0.04, -0.205, 0.97), M_TVG, bv=0.01, parent=TV)
for k in range(2): prim('cylinder', f'tv_k{k}', M_CHROME, TV, loc=(0.23, -0.21, 1.05 - 0.1 * k), rot=(R(90), 0, 0), vertices=12, radius=0.02, depth=0.02)
for sx in (-1, 1): tube(f'tv_ant{sx}', [(0, 0.05, 1.19), (0.2 * sx, 0.1, 1.45)], 0.004, M_CHROME, TV, seg=5)
TVSET = empty('tv_set', TV, loc=(-0.04, -0.215, 0.97))                # what the TV shows: a reporter at a newsroom desk, "1982"
box('tv_bg', (0.4, 0.002, 0.3), (0, 0, 0), mat('tvbg', (0.08, 0.12, 0.18), 0.8, emit=(0.15, 0.25, 0.4), estr=0.8), parent=TVSET)
M_SIL = mat('tvsil', (0.01, 0.012, 0.02), 0.8)
prim('cylinder', 'tv_head', M_SIL, TVSET, loc=(0.06, -0.004, 0.02), rot=(R(90), 0, 0), vertices=32, radius=0.045, depth=0.002)
slab_xz('tv_body', [(-0.03, -0.15), (0.15, -0.15), (0.14, -0.06), (0.1, -0.035), (0.02, -0.035), (-0.02, -0.06)], -0.005, 0.001, M_SIL, TVSET)
tube('tv_mic', [(-0.035, -0.006, -0.1), (-0.005, -0.006, -0.02)], 0.005, M_SIL, TVSET, seg=6); prim('uv_sphere', 'tv_mich', M_SIL, TVSET, loc=(-0.003, -0.006, -0.012), segments=10, ring_count=6, radius=0.014)
typed('tv_rpt', 'SPECIAL REPORT', 0.024, (-0.06, -0.007, 0.12), (R(90), 0, 0), mat('tvrm', (1, 1, 1), 0.5, emit=(0.9, 0.95, 1.0), estr=2.0), TVSET)
TV82 = typed('tv_82', '1982', 0.06, (-0.1, -0.007, 0.06), (R(90), 0, 0), mat('tv82m', (1, 1, 1), 0.5, emit=(1.0, 0.9, 0.5), estr=3.0), TVSET)
TVST = box('tv_static', (0.41, 0.002, 0.31), (-0.04, -0.217, 0.97), M_FILMV, parent=TV)
TVL = light_at('tv_l', 'AREA', (0, 0, 0), (0, 0, -1), 0.0, (0.6, 0.75, 1.0), 0.4)

# ---- the reconstruction table: a receipt, a snowy turntable with lemmings, a riverbank model with a crew man and a broom
RT = empty('recon', ROOM, loc=(1.15, 5.6, 0))
RTZ = table('rt', RT, 0, 0, 1.9, 0.9, 0.85, m_top=M_WOODDK)
REC = empty('receipt', RT, loc=(-0.72, 0.05, RTZ + 0.002)); REC.rotation_euler = (0, 0, R(12))
box('rec_p', (0.16, 0.3, 0.002), (0, 0, 0.001), M_PAPER, parent=REC)
typed('rec_t', 'GENERAL STORE\n\nLEMMINGS  x 1 LOT\nPAID', 0.014, (-0.065, 0.1, 0.003), (0, 0, 0), M_TYPE, REC, align='LEFT'); hide(REC)
TT = empty('turntable', RT, loc=(-0.25, 0.0, RTZ))
prim('cylinder', 'tt_base', M_CAMB, TT, loc=(0, 0, 0.03), vertices=48, radius=0.32, depth=0.06)
TTP = empty('tt_plat', TT, loc=(0, 0, 0.065))
prim('cylinder', 'tt_disc', M_SNOW, TTP, loc=(0, 0, 0.0), vertices=64, radius=0.3, depth=0.012)
for j in range(10):
    a_ = 2 * math.pi * j / 10; prim('uv_sphere', f'tt_sn{j}', M_SNOW, TTP, loc=(0.2 * math.cos(a_), 0.2 * math.sin(a_), 0.006), segments=10, ring_count=6, radius=1.0, scale=(0.05, 0.04, 0.012))
TTL = []                                                 # lemmings riding the turntable, running against the spin
for j in range(5):
    a_ = 2 * math.pi * j / 5; e_ = lem_inst(f'tt_lem{j}', TTP, 'run0', 0.85); e_.location = (0.19 * math.cos(a_), 0.19 * math.sin(a_), 0.006); e_.rotation_euler = (0, 0, a_ - math.pi / 2)
    TTL.append(e_)
box('tt_lab', (0.26, 0.002, 0.06), (0, -0.33, 0.04), M_PAPER, parent=TT); typed('tt_labt', 'EXHIBIT A', 0.022, (0, -0.332, 0.04), (R(90), 0, 0), M_TYPE, TT)
RB = empty('riverbank', RT, loc=(0.55, 0.0, RTZ))           # the riverbank model: a bank, a drop, a strip of water
slab_xz('rb_bank', [(-0.32, 0.0), (0.06, 0.0), (0.1, 0.22), (0.02, 0.26), (-0.32, 0.26)], -0.25, 0.5, M_SOIL, RB)
box('rb_top', (0.36, 0.5, 0.012), (-0.14, 0.0, 0.262), M_GRASS, parent=RB)
box('rb_water', (0.24, 0.5, 0.04), (0.2, 0.0, 0.02), M_RIVER, parent=RB)
CREW = figure('rb_crew', 'robber', M_COAT[2], (-0.25, 0.05, 0.268), 1.5, parent=RB, rz=R(90))
BROOM = empty('rb_broom', CREW, loc=(0.0, -0.025, 0.075))
tube('br_h', [(0, 0, 0.02), (0.0, -0.09, -0.07)], 0.0016, M_WOOD, BROOM, seg=5)
for j in range(9): tube(f'br_b{j}', [(0.0 + 0.004 * (j - 4), -0.088, -0.068), (0.007 * (j - 4), -0.1, -0.075)], 0.0012, M_ROPE, BROOM, seg=4)
RBL = []
for j in range(6): e_ = lem_inst(f'rb_lem{j}', RB, 'run1', 0.45); RBL.append(e_)
box('rb_lab', (0.26, 0.002, 0.06), (0.0, -0.33, 0.04), M_PAPER, parent=RB); typed('rb_labt', 'EXHIBIT B', 0.022, (0, -0.332, 0.04), (R(90), 0, 0), M_TYPE, RB)
# ---- room light: a dim cold bulb and the light the screen throws back into the room
RBULB = light_at('r_bulb', 'POINT', RL(-0.4, 3.0, 2.9), RL(-0.4, 3.0, 0.0), 7, (0.7, 0.8, 1.0), 0.15)
RSPILL = light_at('r_spill', 'AREA', RL(0, 0.35, SCR_Z + SCR_H / 2), RL(0, 3.0, 1.0), 14, (0.9, 0.85, 0.75), 1.5)
RFILL = light_at('r_fill', 'AREA', RL(0.0, 2.3, 3.0), RL(0.0, 2.3, 0.0), 200, (0.62, 0.72, 0.95), 4.5)   # a dim cold fill so a whip between stations never goes fully black
bpy.context.view_layer.update()
def aim(lt, p, q): lt.location = p; lt.rotation_mode = 'QUATERNION'; lt.rotation_quaternion = (q - p).to_track_quat('-Z', 'Y')
aim(LAMPL, DK.matrix_world @ Vector((0.55, 0.12, DKZ + 0.32)), DK.matrix_world @ Vector((-0.1, -0.05, DKZ)))
aim(TVL, TV.matrix_world @ Vector((-0.04, -0.4, 0.97)), TV.matrix_world @ Vector((-0.04, -1.5, 0.9)))
for o in [ROOM] + list(ROOM.children_recursive): RM.append(o)
for o in S.objects:
    if o.type == 'LIGHT':
        try: o.visible_camera = False
        except Exception: pass
RM += [PJL, LAMPL, TVL, RBULB, RSPILL, RFILL]
# ================================================================ the actors outdoors: the lone lemming at the edge (frame one and the last frame), the old film camera
# behind it, a stream of lemmings pouring off the cliff (the myth), lemmings popping out of burrows and spreading out (the truth), one swimming the river
if not LEMPOSE: lemming_collections()
HERO_P = Vector((edge(0.0) - 0.12, 0.0, 0.0)); HERO_P.z = hgt(HERO_P.x, HERO_P.y)
HERO = lem_inst('hero', None, 'sit'); HERO.location = HERO_P; HERO.rotation_euler = (0, 0, R(-24))       # looking out to sea, a little toward the camera
NATURE.append(HERO)
_tp = Vector((-3.3, 1.8)); FCAM = film_camera('fcam', None, (_tp.x, _tp.y, hgt(_tp.x, _tp.y) - 0.02), rz=R(-22), leg=0.62, tilt=-8.0)
NATURE += [FCAM['root']] + list(FCAM['root'].children_recursive)

# ---- the stream: lemmings run along the worn trail and leap off the edge. Scene time st (seconds); lemming k starts running at ST_K[k]
N_STREAM = 92; rs_ = random.Random(21)
ST_K = [-0.6 + 0.088 * k + rs_.uniform(-0.03, 0.03) for k in range(N_STREAM)]
LANE = [rs_.uniform(-0.2, 0.2) for _ in range(N_STREAM)]; SPD = [rs_.uniform(2.3, 2.9) for _ in range(N_STREAM)]
X0K = [-5.6 - rs_.uniform(0, 0.6) for _ in range(N_STREAM)]; VXK = [rs_.uniform(1.2, 2.0) for _ in range(N_STREAM)]; VZK = [rs_.uniform(0.3, 0.9) for _ in range(N_STREAM)]
SPINK = [Vector((rs_.uniform(-8, 8), rs_.uniform(4, 12), rs_.uniform(-4, 4))) for _ in range(N_STREAM)]
def trail_y(x): return 0.62 + 0.3 * math.sin(x * 0.5)
STREAM = []
for k in range(N_STREAM):
    e_ = lem_inst(f'sl{k}', None, 'run0', rs_.uniform(0.9, 1.1)); STREAM.append(e_); NATURE.append(e_)
SPL = [(prim('cylinder', f'spl{k}', M_FOAM, None, loc=(0, 0, -60), vertices=24, radius=1.0, depth=0.02)) for k in range(N_STREAM)]
NATURE += SPL
G_ = 9.8


def stream_state(k, st):
    """where lemming k is at scene time st: ('wait'|'run'|'fall'|'gone', location, heading, extra)"""
    t0 = ST_K[k]
    if st < t0: return 'wait', None, 0.0, 0.0
    x = X0K[k] + SPD[k] * (st - t0); y = trail_y(x) + LANE[k] * (0.4 + 0.6 * smooth(-5.0, -1.0, x))
    xe = edge(y) - 0.02
    if x < xe:
        z = hgt(x, y) + 0.012 * abs(math.sin((st - t0) * 22 + k))
        hd = math.atan2(trail_y(x + 0.1) - trail_y(x), 0.1); return 'run', Vector((x, y, z)), hd, 0.0
    tl = (xe - X0K[k]) / SPD[k] + t0; dt = st - tl; ze = hgt(xe, y)
    p = Vector((xe + VXK[k] * dt, y + 0.15 * dt, ze + VZK[k] * dt - 0.5 * G_ * dt * dt))
    if p.z > 0.05: return 'fall', p, 0.0, dt
    return 'gone', Vector((p.x, p.y, 0.0)), 0.0, dt - (VZK[k] + math.sqrt(VZK[k] ** 2 + 2 * G_ * ze)) / G_


def stream_frame(st, freeze=False):
    for k, e_ in enumerate(STREAM):
        ph, p, hd, ex = stream_state(k, st)
        sp_ = SPL[k]
        if ph == 'wait': e_.location = (0, 0, -60); sp_.location = (0, 0, -60); continue
        if ph == 'run':
            e_.location = p; e_.rotation_euler = (0, 0, hd); e_.instance_collection = LEMPOSE['run%d' % (int(st * 14 + k) % 4)]; sp_.location = (0, 0, -60)
        elif ph == 'fall':
            e_.location = p; e_.rotation_euler = tuple(SPINK[k] * ex * 0.5); e_.instance_collection = LEMPOSE['run%d' % (int(st * 20 + k) % 4)]; sp_.location = (0, 0, -60)
        else:                                                       # in the water: a white splash ring spreads and fades; the lemming is gone under
            e_.location = (0, 0, -60)
            if ex < 0.9: sp_.location = p + Vector((0, 0, 0.3)); r_ = 0.15 + 1.2 * ex; sp_.scale = (r_, r_, max(1e-4, 1 - ex / 0.9))
            else: sp_.location = (0, 0, -60)


# ---- the meadow: burrow holes; lemmings pop out of them and spread out looking for food
M_HOLE2 = mat('burrow', (0.008, 0.006, 0.005), 0.95)
BURROWS = []; rm_ = random.Random(31)
for j in range(16):
    a_ = rm_.uniform(0, 2 * math.pi); r_ = rm_.uniform(0.2, 1.9); p = MEADOW + Vector((r_ * math.cos(a_), r_ * math.sin(a_)))
    z_ = hgt(p.x, p.y); o = prim('cylinder', f'burrow{j}', M_HOLE2, None, loc=(p.x, p.y, z_ + 0.004), vertices=20, radius=1.0, depth=0.01); o.scale = (0.045, 0.04, 1.0)
    lathe(f'burrowr{j}', [(0.045, -0.005), (0.075, 0.012), (0.1, -0.005)], 20, M_SOIL, None, loc=(p.x, p.y, z_)); BURROWS.append(p); NATURE += [o, bpy.data.objects[f'burrowr{j}']]
N_MEAD = 34; MEAD = []
for k in range(N_MEAD):
    b_ = BURROWS[k % len(BURROWS)]; a_ = rm_.uniform(0, 2 * math.pi)
    e_ = lem_inst(f'ml{k}', None, 'run0', rm_.uniform(0.9, 1.1)); NATURE.append(e_)
    MEAD.append(dict(o=e_, b=b_, a=a_, d=rm_.uniform(0.6, 2.2), t=k * 0.05 + rm_.uniform(0, 0.15), sp=rm_.uniform(0.7, 1.2), w=rm_.uniform(-0.6, 0.6)))


def meadow_frame(t, t_out):
    for k, m_ in enumerate(MEAD):
        e_ = m_['o']; u = t - t_out - m_['t']
        if u < 0: e_.location = (0, 0, -60); continue
        up_ = smooth(0.0, 0.3, u)                                                      # rises out of its hole
        run_ = max(0.0, u - 0.35) * m_['sp']; dist = min(m_['d'], run_); moving = run_ < m_['d']
        a_ = m_['a'] + m_['w'] * math.sin(dist * 1.3)
        p = m_['b'] + Vector((dist * math.cos(m_['a']), dist * math.sin(m_['a']))) + Vector((0.15 * math.sin(dist * 2 + k), 0))
        e_.location = (p.x, p.y, hgt(p.x, p.y) - 0.09 * (1 - up_) + (0.01 * abs(math.sin(u * 20 + k)) if moving else 0.0))
        e_.rotation_euler = (0, 0, a_); e_.instance_collection = LEMPOSE['run%d' % (int(u * 13 + k) % 4)] if moving else LEMPOSE['sit']


# ---- the swimmer: across the river in front of the river shot, head up, a V of ripples behind; climbs out on the far bank
SW_Y = -4.6
SWIM = lem_inst('swimmer', None, 'swim'); NATURE.append(SWIM)
M_RIPW = mat('ripw', (0.85, 0.9, 0.92), 0.15, alpha=0.6); M_RIPW.blend_method = 'BLEND'
RIPS = [lathe(f'rip{j}', [(0.9, 0.0), (1.0, 0.002), (1.1, 0.0)], 32, M_RIPW, None) for j in range(6)]; NATURE += RIPS
def swim_frame(t, t0, t1):
    xa = river_x(SW_Y) + RIVER_W / 2 + 0.15; xb = river_x(SW_Y) - RIVER_W / 2 - 0.1; wz = water_z(SW_Y)
    if t < t0 - 0.6:
        SWIM.location = (xa + 0.5, SW_Y, hgt(xa + 0.5, SW_Y)); SWIM.rotation_euler = (0, 0, math.pi); SWIM.instance_collection = LEMPOSE['sit']
        for o in RIPS: o.location = (0, 0, -60)
        return
    if t < t0:                                                                       # runs down the bank and slips in
        u = smooth(t0 - 0.6, t0, t); x = lerp(xa + 0.5, xa, u); SWIM.location = (x, SW_Y, lerp(hgt(xa + 0.5, SW_Y), wz - 0.03, u))
        SWIM.rotation_euler = (0, R(12) * u, math.pi); SWIM.instance_collection = LEMPOSE['run%d' % (int(t * 13) % 4)]
    elif t < t1:
        u = (t - t0) / (t1 - t0); x = lerp(xa, xb, u)
        SWIM.location = (x, SW_Y + 0.05 * math.sin(u * 6), wz - 0.032 + 0.004 * math.sin(t * 9)); SWIM.rotation_euler = (R(4) * math.sin(t * 9), R(-6), math.pi + 0.15 * math.sin(u * 6))
        SWIM.instance_collection = LEMPOSE['swim']
    else:                                                                            # out on the far bank: a shake and off
        u = t - t1; x = xb - 0.2 * smooth(0, 0.4, u) - 0.6 * max(0, u - 1.0); SWIM.location = (x, SW_Y, hgt(x, SW_Y) + 0.004)
        SWIM.rotation_euler = (R(25) * math.sin(u * 40) * math.exp(-u * 4) if u < 0.9 else 0.0, 0, math.pi)
        SWIM.instance_collection = LEMPOSE['sit'] if u < 1.0 else LEMPOSE['run%d' % (int(t * 13) % 4)]
    for j, o in enumerate(RIPS):                                                     # ripples left behind it, spreading
        tj = t0 + 0.35 * j + 0.35 * int(max(0.0, t - t0) / (0.35 * len(RIPS))) * len(RIPS); age = t - tj
        if age < 0 or age > 2.0 or tj > t1: o.location = (0, 0, -60); continue
        u = (tj - t0) / (t1 - t0); o.location = (lerp(xa, xb, u), SW_Y, wz + 0.003); r_ = 0.03 + 0.09 * age; o.scale = (r_, r_, 1.0)
        M_RIPW.diffuse_color = (1, 1, 1, 1)
# ================================================================ moving bits: event times (each pinned to its word; see events.py / events.json)
EV = json.load(open(os.path.join(HERE, 'events.json')))
globals().update({'T_' + k: v for k, v in EV.items()})
bpy.context.view_layer.update()
def wpos(o, off=(0, 0, 0)): return o.matrix_world @ Vector(off)
# ================================================================ animation and the one continuous camera move
EV = json.load(open(os.path.join(HERE, 'events.json')))
globals().update({'T_' + k: v for k, v in EV.items()})
bpy.context.view_layer.update()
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
def slam(t, t0):
    u = clamp((t - t0) / 0.12, 0, 1)
    if u <= 0: return (1e-4,) * 3
    d = t - t0 - 0.12; sq = 0.1 * math.exp(-d * 16) * math.cos(d * 40) if d > 0 else 0.0
    s = 2.4 - 1.4 * u * u; return (s * (1 + sq), s, s * (1 - sq))
def wrap_t(t): return t if t < TOTAL / 2 else t - TOTAL

# ---- scene time for the cliff: the cold open runs, REWINDS, runs again; it freezes on "not what actually happens"; at the end it runs into frame one
T_RW0, T_RW1, ST_RW = 2.5, 3.3, -0.4
T_FZ0 = 11.5; ST_FZ = ST_RW + (T_FZ0 - T_RW1)
def scene_t(t):
    if t <= T_RW0: return t
    if t < T_RW1: u = sm((t - T_RW0) / (T_RW1 - T_RW0)); return lerp(T_RW0, ST_RW, u)
    if t < T_FZ0: return ST_RW + (t - T_RW1)
    if t < 30.0: return ST_FZ
    return t - TOTAL
def rewinding(t): return T_RW0 < t < T_RW1

HZ = HERO_P.z; E0 = edge(0.0)
C0 = ((E0 + 0.36, -0.27, HZ + 0.085), (HERO_P.x + 0.01, 0.0, HZ + 0.06), 62)
def co_cam(st):
    """the cold-open camera, driven by scene time (so the rewind runs the camera backwards too)"""
    ks = [key(-1.0, *C0), key(0.0, *C0), key(0.6, (E0 + 0.33, -0.25, HZ + 0.08), (HERO_P.x + 0.01, 0.02, HZ + 0.06), 60),
          key(1.3, (E0 + 0.8, -0.5, HZ + 0.32), (E0 - 0.45, 0.55, HZ + 0.0), 30),                       # back and up: the horde pours past it and over
          key(2.5, (E0 + 0.95, 1.35, HZ + 0.45), (E0 + 0.7, 0.75, HZ - 3.2), 22)]                       # out over the drop, looking down the fall
    return interp(ks, st)
_bc = Vector((E0 + 0.7, 0.8, HZ - 1.4))                                          # the frozen fall, orbited
def orbit(a_, r_=1.9, h=0.6): return (_bc.x + r_ * math.cos(a_), _bc.y + r_ * math.sin(a_), _bc.z + h)
CW = Vector((RX0, -0.55, CAM_RIVER_Z)); CWT = Vector((river_x(SW_Y), SW_Y, water_z(SW_Y) + 0.06))
def BDW(x, z): return BD.matrix_world @ Vector((x, 0, z))
FILEW = FILE.matrix_world @ Vector((0, 0, 0)); TVW = TV.matrix_world @ Vector((-0.04, -0.2, 0.97)); RTW = RT.matrix_world @ Vector((0, 0, RTZ))
CK = [
    key(T_RW1, *C0),
    key(3.9, (E0 + 0.6, -0.45, HZ + 0.08), (HERO_P.x, 0.05, HZ + 0.04), 90),
    key(5.5, (13.5, -13.0, HZ + 2.8), (-1.5, 1.6, HZ - 2.6), 30),                               # out over the sea: the cliff, the stream, the sun
    key(6.7, (12.8, -12.2, HZ + 2.55), (-1.5, 1.6, HZ - 2.6), 30),
    key(7.7, (-3.3, -0.2, HZ + 0.5), (-1.9, 0.65, HZ + 0.02), 34),                               # beside the running stream
    key(9.4, (-1.4, -0.15, HZ + 0.48), (E0 - 0.1, 0.7, HZ - 0.05), 34),
    key(10.7, (E0 + 0.15, -0.55, HZ + 0.75), (E0 + 0.8, 0.8, HZ - 4.0), 26),                     # at the edge, looking down the plunge
    key(T_FZ0, (E0 + 0.25, -0.6, HZ + 0.6), (E0 + 0.8, 0.8, HZ - 3.0), 26),
]
for j in range(9): a_ = R(-110 + 70 * j / 8); CK.append(key(T_FZ0 + 0.25 + 1.45 * j / 8, orbit(a_), tuple(_bc), 30))      # bullet time round the frozen fall
CK += [
    key(13.65, (E0 + 2.2, -1.2, HZ + 1.3), (MEADOW.x, MEADOW.y, HZ + 0.2), 30),                     # rise up over the edge first (never through the cliff)
    key(14.2, (MEADOW.x + 1.5, MEADOW.y + 1.6, HZ + 1.1), (MEADOW.x, MEADOW.y, HZ - 0.1), 28),  # the meadow: they come out of their burrows and spread
    key(15.9, (MEADOW.x + 1.2, MEADOW.y + 1.3, HZ + 0.9), (MEADOW.x - 0.2, MEADOW.y - 0.2, HZ - 0.1), 30),
    key(16.9, (RX0 - 0.5, -2.2, CAM_RIVER_Z - 0.3), CWT, 60),                                   # the river: one swims across
    key(19.4, (RX0 - 0.1, -0.9, CAM_RIVER_Z - 0.05), CWT, 55),
    key(19.9, tuple(CW), tuple(CWT), 45),
    key(21.5, RL(0.12, 3.4, 1.45), RL(0.0, 0.0, SCR_Z + SCR_H / 2), 24),                         # pull back out of the "screen" into the evidence room
    key(22.0, RL(0.25, 3.2, 1.45), RL(0.0, 0.0, SCR_Z + SCR_H / 2), 24),
    key(22.6, RL(1.15, 1.45, 1.45), FILEW + Vector((0, 0, 0.02)), 30),                          # the desk: the case file, the film can
    key(24.7, RL(1.25, 1.55, 1.38), FILEW + Vector((0, 0, 0.02)), 32),
    key(25.5, RL(-1.25, 3.05, 1.62), BDW(0.55, 0.05), 28),                                       # the board: the map, Alberta, no wild lemmings
    key(27.6, RL(-1.45, 3.2, 1.6), BDW(0.45, -0.05), 30),
    key(28.4, RL(0.55, 4.0, 1.45), RTW + Vector((-0.45, 0, 0.05)), 32),                          # the reconstruction: bought, spun on a turntable
    key(30.2, RL(0.62, 4.15, 1.4), RTW + Vector((-0.3, 0, 0.05)), 34),
    key(30.7, RTW + Vector((0.62, -0.78, 0.62)), RTW + Vector((0.58, 0.0, 0.12)), 38),            # ... driven off a riverbank
    key(32.0, RTW + Vector((0.6, -0.7, 0.58)), RTW + Vector((0.58, 0.0, 0.12)), 40),
    key(32.85, RL(1.35, 1.55, 1.3), FILEW, 40),                                                   # EXPOSED on the file
    key(33.5, RL(1.38, 1.62, 1.28), FILEW, 40),
    key(34.2, RL(1.1, 3.2, 1.22), TVW, 42),                                                       # the TV: a Canadian reporter, 1982
    key(37.4, RL(1.25, 3.4, 1.18), TVW, 44),
    key(38.15, RL(0.0, 2.3, 1.35), RL(0.0, 0.0, 1.45), 28),                                       # back to the screen ...
    key(38.75, RL(0.0, -0.35, 1.35), RL(0.0, -4.0, 1.2), 28),                                     # ... and through it
    key(39.05, (-18.0, -3.2, HZ + 2.2), (-6.0, -2.0, HZ + 0.4), 30),                              # a swoop to the cliff
    key(39.4, (-10.0, -1.8, HZ + 2.8), (E0, 0.0, HZ - 0.5), 32),
    key(39.95, (E0 + 1.5, -0.95, HZ + 0.35), (HERO_P.x, 0.0, HZ + 0.04), 60),
    key(40.6, (E0 + 0.4, -0.3, HZ + 0.09), (HERO_P.x + 0.01, 0.0, HZ + 0.06), 60),
    key(TOTAL, *C0),                                                                               # frame one again
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t):
    if t < T_RW1: return co_cam(scene_t(t))
    return interp(CK, t)

T_ROOM_ON, T_ROOM_OFF = 20.1, 38.95
STATION = [light_at('st_board', 'SPOT', RL(-1.4, 2.4, 2.9), BDW(0.0, 0.0), 0.0, (1.0, 0.92, 0.8), 0.1), light_at('st_recon', 'SPOT', RL(0.9, 4.5, 2.9), RTW, 0.0, (1.0, 0.9, 0.78), 0.1)]
for lt in STATION: lt.data.spot_size = R(55); lt.data.spot_blend = 0.7; lt.visible_camera = False
RM += STATION
NIGHT_E = {lt.name: lt.data.energy for lt in RM if lt.type == 'LIGHT'}


def room_frame(t):
    on = T_ROOM_ON <= t <= T_ROOM_OFF
    for o in RM: o.hide_render = not on
    if not on: return
    for o in (TTL + RBL): o.hide_render = False
    STATION[0].data.energy = 260 * smooth(24.5, 25.0, t); STATION[1].data.energy = 300 * smooth(27.5, 28.0, t)
    for k, pv in enumerate(PJREELS): pv.rotation_euler = (0, R(90), t * (3.0 + k))
    FILMV_FAC.inputs[1].default_value = 0.85 + 0.15 * wob(t, 18.0, 2.0)
    FILMV_MAP.inputs['Location'].default_value = (h1(int(t * 24)) * 3, 0, h1(int(t * 24) + 7) * 3)
    BEAM['fade'] = 0.06 * (1.0 + 0.15 * wob(t, 20.0, 1.0))
    # desk: the case file opens; typing
    FCOV.rotation_euler = (0, -R(172) * smooth(T_DISNEY - 0.35, T_DISNEY + 0.15, t), 0)
    msg = 'WHITE WILDERNESS  1958'; n_ = int(clamp((t - 22.2) / 2.2, 0, 1) * len(msg)); TWTXT.data.body = msg[:n_]
    TWP.location = (-0.004 * n_, 0.08, 0.13)
    EXPOSED.scale = slam(t, T_EXPOSED - 0.05)
    # board: strings, Alberta, the crate comes down from lemming country, the note
    for j, o in enumerate(STRINGS): o.scale = (pop(t, T_CREW - 0.3 + 0.15 * j, 0.25, 0.1),) * 3
    ALB.scale = (pop(t, T_ALBERTA - 0.12, 0.3, 0.35),) * 3
    for j, o in enumerate(DOTS): o.scale = (pop(t, T_ALBERTA + 0.1 + 0.06 * j, 0.12, 0.3),) * 3
    u = smooth(T_ALBERTA + 0.15, T_NATURALLY + 0.2, t); CRATE.location = (lerp(0.15, -0.38, u), -0.02, lerp(0.3, -0.22, u) + 0.06 * math.sin(u * 5.4) + 0.012 * abs(math.sin(t * 14)) * (0 < u < 1))
    NOTE1.scale = (pop(t, T_WILD - 0.35, 0.25, 0.35),) * 3
    # reconstruction: the receipt; the turntable spins; the crew man shoves them off the bank into the water
    REC.scale = (pop(t, T_BOUGHT - 0.12, 0.25, 0.3),) * 3
    spin = max(0.0, t - T_SPINNING + 0.35); TTP.rotation_euler = (0, 0, 2.2 * spin * spin / (1 + 0.6 * spin))
    for j, e_ in enumerate(TTL): e_.instance_collection = LEMPOSE['run%d' % (int(t * 14 + j) % 4)]
    sw = smooth(T_DROVE - 0.2, T_DROVE + 0.25, t) * (1 - smooth(T_FOOTAGE, T_FOOTAGE + 0.4, t))
    CREW.location.x = -0.24 + 0.08 * smooth(T_DROVE - 0.3, T_RIVERBANK + 0.3, t); BROOM.rotation_euler = (R(35) * math.sin(t * 12) * sw, 0, 0)
    for j, e_ in enumerate(RBL):
        td = T_DROVE + 0.05 + 0.17 * j; u = t - td; y_ = -0.16 + 0.065 * j
        if u < 0: e_.location = (-0.13 + 0.015 * (j % 2), y_, 0.268); e_.rotation_euler = (0, 0, 0); continue
        x_ = -0.13 + 0.6 * u
        if x_ < 0.06: e_.location = (x_, y_, 0.268); e_.rotation_euler = (0, 0, 0); e_.instance_collection = LEMPOSE['run%d' % (int(t * 16 + j) % 4)]
        else:
            dt = (x_ - 0.06) / 0.6; z_ = 0.268 - 4.9 * dt * dt
            e_.location = (0.06 + 0.25 * dt, y_, max(0.03, z_)); e_.rotation_euler = (0, R(200) * min(dt, 0.3), 0)
            if z_ < 0.03: e_.location = (0.15 + 0.05 * j, y_, 0.035)
    # TV: static, then the reporter and 1982
    on_ = smooth(32.0, 32.3, t); TVL.data.energy = 25 * on_; TVS.hide_render = on_ < 0.5
    st_ = 1 - smooth(T_REPORTER - 0.45, T_REPORTER - 0.25, t); TVST.hide_render = st_ < 0.05
    TVSET.hide_render = False; TV82.scale = (pop(t, T_Y1982 - 0.1, 0.25, 0.35),) * 3


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); tw = wrap_t(t); st = scene_t(t)
    # ---- the cliff: the lone lemming breathes and sniffs (on the seam time, so the end runs into frame one), the stream runs on scene time
    HERO.rotation_euler = (0, 0, R(-24) + R(5) * math.sin(tw * 1.4) + R(2) * math.sin(tw * 5.3)); HERO.scale = (1.0, 1.0, 1.0 + 0.015 * math.sin(tw * 7.0))
    stream_frame(st)
    for k, pv in enumerate(FCAM['reels']): pv.rotation_euler = (R(90), 0, tw * 2.5)
    SEA.modifiers['ocean'].time = 20.0 + (st if t < 30 else tw)
    FOAM_MAP.inputs['Location'].default_value = (0.3 * math.sin(tw * 0.4), 0.15 * tw, 0)
    RIVER_MAP.inputs['Location'].default_value = (0.0, 1.1 * t, 0.0)
    # ---- the meadow and the river
    meadow_frame(t, T_EXPLODE - 0.25)
    swim_frame(t, 16.95, 19.35)
    room_frame(t)
    cp, ct, lens = camera(t)
    if rewinding(t): cp = cp + shake(t, 0.006, 2.0, 30.0)
    elif T_ROOM_ON + 0.8 < t < T_ROOM_OFF - 0.3: cp = cp + shake(t, 0.004, 1.0, 1.1)          # a little handheld in the expose
    if T_EXPOSED - 0.05 < t < T_EXPOSED + 0.6: cp = cp + shake(t, 0.01, 4.0, 13.0) * math.exp(-(t - T_EXPOSED) * 6.0)
    fs = 3.2 if lens > 80 else (5.6 if t < T_ROOM_ON else 4.0)
    if T_FZ0 < t < T_FZ0 + 1.8: fs = 2.8
    look(cp, ct, lens, fs)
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

