# Salem 1692 as a round museum room. Frame one is right on the flames of a witch burning (the myth); the girls; the list of the accused;
# ghosts as proof in court; 30 guilty; but not one was burned - English law hanged them, 19 on Gallows Hill; Giles Corey pressed under
# stones for two days ("more weight"); his wife hanged three days later; then the camera comes back round to the flames (a seamless loop).
#   python3 salem3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props for the Salem story: flames, a pyre, a ghost, a gavel, a hill with candles, stones
M_FLAMEY = emis('flamey', (1.0, 0.72, 0.28), 4.5)                 # the hot yellow core of a flame
M_EMBER = emis('ember', (1.0, 0.45, 0.08), 6.0)
M_STICK = noisy(mat('stick', (0.22, 0.13, 0.06), 0.85), 40.0, 0.35)
M_POST = noisy(mat('post', (0.17, 0.1, 0.05), 0.75), 30.0, 0.3)
M_ROPE2 = noisy(mat('rope2', (0.55, 0.45, 0.28), 0.9), 120.0, 0.3)
M_DIRT = noisy(mat('dirt', (0.2, 0.14, 0.08), 0.95), 18.0, 0.35)
M_GHOST = mat('ghost', (0.85, 0.95, 1.0), 0.4, emit=(0.55, 0.8, 1.0), estr=1.2, alpha=0.55); M_GHOST.blend_method = 'BLEND'
M_STONE2 = noisy(mat('stone2', (0.36, 0.34, 0.31), 0.85), 14.0, 0.35, 0.1)
M_STONE3 = noisy(mat('stone3', (0.27, 0.25, 0.23), 0.85), 14.0, 0.35, 0.1)
M_HILL = noisy(mat('hill', (0.17, 0.24, 0.08), 0.9), 25.0, 0.35)
M_WAX = mat('wax', (0.92, 0.88, 0.78), 0.4, sheen=0.2)
M_BEARD = mat('beard', (0.86, 0.85, 0.82), 0.8)
M_MEET = noisy(mat('meet', (0.45, 0.35, 0.22), 0.8), 20.0, 0.2)
M_SKY = noisy(mat('sky', (0.12, 0.08, 0.06), 0.8), 4.0, 0.2)
M_PINE = noisy(mat('pine', (0.07, 0.15, 0.06), 0.85), 30.0, 0.3)
M_SEPIA = noisy(mat('sepia', (0.78, 0.68, 0.5), 0.85), 7.0, 0.12); M_SEPINK = mat('sepink', (0.2, 0.13, 0.07), 0.7)
M_SUN = emis('sun', (1.0, 0.8, 0.3), 4.0); M_MOONB = emis('moonb', (0.8, 0.86, 1.0), 2.5)


def flame_tongue(name, parent, m):
    """a teardrop flame 1 tall and 1 wide at scale 1 (base at its origin); scale it per frame"""
    prof = [(0.0, 0.0), (0.32, 0.05), (0.48, 0.18), (0.44, 0.36), (0.3, 0.58), (0.14, 0.8), (0.04, 0.94), (0.0, 1.0)]
    return lathe(name, prof, 20, m, parent)


def fire(name, parent, loc, n=14, rad=0.07, seed=0, lt_e=60.0):
    """a fire: n flame tongues round a ring (outer red, inner orange, a yellow core), embers and a flickering light.
    returns dict root, tongues [(obj, (x, y), base h, seed)], embers, light"""
    rt = empty(name, parent, loc=loc); rr = random.Random(seed); T_ = []
    for k in range(n):
        a_ = 2 * math.pi * k / n + rr.uniform(-0.2, 0.2); r_ = rad * (0.4 + 0.6 * rr.random())
        m = (M_FLAME, M_FLAME2, M_FLAMEY)[k % 3]
        o = flame_tongue(f'{name}_t{k}', rt, m); T_.append((o, (r_ * math.cos(a_), r_ * math.sin(a_)), 0.9 + 0.5 * rr.random(), rr.uniform(0, 50)))
    for k in range(4):                                   # the bright core
        o = flame_tongue(f'{name}_c{k}', rt, M_FLAMEY); T_.append((o, (0.015 * math.cos(k * 1.6), 0.015 * math.sin(k * 1.6)), 1.3, rr.uniform(0, 50)))
    EM = [(prim('uv_sphere', f'{name}_e{k}', M_EMBER, rt, loc=(0, 0, 0), segments=6, ring_count=4, radius=1.0), rr.random(), rr.uniform(-1, 1), rr.uniform(-1, 1)) for k in range(12)]
    lt = bpy.data.lights.new(name + '_l', 'POINT'); lt.energy = lt_e; lt.color = (1.0, 0.55, 0.2); lt.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(name + '_l', lt); S.collection.objects.link(lo); lo.parent = rt; lo.location = (0, 0, 0.12)
    return dict(root=rt, tongues=T_, embers=EM, light=lo, light_e=lt_e, rad=rad)


def fire_frame(F, t, level, height=0.22, wid=0.05):
    """flames at `level` (0 out .. 1 full); t should be the wrapped time so the loop seam matches"""
    for o, (x_, y_), hb, sd in F['tongues']:
        f_ = 0.75 + 0.25 * wob(t, 6.0, sd) + 0.12 * math.sin(t * 17 + sd)
        h_ = max(1e-4, height * hb * f_ * level); w_ = max(1e-4, wid * (0.8 + 0.3 * wob(t, 4.0, sd + 9)) * min(1.0, 0.3 + level))
        o.scale = (w_, w_, h_); o.location = (x_ * (0.6 + 0.4 * level), y_ * (0.6 + 0.4 * level), 0.0)
        o.rotation_euler = (0.25 * wob(t, 3.0, sd + 2), 0.25 * wob(t, 3.0, sd + 5), 0)
    for k, (o, ph, dx, dy) in enumerate(F['embers']):
        u = (t * 0.7 + ph) % 1.0
        o.location = (F['rad'] * dx + 0.04 * math.sin(u * 9 + k), F['rad'] * dy, 0.05 + 0.55 * u * level)
        o.scale = ((0.006 * (1 - u) * (level > 0.05)) + 1e-4,) * 3
    F['light'].data.energy = F['light_e'] * level * (0.8 + 0.25 * wob(t, 9.0, 3.0))


def pyre(name, parent, loc, s=1.0, seed=1):
    """a stake in a pile of sticks on a dirt patch: post about 0.5 tall at s = 1; returns dict root, post_top, base"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rr = random.Random(seed)
    prim('cylinder', name + '_dirt', M_DIRT, rt, loc=(0, 0, 0.004), vertices=40, radius=0.22, depth=0.008)
    prim('cylinder', name + '_post', M_POST, rt, loc=(0, 0.035, 0.26), vertices=12, radius=0.016, depth=0.52)
    for k in range(46):                                   # sticks leaning into the post
        a_ = 2 * math.pi * k / 46 + rr.uniform(-0.1, 0.1); r0 = rr.uniform(0.09, 0.15); top = rr.uniform(0.05, 0.12)
        p0 = (r0 * math.cos(a_), 0.035 + r0 * math.sin(a_), 0.006); p1 = (0.03 * math.cos(a_), 0.035 + 0.03 * math.sin(a_), top)
        tube(f'{name}_s{k}', [p0, p1], 0.005 + 0.003 * rr.random(), M_STICK, rt, seg=6)
    return dict(root=rt)


def ghost(name, parent, loc, s=1.0):
    """a see-through glowing ghost about 0.2 tall at s = 1: a round head, a wavy sheet hem, two dark eyes and a mouth"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prof = [(0.0, 0.2), (0.04, 0.198), (0.065, 0.18), (0.07, 0.15), (0.062, 0.1), (0.07, 0.05), (0.085, 0.0)]
    lathe(name + '_b', prof, 32, M_GHOST, rt)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_e{sx}', M_HAT, rt, loc=(0.022 * sx, -0.062, 0.15), segments=10, ring_count=6, radius=1.0, scale=(0.011, 0.006, 0.016))
    prim('uv_sphere', name + '_m', M_HAT, rt, loc=(0, -0.066, 0.11), segments=10, ring_count=6, radius=1.0, scale=(0.012, 0.006, 0.018))
    for sx in (-1, 1): tube(f'{name}_a{sx}', [(0.06 * sx, 0, 0.12), (0.11 * sx, -0.03, 0.15), (0.13 * sx, -0.05, 0.19)], 0.014, M_GHOST, rt, seg=8)
    lt = bpy.data.lights.new(name + '_l', 'POINT'); lt.energy = 4.0; lt.color = (0.6, 0.85, 1.0); lt.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(name + '_l', lt); S.collection.objects.link(lo); lo.parent = rt; lo.location = (0, -0.1, 0.12)
    return rt


def gavel(name, parent, loc, s=1.0):
    """a judge's gavel lying on its block; returns the pivot (rotation y lifts the head)"""
    prim('cylinder', name + '_blk', M_WOODDK, parent, loc=loc, vertices=24, radius=0.05 * s, depth=0.02 * s)
    pv = empty(name + '_pv', parent, loc=(loc[0] + 0.12 * s, loc[1], loc[2] + 0.025 * s))
    tube(name + '_h', [(0, 0, 0), (-0.12 * s, 0, 0)], 0.008 * s, M_WOOD, pv, seg=10)
    o = prim('cylinder', name + '_hd', M_WOOD, pv, loc=(-0.12 * s, 0, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.022 * s, depth=0.08 * s)
    return pv


def stone(name, parent, r_, seed, m=None):
    rr = random.Random(seed)
    o = prim('ico_sphere', name, m or (M_STONE2 if seed % 2 else M_STONE3), parent, loc=(0, 0, -50), subdivisions=2, radius=1.0,
             scale=(r_ * rr.uniform(1.1, 1.4), r_ * rr.uniform(0.9, 1.15), r_ * rr.uniform(0.55, 0.75)))
    me = o.data
    for v in me.vertices: v.co *= 1.0 + 0.12 * mnoise.noise(v.co * 3.0 + Vector((seed, seed * 0.3, 0)))
    for p in me.polygons: p.use_smooth = False
    return o


def candle(name, parent, loc, s=1.0, m_fl=None, h=0.04):
    """a small candle h tall; returns its flame object (scale it to light it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_w', M_WAX, rt, loc=(0, 0, h / 2), vertices=12, radius=0.008, depth=h)
    f_ = flame_tongue(name + '_f', rt, m_fl or M_FLAMEY); f_.location = (0, 0, h + 0.002); f_.scale = (1e-4,) * 3
    return f_


def tree(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_tr', M_WOODDK, rt, loc=(0, 0, 0.03), vertices=8, radius=0.008, depth=0.06)
    for k, (z_, r_) in enumerate(((0.06, 0.05), (0.1, 0.038), (0.135, 0.025))): prim('cone', f'{name}_c{k}', M_PINE, rt, loc=(0, 0, z_), vertices=12, radius1=r_, radius2=0.0, depth=0.07)
    return rt


def meeting_house(name, parent, loc, s=1.0, rz=0.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_b', (0.2, 0.14, 0.1), (0, 0, 0.05), M_MEET, bv=0.004, parent=rt)
    o = prim('cylinder', name + '_r', M_ROOF, rt, loc=(0, 0, 0.1), rot=(0, R(90), 0), vertices=3, radius=0.1, depth=0.22); o.scale = (1.0, 0.85, 1.0)
    box(name + '_d', (0.035, 0.004, 0.06), (0, -0.071, 0.03), M_WOODDK, parent=rt)
    for sx in (-1, 1): box(f'{name}_w{sx}', (0.03, 0.004, 0.03), (0.06 * sx, -0.071, 0.06), M_LAMP, parent=rt)
    box(name + '_bt', (0.04, 0.04, 0.07), (0, 0, 0.17), M_MEET, parent=rt); prim('cone', name + '_sp', M_ROOF, rt, loc=(0, 0, 0.23), vertices=4, radius1=0.035, radius2=0.0, depth=0.06)
    return rt


def beard(name, fig, s):
    """an old man's white beard and hair on a figure() made at scale s (the figure root is `fig`)"""
    prim('uv_sphere', name + '_bd', M_BEARD, fig, loc=(0, -0.012, 0.096), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.008, 0.014))
    for sx in (-1, 1): prim('uv_sphere', f'{name}_hr{sx}', M_BEARD, fig, loc=(0.016 * sx, 0.002, 0.108), segments=10, ring_count=6, radius=1.0, scale=(0.005, 0.009, 0.008))

# ================================================================ set: a round museum room, the Salem witch trials in 9 exhibits round the wall
N_EX = 9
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

# ---------------------------------------------------------------- exhibit helpers (everything in an exhibit's own frame: x right, y toward its wall, z up)
def plate(name, k, x, y, z, body, w=0.5, size=0.03, h=0.075):
    box(name, (w, 0.012, h), (x, y, z), M_GILT, bv=0.003, parent=EX[k])
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, EX[k], extrude=0.001)


def pedestal(name, k, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, EX[k], loc=(x, y, 0))
    return h


def plinth(name, k, w, d, h, x=0.0, y=0.1):
    """a dark wooden display block with a thin top board; returns its top height"""
    box(name, (w, d, h), (x, y, h / 2), M_WOODDK, bv=0.012, parent=EX[k])
    box(name + 't', (w + 0.03, d + 0.03, 0.025), (x, y, h + 0.012), M_WOOD, bv=0.006, parent=EX[k]); return h + 0.025


def face_center(a_deg):
    """rotation z for a figure standing at angle a round a centre so it faces the centre"""
    return R(a_deg) - math.pi / 2


# ================================================================ exhibit 0: the myth - a stake in flames, the village watching (frame one is right on the flames)
K0 = 0
TOP0 = plinth('pl0b', K0, 1.05, 0.85, 0.95)
prim('cylinder', 'pl0g', M_GRASS, EX[K0], loc=(0, 0.1, TOP0 + 0.01), vertices=64, radius=0.5, depth=0.02)
G0 = TOP0 + 0.02
PY0 = pyre('py0', EX[K0], (0, 0.12, G0), 1.0)
LADY0 = figure('lady0', 'lady', M_DRESS[4], (0, 0.085, G0 + 0.075), 1.55, parent=EX[K0])
FI0 = fire('fi0', EX[K0], (0, 0.11, G0 + 0.01), n=16, rad=0.11, seed=4, lt_e=70.0)
CROWD0 = []
for j, (ang, rd, kind, m_) in enumerate(((-28, 0.36, 'man', M_COAT[0]), (2, 0.38, 'lady', M_DRESS[0]), (28, 0.37, 'official', M_OFFC), (55, 0.36, 'man', M_COAT[1]),
                                          (125, 0.36, 'lady', M_DRESS[2]), (152, 0.37, 'man', M_COAT[2]), (178, 0.38, 'lady', M_DRESS[1]), (208, 0.36, 'man', M_COAT[3]))):
    p_ = (rd * math.cos(R(ang)), 0.1 + rd * math.sin(R(ang)), G0)
    CROWD0.append((figure(f'cr0{j}', kind, m_, p_, 1.45, parent=EX[K0], rz=face_center(ang)), p_, j))
meeting_house('mh0', EX[K0], (0.26, 0.42, G0), 1.25, rz=R(-12))
for j, (x_, y_, s_) in enumerate(((-0.36, 0.36, 1.3), (-0.2, 0.47, 1.0), (0.43, 0.25, 1.1), (-0.44, 0.16, 0.9))): tree(f'tr0{j}', EX[K0], (x_, y_, G0), s_)
plate('pl0', K0, 0, -0.33, 0.8, 'SALEM VILLAGE, 1692', 0.55, 0.03)
wall_sign('sg0', K0, 0, 2.3, 'SALEM, 1692', 1.6, 0.42, 0.18)
track_spot('e0', K0, (0, 0.1, 1.15), 700, ang=40)

# ================================================================ exhibit 1: January 1692 - two girls scream and twist on the floor
K1 = 1
TOP1 = plinth('pl1b', K1, 1.05, 0.8, 0.9)
box('rm1f', (0.95, 0.62, 0.012), (0, 0.1, TOP1 + 0.006), M_WOODF, parent=EX[K1]); G1 = TOP1 + 0.012
box('rm1w', (0.95, 0.03, 0.42), (0, 0.42, G1 + 0.21), M_WALLW, bv=0.004, parent=EX[K1])
box('rm1fp', (0.24, 0.05, 0.2), (0.22, 0.395, G1 + 0.1), M_STONE, bv=0.004, parent=EX[K1])
box('rm1fi', (0.14, 0.01, 0.1), (0.22, 0.369, G1 + 0.06), M_LAMP, parent=EX[K1])
box('rm1wn', (0.14, 0.01, 0.12), (-0.25, 0.404, G1 + 0.26), M_NIGHT, parent=EX[K1])
for sx in (-1, 0, 1): box(f'rm1wb{sx}', (0.006 if sx else 0.15, 0.012, 0.13 if sx else 0.006), (-0.25 + 0.07 * sx, 0.4, G1 + 0.26), M_WOOD, parent=EX[K1])
GIRLS1 = [figure('g1a', 'lady', M_DRESS[0], (-0.12, -0.02, G1), 1.15, parent=EX[K1], rz=R(10)),
          figure('g1b', 'lady', M_DRESS[3], (0.1, 0.02, G1), 1.1, parent=EX[K1], rz=R(-15))]
ADULT1 = [figure('ad1a', 'man', M_COAT[1], (0.36, 0.2, G1), 1.5, parent=EX[K1], rz=R(-60)), figure('ad1b', 'lady', M_DRESS[2], (-0.37, 0.22, G1), 1.45, parent=EX[K1], rz=R(55))]
BANG1 = []                                             # little red "!" marks that pop round the girls' heads
for j in range(6):
    o = text3d(f'bg1{j}', '!', 0.05, (0, 0, 0), (R(90), 0, 0), M_STAMP, EX[K1], extrude=0.004); hide(o); BANG1.append(o)
plate('pl1', K1, 0, -0.31, 0.78, 'BETTY PARRIS, 9\nABIGAIL WILLIAMS, 11', 0.56, 0.026, h=0.1)
wall_sign('sg1', K1, 0, 2.3, 'JANUARY 1692', 1.5, 0.4, 0.17)
track_spot('e1', K1, (0, 0.1, 1.05), 850, ang=40)

# ================================================================ exhibit 2: the list of the accused fills up; 200+
K2 = 2
BD2 = empty('bd2', EX[K2], loc=(0, WALLY - 0.15, 1.72))
box('bd2p', (1.3, 0.02, 1.1), (0, 0, 0), M_PARCH, parent=BD2); box('bd2f', (1.38, 0.016, 1.18), (0, 0.008, 0), M_WOODDK, bv=0.008, parent=BD2)
text3d('bd2h', 'ACCUSED', 0.13, (0, -0.014, 0.42), (R(90), 0, 0), M_SEPINK, BD2, extrude=0.003)
NAMES2 = ['TITUBA', 'SARAH GOOD', 'SARAH OSBORNE', 'MARTHA COREY', 'REBECCA NURSE', 'BRIDGET BISHOP',
          'JOHN PROCTOR', 'GILES COREY', 'MARY EASTEY', 'SUSANNAH MARTIN', 'GEORGE BURROUGHS', 'JOHN WILLARD']
TAGS2 = []
for j, nm in enumerate(NAMES2):
    c_, r_ = j % 3, j // 3
    tg = empty(f'tg2{j}', BD2, loc=(-0.42 + 0.42 * c_, -0.02, 0.22 - 0.17 * r_)); tg.rotation_euler = (0, R(3 * ((j * 7) % 5 - 2)), 0)
    box(f'tg2b{j}', (0.38, 0.01, 0.11), (0, 0, 0), M_PAPER, bv=0.004, parent=tg)
    text3d(f'tg2t{j}', nm, 0.034 if len(nm) < 14 else 0.028, (0, -0.007, 0), (R(90), 0, 0), M_INK, tg, extrude=0.001)
    TAGS2.append(hide(tg))
STAMP2 = stamp_text('stamp2', '200+', 0.3, (0.02, -0.06, -0.05), (R(90), 0, 0), M_STAMP, BD2, rz=R(-10)); hide(STAMP2)
TOP2 = table('tab2', K2, 0, -0.05, 0.9, 0.4, 0.78)
QU2 = empty('qu2', EX[K2], loc=(0.25, -0.08, TOP2))
lathe('qu2i', [(0.0, 0.0), (0.03, 0.0), (0.032, 0.03), (0.02, 0.045), (0.0, 0.045)], 20, M_INK, QU2)
tube('qu2s', [(0.01, 0, 0.03), (0.05, 0.03, 0.22)], 0.003, M_WHITE, QU2, seg=6)
prim('uv_sphere', 'qu2f', M_WHITE, QU2, loc=(0.04, 0.025, 0.17), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
box('bk2', (0.3, 0.22, 0.04), (-0.18, -0.06, TOP2 + 0.02), M_LEATHER, bv=0.006, parent=EX[K2])
track_spot('e2', K2, (0, WALLY - 0.2, 1.65), 950, ang=44, back=1.0)

# ================================================================ exhibit 3: the courtroom - ghosts as proof; the judges believe it; the gavel: 30 guilty
K3 = 3
TOP3 = plinth('pl3b', K3, 1.15, 0.85, 0.85)
box('ct3f', (1.05, 0.7, 0.012), (0, 0.1, TOP3 + 0.006), M_WOODF, parent=EX[K3]); G3 = TOP3 + 0.012
box('ct3d', (0.75, 0.2, 0.06), (0, 0.33, G3 + 0.03), M_WOOD, bv=0.006, parent=EX[K3])
box('ct3b', (0.66, 0.11, 0.15), (0, 0.2, G3 + 0.075), M_WOOD, bv=0.008, parent=EX[K3])
box('ct3bt', (0.7, 0.14, 0.012), (0, 0.2, G3 + 0.156), M_WOODDK, bv=0.004, parent=EX[K3])
JUDGES3 = [figure(f'jd3{j}', 'official', M_OFFC if j == 1 else M_COAT[1], (-0.2 + 0.2 * j, 0.33, G3 + 0.06), 1.4, parent=EX[K3]) for j in range(3)]
GAV3 = gavel('gv3', EX[K3], (0.08, 0.17, G3 + 0.162), 1.35)
GIRL3 = figure('gl3', 'lady', M_DRESS[0], (-0.24, -0.04, G3), 1.15, parent=EX[K3], rz=R(70))
ACC3 = figure('ac3', 'lady', M_DRESS[2], (0.24, -0.05, G3), 1.4, parent=EX[K3], rz=R(-70))
GH3 = ghost('gh3', EX[K3], (0, 0, 0), 0.75); hide(GH3)
GUILTY3 = wall_sign('sg3', K3, 0, 2.1, '30 GUILTY', 1.4, 0.38, 0.17, m_txt=M_STAMP); hide(GUILTY3)
plate('pl3', K3, 0, -0.33, 0.72, 'SPECTRAL EVIDENCE', 0.5, 0.03)
track_spot('e3', K3, (0, 0.15, 1.05), 950, ang=42)

# ================================================================ exhibit 4: the twist begins - the burning picture is a MYTH; English law: hanging
K4 = 4
PA4 = empty('pa4', EX[K4], loc=(-0.1, WALLY - 0.15, 1.72)); PA4.scale = (0.82, 1.0, 0.82)
box('pa4c', (0.85, 0.02, 0.7), (0, 0, 0), M_SEPIA, parent=PA4); box('pa4f', (0.93, 0.016, 0.78), (0, 0.008, 0), M_GILT, bv=0.008, parent=PA4)
box('pa4p', (0.03, 0.01, 0.42), (0, -0.014, -0.02), M_SEPINK, parent=PA4)                          # the stake, drawn flat
for j in range(7):                                                                                  # flat flames
    o = prim('cone', f'pa4fl{j}', (M_FLAME, M_FLAME2)[j % 2], PA4, loc=(-0.15 + 0.05 * j, -0.018, -0.17 + 0.03 * (j % 3)), vertices=12, radius1=0.045, radius2=0.0, depth=0.16)
    o.scale = (1.0, 0.05, 1.0)
PF4 = figure('pf4', 'lady', M_SEPINK, (0, -0.02, -0.2), 2.0, parent=PA4); PF4.scale = (2.0, 0.08, 2.0)
for j, x_ in enumerate((-0.33, -0.2, 0.2, 0.33)):
    f_ = figure(f'pc4{j}', 'man', M_SEPINK, (x_, -0.02, -0.33), 1.2, parent=PA4); f_.scale = (1.2, 0.06, 1.2)
STAMP4 = stamp_text('stamp4', 'MYTH', 0.22, (0, -0.07, 0.04), (R(90), 0, 0), M_STAMP, PA4, rz=R(-12)); hide(STAMP4)
TOP4 = pedestal('pd4', K4, 0.26, -0.12, 1.0, 0.24)
BK4 = empty('bk4', EX[K4], loc=(0.26, -0.12, TOP4 + 0.02)); BK4.rotation_euler = (R(25), 0, 0)
box('bk4s', (0.06, 0.18, 0.03), (0, 0.05, -0.02), M_WOODDK, parent=BK4)
PGL4 = empty('pgl4', BK4, loc=(0, 0, 0.013)); PGR4 = empty('pgr4', BK4, loc=(0, 0, 0))   # the left page hinges at the right page's top, so it folds over on top
box('bk4l', (0.2, 0.26, 0.012), (-0.1, 0, -0.007), M_PAPER, bv=0.002, parent=PGL4); box('bk4r', (0.2, 0.26, 0.012), (0.1, 0, 0.006), M_PAPER, bv=0.002, parent=PGR4)
box('bk4cl', (0.205, 0.27, 0.006), (-0.1, 0, -0.016), M_LEATHER, parent=PGL4); box('bk4cr', (0.205, 0.27, 0.006), (0.1, 0, -0.003), M_LEATHER, parent=PGR4)
text3d('bk4t1', 'ENGLISH\nLAW', 0.035, (-0.1, 0.0, -0.0005), (0, 0, 0), M_INK, PGL4, extrude=0.0008)
text3d('bk4t2', 'WITCHES\nARE\nHANGED', 0.03, (0.1, 0.0, 0.0125), (0, 0, 0), M_STAMP, PGR4, extrude=0.0008)
plate('pl4', K4, 0.26, -0.37, 0.8, 'THE LAW, 1692', 0.4, 0.028)
track_spot('e4', K4, (0, 0.2, 1.4), 950, ang=46)

# ================================================================ exhibit 5: Gallows Hill - 19 candles light one by one
K5 = 5
TOP5 = pedestal('pd5', K5, 0, 0.05, 0.9, 0.42)
prim('uv_sphere', 'hl5', M_PINE, EX[K5], loc=(0, 0.05, TOP5), segments=48, ring_count=24, radius=1.0, scale=(0.37, 0.37, 0.2))
for j, (x_, y_) in enumerate(((-0.2, 0.12), (0.18, 0.18), (-0.05, -0.2), (0.24, -0.1))):
    prim('ico_sphere', f'hl5r{j}', M_STONE, EX[K5], loc=(x_, 0.05 + y_, TOP5 + 0.2 * math.sqrt(max(0, 1 - (x_ * x_ + y_ * y_) / 0.37 ** 2)) - 0.01), subdivisions=1, radius=0.025)
tree('tr5', EX[K5], (0.12, 0.05 + 0.2, TOP5 + 0.2 * math.sqrt(1 - (0.12 ** 2 + 0.2 ** 2) / 0.37 ** 2) - 0.01), 1.4)
CAN5 = []
for j in range(19):
    a_ = 2.39996 * j; rr_ = 0.06 + 0.24 * math.sqrt((j + 0.5) / 19)
    x_, y_ = rr_ * math.cos(a_), rr_ * math.sin(a_)
    z_ = TOP5 + 0.2 * math.sqrt(max(0.0, 1 - (x_ * x_ + y_ * y_) / 0.37 ** 2)) - 0.004
    CAN5.append(candle(f'cn5{j}', EX[K5], (x_, 0.05 + y_, z_), 1.25, m_fl=M_FLAME2, h=0.025))
N19 = wall_sign('sg5', K5, 0, 2.05, '19 HANGED', 1.4, 0.38, 0.17, m_txt=M_STAMP); hide(N19)
plate('pl5', K5, 0, -0.38, 0.8, 'GALLOWS HILL', 0.45, 0.03)
CANL5 = light_at('cnl5', 'POINT', LW(K5, 0, 0.05, TOP5 + 0.35), LW(K5, 0, 0.05, TOP5), 0.0, (1.0, 0.6, 0.25), 0.1)
track_spot('e5', K5, (0, 0.05, 1.05), 800, ang=38)

# ================================================================ exhibit 6: one old farmer got something even worse - Giles Corey in a narrow spot
K6 = 6
TOP6 = pedestal('pd6', K6, 0, 0.05, 1.0, 0.3)
GC6 = figure('gc6', 'man', M_COAT[0], (0, 0.05, TOP6), 2.4, parent=EX[K6]); beard('gc6b', GC6, 2.4)
plate('pl6', K6, 0, -0.27, 0.8, 'GILES COREY', 0.42, 0.032)
track_spot('e6', K6, (0, 0.05, 1.2), 900, ang=30)

# ================================================================ exhibit 7: pressed under stones; two days; "more weight"
K7 = 7
TOP7 = plinth('pl7b', K7, 1.1, 0.8, 0.85)
box('gr7', (0.98, 0.66, 0.016), (0, 0.1, TOP7 + 0.008), M_DIRT, parent=EX[K7]); G7 = TOP7 + 0.016
S7 = 2.6; LIFT7 = 0.074
GC7 = figure('gc7', 'man', M_COAT[0], (0.18, 0.02, G7 + LIFT7), S7, parent=EX[K7]); GC7.rotation_euler = (R(-90), 0, R(90)); beard('gc7b', GC7, S7)
for o_ in GC7.children:
    if o_.name in ('gc7_br', 'gc7_cr'): o_.hide_render = True
prim('uv_sphere', 'gc7hr', M_BEARD, GC7, loc=(0, 0.002, 0.116), segments=14, ring_count=8, radius=1.0, scale=(0.017, 0.017, 0.012))
KEY7 = light_at('key7', 'AREA', LW(K7, -0.5, -0.7, 1.6), LW(K7, 0, 0.02, 0.95), 60, (1.0, 0.92, 0.82), 0.6); MUSEUM_LIGHTS.append((KEY7, 60))
BZ7 = G7 + LIFT7 + 0.0624 + 0.006 + 0.007                     # the board's middle: just over his chest
box('bo7', (0.21, 0.13, 0.014), (0.0, 0.02, BZ7), M_WOOD, bv=0.002, parent=EX[K7])
ST7 = []                                                        # (stone, landing spot, radius)
rr7 = random.Random(11)
spots7 = [(-0.065, -0.03), (0.0, 0.03), (0.07, -0.025), (-0.04, 0.035), (0.045, 0.03), (0.0, -0.035),
          (-0.03, 0.0), (0.04, 0.0), (0.0, 0.01), (-0.06, 0.02), (0.06, -0.005), (0.0, 0.0)]
lay7 = [0, 0, 0, 0, 0, 0, 1, 1, 2, 1, 1, 3]
for j, (x_, y_) in enumerate(spots7):
    r_ = 0.034 if j < 6 else (0.03 if j < 11 else 0.045)
    o = stone(f'st7{j}', EX[K7], r_, j + 3)
    ST7.append((o, Vector((x_, 0.02 + y_, BZ7 + 0.007 + r_ * 0.62 + 0.045 * lay7[j])), r_))
SH7 = figure('sh7', 'official', M_OFFC, (-0.34, 0.2, G7), 1.5, parent=EX[K7], rz=R(-140))
MEN7 = [figure('mn7a', 'man', M_COAT[2], (0.36, 0.24, G7), 1.45, parent=EX[K7], rz=R(150)), figure('mn7b', 'man', M_COAT[3], (0.4, -0.06, G7), 1.4, parent=EX[K7], rz=R(110)),
        figure('mn7c', 'lady', M_DRESS[1], (-0.4, -0.08, G7), 1.4, parent=EX[K7], rz=R(-115))]
tube('arc7', [(0.36 * math.cos(math.pi * q), 0.36, G7 + 0.36 * math.sin(math.pi * q)) for q in [i / 24 for i in range(25)]], 0.003, M_BRASS, EX[K7], seg=6, caps=True)
SUN7 = prim('uv_sphere', 'sun7', M_SUN, EX[K7], loc=(0, 0, -50), segments=16, ring_count=10, radius=0.03)
MOON7 = prim('uv_sphere', 'moon7', M_MOONB, EX[K7], loc=(0, 0, -50), segments=16, ring_count=10, radius=0.026)
plate('pl7', K7, 0, -0.31, 0.7, 'SEPTEMBER 1692', 0.45, 0.03)
track_spot('e7', K7, (0, 0.05, 1.0), 950, ang=40)

# ================================================================ exhibit 8: three days later they hanged his wife - Martha's portrait; the candle goes out
K8 = 8
PT8 = empty('pt8', EX[K8], loc=(0, WALLY - 0.15, 1.75))
box('pt8c', (0.62, 0.02, 0.78), (0, 0, 0), M_SEPIA, parent=PT8); box('pt8f', (0.72, 0.016, 0.88), (0, 0.008, 0), M_GILT, bv=0.01, parent=PT8)
MC8 = figure('mc8', 'lady', M_DRESS[1], (0, -0.02, -0.33), 4.4, parent=PT8); MC8.scale = (4.4, 0.08, 4.4)
RB8 = empty('rb8', PT8, loc=(0.25, -0.03, 0.33)); box('rb8b', (0.36, 0.01, 0.05), (0, 0, 0), M_HAT, rot=(0, R(45), 0), parent=RB8); hide(RB8)
TOP8 = table('tab8', K8, 0, -0.1, 0.55, 0.35, 0.92)
CF8 = candle('cn8', EX[K8], (0.0, -0.12, TOP8), 3.0)
SM8 = puffs('sm8', 6)
plate('pl8', K8, 0, -0.29, 0.78, 'MARTHA COREY\nSEPT. 22, 1692', 0.42, 0.026, h=0.1)
track_spot('e8', K8, (0, 0.2, 1.4), 900, ang=42)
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
    """time measured from the loop seam: runs ... -2, -1, 0, 1, 2 ... across the end and the start of the video, so anything driven by it matches at the seam"""
    return t if t < TOTAL / 2 else t - TOTAL


C0 = ((0.1, -0.6, 1.2), (0.0, 0.1, 1.12), 28)                       # frame one: right on the flames (and the loop's last frame)
CK = [
    CKL(0.0, K0, *C0),
    CKL(T_VILLAGE, K0, (0.16, -1.15, 1.38), (0.0, 0.1, 1.12), 28),                                 # ease back: the village watching
    CKL(B[1] - 0.6, K0, (0.2, -1.6, 1.55), (0.0, 0.12, 1.12), 28),
    CKL(B[1] + 0.5, K1, (-0.05, -1.25, 1.35), (0.0, 0.08, 1.0), 30),                                # the girls
    CKL(B[2] - 0.55, K1, (0.0, -1.02, 1.27), (0.0, 0.08, 0.98), 30),
    CKL(B[2] + 0.5, K2, (0.05, -1.45, 1.68), (0.0, WALLY, 1.66), 30),                               # the list of the accused
    CKL(B[3] - 0.55, K2, (0.02, -1.28, 1.66), (0.0, WALLY, 1.64), 30),
    CKL(B[3] + 0.5, K3, (0.05, -1.35, 1.38), (0.0, 0.12, 1.02), 30),                                # the courtroom and the ghost
    CKL(T_JUDGES, K3, (0.02, -1.2, 1.36), (0.0, 0.15, 1.04), 30),
    CKL(T_GUILTY - 0.6, K3, (0.02, -0.72, 1.24), (0.02, 0.17, 1.03), 32),                             # in on the gavel
    CKL(B[5] - 0.3, K3, (0.02, -0.68, 1.23), (0.02, 0.17, 1.03), 32),
    CKL(B[5] + 0.45, K4, (0.0, -1.5, 1.55), (0.02, 0.3, 1.42), 30),                                # MYTH; the law book
    CKL(T_ENGLISH - 0.4, K4, (0.02, -1.45, 1.55), (0.04, 0.3, 1.42), 30),
    CKL(T_NINETEEN - 0.35, K4, (0.18, -0.95, 1.38), (0.26, 0.0, 1.05), 30),
    CKL(T_NINETEEN + 0.35, K5, (0.0, -1.2, 1.45), (0.0, 0.05, 1.05), 30),                           # Gallows Hill
    CKL(B[6] - 0.4, K5, (0.02, -1.1, 1.42), (0.0, 0.05, 1.05), 30),
    CKL(B[6] + 0.45, K6, (0.04, -1.15, 1.38), (0.0, 0.05, 1.2), 32),                                # Giles Corey
    CKL(B[7] - 0.45, K6, (0.02, -0.9, 1.32), (0.0, 0.05, 1.2), 32),
    CKL(B[7] + 0.5, K7, (0.05, -1.25, 1.42), (0.0, 0.05, 0.98), 30),                                # the stones
    CKL(T_PILED, K7, (0.03, -1.05, 1.32), (0.0, 0.04, 0.98), 30),
    CKL(B[8], K7, (0.0, -0.9, 1.24), (0.0, 0.03, 0.98), 31),
    CKL(T_MORE - 0.2, K7, (-0.02, -0.82, 1.22), (0.0, 0.03, 0.98), 31),
    CKL(B[9] - 0.45, K7, (-0.01, -0.8, 1.21), (0.0, 0.03, 0.98), 31),
    CKL(B[9] + 0.45, K8, (0.0, -1.3, 1.55), (0.0, 0.3, 1.42), 30),                                  # Martha
    CKL(B[10] - 0.25, K8, (0.02, -1.2, 1.53), (0.0, 0.3, 1.42), 30),
    CKL(B[10] + 0.6, K0, (0.18, -1.45, 1.5), (0.0, 0.12, 1.13), 28),                                 # back round to the fire ...
    CKL(TOTAL, K0, *C0),                                                                              # ... and in on the flames: frame one again
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


STONE_T = [T_PILED - 0.1 + (T_TOP + 0.5 - (T_PILED - 0.1)) * j / 5 for j in range(6)] + [B[8] + 0.1 + (T_MORE - 0.35 - B[8] - 0.1) * j / 4 for j in range(5)] + [T_MORE + 0.08]
SPOTE6 = SPOTS['e6']


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); tw = wrap_t(t)
    dim = 1 - 0.6 * smooth(T_WORSE - 0.5, T_WORSE, t) * (1 - smooth(B[7] + 0.2, B[7] + 0.9, t))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e * dim
    SPOTE6[0].data.energy = SPOTE6[1] * (1 + 0.8 * (1 - dim))
    # ---- exhibit 0: the flames race up the stake (driven by the seam time, so the end runs into frame one); the crowd bobs
    lvl = 0.22 + 0.78 * smooth(-1.3, 1.4, tw)
    fire_frame(FI0, tw, lvl, height=0.27, wid=0.075)
    for fg, p_, j in CROWD0: fg.location.z = p_[2] + 0.008 * abs(math.sin(tw * 4.5 + j * 1.3))
    LADY0.rotation_euler = (0, 0.05 * math.sin(tw * 5.0), 0)
    # ---- exhibit 1: the girls tremble, drop to the floor and twist; red marks pop; the grown-ups lean back
    fa = smooth(T_SCREAMED - 0.25, T_SCREAMED + 0.15, t)
    for j, g in enumerate(GIRLS1):
        s_ = (1.15, 1.1)[j]; tr = 0.05 * math.sin(t * 30 + j) * smooth(T_GIRLS - 0.3, T_GIRLS, t) * (1 - fa)
        tw_ = fa * 0.55 * math.sin(t * 8.5 + 2.1 * j) * (1 - 0.6 * smooth(B[2] + 0.5, B[2] + 1.0, t))
        g.rotation_euler = (-R(86) * fa, tw_ + tr, lerp((R(10), R(-15))[j], (R(90), R(-90))[j], fa))
        g.location.z = G1 + 0.037 * s_ * fa + 0.006 * fa * abs(math.sin(t * 8.5 + j))
    for j, o in enumerate(BANG1):
        g = GIRLS1[j % 2]; on = smooth(T_SCREAMED, T_SCREAMED + 0.05, t) * (1 - smooth(B[2] + 0.6, B[2] + 0.8, t))
        ph = ((t - T_SCREAMED - 0.19 * j) % 0.62) / 0.62
        o.location = g.location + Vector((0.06 * (1 if j % 3 else -1) + (-0.05 if j % 2 else 0.05), -0.03, 0.05 + 0.03 * (j // 2)))
        o.scale = (max(1e-4, on * math.sin(math.pi * ph) * 1.2),) * 3
    for j, a_ in enumerate(ADULT1): a_.rotation_euler = (R(8) * fa, 0, (R(-60), R(55))[j])
    # ---- exhibit 2: the names pop onto the board one after another; 200+ slams on
    for j, tg in enumerate(TAGS2): tg.scale = (pop(t, T_NAMING - 0.25 + j * (T_HUNDRED - T_NAMING + 0.1) / 12, 0.18, 0.35),) * 3
    STAMP2.scale = slam(t, T_HUNDRED + 0.05)
    QU2.rotation_euler = (0, 0, 0.15 * math.sin(t * 9) * smooth(B[2] - 0.2, B[2], t))
    # ---- exhibit 3: a ghost swirls; it dives at the girl; the judges nod; the gavel comes down: guilty
    gon = pop(t, T_GHOSTS - 0.25, 0.3, 0.25)
    ang = t * 3.2; base = Vector((0.1 * math.cos(ang), -0.02 + 0.05 * math.sin(ang), G3 + 0.25 + 0.02 * math.sin(t * 5)))
    dv = math.sin(math.pi * clamp((t - T_ATTACK + 0.1) / 0.7, 0, 1)); girl_h = Vector((-0.24, -0.04, G3 + 0.17))
    GH3.location = base.lerp(girl_h + Vector((0.07, 0, 0.03)), 0.85 * dv); GH3.scale = (max(1e-4, 0.75 * gon * (1 - smooth(T_BELIEVED + 0.5, T_BELIEVED + 0.85, t))),) * 3
    GH3.rotation_euler = (0, R(8) * math.sin(t * 4), R(15) * math.sin(t * 2.5) + R(35) * dv)
    GIRL3.rotation_euler = (R(-12) * dv, 0.05 * math.sin(t * 25) * dv, R(70))
    for j, jd in enumerate(JUDGES3): jd.rotation_euler = (R(16) * math.sin(math.pi * clamp((t - T_BELIEVED + 0.1 - 0.08 * j) / 0.45, 0, 1)), 0, 0)
    lift = R(55) * smooth(T_THIRTY - 0.2, T_GUILTY - 0.18, t)
    if t >= T_GUILTY - 0.12: lift = R(55) * (1 - smooth(T_GUILTY - 0.12, T_GUILTY, t)) + R(6) * abs(math.sin((t - T_GUILTY) * 22)) * math.exp(-max(0, t - T_GUILTY) * 9) * (t > T_GUILTY)
    GAV3.rotation_euler = (0, lift, 0)
    GUILTY3.scale = (pop(t, T_GUILTY + 0.05, 0.25, 0.3),) * 3
    # ---- exhibit 4: MYTH slams on the burning picture; the law book flips open
    STAMP4.scale = slam(t, T_NOTONE + 0.08)
    PGL4.rotation_euler = (0, R(180) * (1 - smooth(T_ENGLISH - 0.35, T_ENGLISH + 0.12, t)) + R(1), 0)
    # ---- exhibit 5: nineteen candles light one after another on the hill
    nlit = 0.0
    for j, fl in enumerate(CAN5):
        u = pop(t, T_NINETEEN - 0.15 + 0.045 * j, 0.15, 0.3); nlit += min(1.0, u)
        fk = 0.85 + 0.15 * wob(t, 7.0, j * 1.7)
        fl.scale = (max(1e-4, 0.016 * u), max(1e-4, 0.016 * u), max(1e-4, 0.042 * u * fk))
    CANL5.data.energy = 14.0 * nlit / 19
    # ---- exhibit 6: Giles turns a little toward us in his narrow light
    GC6.rotation_euler = (0, 0, R(-14) + R(14) * smooth(B[6], B[7], t))
    # ---- exhibit 7: stones drop on the board one by one; the sun and moon cross twice (two days)
    for j, (o, land, r_) in enumerate(ST7):
        td = STONE_T[j]; u = (t - td) / 0.32
        if t < td: o.location = (0, 0, -50); continue
        if u < 1: o.location = land + Vector((0, 0, 0.5 * (1 - u * u)))
        else: o.location = land + Vector((0, 0, 0.006 * abs(math.sin((t - td - 0.32) * 26)) * math.exp(-(t - td - 0.32) * 12)))
        o.rotation_euler = (0.3 * (j % 3 - 1) * max(0, 1 - u), 0.2 * ((j * 5) % 3 - 1) * max(0, 1 - u), R(37 * j))
    p2 = clamp((t - B[8] + 0.1) / (T_MORE - 0.15 - B[8] + 0.1), 0, 1) * 2.0
    act = 0.0 < p2 < 2.0
    q_ = (p2 % 1.0); sun_ = q_ < 0.5; qq = (q_ % 0.5) / 0.5
    pos7 = Vector((0.36 * math.cos(math.pi * (1 - qq)), 0.36, G7 + 0.36 * math.sin(math.pi * qq)))
    SUN7.location = pos7 if (act and sun_) else Vector((0, 0, -50)); MOON7.location = pos7 if (act and not sun_) else Vector((0, 0, -50))
    # ---- exhibit 8: the black ribbon; the candle goes out and its smoke rises
    RB8.scale = (pop(t, T_WIFE + 0.05, 0.25, 0.2),) * 3
    out_ = smooth(T_WIFE + 0.2, T_WIFE + 0.38, t); fk = 0.85 + 0.15 * wob(t, 7.0, 3.3)
    CF8.scale = (max(1e-4, 0.012 * (1 - out_)), max(1e-4, 0.012 * (1 - out_)), max(1e-4, 0.032 * fk * (1 - out_)))
    for j, o in enumerate(SM8):
        u = (t - T_WIFE - 0.3 - 0.12 * j) / 1.4
        if u <= 0 or u >= 1: o.location = (0, 0, -50); o.scale = (1e-4,) * 3; continue
        o.location = LW(K8, 0.01 * math.sin(u * 7 + j), -0.12, TOP8 + 0.11 + 0.35 * u); o.scale = ((0.01 + 0.03 * u) * (1 - u * 0.5),) * 3
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.002, 1.0, 1.3)
    for tn, a_ in [(T_GUILTY, 0.006), (T_NOTONE + 0.08, 0.005), (T_MORE + 0.4, 0.008)] + [(td + 0.32, 0.003) for td in STONE_T[:-1]]:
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

