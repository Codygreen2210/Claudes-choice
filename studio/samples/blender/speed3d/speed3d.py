# First-person speed: seven things come straight at you, slowest to fastest, each one level up - a car (70), a fastball (100), a bullet
# train (200), an airliner (550), a fighter jet (1,875), a rifle bullet (2,700), a meteor (40,000 mph). Each comes at real speed and stops an
# inch from your face, rewinds, and comes again in slow motion. You step to the next lane each time; the day turns to night; at the end
# the camera pulls back on all seven, frozen where they stopped. One shot.
#   python3 speed3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -0.8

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

# ================================================================ the seven things. Each is built nose-first: it points down -y, its body runs back along +y,
# and NOSE[name] is the local point that stops an inch from the lens.
def loft(name, st, m=None, seg=40, parent=None, cap0=True, cap1=True):
    """stations (y, w, h, zc, n): a superellipse |x/w|^n + |(z-zc)/h|^n = 1 at each y, skinned in order"""
    vs = []; fs = []
    for (y, w, h, zc, n) in st:
        for k in range(seg):
            a_ = 2 * math.pi * k / seg; c_, s_ = math.cos(a_), math.sin(a_)
            vs.append((w * math.copysign(abs(c_) ** (2.0 / n), c_), y, zc + h * math.copysign(abs(s_) ** (2.0 / n), s_)))
    ns = len(st)
    for i in range(ns - 1):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + k2, i * seg + k2))
    if cap0: c0 = len(vs); vs.append((0, st[0][0], st[0][3])); fs += [(c0, k, (k + 1) % seg) for k in range(seg)][::1]
    if cap1:
        c1 = len(vs); vs.append((0, st[-1][0], st[-1][3])); b_ = (ns - 1) * seg; fs += [(c1, b_ + (k + 1) % seg, b_ + k) for k in range(seg)]
    o = mesh(name, vs, fs, m, parent); return o
def spline_st(keys, n_out=60):
    """smooth the station list: Catmull-Rom through (y, w, h, zc, n) keys"""
    P = [np.array(k, float) for k in keys]; out = []
    for i in range(len(P) - 1):
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, len(P) - 1)]
        m_ = max(2, int(n_out * (p2[0] - p1[0]) / (P[-1][0] - P[0][0])))
        for j in range(m_):
            u = j / m_; u2 = u * u; u3 = u2 * u
            q = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)
            q[1:4] = np.maximum(q[1:4], [1e-3, 1e-3, -99]); out.append(tuple(q))
    out.append(tuple(P[-1])); return out
def wing(name, root, tip, m, parent=None, thick=0.11, nchord=14, vertical=False):
    """a symmetric airfoil panel from root to tip: each is (span, y_le, chord, z); vertical=True stands it up (span along z)"""
    def foil(c):
        pts = []
        for k in range(nchord + 1):
            u = 0.5 - 0.5 * math.cos(math.pi * k / nchord)
            t_ = 5 * thick * (0.2969 * math.sqrt(u) - 0.126 * u - 0.3516 * u ** 2 + 0.2843 * u ** 3 - 0.1036 * u ** 4) * c
            pts.append((u * c, t_))
        return pts
    vs = []; fs = []; sec = []
    for (sp, yle, c, zz) in (root, tip):
        f_ = foil(c); ring = [(yle + u, t_) for u, t_ in f_] + [(yle + u, -t_) for u, t_ in f_[::-1][1:-1]]
        for (yy, tt) in ring: vs.append((sp, yy, zz + tt) if not vertical else (zz + tt, yy, sp))
        sec.append(len(ring))
    nr = sec[0]
    for k in range(nr): k2 = (k + 1) % nr; fs.append((k, k2, nr + k2, nr + k))
    fs.append(tuple(range(nr))[::-1]); fs.append(tuple(nr + k for k in range(nr)))
    o = mesh(name, vs, fs, m, parent, smooth_=True); return o
def ellip(name, m, loc, size, parent=None, seg=32):
    o = prim('uv_sphere', name, m, parent, loc=loc, segments=seg, ring_count=seg // 2, radius=1.0, scale=size); return o
def cyl_y(name, m, loc, r, depth, parent=None, seg=32, r2=None):
    if r2 is None: o = prim('cylinder', name, m, parent, loc=loc, rot=(R(90), 0, 0), radius=r, depth=depth, vertices=seg)
    else: o = prim('cone', name, m, parent, loc=loc, rot=(R(90), 0, 0), radius1=r, radius2=r2, depth=depth, vertices=seg)
    for p in o.data.polygons: p.use_smooth = True
    return o
NOSE = {}
def nose_hit(st, hz, dz=0.0, x=0.0):
    """the first point along the body (from the front) whose section covers (x, hz): what stops an inch from the lens when the lens sits there"""
    def f(y, w, h, zc, n): return abs(x / w) ** n + abs((hz - zc - dz) / h) ** n      # <= 1 inside the section
    prev = None
    for (y, w, h, zc, n) in st:
        fv = f(y, w, h, zc, n)
        if fv <= 1.0:
            if prev is None: return Vector((x, y - 0.004, hz))
            py, pf = prev
            if x == 0.0:      # on the centre line the crossing is exact: the skin's top (or bottom) edge runs straight between stations
                pt, ct_ = prev_edge, (zc + dz + h if hz >= zc + dz else zc + dz - h)
                u = clamp((hz - pt) / (ct_ - pt), 0, 1) if abs(ct_ - pt) > 1e-9 else 0.0
            else: u = clamp((pf - 1.0) / (pf - fv), 0, 1) if pf > fv else 0.0
            return Vector((x, py + (y - py) * u - 0.004, hz))    # the mesh is straight between stations; less a hair
        prev = (y, fv); prev_edge = zc + dz + h if hz >= zc + dz else zc + dz - h
    return Vector((x, 0, hz))

# ---- shared materials
def paint(name, col, metal=0.55, rough=0.28, coat=1.0):
    m = mat(name, col, rough, metal, coat=coat); b = N(m)['Principled BSDF']
    try: b.inputs['Coat Roughness'].default_value = 0.04
    except Exception: pass
    return m
M_GLASS_DK = mat('glass_dk', (0.015, 0.02, 0.025), 0.04, 0.0, coat=1.0)
M_BLACK = mat('trim_blk', (0.02, 0.02, 0.022), 0.45)
M_TIRE = noisy(mat('tire', (0.025, 0.025, 0.027), 0.85), 80, 0.3, 0.1)
M_RIM = mat('rim', (0.75, 0.76, 0.78), 0.22, 1.0)
M_CHROME = mat('chrome', (0.9, 0.9, 0.92), 0.08, 1.0)
M_HEAD = emis('headlamp', (1.0, 0.96, 0.88), 9.0)
M_HEADC = mat('headlamp_car', (0.9, 0.92, 0.95), 0.05, 0.0, trans=0.85, ior=1.5, coat=1.0, emit=(1.0, 0.95, 0.85), estr=1.2)

# ================================================================ 1. the car: a red sports sedan (fictional, no badges)
M_CARP = paint('car_paint', (0.42, 0.012, 0.01))
CAR = empty('CAR')
car_st = spline_st([(0.0, 0.66, 0.15, 0.6, 2.6), (0.06, 0.84, 0.25, 0.6, 3.2), (0.22, 0.9, 0.32, 0.61, 4.0), (0.7, 0.925, 0.36, 0.63, 5.0),
                    (1.4, 0.935, 0.38, 0.64, 5.0), (3.4, 0.935, 0.385, 0.645, 5.0), (4.25, 0.9, 0.36, 0.66, 4.2), (4.62, 0.78, 0.24, 0.68, 3.0)], 70)
CARB = loft('car_body', car_st, M_CARP, 48, CAR)
cab_st = spline_st([(1.3, 0.78, 0.03, 0.99, 3.0), (1.5, 0.76, 0.09, 1.03, 3.2), (2.15, 0.69, 0.2, 1.16, 3.4), (3.25, 0.67, 0.2, 1.16, 3.4),
                    (3.9, 0.71, 0.05, 1.0, 3.0)], 40)
CARC = loft('car_cabin', cab_st, M_GLASS_DK, 40, CAR)
# roof skin over the glass (so it reads as a roof with windows below it)
roof_st = spline_st([(1.95, 0.6, 0.035, 1.355, 4), (2.3, 0.64, 0.04, 1.365, 4), (3.15, 0.62, 0.04, 1.365, 4), (3.5, 0.55, 0.03, 1.33, 4)], 20)
CARR = loft('car_roof', roof_st, M_CARP, 32, CAR)
box('car_grille', (1.0, 0.08, 0.2), (0, 0.04, 0.5), M_BLACK, 0.03, parent=CAR)
box('car_lip', (1.5, 0.12, 0.05), (0, 0.06, 0.3), M_BLACK, 0.02, parent=CAR)
for sx in (-1, 1):
    ellip(f'car_hl{sx}', M_HEAD, (sx * 0.6, 0.11, 0.73), (0.2, 0.06, 0.05), CAR)
    ellip(f'car_hlr{sx}', M_CHROME, (sx * 0.6, 0.125, 0.73), (0.23, 0.06, 0.07), CAR)
    box(f'car_mir{sx}', (0.16, 0.08, 0.09), (sx * 0.98, 1.55, 1.02), M_CARP, 0.03, parent=CAR)
    for wy in (0.88, 3.62):
        cyl = prim('cylinder', f'car_tire{sx}{wy}', M_TIRE, CAR, loc=(sx * 0.8, wy, 0.33), rot=(0, R(90), 0), radius=0.335, depth=0.25, vertices=40)
        bevel(cyl, 0.05, 3)
        prim('cylinder', f'car_rim{sx}{wy}', M_RIM, CAR, loc=(sx * 0.93, wy, 0.33), rot=(0, R(90), 0), radius=0.22, depth=0.02, vertices=10)
for o_ in [c for c in S.objects if c.parent == CAR]: o_.location.z -= 0.6
NOSE['car'] = nose_hit(car_st, 0.4, -0.6) + Vector((0, 0, 0.015))     # ride 1.5 cm over the hood skin so camera shake never dips the lens inside it

# ================================================================ 2. the baseball: white leather, red stitched seam, spins backwards
M_LEATHER = noisy(mat('leather', (0.86, 0.83, 0.76), 0.62, sheen=0.3), 300, 0.12, 0.12)
M_STITCH = mat('stitch', (0.62, 0.03, 0.03), 0.6)
BR = 0.0369
BALL = empty('BALL'); BALLS = empty('BALL_spin', BALL, (0, BR, 0))
ellip('ball_skin', M_LEATHER, (0, 0, 0), (BR, BR, BR), BALLS, 64)
def seam(t):
    a_, b_ = 0.68, 0.32; p = Vector((a_ * math.cos(t) + b_ * math.cos(3 * t), a_ * math.sin(t) - b_ * math.sin(3 * t), 2 * math.sqrt(a_ * b_) * math.sin(2 * t)))
    return p.normalized()
sp_ = [seam(2 * math.pi * k / 200) * BR * 1.004 for k in range(201)]
tube('ball_seam', sp_, 0.0007, M_STITCH, BALLS, 6, False)
for k in range(108):
    t = 2 * math.pi * k / 108; p = seam(t); dp = (seam(t + 0.01) - seam(t - 0.01)).normalized(); side = p.cross(dp).normalized()
    for sg in (-1, 1):
        p0 = p * BR * 1.004 + side * sg * 0.0006; p1 = p * BR * 1.004 + side * sg * 0.0034 + dp * 0.0012
        tube(f'ball_st{k}{sg}', [p0, (p0 + p1) / 2 + p * 0.0004, p1], 0.00045, M_STITCH, BALLS, 5, True)
NOSE['ball'] = Vector((0, 0, 0))

# ================================================================ 3. the bullet train: white with a blue stripe, a long duck-bill nose (fictional, no logos)
M_TRAIN = bpy.data.materials.new('train'); M_TRAIN.use_nodes = True
_nt = M_TRAIN.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.22; _b.inputs['Coat Weight'].default_value = 0.6
_sx = sepz(_nt, coord(_nt, 'Object'))
_y, _z = _sx.outputs['Y'], _sx.outputs['Z']
# blue stripe band along the side (bends down onto the nose), the dark window band, the cab windscreen, car joins
_zs = math_(_nt, 'ADD', 0.98, math_(_nt, 'MULTIPLY', math_(_nt, 'MINIMUM', _y, 12.0), 0.012))
_stripe = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, math_(_nt, 'SUBTRACT', _zs, 0.09)), math_(_nt, 'LESS_THAN', _z, math_(_nt, 'ADD', _zs, 0.09)))
_stripe = math_(_nt, 'MULTIPLY', _stripe, math_(_nt, 'GREATER_THAN', _y, 1.2))
_wband = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, 2.25), math_(_nt, 'LESS_THAN', _z, 2.72))
_wrep = math_(_nt, 'LESS_THAN', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', _y, 1.1)), 0.78)
_win = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', _wband, _wrep), math_(_nt, 'GREATER_THAN', _y, 16.0))
_cab = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _y, 8.2), math_(_nt, 'LESS_THAN', _y, 11.4)),
             math_(_nt, 'GREATER_THAN', _z, math_(_nt, 'SUBTRACT', 2.85, math_(_nt, 'MULTIPLY', math_(_nt, 'SUBTRACT', _y, 8.2), 0.12))))
_join = math_(_nt, 'MULTIPLY', math_(_nt, 'LESS_THAN', math_(_nt, 'ABSOLUTE', math_(_nt, 'SUBTRACT', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', math_(_nt, 'ADD', _y, 0.0), 25.0)), 0.5)), 0.0035),
                 math_(_nt, 'GREATER_THAN', _y, 20.0))
_dark = math_(_nt, 'MINIMUM', math_(_nt, 'ADD', math_(_nt, 'ADD', _win, _cab), _join), 1.0)
_col = mixc(_nt, _stripe, (0.9, 0.9, 0.88), (0.02, 0.12, 0.5))
_col = mixc(_nt, _dark, _col, (0.012, 0.016, 0.02))
_nt.links.new(_col, _b.inputs['Base Color'])
TRAIN = empty('TRAIN')
tr_st = spline_st([(0.0, 0.05, 0.04, 0.95, 2.0), (0.35, 0.5, 0.26, 0.95, 2.2), (1.6, 0.98, 0.46, 1.0, 2.2), (4.2, 1.36, 0.78, 1.22, 2.3),
                   (7.2, 1.6, 1.17, 1.56, 2.45), (10.2, 1.68, 1.5, 1.86, 2.55), (13.0, 1.69, 1.64, 2.0, 2.6), (75.0, 1.69, 1.65, 2.0, 2.6)], 90)
TRB = loft('train_body', tr_st, M_TRAIN, 56, TRAIN)
for sx in (-1, 1):
    ellip(f'train_hl{sx}', M_HEAD, (sx * 0.68, 2.0, 1.36), (0.26, 0.2, 0.07), TRAIN).rotation_euler = (R(-28), 0, R(sx * 22))
box('train_skirt', (3.0, 74.0, 0.4), (0, 38.0, 0.55), M_BLACK, 0.05, parent=TRAIN)
for o_ in [c for c in S.objects if c.parent == TRAIN]: o_.location.z -= 0.95
NOSE['train'] = nose_hit(tr_st, 0.55, -0.95)

# ================================================================ 4. the airliner: a twin-engine jet, white with a blue tail (fictional airline)
M_JETW = paint('jet_white', (0.88, 0.89, 0.9), 0.15, 0.3, 0.6)
M_JET = bpy.data.materials.new('jet_body'); M_JET.use_nodes = True
_nt = M_JET.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.3; _b.inputs['Coat Weight'].default_value = 0.5
_sx = sepz(_nt, coord(_nt, 'Object')); _y, _z = _sx.outputs['Y'], _sx.outputs['Z']
# cockpit windscreen: a band across the top of the nose; passenger windows: a row of small dark ovals; the belly a touch grey; a cheat line
_xx = sepz(_nt, coord(_nt, 'Object')).outputs['X']
_rr = math_(_nt, 'SQRT', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _xx, _xx), math_(_nt, 'MULTIPLY', _z, _z)))
_zr = math_(_nt, 'DIVIDE', _z, math_(_nt, 'MAXIMUM', _rr, 0.01))                       # how high round the body (1 = top)
_az = math_(_nt, 'ARCTAN2', _xx, _z)                                                      # round-the-body angle from the top
_ax = math_(_nt, 'ABSOLUTE', _xx)
_zl = math_(_nt, 'ADD', 0.5, math_(_nt, 'MULTIPLY', _y, 0.1))
_ws = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, _zl), math_(_nt, 'LESS_THAN', _z, math_(_nt, 'ADD', _zl, 0.42)))
_ws = math_(_nt, 'MULTIPLY', _ws, math_(_nt, 'LESS_THAN', _y, math_(_nt, 'ADD', 2.2, math_(_nt, 'MULTIPLY', _ax, 0.55))))
_ws = math_(_nt, 'MULTIPLY', _ws, math_(_nt, 'MULTIPLY', math_(_nt, 'LESS_THAN', _ax, 1.3), math_(_nt, 'GREATER_THAN', _zr, 0.28)))
_az = _xx
_fy = math_(_nt, 'SUBTRACT', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', _y, 0.53)), 0.5)
_wo = math_(_nt, 'ADD', math_(_nt, 'POWER', math_(_nt, 'DIVIDE', _fy, 0.2), 2.0), math_(_nt, 'POWER', math_(_nt, 'DIVIDE', math_(_nt, 'SUBTRACT', _z, 0.5), 0.17), 2.0))
_pw = math_(_nt, 'MULTIPLY', math_(_nt, 'LESS_THAN', _wo, 1.0), math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _y, 5.6), math_(_nt, 'LESS_THAN', _y, 31.0)))
_mull = math_(_nt, 'LESS_THAN', math_(_nt, 'ABSOLUTE', math_(_nt, 'SUBTRACT', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', math_(_nt, 'ADD', _ax, 0.06), 0.44)), 0.5)), 0.45)
_dk = math_(_nt, 'MINIMUM', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _ws, _mull), _pw), 1.0)
_line = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, 0.08), math_(_nt, 'LESS_THAN', _z, 0.2)), math_(_nt, 'GREATER_THAN', _y, 4.0))
_belly = ramp_v(_nt, _z, -0.5, -1.1)
_c = mixc(_nt, _belly, (0.88, 0.89, 0.9), (0.6, 0.62, 0.65)); _c = mixc(_nt, _line, _c, (0.05, 0.2, 0.62)); _c = mixc(_nt, _dk, _c, (0.01, 0.012, 0.016))
_nt.links.new(_c, _b.inputs['Base Color'])
M_TAIL = paint('jet_tail', (0.03, 0.14, 0.5), 0.2, 0.3, 0.6)
M_FAN = mat('fan', (0.35, 0.36, 0.38), 0.28, 1.0)
M_INTK = mat('intake_dk', (0.02, 0.02, 0.022), 0.6)
FANS = []
M_SPIN = bpy.data.materials.new('spinner'); M_SPIN.use_nodes = True
_nt = M_SPIN.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.35
_sx = sepz(_nt, coord(_nt, 'Object')); _ang = math_(_nt, 'ARCTAN2', _sx.outputs['X'], _sx.outputs['Z'])
_rad = math_(_nt, 'SQRT', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _sx.outputs['X'], _sx.outputs['X']), math_(_nt, 'MULTIPLY', _sx.outputs['Z'], _sx.outputs['Z'])))
_spi = math_(_nt, 'LESS_THAN', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', math_(_nt, 'ADD', _ang, math_(_nt, 'MULTIPLY', _rad, 9.0)), 6.2832)), 0.16)
_nt.links.new(mixc(_nt, _spi, (0.03, 0.03, 0.035), (0.9, 0.9, 0.9)), _b.inputs['Base Color'])
LINER = empty('LINER')
ln_st = spline_st([(0.0, 0.05, 0.05, -0.28, 2.0), (0.45, 0.72, 0.72, -0.22, 2.0), (1.3, 1.22, 1.24, -0.13, 2.0), (2.7, 1.66, 1.68, -0.04, 2.0),
                   (4.8, 1.94, 1.95, 0.0, 2.0), (30.0, 1.96, 1.96, 0.0, 2.0), (33.5, 1.55, 1.45, 0.32, 2.0), (37.0, 0.62, 0.55, 0.92, 2.0),
                   (38.6, 0.12, 0.12, 1.15, 2.0)], 110)
LNB = loft('liner_body', ln_st, M_JET, 64, LINER)
# wings (low, swept, a little dihedral), engines under them, the fin and tailplane
for sx in (-1, 1):
    wing(f'liner_wing{sx}', (sx * 1.7, 13.2, 7.2, -1.15), (sx * 17.9, 25.4, 1.6, 0.4), M_JETW, LINER, 0.12)
    wing(f'liner_stab{sx}', (sx * 0.9, 32.6, 4.4, 0.9), (sx * 6.3, 36.4, 1.4, 1.35), M_JETW, LINER, 0.1)
    ex = sx * 5.9
    # an open ring: inner wall, round lip, outer skin back to the exhaust
    lathe(f'liner_nac{sx}', [(1.0, 1.1), (1.03, 0.2), (1.07, -0.02), (1.13, -0.05), (1.19, 0.0), (1.22, 0.25), (1.22, 1.6), (1.1, 3.4), (0.7, 4.6), (0.45, 5.0), (0.001, 5.05)],
          48, M_JETW, LINER, loc=(ex, 10.4, -2.15)).rotation_euler = (R(-90), 0, 0)
    prim('cylinder', f'liner_fan{sx}', M_INTK, LINER, loc=(ex, 11.3, -2.15), rot=(R(90), 0, 0), radius=1.02, depth=0.05, vertices=40)
    hub = empty(f'liner_hub{sx}', LINER, (ex, 11.0, -2.15)); FANS.append(hub)
    for kb in range(22):       # fan blades: thin, wide, twisted
        a_ = 2 * math.pi * kb / 22
        bl_ = box(f'liner_blade{sx}{kb}', (0.025, 0.26, 0.78), (0, 0, 0), M_FAN, 0.01, parent=hub)
        bl_.data.transform(Matrix.Translation((0, 0, 0.62))); bl_.rotation_euler = (0, a_, 0)
        bl_.rotation_mode = 'YXZ'; bl_.rotation_euler = (0, a_, 0); bl_.data.transform(Matrix.Rotation(R(38), 4, 'Z'))
    sp__ = ellip(f'liner_spin{sx}', M_SPIN, (ex, 10.95, -2.15), (0.3, 0.42, 0.3), LINER)
    box(f'liner_pylon{sx}', (0.35, 3.2, 1.1), (ex, 13.2, -1.35), M_JETW, 0.1, parent=LINER)
wing('liner_fin', (0.9, 30.2, 6.6, 0.0), (8.6, 36.2, 2.0, 0.0), M_TAIL, LINER, 0.11, vertical=True)
NOSE['liner'] = Vector((-5.9, 10.35 - 0.004, -2.15 + 0.5))    # the left engine's mouth: the fan right in your face

# ================================================================ 5. the fighter jet: grey, twin tails, bubble canopy (fictional markings)
M_GREY = bpy.data.materials.new('fighter'); M_GREY.use_nodes = True
_nt = M_GREY.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.55; _b.inputs['Metallic'].default_value = 0.15
_sx = sepz(_nt, coord(_nt, 'Object')); _y, _z = _sx.outputs['Y'], _sx.outputs['Z']
_nz = tnoise(_nt, coord(_nt, 'Object'), 0.6, 3.0)
_rad = math_(_nt, 'LESS_THAN', _y, 2.7)
_c = mixc(_nt, ramp_v(_nt, _nz, 0.35, 0.65), (0.33, 0.36, 0.4), (0.27, 0.3, 0.34)); _c = mixc(_nt, _rad, _c, (0.2, 0.21, 0.23))
_nt.links.new(_c, _b.inputs['Base Color'])
M_CANOPY = mat('canopy', (0.08, 0.06, 0.03), 0.03, 0.0, coat=1.0)
M_INTAKE = mat('intake', (0.008, 0.008, 0.01), 0.7)
JET = empty('JET')
jt_st = spline_st([(0.0, 0.012, 0.012, 0.0, 2.0), (0.6, 0.15, 0.15, 0.0, 2.0), (1.8, 0.34, 0.33, 0.03, 2.0), (3.4, 0.5, 0.48, 0.07, 2.1),
                   (5.0, 0.6, 0.56, 0.12, 2.3), (8.0, 0.66, 0.6, 0.14, 2.6), (16.0, 0.62, 0.52, 0.16, 2.6), (19.2, 0.5, 0.4, 0.18, 2.4)], 90)
JTB = loft('jet_body', jt_st, M_GREY, 48, JET)
ellip('jet_canopy', M_CANOPY, (0, 6.2, 0.55), (0.43, 2.1, 0.46), JET, 48)
for sx in (-1, 1):
    ib = loft(f'jet_intake{sx}', spline_st([(6.0, 0.4, 0.5, -0.08, 3.2), (7.5, 0.46, 0.56, -0.06, 3.2), (12.5, 0.44, 0.5, 0.0, 3.0), (14.5, 0.3, 0.3, 0.05, 2.6)], 30), M_GREY, 32, JET)
    ib.location.x = sx * 1.0
    box(f'jet_mouth{sx}', (0.66, 0.04, 0.86), (sx * 1.0, 6.04, -0.08), M_INTAKE, 0.1, parent=JET)
    wing(f'jet_wing{sx}', (sx * 1.3, 8.6, 7.6, 0.12), (sx * 6.6, 13.9, 1.6, 0.12), M_GREY, JET, 0.05)
    wing(f'jet_stab{sx}', (sx * 1.5, 16.6, 3.0, 0.0), (sx * 4.4, 18.6, 1.2, 0.0), M_GREY, JET, 0.05)
    fn = wing(f'jet_fin{sx}', (0.4, 15.6, 3.6, 0.0), (3.4, 18.0, 1.3, 0.0), M_GREY, JET, 0.06, vertical=True)
    fn.location.x = sx * 1.35; fn.rotation_euler = (0, R(sx * 12), 0)
    cyl_y(f'jet_noz{sx}', M_BLACK, (sx * 0.55, 19.4, 0.12), 0.48, 1.2, JET, 32, 0.42)
# vapour cone (shows in the slow-motion run): a thin glassy-white cone round the middle of the jet
M_VAPOR = emis_mix('vapor', (0.92, 0.95, 1.0), 0.6, 'vap')
VAPOR = lathe('jet_vapor', [(0.7, 5.2), (1.6, 7.0), (3.4, 9.6), (5.2, 11.2), (5.6, 11.6)], 48, M_VAPOR, JET)
VAPOR.rotation_euler = (R(-90), 0, 0); VAPOR['vap'] = 0.0
NOSE['jet'] = nose_hit(jt_st, 0.42)

# ================================================================ 6. the rifle bullet: a pointed copper-jacket bullet, 7.8 mm across, spinning
M_COPPER = mat('copper', (0.9, 0.45, 0.24), 0.32, 0.65)
BUL = empty('BUL'); BULS = empty('BUL_spin', BUL)
_bp = [(0.00005, 0.0)] + [(0.0039 * math.sqrt(1 - (1 - u) ** 2) ** 1.25, 0.019 * u) for u in [k / 24 for k in range(1, 25)]] + \
      [(0.0039, 0.026), (0.0036, 0.029), (0.0031, 0.031), (0.00005, 0.031)]
bl = lathe('bullet', _bp, 64, M_COPPER, BULS); bl.rotation_euler = (R(-90), 0, 0)
# its shock cone: very faint, only in the slow-motion run
M_SHOCK = mat('shock', (1, 1, 1), 0.0, 0.0, trans=1.0, ior=1.012)
SHOCK = lathe('bullet_shock', [(0.0004, 0.0), (0.03, 0.05), (0.09, 0.15), (0.0, 0.1501)], 48, M_SHOCK, BUL); SHOCK.rotation_euler = (R(-90), 0, 0); SHOCK.hide_render = True
NOSE['bullet'] = Vector((0, 0, 0))

# ================================================================ 7. the meteor: a lumpy rock, white-hot on its front face, a glowing trail of plasma behind it
M_ROCK = bpy.data.materials.new('meteor'); M_ROCK.use_nodes = True
_nt = M_ROCK.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.9
_co = coord(_nt, 'Object'); _sx = sepz(_nt, _co); _nz = tnoise(_nt, _co, 2.2, 8.0, 0.6)
_vr = _nt.nodes.new('ShaderNodeTexVoronoi'); _vr.feature = 'DISTANCE_TO_EDGE'; _vr.inputs['Scale'].default_value = 3.5; _nt.links.new(_co, _vr.inputs['Vector'])
_crk = math_(_nt, 'SUBTRACT', 1.0, ramp_v(_nt, _vr.outputs['Distance'], 0.0, 0.09))
_hot = ramp_v(_nt, math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _sx.outputs['Y'], -0.85), math_(_nt, 'MULTIPLY', _nz, 0.7)), 0.15, 1.1)
_hot = math_(_nt, 'MULTIPLY', _hot, math_(_nt, 'ADD', 0.25, math_(_nt, 'MULTIPLY', _crk, 0.75)))
_vf = _nt.nodes.new('ShaderNodeTexVoronoi'); _vf.feature = 'DISTANCE_TO_EDGE'; _vf.inputs['Scale'].default_value = 40.0; _nt.links.new(_co, _vf.inputs['Vector'])
_fine = math_(_nt, 'SUBTRACT', 1.0, ramp_v(_nt, _vf.outputs['Distance'], 0.0, 0.08))
_hot = math_(_nt, 'MULTIPLY', _hot, math_(_nt, 'ADD', 0.55, math_(_nt, 'MULTIPLY', _fine, 0.6)))
_bmp = _nt.nodes.new('ShaderNodeBump'); _bmp.inputs['Strength'].default_value = 0.6; _bmp.inputs['Distance'].default_value = 0.02
_nt.links.new(math_(_nt, 'ADD', tnoise(_nt, _co, 30.0, 8.0), math_(_nt, 'MULTIPLY', _fine, -0.4)), _bmp.inputs['Height']); _nt.links.new(_bmp.outputs['Normal'], _b.inputs['Normal'])
_nt.links.new(mixc(_nt, _nz, (0.05, 0.04, 0.035), (0.13, 0.1, 0.08)), _b.inputs['Base Color'])
_nt.links.new(ramp(_nt, _hot, [(0.0, (0.0, 0.0, 0.0)), (0.35, (0.8, 0.12, 0.01)), (0.75, (1.0, 0.42, 0.06)), (1.0, (1.0, 0.75, 0.35))]), _b.inputs['Emission Color'])
_b.inputs['Emission Strength'].default_value = 2.2
MET = empty('MET'); METS = empty('MET_spin', MET, (0, 1.05, 0))
mr = prim('ico_sphere', 'meteor_rock', M_ROCK, METS, subdivisions=5, radius=1.0)
for v in mr.data.vertices:
    p = v.co.copy(); d_ = 1.0 + 0.22 * mnoise.noise(p * 1.3) + 0.1 * mnoise.noise(p * 3.7 + Vector((5, 1, 2))) + 0.04 * mnoise.noise(p * 9.0)
    v.co = p * d_ * Vector((1.0, 0.95, 0.9))
mr.data.update()
MET_R = max((v.co.y for v in mr.data.vertices)); MET_Y0 = -min(v.co.y for v in mr.data.vertices)
METS.location = (0, MET_Y0, 0)
NOSE['meteor'] = Vector((0, 0, 0))
# the plasma trail: nested glowing cones behind the rock (+y), brightest in the middle, ragged with noise
M_PLASMA = []
TRAIL = []
for i, (r0, ln, col, st) in enumerate(((1.25, 18.0, (1.0, 0.4, 0.08), 3.5), (0.95, 32.0, (1.0, 0.65, 0.25), 3.0), (0.6, 55.0, (1.0, 0.88, 0.65), 4.5))):
    m = bpy.data.materials.new(f'plasma{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); m.blend_method = 'BLEND'
    e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*col, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    co_ = coord(nt, 'Object'); sx_ = sepz(nt, co_); nz_ = tnoise(nt, co_, 0.45, 6.0, 1.2)
    # fades along the length (local z of the lathe = back along the trail) and toward the rim (facing), ragged by noise
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    along = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'DIVIDE', sx_.outputs['Z'], ln))
    a_ = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', along, math_(nt, 'SUBTRACT', 1.0, lw.outputs['Facing'])), math_(nt, 'ADD', 0.35, nz_))
    a_ = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', a_, objattr(nt, 'glow')), 1.6)
    nt.links.new(math_(nt, 'MULTIPLY', a_, st), e_.inputs['Strength']); nt.links.new(math_(nt, 'MINIMUM', a_, 1.0), mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e_.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    prof = [(0.0005, -0.4)] + [(r0 * (1 - u) ** 0.6 + 0.05, ln * u) for u in [k / 20 for k in range(0, 21)]]
    tl = lathe(f'plasma{i}', prof, 40, m, MET); tl.rotation_euler = (R(-90), 0, 0); tl.location = (0, MET_Y0 * 0.7, 0); tl['glow'] = 1.0; TRAIL.append(tl)
MET_LT = bpy.data.lights.new('met_lt', 'POINT'); MET_LT.energy = 0.0; MET_LT.color = (1.0, 0.6, 0.25); MET_LT.shadow_soft_size = 1.5
MET_LTO = bpy.data.objects.new('met_lt', MET_LT); S.collection.objects.link(MET_LTO); MET_LTO.parent = MET; MET_LTO.location = (0, 0.4, 2.4)
# sparks shed by the rock
M_SPARK = emis('spark', (1.0, 0.7, 0.3), 30.0)
SPARKS = [prim('ico_sphere', f'spark{k}', M_SPARK, MET, subdivisions=1, radius=0.05) for k in range(40)]

# ---- a streak for things too fast to see at real speed (the bullet, the meteor far off): a thin glowing line behind it, one frame long
M_STREAK = emis_mix('streak', (1.0, 0.95, 0.85), 3.0, 'glow')
def rod(name, m, seg=12):
    """a unit rod from the origin along +y (radius 1, length 1), rotation baked in so scale (r, length, r) works"""
    o = prim('cylinder', name, m, None, radius=1.0, depth=1.0, vertices=seg)
    o.data.transform(Matrix.Translation((0, 0, 0.5))); o.data.transform(Matrix.Rotation(R(-90), 4, 'X')); return o
STREAK = rod('streak', M_STREAK); STREAK['glow'] = 0.0      # its head at the origin; it runs back along +y once placed
# ================================================================ the set: a huge flat salt pan with far blue hills. Seven lanes side by side, each where one thing
# comes at you: a road, a ball field, a railway, two lanes up in the air, a long open lane, and a patch of sky. Day turns to night across the video.
CAM.data.clip_start = 0.004; CAM.data.dof.use_dof = False
# ---- lanes: (x of the lens, height of the lens, which way it looks)
LANE = {'car': (0.0, 1.0), 'ball': (10.0, 1.25), 'train': (19.0, 0.18 + 0.95 + 0.55), 'liner': (52.0, 12.0), 'jet': (96.0, 12.0), 'bullet': (112.0, 1.6),
        'meteor': (121.0, 1.6)}
MET_DIR = Vector((0, math.cos(R(32)), math.sin(R(32))))    # the lens looks up this line
MET_COME = (Quaternion((0, 0, 1), R(15)) @ Quaternion((1, 0, 0), R(6)) @ MET_DIR).normalized()   # the meteor comes in a little off it, up-left, so its trail shows
BALL_REL = Vector((LANE['ball'][0], 18.44, 1.85))           # where the pitch leaves the hand (no pitcher - just the ball)
# ---- sky: day to night; a star field fades in once the sun is down
sky = W_.node_tree.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
for k_, v_ in (('sun_elevation', R(50)), ('sun_rotation', R(250)), ('altitude', 50.0), ('air_density', 1.0), ('aerosol_density', 1.2)):
    try: setattr(sky, k_, v_)
    except Exception: pass
wnt = W_.node_tree
_tc = wnt.nodes.new('ShaderNodeTexCoord'); _vo = wnt.nodes.new('ShaderNodeTexVoronoi'); _vo.inputs['Scale'].default_value = 420.0
wnt.links.new(_tc.outputs['Generated'], _vo.inputs['Vector'])
_st = math_(wnt, 'POWER', math_(wnt, 'MAXIMUM', math_(wnt, 'SUBTRACT', 1.0, math_(wnt, 'MULTIPLY', _vo.outputs['Distance'], 14.0)), 0.0), 30.0)
_st = math_(wnt, 'MULTIPLY', _st, math_(wnt, 'GREATER_THAN', sepz(wnt, _tc.outputs['Generated']).outputs['Z'], 0.02))
NIGHT = wnt.nodes.new('ShaderNodeValue'); NIGHT.outputs[0].default_value = 0.0
SKYSTR = wnt.nodes.new('ShaderNodeValue'); SKYSTR.outputs[0].default_value = 0.35
_skyc = wnt.nodes.new('ShaderNodeVectorMath'); _skyc.operation = 'SCALE'; wnt.links.new(sky.outputs['Color'], _skyc.inputs[0]); wnt.links.new(SKYSTR.outputs[0], _skyc.inputs['Scale'])
_nightc = mixc(wnt, math_(wnt, 'MINIMUM', math_(wnt, 'MULTIPLY', _st, 6.0), 1.0), (0.004, 0.007, 0.02), (1.0, 0.97, 0.9))
_nightc2 = wnt.nodes.new('ShaderNodeVectorMath'); _nightc2.operation = 'SCALE'; wnt.links.new(_nightc, _nightc2.inputs[0]); wnt.links.new(NIGHT.outputs[0], _nightc2.inputs['Scale'])
_add = wnt.nodes.new('ShaderNodeVectorMath'); _add.operation = 'ADD'; wnt.links.new(_skyc.outputs[0], _add.inputs[0]); wnt.links.new(_nightc2.outputs[0], _add.inputs[1])
wnt.links.new(_add.outputs[0], WBG.inputs['Color']); WBG.inputs['Strength'].default_value = 1.0
SUN = light_at('sun', 'SUN', (0, 0, 50), (0, 1, 0), 3.0, (1.0, 0.96, 0.9), 0.02); SUN.data.angle = R(1.0)
MOON = light_at('moon', 'SUN', (0, 0, 50), (0.3, 1.0, -0.4), 0.0, (0.55, 0.65, 1.0), 0.02); MOON.data.angle = R(1.5)
def sun_dir(el, rot):
    """the way the sun's light travels, for the sky node's elevation and rotation (rotation 0 = sun on +x... matched by test frames)"""
    return -Vector((math.cos(el) * math.cos(rot), math.cos(el) * math.sin(rot), math.sin(el)))

# ---- the salt pan: off-white, crazed with cracks, faint tyre and water stains; it goes to the horizon
M_SALT = bpy.data.materials.new('salt'); M_SALT.use_nodes = True
_nt = M_SALT.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.85
_co = coord(_nt, 'Object'); _vo = _nt.nodes.new('ShaderNodeTexVoronoi'); _vo.feature = 'DISTANCE_TO_EDGE'; _vo.inputs['Scale'].default_value = 0.9
_nt.links.new(_co, _vo.inputs['Vector']); _crack = math_(_nt, 'LESS_THAN', _vo.outputs['Distance'], 0.03)
_n1 = tnoise(_nt, _co, 0.05, 4.0); _n2 = tnoise(_nt, _co, 1.5, 6.0)
_c = mixc(_nt, ramp_v(_nt, _n1, 0.35, 0.7), (0.6, 0.58, 0.54), (0.5, 0.47, 0.43)); _c = mixc(_nt, math_(_nt, 'MULTIPLY', _n2, 0.35), _c, (0.42, 0.39, 0.35))
_c = mixc(_nt, math_(_nt, 'MULTIPLY', _crack, 0.6), _c, (0.38, 0.35, 0.31)); _nt.links.new(_c, _b.inputs['Base Color'])
_bm = _nt.nodes.new('ShaderNodeBump'); _bm.inputs['Strength'].default_value = 0.25; _nt.links.new(math_(_nt, 'ADD', _crack, math_(_nt, 'MULTIPLY', _n2, 0.3)), _bm.inputs['Height'])
_nt.links.new(_bm.outputs['Normal'], _b.inputs['Normal'])
GROUND = prim('plane', 'ground', M_SALT, loc=(60, 4000, 0), size=1.0, scale=(30000, 30000, 1))
# far hills: a low lumpy ring on the horizon, hazy blue
M_HILL = noisy(mat('hills', (0.3, 0.33, 0.4), 0.95), 0.002, 0.3, 0.05, 'Object')
hv = []; hf = []; NH = 400
for k in range(NH):
    a_ = 2 * math.pi * k / NH; r_ = 9000.0; h_ = 180 + 260 * max(0.0, mnoise.noise(Vector((math.cos(a_) * 3, math.sin(a_) * 3, 0.5)))) + 90 * mnoise.noise(Vector((math.cos(a_) * 11, math.sin(a_) * 11, 2.0)))
    hv += [(60 + math.cos(a_) * r_, 4000 + math.sin(a_) * r_, -5), (60 + math.cos(a_) * (r_ - 900), 4000 + math.sin(a_) * (r_ - 900), max(h_, 40) * 0.35),
           (60 + math.cos(a_) * (r_ - 1800), 4000 + math.sin(a_) * (r_ - 1800), -5)]
for k in range(NH):
    k2 = (k + 1) % NH; a0, a1 = k * 3, k2 * 3
    hf += [(a0, a1, a1 + 1, a0 + 1), (a0 + 1, a1 + 1, a1 + 2, a0 + 2)]
mesh('hills', hv, hf, M_HILL)

# ---- lane 1: a two-lane blacktop road, the lens stands in the right lane
M_ASPH = noisy(mat('asphalt', (0.07, 0.07, 0.075), 0.8), 6.0, 0.35, 0.1)
M_PAINTY = mat('paint_y', (0.85, 0.62, 0.08), 0.6); M_PAINTW = mat('paint_w', (0.85, 0.85, 0.82), 0.6)
box('road', (7.2, 6000, 0.04), (1.7, 2980, 0.0), M_ASPH)
box('road_edgeL', (0.12, 6000, 0.01), (-1.75, 2980, 0.022), M_PAINTW); box('road_edgeR', (0.12, 6000, 0.01), (5.15, 2980, 0.022), M_PAINTW)
dash = box('road_dash', (0.12, 3.0, 0.01), (1.7, -10, 0.022), M_PAINTY)
ar = dash.modifiers.new('arr', 'ARRAY'); ar.count = 700; ar.relative_offset_displace = (0, 4.0, 0)

# ---- lane 2: a ball field patch - grass, the pitcher's mound, home plate under the lens, chalk lines
M_GRASS = noisy(mat('grass', (0.12, 0.3, 0.07), 0.9), 3.0, 0.3, 0.05)
M_DIRT = noisy(mat('infield', (0.45, 0.27, 0.14), 0.95), 4.0, 0.25, 0.05)
bx_ = LANE['ball'][0]
box('field_grass', (10.5, 46, 0.04), (bx_ + 0.6, 14, 0.0), M_GRASS)   # kept clear of the road (coplanar boxes shadow each other)
mnd = prim('cylinder', 'mound', M_DIRT, loc=(bx_, 18.44, 0.0), radius=2.74, depth=0.5, vertices=48); bevel(mnd, 0.22, 4)
prim('cylinder', 'homedirt', M_DIRT, loc=(bx_, 0.0, 0.0), radius=3.96, depth=0.07, vertices=48)
box('rubber', (0.61, 0.15, 0.03), (bx_, 18.44, 0.26), M_PAINTW)
mesh('plate', [(bx_ - 0.216, -0.6, 0.04), (bx_ + 0.216, -0.6, 0.04), (bx_ + 0.216, -0.38, 0.04), (bx_, -0.16, 0.04), (bx_ - 0.216, -0.38, 0.04)], [(0, 1, 2, 3, 4)], M_PAINTW)
for sx in (-1, 1):
    box(f'box_line{sx}', (0.08, 1.8, 0.01), (bx_ + sx * 0.95, -0.4, 0.04), M_PAINTW)

# ---- lane 3: the railway - ballast, sleepers, two rails running off to the horizon
M_BALLAST = noisy(mat('ballast', (0.36, 0.34, 0.32), 0.95), 18.0, 0.45, 0.05)
M_SLEEPER = noisy(mat('sleeper', (0.42, 0.41, 0.39), 0.9), 10.0, 0.2, 0.05)
M_RAIL = mat('rail', (0.5, 0.48, 0.46), 0.3, 1.0)
tx_ = LANE['train'][0]
bl_ = box('ballast', (4.2, 6000, 0.3), (tx_, 2980, 0.0), M_BALLAST, 0.12)
sl = box('sleeper', (2.6, 0.24, 0.16), (tx_, -12, 0.2), M_SLEEPER, 0.02); ar = sl.modifiers.new('arr', 'ARRAY'); ar.count = 1400; ar.relative_offset_displace = (0, 2.5, 0)
for sx in (-1, 1):
    box(f'rail{sx}', (0.075, 6000, 0.15), (tx_ + sx * 0.7175, 2980, 0.18 - 0.075 + 0.0), M_RAIL, 0.01)

# ---- marker posts along each ground lane every 50 m (they give the eye something to measure speed by), and sign boards with the speed
M_POST = mat('post', (0.95, 0.35, 0.05), 0.5)
for ln_, off in (('car', 5.9), ('ball', None), ('train', 3.2), ('bullet', 3.0)):
    if off is None: continue
    p_ = box(f'posts_{ln_}', (0.12, 0.12, 1.0), (LANE[ln_][0] + off, 50, 0.5), M_POST); ar = p_.modifiers.new('arr', 'ARRAY'); ar.count = 80
    ar.relative_offset_displace = (0, 50 / 0.12, 0)
FONT_ = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else None
def text3d(name, s, loc, size, m, rot=(R(90), 0, 0), parent=None, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = 0.004
    if FONT_: cu.font = FONT_
    o = bpy.data.objects.new(name, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    if parent: o.parent = parent
    return o

# ---- flood lights (they come on as it gets dark and light each frozen thing for the last pull-back)
FLOODS = []
for nm in ('car', 'ball', 'train', 'liner', 'jet', 'bullet', 'meteor'):
    x_, z_ = LANE[nm]
    tgt = Vector((x_, {'car': 2.0, 'ball': 0.2, 'train': 14.0, 'liner': 14.0, 'jet': 8.0, 'bullet': 0.2, 'meteor': 1.0}[nm], z_ + (0.4 if nm == 'meteor' else 0)))
    fl = light_at(f'flood_{nm}', 'SPOT', (x_ - 6.0, -9.0, z_ + 9.0), tgt, 0.0, (1.0, 0.9, 0.75), 0.4)
    fl.data.spot_size = R(40); fl.data.spot_blend = 0.5; FLOODS.append((fl, nm))
FLOOD_E = {'car': 15000, 'ball': 2000, 'train': 40000, 'liner': 150000, 'jet': 90000, 'bullet': 9000, 'meteor': 0}

# ---- the shooting star seen far off at the end: a thin glowing streak high in the night sky
M_SSTAR = emis_mix('sstar', (0.85, 0.92, 1.0), 25.0, 'glow')
SSTAR = rod('sstar', M_SSTAR, 8); SSTAR['glow'] = 0.0
# ================================================================ the seven levels: who, how fast (m/s), how much the slow-motion run is slowed, which way it comes from
EV = json.load(open(os.path.join(HERE, 'events.json')))
MPH = 0.44704
EPS = 0.0254                      # it stops one inch from the lens
LV = []
_spec = [('car', CAR, 70, 4), ('ball', BALL, 100, 16), ('train', TRAIN, 200, 12), ('liner', LINER, 550, 25), ('jet', JET, 1875, 50),
         ('bullet', BUL, 2700, 2400), ('meteor', MET, 40000, 1500)]
for k, (nm, o, mph, K) in enumerate(_spec):
    x_, z_ = LANE[nm]; P = Vector((x_, 0.0, z_))
    d_ = (BALL_REL - P).normalized() if nm == 'ball' else (MET_COME.copy() if nm == 'meteor' else Vector((0, 1, 0)))
    if nm == 'bullet': d_ = (Quaternion((0, 0, 1), R(8)) @ Quaternion((1, 0, 0), R(3)) @ Vector((0, 1, 0))).normalized()   # a touch off-line, so its side shows
    look_ = MET_DIR.copy() if nm == 'meteor' else (Vector((0, 1, 0)) if nm == 'bullet' else d_)
    v = mph * MPH; go, stop = EV['GO'][k], EV['STOP'][k]
    Dreal = EPS + v * (stop - go) if nm != 'ball' else (BALL_REL - P).length
    if nm == 'ball': go = stop - (Dreal - EPS) / v
    w0, w1 = EV['REW1'][k], EV['SLOW1'][k]; Dslow = EPS + v * (w1 - w0) / K
    q = Vector((0, 1, 0)).rotation_difference(d_)
    LV.append(dict(nm=nm, o=o, mph=mph, v=v, K=K, P=P, dir=d_, look=look_, q=q, go=go, stop=stop, rew0=EV['REW0'][k], rew1=w0, slow1=w1, Dreal=Dreal, Dslow=Dslow))
    print(f'level {k + 1} {nm:7s} {mph:>6} mph  real run {Dreal:9.1f} m in {stop - go:4.2f} s   slow run {Dslow:6.1f} m in {w1 - w0:4.2f} s ({K}x)')
for o in (CAR, BALL, TRAIN, LINER, JET, BUL, MET):
    o.rotation_mode = 'QUATERNION'
def dist_at(L, t):
    """nose-to-lens distance (m) at time t; None before it sets off"""
    if t < L['go'] - 0.05: return None
    if t < L['stop']: return EPS + (L['Dreal'] - EPS) * clamp((L['stop'] - t) / (L['stop'] - L['go']), 0, 1)
    if t < L['rew0']: return EPS
    if t < L['rew1']: return EPS + (L['Dslow'] - EPS) * sm(clamp((t - L['rew0']) / (L['rew1'] - L['rew0']), 0, 1))
    if t < L['slow1']: return EPS + (L['Dslow'] - EPS) * (L['slow1'] - t) / (L['slow1'] - L['rew1'])
    return EPS
def mode_at(L, t):
    if t < L['stop']: return 'real'
    if t < L['rew0']: return 'held'
    if t < L['rew1']: return 'rewind'
    if t < L['slow1']: return 'slow'
    return 'frozen'
T_HALF, T_TWICE, T_QUART, T_BIG, T_CROSS, T_FIELD = EV['HALF'], EV['TWICE'], EV['QUART'], EV['BIG'], EV['CROSS'], EV['FIELD']
T_SOUND, T_HEAR, T_BOOM = EV['SOUND'], EV['HEAR'], EV['BOOM']
T_LATE, T_FILLS, T_GUESS, T_LOOKUP, T_STAR, T_MILES, T_REVEAL = EV['LATE'], EV['FILLS'], EV['GUESS'], EV['LOOKUP'], EV['STAR'], EV['MILES'], EV['REVEAL']
json.dump([dict(nm=L['nm'], mph=L['mph'], go=L['go'], stop=L['stop'], rew0=L['rew0'], rew1=L['rew1'], slow1=L['slow1'], Dreal=L['Dreal'], Dslow=L['Dslow'], K=L['K'])
           for L in LV], open(os.path.join(HERE, 'levels.json'), 'w'), indent=1) if os.environ.get('WRITE_LEVELS') else None
# ================================================================ animation and the one continuous first-person shot
def key(t, p, q, lens): return (t, Vector(p), Vector(q), lens)
def interp(keys, t):
    if t <= keys[0][0]: k0 = k1 = keys[0]; u = 0.0
    elif t >= keys[-1][0]: k0 = k1 = keys[-1]; u = 0.0
    else:
        i = max(j for j in range(len(keys)) if keys[j][0] <= t); k0, k1 = keys[i], keys[i + 1]; u = sm((t - k0[0]) / (k1[0] - k0[0]))
    c0, c1 = k0[1], k1[1]; a0, a1 = k0[2], k1[2]
    d0 = (a0 - c0).normalized(); d1 = (a1 - c1).normalized(); cp = c0.lerp(c1, u); dr = d0.slerp(d1, u) if d0.dot(d1) > -0.99 else d1
    fl = lerp((a0 - c0).length, (a1 - c1).length, u)
    return cp, cp + dr * fl, lerp(k0[3], k1[3], u), u, k0, k1
LENS = 26
LANE_LENS = {'bullet': 50}
def lane_key(t, k, lens=None):
    L = LV[k]; return key(t, L['P'], L['P'] + L['look'] * 100.0, lens or LANE_LENS.get(L['nm'], LENS))
def mid_key(t, k0, k1, back=2.0, up=0.6):
    """half-way between two lanes, stepped back so we never pass through the frozen thing"""
    A, B_ = LV[k0], LV[k1]; p = (A['P'] + B_['P']) / 2 + Vector((0, -back, up)); d_ = (A['look'] + B_['look']).normalized()
    return key(t, p, p + d_ * 100.0, LENS)
CK = [lane_key(0.0, 0)]
MOVES = [(LV[0]['slow1'] + 0.3, B[2] + 0.75), (LV[1]['slow1'] + 0.35, B[4] + 0.55), (LV[2]['slow1'] + 0.35, B[6] + 1.0),
         (LV[3]['slow1'] + 0.35, B[8] + 0.9), (LV[4]['slow1'] + 0.55, B[10] + 0.6), (LV[5]['slow1'] + 0.25, B[12] + 0.55)]
for k, (t0, t1) in enumerate(MOVES):
    back = {0: 1.6, 1: 1.2, 2: 4.0, 3: 8.0, 4: 6.0, 5: 2.0}[k]; up = {0: 0.3, 1: 0.2, 2: 5.0, 3: -1.6, 4: -4.0, 5: 0.3}[k]
    CK += [lane_key(t0, k), mid_key((t0 + t1) / 2, k, k + 1, back, up), lane_key(t1, k + 1)]
# the meteor: hold, then step back and look up-left at the sky (the shooting star); then the big pull-back on all seven, frozen where they stopped
P7 = LV[6]['P']
CK += [lane_key(T_LOOKUP - 0.1, 6),
       key(T_LOOKUP + 0.9, P7 + Vector((-3.0, -7.0, 0.4)), P7 + Vector((-3.0, -7.0, 0.4)) + Vector((-0.45, 0.62, 0.64)) * 100, 24),
       key(T_REVEAL, P7 + Vector((-3.2, -7.4, 0.45)), P7 + Vector((-3.2, -7.4, 0.45)) + Vector((-0.47, 0.6, 0.64)) * 100, 24),
       key(T_REVEAL + 1.6, Vector((133.0, -18.0, 7.0)), Vector((60.0, 40.0, 7.0)), 18),
       key(TOTAL, Vector((133.8, -19.2, 7.3)), Vector((60.0, 40.0, 7.0)), 18)]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
FAR = Vector((0, 0, -500))
# ---- time of day: sun elevation keyed by line; night comes on as the sun goes under
SUNK = [(0.0, 52), (B[4], 40), (B[6], 22), (B[8], 8), (B[10], -1.0), (B[12], -10.0), (TOTAL, -13.0)]
SUN_ROT = R(250)
def sun_el(t):
    for (ta, ea), (tb, eb) in zip(SUNK, SUNK[1:]):
        if t <= tb: return R(lerp(ea, eb, smooth(ta, tb, t) if tb > ta else 1.0))
    return R(SUNK[-1][1])
TIRES = [o for o in CAR.children if o.name.startswith('car_tire') or o.name.startswith('car_rim')]
for o in TIRES: o.rotation_mode = 'ZYX'
SPARK_H = [(h1(k * 3.1), h1(k * 7.7 + 1), h1(k * 1.3 + 5)) for k in range(len(SPARKS))]


def place(L, d, t):
    """put level L's thing with its nose d metres from the lens, on its line"""
    o = L['o']; o.rotation_quaternion = L['q']
    o.location = L['P'] + L['look'] * EPS + L['dir'] * (d - EPS) - (L['q'] @ NOSE[L['nm']])     # it ends on the line of sight, whatever line it came in on


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    # ---- sky and light
    el = sun_el(t); night = smooth(R(3), R(-9), el) if el < R(3) else 0.0
    try: sky.sun_elevation = el; sky.sun_rotation = SUN_ROT
    except Exception: pass
    SKYSTR.outputs[0].default_value = 0.12 * (1 - 0.6 * night); NIGHT.outputs[0].default_value = night
    SUN.rotation_quaternion = sun_dir(el, SUN_ROT).to_track_quat('-Z', 'Y'); SUN.data.energy = 3.4 * smooth(R(-2), R(10), el)
    SUN.data.color = (1.0, lerp(0.62, 0.96, smooth(R(2), R(25), el)), lerp(0.4, 0.9, smooth(R(2), R(25), el)))
    MOON.data.energy = 0.22 * night
    for fl, nm in FLOODS:
        L_ = next(L for L in LV if L['nm'] == nm)
        fl.data.energy = FLOOD_E[nm] * max(night, 1.0 if nm == 'bullet' else 0.0) * max(smooth(L_['go'] - 0.8, L_['go'], t) * (1 - smooth(L_['slow1'] + 0.4, L_['slow1'] + 1.0, t)), smooth(T_REVEAL, T_REVEAL + 0.8, t))
    # ---- the seven things
    for k, L in enumerate(LV):
        d = dist_at(L, t); md = mode_at(L, t); o = L['o']
        if d is None: o.location = FAR; continue
        place(L, d, t)
        nm = L['nm']
        if nm == 'car':
            for tr in TIRES: tr.rotation_euler = (0, R(90), -d / 0.335)
        elif nm == 'ball':
            BALLS.rotation_euler = (-2 * math.pi * 0.857 * d, 0, R(12))
        elif nm == 'bullet':
            BULS.rotation_euler = (0, 2 * math.pi * d / 0.254, 0)
        elif nm == 'liner':
            for hb in FANS: hb.rotation_euler = (0, d * 0.35, 0)
        elif nm == 'jet':
            VAPOR.hide_render = True
        elif nm == 'meteor':
            METS.rotation_euler = (d * 0.004, d * 0.002, 0)
            MET_LT.energy = 1500.0 if d < 3000 else 0.0
            for i, (a_, b_, c_) in enumerate(SPARK_H):
                ph = (a_ + d * 0.02) % 1.0; sp_ = SPARKS[i]
                sp_.location = ((b_ - 0.5) * 3.0 * ph, MET_Y0 + 2 + ph * 40, (c_ - 0.5) * 3.0 * ph); sp_.scale = (1 - ph,) * 3
    # streak and halo for the things too quick to see at real speed
    STREAK.location = FAR; STREAK['glow'] = 0.0
    for L in (LV[5], LV[6]):
        d = dist_at(L, t)
        if L['nm'] == 'bullet' and d is not None and mode_at(L, t) == 'slow' and d > 0.06:
            # the slow-motion bullet drags a faint trace of bent air behind it (the 'bullet trace' shooters see)
            STREAK.location = L['P'] + L['look'] * EPS + L['dir'] * (d - EPS + 0.03); STREAK.rotation_mode = 'QUATERNION'; STREAK.rotation_quaternion = L['q']
            STREAK.scale = (0.0016, 1.6, 0.0016); STREAK['glow'] = 0.25; continue
        if L['nm'] != 'meteor': continue      # real motion blur draws the other real-speed runs (see 85_blur.py)
        # the meteor is a speck kilometres off: a glowing fireball streak so you can see it coming
        if d is None or mode_at(L, t) != 'real' or d < 3: continue
        ln_ = min(L['v'] / FPS, d * 0.9); r_ = max(0.002, d * (0.0007 if L['nm'] == 'bullet' else 0.004))
        STREAK.location = L['P'] + L['dir'] * d; STREAK.rotation_mode = 'QUATERNION'; STREAK.rotation_quaternion = L['q']
        g_ = 1.0 - d / L['Dreal']; r_ *= 1.0 + 3.0 * g_ * g_          # the fireball swells and brightens as it closes in
        STREAK.scale = (r_, ln_, r_); STREAK['glow'] = 1.0 + 2.0 * g_
    # ---- the shooting star far off (line 13): a slow streak across the high sky
    s_ = smooth(T_STAR - 0.3, T_STAR + 1.6, t)
    if T_STAR - 0.3 < t < T_STAR + 2.0:
        c0 = P7 + Vector((-2600, 3400, 3000)); c1 = P7 + Vector((-4200, 3100, 2500)); hd = c0.lerp(c1, s_); dv = (c1 - c0).normalized()
        SSTAR.location = hd; SSTAR.rotation_mode = 'QUATERNION'; SSTAR.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(-dv)
        SSTAR.scale = (5.0, 420.0 * min(1.0, s_ * 4), 5.0); SSTAR['glow'] = math.sin(math.pi * clamp((t - T_STAR + 0.3) / 2.3, 0, 1))
    else: SSTAR.location = FAR; SSTAR['glow'] = 0.0
    # ---- camera: rests at each lane; a flinch back when a thing stops; a whip to the next lane
    cp, ct, lens, u, k0, k1 = interp(CK, t)
    near = any(dist_at(L, t) is not None and dist_at(L, t) < 0.5 for L in LV)
    cp = cp + shake(t, 0.0015 if near else 0.006, 1.0, 1.1)
    for L in LV:
        for tn in (L['stop'], L['slow1']):
            if tn < t < tn + 0.6: cp = cp - L['dir'] * 0.012 * math.sin(math.pi * (t - tn) / 0.6) + shake(t, 0.004, 4.0, 15.0) * math.exp(-(t - tn) * 8)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
# ================================================================ motion blur. Everything here is placed by frame() in code, not by keyframes, so
# Blender would see nothing moving and draw no blur. For each rendered frame we pose the scene a quarter frame before and after
# (a 180-degree shutter, like a film camera), key every moving thing at those three times, then render: Cycles blurs along the keys.
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
try: S.render.motion_blur_position = 'CENTER'
except Exception: pass
try: bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
except Exception: pass
MOVERS = [CAM, CAR, BALL, BALLS, TRAIN, LINER, JET, BUL, BULS, MET, METS, STREAK, SSTAR] + TIRES + FANS + SPARKS
for o in MOVERS:
    try: o.cycles.motion_steps = 3 if o in (BALLS, BULS, METS) or o in FANS or o in TIRES else 1     # spinning things get a curved blur
    except Exception: pass
def _rot_path(o): return 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler'
def frame_blur(f):
    for o in MOVERS: o.animation_data_clear()
    for sub in (-0.25, 0.25, 0.0):                     # the open and close of the shutter, then the frame itself last
        frame(f + sub)
        for o in MOVERS:
            for path in ('location', _rot_path(o), 'scale'): o.keyframe_insert(path, frame=f + sub)
    for o in MOVERS:
        ad = o.animation_data
        if ad and ad.action:
            try: fcs = ad.action.fcurves
            except Exception: fcs = [fc for ly in ad.action.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
            for fc in fcs:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    S.frame_set(int(f)); frame(f)
# ================================================================ CAMCHECK=1: fly the camera through every frame and report any frame where it comes within 6 cm of a prop's box
if os.environ.get('CAMCHECK'):
    N_ = int(round(TOTAL * FPS)); skip = ('hfloor', 'hback', 'hfront', 'hleft', 'hright', 'hceil', 'hwains', 'hrail', 'rail')
    hits = {}; MG = float(os.environ.get('CAMMARGIN', '0.06'))
    for f in range(N_):
        frame(f); cp = CAM.matrix_world.translation
        for o in S.objects:
            if o.type not in ('MESH', 'FONT') or o.name in skip or o.name.startswith('beam') or o.hide_render: continue
            if o.matrix_world.translation.z < -20: continue
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))); hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
            if all(lo[i] - MG < cp[i] < hi[i] + MG for i in range(3)): hits.setdefault(o.name, []).append(f)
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

