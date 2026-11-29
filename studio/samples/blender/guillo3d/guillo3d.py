# The guillotine, as a museum walk: the blade crashes down on a full-size replica; Dr. Guillotin (myth 1: he never invented it);
# 1789, same for rich and poor; Antoine Louis's drawing and the harpsichord maker's model (the Louisette); older blade machines in Britain;
# myth 2 (he died of natural causes, 1814); the family's name; the twist - used until 1977; ended 1981. One shot.
#   python3 guillo3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props: the guillotine, little figures, a harpsichord, small helpers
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


GUP, GDOWN = 1.95, 0.62          # the blade's low corner: raised, and dropped through the lunette
LUN_Z, LUN_R = 0.78, 0.065
def guillotine(name, parent, loc, s, mw, mblade, miron, style='paris', groups=False):
    """the machine, about 2.5 tall at s = 1, front toward -y, base on z = 0.
    returns dict: root, blade (empty: its z is the blade's low corner), rope, pulley z, and the part groups (for building it up piece by piece)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    G = {k: empty(f'{name}_g{k}', rt) for k in ('base', 'posts', 'beam', 'lunette', 'bench', 'blade')}
    def g(k): return G[k]
    if style == 'paris':
        box(name + '_sf', (0.86, 0.16, 0.1), (0, 0.0, 0.05), mw, bv=0.008, parent=g('base'))
        for sx in (-1, 1): box(f'{name}_ss{sx}', (0.1, 1.16, 0.1), (0.33 * sx, 0.5, 0.05), mw, bv=0.008, parent=g('base'))
        box(name + '_sb', (0.86, 0.1, 0.1), (0, 1.03, 0.05), mw, bv=0.008, parent=g('base'))
    else:   # the old British ones stood on a stone platform
        box(name + '_st', (0.9, 0.9, 0.22), (0, 0.15, 0.11), M_STONE, bv=0.01, parent=g('base'))
    z0 = 0.1 if style == 'paris' else 0.22
    for sx in (-1, 1):
        box(f'{name}_up{sx}', (0.1, 0.12, 2.42 - z0), (0.22 * sx, 0.0, (2.42 + z0) / 2), mw, bv=0.008, parent=g('posts'))
        box(f'{name}_gr{sx}', (0.014, 0.05, 2.2 - z0), (0.166 * sx, 0.0, (2.2 + z0) / 2 + 0.05), miron, parent=g('posts'))
        beam_between(f'{name}_br{sx}', (0.22 * sx, 0.07, 1.45), (0.3 * sx, 0.72, z0), 0.07, 0.07, mw, g('posts'), 0.005)
        beam_between(f'{name}_ft{sx}', (0.27 * sx, 0.0, 0.48), (0.42 * sx, 0.0, z0), 0.06, 0.06, mw, g('posts'), 0.005)
        prim('cylinder', f'{name}_stp{sx}', miron, g('posts'), loc=(0.15 * sx, 0.0, GDOWN + 0.08), rot=(R(90), 0, 0), vertices=12, radius=0.018, depth=0.05)
    box(name + '_cb', (0.66, 0.16, 0.14), (0, 0, 2.42), mw, bv=0.008, parent=g('beam'))
    box(name + '_cc', (0.74, 0.2, 0.04), (0, 0, 2.51), mw, bv=0.006, parent=g('beam'))
    PZ = 2.33
    prim('cylinder', name + '_pl', miron, g('beam'), loc=(0, 0.0, PZ), rot=(0, R(90), 0), vertices=16, radius=0.03, depth=0.03)
    # the lunette: two notched boards just behind the blade's path
    slab_xz(name + '_lb', notch_pts(0.34, 0.16, LUN_R, True), 0.016, 0.06, mw, g('lunette')).location = (0, 0, LUN_Z - 0.16)
    slab_xz(name + '_lt', notch_pts(0.34, 0.15, LUN_R, False), 0.016, 0.06, mw, g('lunette')).location = (0, 0, LUN_Z)
    for sx in (-1, 1):
        for zz in (LUN_Z - 0.1, LUN_Z + 0.09): prim('uv_sphere', f'{name}_lbt{sx}{zz}', miron, g('lunette'), loc=(0.13 * sx, 0.012, zz), segments=10, ring_count=6, radius=0.009)
    if style == 'paris':
        box(name + '_bn', (0.3, 0.92, 0.05), (0, 0.62, 0.66), mw, bv=0.006, parent=g('bench'))
        for yy in (0.3, 0.95):
            for sx in (-1, 1): box(f'{name}_bl{yy}{sx}', (0.05, 0.05, 0.56), (0.11 * sx, yy, 0.37), mw, parent=g('bench'))
    # the blade: a slanted steel plate under a heavy iron weight; its empty sits on the blade's low corner line
    bl = empty(name + '_blade', g('blade'), loc=(0, 0, GUP))
    slab_xz(name + '_bp', [(-0.16, 0.0), (0.16, 0.13), (0.16, 0.2), (-0.16, 0.2)], -0.012, 0.012, mblade, bl)
    tube(name + '_be', [(-0.16, -0.006, 0.0), (0.16, -0.006, 0.13)], 0.0045, mblade, bl, seg=8)
    box(name + '_bw', (0.33, 0.07, 0.15), (0, 0.0, 0.27), miron, bv=0.008, parent=bl)
    for sx in (-1, 0, 1): prim('uv_sphere', f'{name}_bb{sx}', miron, bl, loc=(0.11 * sx, -0.014, 0.185), segments=10, ring_count=6, radius=0.011)
    for sx in (-1, 1): box(f'{name}_bg{sx}', (0.02, 0.04, 0.2), (0.165 * sx, 0.0, 0.25), miron, parent=bl)
    rope = tube(name + '_rp', [(0, 0, 0), (0, 0, 1)], 0.007, M_ROPE, g('blade'), seg=8)
    tube(name + '_rb', [(0, 0.03, PZ), (0, 0.09, PZ - 0.05), (-0.2, 0.1, 1.2), (-0.2, 0.09, 1.0)], 0.007, M_ROPE, g('beam'), seg=8)
    if style == 'paris':
        box(name + '_np', (0.3, 0.012, 0.06), (0, -0.087, 0.05), M_GILT, bv=0.003, parent=g('base'))
    return dict(root=rt, blade=bl, rope=rope, pz=PZ, groups=G)


def set_blade(D, z):
    """put the blade's low corner at z (machine units) and stretch the rope from the weight's top to the pulley"""
    D['blade'].location.z = z; top = z + 0.345; D['rope'].location = (0, 0.0, top); D['rope'].scale = (1, 1, max(1e-3, D['pz'] - 0.03 - top))


def harpsichord(name, parent, loc, s, rz=0.0):
    """a harpsichord, about 1 long at s = 1: keyboard at the front (-y), the curved bentside to the tail, lid up on the spine"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    out = [(0.0, 0.0), (0.4, 0.0), (0.4, 0.16)] + [(0.4 - 0.27 * u ** 1.4, 0.16 + 0.82 * u) for u in [k / 10 for k in range(1, 11)]] + [(0.0, 0.98)]
    out = [(x_ - 0.2, y_ - 0.45) for x_, y_ in out]
    slab_xy(name + '_cs', out, 0.38, 0.12, M_HARP, rt)
    slab_xy(name + '_sb', [(x_ * 0.95, y_ * 0.97) for x_, y_ in out], 0.495, 0.008, M_SOUND, rt)
    lid = empty(name + '_lp', rt, loc=(-0.2, 0, 0.5)); lid.rotation_euler = (0, R(-58), 0)
    slab_xy(name + '_ld', [(x_ + 0.2, y_) for x_, y_ in out], 0.0, 0.012, M_HARP, lid)
    box(name + '_ky', (0.34, 0.11, 0.02), (0, -0.48, 0.47), M_PORC, parent=rt)
    for k in range(9):
        if k in (2, 6): continue
        box(f'{name}_kb{k}', (0.016, 0.06, 0.012), (-0.15 + 0.037 * k, -0.465, 0.485), M_BLACK, parent=rt)
    box(name + '_kc', (0.4, 0.13, 0.05), (0, -0.48, 0.43), M_HARP, parent=rt)
    for px, py in ((-0.17, -0.38), (0.17, -0.38), (-0.17, 0.45), (0.02, 0.45)): tube(f'{name}_lg{px}{py}', [(px, py, 0.0), (px, py, 0.38)], 0.018, M_GILT, rt, seg=10)
    box(name + '_rl', (0.42, 0.016, 0.025), (0, -0.452, 0.495), M_GILT, parent=rt)
    return rt


def figure(name, kind, m, loc, s=1.0, parent=None, rz=0.0):
    """a painted museum figurine about 0.14 tall, base on z = 0, facing -y; m is the dress or coat.
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), doctor (black coat, white wig, no hat)"""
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
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_TROUS if kind != 'doctor' else M_STOCK, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        if kind == 'doctor':
            sph('_wg', (0, 0.004, 0.113), 1.0, M_WIG, (0.0192, 0.019, 0.016))
            for sx in (-1, 1): sph(f'_wc{sx}', (0.0165 * sx, 0.004, 0.1), 1.0, M_WIG, (0.006, 0.009, 0.006))
            box(name + '_cr', (0.012, 0.004, 0.012), (0, -0.019, 0.087), M_WHITE, parent=rt)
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

# ================================================================ set: a museum hall (x -4..30.8), the guillotine story in exhibits along the back wall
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
HX0, HX1 = -4.0, 30.8; HW = HX1 - HX0; HC = (HX0 + HX1) / 2
HALL = empty('hall')
box('hfloor', (HW, 13.0, 0.2), (HC, -0.9, -0.1), M_WOODF, parent=HALL)
box('hback', (HW, 0.3, 6.0), (HC, 5.55, 3.0), M_PLASTER, parent=HALL)
box('hwains', (HW, 0.06, 1.0), (HC, 5.38, 0.5), M_WAINS, bv=0.01, parent=HALL)
box('hrail', (HW, 0.08, 0.05), (HC, 5.36, 1.02), M_GILT, parent=HALL)
box('hfront', (HW, 0.3, 6.0), (HC, -7.55, 3.0), M_PLASTER, parent=HALL)
box('hleft', (0.3, 13.0, 6.0), (HX0 - 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hright', (0.3, 13.0, 6.0), (HX1 + 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hceil', (HW, 13.4, 0.3), (HC, -0.9, 6.15), M_CEIL, parent=HALL)
for xb in range(-3, 31, 3): box(f'beam{xb}', (0.3, 13.0, 0.35), (xb + 0.5, -0.9, 5.83), M_WOOD, bv=0.01, parent=HALL)
RAIL = box('rail', (HW - 0.8, 0.08, 0.06), (HC, 0.4, 5.55), M_BLACK, parent=HALL)
MUSEUM_LIGHTS = []                                  # (light, base energy)
SPOTS = {}
def track_spot(key_, x, target, e=900, size=0.12, ang=46):
    p = Vector((x, 0.4, 5.45)); can = prim('cylinder', f'can{key_}', M_BLACK, HALL, loc=p, vertices=16, radius=0.07, depth=0.22)
    can.rotation_mode = 'QUATERNION'; can.rotation_quaternion = (Vector(target) - p).to_track_quat('-Z', 'Y')
    lt = light_at(f'spot{key_}', 'SPOT', p, target, e, (1.0, 0.92, 0.80), size); lt.data.spot_size = R(ang); lt.data.spot_blend = 0.6
    MUSEUM_LIGHTS.append((lt, e)); SPOTS[key_] = (lt, e); return lt
for k, xa in enumerate((-1.0, 5.4, 11.8, 18.2, 24.6, 29.8)):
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


# ================================================================ exhibit 0: the full-size replica, the blade already falling (x = 0)
X0, Y0 = 0.0, 3.95
box('plinth0', (1.5, 1.7, 0.12), (X0, Y0 + 0.45, 0.06), M_PLATM, bv=0.01, parent=HALL)
G0 = guillotine('g0', HALL, (X0, Y0, 0.12), 1.0, M_GWOOD, M_BLADE, M_IRON)
set_blade(G0, GUP)
DUST0 = puffs('dust0', 10, M_DUST)
wall_sign('sg0', X0, 3.25, 'THE GUILLOTINE', 2.2, 0.42, 0.17)
track_spot('e0', X0, (X0, Y0, 1.3), 1100, ang=44)
KEY0 = light_at('key0', 'AREA', (X0 - 1.6, Y0 - 1.8, 2.6), (X0, Y0, 1.4), 160, (1.0, 0.93, 0.85), 1.0)
MUSEUM_LIGHTS.append((KEY0, 160))
LUNC0 = Vector((X0, Y0, 0.12 + LUN_Z))

# ================================================================ exhibit 1: Dr. Guillotin on a pedestal; 'INVENTED IT?' and MYTH (x = 3.6)
X1, Y1 = 3.6, 4.2
lathe('ped1', [(0.0, 0.0), (0.26, 0.0), (0.26, 0.06), (0.17, 0.1), (0.14, 0.88), (0.22, 0.92), (0.22, 0.98), (0.0, 0.98)], 40, M_MARBLE, HALL, loc=(X1 - 0.2, Y1, 0))
TOP1 = 0.98
DOC1 = figure('doc1', 'doctor', M_HAT, (X1 - 0.2, Y1, TOP1), 3.2)
box('ped1p', (0.3, 0.012, 0.07), (X1 - 0.2, Y1 - 0.155, 0.7), M_GILT, bv=0.003, parent=HALL)
text3d('ped1t', 'DR. GUILLOTIN', 0.032, (X1 - 0.2, Y1 - 0.163, 0.7), (R(90), 0, 0), M_INK, HALL, extrude=0.001)
BD1 = easel('eas1', X1 + 0.42, Y1 - 0.15, 0.5, 0.4, 1.15)
text3d('eas1t', 'INVENTED THE\nGUILLOTINE?', 0.05, (0, -0.008, 0.06), (R(90), 0, 0), M_INK, BD1, extrude=0.001)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.11, (0, -0.012, -0.1), (R(90), 0, 0), M_STAMP, BD1, rz=R(-10))
SIGN1 = wall_sign('sg1', X1, 2.45, 'MYTH #1', 1.1, 0.4, 0.16); SIGN1.scale = (1e-4,) * 3
track_spot('e1', X1, (X1, Y1, 1.1), 1000, ang=44)

# ================================================================ exhibit 2: 1789 - against the death penalty; the same for rich and poor (x = 7.2)
X2, Y2 = 7.2, 4.05
TOP2 = table('tab2', X2, Y2, 1.3, 0.75)
box('lect2', (0.12, 0.08, 0.12), (X2 - 0.3, Y2 - 0.02, TOP2 + 0.06), M_WOODDK, bv=0.004, parent=HALL)
box('lect2t', (0.15, 0.1, 0.012), (X2 - 0.3, Y2 - 0.02, TOP2 + 0.125), M_WOOD, rot=(R(-15), 0, 0), parent=HALL)
DOC2 = figure('doc2', 'doctor', M_HAT, (X2 - 0.3, Y2 + 0.07, TOP2), 1.7)
CARD2A = tent_card('cd2a', (X2 - 0.3, Y2 - 0.22, TOP2), 'AGAINST THE\nDEATH PENALTY', 0.024, M_INK, 0.3, 0.09); CARD2A.scale = (1e-4,) * 3
# the big balance: a post, a beam that levels out, two pans with a rich man and a poor man
SC2 = Vector((X2 + 0.15, Y2 + 0.08, TOP2))
lathe('scb2', [(0.0, 0.0), (0.07, 0.0), (0.07, 0.015), (0.02, 0.03), (0.0, 0.03)], 24, M_BRASS, HALL, loc=tuple(SC2))
tube('scp2', [tuple(SC2), tuple(SC2 + Vector((0, 0, 0.44)))], 0.008, M_BRASS, HALL, seg=10)
prim('uv_sphere', 'scf2', M_BRASS, HALL, loc=tuple(SC2 + Vector((0, 0, 0.47))), segments=12, ring_count=8, radius=0.015)
BEAM2 = empty('beam2', HALL, loc=tuple(SC2 + Vector((0, 0, 0.44))))
tube('scbm2', [(-0.19, 0, 0), (0.19, 0, 0)], 0.007, M_BRASS, BEAM2, seg=10)
PANS2 = []
for sx in (-1, 1):
    pv = empty(f'pan2{sx}', BEAM2, loc=(0.19 * sx, 0, 0))
    for a_ in (0, 2.1, 4.2): tube(f'pc2{sx}{a_}', [(0, 0, 0), (0.07 * math.cos(a_), 0.07 * math.sin(a_), -0.2)], 0.0015, M_BRASS, pv, seg=4)
    lathe(f'pd2{sx}', [(0.0, -0.212), (0.08, -0.212), (0.09, -0.195), (0.082, -0.2), (0.0, -0.204)], 28, M_BRASS, pv)
    PANS2.append(pv)
RICH2 = figure('rich2', 'official', M_OFFC, (0, 0, -0.204), 0.95, PANS2[0])
POOR2 = figure('poor2', 'man', M_COAT[3], (0, 0, -0.204), 0.95, PANS2[1])
CARD2B = tent_card('cd2b', (X2 + 0.15, Y2 - 0.24, TOP2), 'SAME FOR\nRICH AND POOR', 0.024, M_INK, 0.3, 0.09); CARD2B.scale = (1e-4,) * 3
YEAR2 = wall_sign('sg2', X2 - 0.05, 1.75, '1789', 0.9, 0.36, 0.2); YEAR2.scale = (1e-4,) * 3
track_spot('e2', X2, (X2, Y2, 0.95), 950, ang=44)

# ================================================================ exhibit 3: the drawing, the harpsichord maker, the model - the Louisette (x = 10.6)
X3, Y3 = 10.6, 4.05
TOP3 = table('tab3', X3, Y3, 1.7, 0.8)
DB3 = empty('db3', HALL, loc=(X3 - 0.5, Y3 + 0.02, TOP3 + 0.2)); DB3.rotation_euler = (R(-28), 0, 0)
box('db3b', (0.42, 0.02, 0.32), (0, 0.012, 0), M_WOODDK, bv=0.004, parent=DB3)
box('db3p', (0.38, 0.004, 0.28), (0, 0.0, 0), M_BLUEP, parent=DB3)
beam_between('db3l', (X3 - 0.5, Y3 + 0.12, TOP3), (X3 - 0.5, Y3 + 0.08, TOP3 + 0.2), 0.02, 0.02, M_WOODDK, HALL)
LINES3 = []
_S3 = 0.1                                   # the drawing: the machine at 0.088 of full size, centred on the board
def _p3(x_, z_): return (x_ * _S3, (z_ - 1.25) * _S3)
for k, (a_, b_) in enumerate((((-0.42, 0.05), (0.42, 0.05)), ((-0.22, 0.05), (-0.22, 2.45)), ((0.22, 0.05), (0.22, 2.45)), ((-0.33, 2.45), (0.33, 2.45)),
                              ((-0.16, 1.95), (0.16, 2.08)), ((-0.16, 1.95), (-0.16, 2.15)), ((0.16, 2.08), (0.16, 2.15)), ((-0.16, 2.15), (0.16, 2.15)),
                              ((-0.17, 0.78), (0.17, 0.78)))):
    LINES3.append(chalk_line(f'cl3{k}', _p3(*a_), _p3(*b_), DB3, th=0.006))
for pv in LINES3: pv.location.y = -0.004
LUNR3 = lathe('cl3r', [(LUN_R * _S3 - 0.0018, 0.0), (LUN_R * _S3 + 0.0018, 0.0), (LUN_R * _S3 + 0.0018, 0.001), (LUN_R * _S3 - 0.0018, 0.001)], 24, M_CHALK, DB3)
LUNR3.rotation_euler = (R(90), 0, 0); LUNR3.location = (_p3(0, 0.78)[0], -0.004, _p3(0, 0.78)[1]); LUNR3.scale = (1e-4,) * 3
SURG3 = figure('surg3', 'man', M_COAT[1], (X3 - 0.78, Y3 - 0.08, TOP3), 1.5, rz=R(-25))
CARD3A = tent_card('cd3a', (X3 - 0.5, Y3 - 0.27, TOP3), 'ANTOINE LOUIS\nSURGEON', 0.022, M_INK, 0.28, 0.085); CARD3A.scale = (1e-4,) * 3
HARP3 = harpsichord('hp3', HALL, (X3 + 0.02, Y3 + 0.12, TOP3), 0.34, rz=R(-12))
MAKER3 = figure('mk3', 'man', M_COAT[2], (X3 + 0.26, Y3 - 0.04, TOP3), 1.5, rz=R(20))
CARD3B = tent_card('cd3b', (X3 + 0.04, Y3 - 0.3, TOP3), 'HARPSICHORD\nMAKER', 0.022, M_INK, 0.26, 0.085); CARD3B.scale = (1e-4,) * 3
box('mp3', (0.3, 0.3, 0.04), (X3 + 0.56, Y3 + 0.06, TOP3 + 0.02), M_PLATM, bv=0.004, parent=HALL)
G3 = guillotine('g3', HALL, (X3 + 0.56, Y3 + 0.02, TOP3 + 0.04), 0.15, M_GWOOD, M_BLADE, M_IRON)
set_blade(G3, GUP)
for gk in G3['groups'].values(): gk.scale = (1e-4,) * 3
PLATE3 = empty('pl3', HALL, loc=(X3 + 0.56, Y3 - 0.105, TOP3 + 0.045)); PLATE3.rotation_euler = (R(-20), 0, 0)
box('pl3b', (0.2, 0.008, 0.045), (0, 0, 0), M_GILT, bv=0.003, parent=PLATE3)
text3d('pl3t', 'LOUISETTE', 0.028, (0, -0.005, 0), (R(90), 0, 0), M_INK, PLATE3, extrude=0.001); PLATE3.scale = (1e-4,) * 3
wall_sign('sg3', X3, 2.4, 'WHO MADE IT', 1.3, 0.4, 0.15)
track_spot('e3', X3, (X3, Y3, 0.95), 1000, ang=48)

# ================================================================ exhibit 4: older blade machines - a map of Britain; Halifax and Edinburgh (x = 14.0)
X4 = 14.0
MAP4 = empty('map4', HALL, loc=(X4, 5.35, 2.28)); MAP4.scale = (1.15, 1.15, 1.15)
box('map4s', (0.9, 0.02, 1.36), (0, 0, 0), M_SEA, bv=0.005, parent=MAP4)
box('map4f', (0.96, 0.018, 1.42), (0, 0.008, 0), M_GILT, bv=0.006, parent=MAP4)
def ll(pts, lon0, lat0, k):
    c_ = math.cos(math.radians(lat0)); return [((lo - lon0) * c_ * k, (la - lat0) * k) for lo, la in pts]
SCOT_LL = [(-5.0, 58.62), (-4.75, 58.57), (-4.4, 58.53), (-3.52, 58.6), (-3.37, 58.67), (-3.02, 58.64), (-3.08, 58.44), (-3.65, 58.12), (-4.0, 57.86),
           (-3.77, 57.87), (-4.03, 57.68), (-4.22, 57.48), (-3.87, 57.59), (-3.28, 57.72), (-2.96, 57.68), (-2.0, 57.69), (-1.78, 57.5), (-2.09, 57.15),
           (-2.2, 56.96), (-2.47, 56.71), (-2.58, 56.56), (-2.97, 56.46), (-2.59, 56.28), (-3.15, 56.11), (-3.7, 56.03), (-3.17, 55.98), (-2.72, 56.06),
           (-2.52, 56.0), (-2.13, 55.9), (-2.0, 55.77), (-2.3, 55.63), (-2.7, 55.35), (-3.07, 55.0), (-3.26, 54.98), (-4.05, 54.84), (-4.39, 54.68),
           (-4.86, 54.64), (-5.12, 54.84), (-5.03, 54.9), (-4.86, 55.24), (-4.63, 55.46), (-4.82, 55.64), (-4.76, 55.95), (-5.05, 55.85), (-5.3, 55.5),
           (-5.6, 55.42), (-5.8, 55.29), (-5.7, 55.7), (-5.55, 56.05), (-5.47, 56.41), (-5.75, 56.6), (-6.23, 56.73), (-5.83, 57.0), (-5.71, 57.28),
           (-5.82, 57.43), (-5.7, 57.73), (-5.16, 57.9), (-5.25, 58.15), (-5.05, 58.46)]
ENGW_LL = [(-2.0, 55.77), (-1.6, 55.6), (-1.45, 55.0), (-1.3, 54.6), (-0.6, 54.5), (-0.1, 54.1), (0.1, 53.6), (0.35, 53.1), (0.9, 52.95), (1.7, 52.7),
           (1.75, 52.4), (1.6, 52.1), (1.2, 51.85), (0.9, 51.7), (0.6, 51.5), (1.4, 51.35), (1.0, 51.0), (0.3, 50.75), (-0.8, 50.75), (-1.5, 50.75),
           (-2.0, 50.6), (-2.5, 50.6), (-3.4, 50.6), (-3.6, 50.25), (-4.2, 50.35), (-5.0, 50.0), (-5.7, 50.05), (-5.3, 50.3), (-4.6, 50.8), (-4.2, 51.2),
           (-3.4, 51.2), (-2.9, 51.4), (-2.6, 51.6), (-3.2, 51.5), (-4.0, 51.6), (-4.9, 51.65), (-5.3, 51.85), (-4.6, 52.1), (-4.1, 52.4), (-4.1, 52.9),
           (-4.7, 52.8), (-4.5, 53.2), (-3.9, 53.3), (-3.1, 53.25), (-3.0, 53.75), (-3.0, 54.1), (-3.4, 54.4), (-3.6, 54.7), (-3.4, 54.9), (-3.07, 55.0),
           (-2.7, 55.35), (-2.3, 55.63)]
LL4 = (-2.6, 54.35, 0.15)
flat_poly('scot4', ll(SCOT_LL, *LL4), M_LAND, MAP4)
flat_poly('eng4', ll(ENGW_LL, *LL4), M_LAND2, MAP4)
text3d('map4s1', 'SCOTLAND', 0.05, (-0.14, -0.026, 0.38), (R(90), 0, 0), M_INK, MAP4, extrude=0.001)
text3d('map4e1', 'ENGLAND', 0.05, (0.1, -0.026, -0.32), (R(90), 0, 0), M_INK, MAP4, extrude=0.001)
def llv(lon, lat): p_ = ll([(lon, lat)], *LL4)[0]; return Vector((p_[0], -0.03, p_[1]))
PINS4 = []
for k, (lon, lat, nm, dx) in enumerate(((-1.86, 53.72, 'HALIFAX', 0.13), (-3.19, 55.95, 'EDINBURGH', 0.15))):
    pn = empty(f'pin4{k}', MAP4)
    tube(f'pin4n{k}', [(0, 0, 0), (0, -0.05, 0)], 0.003, M_STEEL, pn, seg=6)
    prim('uv_sphere', f'pin4h{k}', M_STAMP, pn, loc=(0, -0.055, 0), segments=12, ring_count=8, radius=0.02)
    lb = text3d(f'pin4t{k}', nm, 0.04, (llv(lon, lat).x + dx, -0.026, llv(lon, lat).z - 0.05), (R(90), 0, 0), M_INK, MAP4, extrude=0.001)
    PINS4.append((pn, llv(lon, lat), lb))
TOP4 = table('tab4', X4, 4.35, 1.3, 0.6, 0.8)
OLD4 = []
for k, (xo, nm) in enumerate(((-0.3, 'HALIFAX GIBBET\nENGLAND'), (0.3, 'THE MAIDEN\nSCOTLAND'))):
    rt = empty(f'old4{k}', HALL, loc=(X4 + xo, 4.38, TOP4))
    gk = guillotine(f'og4{k}', rt, (0, 0, 0), 0.22, M_OLDW, M_BLADE, M_IRON, style='old'); set_blade(gk, GUP)
    cd = tent_card(f'cd4{k}', (X4 + xo, 4.12, TOP4), nm, 0.03, M_INK, 0.36, 0.11)
    rt.scale = (1e-4,) * 3; cd.scale = (1e-4,) * 3; OLD4.append((rt, cd))
SIGN4 = wall_sign('sg4', X4, 3.55, '200+ YEARS EARLIER', 1.9, 0.38, 0.14); SIGN4.scale = (1e-4,) * 3
track_spot('e4', X4, (X4, 4.8, 1.5), 1000, ang=52)

# ================================================================ exhibit 5: myth 2 - the rumour sheet; a headstone, 1814 (x = 17.4)
X5, Y5 = 17.4, 4.1
BD5 = easel('eas5', X5 - 0.3, Y5 - 0.1, 0.52, 0.62, 1.2)
text3d('eas5h', 'RUMOR', 0.06, (0, -0.008, 0.22), (R(90), 0, 0), M_STAMP, BD5, extrude=0.001)
text3d('eas5t', 'THE INVENTOR\nWAS KILLED BY\nHIS OWN\nMACHINE', 0.042, (0, -0.008, -0.05), (R(90), 0, 0), M_INK, BD5, extrude=0.001)
STAMP5 = stamp_text('stamp5', 'MYTH', 0.1, (0, -0.012, -0.235), (R(90), 0, 0), M_STAMP, BD5, rz=R(12))
TOP5 = table('tab5', X5 + 0.27, Y5, 0.6, 0.6)
GRAVE5 = empty('grave5', HALL, loc=(X5 + 0.27, Y5 + 0.05, TOP5))
box('gr5b', (0.26, 0.06, 0.24), (0, 0, 0.12), M_GRAVE, bv=0.006, parent=GRAVE5)
prim('cylinder', 'gr5t', M_GRAVE, GRAVE5, loc=(0, 0, 0.24), rot=(R(90), 0, 0), vertices=32, radius=0.13, depth=0.06)
box('gr5f', (0.36, 0.14, 0.03), (0, 0, 0.015), M_GRAVE, bv=0.004, parent=GRAVE5)
text3d('gr5t1', 'J. I. GUILLOTIN', 0.024, (0, -0.032, 0.24), (R(90), 0, 0), M_INK, GRAVE5, extrude=0.001)
text3d('gr5t2', '1738 - 1814', 0.03, (0, -0.032, 0.18), (R(90), 0, 0), M_INK, GRAVE5, extrude=0.001)
CARD5 = tent_card('cd5', (X5 + 0.27, Y5 - 0.2, TOP5), 'NATURAL CAUSES', 0.022, M_INK, 0.28, 0.07); CARD5.scale = (1e-4,) * 3
SIGN5 = wall_sign('sg5', X5, 2.2, 'MYTH #2', 1.1, 0.4, 0.16); SIGN5.scale = (1e-4,) * 3
track_spot('e5', X5, (X5, Y5, 1.1), 1000, ang=46)

# ================================================================ exhibit 6: the family name - a letter to France; NO; they change their own (x = 20.8)
X6, Y6 = 20.8, 4.05
TOP6 = table('tab6', X6, Y6, 1.1, 0.7)
FAM6 = [figure('fam6a', 'man', M_COAT[0], (X6 - 0.32, Y6 + 0.08, TOP6), 2.3), figure('fam6b', 'lady', M_DRESS[4], (X6 - 0.15, Y6 + 0.1, TOP6), 2.3),
        figure('fam6c', 'lady', M_DRESS[2], (X6 - 0.05, Y6 + 0.0, TOP6), 1.5)]
NS6 = empty('ns6', HALL, loc=(X6 - 0.25, Y6 - 0.24, TOP6)); NS6.scale = (1.1, 1.1, 1.1)
for sx in (-1, 1): tube(f'ns6p{sx}', [(0.1 * sx, 0, 0), (0.1 * sx, 0, 0.12)], 0.004, M_WOODDK, NS6, seg=6)
NSB6 = empty('ns6b', NS6, loc=(0, 0, 0.1))
box('ns6bd', (0.26, 0.014, 0.06), (0, 0, 0), M_WOOD, bv=0.003, parent=NSB6)
text3d('ns6f', 'GUILLOTIN', 0.032, (0, -0.009, 0), (R(90), 0, 0), M_GILT, NSB6, extrude=0.001)
text3d('ns6k', 'NEW NAME', 0.032, (0, 0.009, 0), (R(90), 0, R(180)), M_GILT, NSB6, extrude=0.001)
box('desk6', (0.3, 0.16, 0.12), (X6 + 0.27, Y6 + 0.0, TOP6 + 0.06), M_WOODDK, bv=0.004, parent=HALL)
OFF6 = figure('off6', 'official', M_OFFC, (X6 + 0.27, Y6 + 0.15, TOP6), 2.3)
LET6 = empty('let6', HALL)
box('let6p', (0.15, 0.004, 0.1), (0, 0, 0), M_PARCH, parent=LET6)
text3d('let6t', 'PLEASE RENAME\nTHE MACHINE', 0.014, (0, -0.003, 0.016), (R(90), 0, 0), M_INK, LET6, extrude=0.0005)
for k in range(2): box(f'let6l{k}', (0.1, 0.002, 0.003), (0, -0.003, -0.022 - 0.012 * k), M_GREY, parent=LET6)
LET6_A = Vector((X6 - 0.2, Y6 - 0.06, TOP6 + 0.28)); LET6_B = Vector((X6 + 0.29, Y6 - 0.1, TOP6 + 0.14))
LET6.location = (0, 0, -60)
NO6 = stamp_text('no6', 'NO', 0.06, (0, -0.005, -0.004), (R(90), 0, R(-10)), M_STAMP, LET6)
wall_sign('sg6', X6, 2.4, 'THE FAMILY NAME', 1.6, 0.4, 0.14)
track_spot('e6', X6, (X6, Y6, 0.95), 1000, ang=46)

# ================================================================ exhibit 7: the twist - a timeline, 1792 to 1977; a film reel, a ticket, popcorn (x = 24.4)
X7 = 24.4
TL7 = empty('tl7', HALL, loc=(X7, 5.36, 2.0))
box('tl7b', (1.5, 0.02, 0.95), (0, 0, 0), M_PLAQ, bv=0.006, parent=TL7)
box('tl7f', (1.56, 0.016, 1.01), (0, 0.006, 0), M_GILT, bv=0.006, parent=TL7)
def yx(yr): return -0.6 + 1.2 * (yr - 1792) / 185
box('tl7ax', (1.26, 0.012, 0.01), (0, -0.013, -0.05), M_GILT, parent=TL7)
TLTX7 = {}
for yr, tx in ((1792, '1792\nFIRST USE'), (1977, '1977\nLAST USE')):
    box(f'tl7m{yr}', (0.02, 0.012, 0.1), (yx(yr), -0.014, -0.05), M_GILT, parent=TL7)
    TLTX7[yr] = text3d(f'tl7t{yr}', tx, 0.075, (yx(yr) + (0.12 if yr == 1792 else -0.12), -0.016, -0.28), (R(90), 0, 0), M_GILT if yr == 1792 else M_STAMP, TL7, extrude=0.002)
TLTX7[1977].scale = (1e-4,) * 3
BAR7 = empty('bar7', TL7, loc=(yx(1792), -0.016, -0.05)); box('tl7ba', (yx(1977) - yx(1792), 0.012, 0.05), ((yx(1977) - yx(1792)) / 2, 0, 0), M_GILT, parent=BAR7); BAR7.scale = (1e-4, 1, 1)
BIG7 = text3d('tl7big', 'NEARLY 200 YEARS', 0.1, (0, -0.016, 0.2), (R(90), 0, 0), M_GILT, TL7, extrude=0.002); BIG7.scale = (1e-4,) * 3
XT7, YT7 = X7 + 1.15, 4.3
TOP7 = table('tab7', XT7, YT7, 0.8, 0.55, 0.95)
REEL7 = empty('reel7', HALL, loc=(XT7 - 0.2, YT7 + 0.08, TOP7 + 0.2)); REEL7.rotation_euler = (R(90), 0, 0)
box('reel7st', (0.05, 0.05, 0.2), (XT7 - 0.2, YT7 + 0.12, TOP7 + 0.1), M_BLACK, parent=HALL)
REELS7 = empty('reel7s', REEL7)
for sz in (-1, 1): prim('cylinder', f'reel7d{sz}', M_REEL, REELS7, loc=(0, 0, 0.012 * sz), vertices=40, radius=0.15, depth=0.004)
prim('cylinder', 'reel7f', M_FILM, REELS7, loc=(0, 0, 0), vertices=40, radius=0.11, depth=0.022)
prim('cylinder', 'reel7h', M_BLACK, REELS7, loc=(0, 0, 0), vertices=16, radius=0.025, depth=0.03)
for k in range(5):
    a_ = 2 * math.pi * k / 5
    for sz in (-1, 1): prim('cylinder', f'reel7o{k}{sz}', M_BLACK, REELS7, loc=(0.09 * math.cos(a_), 0.09 * math.sin(a_), 0.0145 * sz), vertices=16, radius=0.032, depth=0.002)
TIX7 = empty('tix7', HALL, loc=(XT7 + 0.04, YT7 - 0.14, TOP7 + 0.002)); TIX7.rotation_euler = (R(-25), 0, R(8))
box('tix7p', (0.26, 0.12, 0.003), (0, 0, 0.0015), M_TICKET, parent=TIX7)
text3d('tix7t', 'ADMIT ONE\n1977', 0.036, (0, 0, 0.004), (0, 0, 0), M_PAPER, TIX7, extrude=0.0006)
POP7 = empty('pop7', HALL, loc=(XT7 + 0.24, YT7 + 0.08, TOP7))
_pb = lathe('pop7b', [(0.0, 0.0), (0.055, 0.0), (0.075, 0.17), (0.0, 0.17)], 4, M_STAMP, POP7); _pb.rotation_euler = (0, 0, R(45))
for k in range(14):
    a_ = h1(k) * 6.28; r_ = 0.045 * math.sqrt(h1(k + 9))
    prim('ico_sphere', f'pop7k{k}', M_POP, POP7, loc=(r_ * math.cos(a_), r_ * math.sin(a_), 0.175 + 0.02 * h1(k + 3)), subdivisions=1, radius=0.018 + 0.006 * h1(k + 5))
lathe('pop7w', [(0.072, 0.15), (0.077, 0.15), (0.077, 0.172), (0.072, 0.172)], 4, M_WHITE, POP7).rotation_euler = (0, 0, R(45))
for o_ in (REEL7, TIX7, POP7): o_.scale = (1e-4,) * 3
track_spot('e7', X7, (X7, 5.0, 1.8), 1000, ang=50)
track_spot('e7b', XT7, (XT7, YT7, 1.0), 800, ang=40)

# ================================================================ exhibit 8: 1981 - the death penalty ENDED (x = 27.8)
X8 = 27.8
platform(X8, 1.6)
box('lect8', (0.62, 0.46, 0.95), (X8, 4.0, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK8 = empty('bk8', HALL, loc=(X8, 4.0, PLAT_Z + 1.0)); BK8.rotation_euler = (R(32), 0, 0); BK8.scale = (1.75, 1.75, 1.75)
box('bk8sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK8)
for s_ in (-1, 1):
    box(f'bk8c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_WOODDK, bv=0.003, parent=BK8)
    box(f'bk8p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PARCH, parent=BK8)
text3d('bk8t', 'FRENCH\nLAW', 0.026, (-0.1, 0.04, 0.0295), (0, 0, 0), M_INK, BK8, extrude=0.0005)
text3d('bk8u', 'THE DEATH\nPENALTY', 0.022, (0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK8, extrude=0.0005)
for k in range(4): box(f'bk8la{k}', (0.13, 0.006, 0.001), (-0.1, -0.03 - 0.02 * k, 0.029), M_GREY, parent=BK8)
for k in range(4): box(f'bk8l{k}', (0.13, 0.006, 0.001), (0.1, -0.0 - 0.022 * k, 0.029), M_GREY, parent=BK8)
STAMP8 = empty('stamp8', BK8, loc=(0.1, -0.05, 0.034)); STAMP8.rotation_euler = (0, 0, R(10))
text3d('stamp8t', 'ENDED', 0.05, (0, 0, 0), (0, 0, 0), M_STAMP, STAMP8, extrude=0.002); STAMP8.scale = (1e-4,) * 3
YEAR8 = wall_sign('sg8', X8, 1.85, '1981', 0.9, 0.36, 0.2); YEAR8.scale = (1e-4,) * 3
track_spot('e8', X8, (X8, 4.4, 1.2), 1000, ang=50)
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
BZ = lambda z: 0.12 + z                                     # replica height -> world z
CK = [
    key(0.0, (X0 + 0.55, Y0 - 1.25, BZ(2.0)), (X0, Y0, BZ(2.0)), 30),                         # the blade is already coming down: we ride with it
    key(T_CRASH, (X0 + 0.32, Y0 - 1.5, BZ(0.98)), (X0, Y0, BZ(0.82)), 30),
    key(T_CRASH + 0.25, (X0 + 0.32, Y0 - 1.52, BZ(0.98)), (X0, Y0, BZ(0.82)), 30),
    key(T_NAME0 + 0.1, (X0 + 0.5, Y0 - 3.05, 1.45), (X0, Y0, 1.3), 30),                       # pull back: the whole machine
    key(B[1] - 0.15, (X0 + 0.45, Y0 - 3.1, 1.45), (X0, Y0, 1.3), 30),
    key(B[1] + 0.75, (X1 + 0.05, Y1 - 1.75, 1.3), (X1 + 0.05, Y1, 1.15), 30),                  # Dr. Guillotin and the easel
    key(B[2] - 0.15, (X1 + 0.08, Y1 - 1.7, 1.3), (X1 + 0.06, Y1, 1.15), 30),
    key(B[2] + 0.7, (X2 - 0.06, Y2 - 1.15, TOP2 + 0.5), (X2 - 0.06, Y2, TOP2 + 0.3), 24),    # 1789: the lectern and the balance
    key(B[3] - 0.15, (X2 - 0.04, Y2 - 1.11, TOP2 + 0.5), (X2 - 0.05, Y2, TOP2 + 0.3), 24),
    key(B[3] + 0.65, (X3 - 0.5, Y3 - 0.95, TOP3 + 0.42), (X3 - 0.5, Y3, TOP3 + 0.17), 28),     # the drawing
    key(T_HARP - 0.45, (X3 - 0.48, Y3 - 0.93, TOP3 + 0.42), (X3 - 0.5, Y3, TOP3 + 0.17), 28),
    key(T_HARP + 0.25, (X3 + 0.22, Y3 - 1.02, TOP3 + 0.42), (X3 + 0.22, Y3, TOP3 + 0.14), 24),   # the harpsichord and the model
    key(B[5] - 0.15, (X3 + 0.25, Y3 - 0.99, TOP3 + 0.41), (X3 + 0.23, Y3, TOP3 + 0.14), 24),
    key(B[5] + 0.7, (X4, 2.85, 1.6), (X4, 5.3, 1.62), 26),                                     # the map and the old machines
    key(B[6] - 0.15, (X4 + 0.02, 2.92, 1.6), (X4, 5.3, 1.62), 26),
    key(B[6] + 0.7, (X5 - 0.02, Y5 - 1.6, 1.2), (X5 - 0.02, Y5, 1.05), 26),                   # myth 2: the rumour and the headstone
    key(B[7] - 0.15, (X5 + 0.01, Y5 - 1.56, 1.2), (X5 - 0.01, Y5, 1.05), 26),
    key(B[7] + 0.7, (X6 - 0.02, Y6 - 1.12, TOP6 + 0.4), (X6 - 0.02, Y6, TOP6 + 0.17), 27),   # the family name
    key(B[8] - 0.15, (X6, Y6 - 1.08, TOP6 + 0.4), (X6 - 0.01, Y6, TOP6 + 0.17), 27),
    key(B[8] + 0.7, (X7, 3.25, 1.95), (X7, 5.3, 1.95), 26),                                    # the timeline
    key(T_STAR - 0.8, (X7 + 0.03, 3.3, 1.95), (X7, 5.3, 1.95), 26),
    key(T_STAR - 0.05, (XT7 - 0.02, YT7 - 1.1, TOP7 + 0.45), (XT7, YT7, TOP7 + 0.12), 26),      # the reel, the ticket, the popcorn
    key(B[10] - 0.2, (XT7, YT7 - 1.07, TOP7 + 0.44), (XT7, YT7, TOP7 + 0.12), 26),
    key(T_ENDED - 0.15, (X8, 2.9, 1.7), (X8, 4.1, 1.35), 28),                                   # 1981: ENDED
    key(TOTAL, (X8 + 0.03, 3.02, 1.68), (X8, 4.1, 1.35), 28),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)
FAR = Vector((0, 0, -60))


def pop(t, t0, dur=0.25, over=0.3):
    u = clamp((t - t0) / dur, 0, 1); return max(1e-4, u + over * math.sin(math.pi * u)) if u > 0 else 1e-4


def slam(t, t0):
    """stamp scale: 2.4x down to 1 in 0.12 s, a squash wobble after; 1e-4 before"""
    u = clamp((t - t0) / 0.12, 0, 1)
    if u <= 0: return (1e-4,) * 3
    d = t - t0 - 0.12; sq = 0.1 * math.exp(-d * 16) * math.cos(d * 40) if d > 0 else 0.0
    s = 2.4 - 1.4 * u * u; return (s * (1 + sq), s, s * (1 - sq))


def blade_z(t):
    """already falling at frame one (slow motion), speeding up, landing on T_CRASH; a small rebound"""
    if t < T_CRASH:
        u = t / T_CRASH; return GUP - (GUP - GDOWN) * (0.3 * u + 0.7 * u * u)
    d = t - T_CRASH; return GDOWN + 0.012 * abs(math.sin(d * 26)) * math.exp(-d * 10)


def pin_drop(pn, rest, t, t0):
    d = t - t0
    if d < -0.3: pn.location = rest + Vector((0, -0.8, 0.4)); pn.scale = (1e-4,) * 3; return
    pn.scale = (1, 1, 1); u = clamp((d + 0.3) / 0.3, 0, 1); pn.location = rest + Vector((0, -0.8 * (1 - u * u), 0.4 * (1 - u)))
    if d > 0: pn.location = rest + Vector((0, 0.006 * math.exp(-d * 9) * math.sin(d * 40), 0))


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e                         # steady museum light, no flicker
    # ---- exhibit 0: the blade drops; a puff of dust off the lunette
    set_blade(G0, blade_z(t))
    for k, p in enumerate(DUST0):
        d = t - T_CRASH
        if True: p.location = FAR; continue                         # no dust: the puffs read as cotton balls
        a_ = 2 * math.pi * k / len(DUST0) + 0.3; sp = 0.12 + 0.05 * h1(k)
        p.location = LUNC0 + Vector((math.cos(a_) * sp * (1 - math.exp(-d * 4)) * 1.6, -0.06 - 0.12 * d, -0.1 + 0.08 * d + 0.04 * math.sin(a_)))
        p.scale = (0.035 + 0.06 * d,) * 3
    # ---- exhibit 1: MYTH #1; the stamp on 'never'
    SIGN1.scale = (pop(t, T_MYTH1, 0.25, 0.3),) * 3
    STAMP1.scale = slam(t, T_NEVER1)
    # ---- exhibit 2: the card; 1789; the balance levels out on 'same'; the second card
    CARD2A.scale = (pop(t, T_AGAINST, 0.25, 0.3),) * 3
    YEAR2.scale = (pop(t, T_Y1789, 0.25, 0.25),) * 3
    lv = smooth(T_SAME - 0.2, T_SAME + 0.35, t); d = t - T_SAME - 0.15
    BEAM2.rotation_euler = (0, R(14) * (1 - lv) + (R(2.5) * math.sin(d * 12) * math.exp(-d * 4) if d > 0 else 0.0), 0)
    for pv in PANS2: pv.rotation_euler = (0, -BEAM2.rotation_euler.y, 0)
    CARD2B.scale = (pop(t, T_RICH, 0.25, 0.3),) * 3
    # ---- exhibit 3: the drawing draws itself; the cards; the model goes up piece by piece; LOUISETTE
    CARD3A.scale = (pop(t, T_SURGEON, 0.25, 0.3),) * 3
    for k, pv in enumerate(LINES3):
        t0 = T_DREW + 0.16 * k; pv.scale = (max(1e-4, smooth(t0, t0 + 0.22, t)), 1, 1)
    LUNR3.scale = (pop(t, T_DREW + 0.16 * len(LINES3), 0.2, 0.2),) * 3
    CARD3B.scale = (pop(t, T_HARP, 0.25, 0.3),) * 3
    for k, gk in enumerate(('base', 'posts', 'beam', 'lunette', 'bench', 'blade')):
        G3['groups'][gk].scale = (pop(t, T_BUILT + 0.15 * k, 0.2, 0.3),) * 3
    PLATE3.scale = (pop(t, T_LOUISETTE, 0.25, 0.3),) * 3
    # ---- exhibit 4: pins on Halifax and Edinburgh; the two old machines; 200+ YEARS EARLIER
    for (pn, rest, lb), t0 in zip(PINS4, (T_ENG, T_SCOT)):
        pin_drop(pn, rest, t, t0); lb.scale = (pop(t, t0 + 0.1, 0.22, 0.3),) * 3
    for k, (rt, cd) in enumerate(OLD4):
        rt.scale = (pop(t, T_MACH + 0.2 * k, 0.28, 0.25),) * 3; cd.scale = (pop(t, T_MACH + 0.2 * k + 0.1, 0.25, 0.3),) * 3
    SIGN4.scale = (pop(t, T_EARLIER, 0.25, 0.25),) * 3
    # ---- exhibit 5: MYTH #2; the stamp; the headstone rises out of the table; NATURAL CAUSES
    SIGN5.scale = (pop(t, T_MYTH2, 0.25, 0.3),) * 3
    STAMP5.scale = slam(t, T_NEVER2)
    rz_ = smooth(T_DIED - 0.1, T_DIED + 0.45, t); GRAVE5.location.z = TOP5 - 0.42 * (1 - rz_) + (0.004 * math.sin((t - T_DIED - 0.45) * 30) * math.exp(-(t - T_DIED - 0.45) * 8) if t > T_DIED + 0.45 else 0.0)
    CARD5.scale = (pop(t, T_Y1814 + 0.2, 0.25, 0.3),) * 3
    # ---- exhibit 6: the family hops; the letter flies to the official; NO; the name sign flips to NEW NAME
    for k, o in enumerate(FAM6):
        d = t - T_FAMILY - 0.1 * k; o.location.z = TOP6 + (0.02 * abs(math.sin(d * 9)) * math.exp(-d * 3) if d > 0 else 0.0)
    if t < T_ASK7 - 0.2: LET6.location = FAR
    else:
        u = smooth(T_ASK7, T_ASK7 + 0.7, t); LET6.location = LET6_A.lerp(LET6_B, u) + Vector((0, 0, 0.07 * math.sin(math.pi * u)))
        LET6.scale = (1.3 * pop(t, T_ASK7 - 0.2, 0.2, 0.3),) * 3; LET6.rotation_euler = (0, R(8) * math.sin(t * 6) * (1 - u), R(-8) * u)
    NO6.scale = slam(t, T_NO7)
    fl_ = smooth(T_CHANGED, T_CHANGED + 0.5, t); NSB6.rotation_euler = (0, 0, R(180) * fl_)
    NSB6.location.z = 0.1 + 0.04 * math.sin(math.pi * fl_)
    # ---- exhibit 7: the gold bar runs 1792 -> 1977; NEARLY 200 YEARS; 1977; the reel, ticket and popcorn
    BAR7.scale = (max(1e-4, smooth(T_KEPT, T_YEARS + 0.2, t)), 1, 1)
    BIG7.scale = (pop(t, T_YEARS, 0.25, 0.3),) * 3
    TLTX7[1977].scale = (pop(t, T_Y1977, 0.25, 0.3),) * 3
    for k, o in enumerate((REEL7, TIX7, POP7)): o.scale = (pop(t, T_STAR + 0.05 + 0.15 * k, 0.25, 0.3),) * 3
    REELS7.rotation_euler = (0, 0, -R(160) * max(0.0, t - T_STAR))
    # ---- exhibit 8: ENDED; 1981
    STAMP8.scale = slam(t, T_ENDED)
    YEAR8.scale = (pop(t, T_Y1981, 0.25, 0.25),) * 3
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_CRASH, 0.012), (T_NEVER1, 0.006), (T_NEVER2, 0.006), (T_NO7, 0.005), (T_ENDED, 0.006)):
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

