# The scold's bridle, as a museum walk: the bridle snaps shut on a display head; the plate on the tongue; who scolds were; Scotland 1567;
# the first record (the stall, the town cross, the hourglass); led through the streets; a husband's request; the twist - never legal;
# the timeline to 1856 and 1967; New Jersey, 1970 and 1972. One shot.
#   python3 bridle3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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

# ================================================================ props: iron straps, the bridle, little figures, small helpers
def spline(pts, per=4):
    """Catmull-Rom through pts, per points per span"""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            u = k / per; out.append(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(P[-2]); return out


def strap(name, pts, out_fn, w, th, m, parent=None, bv=0.0012, per=1):
    """a flat iron strap along pts: width w across, thickness th along the outward normal out_fn(p)"""
    pts = spline(pts, per) if per > 1 else [Vector(p) for p in pts]; n = len(pts); rings = []
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        Nn = Vector(out_fn(pts[i])); Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
        p = pts[i]; rings.append([p + Bn * w / 2 + Nn * th / 2, p - Bn * w / 2 + Nn * th / 2, p - Bn * w / 2 - Nn * th / 2, p + Bn * w / 2 - Nn * th / 2])
    vs = [v for r in rings for v in r]; fs = []
    for i in range(n - 1):
        for k in range(4): k2 = (k + 1) % 4; fs.append((i * 4 + k, i * 4 + k2, (i + 1) * 4 + k2, (i + 1) * 4 + k))
    fs.append((3, 2, 1, 0)); fs.append(((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3))
    o = mesh(name, vs, fs, m, parent, smooth_=False)
    if bv: bevel(o, bv, 2)
    return o


def ellipse_pts(c, ra, rb, a0, a1, n, plane='xy'):
    """points on an ellipse arc round c (radius ra on the plane's first axis, rb on its second), angles a0..a1"""
    out = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n; u, v = ra * math.cos(a), rb * math.sin(a)
        out.append(Vector(c) + (Vector((u, v, 0)) if plane == 'xy' else Vector((0, u, v))))
    return out


def rivet(name, p, m, parent, r=0.0042):
    return prim('uv_sphere', name, m, parent, loc=tuple(p), segments=10, ring_count=6, radius=r)


# ---- the bridle, built round the display head (bust 'up' frame, before its scale); every strap point is pushed out to sit just off the skin
def fitter(bvh, c):
    def fit(pts, cc=None):
        out = []
        for p in pts:
            p = Vector(p); loc, nrm, idx, dist = bvh.find_nearest(p)
            if loc is not None and (p - loc).dot(nrm) < (cc or c): p = loc + nrm * (cc or c)
            out.append(p)
        # a light smoothing pass so the pushed points don't wobble
        return [out[0]] + [(out[i - 1] + out[i] * 2 + out[i + 1]) / 4 for i in range(1, len(out) - 1)] + [out[-1]] if len(out) > 2 else out
    return fit
BR_Z = 0.572; BR_CY = 0.0; BR_RX, BR_RY = 0.09, 0.118
def bridle(name, parent, m, mtongue, bvh):
    """returns dict: root, hinges (left, right), plate pivot, spike, lock, tongue"""
    fit = fitter(bvh, 0.0052); rt = empty(name, parent)
    ring_full = fit(ellipse_pts((0, BR_CY, BR_Z), BR_RX, BR_RY, -math.pi / 2, 3 * math.pi / 2, 96))
    front = ring_full[0]; back = ring_full[48]; BACK = back + Vector((0, 0.0, 0))
    # the fixed frame: the hoop over the top, the nose strap, the hinge knuckle at the back
    hoop = fit(ellipse_pts((0, BR_CY, BR_Z), BR_RY, 0.1, 0.0, math.pi, 32, plane='yz'))
    hoop = [Vector((0, back.y, back.z))] + hoop[1:-1] + [Vector((0, front.y, front.z))]
    strap(name + '_hoop', hoop, lambda p: Vector((0, p.y - BR_CY, p.z - BR_Z)), 0.02, 0.005, m, rt)
    nz = [front.z - 0.004 - 0.017 * k for k in range(7)]
    nose = fit([Vector((0, front.y, z_)) + Vector((0, -0.03, 0)) for z_ in nz], 0.0055)
    nose = [Vector((0, min(p.y, front.y), p.z)) for p in nose]
    # pull the strap tight to the face: for each height take the skin's front + clearance, never sinking back past it
    tight = []
    for z_ in nz:
        loc_ = None
        for yy in [front.y - 0.06 + 0.002 * k for k in range(60)]:
            l_, n_, i_, d_ = bvh.find_nearest(Vector((0, yy, z_)))
            if l_ is not None and (Vector((0, yy, z_)) - l_).dot(n_) < 0.0055: loc_ = yy; break
        tight.append(Vector((0, (loc_ if loc_ is not None else front.y) - 0.0, z_)))
    nose = [tight[0]] + [(tight[i - 1] + tight[i] * 2 + tight[i + 1]) / 4 for i in range(1, len(tight) - 1)] + [tight[-1]]
    nose[0] = Vector((0, front.y, front.z - 0.004))
    strap(name + '_nose', nose, lambda p: Vector((0, -1, 0.1)), 0.018, 0.005, m, rt, per=4)
    prim('cylinder', name + '_knk', m, rt, loc=tuple(back + Vector((0, 0.004, 0))), vertices=12, radius=0.0065, depth=0.034)
    rivet(name + '_rvt', hoop[len(hoop) // 2] + Vector((0, 0, 0.003)), m, rt)
    rivet(name + '_rvf', front + Vector((0, -0.003, 0)), m, rt)
    mouth_z = nose[-1].z; MOUTH = nose[-1]
    # the tongue plate on its stem, and the spike under it (pops in on 'spike')
    plate = empty(name + '_plate', rt, loc=(0, 0, mouth_z))
    box(name + '_pls', (0.012, 0.022, 0.004), (0, MOUTH.y + 0.011, 0.0), m, parent=plate)
    box(name + '_pl', (0.044, 0.05, 0.006), (0, MOUTH.y + 0.042, 0.0), M_LOCKIRON, bv=0.0015, parent=plate)
    spike = empty(name + '_spk', plate, loc=(0, MOUTH.y + 0.046, -0.002))
    prim('cone', name + '_spc', m, spike, loc=(0, 0, -0.006), rot=(math.pi, 0, 0), vertices=10, radius1=0.0045, radius2=0.0, depth=0.012)
    spike.scale = (1e-4,) * 3
    tongue = prim('uv_sphere', name + '_tg', mtongue, rt, loc=(0, MOUTH.y + 0.066, mouth_z - 0.0142), segments=24, ring_count=12, radius=1.0, scale=(0.023, 0.036, 0.0105))
    # the two side halves, hinged at the back: half the crown band each, and a cheek strap down to the chin
    hinges = []; chin = None
    for sx in (-1, 1):
        hg = empty(f'{name}_h{sx}', rt, loc=tuple(BACK))
        half = list(reversed(ring_full[:49])) if sx > 0 else ring_full[48:] + [ring_full[0]]
        half = [p for p in half if p.x * sx >= -1e-6]
        strap(f'{name}_ring{sx}', [p - BACK for p in half], lambda p: Vector((p.x, p.y + BACK.y - BR_CY, 0)), 0.022, 0.005, m, hg)
        side = min(half, key=lambda p: abs(p.y - (-0.03)) + (0 if p.x * sx > 0.05 else 1))
        cheek = fit([Vector((sx * x_, y_, z_)) for x_, y_, z_ in ((side.x * sx, side.y, side.z - 0.006), (0.095, -0.045, 0.52), (0.083, -0.06, 0.475), (0.062, -0.075, 0.432),
                                                                       (0.034, -0.088, 0.405), (0.006, -0.094, 0.395))])
        strap(f'{name}_chk{sx}', [p - BACK for p in cheek], lambda p: (p + BACK) - Vector((0, -0.03, 0.47)), 0.016, 0.005, m, hg, per=5)
        rivet(f'{name}_rvc{sx}', side - BACK + Vector((sx * 0.003, 0, 0)), m, hg)
        prim('cylinder', f'{name}_ey{sx}', m, hg, loc=tuple(cheek[-1] + Vector((sx * 0.002, -0.004, -0.003)) - BACK), rot=(0, R(90), 0), vertices=10, radius=0.006, depth=0.008)
        hinges.append(hg); chin = cheek[-1]
    # the padlock on the chin hasp
    lock = empty(name + '_lock', rt, loc=(0, chin.y - 0.006, chin.z - 0.011))
    tube(name + '_lks', [(-0.009, 0, 0.0), (-0.009, 0, 0.012), (0.0, 0, 0.019), (0.009, 0, 0.012), (0.009, 0, 0.0)], 0.0022, m, lock, seg=8)
    box(name + '_lkb', (0.026, 0.01, 0.022), (0, 0, -0.01), M_LOCKIRON, bv=0.003, parent=lock)
    prim('cylinder', name + '_lkh', M_BLACK, lock, loc=(0, -0.0052, -0.012), rot=(R(90), 0, 0), vertices=10, radius=0.0025, depth=0.002)
    lock.scale = (1e-4,) * 3
    l_, n_, i_, d_ = bvh.find_nearest(Vector((0, 0, 0.7))); print('normal check (should be +z):', tuple(round(c, 2) for c in n_))
    print('bridle: front', tuple(round(c, 4) for c in front), 'back', tuple(round(c, 4) for c in back), 'mouth', tuple(round(c, 4) for c in MOUTH), 'chin', tuple(round(c, 4) for c in chin))
    return dict(root=rt, hinges=hinges, plate=plate, spike=spike, lock=lock, tongue=tongue, mouth=MOUTH)


def mini_bridle(name, parent, m, z=0.114, r=0.0245):
    """a tiny bridle for a figure's head (a band, a hoop over the top, a nose strap): pops on as one piece"""
    rt = empty(name, parent, loc=(0, 0, z))
    lathe(name + '_b', [(r, -0.004), (r + 0.002, -0.004), (r + 0.002, 0.004), (r, 0.004)], 24, m, rt)
    tube(name + '_h', [(0, r * math.cos(a_), r * 0.9 * math.sin(a_)) for a_ in [k * math.pi / 10 for k in range(11)]], 0.0018, m, rt, seg=6)
    tube(name + '_n', [(0, -r - 0.001, 0.0), (0, -r - 0.004, -0.012), (0, -r + 0.002, -0.022)], 0.0018, m, rt, seg=6)
    rt.scale = (1e-4,) * 3
    return rt


def figure(name, kind, m, loc, s=1.0, parent=None, rz=0.0):
    """a painted museum figurine about 0.14 tall, base on z = 0, facing -y; m is the dress or coat.
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), beadle (blue coat, staff)"""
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
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_TROUS, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        hz = 0.12; hh = 0.042 if kind == 'official' else 0.024
        prim('cylinder', name + '_br', M_HAT, rt, loc=(0, 0, hz), vertices=24, radius=0.027, depth=0.004)
        prim('cylinder', name + '_cr', M_HAT, rt, loc=(0, 0, hz + hh / 2), vertices=24, radius=0.0155, depth=hh)
        if kind == 'official':
            lathe(name + '_ch', [(0.016, -0.0015), (0.019, -0.0015), (0.019, 0.0015), (0.016, 0.0015)], 20, M_GOLD, rt, loc=(0, -0.004, 0.084)).rotation_euler = (R(-28), 0, 0)
        if kind == 'beadle':
            tube(name + '_st', [(0.03, -0.006, 0.0), (0.03, -0.006, 0.16)], 0.0028, M_WOODDK, rt, seg=6)
            prim('uv_sphere', name + '_sk', M_BRASS, rt, loc=(0.03, -0.006, 0.163), segments=10, ring_count=6, radius=0.006)
    return rt


def bubble(name, loc, body, size, w, h, parent=None, rz=0.0, tail=-1):
    """a speech bubble card standing up, text on its -y face; pops in by scale"""
    rt = empty(name, parent or HALL, loc=loc); rt.rotation_euler = (0, 0, rz)
    box(name + '_c', (w, 0.006, h), (0, 0, 0), M_BUBBLE, bv=min(w, h) * 0.3, parent=rt)
    prim('cone', name + '_t', M_BUBBLE, rt, loc=(tail * w * 0.25, 0, -h / 2 - 0.012), rot=(0, R(tail * 25), 0), vertices=4, radius1=0.012, radius2=0.0, depth=0.03).rotation_euler = (math.pi, R(-tail * 20), 0)
    text3d(name + '_x', body, size, (0, -0.005, 0), (R(90), 0, 0), M_INK, rt, extrude=0.0008)
    rt.scale = (1e-4,) * 3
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

# ================================================================ set: a museum hall (x -4..30.8), the scold's bridle story in exhibits along the back wall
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


# ================================================================ exhibit 0: the bridle on a display head (x = 0)
X0, Y0 = 0.0, 4.3
def display_bust(name, x, y, h, s, m, label):
    """a display head on a column: one smooth mannequin surface (metaballs melted together, then frozen to a mesh) on lathe shoulders"""
    rt = empty(name, HALL, loc=(x, y, 0))
    lathe(name + 'c', [(0.0, 0.0), (0.24, 0.0), (0.24, 0.06), (0.15, 0.1), (0.12, h - 0.08), (0.2, h - 0.04), (0.2, h), (0.0, h)], 40, M_MARBLE, rt)
    box(name + 'nb', (0.36, 0.012, 0.07), (0, -0.135, h - 0.3), M_GILT, bv=0.003, parent=rt)
    text3d(name + 'nt', label, 0.04, (0, -0.142, h - 0.3), (R(90), 0, 0), M_INK, rt, extrude=0.001)
    up = empty(name + 'u', rt, loc=(0, 0, h)); up.scale = (s, s, s)
    lathe(name + 't', [(0.0, 0.0), (0.07, 0.0), (0.07, 0.04), (0.2, 0.1), (0.23, 0.2), (0.16, 0.3), (0.075, 0.335), (0.0, 0.34)], 48, m, up).scale = (1.0, 0.6, 1.0)
    hz = np.load(asset('head.npz')); v, f = hz['v'], hz['f']          # the sculpt: assets/head_sdf.py
    me = bpy.data.meshes.new(name + 'hm'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 3, np.int32))
    me.update(); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.materials.append(m)
    head = obj(name + 'head', me, None, (0, 0, 0), up)
    return rt, up, head
BUST0, UP0, HEAD0 = display_bust('bust0', X0, Y0, 1.1, 1.4, M_BUSTG, 'BRANKS')
from mathutils.bvhtree import BVHTree
HEAD_BVH = BVHTree.FromPolygons([v.co.copy() for v in HEAD0.data.vertices], [tuple(p_.vertices) for p_ in HEAD0.data.polygons])
vs_ = [v.co for v in HEAD0.data.vertices]; print('HEAD bbox', [round(min(v[i] for v in vs_), 4) for i in range(3)], [round(max(v[i] for v in vs_), 4) for i in range(3)], len(vs_))
BR0 = bridle('br0', UP0, M_IRONB, M_TONGUE, HEAD_BVH)
HEADC = Vector((X0, Y0, 1.1 + 0.52 * 1.4))
wall_sign('sg0', X0, 2.95, "THE SCOLD'S BRIDLE", 2.4, 0.42, 0.15)
track_spot('e0', X0, (X0, Y0, 1.7), 1000, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.3, Y0 - 1.6, 2.6), HEADC, 120, (1.0, 0.93, 0.85), 0.8)
MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: who were scolds - three lady figures and what they were blamed for (x = 3.6)
X1, Y1 = 3.6, 4.1
TOP1 = table('tab1', X1, Y1, 1.0, 0.6)
LADIES1 = [figure(f'lady1{k}', 'lady', M_DRESS[k], (X1 + (k - 1) * 0.24, Y1 + 0.06, TOP1), 1.75) for k in range(3)]
BUB1 = [bubble(f'bub1{k}', (X1 + (k - 1) * 0.24 + 0.02, Y1 + 0.03, TOP1 + 0.34), tx, 0.034, 0.21, 0.09) for k, tx in enumerate(('GOSSIP', 'ARGUE', 'TALK BACK'))]
CARD1 = tent_card('cd1', (X1, Y1 - 0.24, TOP1), 'COMMON SCOLDS', 0.03, M_INK, 0.34, 0.065)
wall_sign('sg1', X1, 2.35, 'SCOLDS', 1.0, 0.4, 0.16)
track_spot('e1', X1, (X1, Y1, 0.9), 950, ang=42)

# ================================================================ exhibit 2: Scotland, 1567 - a wall map with a pin on Edinburgh (x = 7.2)
X2 = 7.2
MAP2 = empty('map2', HALL, loc=(X2, 5.35, 1.72)); MAP2.scale = (1.25, 1.25, 1.25)
box('map2s', (1.0, 0.02, 1.36), (0, 0, 0), M_SEA, bv=0.005, parent=MAP2)
box('map2f', (1.06, 0.018, 1.42), (0, 0.008, 0), M_GILT, bv=0.006, parent=MAP2)
def ll(pts, lon0, lat0, k):
    c_ = math.cos(math.radians(lat0)); return [((lo - lon0) * c_ * k, (la - lat0) * k) for lo, la in pts]
SCOT_LL = [(-5.0, 58.62), (-4.75, 58.57), (-4.4, 58.53), (-3.52, 58.6), (-3.37, 58.67), (-3.02, 58.64), (-3.08, 58.44), (-3.65, 58.12), (-4.0, 57.86),
           (-3.77, 57.87), (-4.03, 57.68), (-4.22, 57.48), (-3.87, 57.59), (-3.28, 57.72), (-2.96, 57.68), (-2.0, 57.69), (-1.78, 57.5), (-2.09, 57.15),
           (-2.2, 56.96), (-2.47, 56.71), (-2.58, 56.56), (-2.97, 56.46), (-2.59, 56.28), (-3.15, 56.11), (-3.7, 56.03), (-3.17, 55.98), (-2.72, 56.06),
           (-2.52, 56.0), (-2.13, 55.9), (-2.0, 55.77), (-2.3, 55.63), (-2.7, 55.35), (-3.07, 55.0), (-3.26, 54.98), (-4.05, 54.84), (-4.39, 54.68),
           (-4.86, 54.64), (-5.12, 54.84), (-5.03, 54.9), (-4.86, 55.24), (-4.63, 55.46), (-4.82, 55.64), (-4.76, 55.95), (-5.05, 55.85), (-5.3, 55.5),
           (-5.6, 55.42), (-5.8, 55.29), (-5.7, 55.7), (-5.55, 56.05), (-5.47, 56.41), (-5.75, 56.6), (-6.23, 56.73), (-5.83, 57.0), (-5.71, 57.28),
           (-5.82, 57.43), (-5.7, 57.73), (-5.16, 57.9), (-5.25, 58.15), (-5.05, 58.46)]
ENG_LL = [(-2.0, 55.77), (-1.8, 55.5), (-1.55, 55.1), (-1.3, 54.6), (-1.15, 54.0), (-3.6, 54.0), (-3.6, 54.5), (-3.4, 54.9), (-3.07, 55.0), (-2.7, 55.35), (-2.3, 55.63)]
LL2 = (-3.95, 56.32, 0.28)
SCOT = ll(SCOT_LL, *LL2)
flat_poly('scot2', SCOT, M_LAND, MAP2)
flat_poly('eng2', ll(ENG_LL, *LL2), M_LAND2, MAP2, y=-0.012)
text3d('map2t', 'SCOTLAND', 0.07, (-0.03, -0.026, 0.27), (R(90), 0, 0), M_INK, MAP2, extrude=0.001)
text3d('map2e', 'ENGLAND', 0.045, (0.05, -0.026, -0.6), (R(90), 0, 0), M_GREY, MAP2, extrude=0.001)
EDIN = Vector((*ll([(-3.19, 55.95)], *LL2)[0][:1], -0.03, *ll([(-3.19, 55.95)], *LL2)[0][1:]))
PIN2 = empty('pin2', MAP2)
tube('pin2n', [(0, 0, 0), (0, -0.05, 0)], 0.003, M_STEEL, PIN2, seg=6)
prim('uv_sphere', 'pin2h', M_STAMP, PIN2, loc=(0, -0.055, 0), segments=12, ring_count=8, radius=0.022)
EDLBL2 = text3d('map2ed', 'EDINBURGH', 0.042, (EDIN.x + 0.13, -0.026, EDIN.z - 0.06), (R(90), 0, 0), M_INK, MAP2, extrude=0.001)
YEAR2 = wall_sign('sg2', X2, 2.95, '1567', 0.9, 0.36, 0.2)
track_spot('e2', X2, (X2, 5.0, 1.7), 950, ang=50)

# ================================================================ exhibit 3: the first record - the stall, the official's scale, the town cross, an hourglass (x = 10.6)
X3, Y3 = 10.6, 4.05
TOP3 = table('tab3', X3, Y3, 1.3, 0.8)
SX3 = X3 - 0.15
box('stall3', (0.3, 0.13, 0.08), (SX3, Y3 + 0.14, TOP3 + 0.04), M_WOOD, bv=0.004, parent=HALL)
for sx in (-1, 1):
    for sy in (0, 1): tube(f'stp3{sx}{sy}', [(SX3 + 0.14 * sx, Y3 + 0.08 + 0.13 * sy, TOP3), (SX3 + 0.14 * sx, Y3 + 0.08 + 0.13 * sy, TOP3 + 0.27)], 0.004, M_WOODDK, HALL, seg=6)
OFF3 = figure('off3', 'official', M_OFFC, (SX3 - 0.06, Y3 + 0.27, TOP3), 1.5)
# the balance scale on the stall: a post, a beam that tips, two pans on cords
SC3 = Vector((SX3 + 0.05, Y3 + 0.12, TOP3 + 0.08))
tube('scp3', [tuple(SC3), tuple(SC3 + Vector((0, 0, 0.12)))], 0.0035, M_BRASS, HALL, seg=8)
box('scb3', (0.04, 0.03, 0.006), tuple(SC3 + Vector((0, 0, 0.003))), M_BRASS, parent=HALL)
BEAM3 = empty('beam3', HALL, loc=tuple(SC3 + Vector((0, 0, 0.12))))
tube('scbm3', [(-0.075, 0, 0), (0.075, 0, 0)], 0.0028, M_BRASS, BEAM3, seg=8)
PANS3 = []
for sx in (-1, 1):
    pv = empty(f'pan3{sx}', BEAM3, loc=(0.075 * sx, 0, 0))
    for a_ in (0, 2.1, 4.2): tube(f'pc3{sx}{a_}', [(0, 0, 0), (0.022 * math.cos(a_), 0.022 * math.sin(a_), -0.07)], 0.0008, M_BRASS, pv, seg=4)
    lathe(f'pd3{sx}', [(0.0, -0.074), (0.03, -0.074), (0.034, -0.066), (0.03, -0.068), (0.0, -0.07)], 20, M_BRASS, pv)
    PANS3.append(pv)
prim('cylinder', 'wt3', M_IRON, PANS3[0], loc=(0, 0, -0.064), vertices=12, radius=0.01, depth=0.012)
LADY3 = figure('lady3', 'lady', M_SCOLD, (X3 - 0.06, Y3 - 0.1, TOP3), 1.5)
LADY3_A = Vector((X3 - 0.06, Y3 - 0.1, TOP3)); LADY3_B = Vector((X3 + 0.1, Y3 + 0.07, TOP3))
MB3 = mini_bridle('mb3', LADY3, M_IRONB)
BUB3 = bubble('bub3', (X3 + 0.0, Y3 - 0.14, TOP3 + 0.35), 'FAKE\nMEASURES!', 0.03, 0.22, 0.12, tail=-1)
# the town cross: steps, a shaft, a capital and a cross on top
XC3 = Vector((X3 + 0.19, Y3 + 0.18, TOP3))
lathe('mc3s', [(0.0, 0.0), (0.11, 0.0), (0.11, 0.025), (0.08, 0.025), (0.08, 0.05), (0.055, 0.05), (0.055, 0.07), (0.0, 0.07)], 8, M_STONE, HALL, loc=tuple(XC3))
prim('cylinder', 'mc3c', M_STONE, HALL, loc=tuple(XC3 + Vector((0, 0, 0.2))), vertices=12, radius=0.018, depth=0.26)
lathe('mc3k', [(0.0, 0.33), (0.03, 0.33), (0.036, 0.345), (0.0, 0.35)], 12, M_STONE, HALL, loc=tuple(XC3))
box('mc3x', (0.012, 0.012, 0.07), tuple(XC3 + Vector((0, 0, 0.385))), M_STONE, parent=HALL)
box('mc3y', (0.045, 0.012, 0.012), tuple(XC3 + Vector((0, 0, 0.395))), M_STONE, parent=HALL)
CHAIN3 = empty('chain3', HALL)
_c0 = XC3 + Vector((-0.02, -0.01, 0.13)); _c1 = LADY3_B + Vector((0.01, 0.0, 0.07))
for k in range(7):
    u = (k + 0.5) / 7; p = _c0.lerp(_c1, u) + Vector((0, 0, -0.025 * math.sin(math.pi * u)))
    lk = lathe(f'ch3{k}', [(0.006, -0.0015), (0.0095, -0.0015), (0.0095, 0.0015), (0.006, 0.0015)], 12, M_IRON, CHAIN3, loc=tuple(p))
    d_ = (_c1 - _c0).normalized(); lk.rotation_mode = 'QUATERNION'
    lk.rotation_quaternion = d_.to_track_quat('X', 'Z') @ Quaternion((1, 0, 0), R(90) * (k % 2)) @ Quaternion((0, 1, 0), R(90)); lk.scale = (1.0, 1.4, 1.0)
CHAIN3.scale = (1e-4,) * 3
# the hourglass that turns over for "an hour"
HG3 = empty('hg3', HALL, loc=(X3 + 0.2, Y3 - 0.2, TOP3 + 0.075))
for sz in (-1, 1): prim('cylinder', f'hg3d{sz}', M_WOODDK, HG3, loc=(0, 0, 0.068 * sz), vertices=16, radius=0.04, depth=0.012)
for a_ in (0.5, 2.6, 4.7): tube(f'hg3r{a_}', [(0.033 * math.cos(a_), 0.033 * math.sin(a_), -0.064), (0.033 * math.cos(a_), 0.033 * math.sin(a_), 0.064)], 0.003, M_WOODDK, HG3, seg=6)
lathe('hg3g', [(0.001, -0.062), (0.027, -0.06), (0.026, -0.03), (0.006, -0.004), (0.004, 0.0), (0.006, 0.004), (0.026, 0.03), (0.027, 0.06), (0.001, 0.062)], 24, M_GLASS, HG3)
SANDT3 = lathe('hg3st', [(0.0, 0.0), (0.02, 0.0), (0.0, 0.03)], 20, M_SAND, HG3, loc=(0, 0, 0.012))
SANDB3 = lathe('hg3sb', [(0.0, 0.0), (0.022, 0.0), (0.0, 0.022)], 20, M_SAND, HG3, loc=(0, 0, -0.058))
wall_sign('sg3', X3, 2.35, 'EDINBURGH', 1.2, 0.4, 0.14)
track_spot('e3', X3, (X3, Y3, 0.95), 950, ang=44)

# ================================================================ exhibit 4: led through the streets - a little street, a crowd, things thrown (x = 14.0)
X4, Y4 = 14.0, 4.05
TOP4 = table('tab4', X4, Y4, 1.6, 0.8)
box('street4', (1.5, 0.22, 0.006), (X4, Y4 - 0.02, TOP4 + 0.003), M_COBBLE, parent=HALL)
for k in range(6):
    hx = X4 - 0.62 + 0.25 * k; hw = 0.2; hh = 0.16 + 0.04 * (k % 2)
    box(f'hs4{k}', (hw, 0.14, hh), (hx, Y4 + 0.28, TOP4 + hh / 2), M_WALLW, bv=0.004, parent=HALL)
    rf = prim('cone', f'rf4{k}', M_ROOF, HALL, loc=(hx, Y4 + 0.28, TOP4 + hh + 0.045), rot=(0, 0, R(45)), vertices=4, radius1=0.15, radius2=0.0, depth=0.09); rf.scale = (1.0, 0.68, 1.0)
    for wx in (-0.05, 0.05): box(f'wn4{k}{wx}', (0.03, 0.004, 0.04), (hx + wx, Y4 + 0.209, TOP4 + hh * 0.62), M_WOODDK, parent=HALL)
    box(f'dr4{k}', (0.04, 0.004, 0.07), (hx, Y4 + 0.209, TOP4 + 0.035), M_WOODDK, parent=HALL)
CROWD4 = []
for k in range(14):
    row = k % 2; cx = X4 - 0.66 + 0.1 * k + 0.03 * row
    cy = Y4 + (0.15 if row else -0.2)
    p_ = Vector((cx, cy, TOP4)); f_ = figure(f'cr4{k}', 'lady' if k % 3 == 0 else 'man', M_DRESS[k % 5] if k % 3 == 0 else M_COAT[k % 4], p_, 0.9, rz=R(180) if row == 0 else 0.0)
    CROWD4.append((f_, p_))
LADY4 = figure('lady4', 'lady', M_SCOLD, (X4 - 0.6, Y4 - 0.02, TOP4), 1.4, rz=R(-90))
MB4 = mini_bridle('mb4', LADY4, M_IRONB); MB4.scale = (1, 1, 1)
BEAD4 = figure('bead4', 'beadle', M_FIGD, (X4 - 0.45, Y4 - 0.02, TOP4), 1.4, rz=R(-90))
THROW4 = [prim('uv_sphere', f'th4{k}', M_THROW if k % 2 else M_THROW2, HALL, loc=(0, 0, -60), segments=10, ring_count=6, radius=1.0, scale=(0.011, 0.01, 0.009)) for k in range(8)]
wall_sign('sg4', X4, 2.35, 'PUBLIC SHAME', 1.4, 0.4, 0.14)
track_spot('e4', X4, (X4, Y4, 0.95), 1000, ang=46)

# ================================================================ exhibit 5: a husband's request (x = 17.4)
X5, Y5 = 17.4, 4.05
lathe('plt5', [(0.0, 0.0), (0.42, 0.0), (0.42, 0.7), (0.45, 0.72), (0.45, 0.76), (0.0, 0.76)], 48, M_PLATM, HALL, loc=(X5, Y5, 0))
TOP5 = 0.76
HUS5 = figure('hus5', 'man', M_COAT[0], (X5 - 0.17, Y5 + 0.02, TOP5), 1.7)
WIFE5 = figure('wife5', 'lady', M_SCOLD, (X5 - 0.0, Y5 + 0.04, TOP5), 1.7)
OFF5 = figure('off5', 'official', M_OFFC, (X5 + 0.2, Y5 + 0.1, TOP5), 1.7, rz=R(25))
MB5 = mini_bridle('mb5', WIFE5, M_IRONB)
NOTE5 = empty('note5', HALL)
box('nt5p', (0.11, 0.004, 0.075), (0, 0, 0), M_PARCH, parent=NOTE5)
text3d('nt5t', 'REQUEST', 0.017, (0, -0.003, 0.01), (R(90), 0, 0), M_INK, NOTE5, extrude=0.0005)
for k in range(2): box(f'nt5l{k}', (0.07, 0.002, 0.003), (0, -0.003, -0.012 - 0.012 * k), M_GREY, parent=NOTE5)
NOTE5_A = Vector((X5 - 0.17, Y5 - 0.06, TOP5 + 0.15)); NOTE5_B = Vector((X5 + 0.21, Y5 - 0.14, TOP5 + 0.065))
NOTE5.location = (0, 0, -60)
OKS5 = stamp_text('ok5', 'YES', 0.04, (0, -0.005, -0.004), (R(90), 0, R(-10)), M_GREENINK, NOTE5)
wall_sign('sg5', X5, 2.35, 'HUSBANDS COULD ASK', 1.8, 0.4, 0.13)
track_spot('e5', X5, (X5, Y5, 0.95), 950, ang=40)

# ================================================================ exhibit 6: the twist - the law book; the town council and the church court (x = 20.8)
X6 = 20.8
platform(X6, 2.0)
box('lect6', (0.62, 0.46, 0.95), (X6 - 0.4, 4.0, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK6 = empty('bk6', HALL, loc=(X6 - 0.4, 4.0, PLAT_Z + 1.0)); BK6.rotation_euler = (R(32), 0, 0); BK6.scale = (1.75, 1.75, 1.75)
box('bk6sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK6)
PG6 = []
for s_ in (-1, 1):
    pv = empty(f'bk6pv{s_}', BK6, loc=(0, 0, 0.012))
    box(f'bk6c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0), M_WOODDK, bv=0.003, parent=pv)
    box(f'bk6p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.011), M_PARCH, parent=pv)
    PG6.append((pv, s_))
text3d('bk6t', 'LAWS AND\nPUNISHMENTS', 0.017, (-0.1, 0.05, 0.0175), (0, 0, 0), M_INK, PG6[0][0], extrude=0.0005)
for k in range(5): box(f'bk6la{k}', (0.13, 0.006, 0.001), (-0.1, -0.02 - 0.02 * k, 0.017), M_GREY, parent=PG6[0][0])
for k in range(9): box(f'bk6l{k}', (0.13, 0.006, 0.001), (0.1, 0.09 - 0.022 * k, 0.017), M_GREY, parent=PG6[1][0])
STAMP6 = empty('stamp6', BK6, loc=(0.1, 0.0, 0.03)); STAMP6.rotation_euler = (0, 0, R(10))
text3d('stamp6t', 'NOT\nLEGAL', 0.05, (0, 0, 0), (0, 0, 0), M_STAMP, STAMP6, extrude=0.002); STAMP6.scale = (1e-4,) * 3
TOP6 = table('tab6', X6 + 0.48, 4.05, 0.9, 0.55, 0.78 + PLAT_Z - PLAT_Z) + 0.0
def town_hall(name, loc):
    rt = empty(name, HALL, loc=loc)
    box(name + 'b', (0.22, 0.13, 0.12), (0, 0, 0.06), M_WALLW, bv=0.003, parent=rt)
    rf = prim('cone', name + 'r', M_ROOF, rt, loc=(0, 0, 0.15), rot=(0, 0, R(45)), vertices=4, radius1=0.16, radius2=0.0, depth=0.06); rf.scale = (1.0, 0.62, 1.0)
    box(name + 't', (0.05, 0.05, 0.12), (0, 0, 0.2), M_WALLW, bv=0.002, parent=rt)
    prim('cone', name + 'tr', M_ROOF, rt, loc=(0, 0, 0.285), rot=(0, 0, R(45)), vertices=4, radius1=0.045, radius2=0.0, depth=0.05)
    prim('cylinder', name + 'ck', M_WHITE, rt, loc=(0, -0.026, 0.22), rot=(R(90), 0, 0), vertices=16, radius=0.014, depth=0.003)
    for wx in (-0.07, 0.0, 0.07): box(f'{name}w{wx}', (0.025, 0.004, 0.04), (wx, -0.066, 0.065), M_WOODDK, parent=rt)
    rt.scale = (1e-4,) * 3; return rt
def church(name, loc):
    rt = empty(name, HALL, loc=loc)
    box(name + 'b', (0.13, 0.22, 0.11), (0, 0.03, 0.055), M_STONE, bv=0.003, parent=rt)
    rf = prim('cone', name + 'r', M_ROOF, rt, loc=(0, 0.03, 0.135), rot=(0, 0, R(45)), vertices=4, radius1=0.12, radius2=0.0, depth=0.05); rf.scale = (0.62, 1.0, 1.0)
    box(name + 't', (0.07, 0.07, 0.2), (0, -0.09, 0.1), M_STONE, bv=0.002, parent=rt)
    prim('cone', name + 'sp', M_ROOF, rt, loc=(0, -0.09, 0.25), rot=(0, 0, R(45)), vertices=4, radius1=0.055, radius2=0.0, depth=0.1)
    box(name + 'cx', (0.006, 0.006, 0.04), (0, -0.09, 0.315), M_GILT, parent=rt); box(name + 'cy', (0.022, 0.006, 0.006), (0, -0.09, 0.32), M_GILT, parent=rt)
    box(name + 'd', (0.03, 0.004, 0.05), (0, -0.126, 0.025), M_WOODDK, parent=rt)
    rt.scale = (1e-4,) * 3; return rt
HALL6 = town_hall('th6', (X6 + 0.3, 4.12, TOP6)); CHURCH6 = church('chu6', (X6 + 0.66, 4.12, TOP6))
CD6A = tent_card('cd6a', (X6 + 0.3, 3.88, TOP6), 'TOWN COUNCIL', 0.022, M_INK, 0.2, 0.08); CD6B = tent_card('cd6b', (X6 + 0.66, 3.88, TOP6), 'CHURCH COURT', 0.022, M_INK, 0.2, 0.08)
MB6 = empty('mb6r', HALL, loc=(X6 + 0.48, 4.0, TOP6)); _mb6 = mini_bridle('mb6', MB6, M_IRONB, z=0.03, r=0.03); _mb6.scale = (1, 1, 1); MB6.scale = (1e-4,) * 3
wall_sign('sg6', X6, 2.75, 'THE TWIST', 1.1, 0.38, 0.15)
track_spot('e6', X6, (X6, 4.4, 1.2), 1000, ang=50)

# ================================================================ exhibit 7: a timeline - 1567 to 1856 to 1967; the old law, ENDED (x = 24.4)
X7 = 24.4
TL7 = empty('tl7', HALL, loc=(X7, 5.36, 2.0))
box('tl7b', (1.5, 0.02, 0.95), (0, 0, 0), M_PLAQ, bv=0.006, parent=TL7)
box('tl7f', (1.56, 0.016, 1.01), (0, 0.006, 0), M_GILT, bv=0.006, parent=TL7)
def yx(yr): return -0.6 + 1.2 * (yr - 1567) / 400
box('tl7ax', (1.26, 0.012, 0.01), (0, -0.013, -0.05), M_GILT, parent=TL7)
TLTX7 = {}
for yr, tx in ((1567, '1567\nFIRST RECORD'), (1856, '1856\nLAST KNOWN USE'), (1967, '1967\nNO LONGER\nA CRIME')):
    box(f'tl7m{yr}', (0.02, 0.012, 0.1), (yx(yr), -0.014, -0.05), M_GILT, parent=TL7)
    TLTX7[yr] = text3d(f'tl7t{yr}', tx, 0.068, (yx(yr) + (0.1 if yr == 1567 else (-0.12 if yr == 1967 else 0.0)), -0.016, -0.28 if yr != 1856 else 0.2), (R(90), 0, 0), M_GILT, TL7, extrude=0.002)
    if yr != 1567: TLTX7[yr].scale = (1e-4,) * 3
BAR7A = empty('bar7a', TL7, loc=(yx(1567), -0.016, -0.05)); box('tl7ba', (yx(1856) - yx(1567), 0.012, 0.045), ((yx(1856) - yx(1567)) / 2, 0, 0), M_GILT, parent=BAR7A); BAR7A.scale = (1e-4, 1, 1)
BAR7B = empty('bar7b', TL7, loc=(yx(1856), -0.018, -0.05)); box('tl7bb', (yx(1967) - yx(1856), 0.012, 0.045), ((yx(1967) - yx(1856)) / 2, 0, 0), M_STAMP, parent=BAR7B); BAR7B.scale = (1e-4, 1, 1)
LAW7 = empty('law7', HALL, loc=(X7, 5.34, 1.2))
box('law7p', (0.8, 0.012, 0.3), (0, 0, 0), M_PARCH, parent=LAW7); box('law7f', (0.84, 0.01, 0.34), (0, 0.005, 0), M_WOODDK, parent=LAW7)
text3d('law7t', 'CRIME: BEING A\nCOMMON SCOLD', 0.05, (0, -0.008, 0.0), (R(90), 0, 0), M_INK, LAW7, extrude=0.0008)
STAMP7 = stamp_text('stamp7', 'ENDED', 0.1, (0.05, -0.016, -0.01), (R(90), 0, 0), M_STAMP, LAW7, rz=R(-8))
track_spot('e7', X7, (X7, 5.0, 1.6), 950, ang=50)

# ================================================================ exhibit 8: New Jersey - a wall map, a desk, a gavel; 1970 and 1972 (x = 27.8)
X8 = 27.8
MAP8 = empty('map8', HALL, loc=(X8 + 0.12, 5.35, 1.78)); MAP8.scale = (1.35, 1.35, 1.35)
box('map8s', (0.7, 0.02, 1.0), (0, 0, -0.02), M_SEA, bv=0.005, parent=MAP8)
box('map8f', (0.76, 0.018, 1.06), (0, 0.008, -0.02), M_GILT, bv=0.006, parent=MAP8)
NJ_LL = [(-74.69, 41.36), (-74.2, 41.18), (-73.9, 41.0), (-73.95, 40.85), (-74.1, 40.65), (-74.03, 40.47), (-74.0, 40.22), (-74.07, 39.95), (-74.1, 39.76),
         (-74.25, 39.55), (-74.42, 39.36), (-74.65, 39.12), (-74.95, 38.93), (-74.9, 39.17), (-75.2, 39.25), (-75.55, 39.48), (-75.47, 39.62), (-75.2, 39.85),
         (-74.9, 40.08), (-74.76, 40.22), (-74.95, 40.35), (-75.1, 40.55), (-75.2, 40.85), (-75.13, 40.97), (-74.95, 41.12)]
LL8 = (-74.75, 40.15, 0.33)
NJ = ll(NJ_LL, *LL8)
flat_poly('nj8', NJ, M_LAND, MAP8)
_x0, _x1, _z0, _z1 = -0.33, 0.33, -0.48, 0.48
flat_poly('pa8', ll([(-75.47, 39.62), (-75.2, 39.85), (-74.9, 40.08), (-74.76, 40.22), (-74.95, 40.35), (-75.1, 40.55), (-75.2, 40.85), (-75.13, 40.97),
                     (-74.95, 41.12), (-74.69, 41.36), (-74.2, 41.18), (-73.9, 41.0), (-73.6, 41.0), (-73.6, 41.55), (-76.0, 41.55), (-76.0, 39.62)], *LL8), M_LAND2, MAP8, y=-0.012)
flat_poly('de8', ll([(-75.55, 39.48), (-75.6, 39.3), (-75.4, 39.0), (-75.1, 38.68), (-76.0, 38.68), (-76.0, 39.62), (-75.47, 39.62)], *LL8), M_LAND2, MAP8, y=-0.012)
text3d('map8t', 'NEW\nJERSEY', 0.042, (0.0, -0.026, 0.02), (R(90), 0, 0), M_INK, MAP8, extrude=0.001)
PIN8 = empty('pin8', MAP8)
tube('pin8n', [(0, 0, 0), (0, -0.05, 0)], 0.003, M_STEEL, PIN8, seg=6)
prim('uv_sphere', 'pin8h', M_STAMP, PIN8, loc=(0, -0.055, 0), segments=12, ring_count=8, radius=0.02)
PIN8_REST = Vector((*ll([(-74.2, 40.26)], *LL8)[0][:1], -0.03, *ll([(-74.2, 40.26)], *LL8)[0][1:]))        # Monmouth County, on the coast
X8D, Y8D = X8 + 0.05, 3.75
TOP8 = table('desk8', X8D, Y8D, 1.0, 0.6, 0.8)
GAVP = empty('gavp', HALL, loc=(X8D + 0.43, Y8D - 0.08, TOP8 + 0.053 * 1.5)); GAVP.rotation_euler = (0, 0, R(-62))
_gh = Vector((X8D + 0.43, Y8D - 0.08, 0)) + Quaternion((0, 0, 1), R(-62)) @ Vector((-0.17 * 1.5, 0, 0))
lathe('blk8', [(0.0, 0.0), (0.09, 0.0), (0.09, 0.035), (0.082, 0.042), (0.0, 0.042)], 32, M_WOODDK, HALL, loc=(_gh.x, _gh.y, TOP8))
GAV8 = empty('gav8', GAVP); GAV8.scale = (1.5, 1.5, 1.5)
tube('gv8h', [(0, 0, 0), (-0.16, 0, 0.0)], 0.007, M_WOOD, GAV8, seg=10)
prim('cylinder', 'gv8k', M_WOOD, GAV8, loc=(-0.17, 0, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.022, depth=0.09)
for sy in (-1, 1): prim('cylinder', f'gv8b{sy}', M_BRASS, GAV8, loc=(-0.17, 0.03 * sy, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.0235, depth=0.008)
CD8A = tent_card('cd8a', (X8D - 0.22, Y8D - 0.14, TOP8), '1970\nCHARGED', 0.038, M_INK, 0.23, 0.22, fwd=0.03)
CD8B = tent_card('cd8b', (X8D + 0.04, Y8D - 0.14, TOP8), '1972\nTHROWN OUT', 0.038, M_STAMP, 0.26, 0.22, fwd=0.03)
CD8A.scale = (1e-4,) * 3; CD8B.scale = (1e-4,) * 3
wall_sign('sg8', X8 + 0.12, 2.95, 'NEW JERSEY', 1.3, 0.38, 0.15)
track_spot('e8', X8, (X8, 4.5, 1.2), 1000, ang=50)
# ================================================================ moving bits: event times (each pinned to its word; see events.py / events.json)
EV = json.load(open(os.path.join(HERE, 'events.json')))
globals().update({'T_' + k: v for k, v in EV.items()})
bpy.context.view_layer.update()
def wpos(o, off=(0, 0, 0)): return o.matrix_world @ Vector(off)
TONGUE_REST = BR0['tongue'].location.copy(); TONGUE_SC = BR0['tongue'].scale.copy()
PLATE_REST = BR0['plate'].location.copy()
LADY3_RZ = math.atan2(SX3 - LADY3_A.x, -(Y3 + 0.24 - LADY3_A.y))
CROWD4_REST = [p for _, p in CROWD4]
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
H = HEADC
CK = [
    key(0.0, H + Vector((0.5, -0.78, 0.12)), H + Vector((0.0, 0.0, -0.04)), 40),            # the bridle snaps shut on the head
    key(B[1] - 0.15, H + Vector((0.34, -0.86, 0.06)), H + Vector((0.0, 0.0, -0.05)), 40),
    key(B[1] + 0.75, H + Vector((0.86, -0.12, -0.04)), H + Vector((0.0, -0.06, -0.06)), 40),   # side view: the plate on the tongue
    key(B[2] - 0.15, H + Vector((0.84, -0.18, -0.03)), H + Vector((0.0, -0.06, -0.06)), 40),
    key(B[2] + 0.7, (X1 + 0.02, Y1 - 0.95, TOP1 + 0.4), (X1 + 0.02, Y1, TOP1 + 0.2), 24),         # the three ladies
    key(B[3] - 0.15, (X1 + 0.03, Y1 - 0.91, TOP1 + 0.39), (X1 + 0.02, Y1, TOP1 + 0.2), 24),
    key(B[3] + 0.7, (X2, 2.55, 1.9), (X2, 5.3, 1.95), 26),                                   # Scotland, 1567
    key(B[4] - 0.15, (X2 + 0.02, 2.62, 1.9), (X2, 5.3, 1.95), 26),
    key(B[4] + 0.7, (X3 + 0.01, Y3 - 0.82, TOP3 + 0.55), (X3 + 0.02, Y3 + 0.02, TOP3 + 0.09), 30),   # the stall, the cross, the hourglass
    key(T_FIXED - 0.3, (X3 + 0.02, Y3 - 0.8, TOP3 + 0.55), (X3 + 0.02, Y3 + 0.02, TOP3 + 0.09), 30),
    key(T_FIXED + 0.5, (X3 + 0.04, Y3 - 0.78, TOP3 + 0.55), (X3 + 0.04, Y3 + 0.02, TOP3 + 0.09), 30),
    key(B[5] - 0.15, (X3 + 0.05, Y3 - 0.77, TOP3 + 0.55), (X3 + 0.04, Y3 + 0.02, TOP3 + 0.09), 30),
    key(B[5] + 0.6, (X4 - 0.32, Y4 - 0.92, TOP4 + 0.36), (X4 - 0.3, Y4, TOP4 + 0.1), 31),      # through the street (we follow her)
    key(B[6] - 0.15, (X4 + 0.22, Y4 - 0.9, TOP4 + 0.36), (X4 + 0.26, Y4, TOP4 + 0.1), 31),
    key(B[6] + 0.65, (X5 + 0.01, Y5 - 0.72, TOP5 + 0.38), (X5 + 0.01, Y5 + 0.05, TOP5 + 0.15), 26),   # the husband's request
    key(B[7] - 0.15, (X5 + 0.03, Y5 - 0.69, TOP5 + 0.38), (X5 + 0.01, Y5 + 0.05, TOP5 + 0.15), 26),
    key(B[7] + 0.7, (X6 - 0.4, 3.0, 1.72), (X6 - 0.4, 4.0, PLAT_Z + 1.0), 30),                  # the law book
    key(T_COUNCIL - 0.55, (X6 - 0.38, 3.04, 1.71), (X6 - 0.4, 4.0, PLAT_Z + 1.0), 30),
    key(T_COUNCIL + 0.1, (X6 + 0.48, 3.05, TOP6 + 0.48), (X6 + 0.48, 4.05, TOP6 + 0.14), 30),   # the town council and the church court
    key(B[8] - 0.15, (X6 + 0.5, 3.09, TOP6 + 0.47), (X6 + 0.48, 4.05, TOP6 + 0.14), 30),
    key(B[8] + 0.7, (X7, 3.3, 1.72), (X7, 5.3, 1.72), 24),                                      # the timeline
    key(B[10] + 0.25, (X7 + 0.03, 3.38, 1.72), (X7, 5.3, 1.72), 24),
    key(B[10] + 1.0, (X8 + 0.1, 2.5, 1.45), (X8 + 0.1, 4.6, 1.0), 24),                      # New Jersey
    key(TOTAL, (X8 + 0.12, 2.62, 1.44), (X8 + 0.1, 4.6, 1.0), 24),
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


def drop_on(t, t0, h=0.06, dur=0.18):
    """a small thing dropped onto a head: scale pops, falls h, a tiny bounce. returns (scale, dz)"""
    if t < t0 - dur: return 1e-4, h
    u = clamp((t - (t0 - dur)) / dur, 0, 1); dz = h * (1 - u * u)
    if t > t0: d = t - t0; dz = 0.006 * abs(math.sin(d * 18)) * math.exp(-d * 9)
    return max(1e-4, min(1.0, u * 3)), dz


def hinge_angle(t):
    """the side halves: open 78 deg at the start, swing shut by T_SNAP, slam bounce"""
    if t < T_SNAP:
        u = clamp(t / T_SNAP, 0, 1); return R(40) * (1 - u ** 1.8)
    d = t - T_SNAP; return R(5) * math.exp(-d * 11) * abs(math.sin(d * 34))


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e                         # steady museum light, no flicker
    # ---- exhibit 0: the halves swing shut; the padlock; the head goes see-through; the plate presses the tongue; the spike
    a = hinge_angle(t)
    BR0['hinges'][0].rotation_euler = (0, 0, -a); BR0['hinges'][1].rotation_euler = (0, 0, a)
    BR0['lock'].scale = (pop(t, T_LOCK, 0.2, 0.35),) * 3
    BR0['lock'].rotation_euler = (R(18) * math.exp(-max(0, t - T_LOCK - 0.2) * 5) * math.sin(max(0, t - T_LOCK - 0.2) * 16), 0, 0)
    g = smooth(T_GHOST - 0.1, T_GHOST + 0.45, t) * (1 - smooth(T_UNGHOST, T_UNGHOST + 0.4, t))
    N(M_BUSTG)['Principled BSDF'].inputs['Alpha'].default_value = 1.0 - 0.8 * g
    BR0['tongue'].hide_render = g < 0.02
    pr = smooth(T_PRESS - 0.05, T_PRESS + 0.3, t)
    BR0['plate'].location = PLATE_REST + Vector((0, 0, 0.012 * (1 - pr)))
    BR0['tongue'].scale = (TONGUE_SC.x * (1 + 0.08 * pr), TONGUE_SC.y, TONGUE_SC.z * (1 - 0.3 * pr))
    BR0['tongue'].location = TONGUE_REST + Vector((0, 0, -0.0025 * pr))
    BR0['spike'].scale = (pop(t, T_SPIKE, 0.22, 0.3),) * 3
    # ---- exhibit 1: bubbles on gossip / argue / talk back; the SCOLD stamp
    for k, (b_, tk) in enumerate(zip(BUB1, (T_G1, T_G2, T_G3))):
        b_.scale = (pop(t, tk - 0.05, 0.22, 0.35),) * 3
        LADIES1[k].rotation_euler = (0, R(7) * math.sin(max(0, t - tk) * 22) * math.exp(-max(0, t - tk) * 5) if t > tk else 0.0, 0)
    # ---- exhibit 2: the pin drops on Edinburgh; 1567
    d = t - T_PIN2
    if d < -0.3: PIN2.location = EDIN + Vector((0, -0.8, 0.4)); PIN2.scale = (1e-4,) * 3
    else:
        PIN2.scale = (1, 1, 1); u = clamp((d + 0.3) / 0.3, 0, 1); PIN2.location = EDIN + Vector((0, -0.8 * (1 - u * u), 0.4 * (1 - u)))
        if d > 0: PIN2.location = EDIN + Vector((0, 0.006 * math.exp(-d * 9) * math.sin(d * 40), 0))
    EDLBL2.scale = (pop(t, T_PIN2 + 0.1, 0.22, 0.3),) * 3
    YEAR2.scale = (pop(t, T_YEAR2, 0.25, 0.25),) * 3
    # ---- exhibit 3: her bubble; the scale tips; the bridle pops on; she goes to the cross; the chain; the hourglass turns over
    BUB3.scale = (pop(t, T_SAID, 0.22, 0.35) * (1 - smooth(T_LOCKED - 0.3, T_LOCKED - 0.05, t)) + 1e-4,) * 3
    tip = smooth(T_CHEAT - 0.1, T_CHEAT + 0.35, t)
    BEAM3.rotation_euler = (0, R(-16) * tip + R(3) * math.sin(max(0, t - T_CHEAT - 0.25) * 14) * math.exp(-max(0, t - T_CHEAT - 0.25) * 4) * tip, 0)
    for pv in PANS3: pv.rotation_euler = (0, -BEAM3.rotation_euler.y, 0)
    s_, dz = drop_on(t, T_LOCKED); MB3.scale = (s_,) * 3; MB3.location = (0, 0, 0.114 + dz)
    w_ = smooth(T_LOCKED + 0.35, T_FIXED - 0.05, t)
    LADY3.location = LADY3_A.lerp(LADY3_B, w_) + Vector((0, 0, 0.008 * abs(math.sin(w_ * math.pi * 4))))
    LADY3.rotation_euler = (0, 0, lerp(LADY3_RZ, R(25), w_))
    CHAIN3.scale = (pop(t, T_FIXED, 0.22, 0.25),) * 3
    hu = smooth(T_HOUR - 0.05, T_HOUR + 0.4, t); HG3.rotation_euler = (R(180) * hu, 0, 0)
    fl_ = smooth(T_HOUR + 0.4, T_HOUR + 6.0, t)
    # sand: after the flip the old bottom pile is on top and drains down into the new bottom
    SANDB3.scale = (1, 1, max(1e-4, 1 - fl_)); SANDT3.scale = (1, 1, max(1e-4, fl_ if hu >= 1 else 1e-4))
    # ---- exhibit 4: led down the street; the crowd jeers (hops); things thrown, land, roll
    w_ = smooth(B[5] + 0.35, B[6] - 0.1, t)
    xl = X4 - 0.6 + 1.0 * w_
    step_ = 0.006 * abs(math.sin(t * 14)) if B[5] + 0.35 < t < B[6] - 0.1 else 0.0
    LADY4.location = (xl, Y4 - 0.02, TOP4 + step_); BEAD4.location = (xl + 0.15, Y4 - 0.02, TOP4 + 0.006 * abs(math.sin(t * 14 + 1.2)) * (step_ > 0))
    for k, (o, p0) in enumerate(CROWD4):
        j = 0.0
        if t > T_JEER - 0.1: j = 0.022 * max(0.0, math.sin((t - T_JEER) * 13 + k * 1.7)) * smooth(T_JEER - 0.1, T_JEER + 0.2, t) * (1 - smooth(B[6] - 0.4, B[6], t))
        o.location = p0 + Vector((0, 0, j))
        o.rotation_euler = (0, 0, (R(180) if k % 2 == 0 else 0.0) + (math.atan2(xl - p0.x, 0.4) * 0.5 if k % 2 == 0 else -math.atan2(xl - p0.x, 0.4) * 0.5))
    for k, o in enumerate(THROW4):
        t0 = T_THREW + 0.17 * k; d = t - t0
        src = CROWD4_REST[(3 + 2 * k) % len(CROWD4_REST)] + Vector((0, 0, 0.12))
        if d < 0 or d > 1.4: o.location = FAR; continue
        tx = Vector((xl + 0.05 * ((k % 3) - 1) + 0.12, Y4 - 0.02 + 0.06 * ((k % 2) * 2 - 1), TOP4 + 0.01))
        fl_t = 0.42
        if d < fl_t:
            u = d / fl_t; o.location = src.lerp(tx, u) + Vector((0, 0, 0.16 * math.sin(math.pi * u)))
        else:
            e = d - fl_t; o.location = tx + Vector((0.05 * (1 - math.exp(-e * 4)) * (1 if k % 2 else -1), 0, 0.03 * abs(math.sin(e * 12)) * math.exp(-e * 6)))
        o.rotation_euler = (d * 9, d * 7, 0)
    # ---- exhibit 5: the note goes from the husband to the official; YES; the bridle drops on the wife
    d = t - T_ASK
    if d < -0.2: NOTE5.location = FAR
    else:
        u = smooth(T_ASK, T_ASK + 0.6, t); NOTE5.location = NOTE5_A.lerp(NOTE5_B, u) + Vector((0, 0, 0.05 * math.sin(math.pi * u)))
        NOTE5.scale = (1.4 * pop(t, T_ASK - 0.2, 0.2, 0.3),) * 3; NOTE5.rotation_euler = (0, R(8) * math.sin(t * 6) * (1 - u), R(20) * u)
    OKS5.scale = slam(t, T_PUT - 0.1)
    s_, dz = drop_on(t, T_WIFE); MB5.scale = (s_,) * 3; MB5.location = (0, 0, 0.114 + dz)
    # ---- exhibit 6: the book opens; NOT LEGAL; the town hall and the church pop up; the bridle between them
    e = smooth(T_BOOK, T_BOOK + 0.55, t)
    for pv, s_ in PG6:
        if s_ > 0: pv.rotation_euler = (0, -R(178) * (1 - e), 0); pv.location.z = 0.012 + 0.026 * (1 - e)
    STAMP6.scale = slam(t, T_NEVER)
    HALL6.scale = (pop(t, T_COUNCIL, 0.28, 0.25),) * 3; CHURCH6.scale = (pop(t, T_CHURCH, 0.28, 0.25),) * 3
    MB6.scale = (pop(t, T_USED, 0.25, 0.3),) * 3; MB6.rotation_euler = (0, 0, R(30) * t)
    # ---- exhibit 7: the gold bar runs 1567 -> 1856; the red bar on to 1967; ENDED
    BAR7A.scale = (max(1e-4, smooth(T_TL0, T_TL1 + 0.2, t)), 1, 1); TLTX7[1856].scale = (pop(t, T_TL1 + 0.15, 0.25, 0.3),) * 3
    BAR7B.scale = (max(1e-4, smooth(T_TL2 - 0.3, T_TL3, t)), 1, 1); TLTX7[1967].scale = (pop(t, T_TL3, 0.25, 0.3),) * 3
    STAMP7.scale = slam(t, T_ENDED)
    # ---- exhibit 8: the pin on New Jersey; 1970 CHARGED; the gavel bangs twice; 1972 THROWN OUT
    d = t - T_PIN8
    if d < -0.3: PIN8.location = PIN8_REST + Vector((0, -0.8, 0.4)); PIN8.scale = (1e-4,) * 3
    else:
        PIN8.scale = (1, 1, 1); u = clamp((d + 0.3) / 0.3, 0, 1); PIN8.location = PIN8_REST + Vector((0, -0.8 * (1 - u * u), 0.4 * (1 - u)))
        if d > 0: PIN8.location = PIN8_REST + Vector((0, 0.006 * math.exp(-d * 9) * math.sin(d * 40), 0))
    CD8A.scale = (pop(t, T_CHARGED, 0.25, 0.3),) * 3; CD8B.scale = (pop(t, T_THREW8 + 0.1, 0.25, 0.3),) * 3
    ga = 0.0
    for tb in (T_JUDGE + 0.25, T_THREW8):
        if tb - 0.35 < t < tb: ga = R(38) * math.sin(math.pi * 0.5 * (t - (tb - 0.35)) / 0.2) if t < tb - 0.15 else R(38) * (1 - ((t - (tb - 0.15)) / 0.15) ** 2)
        elif tb <= t < tb + 0.25: ga = R(4) * math.exp(-(t - tb) * 14) * abs(math.sin((t - tb) * 40))
    GAV8.rotation_euler = (0, ga, 0)
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003 if t < B[2] else 0.005, 1.0, 1.3)
    for tn, a_ in ((T_SNAP, 0.004), (T_SCOLDS, 0.006), (T_NEVER, 0.006), (T_ENDED, 0.006), (T_JUDGE + 0.25, 0.005), (T_THREW8, 0.006)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0 if t > B[2] else 5.6)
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

