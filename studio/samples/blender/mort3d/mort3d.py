
# The mortsafe, as a museum walk: an iron cage drops over a grave; the vampire myth (MYTH); doctors needed bodies, the law gave few;
# grave robbers at night; families lock a cage over the coffin; six weeks, then the cage is rented on; the twist - Burke and Hare never dug
# a grave; Burke hanged, given to the medical school; the 1832 law; his skeleton still on display. One shot.
#   python3 mort3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props: the mortsafe cage, coffins, graves, figures, a skeleton, small helpers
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
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), doctor (black coat, white wig, no hat),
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
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_STOCK if kind == 'doctor' else M_TROUS, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_PALE if kind == 'vampire' else M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        if kind == 'doctor':
            sph('_wg', (0, 0.004, 0.113), 1.0, M_WIG, (0.0192, 0.019, 0.016))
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



def mortsafe(name, parent, loc, s=1.0, rz=0.0, L_=2.1, W_=0.95, H_=1.05):
    """a Scottish mortsafe: an iron cage of spear-topped bars over a grave, long axis along y, base on z = 0.
    returns dict: root, lock (the padlock), shackle (raise its z 0.03 to open it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    m = M_IRONB; hx, hy = W_ / 2, L_ / 2
    for zz in (0.03, H_ * 0.52, H_):
        for sy in (-1, 1): box(f'{name}_rx{zz}{sy}', (W_ + 0.05, 0.045, 0.04), (0, hy * sy, zz), m, bv=0.004, parent=rt)
        for sx in (-1, 1): box(f'{name}_ry{zz}{sx}', (0.045, L_ + 0.05, 0.04), (hx * sx, 0, zz), m, bv=0.004, parent=rt)
    def bar(n_, x_, y_):
        tube(n_, [(x_, y_, 0.0), (x_, y_, H_ + 0.1)], 0.012, m, rt, seg=8)
        prim('cone', n_ + 'c', m, rt, loc=(x_, y_, H_ + 0.13), vertices=8, radius1=0.026, radius2=0.0, depth=0.07)
    nx = max(2, int(round(W_ / 0.12))); ny = max(3, int(round(L_ / 0.13)))
    for k in range(nx + 1):
        x_ = -hx + W_ * k / nx
        for sy in (-1, 1): bar(f'{name}_bx{k}{sy}', x_, hy * sy)
    for k in range(1, ny):
        y_ = -hy + L_ * k / ny
        for sx in (-1, 1): bar(f'{name}_by{k}{sx}', hx * sx, y_)
    for k in range(1, 6):                                   # the lid grid
        tube(f'{name}_gy{k}', [(-hx + W_ * k / 6, -hy, H_), (-hx + W_ * k / 6, hy, H_)], 0.01, m, rt, seg=6)
    for k in range(1, 9):
        tube(f'{name}_gx{k}', [(-hx, -hy + L_ * k / 9, H_), (hx, -hy + L_ * k / 9, H_)], 0.01, m, rt, seg=6)
    lk = empty(name + '_lk', rt, loc=(0, -hy - 0.05, H_ * 0.52 - 0.1))
    box(name + '_lkb', (0.1, 0.045, 0.09), (0, 0, 0), M_BRASS, bv=0.012, parent=lk)
    prim('cylinder', name + '_lkh', M_BLACK, lk, loc=(0, -0.024, -0.01), rot=(R(90), 0, 0), vertices=10, radius=0.008, depth=0.006)
    sh = empty(name + '_sh', lk, loc=(0, 0, 0.045))
    tube(name + '_shu', [(-0.03, 0, -0.03)] + [(-0.03 * math.cos(math.pi * k / 8), 0, 0.035 + 0.03 * math.sin(math.pi * k / 8)) for k in range(9)] + [(0.03, 0, -0.03)], 0.007, M_STEEL, sh, seg=8)
    return dict(root=rt, lock=lk, shackle=sh)


def coffin(name, parent, loc, s=1.0, rz=0.0, m=None):
    """a coffin about 1.9 long at s = 1, along x (head at +x), base on z = 0"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    out = [(-0.95, -0.17), (0.5, -0.28), (0.95, -0.2), (0.95, 0.2), (0.5, 0.28), (-0.95, 0.17)]
    slab_xy(name + '_bx', out, 0.0, 0.34, m or M_WOODDK, rt)
    slab_xy(name + '_ld', [(x_ * 1.025, y_ * 1.07) for x_, y_ in out], 0.34, 0.05, m or M_WOODDK, rt)
    for sx in (-0.5, 0.0, 0.5):
        for sy in (-1, 1): box(f'{name}_hd{sx}{sy}', (0.12, 0.02, 0.03), (sx, (0.26 if sx == 0.5 else 0.215 if sx == 0 else 0.19) * sy, 0.17), M_BRASS, parent=rt)
    return rt


def headstone(name, parent, loc, s, lines_, m=None, rz=0.0):
    """a round-topped headstone about 0.9 tall at s = 1, face toward -y; lines_ is the carved text"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_b', (0.56, 0.12, 0.62), (0, 0, 0.31), m or M_GRAVE, bv=0.012, parent=rt)
    slab_xz(name + '_t', [(0.28 * math.cos(math.pi * k / 24), 0.28 * math.sin(math.pi * k / 24)) for k in range(25)], -0.06, 0.12, m or M_GRAVE, rt).location = (0, 0, 0.6)
    if lines_: text3d(name + '_x', lines_, 0.075, (0, -0.062, 0.55), (R(90), 0, 0), M_INK, rt, extrude=0.002)
    return rt


def mound(name, parent, loc, s=1.0, L_=1.9, W_=0.7, H_=0.14, rz=0.0):
    """a grave's turf frame with a soil mound inside, long axis along y"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_t', (W_ + 0.5, L_ + 0.5, 0.05), (0, 0, 0.025), M_GRASS, bv=0.01, parent=rt)
    prim('uv_sphere', name + '_m', M_SOIL, rt, loc=(0, 0, 0.04), segments=32, ring_count=16, radius=1.0, scale=(W_ / 2, L_ / 2, H_))
    return rt


def shovel(name, parent, loc, s=1.0, rot=(0, 0, 0)):
    """a spade about 1 long at s = 1 along +z from the blade tip at the origin"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = rot
    box(name + '_bl', (0.2, 0.012, 0.26), (0, 0, 0.13), M_STEEL, bv=0.004, parent=rt)
    tube(name + '_h', [(0, 0, 0.24), (0, 0, 0.92)], 0.017, M_WOOD, rt, seg=10)
    box(name + '_g', (0.13, 0.03, 0.03), (0, 0, 0.94), M_WOOD, bv=0.006, parent=rt)
    return rt


def lantern(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_b', (0.12, 0.12, 0.02), (0, 0, 0.01), M_BLACK, parent=rt)
    prim('cylinder', name + '_g', M_LAMP, rt, loc=(0, 0, 0.09), vertices=16, radius=0.045, depth=0.14)
    for sx in (-1, 1):
        for sy in (-1, 1): tube(f'{name}_p{sx}{sy}', [(0.055 * sx, 0.055 * sy, 0.0), (0.055 * sx, 0.055 * sy, 0.17)], 0.005, M_BLACK, rt, seg=6)
    prim('cone', name + '_c', M_BLACK, rt, loc=(0, 0, 0.2), vertices=16, radius1=0.08, radius2=0.02, depth=0.06)
    tube(name + '_r', [(-0.03, 0, 0.23), (0, 0, 0.27), (0.03, 0, 0.23)], 0.004, M_BLACK, rt, seg=6)
    return rt


def handcart(name, parent, loc, s=1.0):
    """a two-wheeled handcart with a tied sack, about 0.9 long at s = 1, along x; returns (root, wheels)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_bd', (0.6, 0.4, 0.04), (0, 0, 0.3), M_WOOD, bv=0.006, parent=rt)
    for sy in (-1, 1): box(f'{name}_sd{sy}', (0.6, 0.02, 0.1), (0, 0.2 * sy, 0.37), M_WOOD, parent=rt)
    for sy in (-1, 1): tube(f'{name}_hn{sy}', [(-0.3, 0.17 * sy, 0.32), (-0.62, 0.17 * sy, 0.4)], 0.012, M_WOOD, rt, seg=8)
    W = []
    for sy in (-1, 1):
        w = empty(f'{name}_w{sy}', rt, loc=(0.1, 0.24 * sy, 0.2)); w.rotation_euler = (R(90), 0, 0)
        lathe(f'{name}_wr{sy}', [(0.17, -0.015), (0.2, -0.015), (0.2, 0.015), (0.17, 0.015)], 28, M_WOODDK, w)
        for k in range(6): tube(f'{name}_wsp{sy}{k}', [(0, 0, 0), (0.18 * math.cos(k * math.pi / 3), 0.18 * math.sin(k * math.pi / 3), 0)], 0.008, M_WOODDK, w, seg=6)
        W.append(w)
    prim('uv_sphere', name + '_sk', M_SACK, rt, loc=(0.02, 0, 0.46), segments=20, ring_count=12, radius=1.0, scale=(0.26, 0.15, 0.13))
    tube(name + '_tie', [(0.27, 0, 0.46), (0.33, 0, 0.5)], 0.02, M_SACK, rt, seg=8)
    return rt, W


def skeleton(name, parent, loc, s=1.0):
    """a museum skeleton standing on z = 0, about 1.7 tall at s = 1, facing -y"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); m = M_BONE
    def bone(n_, p0, p1, r_):
        tube(name + n_, [p0, p1], r_, m, rt, seg=10)
        for p_ in (p0, p1): prim('uv_sphere', name + n_ + str(p_), m, rt, loc=p_, segments=12, ring_count=8, radius=r_ * 1.55)
    prim('uv_sphere', name + '_sk', m, rt, loc=(0, 0.01, 1.6), segments=24, ring_count=16, radius=1.0, scale=(0.078, 0.095, 0.092))
    prim('uv_sphere', name + '_fc', m, rt, loc=(0, -0.03, 1.53), segments=20, ring_count=12, radius=1.0, scale=(0.062, 0.06, 0.06))
    box(name + '_jw', (0.075, 0.06, 0.035), (0, -0.04, 1.465), m, bv=0.015, parent=rt)
    for k in range(6): box(f'{name}_tt{k}', (0.009, 0.006, 0.014), (-0.025 + 0.01 * k, -0.071, 1.487), m, bv=0.002, parent=rt)
    box(name + '_tg', (0.06, 0.004, 0.003), (0, -0.069, 1.494), M_HOLE, parent=rt)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_ey{sx}', M_HOLE, rt, loc=(0.027 * sx, -0.074, 1.565), segments=12, ring_count=8, radius=0.019, scale=(1, 0.45, 0.9))
    prim('cone', name + '_ns', M_HOLE, rt, loc=(0, -0.086, 1.525), rot=(R(90), 0, 0), vertices=3, radius1=0.012, radius2=0.0, depth=0.006).rotation_euler = (R(90), 0, R(180))
    for k in range(18): prim('uv_sphere', f'{name}_vt{k}', m, rt, loc=(0, 0.02 + 0.01 * math.sin(k * 0.35), 0.98 + 0.026 * k), segments=10, ring_count=6, radius=0.017, scale=(1, 1, 0.7))
    for k in range(7):
        z_ = 1.36 - 0.045 * k; rw = 0.1 + 0.025 * math.sin(math.pi * (k + 1) / 8); rd = 0.07 + 0.015 * math.sin(math.pi * (k + 1) / 8)
        pts = [(rw * math.sin(a_), 0.03 - rd * math.cos(a_) + rd, z_ - 0.03 * abs(math.sin(a_))) for a_ in [math.pi * (j / 10 - 0.5) * 1.75 for j in range(11)]]
        pts = [(x_, y_ - 2 * rd + 0.03, z_) for x_, y_, z_ in pts]
        tube(f'{name}_rb{k}', pts, 0.008, m, rt, seg=6)
    box(name + '_st', (0.03, 0.02, 0.2), (0, -0.1, 1.27), m, bv=0.008, parent=rt)
    lathe(name + '_pv', [(0.03, 0.86), (0.13, 0.88), (0.14, 0.95), (0.11, 1.0), (0.04, 0.97)], 24, m, rt).scale = (1, 0.7, 1)
    for sx in (-1, 1):
        bone(f'_cl{sx}', (0.03 * sx, -0.05, 1.42), (0.17 * sx, -0.01, 1.43), 0.011)
        bone(f'_ua{sx}', (0.19 * sx, 0.0, 1.41), (0.23 * sx, 0.01, 1.12), 0.016)
        bone(f'_la{sx}', (0.23 * sx, 0.01, 1.12), (0.25 * sx, -0.04, 0.86), 0.012)
        prim('uv_sphere', f'{name}_hd{sx}', m, rt, loc=(0.255 * sx, -0.05, 0.8), segments=10, ring_count=6, radius=1.0, scale=(0.025, 0.015, 0.05))
        bone(f'_th{sx}', (0.09 * sx, 0.0, 0.88), (0.1 * sx, -0.01, 0.48), 0.02)
        bone(f'_sh{sx}', (0.1 * sx, -0.01, 0.48), (0.1 * sx, 0.0, 0.07), 0.015)
        prim('uv_sphere', f'{name}_ft{sx}', m, rt, loc=(0.1 * sx, -0.05, 0.03), segments=10, ring_count=6, radius=1.0, scale=(0.035, 0.08, 0.025))
    return rt


def phone(name, parent, loc, s=1.0, rx=R(-10)):
    """a big phone prop standing up, about 0.8 tall at s = 1, screen toward -y; returns the screen empty (text goes on it at y = -0.012)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    bd = empty(name + '_bd', rt, loc=(0, 0, 0.42)); bd.rotation_euler = (rx, 0, 0)
    box(name + '_c', (0.42, 0.04, 0.82), (0, 0, 0), M_BLACK, bv=0.05, parent=bd)
    box(name + '_s', (0.38, 0.01, 0.74), (0, -0.018, 0.0), M_SCREEN, bv=0.012, parent=bd)
    box(name + '_n', (0.1, 0.012, 0.02), (0, -0.02, 0.385), M_BLACK, bv=0.006, parent=bd)
    beam_between(name + '_k', (0, 0.25, 0.0), (0, 0.03, 0.3), 0.04, 0.02, M_BLACK, rt)
    return bd


def schoolhouse(name, parent, loc, s=1.0):
    """a little classical building model about 0.5 wide at s = 1, front toward -y, with a dark doorway"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_st', (0.56, 0.36, 0.04), (0, 0, 0.02), M_MARBLE, bv=0.004, parent=rt)
    box(name + '_w', (0.5, 0.3, 0.32), (0, 0.02, 0.2), M_WALLW, bv=0.004, parent=rt)
    for k in range(6): tube(f'{name}_col{k}', [(-0.22 + 0.088 * k, -0.15, 0.04), (-0.22 + 0.088 * k, -0.15, 0.36)], 0.014, M_MARBLE, rt, seg=10)
    box(name + '_en', (0.54, 0.05, 0.04), (0, -0.15, 0.38), M_MARBLE, parent=rt)
    slab_xz(name + '_pd', [(-0.28, 0.0), (0.28, 0.0), (0.0, 0.12)], -0.175, 0.05, M_MARBLE, rt).location = (0, 0, 0.4)
    box(name + '_rf', (0.52, 0.32, 0.03), (0, 0.04, 0.4), M_ROOF, parent=rt)
    box(name + '_dr', (0.09, 0.01, 0.16), (0, -0.131, 0.12), M_HOLE, parent=rt)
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

# ================================================================ set: a museum hall (x -4..39.2), the mortsafe story in exhibits along the back wall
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

# ================================================================ exhibit 0: a full-size grave; the mortsafe is already dropping onto it (x = 0)
X0, Y0 = 0.0, 3.55
platform(X0, 2.0, 3.0, Y0 + 0.2)
GR0 = mound('gr0', HALL, (X0, Y0, PLAT_Z), 1.0)
HS0 = headstone('hs0', HALL, (X0, Y0 + 1.35, PLAT_Z), 1.0, 'HERE LIES\n1826')
MS0 = mortsafe('ms0', HALL, (X0, Y0, 2.4), 1.0)
MS0_Z = PLAT_Z + 0.05
wall_sign('sg0', X0, 3.0, 'THE MORTSAFE', 2.0, 0.42, 0.17)
track_spot('e0', X0, (X0, Y0, 0.6), 1150, ang=46)
KEY0 = light_at('key0', 'AREA', (X0 - 1.8, Y0 - 2.2, 2.8), (X0, Y0, 0.6), 170, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 170))

# ================================================================ exhibit 1: the vampire myth - a phone post; a vampire in a little cage; MYTH (x = 3.8)
X1, Y1 = 3.8, 4.15
TOP1 = table('tab1', X1, Y1, 1.15, 0.8)
SCR1 = phone('ph1', HALL, (X1 - 0.27, Y1 + 0.02, TOP1), 0.95)
text3d('ph1h', '@history_posts', 0.026, (0, -0.026, 0.3), (R(90), 0, 0), M_GREY, SCR1, extrude=0.0005)
POST1 = text3d('ph1t', 'THESE GRAVE\nCAGES KEPT\nVAMPIRES IN!', 0.046, (0, -0.026, 0.08), (R(90), 0, 0), M_INK, SCR1, extrude=0.0008); hide(POST1)
HEART1 = text3d('ph1l', '\u2665  \u2665  \u2665', 0.05, (0, -0.026, -0.2), (R(90), 0, 0), M_STAMP, SCR1, extrude=0.0008); hide(HEART1)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.12, (0, -0.03, -0.02), (R(90), 0, 0), M_STAMP, SCR1, rz=R(-12))
mound('gr1', HALL, (X1 + 0.29, Y1 + 0.02, TOP1), 0.36)
MS1 = mortsafe('ms1', HALL, (X1 + 0.29, Y1 + 0.02, TOP1 + 0.018), 0.36)
VAMP1 = figure('vamp1', 'vampire', M_HAT, (X1 + 0.29, Y1 - 0.05, TOP1 + 0.04), 2.4); hide(VAMP1)
track_spot('e1', X1, (X1, Y1, 1.15), 1000, ang=44)

# ================================================================ exhibit 2: keep the living OUT; the early 1800s - doctors needed bodies to study (x = 7.4)
X2, Y2 = 7.4, 4.1
TOP2 = table('tab2', X2, Y2, 1.6, 0.8)
mound('gr2', HALL, (X2 - 0.45, Y2 + 0.05, TOP2), 0.26)
mortsafe('ms2', HALL, (X2 - 0.45, Y2 + 0.05, TOP2 + 0.015), 0.28)
ROB2 = figure('rob2', 'robber', M_COAT[1], (X2 - 0.72, Y2 - 0.08, TOP2), 2.1, rz=R(-55))
SHV2 = shovel('shv2', HALL, (X2 - 0.62, Y2 - 0.12, TOP2 + 0.02), 0.28, (0, R(28), 0))
ATAB2 = (X2 + 0.32, Y2 + 0.05)
box('atab2', (0.42, 0.2, 0.12), (ATAB2[0], ATAB2[1], TOP2 + 0.06), M_WOODDK, bv=0.006, parent=HALL)
prim('uv_sphere', 'sheet2', M_SHEET, HALL, loc=(ATAB2[0], ATAB2[1], TOP2 + 0.125), segments=24, ring_count=12, radius=1.0, scale=(0.19, 0.075, 0.03))
DOC2 = figure('doc2', 'doctor', M_HAT, (ATAB2[0] + 0.02, Y2 + 0.2, TOP2), 2.0)
STU2 = [hide(figure(f'stu2{k}', 'man', M_COAT[k % 4], (ATAB2[0] + dx, Y2 + dy, TOP2), 1.75, rz=R(rz_))) for k, (dx, dy, rz_) in enumerate(((-0.25, -0.1, -40), (0.26, -0.12, 40), (-0.16, 0.22, -15), (0.2, 0.2, 15)))]
YEAR2 = hide(wall_sign('sg2', X2 + 0.3, 1.95, 'EARLY 1800s', 1.3, 0.36, 0.15))
track_spot('e2', X2, (X2, Y2, 0.95), 950, ang=48)

# ================================================================ exhibit 3: the law gave them very few - mostly hanged criminals (x = 11.0)
X3, Y3 = 11.0, 4.05
platform(X3 - 0.28, 0.9)
box('lect3', (0.5, 0.4, 0.95), (X3 - 0.28, 4.05, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK3 = empty('bk3', HALL, loc=(X3 - 0.28, 4.05, PLAT_Z + 1.0)); BK3.rotation_euler = (R(32), 0, 0); BK3.scale = (1.6, 1.6, 1.6)
box('bk3sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK3)
for s_ in (-1, 1):
    box(f'bk3c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_WOODDK, bv=0.003, parent=BK3)
    box(f'bk3p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PARCH, parent=BK3)
text3d('bk3t', 'THE\nLAW', 0.03, (-0.1, 0.05, 0.0295), (0, 0, 0), M_INK, BK3, extrude=0.0005)
for k in range(4): box(f'bk3la{k}', (0.13, 0.006, 0.001), (-0.1, -0.04 - 0.02 * k, 0.029), M_GREY, parent=BK3)
text3d('bk3u', 'BODIES FOR\nDOCTORS:', 0.02, (0.1, 0.07, 0.0295), (0, 0, 0), M_INK, BK3, extrude=0.0005)
HANG3 = text3d('bk3h', 'HANGED\nCRIMINALS', 0.022, (0.1, -0.04, 0.0295), (0, 0, 0), M_STAMP, BK3, extrude=0.0005); hide(HANG3)
TOP3 = table('tab3', X3 + 0.36, Y3 + 0.05, 0.62, 0.7)
COF3 = hide(coffin('cof3', HALL, (X3 + 0.36, Y3 - 0.17, TOP3), 0.15))
DOCS3 = [hide(figure(f'dq3{k}', 'doctor' if k % 2 == 0 else 'man', M_HAT if k % 2 == 0 else M_COAT[k % 4], (X3 + 0.13 + 0.115 * k, Y3 + 0.1 + 0.05 * (k % 2), TOP3), 1.6)) for k in range(5)]
track_spot('e3', X3, (X3, Y3, 1.0), 1000, ang=48)

# ================================================================ exhibit 4: night - grave robbers dig up a fresh grave; the cart (x = 14.6)
X4, Y4 = 14.6, 4.2
box('cab4', (1.7, 1.1, 0.8), (X4, Y4, 0.4), M_WOODDK, bv=0.01, parent=HALL)
CTOP4 = 0.8
box('cab4bk', (1.7, 0.06, 1.3), (X4, Y4 + 0.52, CTOP4 + 0.65), M_NIGHT, parent=HALL)
for sx in (-1, 1): box(f'cab4s{sx}', (0.06, 1.1, 1.3), (X4 + 0.82 * sx, Y4, CTOP4 + 0.65), M_WOODDK, bv=0.006, parent=HALL)
box('cab4t', (1.7, 1.1, 0.06), (X4, Y4, CTOP4 + 1.3), M_WOODDK, bv=0.006, parent=HALL)
box('cab4f', (1.6, 1.0, 0.04), (X4, Y4, CTOP4 + 0.02), M_SOIL, parent=HALL)
prim('cylinder', 'moon4', M_MOON, HALL, loc=(X4 + 0.45, Y4 + 0.48, CTOP4 + 1.0), rot=(R(90), 0, 0), vertices=40, radius=0.13, depth=0.01)
for k in range(22): prim('uv_sphere', f'star4{k}', M_MOON, HALL, loc=(X4 - 0.75 + 1.5 * h1(k), Y4 + 0.485, CTOP4 + 0.55 + 0.7 * h1(k + 40)), segments=6, ring_count=4, radius=0.006 + 0.004 * h1(k + 7))
headstone('hs4', HALL, (X4 - 0.05, Y4 + 0.3, CTOP4 + 0.04), 0.34, '')
box('hole4', (0.26, 0.5, 0.01), (X4 - 0.05, Y4 + 0.0, CTOP4 + 0.041), M_PIT, parent=HALL)
PILE4 = prim('uv_sphere', 'pile4', M_SOIL, HALL, loc=(X4 + 0.28, Y4 + 0.02, CTOP4 + 0.04), segments=24, ring_count=12, radius=1.0, scale=(0.16, 0.2, 0.09))
ROB4 = [figure('rob4a', 'robber', M_COAT[1], (X4 - 0.28, Y4 - 0.1, CTOP4 + 0.04), 2.3, rz=R(-60)), figure('rob4b', 'robber', M_COAT[3], (X4 + 0.12, Y4 - 0.18, CTOP4 + 0.04), 2.3, rz=R(30))]
SHV4 = shovel('shv4', HALL, (X4 - 0.12, Y4 - 0.05, CTOP4 + 0.05), 0.3, (0, R(-25), 0))
LANT4 = lantern('lant4', HALL, (X4 - 0.42, Y4 - 0.28, CTOP4 + 0.04), 0.7)
LL4 = light_at('lamp4', 'POINT', (X4 - 0.42, Y4 - 0.28, CTOP4 + 0.2), (X4, Y4, CTOP4), 14, (1.0, 0.6, 0.25), 0.03); MUSEUM_LIGHTS.append((LL4, 14))
NL4 = light_at('night4', 'AREA', (X4 + 0.3, Y4 - 0.2, CTOP4 + 1.2), (X4, Y4, CTOP4), 55, (0.45, 0.6, 1.0), 0.8); MUSEUM_LIGHTS.append((NL4, 55))
CART4, WH4 = handcart('cart4', HALL, (X4 + 0.48, Y4 - 0.22, CTOP4 + 0.04), 0.36)
CART4_X = X4 + 0.48
track_spot('e4', X4, (X4, Y4, 1.1), 420, ang=40)

# ================================================================ exhibit 5: families fought back - a cutaway grave; the cage comes down and is locked (x = 18.2)
X5, Y5 = 18.2, 4.1
box('cut5base', (1.76, 0.86, 0.25), (X5, Y5, 0.125), M_WOODDK, bv=0.01, parent=HALL)
box('cut5bk', (1.7, 0.55, 0.62), (X5, Y5 + 0.125, 0.56), M_SOIL, parent=HALL)                       # the soil, cut open at the front
box('cut5tp', (1.7, 0.25, 0.14), (X5, Y5 - 0.275, 0.8), M_SOIL, parent=HALL)
box('cut5bt', (1.7, 0.25, 0.08), (X5, Y5 - 0.275, 0.29), M_SOIL, parent=HALL)
for sx in (-1, 1): box(f'cut5sd{sx}', (0.37, 0.25, 0.4), (X5 + 0.665 * sx, Y5 - 0.275, 0.53), M_SOIL, parent=HALL)
TOP5 = 0.87
coffin('cof5', HALL, (X5, Y5 - 0.27, 0.335), 0.42)
CUTL5 = light_at('cut5l', 'AREA', (X5, Y5 - 0.75, 0.6), (X5, Y5 - 0.2, 0.5), 22, (1.0, 0.85, 0.65), 0.5); MUSEUM_LIGHTS.append((CUTL5, 22))
box('cut5g', (1.7, 0.8, 0.04), (X5, Y5, TOP5 + 0.02), M_GRASS, bv=0.006, parent=HALL)
prim('uv_sphere', 'cut5m', M_SOIL, HALL, loc=(X5, Y5 - 0.05, TOP5 + 0.04), segments=24, ring_count=12, radius=1.0, scale=(0.38, 0.14, 0.04))
headstone('hs5', HALL, (X5 + 0.62, Y5 - 0.05, TOP5 + 0.04), 0.32, '', rz=R(-90))
FAM5 = [figure('fam5a', 'man', M_COAT[0], (X5 - 0.74, Y5 - 0.02, TOP5 + 0.04), 2.2, rz=R(-20)), figure('fam5b', 'lady', M_DRESS[4], (X5 - 0.6, Y5 + 0.12, TOP5 + 0.04), 2.2, rz=R(-20)),
        figure('fam5c', 'lady', M_DRESS[2], (X5 - 0.6, Y5 - 0.14, TOP5 + 0.04), 1.5, rz=R(-20))]
for o_ in FAM5: hide(o_)
MS5 = mortsafe('ms5', HALL, (X5 + 0.02, Y5 - 0.05, TOP5 + 0.045), 0.42, rz=R(90))
MS5_Z = TOP5 + 0.045
MS5['lock'].location = (-0.475 - 0.05, 0, 1.05 * 0.52 - 0.1); MS5['lock'].rotation_euler = (0, 0, R(-90))     # the padlock on the long side, facing us
track_spot('e5', X5, (X5, Y5, 0.9), 1000, ang=46)

# ================================================================ exhibit 6: six weeks; the cage is dug up and rented to the next family (x = 21.8)
X6, Y6 = 21.8, 4.1
TOP6 = table('tab6', X6, Y6, 1.5, 0.8)
GA6, GB6 = Vector((X6 - 0.38, Y6 + 0.05, TOP6)), Vector((X6 + 0.38, Y6 + 0.05, TOP6))
for k, g_ in enumerate((GA6, GB6)):
    mound(f'gr6{k}', HALL, tuple(g_), 0.27); headstone(f'hs6{k}', HALL, (g_.x, g_.y + 0.36, TOP6), 0.26, '')
MS6 = mortsafe('ms6', HALL, tuple(GA6 + Vector((0, 0, 0.015))), 0.28)
FAMB6 = hide(figure('fam6', 'lady', M_DRESS[0], (GB6.x - 0.24, GB6.y - 0.12, TOP6), 1.9))
DOC6 = figure('doc6', 'doctor', M_HAT, (GA6.x + 0.25, GA6.y - 0.16, TOP6), 1.9); DOC6_0 = Vector(DOC6.location)
TAG6 = empty('tag6', HALL); box('tag6p', (0.14, 0.004, 0.07), (0, 0, 0), M_TAG, bv=0.004, parent=TAG6)
text3d('tag6t', 'FOR RENT', 0.022, (0, -0.004, 0), (R(90), 0, 0), M_INK, TAG6, extrude=0.0005); hide(TAG6)
CAL6 = empty('cal6', HALL, loc=(X6, 5.36, 1.95))
box('cal6b', (0.7, 0.02, 0.5), (0, 0, 0), M_PAPER, bv=0.005, parent=CAL6); box('cal6f', (0.74, 0.016, 0.54), (0, 0.006, 0), M_WOODDK, bv=0.005, parent=CAL6)
box('cal6r', (0.7, 0.012, 0.1), (0, -0.012, 0.2), M_RED, parent=CAL6)
WK6 = [hide(text3d(f'cal6w{k}', f'WEEK {k + 1}', 0.12, (0, -0.016, -0.05), (R(90), 0, 0), M_INK, CAL6, extrude=0.002)) for k in range(6)]
track_spot('e6', X6, (X6, Y6, 1.1), 1000, ang=50)

# ================================================================ exhibit 7: the twist - Burke and Hare never dug a grave; 1828; the tally to 16; coins (x = 25.4)
X7, Y7 = 25.4, 4.1
lathe('ped7', [(0.0, 0.0), (0.32, 0.0), (0.32, 0.06), (0.27, 0.1), (0.25, 0.8), (0.3, 0.84), (0.3, 0.9), (0.0, 0.9)], 40, M_MARBLE, HALL, loc=(X7 - 0.2, Y7, 0))
TOP7 = 0.9
BH7 = [figure('burke7', 'man', M_COAT[0], (X7 - 0.31, Y7, TOP7), 3.0, rz=R(-10)), figure('hare7', 'man', M_COAT[2], (X7 - 0.09, Y7 + 0.02, TOP7), 3.0, rz=R(12))]
box('ped7p', (0.4, 0.012, 0.07), (X7 - 0.2, Y7 - 0.265, 0.72), M_GILT, bv=0.003, parent=HALL)
text3d('ped7t', 'BURKE & HARE', 0.034, (X7 - 0.2, Y7 - 0.273, 0.72), (R(90), 0, 0), M_INK, HALL, extrude=0.001)
SHV7 = shovel('shv7', HALL, (X7 + 0.3, Y7 - 0.05, 0.0), 1.0, (R(-4), R(-14), 0))
XM7 = empty('xm7', HALL, loc=(X7 + 0.24, Y7 - 0.22, 0.55))
for sg in (-1, 1): box(f'xm7{sg}', (0.05, 0.03, 0.6), (0, 0, 0), M_STAMP, bv=0.01, rot=(0, R(38 * sg), 0), parent=XM7)
hide(XM7)
BD7 = empty('bd7', HALL, loc=(X7 + 0.05, 5.36, 2.05))
box('bd7b', (1.2, 0.02, 0.7), (0, 0, 0), M_CHALKB, bv=0.006, parent=BD7); box('bd7f', (1.26, 0.016, 0.76), (0, 0.006, 0), M_WOODDK, bv=0.006, parent=BD7)
TALLY7 = []
for k in range(16):
    g_, j_ = divmod(k, 5)
    gx = -0.42 + 0.27 * g_
    if j_ < 4: TALLY7.append(chalk_line(f'ty7{k}', (gx + 0.04 * j_, -0.17), (gx + 0.04 * j_, 0.13), BD7, th=0.014))
    else: TALLY7.append(chalk_line(f'ty7{k}', (gx - 0.03, -0.12), (gx + 0.15, 0.08), BD7, th=0.014))
for pv in TALLY7: pv.location.y = -0.012
YEAR7 = hide(wall_sign('sg7', X7 + 0.05, 2.65, '1828', 0.8, 0.32, 0.18))
COINS7 = []
for k in range(7):
    COINS7.append(hide(prim('cylinder', f'coin7{k}', M_COIN, HALL, loc=(X7 + 0.12 + 0.05 * (k % 2), Y7 - 0.25, TOP7 + 0.008 + 0.013 * k), vertices=24, radius=0.032, depth=0.011)))
track_spot('e7', X7, (X7, Y7, 1.2), 1000, ang=50)

# ================================================================ exhibit 8: Burke hanged (the newspaper); his body given to the medical school (x = 29.0)
X8, Y8 = 29.0, 4.1
BD8 = easel('eas8', X8 - 0.38, Y8 - 0.1, 0.5, 0.66, 1.2)
text3d('eas8m', 'NEWS', 0.07, (0, -0.008, 0.24), (R(90), 0, 0), M_INK, BD8, extrude=0.001)
box('eas8r', (0.44, 0.004, 0.006), (0, -0.008, 0.19), M_INK, parent=BD8)
HEAD8 = text3d('eas8h', 'BURKE\nHANGED', 0.075, (0, -0.008, 0.06), (R(90), 0, 0), M_INK, BD8, extrude=0.001); hide(HEAD8)
text3d('eas8d', 'JANUARY 1829', 0.03, (0, -0.008, -0.12), (R(90), 0, 0), M_GREY, BD8, extrude=0.001)
for k in range(4): box(f'eas8l{k}', (0.38, 0.004, 0.008), (0, -0.008, -0.18 - 0.025 * k), M_GREY, parent=BD8)
TOP8 = table('tab8', X8 + 0.3, Y8, 0.85, 0.7)
SCH8 = schoolhouse('sch8', HALL, (X8 + 0.42, Y8 + 0.1, TOP8), 0.8)
text3d('sch8t', 'MEDICAL SCHOOL', 0.024, (X8 + 0.42, Y8 + 0.1 - 0.165, TOP8 + 0.335), (R(90), 0, 0), M_INK, HALL, extrude=0.0005)
COF8 = hide(coffin('cof8', HALL, (X8 + 0.05, Y8 - 0.12, TOP8), 0.1))
COF8_A, COF8_B = Vector((X8 + 0.02, Y8 - 0.16, TOP8)), Vector((X8 + 0.42, Y8 - 0.02, TOP8))
track_spot('e8', X8, (X8, Y8, 1.1), 1000, ang=48)

# ================================================================ exhibit 9: 1832 - the new law PASSED; the cages not needed (x = 32.6)
X9, Y9 = 32.6, 4.1
platform(X9 - 0.3, 0.9)
box('lect9', (0.5, 0.4, 0.95), (X9 - 0.3, 4.05, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK9 = empty('bk9', HALL, loc=(X9 - 0.3, 4.05, PLAT_Z + 1.0)); BK9.rotation_euler = (R(32), 0, 0); BK9.scale = (1.6, 1.6, 1.6)
box('bk9sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK9)
for s_ in (-1, 1):
    box(f'bk9c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_WOODDK, bv=0.003, parent=BK9)
    box(f'bk9p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PARCH, parent=BK9)
text3d('bk9t', 'NEW LAW\n1832', 0.026, (-0.1, 0.05, 0.0295), (0, 0, 0), M_INK, BK9, extrude=0.0005)
text3d('bk9u', 'BODIES FOR\nDOCTORS\nTHE LEGAL WAY', 0.018, (0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK9, extrude=0.0005)
STAMP9 = empty('stamp9', BK9, loc=(0.1, -0.06, 0.034)); STAMP9.rotation_euler = (0, 0, R(10))
text3d('stamp9t', 'PASSED', 0.042, (0, 0, 0), (0, 0, 0), M_STAMP, STAMP9, extrude=0.002); hide(STAMP9)
YEAR9 = hide(wall_sign('sg9', X9, 2.35, '1832', 0.9, 0.36, 0.2))
TOP9 = table('tab9', X9 + 0.45, Y9 + 0.05, 0.6, 0.6, 0.7)
mound('gr9', HALL, (X9 + 0.45, Y9 + 0.05, TOP9), 0.26)
MS9 = mortsafe('ms9', HALL, (X9 + 0.45, Y9 + 0.05, TOP9 + 0.015), 0.28)
MS9_0 = Vector((X9 + 0.45, Y9 + 0.05, TOP9 + 0.015))
track_spot('e9', X9, (X9, Y9, 1.1), 1000, ang=48)

# ================================================================ exhibit 10: the payoff - Burke's skeleton in a glass case, still on display (x = 36.2)
X10, Y10 = 36.2, 4.3
box('case10b', (0.9, 0.7, 0.3), (X10, Y10, 0.15), M_WOODDK, bv=0.01, parent=HALL)
box('case10t', (0.9, 0.7, 0.06), (X10, Y10, 2.13), M_WOODDK, bv=0.01, parent=HALL)
box('case10g', (0.86, 0.66, 1.8), (X10, Y10, 1.2), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case10p{sx}{sy}', (0.04, 0.04, 1.8), (X10 + 0.43 * sx, Y10 + 0.33 * sy, 1.2), M_GILT, parent=HALL)
box('case10bk', (0.84, 0.02, 1.78), (X10, Y10 + 0.32, 1.2), M_VELVET, parent=HALL)
SKEL10 = skeleton('sk10', HALL, (X10, Y10, 0.3), 0.98)
tube('sk10st', [(X10, Y10 + 0.12, 0.3), (X10, Y10 + 0.12, 1.25), (X10, Y10 + 0.02, 1.3)], 0.008, M_STEEL, HALL, seg=8)
box('case10pl', (0.42, 0.012, 0.08), (X10, Y10 - 0.356, 0.17), M_GILT, bv=0.003, parent=HALL)
text3d('case10pt', 'WILLIAM BURKE', 0.036, (X10, Y10 - 0.364, 0.17), (R(90), 0, 0), M_INK, HALL, extrude=0.001)
track_spot('e10', X10, (X10, Y10, 1.2), 260, ang=40)
CASEL10 = light_at('case10l', 'SPOT', (X10, Y10 - 1.1, 2.7), (X10, Y10, 1.15), 0.0, (1.0, 0.95, 0.85), 0.1); CASEL10.data.spot_size = R(32); CASEL10.data.spot_blend = 0.5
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
CK = [
    key(0.0, (X0 + 0.55, Y0 - 2.1, 3.05), (X0, Y0 - 0.1, 2.95), 30),                         # the cage is already dropping: we ride down with it
    key(T_DROP, (X0 + 0.5, Y0 - 2.75, 1.55), (X0, Y0 + 0.15, 0.62), 30),
    key(T_DROP + 0.3, (X0 + 0.5, Y0 - 2.78, 1.55), (X0, Y0 + 0.15, 0.62), 30),
    key(T_NAME0 + 0.1, (X0 + 0.35, Y0 - 3.1, 1.95), (X0, Y0 + 0.2, 1.3), 30),                # ease back: the whole grave and the sign
    key(B[1] - 0.15, (X0 + 0.32, Y0 - 3.15, 1.95), (X0, Y0 + 0.2, 1.31), 30),
    key(B[1] + 0.75, (X1 + 0.01, Y1 - 1.64, 1.38), (X1 + 0.01, Y1, 1.17), 28),                                # the phone post and the little vampire cage
    key(B[2] - 0.15, (X1 + 0.04, Y1 - 1.61, 1.38), (X1 + 0.02, Y1, 1.17), 28),
    key(B[2] + 0.6, (X2 - 0.45, Y2 - 1.05, TOP2 + 0.42), (X2 - 0.45, Y2, TOP2 + 0.15), 28),   # the robber's spade hits the cage
    key(T_Y1800 - 0.3, (X2 - 0.43, Y2 - 1.03, TOP2 + 0.42), (X2 - 0.45, Y2, TOP2 + 0.15), 28),
    key(T_Y1800 + 0.5, (X2 + 0.2, Y2 - 1.3, TOP2 + 0.52), (X2 + 0.2, Y2, TOP2 + 0.32), 28),  # EARLY 1800s: the doctor and the students
    key(B[3] - 0.15, (X2 + 0.23, Y2 - 1.27, TOP2 + 0.52), (X2 + 0.21, Y2, TOP2 + 0.32), 28),
    key(B[3] + 0.7, (X3 + 0.04, Y3 - 1.45, 1.85), (X3 + 0.04, Y3, 1.0), 26),                     # the law book; one coffin, many doctors
    key(B[4] - 0.15, (X3 + 0.07, Y3 - 1.42, 1.85), (X3 + 0.05, Y3, 1.0), 26),
    key(B[4] + 0.7, (X4 + 0.02, Y4 - 1.6, 1.3), (X4 + 0.02, Y4, 1.1), 32),                  # night: the grave robbers
    key(B[5] - 0.15, (X4 + 0.05, Y4 - 1.56, 1.3), (X4 + 0.03, Y4, 1.1), 32),
    key(B[5] + 0.7, (X5 - 0.05, Y5 - 2.0, 1.2), (X5 - 0.05, Y5, 0.85), 26),                                # the cutaway grave; the cage is locked on
    key(B[6] - 0.15, (X5 - 0.02, Y5 - 1.96, 1.2), (X5 - 0.04, Y5, 0.85), 26),
    key(B[6] + 0.7, (X6, Y6 - 1.7, 1.45), (X6, Y6, 1.2), 28),                                  # six weeks; rented to the next family
    key(B[7] - 0.15, (X6 + 0.03, Y6 - 1.67, 1.45), (X6 + 0.01, Y6, 1.2), 28),
    key(B[7] + 0.7, (X7 + 0.0, Y7 - 1.7, 1.15), (X7 + 0.0, Y7, 0.85), 28),                     # the twist: Burke and Hare, the clean spade
    key(T_Y1828 - 0.4, (X7 + 0.03, Y7 - 1.67, 1.15), (X7 + 0.01, Y7, 0.85), 28),
    key(T_Y1828 + 0.35, (X7, Y7 - 1.6, 1.6), (X7 + 0.02, 5.3, 1.9), 26),                       # 1828 and the tally to sixteen
    key(B[9] - 0.15, (X7 + 0.03, Y7 - 1.57, 1.6), (X7 + 0.03, 5.3, 1.9), 26),
    key(B[9] + 0.7, (X8 + 0.05, Y8 - 1.8, 1.4), (X8 + 0.05, Y8, 1.08), 26),                    # BURKE HANGED; to the medical school
    key(B[10] - 0.15, (X8 + 0.08, Y8 - 1.77, 1.4), (X8 + 0.06, Y8, 1.08), 26),
    key(B[10] + 0.7, (X9 - 0.03, Y9 - 1.85, 1.6), (X9 - 0.03, Y9, 1.38), 26),                     # 1832: PASSED; the cage not needed
    key(B[11] - 0.15, (X9, Y9 - 1.82, 1.6), (X9 - 0.02, Y9, 1.38), 26),
    key(B[11] + 0.7, (X10, Y10 - 1.95, 1.3), (X10, Y10, 1.15), 28),                            # the case lights up: Burke's skeleton
    key(TOTAL, (X10, Y10 - 1.6, 1.45), (X10, Y10, 1.3), 28),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)
FAR = Vector((0, 0, -60))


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


def drop(t, t_land, z_top, z_rest, t0=None, amp=0.03):
    """falling from z_top (already moving if t0 is None: starts at t = 0), landing at t_land; a small bounce"""
    t0 = 0.0 if t0 is None else t0
    if t < t0: return z_top
    if t < t_land:
        u = (t - t0) / (t_land - t0); return z_top - (z_top - z_rest) * (0.3 * u + 0.7 * u * u)
    d = t - t_land; return z_rest + amp * abs(math.sin(d * 22)) * math.exp(-d * 9)


def hop(t, t0, h=0.02, n=1.0):
    d = t - t0; return h * abs(math.sin(d * 9)) * math.exp(-d * 3.5) if 0 < d < 1.6 * n else 0.0


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e                         # steady museum light, no flicker
    LL4.data.energy = 14 * (1 + 0.12 * wob(t, 6.0, 2.0))                    # (but the robbers' lantern flickers)
    # ---- exhibit 0: the cage drops over the grave
    MS0['root'].location.z = drop(t, T_DROP, 2.4, MS0_Z, None, 0.035)
    # ---- exhibit 1: the post; the hearts; the vampire in the cage rattles; MYTH; the vampire is gone on 'wrong'
    POST1.scale = (pop(t, T_ONLINE, 0.25, 0.25),) * 3; HEART1.scale = (pop(t, T_ONLINE + 1.1, 0.25, 0.35),) * 3
    vs = pop(t, T_VAMP - 0.1, 0.25, 0.3) * unpop(t, T_WRONG + 0.05, 0.3)
    VAMP1.scale = (2.4 * vs,) * 3
    d = t - T_VAMP; VAMP1.rotation_euler = (0, R(7) * math.sin(d * 34) * math.exp(-d * 2.5) if d > 0 else 0.0, 0)
    VAMP1.location.z = TOP1 + 0.04 + hop(t, T_VAMP + 0.1, 0.012)
    STAMP1.scale = slam(t, T_MYTH)
    # ---- exhibit 2: the robber's spade clangs off the cage; EARLY 1800s; the students crowd round the doctor
    sw = sum(math.exp(-((t - (T_LIVING - 0.25 + 0.45 * k)) / 0.09) ** 2) for k in range(2))
    SHV2.rotation_euler = (0, R(28) - R(40) * sw, 0); ROB2.location.z = TOP2 + 0.5 * hop(t, T_LIVING + 0.05, 0.02)
    YEAR2.scale = (pop(t, T_Y1800, 0.25, 0.25),) * 3
    for k, o in enumerate(STU2): o.scale = (1.75 * pop(t, T_DOCS - 0.1 + 0.12 * k, 0.22, 0.3),) * 3
    DOC2.location.z = TOP2 + hop(t, T_STUDY, 0.015)
    # ---- exhibit 3: the doctors line up; one coffin on 'few'; HANGED CRIMINALS on the page
    for k, o in enumerate(DOCS3):
        o.scale = (1.6 * pop(t, T_LAW + 0.1 * k, 0.22, 0.3),) * 3; o.location.z = TOP3 + hop(t, T_FEW + 0.35 + 0.07 * k, 0.012)
    COF3.scale = (0.17 * pop(t, T_FEW - 0.05, 0.25, 0.3),) * 3
    HANG3.scale = (pop(t, T_HANGED, 0.25, 0.3),) * 3
    # ---- exhibit 4: the spade digs, the pile grows; the cart rolls off with the sack
    dg = smooth(B[4] - 0.3, B[4], t) * (1 - smooth(T_NIGHT + 0.3, T_NIGHT + 0.6, t))
    SHV4.rotation_euler = (0, R(-25) + R(22) * dg * math.sin(t * 7.5), 0); SHV4.location.z = CTOP4 + 0.05 + 0.04 * dg * max(0.0, math.sin(t * 7.5 + 1.0))
    for k, o in enumerate(ROB4): o.location.z = CTOP4 + 0.04 + 0.006 * dg * abs(math.sin(t * 7.5 + k))
    PILE4.scale = (0.16, 0.2, 0.05 + 0.05 * smooth(B[4], T_NIGHT + 0.3, t))
    cx = 0.38 * smooth(T_SOLD4, T_SOLD4 + 1.0, t); CART4.location.x = CART4_X + cx
    for w in WH4: w.rotation_euler = (R(90), -cx / 0.072, 0)
    # ---- exhibit 5: the family; the cage drops on and the padlock snaps shut
    for k, o in enumerate(FAM5): o.scale = ((2.2 if k < 2 else 1.5) * pop(t, T_FAMS + 0.12 * k, 0.22, 0.3),) * 3
    MS5['root'].location.z = drop(t, T_LOCKED + 0.02, MS5_Z + 1.5, MS5_Z, T_LOCKED - 0.4, 0.02)
    MS5['root'].scale = ((0.42 if t >= T_LOCKED - 0.4 else 1e-4),) * 3                       # out of sight until it drops
    MS5['shackle'].location.z = 0.045 + 0.035 * (1 - smooth(T_CAGE5 - 0.05, T_CAGE5 + 0.03, t))
    # ---- exhibit 6: the calendar runs to WEEK 6; the cage is dug up and carried to the next grave; FOR RENT; the next family
    wk = 0 if t < T_WEEKS - 0.25 else min(5, int((t - (T_WEEKS - 0.25)) / 0.17) + 1)
    for k, o in enumerate(WK6): o.scale = (1.0 if k == wk else 1e-4,) * 3
    mv = smooth(T_DUG6 + 0.1, T_RENTED + 0.05, t); up = smooth(T_DUG6 - 0.15, T_DUG6 + 0.15, t) * (1 - smooth(T_RENTED - 0.15, T_RENTED + 0.05, t))
    MS6['root'].location = GA6.lerp(GB6, mv) + Vector((0, 0, 0.015 + 0.22 * up + 0.08 * math.sin(math.pi * mv)))
    MS6['root'].rotation_euler = (0, R(6) * math.sin(math.pi * mv), 0)
    TAG6.location = (GB6.x + 0.06, GB6.y - 0.32, TOP6 + 0.17); TAG6.rotation_euler = (0, R(6) * math.sin(t * 3), 0)
    TAG6.scale = (pop(t, T_RENTED + 0.05, 0.25, 0.35),) * 3
    FAMB6.scale = (1.9 * pop(t, T_NEXT, 0.22, 0.3),) * 3
    tr = smooth(T_NOUSE + 0.05, T_NOUSE + 0.4, t); wk_ = smooth(T_NOUSE + 0.35, T_NOUSE + 1.0, t)        # the doctor gives up on this grave and walks off
    DOC6.rotation_euler = (0, 0, R(160) * tr); DOC6.location = DOC6_0 + Vector((0.12 * wk_, 0.12 * wk_, hop(t, T_NOUSE, 0.015) + 0.006 * abs(math.sin(t * 16)) * (wk_ * (1 - wk_) * 4)))
    DOC6.scale = (1.9 * unpop(t, T_NOUSE + 0.85, 0.25),) * 3
    # ---- exhibit 7: Burke and Hare; the red X over the clean spade on 'never'; 1828; the tally to 16; coins on 'sold'
    for k, o in enumerate(BH7): o.location.z = TOP7 + hop(t, T_FAMOUS + 0.1 * k, 0.02)
    XM7.scale = slam(t, T_NEVER)
    YEAR7.scale = (pop(t, T_Y1828, 0.25, 0.25),) * 3
    for k, pv in enumerate(TALLY7):
        t0 = T_BH + (T_SIXTEEN + 0.3 - T_BH) * k / 16; pv.scale = (max(1e-4, smooth(t0, t0 + 0.08, t)), 1, 1)
    for k, o in enumerate(COINS7): o.scale = (pop(t, T_SOLD8 + 0.06 * k, 0.15, 0.25),) * 3
    # ---- exhibit 8: BURKE HANGED; the coffin slides into the medical school
    HEAD8.scale = (pop(t, T_HANG9, 0.25, 0.3),) * 3
    cs = smooth(T_GIVEN, T_SCHOOL + 0.15, t)
    COF8.location = COF8_A.lerp(COF8_B, cs); COF8.rotation_euler = (0, 0, R(35) * cs)
    COF8.scale = (0.1 * pop(t, T_GIVEN - 0.3, 0.22, 0.3) * unpop(t, T_SCHOOL + 0.15, 0.25),) * 3
    # ---- exhibit 9: 1832; PASSED; the cage lifts away - not needed
    YEAR9.scale = (pop(t, T_Y1832, 0.25, 0.25),) * 3
    STAMP9.scale = slam(t, T_LEGAL)
    lf = smooth(T_NOTNEED - 0.1, T_NOTNEED + 0.9, t)
    MS9['root'].location = MS9_0 + Vector((0.1 * lf, 0, 1.4 * lf * lf)); MS9['root'].scale = (0.28 * (1 - 0.6 * lf),) * 3
    MS9['root'].rotation_euler = (0, 0, R(40) * lf)
    # ---- exhibit 10: the case light snaps on: Burke's skeleton
    on = smooth(T_SKEL - 0.1, T_SKEL + 0.05, t); CASEL10.data.energy = 520 * on * (1 + 0.25 * math.exp(-max(0.0, t - T_SKEL) * 12))
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_DROP, 0.012), (T_MYTH, 0.006), (T_LOCKED, 0.007), (T_NEVER, 0.006), (T_LEGAL, 0.005)):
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

