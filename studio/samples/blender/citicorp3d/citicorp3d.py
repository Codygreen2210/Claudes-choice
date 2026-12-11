# The skyscraper that almost fell: Citicorp Center, New York, 1977-78, one continuous camera. The tower stands on four 9-story stilts at the middle of
# each side (St. Peter's church kept its corner); V-shaped braces carry it down to them; a 400-ton damper block floats on oil in the crown.
# June 1978: a student's call sets the engineer checking corner (quartering) winds: the joints were bolted, not welded. Without power to the
# damper, a toppling storm came once in 16 years. Welders plated 200+ joints at night behind plywood; Hurricane Ella turned out to sea;
# the papers were on strike and the story stayed quiet until 1995.
#   python3 citicorp3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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
TOTAL = VO[-1][1] + 1.6                                  # hold on the tower after the last line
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

# ================================================================ the world: midtown Manhattan round Citicorp (tower centred on the origin, x east, y north, metres),
# the avenues run along y (Lexington at x = -50), the streets along x (53rd at y = -46, 54th at y = +46); a 2000 km map of the coast under it all.
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'props')); import props_bpy as P
P.set_scene_dir(HERE)
SP_ = json.load(open(os.path.join(HERE, 'lines.json')))
def word_t(i, k, end=False):
    """time line i's word k starts (or ends), spread over the line by word length"""
    w = SP_[i].split(); wt = [len(x.strip('.,?!')) + 2.0 for x in w]; a_, b_ = VO[i]
    return a_ + (b_ - a_) * sum(wt[:k + (1 if end else 0)]) / sum(wt)
def word_of(i, word, nth=0, end=False):
    w = [x.strip('.,?!').lower() for x in SP_[i].split()]; ks = [k for k, x in enumerate(w) if x == word.lower()]; return word_t(i, ks[nth], end)

# ---------------------------------------------------------------- story clock (seconds of film)
T_CHURCH = VO[1][0] - 0.2
T_BRACE = VO[2][0]
T_ROOF = VO[3][0]
T_WHITE1 = 0.5 * (VO[3][1] + VO[4][0])          # through the white: from the crown to the engineer's desk
T_CALL = VO[4][0]
T_WIND = word_of(5, 'wind')
T_MATH = word_of(5, 'checked')
T_WHITE2 = 0.5 * (VO[5][1] + VO[6][0])          # into the drawing and out at the real joint
T_BOLT = VO[6][0]
T_GUST = VO[7][0]
T_SNAP = word_of(7, 'snap')
T_TOPPLE = word_of(7, 'topple')
T_POWER = VO[8][0]
T_DARK = word_of(8, 'power')                   # the damper loses power
T_ODDS = word_of(8, 'odds')
T_NIGHT0 = VO[8][1] + 0.3; T_NIGHT1 = VO[9][1]
T_WELD = VO[10][0]
T_PLATES = word_of(10, 'plates')
T_RISE = VO[10][1] + 0.1                       # up off the city to the whole coast
T_ELLA = word_of(11, 'ella')
T_EVAC = word_of(11, 'secret')
T_TURN = VO[12][0]
T_DIVE = word_of(12, 'welding') - 0.4          # back down to the tower
T_TODAY = word_of(12, 'today')
T_STRIKE = VO[13][0] - 0.4
T_CTA = VO[14][0]
print('story', {k: round(v, 2) for k, v in dict(church=T_CHURCH, brace=T_BRACE, roof=T_ROOF, white1=T_WHITE1, wind=T_WIND, math=T_MATH, white2=T_WHITE2, bolt=T_BOLT,
                                                   snap=T_SNAP, topple=T_TOPPLE, dark=T_DARK, odds=T_ODDS, night=T_NIGHT0, weld=T_WELD, rise=T_RISE, ella=T_ELLA, evac=T_EVAC,
                                                   turn=T_TURN, dive=T_DIVE, strike=T_STRIKE, cta=T_CTA, total=TOTAL).items()})

def pbr(pid, scale=1.0, name=None, coord_='Object', tint=None, rough_add=0.0, bump=1.0, boxp=False, rot=None, sat=1.0):
    d = P._dir(pid); m = bpy.data.materials.new(name or pid.split(':', 1)[-1]); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); nt.links.new(coord(nt, coord_), mp.inputs['Vector'])
    if rot: mp.inputs['Rotation'].default_value = rot
    def tex(pats, nc):
        f = P._one(d, *pats)
        if not f: return None
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
        n.projection = 'BOX' if boxp else 'FLAT'; n.projection_blend = 0.3; nt.links.new(mp.outputs[0], n.inputs['Vector']); return n
    c = tex(['*_diff_*.*', '*_Color.*', '*_col_*.*'], False); col = c.outputs['Color'] if c else None
    if col is not None and sat != 1.0:
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; nt.links.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    if col is not None and tint is not None:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        nt.links.new(col, mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1); col = mx.outputs['Result']
    if col is not None: nt.links.new(col, b.inputs['Base Color'])
    r = tex(['*_rough_*.*', '*_Roughness.*'], True)
    if r is None:
        arm = tex(['*_arm_*.*'], True)
        if arm:
            sx_ = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(arm.outputs['Color'], sx_.inputs[0]); r_out = sx_.outputs[1]
            nt.links.new(math_(nt, 'ADD', r_out, rough_add) if rough_add else r_out, b.inputs['Roughness'])
    else: nt.links.new(math_(nt, 'ADD', r.outputs['Color'], rough_add) if rough_add else r.outputs['Color'], b.inputs['Roughness'])
    nmi = tex(['*_nor_gl_*.*', '*_NormalGL.*'], True)
    if nmi:
        nn = nt.nodes.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump; nt.links.new(nmi.outputs['Color'], nn.inputs['Color']); nt.links.new(nn.outputs['Normal'], b.inputs['Normal'])
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

# ---------------------------------------------------------------- distance haze
FOG = [(0.66, 0.72, 0.8), 2600.0]
FOGN = []; FOGE = []
def haze(m):
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    src = next((l.from_socket for l in nt.links if l.to_socket == out.inputs['Surface']), None)
    cd = nt.nodes.new('ShaderNodeCameraData')
    wv = nt.nodes.new('ShaderNodeValue'); wv.outputs[0].default_value = FOG[1]; FOGN.append(wv)
    f = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'EXPONENT', math_(nt, 'DIVIDE', math_(nt, 'MULTIPLY', cd.outputs['View Distance'], -1.0), math_(nt, 'MAXIMUM', wv.outputs[0], 1.0))))
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*FOG[0], 1); em.inputs['Strength'].default_value = 1.0; FOGE.append(em)
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs['Fac']); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface']); return m
def set_fog(col, dist):
    FOG[0] = col; FOG[1] = dist
    for n in FOGN: n.outputs[0].default_value = dist
    for e_ in FOGE: e_.inputs['Color'].default_value = (*col, 1)

# ---------------------------------------------------------------- the sky: a clear summer day, a storm, a dark night (three photo skies, mixed)
wnt = W_.node_tree; wnt.nodes.clear()
_wc = wnt.nodes.new('ShaderNodeTexCoord'); _wm = wnt.nodes.new('ShaderNodeMapping'); wnt.links.new(_wc.outputs['Generated'], _wm.inputs['Vector'])
_wm.inputs['Rotation'].default_value = (0, 0, R(200))
def _envtex(pid):
    n = wnt.nodes.new('ShaderNodeTexEnvironment'); n.image = bpy.data.images.load(P._one(P._dir(pid), '*.hdr', '*.exr'), check_existing=True); wnt.links.new(_wm.outputs[0], n.inputs['Vector']); return n
_day = _envtex('ph:kloofendal_43d_clear_puresky'); _sto = _envtex('ph:kloofendal_overcast_puresky'); _ngt = _envtex('ph:moonless_golf')
_m1 = wnt.nodes.new('ShaderNodeMix'); _m1.data_type = 'RGBA'; wnt.links.new(_day.outputs['Color'], _m1.inputs['A']); wnt.links.new(_sto.outputs['Color'], _m1.inputs['B'])
_ngs = wnt.nodes.new('ShaderNodeMix'); _ngs.data_type = 'RGBA'; _ngs.blend_type = 'MULTIPLY'; _ngs.inputs['Factor'].default_value = 1.0
wnt.links.new(_ngt.outputs['Color'], _ngs.inputs['A']); _ngs.inputs['B'].default_value = (6.0, 6.5, 8.0, 1)          # the night sky lifted to a deep blue
_m2 = wnt.nodes.new('ShaderNodeMix'); _m2.data_type = 'RGBA'; wnt.links.new(_m1.outputs['Result'], _m2.inputs['A']); wnt.links.new(_ngs.outputs['Result'], _m2.inputs['B'])
_wbg = wnt.nodes.new('ShaderNodeBackground'); wnt.links.new(_m2.outputs['Result'], _wbg.inputs['Color'])
_wout = wnt.nodes.new('ShaderNodeOutputWorld'); wnt.links.new(_wbg.outputs[0], _wout.inputs['Surface'])
SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(SUN)
SUN.rotation_euler = (R(42), 0, R(-150)); SUN.data.angle = R(1.0)
NIGHT_K = [0.0]
def sky_set(ks, kn, alt=0.0):
    """ks = 0 clear .. 1 storm, kn = 0 day .. 1 night; alt = camera height (m) for the haze"""
    NIGHT_K[0] = kn
    _m1.inputs['Factor'].default_value = ks; _m2.inputs['Factor'].default_value = kn
    _wbg.inputs['Strength'].default_value = lerp(lerp(1.0, 0.42, ks), 0.12, kn)
    SUN.data.energy = lerp(lerp(3.3, 0.2, ks), 0.0, kn); SUN.data.angle = R(lerp(1.0, 20.0, ks))
    day = tuple(lerp(a_, b_, ks) for a_, b_ in zip((0.66, 0.74, 0.84), (0.24, 0.26, 0.29)))
    col = tuple(lerp(a_, b_, kn) for a_, b_ in zip(day, (0.015, 0.02, 0.035)))
    dist = lerp(lerp(3500.0, 1400.0, ks), 2200.0, kn)
    if alt > 600: dist = max(dist, alt * 7.0)
    if alt > 30000: col = tuple(c_ * lerp(1.0, 0.55, smooth(30000, 400000, alt)) for c_ in col)
    set_fog(col, dist)

# ---------------------------------------------------------------- the ground: streets, sidewalks and the block plazas (one big plane, painted by a shader)
AV_X0, AV_DX, AV_W = -50.0, 190.0, 16.0          # avenues: centre lines, spacing, roadway width
ST_Y0, ST_DY, ST_W = -46.0, 92.0, 12.0           # streets
M_GROUND = mat('ground', (0.3, 0.3, 0.3), 0.85)
_gnt = M_GROUND.node_tree; _gb = bsdf(M_GROUND); _gco = coord(_gnt, 'Object'); _gs = sepz(_gnt, _gco)
def _dist_line(v, c0, d):
    return math_(_gnt, 'MULTIPLY', math_(_gnt, 'ABSOLUTE', math_(_gnt, 'SUBTRACT', math_(_gnt, 'FRACT', math_(_gnt, 'ADD', math_(_gnt, 'DIVIDE', math_(_gnt, 'SUBTRACT', v, c0), d), 0.5)), 0.5)), d)
_dax = _dist_line(_gs.outputs['X'], AV_X0, AV_DX); _dst = _dist_line(_gs.outputs['Y'], ST_Y0, ST_DY)
_road = math_(_gnt, 'MAXIMUM', math_(_gnt, 'LESS_THAN', _dax, AV_W / 2), math_(_gnt, 'LESS_THAN', _dst, ST_W / 2))
_walk = math_(_gnt, 'MAXIMUM', math_(_gnt, 'LESS_THAN', _dax, AV_W / 2 + 5.0), math_(_gnt, 'LESS_THAN', _dst, ST_W / 2 + 4.5))
_curb = math_(_gnt, 'SUBTRACT', _walk, _road)
_asph = tnoise(_gnt, _gco, 0.9, 6.0, 0.0); _slab = tnoise(_gnt, _gco, 0.25, 3.0, 0.0)
_cola = mixc(_gnt, _asph, (0.05, 0.05, 0.052), (0.085, 0.083, 0.08))
_colw = mixc(_gnt, _slab, (0.36, 0.35, 0.33), (0.44, 0.43, 0.41))
_colb = mixc(_gnt, _slab, (0.42, 0.40, 0.37), (0.5, 0.48, 0.45))         # the plazas: pale stone
# lane paint: white dashes 3 m long every 9 m along each avenue (at -3.5, +3.5) and down each street's middle
_ax = math_(_gnt, 'SUBTRACT', math_(_gnt, 'MULTIPLY', math_(_gnt, 'SUBTRACT', math_(_gnt, 'FRACT', math_(_gnt, 'ADD', math_(_gnt, 'DIVIDE', math_(_gnt, 'SUBTRACT', _gs.outputs['X'], AV_X0), AV_DX), 0.5)), 0.5), AV_DX), 0.0)
_lane = math_(_gnt, 'MULTIPLY', math_(_gnt, 'LESS_THAN', math_(_gnt, 'ABSOLUTE', math_(_gnt, 'SUBTRACT', math_(_gnt, 'ABSOLUTE', _ax), 3.0)), 0.08),
              math_(_gnt, 'LESS_THAN', math_(_gnt, 'FRACT', math_(_gnt, 'DIVIDE', _gs.outputs['Y'], 9.0)), 0.33))
_lane = math_(_gnt, 'MULTIPLY', _lane, math_(_gnt, 'LESS_THAN', _dax, AV_W / 2))
_slane = math_(_gnt, 'MULTIPLY', math_(_gnt, 'MULTIPLY', math_(_gnt, 'LESS_THAN', _dst, 0.08), math_(_gnt, 'LESS_THAN', math_(_gnt, 'FRACT', math_(_gnt, 'DIVIDE', _gs.outputs['X'], 9.0)), 0.33)),
               math_(_gnt, 'GREATER_THAN', _dax, AV_W / 2 + 5.0))
_paint = math_(_gnt, 'MINIMUM', math_(_gnt, 'ADD', _lane, _slane), 1.0)
_c = mixc(_gnt, _walk, _colb, _colw); _c = mixc(_gnt, _road, _c, _cola); _c = mixc(_gnt, _paint, _c, (0.6, 0.6, 0.58))
_gnt.links.new(_c, _gb.inputs['Base Color'])
_gnt.links.new(mixc(_gnt, _road, (0.7, 0.7, 0.7, 1), (0.92, 0.92, 0.92, 1)), _gb.inputs['Roughness'])
haze(M_GROUND)
GROUND = prim('plane', 'ground', M_GROUND, size=6000.0)
CURBS = []                                       # curbs: a low step at the sidewalk edges near the tower (seen at street level)
M_CURB = mat('curb', (0.4, 0.39, 0.37), 0.8); haze(M_CURB)
for x_ in (AV_X0 - AV_W / 2 - 0.15, AV_X0 + AV_W / 2 + 0.15):
    CURBS.append(box('curb_av%d' % x_, (0.3, 600, 0.16), (x_, 0, 0.08), M_CURB))
for y_ in (ST_Y0 - ST_W / 2 - 0.15, ST_Y0 + ST_W / 2 + 0.15, ST_Y0 + ST_DY - ST_W / 2 - 0.15, ST_Y0 + ST_DY + ST_W / 2 + 0.15):
    CURBS.append(box('curb_st%d' % y_, (600, 0.3, 0.16), (100, y_, 0.08), M_CURB))

# ---------------------------------------------------------------- the coast under it all (seen from high up): a 2000 km photo-like map, 0.4 m below the street
M_REGION = mat('region', (0.1, 0.1, 0.1), 0.7)
_rnt = M_REGION.node_tree; _rb = bsdf(M_REGION)
_ri = _rnt.nodes.new('ShaderNodeTexImage'); _ri.image = bpy.data.images.load(os.path.join(HERE, 'region.png')); _ri.extension = 'EXTEND'
_rmp = _rnt.nodes.new('ShaderNodeMapping'); _rmp.inputs['Scale'].default_value = (1 / 2.0e6, 1 / 2.0e6, 1); _rmp.inputs['Location'].default_value = (0.5, 0.5, 0)
_rnt.links.new(coord(_rnt, 'Object'), _rmp.inputs['Vector']); _rnt.links.new(_rmp.outputs[0], _ri.inputs['Vector'])
_rnt.links.new(mixc(_rnt, 1.0, _ri.outputs['Color'], (0.55, 0.55, 0.6)), _rb.inputs['Base Color']); _rnt.nodes[-1].blend_type = 'MULTIPLY'
_seak = math_(_rnt, 'LESS_THAN', sepz(_rnt, _ri.outputs['Color']).outputs['Z'], 0.0)        # (kept simple: one roughness)
haze(M_REGION)
REGION = prim('plane', 'region', M_REGION, loc=(0, 0, -0.4), size=4.0e6)
REGION.visible_shadow = False

# ---------------------------------------------------------------- the city: blocks of older towers round the plaza (one merged mesh, a window-grid shader)
M_BLD = mat('bld', (0.5, 0.48, 0.45), 0.75)
_bnt = M_BLD.node_tree; _bb = bsdf(M_BLD)
_bco = coord(_bnt, 'Object'); _bs = sepz(_bnt, _bco)
_bgeo = _bnt.nodes.new('ShaderNodeNewGeometry'); _bn = sepz(_bnt, _bgeo.outputs['Normal'])
_battr = _bnt.nodes.new('ShaderNodeAttribute'); _battr.attribute_name = 'bcol'
_brnd = _bnt.nodes.new('ShaderNodeAttribute'); _brnd.attribute_name = 'brnd'
_side = math_(_bnt, 'GREATER_THAN', math_(_bnt, 'ABSOLUTE', _bn.outputs['X']), 0.5)
_u = mixc(_bnt, _side, _bs.outputs['X'], _bs.outputs['Y'])
_usep = sepz(_bnt, _u).outputs['X']
_wpitch = math_(_bnt, 'ADD', 2.2, math_(_bnt, 'MULTIPLY', _brnd.outputs['Fac'], 1.4))
_wu = math_(_bnt, 'LESS_THAN', math_(_bnt, 'FRACT', math_(_bnt, 'DIVIDE', _usep, _wpitch)), 0.55)
_wz = math_(_bnt, 'LESS_THAN', math_(_bnt, 'FRACT', math_(_bnt, 'DIVIDE', _bs.outputs['Z'], 3.6)), 0.5)
_vert = math_(_bnt, 'LESS_THAN', math_(_bnt, 'ABSOLUTE', _bn.outputs['Z']), 0.5)
_win = math_(_bnt, 'MULTIPLY', math_(_bnt, 'MULTIPLY', _wu, _wz), math_(_bnt, 'MULTIPLY', _vert, math_(_bnt, 'GREATER_THAN', _bs.outputs['Z'], 4.0)))
_bcol = mixc(_bnt, _win, _battr.outputs['Color'], (0.035, 0.045, 0.055))
_bnt.links.new(_bcol, _bb.inputs['Base Color'])
_bnt.links.new(mixc(_bnt, _win, (0.8, 0.8, 0.8, 1), (0.12, 0.12, 0.12, 1)), _bb.inputs['Roughness'])
# night: a share of the windows lit warm (one random per window cell and building)
_cell = _bnt.nodes.new('ShaderNodeCombineXYZ')
_bnt.links.new(math_(_bnt, 'FLOOR', math_(_bnt, 'DIVIDE', _usep, _wpitch)), _cell.inputs['X'])
_bnt.links.new(math_(_bnt, 'FLOOR', math_(_bnt, 'DIVIDE', _bs.outputs['Z'], 3.6)), _cell.inputs['Y'])
_bnt.links.new(math_(_bnt, 'MULTIPLY', _brnd.outputs['Fac'], 91.0), _cell.inputs['Z'])
_wn = _bnt.nodes.new('ShaderNodeTexWhiteNoise'); _wn.noise_dimensions = '3D'; _bnt.links.new(_cell.outputs[0], _wn.inputs['Vector'])
BLD_LIT = _bnt.nodes.new('ShaderNodeValue'); BLD_LIT.outputs[0].default_value = 0.0
_lit = math_(_bnt, 'MULTIPLY', math_(_bnt, 'MULTIPLY', _win, math_(_bnt, 'LESS_THAN', _wn.outputs['Value'], 0.32)), BLD_LIT.outputs[0])
_bnt.links.new(mixc(_bnt, _wn.outputs['Value'], (1.0, 0.78, 0.5), (0.9, 0.92, 1.0)), _bb.inputs['Emission Color'])
_bnt.links.new(math_(_bnt, 'MULTIPLY', _lit, 3.0), _bb.inputs['Emission Strength'])
haze(M_BLD)
_PALETTE = [(0.36, 0.3, 0.24), (0.3, 0.22, 0.17), (0.45, 0.42, 0.37), (0.25, 0.18, 0.15), (0.3, 0.31, 0.33), (0.42, 0.38, 0.32), (0.2, 0.17, 0.15), (0.48, 0.46, 0.42)]
def build_city(sight):
    """the blocks of older towers; any building a camera sight line passes through is cut down below the line (so nothing blocks or swallows the camera)"""
    rng_ = random.Random(7); bl = []
    for ia in range(-7, 8):
        for js in range(-16, 17):
            bx0 = AV_X0 + ia * AV_DX + AV_W / 2 + 5.0; bx1 = AV_X0 + (ia + 1) * AV_DX - AV_W / 2 - 5.0
            by0 = ST_Y0 + js * ST_DY + ST_W / 2 + 4.5; by1 = ST_Y0 + (js + 1) * ST_DY - ST_W / 2 - 4.5
            cx = 0.5 * (bx0 + bx1); cy = 0.5 * (by0 + by1); dist = math.hypot(cx, cy)
            if dist > 1500: continue
            if ia == 0 and js == 0:                      # the Citicorp block: the plaza, the tower, the church, and a low building at the east end
                bl.append([52.0, by0 + 2, bx1, by1 - 2, 30.0, (0.62, 0.6, 0.58), 0.2]); continue
            nb = rng_.choice((2, 3, 3, 4)); cuts = sorted(rng_.uniform(0.2, 0.8) for _ in range(nb - 1)); xs = [bx0] + [lerp(bx0, bx1, c_) for c_ in cuts] + [bx1]
            for k in range(nb):
                hs = rng_.random(); h = 18 + 60 * hs ** 2 + (140 * rng_.random() ** 3 if dist < 900 else 0.0)
                if dist > 1000: h *= 0.8
                bl.append([xs[k] + 0.4, by0, xs[k + 1] - 0.4, by1, h, rng_.choice(_PALETTE), rng_.random()])
    cut = 0
    for b_ in bl:
        x0, y0, x1, y1 = b_[:4]
        for (p, q) in sight:
            for i in range(41):
                c_ = p.lerp(q, i / 40)
                if x0 - 4 < c_.x < x1 + 4 and y0 - 4 < c_.y < y1 + 4 and c_.z < b_[4] * (1.6 if b_[4] > 70 else 1.0) + 2:
                    nh = max(8.0, c_.z - 6.0)
                    if nh < b_[4]: b_[4] = nh; cut += 1
    _bv.clear(); _bf.clear(); _bc.clear(); _br.clear()
    for b_ in bl: _bld(*b_)
    me = bpy.data.meshes.new('city'); me.from_pydata(_bv, [], _bf); me.validate(); me.update()
    ca = me.color_attributes.new('bcol', 'FLOAT_COLOR', 'CORNER'); ra = me.attributes.new('brnd', 'FLOAT', 'CORNER')
    for p_ in me.polygons:
        for li_ in p_.loop_indices: ca.data[li_].color = (*_bc[p_.index], 1.0); ra.data[li_].value = _br[p_.index]
    CITY.data = me; CITY.data.materials.append(M_BLD)
    print('city', len(bl), 'buildings,', cut, 'cut down for the camera')
    return bl
_bv = []; _bf = []; _bc = []; _br = []
def _bld(x0, y0, x1, y1, h, col, rnd):
    i0 = len(_bv)
    for z_ in (0.0, h):
        for (x_, y_) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): _bv.append((x_, y_, z_))
    for f_ in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
        _bf.append(tuple(i0 + k for k in f_)); _bc.append(col); _br.append(rnd)
    if h > 70 and rnd > 0.35:                          # a setback tower on top of the tall ones (the 1920s-30s midtown look)
        dx, dy = (x1 - x0) * 0.18, (y1 - y0) * 0.18; h2 = h * (0.25 + 0.3 * rnd); i0 = len(_bv)
        for z_ in (h, h + h2):
            for (x_, y_) in ((x0 + dx, y0 + dy), (x1 - dx, y0 + dy), (x1 - dx, y1 - dy), (x0 + dx, y1 - dy)): _bv.append((x_, y_, z_))
        for f_ in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
            _bf.append(tuple(i0 + k for k in f_)); _bc.append(col); _br.append(rnd)
CITY = obj('city', bpy.data.meshes.new('city0'))
REGION_ONLY = [CITY, GROUND] + CURBS                 # hidden when the camera is far up (only the map is drawn)
# ================================================================ Citicorp Center: 48 m square, 59 floors, on four 35 m (114 ft, nine-story) stilts at the middle of each side and a central
# core; the top slopes 45 degrees to the south (279 m at the north edge). Six tiers of V braces on each face (each 8 floors, 30.4 m) carry the loads down
# to the mid-side columns. In an 'x-ray' the silver skin fades and the steel shows. Built round the origin, faces at x, y = +-24.
TW = 24.0; Z0 = 35.0; FLH = 3.8; NFL = 56
def roof_z(y): return 255.0 + y                  # the 45-degree crown
TIER = 8 * FLH; NTIER = 6
XRAY = {'k': 0.0}

# ---------------------------------------------------------------- the skin: silver aluminium bands and dark ribbon windows; 'xray' (object property) fades it
def skin_mat(name, roof=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = bsdf(m); m.blend_method = 'BLEND'
    co = coord(nt, 'Object'); s = sepz(nt, co)
    band = math_(nt, 'LESS_THAN', math_(nt, 'FRACT', math_(nt, 'DIVIDE', math_(nt, 'SUBTRACT', s.outputs['Z'], Z0), FLH)), 0.47)
    if roof: band = math_(nt, 'MULTIPLY', band, 0.0)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); gn = sepz(nt, geo.outputs['Normal'])
    side = math_(nt, 'GREATER_THAN', math_(nt, 'ABSOLUTE', gn.outputs['X']), 0.5)
    u = sepz(nt, mixc(nt, side, s.outputs['X'], s.outputs['Y'])).outputs['X']
    mull = math_(nt, 'LESS_THAN', math_(nt, 'FRACT', math_(nt, 'DIVIDE', u, 1.52)), 0.05)        # thin mullions across the window bands
    glass = math_(nt, 'MULTIPLY', band, math_(nt, 'SUBTRACT', 1.0, mull))
    alu = mixc(nt, tnoise(nt, co, 0.08, 3.0, 0.0), (0.62, 0.63, 0.64), (0.7, 0.71, 0.72))
    nt.links.new(mixc(nt, glass, alu, (0.03, 0.04, 0.05)), b.inputs['Base Color'])
    nt.links.new(mixc(nt, glass, (0.85, 0.85, 0.85, 1), (1.0, 1.0, 1.0, 1)), b.inputs['Metallic'])
    nt.links.new(mixc(nt, glass, (0.32, 0.32, 0.32, 1), (0.06, 0.06, 0.06, 1)), b.inputs['Roughness'])
    # night: the window bands lit in patches (offices); SKIN_K = brightness, SKIN_S = share of offices lit
    k_ = nt.nodes.new('ShaderNodeValue'); k_.outputs[0].default_value = 0.0; s_ = nt.nodes.new('ShaderNodeValue'); s_.outputs[0].default_value = 0.3
    SKIN_K.append(k_); SKIN_S.append(s_)
    cell = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(math_(nt, 'FLOOR', math_(nt, 'DIVIDE', u, 3.05)), cell.inputs['X'])
    nt.links.new(math_(nt, 'FLOOR', math_(nt, 'DIVIDE', s.outputs['Z'], FLH)), cell.inputs['Y']); nt.links.new(gn.outputs['X'], cell.inputs['Z'])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell.outputs[0], wn.inputs['Vector'])
    lit = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', glass, math_(nt, 'LESS_THAN', wn.outputs['Value'], s_.outputs[0])), k_.outputs[0])
    b.inputs['Emission Color'].default_value = (1.0, 0.86, 0.62, 1); nt.links.new(math_(nt, 'MULTIPLY', lit, 1.4), b.inputs['Emission Strength'])
    # x-ray: mix to clear, keeping a faint blue edge
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = next(l.from_socket for l in nt.links if l.to_socket == out.inputs['Surface'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.2
    edge = nt.nodes.new('ShaderNodeEmission'); edge.inputs['Color'].default_value = (0.45, 0.7, 1.0, 1); edge.inputs['Strength'].default_value = 1.1
    ghost = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(math_(nt, 'MULTIPLY', lw.outputs['Facing'], 0.35), ghost.inputs['Fac']); nt.links.new(tr.outputs[0], ghost.inputs[1]); nt.links.new(edge.outputs[0], ghost.inputs[2])
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(objattr(nt, 'xray'), mx.inputs['Fac']); nt.links.new(src, mx.inputs[1]); nt.links.new(ghost.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m
SKIN_K = []; SKIN_S = []
M_SKIN = skin_mat('skin'); haze(M_SKIN)
M_ROOF = skin_mat('crown', roof=True); haze(M_ROOF)
def skin_lit(k, share=0.3):
    """k = how bright the lit offices are (0 by day), share = how many are lit"""
    for v in SKIN_K: v.outputs[0].default_value = k
    for v in SKIN_S: v.outputs[0].default_value = share

# the body: a box with the sloped top (two materials: walls, crown)
_tv = [(-TW, -TW, Z0), (TW, -TW, Z0), (TW, TW, Z0), (-TW, TW, Z0), (-TW, -TW, roof_z(-TW)), (TW, -TW, roof_z(-TW)), (TW, TW, roof_z(TW)), (-TW, TW, roof_z(TW))]
_tf = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
BODY_T = mesh('tower', _tv, _tf, M_SKIN, smooth_=False); BODY_T.data.materials.append(M_ROOF); BODY_T.data.polygons[5].material_index = 1
BODY_T['xray'] = 0.0
# the stilts (silver, 7.3 m square, at the middle of each side) and the core under the tower (dark glass lobby round a stone core)
M_STILT = mat('stilt', (0.66, 0.67, 0.68), 0.3, 0.9); noisy(M_STILT, 0.6, 0.06, 0.05); haze(M_STILT)
STILTS = []
for (cx_, cy_) in ((TW - 3.65, 0), (-TW + 3.65, 0), (0, TW - 3.65), (0, -TW + 3.65)):
    STILTS.append(box('stilt', (7.3, 7.3, Z0), (cx_, cy_, Z0 / 2), M_STILT, bv=0.15))
M_LOBBY = mat('lobby', (0.02, 0.025, 0.03), 0.05, 0.6); haze(M_LOBBY)
M_CORE = mat('core', (0.55, 0.53, 0.5), 0.6); noisy(M_CORE, 2.0, 0.1, 0.05); haze(M_CORE)
CORE_B = box('core_base', (17, 17, Z0), (0, 0, Z0 / 2), M_CORE)
LOBBY = box('lobby', (21, 21, 6.0), (0, 0, 3.0), M_LOBBY)
M_SOFFIT = mat('soffit', (0.6, 0.6, 0.6), 0.4, 0.8); haze(M_SOFFIT)
SOFFIT = box('soffit', (2 * TW - 0.2, 2 * TW - 0.2, 0.4), (0, 0, Z0 - 0.2), M_SOFFIT)

# ---------------------------------------------------------------- the steel (shown in the x-ray): V braces, the mid-side masts, corner posts, floor slabs, the core
M_STEEL = mat('steel', (0.62, 0.12, 0.05), 0.45, 0.3, emit=(1.0, 0.25, 0.08), estr=0.0); haze(M_STEEL)
M_JOINT = mat('joint', (0.25, 0.08, 0.05), 0.4, 0.4); haze(M_JOINT)
M_SLAB = emis_mix('slab', (0.5, 0.75, 1.0), 0.25, 'xray')
def face_pt(f, u, z, inset=1.0):
    """face f (0 south -y, 1 east +x, 2 north +y, 3 west -x): u runs left to right seen from outside"""
    if f == 0: return V3(u, -TW + inset, z)
    if f == 1: return V3(TW - inset, u, z)
    if f == 2: return V3(-u, TW - inset, z)
    return V3(-TW + inset, -u, z)
def beam_verts(p, q, w, vs, fs):
    """a square beam from p to q (w wide), appended to the vs/fs lists"""
    d = (q - p).normalized(); up = V3(0, 0, 1) if abs(d.z) < 0.95 else V3(1, 0, 0); a_ = d.cross(up).normalized() * w / 2; b_ = d.cross(a_).normalized() * w / 2
    i0 = len(vs)
    for e in (p, q):
        for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)): vs.append(tuple(e + a_ * sa + b_ * sb))
    for f_ in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)): fs.append(tuple(i0 + k for k in f_))
_sv = []; _sf = []; _jv = []; _jf = []
JOINTS = []                                      # every joint: (face, tier, side, t, world point, direction)
for f in range(4):
    for k in range(NTIER):
        zb = Z0 + k * TIER; zt = zb + TIER
        for side in (-1, 1):
            p = face_pt(f, side * TW * 0.97, zt); q = face_pt(f, 0.0, zb); beam_verts(p, q, 1.3, _sv, _sf)
            d = (q - p).normalized()
            for t in (0.0, 0.25, 0.5, 0.75):
                c_ = p.lerp(q, t + (0.04 if t == 0 else 0)); beam_verts(c_ - d * 1.1, c_ + d * 1.1, 1.75, _jv, _jf); JOINTS.append((f, k, side, t, c_, d))
        beam_verts(face_pt(f, 0.0, zb), face_pt(f, 0.0, zt), 1.6, _sv, _sf)             # the mast column up the middle of the face
        for side in (-1, 1): beam_verts(face_pt(f, side * TW * 0.97, zb), face_pt(f, side * TW * 0.97, zt), 0.9, _sv, _sf)    # corner posts
_mst = bpy.data.meshes.new('steel'); _mst.from_pydata(_sv, [], _sf); _mst.update(); STEEL = obj('steel', _mst, M_STEEL)
_mjt = bpy.data.meshes.new('joints'); _mjt.from_pydata(_jv, [], _jf); _mjt.update(); JOINTS_O = obj('joints', _mjt, M_JOINT)
print('joints', len(JOINTS))
_lv = []; _lf = []
for i in range(NFL + 1):
    z_ = Z0 + i * FLH
    if z_ > roof_z(-TW): break
    i0 = len(_lv)
    for (x_, y_) in ((-TW + 0.3, -TW + 0.3), (TW - 0.3, -TW + 0.3), (TW - 0.3, TW - 0.3), (-TW + 0.3, TW - 0.3)): _lv.append((x_, y_, z_))
    _lf.append((i0, i0 + 1, i0 + 2, i0 + 3))
_msl = bpy.data.meshes.new('slabs'); _msl.from_pydata(_lv, [], _lf); _msl.update(); SLABS = obj('slabs', _msl, M_SLAB); SLABS['xray'] = 0.0
for _a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(SLABS, _a, False)
CORE_UP = box('core_up', (17, 17, 190.0), (0, 0, Z0 + 95.0), M_CORE)        # (stops below the damper room)
STEEL_SET = [STEEL, JOINTS_O, SLABS, CORE_UP]

# ---------------------------------------------------------------- the damper in the crown: a 410-ton concrete block (8.8 x 8.8 x 2.4 m) on a film of oil,
# held by two big pistons; a power cabinet with green lamps (red when the power fails)
DAMP_C = V3(0, 3.0, 236.0)
M_CONC = pbr('ph:granite_wall', 0.9, 'damper', tint=(0.55, 0.55, 0.55), boxp=True, sat=0.0)
M_OIL = mat('oil', (0.35, 0.2, 0.03), 0.02, coat=1.0, emit=(1.0, 0.6, 0.15), estr=0.6); M_PIST = mat('piston', (0.75, 0.76, 0.78), 0.15, 1.0)
M_LAMPG = emis('lamp_g', (0.2, 1.0, 0.3), 6.0); M_LAMPR = emis('lamp_r', (1.0, 0.1, 0.05), 6.0); M_LAMPO = mat('lamp_off', (0.05, 0.05, 0.05), 0.3)
M_CAB = mat('cabinet', (0.32, 0.35, 0.3), 0.5, 0.4); M_CABLE = mat('cable', (0.02, 0.02, 0.02), 0.5); M_CABLEG = emis('cable_glow', (0.3, 0.9, 1.0), 5.0)
M_DFLOOR = mat('dampfloor', (0.12, 0.13, 0.14), 0.6, 0.5)
DAMP_ROOM = box('damp_floor', (20, 20, 0.6), DAMP_C - V3(0, 0, 1.75), M_DFLOOR)
OILP = box('oil', (11.0, 11.0, 0.1), DAMP_C - V3(0, 0, 1.4), M_OIL)
DAMPER = box('damper_block', (8.8, 8.8, 2.4), DAMP_C - V3(0, 0, 0.18), M_CONC, bv=0.05)
PISTONS = []
for s in (-1, 1):
    PISTONS.append(prim('cylinder', 'piston%d' % s, M_PIST, loc=DAMP_C + V3(s * 6.5, 0, 0), rot=(0, R(90), 0), radius=0.45, depth=4.2, vertices=20))
    box('piston_wall%d' % s, (0.8, 3.0, 3.6), DAMP_C + V3(s * 8.9, 0, 0.4), M_CORE)
CAB = box('cabinet', (2.0, 1.0, 3.0), DAMP_C + V3(-6.0, -6.5, 0.0), M_CAB, bv=0.03)
LAMPS = [prim('uv_sphere', 'lamp%d' % i, M_LAMPG, loc=DAMP_C + V3(-6.6 + 0.4 * i, -7.02, 0.9), segments=12, ring_count=8, radius=0.12) for i in range(4)]
CABLE_PTS = [DAMP_C + V3(-6.0, -6.4, 1.5), DAMP_C + V3(-6.0, -5.0, 2.2), DAMP_C + V3(-3.0, -2.5, 2.0), DAMP_C + V3(-0.5, -1.0, 1.05)]
CABLE = tube('cable', [CABLE_PTS[0].lerp(CABLE_PTS[1], 0)] + [p for p in CABLE_PTS], 0.12, M_CABLEG, seg=10)
DAMP_SET = [DAMP_ROOM, OILP, DAMPER, CAB, CABLE] + PISTONS + LAMPS + [o for o in S.objects if o.name.startswith('piston_wall')]
def damper_set(t, power, on):
    for o in DAMP_SET: o.hide_render = not on
    if not on: return
    sw = 0.45 * math.sin(2 * math.pi * t / 6.8) * power + 0.0             # the block slides back and forth (the tower's sway the other way)
    DAMPER.location = DAMP_C - V3(0, 0, 0.18) + V3(sw, 0, 0)
    for s, pp in zip((-1, 1), PISTONS): pp.location = DAMP_C + V3(s * 6.5 + sw * 0.5, 0, 0)
    for l_ in LAMPS: l_.material_slots[0].material = M_LAMPG if power > 0.5 else M_LAMPR
    CABLE.material_slots[0].material = M_CABLEG if power > 0.5 else M_CABLE

# ---------------------------------------------------------------- St. Peter's church: a granite block with a sharp sloped roof, under the south-west corner
M_GRAN = pbr('ph:granite_wall', 0.45, 'granite', tint=(0.62, 0.62, 0.64), boxp=True, sat=0.3); haze(M_GRAN)
_cv = [(-37, -35, 0), (-11, -35, 0), (-11, -11, 0), (-37, -11, 0), (-37, -35, 9), (-11, -35, 11), (-11, -11, 25), (-37, -11, 13)]
CHURCH = mesh('church', _cv, [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], M_GRAN, smooth_=False)
M_CGL = mat('church_glass', (0.04, 0.05, 0.06), 0.05, 0.5); haze(M_CGL)
box('church_slit', (0.3, 2.2, 16.0), (-10.9, -18.0, 9.0), M_CGL)
box('church_slit2', (2.2, 0.3, 7.0), (-20.0, -35.05, 4.5), M_CGL)
M_CROSS = mat('cross', (0.75, 0.76, 0.78), 0.2, 1.0); haze(M_CROSS)
box('cross_v', (0.35, 0.35, 4.0), (-12.5, -12.5, 26.6), M_CROSS); box('cross_h', (2.0, 0.35, 0.35), (-12.5, -12.5, 27.6), M_CROSS)
# ================================================================ late-1970s New York traffic: boxy sedans and yellow cabs (no badges), built facing +x, wheels on z = 0
M_CHROME = mat('chrome', (0.85, 0.86, 0.88), 0.15, 1.0); haze(M_CHROME)
M_TIRE = mat('tire', (0.03, 0.03, 0.03), 0.75); haze(M_TIRE)
M_CGLASS = mat('carglass', (0.05, 0.06, 0.07), 0.05, 0.3, coat=1.0); haze(M_CGLASS)
M_TAIL = mat('taillamp', (0.5, 0.02, 0.02), 0.3, emit=(1.0, 0.05, 0.02), estr=0.0)
M_HEADL = mat('headlamp', (0.9, 0.9, 0.85), 0.08, emit=(1.0, 0.95, 0.85), estr=0.0)
M_TOPSIGN = mat('cabsign', (0.95, 0.92, 0.85), 0.4, emit=(1.0, 0.9, 0.7), estr=0.0)
def car(name, col, cab=False):
    root = empty(name); paint = mat(name + '_paint', col, 0.3, 0.15, coat=0.8); haze(paint)
    L_, W_, H1 = 5.3, 1.95, 0.95
    box(name + '_body', (L_, W_, 0.62), (0, 0, 0.62), paint, bv=0.08, parent=root)
    box(name + '_hood', (1.7, W_ - 0.05, 0.12), (1.75, 0, 0.94), paint, bv=0.04, parent=root)
    box(name + '_trunk', (1.2, W_ - 0.05, 0.12), (-2.0, 0, 0.94), paint, bv=0.04, parent=root)
    cabin = box(name + '_cabin', (2.4, W_ - 0.16, 0.56), (-0.25, 0, 1.25), M_CGLASS, bv=0.08, parent=root)
    box(name + '_roof', (2.0, W_ - 0.12, 0.08), (-0.3, 0, 1.55), paint, bv=0.03, parent=root)
    for s in (-1, 1):
        for px_ in (0.92, -0.25, -1.42): box(f'{name}_pil{px_}{s}', (0.12, 0.06, 0.5), (px_, s * (W_ / 2 - 0.09), 1.27), paint, parent=root)
    for bx in (2.7, -2.7): box(f'{name}_bump{bx}', (0.14, W_ + 0.04, 0.16), (bx, 0, 0.42), M_CHROME, bv=0.03, parent=root)
    box(name + '_grille', (0.05, 1.3, 0.28), (2.66, 0, 0.72), M_CHROME, parent=root)
    for s in (-1, 1):
        box(f'{name}_hl{s}', (0.05, 0.3, 0.2), (2.67, s * 0.78, 0.72), M_HEADL, parent=root)
        box(f'{name}_tl{s}', (0.05, 0.4, 0.16), (-2.66, s * 0.72, 0.74), M_TAIL, parent=root)
    for wx in (1.65, -1.6):
        for s in (-1, 1):
            prim('cylinder', f'{name}_tire{wx}{s}', M_TIRE, root, loc=(wx, s * 0.86, 0.34), rot=(R(90), 0, 0), radius=0.34, depth=0.24, vertices=24)
            prim('cylinder', f'{name}_hub{wx}{s}', M_CHROME, root, loc=(wx, s * 0.985, 0.34), rot=(R(90), 0, 0), radius=0.16, depth=0.02, vertices=16)
    if cab:
        box(name + '_sign', (0.25, 0.9, 0.24), (-0.3, 0, 1.72), M_TOPSIGN, bv=0.03, parent=root)
        box(name + '_stripe', (L_ - 0.2, W_ + 0.01, 0.06), (0, 0, 0.82), mat(name + '_chk', (0.03, 0.03, 0.03), 0.4), parent=root)
    return root
_CC = [((0.95, 0.66, 0.05), True), ((0.95, 0.66, 0.05), True), ((0.28, 0.17, 0.08), False), ((0.95, 0.66, 0.05), True), ((0.62, 0.58, 0.45), False),
       ((0.3, 0.32, 0.16), False), ((0.95, 0.66, 0.05), True), ((0.35, 0.06, 0.05), False), ((0.1, 0.14, 0.28), False), ((0.95, 0.66, 0.05), True),
       ((0.72, 0.7, 0.66), False), ((0.95, 0.66, 0.05), True)]
CARS = [car('car%d' % i, c_, cb) for i, (c_, cb) in enumerate(_CC)]
CAR_PARTS = {c.name: [c] + list(c.children_recursive) for c in CARS}
def car_show(c, on):
    for o in CAR_PARTS[c.name]: o.hide_render = not on
# routes: Lexington Avenue runs one way south (-y) past the tower; 53rd Street runs one way east (+x) at the south side of the plaza
_LEXL = [AV_X0 - 4.6, AV_X0 - 1.5, AV_X0 + 1.5, AV_X0 + 4.6]
CAR_RUN = []
for i, c in enumerate(CARS):
    if i < 8: CAR_RUN.append(('lex', _LEXL[i % 4], 70.0 + 47.0 * i + (13.0 if i % 2 else 0.0), lerp(11.0, 14.5, h1(i))))
    else: CAR_RUN.append(('st53', ST_Y0 + (-2.2 if i % 2 else 2.2), -260.0 + 58.0 * (i - 8), lerp(9.0, 12.0, h1(i + 5))))
CAR_RUN[0] = ('lex', AV_X0 + 4.6, -66.0, 13.5)
CAR_RUN[1] = ('lex', AV_X0 + 1.5, -30.0, 12.0)          # the cab that sweeps past the camera in the first second
def car_mat(i, t):
    kind, lane, s0, v = CAR_RUN[i]
    if kind == 'lex':
        y = s0 - v * t; y = (y + 420.0) % 840.0 - 420.0 if i else y
        return Matrix.Translation((lane, y, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')
    x = s0 + v * t; x = (x + 420.0) % 840.0 - 420.0
    return Matrix.Translation((x, lane, 0.0))
def cars_frame(t, on, night):
    for i, c in enumerate(CARS):
        car_show(c, on)
        if on: c.matrix_world = car_mat(i, t)
    M_HEADL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8.0 * night
    M_TAIL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4.0 * night
    M_TOPSIGN.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.0 * night
# ================================================================ the engineer (a 1978 suit, on the phone at his drafting table) and a night welder (work jacket, gloves,
# a welding hood): the house MakeHuman man, posed on his rig and BAKED into meshes; each frame swaps in the right one. He faces -Y in his own space.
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
def retint(m, col, keep=0.35, rough=0.9, sheen=0.4):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
    src = lk.from_socket if lk else None
    bw = nt.nodes.new('ShaderNodeRGBToBW'); mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - keep; mr.inputs['To Max'].default_value = 1.0 + keep * 0.3
    if src: nt.links.new(src, bw.inputs['Color']); nt.links.new(bw.outputs['Val'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mul.inputs['A'])
    else: mul.inputs['A'].default_value = (1, 1, 1, 1)
    mul.inputs['B'].default_value = (*col, 1); nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Tint'].default_value = (*col, 1)
    return m
for m_ in SUIT.data.materials: retint(m_, (0.16, 0.14, 0.12), 0.3)        # brown suit trousers
# a suit coat (his own upper body and arms pushed out, not the hands or head) and leather shoes (his feet pushed out): from the Flannan man
RB = RIG.data.bones
def _desc(bn):
    out = {bn}
    for c_ in RB[bn].children: out |= _desc(c_.name)
    return out
_vgn = {g.index: g.name for g in BODY.vertex_groups}
_HEADB = _desc('neck01'); _HANDB = set(); _FOOTB = set()
for s_ in ('L', 'R'): _HANDB |= _desc('wrist.' + s_)
for b_ in RB:
    if b_.name.startswith('foot.') or (b_.name.startswith('toe')): _FOOTB |= _desc(b_.name)
def _wsum(v, names): return sum(g.weight for g in v.groups if _vgn.get(g.group, '') in names)
_hw = np.array([_wsum(v, _HEADB) for v in BODY.data.vertices]); _hd = np.array([_wsum(v, _HANDB) for v in BODY.data.vertices])
_ft = np.array([_wsum(v, _FOOTB) for v in BODY.data.vertices]); _wz = np.array([v.co.z for v in BODY.data.vertices])
_gbody = BODY.vertex_groups['body'].index; _inb = np.array([any(g.group == _gbody and g.weight > 0.5 for g in v.groups) for v in BODY.data.vertices])   # real skin, not MakeHuman's hidden helpers
_jf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and np.mean(_hd[list(p_.vertices)]) < 0.2 and np.mean(_hw[list(p_.vertices)]) < 0.3 and np.mean(_wz[list(p_.vertices)]) > 0.80]
_bf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and (np.mean(_ft[list(p_.vertices)]) > 0.45 or np.mean(_wz[list(p_.vertices)]) < 0.13)]
def _copy_faces(src, faces, name, push):
    bm = bmesh.new(); bm.from_mesh(src.data); keep_ = set(faces); bm.normal_update()
    for v in bm.verts: v.co += v.normal * push                           # out along the whole body's own (outward) normals
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep_], context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); MANCOL.objects.link(o)
    for g in src.vertex_groups: o.vertex_groups.new(name=g.name)
    o.parent = src.parent; o.matrix_world = src.matrix_world.copy()
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = RIG; md.use_deform_preserve_volume = True
    for p_ in me.polygons: p_.use_smooth = True
    return o
JACKET = _copy_faces(BODY, _jf, 'jacket', 0.03)
_sl = JACKET.modifiers.new('thick', 'SOLIDIFY'); _sl.thickness = 0.004; _sl.offset = -1.0; subsurf(JACKET, 1)
M_JACK = noisy(mat('coat', (0.045, 0.05, 0.065), 0.85, sheen=0.25), 300.0, 0.25, 0.05); JACKET.data.materials.append(M_JACK)
# shoes: his own feet painted as black leather (a pushed-out copy let skin show through on the insides)
BODY.data.materials.append(mat('shoes', (0.022, 0.017, 0.013), 0.32, coat=0.5)); _shoe_i = len(BODY.data.materials) - 1
for i in _bf: BODY.data.polygons[i].material_index = _shoe_i
JACKET.hide_render = True
# the t-shirt under the coat would poke through: drop the shirt's faces (keep the trousers)
_sbm = bmesh.new(); _sbm.from_mesh(SUIT.data)
bmesh.ops.delete(_sbm, geom=[f for f in _sbm.faces if f.calc_center_median().z > 0.95], context='FACES'); _sbm.to_mesh(SUIT.data); _sbm.free()
POSE_BONES = ['upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R', 'spine01', 'spine03', 'neck01', 'head', 'foot.L', 'foot.R']
def set_pose(d):
    for n in POSE_BONES:
        b = PB[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = d.get(n, (0, 0, 0))
# front is -Y; legs swing forward with -X, arms forward with +X, L arm in with -Z (R with +Z)
# (arm angles found by a search that puts the wrist at the target: phone at the left ear, right hand on the drafting board, both hands on the torch)
# left arm: solved so the flat palm presses the handset's bar to his ear (palm 2.8 cm out from the bar, fingers up the bar), per head tilt k
PHONE_ARM = {0.0: [1.4539, -0.6582, -0.4431, 1.6244, 0.2301, -0.4734, 0.488, 0.4826], 0.5: [1.4201, -0.6081, -0.4594, 1.6471, 0.2263, -0.4826, 0.4865, 0.4674], 1.0: [1.5337, -0.6658, -0.6284, 1.7103, 0.3254, -0.493, 0.479, 0.4598]}
def _arm(k):
    a, b = (0.0, 0.5) if k <= 0.5 else (0.5, 1.0); u = (k - a) / (b - a)
    return [x + (y - x) * u for x, y in zip(PHONE_ARM[a], PHONE_ARM[b])]
def p_phone(k=0.0):
    q = _arm(k)
    return {'spine01': (0.22, 0, 0), 'upperarm01.L': tuple(q[0:3]), 'lowerarm01.L': (q[3], q[4], 0.0), 'wrist.L': tuple(q[5:8]),
            'upperarm01.R': (0.75, -0.6, -0.2), 'lowerarm01.R': (0.05 + 0.08 * k, 0, 0), 'wrist.R': (-0.4, 0, 0), 'head': (0.08 + 0.06 * k, 0, -0.06 * k)}
def p_weld(k=0.0):
    return {'spine01': (0.05 + 0.03 * k, 0, 0), 'upperarm01.R': (1.5, 0.0, -0.4), 'lowerarm01.R': (0.05 * k, 0, 0), 'upperarm01.L': (1.2, 0.0, 0.4), 'lowerarm01.L': (0.4, 0, 0),
            'upperleg01.L': (-0.05, 0, 0.06), 'upperleg01.R': (0.08, 0, -0.06), 'neck01': (0.15, 0, 0), 'head': (0.1, 0, 0)}
MAN_PARTS = [BODY, SUIT, JACKET, HAIR, EYES, LASH, BROW]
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
MAN_BAKED = {}; BONE_AT = {}
def _bk(key, d):
    set_pose(d); bpy.context.view_layer.update(); MAN_BAKED[key] = bake('man_' + '_'.join(map(str, key)))
    BONE_AT[key] = {n: RIG.matrix_world @ PB[n].matrix for n in ('wrist.L', 'wrist.R', 'head')}
for k in range(3): _bk(('phone', k), p_phone(k / 2))
# the welder: a work jacket, leather gloves (the hand faces repainted), no hair under the hood
M_GLOVE = mat('glove', (0.2, 0.13, 0.07), 0.8, sheen=0.3)
BODY.data.materials.append(M_GLOVE); _gi = len(BODY.data.materials) - 1
_hand_f = [p_.index for p_ in BODY.data.polygons if np.mean(_hd[list(p_.vertices)]) > 0.5]
_old_mi = {i: BODY.data.polygons[i].material_index for i in _hand_f}
for i in _hand_f: BODY.data.polygons[i].material_index = _gi
M_WORK = noisy(mat('workjacket', (0.09, 0.12, 0.17), 0.9, sheen=0.3), 200.0, 0.2, 0.05)
JACKET.data.materials[0] = M_WORK
MAN_PARTS.remove(HAIR)
for k in range(3): _bk(('weld', k), p_weld(k / 2))
set_pose({}); bpy.context.view_layer.update()
MAN_LOW = {k_: min(v.co.z for v in me_.vertices) for k_, me_ in MAN_BAKED.items()}
ENG = bpy.data.objects.new('engineer', MAN_BAKED[('phone', 0)]); S.collection.objects.link(ENG); ENG.hide_render = True
WELDER = bpy.data.objects.new('welder', MAN_BAKED[('weld', 0)]); S.collection.objects.link(WELDER); WELDER.hide_render = True
# ================================================================ the engineer's office (June 1978), a room set far off the map (OFF): a drafting board with his drawing,
# a steel desk with a rotary phone, a desk lamp, a window on a summer day. He stands at the board, the phone at his ear.
OFF = V3(40000.0, 0.0, 2000.0)
def OW(x, y, z): return OFF + V3(x, y, z)
M_CARPET = mat('carpet', (0.2, 0.17, 0.12), 0.95, sheen=0.5); noisy(M_CARPET, 60.0, 0.15, 0.05)
M_WALL = mat('officewall', (0.72, 0.68, 0.6), 0.85)
M_CEIL = mat('ceiling', (0.85, 0.85, 0.82), 0.9)
M_FLUO = emis('fluo', (1.0, 0.97, 0.9), 9.0)
M_WOODB = pbr('ph:plywood', 0.6, 'boardwood', tint=(0.9, 0.85, 0.75))
M_DSTEEL = mat('dsteel', (0.3, 0.32, 0.33), 0.4, 0.8)
OFFICE = []
OFFICE.append(box('o_floor', (9, 8, 0.1), OW(0, -1.0, -0.05), M_CARPET))
OFFICE.append(box('o_ceil', (9, 8, 0.1), OW(0, -1.0, 2.85), M_CEIL))
OFFICE.append(box('o_wall_back', (9, 0.15, 2.9), OW(0, -5.0, 1.4), M_WALL))
OFFICE.append(box('o_wall_l', (0.15, 8, 2.9), OW(-4.5, -1.0, 1.4), M_WALL))
OFFICE.append(box('o_wall_front', (9, 0.15, 2.9), OW(0, 3.0, 1.4), M_WALL))
# the right-hand wall: a ribbon window (an opening with a frame; the day sky shows through)
for (yy, hh, zz) in ((-1.0, 0.9, 0.45), (-1.0, 0.55, 2.62)): OFFICE.append(box('o_wall_r%.1f' % zz, (0.15, 8, hh), OW(4.5, yy, zz), M_WALL))
for k in range(5): OFFICE.append(box('o_mull%d' % k, (0.12, 0.1, 1.45), OW(4.5, -4.6 + 1.8 * k, 1.62), M_DSTEEL))
for k in range(3): OFFICE.append(box('o_fluo%d' % k, (0.6, 1.2, 0.03), OW(-1.0 + 1.6 * k, -1.8, 2.79), M_FLUO))
SUNO = light_at('o_sun', 'AREA', OW(6.5, -1.0, 3.2), OW(0, -1.0, 0.5), 900.0, (1.0, 0.95, 0.86), 3.0)
FILLO = light_at('o_fill', 'AREA', OW(-1.0, 2.6, 2.5), OW(0, -1.0, 1.0), 120.0, (0.95, 0.97, 1.0), 2.0)
OFFICE += [SUNO, FILLO]
# the drafting board: a tilted top on a steel stand, the near edge at the man's hand (0.94 m), rising away from him
BOARD = empty('board', loc=OW(0.0, -0.78, 0.94)); BOARD.rotation_euler = (R(-16), 0, 0)
OFFICE.append(box('o_board', (1.5, 1.0, 0.035), (0, -0.0, 0.0), M_WOODB, parent=BOARD))
OFFICE.append(box('o_board_lip', (1.5, 0.03, 0.04), (0, 0.5, 0.03), M_DSTEEL, parent=BOARD))
for sx in (-0.6, 0.6): OFFICE.append(box('o_leg%.1f' % sx, (0.06, 0.06, 0.9), OW(sx, -0.8, 0.45), M_DSTEEL))
OFFICE.append(box('o_legbar', (1.3, 0.05, 0.05), OW(0, -0.8, 0.25), M_DSTEEL))
# the drawing: four states of the same sheet (plain, wind on a face, wind on a corner, his math)
M_DRAW = mat('drawing', (0.9, 0.9, 0.88), 0.85)
_dnt = M_DRAW.node_tree; _dimg = _dnt.nodes.new('ShaderNodeTexImage'); _dimg.image = bpy.data.images.load(os.path.join(HERE, 'draw_0.png'))
_dnt.links.new(coord(_dnt, 'Generated'), _dimg.inputs['Vector']); _dnt.links.new(_dimg.outputs['Color'], bsdf(M_DRAW).inputs['Base Color'])
DRAW_IMGS = [bpy.data.images.load(os.path.join(HERE, 'draw_%d.png' % i)) for i in range(4)]
PAPER = prim('plane', 'paper', M_DRAW, BOARD, loc=(0.0, 0.0, 0.019), size=1.0, scale=(1.3, 0.92, 1.0)); OFFICE.append(PAPER)
PAPER.rotation_euler = (0, 0, math.pi)                     # the sheet reads the right way up from where he stands (+y side)
def draw_state(i): _dimg.image = DRAW_IMGS[i]
# the steel desk with the phone, to his left
DESK = P.place('ph:metal_office_desk', loc=OW(1.35, -0.45, 0.0), rot_deg=90.0, height=0.76, name='o_desk'); OFFICE.append(DESK)
OFFICE += list(DESK.children_recursive)
LAMP = P.place('ph:desk_lamp_arm_01', loc=OW(-0.95, -1.15, 0.0), rot_deg=-20.0, height=0.0, scale=1.0, name='o_lamp')
LAMP.scale = (1, 1, 1); OFFICE.append(LAMP); OFFICE += list(LAMP.children_recursive)
LAMP.location = OW(1.75, -0.15, 0.765); LAMP.rotation_euler = (0, 0, R(200))     # standing on the desk by the phone
NOTE = P.place('ph:office_notepads', loc=OW(1.6, -0.75, 0.765), rot_deg=15.0, name='o_notes'); OFFICE.append(NOTE); OFFICE += list(NOTE.children_recursive)
# the rotary phone: a cream body, a dial, the cradle; the handset rides his left hand (BONE_AT) with a coiled cord back to the body
M_PHONE = mat('phone', (0.78, 0.72, 0.58), 0.3, coat=0.6); M_DIAL = mat('dial', (0.9, 0.9, 0.88), 0.2, coat=0.5)
PHONE_P = OW(0.95, -0.25, 0.765)
_pv = [(-0.11, -0.12, 0), (0.11, -0.12, 0), (0.11, 0.1, 0), (-0.11, 0.1, 0), (-0.09, -0.08, 0.1), (0.09, -0.08, 0.1), (0.09, 0.06, 0.06), (-0.09, 0.06, 0.06)]
PHONE_B = mesh('phone_body', [tuple(PHONE_P + V3(*v)) for v in _pv], [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], M_PHONE, smooth_=False)
bevel(PHONE_B, 0.015, 3); OFFICE.append(PHONE_B)
OFFICE.append(prim('cylinder', 'phone_dial', M_DIAL, loc=PHONE_P + V3(0, -0.02, 0.085), rot=(R(-18), 0, 0), radius=0.06, depth=0.012, vertices=28))
for k in range(10):
    a_ = R(40 + 28 * k); OFFICE.append(prim('cylinder', 'dialhole%d' % k, M_PHONE, loc=PHONE_P + V3(0.042 * math.cos(a_), -0.02 + 0.042 * math.sin(a_) * math.cos(R(18)), 0.093 + 0.042 * math.sin(a_) * math.sin(R(18))), rot=(R(-18), 0, 0), radius=0.008, depth=0.006, vertices=10))
for s in (-1, 1): OFFICE.append(box('cradle%d' % s, (0.035, 0.05, 0.04), PHONE_P + V3(s * 0.075, 0.03, 0.1), M_PHONE, bv=0.01))
HANDSET = empty('handset')
for nm, sz, lc in (('hs_bar', (0.03, 0.03, 0.17), (0, 0, 0)), ('hs_ear', (0.06, 0.035, 0.045), (0, -0.015, 0.095)), ('hs_mouth', (0.06, 0.035, 0.045), (0, -0.015, -0.095))):
    OFFICE.append(box(nm, sz, lc, M_PHONE, bv=0.012, parent=HANDSET))
OFFICE.append(HANDSET)
CORD = [None]
def phone_frame(key, Mman):
    Hm = Mman @ BONE_AT[key]['head']
    # the handset rides his head (earpiece cap on the ear, mouthpiece in front of the chin); his left palm (PHONE_ARM) presses it on
    ear = Hm @ V3(0.112, 0.062, -0.005); mo = Hm @ V3(0.085, -0.045, 0.105)
    z = (ear - mo).normalized(); xh = Hm.col[0].xyz.normalized(); y = (xh - z * xh.dot(z)).normalized(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = ear - z * 0.095
    HANDSET.matrix_world = M
    a_ = PHONE_P + V3(-0.11, 0.0, 0.04); b_ = (HANDSET.matrix_world @ V3(0, 0, -0.12))
    pts = []
    for i in range(41):
        u = i / 40; p = a_.lerp(b_, u) - V3(0, 0, 0.25 * math.sin(math.pi * u)); d = (b_ - a_).normalized(); n1 = d.cross(V3(0, 0, 1)).normalized(); n2 = d.cross(n1)
        p = p + (n1 * math.cos(u * 70) + n2 * math.sin(u * 70)) * 0.012 * math.sin(math.pi * u) ** 0.3
        pts.append(p)
    if CORD[0] is not None: bpy.data.objects.remove(CORD[0], do_unlink=True)
    CORD[0] = tube('cord', pts, 0.004, M_PHONE, seg=6)
def office_show(on):
    for o in OFFICE:
        if o.type in ('MESH', 'EMPTY'): o.hide_render = not on
        elif o.type == 'LIGHT': o.hide_render = not on
    if CORD[0] is not None: CORD[0].hide_render = not on
# ================================================================ the tower as one leaning group, the hero joint (bolts, the welded plate), the night welding floor, corner wind,
# the plates over 200+ joints, Hurricane Ella, the newsstand during the strike
TOWER = empty('tower_root')
for o in [BODY_T, SOFFIT, CORE_B, LOBBY] + STILTS + STEEL_SET + DAMP_SET:
    o.parent = TOWER
def tower_lean(a_):
    """lean toward the north-west (away from a south-east corner wind), about the base"""
    TOWER.rotation_mode = 'QUATERNION'; TOWER.rotation_quaternion = Quaternion(V3(1, 1, 0).normalized(), -R(a_))

# ---------------------------------------------------------------- the hero joint: south face, tier 1, the left brace, part way down (2 m above the 11th office floor)
HJ_T = 0.5625; _hp = face_pt(0, -TW * 0.97, Z0 + 2 * TIER); _hq = face_pt(0, 0.0, Z0 + TIER)
HJ = _hp.lerp(_hq, HJ_T); HJ_D = (_hq - _hp).normalized(); HJ_N = V3(0, 1, 0); HJ_B = HJ_N.cross(HJ_D).normalized()          # (right-handed: a mirrored frame flips every normal)
HJ_M = Matrix((HJ_D, HJ_B, HJ_N)).transposed().to_4x4(); HJ_M.translation = HJ                  # local x along the brace, z into the building
FLOOR_Z = Z0 + 11 * FLH; CEIL_Z = FLOOR_Z + FLH
print('hero joint', tuple(round(v, 2) for v in HJ), 'floor', FLOOR_Z)
M_BOLT = mat('bolt', (0.35, 0.33, 0.3), 0.35, 0.9); M_SPL = mat('splice', (0.42, 0.11, 0.06), 0.4, 0.4)
M_PLATE = mat('weldplate', (0.3, 0.3, 0.31), 0.35, 0.85, emit=(1.0, 0.35, 0.05), estr=0.0)
M_BEAD = mat('bead', (0.2, 0.2, 0.2), 0.4, 0.8, emit=(1.0, 0.45, 0.08), estr=0.0)
HJROOT = empty('hj_root'); HJROOT.matrix_world = HJ_M; HJROOT.parent = TOWER
HJ_PARTS = [HJROOT]
for sz in (-1, 1):                                    # splice plates on the inside and outside faces
    HJ_PARTS.append(box('hj_spl%d' % sz, (2.6, 1.05, 0.06), (0, 0, sz * 0.68), M_SPL, parent=HJROOT))
for sy in (-1, 1):
    HJ_PARTS.append(box('hj_fl%d' % sy, (2.6, 0.06, 1.05), (0, sy * 0.68, 0), M_SPL, parent=HJROOT))
BOLTS = []                                            # (object, rest location, out direction): bolt heads on both splice plates (the outside ones snap in the what-if)
for side in (-1, 1):
    for i in range(8):
        for j in (-0.28, 0.28):
            loc = V3(-1.05 + 0.3 * i, j, side * 0.72)
            b_ = prim('cylinder', 'bolt%d%d%d' % (i, int(j > 0), side), M_BOLT, HJROOT, loc=loc, radius=0.045, depth=0.05, vertices=6)
            if side < 0: BOLTS.append((b_, loc.copy(), V3(0, 0, -1)))
            HJ_PARTS.append(b_)
WPLATE = box('hj_weldplate', (1.7, 1.15, 0.05), (0, 0, 0.78), M_PLATE, parent=HJROOT); HJ_PARTS.append(WPLATE)
BEADS = []
for (sz, lc) in (((1.7, 0.03, 0.03), (0, 0.575, 0.8)), ((1.7, 0.03, 0.03), (0, -0.575, 0.8)), ((0.03, 1.15, 0.03), (0.85, 0, 0.8)), ((0.03, 1.15, 0.03), (-0.85, 0, 0.8))):
    BEADS.append(box('hj_bead', sz, lc, M_BEAD, parent=HJROOT))
HJ_PARTS += BEADS
def hero_frame(t, show_bolts_snap, plate_k):
    """bolts shake then fly out (the what-if at 'snap'); plate_k: 0 no plate .. 1 welded (glow fades)"""
    for i, (b_, loc, dv) in enumerate(BOLTS):
        u = t - (T_SNAP - 0.35 + 0.05 * (i % 7))
        if show_bolts_snap and u > 0:
            b_.location = loc + dv * (4.0 * u + 0.5 * u * u) + V3(math.sin(i) * 0.6 * u, math.cos(i * 1.7) * 0.6 * u, -4.9 * u * u)
            b_.rotation_euler = (u * 9 * h1(i), u * 7 * h1(i + 3), 0); b_.hide_render = u > 1.2
        else:
            sh = 0.004 * math.sin(t * 90 + i) * smooth(T_GUST - 0.3, T_SNAP - 0.35, t) if show_bolts_snap else 0.0
            b_.location = loc + V3(sh, sh, 0); b_.rotation_euler = (0, 0, 0); b_.hide_render = False
    WPLATE.hide_render = plate_k <= 0.0
    for b_ in BEADS: b_.hide_render = plate_k <= 0.0
    glow = smooth(0.0, 0.15, plate_k) * (1 - smooth(0.6, 1.0, plate_k))
    bsdf(M_BEAD).inputs['Emission Strength'].default_value = 2.5 * glow
    bsdf(M_PLATE).inputs['Emission Strength'].default_value = 0.0

# ---------------------------------------------------------------- the 11th floor inside (seen in the day at 'bolted', at night with the welder): floor, ceiling, desks, windows
M_CARP2 = mat('carpet2', (0.16, 0.17, 0.19), 0.95, sheen=0.4); noisy(M_CARP2, 50.0, 0.12, 0.05)
M_TILE = mat('ceiltile', (0.8, 0.8, 0.78), 0.9)
M_PANEL = emis('panel', (1.0, 0.98, 0.92), 0.0)
M_INWIN = bpy.data.materials.new('inwin'); M_INWIN.use_nodes = True                     # the window wall from inside: clear glass bands, aluminium spandrels
_iw = M_INWIN.node_tree; _iw.nodes.remove(_iw.nodes['Principled BSDF']); _iwo = _iw.nodes['Material Output']
_iws = sepz(_iw, coord(_iw, 'Object'))
_iwb = math_(_iw, 'LESS_THAN', math_(_iw, 'FRACT', math_(_iw, 'DIVIDE', math_(_iw, 'SUBTRACT', _iws.outputs['Z'], Z0), FLH)), 0.47)
_iwg = _iw.nodes.new('ShaderNodeBsdfGlass'); _iwg.inputs['IOR'].default_value = 1.05; _iwg.inputs['Roughness'].default_value = 0.0; _iwg.inputs['Color'].default_value = (0.85, 0.9, 0.92, 1)
_iwa = _iw.nodes.new('ShaderNodeBsdfDiffuse'); _iwa.inputs['Color'].default_value = (0.55, 0.56, 0.57, 1)
_iwm = _iw.nodes.new('ShaderNodeMixShader'); _iw.links.new(_iwb, _iwm.inputs['Fac']); _iw.links.new(_iwa.outputs[0], _iwm.inputs[1]); _iw.links.new(_iwg.outputs[0], _iwm.inputs[2])
_iw.links.new(_iwm.outputs[0], _iwo.inputs['Surface'])
INSIDE = []
INSIDE.append(box('in_floor', (2 * TW - 0.4, 2 * TW - 0.4, 0.3), (0, 0, FLOOR_Z - 0.15), M_CARP2))
INSIDE.append(box('in_ceil', (2 * TW - 0.4, 2 * TW - 0.4, 0.3), (0, 0, CEIL_Z + 0.15), M_TILE))
for k in range(4):
    for j in range(3): INSIDE.append(box('in_panel%d%d' % (k, j), (1.2, 0.6, 0.02), (-18 + 12 * k, -18 + 8 * j, CEIL_Z - 0.01), M_PANEL))
for f, (c_, sz) in enumerate(((V3(0, -TW + 0.12, 0), (2 * TW, 0.03, FLH)), (V3(TW - 0.12, 0, 0), (0.03, 2 * TW, FLH)), (V3(0, TW - 0.12, 0), (2 * TW, 0.03, FLH)), (V3(-TW + 0.12, 0, 0), (0.03, 2 * TW, FLH)))):
    INSIDE.append(box('in_win%d' % f, sz, c_ + V3(0, 0, FLOOR_Z + FLH / 2), M_INWIN))
_desks = []
for k, (dx, dy, rr) in enumerate(((-17.0, -16.5, 0.0), (-4.0, -17.0, 0.0), (6.0, -16.0, 10.0))):
    d_ = P.place('ph:metal_office_desk', loc=(dx, dy, FLOOR_Z), rot_deg=rr, height=0.76, name='in_desk%d' % k); INSIDE.append(d_); INSIDE += list(d_.children_recursive)
for o in INSIDE: o.parent = o.parent or TOWER
IN_WIN0 = next(o for o in INSIDE if o.name == 'in_win0')
# the plywood box round the joint (night): two side walls and a low front, so the welding smoke and glare stay hidden from the tenants
M_PLY = pbr('ph:plywood', 0.5, 'plywood', boxp=True)
PLY = [box('ply_l', (0.04, 3.4, FLH - 0.05), (HJ.x - 2.6, -TW + 1.9, FLOOR_Z + FLH / 2), M_PLY), box('ply_r', (0.04, 2.4, FLH - 0.05), (HJ.x + 3.4, -21.0, FLOOR_Z + FLH / 2), M_PLY),
       box('ply_f', (1.9, 0.04, FLH - 0.05), (HJ.x - 1.65, -TW + 3.6, FLOOR_Z + FLH / 2), M_PLY)]
for o in PLY: o.parent = TOWER
WORKLT = bpy.data.objects.new('worklight', bpy.data.lights.new('worklight', 'POINT')); S.collection.objects.link(WORKLT); WORKLT.parent = TOWER
WORKLT.location = HJ + V3(0.4, 1.0, -0.2); WORKLT.data.color = (0.7, 0.85, 1.0); WORKLT.data.shadow_soft_size = 0.05; WORKLT.data.energy = 0.0
LAMPLT = bpy.data.objects.new('lamplight', bpy.data.lights.new('lamplight', 'AREA')); S.collection.objects.link(LAMPLT); LAMPLT.parent = TOWER
LAMPLT.location = V3(HJ.x, -TW + 3.0, CEIL_Z - 0.2); LAMPLT.data.size = 1.5; LAMPLT.data.color = (1.0, 0.85, 0.6); LAMPLT.data.energy = 0.0
LAMPLT.rotation_euler = (0, 0, 0)
# the welder at the joint, his hood and torch
WELD_AT = Matrix.Translation(V3(HJ.x + 0.05, -21.4, FLOOR_Z))
M_HOOD = mat('hood', (0.05, 0.05, 0.05), 0.5); M_VISOR = mat('visor', (0.02, 0.06, 0.03), 0.05, coat=1.0)
HOOD = empty('hood_root')
box('hood', (0.27, 0.31, 0.33), (0, 0.0, 0.06), M_HOOD, bv=0.05, parent=HOOD); box('visor', (0.14, 0.02, 0.06), (0, -0.162, 0.07), M_VISOR, parent=HOOD)
TORCH = empty('torch_root')
prim('cylinder', 'torch', M_BOLT, TORCH, loc=(0, -0.15, 0), rot=(R(90), 0, 0), radius=0.018, depth=0.34, vertices=12)
prim('cone', 'torch_tip', M_CHROME, TORCH, loc=(0, -0.34, 0), rot=(R(-90), 0, 0), radius1=0.02, radius2=0.006, depth=0.05, vertices=12)
M_ARC = emis('arc', (0.75, 0.88, 1.0), 120.0)
ARC = prim('uv_sphere', 'arc', M_ARC, TORCH, loc=(0, -0.37, 0), segments=12, ring_count=8, radius=0.02)
M_SPARK = emis('spark', (1.0, 0.62, 0.18), 40.0)
SPARKS = [prim('uv_sphere', 'spark%d' % i, M_SPARK, segments=6, ring_count=4, radius=0.007) for i in range(60)]
for o in SPARKS:
    for _a in ('visible_diffuse', 'visible_glossy', 'visible_shadow'): setattr(o, _a, False)
WELD_SET = [WELDER, HOOD, TORCH, ARC, WORKLT] + list(HOOD.children) + list(TORCH.children) + SPARKS
def welder_frame(t, on):
    for o in WELD_SET + PLY: o.hide_render = not on
    if not on: WORKLT.data.energy = 0.0; return
    k = int(t * 2.0) % 3; key = ('weld', k)
    Mt = TOWER.matrix_world @ WELD_AT
    WELDER.data = MAN_BAKED[key]; WELDER.matrix_world = Mt
    HOOD.matrix_world = Mt @ BONE_AT[key]['head'] @ Matrix.Translation((0, 0.08, 0.02)) @ Matrix.Rotation(R(-90), 4, 'X')
    Mw = Mt @ BONE_AT[key]['wrist.R']
    tip0 = HJROOT.matrix_world @ V3(-0.2, 0.575, 0.84)                    # the arc on the plate's top seam                       # the arc sits on the plate's edge
    hand = Mw.translation; dv = (tip0 - hand).normalized()
    TORCH.matrix_world = Matrix.Translation(hand) @ dv.to_track_quat('-Y', 'Z').to_matrix().to_4x4()
    fl = 0.95 + 0.05 * math.sin(t * 61.0) * math.sin(t * 23.0 + 1.0)          # a slight shimmer only (no strobing: photosensitivity)
    WORKLT.location = (TOWER.matrix_world.inverted() @ (tip0 + V3(0, 0.4, 0.2))); WORKLT.data.energy = 70.0 * fl
    tipw = TORCH.matrix_world @ V3(0, -0.37, 0)
    for i, sp in enumerate(SPARKS):
        life = 0.55 + 0.3 * h1(i); ph = (t / life + h1(i + 7)) % 1.0; u = ph * life
        v0 = V3((h1(i + 1) - 0.5) * 3.0, 0.6 + 1.6 * h1(i + 2), 0.6 + 1.8 * h1(i + 3))
        p = tipw + v0 * u + V3(0, 0, -4.9 * u * u)
        if p.z < FLOOR_Z + 0.02: p.z = FLOOR_Z + 0.02
        sp.location = p; sp.scale = (1 + 1.2 * (1 - ph),) * 3

# ---------------------------------------------------------------- plates over 200+ joints (night): every joint gets a plate in a random order, glowing as it's welded
M_JPL = mat('jplate', (0.38, 0.38, 0.4), 0.35, 0.85)
_pnt = M_JPL.node_tree; _pa = _pnt.nodes.new('ShaderNodeAttribute'); _pa.attribute_name = 'tw'
PL_PROG = _pnt.nodes.new('ShaderNodeValue'); PL_PROG.outputs[0].default_value = 0.0
_age = math_(_pnt, 'SUBTRACT', PL_PROG.outputs[0], _pa.outputs['Fac'])
_shown = math_(_pnt, 'GREATER_THAN', _age, 0.0)
_hot = math_(_pnt, 'MULTIPLY', _shown, math_(_pnt, 'SUBTRACT', 1.0, ramp_v(_pnt, _age, 0.0, 0.12)))
bsdf(M_JPL).inputs['Emission Color'].default_value = (1.0, 0.45, 0.08, 1); _pnt.links.new(math_(_pnt, 'MULTIPLY', _hot, 25.0), bsdf(M_JPL).inputs['Emission Strength'])
_pout = _pnt.nodes['Material Output']; _psrc = _pnt.nodes['Principled BSDF'].outputs[0]
_ptr = _pnt.nodes.new('ShaderNodeBsdfTransparent'); _pmx = _pnt.nodes.new('ShaderNodeMixShader')
_pnt.links.new(_shown, _pmx.inputs['Fac']); _pnt.links.new(_ptr.outputs[0], _pmx.inputs[1]); _pnt.links.new(_psrc, _pmx.inputs[2]); _pnt.links.new(_pmx.outputs[0], _pout.inputs['Surface'])
_pv = []; _pf = []; _ptw = []
_rr = random.Random(11); _order = list(range(len(JOINTS))); _rr.shuffle(_order)
for rank, ji in enumerate(_order):
    f, k, side, t_, c_, d_ = JOINTS[ji]; nrm = (c_ - V3(0, 0, c_.z)); nrm = V3(0, 1, 0) if f == 0 else V3(-1, 0, 0) if f == 1 else V3(0, -1, 0) if f == 2 else V3(1, 0, 0)
    n0 = len(_pf); beam_verts(c_ + nrm * 0.95 - d_ * 1.3, c_ + nrm * 0.95 + d_ * 1.3, 1.9, _pv, _pf)
    _ptw += [rank / len(JOINTS)] * (len(_pf) - n0)
_mpl = bpy.data.meshes.new('jplates'); _mpl.from_pydata(_pv, [], _pf); _mpl.update()
_tw = _mpl.attributes.new('tw', 'FLOAT', 'FACE')
for i, v in enumerate(_ptw): _tw.data[i].value = v
JPLATES = obj('jplates', _mpl, M_JPL); JPLATES.parent = TOWER

# ---------------------------------------------------------------- corner wind: streaks blowing from the south-east at the tower's corner
M_WIND = emis_mix('wind', (0.85, 0.92, 1.0), 2.5, 'wk')
WIND = []
WDIR = V3(-1, 1, 0).normalized()
for i in range(70):
    o = box('wind%d' % i, (24.0, 0.22, 0.22), (0, 0, 0), M_WIND); o.rotation_euler = (0, 0, math.atan2(WDIR.y, WDIR.x)); o['wk'] = 0.0; WIND.append(o)
    for _a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(o, _a, False)
def wind_frame(t, k):
    for i, o in enumerate(WIND):
        o.hide_render = k <= 0.01
        if k <= 0.01: continue
        lane = (h1(i) - 0.5) * 120.0; z = 40.0 + 230.0 * h1(i + 9); sp = 55.0 + 25 * h1(i + 4)
        s_ = ((t * sp + 400 * h1(i + 2)) % 360.0) - 180.0
        o.location = V3(TW + 6, -TW - 6, 0) + WDIR * s_ + V3(1, 1, 0).normalized() * lane + V3(0, 0, z)
        o['wk'] = k * smooth(-180, -120, s_) * (1 - smooth(60, 160, s_)) * (0.5 + 0.5 * h1(i + 5))

# ---------------------------------------------------------------- Hurricane Ella and the map pins (seen from up high)
M_HUR = bpy.data.materials.new('hurricane'); M_HUR.use_nodes = True; M_HUR.blend_method = 'BLEND'
_hn = M_HUR.node_tree; _hb = bsdf(M_HUR); _hi = _hn.nodes.new('ShaderNodeTexImage'); _hi.image = bpy.data.images.load(os.path.join(HERE, 'hurricane.png')); _hi.extension = 'CLIP'
_hn.links.new(coord(_hn, 'Generated'), _hi.inputs['Vector']); _hn.links.new(_hi.outputs['Color'], _hb.inputs['Base Color']); _hn.links.new(_hi.outputs['Alpha'], _hb.inputs['Alpha'])
_hb.inputs['Roughness'].default_value = 0.9; _hb.inputs['Emission Color'].default_value = (1, 1, 1, 1); _hn.links.new(math_(_hn, 'MULTIPLY', _hi.outputs['Alpha'], 0.25), _hb.inputs['Emission Strength'])
HUR = prim('plane', 'hurricane', M_HUR, size=1.0, scale=(700000.0, 700000.0, 1.0)); HUR.visible_shadow = False
def ella_xy(t):
    """km east / north of New York: up from off Cape Hatteras, then turning out to sea"""
    pts = [(-40.0, -900.0), (-20.0, -620.0), (40.0, -470.0), (300.0, -380.0), (700.0, -250.0)]
    k = smooth(T_RISE, T_EVAC + 1.0, t) * 2.0 + smooth(T_TURN - 0.2, T_TURN + 3.5, t) * 2.0
    i = min(3, int(k)); u = k - i; a_, b_ = pts[i], pts[i + 1]
    return a_[0] * (1 - u) + b_[0] * u, a_[1] * (1 - u) + b_[1] * u
M_PIN = emis('pin', (1.0, 0.95, 0.85), 30.0); M_RING = emis_mix('evac', (1.0, 0.12, 0.05), 12.0, 'rk')
PIN = prim('uv_sphere', 'nyc_pin', M_PIN, segments=16, ring_count=8, radius=1.0)
_rv = []; _rf = []
for k in range(64):
    a_ = 2 * math.pi * k / 64
    for r_ in (0.9, 1.0): _rv.append((r_ * math.cos(a_), r_ * math.sin(a_), 0.0))
for k in range(64): k2 = (k + 1) % 64; _rf.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
RING = mesh('evac_ring', _rv, _rf, M_RING, smooth_=False); RING['rk'] = 0.0
for o in (PIN, RING): o.visible_shadow = False
def map_frame(t, alt, on):
    HUR.hide_render = not on; PIN.hide_render = not on; RING.hide_render = not on
    if not on: return
    ex, ey = ella_xy(t); HUR.location = V3(ex * 1000.0, ey * 1000.0, 9000.0); HUR.rotation_euler = (0, 0, t * 0.12)
    s_ = max(1.0, alt * 0.006); PIN.location = V3(0, 0, 50.0); PIN.scale = (s_, s_, s_ * 0.3)
    rk = smooth(T_EVAC - 0.2, T_EVAC + 0.4, t) * (1 - smooth(T_TURN + 2.0, T_TURN + 3.0, t))
    pr = 1.0 + 0.25 * math.sin(t * 9.0); RING.scale = (alt * 0.035 * pr, alt * 0.035 * pr, 1.0); RING.location = V3(0, 0, 60.0); RING['rk'] = rk
    RING.hide_render = rk <= 0.01

# ---------------------------------------------------------------- lightning (one flash at the power cut, under 3 a second)
def flash_k(t):
    u = t - (T_DARK - 0.25)
    return max(0.0, 1.0 - abs(u) / 0.07) + 0.6 * max(0.0, 1.0 - abs(u - 0.2) / 0.06)

# ---------------------------------------------------------------- the newsstand on Lexington during the 1978 strike: a green kiosk, bundles of old papers, the sign
NS = V3(AV_X0 + AV_W / 2 + 2.4, -26.0, 0.0)
M_KIOSK = mat('kiosk', (0.08, 0.22, 0.13), 0.5, 0.3, coat=0.3); haze(M_KIOSK)
M_SIGN = mat('strikesign', (0.9, 0.9, 0.9), 0.6)
_snt2 = M_SIGN.node_tree; _si = _snt2.nodes.new('ShaderNodeTexImage'); _si.image = bpy.data.images.load(os.path.join(HERE, 'strike.png'))
_snt2.links.new(coord(_snt2, 'Generated'), _si.inputs['Vector']); _snt2.links.new(_si.outputs['Color'], bsdf(M_SIGN).inputs['Base Color'])
_snt2.links.new(_si.outputs['Color'], bsdf(M_SIGN).inputs['Emission Color']); bsdf(M_SIGN).inputs['Emission Strength'].default_value = 0.15
M_PAPERS = mat('papers', (0.75, 0.73, 0.68), 0.85); M_TWINE = mat('twine', (0.5, 0.38, 0.2), 0.9)
NEWS = [box('kiosk', (1.6, 3.2, 2.5), NS + V3(0, 0, 1.25), M_KIOSK, bv=0.04), box('kiosk_roof', (2.3, 3.8, 0.12), NS + V3(-0.25, 0, 2.6), M_KIOSK, bv=0.03),
        box('kiosk_shelf', (0.6, 3.0, 0.08), NS + V3(-1.05, 0, 1.0), M_KIOSK)]
_sg = prim('plane', 'strike_sign', M_SIGN, loc=NS + V3(-0.82, 0, 1.85), size=1.0, scale=(2.0, 1.0, 1.0)); _sg.rotation_euler = (R(90), 0, R(-90)); NEWS.append(_sg)
for k in range(4):
    bp = NS + V3(-1.3 - 0.45 * (k % 2), -0.9 + 0.62 * k, 0.0)
    NEWS.append(box('bundle%d' % k, (0.42, 0.56, 0.32 + 0.08 * (k % 2)), bp + V3(0, 0, 0.18), M_PAPERS))
    NEWS.append(box('twine%d' % k, (0.44, 0.02, 0.42), bp + V3(0, 0, 0.2), M_TWINE))
# ================================================================ the timeline: one continuous camera (two white-outs carry it into the engineer's drawing and back out)
# Camera keys: (t, position, target, lens[, mode]); between keys it eases (so it rests at each key); 'log' climbs or dives in log height
# with the ground track tied to the height (the climb to the whole coast and the dive back).
PC = BOARD.matrix_world @ V3(0, 0, 0.02)                                     # the paper's centre
PN = (BOARD.matrix_world.to_3x3() @ V3(0, 0, 1)).normalized()               # its face normal (up and toward him)
HJO = HJ - V3(0, 0.95, 0)                                                    # the joint's outside face (bolts)
KM = 1000.0
CAMK = [
    (0.0,  V3(-42.9, -80.0, 1.5), V3(-36.0, -10.0, 17.0), 20.0),             # up Lexington: a cab coming straight at us, the tower's base ahead
    (1.6,  V3(-43.2, -81.5, 2.2),  V3(-28.0, -8.0, 50.0), 19.0),
    (5.9,  V3(-49.5, -70.0, 9.0), V3(-2.0, -2.0, 120.0), 16.0),              # the whole tower on its stilts
    (7.2,  V3(-51.5, -68.0, 6.0), V3(-8.0, -8.0, 70.0), 17.0),
    (9.7,  V3(-52.0, -80.0, 5.0),  V3(-16.0, -16.0, 22.0), 20.0),            # the church under the empty corner, a stilt at mid-side
    (10.6, V3(-56.0, -96.0, 12.0), V3(-8.0, -8.0, 50.0), 20.0),
    (13.6, V3(-190.0, -290.0, 95.0), V3(0.0, 0.0, 140.0), 26.0),            # back and up: the V braces light up tier by tier
    (14.6, V3(-185.0, -280.0, 115.0), V3(0.0, 0.0, 160.0), 26.0),
    (16.9, V3(-8.0, -22.0, 241.0), V3(0.0, 3.0, 235.0), 30.0),              # the crown: the damper block on its oil
    (18.85, V3(-6.0, -18.5, 240.0), V3(0.0, 3.0, 235.0), 30.0),
    (T_WHITE1, V3(-3.0, -12.0, 238.5), V3(0.0, 3.0, 235.5), 32.0),         # into the white
    (T_WHITE1 + 1e-3, PC + PN * 0.22, PC, 30.0),                             # out of the white: the paper on his board
    (21.0, OW(0.75, -1.05, 1.85), PC, 30.0),                                # (clear of his head)
    (23.4, OW(1.15, 0.95, 1.95), OW(0.05, -0.45, 1.3), 26.0),                # the engineer on the phone at his drafting board
    (24.9, OW(1.05, 0.8, 1.98), OW(0.0, -0.5, 1.25), 26.0),
    (26.3, PC + PN * 0.95 + V3(0.15, 0.2, 0.15), PC, 30.0),                  # down onto the drawing: the wind, the corner, his math
    (28.3, PC + PN * 0.62 + V3(0.12, 0.12, 0.1), PC + V3(0.12, 0.0, 0.0), 30.0),
    (T_WHITE2, PC + PN * 0.12 + V3(0.12, 0.0, 0.0), PC + V3(0.12, 0.0, 0.0), 30.0),
    (T_WHITE2 + 1e-3, HJO + V3(1.6, -3.4, 0.9), HJO, 30.0),                  # out at the real joint, seen through the skin: the bolts
    (32.9, HJO + V3(1.0, -2.6, 0.6), HJO, 30.0),
    (34.6, HJO + V3(0.9, -2.9, 0.55), HJO, 30.0),                            # (the bolts snap)
    (36.6, V3(-175.0, -255.0, 60.0), V3(0.0, 0.0, 130.0), 20.0, 'out'),    # out to the whole tower: it could topple
    (37.4, V3(-170.0, -248.0, 62.0), V3(0.0, 0.0, 132.0), 20.0),
    (39.0, V3(-9.0, -23.0, 241.5), V3(0.0, 3.0, 235.0), 30.0),              # the crown in the storm: the power fails
    (42.5, V3(-7.0, -19.5, 240.5), V3(0.0, 3.0, 235.0), 30.0),
    (44.8, V3(-26.0, -118.0, 130.0), V3(-4.0, -24.0, 105.0), 24.0),          # night falls
    (46.6, V3(HJ.x + 9.0, -29.0, FLOOR_Z + 2.6), V3(HJ.x - 0.1, -22.0, FLOOR_Z + 1.6), 24.0),
    (47.7, V3(HJ.x + 2.4, -21.6, FLOOR_Z + 1.95), V3(HJ.x - 0.1, -22.0, FLOOR_Z + 1.6), 24.0),   # inside, behind the plywood: the welder, side on
    (49.8, V3(HJ.x + 2.2, -21.55, FLOOR_Z + 1.9), V3(HJ.x - 0.15, -22.0, FLOOR_Z + 1.6), 24.0),
    (51.0, V3(HJ.x + 9.0, -29.0, FLOOR_Z + 2.6), V3(HJ.x - 0.1, -22.0, FLOOR_Z + 1.6), 24.0),
    (53.0, V3(-170.0, -320.0, 140.0), V3(0.0, 0.0, 140.0), 24.0, 'out'),    # plates going on all over the tower
    (55.4, V3(0.0, -330.0 * KM, 950.0 * KM), V3(0.0, -280.0 * KM, 0.0), 24.0, 'log'),   # up to the whole coast: Ella coming north
    (59.8, V3(10.0 * KM, -320.0 * KM, 930.0 * KM), V3(10.0 * KM, -270.0 * KM, 0.0), 24.0),
    (62.7, V3(-150.0, -270.0, 105.0), V3(0.0, 0.0, 150.0), 22.0, 'log'),     # back down to the tower, standing
    (63.9, V3(-120.0, -230.0, 70.0), V3(-10.0, -10.0, 140.0), 21.0),
    (65.4, V3(-43.3, -31.0, 1.7), V3(-40.4, -26.0, 1.85), 24.0),              # the newsstand: no papers
    (68.2, V3(-43.5, -32.0, 1.75), V3(-40.4, -26.0, 1.95), 24.0),
    (70.4, V3(-45.0, -62.0, 2.2), V3(-6.0, -6.0, 120.0), 18.0),              # up at the tower to close
    (TOTAL + 0.1, V3(-46.0, -66.0, 2.4), V3(-4.0, -4.0, 130.0), 18.0),
]
def _ang(a_, b_):
    return a_.normalized().rotation_difference(b_.normalized())
def camera_at(t):
    for i in range(len(CAMK) - 1):
        a_, b_ = CAMK[i], CAMK[i + 1]
        if t < b_[0] or i == len(CAMK) - 2: break
    t0, pa, ta, la = a_[:4]; t1, pb, tb, lb = b_[:4]; mode = b_[4] if len(b_) > 4 else 'ease'
    k = smooth(t0, t1, t) if t1 > t0 + 0.01 else (1.0 if t >= t1 else 0.0)
    fa = ta - pa; fb = tb - pb
    if mode == 'log':                                                   # height in log, ground track tied to the height
        za, zb = max(pa.z, 1.0), max(pb.z, 1.0); z = math.exp(lerp(math.log(za), math.log(zb), k)); u = (z - za) / (zb - za)
        p = V3(lerp(pa.x, pb.x, u), lerp(pa.y, pb.y, u), z)
        kd = u if zb > za else 1 - (1 - u)
        fw = Quaternion().slerp(_ang(fa, fb), k) @ fa.normalized()
        dist = math.exp(lerp(math.log(fa.length), math.log(fb.length), k))
        return p, p + fw * dist, lerp(la, lb, k)
    if mode == 'out':                                                   # pull straight back from a close subject: distance grows in log
        da, db = fa.length, fb.length; d_ = math.exp(lerp(math.log(da), math.log(db), k))
        tg = ta.lerp(tb, smooth(0.0, 1.0, k)); fw = Quaternion().slerp(_ang(fa, fb), k) @ fa.normalized()
        return tg - fw * d_, tg, lerp(la, lb, k)
    p = pa.lerp(pb, k); fw = Quaternion().slerp(_ang(fa, fb), k) @ fa.normalized()
    return p, p + fw * lerp(fa.length, fb.length, k), lerp(la, lb, k)

# cut the city down wherever the camera looks across it (sampled every 1/10 s, camera to its target)
_sight = []
for _i in range(int(TOTAL * 10) + 1):
    _cp, _ct, _ = camera_at(_i / 10.0)
    if _cp.z < 3000.0 and (_cp - OFF).length > 50.0:
        _q = _cp + (_ct - _cp).normalized() * min((_ct - _cp).length, 600.0)
        _sight.append((_cp, _q))
for _k in range(6): _sight.append((V3(-42.9, -80.0, 1.5), V3(-20.0 + 8 * _k, -20.0, 279.0)))     # frame one: the whole tower over the street
CITY_BL = build_city(_sight)
def white_k(t):
    w = 0.0
    for T_ in (T_WHITE1, T_WHITE2):
        w = max(w, smooth(T_ - 0.34, T_, t) if t < T_ else 1 - smooth(T_, T_ + 0.34, t))
    return w

def frame(f):
    t = story_t(f / FPS)
    cp, ct, ln = camera_at(t)
    alt = cp.z
    in_office = (cp - OFF).length < 50.0
    inside = (abs(cp.x) < TW - 0.15 and abs(cp.y) < TW - 0.15 and FLOOR_Z < cp.z < CEIL_Z)
    # the sky: storm at the power cut, night for the welding, dawn on the climb
    ks = smooth(36.3, 38.4, t) * (1 - smooth(42.4, 44.2, t))
    kn = smooth(42.4, 44.6, t) * (1 - smooth(52.9, 54.8, t))
    sky_set(ks, kn, alt)
    fl = flash_k(t); _wbg.inputs['Strength'].default_value += 6.0 * fl
    S.view_settings.exposure = 7.5 * white_k(t)
    # the city and the map
    far = alt > 6000.0
    for o in REGION_ONLY: o.hide_render = far or in_office
    REGION.hide_render = in_office
    BLD_LIT.outputs[0].default_value = kn
    skin_lit(kn, lerp(0.18, 0.04, smooth(45.0, 46.5, t)))
    cars_frame(t, not far and not in_office, kn)
    # the tower: the x-ray, the steel's glow, the lean, the damper
    xr = smooth(10.1, 11.2, t) * (1 - smooth(19.2, 19.4, t))
    xr = max(xr, smooth(T_WHITE2 - 0.01, T_WHITE2 + 0.01, t) * (1 - smooth(T_TOPPLE - 1.0, T_TOPPLE - 0.2, t)))          # the joint seen through the skin, then the whole tower
    xr = max(xr, smooth(37.6, 38.6, t) * (1 - smooth(43.0, 44.4, t)))                             # the crown in the storm
    xr = max(xr, smooth(45.4, 46.4, t) * (1 - smooth(53.0, 54.5, t)))                             # in to the welder, the plates
    BODY_T['xray'] = xr; SLABS['xray'] = xr
    body_on = not far and not in_office and not inside
    BODY_T.hide_render = not body_on
    for o in STEEL_SET + [JPLATES]: o.hide_render = xr < 0.02 or far or in_office
    bsdf(M_STEEL).inputs['Emission Strength'].default_value = 1.2 * smooth(10.6, 13.4, t) * (1 - smooth(14.5, 16.0, t))
    lean = 7.0 * smooth(T_TOPPLE - 0.3, T_TOPPLE + 1.0, t) ** 1.6 * (1 - smooth(37.3, 38.5, t))
    tower_lean(lean)
    damper_set(t, 1.0 if t < T_DARK else 0.0, xr > 0.02 and not far and not in_office and (t < 20 or 37.0 < t < 45.0))
    hero_frame(t, T_WHITE2 < t < 37.0, smooth(47.9, 50.0, t))
    for o in HJ_PARTS: o.hide_render = not (T_WHITE2 - 0.1 < t < 52.0)
    in_on = 45.2 < t < 51.2 and not far
    for o in INSIDE: o.hide_render = not in_on
    # the pass in and out through the south wall: open the wall near the camera so it never fills the frame
    if 45.0 < t < 52.0 and -27.0 < cp.y < -22.6:
        IN_WIN0.hide_render = True; BODY_T.hide_render = True
    welder_frame(t, 46.0 < t < 51.0)
    PL_PROG.outputs[0].default_value = lerp(-0.1, 1.12, smooth(T_PLATES - 0.3, 52.6, t))
    wind_frame(t, smooth(T_GUST - 0.3, T_GUST + 0.6, t) * (1 - smooth(36.6, 37.6, t)))
    map_frame(t, alt, far)
    # the office
    office_show(in_office)
    if in_office:
        draw_state(0 if t < word_of(5, 'wind') - 0.25 else 1 if t < word_of(5, 'corners') - 0.1 else 2 if t < T_MATH else 3)
        key = ('phone', int(t * 1.4) % 3 if t < VO[4][1] else 1)
        ENG.hide_render = False; ENG.data = MAN_BAKED[key]; ENG.matrix_world = Matrix.Translation(OFF); phone_frame(key, ENG.matrix_world)
    else: ENG.hide_render = True
    for o in NEWS: o.hide_render = far or in_office
    look(cp, ct, ln, 11.0)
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

