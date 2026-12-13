# The warship that sank in 20 minutes: Vasa, Stockholm, 1628, one continuous camera. The king wanted two full gun decks; the weight sat high
# on a hull too narrow underneath. A month before, 30 sailors ran across the deck and she nearly rolled over at the quay; the admiral only
# wished the king were home. Sunday 10 Aug 1628 she left the quay below the palace; under 1,300 m out a gust leaned her over, a stronger one
# pushed the open lower gunports under, and she sank in 32 m (105 ft). Nobody was punished. 333 years in the cold dark water, found 1956,
# divers tunnelled under her for the lifting cables, raised 24 Apr 1961; 98% original, over a million visitors a year at the museum.
#   python3 vasa3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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
TM = json.load(open(os.path.join(HERE, 'times.json'))); B, DUR = TM['starts'], TM['durs']; VO = TM['voice']
TOTAL = VO[-1][1] + 1.6                                  # hold on the ship after the last line
# The picture is laid out on the first read (times.json). A re-read of the narration (read.json) plays the same picture warped
# line by line: each line's start and end land on the new read and the silences between lines stay 1:1 (owner, 2026-12-09:
# the '...' pauses out and the speed evened, after the full render was done and checked).
RD = json.load(open(os.path.join(HERE, 'read.json'))) if os.path.exists(os.path.join(HERE, 'read.json')) else None
if RD:
    _ws = np.array([0.0] + [v for ab in VO for v in ab] + [TOTAL]); _wd = np.array([0.0] + [v for ab in RD['voice'] for v in ab] + [RD['voice'][-1][1] + 1.6])
    assert np.all(np.diff(_wd) > 0) and np.allclose(np.diff(_wd)[0::2], np.diff(_ws)[0::2]), 'read.json: gaps must match times.json'
    def story_t(tf): return float(np.interp(tf, _wd, _ws))
    TOTAL_FILM = float(_wd[-1])
else:
    def story_t(tf): return tf
    TOTAL_FILM = TOTAL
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

# ================================================================ photo materials without UVs: the Poly Haven sets box-projected on object space
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'props')); sys.path.insert(0, '/home/claude/claudes-choice/studio/props')
import props_bpy as P
P.set_scene_dir(HERE)
import glob as _glob
def _tex_file(pid, pats):
    d = P._dir(pid)
    for pt in pats:
        f = sorted(_glob.glob(os.path.join(d, '**', pt), recursive=True))
        if f: return f[0]
    return None
def pbr(pid, scale=1.0, name=None, tint=None, tint_k=1.0, rough_add=0.0, bump=1.0, coord='Object', blend=0.25):
    """a photo PBR set on any mesh: box projection on object (or generated) coords; tint multiplies the colour (tint_k: how much)"""
    m = bpy.data.materials.new(name or pid); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs[coord], mp.inputs['Vector'])
    def tex(pats, nc):
        f = _tex_file(pid, pats)
        if not f: return None
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
        n.projection = 'BOX'; n.projection_blend = blend; nt.links.new(mp.outputs[0], n.inputs['Vector']); return n
    c = tex(['*_diff_*.*', '*_Color.*'], False)
    col = c.outputs['Color'] if c else None
    if tint is not None and col is not None:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = tint_k
        nt.links.new(col, mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1); col = mx.outputs['Result']
    if col is not None: nt.links.new(col, b.inputs['Base Color'])
    r = tex(['*_rough_*.*', '*_Roughness.*'], True)
    if r:
        if rough_add:
            ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = True; nt.links.new(r.outputs['Color'], ad.inputs[0]); ad.inputs[1].default_value = rough_add
            nt.links.new(ad.outputs[0], b.inputs['Roughness'])
        else: nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    nm = tex(['*_nor_gl_*.*', '*_NormalGL.*'], True)
    if nm and bump > 0:
        nn = nt.nodes.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump; nt.links.new(nm.outputs['Color'], nn.inputs['Color']); nt.links.new(nn.outputs['Normal'], b.inputs['Normal'])
    m['col_out'] = 1
    return m
def base_col_socket(m):
    """what feeds Base Color now (to mix more on top)"""
    b = m.node_tree.nodes['Principled BSDF']; lk = next((l for l in m.node_tree.links if l.to_socket == b.inputs['Base Color']), None)
    return lk.from_socket if lk else None
# ================================================================ Stockholm harbour, 1628: sky, sun, the water (glossy from above, clear from below),
# the stone quay under the palace (Tre Kronor), a row of gabled town houses, the far shore, and under the water: the mud 32 m down.
# Harbour axes: +X downstream along the quay (the way she sails), +Y inland (quay at y = 20, town behind), -Y out across the water.
SKY_ENV = P.hdri('ph:kloofendal_48d_partly_cloudy_puresky', strength=1.0, rot_deg=-35)
WNT = S.world.node_tree; WBG = next(n for n in WNT.nodes if n.type == 'BACKGROUND')
SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(SUN)
SUN.data.energy = 3.2; SUN.data.angle = R(1.2); SUN.data.color = (1.0, 0.93, 0.82); SUN.rotation_euler = (R(56), 0, R(-120))   # low from the south-west, late afternoon
def sky_set(k_day=1.0, under=0.0):
    WBG.inputs['Strength'].default_value = lerp(1.0, 0.7, under) * k_day; SUN.data.energy = lerp(3.2, 2.6, under) * k_day

QUAY_Y = 20.0; QUAY_Z = 1.6; SEA_Z = -32.0
SINK = V3(250.0, -120.0, 0.0)                     # where she goes down (about 1,300 m out in life; the harbour here is folded short)
# ---------------------------------------------------------------- the water: one big plane, small wind ripples as bump
def water_mat(name, clear):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.012, 0.032, 0.036, 1); b.inputs['Roughness'].default_value = 0.07; b.inputs['IOR'].default_value = 1.333
    b.inputs['Specular IOR Level'].default_value = 0.5
    if clear: b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Base Color'].default_value = (0.75, 0.9, 0.88, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.35; n1.inputs['Detail'].default_value = 8
    n1.noise_dimensions = '4D'; n1.inputs['Roughness'].default_value = 0.62; nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
    m['wt'] = 1
    W_TIME.append(n1.inputs['W'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.22; bp.inputs['Distance'].default_value = 0.35
    nt.links.new(n1.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    WATER_BUMP.append(bp.inputs['Strength'])
    return m
W_TIME = []; WATER_BUMP = []
M_WATER = water_mat('water', False); M_WATER_UNDER = water_mat('water_under', True)
WATER = mesh('water', [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], M_WATER, smooth_=False)
WATER.data.materials.append(M_WATER_UNDER)
def water_set(t, under):
    for s_ in W_TIME: s_.default_value = t * 0.18
    WATER.data.polygons[0].material_index = 1 if under else 0
    WATER.visible_shadow = not under
# ---------------------------------------------------------------- under the water: green dark murk, the mud floor
M_MUD = pbr('ph:brown_mud', 0.16, 'mud', tint=(0.55, 0.58, 0.5))
SEABED = mesh('seabed', [(-600, -700, SEA_Z), (900, -700, SEA_Z), (900, 300, SEA_Z), (-600, 300, SEA_Z)], [(0, 1, 2, 3)], M_MUD, smooth_=False)
_sb = SEABED.modifiers.new('sub', 'SUBSURF'); _sb.subdivision_type = 'SIMPLE'; _sb.levels = _sb.render_levels = 6
_dt = bpy.data.textures.new('mudlumps', 'CLOUDS'); _dt.noise_scale = 9.0
_dm = SEABED.modifiers.new('lumps', 'DISPLACE'); _dm.texture = _dt; _dm.strength = 1.6; _dm.mid_level = 0.5; _dm.texture_coords = 'GLOBAL'
M_MURK = bpy.data.materials.new('murk'); M_MURK.use_nodes = True; _nt = M_MURK.node_tree; _nt.nodes.remove(_nt.nodes['Principled BSDF'])
_sc = _nt.nodes.new('ShaderNodeVolumeScatter'); _sc.inputs['Color'].default_value = (0.42, 0.72, 0.64, 1); _sc.inputs['Density'].default_value = 0.022; _sc.inputs['Anisotropy'].default_value = 0.6
_ab = _nt.nodes.new('ShaderNodeVolumeAbsorption'); _ab.inputs['Color'].default_value = (0.32, 0.62, 0.52, 1); _ab.inputs['Density'].default_value = 0.03
_ad = _nt.nodes.new('ShaderNodeAddShader'); _nt.links.new(_sc.outputs[0], _ad.inputs[0]); _nt.links.new(_ab.outputs[0], _ad.inputs[1])
_nt.links.new(_ad.outputs[0], _nt.nodes['Material Output'].inputs['Volume'])
MURK_D = (_sc.inputs['Density'], _ab.inputs['Density'])
MURK = box('murk', (420, 420, abs(SEA_Z) + 1.5), (SINK.x, SINK.y, SEA_Z / 2 - 0.8), M_MURK)
MURK.hide_render = True
def murk_set(k_dark, clear=1.0):
    MURK_D[0].default_value = lerp(0.022, 0.034, k_dark) * clear; MURK_D[1].default_value = lerp(0.03, 0.055, k_dark) * clear
# ---------------------------------------------------------------- the quay: cut stone blocks, wooden posts, a plank gangway
M_STONE = pbr('ph:large_sandstone_blocks', 0.22, 'quaystone', tint=(0.62, 0.6, 0.56))
QUAY = box('quay', (420, 10, 6.0), (20, QUAY_Y + 5, QUAY_Z - 3.0), M_STONE, bv=0.15)
M_POST = pbr('ph:rough_wood', 0.9, 'post', tint=(0.42, 0.33, 0.25))
for i_ in range(26):
    px = -140 + i_ * 13.0
    o_ = prim('cylinder', f'post{i_}', M_POST, loc=(px, QUAY_Y + 0.6, QUAY_Z + 0.5), vertices=10, radius=0.22, depth=1.0)
M_PAVE = pbr('ph:PavingStones054', 0.35, 'pave', tint=(0.7, 0.68, 0.64))
PAVE = mesh('pave', [(-190, QUAY_Y + 0.02, QUAY_Z + 0.01), (230, QUAY_Y + 0.02, QUAY_Z + 0.01), (230, 150, QUAY_Z + 0.01), (-190, 150, QUAY_Z + 0.01)], [(0, 1, 2, 3)], M_PAVE, smooth_=False)
# ---------------------------------------------------------------- the town: gabled plaster houses (one mesh), the palace with its tower, the great church
M_ROOF = noisy(mat('roof', (0.11, 0.06, 0.045), 0.75), 6.0, 0.3, 0.1)
def plaster(name, col):
    m = noisy(mat(name, col, 0.9), 2.0, 0.18, 0.05); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    # windows: a grid of dark panes in object space (rows every 3.2 m, a pane every 2.6 m along the front)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
    u = math_(nt, 'ADD', sx.outputs['X'], sx.outputs['Y'])
    wu = math_(nt, 'LESS_THAN', math_(nt, 'FLOORED_MODULO', u, 2.6), 0.95); wv = math_(nt, 'LESS_THAN', math_(nt, 'FLOORED_MODULO', math_(nt, 'ADD', sx.outputs['Z'], 0.9), 3.2), 1.45)
    hi = math_(nt, 'GREATER_THAN', sx.outputs['Z'], 1.2)
    win = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', wu, wv), hi)
    src = base_col_socket(m); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(win, mx.inputs['Factor'])
    nt.links.new(src, mx.inputs['A']); mx.inputs['B'].default_value = (0.02, 0.025, 0.03, 1); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMix'); rr.data_type = 'FLOAT'; nt.links.new(win, rr.inputs['Factor']); rr.inputs['A'].default_value = 0.9; rr.inputs['B'].default_value = 0.15
    nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    return m
WALLS = [plaster('ochre', (0.62, 0.42, 0.2)), plaster('rust', (0.5, 0.2, 0.12)), plaster('cream', (0.74, 0.68, 0.55)), plaster('pale', (0.7, 0.58, 0.32)), plaster('grey', (0.55, 0.53, 0.5))]
def town(name, lots, seed=3):
    """lots: [(x, y, w, d, h, wall_i, facing_y)] -> one mesh of gabled houses (gable end toward the water)"""
    bm = bmesh.new(); rnd = random.Random(seed); mi = []
    for (x, y, w, d, h, wi, _) in lots:
        r_ = min(w * 0.55, 6.0)
        vs = [bm.verts.new(v) for v in ((x - w / 2, y - d / 2, 0), (x + w / 2, y - d / 2, 0), (x + w / 2, y + d / 2, 0), (x - w / 2, y + d / 2, 0),
                                         (x - w / 2, y - d / 2, h), (x + w / 2, y - d / 2, h), (x + w / 2, y + d / 2, h), (x - w / 2, y + d / 2, h),
                                         (x, y - d / 2, h + r_), (x, y + d / 2, h + r_))]
        A, B_, C_, D, E, F, G, H, R1, R2 = vs
        for f_, m_ in (((A, B_, F, E), wi), ((B_, C_, G, F), wi), ((C_, D, H, G), wi), ((D, A, E, H), wi), ((E, F, R1), wi), ((G, H, R2), wi),
                       ((F, G, R2, R1), 5), ((H, E, R1, R2), 5)):
            fc = bm.faces.new(f_); fc.material_index = m_
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m_ in WALLS: me.materials.append(m_)
    me.materials.append(M_ROOF)
    return obj(name, me)
_rnd = random.Random(7); _lots = []
for row, (y0, hmin, hmax) in enumerate(((QUAY_Y + 14, 9, 15), (QUAY_Y + 30, 10, 17), (QUAY_Y + 48, 11, 19), (QUAY_Y + 70, 12, 21))):
    x = -260.0
    while x < 330:
        w = _rnd.uniform(6.5, 11.0)
        if not (row < 2 and 30 < x < 130):                # the palace stands here
            _lots.append((x + w / 2, y0 + _rnd.uniform(-1.5, 1.5), w - 0.3, _rnd.uniform(9, 13), _rnd.uniform(hmin, hmax), _rnd.randrange(5), 1))
        x += w
TOWN = town('town', _lots)
# Tre Kronor: a long stone block, a tall square tower, a spire, three gold crowns on top
M_PAL = pbr('ph:plaster_stone_wall_01', 0.12, 'palace', tint=(0.86, 0.82, 0.74))
PALACE = box('palace', (96, 36, 24), (80, QUAY_Y + 30, 12), M_PAL, bv=0.2)
PAL_ROOF = mesh('palace_roof', [(32, QUAY_Y + 12, 24), (128, QUAY_Y + 12, 24), (128, QUAY_Y + 48, 24), (32, QUAY_Y + 48, 24), (32, QUAY_Y + 30, 32), (128, QUAY_Y + 30, 32)],
                [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], M_ROOF, smooth_=False)
TOWER = box('tower', (13, 13, 50), (80, QUAY_Y + 18, 25), M_PAL, bv=0.15)
SPIRE = prim('cone', 'spire', mat('copper', (0.16, 0.32, 0.26), 0.55, 0.4), loc=(80, QUAY_Y + 18, 61), vertices=8, radius1=7.4, radius2=0.4, depth=22)
M_GOLD = mat('gold', (0.95, 0.7, 0.28), 0.28, 1.0)
for k_, zz in enumerate((73.5, 76.0, 78.5)):
    prim('cylinder', f'crown{k_}', M_GOLD, loc=(80, QUAY_Y + 18, zz), vertices=16, radius=0.95 - 0.12 * k_, depth=0.45)
for o_ in (PALACE, TOWER): o_.data.materials[0] = M_PAL
CHURCH = box('church', (16, 40, 22), (-40, QUAY_Y + 60, 11), WALLS[0])
CH_T = box('church_tower', (9, 9, 44), (-40, QUAY_Y + 38, 22), WALLS[0])
CH_S = prim('cone', 'church_spire', SPIRE.data.materials[0], loc=(-40, QUAY_Y + 38, 52), vertices=8, radius1=5.0, radius2=0.2, depth=16)
# the far shore: Södermalm's cliffs and low houses across the water
_fs = []
for i_ in range(80):
    x_ = -1500 + i_ * 40; _fs.append((x_, -700 + 40 * math.sin(i_ * 0.37), 0))
FAR_M = noisy(mat('farshore', (0.18, 0.2, 0.12), 0.95), 0.02, 0.35, 0.05)
_fv = [];  _ff = []
for i_, (x_, y_, _) in enumerate(_fs):
    hh = 28 + 18 * math.sin(i_ * 0.21) + 8 * math.sin(i_ * 0.9)
    _fv += [(x_, y_ + 30, -1), (x_, y_, hh), (x_, y_ - 160, hh + 10)]
for i_ in range(len(_fs) - 1):
    a_ = i_ * 3; b_ = a_ + 3; _ff += [(a_, b_, b_ + 1, a_ + 1), (a_ + 1, b_ + 1, b_ + 2, a_ + 2)]
FAR = mesh('farshore', _fv, _ff, FAR_M)
_flots = []
_rnd2 = random.Random(11)
for i_ in range(140):
    x_ = -900 + i_ * 13 + _rnd2.uniform(-3, 3); k_ = (x_ + 1500) / 40.0; i0 = int(clamp(k_, 0, len(_fs) - 2)); fr = k_ - i0
    y_ = lerp(_fs[i0][1], _fs[i0 + 1][1], fr) - 12; hh = 28 + 18 * math.sin(i0 * 0.21) + 8 * math.sin(i0 * 0.9)
    _flots.append((x_, y_, _rnd2.uniform(6, 10), 8, _rnd2.uniform(7, 11), _rnd2.randrange(5), -1))
FARTOWN = town('fartown', _flots, 5)
for v_ in FARTOWN.data.vertices:
    x_ = v_.co.x; k_ = (x_ + 1500) / 40.0; i0 = int(clamp(k_, 0, len(_fs) - 2)); v_.co.z += 26 + 18 * math.sin(i0 * 0.21) + 8 * math.sin(i0 * 0.9)
SHORE_OBJS = [QUAY, PAVE, TOWN, PALACE, PAL_ROOF, TOWER, SPIRE, CHURCH, CH_T, CH_S, FAR, FARTOWN] + [o for o in S.objects if o.name.startswith(('post', 'crown'))]
# a soft light from above the wreck so the bottom isn't lost in the dark (the sun through 30 m of water, roughly)
UWFILL = bpy.data.objects.new('uwfill', bpy.data.lights.new('uwfill', 'AREA')); S.collection.objects.link(UWFILL)
UWFILL.data.shape = 'DISK'; UWFILL.data.size = 70.0; UWFILL.data.energy = 220000.0; UWFILL.data.color = (0.6, 0.85, 0.8); UWFILL.hide_render = True
UWFILL.location = (SINK.x, SINK.y, -3.0)
# ================================================================ Vasa: a lofted hull (tall, tumbling home, narrow below the water), two rows of gunports a side
# with red lids and bronze guns (48 on the two gun decks), stepped decks, three masts and a bowsprit, the four sails she set that day, shrouds
# and stays, the gilded stern and the lion at the bow. Ship space: +X bow, +Y port side, z = 0 the waterline. Everything hangs off SHIP.
SHIP = empty('SHIP')
HL = 24.0; BH = 5.85                                   # half length of the hull body (48 m), half beam (11.7 m)
def _u(x): return clamp((x + HL) / (2 * HL), 0.0, 1.0)
def plan(u):
    p = 0.74 + 0.26 * smooth(0.0, 0.3, u)
    if u > 0.55: p *= max(0.0, math.cos(min(1.0, (u - 0.55) / 0.45) * math.pi / 2)) ** 0.75
    return p
def keel_z(u): return -4.8 + 2.4 * smooth(0.78, 1.0, u) ** 1.4 + 0.5 * smooth(0.12, 0.0, u)
def top_z(u): return 7.0 + 7.0 * (1 - smooth(0.0, 0.32, u)) + 2.4 * smooth(0.8, 1.0, u) ** 1.5
def half_w(x, z):
    u = _u(x); p = plan(u); k = keel_z(u)
    if z >= 0: return max(0.14, BH * p * (1 - 0.022 * z))
    zz = clamp(z / k, 0, 1)
    e = lerp(1.05, 2.3, smooth(0.0, 0.32, u)) if u < 0.5 else lerp(2.3, 1.3, smooth(0.6, 1.0, u))     # the run aft and the entry forward are V-shaped
    run = lerp(0.62, 1.0, smooth(0.0, 0.28, u))                                                      # and the stern pinches in under the transom
    return max(0.14, BH * p * lerp(1.0, run, zz ** 0.6) * max(0.0, 1 - zz ** e) ** 0.55)
def hull_pt(x, z, side):
    return V3(x, side * half_w(x, z), z)
def hull_normal(x, z, side):
    e = 0.05; p0 = hull_pt(x, z, side); dx = hull_pt(x + e, z, side) - hull_pt(x - e, z, side); dz = hull_pt(x, z + e, side) - hull_pt(x, z - e, side)
    n = dx.cross(dz).normalized()
    return n if n.y * side > 0 else -n
# ---------------------------------------------------------------- hull skin
NX, NZ = 72, 26
_vs = []; _fs = []
for i in range(NX + 1):
    x = -HL + 2 * HL * i / NX; u = _u(x); k = keel_z(u); tp = top_z(u)
    ring = []
    for j in range(NZ + 1):
        z = tp - (tp - k) * (j / NZ) ** 1.15
        ring.append((x, half_w(x, z), z))
    ring += [(x, -y, z) for (x, y, z) in reversed(ring)]
    _vs += ring
RN = 2 * (NZ + 1)
for i in range(NX):
    for j in range(RN - 1): _fs.append((i * RN + j, i * RN + j + 1, (i + 1) * RN + j + 1, (i + 1) * RN + j))
_fs.append(tuple(range(RN)))                                     # the flat stern (transom)
_fs.append(tuple(NX * RN + j for j in range(RN))[::-1])          # the stem closes
M_HULL = pbr('ph:dark_wooden_planks', 0.42, 'hull', tint=(1.15, 0.92, 0.7), rough_add=0.1)
_nt = M_HULL.node_tree; _b = _nt.nodes['Principled BSDF']
# above the main wale the sides were painted red; a gilded band along the wale
_tc = _nt.nodes.new('ShaderNodeTexCoord'); _sx = _nt.nodes.new('ShaderNodeSeparateXYZ'); _nt.links.new(_tc.outputs['Object'], _sx.inputs[0])
_red = math_(_nt, 'GREATER_THAN', _sx.outputs['Z'], 4.9); _band = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _sx.outputs['Z'], 2.55), math_(_nt, 'LESS_THAN', _sx.outputs['Z'], 2.85))
_wood = base_col_socket(M_HULL)
_m1 = _nt.nodes.new('ShaderNodeMix'); _m1.data_type = 'RGBA'; _m1.blend_type = 'MULTIPLY'; _nt.links.new(_red, _m1.inputs['Factor']); _nt.links.new(_wood, _m1.inputs['A']); _m1.inputs['B'].default_value = (1.5, 0.42, 0.3, 1)
_m2 = _nt.nodes.new('ShaderNodeMix'); _m2.data_type = 'RGBA'; _nt.links.new(_band, _m2.inputs['Factor']); _nt.links.new(_m1.outputs['Result'], _m2.inputs['A']); _m2.inputs['B'].default_value = (0.75, 0.52, 0.18, 1)
_nt.links.new(_m2.outputs['Result'], _b.inputs['Base Color'])
# x-ray: the skin thins to a ghost so the gun decks show (object property xr 0..1); a hint of it stays at the edges
def xray(m, keep=0.12):
    nt = m.node_tree; out = nt.nodes['Material Output']; b = nt.nodes['Principled BSDF']
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    tc = nt.nodes.new('ShaderNodeTexCoord'); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sz.inputs[0])
    above = math_(nt, 'GREATER_THAN', sz.outputs['Z'], 0.15)          # only the upper works go ghostly: the narrow bottom stays solid
    f = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', objattr(nt, 'xr'), above), math_(nt, 'SUBTRACT', 1.0 - keep, math_(nt, 'MULTIPLY', lw.outputs['Facing'], 0.25)))
    nt.links.new(f, mx.inputs['Fac']); nt.links.new(b.outputs['BSDF'], mx.inputs[1]); nt.links.new(tr.outputs['BSDF'], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m
xray(M_HULL)
HULL = mesh('hull', _vs, _fs, M_HULL, SHIP)
_sd = HULL.modifiers.new('thick', 'SOLIDIFY'); _sd.thickness = 0.18; _sd.offset = -1
XR_OBJS = [HULL]
# ---------------------------------------------------------------- decks: lower and upper gun decks (seen in x-ray), the weather decks stepped up aft
M_DECK = pbr('ph:old_wood_floor', 0.3, 'deck', tint=(0.82, 0.72, 0.6))
def deck(name, z, x0, x1, inset=0.25, m=M_DECK):
    vs = []; fs = []; n = max(2, int((x1 - x0) / 1.2))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; w = half_w(x, z) - inset
        vs += [(x, -w, z), (x, w, z)]
    for i in range(n): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    o = mesh(name, vs, fs, m, SHIP, smooth_=False); sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.2; return o
GUNDECK_LO = deck('deck_lo', 0.55, -20.0, 20.5); GUNDECK_HI = deck('deck_hi', 3.05, -21.0, 21.0)
DECK_MAIN = deck('deck_main', 5.9, -9.0, 22.4); DECK_QTR = deck('deck_qtr', 8.6, -17.5, -8.8); DECK_POOP = deck('deck_poop', 11.4, -23.6, -17.3)
INTERIOR = [GUNDECK_LO, GUNDECK_HI]
# ---------------------------------------------------------------- gunports, lids, guns. 12 a side on each gun deck (48 heavy guns)
M_PORT = mat('porthole', (0.012, 0.01, 0.008), 0.9)
M_LID = noisy(mat('lid', (0.48, 0.05, 0.035), 0.6), 4.0, 0.2, 0.05)
M_BRONZE = mat('bronze', (0.62, 0.42, 0.2), 0.32, 1.0)
_bn = M_BRONZE.node_tree; _bb = _bn.nodes['Principled BSDF']; _bb.inputs['Emission Color'].default_value = (1.0, 0.45, 0.12, 1)
_bn.links.new(math_(_bn, 'MULTIPLY', objattr(_bn, 'glow'), 2.6), _bb.inputs['Emission Strength'])
M_CARR = pbr('ph:rough_wood', 0.8, 'carriage', tint=(0.5, 0.36, 0.25))
def _frame_at(x, z, side):
    p = hull_pt(x, z, side); n = hull_normal(x, z, side); up = V3(0, 0, 1); ax = up.cross(n).normalized(); up2 = n.cross(ax).normalized()
    M = Matrix((ax, n, up2)).transposed().to_4x4(); M.translation = p; return M       # local x along the hull, y out, z up the side
_barrel_prof = [(0.0, 0.0), (0.2, 0.0), (0.24, 0.12), (0.22, 0.4), (0.19, 1.6), (0.15, 2.7), (0.17, 2.85), (0.17, 3.0), (0.12, 3.0), (0.12, 2.9), (0.0, 2.9)]
BARREL_ME = lathe('barrel_src', _barrel_prof, 20, M_BRONZE).data; bpy.data.objects.remove(bpy.data.objects['barrel_src'])
PORTS = []                                             # dicts: side, row, x, lid object, gun, matrix
for row, (zc, xs) in enumerate(((1.35, np.linspace(-15.5, 17.0, 12)), (3.85, np.linspace(-14.2, 18.3, 12)))):
    for side in (-1, 1):
        for x in xs:
            Mf = _frame_at(float(x), zc, side)
            hole = box(f'port{row}{side}{x:.0f}', (0.62, 0.5, 0.62), (0, 0, 0), M_PORT, parent=SHIP); hole.matrix_parent_inverse = Matrix()
            hole.matrix_basis = Mf @ Matrix.Translation((0, -0.2, 0))
            hinge = empty(f'hinge{row}{side}{x:.0f}', SHIP); hinge.matrix_basis = Mf @ Matrix.Translation((0, 0.08, 0.33))
            lid = box(f'lid{row}{side}{x:.0f}', (0.7, 0.08, 0.7), (0, 0, -0.35), M_LID, parent=hinge)
            gun = bpy.data.objects.new(f'gun{row}{side}{x:.0f}', BARREL_ME); S.collection.objects.link(gun); gun.parent = SHIP
            gun.matrix_basis = Mf @ Matrix.Translation((0, 0.55, -0.12)) @ Matrix.Rotation(R(90), 4, 'X')     # muzzle out along +y (the hull normal)
            gun['glow'] = 0.0
            carr = box(f'carr{row}{side}{x:.0f}', (0.75, 1.5, 0.55), (0, 0, 0), M_CARR, parent=SHIP); carr.matrix_basis = Mf @ Matrix.Translation((0, -1.6, -0.62))
            PORTS.append(dict(side=side, row=row, x=float(x), z=zc, hinge=hinge, lid=lid, gun=gun, carr=carr, hole=hole, M=Mf))
GUNS = [p['gun'] for p in PORTS]; CARRS = [p['carr'] for p in PORTS]
def lids_open(k_lo, k_hi=None):
    k_hi = k_lo if k_hi is None else k_hi
    for p in PORTS:
        k = k_lo if p['row'] == 0 else k_hi
        p['hinge'].matrix_basis = p['M'] @ Matrix.Translation((0, 0.08, 0.33)) @ Matrix.Rotation(R(100) * k, 4, 'X')
lids_open(0.0)
# ---------------------------------------------------------------- the gilded stern, galleries, lanterns; the beakhead and the leaping lion
M_CARVE = pbr('ph:carved_wooden_plate', 1.6, 'carving', tint=(1.25, 0.88, 0.42), coord='Object')
_cb = M_CARVE.node_tree.nodes['Principled BSDF']; _cb.inputs['Metallic'].default_value = 0.65
_sv = []; _sf = []
for j in range(12):
    z = 3.0 + 11.2 * j / 11; w = half_w(-HL, z) - 0.05
    _sv += [(-HL - 0.12, -w, z), (-HL - 0.12, w, z)]
for j in range(11): _sf.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
STERN = mesh('stern', _sv, _sf, M_CARVE, SHIP, smooth_=False)
for k_, zz in enumerate((7.2, 10.2)):
    box(f'gallery{k_}', (1.4, 2 * half_w(-HL, zz) - 1.2, 0.35), (-HL - 0.75, 0, zz - 1.0), M_CARVE, parent=SHIP)
    for j_ in range(5):
        box(f'swin{k_}{j_}', (0.12, 0.8, 1.2), (-HL - 0.15, -2.6 + j_ * 1.3, zz), M_PORT, parent=SHIP)
# the king's arms in a gilded oval, a crown over them, carved figures down both edges of the stern, round turrets at the corners
M_RED = noisy(mat('stern_red', (0.42, 0.04, 0.03), 0.5), 3.0, 0.2, 0.05)
ARMS = prim('cylinder', 'arms', M_CARVE, SHIP, loc=(-HL - 0.3, 0, 8.6), rot=(0, R(90), 0), scale=(1.0, 0.7, 1.0), vertices=32, radius=2.0, depth=0.3)
prim('cylinder', 'arms_in', M_RED, SHIP, loc=(-HL - 0.47, 0, 8.6), rot=(0, R(90), 0), scale=(1.0, 0.7, 1.0), vertices=32, radius=1.45, depth=0.1)
for k_, zz in enumerate((8.0, 9.2)):
    prim('cylinder', f'arms_bar{k_}', M_CARVE, SHIP, loc=(-HL - 0.55, 0, zz), rot=(0, R(90), 0), scale=(0.25, 2.2, 1.0), vertices=12, radius=0.6, depth=0.1)
prim('cylinder', 'crown_band', M_CARVE, SHIP, loc=(-HL - 0.4, 0, 11.3), vertices=20, radius=0.9, depth=0.5)
for k_ in range(5):
    a_ = -0.7 + 0.35 * k_; prim('cone', f'crown_pt{k_}', M_CARVE, SHIP, loc=(-HL - 0.4, a_, 11.85), vertices=8, radius1=0.16, radius2=0.0, depth=0.6)
for side in (-1, 1):
    for k_ in range(6):
        zz = 3.6 + 1.7 * k_; w = half_w(-HL, zz)
        prim('uv_sphere', f'figure{side}{k_}', M_CARVE, SHIP, loc=(-HL - 0.35, side * (w - 0.45), zz), scale=(0.35, 0.32, 0.8), segments=12, ring_count=8, radius=1.0)
        prim('uv_sphere', f'fighead{side}{k_}', M_CARVE, SHIP, loc=(-HL - 0.4, side * (w - 0.45), zz + 0.95), segments=10, ring_count=6, radius=0.24)
    prim('cylinder', f'turret{side}', M_CARVE, SHIP, loc=(-HL + 1.2, side * (half_w(-HL + 1.2, 9.0) + 0.5), 9.0), vertices=16, radius=0.9, depth=6.0)
    prim('cone', f'turret_cap{side}', M_CARVE, SHIP, loc=(-HL + 1.2, side * (half_w(-HL + 1.2, 9.0) + 0.5), 12.6), vertices=16, radius1=1.0, radius2=0.1, depth=1.2)
M_LANT = mat('lantern', (0.95, 0.72, 0.3), 0.3, 1.0)
RUDDER = box('rudder', (0.9, 0.42, 9.6), (-HL - 0.55, 0, -0.4), M_HULL, parent=SHIP)
for s_ in (-1, 1):
    prim('uv_sphere', f'lantern{s_}', M_LANT, SHIP, loc=(-HL - 0.6, s_ * 2.8, 15.2), segments=12, ring_count=8, radius=0.55)
BEAK = mesh('beak', [(22.0, -1.2, 3.2), (22.0, 1.2, 3.2), (31.0, 0, 4.6), (22.0, -1.0, 6.4), (22.0, 1.0, 6.4), (31.0, 0, 6.0)],
            [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], M_HULL, SHIP, smooth_=False)
LION = []
for k_, (cx, cz, rx, rz) in enumerate(((31.8, 6.3, 1.6, 0.7), (33.2, 7.0, 0.75, 0.7), (30.4, 5.7, 0.9, 0.45))):
    LION.append(prim('uv_sphere', f'lion{k_}', M_CARVE, SHIP, loc=(cx, 0, cz), scale=(rx, 0.55, rz), segments=16, ring_count=10, radius=1.0))
# ---------------------------------------------------------------- masts, tops, yards, bowsprit
M_SPAR = pbr('ph:rough_wood', 0.6, 'spar', tint=(0.55, 0.42, 0.3))
def spar(name, p0, p1, r0, r1, parent=SHIP):
    return tube(name, [p0, p1], lambda s: lerp(r0, r1, s), M_SPAR, parent, seg=12)
MASTS = {}
for nm, mx_, h1_, h2_, top_ in (('fore', 13.5, 31.0, 41.0, 19.0), ('main', 1.0, 36.0, 49.0, 22.0), ('mizzen', -13.5, 24.0, 31.0, 16.0)):
    spar(nm + '_lower', (mx_, 0, 0.5), (mx_, 0, h1_), 0.55 if nm != 'mizzen' else 0.38, 0.38 if nm != 'mizzen' else 0.26)
    spar(nm + '_top', (mx_, 0, top_ - 1.0), (mx_, 0, h2_), 0.3 if nm != 'mizzen' else 0.2, 0.12)
    disk = prim('cylinder', nm + '_platform', M_SPAR, SHIP, loc=(mx_ - 0.4, 0, top_), vertices=20, radius=2.1 if nm != 'mizzen' else 1.5, depth=0.35)
    MASTS[nm] = dict(x=mx_, top=top_, h2=h2_)
spar('bowsprit', (22.0, 0, 5.8), (41.0, 0, 13.5), 0.45, 0.2)
YARDS = {}
def yard(name, cx, z, half, r=0.32):
    YARDS[name] = dict(x=cx, z=z, half=half); return spar('yard_' + name, (cx + 0.6, -half, z), (cx + 0.6, half, z), r, r * 0.8)
yard('fore_course', 13.5, 17.5, 10.0); yard('fore_top', 13.5, 29.0, 6.8, 0.24)
yard('main_course', 1.0, 20.5, 12.0); yard('main_top', 1.0, 33.5, 8.0, 0.26)
LATEEN = spar('yard_mizzen', (-7.0, 0, 9.5), (-21.5, 0, 26.0), 0.26, 0.16)
# ---------------------------------------------------------------- sails: a cloth grid under each yard, set (0 = furled up on the yard) and bulging with the wind
M_SAIL = pbr('ph:hessian_230', 0.35, 'sail', tint=(1.45, 1.38, 1.22), rough_add=0.2, bump=0.6)
_sl = M_SAIL.node_tree.nodes['Principled BSDF']; _sl.inputs['Subsurface Weight'].default_value = 0.0
_sl.inputs['Transmission Weight'].default_value = 0.0
SAILS = {}
def make_sail(name, kind, **kw):
    nu, nv = 12, 10; vs = [(0, 0, 0)] * ((nu + 1) * (nv + 1)); fs = []
    for i in range(nv):
        for j in range(nu): fs.append((i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j))
    o = mesh('sail_' + name, vs, fs, M_SAIL, SHIP); sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.03; subsurf(o, 1)
    SAILS[name] = dict(o=o, kind=kind, nu=nu, nv=nv, **kw); return o
make_sail('fore_course', 'square', yard='fore_course', drop=11.5, foot=1.08)
make_sail('fore_top', 'square', yard='fore_top', drop=10.0, foot=1.35)
make_sail('main_top', 'square', yard='main_top', drop=11.5, foot=1.35)
make_sail('mizzen', 'lateen', a=V3(-7.4, 0, 10.0), b=V3(-21.0, 0, 25.4), foot=V3(-16.5, 0, 9.0))
def sails_set(k_set, bulge, heel_wind=0.0, t=0.0):
    """k_set 0..1 lets the sail fall from the yard; bulge is how full the wind pushes it (toward +x)"""
    for nm, s_ in SAILS.items():
        o = s_['o']; nu, nv = s_['nu'], s_['nv']; vs = o.data.vertices
        if s_['kind'] == 'square':
            y_ = YARDS[s_['yard']]; drop = s_['drop'] * lerp(0.05, 1.0, k_set); hw0 = y_['half'] * 0.92; hw1 = min(y_['half'] * s_['foot'], y_['half'] + 1.5)
            for i in range(nv + 1):
                v = i / nv
                for j in range(nu + 1):
                    u = j / nu; w = lerp(hw0, hw1, v); yy = lerp(-w, w, u); zz = y_['z'] - 0.35 - drop * v
                    bx = bulge * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 1.15)) * (0.4 + 0.6 * k_set) + 0.12 * k_set * math.sin(t * 2.1 + u * 3 + v * 2) * bulge
                    vs[i * (nu + 1) + j].co = (y_['x'] + 0.95 + bx * 2.4, yy, zz)
        else:
            A_, B2, F_ = s_['a'], s_['b'], s_['foot']; kk = lerp(0.05, 1.0, k_set)
            for i in range(nv + 1):
                v = i / nv
                for j in range(nu + 1):
                    u = j / nu; top = A_.lerp(B2, u); bot = A_.lerp(F_, u) if u < 1e-6 else A_.lerp(F_, 1).lerp(top, 1 - u)
                    p = top.lerp(A_.lerp(F_, u), v * kk)
                    p = p + V3(0, bulge * 1.6 * math.sin(math.pi * u) * math.sin(math.pi * v) * kk, 0)
                    vs[i * (nu + 1) + j].co = p
        o.data.update()
sails_set(0.0, 0.0)
# ---------------------------------------------------------------- shrouds and stays (tarred rope)
M_ROPE = mat('rope', (0.045, 0.035, 0.025), 0.8)
ROPES = []
for nm, m_ in MASTS.items():
    for side in (-1, 1):
        for k_ in range(5):
            x0 = m_['x'] - 1.6 + k_ * 1.0; z0 = top_z(_u(x0)) - 0.4; y0 = side * (half_w(x0, z0) + 0.45)
            ROPES.append(tube(f'shroud_{nm}{side}{k_}', [(x0, y0, z0), (m_['x'] - 0.3, side * 1.6, m_['top'])], 0.035, M_ROPE, SHIP, seg=5, caps=False))
        ROPES.append(tube(f'topshroud_{nm}{side}', [(m_['x'] - 0.4, side * 1.9, m_['top'] + 0.2), (m_['x'], side * 0.35, m_['h2'] - 1.5)], 0.03, M_ROPE, SHIP, seg=5, caps=False))
for a_, b_ in (((1.0, 0, 35.5), (13.5, 0, 6.5)), ((13.5, 0, 30.5), (30.0, 0, 11.0)), ((-13.5, 0, 23.0), (1.0, 0, 9.0)), ((1.0, 0, 47.0), (13.5, 0, 40.0)), ((13.5, 0, 40.0), (39.0, 0, 13.0))):
    ROPES.append(tube('stay', [a_, b_], 0.05, M_ROPE, SHIP, seg=5, caps=False))
# ---------------------------------------------------------------- the ensign at the stern (blue with a yellow cross) and a long pennant on the main
M_FLAG = bpy.data.materials.new('flag'); M_FLAG.use_nodes = True; _fn = M_FLAG.node_tree; _fb = _fn.nodes['Principled BSDF']
_ftc = _fn.nodes.new('ShaderNodeTexCoord'); _fsx = _fn.nodes.new('ShaderNodeSeparateXYZ'); _fn.links.new(_ftc.outputs['UV'], _fsx.inputs[0])
_cu = math_(_fn, 'LESS_THAN', math_(_fn, 'ABSOLUTE', math_(_fn, 'SUBTRACT', _fsx.outputs['X'], 0.36)), 0.07)
_cv = math_(_fn, 'LESS_THAN', math_(_fn, 'ABSOLUTE', math_(_fn, 'SUBTRACT', _fsx.outputs['Y'], 0.5)), 0.1)
_cr = math_(_fn, 'MAXIMUM', _cu, _cv); _fmx = _fn.nodes.new('ShaderNodeMix'); _fmx.data_type = 'RGBA'; _fn.links.new(_cr, _fmx.inputs['Factor'])
_fmx.inputs['A'].default_value = (0.02, 0.14, 0.42, 1); _fmx.inputs['B'].default_value = (0.95, 0.72, 0.05, 1); _fn.links.new(_fmx.outputs['Result'], _fb.inputs['Base Color'])
_fb.inputs['Roughness'].default_value = 0.8
spar('flagstaff', (-HL - 0.3, 0, 13.0), (-HL - 1.6, 0, 21.0), 0.12, 0.08)
def flag_mesh(name, w, h, nu=14, nv=8):
    vs = []; fs = []; uvs = []
    for i in range(nv + 1):
        for j in range(nu + 1): vs.append((0, 0, 0)); uvs.append((j / nu, i / nv))
    for i in range(nv):
        for j in range(nu): fs.append((i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j))
    o = mesh(name, vs, fs, M_FLAG, SHIP); uvl = o.data.uv_layers.new();
    for p_ in o.data.polygons:
        for li in p_.loop_indices: uvl.data[li].uv = uvs[o.data.loops[li].vertex_index]
    o['w'] = w; o['h'] = h; o['nu'] = nu; o['nv'] = nv; sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.02; return o
FLAG = flag_mesh('ensign', 6.0, 3.6)
def flag_set(t, wind=1.0):
    o = FLAG; nu, nv = o['nu'], o['nv']; w, h = o['w'], o['h']; base = V3(-HL - 1.55, 0, 20.6)
    for i in range(nv + 1):
        for j in range(nu + 1):
            u = j / nu; v = i / nv; ph = t * 5.0 - u * 6.0
            o.data.vertices[i * (nu + 1) + j].co = base + V3(-u * w * 0.98, (0.35 * u * math.sin(ph) + 0.12 * math.sin(ph * 1.7 + v * 2)) * wind, -h * (1 - v) + 0.0 * u)
    o.data.update()
flag_set(0.0)
# ---------------------------------------------------------------- odds and ends on deck: hatch gratings, the capstan, the ship's bell frame
for k_, (x_, w_) in enumerate(((7.0, 2.6), (-3.5, 2.2), (16.0, 1.8))):
    box(f'hatch{k_}', (w_, 2.4, 0.4), (x_, 0, 6.15), M_CARR, parent=SHIP)
prim('cylinder', 'capstan', M_CARR, SHIP, loc=(-6.0, 0, 6.6), vertices=16, radius=0.8, depth=1.3)
SHIP_ALL = [o for o in S.objects if o.parent == SHIP or (o.parent and o.parent.parent == SHIP)]
for o in SHIP_ALL: o['xr'] = 0.0
# where the weight sits: a glowing ball that climbs as the guns light up (line 2)
CG = prim('uv_sphere', 'cg', emis('cg', (1.0, 0.15, 0.08), 6.0), SHIP, loc=(0, 0, -1.0), segments=20, ring_count=12, radius=0.7); CG.hide_render = True
# ================================================================ people: the house MakeHuman man, posed on his rig and BAKED into meshes (each copy swaps in the
# mesh for its pose). Sailors in linen shirts and breeches (a run cycle for the test), the town crowd on the quay, the admiral, and 1950s hard-hat
# divers. Shirt and breeches take each copy's object colour, so one baked mesh dresses a whole crowd. He faces -Y in his own space.
with bpy.data.libraries.load(asset('man.blend'), link=False) as (_src, _dst):
    _dst.objects = [n for n in _src.objects if n.startswith('Human')]
MANCOL = bpy.data.collections.new('man_src'); S.collection.children.link(MANCOL)
for o in _dst.objects: MANCOL.objects.link(o)
RIG = bpy.data.objects['Human.rig']; BODY = bpy.data.objects['Human']; SUIT = bpy.data.objects['Human.male_casualsuit06']
HAIR = bpy.data.objects['Human.short02']; EYES = bpy.data.objects['Human.high-poly']; LASH = bpy.data.objects['Human.eyelashes01']; BROW = bpy.data.objects['Human.eyebrow001']
PB = RIG.pose.bones
for o in (BODY, SUIT):
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.use_deform_preserve_volume = True
for o in MANCOL.objects: o.hide_render = True
def by_objcolor(m, keep=0.3, rough=0.9, sheen=0.4, mult=1.0):
    """the cloth colour comes from each copy's object colour (Object Info), keeping some of the cloth's own shading"""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
    src = lk.from_socket if lk else None
    oi = nt.nodes.new('ShaderNodeObjectInfo'); mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    if src:
        bw = nt.nodes.new('ShaderNodeRGBToBW'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - keep; mr.inputs['To Max'].default_value = (1.0 + keep * 0.3) * mult
        nt.links.new(src, bw.inputs['Color']); nt.links.new(bw.outputs['Val'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mul.inputs['A'])
    else: mul.inputs['A'].default_value = (mult, mult, mult, 1)
    nt.links.new(oi.outputs['Color'], mul.inputs['B']); nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen
    return m
for m_ in SUIT.data.materials: by_objcolor(m_, 0.3)                  # breeches: the copy's colour
RB = RIG.data.bones
def _desc(bn):
    out = {bn}
    for c_ in RB[bn].children: out |= _desc(c_.name)
    return out
_vgn = {g.index: g.name for g in BODY.vertex_groups}
_HANDB = set(); _FOOTB = set()
for s_ in ('L', 'R'): _HANDB |= _desc('wrist.' + s_)
for b_ in RB:
    if b_.name.startswith('foot.') or b_.name.startswith('toe'): _FOOTB |= _desc(b_.name)
_HEADB = _desc('neck01')
def _wsum(v, names): return sum(g.weight for g in v.groups if _vgn.get(g.group, '') in names)
_hw = np.array([_wsum(v, _HEADB) for v in BODY.data.vertices]); _hd = np.array([_wsum(v, _HANDB) for v in BODY.data.vertices])
_ft = np.array([_wsum(v, _FOOTB) for v in BODY.data.vertices]); _wz = np.array([v.co.z for v in BODY.data.vertices])
_gbody = BODY.vertex_groups['body'].index; _inb = np.array([any(g.group == _gbody and g.weight > 0.5 for g in v.groups) for v in BODY.data.vertices])
_jf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and np.mean(_hd[list(p_.vertices)]) < 0.2 and np.mean(_hw[list(p_.vertices)]) < 0.3 and np.mean(_wz[list(p_.vertices)]) > 0.80]
_bf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and (np.mean(_ft[list(p_.vertices)]) > 0.45 or np.mean(_wz[list(p_.vertices)]) < 0.13)]
def _copy_faces(src, faces, name, push):
    bm = bmesh.new(); bm.from_mesh(src.data); keep_ = set(faces); bm.normal_update()
    for v in bm.verts: v.co += v.normal * push
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep_], context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); MANCOL.objects.link(o)
    for g in src.vertex_groups: o.vertex_groups.new(name=g.name)
    o.parent = src.parent; o.matrix_world = src.matrix_world.copy()
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = RIG; md.use_deform_preserve_volume = True
    for p_ in me.polygons: p_.use_smooth = True
    return o
SHIRT = _copy_faces(BODY, _jf, 'shirt', 0.012)
_sl = SHIRT.modifiers.new('thick', 'SOLIDIFY'); _sl.thickness = 0.004; _sl.offset = -1.0; subsurf(SHIRT, 1)
M_SHIRT = noisy(mat('shirt', (0.8, 0.78, 0.7), 0.9, sheen=0.35), 300.0, 0.2, 0.05); by_objcolor(M_SHIRT, 0.25)
SHIRT.data.materials.append(M_SHIRT); SHIRT.hide_render = True
for p_ in SHIRT.data.polygons: p_.material_index = 0               # its faces kept the body's slot numbers (dark spots where they had none)
BODY.data.materials.append(M_SHIRT); _shirt_i = len(BODY.data.materials) - 1     # skin under the shirt wears the shirt too, so nothing pokes through
for i in _jf: BODY.data.polygons[i].material_index = _shirt_i
BODY.data.materials.append(mat('shoes', (0.03, 0.022, 0.015), 0.45, coat=0.3)); _shoe_i = len(BODY.data.materials) - 1
for i in _bf: BODY.data.polygons[i].material_index = _shoe_i
_sbm = bmesh.new(); _sbm.from_mesh(SUIT.data)                      # the t-shirt under the shirt would poke through: keep only the trousers
bmesh.ops.delete(_sbm, geom=[f for f in _sbm.faces if f.calc_center_median().z > 0.95], context='FACES'); _sbm.to_mesh(SUIT.data); _sbm.free()
POSE_BONES = ['upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R',
              'spine01', 'spine03', 'neck01', 'head', 'foot.L', 'foot.R', 'clavicle.L', 'clavicle.R']
def set_pose(d):
    for n in POSE_BONES:
        if n not in PB: continue
        b = PB[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = d.get(n, (0, 0, 0))
# front is -Y; legs swing forward with -X, knees bend with +X on the lower leg; arms forward with +X, L arm down to the side with -Z (R with +Z)
AL = (-0.553, 0.325, -0.553); AR = (-0.553, -0.325, 0.553)          # arms hanging at the sides (searched: wrist under the shoulder)
def _add(a_, b_): return tuple(x + y for x, y in zip(a_, b_))
def p_stand(k=0.0):
    return {'upperarm01.L': AL, 'upperarm01.R': AR, 'lowerarm01.L': (0.2, 0, 0), 'lowerarm01.R': (0.2, 0, 0), 'head': (0.05 * k, 0, 0.15 * (k - 0.5))}
def p_wave(k=0.0):
    d = p_stand(); d['upperarm01.R'] = (0.2, -0.2, -0.55 - 0.2 * math.sin(k * 2 * math.pi)); d['lowerarm01.R'] = (1.0, 0, 0); return d
def p_run(ph):
    s_ = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph)
    return {'spine01': (0.22, 0, 0.05 * s_), 'upperleg01.L': (-0.75 * s_ - 0.1, 0, 0), 'upperleg01.R': (0.75 * s_ - 0.1, 0, 0),
            'lowerleg01.L': (0.35 + 0.85 * max(0, c_), 0, 0), 'lowerleg01.R': (0.35 + 0.85 * max(0, -c_), 0, 0),
            'upperarm01.L': _add(AL, (0.65 * s_, 0, 0.12)), 'upperarm01.R': _add(AR, (-0.65 * s_, 0, -0.12)),
            'lowerarm01.L': (1.3, 0, 0), 'lowerarm01.R': (1.3, 0, 0), 'head': (-0.15, 0, 0), 'foot.L': (0.2 * c_, 0, 0), 'foot.R': (-0.2 * c_, 0, 0)}
def p_dive(k=0.0):
    return {'spine01': (0.35, 0, 0), 'upperarm01.L': _add(AL, (1.45, 0, 0.25)), 'upperarm01.R': _add(AR, (1.45, 0, -0.25)), 'lowerarm01.L': (0.25, 0, 0), 'lowerarm01.R': (0.25, 0, 0),
            'upperleg01.L': (-0.25 - 0.1 * k, 0, 0.08), 'upperleg01.R': (0.1 + 0.1 * k, 0, -0.08), 'lowerleg01.L': (0.35, 0, 0), 'lowerleg01.R': (0.2, 0, 0), 'head': (0.2, 0, 0)}
MAN_PARTS = [BODY, SUIT, SHIRT, HAIR, EYES, LASH, BROW]
def bake(name):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in MAN_PARTS:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); nf0 = len(bm.faces); nv0 = len(bm.verts)
        bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts[nv0:])
        for f in bm.faces[nf0:]: f.material_index += len(mats); f.smooth = True
        mats += list(o.data.materials); ev.to_mesh_clear()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m_ in mats: me.materials.append(m_)
    return me
MAN_BAKED = {}
def _bk(key, d):
    set_pose(d); bpy.context.view_layer.update(); MAN_BAKED[key] = bake('man_' + '_'.join(map(str, key)))
RUN_N = 8
for k in range(RUN_N): _bk(('run', k), p_run(k / RUN_N))
for k in range(3): _bk(('stand', k), p_stand(k / 2))
for k in range(4): _bk(('wave', k), p_wave(k / 4))
# the divers: a dark canvas suit (body and shirt painted rubber-dark), no hair under the helmet
M_CANVAS = noisy(mat('canvas', (0.11, 0.1, 0.085), 0.85, sheen=0.2), 120.0, 0.25, 0.05)
_save_mats = list(BODY.data.materials)
BODY.data.materials.append(M_CANVAS); _ci = len(BODY.data.materials) - 1
_old_idx = [p_.material_index for p_ in BODY.data.polygons]
for p_ in BODY.data.polygons:
    if _inb[list(p_.vertices)].all() and np.mean(_hw[list(p_.vertices)]) < 0.5: p_.material_index = _ci
MAN_PARTS.remove(HAIR)
for k in range(3): _bk(('dive', k), p_dive(k / 2))
for p_, i_ in zip(BODY.data.polygons, _old_idx): p_.material_index = i_
MAN_PARTS.insert(3, HAIR)
set_pose({}); bpy.context.view_layer.update()
MAN_LOW = {k_: min(v.co.z for v in me_.vertices) for k_, me_ in MAN_BAKED.items()}
HEAD_AT = {}
for k_, me_ in MAN_BAKED.items():
    zs = np.array([v.co.z for v in me_.vertices]); HEAD_AT[k_] = float(zs.max())
def person(name, key, color=(0.8, 0.78, 0.7)):
    o = bpy.data.objects.new(name, MAN_BAKED[key]); S.collection.objects.link(o); o.color = (*color, 1); return o
# a hard-hat diving helmet (brass ball, a round glass port, a collar) and a broad-brimmed hat for the admiral
M_BRASS = mat('brass', (0.78, 0.55, 0.25), 0.3, 1.0)
M_GLASS = mat('helmglass', (0.6, 0.75, 0.8), 0.05, trans=1.0, ior=1.5)
def helmet(name):
    root = empty(name)
    prim('uv_sphere', name + '_ball', M_BRASS, root, loc=(0, 0, 0), segments=24, ring_count=14, radius=0.24)
    prim('cylinder', name + '_port', M_GLASS, root, loc=(0, -0.22, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.1, depth=0.06)
    prim('cylinder', name + '_collar', M_BRASS, root, loc=(0, 0, -0.24), vertices=24, radius=0.3, depth=0.12)
    return root
M_HAT = noisy(mat('hat', (0.03, 0.028, 0.026), 0.7, sheen=0.3), 80.0, 0.2, 0.05)
HAT_ME = None
def hat(name):
    o = lathe(name, [(0.0, 0.0), (0.4, 0.0), (0.4, 0.015), (0.16, 0.02), (0.15, 0.16), (0.12, 0.2), (0.0, 0.2)], 28, M_HAT)
    return o
# ================================================================ the moving pieces round the ship: salute smoke and muzzle flashes, the gust (streaks and a dark
# patch on the water), the sea pouring in at the open ports, foam, bubbles, the king's letter, the mud of 333 years, the 1950s divers, the
# lifting cables and pontoons, and the museum hall she stands in today.
DOCK = V3(0.0, 11.6, 0.0)
# ---------------------------------------------------------------- salute: a flash at the muzzle, then a puff of grey smoke that grows and drifts
M_SMOKE = bpy.data.materials.new('smoke'); M_SMOKE.use_nodes = True; _sn = M_SMOKE.node_tree; _sn.nodes.remove(_sn.nodes['Principled BSDF'])
_pv = _sn.nodes.new('ShaderNodeVolumePrincipled'); _pv.inputs['Color'].default_value = (0.72, 0.7, 0.66, 1)
_stc = _sn.nodes.new('ShaderNodeTexCoord'); _snz = _sn.nodes.new('ShaderNodeTexNoise'); _snz.inputs['Scale'].default_value = 2.2; _snz.inputs['Detail'].default_value = 4
_sn.links.new(_stc.outputs['Object'], _snz.inputs['Vector'])
_grad = _sn.nodes.new('ShaderNodeTexGradient'); _grad.gradient_type = 'SPHERICAL'; _sn.links.new(_stc.outputs['Object'], _grad.inputs['Vector'])
_den = math_(_sn, 'MULTIPLY', math_(_sn, 'MULTIPLY', ramp_v(_sn, _snz.outputs['Fac'], 0.42, 0.62), ramp_v(_sn, _grad.outputs['Fac'], 0.0, 0.45)), objattr(_sn, 'dens'))
_sn.links.new(_den, _pv.inputs['Density']); _sn.links.new(_pv.outputs[0], _sn.nodes['Material Output'].inputs['Volume'])
PUFFS = []
for i in range(9):
    o = prim('ico_sphere', f'puff{i}', M_SMOKE, subdivisions=2, radius=1.0); o['dens'] = 0.0; o.hide_render = True; PUFFS.append(o)
M_FLASH = emis('flash', (1.0, 0.62, 0.22), 40.0)
FLASHES = [prim('cone', f'flash{i}', M_FLASH, vertices=10, radius1=0.45, radius2=0.0, depth=1.6) for i in range(3)]
for o in FLASHES: o.hide_render = True
SALUTE = [(0.0, 3, 1), (1.9, 7, 1), (3.6, 10, 1)]                  # (time, port number along the row, upper row) the guns that fire in the hook
# ---------------------------------------------------------------- the gust: a darker, rougher patch running over the water, and wind streaks
M_GUST = bpy.data.materials.new('gust'); M_GUST.use_nodes = True; _gn = M_GUST.node_tree; _gb = _gn.nodes['Principled BSDF']
_gb.inputs['Base Color'].default_value = (0.003, 0.007, 0.009, 1); _gb.inputs['Roughness'].default_value = 0.22; _gb.inputs['Specular IOR Level'].default_value = 0.15
_gtc = _gn.nodes.new('ShaderNodeTexCoord'); _ggr = _gn.nodes.new('ShaderNodeTexGradient'); _ggr.gradient_type = 'SPHERICAL'; _gn.links.new(_gtc.outputs['Object'], _ggr.inputs['Vector'])
_gnz = _gn.nodes.new('ShaderNodeTexNoise'); _gnz.inputs['Scale'].default_value = 0.08; _gn.links.new(_gtc.outputs['Object'], _gnz.inputs['Vector'])
_ga = math_(_gn, 'MULTIPLY', math_(_gn, 'MULTIPLY', ramp_v(_gn, _ggr.outputs['Fac'], 0.0, 0.55), ramp_v(_gn, _gnz.outputs['Fac'], 0.35, 0.6)), math_(_gn, 'MULTIPLY', objattr(_gn, 'k'), 0.75))
_gn.links.new(_ga, _gb.inputs['Alpha'])
_gw = _gn.nodes.new('ShaderNodeTexWave'); _gw.inputs['Scale'].default_value = 1.6; _gw.inputs['Distortion'].default_value = 6; _gn.links.new(_gtc.outputs['Object'], _gw.inputs['Vector'])
_gbp = _gn.nodes.new('ShaderNodeBump'); _gbp.inputs['Strength'].default_value = 0.5; _gn.links.new(_gw.outputs['Fac'], _gbp.inputs['Height']); _gn.links.new(_gbp.outputs['Normal'], _gb.inputs['Normal'])
GUST = mesh('gust', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], M_GUST, smooth_=False); GUST.scale = (90, 60, 1); GUST['k'] = 0.0; GUST.hide_render = True
M_STREAK = emis('streak', (0.9, 0.95, 1.0), 0.6)
_snt = M_STREAK.node_tree; _se = next(n for n in _snt.nodes if n.type == 'EMISSION'); _str = _snt.nodes.new('ShaderNodeBsdfTransparent'); _smx = _snt.nodes.new('ShaderNodeMixShader')
_snt.links.new(math_(_snt, 'SUBTRACT', 1.0, math_(_snt, 'MULTIPLY', objattr(_snt, 'k'), 0.55)), _smx.inputs['Fac'])
_snt.links.new(_se.outputs[0], _smx.inputs[2]); _snt.links.new(_str.outputs[0], _smx.inputs[1]); _snt.links.new(_smx.outputs[0], _snt.nodes['Material Output'].inputs['Surface'])
STREAKS = []
_rs = random.Random(21)
for i in range(26):
    o = tube(f'streak{i}', [(0, 0, 0), (9.0, 0, 0)], lambda s: 0.035 * math.sin(math.pi * s), M_STREAK, seg=5); o['k'] = 0.0; o.hide_render = True
    STREAKS.append((o, _rs.uniform(-30, 30), _rs.uniform(-14, 14), _rs.uniform(1.5, 22), _rs.uniform(0, 1)))
# ---------------------------------------------------------------- the sea coming in: a fat glassy tongue from each low port on the port side, and foam
M_POUR = mat('pour', (0.85, 0.93, 0.92), 0.15, trans=0.35, ior=1.33)
_pn = M_POUR.node_tree; _pb = _pn.nodes['Principled BSDF']; _pnz = _pn.nodes.new('ShaderNodeTexNoise'); _pnz.inputs['Scale'].default_value = 6; _pnz.noise_dimensions = '4D'
_ptc = _pn.nodes.new('ShaderNodeTexCoord'); _pn.links.new(_ptc.outputs['Object'], _pnz.inputs['Vector']); POUR_W = _pnz.inputs['W']
_pfoam = ramp_v(_pn, _pnz.outputs['Fac'], 0.38, 0.55); _pmx = _pn.nodes.new('ShaderNodeMix'); _pmx.data_type = 'RGBA'; _pn.links.new(_pfoam, _pmx.inputs['Factor'])
_pmx.inputs['A'].default_value = (0.75, 0.88, 0.86, 1); _pmx.inputs['B'].default_value = (0.95, 0.97, 0.98, 1); _pn.links.new(_pmx.outputs['Result'], _pb.inputs['Base Color'])
_pn.links.new(math_(_pn, 'MULTIPLY', math_(_pn, 'SUBTRACT', 1.0, _pfoam), 0.75), _pb.inputs['Transmission Weight'])
_pbp = _pn.nodes.new('ShaderNodeBump'); _pbp.inputs['Strength'].default_value = 0.6; _pn.links.new(_pnz.outputs['Fac'], _pbp.inputs['Height']); _pn.links.new(_pbp.outputs['Normal'], _pb.inputs['Normal'])
LOW_PORTS = sorted([p for p in PORTS if p['row'] == 0 and p['side'] == 1], key=lambda p: p['x'])
POURS = []
for k_, p in enumerate(LOW_PORTS):
    o = tube(f'pour{k_}', [(0, 0.9, 0.12), (0, 0.25, 0.1), (0, -0.4, -0.05), (0, -1.1, -0.35), (0, -1.8, -0.8)], lambda s: 0.34 + 0.08 * math.sin(s * 9), M_POUR, SHIP, seg=12)
    o.matrix_basis = p['M']; o['k'] = 0.0; o.hide_render = True; POURS.append(o)
M_FOAM = mat('foam', (0.92, 0.95, 0.95), 0.6)
FOAM = []
for k_ in range(30):
    o = prim('ico_sphere', f'foam{k_}', M_FOAM, subdivisions=1, radius=1.0); o.hide_render = True; FOAM.append(o)
M_BUB = mat('bubble', (0.85, 0.95, 1.0), 0.02, trans=1.0, ior=1.1)
BUBBLES = []
_rb = random.Random(5)
for k_ in range(70):
    o = prim('ico_sphere', f'bub{k_}', M_BUB, subdivisions=1, radius=1.0); o.hide_render = True
    BUBBLES.append((o, _rb.uniform(-22, 24), _rb.uniform(-6, 6), _rb.uniform(-2, 9), _rb.uniform(0.04, 0.22), _rb.uniform(0, 1)))
# ---------------------------------------------------------------- the king's letter, drifting down through the water
M_LETTER = bpy.data.materials.new('letter'); M_LETTER.use_nodes = True; _ln = M_LETTER.node_tree; _lb = _ln.nodes['Principled BSDF']
_lim = _ln.nodes.new('ShaderNodeTexImage'); _lim.image = bpy.data.images.load(asset('letter.png')); _ltc = _ln.nodes.new('ShaderNodeTexCoord')
_ln.links.new(_ltc.outputs['UV'], _lim.inputs['Vector']); _ln.links.new(_lim.outputs['Color'], _lb.inputs['Base Color']); _lb.inputs['Roughness'].default_value = 0.85
_ln.links.new(_lim.outputs['Color'], _lb.inputs['Emission Color']); _lb.inputs['Emission Strength'].default_value = 0.25
LETTER = mesh('letter', [(-0.3, 0, -0.4), (0.3, 0, -0.4), (0.3, 0, 0.4), (-0.3, 0, 0.4)], [(0, 1, 2, 3)], M_LETTER, smooth_=False)
_luv = LETTER.data.uv_layers.new()
for li, uv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): _luv.data[li].uv = uv
_sd = LETTER.modifiers.new('t', 'SOLIDIFY'); _sd.thickness = 0.004
_lbend = LETTER.modifiers.new('bend', 'SIMPLE_DEFORM'); _lbend.deform_method = 'BEND'; _lbend.deform_axis = 'Z'; _lbend.angle = R(25)
LETTER.hide_render = True
# ---------------------------------------------------------------- 333 years: the mud banks up round the hull
SILT = mesh('silt', [(-40, -22, 0), (40, -22, 0), (40, 22, 0), (-40, 22, 0)], [(0, 1, 2, 3)], M_MUD, smooth_=False)
_ss = SILT.modifiers.new('sub', 'SUBSURF'); _ss.subdivision_type = 'SIMPLE'; _ss.levels = _ss.render_levels = 6
_st = bpy.data.textures.new('silt', 'CLOUDS'); _st.noise_scale = 4.0
_sdm = SILT.modifiers.new('lumps', 'DISPLACE'); _sdm.texture = _st; _sdm.strength = 1.3; _sdm.texture_coords = 'GLOBAL'
SILT.hide_render = True
M_CLOUD = bpy.data.materials.new('mudcloud'); M_CLOUD.use_nodes = True; _mc = M_CLOUD.node_tree; _mc.nodes.remove(_mc.nodes['Principled BSDF'])
_mcv = _mc.nodes.new('ShaderNodeVolumePrincipled'); _mcv.inputs['Color'].default_value = (0.32, 0.27, 0.18, 1)
_mctc = _mc.nodes.new('ShaderNodeTexCoord'); _mcg = _mc.nodes.new('ShaderNodeTexGradient'); _mcg.gradient_type = 'SPHERICAL'; _mc.links.new(_mctc.outputs['Object'], _mcg.inputs['Vector'])
_mc.links.new(math_(_mc, 'MULTIPLY', ramp_v(_mc, _mcg.outputs['Fac'], 0.0, 0.6), objattr(_mc, 'dens')), _mcv.inputs['Density']); _mc.links.new(_mcv.outputs[0], _mc.nodes['Material Output'].inputs['Volume'])
CLOUDS = []
for k_ in range(6):
    o = prim('ico_sphere', f'mudcloud{k_}', M_CLOUD, subdivisions=2, radius=1.0); o['dens'] = 0.0; o.hide_render = True; CLOUDS.append(o)
# ---------------------------------------------------------------- 1956-61: two hard-hat divers with air hoses and lamps; six cables slung under her; the pontoons
DIVERS = []
M_HOSE = mat('hose', (0.08, 0.07, 0.06), 0.6)
for k_ in range(2):
    body = person(f'diver{k_}', ('dive', 0), (0.12, 0.11, 0.1)); hm = helmet(f'helm{k_}')
    lamp = bpy.data.objects.new(f'divelamp{k_}', bpy.data.lights.new(f'divelamp{k_}', 'SPOT')); S.collection.objects.link(lamp)
    lamp.data.energy = 900; lamp.data.spot_size = R(50); lamp.data.color = (1.0, 0.92, 0.75); lamp.data.shadow_soft_size = 0.1
    hose = tube(f'hose{k_}', [(0, 0, 0), (0, 0, 10), (0, 0, 20), (0, 0, 32)], 0.04, M_HOSE, seg=6)
    DIVERS.append(dict(body=body, helm=hm, lamp=lamp, hose=hose))
    for o in [body, hm, lamp, hose] + list(hm.children): o.hide_render = True
M_STEEL = mat('cable', (0.62, 0.62, 0.6), 0.35, 0.9)
CABLES = []
for k_, cx in enumerate(np.linspace(-14, 14, 6)):
    o = tube(f'cable{k_}', [(cx, -BH - 9, 1.0), (cx, -BH - 2, -2.5), (cx, -3.5, -5.35), (cx, 3.5, -5.35), (cx, BH + 2, -2.5), (cx, BH + 9, 1.0)], 0.14, M_STEEL, SHIP, seg=8)
    o.hide_render = True; CABLES.append(o)
M_PONT = pbr('ph:rusty_metal_02', 0.2, 'pontoon', tint=(0.75, 0.72, 0.7))
PONTOONS = [box(f'pontoon{s_}', (46, 10, 5.0), (0, s_ * (BH + 12), 0.4), M_PONT, bv=0.3) for s_ in (-1, 1)]
for o in PONTOONS: o.hide_render = True
# ---------------------------------------------------------------- the people: 30 sailors for the test, the admiral, the crowd on the quay
SAILORS = []
_rr = random.Random(8)
_cols = [(0.82, 0.8, 0.72), (0.7, 0.66, 0.55), (0.5, 0.52, 0.55), (0.62, 0.5, 0.38), (0.32, 0.36, 0.45), (0.78, 0.74, 0.62)]
for i in range(30):
    o = person(f'sailor{i}', ('run', 0), _cols[i % len(_cols)]); o.hide_render = True
    SAILORS.append(dict(o=o, x=-6.0 + (i % 10) * 2.2 + _rr.uniform(-0.4, 0.4), lane=(i // 10) - 1, ph=_rr.uniform(0, 1), lag=_rr.uniform(0, 0.25), spd=_rr.uniform(0.95, 1.08)))
ADMIRAL = person('admiral', ('stand', 1), (0.06, 0.06, 0.08)); ADMIRAL.hide_render = True
ADM_HAT = hat('adm_hat'); ADM_HAT.hide_render = True
ADM_AT = V3(40.0, QUAY_Y + 2.0, QUAY_Z)
CROWD = []
_rc = random.Random(12)
for i in range(130):
    k = ('wave', _rc.randrange(4)) if _rc.random() < 0.35 else ('stand', _rc.randrange(3))
    o = person(f'crowd{i}', k, (_rc.uniform(0.15, 0.75), _rc.uniform(0.12, 0.6), _rc.uniform(0.1, 0.5))); o.hide_render = True
    x_ = _rc.uniform(-70, 120); y_ = QUAY_Y + _rc.uniform(1.0, 6.0)
    o.location = (x_, y_, QUAY_Z - MAN_LOW[k]); o.rotation_euler = (0, 0, R(_rc.uniform(-30, 30)))   # facing -Y: out to the water
    CROWD.append(dict(o=o, key=k, ph=_rc.uniform(0, 1)))
# ---------------------------------------------------------------- the Vasa Museum: a tall dark hall, galleries round her, low warm spotlights, visitors
MUS = V3(0.0, 6000.0, 0.0)
M_MWALL = noisy(mat('muswall', (0.05, 0.045, 0.04), 0.8), 1.0, 0.25, 0.1)
M_MFLOOR = pbr('ph:concrete_floor_02', 0.2, 'musfloor', tint=(0.35, 0.33, 0.3))
HALL = []
HALL.append(box('mus_floor', (110, 50, 0.5), (MUS.x, MUS.y, MUS.z - 0.25), M_MFLOOR))
for s_ in (-1, 1):
    HALL.append(box(f'mus_wall{s_}', (110, 0.5, 46), (MUS.x, MUS.y + s_ * 25, MUS.z + 23), M_MWALL))
    HALL.append(box(f'mus_end{s_}', (0.5, 50, 46), (MUS.x + s_ * 55, MUS.y, MUS.z + 23), M_MWALL))
    for lv, zz in enumerate((5.0, 10.0, 15.0)):
        HALL.append(box(f'gallery{s_}{lv}', (80, 3.2, 0.35), (MUS.x, MUS.y + s_ * 15.5, MUS.z + zz), M_MWALL))
        HALL.append(box(f'rail{s_}{lv}', (80, 0.08, 1.1), (MUS.x, MUS.y + s_ * 14.0, MUS.z + zz + 0.7), mat('glassrail', (0.7, 0.8, 0.85), 0.05, trans=1.0)))
HALL.append(box('mus_roof', (110, 50, 0.5), (MUS.x, MUS.y, MUS.z + 46), M_MWALL))
CRADLE = box('cradle', (40, 4, 1.4), (MUS.x, MUS.y, MUS.z + 0.7), M_MWALL); HALL.append(CRADLE)
MUS_LIGHTS = []
for k_, (lx, ly, lz) in enumerate(((-30, -14, 22), (0, -14, 24), (28, -14, 22), (-20, 14, 26), (20, 14, 26), (-40, 0, 30), (38, 0, 30))):
    L_ = bpy.data.objects.new(f'muslight{k_}', bpy.data.lights.new(f'muslight{k_}', 'SPOT')); S.collection.objects.link(L_)
    L_.data.energy = 140000; L_.data.spot_size = R(55); L_.data.spot_blend = 0.6; L_.data.color = (1.0, 0.82, 0.6); L_.data.shadow_soft_size = 1.2
    L_.location = MUS + V3(lx, ly, lz); L_.rotation_mode = 'QUATERNION'; L_.rotation_quaternion = (MUS + V3(lx * 0.6, 0, 9) - L_.location).to_track_quat('-Z', 'Y')
    MUS_LIGHTS.append(L_); HALL.append(L_)
for k_, (lx, ly, lz, tx, tz) in enumerate(((44, -12, 18, 33, 7), (44, 12, 18, 33, 7), (30, -14, 20, 26, 6))):      # the bow and the lion get their own lights
    L_ = bpy.data.objects.new(f'muslight_bow{k_}', bpy.data.lights.new(f'muslight_bow{k_}', 'SPOT')); S.collection.objects.link(L_)
    L_.data.energy = 60000; L_.data.spot_size = R(40); L_.data.spot_blend = 0.6; L_.data.color = (1.0, 0.82, 0.6); L_.data.shadow_soft_size = 0.8
    L_.location = MUS + V3(lx, ly, lz); L_.rotation_mode = 'QUATERNION'; L_.rotation_quaternion = (MUS + V3(tx, 0, tz) - L_.location).to_track_quat('-Z', 'Y')
    MUS_LIGHTS.append(L_); HALL.append(L_)
VISITORS = []
_rv = random.Random(31)
for i in range(46):
    lv = _rv.choice((0, 0, 0, 1, 2)); k = ('stand', _rv.randrange(3))
    o = person(f'visitor{i}', k, (_rv.uniform(0.1, 0.7), _rv.uniform(0.1, 0.6), _rv.uniform(0.1, 0.6)))
    if lv == 0: x_, y_, z_ = _rv.uniform(-45, 45), _rv.choice((-1, 1)) * _rv.uniform(10, 20), 0.0
    else: x_, y_, z_ = _rv.uniform(-35, 35), _rv.choice((-1, 1)) * _rv.uniform(14.6, 16.5), 5.0 * lv + 0.18
    o.location = MUS + V3(x_, y_, z_ - MAN_LOW[k]); o.rotation_euler = (0, 0, (0 if y_ > 0 else math.pi) + R(_rv.uniform(-40, 40)))
    VISITORS.append(o); HALL.append(o)
for o in HALL: o.hide_render = True
# ================================================================ the story clock, the ship's motion, the camera, and frame(t)
VOt = VO
W1, W2, W3 = 6.64, 28.76, 65.5                     # white-outs: hook -> a month before at the quay; -> launch day; -> the museum today
def white_k(t): return max(math.exp(-((t - w_) / 0.17) ** 2) for w_ in (W1, W2, W3))
# ---------------------------------------------------------------- the age of the wood (0 new, 1 after 333 years in the mud): darkens every ship material
AGE_MATS = [M_HULL, M_DECK, M_LID, M_CARVE, M_SPAR, M_CARR, M_SAIL, M_ROPE, M_LANT]
for m_ in AGE_MATS:
    nt = m_.node_tree; b = nt.nodes['Principled BSDF']; src = base_col_socket(m_)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; nt.links.new(objattr(nt, 'age'), mx.inputs['Factor'])
    if src: nt.links.new(src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = b.inputs['Base Color'].default_value
    mx.inputs['B'].default_value = (0.26, 0.2, 0.15, 1); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
M_BRONZE.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.32
TOPS = [o for o in SHIP_ALL if o.name.endswith(('_top', '_platform')) or o.name.startswith(('yard_', 'topshroud', 'stay', 'flagstaff'))] + [bpy.data.objects['yard_mizzen']]
SAIL_OBJS = [s_['o'] for s_ in SAILS.values()]
# the murk box spans the quay (line 2 dips under the bow) and the wreck
MURK.location = (125.0, -54.0, SEA_Z / 2 - 0.8); MURK.scale = (580 / 420, 360 / 420, 1.0)
# ---------------------------------------------------------------- her path out: a curve from the quay to where she sinks, walked by arc length
_P0, _P1, _P2 = DOCK.copy(), V3(130.0, 6.0, 0.0), SINK.copy()
def _bez(u): return _P0 * (1 - u) ** 2 + _P1 * 2 * (1 - u) * u + _P2 * u * u
_us = np.linspace(0, 1, 400); _pts = [_bez(u) for u in _us]; _arc = np.concatenate([[0], np.cumsum([(_pts[i + 1] - _pts[i]).length for i in range(399)])])
PATH_L = float(_arc[-1])
def path_at(s):
    u = float(np.interp(clamp(s, 0, PATH_L), _arc, _us)); p = _bez(u); d = _bez(min(1, u + 1e-3)) - _bez(max(0, u - 1e-3))
    return p, math.atan2(d.y, d.x)
T_CAST, T_GUST1, T_GUST2, T_DOWN, T_BOTTOM = 29.6, 34.0, 37.4, 40.6, 45.0
def s_launch(t):
    return 2.0 * smooth(T_CAST, 31.2, t) + (PATH_L - 14.0) * smooth(31.0, 33.8, t) + min(12.0, 1.4 * max(0.0, t - 33.8))
BOTTOM_Z = SEA_Z + 4.8 + 0.4
T_LIFT0, T_LIFT1 = 61.0, 64.3; LIFT_Z = -2.4
def test_y(t, lag=0.0):
    """the 30 men's side-to-side run on the quay (a month before): their offset across the deck, +y = port"""
    return 3.6 * math.sin(2 * math.pi * (t - 16.4 - lag) / 3.6) * smooth(16.2, 16.9, t) * (1 - smooth(23.1, 23.9, t))
def test_amp(t): return R(1.5) + R(10.5) * smooth(16.8, 22.6, t) ** 1.3
def ship_state(t):
    """where she is and how she lies: loc, yaw, roll (negative = port side down), pitch (negative = bow down), and what scene we're in"""
    if t < W1:                                   # the hook: out in the harbour on launch day, guns firing a salute
        p, yaw = path_at(55.0 + 1.6 * t); roll = R(-1.5) + R(0.6) * math.sin(t * 1.3); return dict(loc=p, yaw=yaw, roll=roll, pitch=R(0.3) * math.sin(t * 0.9), mode='hook')
    if t < W2:                                   # a month before, at the quay: the stability test
        roll = -test_amp(t) * test_y(t, 0.45) / 3.6 * (1 - smooth(23.2, 27.5, t)) + R(0.3) * math.sin(t * 1.1)
        return dict(loc=DOCK.copy(), yaw=0.0, roll=roll, pitch=0.0, mode='dock')
    if t < T_DOWN:                               # launch day: off the quay, the gusts, the sea in at the ports
        p, yaw = path_at(s_launch(t))
        g1 = R(-11) * (smooth(T_GUST1, 35.0, t) - smooth(35.0, 36.6, t) * 0.72)
        g2 = R(-16) * smooth(T_GUST2, 38.4, t) + R(-16) * smooth(38.4, 39.6, t) + R(-18) * smooth(39.6, T_DOWN, t)
        roll = g1 * (1 - smooth(T_GUST2 - 0.4, T_GUST2 + 0.2, t)) + (R(-3) * smooth(36.0, 37.0, t)) * (1 - smooth(T_GUST2 - 0.4, T_GUST2 + 0.2, t)) + g2 + R(0.5) * math.sin(t * 1.2)
        return dict(loc=p, yaw=yaw, roll=roll, pitch=R(-2) * smooth(38.5, T_DOWN, t), mode='launch')
    p, yaw = path_at(PATH_L)
    if t < T_LIFT0:                              # down, then 333 years on the bottom
        k = smooth(T_DOWN, T_BOTTOM, t); kk = k ** 1.6
        z = lerp(0.0, BOTTOM_Z, kk); roll = lerp(R(-50), R(-4), smooth(T_DOWN + 1.0, T_BOTTOM, t)); pitch = R(-7) * math.sin(math.pi * k) + R(1.5) * k
        return dict(loc=V3(p.x, p.y, z), yaw=yaw, roll=roll, pitch=pitch, mode='under')
    if t < W3:                                   # 1961: up she comes
        k = smooth(T_LIFT0, T_LIFT1, t); z = lerp(BOTTOM_Z, LIFT_Z, k); roll = lerp(R(-4), R(-1), k)
        return dict(loc=V3(p.x, p.y, z), yaw=yaw, roll=roll, pitch=R(1.5) * (1 - k), mode='lift')
    return dict(loc=MUS + V3(0, 0, 6.2), yaw=0.0, roll=0.0, pitch=0.0, mode='museum')
def ship_frame(t):
    st = ship_state(t); M = Matrix.Translation(st['loc']) @ Matrix.Rotation(st['yaw'], 4, 'Z'); return M
# ---------------------------------------------------------------- camera keys: (time, position, target, lens, space) space 's' rides with the ship (no roll), 'w' is the world
CK = [
    (0.0, V3(-3.0, -13.5, 4.8), V3(-5.0, -6.3, 3.9), 26, 's'),
    (2.4, V3(4.0, -33.0, 8.0), V3(0, -2, 9.0), 24, 's'),
    (5.0, V3(26.0, -52.0, 14.0), V3(0, 0, 14.0), 22, 's'),
    (6.64, V3(30.0, -56.0, 15.0), V3(0, 0, 14.5), 22, 's'),
    (6.65, V3(-24.0, -16.0, 6.0), V3(0.0, 11.6, 4.0), 22, 'w'),
    (9.6, V3(-14.0, -16.0, 7.0), V3(2.0, 11.6, 3.5), 24, 'w'),
    (13.0, V3(40.0, -14.0, 2.2), V3(0.0, 11.6, 3.0), 24, 'w'),
    (14.1, V3(37.0, 6.5, -2.3), V3(0.0, 11.6, -1.4), 18, 'w'),
    (15.3, V3(37.5, 7.0, -2.0), V3(0.0, 11.6, -1.0), 18, 'w'),
    (16.4, V3(30.0, -6.0, 11.0), V3(4.0, 11.6, 6.5), 24, 'w'),
    (19.0, V3(26.0, -9.0, 13.0), V3(3.0, 11.6, 6.0), 23, 'w'),
    (22.6, V3(18.0, -15.0, 11.0), V3(2.0, 11.6, 6.0), 21, 'w'),
    (24.3, V3(42.0, -2.0, 8.0), V3(8.0, 12.0, 6.0), 22, 'w'),
    (25.9, V3(46.8, 26.0, 3.1), V3(20.0, 15.5, 4.8), 26, 'w'),
    (28.75, V3(47.4, 26.6, 3.2), V3(20.0, 15.5, 5.0), 26, 'w'),
    (28.77, V3(-30.0, 24.0, 6.5), V3(6.0, 11.6, 8.0), 22, 'w'),
    (31.0, V3(-20.0, 24.0, 24.0), V3(22.0, 2.0, 10.0), 20, 'w'),
    (32.3, V3(-60.0, -10.0, 45.0), V3(10.0, 0.0, 4.0), 20, 's'),
    (34.3, V3(-36.0, -56.0, 16.0), V3(0.0, 0.0, 8.0), 22, 's'),
    (35.7, V3(-30.0, -48.0, 12.0), V3(0.0, 0.0, 9.0), 22, 's'),
    (37.2, V3(-48.0, -4.0, 10.0), V3(0.0, 0.0, 6.0), 22, 's'),
    (38.7, V3(-12.0, 16.0, 2.6), V3(0.0, 5.5, 0.0), 22, 's'),
    (40.4, V3(-8.0, 14.0, 1.8), V3(2.0, 5.0, -0.4), 22, 's'),
    (41.4, V3(-12.0, 22.0, -1.0), V3(0.0, 3.0, -1.0), 22, 's'),
    (43.2, V3(-16.0, 20.0, 1.0), V3(0.0, 0.0, 0.0), 20, 's'),
    (45.6, V3(-18.0, 20.0, 3.5), V3(0.0, 0.0, 1.0), 20, 's'),
    (47.0, V3(-14.0, 16.0, 2.5), V3(-2.0, 0.0, 3.0), 26, 's'),
    (50.6, V3(-15.0, 15.0, 2.8), V3(-2.0, 0.0, 3.0), 26, 's'),
    (52.0, V3(-30.0, 18.0, 6.0), V3(0.0, 0.0, 2.0), 20, 's'),
    (54.6, V3(-30.0, -4.0, 7.0), V3(0.0, -2.0, 0.0), 20, 's'),
    (56.6, V3(-2.0, -13.5, -2.4), V3(5.5, -5.6, -3.4), 26, 's'),
    (58.4, V3(-4.0, -15.0, -1.8), V3(4.0, -4.5, -3.2), 24, 's'),
    (60.6, V3(-14.0, -22.0, 1.0), V3(0.0, 0.0, -1.5), 20, 's'),
    (62.0, V3(-34.0, -18.0, -20.0), V3(0.0, 0.0, -17.0), 20, 'k'),
    (63.4, V3(-44.0, -10.0, -3.2), V3(0.0, 0.0, -4.5), 20, 'k'),
    (65.49, V3(-48.0, -12.0, 5.0), V3(0.0, 0.0, 1.5), 20, 'k'),
    (65.51, MUS + V3(-44.0, -13.0, 4.0), MUS + V3(-10.0, 0.0, 8.0), 17, 'w'),
    (69.5, MUS + V3(-20.0, -13.0, 10.0), MUS + V3(6.0, 0.0, 9.0), 17, 'w'),
    (72.6, MUS + V3(-2.0, -12.5, 9.2), MUS + V3(18.0, 0.0, 8.0), 19, 'w'),
    (TOTAL + 0.1, MUS + V3(0.5, -12.0, 9.0), MUS + V3(20.0, 0.0, 7.8), 19, 'w'),
]
def _to_w(p, sp, t):
    if sp == 'w': return p.copy()
    if sp == 'k': return V3(SINK.x, SINK.y, 0) + Matrix.Rotation(path_at(PATH_L)[1], 3, 'Z') @ p      # the wreck site, fixed (the lift)
    return ship_frame(t) @ p
def ease(x): return x * x * x * (x * (6 * x - 15) + 10)
def camera_at(t):
    t = clamp(t, CK[0][0], CK[-1][0] - 1e-4)
    i = max(k for k in range(len(CK)) if CK[k][0] <= t); a_, b_ = CK[i], CK[min(i + 1, len(CK) - 1)]
    if b_[0] - a_[0] < 0.05: return _to_w(a_[1], a_[4], t), _to_w(a_[2], a_[4], t), a_[3]
    k = ease((t - a_[0]) / (b_[0] - a_[0]))
    return _to_w(a_[1], a_[4], t).lerp(_to_w(b_[1], b_[4], t), k), _to_w(a_[2], a_[4], t).lerp(_to_w(b_[2], b_[4], t), k), lerp(a_[3], b_[3], k)
# ---------------------------------------------------------------- frame
HARBOUR = SHORE_OBJS + [WATER, SEABED]
def _vis(objs, on):
    for o in objs: o.hide_render = not on
def set_age(a_):
    for o in SHIP_ALL: o['age'] = a_
def frame(f):
    t = story_t(f / FPS); st = ship_state(t); mode = st['mode']
    # ---- the ship
    SHIP.location = st['loc']; SHIP.rotation_mode = 'XYZ'; SHIP.rotation_euler = (st['roll'], st['pitch'], st['yaw'])
    def ship_M(): return Matrix.Translation(SHIP.location) @ SHIP.rotation_euler.to_matrix().to_4x4()
    launch_day = mode in ('hook', 'launch')
    if mode == 'hook': sails_set(1.0, 0.85, t=t); lids_open(1.0)
    elif mode == 'dock': sails_set(0.0, 0.0, t=t); lids_open(0.0)
    elif mode == 'launch':
        gust = 0.4 * (smooth(T_GUST1, 34.6, t) - smooth(35.0, 36.4, t)) + 0.7 * smooth(T_GUST2, 37.8, t)
        sails_set(smooth(T_CAST, 31.6, t), 0.55 + gust, t=t); lids_open(1.0)
    else: sails_set(1.0, 0.15, t=t); lids_open(1.0)
    flag_set(t, 0.5 if mode == 'dock' else 1.0 + (0.6 if mode == 'launch' and t > T_GUST1 else 0.0))
    age = smooth(51.4, 55.0, t) if t < W3 else 1.0; set_age(age)
    gone_sails = t > 52.2 and mode in ('under', 'lift', 'museum'); gone_tops = t > 53.4 and mode in ('under', 'lift', 'museum')
    gone_ropes = t > 52.8 and mode in ('under', 'lift')
    _vis(SAIL_OBJS, not gone_sails); _vis(TOPS, not gone_tops); _vis([FLAG], not gone_sails)
    _vis([r_ for r_ in ROPES if r_ not in TOPS], not gone_ropes)
    # x-ray and the glowing guns (lines 1-2), the climbing weight
    xr = smooth(7.1, 8.1, t) * (1 - smooth(15.4, 16.2, t)) if mode == 'dock' else 0.0
    for o in XR_OBJS: o['xr'] = xr
    for o in (DECK_MAIN, DECK_QTR, DECK_POOP): o['xr'] = xr * 0.85
    xr_gl = smooth(7.9, 9.2, t) * (1 - smooth(15.2, 16.0, t)) if mode == 'dock' else 0.0
    for p_ in PORTS: p_['gun']['glow'] = xr_gl * (0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 5 + p_['x'] * 0.4))) * (1.0 if p_['row'] == 1 else 0.7)
    CG.hide_render = not (mode == 'dock' and 11.8 < t < 15.9)
    CG.location = (0, 0, lerp(-1.2, 2.8, smooth(12.0, 13.6, t)))
    # ---- sailors (the test), the admiral
    on_test = mode == 'dock' and 15.8 < t < W2
    for s_ in SAILORS:
        o = s_['o']; o.hide_render = not on_test
        if not on_test: continue
        y_ = test_y(t * s_['spd'] + (1 - s_['spd']) * 16.4, s_['lag']) + s_['lane'] * 1.1; vy = test_y(t + 0.05, s_['lag']) - test_y(t - 0.05, s_['lag'])
        running = 16.6 < t < 23.6
        key = ('run', int(((s_['ph'] + (t - 16.4) * 1.7) % 1.0) * RUN_N)) if running else ('stand', 1)
        o.data = MAN_BAKED[key]
        face = 0.0 if vy < 0 else math.pi
        if not running: face = math.pi * 0.5 + R(20) * math.sin(s_['ph'] * 9)      # stopped: they turn to look aft at the admiral
        Ml = Matrix.Translation(V3(s_['x'], y_, 5.95 - MAN_LOW[key] + 0.15)) @ Matrix.Rotation(face, 4, 'Z')
        o.matrix_world = ship_M() @ Ml
    on_adm = mode == 'dock' and 23.0 < t < W2
    ADMIRAL.hide_render = not on_adm; ADM_HAT.hide_render = not on_adm
    if on_adm:
        k_ = ('stand', 1); ADMIRAL.data = MAN_BAKED[k_]; ADMIRAL.location = ADM_AT - V3(0, 0, MAN_LOW[k_]); ADMIRAL.rotation_euler = (0, 0, R(-75))
        ADM_HAT.location = ADMIRAL.location + V3(0.0, 0.02, HEAD_AT[k_] - 0.1); ADM_HAT.rotation_euler = (R(-4), 0, R(-75))
    # ---- the crowd on launch day
    on_crowd = launch_day and t < T_DOWN + 1.0
    for c_ in CROWD:
        o = c_['o']; o.hide_render = not on_crowd
        if on_crowd and c_['key'][0] == 'wave': o.data = MAN_BAKED[('wave', int((c_['ph'] + t * 0.9) % 1.0 * 4))]
    # ---- salute (hook): flash, then a growing drifting puff
    for o in PUFFS: o.hide_render = True
    for o in FLASHES: o.hide_render = True
    if mode == 'hook':
        ups = sorted([p_ for p_ in PORTS if p_['row'] == 1 and p_['side'] == -1], key=lambda p_: p_['x'])
        for k_, (t0, idx, _) in enumerate(SALUTE):
            p_ = ups[idx]; dt = t - t0; Mw = ship_M() @ p_['M']
            muzzle = Mw @ V3(0, 1.4, 0); out = (Mw.to_3x3() @ V3(0, 1, 0)).normalized()
            if -0.04 < dt < 0.1:
                fl = FLASHES[k_]; fl.hide_render = False; fl.location = muzzle + out * 0.6; fl.rotation_mode = 'QUATERNION'; fl.rotation_quaternion = (-out).to_track_quat('Z', 'Y')
                fl.scale = (1, 1, 1.0 + 4 * max(0, dt))
            for j_ in range(3):
                pf = PUFFS[k_ * 3 + j_]; d_ = dt - j_ * 0.05
                if d_ > 0 and d_ < 6.0:
                    pf.hide_render = False; r_ = 0.6 + 2.6 * (1 - math.exp(-d_ * 1.6)) + 0.35 * d_
                    pf.location = muzzle + out * (1.5 + 5.0 * (1 - math.exp(-d_ * 2.0)) + j_ * 1.2) + V3(0, 0, 0.5 * d_ + j_ * 0.4) + V3(-0.9 * d_, 0, 0)
                    pf.scale = (r_, r_ * 0.9, r_ * 0.85); pf['dens'] = 2.2 * math.exp(-d_ * 0.38) * smooth(-0.02, 0.12, d_)
    # ---- the gusts
    gk = 0.0; gc = None
    if mode == 'launch':
        for tg, amp in ((T_GUST1, 0.6), (T_GUST2, 1.0)):
            k_ = smooth(tg - 1.0, tg + 0.2, t) * (1 - smooth(tg + 1.4, tg + 2.6, t))
            if k_ > gk: gk = k_ * amp; gc = (tg, amp)
    GUST.hide_render = True
    Ms = ship_frame(t)
    if gk >= 0.02:
        tg, amp = gc; GUST['k'] = gk; GUST.location = Ms @ V3(0, lerp(-110, 10, smooth(tg - 1.8, tg + 0.8, t)), 0.04); GUST.rotation_euler = (0, 0, st['yaw'])
    for o, ox, oz, sp_, ph in STREAKS:
        o.hide_render = gk < 0.05
        if gk >= 0.05:
            o['k'] = gk; yy = -40 + ((t * 26 * (0.8 + 0.4 * ph) + ph * 80) % 80)
            o.location = Ms @ V3(ox, yy, sp_ + 2); o.rotation_euler = (0, 0, st['yaw'] + math.pi / 2)
    # ---- the sea pours in at the low ports; foam along her side; the splash as she goes
    pour = smooth(38.1, 38.8, t) * (1 - smooth(41.2, 42.0, t)) if mode in ('launch', 'under') else 0.0
    POUR_W.default_value = t * 3.0
    for k_, o in enumerate(POURS):
        kk = pour * clamp(1.4 - abs(LOW_PORTS[k_]['x'] - 2) / 24, 0.4, 1.0); o.hide_render = kk < 0.03
        o.matrix_basis = LOW_PORTS[k_]['M'] @ Matrix.Scale(max(0.05, kk), 4, V3(0, 1, 0)) @ Matrix.Scale(lerp(0.6, 1.0, kk), 4, V3(1, 0, 0))
    foam = smooth(38.0, 38.8, t) * (1 - smooth(42.0, 43.0, t)) if mode in ('launch', 'under') else (smooth(63.4, 64.2, t) * (1 - smooth(64.6, 65.4, t)) if mode == 'lift' else 0.0)
    nport = len(LOW_PORTS)
    for k_, o in enumerate(FOAM):
        o.hide_render = foam < 0.03
        if foam >= 0.03 and k_ < nport and mode != 'lift':        # white water swirling in at each low port as it meets the sea
            pw = ship_M() @ (LOW_PORTS[k_]['M'] @ V3(0, 0.5, 0)); r_ = foam * (0.55 + 0.25 * math.sin(t * 7 + k_)) * clamp(1.2 - abs(pw.z) * 0.8, 0, 1)
            o.hide_render = r_ < 0.05; o.location = V3(pw.x, pw.y, 0.04); o.scale = (r_ * 1.5, r_ * 1.5, r_ * 0.35); continue
        if foam >= 0.03:
            u_ = k_ / len(FOAM); x_ = lerp(-22, 24, u_); side = 1 if (mode != 'lift' or k_ % 2) else -1
            pw = Ms @ V3(x_, side * (half_w(x_, 0.0) + 0.4 + 0.8 * h1(k_)), 0.0); r_ = foam * (0.45 + 0.7 * h1(k_ + 7)) * (1 + 0.2 * math.sin(t * 6 + k_))
            o.location = V3(pw.x, pw.y, 0.03); o.scale = (r_ * 1.8, r_, r_ * 0.3)
    # ---- under the water: bubbles off the hull as she goes down
    bub_on = mode == 'under' and t < T_BOTTOM + 1.5
    for o, bx, by, bz, br, ph in BUBBLES:
        o.hide_render = not bub_on
        if bub_on:
            cyc = (t * 0.6 + ph) % 1.0; base = ship_M() @ V3(bx, by, bz)
            o.location = V3(base.x + 0.6 * math.sin(t * 3 + ph * 9), base.y, min(-0.15, base.z + cyc * 9.0)); o.scale = (br, br, br * 0.85)
    # ---- the king's letter drifts down in front of the lens (line 10)
    cp, ct, lens = camera_at(t)
    on_letter = 46.0 < t < 50.9
    LETTER.hide_render = not on_letter
    if on_letter:
        fwd = (ct - cp).normalized(); rt = fwd.cross(V3(0, 0, 1)).normalized(); up = rt.cross(fwd)
        u_ = (t - 46.0) / 4.9; pos = cp + fwd * 2.1 + up * lerp(1.6, -1.5, u_) + rt * (0.25 * math.sin(t * 1.7))
        LETTER.location = pos; LETTER.rotation_mode = 'QUATERNION'
        q = (-fwd).to_track_quat('Y', 'Z'); q = q @ Quaternion((0, 0, 1), R(180)) @ Quaternion((0, 1, 0), R(12) * math.sin(t * 2.1)) @ Quaternion((1, 0, 0), R(-10) + R(8) * math.sin(t * 1.3))
        LETTER.rotation_quaternion = q
    # ---- the mud (years), the divers, cables, pontoons
    SILT.hide_render = not (mode in ('under', 'lift') and t > 50.0)
    if not SILT.hide_render:
        SILT.location = ship_frame(min(t, T_LIFT0)) @ V3(0, 0, 0); SILT.location.z = lerp(SEA_Z - 2.6, SEA_Z - 0.4, smooth(51.4, 55.0, t)); SILT.rotation_euler = (0, 0, st['yaw'])
    for k_, o in enumerate(CLOUDS): o.hide_render = True
    dv_on = mode == 'under' and 55.6 < t < 60.8
    for k_, dv in enumerate(DIVERS):
        on = dv_on and (k_ == 0 or t > 56.4)
        for o in [dv['body'], dv['helm'], dv['lamp'], dv['hose']] + list(dv['helm'].children): o.hide_render = not on
        if not on: continue
        side = -1 if k_ == 0 else 1; xk = 6.0 if k_ == 0 else -8.0; key = ('dive', int((t * 1.3 + k_ * 0.5) % 1.0 * 3))
        dv['body'].data = MAN_BAKED[key]
        fp = Ms @ V3(xk, side * (BH * 0.62 + 1.9), 0.0); feet = V3(fp.x, fp.y, SEA_Z + 1.2)          # standing in the trench they dig beside the keel
        yaw_d = st['yaw'] + (0.0 if side < 0 else math.pi)
        dv['body'].location = feet - V3(0, 0, MAN_LOW[key]); dv['body'].rotation_euler = (0, 0, yaw_d + math.pi)
        head = dv['body'].matrix_world @ V3(0, 0.04, HEAD_AT[key] - 0.08)
        dv['helm'].location = head + V3(0, 0, -0.02); dv['helm'].rotation_euler = (R(-10), 0, yaw_d + math.pi)
        aim = Ms @ V3(xk, 0, -3.5)
        dv['lamp'].location = head + V3(0, 0, 0.2); dv['lamp'].rotation_mode = 'QUATERNION'; dv['lamp'].rotation_quaternion = (aim - dv['lamp'].location).to_track_quat('-Z', 'Y')
        dv['hose'].location = head + V3(0, 0, 0.25); dv['hose'].scale = (1, 1, (0 - head.z) / 32.0); dv['hose'].rotation_euler = (R(4) * math.sin(t + k_), 0, 0)
        for j_ in range(3):
            c_ = CLOUDS[k_ * 3 + j_]; c_.hide_render = False; d_ = (t * 0.5 + j_ / 3) % 1.0
            c_.location = feet + (aim - feet).normalized() * 1.2 + V3(0, 0, 0.6 + d_ * 1.4); r_ = 0.8 + 2.2 * d_; c_.scale = (r_, r_, r_ * 0.7); c_['dens'] = 0.6 * (1 - d_)
    n_cab = int(clamp((t - 56.8) / 0.55, 0, 6)) if mode in ('under', 'lift') and t > 56.8 else 0
    for k_, o in enumerate(CABLES): o.hide_render = k_ >= n_cab
    pon = mode in ('under', 'lift') and t > 58.2
    for k_, o in enumerate(PONTOONS):
        o.hide_render = not pon
        if pon: o.location = ship_frame(t) @ V3(0, (-1 if k_ == 0 else 1) * (BH + 12), 0); o.location.z = 0.4 + 0.25 * math.sin(t * 0.7 + k_); o.rotation_euler = (0, 0, st['yaw'])
    if pon:                                                     # the cables run from the pontoons down under her
        for o in CABLES: o.scale = (1, 1, 1)
    # ---- where we are: harbour or museum, under water or not; light; exposure
    museum = mode == 'museum'
    _vis(HARBOUR, not museum); _vis(HALL, museum)
    for v_ in VISITORS: v_.hide_render = not museum
    under = (not museum) and cp.z < -0.05
    water_set(t, under); MURK.hide_render = not under
    UWFILL.hide_render = not (under and mode in ('under', 'lift'))
    if not UWFILL.hide_render: UWFILL.location = (st['loc'].x, st['loc'].y, -3.0)
    murk_set(smooth(51.4, 55.0, t) * (1 - smooth(55.4, 56.4, t)) * 0.8, 0.55 if mode == 'dock' else (0.6 if mode == 'lift' else (0.6 + 0.4 * smooth(45.5, 47.5, t) if mode == 'under' else 1.0)))
    if museum: WBG.inputs['Strength'].default_value = 0.05; SUN.data.energy = 0.0
    else:
        flick = 1.0 + (0.22 * math.sin(t * 9.0) * smooth(51.6, 52.2, t) * (1 - smooth(54.6, 55.1, t)) if mode == 'under' else 0.0)
        sky_set(flick, 1.0 if under else 0.0)
    for w_ in WATER_BUMP: w_.default_value = 0.22 + 0.25 * gk
    exp_ = (0.3 if museum else 0.0) + (0.35 if under else 0.0) + 7.0 * white_k(t)
    S.view_settings.exposure = exp_
    # ---- the camera
    look(cp, ct, lens, 11.0 if under else 14.0, focus=ct)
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
# ================================================================ render
if __name__ == '__main__':
    if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    os.makedirs(a.out, exist_ok=True)
    N_ = int(round(TOTAL_FILM * FPS))
    if a.only: todo = [int(x) for x in a.only.split(',')]; names = todo
    elif REDO:
        job = a.f0 // REDO['ch']; todo = REDO['frames'][job::REDO['jobs']]; names = [a.f0 + i for i in range(len(todo))]
    elif STRIDE:
        J = STRIDE['jobs']; job = a.f0 // STRIDE['ch']; todo = list(range(job, N_, J)); names = [a.f0 + i for i in range(len(todo))]
    else: todo = list(range(a.f0, min(a.f1, N_))); names = todo
    for f, nm in zip(todo, names):
        frame_blur(f); S.render.filepath = os.path.join(a.out, f'f_{nm:05d}.png'); bpy.ops.render.render(write_still=True); print('frame', f, '->', nm, flush=True)

