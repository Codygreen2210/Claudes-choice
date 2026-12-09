# Galloping Gertie: the Tacoma Narrows Bridge, 1940, one continuous camera. Summer: the road rolls in waves and people drive out to ride it.
# November 7: a 42 mph wind; Leonard Coatsworth drives on with Tubby in the back seat; the road starts to twist (one node at mid-span, every 5 s);
# his car slides, he gets out, is thrown down and crawls to the tower; 11:02 the suspenders snap and 600 ft of road falls 195 ft with the car;
# a diagram at the broken end (wind on the solid plate girders: flutter, not resonance); down to the wreck on the bottom, now a reef.
#   python3 tacoma3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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
TOTAL = VO[-1][1] + 1.6                                  # hold on the reef after the last line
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

# ================================================================ the world: the Tacoma Narrows, Puget Sound, 1940. The bridge runs along x (west -x .. east +x, Tacoma side east),
# the water runs north-south along y; the wind comes from the south-west and hits the deck side-on from -y.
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
T_NOV = B[3] - 0.9                         # the summer fades into November 7 (the hold before line 3)
T_NOV1 = VO[3][0] + 1.6
T_CAR = VO[4][0] - 1.0                     # Coatsworth's car rolls past the east tower
T_TWIST0 = word_of(5, 'whole') - 0.6       # "... and the whole road began to twist"
T_TWIST1 = VO[6][0] + 0.6                  # full twist
T_SLIDE = VO[7][0]                         # "His car began to slide"
T_OUT = word_of(7, 'got')                  # he gets out
T_THROWN = word_of(7, 'threw')             # the bridge throws him down
T_CRAWL = VO[8][0] - 0.3
T_SNAP = word_of(9, 'snapped') - 1.2       # the suspenders start to go
T_FALL = word_of(9, 'fell') - 0.5          # the 600 ft drop starts
T_SPLASH = T_FALL + math.sqrt(2 * 59.4 / 9.81)   # it meets the water
T_DIAG = VO[10][0] - 1.6                   # the diagram at the broken end
T_FLUT = VO[11][0]
T_DIVE = VO[12][0] - 0.4                   # under the water
print('story', {k: round(v, 2) for k, v in dict(nov=T_NOV, car=T_CAR, tw0=T_TWIST0, tw1=T_TWIST1, slide=T_SLIDE, out=T_OUT, thrown=T_THROWN, crawl=T_CRAWL,
                                                   snap=T_SNAP, fall=T_FALL, splash=T_SPLASH, diag=T_DIAG, flut=T_FLUT, dive=T_DIVE, total=TOTAL).items()})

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

# ---------------------------------------------------------------- distance haze (air, or green water once we go under)
FOG = [(0.62, 0.68, 0.74), 2600.0]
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

# ---------------------------------------------------------------- the sky: a sunny July sky that turns into the grey November gale (two photo skies, mixed)
wnt = W_.node_tree; wnt.nodes.clear()
_wc = wnt.nodes.new('ShaderNodeTexCoord'); _wm = wnt.nodes.new('ShaderNodeMapping'); wnt.links.new(_wc.outputs['Generated'], _wm.inputs['Vector'])
_wm.inputs['Rotation'].default_value = (0, 0, R(160))
def _envtex(pid):
    n = wnt.nodes.new('ShaderNodeTexEnvironment'); n.image = bpy.data.images.load(P._one(P._dir(pid), '*.hdr', '*.exr'), check_existing=True); wnt.links.new(_wm.outputs[0], n.inputs['Vector']); return n
_sum = _envtex('ph:kloofendal_48d_partly_cloudy_puresky'); _sto = _envtex('ph:kloofendal_overcast_puresky')
_wmix = wnt.nodes.new('ShaderNodeMix'); _wmix.data_type = 'RGBA'; wnt.links.new(_sum.outputs['Color'], _wmix.inputs['A']); wnt.links.new(_sto.outputs['Color'], _wmix.inputs['B'])
_wtint = wnt.nodes.new('ShaderNodeMix'); _wtint.data_type = 'RGBA'; _wtint.blend_type = 'MULTIPLY'; _wtint.inputs['Factor'].default_value = 1.0
wnt.links.new(_wmix.outputs['Result'], _wtint.inputs['A']); _wtint.inputs['B'].default_value = (1, 1, 1, 1)
_wbg = wnt.nodes.new('ShaderNodeBackground'); wnt.links.new(_wtint.outputs['Result'], _wbg.inputs['Color'])
_wout = wnt.nodes.new('ShaderNodeOutputWorld'); wnt.links.new(_wbg.outputs[0], _wout.inputs['Surface'])
SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(SUN)
SUN.rotation_euler = (R(38), 0, R(-35)); SUN.data.angle = R(1.2)
def sky_set(k, under=False):
    """k = 0 summer .. 1 the November gale"""
    _wmix.inputs['Factor'].default_value = k
    _wbg.inputs['Strength'].default_value = lerp(1.0, 0.85, k) * (1.3 if under else 1.0)
    _wtint.inputs['B'].default_value = (*([lerp(1.0, 0.92, k)] * 2 + [lerp(1.0, 1.0, k)]), 1)
    SUN.data.energy = lerp(4.2, 0.9, k) * (2.6 if under else 1.0); SUN.data.angle = R(lerp(1.2, 25.0, k))
    SUN.data.color = (1.0, lerp(0.96, 0.97, k), lerp(0.9, 1.0, k)) if not under else (0.55, 0.95, 0.85)
    set_fog(tuple(lerp(a_, b_, k) for a_, b_ in zip((0.70, 0.78, 0.86), (0.58, 0.62, 0.66))), lerp(7000.0 if not under else 40.0, 2600.0 if not under else 40.0, k))

# ---------------------------------------------------------------- the water: a fine ocean tile round the camera, a big rougher sea to the shores
M_SEA = mat('sea', (0.018, 0.045, 0.045), 0.14, ior=1.333)
_snt = M_SEA.node_tree; _sb = bsdf(M_SEA)
_fa = _snt.nodes.new('ShaderNodeAttribute'); _fa.attribute_name = 'foam'
_fn = tnoise(_snt, coord(_snt, 'Object'), 0.9, 8.0, 0.6); _fn2 = tnoise(_snt, coord(_snt, 'Object'), 4.0, 6.0, 2.0)
SEA_FOAMK = _snt.nodes.new('ShaderNodeValue'); SEA_FOAMK.outputs[0].default_value = 0.0
_foam = math_(_snt, 'MULTIPLY', math_(_snt, 'MULTIPLY', ramp_v(_snt, math_(_snt, 'MULTIPLY', _fa.outputs['Fac'], math_(_snt, 'ADD', _fn, 0.2)), 0.35, 0.95), ramp_v(_snt, _fn2, 0.42, 0.6)), SEA_FOAMK.outputs[0])
_snt.links.new(mixc(_snt, _foam, (0.018, 0.045, 0.045), (0.55, 0.58, 0.58)), _sb.inputs['Base Color'])
_snt.links.new(mixc(_snt, _foam, (0.05, 0.05, 0.05), (0.7, 0.7, 0.7)), _sb.inputs['Roughness'])
haze(M_SEA)
SEA = prim('plane', 'sea', M_SEA, loc=(0.0, 0.0, 0.0), size=1.0)
oc = SEA.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.repeat_x = 3; oc.repeat_y = 3; oc.size = 1.0
oc.spatial_size = 90; oc.resolution = 16; oc.viewport_resolution = 16; oc.wave_scale = 0.5; oc.choppiness = 1.0; oc.wind_velocity = 14.0; oc.random_seed = 5
oc.wave_alignment = 0.4; oc.wave_direction = math.radians(65)
oc.use_foam = True; oc.foam_layer_name = 'foam'; oc.foam_coverage = 0.15
for p_ in SEA.data.polygons: p_.use_smooth = True
bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get()
_sc = np.array([v.co[:] for v in SEA.evaluated_get(_dg).data.vertices]); SEA_OFF = Vector(((_sc[:, 0].min() + _sc[:, 0].max()) / 2, (_sc[:, 1].min() + _sc[:, 1].max()) / 2, 0))
SEA_HALF = float(_sc[:, 0].max() - _sc[:, 0].min()) / 2 - 1.0
_fv = [(0.0, 0.0, 0.0)]; _ff = []; _rings = [6, 20, 60, 160, 400, 1000, 2500, 9000, 40000, 250000]   # (out to 250 km so no sky shows past its rim from under the water)
for r_ in _rings:
    for k in range(96): a_ = 2 * math.pi * k / 96; _fv.append((r_ * math.cos(a_), r_ * math.sin(a_), 0.0))
for k in range(96): _ff.append((0, 1 + k, 1 + (k + 1) % 96))
for j in range(len(_rings) - 1):
    for k in range(96): k2 = (k + 1) % 96; b0 = 1 + j * 96; b1 = 1 + (j + 1) * 96; _ff.append((b0 + k, b1 + k, b1 + k2, b0 + k2))
M_FARSEA = mat('farsea', (0.008, 0.026, 0.03), 0.16, coat=0.0)
_fnt = M_FARSEA.node_tree; _fbm = _fnt.nodes.new('ShaderNodeBump'); FAR_BUMP = _fbm.inputs['Strength']; FAR_BUMP.default_value = 0.5
_fbm.inputs['Distance'].default_value = 1.0
_fsc = _fnt.nodes.new('ShaderNodeMapping'); _fsc.inputs['Scale'].default_value = (1.0, 0.45, 1.0); _fsc.inputs['Rotation'].default_value = (0, 0, R(-25))
_fnt.links.new(coord(_fnt, 'Object'), _fsc.inputs['Vector']); FAR_TIME = _fsc.inputs['Location']
_w1 = tnoise(_fnt, _fsc.outputs[0], 0.035, 4.0, 0.5); _w2 = tnoise(_fnt, _fsc.outputs[0], 0.22, 6.0, 0.8); _w3 = tnoise(_fnt, _fsc.outputs[0], 1.6, 4.0, 0.3)
FAR_CHOP = _fnt.nodes.new('ShaderNodeValue'); FAR_CHOP.outputs[0].default_value = 0.3
_wh = math_(_fnt, 'ADD', math_(_fnt, 'MULTIPLY', _w1, 1.0), math_(_fnt, 'MULTIPLY', math_(_fnt, 'ADD', math_(_fnt, 'MULTIPLY', _w2, 0.5), math_(_fnt, 'MULTIPLY', _w3, 0.12)), FAR_CHOP.outputs[0]))
_fnt.links.new(_wh, _fbm.inputs['Height']); _fnt.links.new(_fbm.outputs['Normal'], bsdf(M_FARSEA).inputs['Normal'])
# the gale's whitecaps: streaky white, stretched along the wind
FAR_FOAMK = _fnt.nodes.new('ShaderNodeValue'); FAR_FOAMK.outputs[0].default_value = 0.0
_wcap = math_(_fnt, 'MULTIPLY', math_(_fnt, 'MULTIPLY', ramp_v(_fnt, _w2, 0.62, 0.7), ramp_v(_fnt, tnoise(_fnt, _fsc.outputs[0], 0.6, 3.0, 0.0), 0.5, 0.62)), FAR_FOAMK.outputs[0])
_fnt.links.new(mixc(_fnt, _wcap, (0.008, 0.026, 0.03), (0.62, 0.65, 0.66)), bsdf(M_FARSEA).inputs['Base Color'])
_fnt.links.new(mixc(_fnt, _wcap, (0.16, 0.16, 0.16), (0.8, 0.8, 0.8)), bsdf(M_FARSEA).inputs['Roughness'])
haze(M_FARSEA)
FARSEA = mesh('farsea', _fv, _ff, M_FARSEA, smooth_=False); FARSEA.visible_shadow = False
M_UNDERSURF = emis('undersurf', (0.05, 0.18, 0.18), 1.0)                 # the surface seen from below: the same colour as the water
UDOME = prim('uv_sphere', 'udome', M_UNDERSURF, segments=32, ring_count=16, radius=300.0); UDOME.hide_render = True    # under water nothing past 300 m shows
for _a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'): setattr(UDOME, _a, False)
SEA.hide_render = True                                                  # (the fine ocean tile showed its edge from up high: the shaded far sea does it all)
def sea_at(x, y):
    FARSEA.location = (x, y, 0)
def sea_set(t, k):
    """t = film time, k = 0 a summer breeze .. 1 the 42 mph gale"""
    oc.time = 40.0 + t * lerp(1.0, 1.25, k); oc.wave_scale = lerp(0.45, 1.35, k); oc.choppiness = lerp(0.9, 1.3, k); oc.foam_coverage = lerp(0.05, 0.45, k)
    SEA_FOAMK.outputs[0].default_value = lerp(0.25, 1.0, k); FAR_FOAMK.outputs[0].default_value = k; FAR_BUMP.default_value = lerp(0.35, 0.6, k); FAR_CHOP.outputs[0].default_value = lerp(0.35, 1.2, k)
    FAR_TIME.default_value = (t * lerp(0.8, 2.2, k), t * lerp(1.5, 4.5, k), t * 0.15)
sea_at(0, 0)

# ---------------------------------------------------------------- the shores: steep wooded bluffs both sides of the Narrows (Tacoma east, Gig Harbor west)
def shore_x(y, side):
    return side * (575.0 + 70.0 * mnoise.noise(Vector((y * 0.0012, side * 3.1, 0.4))) + (0.0 if abs(y) > 400 else 0.0)) + side * 0.00002 * y * y
def ground_h(x, y):
    side = 1 if x > 0 else -1; d = (abs(x) - abs(shore_x(y, side)))            # metres inland from the shoreline (negative = out in the water)
    if d < 0: return max(-62.0, d * 0.55)
    bluff = 78.0 * smooth(0.0, 190.0, d) ** 0.8 + 18.0 * smooth(250.0, 1400.0, d)
    n_ = 9.0 * mnoise.noise(Vector((x * 0.004, y * 0.004, 1.7))) + 3.0 * mnoise.noise(Vector((x * 0.02, y * 0.02, 5.1)))
    return 1.5 + bluff + n_ * smooth(15.0, 120.0, d)
_gv = []; _gf = []; NX, NY = 150, 150
_gx = np.concatenate([np.linspace(-4200, -1400, 20, endpoint=False), np.linspace(-1400, 1400, 110, endpoint=False), np.linspace(1400, 4200, 20)])
_gy = np.concatenate([np.linspace(-6000, -1500, 25, endpoint=False), np.linspace(-1500, 1500, 100, endpoint=False), np.linspace(1500, 6000, 25)])
for y in _gy:
    for x in _gx: _gv.append((float(x), float(y), ground_h(float(x), float(y))))
nx_ = len(_gx)
for j in range(len(_gy) - 1):
    for i in range(nx_ - 1): _gf.append((j * nx_ + i, j * nx_ + i + 1, (j + 1) * nx_ + i + 1, (j + 1) * nx_ + i))
M_LAND = mat('land', (0.06, 0.09, 0.05), 0.9)
_lnt = M_LAND.node_tree; _lb = bsdf(M_LAND); _lco = coord(_lnt, 'Object'); _lz = sepz(_lnt, _lco).outputs['Z']
_trees = tnoise(_lnt, _lco, 0.09, 8.0, 0.5); _trees2 = tnoise(_lnt, _lco, 0.6, 4.0, 0.0)
_forest = mixc(_lnt, ramp_v(_lnt, math_(_lnt, 'MULTIPLY', _trees, _trees2), 0.15, 0.45), (0.012, 0.025, 0.014), (0.09, 0.13, 0.055))
_beach = (0.32, 0.29, 0.25); _rock = (0.22, 0.21, 0.19)
_geo = _lnt.nodes.new('ShaderNodeNewGeometry'); _nz = sepz(_lnt, _geo.outputs['Normal']).outputs['Z']
_cliff = ramp_v(_lnt, _nz, 0.75, 0.55)                                    # steep faces: bare earth and rock
_c1 = mixc(_lnt, _cliff, _forest, _rock)
_c2 = mixc(_lnt, ramp_v(_lnt, _lz, 3.0, 1.0), _c1, _beach)                # a strip of gravel beach at the waterline
_lnt.links.new(_c2, _lb.inputs['Base Color'])
_lbm = _lnt.nodes.new('ShaderNodeBump'); _lbm.inputs['Strength'].default_value = 1.0; _lnt.links.new(math_(_lnt, 'MULTIPLY', _trees2, 3.0), _lbm.inputs['Height']); _lnt.links.new(_lbm.outputs['Normal'], _lb.inputs['Normal'])
haze(M_LAND)
LAND = mesh('land', _gv, _gf, M_LAND, smooth_=True)
# the bottom of the Narrows where the wreck lies (seen only once we dive): mud and shell grit
M_BED = pbr('ph:brown_mud', 0.12, 'seabed', tint=(0.55, 0.62, 0.55)); haze(M_BED)
BED = box('seabed', (420, 420, 1.0), (150, 0, -55.5), M_BED)
# ================================================================ the bridge (1940): 2,800 ft main span, 1,100 ft side spans, a 39 ft wide two-lane deck stiffened only by
# 8 ft deep solid plate girders, 195 ft over the water. Built to real size in metres. Towers at x = +-X_T; the deck is a set of meshes whose vertices
# are moved every frame by the motion (rolling waves, then the one-node twist); the falling 600 ft piece is cut out of the main span.
X_T = 426.7; L_MAIN = 2 * X_T; X_ANC = 762.0; DZ = 59.4; TT = 130.0
Y_G = 5.85                                    # girder / cable planes (39 ft apart)
ZC = -0.75                                    # the twist axis (about mid-girder), road-top relative
XA, XB = 80.0, 80.0 + 182.9                   # the 600 ft piece that falls (east half of the main span)
M_PAINT = pbr('ph:green_metal_rust', 0.35, 'paint', tint=(0.55, 0.66, 0.6), sat=0.35, boxp=True); haze(M_PAINT)
M_ROAD = pbr('ph:brushed_concrete', 0.25, 'road', tint=(0.82, 0.8, 0.76), boxp=True); haze(M_ROAD)
M_CONC = pbr('ph:brushed_concrete', 0.08, 'pier', tint=(0.7, 0.68, 0.64), boxp=True); haze(M_CONC)
M_CABLE = mat('cable', (0.16, 0.17, 0.16), 0.45, 0.6); haze(M_CABLE)
M_LAMP = mat('lampglass', (0.85, 0.84, 0.78), 0.2); haze(M_LAMP)
M_STRIPE = mat('stripe', (0.78, 0.76, 0.7), 0.6); haze(M_STRIPE)

# ---------------------------------------------------------------- deck geometry (local: x along, y across, z up from the road top at the centre line)
def _ext(prof, xs, vs, fs, cap0=True, cap1=True):
    """extrude a closed (y, z) profile along xs"""
    n = len(prof); b0 = len(vs)
    for x in xs:
        for (y, z) in prof: vs.append((x, y, z))
    for i in range(len(xs) - 1):
        for k in range(n): k2 = (k + 1) % n; fs.append((b0 + i * n + k, b0 + i * n + k2, b0 + (i + 1) * n + k2, b0 + (i + 1) * n + k))
    if cap0: fs.append(tuple(b0 + k for k in range(n))[::-1])
    if cap1: fs.append(tuple(b0 + (len(xs) - 1) * n + k for k in range(n)))
def _box(c, s, vs, fs, rz=0.0):
    b0 = len(vs); cx, cy, cz = c; sx, sy, sz = s[0] / 2, s[1] / 2, s[2] / 2
    for dz in (-sz, sz):
        for dx, dy in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
            if rz: dx, dy = dx * math.cos(rz) - dy * math.sin(rz), dx * math.sin(rz) + dy * math.cos(rz)
            vs.append((cx + dx, cy + dy, cz + dz))
    fs += [(b0, b0 + 3, b0 + 2, b0 + 1), (b0 + 4, b0 + 5, b0 + 6, b0 + 7), (b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7)]
P_ROAD = [(-3.96, 0.0), (3.96, 0.0), (3.96, -0.22), (-3.96, -0.22)]
def P_CURB(s): return [(s * 3.96, -0.02), (s * 4.12, -0.02), (s * 4.12, 0.2), (s * 3.96, 0.2)][::s]
def P_WALK(s): return [(s * 4.12, -0.06), (s * 5.78, -0.06), (s * 5.78, 0.16), (s * 4.12, 0.16)][::s]
def P_GIRD(s):                                 # an I: bottom flange, web, top flange (8 ft deep)
    pts = [(5.6, -2.0), (6.1, -2.0), (6.1, -1.93), (5.88, -1.93), (5.88, 0.47), (6.1, 0.47), (6.1, 0.54), (5.6, 0.54), (5.6, 0.47), (5.82, 0.47), (5.82, -1.93), (5.6, -1.93)]
    return [(s * y, z) for y, z in pts][::s]
DECK = []                                      # each: dict(obj, base (N,3) local, mat slots)
def deck_piece(name, x0, x1, step=3.0, road=True, sides=True, extras=True):
    vs = []; fs = []; mi = []
    xs = list(np.arange(x0, x1, step)) + [x1]
    def add(fn, m_):
        n0 = len(fs); fn(); mi.extend([m_] * (len(fs) - n0))
    if road: add(lambda: _ext(P_ROAD, xs, vs, fs), 1)
    if sides:
        for s in (-1, 1):
            add(lambda s=s: _ext(P_CURB(s), xs, vs, fs), 1); add(lambda s=s: _ext(P_WALK(s), xs, vs, fs), 1); add(lambda s=s: _ext(P_GIRD(s), xs, vs, fs), 0)
    if extras:
        def fb():
            for x in np.arange(x0 + 2.0, x1 - 1.0, 7.62): _box((x, 0, -1.05), (0.35, 11.5, 1.6), vs, fs)                       # floor beams
        add(fb, 0)
        def lat():
            for x in np.arange(x0 + 2.0, x1 - 8.0, 7.62):                                                                    # lateral bracing (an X between beams)
                for sgn in (-1, 1): _box((x + 3.81, 0, -1.78), (0.18, 13.0, 0.12), vs, fs, rz=sgn * math.atan2(7.62, 11.4))
        add(lat, 0)
        def rail():
            for s in (-1, 1):
                _ext([(s * 5.82, 1.02), (s * 5.88, 1.02), (s * 5.88, 1.08), (s * 5.82, 1.08)][::s], xs, vs, fs)          # a pipe rail on posts over the girder
                for x in np.arange(x0 + 0.6, x1, 2.4): _box((x, s * 5.85, 0.8), (0.06, 0.06, 0.5), vs, fs)
        add(rail, 0)
        def lamps():
            for x in np.arange(x0 + 10.0, x1 - 3.0, 30.48):                                                                 # lamp posts every 100 ft, both sides
                for s in (-1, 1):
                    _box((x, s * 5.85, 3.2), (0.16, 0.16, 5.3), vs, fs); _box((x, s * 5.2, 5.75), (0.1, 1.3, 0.1), vs, fs)
        add(lamps, 0)
        def lampheads():
            for x in np.arange(x0 + 10.0, x1 - 3.0, 30.48):
                for s in (-1, 1): _box((x, s * 4.6, 5.62), (0.36, 0.36, 0.32), vs, fs)
        add(lampheads, 2)
        def stripe():
            for x in np.arange(x0 + 1.0, x1 - 3.0, 9.0): _box((x + 1.5, 0, 0.004), (3.0, 0.12, 0.012), vs, fs)              # the centre line
        add(stripe, 3)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate(); me.update()
    for p_, m_ in zip(me.polygons, mi): p_.material_index = m_; p_.use_smooth = False
    o = obj(name, me, M_PAINT)
    for m_ in (M_ROAD, M_LAMP, M_STRIPE): o.data.materials.append(m_)
    d = dict(obj=o, base=np.array(vs, dtype=np.float64), x0=x0, x1=x1, fall=None); DECK.append(d); return d
# the spans: west side, main (west part, the four falling pieces, east part), east side. The road slab runs through the towers; girders and walks stop at them.
D_WS = deck_piece('deck_ws', -X_ANC, -X_T - 1.9)
D_MW = deck_piece('deck_mw', -X_T + 1.9, XA)
FALLX = [XA, XA + 46.0, XA + 91.0, XA + 138.0, XB]
D_F = [deck_piece(f'deck_f{k}', FALLX[k], FALLX[k + 1]) for k in range(4)]
D_ME = deck_piece('deck_me', XB, X_T - 1.9)
D_ES = deck_piece('deck_es', X_T + 1.9, X_ANC)
for s in (-1, 1): deck_piece(f'deck_tw{s}', s * X_T - 1.95, s * X_T + 1.95, 1.3, True, False, False)        # road slab between the tower legs
# the approach roads on the bluffs (rest on the land)
for s in (-1, 1): box(f'approach{s}', (420, 8.2, 0.5), (s * (X_ANC + 205), 0, DZ - 0.25), M_ROAD)

# ---------------------------------------------------------------- the motion
MOT = dict(gal=0.0, tw=0.0, tw_t0=0.0)          # galloping amplitude (m), twist amplitude (rad), twist phase start
GAL_K = 2 * math.pi / 230.0; GAL_W = 2 * math.pi / 3.4; TW_P = 5.0
def deck_wt(x, t):
    """vertical displacement w (m) and twist th (rad) at x (array ok)"""
    x = np.asarray(x, dtype=np.float64); ax = np.abs(x)
    main = ax < X_T
    env = np.where(main, np.sin(np.pi * (x + X_T) / L_MAIN), 0.55 * np.sin(np.pi * np.clip((ax - X_T) / (X_ANC - X_T), 0, 1)))
    w = MOT['gal'] * env * np.sin(GAL_K * x - GAL_W * t) * np.where(main, 1.0, 0.7)
    th = np.where(main, MOT['tw'] * np.sin(2 * np.pi * (x + X_T) / L_MAIN) * math.sin(2 * math.pi * (t - MOT['tw_t0']) / TW_P), 0.0)
    return w, th
def deform(base, t):
    w, th = deck_wt(base[:, 0], t); c, s = np.cos(th), np.sin(th); y = base[:, 1]; z = base[:, 2] - ZC
    out = np.empty_like(base); out[:, 0] = base[:, 0]; out[:, 1] = y * c - z * s; out[:, 2] = DZ + ZC + y * s + z * c + w
    return out
def deck_mat(x, y, t, z=0.0):
    """world matrix of a thing riding on the deck at (x, y), road-top height z: twisted and pitched with the road"""
    w, th = deck_wt([x - 1.5, x, x + 1.5], t); th0 = float(th[1]); pitch = math.atan2(float(w[2] - w[0]), 3.0)
    p = deform(np.array([[x, y, z]]), t)[0]
    return Matrix.Translation(Vector(p)) @ Matrix.Rotation(th0, 4, 'X') @ Matrix.Rotation(-pitch, 4, 'Y')
def _set_verts(o, arr):
    o.data.vertices.foreach_set('co', arr.astype(np.float32).ravel()); o.data.update()

# ---------------------------------------------------------------- the falling piece: each quarter lets go in turn, drops 195 ft, rolls, and goes under
FALL_DT = [0.0, 0.35, 0.15, 0.55]               # when each part lets go after T_FALL (the middle two first)
FALL_ROT = [(R(14), R(-4)), (R(-9), R(2)), (R(11), R(3)), (R(-16), R(-5))]
def fall_tf(k, t):
    """(started, matrix) for falling piece k at time t: rigid, about its own centre at the moment it let go"""
    t0 = T_FALL + FALL_DT[k]
    if t < t0: return False, None
    tau = t - t0; c = Vector(((FALLX[k] + FALLX[k + 1]) / 2, 0.0, DZ - 0.8))
    t_hit = math.sqrt(2 * (DZ - 1.0) / 9.81)
    drop = 0.5 * 9.81 * tau * tau if tau < t_hit else (DZ - 1.0) + 9.81 * t_hit * 0.18 * (tau - t_hit) + 1.5 * (tau - t_hit) ** 2
    rk = min(1.0, tau / t_hit); rx, ry = FALL_ROT[k]
    M = Matrix.Translation(c - Vector((0, 0, drop))) @ Matrix.Rotation(rx * rk * rk, 4, 'X') @ Matrix.Rotation(ry * rk, 4, 'Y') @ Matrix.Translation(-c)
    return True, M
_FROZEN = {}
def deck_frame(t):
    for d in DECK:
        o = d['obj']; o.hide_render = False
        k = next((i for i, dd in enumerate(D_F) if dd is d), None)
        if k is not None:
            on, M = fall_tf(k, t)
            if on:
                if k not in _FROZEN: _FROZEN[k] = deform(d['base'], T_FALL + FALL_DT[k])
                fr = _FROZEN[k]; Mn = np.array(M); arr = fr @ Mn[:3, :3].T + Mn[:3, 3]
                _set_verts(o, arr); o.hide_render = float(M.translation.z) + DZ < -25.0; continue
            _FROZEN.pop(k, None)
        _set_verts(o, deform(d['base'], t))

# ---------------------------------------------------------------- the main cables (17.5 in) and the suspenders (every 50 ft)
def cable_z0(x):
    ax = abs(x)
    if ax <= X_T: return DZ + 2.6 + (TT - DZ - 2.6) * (x / X_T) ** 2
    u = (ax - X_T) / (X_ANC - X_T); return TT + (DZ + 1.5 - TT) * u - 9.0 * 4 * u * (1 - u)
CXS = np.concatenate([np.linspace(-X_ANC, -X_T, 60, endpoint=False), np.linspace(-X_T, X_T, 240, endpoint=False), np.linspace(X_T, X_ANC, 61)])
CAB_SEG = 10
def _cable_mesh(name):
    vs = []; fs = []; n = CAB_SEG
    for x in CXS:
        for k in range(n): vs.append((float(x), 0.0, 0.0))
    for i in range(len(CXS) - 1):
        for k in range(n): k2 = (k + 1) % n; fs.append((i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p_ in me.polygons: p_.use_smooth = True
    return obj(name, me, M_CABLE)
CABLES = {s: _cable_mesh(f'cable{s}') for s in (-1, 1)}
_ang = np.linspace(0, 2 * np.pi, CAB_SEG, endpoint=False); CAB_R = 0.32
SUSX = np.array([x for x in np.arange(-X_ANC + 15.24, X_ANC - 5, 15.24) if abs(abs(x) - X_T) > 4.0])
def _sus_mesh(name, n):
    vs = [(0, 0, 0)] * (8 * n); fs = []
    for i in range(n):
        b0 = 8 * i; fs += [(b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); return obj(name, me, M_CABLE)
SUS = {s: _sus_mesh(f'sus{s}', len(SUSX)) for s in (-1, 1)}
SUS_R = 0.09
_SUS_FALL = (SUSX > XA - 1) & (SUSX < XB + 1)
SNAP_T = {}                                       # suspender index -> the moment it snaps (east end of the piece first, running west)
_fi = np.where(_SUS_FALL)[0]
for j, i in enumerate(sorted(_fi, key=lambda i: -SUSX[i])): SNAP_T[int(i)] = T_SNAP + 0.11 * j + 0.05 * h1(i)
def edge_dz(x, s, t):
    """how far the girder top at (x, side s) has moved up from rest"""
    b = np.stack([x, np.full_like(x, s * Y_G), np.full_like(x, 0.54)], 1); return deform(b, t)[:, 2] - (DZ + 0.54), deform(b, t)
def cables_frame(t):
    for s in (-1, 1):
        dz, _ = edge_dz(CXS, s, t); dz = np.where(np.abs(CXS) < X_T, dz, dz * 0.3)
        # after the piece goes the cables spring up over it (they lost its weight)
        if t > T_FALL:
            k = smooth(T_FALL, T_FALL + 3.0, t); bump = 9.0 * k * np.exp(-((CXS - (XA + XB) / 2) / 160.0) ** 2); dz = dz * (1 - k * 0.6) + bump
        cz = np.array([cable_z0(x) for x in CXS]) + dz
        arr = np.zeros((len(CXS), CAB_SEG, 3)); arr[:, :, 0] = CXS[:, None]; arr[:, :, 1] = s * Y_G + CAB_R * np.cos(_ang)[None, :]; arr[:, :, 2] = cz[:, None] + CAB_R * np.sin(_ang)[None, :]
        _set_verts(CABLES[s], arr.reshape(-1, 3))
        cz_s = np.interp(SUSX, CXS, cz)
        _, bot = edge_dz(SUSX, s, t)
        top = np.stack([SUSX, np.full_like(SUSX, s * Y_G), cz_s - CAB_R], 1)
        bot = bot.copy()
        for i in np.where(_SUS_FALL)[0]:
            ts = SNAP_T[int(i)]
            if t >= ts:                           # snapped: the upper end whips up and hangs from the cable, short and swinging
                u = t - ts; ln = max(2.5, (top[i, 2] - bot[i, 2]) * math.exp(-u * 3.5)) * (1.0 - smooth(5.0, 6.0, u) * 0.999)   # (gone before the camera comes in close)
                sw = 1.2 * math.exp(-u * 1.2) * math.sin(u * 9.0 + i)
                bot[i] = top[i] + np.array([sw * 0.5, sw, -ln])
            else:
                k_ = next(kk for kk in range(4) if FALLX[kk] <= SUSX[i] <= FALLX[kk + 1] + 1e-6)
                on, M = fall_tf(k_, t)
                if on:
                    p = Vector((SUSX[i], s * Y_G, 0.54)); fr = Vector(deform(np.array([[p.x, p.y, p.z]]), T_FALL + FALL_DT[k_])[0]); bot[i] = np.array(M @ fr)
        n = len(SUSX); arr = np.zeros((n, 8, 3))
        offs = np.array([(-SUS_R, -SUS_R), (SUS_R, -SUS_R), (SUS_R, SUS_R), (-SUS_R, SUS_R)])
        for k in range(4):
            arr[:, k, 0] = bot[:, 0] + offs[k, 0]; arr[:, k, 1] = bot[:, 1] + offs[k, 1]; arr[:, k, 2] = bot[:, 2]
            arr[:, k + 4, 0] = top[:, 0] + offs[k, 0]; arr[:, k + 4, 1] = top[:, 1] + offs[k, 1]; arr[:, k + 4, 2] = top[:, 2]
        _set_verts(SUS[s], arr.reshape(-1, 3))

# ---------------------------------------------------------------- the towers (steel, two legs, struts and X bracing above the traffic) on concrete piers
def tower(sx):
    x0 = sx * X_T; vs = []; fs = []
    def leg(s):                                                         # tapered box leg 2.6 x 3.6 m at the base to 1.9 x 2.6 at the top
        b0 = len(vs); z0, z1 = 8.0, TT + 2.0
        for z, (hy, hx) in ((z0, (1.3, 1.8)), (z1, (0.95, 1.3))):
            for dx, dy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)): vs.append((x0 + dx, s * 6.9 + dy, z))
        fs.extend([(b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7), (b0 + 4, b0 + 5, b0 + 6, b0 + 7)])
    leg(-1); leg(1)
    def strut(z, h): _box((x0, 0, z), (1.6, 12.0, h), vs, fs)
    strut(DZ - 2.9, 1.6); strut(DZ + 7.2, 1.8); strut(TT + 1.2, 2.6); strut(TT - 30.0, 1.4); strut(34.0, 1.4)
    def xbr(z0_, z1_):                                                  # an X between the legs
        for sgn in (-1, 1):
            p0 = Vector((x0, -sgn * 5.9, z0_)); p1 = Vector((x0, sgn * 5.9, z1_)); c_ = (p0 + p1) / 2; ln = (p1 - p0).length; ang = math.atan2(p1.z - p0.z, p1.y - p0.y)
            b0 = len(vs)
            for dz in (-0.35, 0.35):
                for dx, dy in ((-0.45, -ln / 2), (0.45, -ln / 2), (0.45, ln / 2), (-0.45, ln / 2)):
                    yy = dy * math.cos(ang) - dz * math.sin(ang); zz = dy * math.sin(ang) + dz * math.cos(ang); vs.append((c_.x + dx, c_.y + yy, c_.z + zz))
            fs.extend([(b0, b0 + 3, b0 + 2, b0 + 1), (b0 + 4, b0 + 5, b0 + 6, b0 + 7), (b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7)])
    xbr(DZ + 8.1, TT - 30.7); xbr(TT - 29.3, TT + 0.0); xbr(9.0, 33.3); xbr(34.7, DZ - 3.7)
    me = bpy.data.meshes.new(f'tower{sx}'); me.from_pydata(vs, [], fs); me.validate(); me.update(); o = obj(f'tower{sx}', me, M_PAINT); bevel(o, 0.06, 1)
    for s in (-1, 1): box(f'saddle{sx}{s}', (4.0, 1.6, 1.4), (x0, s * Y_G, TT + 0.2), M_PAINT, bv=0.2)      # cable saddles on the tower tops
    pier = prim('cylinder', f'pier{sx}', M_CONC, loc=(x0, 0, -12.0), radius=1.0, depth=40.0, vertices=48, scale=(7.5, 13.0, 1.0)); bevel(pier, 0.3, 2)
    return o
TOWERS = [tower(-1), tower(1)]
for s in (-1, 1):                                                       # the anchorages: concrete blocks where the cables go into the bluffs
    box(f'anch{s}', (26, 24, 16), (s * (X_ANC + 10.0), 0, DZ - 6.0), M_CONC, bv=0.4)
DECK_OBJS = [d['obj'] for d in DECK]
# ================================================================ late-1930s sedans (fictional, no badges), built facing +x, wheels on z = 0. Coatsworth's is black, with
# Tubby (his daughter's cocker spaniel) in the back seat at the left rear window. Joyriders in other colours ride the summer waves.
def loftx(name, st, m, seg=32, parent=None):
    """stations (x, w, h, zc, n): superellipse |y/w|^n + |(z-zc)/h|^n = 1 at each x"""
    vs = []; fs = []
    for (x, w, h, zc, n) in st:
        for k in range(seg):
            a_ = 2 * math.pi * k / seg; c_, s_ = math.cos(a_), math.sin(a_)
            vs.append((x, w * math.copysign(abs(c_) ** (2.0 / n), c_), zc + h * math.copysign(abs(s_) ** (2.0 / n), s_)))
    ns = len(st)
    for i in range(ns - 1):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    c0 = len(vs); vs.append((st[0][0], 0, st[0][3])); fs += [(c0, (k + 1) % seg, k) for k in range(seg)]
    c1 = len(vs); vs.append((st[-1][0], 0, st[-1][3])); b_ = (ns - 1) * seg; fs += [(c1, b_ + k, b_ + (k + 1) % seg) for k in range(seg)]
    o = mesh(name, vs, fs, m, parent); return o
def half_ell(name, m, c, s, parent=None, seg=24):
    """the top half of an ellipsoid (a fender)"""
    vs = []; fs = []; nr = 8
    for j in range(nr + 1):
        ph_ = (math.pi / 2) * j / nr
        for k in range(seg): a_ = 2 * math.pi * k / seg; vs.append((c[0] + s[0] * math.cos(ph_) * math.cos(a_), c[1] + s[1] * math.cos(ph_) * math.sin(a_), c[2] + s[2] * math.sin(ph_)))
    for j in range(nr):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((j * seg + k, j * seg + k2, (j + 1) * seg + k2, (j + 1) * seg + k))
    o = mesh(name, vs, fs, m, parent); sol = o.modifiers.new('th', 'SOLIDIFY'); sol.thickness = 0.03; return o
M_CHROME = mat('chrome', (0.85, 0.86, 0.88), 0.12, 1.0)
M_TIRE = mat('tire', (0.03, 0.03, 0.03), 0.75)
M_CGLASS = mat('carglass', (0.6, 0.65, 0.66), 0.03, trans=1.0, ior=1.5)
M_SEAT = mat('seat', (0.09, 0.07, 0.06), 0.8, sheen=0.4)
M_HEADL = mat('headlamp', (0.9, 0.9, 0.85), 0.08, emit=(1.0, 0.95, 0.85), estr=0.0)
def car(name, col):
    root = empty(name); paint = mat(name + '_paint', col, 0.24, 0.2, coat=1.0); haze(paint)
    # the lower body: a long hood, the body under the windows, a sloped trunk
    st = [(2.42, 0.34, 0.22, 0.82, 2.4), (2.3, 0.4, 0.3, 0.84, 2.6), (1.9, 0.44, 0.33, 0.87, 2.8), (1.2, 0.5, 0.35, 0.9, 3.0), (0.95, 0.74, 0.33, 0.85, 3.2),
          (0.6, 0.82, 0.32, 0.83, 3.6), (-1.0, 0.83, 0.32, 0.83, 3.6), (-1.7, 0.81, 0.31, 0.82, 3.4), (-2.1, 0.74, 0.27, 0.76, 3.0), (-2.38, 0.6, 0.16, 0.66, 2.6)]
    loftx(name + '_body', st, paint, 32, root)
    # the cabin: roof, pillars, glass, two seat backs, a dark floor (seen through the windows)
    rf = box(name + '_roof', (2.3, 1.5, 0.12), (-0.48, 0, 1.69), paint, bv=0.05, parent=root); subsurf(rf, 2)
    for (px, rot_) in ((0.78, R(-22)), (-0.12, 0.0), (-1.58, R(25))):
        for s in (-1, 1): box(f'{name}_pil{px}{s}', (0.1, 0.07, 0.6), (px, s * 0.74, 1.4), paint, rot=(0, rot_, 0), parent=root)
    box(name + '_belt', (2.5, 1.6, 0.06), (-0.45, 0, 1.14), paint, bv=0.02, parent=root)
    door = empty(name + '_door', root, loc=(0.74, 0.8, 0.0))              # the driver's door (left side, +y), hinged at its front edge
    box(name + '_doorp', (0.86, 0.05, 0.6), (-0.43, 0.04, 0.84), paint, bv=0.02, parent=door)
    box(name + '_doorg', (0.8, 0.012, 0.42), (-0.43, -0.065, 1.38), M_CGLASS, parent=door)
    box(name + '_doorh', (0.12, 0.03, 0.025), (-0.75, 0.08, 1.0), M_CHROME, parent=door)
    for s in (-1, 1):
        if s < 0: box(f'{name}_glf{s}', (0.84, 0.012, 0.42), (0.33, s * 0.735, 1.38), M_CGLASS, parent=root)
        box(f'{name}_glr{s}', (1.36, 0.012, 0.42), (-0.85, s * 0.735, 1.38), M_CGLASS, parent=root)
    box(name + '_gwind', (0.012, 1.44, 0.5), (0.86, 0, 1.39), M_CGLASS, rot=(0, R(-22), 0), parent=root)
    box(name + '_grear', (0.012, 1.2, 0.36), (-1.67, 0, 1.4), M_CGLASS, rot=(0, R(25), 0), parent=root)
    box(name + '_seatf', (0.2, 1.36, 0.45), (0.0, 0, 1.3), M_SEAT, bv=0.05, parent=root)
    box(name + '_seatr', (0.25, 1.36, 0.42), (-1.45, 0, 1.28), M_SEAT, bv=0.05, parent=root)
    box(name + '_floor', (2.4, 1.44, 0.04), (-0.45, 0, 1.12), M_SEAT, parent=root)
    # fenders (the 30s teardrops), running boards, wheels, lamps, grille, bumpers
    for fx in (1.55, -1.45):
        for s in (-1, 1): half_ell(f'{name}_fen{fx}{s}', paint, (fx, s * 0.82, 0.42), (0.68, 0.17, 0.36), root)
    for s in (-1, 1): box(f'{name}_rb{s}', (1.9, 0.2, 0.04), (0.05, s * 0.86, 0.38), M_TIRE, parent=root)
    for wx in (1.55, -1.45):
        for s in (-1, 1):
            prim('cylinder', f'{name}_tire{wx}{s}', M_TIRE, root, loc=(wx, s * 0.82, 0.36), rot=(R(90), 0, 0), radius=0.36, depth=0.17, vertices=28)
            prim('cylinder', f'{name}_hub{wx}{s}', M_CHROME, root, loc=(wx, s * 0.915, 0.36), rot=(R(90), 0, 0), radius=0.17, depth=0.02, vertices=20)
    for s in (-1, 1):
        prim('uv_sphere', f'{name}_hl{s}', M_CHROME, root, loc=(2.18, s * 0.6, 0.98), segments=16, ring_count=8, radius=0.13, scale=(1.3, 1, 1))
        prim('cylinder', f'{name}_hlg{s}', M_HEADL, root, loc=(2.34, s * 0.6, 0.98), rot=(0, R(90), 0), radius=0.11, depth=0.02, vertices=20)
    for k in range(9): box(f'{name}_gr{k}', (0.03, 0.025, 0.5), (2.43, -0.28 + 0.07 * k, 0.8), M_CHROME, parent=root)
    for bx in (2.6, -2.52): box(f'{name}_bump{bx}', (0.09, 1.7, 0.12), (bx, 0, 0.5), M_CHROME, bv=0.03, parent=root)
    prim('cylinder', name + '_spare', M_TIRE, root, loc=(-2.5, 0, 0.82), rot=(0, R(90 - 20), 0), radius=0.35, depth=0.18, vertices=28)
    return root
CAR_C = car('car_coats', (0.02, 0.022, 0.025))
JOY = [car('car_joy0', (0.18, 0.32, 0.22)), car('car_joy1', (0.62, 0.55, 0.38)), car('car_joy2', (0.08, 0.13, 0.3)), car('car_joy3', (0.42, 0.06, 0.05))]
CAR_PARTS = {c.name: [c] + list(c.children_recursive) for c in [CAR_C] + JOY}
def car_show(c, on):
    for o in CAR_PARTS[c.name]: o.hide_render = not on

# ---------------------------------------------------------------- Tubby: a buff cocker spaniel, head and front paws up on the rear window sill (left side)
M_DOG = mat('dog', (0.55, 0.36, 0.17), 0.85, sheen=0.8); M_DOGEAR = mat('dogear', (0.42, 0.25, 0.11), 0.9, sheen=0.9); M_DOGD = mat('dogdark', (0.012, 0.01, 0.01), 0.25); M_DOGE = mat('dogeye', (0.02, 0.015, 0.01), 0.05, coat=1.0)
DOG = empty('tubby', CAR_C, loc=(-1.0, 0.36, 1.12))                   # sitting on the back seat, head at the open window (car's +y side)
M_COLLAR = mat('collar', (0.6, 0.06, 0.05), 0.5); M_TONGUE = mat('tongue', (0.85, 0.35, 0.38), 0.35, coat=0.6)
prim('uv_sphere', 'dogbody', M_DOG, DOG, loc=(0.0, -0.05, 0.12), segments=20, ring_count=12, radius=1.0, scale=(0.15, 0.2, 0.15))
prim('uv_sphere', 'doghead', M_DOG, DOG, loc=(0.0, 0.16, 0.38), segments=22, ring_count=14, radius=1.0, scale=(0.09, 0.1, 0.1))
prim('uv_sphere', 'dogmuzzle', M_DOG, DOG, loc=(0.0, 0.27, 0.35), segments=18, ring_count=10, radius=1.0, scale=(0.05, 0.08, 0.05))
prim('uv_sphere', 'dognose', M_DOGD, DOG, loc=(0.0, 0.345, 0.37), segments=12, ring_count=8, radius=1.0, scale=(0.027, 0.02, 0.022))
prim('uv_sphere', 'dogtongue', M_TONGUE, DOG, loc=(0.0, 0.3, 0.305), rot=(R(25), 0, 0), segments=12, ring_count=8, radius=1.0, scale=(0.025, 0.04, 0.008))
prim('cylinder', 'dogcollar', M_COLLAR, DOG, loc=(0.0, 0.1, 0.27), rot=(R(-25), 0, 0), radius=0.072, depth=0.022, vertices=20)
for s in (-1, 1):
    prim('uv_sphere', f'dogear{s}', M_DOGEAR, DOG, loc=(s * 0.085, 0.13, 0.31), rot=(R(-12), s * R(-6), 0), segments=16, ring_count=12, radius=1.0, scale=(0.028, 0.065, 0.135))
    prim('uv_sphere', f'dogeye{s}', M_DOGE, DOG, loc=(s * 0.042, 0.245, 0.41), segments=12, ring_count=8, radius=0.015)
    prim('uv_sphere', f'dogpaw{s}', M_DOG, DOG, loc=(s * 0.06, 0.26, 0.2), segments=12, ring_count=8, radius=1.0, scale=(0.035, 0.07, 0.035))
DOG_PARTS = [DOG] + list(DOG.children_recursive)
# a soft light inside Coatsworth's car so Tubby reads through the glass in the close ride-along
DOGLT = bpy.data.objects.new('doglight', bpy.data.lights.new('doglight', 'POINT')); S.collection.objects.link(DOGLT); DOGLT.parent = CAR_C
DOGLT.location = (-0.3, 0.0, 1.55); DOGLT.data.energy = 0.0; DOGLT.data.shadow_soft_size = 0.4; DOGLT.data.color = (1.0, 0.92, 0.8)
DOGLT.visible_glossy = False
_glr = bpy.data.objects['car_coats_glr1']; _glr.hide_render = True; CAR_PARTS['car_coats'].remove(_glr)      # his rear window (Tubby's side) is rolled down
# ================================================================ Leonard Coatsworth: the house MakeHuman man in a dark 1940 suit and a felt hat. Poses are set on his rig and
# BAKED into meshes (stand, reach, fall, crawl cycle); each frame swaps in the right one. He faces -Y in his own space.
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
for m_ in SUIT.data.materials: retint(m_, (0.11, 0.105, 0.1), 0.3)        # a dark wool suit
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
JACKET.data.materials.append(noisy(mat('coat', (0.075, 0.07, 0.065), 0.9, sheen=0.4), 300.0, 0.25, 0.05))
# shoes: his own feet painted as black leather (a pushed-out copy let skin show through on the insides)
BODY.data.materials.append(mat('shoes', (0.022, 0.017, 0.013), 0.32, coat=0.5)); _shoe_i = len(BODY.data.materials) - 1
for i in _bf: BODY.data.polygons[i].material_index = _shoe_i
JACKET.hide_render = True
# the t-shirt under the coat would poke through: drop the shirt's faces (keep the trousers)
_sbm = bmesh.new(); _sbm.from_mesh(SUIT.data)
bmesh.ops.delete(_sbm, geom=[f for f in _sbm.faces if f.calc_center_median().z > 0.95], context='FACES'); _sbm.to_mesh(SUIT.data); _sbm.free()
# a felt hat (fedora) on the head bone
M_HAT = mat('hat', (0.06, 0.05, 0.045), 0.8, sheen=0.5)
HAT = lathe('hat', [(0.0, 0.135), (0.07, 0.13), (0.095, 0.1), (0.1, 0.03), (0.105, 0.012), (0.17, 0.008), (0.175, 0.0), (0.09, -0.005), (0.0, -0.005)], 28, M_HAT)
MANCOL.objects.link(HAT); S.collection.objects.unlink(HAT)
HAT.parent = RIG; HAT.parent_type = 'BONE'; HAT.parent_bone = 'head'
_hb = RIG.data.bones['head']; HAT.matrix_world = RIG.matrix_world @ Matrix.Translation((0.0, -0.03, 1.6)); HAT.scale = (1.0, 1.12, 1.0)
HAT.hide_render = True
POSE_BONES = ['upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'spine01', 'spine03', 'neck01', 'head', 'foot.L', 'foot.R']
def set_pose(d):
    for n in POSE_BONES:
        b = PB[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = d.get(n, (0, 0, 0))
# front is -Y; legs swing forward with -X, arms forward with +X, L arm in with -Z (R with +Z)
def p_stand(ph=0.0):
    return {'upperarm01.L': (0.05, 0, -0.38), 'upperarm01.R': (0.05, 0, 0.38), 'lowerarm01.L': (0.2, 0, 0), 'lowerarm01.R': (0.2, 0, 0)}
def p_crouch(k):
    return {'upperleg01.L': (-1.3 * k, 0, 0.05), 'upperleg01.R': (-1.2 * k, 0, -0.05), 'lowerleg01.L': (1.9 * k, 0, 0), 'lowerleg01.R': (1.8 * k, 0, 0),
            'spine01': (0.45 * k, 0, 0), 'upperarm01.L': (0.6 * k, 0, -0.38), 'upperarm01.R': (0.5 * k, 0, 0.38), 'lowerarm01.L': (0.6 * k, 0, 0), 'lowerarm01.R': (0.6 * k, 0, 0)}
def p_stagger(ph):
    s_ = math.sin(ph)
    return {'upperleg01.L': (-0.45 * s_ - 0.1, 0, 0.12), 'upperleg01.R': (0.45 * s_ - 0.1, 0, -0.12), 'lowerleg01.L': (0.6 * max(0, math.sin(ph - 1.2)) + 0.2, 0, 0),
            'lowerleg01.R': (0.6 * max(0, math.sin(ph + math.pi - 1.2)) + 0.2, 0, 0), 'upperarm01.L': (0.4, 0, 0.55 + 0.2 * s_), 'upperarm01.R': (0.4, 0, -0.55 + 0.2 * s_),
            'lowerarm01.L': (0.4, 0, 0), 'lowerarm01.R': (0.4, 0, 0), 'spine01': (0.25, 0, 0.1 * s_)}
def p_fall(k):
    return {'upperleg01.L': (-0.5 * k, 0, 0.1), 'upperleg01.R': (-0.2 * k, 0, -0.1), 'lowerleg01.L': (0.9 * k, 0, 0), 'lowerleg01.R': (0.6 * k, 0, 0),
            'upperarm01.L': (1.2 + 0.3 * k, 0, -0.2), 'upperarm01.R': (1.2 + 0.3 * k, 0, 0.2), 'lowerarm01.L': (0.25, 0, 0), 'lowerarm01.R': (0.25, 0, 0),
            'spine01': (0.3 * k, 0, 0), 'neck01': (-0.3 * k, 0, 0)}
def p_crawl(ph):
    """hands and knees, body level: the whole figure is pitched forward 90 degrees on top of this (see man_frame)"""
    s_ = math.sin(ph); c_ = math.cos(ph)
    return {'upperleg01.L': (-1.55 - 0.28 * s_, 0, 0.06), 'upperleg01.R': (-1.55 + 0.28 * s_, 0, -0.06),
            'lowerleg01.L': (1.6 + 0.12 * c_, 0, 0), 'lowerleg01.R': (1.6 - 0.12 * c_, 0, 0),
            'upperarm01.L': (1.45 + 0.28 * s_, 0, -0.25), 'upperarm01.R': (1.45 - 0.28 * s_, 0, 0.25), 'lowerarm01.L': (0.1, 0, 0), 'lowerarm01.R': (0.1, 0, 0),
            'neck01': (-0.55, 0, 0), 'head': (-0.35, 0, 0), 'foot.L': (0.6, 0, 0), 'foot.R': (0.6, 0, 0)}
MAN_PARTS = [BODY, SUIT, JACKET, HAIR, EYES, LASH, BROW, HAT]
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
_bk(('stand', 0), p_stand())
for k in range(5): _bk(('crouch', k), p_crouch(k / 4))
for k in range(6): _bk(('stagger', k), p_stagger(2 * math.pi * k / 6))
for k in range(5): _bk(('fall', k), p_fall(k / 4))
NCRAWL = 8
for k in range(NCRAWL): _bk(('crawl', k), p_crawl(2 * math.pi * k / NCRAWL))
set_pose({}); bpy.context.view_layer.update()
# the crawl meshes are pitched forward by 90 degrees and lifted so knees and hands touch the ground (z = 0 in his own space)
def _low(me, Mx):
    vs = np.array([Mx @ v.co for v in me.vertices]); return vs
CRAWL_M = Matrix.Rotation(R(90), 4, 'X')
_lo = min(float((_low(MAN_BAKED[('crawl', k)], CRAWL_M))[:, 2].min()) for k in range(NCRAWL))
CRAWL_M = Matrix.Translation((0, 0, -_lo)) @ CRAWL_M
MAN_LOW = {k_: min(v.co.z for v in me_.vertices) for k_, me_ in MAN_BAKED.items()}     # feet height per pose (to stand him on the road)
MAN = bpy.data.objects.new('coatsworth', MAN_BAKED[('stand', 0)]); S.collection.objects.link(MAN); MAN.rotation_mode = 'XYZ'
MAN.hide_render = True
def man_set(key, Mw):
    MAN.data = MAN_BAKED[key]; MAN.matrix_world = Mw
# ================================================================ effects: the splash where the road hits the water, the wind lines of the diagram, the glow on the
# solid girder sides, and the wreck on the bottom (now a reef: plumose anemones, sea stars, kelp, rockfish).
# ---------------------------------------------------------------- the splash: spray thrown up along each piece as it hits (a geyser over 100 ft), and a foam patch
M_SPRAY = bpy.data.materials.new('spray'); M_SPRAY.use_nodes = True; _spn = M_SPRAY.node_tree; _spn.nodes.remove(_spn.nodes['Principled BSDF'])
_spd = _spn.nodes.new('ShaderNodeBsdfPrincipled'); _spd.inputs['Base Color'].default_value = (0.86, 0.89, 0.9, 1); _spd.inputs['Roughness'].default_value = 0.6
_spd.inputs['Emission Color'].default_value = (0.7, 0.74, 0.76, 1); _spd.inputs['Emission Strength'].default_value = 0.35
_spt = _spn.nodes.new('ShaderNodeBsdfTransparent'); _spm = _spn.nodes.new('ShaderNodeMixShader'); _spm.inputs['Fac'].default_value = 0.3
_spn.links.new(_spt.outputs[0], _spm.inputs[1]); _spn.links.new(_spd.outputs[0], _spm.inputs[2])
_spn.links.new(_spm.outputs[0], next(n for n in _spn.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface']); haze(M_SPRAY)
_sr = np.random.RandomState(7)
NSP = 2600; _ico = bmesh.new(); bmesh.ops.create_icosphere(_ico, subdivisions=1, radius=1.0); _IV = np.array([v.co[:] for v in _ico.verts]); _IF = [[v.index for v in f.verts] for f in _ico.faces]; _ico.free()
SPR = []                                     # (piece k, x, y, vx, vy, vz, size, delay)
for i in range(NSP):
    k = i % 4; x = _sr.uniform(FALLX[k] + 2, FALLX[k + 1] - 2); y = _sr.uniform(-7, 7)
    jet = _sr.rand() < 0.3                                                  # a third go straight up in tall jets (the geyser, over 100 ft)
    up = _sr.uniform(15.0, 24.0) if jet else _sr.uniform(4.0, 13.0); out = (_sr.uniform(0.5, 3.0) if jet else _sr.uniform(3.0, 14.0)) * (1 if y > 0 else -1)
    SPR.append((k, x, y, _sr.uniform(-2, 2), out, up, _sr.uniform(0.12, 0.55) * (1.4 if jet else 1.0), _sr.uniform(0.0, 0.35)))
_sv = []; _sf = []
for i in range(NSP):
    b0 = len(_sv); _sv += [tuple(v) for v in _IV]; _sf += [tuple(b0 + j for j in f_) for f_ in _IF]
_sme = bpy.data.meshes.new('spray'); _sme.from_pydata(_sv, [], _sf); _sme.update()
for p_ in _sme.polygons: p_.use_smooth = True
SPRAY = obj('spray', _sme, M_SPRAY); SPRAY.hide_render = True
def t_hit(k): return T_FALL + FALL_DT[k] + math.sqrt(2 * (DZ - 1.0) / 9.81)
def spray_frame(t):
    if t < t_hit(0) - 0.2 or t > t_hit(3) + 6.0: SPRAY.hide_render = True; return
    SPRAY.hide_render = False; arr = np.zeros((NSP, len(_IV), 3))
    for i, (k, x, y, vx, vy, vz, sz, dl) in enumerate(SPR):
        u = t - t_hit(k) - dl
        if u <= 0: arr[i] = (x, y, -30.0); continue
        dr = 1.0 - math.exp(-u * 0.35)                                   # air drag on the spray
        px = x + vx * dr / 0.35; py = y + vy * dr / 0.35; pz = vz * u - 0.5 * 9.81 * u * u * 0.8
        s_ = sz * (1.0 + 2.6 * u) * (1.0 if pz > -0.5 else max(0.0, 1.0 + pz / 3.0))
        if pz < -3.0 or s_ <= 0.01: arr[i] = (x, y, -30.0); continue
        arr[i] = _IV * s_ + np.array([px, py, max(pz, -2.0)])
    _set_verts(SPRAY, arr.reshape(-1, 3))
M_FOAMP = bpy.data.materials.new('foampatch'); M_FOAMP.use_nodes = True; _fpn = M_FOAMP.node_tree; _fpn.nodes.remove(_fpn.nodes['Principled BSDF'])
_fpb = _fpn.nodes.new('ShaderNodeBsdfPrincipled'); _fpb.inputs['Base Color'].default_value = (0.8, 0.83, 0.82, 1); _fpb.inputs['Roughness'].default_value = 0.7
_fpt = _fpn.nodes.new('ShaderNodeBsdfTransparent'); _fpm = _fpn.nodes.new('ShaderNodeMixShader')
FOAM_A = _fpn.nodes.new('ShaderNodeValue'); FOAM_A.outputs[0].default_value = 0.0
_fuv = sepz(_fpn, coord(_fpn, 'Generated')); _fr = math_(_fpn, 'LENGTH', 0.0) if False else None
_gx = math_(_fpn, 'SUBTRACT', _fuv.outputs['X'], 0.5); _gy = math_(_fpn, 'SUBTRACT', _fuv.outputs['Y'], 0.5)
_rr = math_(_fpn, 'SQRT', math_(_fpn, 'ADD', math_(_fpn, 'MULTIPLY', _gx, _gx), math_(_fpn, 'MULTIPLY', _gy, _gy)))
_fal = math_(_fpn, 'MULTIPLY', math_(_fpn, 'MULTIPLY', ramp_v(_fpn, _rr, 0.5, 0.25), ramp_v(_fpn, tnoise(_fpn, coord(_fpn, 'Object'), 0.25, 6.0, 1.0), 0.35, 0.6)), FOAM_A.outputs[0])
_fpn.links.new(_fal, _fpm.inputs['Fac']); _fpn.links.new(_fpt.outputs[0], _fpm.inputs[1]); _fpn.links.new(_fpb.outputs[0], _fpm.inputs[2])
_fpn.links.new(_fpm.outputs[0], next(n for n in _fpn.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface']); haze(M_FOAMP)
FOAMP = prim('plane', 'foampatch', M_FOAMP, loc=((XA + XB) / 2, 0, 0.35), size=1.0); FOAMP.hide_render = True
M_MIST = bpy.data.materials.new('mist'); M_MIST.use_nodes = True; _mn_ = M_MIST.node_tree; _mn_.nodes.remove(_mn_.nodes['Principled BSDF'])
_mv = _mn_.nodes.new('ShaderNodeVolumePrincipled'); _mv.inputs['Color'].default_value = (0.9, 0.92, 0.93, 1)
MIST_D = _mn_.nodes.new('ShaderNodeValue'); MIST_D.outputs[0].default_value = 0.0
_mg = sepz(_mn_, coord(_mn_, 'Generated')); _mgx = math_(_mn_, 'SUBTRACT', _mg.outputs['X'], 0.5); _mgy = math_(_mn_, 'SUBTRACT', _mg.outputs['Y'], 0.5); _mgz = math_(_mn_, 'SUBTRACT', _mg.outputs['Z'], 0.5)
_mr = math_(_mn_, 'ADD', math_(_mn_, 'ADD', math_(_mn_, 'MULTIPLY', _mgx, _mgx), math_(_mn_, 'MULTIPLY', _mgy, _mgy)), math_(_mn_, 'MULTIPLY', _mgz, _mgz))
_mden = math_(_mn_, 'MULTIPLY', math_(_mn_, 'MULTIPLY', ramp_v(_mn_, _mr, 0.25, 0.05), ramp_v(_mn_, tnoise(_mn_, coord(_mn_, 'Object'), 0.9, 6.0, 1.2), 0.35, 0.75)), MIST_D.outputs[0])
_mn_.links.new(_mden, _mv.inputs['Density']); _mn_.links.new(_mv.outputs[0], next(n for n in _mn_.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Volume'])
MISTS = []
for k in range(4):
    o = prim('ico_sphere', f'mist{k}', M_MIST, loc=((FALLX[k] + FALLX[k + 1]) / 2, 0, 0), subdivisions=2, radius=1.0); o.hide_render = True; MISTS.append(o)
def mist_frame(t):
    for k, o in enumerate(MISTS):
        u = t - t_hit(k)
        if u < 0 or u > 8.0: o.hide_render = True; continue
        o.hide_render = False; h = 8 + 26 * (1 - math.exp(-u * 1.1)); w = (FALLX[k + 1] - FALLX[k]) * 0.6 + 10 * u
        o.location.z = h * 0.45; o.scale = (w, 10 + 7 * u, h)
        MIST_D.outputs[0].default_value = 0.22 * min(1.0, u * 3.0) * max(0.0, 1.0 - u / 8.0)
def foam_frame(t):
    u = t - t_hit(0)
    if u < 0: FOAMP.hide_render = True; return
    FOAMP.hide_render = False; FOAMP.scale = (230 + 25 * u, 40 + 9 * u, 1); FOAM_A.outputs[0].default_value = min(1.0, u * 1.5) * max(0.25, 1.0 - u / 30.0)

# ---------------------------------------------------------------- the diagram: wind lines across the broken end (x = XA), from the wind side (-y) to the lee side (+y)
WIND_X = XA + 1.2
M_WIND = bpy.data.materials.new('windline'); M_WIND.use_nodes = True; _wn = M_WIND.node_tree; _wn.nodes.remove(_wn.nodes['Principled BSDF'])
_we = _wn.nodes.new('ShaderNodeEmission'); _we.inputs['Color'].default_value = (0.85, 0.93, 1.0, 1); _we.inputs['Strength'].default_value = 2.2
_wt = _wn.nodes.new('ShaderNodeBsdfTransparent'); _wm2 = _wn.nodes.new('ShaderNodeMixShader')
WIND_T = _wn.nodes.new('ShaderNodeValue'); WIND_T.outputs[0].default_value = 0.0
WIND_A = _wn.nodes.new('ShaderNodeValue'); WIND_A.outputs[0].default_value = 0.0
_wy = sepz(_wn, coord(_wn, 'Object')).outputs['Y']
_wph = math_(_wn, 'FRACT', math_(_wn, 'DIVIDE', math_(_wn, 'SUBTRACT', _wy, WIND_T.outputs[0]), 4.0))
_wdash = math_(_wn, 'MULTIPLY', ramp_v(_wn, _wph, 0.0, 0.35), ramp_v(_wn, _wph, 0.75, 0.55))
_wn.links.new(math_(_wn, 'MULTIPLY', _wdash, WIND_A.outputs[0]), _wm2.inputs['Fac']); _wn.links.new(_wt.outputs[0], _wm2.inputs[1]); _wn.links.new(_we.outputs[0], _wm2.inputs[2])
_wn.links.new(_wm2.outputs[0], next(n for n in _wn.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
WIND_Z = [-10.0, -7.6, -5.6, -4.1, -3.0, -2.1, 2.1, 3.0, 4.1, 5.6, 7.6, 10.0]
NWP = 180; WIND_SEG = 6
def _wind_mesh():
    n = len(WIND_Z); vs = [(0.0, 0.0, 0.0)] * (n * NWP * WIND_SEG); fs = []
    for l in range(n):
        b0 = l * NWP * WIND_SEG
        for i in range(NWP - 1):
            for k in range(WIND_SEG): k2 = (k + 1) % WIND_SEG; fs.append((b0 + i * WIND_SEG + k, b0 + i * WIND_SEG + k2, b0 + (i + 1) * WIND_SEG + k2, b0 + (i + 1) * WIND_SEG + k))
    me = bpy.data.meshes.new('wind'); me.from_pydata(vs, [], fs); me.update(); return obj('wind', me, M_WIND)
WIND = _wind_mesh(); WIND.hide_render = True
def wind_frame(t, on, th, zc_w, swirl):
    """streamlines in the (y, z) plane at WIND_X: they part round the deck section (tilted by th about the axis at world height zc_w) and roll into eddies behind it"""
    WIND.hide_render = not on
    if not on: return
    WIND_T.outputs[0].default_value = t * 9.0
    ys = np.linspace(-32.0, 30.0, NWP); out = np.zeros((len(WIND_Z), NWP, WIND_SEG, 3)); ang = np.linspace(0, 2 * np.pi, WIND_SEG, endpoint=False)
    for l, z0 in enumerate(WIND_Z):
        for i, y in enumerate(ys):
            # in the deck's own frame the line runs level at z0, bows away from the section, and near the section turns with it
            bump = math.exp(-(y / 8.0) ** 2); lz = z0 + math.copysign(1.0, z0) * 1.6 * math.exp(-(abs(z0) - 2.0) / 3.0) * bump; ly = y
            if y > 6.0 and abs(z0) < 4.5:                                  # eddies shed off the lee girder, bigger as the twist grows
                u = y - 6.0; amp = (0.3 + swirl * 1.5) * math.exp(-u / 12.0) * min(1.0, u / 3.0)
                ly += amp * math.sin(u * 0.8 - t * 3.0 + l); lz += amp * math.cos(u * 0.8 - t * 3.0 + l)
            a_ = th * math.exp(-(y / 13.0) ** 2); ca, sa = math.cos(a_), math.sin(a_)
            yw = ly * ca - lz * sa; zw = zc_w + ly * sa + lz * ca
            out[l, i, :, 0] = WIND_X + 0.045 * np.cos(ang); out[l, i, :, 1] = yw; out[l, i, :, 2] = zw + 0.045 * np.sin(ang)
    _set_verts(WIND, out.reshape(-1, 3))
# the girder ends glow orange while the narration names "solid steel sides" (two outlines that ride on the broken end)
M_GLOW = emis('glow', (1.0, 0.45, 0.08), 6.0)
GLOWS = []
for s in (-1, 1):
    g_ = empty(f'glow{s}')
    for (dy, dz, sy, sz) in ((0, 1.27, 0.55, 0.08), (0, -1.27, 0.55, 0.08), (-0.27, 0, 0.08, 2.6), (0.27, 0, 0.08, 2.6)):
        box(f'glowb{s}{dy}{dz}', (0.08, sy, sz), (0, dy, dz), M_GLOW, parent=g_)
    GLOWS.append((s, g_))
GLOW_PARTS = [o for _, g_ in GLOWS for o in [g_] + list(g_.children)]
def glow_frame(t, on):
    for o in GLOW_PARTS: o.hide_render = not on
    if not on: return
    for s, g_ in GLOWS: g_.matrix_world = deck_mat(XA - 0.05, s * 5.85, t, -0.73)

# ---------------------------------------------------------------- the wreck on the bottom (55 m down): four broken road pieces, bent, half sunk in the mud, grown over
M_WRECK = pbr('ph:green_metal_rust', 0.5, 'wreck', tint=(0.45, 0.5, 0.42), sat=0.4, boxp=True); haze(M_WRECK)
WRECK = []
_wr = random.Random(3)
for k in range(4):
    d = D_F[k]; base = d['base'].copy(); cx = (FALLX[k] + FALLX[k + 1]) / 2
    bend = _wr.uniform(-0.004, 0.004); tw = _wr.uniform(-0.25, 0.25)
    xl = base[:, 0] - cx; th = tw * xl / 25.0; c, s_ = np.cos(th), np.sin(th)
    y = base[:, 1]; z = base[:, 2]
    arr = np.stack([xl * 0.92, y * c - z * s_, y * s_ + z * c + bend * xl * xl], 1)
    me = d['obj'].data.copy(); me.name = f'wreck{k}'; o = obj(f'wreck{k}', me)
    o.data.materials.clear(); o.data.materials.append(M_WRECK)
    for _ in range(3): o.data.materials.append(M_WRECK)
    _set_verts(o, arr)
    o.location = (cx + _wr.uniform(-6, 6), _wr.uniform(-12, 12), -54.2); o.rotation_euler = (_wr.uniform(-0.5, 0.5), _wr.uniform(-0.12, 0.12), _wr.uniform(-0.35, 0.35))
    WRECK.append(o)
# sea life on the wreck: tall white plumose anemones, orange and purple sea stars, kelp ribbons, a few rockfish
M_ANEM = mat('anemone', (0.95, 0.93, 0.88), 0.6, sheen=0.8, emit=(0.5, 0.55, 0.5), estr=0.15); M_ANEMS = mat('anemstalk', (0.85, 0.8, 0.72), 0.5); M_ANEMO = mat('anemorange', (0.95, 0.5, 0.2), 0.6, sheen=0.8); haze(M_ANEMO); haze(M_ANEM); haze(M_ANEMS)
M_STAR = [mat('star0', (0.85, 0.32, 0.08), 0.7), mat('star1', (0.45, 0.12, 0.35), 0.7)]
for m_ in M_STAR: haze(m_)
M_KELP = mat('kelp', (0.25, 0.22, 0.06), 0.6, trans=0.2); haze(M_KELP)
M_FISH = mat('fish', (0.35, 0.3, 0.2), 0.5); haze(M_FISH)
bpy.context.view_layer.update()
LIFE = []
def _tops(o, n, rng):
    """n random points on the upward faces of a wreck piece (world)"""
    me = o.data; Mw = o.matrix_world; ups = [p_ for p_ in me.polygons if (Mw.to_3x3() @ p_.normal).z > 0.75 and p_.area > 0.05]
    pts = []
    for _ in range(n):
        p_ = rng.choice(ups); pts.append(Mw @ p_.center)
    return pts
_lr = random.Random(11)
_an_proto = lathe('anem_proto', [(0.0, 0.0), (0.1, 0.0), (0.075, 0.25), (0.085, 0.45), (0.12, 0.52), (0.0, 0.54)], 14, M_ANEM)
_cr = random.Random(5)                                                   # the plumose crown: a fluffy cluster of lobes on top
_cb = bmesh.new(); _cb.from_mesh(_an_proto.data)
for j in range(9):
    a_c = 2 * math.pi * j / 9; r_c = 0.11 if j % 3 else 0.05; m_ = Matrix.Translation((r_c * math.cos(a_c), r_c * math.sin(a_c), 0.58 + 0.06 * (j % 2))) @ Matrix.Diagonal((1, 1, 0.85, 1))
    bmesh.ops.create_icosphere(_cb, subdivisions=1, radius=0.09 + 0.02 * _cr.random(), matrix=m_)
_cb.to_mesh(_an_proto.data); _cb.free()
for p_ in _an_proto.data.polygons: p_.use_smooth = True
for o in WRECK:
    for p in _tops(o, 130, _lr):
        a_ = bpy.data.objects.new('anem', _an_proto.data); S.collection.objects.link(a_); a_.location = p; sc = _lr.uniform(0.9, 2.2); a_.scale = (sc, sc, sc * _lr.uniform(1.0, 1.8))
        a_.rotation_euler = (_lr.uniform(-0.2, 0.2), _lr.uniform(-0.2, 0.2), 0); LIFE.append(a_)
        if _lr.random() < 0.3: a_.material_slots[0].link = 'OBJECT'; a_.material_slots[0].material = M_ANEMO      # some of them orange
    for p in _tops(o, 16, _lr):
        st_ = empty('star', loc=p + Vector((0, 0, 0.03))); st_.rotation_euler = (0, 0, _lr.uniform(0, 6.28)); m_ = _lr.choice(M_STAR); sc = _lr.uniform(0.12, 0.22)
        for j in range(5):
            aa_ = 2 * math.pi * j / 5; prim('uv_sphere', 'arm', m_, st_, loc=(math.cos(aa_) * sc * 0.55, math.sin(aa_) * sc * 0.55, 0), rot=(0, 0, aa_), segments=8, ring_count=5, radius=1.0, scale=(sc * 0.6, sc * 0.13, sc * 0.08))
        LIFE.append(st_)
_an_proto.hide_render = True
KELP = []
for o in WRECK:
    for p in _tops(o, 10, _lr):
        ln = _lr.uniform(4.0, 9.0); KELP.append((tube('kelp', [p + Vector((0, 0, ln * i / 11)) for i in range(12)], lambda u: 0.09 * (1 - 0.5 * u), M_KELP, seg=5), p, ln, _lr.uniform(0, 6)))
def kelp_frame(t):
    for (o, p, ln, ph) in KELP:
        pts = [p + Vector((0.6 * (i / 11) ** 1.5 * math.sin(t * 0.8 + ph + i * 0.3), 0.4 * (i / 11) ** 1.5 * math.cos(t * 0.6 + ph), ln * i / 11)) for i in range(12)]
        _retube(o, pts, lambda u: 0.09 * (1 - 0.5 * u), 5)
def _retube(o, pts, r, seg):
    pts = [Vector(p) for p in pts]; n = len(pts); T0 = (pts[1] - pts[0]).normalized()
    up = Vector((0, 0, 1)) if abs(T0.z) < 0.9 else Vector((1, 0, 0)); Nn = T0.cross(up).normalized(); vs = []
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
        rr = r(i / (n - 1)) if callable(r) else r
        for k in range(seg): vs.append(pts[i] + (Nn * math.cos(2 * math.pi * k / seg) + Bn * math.sin(2 * math.pi * k / seg)) * rr)
    vs += [pts[0], pts[-1]]
    o.data.vertices.foreach_set('co', np.array(vs, dtype=np.float32).ravel()[:len(o.data.vertices) * 3]); o.data.update()
FISH = []
for i in range(30):
    f_ = prim('uv_sphere', f'fish{i}', M_FISH, loc=(0, 0, -50), segments=14, ring_count=8, radius=1.0, scale=(0.28, 0.07, 0.11))
    prim('cone', f'fishtail{i}', M_FISH, f_, loc=(-0.3, 0, 0), rot=(0, R(90), 0), radius1=0.09, radius2=0.0, depth=0.14, vertices=8, scale=(1, 0.3, 1))
    FISH.append((f_, _lr.uniform(0, 6.28), _lr.uniform(4, 14), _lr.uniform(-52, -45), _lr.uniform(0.15, 0.3)))
def fish_frame(t):
    for (f_, ph, rad, z, w) in FISH:
        a = ph + t * w; cx_ = WRECK[1].location.x + 12; f_.location = (cx_ + rad * math.cos(a), WRECK[1].location.y - 4 + rad * math.sin(a) * 0.6, z + 0.6 * math.sin(t * 0.5 + ph)); f_.rotation_euler = (0, 0, a + math.pi / 2)
UNDER = WRECK + LIFE + [o for (o, *_r) in KELP] + [o for (o, *_r) in FISH] + [c for (o, *_r) in FISH for c in o.children] + [c for l in LIFE for c in l.children] + [BED]
def under_show(on):
    for o in UNDER: o.hide_render = not on
# ================================================================ the timeline: one continuous camera through all of it
# camera rigs (each a function of t -> (pos, target, lens)); the film crossfades between them with smooth handoffs
DOOR_C = bpy.data.objects['car_coats_door']
T_STOP = 33.0
def coats_x(t):
    x0 = 488.0; v = 18.0; t0 = 17.5
    if t <= T_TWIST0: return x0 - v * (t - t0)
    d_ = T_STOP - T_TWIST0; u = min(t - T_TWIST0, d_)
    return x0 - v * (T_TWIST0 - t0) - (v * u - v * u * u / (2 * d_))
def coats_y(t):
    if t < T_SLIDE: return 2.0
    k = smooth(T_SLIDE, T_SLIDE + 1.2, t); ph = 2 * math.pi * (t - T_SLIDE) / TW_P
    y = 2.0 + k * 0.95 * math.sin(ph) * (1 - smooth(T_OUT, T_OUT + 1.5, t)) + smooth(T_OUT - 0.5, T_OUT + 2.5, t) * 0.9
    return clamp(y, 0.95, 3.0)
def car_mat(c, t):
    """Coatsworth's car on the road (faces -x), or riding its falling piece down"""
    if c is CAR_C:
        tl = T_FALL + FALL_DT[3]
        if t >= tl:
            on, M = fall_tf(3, t); return M @ car_mat(c, tl - 1e-4)
        x = coats_x(t); y = coats_y(t); yaw = math.pi + (R(7) * math.sin(2 * math.pi * (t - T_SLIDE) / TW_P + 0.8) * smooth(T_SLIDE, T_SLIDE + 1.0, t) if t > T_SLIDE else 0.0)
        return deck_mat(x, y, t, 0.0) @ Matrix.Rotation(yaw, 4, 'Z')
    i = JOY.index(c); x0, y0, v = JOY_RUN[i]; x = x0 + v * t
    return deck_mat(x, y0, t, 0.0) @ Matrix.Rotation(0.0 if v > 0 else math.pi, 4, 'Z')
JOY_RUN = [(170.0, -2.0, 12.0), (330.0, 2.0, -11.0), (40.0, -2.0, 13.0), (262.0, 2.0, -10.0)]
# ---- Coatsworth on foot: out of the door, back toward the rear door for Tubby, thrown down, crawling east to the tower
def man_state(t):
    """(mesh key, world matrix) or None"""
    if t < T_OUT - 0.25 or t > T_SNAP - 0.5: return None
    Mc = car_mat(CAR_C, min(t, T_OUT + 2.5))
    def on_deck(p_car, face_dir_car, extra=Matrix()):
        pw = Mc @ Vector(p_car); dw = (Mc.to_3x3() @ Vector(face_dir_car)); yaw = math.atan2(dw.y, dw.x) + math.pi / 2
        return deck_mat(pw.x, pw.y, t, 0.0) @ Matrix.Rotation(yaw, 4, 'Z') @ extra
    if t < T_OUT + 0.55:                                                      # rising out of the seat beside the open door
        k = smooth(T_OUT - 0.25, T_OUT + 0.55, t); key = ('crouch', int(round(2 * (1 - k))))
        return key, on_deck((0.3, 1.3, 0), (0, 1, 0), Matrix.Translation((0, 0, -MAN_LOW[key])))
    if t < T_THROWN:                                                          # stumbling back along the car toward the rear door
        k = smooth(T_OUT + 0.55, T_THROWN, t); p = Vector((0.3, 1.3, 0)).lerp(Vector((-0.95, 1.45, 0)), k)
        key = ('stagger', int(((t - T_OUT) * 1.6 * 6)) % 6)
        return key, on_deck(p, (lerp(0.0, -1.0, smooth(0.0, 0.3, k)), lerp(1.0, 0.15, smooth(0.0, 0.3, k)), 0), Matrix.Translation((0, 0, -MAN_LOW[key])))
    p0 = Vector((-0.95, 1.45, 0)); fd = (-1.0, 0.15, 0)
    if t < T_THROWN + 0.6:                                                    # thrown down onto his hands
        k = smooth(T_THROWN, T_THROWN + 0.6, t)
        key = ('fall', min(4, int(k * 5)))
        return key, on_deck(p0, fd, Matrix.Rotation(R(78) * k * k, 4, 'X') @ Matrix.Translation((0, 0, -MAN_LOW[key])))
    u = max(0.0, t - T_THROWN - 0.6); ck = int(u * 1.15 * NCRAWL) % NCRAWL
    pw = Mc @ p0; xw = pw.x + 0.55 * u                                       # crawling toward the east tower
    return ('crawl', ck), deck_mat(xw, pw.y + 0.25 * math.sin(u * 0.4), t, 0.0) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ CRAWL_M

def rig(t, n):
    """the camera rigs: (pos, target, lens)"""
    if n == 0: u = smooth(0.0, 6.0, t); return V3(340, -16.5, 63.4).lerp(V3(322, -15.5, 66.5), u), V3(90, 0, 60.5), 75.0
    if n == 1: return V3(446, -27, 124) + V3(-1.5, 0.5, 0) * (t - 8), V3(-120, 0, 56), 45.0
    if n == 2: return V3(441, -27, 122) + V3(-1.0, 0.3, 0) * (t - 11), V3(200, 0, 60), 75.0
    if n == 3:                                                                # the storm wide; then follow Coatsworth's car past the east tower
        k = smooth(18.0, 20.6, t); pc = car_mat(CAR_C, max(t, T_CAR - 2.0)).translation
        p0 = V3(522, -212, 97) + V3(-3.0, 1.5, -0.4) * (t - 16)
        return p0.lerp(V3(478, -118, 79), k), V3(320, 4, 63).lerp(pc + V3(0, 0, 1.0), smooth(17.6, 18.8, t)), lerp(30.0, 55.0, k)   # (off to the side so the tower never blocks him)
    if n == 4:                                                                # riding beside the car, at the rear window: Tubby looking out
        Mc = car_mat(CAR_C, t); return Mc @ V3(-0.2, 3.0, 1.85), Mc @ V3(-0.85, 0.45, 1.35), 28.0
    if n == 5:                                                                # up behind the car, looking west down the road
        xc = coats_x(t); k = smooth(25.6, 31.0, t)
        return V3(xc + 34, -3.6, DZ + 11).lerp(V3(336, 0.0, DZ + 4.6), k), V3(xc - 90, 0, DZ - 3).lerp(V3(80, 0, DZ + 0.3), k), lerp(30.0, 35.0, k)   # low down the road: it twists like a ribbon
    if n == 6:                                                                # beside the car: the slide, the door, the man
        Mc = car_mat(CAR_C, min(t, T_OUT + 2.5)); pc = Mc.translation; ms = man_state(max(t, T_OUT + 0.7))
        tg = (pc + V3(0.4, -1.4, 0.9)).lerp(ms[1].translation * 0.6 + pc * 0.4 + V3(0, 0, 0.8), smooth(T_OUT - 0.3, T_OUT + 0.9, t))
        return pc + V3(-10.0, -4.2, 5.4), tg, 30.0                         # over the road (outside the girder it rose into the view)
    if n == 7:                                                                # behind him as he crawls, the east tower ahead
        ms = man_state(min(t, T_SNAP - 0.6)); pm = ms[1].translation if ms else V3(252, 1.6, DZ)
        return pm + V3(-5.2, -2.4, 2.2), pm + V3(10.0, 0.6, 0.2), 32.0
    if n == 8:                                                                # close on the ropes as they snap, then back for the whole 600 ft and the splash
        k = smooth(47.2, 51.0, t)
        return V3(292, -42, 71).lerp(V3(312, -152, 86), k), V3(245, 0, 63).lerp(V3(172, 0, 38), k), lerp(28.0, 24.0, k)
    if n == 9: return V3(WIND_X + 14.5, -0.6 + 0.04 * (t - 56), DZ - 0.6 - 0.02 * (t - 56)), V3(XA, 0.0, DZ - 0.8), 26.0
    if n == 10:
        k = smooth(70.3, 73.8, t)
        pts = [V3(WIND_X + 14.5, 0.0, DZ - 0.6), V3(110, -20, 38), V3(128, -30, 6), V3(136, -26, -16), V3(140, -16, -46)]
        seg = min(3, int(k * 4)); u = k * 4 - seg; p0 = pts[max(seg - 1, 0)]; p1 = pts[seg]; p2 = pts[seg + 1]; p3 = pts[min(seg + 2, 4)]
        u2 = u * u; u3 = u2 * u; p = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)
        return p, V3(XA, 0, DZ - 0.8).lerp(V3(WRECK[1].location.x, WRECK[1].location.y, -53), smooth(0.02, 0.85, k)), 26.0
    if n == 11:                                                               # gliding low along the wreck, the anemones close by
        k = smooth(73.8, TOTAL, t); w1 = WRECK[1].location; w2 = WRECK[2].location
        return V3(140, -16, -46).lerp(V3(w2.x + 4, w2.y - 13, -49.5), k), V3(w1.x, w1.y, -53.5).lerp(V3(w2.x - 3, w2.y, -53.5), k), 24.0
# handoffs: (rig from, rig to, t0, t1[, lift][, 'pt' = both rigs look at the same thing: blend the target points so the aim stays on it])
HAND = [(0, 1, 4.6, 8.0), (1, 2, 10.0, 12.2), (2, 3, 13.8, 18.0), (3, 4, 21.8, 24.2, 6.0, 'pt'), (4, 5, 25.4, 28.4), (5, 6, 33.3, 36.4), (6, 7, 40.0, 42.2),
        (7, 8, 44.4, 47.0, 9.0), (8, 9, 53.0, 56.2), (9, 10, 70.3, 70.31), (10, 11, 73.8, 73.81)]
def camera_at(t):
    cur = 0
    for (a_, b_, t0, t1, *lift) in HAND:
        if t < t0: break
        if t < t1:                                                      # move along a line, but turn the view by the shortest arc (no whip when a near target hands off to a far one)
            k = smooth(t0, t1, t); pa, ta, la = rig(t, a_); pb, tb, lb = rig(t, b_)
            p = pa.lerp(pb, k); fa = (ta - pa); fb = (tb - pb); da, db = fa.length, fb.length
            if lift and lift[0]: p = p + V3(0, 0, lift[0] * math.sin(math.pi * k))         # arc up over the deck edge
            if len(lift) > 1 and lift[1] == 'pt':                      # (turning by the arc let the aim drift off the car into the tower leg)
                # Orbit in on the target: the camera's bearing from the target turns by the arc and its distance shrinks evenly (in log),
                # so the view turns at a steady rate. A straight line in swung the aim 6 deg a frame in the last few metres.
                T_ = ta.lerp(tb, smooth(t0, t0 + 0.5 * (t1 - t0), t)); ua, ub = pa - T_, pb - T_
                qo = ua.normalized().rotation_difference(ub.normalized()); u_ = Quaternion().slerp(qo, k) @ ua.normalized()
                return T_ + u_ * math.exp(lerp(math.log(ua.length), math.log(ub.length), k)) + V3(0, 0, lift[0] * math.sin(math.pi * k)), T_, lerp(la, lb, k)   # lifted: it came in low beside the girder
            q = fa.normalized().rotation_difference(fb.normalized()); fw = Quaternion().slerp(q, k) @ fa.normalized()
            return p, p + fw * lerp(da, db, k), lerp(la, lb, k)
        cur = b_
    return rig(t, cur)

def frame(f):
    t = story_t(f / FPS)                     # film time -> the picture's own clock (see read.json in the head)
    # weather: summer until the fade into November 7
    kn = smooth(T_NOV, T_NOV1, t)
    cp, ct, ln = camera_at(t); under = cp.z < -0.3
    sky_set(kn, under)
    if under: set_fog((0.05, 0.18, 0.18), 70.0)
    FARSEA.material_slots[0].material = M_UNDERSURF if under else M_FARSEA
    UDOME.hide_render = not under; UDOME.location = cp
    sea_set(t, kn); sea_at(cp.x, cp.y); under_show(t > T_DIVE - 1.0)
    # the motion of the road
    MOT['gal'] = lerp(1.45, 0.9, kn) * (1 - smooth(T_TWIST0 - 0.5, T_TWIST1 + 0.5, t)) + 0.12 * smooth(T_TWIST0, T_TWIST1, t)
    MOT['tw_t0'] = word_of(6, 'rose') - TW_P / 4                               # at full tilt on "rose"
    tw = 0.52 * smooth(T_TWIST0, T_TWIST0 + 2.2, t)
    if t > T_DIAG: tw = lerp(0.52, 0.42, smooth(T_DIAG, T_DIAG + 2.0, t))                          # resonance: a steady rock
    if t > T_FLUT: tw = lerp(0.42, 1.25, smooth(T_FLUT + 0.5, word_of(11, 'apart') + 0.2, t))       # flutter: each twist bigger than the last
    MOT['tw'] = tw
    deck_frame(t); cables_frame(t)
    # cars
    for i, c in enumerate(JOY):
        on = t < 15.3; car_show(c, on)
        if on: c.matrix_world = car_mat(c, t)
    con = T_CAR - 2.0 < t < T_SPLASH + 2.5 and not under
    car_show(CAR_C, con)
    if con:
        CAR_C.matrix_world = car_mat(CAR_C, t)
        if t > T_SPLASH + 0.6 and CAR_C.matrix_world.translation.z < -3.0: car_show(CAR_C, False)
    DOOR_C.rotation_euler = (0, 0, -R(62) * smooth(T_OUT - 0.5, T_OUT - 0.05, t))
    for o in DOG_PARTS: o.hide_render = not con
    DOG.rotation_euler = (0, 0, R(10) * math.sin(t * 1.3))
    # Coatsworth
    ms = man_state(t)
    MAN.hide_render = ms is None
    if ms: man_set(ms[0], ms[1])
    # the splash, the diagram, under the water
    spray_frame(t); foam_frame(t); mist_frame(t)
    if under: FOAMP.hide_render = True
    DOGLT.data.energy = 6.0 * smooth(T_CAR + 1.0, T_CAR + 2.5, t) * (1 - smooth(VO[4][1] + 0.5, VO[4][1] + 2.0, t))
    dg = T_DIAG + 0.5 < t < T_DIVE + 1.4
    wv, thv = deck_wt([WIND_X], t)
    WIND_A.outputs[0].default_value = smooth(T_DIAG + 0.5, T_DIAG + 2.5, t) * (1 - smooth(T_DIVE, T_DIVE + 1.2, t))
    wind_frame(t, dg, float(thv[0]), DZ + ZC + float(wv[0]), smooth(T_FLUT, word_of(11, 'apart'), t))
    glow_frame(t, word_of(11, 'solid') - 0.2 < t < word_of(11, 'sail', end=True) + 0.8)
    if t > T_DIVE - 1.0: kelp_frame(t); fish_frame(t)
    # the camera
    sh = shake(t, 0.05 * kn * (1 - smooth(T_DIAG, T_DIAG + 1, t)) * (0 if under else 1), 2.0, 1.3)
    look(cp + sh, ct, ln, 11.0 if not under else 8.0)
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
# ================================================================ CAMCHECK=1: fly the camera through every frame; report frames where it comes within 0.3 m of a thing's box
# (deck pieces are checked against the deck surface at the camera's x instead, since their boxes are huge)
if os.environ.get('CAMCHECK'):
    N_ = int(round(TOTAL_FILM * FPS)); hits = {}; prev = None; turns = []
    _r = [int(x) for x in os.environ.get('CAMRANGE', f'0,{N_}').split(',')]           # CAMRANGE=f0,f1 checks just a stretch
    for f in range(*_r):
        frame(f); bpy.context.view_layer.update(); cp = CAM.matrix_world.translation.copy(); fw = CAM.matrix_world.to_3x3() @ Vector((0, 0, -1))
        if prev is not None:
            a_ = math.degrees(prev.angle(fw)) if prev.length > 0 and fw.length > 0 else 0
            if a_ > 2.2: turns.append((f, round(a_, 1)))
        prev = fw
        for o in S.objects:
            if o.type != 'MESH' or o.hide_render or o.name.startswith(('deck_', 'cable', 'sus', 'land', 'sea', 'farsea', 'wind', 'spray', 'foampatch', 'seabed')): continue
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))); hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
            if all(lo[i] - 0.3 < cp[i] < hi[i] + 0.3 for i in range(3)): hits.setdefault(o.name, []).append(f)
        # the deck: any deck vertex within 0.5 m of the camera
        for d in DECK:
            o = d['obj']
            if o.hide_render: continue
            v = np.array([vv.co[:] for vv in o.data.vertices]); m_ = np.abs(v[:, 0] - cp.x) < 3.0
            if m_.any() and np.min(np.linalg.norm(v[m_] - np.array(cp), axis=1)) < 0.5: hits.setdefault(o.name, []).append(f)
        for s in (-1, 1):
            v = np.array([vv.co[:] for vv in SUS[s].data.vertices]).reshape(-1, 8, 3); c_ = v.mean(1)
            near = np.abs(c_[:, 0] - cp.x) < 1.0
            if near.any():
                for vv in v[near]:
                    lo = vv.min(0); hi = vv.max(0)
                    if all(lo[i] - 0.3 < cp[i] < hi[i] + 0.3 for i in range(3)): hits.setdefault(f'sus{s}', []).append(f)
        gh = ground_h(cp.x, cp.y)
        if cp.z < gh + 1.0: hits.setdefault('ground', []).append(f)
    for k_, v_ in hits.items(): print('CAMHIT', k_, v_[0], v_[-1], len(v_))
    print('TURNS', turns)
    print('CAMCHECK done', len(hits)); sys.exit(0)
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

