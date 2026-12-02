
# The plague doctor mask, as a museum walk: the beak snaps open in a case and dried flowers spill; the Black Death myth (MYTH); 1347 to 1619;
# Charles de Lorme; the beak stuffed with flowers and spices; theriac with powdered snake; the waxed coat and stick; fleas and germs;
# the twist - the famous picture was a joke (Paul Furst, 1656), most old pictures were cartoons, and only two real masks survive. One shot.
#   python3 plague3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props for the plague doctor story: the beak mask, a plague doctor, a flea, germs, a jar, a snake, a bed
def plague_mask(name, parent, loc, s=1.0, rz=0.0, hat=True, ml=None):
    """the beak mask on a head about 0.25 wide at s = 1, beak toward -y; head centre at loc.
    returns dict root, jaw (the lower beak's hinge: rotation x > 0 opens it), tip (an empty at the beak's tip)"""
    ml = ml or M_LEATHB
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    prim('uv_sphere', name + '_hd', ml, rt, loc=(0, 0, 0), segments=32, ring_count=20, radius=1.0, scale=(0.12, 0.125, 0.14))
    lathe(name + '_cp', [(0.0, -0.17), (0.2, -0.24), (0.21, -0.25), (0.13, -0.08), (0.0, -0.06)], 32, ml, rt)          # the hood falling to the shoulders
    up = [(0, -0.08 - 0.26 * q_, 0.0 - 0.07 * q_ * q_) for q_ in [k / 12 for k in range(13)]]
    tube(name + '_bu', up, lambda q_: 0.058 * (1 - q_) + 0.007, ml, rt, seg=18)
    jw = empty(name + '_jw', rt, loc=(0, -0.085, -0.035))
    lo = [(0, -0.26 * q_, -0.012 - 0.05 * q_ * q_) for q_ in [k / 12 for k in range(13)]]
    tube(name + '_bl', lo, lambda q_: 0.034 * (1 - q_) + 0.005, ml, jw, seg=14)
    for sx in (-1, 1):
        prim('cylinder', f'{name}_ln{sx}', M_LENS, rt, loc=(0.048 * sx, -0.112, 0.04), rot=(R(90), 0, 0), vertices=24, radius=0.03, depth=0.02)
        ring(f'{name}_lr{sx}', rt, (0.048 * sx, -0.124, 0.04), 0.03, 0.006, M_BRASS)
        prim('uv_sphere', f'{name}_nh{sx}', M_HOLE, rt, loc=(0.016 * sx, -0.27, -0.03), segments=10, ring_count=6, radius=0.0065)
    for k in range(8):                                                                         # brass rivets round the beak's root
        a_ = 2 * math.pi * k / 8
        prim('uv_sphere', f'{name}_rv{k}', M_BRASS, rt, loc=(0.062 * math.cos(a_), -0.09, 0.062 * math.sin(a_) * 0.9), segments=8, ring_count=6, radius=0.006)
    if hat:
        prim('cylinder', name + '_hb', M_HATB, rt, loc=(0, 0, 0.115), vertices=40, radius=0.23, depth=0.014)
        prim('cylinder', name + '_hc', M_HATB, rt, loc=(0, 0, 0.18), vertices=32, radius=0.12, depth=0.12)
        prim('cylinder', name + '_hband', M_BRASS, rt, loc=(0, 0, 0.13), vertices=32, radius=0.122, depth=0.02)
    tip = empty(name + '_tip', rt, loc=(0, -0.34, -0.07))
    return dict(root=rt, jaw=jw, tip=tip)


def plague_doc(name, parent, loc, s=1.0, rz=0.0, coat=None, stick=True):
    """a plague doctor about 1.85 tall at s = 1: long waxed coat, gloves, boots, the beak mask and hat, a stick in the right hand.
    returns dict root, mask (dict), arm (the right shoulder pivot: rotation x swings the stick forward), stick"""
    coat = coat or M_WAXC
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    for sx in (-1, 1):
        prim('cylinder', f'{name}_bt{sx}', M_BOOT, rt, loc=(0.08 * sx, -0.02, 0.1), vertices=16, radius=0.055, depth=0.2)
        prim('uv_sphere', f'{name}_bf{sx}', M_BOOT, rt, loc=(0.08 * sx, -0.06, 0.03), segments=14, ring_count=8, radius=1.0, scale=(0.055, 0.1, 0.035))
    lathe(name + '_ct', [(0.0, 0.12), (0.3, 0.12), (0.27, 0.6), (0.21, 1.15), (0.2, 1.4), (0.12, 1.5), (0.0, 1.52)], 36, coat, rt).scale = (1, 0.8, 1)
    for k in range(5): prim('uv_sphere', f'{name}_bn{k}', M_BRASS, rt, loc=(0, -0.2 + 0.006 * k, 1.35 - 0.18 * k), segments=8, ring_count=6, radius=0.013)
    M_ = plague_mask(name + '_m', rt, (0, 0.0, 1.66), 1.0)
    AR = []
    for sx in (-1, 1):
        ar = empty(f'{name}_ar{sx}', rt, loc=(0.24 * sx, 0, 1.4)); AR.append(ar)
        tube(f'{name}_sl{sx}', [(0, 0, 0), (0.03 * sx, -0.06, -0.3), (0.02 * sx, -0.14, -0.55)], 0.06, coat, ar, seg=14)
        prim('uv_sphere', f'{name}_gl{sx}', M_GLOVE, ar, loc=(0.02 * sx, -0.16, -0.62), segments=16, ring_count=10, radius=1.0, scale=(0.045, 0.05, 0.06))
    st = None
    if stick:
        st = empty(name + '_st', AR[1], loc=(0.02, -0.16, -0.62))
        tube(name + '_stk', [(0, 0, -0.62), (0, 0, 0.32)], 0.012, M_WOODDK, st, seg=8)
        prim('uv_sphere', name + '_stt', M_BRASS, st, loc=(0, 0, 0.33), segments=10, ring_count=6, radius=0.02)
    return dict(root=rt, mask=M_, arm=AR[1], arml=AR[0], stick=st)


def flea(name, parent, loc, s=1.0, rz=0.0):
    """a flea about 1 long at s = 1 (head toward -y), feet on z = 0; returns the root"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz); m = M_FLEA
    prim('uv_sphere', name + '_bd', m, rt, loc=(0, 0.05, 0.42), segments=30, ring_count=18, radius=1.0, scale=(0.2, 0.42, 0.3))
    prim('uv_sphere', name + '_hd', m, rt, loc=(0, -0.38, 0.4), segments=20, ring_count=12, radius=1.0, scale=(0.12, 0.13, 0.13))
    for k in range(4): box(f'{name}_pl{k}', (0.38, 0.06, 0.04), (0, -0.2 + 0.16 * k, 0.7 - 0.02 * k), m, bv=0.015, rot=(R(-12), 0, 0), parent=rt)
    prim('cone', name + '_mp', m, rt, loc=(0, -0.48, 0.3), rot=(R(-30), 0, 0), vertices=10, radius1=0.02, radius2=0.003, depth=0.16)
    for sx in (-1, 1):
        prim('uv_sphere', f'{name}_ey{sx}', M_EYE, rt, loc=(0.07 * sx, -0.46, 0.44), segments=10, ring_count=6, radius=0.022)
        tube(f'{name}_an{sx}', [(0.06 * sx, -0.45, 0.5), (0.1 * sx, -0.52, 0.62), (0.13 * sx, -0.6, 0.66)], 0.008, m, rt, seg=6)
        for k, (y_, h_, reach) in enumerate(((-0.25, 0.3, 0.3), (0.02, 0.3, 0.32), (0.25, 0.32, 0.4))):
            kn = (0.2 * sx + reach * 0.6 * sx, y_ + (0.18 if k == 2 else 0.0), h_ + (0.25 if k == 2 else 0.1))
            tube(f'{name}_lg{sx}{k}', [(0.15 * sx, y_, 0.3), kn, (0.2 * sx + reach * sx, y_ + (0.3 if k == 2 else 0.05), 0.0)], 0.022 if k == 2 else 0.016, m, rt, seg=8)
    return rt


def germ(name, parent, loc, s=1.0):
    """a cartoon germ: a green ball with knobbed spikes, about 0.2 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('uv_sphere', name + '_b', M_GERM, rt, loc=(0, 0, 0), segments=24, ring_count=14, radius=0.08)
    for k in range(18):
        z_ = 1 - 2 * (k + 0.5) / 18; r_ = math.sqrt(1 - z_ * z_); a_ = 2.4 * k
        d_ = Vector((r_ * math.cos(a_), r_ * math.sin(a_), z_))
        tube(f'{name}_sp{k}', [tuple(d_ * 0.07), tuple(d_ * 0.11)], 0.008, M_GERM, rt, seg=6)
        prim('uv_sphere', f'{name}_kn{k}', M_GERM2, rt, loc=tuple(d_ * 0.115), segments=8, ring_count=6, radius=0.014)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_ey{sx}', M_EYE, rt, loc=(0.025 * sx, -0.072, 0.02), segments=10, ring_count=6, radius=0.014)
    return rt


def snake(name, parent, loc, s=1.0):
    """a coiled snake about 0.3 wide at s = 1, head up toward -y"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    pts = [(0.12 * (1 - 0.35 * j / 40) * math.cos(4.0 * math.pi * j / 40), 0.12 * (1 - 0.35 * j / 40) * math.sin(4.0 * math.pi * j / 40), 0.025 + 0.045 * j / 40) for j in range(41)]
    pts += [(0.0, -0.04, 0.12), (0.0, -0.08, 0.17)]
    tube(name + '_b', pts, lambda q_: 0.026 * (1 - 0.6 * q_ * q_) + 0.006, M_SNAKE, rt, seg=12)
    prim('uv_sphere', name + '_h', M_SNAKE, rt, loc=(0, -0.1, 0.18), segments=16, ring_count=10, radius=1.0, scale=(0.03, 0.045, 0.022))
    for sx in (-1, 1): prim('uv_sphere', f'{name}_e{sx}', M_EYE, rt, loc=(0.018 * sx, -0.12, 0.19), segments=8, ring_count=6, radius=0.007)
    tube(name + '_t', [(0, -0.145, 0.178), (0.0, -0.18, 0.175)], 0.003, M_RED, rt, seg=6)
    return rt


def apothecary_jar(name, parent, loc, s=1.0, label='THERIAC'):
    """a white and blue drug jar about 0.36 tall at s = 1 with a label; returns (root, lid)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_j', [(0.0, 0.0), (0.09, 0.0), (0.1, 0.02), (0.08, 0.05), (0.11, 0.15), (0.11, 0.24), (0.08, 0.3), (0.07, 0.32), (0.0, 0.32)], 36, M_CERAM, rt)
    for z_ in (0.06, 0.27): lathe(f'{name}_bd{z_}', [(0.0, z_ - 0.01), (0.112, z_ - 0.01), (0.112, z_ + 0.01), (0.0, z_ + 0.01)], 36, M_BLUEP, rt)
    box(name + '_lb', (0.14, 0.01, 0.07), (0, -0.108, 0.17), M_PAPER, bv=0.004, parent=rt)
    text3d(name + '_lt', label, 0.026, (0, -0.1145, 0.17), (R(90), 0, 0), M_INK, rt, extrude=0.0005)
    lid = empty(name + '_ld', rt, loc=(0, 0, 0.32))
    lathe(name + '_lid', [(0.0, 0.0), (0.075, 0.0), (0.075, 0.02), (0.03, 0.04), (0.02, 0.07), (0.0, 0.075)], 32, M_BLUEP, lid)
    return rt, lid


def bed(name, parent, loc, s=1.0):
    """a plain wooden bed about 1.9 long along x at s = 1 with a sick man under a blanket; returns (root, the man's head empty)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_fr', (1.9, 0.85, 0.3), (0, 0, 0.3), M_WOODDK, bv=0.02, parent=rt)
    box(name + '_hb', (0.06, 0.85, 0.75), (-0.95, 0, 0.45), M_WOODDK, bv=0.02, parent=rt)
    box(name + '_mt', (1.8, 0.78, 0.12), (0, 0, 0.5), M_SHEET, bv=0.04, parent=rt)
    prim('uv_sphere', name + '_pw', M_SHEET, rt, loc=(-0.72, 0, 0.6), segments=20, ring_count=12, radius=1.0, scale=(0.16, 0.3, 0.07))
    box(name + '_bk', (1.3, 0.8, 0.16), (0.22, 0, 0.6), M_BLANKET, bv=0.06, parent=rt)
    hd = empty(name + '_hd', rt, loc=(-0.66, 0, 0.7))
    prim('uv_sphere', name + '_hs', M_SKIN, hd, loc=(0, 0, 0), segments=24, ring_count=14, radius=1.0, scale=(0.1, 0.09, 0.1))
    prim('uv_sphere', name + '_hh', M_WIGB, hd, loc=(-0.03, 0, 0.02), segments=20, ring_count=12, radius=1.0, scale=(0.09, 0.092, 0.09))
    for sy in (-1, 1): box(f'{name}_ey{sy}', (0.01, 0.025, 0.006), (0.06, 0.03 * sy, 0.075), M_HOLE, parent=hd)
    return rt, hd


def stink(name, parent, loc, s=1.0, n=14):
    """a green cloud of bad air with wavy stink lines, about 0.6 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    for k in range(n):
        a_ = 2.4 * k; r_ = 0.24 * math.sqrt((k + 0.5) / n)
        prim('uv_sphere', f'{name}_p{k}', M_STINK, rt, loc=(r_ * math.cos(a_), 0.05 * math.sin(3 * a_), 0.14 * math.sin(a_ * 1.3)), segments=16, ring_count=10, radius=0.05 + 0.05 * h1(k))
    for k in range(3):
        x_ = -0.12 + 0.12 * k
        tube(f'{name}_w{k}', [(x_ + 0.025 * math.sin(j * 1.6), -0.12, 0.12 + 0.03 * j) for j in range(8)], 0.008, M_STINKL, rt, seg=6)
    return rt

# ================================================================ set: a museum hall (x -4..39.2), the plague doctor story in exhibits along the back wall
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


# ---------------------------------------------------------------- materials for the plague story
M_LEATHB = noisy(mat('leathb', (0.075, 0.055, 0.04), 0.5, coat=0.25), 25.0, 0.18)
M_WAXC = noisy(mat('waxc', (0.035, 0.03, 0.028), 0.22, coat=0.7), 6.0, 0.12)
M_HATB = noisy(mat('hatb', (0.03, 0.028, 0.03), 0.6), 20.0, 0.15)
M_LENS = mat('lens', (0.08, 0.12, 0.1), 0.03, coat=1.0)
M_BOOT = mat('boot', (0.05, 0.035, 0.025), 0.4, coat=0.4); M_GLOVE = mat('glove', (0.1, 0.07, 0.05), 0.5, coat=0.2)
M_FLEA = mat('flea', (0.3, 0.12, 0.05), 0.3, coat=0.6)
M_GERM = paintm('germ', (0.25, 0.6, 0.15)); M_GERM2 = paintm('germ2', (0.85, 0.75, 0.15))
M_STINK = mat('stink', (0.55, 0.8, 0.25), 0.7, alpha=0.32); M_STINKL = paintm('stinkl', (0.3, 0.55, 0.1)); M_STINK.blend_method = 'BLEND'
M_SNAKE = noisy(mat('snake', (0.3, 0.35, 0.12), 0.45, coat=0.3), 60.0, 0.25)
M_CERAM = mat('ceram', (0.88, 0.86, 0.8), 0.2, coat=0.6); M_BLUEP = mat('bluep', (0.06, 0.15, 0.45), 0.25, coat=0.6)
M_BLANKET = noisy(mat('blanket', (0.45, 0.35, 0.22), 0.9), 30.0, 0.15)
M_POSTER = noisy(mat('poster', (0.18, 0.02, 0.02), 0.7), 5.0, 0.2); M_POSTXT = emis('postxt', (1.0, 0.85, 0.6), 1.5)
M_SEPIA = noisy(mat('sepia', (0.78, 0.68, 0.5), 0.85), 7.0, 0.12); M_SEPINK = mat('sepink', (0.2, 0.13, 0.07), 0.7)
M_PETAL = [paintm(f'petal{k}', c_) for k, c_ in enumerate(((0.75, 0.2, 0.3), (0.6, 0.3, 0.7), (0.95, 0.75, 0.2), (0.9, 0.5, 0.6), (0.4, 0.55, 0.2)))]
M_SPICE = paintm('spice', (0.4, 0.2, 0.08)); M_POWDER = mat('powder', (0.55, 0.45, 0.3), 0.9)
M_RING = emis('ringred', (1.0, 0.05, 0.03), 3.0); M_GLINT = emis('glint', (1.0, 0.8, 0.4), 4.0)
M_JARG = mat('jarg', (0.85, 0.92, 0.9), 0.05, alpha=0.2, coat=0.4); M_JARG.blend_method = 'BLEND'
M_WIGB = mat('hairb', (0.18, 0.11, 0.06), 0.7)
M_FLEUR = mat('fleur', (0.9, 0.72, 0.2), 0.3, 1.0); M_BANNER = noisy(mat('banner', (0.05, 0.1, 0.4), 0.8), 10.0, 0.15)


def ring(name, parent, loc, r, th, m, rot=(R(90), 0, 0)):
    """a thin ring, in the local x-z plane by default"""
    o = lathe(name, [(r - th, -th / 2), (r + th, -th / 2), (r + th, th / 2), (r - th, th / 2), (r - th, -th / 2)], 48, m, parent, loc=loc)
    o.rotation_euler = rot; return o


def plate(name, x, y, z, body, w=0.5, size=0.03):
    box(name, (w, 0.012, 0.075), (x, y, z), M_GILT, bv=0.003, parent=HALL)
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, HALL, extrude=0.001)


def pedestal(name, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, HALL, loc=(x, y, 0))
    return h


def head_stand(name, x, y, z, h=0.22):
    """a dark wooden head stand: a round base and a neck post"""
    prim('cylinder', name + '_b', M_WOODDK, HALL, loc=(x, y, z + 0.015), vertices=32, radius=0.12, depth=0.03)
    tube(name + '_n', [(x, y, z + 0.03), (x, y, z + h)], 0.035, M_WOODDK, HALL, seg=16)


def petals(name, parent, n, seed=0):
    """a heap of dried flowers and spices as little bits; returns their (object, rest location) list"""
    rr = random.Random(seed); out = []
    for k in range(n):
        if k % 4 == 3:
            o = prim('cylinder', f'{name}{k}', M_SPICE, parent, loc=(0, 0, 0), rot=(R(rr.uniform(0, 180)), R(rr.uniform(0, 180)), 0), vertices=8, radius=0.006, depth=0.05)
        else:
            o = prim('uv_sphere', f'{name}{k}', M_PETAL[k % 5], parent, loc=(0, 0, 0), segments=10, ring_count=6, radius=1.0, scale=(0.016, 0.012, 0.007))
            o.rotation_euler = (R(rr.uniform(0, 90)), R(rr.uniform(0, 90)), R(rr.uniform(0, 180)))
        out.append((o, Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.random()))))
    return out


XS = 3.4
# ================================================================ exhibit 0: the beak snaps open in a glass case; dried flowers spill (x = 0)
X0, Y0 = 0.0, 4.1
box('ped0', (0.7, 0.6, 1.0), (X0, Y0, 0.5), M_WOODDK, bv=0.012, parent=HALL)
box('vel0', (0.62, 0.52, 0.03), (X0, Y0, 1.015), M_VELVET, parent=HALL)
box('case0', (0.64, 0.54, 0.66), (X0, Y0, 1.36), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case0p{sx}{sy}', (0.025, 0.025, 0.66), (X0 + 0.32 * sx, Y0 + 0.27 * sy, 1.36), M_GILT, parent=HALL)
box('case0t', (0.68, 0.58, 0.03), (X0, Y0, 1.7), M_GILT, parent=HALL)
TOP0 = 1.03
head_stand('hs0', X0, Y0 + 0.08, TOP0, 0.2)
MK0 = plague_mask('mk0', HALL, (X0, Y0 + 0.08, TOP0 + 0.32), 1.15)
PET0 = petals('pt0', HALL, 26, 3)
plate('pl0', X0, Y0 - 0.306, 0.88, 'PLAGUE DOCTOR MASK', 0.5, 0.03)
wall_sign('sg0', X0, 2.7, 'THE PLAGUE DOCTOR', 2.2, 0.42, 0.16)
track_spot('e0', X0, (X0, Y0, 1.25), 900, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.4, Y0 - 1.9, 2.2), (X0, Y0, 1.25), 120, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: movies and games put it in the Black Death; MYTH (x = 3.4)
X1, Y1 = XS, 4.1
PO1 = empty('po1', HALL, loc=(X1 - 0.15, 5.33, 1.55))
box('po1b', (1.0, 0.02, 1.4), (0, 0, 0), M_POSTER, parent=PO1); box('po1f', (1.06, 0.016, 1.46), (0, 0.008, 0), M_GILT, bv=0.005, parent=PO1)
text3d('po1t', 'BLACK DEATH', 0.12, (0, -0.014, 0.52), (R(90), 0, 0), M_POSTXT, PO1, extrude=0.003)
text3d('po1y', '1347', 0.1, (0, -0.014, -0.58), (R(90), 0, 0), M_POSTXT, PO1, extrude=0.003)
PD1 = plague_doc('pd1', PO1, (0, -0.02, -0.5), 0.52, rz=0.0); PD1['root'].scale = (0.52, 0.06, 0.52)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.2, (0, -0.06, 0.0), (R(90), 0, 0), M_STAMP, PO1, rz=R(-12)); hide(STAMP1)
TOP1 = table('tab1', X1 + 0.15, Y1 - 0.25, 1.0, 0.55, 0.75)
GP1 = empty('gp1', HALL, loc=(X1 + 0.3, Y1 - 0.3, TOP1 + 0.03))
box('gp1b', (0.26, 0.11, 0.05), (0, 0, 0), M_HATB, bv=0.02, parent=GP1)
for sx in (-1, 1): prim('uv_sphere', f'gp1g{sx}', M_HATB, GP1, loc=(0.1 * sx, 0.035, -0.005), segments=14, ring_count=8, radius=1.0, scale=(0.055, 0.06, 0.035))
for k, c_ in enumerate((M_RED, M_PETAL[2], M_GERM, M_BLUEP)): prim('cylinder', f'gp1k{k}', c_, GP1, loc=(0.07 + 0.025 * (k % 2), -0.02 + 0.025 * (k // 2), 0.026), vertices=12, radius=0.011, depth=0.01)
prim('cylinder', 'gp1s', M_GREY, GP1, loc=(-0.07, -0.0, 0.03), vertices=12, radius=0.016, depth=0.02)
hide(GP1)
PC1 = empty('pc1', HALL, loc=(X1 - 0.05, Y1 - 0.2, TOP1))
lathe('pc1b', [(0.0, 0.0), (0.07, 0.0), (0.1, 0.22), (0.0, 0.22)], 24, M_STAMP, PC1)
for k in range(10): prim('uv_sphere', f'pc1p{k}', M_PETAL[2], PC1, loc=(0.06 * math.cos(2.4 * k) * ((k % 3) / 2.5), 0.06 * math.sin(2.4 * k) * ((k % 3) / 2.5), 0.23 + 0.02 * (k % 2)), segments=8, ring_count=6, radius=0.03)
hide(PC1)
track_spot('e1', X1, (X1, Y1, 1.3), 1000, ang=44)

# ================================================================ exhibit 2: 1347 ... almost 300 years ... 1619 (x = 6.8)
X2, Y2 = 2 * XS, 4.1
TL2 = empty('tl2', HALL, loc=(X2, 5.35, 1.55))
box('tl2b', (2.0, 0.02, 0.06), (0, 0, 0), M_GREY, parent=TL2)
for k in range(11): box(f'tl2t{k}', (0.012, 0.022, 0.12), (-1.0 + 0.2 * k, 0, 0), M_GREY, parent=TL2)
A2 = empty('a2', TL2, loc=(-0.9, -0.016, 0)); box('a2b', (1.0, 0.02, 0.07), (0.5, 0, 0), M_STAMP, parent=A2)
prim('cone', 'a2h', M_STAMP, A2, loc=(1.0, 0, 0), rot=(0, R(90), 0), vertices=3, radius1=0.09, radius2=0.0, depth=0.12)
L2A = text3d('tl2a', '1347', 0.16, (-0.9, -0.02, 0.24), (R(90), 0, 0), M_INK, TL2, extrude=0.003)
L2B = text3d('tl2c', '1619', 0.16, (0.9, -0.02, 0.24), (R(90), 0, 0), M_INK, TL2, extrude=0.003); hide(L2B)
Y3002 = text3d('tl2y', 'ALMOST 300 YEARS', 0.11, (0, -0.02, -0.25), (R(90), 0, 0), M_STAMP, TL2, extrude=0.003); hide(Y3002)
TOP2 = pedestal('ped2', X2 - 0.5, Y2 - 0.1, 1.0, 0.28)
SK2 = empty('sk2', HALL, loc=(X2 - 0.5, Y2 - 0.1, TOP2))
box('sk2b', (0.3, 0.2, 0.18), (0, 0, 0.09), M_WOODDK, bv=0.015, parent=SK2)                     # a little chest of the dead's coins? no - a tiny plague cart sign
text3d('sk2t', 'BLACK\nDEATH', 0.035, (0, -0.102, 0.09), (R(90), 0, 0), M_GILT, SK2, extrude=0.001)
head_stand('hs2', X2 + 0.5, Y2 - 0.1, 1.0 - 0.0, 0.2); pedestal('ped2b', X2 + 0.5, Y2 - 0.1, 1.0, 0.28)
MK2 = plague_mask('mk2', HALL, (X2 + 0.5, Y2 - 0.1, 1.32), 0.9); hide(MK2['root'])
track_spot('e2', X2, (X2, Y2, 1.4), 1000, ang=46)

# ================================================================ exhibit 3: 1619 - Charles de Lorme, doctor to the king of France (x = 10.2)
X3, Y3 = 3 * XS, 4.1
TOP3 = pedestal('ped3', X3, Y3 - 0.05, 0.3, 0.45)
PD3 = plague_doc('pd3', HALL, (X3, Y3 - 0.05, TOP3), 0.9)
BN3 = empty('bn3', HALL, loc=(X3 - 0.85, 5.32, 2.0))
box('bn3b', (0.6, 0.02, 1.1), (0, 0, 0), M_BANNER, parent=BN3)
for k, (fx, fz) in enumerate(((0, 0.3), (-0.15, -0.05), (0.15, -0.05), (0, -0.35))):
    for sx in (-1, 0, 1):
        prim('uv_sphere', f'bn3f{k}{sx}', M_FLEUR, BN3, loc=(fx + 0.035 * sx, -0.016, fz + (0.02 if sx == 0 else -0.005)), segments=10, ring_count=6, radius=1.0, scale=(0.018 if sx else 0.022, 0.006, 0.05 if sx == 0 else 0.035))
hide(BN3)
CR3 = empty('cr3', HALL, loc=(X3 + 0.75, Y3 - 0.3, 1.05))
lathe('cr3b', [(0.0, 0.0), (0.12, 0.0), (0.12, 0.06), (0.0, 0.06)], 32, M_FLEUR, CR3)
for k in range(6): prim('cone', f'cr3p{k}', M_FLEUR, CR3, loc=(0.11 * math.cos(k * math.pi / 3), 0.11 * math.sin(k * math.pi / 3), 0.1), vertices=8, radius1=0.025, radius2=0.004, depth=0.08)
prim('cylinder', 'cr3s', M_VELVET, HALL, loc=(X3 + 0.75, Y3 - 0.3, 0.5), vertices=24, radius=0.15, depth=1.0)
hide(CR3)
Y16193 = hide(wall_sign('sg3', X3, 2.55, 'PARIS, 1619', 1.4, 0.34, 0.16))
plate('pl3', X3, Y3 - 0.52, 0.22, 'CHARLES DE LORME', 0.5, 0.03)
track_spot('e3', X3, (X3, Y3, 1.3), 1000, ang=44)

# ================================================================ exhibit 4: bad air; the beak stuffed with flowers and spices (x = 13.6)
X4, Y4 = 4 * XS, 4.1
TOP4 = pedestal('ped4', X4 + 0.1, Y4, 0.9, 0.36)
head_stand('hs4', X4 + 0.15, Y4 + 0.12, TOP4, 0.16)
MK4 = plague_mask('mk4', HALL, (X4 + 0.15, Y4 + 0.12, TOP4 + 0.42), 1.9, hat=False)
PET4 = petals('pt4', HALL, 34, 7)
SK4 = stink('sk4', HALL, (X4 - 0.55, Y4 - 0.15, 1.35), 1.0); hide(SK4)
wall_sign('sg4', X4, 2.45, 'BAD AIR?', 1.3, 0.34, 0.16)
track_spot('e4', X4, (X4, Y4, 1.2), 950, ang=44)

# ================================================================ exhibit 5: a mix of more than 55 things, even powdered snake (x = 17.0)
X5, Y5 = 5 * XS, 4.1
TOP5 = table('tab5', X5, Y5, 1.1, 0.65)
JR5, LD5 = apothecary_jar('jr5', HALL, (X5 - 0.18, Y5 + 0.02, TOP5), 1.35)
TG5 = empty('tg5', HALL, loc=(X5 - 0.18, Y5 - 0.2, TOP5 + 0.6)); box('tg5b', (0.24, 0.01, 0.13), (0, 0, 0), M_TAG, bv=0.01, parent=TG5)
text3d('tg5t', '55+', 0.08, (0, -0.007, 0), (R(90), 0, 0), M_STAMP, TG5, extrude=0.002); hide(TG5)
SN5 = hide(snake('sn5', HALL, (X5 + 0.28, Y5 - 0.05, TOP5), 1.1))
MO5 = empty('mo5', HALL, loc=(X5 + 0.25, Y5 - 0.24, TOP5))
lathe('mo5b', [(0.0, 0.0), (0.07, 0.0), (0.09, 0.05), (0.085, 0.09), (0.07, 0.09), (0.06, 0.03), (0.0, 0.025)], 28, M_MARBLE, MO5)
lathe('mo5p', [(0.0, 0.0), (0.062, 0.0), (0.0, 0.04)], 24, M_POWDER, MO5, loc=(0, 0, 0.03))
tube('mo5s', [(0.02, 0.0, 0.04), (0.06, 0.03, 0.17)], 0.014, M_MARBLE, MO5, seg=10)
hide(MO5)
JARS5 = []
for k, (dx, c_) in enumerate(((-0.45, M_SPICE), (0.05, M_PETAL[1]), (0.45, M_PETAL[4]))):
    j = empty(f'sj5{k}', HALL, loc=(X5 + dx, Y5 + 0.22, TOP5))
    lathe(f'sj5g{k}', [(0.0, 0.0), (0.04, 0.0), (0.04, 0.1), (0.03, 0.12), (0.0, 0.12)], 20, M_JARG, j)
    lathe(f'sj5c{k}', [(0.0, 0.0), (0.036, 0.0), (0.036, 0.07), (0.0, 0.07)], 20, c_, j, loc=(0, 0, 0.005))
    JARS5.append(j)
track_spot('e5', X5, (X5, Y5, 1.0), 1000, ang=44)

# ================================================================ exhibit 6: waxed coat, gloves, boots; the stick, so he never touched the sick (x = 20.4)
X6, Y6 = 6 * XS, 4.1
PD6 = plague_doc('pd6', HALL, (X6 - 0.35, Y6 - 0.05, 0.0), 0.95, rz=R(35))
BD6, HD6 = bed('bd6', HALL, (X6 + 0.5, Y6 + 0.2, 0.0), 0.7)
GL6 = [hide(ring(f'gl6r{k}', HALL, (0, 0, 0), 0.09, 0.006, M_GLINT)) for k in range(3)]
track_spot('e6', X6, (X6, Y6, 1.0), 1000, ang=48)

# ================================================================ exhibit 7: fleas and germs, not bad smells; the waxed coat kept a few fleas off (x = 23.8)
X7, Y7 = 7 * XS, 4.1
TOP7 = pedestal('ped7', X7 - 0.45, Y7, 0.85, 0.36)
FL7 = flea('fl7', HALL, (X7 - 0.45, Y7, TOP7), 0.55, rz=R(25))
GM7 = [hide(germ(f'gm7{k}', HALL, (X7 - 0.75 + 0.3 * k, Y7 - 0.35, 1.45 + 0.12 * (k % 2)), 1.0)) for k in range(3)]
SK7 = stink('sk7', HALL, (X7 - 0.15, Y7 - 0.3, 1.75), 0.8); hide(SK7)
XM7 = empty('xm7', HALL, loc=(X7 - 0.15, Y7 - 0.5, 1.75))
for sg in (-1, 1): box(f'xm7{sg}', (0.04, 0.02, 0.5), (0, 0, 0), M_STAMP, bv=0.008, rot=(0, R(40 * sg), 0), parent=XM7)
hide(XM7)
MQ7 = plague_doc('pd7', HALL, (X7 + 0.55, Y7 + 0.05, 0.0), 0.92, rz=R(-15), stick=False)['root']
FLS7 = [prim('uv_sphere', f'fs7{k}', M_FLEA, HALL, loc=(0, 0, 0), segments=10, ring_count=6, radius=1.0, scale=(0.012, 0.018, 0.012)) for k in range(6)]
wall_sign('sg7', X7, 2.5, 'FLEAS + GERMS', 1.6, 0.34, 0.16)
track_spot('e7', X7, (X7, Y7, 1.2), 1000, ang=46)

# ================================================================ exhibit 8: the twist - the famous picture was a joke (x = 27.2)
X8, Y8 = 8 * XS, 4.1
EN8 = empty('en8', HALL, loc=(X8, 5.33, 1.65))
box('en8p', (1.0, 0.02, 1.35), (0, 0, 0), M_SEPIA, parent=EN8); box('en8f', (1.1, 0.016, 1.45), (0, 0.008, 0), M_WOODDK, bv=0.008, parent=EN8)
text3d('en8t', 'Der Doctor Schnabel von Rom', 0.06, (0, -0.014, 0.58), (R(90), 0, 0), M_SEPINK, EN8, extrude=0.002)
PD8 = plague_doc('pd8', EN8, (0, -0.02, -0.6), 0.6, coat=M_SEPINK); PD8['root'].scale = (0.6, 0.05, 0.6)
for k in range(4): box(f'en8l{k}', (0.32, 0.004, 0.012), (0.3 * (1 if k % 2 else -1), -0.012, -0.45 + 0.05 * (k // 2)), M_SEPINK, parent=EN8)
STAMP8 = stamp_text('stamp8', 'JOKE', 0.22, (0, -0.07, 0.1), (R(90), 0, 0), M_STAMP, EN8, rz=R(10)); hide(STAMP8)
plate('pl8', X8, 5.31, 0.82, 'ROME, 1656', 0.4, 0.03)
track_spot('e8', X8, (X8, 5.0, 1.6), 1100, ang=40)

# ================================================================ exhibit 9: 1656 - Paul Furst makes fun of doctors; the poem; money from the dead (x = 30.6)
X9, Y9 = 9 * XS, 4.1
TOP9 = table('tab9', X9 + 0.1, Y9, 1.2, 0.7)
FU9 = figure('fu9', 'man', M_COAT[1], (X9 - 0.3, Y9 + 0.48, 0.0), 10.5, rz=R(-10))
PP9 = empty('pp9', HALL, loc=(X9 + 0.05, Y9 - 0.05, TOP9 + 0.01)); box('pp9b', (0.5, 0.36, 0.006), (0, 0, 0), M_SEPIA, parent=PP9)
PD9 = plague_doc('pd9', PP9, (-0.12, 0.0, 0.004), 0.12, coat=M_SEPINK); PD9['root'].rotation_euler = (R(-90), 0, 0); PD9['root'].scale = (0.12, 0.12, 0.012)
QU9 = empty('qu9', HALL, loc=(X9 + 0.32, Y9 - 0.12, TOP9 + 0.02))
tube('qu9s', [(0, 0, 0), (0.04, 0.05, 0.2)], 0.004, M_WHITE, QU9, seg=6)
prim('uv_sphere', 'qu9f', M_WHITE, QU9, loc=(0.03, 0.04, 0.16), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
SC9 = empty('sc9', HALL, loc=(X9 + 0.15, 5.33, 1.9))
box('sc9b', (1.3, 0.02, 0.8), (0, 0, 0), M_SEPIA, parent=SC9); box('sc9f', (1.36, 0.016, 0.86), (0, 0.008, 0), M_WOODDK, bv=0.006, parent=SC9)
text3d('sc9h', 'THE POEM SAYS:', 0.07, (0, -0.014, 0.25), (R(90), 0, 0), M_SEPINK, SC9, extrude=0.002)
P9A = hide(text3d('sc9a', 'HE SCARES PEOPLE', 0.09, (0, -0.014, 0.05), (R(90), 0, 0), M_STAMP, SC9, extrude=0.002))
P9B = hide(text3d('sc9c', 'HE TAKES MONEY\nFROM THE DEAD', 0.075, (0, -0.014, -0.2), (R(90), 0, 0), M_STAMP, SC9, extrude=0.002))
CO9 = [hide(prim('cylinder', f'co9{k}', M_COIN, HALL, loc=(X9 + 0.45 + 0.03 * (k % 3), Y9 + 0.12 - 0.04 * (k // 3), TOP9 + 0.008 + 0.012 * (k % 2)), vertices=20, radius=0.03, depth=0.008)) for k in range(7)]
Y16569 = hide(wall_sign('sg9', X9 - 0.6, 2.5, '1656', 0.9, 0.34, 0.2))
plate('pl9', X9 + 0.1, Y9 - 0.36, 0.7, 'PAUL FURST', 0.4, 0.03)
track_spot('e9', X9, (X9, Y9, 1.2), 1000, ang=46)

# ================================================================ exhibit 10: most old pictures came from cartoons (x = 34.0)
X10, Y10 = 10 * XS, 4.1
FR10 = []
for k, (dx, dz, sc, rz_) in enumerate(((-0.75, 1.75, 0.42, R(15)), (0.0, 1.95, 0.5, 0.0), (0.75, 1.65, 0.4, R(-20)))):
    f_ = empty(f'fr10{k}', HALL, loc=(X10 + dx, 5.33, dz))
    box(f'fr10p{k}', (0.6, 0.02, 0.85), (0, 0, 0), M_SEPIA, parent=f_); box(f'fr10f{k}', (0.66, 0.016, 0.91), (0, 0.008, 0), M_GILT, bv=0.006, parent=f_)
    pd = plague_doc(f'pd10{k}', f_, (0, -0.02, -0.38), sc, rz=rz_, coat=M_SEPINK); pd['root'].scale = (sc, 0.04, sc)
    FR10.append(hide(f_))
CT10 = hide(wall_sign('sg10', X10, 1.12, 'CARTOONS', 1.4, 0.3, 0.16))
track_spot('e10', X10, (X10, 5.0, 1.6), 1100, ang=44)

# ================================================================ exhibit 11: only two real beak masks are known to exist (x = 37.4)
X11, Y11 = 11 * XS, 4.1
box('ped11', (1.0, 0.6, 0.95), (X11, Y11, 0.475), M_WOODDK, bv=0.012, parent=HALL)
box('vel11', (0.92, 0.52, 0.03), (X11, Y11, 0.965), M_VELVET, parent=HALL)
box('case11', (0.94, 0.54, 0.62), (X11, Y11, 1.29), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case11p{sx}{sy}', (0.025, 0.025, 0.62), (X11 + 0.47 * sx, Y11 + 0.27 * sy, 1.29), M_GILT, parent=HALL)
box('case11t', (0.98, 0.58, 0.03), (X11, Y11, 1.61), M_GILT, parent=HALL)
MK11 = []
for k, sx in enumerate((-1, 1)):
    head_stand(f'hs11{k}', X11 + 0.22 * sx, Y11 + 0.08, 0.98, 0.18)
    MK11.append(plague_mask(f'mk11{k}', HALL, (X11 + 0.22 * sx, Y11 + 0.08, 1.27), 0.95, rz=R(-12 * sx), hat=False, ml=M_LEATHER))
N11 = hide(wall_sign('sg11', X11, 2.3, 'ONLY 2 KNOWN', 1.6, 0.36, 0.17))
plate('pl11', X11, Y11 - 0.306, 0.82, 'THE LAST REAL MASKS', 0.55, 0.028)
track_spot('e11', X11, (X11, Y11, 1.25), 1000, ang=42)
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


CK = [
    key(0.0, (X0 + 0.25, Y0 - 0.85, 1.45), (X0, Y0, 1.34), 30),                                 # right on the beak as it snaps open
    key(T_SPILL + 0.2, (X0 + 0.12, Y0 - 0.95, 1.38), (X0, Y0, 1.25), 30),
    key(T_NAME0 + 0.1, (X0 + 0.2, Y0 - 1.9, 1.75), (X0, Y0, 1.55), 30),                          # ease back: the case, the plate and the sign
    key(B[1] - 0.15, (X0 + 0.18, Y0 - 1.95, 1.75), (X0, Y0, 1.56), 30),
    key(B[1] + 0.7, (X1 - 0.05, Y1 - 1.45, 1.45), (X1 - 0.05, Y1 + 0.6, 1.32), 26),               # the movie poster; MYTH
    key(B[2] - 0.15, (X1 - 0.02, Y1 - 1.4, 1.45), (X1 - 0.04, Y1 + 0.6, 1.32), 26),
    key(B[2] + 0.7, (X2, Y2 - 2.0, 1.5), (X2, Y2 + 0.6, 1.4), 26),                               # 1347 ... 1619
    key(B[3] - 0.15, (X2 + 0.03, Y2 - 1.95, 1.5), (X2 + 0.01, Y2 + 0.6, 1.4), 26),
    key(B[3] + 0.7, (X3 + 0.05, Y3 - 2.2, 1.6), (X3 + 0.05, Y3, 1.45), 26),                      # Charles de Lorme
    key(T_KING - 0.4, (X3 + 0.02, Y3 - 2.1, 1.6), (X3, Y3, 1.45), 26),
    key(B[4] - 0.15, (X3 + 0.12, Y3 - 2.05, 1.62), (X3 + 0.08, Y3, 1.45), 26),
    key(B[4] + 0.7, (X4 - 0.1, Y4 - 1.55, 1.5), (X4 - 0.1, Y4, 1.35), 28),                      # bad air; the beak stuffed
    key(T_BEAK4 - 0.2, (X4 - 0.08, Y4 - 1.5, 1.5), (X4 - 0.08, Y4, 1.35), 28),
    key(T_FLOWERS + 0.2, (X4 + 0.05, Y4 - 1.15, 1.45), (X4 + 0.05, Y4, 1.32), 28),
    key(B[5] - 0.15, (X4 + 0.07, Y4 - 1.12, 1.45), (X4 + 0.06, Y4, 1.32), 28),
    key(B[5] + 0.7, (X5, Y5 - 1.25, 1.35), (X5, Y5, 0.98), 26),                                  # the jar: 55+; the snake
    key(B[6] - 0.15, (X5 + 0.04, Y5 - 1.21, 1.35), (X5 + 0.02, Y5, 0.98), 26),
    key(B[6] + 0.7, (X6 + 0.08, Y6 - 2.7, 1.45), (X6 + 0.08, Y6, 0.95), 26),                                    # the coat, gloves, boots; the stick
    key(B[7] - 0.15, (X6 + 0.12, Y6 - 2.62, 1.45), (X6 + 0.1, Y6, 0.95), 26),
    key(B[7] + 0.7, (X7 - 0.15, Y7 - 1.95, 1.55), (X7 - 0.15, Y7, 1.35), 26),                   # fleas and germs, not smells
    key(T_WAXC - 0.3, (X7 - 0.1, Y7 - 1.9, 1.55), (X7 - 0.1, Y7, 1.35), 26),
    key(T_WAXC + 0.4, (X7 + 0.45, Y7 - 1.9, 1.4), (X7 + 0.5, Y7, 1.2), 28),                   # the coat: fleas bounce off
    key(B[8] - 0.15, (X7 + 0.47, Y7 - 1.86, 1.4), (X7 + 0.5, Y7, 1.2), 28),
    key(B[8] + 0.7, (X8, Y8 - 1.1, 1.62), (X8, 5.3, 1.62), 26),                                 # the twist: the engraving; JOKE
    key(T_FURST + 0.05, (X8 + 0.02, Y8 - 1.05, 1.62), (X8 + 0.01, 5.3, 1.62), 26),               # hold on the joke picture until his name
    key(T_FURST + 0.75, (X9 - 0.15, Y9 - 1.9, 1.5), (X9 - 0.15, Y9 + 0.3, 1.35), 26),                # Paul Furst; the poem; the money
    key(B[10] - 0.15, (X9 - 0.12, Y9 - 1.85, 1.5), (X9 - 0.13, Y9 + 0.3, 1.35), 26),
    key(B[10] + 0.7, (X10, Y10 - 2.0, 1.5), (X10, 5.3, 1.48), 26),                                # cartoons
    key(B[11] - 0.15, (X10 + 0.03, Y10 - 1.95, 1.5), (X10 + 0.01, 5.3, 1.48), 26),
    key(B[11] + 0.7, (X11, Y11 - 1.55, 1.45), (X11, Y11, 1.25), 28),                             # the two real masks
    key(TOTAL, (X11 + 0.05, Y11 - 1.2, 1.4), (X11 + 0.02, Y11, 1.25), 28),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


def rest0(k, r_): return Vector((X0 + 0.24 * r_.x, Y0 - 0.12 + 0.09 * r_.y, TOP0 + 0.008 + 0.006 * r_.z))
def rest4(k, r_):
    bpy.context.view_layer.update(); a = MK4['root'].matrix_world @ Vector((0, -0.12, -0.01)); b = MK4['tip'].matrix_world.translation
    return a.lerp(b, 0.15 + 0.6 * r_.z) + Vector((0.01 * r_.x, 0, 0))


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the beak creeps, then snaps open; dried flowers spill out onto the velvet; a clack on the name
    op = 0.08 * t / T_SNAP if t < T_SNAP else 0.55 * (1 - math.exp(-(t - T_SNAP) * 14) * math.cos((t - T_SNAP) * 25))
    op -= 0.25 * math.sin(math.pi * clamp((t - T_NAME0) / 0.3, 0, 1))
    MK0['jaw'].rotation_euler = (max(0.0, op), 0, 0)
    bpy.context.view_layer.update()
    spill(PET0, MK0['tip'].matrix_world.translation, rest0, t, T_SNAP + 0.05, T_SPILL + 0.3)
    # ---- exhibit 1: popcorn; the game pad; MYTH stamped on the poster
    PC1.scale = (pop(t, T_MOVIES - 0.05, 0.25, 0.3),) * 3; GP1.scale = (pop(t, T_GAMES - 0.05, 0.25, 0.3),) * 3
    GP1.location.z = TOP1 + 0.03 + hop(t, T_GAMES + 0.2, 0.02)
    STAMP1.scale = slam(t, T_NODOC)
    # ---- exhibit 2: the arrow grows from 1347; the mask appears; 1619; almost 300 years
    A2.scale = (max(1e-4, smooth(T_Y1300 + 0.2, T_Y300 + 0.4, t)), 1, 1)
    MK2['root'].scale = (0.9 * pop(t, T_BEAK2 - 0.05, 0.25, 0.3),) * 3
    L2B.scale = (pop(t, T_Y300 + 0.3, 0.22, 0.3),) * 3; Y3002.scale = (pop(t, T_Y300 - 0.1, 0.25, 0.25),) * 3
    # ---- exhibit 3: PARIS 1619; the doctor nods on his name; the king's crown and banner
    Y16193.scale = (pop(t, T_Y1619, 0.25, 0.25),) * 3
    PD3['mask']['root'].rotation_euler = (R(12) * math.sin(math.pi * clamp((t - T_LORME) / 0.5, 0, 1)), 0, 0)
    PD3['root'].location.z = TOP3 + hop(t, T_MADE3, 0.02)
    BN3.scale = (pop(t, T_KING - 0.1, 0.3, 0.2),) * 3; CR3.scale = (pop(t, T_KING, 0.25, 0.35),) * 3
    CR3.rotation_euler = (0, 0, t * 0.8)
    # ---- exhibit 4: the bad air drifts in; the beak opens; flowers and spices pour in; it shuts
    SK4.scale = (pop(t, T_BADAIR - 0.1, 0.35, 0.2) * (1 - 0.95 * smooth(T_FLOWERS, T_SPICES + 0.4, t)),) * 3
    SK4.location = (X4 - 0.55 + 0.35 * smooth(T_BADAIR, T_BEAK4 + 0.5, t), Y4 - 0.15, 1.35 + 0.05 * math.sin(t * 2))
    MK4['jaw'].rotation_euler = (0.5 * smooth(T_BEAK4 - 0.1, T_BEAK4 + 0.2, t) * (1 - smooth(T_SPICES + 0.6, T_SPICES + 0.85, t)), 0, 0)
    bpy.context.view_layer.update()
    top4 = MK4['root'].matrix_world @ Vector((0.0, -0.2, 0.35))
    for k, (o, r_) in enumerate(PET4):
        ts = T_FLOWERS - 0.15 + (T_SPICES + 0.4 - (T_FLOWERS - 0.15)) * k / (len(PET4) - 1); u = clamp((t - ts) / 0.5, 0, 1)
        if t < ts: o.scale = (1e-4,) * 3; continue
        b = rest4(k, r_); o.location = (top4 + Vector((0.08 * r_.x, 0.04 * r_.y, 0))).lerp(b, u * u); o.scale = ((1.0 if u < 1 else 0.85) * 1.8,) * 3
    # ---- exhibit 5: the lid lifts; 55+; the snake; the mortar of powder; little jars hop
    LD5.location.z = 0.32 + 0.12 * math.sin(math.pi * clamp((t - T_MIX + 0.1) / 0.8, 0, 1))
    TG5.scale = (pop(t, T_FIFTY - 0.05, 0.25, 0.35),) * 3
    SN5.scale = (1.1 * pop(t, T_SNAKE - 0.1, 0.25, 0.3),) * 3; SN5.rotation_euler = (0, 0, R(8) * math.sin(t * 3))
    MO5.scale = (pop(t, T_SNAKE + 0.25, 0.25, 0.3),) * 3
    for k, j in enumerate(JARS5): j.location.z = TOP5 + hop(t, T_MIX + 0.1 * k, 0.015)
    # ---- exhibit 6: glints sweep the coat, gloves and boots; the stick reaches out and taps the sick man
    bpy.context.view_layer.update()
    gp = [PD6['root'].matrix_world @ Vector(v_) for v_ in ((0, -0.2, 1.0), (0.24, -0.17, 0.78), (0.08, -0.08, 0.1))]
    for k, (tk, p_) in enumerate(((T_COAT, gp[0]), (T_GLOVES, gp[1]), (T_BOOTS, gp[2]))):
        GL6[k].location = p_ + Vector((0, -0.1, 0)); GL6[k].scale = (max(1e-4, pop(t, tk - 0.05, 0.2, 0.4) * unpop(t, tk + 0.6, 0.25)) * (1.6 if k == 0 else 1.0),) * 3
    rk = smooth(T_STICK - 0.3, T_STICK + 0.2, t); tp = math.sin(math.pi * clamp((t - T_TOUCH + 0.25) / 0.35, 0, 1))
    PD6['arm'].rotation_euler = (R(-55) * rk, 0, 0); PD6['stick'].rotation_euler = (R(-70) * rk - R(10) * tp, 0, 0)
    HD6.location.z = 0.7 + 0.02 * math.sin(math.pi * clamp((t - T_TOUCH) / 0.25, 0, 1))
    # ---- exhibit 7: the flea hops; germs pop; a green cloud with a red X; tiny fleas bounce off the waxed coat
    FL7.location.z = TOP7 + 3 * hop(t, T_FLEAS, 0.05); FL7.rotation_euler = (0, 0, R(25) + R(10) * math.sin(t * 1.5))
    for k, g in enumerate(GM7): g.scale = (pop(t, T_GERMS + 0.1 * k, 0.22, 0.35),) * 3; g.rotation_euler = (0, 0, t * (1 + 0.3 * k))
    SK7.scale = (0.8 * pop(t, T_SMELLS - 0.3, 0.3, 0.2),) * 3; XM7.scale = slam(t, T_SMELLS + 0.15)
    bpy.context.view_layer.update(); cc = MQ7.matrix_world @ Vector((0, -0.22, 1.0))
    for k, fo in enumerate(FLS7):
        ts = T_WAXC + 0.15 * k; u = (t - ts) / 0.9
        if u <= 0 or u >= 1: fo.scale = (1e-4,) * 3; continue
        a = cc + Vector((-0.6 + 0.1 * k, -0.6, 0.25 - 0.08 * k)); hit = cc + Vector((0.03 * (k - 3), 0, 0.12 * math.sin(k)))
        back = hit + Vector((-0.3 + 0.12 * k, -0.7, -0.2))
        fo.location = a.lerp(hit, u / 0.45) if u < 0.45 else hit.lerp(back, (u - 0.45) / 0.55) + Vector((0, 0, 0.15 * math.sin(math.pi * (u - 0.45) / 0.55)))
        fo.scale = (1.6,) * 3
    # ---- exhibit 8: the engraving; JOKE
    EN8.location.y = 5.33; STAMP8.scale = slam(t, T_JOKE)
    # ---- exhibit 9: 1656; Furst hops; the quill scribbles; the poem lines; coins
    Y16569.scale = (pop(t, T_FURST + 0.6, 0.25, 0.25),) * 3
    FU9.location.z = hop(t, T_FURST + 0.8, 0.03)
    sc_ = smooth(T_FURST + 0.6, T_FURST + 0.9, t)
    QU9.location = (X9 + 0.32 + 0.03 * math.sin(t * 13) * sc_, Y9 - 0.12 + 0.015 * math.sin(t * 7) * sc_, TOP9 + 0.02 + 0.008 * abs(math.sin(t * 13)) * sc_)
    P9A.scale = (pop(t, T_SCARED - 0.1, 0.25, 0.3),) * 3; P9B.scale = (pop(t, T_MONEY - 0.1, 0.25, 0.3),) * 3
    for k, c in enumerate(CO9): c.scale = (pop(t, T_MONEY + 0.12 * k, 0.15, 0.4),) * 3
    # ---- exhibit 10: the cartoons pop up one by one; CARTOONS
    for k, fr in enumerate(FR10): fr.scale = (pop(t, T_PICS - 0.3 + 0.3 * k, 0.25, 0.25),) * 3
    CT10.scale = (pop(t, T_CARTOONS, 0.25, 0.3),) * 3
    # ---- exhibit 11: ONLY 2 KNOWN; the beaks clack on 'follow'
    N11.scale = (pop(t, T_TWO, 0.25, 0.3),) * 3
    for k, m_ in enumerate(MK11):
        m_['jaw'].rotation_euler = (0.35 * max(0.0, math.sin((t - T_FOLLOW - 0.12 * k) * 9)) * smooth(T_FOLLOW, T_FOLLOW + 0.1, t) * (1 - smooth(TOTAL - 0.6, TOTAL - 0.3, t)), 0, 0)
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_SNAP, 0.006), (T_NODOC, 0.005), (T_SMELLS + 0.15, 0.004), (T_JOKE, 0.006)):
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

