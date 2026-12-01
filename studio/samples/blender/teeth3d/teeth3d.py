
# George Washington's false teeth, as a museum walk: the teeth snap shut in a case; the wooden-teeth myth (MYTH); the teeth he lost; hippo ivory
# and human teeth; gold springs; the last tooth (1796); Madeira stains that look like wood grain; the twist - the teeth pushed his lips out,
# Gilbert Stuart painted it, and that face is on the one dollar bill. One shot.
#   python3 teeth3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props: false teeth, a tooth, figures, a hippo, a bust, a bottle, a wallet, small helpers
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

# ================================================================ props for the teeth story: false teeth with springs, a tooth, a hippo, a bust, a bottle, a wallet, a gift box, a jar
ARCH_W, ARCH_D, ARCH_A = 0.42, 0.5, 1.3                     # the horseshoe of a set of teeth (unit size: about 0.85 wide), front toward -y


def arch_at(u):
    """point and tangent angle on the arch, u in 0..1 (0 = the back on -x, 1 = the back on +x); the front middle is u = 0.5"""
    a_ = -ARCH_A + 2 * ARCH_A * u
    return Vector((ARCH_W * math.sin(a_), -ARCH_D * math.cos(a_), 0.0)), math.atan2(ARCH_D * math.sin(a_), ARCH_W * math.cos(a_))


def tooth_dims(u):
    """width (along the arch), depth, height of the tooth at u: thin tall front teeth, wide squat molars"""
    f = abs(u - 0.5) * 2                                    # 0 at the front, 1 at the back
    return lerp(0.07, 0.105, f), lerp(0.055, 0.1, f), lerp(0.115, 0.08, f)


def one_tooth(name, parent, loc, m, w, d, h, up=True, rz=0.0, roots=False):
    """a tooth: a rounded crown (and roots if asked); crown tip at loc, growing down from it (up=True: the upper teeth) or up"""
    rt = empty(name, parent, loc=loc); rt.rotation_euler = (0, 0, rz); sg = 1 if up else -1
    box(name + '_c', (w, d, h), (0, 0, sg * h / 2), m, bv=min(w, d) * 0.32, parent=rt)
    if roots:
        for sx in (-1, 1):
            prim('cone', f'{name}_r{sx}', m, rt, loc=(0.22 * w * sx, 0, sg * (h * 0.85 + h * 0.6)), rot=(0 if up else R(180), 0, 0),
                 vertices=10, radius1=w * 0.26, radius2=w * 0.06, depth=h * 1.2)
    return rt


def dentures(name, parent, loc, s=1.0, mt=None, mb=None, mlow=None, springs=True, n=14, rz=0.0):
    """a set of false teeth, about 0.85 wide at s = 1, front toward -y; closed, the biting line is z = 0.
    returns dict root, up (the upper set's hinge pivot; rotation x < 0 opens it), teeth_up, teeth_lo, springs [(pivot, lower point, upper point)]"""
    mt = mt or M_TOOTH; mb = mb or M_IVORY; mlow = mlow or mb
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    HY = 0.03; up = empty(name + '_up', rt, loc=(0, HY, 0))                 # the hinge, just behind the back teeth
    TU, TL = [], []
    path = [arch_at(k / 24)[0] for k in range(25)]
    for half, par, zb, mm in (('u', up, 1, mb), ('l', rt, -1, mlow)):
        off = Vector((0, -HY, 0)) if half == 'u' else Vector((0, 0, 0))
        tube(f'{name}_b{half}', [tuple(p_ + off + Vector((0, 0.012, zb * 0.15))) for p_ in path], lambda q_: 0.06, mm, par, seg=14)
        if half == 'u':                                                        # the palate plate
            inner = [arch_at(k / 24)[0] * 0.8 for k in range(25)]
            slab_xy(f'{name}_pl', [(p_.x, p_.y - HY + 0.02) for p_ in inner], 0.16, 0.035, mm, par)
        for k in range(n):
            u = (k + 0.5) / n; p_, ang = arch_at(u); w, d, h = tooth_dims(u)
            o = one_tooth(f'{name}_t{half}{k}', par, tuple(p_ + off + Vector((0, 0, 0.004 * zb))), mt, w * 0.92, d, h + 0.03, up=(half == 'u'), rz=ang)
            (TU if half == 'u' else TL).append(o)
    SP = []
    if springs:
        for sx in (-1, 1):
            p_ = arch_at(0.02 if sx < 0 else 0.98)[0]; x_ = p_.x * 1.12
            pl = Vector((x_, p_.y - 0.02, -0.16)); pu = Vector((x_, p_.y - 0.02, 0.16))
            pv = empty(f'{name}_sp{sx}', rt, loc=tuple(pl))
            hel = [(0.028 * math.cos(2 * math.pi * j / 10), 0.028 * math.sin(2 * math.pi * j / 10), j / 90) for j in range(91)]
            tube(f'{name}_spc{sx}', hel, 0.0075, M_GOLD, pv, seg=6)
            for z_ in (0.0, 1.0): prim('cylinder', f'{name}_spe{sx}{z_}', M_GOLD, pv, loc=(0, 0, z_), vertices=12, radius=0.03, depth=0.012)
            for z_, par in ((-0.16, rt), (0.16, up)):
                prim('cylinder', f'{name}_scr{sx}{z_}', M_BRASS, par, loc=(x_ + 0.012 * sx, p_.y - 0.02 - (HY if z_ > 0 else 0), z_), rot=(0, R(90), 0), vertices=12, radius=0.022, depth=0.05)
            SP.append((pv, pl, pu))
    D = dict(root=rt, up=up, teeth_up=TU, teeth_lo=TL, springs=SP, hy=HY); set_open(D, 0.0); return D


def set_open(D, ang):
    """open the upper set by ang (radians) about its hinge; stretch the springs between their two points"""
    D['up'].rotation_euler = (-ang, 0, 0)
    hy = Vector((0, D['hy'], 0)); rx = Matrix.Rotation(-ang, 3, 'X')
    for pv, pl, pu in D['springs']:
        q_ = hy + rx @ (pu - hy); v_ = q_ - pl
        pv.rotation_mode = 'QUATERNION'; pv.rotation_quaternion = v_.to_track_quat('Z', 'Y'); pv.scale = (1, 1, v_.length)


def hippo(name, parent, loc, s=1.0, rz=0.0):
    """a museum hippo figurine about 1 long at s = 1, along x (head toward -x), feet on z = 0"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz); m = M_HIPPO
    def sp(n_, p_, sc): return prim('uv_sphere', name + n_, m, rt, loc=p_, segments=28, ring_count=16, radius=1.0, scale=sc)
    sp('_bd', (0.05, 0, 0.36), (0.45, 0.27, 0.25))
    sp('_hd', (-0.42, 0, 0.42), (0.17, 0.16, 0.15)); sp('_mz', (-0.58, 0, 0.36), (0.13, 0.17, 0.12))
    for sx in (-1, 1):
        sp(f'_ns{sx}', (-0.66, 0.06 * sx, 0.44), (0.025, 0.025, 0.02))
        sp(f'_er{sx}', (-0.36, 0.11 * sx, 0.57), (0.03, 0.025, 0.045))
        prim('uv_sphere', f'{name}_ey{sx}', M_EYE, rt, loc=(-0.47, 0.105 * sx, 0.52), segments=12, ring_count=8, radius=0.022)
        for fx in (-0.25, 0.3):
            tube(f'{name}_lg{sx}{fx}', [(fx, 0.15 * sx, 0.0), (fx, 0.15 * sx, 0.28)], 0.075, m, rt, seg=14)
    for sx in (-1, 1): prim('cone', f'{name}_tk{sx}', M_TOOTH, rt, loc=(-0.66, 0.1 * sx, 0.3), vertices=10, radius1=0.018, radius2=0.002, depth=0.06)
    tube(name + '_tl', [(0.48, 0, 0.42), (0.56, 0, 0.36)], 0.015, m, rt, seg=8)
    return rt


def bust(name, parent, loc, s=1.0, mono=None, fs=1.0):
    """a painted bust of George Washington about 0.75 tall at s = 1 (base on z = 0), face toward -y.
    mono: (light, dark) materials for everything (the dollar bill engraving). fs scales the depth (y) for a flat relief.
    returns dict root, lips (an empty; scale its y to push the lips out), jaw"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s * fs, s)
    LIGHT = (M_SKIN, M_LIP, M_EYEW, M_WHITE, M_WIG)
    def M(m): return m if not mono else (mono[0] if m in LIGHT else mono[1])
    def sp(n_, p_, sc, m, par=None): return prim('uv_sphere', name + n_, M(m), par or rt, loc=p_, segments=32, ring_count=20, radius=1.0, scale=sc)
    lathe(name + '_sh', [(0.0, 0.0), (0.3, 0.0), (0.3, 0.06), (0.28, 0.16), (0.2, 0.26), (0.08, 0.3), (0.0, 0.3)], 40, M(M_COATB), rt).scale = (1, 0.62, 1)
    box(name + '_cv', (0.1, 0.06, 0.12), (0, -0.1, 0.25), M(M_WHITE), bv=0.03, parent=rt)
    tube(name + '_nk', [(0, 0, 0.24), (0, 0, 0.36)], 0.075, M(M_SKIN), rt, seg=20)
    sp('_hd', (0, 0, 0.5), (0.13, 0.14, 0.165), M_SKIN)
    sp('_jw', (0, -0.035, 0.42), (0.105, 0.1, 0.085), M_SKIN)
    sp('_ch', (0, -0.1, 0.385), (0.045, 0.03, 0.035), M_SKIN)
    for sx in (-1, 1): sp(f'_ck{sx}', (0.058 * sx, -0.085, 0.462), (0.04, 0.03, 0.035), M_SKIN)
    prim('cone', name + '_ns', M(M_SKIN), rt, loc=(0, -0.135, 0.5), rot=(R(-80), 0, 0), vertices=16, radius1=0.026, radius2=0.012, depth=0.07)
    sp('_nt', (0, -0.165, 0.475), (0.022, 0.018, 0.018), M_SKIN)
    for sx in (-1, 1):
        sp(f'_ew{sx}', (0.045 * sx, -0.122, 0.535), (0.021, 0.012, 0.013), M_EYEW)
        sp(f'_ei{sx}', (0.045 * sx, -0.132, 0.534), (0.0095, 0.005, 0.0105), M_IRIS)
        sp(f'_el{sx}', (0.045 * sx, -0.124, 0.545), (0.024, 0.012, 0.007), M_SKIN)
        box(f'{name}_eb{sx}', (0.046, 0.012, 0.011), (0.047 * sx, -0.128, 0.566), M(M_BROW), bv=0.004, rot=(0, R(-7 * sx), 0), parent=rt)
        sp(f'_ea{sx}', (0.128 * sx, 0.0, 0.5), (0.018, 0.03, 0.04), M_SKIN)
    LP = empty(name + '_lp', rt, loc=(0, -0.112, 0.435))
    sp('_lu', (0, 0, 0.012), (0.038, 0.018, 0.011), M_LIP, LP); sp('_ll', (0, 0.002, -0.009), (0.034, 0.017, 0.011), M_LIP, LP)
    box(name + '_mo', (0.06, 0.01, 0.002), (0, -0.016, 0.002), M(M_HOLE), parent=LP)
    sp('_wg', (0, 0.025, 0.575), (0.142, 0.148, 0.125), M_WIG)              # the powdered hair: swept back from a high forehead, a roll over each ear, the tail and the bow
    sp('_wf', (0, -0.06, 0.62), (0.115, 0.07, 0.06), M_WIG)
    for sx in (-1, 1):
        for k in range(2):
            tube(f'{name}_rl{sx}{k}', [(0.122 * sx, -0.045, 0.545 - 0.045 * k), (0.137 * sx, -0.005, 0.55 - 0.045 * k), (0.124 * sx, 0.045, 0.545 - 0.045 * k)], 0.022, M(M_WIG), rt, seg=14)
    sp('_tl', (0, 0.15, 0.44), (0.035, 0.03, 0.09), M_WIG)
    for sx in (-1, 1): sp(f'_bw{sx}', (0.035 * sx, 0.16, 0.5), (0.035, 0.012, 0.028), M_HAT)
    return dict(root=rt, lips=LP)


def bottle(name, parent, loc, s=1.0, label='MADEIRA'):
    """a dark wine bottle about 0.32 tall at s = 1 with a paper label; pivot at its base; returns (root, the mouth point empty)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_g', [(0.0, 0.0), (0.042, 0.0), (0.045, 0.01), (0.045, 0.19), (0.038, 0.225), (0.016, 0.26), (0.015, 0.31), (0.018, 0.315), (0.012, 0.32), (0.0, 0.32)], 32, M_BOTGL, rt)
    lathe(name + '_l', [(0.0458, 0.06), (0.0458, 0.15)], 32, M_PAPER, rt)
    text3d(name + '_lt', label, 0.016, (0, -0.0465, 0.105), (R(90), 0, 0), M_INK, rt, extrude=0.0004)
    mo = empty(name + '_mo', rt, loc=(0, 0, 0.32)); return rt, mo


def wine_glass(name, parent, loc, s=1.0):
    """a stemmed glass about 0.17 tall at s = 1; returns (root, the wine pivot: scale its z 0..1 to fill)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_g', [(0.0, 0.0), (0.035, 0.0), (0.035, 0.004), (0.006, 0.01), (0.005, 0.08), (0.03, 0.095), (0.04, 0.13), (0.036, 0.17), (0.034, 0.17), (0.037, 0.13), (0.027, 0.097), (0.0, 0.088)], 32, M_WGLASS, rt)
    wp = empty(name + '_wp', rt, loc=(0, 0, 0.09))
    lathe(name + '_w', [(0.0, 0.0), (0.024, 0.006), (0.033, 0.035), (0.035, 0.055), (0.0, 0.055)], 32, M_WINE, wp)
    return rt, wp


def wallet(name, parent, loc, s=1.0):
    """a leather bifold wallet lying flat, about 0.5 x 0.24 at s = 1 open edge toward +x; returns (root, the top flap's hinge: rotation y < 0 opens it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_b', (0.25, 0.24, 0.022), (0.125, 0, 0.011), M_LEATHER, bv=0.008, parent=rt)
    fl = empty(name + '_fl', rt, loc=(0, 0, 0.022))
    box(name + '_t', (0.25, 0.24, 0.022), (0.125, 0, 0.011), M_LEATHER, bv=0.008, parent=fl)
    for k in range(3): box(f'{name}_sl{k}', (0.2, 0.004, 0.003), (0.13, -0.07 + 0.05 * k, 0.0), M_WOODDK, parent=fl)
    return rt, fl


def gift_box(name, parent, loc, s=1.0):
    """a little box with a red ribbon, about 0.16 wide at s = 1; returns (root, lid hinge at the back: rotation x < 0 opens it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_b', (0.16, 0.12, 0.07), (0, 0, 0.035), M_WOODDK, bv=0.006, parent=rt)
    box(name + '_v', (0.145, 0.105, 0.01), (0, 0, 0.066), M_VELVET, parent=rt)
    for sx in (-1, 1): box(f'{name}_rb{sx}', (0.012, 0.122, 0.072), (0.03 * sx, 0, 0.035), M_RED, parent=rt)
    lid = empty(name + '_lid', rt, loc=(0, 0.06, 0.07))
    box(name + '_lt', (0.165, 0.125, 0.025), (0, -0.0625, 0.0125), M_WOODDK, bv=0.006, parent=lid)
    for sx in (-1, 1): box(f'{name}_lr{sx}', (0.013, 0.127, 0.027), (0.03 * sx, -0.0625, 0.0125), M_RED, parent=lid)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_bw{sx}', M_RED, lid, loc=(0.022 * sx, -0.0625, 0.032), segments=14, ring_count=8, radius=1.0, scale=(0.022, 0.012, 0.012))
    return rt, lid


def jar(name, parent, loc, s=1.0, n=12):
    """a glass jar of loose teeth about 0.2 tall at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_g', [(0.0, 0.0), (0.07, 0.0), (0.075, 0.01), (0.075, 0.17), (0.06, 0.185), (0.058, 0.2), (0.054, 0.2), (0.056, 0.185), (0.07, 0.17), (0.07, 0.012), (0.0, 0.008)], 32, M_JARG, rt)
    prim('cylinder', name + '_c', M_BRASS, rt, loc=(0, 0, 0.205), vertices=24, radius=0.062, depth=0.018)
    for k in range(n):
        a_ = 2.4 * k; r_ = 0.04 * math.sqrt((k + 0.5) / n)
        o = one_tooth(f'{name}_t{k}', rt, (r_ * math.cos(a_), r_ * math.sin(a_), 0.012 + 0.022 * (k // 5)), M_TOOTH, 0.028, 0.024, 0.032, up=False, rz=a_)
        o.rotation_euler = (R(60 * h1(k) - 30), R(70 * h1(k + 9) - 35), a_)
    return rt

# ================================================================ set: a museum hall (x -4..39.2), the false teeth story in exhibits along the back wall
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


# ---------------------------------------------------------------- materials for the teeth story
M_TOOTH = noisy(mat('tooth', (0.86, 0.83, 0.74), 0.3, coat=0.35), 30.0, 0.05)
M_IVORY = noisy(mat('ivory', (0.8, 0.74, 0.6), 0.35, coat=0.3), 20.0, 0.08)
M_HIPPO = noisy(mat('hippo', (0.36, 0.33, 0.34), 0.55, coat=0.15), 12.0, 0.12)
M_EYEW = mat('eyew', (0.85, 0.84, 0.8), 0.3, coat=0.3); M_IRIS = mat('iris', (0.12, 0.16, 0.22), 0.2, coat=0.6)
M_LIP = paintm('lip', (0.62, 0.32, 0.3))
M_BOTGL = mat('botgl', (0.02, 0.06, 0.03), 0.08, coat=0.8)
M_WINE = mat('wine', (0.32, 0.06, 0.02), 0.1, coat=0.6)
M_WGLASS = mat('wglass', (0.9, 0.95, 0.95), 0.03, alpha=0.18, coat=0.4); M_WGLASS.blend_method = 'BLEND'
M_JARG = mat('jarg', (0.85, 0.92, 0.9), 0.05, alpha=0.2, coat=0.4); M_JARG.blend_method = 'BLEND'
M_BILL = noisy(mat('bill', (0.62, 0.68, 0.55), 0.8), 6.0, 0.06); M_BILLINK = mat('billink', (0.05, 0.16, 0.09), 0.6)
M_COATB = noisy(mat('coatb', (0.035, 0.035, 0.04), 0.7), 30.0, 0.15); M_BROW = paintm('brow', (0.55, 0.53, 0.5)); M_BILLL = mat('billl', (0.4, 0.52, 0.4), 0.7)
M_CANVAS = noisy(mat('canvas', (0.16, 0.1, 0.06), 0.85), 8.0, 0.25)
M_RING = emis('ringred', (1.0, 0.05, 0.03), 3.0); M_GLINT = emis('glint', (1.0, 0.8, 0.4), 4.0)


def val_node(nt, v=0.0):
    n_ = nt.nodes.new('ShaderNodeValue'); n_.outputs[0].default_value = v; return n_


def grain_mat(name, c_light, c_dark, scale=9.0):
    """wood: wavy bands"""
    m = mat(name, c_light, 0.55, coat=0.2); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 7.0; wv.inputs['Detail'].default_value = 3.0
    nt.links.new(coord(nt, 'Object'), wv.inputs['Vector'])
    nt.links.new(mixc(nt, ramp_v(nt, wv.outputs['Fac'], 0.3, 0.9), c_light, c_dark), b.inputs['Base Color']); return m


M_WOODT = grain_mat('woodt', (0.45, 0.28, 0.13), (0.2, 0.1, 0.04))
# the stained ivory: STAIN_V 0..1 browns it, CRACK_V 0..1 draws the dark hairline cracks that look like wood grain
M_STAINT = mat('staint', (0.86, 0.83, 0.74), 0.32, coat=0.35); _nt = M_STAINT.node_tree; _b = _nt.nodes['Principled BSDF']
STAIN_V, CRACK_V = val_node(_nt), val_node(_nt)
_wv = _nt.nodes.new('ShaderNodeTexWave'); _wv.inputs['Scale'].default_value = 7.0; _wv.inputs['Distortion'].default_value = 9.0; _wv.inputs['Detail'].default_value = 4.0
_nt.links.new(coord(_nt, 'Object'), _wv.inputs['Vector'])
_lines = ramp_v(_nt, _wv.outputs['Fac'], 0.8, 0.97)
_c = mixc(_nt, STAIN_V.outputs[0], (0.86, 0.83, 0.74), (0.5, 0.33, 0.16))
_c = mixc(_nt, math_(_nt, 'MULTIPLY', _lines, CRACK_V.outputs[0]), _c, (0.12, 0.06, 0.025))
_nt.links.new(_c, _b.inputs['Base Color'])
# the gums: pink, glowing raw red as GUM_V goes 0..1
M_GUM = mat('gum', (0.62, 0.3, 0.3), 0.4, coat=0.3); _nt = M_GUM.node_tree; _b = _nt.nodes['Principled BSDF']
GUM_V = val_node(_nt)
_b.inputs['Emission Color'].default_value = (1.0, 0.08, 0.04, 1); _nt.links.new(math_(_nt, 'MULTIPLY', GUM_V.outputs[0], 2.5), _b.inputs['Emission Strength'])
M_GUM2 = mat('gum2', (0.62, 0.3, 0.3), 0.4, coat=0.3)


def ring(name, parent, loc, r, th, m, rot=(R(90), 0, 0)):
    """a thin ring (a circle drawn round something), in the local x-z plane by default"""
    o = lathe(name, [(r - th, -th / 2), (r + th, -th / 2), (r + th, th / 2), (r - th, th / 2), (r - th, -th / 2)], 48, m, parent, loc=loc)
    o.rotation_euler = rot; return o


def plate(name, x, y, z, body, w=0.5, size=0.03):
    box(name, (w, 0.012, 0.075), (x, y, z), M_GILT, bv=0.003, parent=HALL)
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, HALL, extrude=0.001)


def pedestal(name, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, HALL, loc=(x, y, 0))
    return h


# ================================================================ exhibit 0: the false teeth snap shut in a glass case (x = 0)
X0, Y0 = 0.0, 4.1
box('ped0', (0.7, 0.6, 1.0), (X0, Y0, 0.5), M_WOODDK, bv=0.012, parent=HALL)
box('vel0', (0.62, 0.52, 0.03), (X0, Y0, 1.015), M_VELVET, parent=HALL)
box('case0', (0.64, 0.54, 0.46), (X0, Y0, 1.26), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case0p{sx}{sy}', (0.025, 0.025, 0.46), (X0 + 0.32 * sx, Y0 + 0.27 * sy, 1.26), M_GILT, parent=HALL)
box('case0t', (0.68, 0.58, 0.03), (X0, Y0, 1.5), M_GILT, parent=HALL)
TOP0 = 1.03
D0 = dentures('d0', HALL, (X0, Y0 - 0.02, TOP0 + 0.215 * 0.4), 0.4)
plate('pl0', X0, Y0 - 0.306, 0.88, "GEORGE WASHINGTON'S\nFALSE TEETH", 0.5, 0.026)
wall_sign('sg0', X0, 2.75, "WASHINGTON'S TEETH", 2.2, 0.42, 0.16)
track_spot('e0', X0, (X0, Y0, 1.1), 900, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.4, Y0 - 1.9, 2.2), (X0, Y0, 1.1), 120, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: the old school book says WOODEN TEETH; the wooden set; MYTH (x = 3.6)
X1, Y1 = 3.6, 4.1
TOP1 = table('tab1', X1, Y1, 1.25, 0.75)
BK1 = empty('bk1', HALL, loc=(X1 - 0.14, Y1 + 0.02, TOP1 + 0.02)); BK1.rotation_euler = (R(18), 0, 0); BK1.scale = (1.9, 1.9, 1.9)
box('bk1sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK1)
for s_ in (-1, 1):
    box(f'bk1c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_RED, bv=0.003, parent=BK1)
    box(f'bk1p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PAPER, parent=BK1)
text3d('bk1t', 'AMERICAN\nHISTORY', 0.022, (-0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
for k in range(5): box(f'bk1la{k}', (0.14, 0.006, 0.001), (-0.1, -0.02 - 0.02 * k, 0.029), M_GREY, parent=BK1)
text3d('bk1u', "WASHINGTON'S\nWOODEN TEETH", 0.017, (0.1, 0.07, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
for k in range(3): box(f'bk1lb{k}', (0.14, 0.006, 0.001), (0.1, -0.05 - 0.02 * k, 0.029), M_GREY, parent=BK1)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.034, (0.1, -0.035, 0.034), (0, 0, 0), M_STAMP, BK1, rz=R(14))
DW1 = dentures('dw1', HALL, (X1 + 0.3, Y1 - 0.12, TOP1 + 0.215 * 0.34), 0.34, mt=M_WOODT, mb=M_WOODT, springs=False, rz=R(-14))
set_open(DW1, 0.25); hide(DW1['root'])
XM1 = empty('xm1', HALL, loc=(X1 + 0.3, Y1 - 0.3, TOP1 + 0.15))
for sg in (-1, 1): box(f'xm1{sg}', (0.035, 0.02, 0.36), (0, 0, 0), M_STAMP, bv=0.008, rot=(0, R(40 * sg), 0), parent=XM1)
hide(XM1)
prim('uv_sphere', 'apple1', M_RED, HALL, loc=(X1 + 0.44, Y1 + 0.22, TOP1 + 0.045), segments=20, ring_count=12, radius=0.045)
tube('apple1s', [(X1 + 0.44, Y1 + 0.22, TOP1 + 0.085), (X1 + 0.445, Y1 + 0.22, TOP1 + 0.11)], 0.004, M_WOODDK, HALL, seg=6)
wall_sign('sg1', X1, 1.72, 'OLD SCHOOL BOOK', 1.4, 0.3, 0.13)
track_spot('e1', X1, (X1, Y1, 1.0), 1000, ang=44)

# ================================================================ exhibit 2: the teeth he lost, year by year, down to one (x = 7.2)
X2, Y2 = 7.2, 4.1
TOP2 = pedestal('ped2', X2 - 0.1, Y2, 0.95, 0.34)
D2 = dentures('d2', HALL, (X2 - 0.1, Y2 - 0.02, TOP2 + 0.215 * 0.5 + 0.03), 0.5, mb=M_GUM2, springs=False)
set_open(D2, 0.42)
KEEP2 = D2['teeth_up'][4]
GONE2 = [o for o in D2['teeth_up'] + D2['teeth_lo'] if o is not KEEP2]
random.Random(7).shuffle(GONE2)
GW2 = hide(figure('gw2', 'gw', M_HAT, (X2 + 0.42, Y2 - 0.12, 0.05), 6.0, rz=R(-20)))
box('gw2b', (0.36, 0.36, 0.05), (X2 + 0.42, Y2 - 0.12, 0.025), M_WOODDK, bv=0.008, parent=HALL)
YR2 = empty('yr2', HALL, loc=(X2 - 0.1, 5.37, 1.95))
box('yr2b', (1.0, 0.02, 0.42), (0, 0, 0), M_PLAQ, bv=0.006, parent=YR2); box('yr2f', (1.05, 0.016, 0.47), (0, 0.006, 0), M_GILT, bv=0.006, parent=YR2)
YEARS2 = [hide(text3d(f'yr2t{y_}', str(y_), 0.22, (0, -0.014, 0), (R(90), 0, 0), M_GILT, YR2, extrude=0.003)) for y_ in range(1756, 1790)]
hide(YR2)
AGE2 = hide(wall_sign('ag2', X2 - 0.1, 1.55, 'AGE 24', 0.8, 0.3, 0.14))
RING2 = empty('ring2', HALL); ring('ring2r', RING2, (0, 0, 0), 0.06, 0.006, M_GLINT); hide(RING2)
track_spot('e2', X2, (X2, Y2, 1.1), 950, ang=46)

# ================================================================ exhibit 3: the dentist's bench - a new set of hippo ivory and human teeth (x = 10.8)
X3, Y3 = 10.8, 4.1
TOP3 = table('tab3', X3, Y3, 1.4, 0.8)
GR3 = figure('gr3', 'doctor', M_COAT[2], (X3 - 0.05, Y3 + 0.22, TOP3), 3.4)
D3 = dentures('d3', HALL, (X3 - 0.05, Y3 - 0.12, TOP3 + 0.215 * 0.24), 0.24, rz=R(8)); set_open(D3, 0.3); hide(D3['root'])
HIP3 = hide(hippo('hip3', HALL, (X3 - 0.37, Y3 - 0.02, TOP3), 0.36, rz=R(-25)))
IV3 = hide(box('iv3', (0.12, 0.08, 0.07), (X3 - 0.27, Y3 - 0.2, TOP3 + 0.035), M_IVORY, bv=0.01, parent=HALL))
JAR3 = hide(jar('jar3', HALL, (X3 + 0.33, Y3 - 0.06, TOP3), 1.25))
for k in range(3): one_tooth(f'tl3{k}', HALL, (X3 + 0.2 + 0.05 * k, Y3 - 0.22, TOP3 + 0.002), M_TOOTH, 0.026, 0.022, 0.03, up=True, rz=R(40 * k)).rotation_euler = (R(90), 0, R(40 * k))
tent_card('tc3', (X3 + 0.12, Y3 - 0.3, TOP3), 'DR. JOHN GREENWOOD\nDENTIST', 0.017, M_INK, w=0.3, h=0.11)
track_spot('e3', X3, (X3, Y3, 1.0), 1000, ang=46)

# ================================================================ exhibit 4: the big model - gold springs push it open; the gums rubbed raw (x = 14.4)
X4, Y4 = 14.4, 4.1
TOP4 = pedestal('ped4', X4, Y4, 0.9, 0.42)
D4 = dentures('d4', HALL, (X4, Y4 - 0.02, TOP4 + 0.215 * 0.62), 0.62, mb=M_GUM)
GL4 = [hide(prim('uv_sphere', f'gl4{k}', M_GLINT, HALL, loc=(0, 0, 0), segments=10, ring_count=6, radius=0.02)) for k in range(2)]
wall_sign('sg4', X4, 2.3, 'GOLD SPRINGS', 1.5, 0.36, 0.15)
track_spot('e4', X4, (X4, Y4, 1.1), 950, ang=44)

# ================================================================ exhibit 5: 1796 - the last tooth, given to his dentist as a gift (x = 18.0)
X5, Y5 = 18.0, 4.1
TOP5 = table('tab5', X5, Y5, 1.0, 0.7)
GB5, LID5 = gift_box('gb5', HALL, (X5 - 0.02, Y5 - 0.05, TOP5), 2.0)
LID5.rotation_euler = (R(-105), 0, 0)
T5 = one_tooth('t5', HALL, (X5 - 0.02, Y5 - 0.08, TOP5 + 0.5), M_TOOTH, 0.1, 0.085, 0.11, up=False, roots=True); hide(T5)
TAG5 = empty('tag5', HALL, loc=(X5 + 0.3, Y5 - 0.2, TOP5 + 0.1)); box('tag5p', (0.22, 0.004, 0.09), (0, 0, 0), M_TAG, bv=0.005, parent=TAG5)
text3d('tag5t', 'FOR MY\nDENTIST', 0.024, (0, -0.004, 0), (R(90), 0, 0), M_INK, TAG5, extrude=0.0005); hide(TAG5)
tube('tag5s', [(X5 + 0.19, Y5 - 0.2, TOP5 + 0.12), (X5 + 0.1, Y5 - 0.12, TOP5 + 0.1)], 0.003, M_RED, HALL, seg=6)
Y5S = hide(wall_sign('sg5', X5, 2.1, '1796', 0.9, 0.36, 0.2))
track_spot('e5', X5, (X5, Y5, 1.0), 1000, ang=44)

# ================================================================ exhibit 6: Madeira pours; the ivory stains; dark cracks like wood grain (x = 21.6)
X6, Y6 = 21.6, 4.1
TOP6 = table('tab6', X6, Y6, 1.3, 0.75)
BT6, BM6 = bottle('bt6', HALL, (X6 - 0.42, Y6 - 0.05, TOP6), 1.4)
BT6_0 = Vector(BT6.location)
GL6, WP6 = wine_glass('gl6', HALL, (X6 - 0.12, Y6 - 0.1, TOP6), 1.3); WP6.scale = (1, 1, 1e-3)
POUR6 = tube('pour6', [(0, 0, 0), (0, 0, -1)], 0.008, M_WINE, HALL, seg=8); hide(POUR6)
box('stand6', (0.36, 0.3, 0.06), (X6 + 0.35, Y6 - 0.05, TOP6 + 0.03), M_VELVET, bv=0.01, parent=HALL)
D6 = dentures('d6', HALL, (X6 + 0.35, Y6 - 0.06, TOP6 + 0.06 + 0.215 * 0.34), 0.34, mt=M_STAINT, mb=M_STAINT, rz=R(-6)); set_open(D6, 0.22)
SG6 = hide(wall_sign('sg6', X6 - 0.3, 2.2, 'MADEIRA WINE', 1.5, 0.36, 0.15))
track_spot('e6', X6, (X6, Y6, 1.0), 1000, ang=46)

# ================================================================ exhibit 7: the twist - the bust; the teeth push his lips out (x = 25.2)
X7, Y7 = 25.2, 4.1
TOP7 = pedestal('ped7', X7, Y7, 1.0, 0.3)
BU7 = bust('bu7', HALL, (X7, Y7, TOP7), 1.15)
plate('pl7', X7, Y7 - 0.25, 0.85, 'GEORGE WASHINGTON', 0.45, 0.03)
track_spot('e7', X7, (X7, Y7, 1.5), 900, ang=36)
KEY7 = light_at('key7', 'AREA', (X7 - 1.0, Y7 - 1.6, 2.0), (X7, Y7, 1.5), 60, (1.0, 0.93, 0.85), 0.8); MUSEUM_LIGHTS.append((KEY7, 60))

# ================================================================ exhibit 8: 1796 - Gilbert Stuart paints him; the stiff mouth (x = 28.8)
X8, Y8 = 28.8, 4.1
BD8 = easel('eas8', X8 - 0.15, Y8, 0.78, 0.98, 1.35)
BD8.rotation_euler = (0, 0, 0); BD8.location.y = -0.11
for k_ in list(BD8.children):
    if k_.name == 'eas8_p': k_.data.materials[0] = M_CANVAS
box('eas8g', (0.9, 0.03, 1.1), (0, 0.012, 0), M_GILT, bv=0.02, parent=BD8)
BU8 = bust('bu8', BD8, (0, -0.012, -0.4), 1.05, fs=0.22)
RING8 = empty('ring8', BD8, loc=(0, -0.06, -0.4 + 0.435 * 1.05)); ring('ring8r', RING8, (0, 0, 0), 0.075, 0.006, M_RING); hide(RING8)
ST8 = figure('st8', 'doctor', M_COAT[1], (X8 + 0.55, Y8 - 0.15, 0.0), 6.5, rz=R(-50))
BR8 = empty('br8', HALL, loc=(X8 + 0.38, Y8 - 0.28, 0.98))
tube('br8h', [(0, 0, 0), (-0.16, 0.0, 0.08)], 0.008, M_WOOD, BR8, seg=8); prim('cone', 'br8t', M_HAT, BR8, loc=(-0.175, 0, 0.088), rot=(0, R(-63), 0), vertices=10, radius1=0.011, radius2=0.002, depth=0.04)
Y8S = hide(wall_sign('sg8', X8 - 0.15, 2.45, '1796', 0.9, 0.34, 0.2))
plate('pl8', X8 - 0.15, Y8 - 0.32, 0.4, 'GILBERT STUART, 1796', 0.48, 0.026)
track_spot('e8', X8, (X8, Y8, 1.3), 1000, ang=44)

# ================================================================ exhibit 9: the face on the one dollar bill (x = 32.4)
X9, Y9 = 32.4, 4.1
BILL9 = empty('bill9', HALL, loc=(X9, 5.33, 1.75))
box('bill9p', (2.3, 0.02, 0.98), (0, 0, 0), M_BILL, bv=0.005, parent=BILL9)
for zz, hh in ((0.45, 0.04), (-0.45, 0.04)): box(f'bill9bz{zz}', (2.22, 0.01, hh), (0, -0.012, zz), M_BILLINK, parent=BILL9)
for xx in (-1.09, 1.09): box(f'bill9bx{xx}', (0.04, 0.01, 0.94), (xx, -0.012, 0), M_BILLINK, parent=BILL9)
text3d('bill9a', 'THE UNITED STATES OF AMERICA', 0.085, (0, -0.014, 0.34), (R(90), 0, 0), M_BILLINK, BILL9, extrude=0.002)
for xx, zz in ((-0.92, 0.28), (0.92, 0.28), (-0.92, -0.3), (0.92, -0.3)): text3d(f'bill9n{xx}{zz}', '1', 0.2, (xx, -0.014, zz), (R(90), 0, 0), M_BILLINK, BILL9, extrude=0.003)
OV9 = empty('ov9', BILL9, loc=(0, -0.012, -0.02)); OV9.scale = (0.82, 1, 1.05)
ring('ov9r', OV9, (0, 0, 0), 0.3, 0.012, M_BILLINK)
lathe('ov9f', [(0.0, -0.002), (0.29, -0.002), (0.29, 0.002), (0.0, 0.002)], 48, M_BILL, OV9).rotation_euler = (R(90), 0, 0)
BU9 = bust('bu9', BILL9, (0, -0.016, -0.3), 0.72, mono=(M_BILLL, M_BILLINK), fs=0.12)
ONE9 = text3d('bill9o', 'ONE DOLLAR', 0.12, (0, -0.016, -0.37), (R(90), 0, 0), M_BILLINK, BILL9, extrude=0.003); hide(ONE9)
RING9 = empty('ring9', BILL9, loc=(0, -0.05, -0.3 + 0.435 * 0.72)); ring('ring9r', RING9, (0, 0, 0), 0.06, 0.006, M_RING); hide(RING9)
hide(BILL9)
track_spot('e9', X9, (X9, 5.0, 1.75), 1100, ang=44)

# ================================================================ exhibit 10: check your wallet (x = 36.0)
X10, Y10 = 36.0, 4.1
TOP10 = table('tab10', X10, Y10, 1.1, 0.7)
WL10, FL10 = wallet('wl10', HALL, (X10 - 0.3, Y10 - 0.02, TOP10), 1.6)
NOTE10 = empty('note10', HALL, loc=(X10 + 0.15, Y10 - 0.02, TOP10 + 0.04))
box('note10p', (0.36, 0.16, 0.004), (0, 0, 0), M_BILL, parent=NOTE10)
for sy in (-1, 1): box(f'note10b{sy}', (0.35, 0.006, 0.005), (0, 0.075 * sy, 0.0005), M_BILLINK, parent=NOTE10)
nov = ring('note10r', NOTE10, (0, 0, 0.003), 0.045, 0.003, M_BILLINK, rot=(0, 0, 0)); nov.scale = (0.8, 1.05, 1)
BU10 = bust('bu10', NOTE10, (0, -0.045, 0.003), 0.11, mono=(M_BILLL, M_BILLINK), fs=0.12); BU10['root'].rotation_euler = (R(-90), 0, 0)
NOTE10_0 = Vector(NOTE10.location); hide(NOTE10)
D10 = dentures('d10', HALL, (X10 + 0.27, Y10 - 0.04, TOP10 + 0.045 + 0.215 * 0.16), 0.16); hide(D10['root'])
plate('pl10', X10, Y10 - 0.36, 0.7, 'CHECK YOUR WALLET', 0.46, 0.03)
track_spot('e10', X10, (X10, Y10, 1.0), 1000, ang=44)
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
Z0 = TOP0 + 0.09
CK = [
    key(0.0, (X0 + 0.12, Y0 - 0.62, Z0 + 0.16), (X0, Y0, Z0), 30),                              # right on the teeth as they snap shut
    key(T_SNAP + 0.25, (X0 + 0.08, Y0 - 0.78, Z0 + 0.2), (X0, Y0, Z0), 30),
    key(T_GLASS + 0.1, (X0 + 0.25, Y0 - 1.85, 1.75), (X0, Y0, 1.55), 30),                       # ease back: the case, the plate and the sign
    key(B[1] - 0.15, (X0 + 0.22, Y0 - 1.9, 1.75), (X0, Y0, 1.56), 30),
    key(B[1] + 0.7, (X1 + 0.05, Y1 - 1.12, 1.33), (X1 + 0.05, Y1, 0.96), 24),                    # the school book; the wooden set; MYTH
    key(B[2] - 0.15, (X1 + 0.08, Y1 - 1.09, 1.33), (X1 + 0.06, Y1, 0.96), 24),
    key(B[2] + 0.7, (X2 + 0.05, Y2 - 1.4, 1.45), (X2 + 0.05, Y2, 1.38), 28),                     # the teeth fall out year by year
    key(T_PRES + 0.35, (X2 + 0.08, Y2 - 1.36, 1.45), (X2 + 0.06, Y2, 1.38), 28),
    key(T_ONE3 - 0.1, (X2 - 0.17, Y2 - 0.95, 1.2), (X2 - 0.17, Y2, 1.12), 28),                  # in close: one tooth left
    key(B[4] - 0.15, (X2 - 0.17, Y2 - 0.92, 1.2), (X2 - 0.17, Y2, 1.12), 28),
    key(B[4] + 0.7, (X3 - 0.08, Y3 - 1.2, 1.3), (X3 - 0.08, Y3, 0.97), 26),                                    # the dentist's bench
    key(B[5] - 0.15, (X3 - 0.05, Y3 - 1.17, 1.3), (X3 - 0.07, Y3, 0.97), 26),
    key(B[5] + 0.7, (X4 + 0.05, Y4 - 1.3, 1.35), (X4, Y4, 1.02), 28),                            # the big model: the springs
    key(B[6] - 0.15, (X4 + 0.08, Y4 - 1.26, 1.35), (X4 + 0.01, Y4, 1.02), 28),
    key(B[6] + 0.7, (X5, Y5 - 1.1, 1.32), (X5, Y5, 1.0), 28),                                    # 1796: the last tooth into the gift box
    key(B[7] - 0.15, (X5 + 0.03, Y5 - 1.07, 1.32), (X5 + 0.01, Y5, 1.0), 28),
    key(B[7] + 0.7, (X6 - 0.25, Y6 - 1.5, 1.5), (X6 - 0.25, Y6, 1.05), 28),                     # Madeira pours
    key(B[8] - 0.1, (X6 - 0.22, Y6 - 1.47, 1.5), (X6 - 0.24, Y6, 1.05), 28),
    key(B[8] + 0.6, (X6 + 0.33, Y6 - 0.85, 1.15), (X6 + 0.35, Y6, 0.9), 28),                    # in close: the ivory stains, the cracks go dark
    key(B[9] - 0.15, (X6 + 0.34, Y6 - 0.78, 1.13), (X6 + 0.35, Y6, 0.9), 28),
    key(B[9] + 0.7, (X7, Y7 - 1.45, 1.62), (X7, Y7, 1.52), 30),                                   # the twist: the bust; the lips push out
    key(T_LIPS + 0.2, (X7 + 0.02, Y7 - 1.15, 1.55), (X7, Y7, 1.52), 30),
    key(B[10] - 0.15, (X7 + 0.03, Y7 - 1.12, 1.55), (X7, Y7, 1.52), 30),
    key(B[10] + 0.7, (X8 + 0.05, Y8 - 2.0, 1.55), (X8 + 0.05, Y8, 1.4), 28),                     # Gilbert Stuart paints him
    key(T_STIFF - 0.2, (X8, Y8 - 1.9, 1.5), (X8 - 0.05, Y8, 1.4), 28),
    key(T_MOUTH + 0.1, (X8 - 0.15, Y8 - 1.15, 1.32), (X8 - 0.15, Y8, 1.3), 28),                  # in on the mouth
    key(B[11] - 0.15, (X8 - 0.15, Y8 - 1.12, 1.32), (X8 - 0.15, Y8, 1.3), 28),
    key(B[11] + 0.7, (X9, Y9 - 1.75, 1.75), (X9, 5.3, 1.75), 26),                                # the giant dollar bill
    key(B[12] - 0.15, (X9 + 0.02, Y9 - 1.7, 1.75), (X9 + 0.01, 5.3, 1.75), 26),
    key(B[12] + 0.7, (X10 + 0.05, Y10 - 1.0, 1.35), (X10 + 0.05, Y10, 0.82), 28),                               # check your wallet
    key(TOTAL, (X10 + 0.12, Y10 - 0.8, 1.25), (X10 + 0.1, Y10, 0.82), 28),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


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


T_GONE2 = [T_PULL2 + 0.05] + [T_LOST - 0.1 + (T_PRES - 0.1 - (T_LOST - 0.1)) * k / (len(GONE2) - 2) for k in range(len(GONE2) - 1)]
TOOTH_S = {o.name: tuple(o.scale) for o in D2['teeth_up'] + D2['teeth_lo']}
TOOTH_L = {o.name: Vector(o.location) for o in D2['teeth_up'] + D2['teeth_lo']}


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the teeth slam shut (already closing at frame one), then chatter once on the name
    set_open(D0, snap_ang(t, T_SNAP, 0.62) + 0.12 * max(0.0, math.sin(math.pi * clamp((t - T_NAME0) / 0.35, 0, 1))))
    # ---- exhibit 1: the wooden set pops on 'wood'; the red X on 'not'; MYTH stamped on the page
    DW1['root'].scale = (0.26 * pop(t, T_WOOD1 - 0.08, 0.25, 0.3),) * 3
    set_open(DW1, 0.25 + 0.15 * math.sin(max(0.0, t - T_WOOD1) * 9) * math.exp(-max(0.0, t - T_WOOD1) * 3))
    XM1.scale = slam(t, T_NOT1); STAMP1.scale = slam(t, T_MYTH)
    # ---- exhibit 2: the first tooth pops out; AGE 24; then year after year the rest go, down to one; the president; the ring
    for o, t0 in zip(GONE2, T_GONE2):
        k_ = smooth(t0, t0 + 0.18, t); s0 = TOOTH_S[o.name]
        o.scale = tuple(max(1e-4, c * (1 - k_) * (1 + 0.4 * math.sin(math.pi * k_))) for c in s0)
        sg = 1 if o in D2['teeth_lo'] else -1
        o.location = TOOTH_L[o.name] + Vector((0, -0.25 * k_, sg * 0.12 * math.sin(math.pi * k_)))
    YR2.scale = (pop(t, T_PULL2, 0.25, 0.25),) * 3
    nyr = 0 if t < T_LOST - 0.1 else min(33, int(33 * clamp((t - (T_LOST - 0.1)) / (T_PRES - (T_LOST - 0.1)), 0, 1)))
    for k, o in enumerate(YEARS2): o.scale = (1.0 if k == nyr else 1e-4,) * 3
    AGE2.scale = (pop(t, T_AGE, 0.25, 0.3) * unpop(t, T_LOST - 0.2, 0.2),) * 3
    GW2.scale = (6.0 * pop(t, T_PRES - 0.05, 0.25, 0.3),) * 3
    bpy.context.view_layer.update(); RING2.location = KEEP2.matrix_world @ Vector((0, -0.07, 0.06))
    RING2.scale = (pop(t, T_ONE3, 0.22, 0.4) * (1 + 0.08 * math.sin(t * 9)),) * 3
    KEEP2.location = TOOTH_L[KEEP2.name] + Vector((0, 0, -hop(t, T_LEFT, 0.012)))
    # ---- exhibit 3: the new set on 'dentist'; the hippo; the ivory block; the jar of human teeth
    D3['root'].scale = (0.24 * pop(t, T_DENT4, 0.25, 0.3),) * 3
    HIP3.scale = (0.34 * pop(t, T_HIPPO - 0.1, 0.25, 0.35),) * 3; HIP3.location.z = TOP3 + hop(t, T_HIPPO + 0.1, 0.02)
    IV3.scale = (pop(t, T_IVORY, 0.22, 0.3),) * 3
    JAR3.scale = (pop(t, T_HUMAN, 0.25, 0.3),) * 3
    GR3.location.z = TOP3 + hop(t, T_DENT4 + 0.1, 0.02)
    # ---- exhibit 4: the springs push it open on 'open'; it chomps; the gums glow raw
    ch = 0.12 * max(0.0, math.sin((t - T_WIRES) * 7.0)) * smooth(T_WIRES - 0.1, T_WIRES + 0.2, t) if t > T_WIRES else 0.0
    set_open(D4, spring_ang(t, T_OPEN - 0.05, 0.42) - ch)
    GUM_V.outputs[0].default_value = smooth(T_RAW - 0.35, T_RAW + 0.1, t) * (0.75 + 0.25 * math.sin(t * 10))
    for k, (pv, pl, pu) in enumerate(D4['springs']):
        bpy.context.view_layer.update(); GL4[k].location = pv.matrix_world @ Vector((0.03, 0, 0.5))
        GL4[k].scale = (max(1e-4, math.exp(-((t - (T_GOLD + 0.25 + 0.2 * k)) / 0.1) ** 2) * 1.5),) * 3
    # ---- exhibit 5: 1796; the last tooth pops up, wobbles, is pulled, drops into the box; the lid shuts; FOR MY DENTIST
    Y5S.scale = (pop(t, T_Y1796, 0.25, 0.25),) * 3
    T5.scale = (pop(t, T_LAST6 - 0.1, 0.25, 0.3),) * 3
    wig = math.sin(t * 30) * R(10) * smooth(T_LAST6, T_LAST6 + 0.1, t) * (1 - smooth(T_PULL6 - 0.05, T_PULL6, t))
    yk = smooth(T_PULL6 - 0.05, T_PULL6 + 0.12, t); dn = smooth(T_GAVE, T_GAVE + 0.45, t)
    T5.location = (X5 - 0.02, Y5 - 0.08, TOP5 + 0.35 + 0.15 * yk * (1 - dn) - 0.2 * dn * dn)
    T5.rotation_euler = (0, wig + R(25) * yk * (1 - dn), R(30) * dn)
    LID5.rotation_euler = (R(-105) * (1 - smooth(T_GIFT - 0.45, T_GIFT - 0.15, t)), 0, 0)
    GB5.location.z = TOP5 + hop(t, T_GIFT - 0.15, 0.015)
    TAG5.scale = (pop(t, T_GIFT, 0.25, 0.35),) * 3; TAG5.rotation_euler = (0, R(5) * math.sin(t * 3), 0)
    # ---- exhibit 6: the bottle lifts and pours; the glass fills; MADEIRA WINE; the ivory browns; the cracks go dark like grain
    pr = smooth(T_WINE - 0.55, T_WINE - 0.05, t) * (1 - smooth(T_MADEIRA + 0.45, T_MADEIRA + 0.9, t))
    BT6.location = BT6_0.lerp(Vector((X6 - 0.53, Y6 - 0.1, TOP6 + 0.49)), pr); BT6.rotation_euler = (0, R(115) * pr, 0)
    bpy.context.view_layer.update(); mo = BM6.matrix_world.translation
    fl = smooth(T_WINE - 0.1, T_MADEIRA + 0.5, t); WP6.scale = (1, 1, max(1e-3, fl))
    pouring = pr > 0.93
    POUR6.location = mo; POUR6.scale = (1, 1, max(1e-4, mo.z - (TOP6 + 0.09 * 1.3 + 0.055 * 1.3 * fl))) if pouring else (1e-4,) * 3
    SG6.scale = (pop(t, T_MADEIRA, 0.25, 0.25),) * 3
    STAIN_V.outputs[0].default_value = smooth(T_STAIN - 0.2, T_CRACKS + 0.2, t)
    CRACK_V.outputs[0].default_value = smooth(T_CRACKS - 0.1, T_GRAIN + 0.1, t)
    # ---- exhibit 7: the lips push out
    lp = smooth(T_PUSH9, T_LIPS + 0.2, t); lp = lp + 0.15 * math.sin(math.pi * clamp((t - T_LIPS) / 0.3, 0, 1))
    BU7['lips'].scale = (1 + 0.25 * lp, 1 + 2.0 * lp, 1 + 0.3 * lp); BU7['lips'].location.y = -0.112 - 0.024 * lp
    # ---- exhibit 8: 1796 again; the painter's brush dabs; the red ring round the stiff mouth
    Y8S.scale = (pop(t, T_YEAR10 - 0.1, 0.25, 0.25),) * 3
    db = abs(math.sin(t * 5.0)) * smooth(T_STUART - 0.3, T_STUART, t)
    BR8.location = (X8 + 0.38 - 0.05 * db, Y8 - 0.28 + 0.03 * db, 0.98 + 0.02 * math.sin(t * 2.3))
    RING8.scale = slam(t, T_STIFF)
    # ---- exhibit 9: the bill drops on the wall; the face; ONE DOLLAR; the ring round the mouth
    BILL9.scale = (pop(t, T_PNT11 - 0.2, 0.3, 0.2),) * 3
    BU9['root'].scale = (0.72 * pop(t, T_FACE - 0.05, 0.25, 0.3), 0.72 * 0.12, 0.72 * pop(t, T_FACE - 0.05, 0.25, 0.3))
    ONE9.scale = (pop(t, T_DOLLAR, 0.22, 0.3),) * 3
    RING9.scale = slam(t, T_DOLLAR + 0.45)
    # ---- exhibit 10: the wallet opens; the bill slides out; a tiny set of teeth hops on it
    FL10.rotation_euler = (0, R(-172) * smooth(T_WALLET - 0.2, T_WALLET + 0.25, t), 0)
    sl = smooth(T_CARRY - 0.25, T_CARRY + 0.35, t)
    NOTE10.location = NOTE10_0 + Vector((-0.3 * (1 - sl), 0, 0.0)); NOTE10.scale = ((1.0 if t > T_WALLET else 1e-4),) * 3
    D10['root'].scale = (0.16 * pop(t, T_TEETH12 - 0.05, 0.22, 0.35),) * 3
    set_open(D10, 0.35 * max(0.0, math.sin((t - T_TEETH12) * 9)) if t > T_TEETH12 else 0.0)
    D10['root'].location.z = TOP10 + 0.045 + 0.215 * 0.16 + hop(t, T_TEETH12, 0.03, 2.0) + hop(t, T_FOLLOW, 0.03, 2.0)
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_SNAP, 0.006), (T_MYTH, 0.005), (T_OPEN, 0.004), (T_STIFF, 0.004), (T_DOLLAR, 0.005)):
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

