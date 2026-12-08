# The Flannan Isles lighthouse, 26 December 1900, first person: the relief keeper rows in to Eilean Mor (the light is dark, nobody at the landing), climbs
# the steps, opens the station door: a tidy kitchen, cleaned lamps, and on the peg rail one ordinary coat where three should hang. The west landing:
# twisted iron railings, a block of over a ton torn loose. A short outside reconstruction (three tiny figures, a huge wave, cut before it lands), the
# empty island, and back to the coat. Cut to black on "Why would the third man run out without his coat?"
#   python3 flan3d.py OUTDIR F0 F1 [--samples 32] [--scale 1.0] [--only f,f]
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
TOTAL = VO[-1][1] + 1.85                                 # hold on the coat after the question, then black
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

# ================================================================ the world: the open Atlantic between the Azores and Portugal, 4 December 1872. Grey, cold,
# a long swell, low cloud. No land anywhere.
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'props')); import props_bpy as P
P.set_scene_dir(HERE)
SP_ = json.load(open(os.path.join(HERE, 'lines.json')))
def word_t(i, k, end=False):
    """time line i's word k starts (or ends), spread over the line by word length"""
    w = SP_[i].split(); wt = [len(x.strip('.,?!')) + 2.0 for x in w]; a_, b_ = VO[i]
    return a_ + (b_ - a_) * sum(wt[:k + (1 if end else 0)]) / sum(wt)
# the twelve shots (hard cuts):
#  0 we spot her; the telescope (lines 0-1)   1 rowing over to her stern, the name (2)   2 on her deck: ropes, open hatches, the smashed compass (3)
#  3 the fore hatch: water in the hold; the sounding rod (4)   4 the galley (5)   5 the captain's cabin: the bed, the toys, the organ, the sword (6)
#  6 the empty lifeboat chocks (7, to "gone.")   7 the cabin table: the empty instrument case, the slate (7 rest, 8)   8 the sword on the table (9)
#  9 the reconstruction: night, the storm, the yawl pulls away on a line (10)   10 the yawl alone in the murk (11)   11 the stern: the rope trailing, the question (12)
SH = [0.0, B[2] - 0.12, B[3] - 0.05, B[4] - 0.05, B[5] - 0.05, B[6] - 0.05, VO[6][1] + 0.55, word_t(7, 4) - 0.12, B[9] - 0.05, B[10] - 0.05, B[11] - 0.05, B[12] - 0.05, TOTAL]
NSH = len(SH) - 1
RECON = (9, 10)
def shot_of(t):
    for k in range(NSH - 1, -1, -1):
        if t >= SH[k]: return k
    return 0
T_BLACK = VO[-1][1] + 1.35
print('shots', [round(x, 2) for x in SH], 'black', round(T_BLACK, 2), 'total', round(TOTAL, 2))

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
def base_out(m):
    b = bsdf(m); lk = next((l for l in m.node_tree.links if l.to_socket == b.inputs['Base Color']), None); return lk.from_socket if lk else None

FOG_COL = (0.50, 0.55, 0.60)
FOG = [FOG_COL, 330.0]
FOGN = []; FOGE = []
def haze(m, dist=None):
    """far things fade into the sea mist (emission mix by view distance)"""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    src = next((l.from_socket for l in nt.links if l.to_socket == out.inputs['Surface']), None)
    cd = nt.nodes.new('ShaderNodeCameraData')
    wv = nt.nodes.new('ShaderNodeValue'); wv.outputs[0].default_value = FOG[1]; FOGN.append(wv)
    dd = math_(nt, 'MAXIMUM', wv.outputs[0], 1.0)
    f = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'EXPONENT', math_(nt, 'DIVIDE', math_(nt, 'MULTIPLY', cd.outputs['View Distance'], -1.0), dd)))
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*FOG[0], 1); em.inputs['Strength'].default_value = 1.0; FOGE.append(em)
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs['Fac']); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface']); return m
def set_fog(col, dist):
    FOG[0] = col; FOG[1] = dist
    for n in FOGN: n.outputs[0].default_value = dist
    for e_ in FOGE: e_.inputs['Color'].default_value = (*col, 1)

# ---------------------------------------------------------------- sky: an overcast photo sky lights everything; the camera sees a soft cloud deck
ENV = P.hdri('ph:kloofendal_overcast', 0.9, 40)
wnt = W_.node_tree; bg_ = next(n for n in wnt.nodes if n.type == 'BACKGROUND'); bg_.inputs['Strength'].default_value = 0.9
lp_ = wnt.nodes.new('ShaderNodeLightPath'); gv = wnt.nodes.new('ShaderNodeTexCoord'); sz = sepz(wnt, gv.outputs['Generated'])
hor = math_(wnt, 'POWER', math_(wnt, 'MAXIMUM', sz.outputs['Z'], 0.0), 0.6)
cl1 = tnoise(wnt, gv.outputs['Generated'], 3.2, 8.0, 0.6); cl2 = tnoise(wnt, gv.outputs['Generated'], 11.0, 4.0, 0.0)
cloud = math_(wnt, 'ADD', math_(wnt, 'MULTIPLY', cl1, 0.75), math_(wnt, 'MULTIPLY', cl2, 0.25))
SKYC = wnt.nodes.new('ShaderNodeValToRGB'); SKYC.color_ramp.elements[0].position = 0.35; SKYC.color_ramp.elements[1].position = 0.72
wnt.links.new(cloud, SKYC.inputs['Fac'])
SKY_TOP = (0.34, 0.37, 0.41); SKY_DARK = (0.22, 0.25, 0.29)
SKYC.color_ramp.elements[0].color = (*SKY_DARK, 1); SKYC.color_ramp.elements[1].color = (*SKY_TOP, 1)
skyw = mixc(wnt, math_(wnt, 'MINIMUM', math_(wnt, 'MULTIPLY', hor, 3.0), 1.0), FOG_COL, SKYC.outputs['Color'])
skyb = wnt.nodes.new('ShaderNodeBackground'); wnt.links.new(skyw, skyb.inputs['Color']); skyb.inputs['Strength'].default_value = 1.0
SKYB = skyb
mxs = wnt.nodes.new('ShaderNodeMixShader'); wnt.links.new(lp_.outputs['Is Camera Ray'], mxs.inputs['Fac'])
wout = next(n for n in wnt.nodes if n.type == 'OUTPUT_WORLD'); wnt.links.new(bg_.outputs[0], mxs.inputs[1]); wnt.links.new(skyb.outputs[0], mxs.inputs[2])
wnt.links.new(mxs.outputs[0], wout.inputs['Surface'])
SKYMAP = wnt.nodes.new('ShaderNodeMapping'); wnt.links.new(gv.outputs['Generated'], SKYMAP.inputs['Vector'])
for k_ in range(len(wnt.links) - 1, -1, -1):
    l_ = wnt.links[k_]
    if l_.from_node == gv and l_.to_node.type == 'TEX_NOISE': wnt.links.new(SKYMAP.outputs[0], l_.to_socket)
def sky_drift(t): SKYMAP.inputs['Location'].default_value = (t * 0.0012, t * 0.0005, 0.0)

# ---------------------------------------------------------------- the ship's frame of reference (everything aboard her is parented to SHIP; she drifts, rolls, yaws)
SHIP = empty('ship')
SHIP_L = 31.0                                            # 103 ft
SHIP_X0, SHIP_X1 = -15.0, 15.6                           # stern (transom) .. stem at the deck
SHIP_HB = 3.9                                            # half beam (25.7 ft)

# ---------------------------------------------------------------- the sea: a rough ocean tile round the camera, a far sea to the horizon.
# Inside her hull the sea is see-through (the ocean plane cuts through the hold; only the hold's own water shows there).
M_SEA = mat('sea', (0.025, 0.045, 0.055), 0.08, ior=1.333)
_snt = M_SEA.node_tree; _sb = bsdf(M_SEA)
_fa = _snt.nodes.new('ShaderNodeAttribute'); _fa.attribute_name = 'foam'
_fn = tnoise(_snt, coord(_snt, 'Object'), 0.9, 8.0, 0.6)
_fn2 = tnoise(_snt, coord(_snt, 'Object'), 4.0, 6.0, 2.0)
_foam = math_(_snt, 'MULTIPLY', ramp_v(_snt, math_(_snt, 'MULTIPLY', _fa.outputs['Fac'], math_(_snt, 'ADD', _fn, 0.2)), 0.35, 0.95), ramp_v(_snt, _fn2, 0.42, 0.6))
_snt.links.new(mixc(_snt, _foam, (0.025, 0.045, 0.055), (0.5, 0.54, 0.56)), _sb.inputs['Base Color'])
_snt.links.new(mixc(_snt, _foam, (0.06, 0.06, 0.06), (0.7, 0.7, 0.7)), _sb.inputs['Roughness'])
haze(M_SEA)
def _hull_cut(nt, shader_out, out_sock, hx=14.6, hy=3.45):
    """mix to transparent where the shading point is inside her hull (ship-space ellipse)"""
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.object = SHIP; sp_ = sepz(nt, tc.outputs['Object'])
    ex = math_(nt, 'DIVIDE', math_(nt, 'SUBTRACT', sp_.outputs['X'], 0.3), hx); ey = math_(nt, 'DIVIDE', sp_.outputs['Y'], hy)
    r2 = math_(nt, 'ADD', math_(nt, 'MULTIPLY', ex, ex), math_(nt, 'MULTIPLY', ey, ey))
    inside = math_(nt, 'LESS_THAN', r2, 1.0)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(inside, mx.inputs['Fac']); nt.links.new(shader_out, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out_sock)
_so = next(n for n in _snt.nodes if n.type == 'OUTPUT_MATERIAL'); _ssrc = next(l.from_socket for l in _snt.links if l.to_socket == _so.inputs['Surface'])
_hull_cut(_snt, _ssrc, _so.inputs['Surface'])
SEA = prim('plane', 'sea', M_SEA, loc=(0.0, 0.0, 0.0), size=1.0)
oc = SEA.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.repeat_x = 2; oc.repeat_y = 2; oc.size = 1.0
oc.spatial_size = 70; oc.resolution = 18; oc.viewport_resolution = 18; oc.wave_scale = 1.4; oc.choppiness = 1.15; oc.wind_velocity = 15.0; oc.random_seed = 11
oc.wave_alignment = 0.35; oc.wave_direction = math.radians(200)
oc.use_foam = True; oc.foam_layer_name = 'foam'; oc.foam_coverage = 0.1
for p_ in SEA.data.polygons: p_.use_smooth = True
bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get()
_sc = np.array([v.co[:] for v in SEA.evaluated_get(_dg).data.vertices]); SEA_OFF = Vector(((_sc[:, 0].min() + _sc[:, 0].max()) / 2, (_sc[:, 1].min() + _sc[:, 1].max()) / 2, 0))
_fv = []; _ff = []
for k in range(160):
    a_ = 2 * math.pi * k / 160; _fv += [(69.0 * math.cos(a_), 69.0 * math.sin(a_), -0.05), (6000 * math.cos(a_), 6000 * math.sin(a_), -0.05)]
for k in range(160): k2 = (k + 1) % 160; _ff.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
M_FARSEA = mat('farsea', (0.02, 0.035, 0.045), 0.12, coat=0.4)
_fnt = M_FARSEA.node_tree; _fbm = _fnt.nodes.new('ShaderNodeBump'); _fbm.inputs['Strength'].default_value = 0.35
_fnt.links.new(tnoise(_fnt, coord(_fnt, 'Object'), 0.25, 6.0, 0.8), _fbm.inputs['Height']); _fnt.links.new(_fbm.outputs['Normal'], bsdf(M_FARSEA).inputs['Normal'])
haze(M_FARSEA)
_fo = next(n for n in _fnt.nodes if n.type == 'OUTPUT_MATERIAL'); _fsrc = next(l.from_socket for l in _fnt.links if l.to_socket == _fo.inputs['Surface'])
_hull_cut(_fnt, _fsrc, _fo.inputs['Surface'])
FARSEA = mesh('farsea', _fv, _ff, M_FARSEA, smooth_=False)
def sea_at(x, y):
    """put the fine ocean tile (140 m) centred on (x, y); the far sea ring follows"""
    SEA.location = Vector((x, y, 0)) - SEA_OFF; FARSEA.location = (x, y, 0)
sea_at(0.0, 0.0)
def sea_time(t): oc.time = 30.0 + t
def sea_h(p, t):
    """rough sea height at world (x, y) for floating things: the swell, not the chop"""
    return 0.45 * math.sin(p[0] * 0.09 + t * 0.8) + 0.3 * math.sin(p[1] * 0.11 - t * 0.65 + 1.3)
# ================================================================ the Mary Celeste: a two-masted brigantine, 103 ft, 282 tons, refitted in New York in 1872.
# Ship space: x forward (bow +), y to port, z up, origin on the waterline amidships. Everything aboard is parented to SHIP.
# As found (Deveau, Wright; the Gibraltar inquiry): jib and fore-topmast staysail set, foresail and upper fore-topsail gone, the lower fore-topsail
# hanging loose, the main staysail lying on the forward house, everything else furled; fore and lazarette hatches open with their covers on deck,
# the main hatch secure; the yawl gone from across the main hatch; the binnacle knocked out of place, its glass broken; ropes hanging over the sides.
SHIP_OBJS = []
def ship(o): SHIP_OBJS.append(o); return o
def deck_z(x): return 1.55 + 0.62 * (max(0.0, x) / SHIP_X1) ** 2 + 0.38 * (max(0.0, -x) / -SHIP_X0) ** 2
def hb(x):
    if x >= 0: return SHIP_HB * max(0.0, 1 - (x / SHIP_X1) ** 2.3) ** 0.6
    return SHIP_HB * (1 - 0.38 * (-x / -SHIP_X0) ** 2.6)
def keel_z(x):
    if x > 11.0: return lerp(-3.2, -0.9, ((x - 11.0) / (SHIP_X1 - 11.0)) ** 1.6)
    if x < -10.5: return lerp(-3.2, -0.3, ((-x - 10.5) / (-SHIP_X0 - 10.5)) ** 1.5)
    return -3.2
BUL = 0.95                                               # bulwark height above the deck
HULL_T = 0.17                                            # hull / bulwark thickness

# ---- materials
def ship_paint():
    m = bpy.data.materials.new('hullpaint'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    p_ = sepz(nt, coord(nt, 'Object'))
    seam = nt.nodes.new('ShaderNodeTexWave'); seam.wave_type = 'BANDS'; seam.bands_direction = 'Z'; seam.inputs['Scale'].default_value = 0.0
    zz = math_(nt, 'MULTIPLY', p_.outputs['Z'], 5.4)                    # planks ~0.185 m
    band = math_(nt, 'POWER', math_(nt, 'ABSOLUTE', math_(nt, 'SINE', math_(nt, 'MULTIPLY', zz, math.pi))), 0.15)
    bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.25; nt.links.new(band, bm_.inputs['Height'])
    wn = tnoise(nt, coord(nt, 'Object'), 0.8, 8.0, 0.4); wn2 = tnoise(nt, coord(nt, 'Object'), 9.0, 6.0, 0.0)
    nt.links.new(bm_.outputs['Normal'], b.inputs['Normal'])
    top = mixc(nt, math_(nt, 'MULTIPLY', ramp_v(nt, wn, 0.45, 0.75), 0.5), (0.028, 0.03, 0.032), (0.09, 0.085, 0.075))     # black paint, worn
    stripe = math_(nt, 'MULTIPLY', ramp_v(nt, p_.outputs['Z'], 1.45, 1.5), ramp_v(nt, math_(nt, 'MULTIPLY', p_.outputs['Z'], -1.0), -1.72, -1.67))
    top = mixc(nt, stripe, top, (0.55, 0.54, 0.5))                                       # a white plank-sheer stripe at deck level
    wl = ramp_v(nt, math_(nt, 'ADD', p_.outputs['Z'], math_(nt, 'MULTIPLY', wn2, 0.15)), 0.05, 0.25)
    low = mixc(nt, ramp_v(nt, wn, 0.3, 0.7), (0.07, 0.11, 0.07), (0.16, 0.13, 0.07))      # copper sheathing gone green and brown
    nt.links.new(mixc(nt, wl, low, top), b.inputs['Base Color'])
    nt.links.new(mixc(nt, wl, (0.45, 0.45, 0.45), (0.55, 0.55, 0.55)), b.inputs['Roughness'])
    return m
M_HULLP = haze(ship_paint())
M_INNER = pbr('ph:rough_wood', 1.1, 'inner', tint=(0.5, 0.42, 0.33), bump=0.8, boxp=True)
_int = M_INNER.node_tree; _ib = bsdf(M_INNER); _ic0 = base_out(M_INNER); _ip = sepz(_int, coord(_int, 'Object'))
_thr = math_(_int, 'ADD', 1.62, math_(_int, 'MULTIPLY', math_(_int, 'MULTIPLY', _ip.outputs['X'], _ip.outputs['X']), 0.0022))
_up = math_(_int, 'GREATER_THAN', _ip.outputs['Z'], _thr)
_int.links.new(mixc(_int, _up, mixc(_int, 0.55, _ic0, (0.18, 0.14, 0.1)), mixc(_int, 0.75, (0.62, 0.62, 0.58), _ic0)), _ib.inputs['Base Color'])   # bulwarks inside: old white paint
haze(M_INNER)
M_DECK = pbr('ph:wood_floor_deck', 0.55, 'deck', tint=(0.62, 0.62, 0.6), bump=1.0, rough_add=-0.12, sat=0.25); haze(M_DECK)     # wet, grey-bleached deck planks
M_WOODP = pbr('ph:weathered_plank_siding', 1.2, 'housewood', tint=(0.7, 0.7, 0.66), bump=1.0, boxp=True); haze(M_WOODP)   # painted deckhouses, worn
M_DWOOD = pbr('ph:dark_wood', 1.5, 'darkwood', tint=(0.6, 0.55, 0.5), bump=0.8, boxp=True, sat=0.45); haze(M_DWOOD)
M_SPAR = noisy(mat('spar', (0.17, 0.12, 0.08), 0.6, coat=0.15), 6.0, 0.25, 0.1); haze(M_SPAR)                         # varnished spars, gone dull
M_BLACKS = noisy(mat('mastblack', (0.03, 0.03, 0.03), 0.5), 8.0, 0.3, 0.1); haze(M_BLACKS)                          # tarred mastheads, yard arms
M_TAR = noisy(mat('tarred', (0.06, 0.05, 0.04), 0.6), 40.0, 0.3, 0.1); haze(M_TAR)                                 # standing rigging (tarred hemp)
M_ROPE = pbr('ph:Rope001', 9.0, 'rope', tint=(0.55, 0.48, 0.38), bump=1.0, boxp=True); haze(M_ROPE)
M_IRON = noisy(mat('iron', (0.04, 0.04, 0.042), 0.55, metal=0.6), 30.0, 0.3, 0.15); haze(M_IRON)
M_RUST = pbr('ph:rusty_metal_02', 1.5, 'rust', tint=(0.7, 0.6, 0.55), bump=0.8, boxp=True); haze(M_RUST)
M_BRASS = noisy(mat('brass', (0.42, 0.3, 0.12), 0.35, metal=1.0), 30.0, 0.35, 0.2); haze(M_BRASS)
M_GLASS = mat('glass', (0.8, 0.85, 0.85), 0.02, trans=1.0, ior=1.5); haze(M_GLASS)
M_PAINTW = pbr('ph:weathered_plank_siding', 1.6, 'whiteletter', tint=(0.85, 0.84, 0.8), bump=0.3, boxp=True)
def canvas(name, tint=(0.42, 0.4, 0.35), torn=0.0):
    m = pbr('ph:rough_linen', 1.4, name, tint=tint, bump=0.6, coord_='UV'); nt = m.node_tree; b = bsdf(m)
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Subsurface Weight'].default_value = 0.0
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = next(l.from_socket for l in nt.links if l.to_socket == out.inputs['Surface'])
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (*[c * 0.6 for c in tint], 1)
    ad = nt.nodes.new('ShaderNodeMixShader'); ad.inputs['Fac'].default_value = 0.3; nt.links.new(src, ad.inputs[1]); nt.links.new(tl.outputs[0], ad.inputs[2]); src = ad.outputs[0]
    wn = tnoise(nt, coord(nt, 'UV'), 3.0, 6.0, 0.3)
    nt.links.new(mixc(nt, ramp_v(nt, wn, 0.4, 0.7), base_out(m) if base_out(m) else (*tint, 1), (0.25, 0.23, 0.19)), b.inputs['Base Color'])   # stains
    if torn > 0:                                                       # rips and holes: noise cut out of the cloth
        uvs = sepz(nt, coord(nt, 'UV')); hn = tnoise(nt, coord(nt, 'UV'), 4.5, 8.0, 1.8)
        edge = math_(nt, 'ADD', math_(nt, 'MULTIPLY', hn, 1.0), math_(nt, 'MULTIPLY', uvs.outputs['Y'], torn))
        hole = math_(nt, 'GREATER_THAN', edge, 1.05)
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(hole, mx.inputs['Fac']); nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); src = mx.outputs[0]
    nt.links.new(src, out.inputs['Surface']); haze(m); return m
M_SAIL = canvas('sail'); M_SAILT = canvas('sailtorn', torn=0.75); M_FURL = canvas('furled', (0.36, 0.34, 0.29))

# ---- the hull: a loft of superellipse sections from the bulwark top on one side, under the keel, to the other side; solidified inward
def hull_loft():
    xs = list(np.linspace(SHIP_X0, SHIP_X1, 64)); K = 28; vs = []; fs = []
    for x in xs:
        b_ = max(hb(x), 0.04); kz = keel_z(x); tz = deck_z(x) + BUL
        u = x / SHIP_X1 if x > 0 else x / -SHIP_X0
        n_ = 3.4 - 1.7 * max(0.0, u) ** 1.5 - 0.9 * max(0.0, -u) ** 2
        for j in range(K + 1):
            th = math.pi * j / K; c_, s_ = math.cos(th), math.sin(th)
            y_ = b_ * math.copysign(abs(c_) ** (2 / n_), c_); z_ = tz - (tz - kz) * abs(s_) ** (2 / n_)
            if abs(c_) > 0.3: y_ *= 1.0 - 0.04 * (1 - (z_ - kz) / (tz - kz + 1e-6))        # a little flare at the top
            vs.append((x, y_, z_))
    for i in range(len(xs) - 1):
        for j in range(K): fs.append((i * (K + 1) + j, (i + 1) * (K + 1) + j, (i + 1) * (K + 1) + j + 1, i * (K + 1) + j + 1))
    fs.append(tuple(range(K + 1)))                                          # the transom (flat stern)
    o = mesh('hull', vs, fs, M_HULLP); o.data.materials.append(M_INNER)
    sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = HULL_T; sl.offset = -1.0; sl.material_offset = 1; sl.use_rim = True
    return ship(o)
HULL = hull_loft()
def rail_pts(side, x0=SHIP_X0 + 0.2, x1=SHIP_X1 - 0.4, n=60, dz=0.0, inset=0.0):
    out = []
    for x in np.linspace(x0, x1, n):
        out.append(Vector((x, side * (hb(x) * (1 - 0.04 * 0) - inset), deck_z(x) + BUL + dz)))
    return out
for sd in (-1, 1):
    ship(tube(f'caprail{sd}', rail_pts(sd, inset=HULL_T * 0.5, dz=0.03), 0.09, M_WOODP, seg=6))                  # the cap rail along the bulwark top
    ship(tube(f'rubrail{sd}', [p + Vector((0, sd * 0.06, -BUL - 0.05)) for p in rail_pts(sd, n=60)], 0.07, M_BLACKS, seg=6))
    for k, x in enumerate(np.linspace(SHIP_X0 + 0.8, SHIP_X1 - 2.0, 22)):                                      # bulwark stanchions inside
        y_ = sd * (hb(x) - HULL_T - 0.05)
        ship(box(f'stan{sd}_{k}', (0.12, 0.1, BUL - 0.05), (x, y_, deck_z(x) + BUL / 2), M_INNER))
ship(tube('taffrail', [Vector((SHIP_X0 + 0.05, sd * hb(SHIP_X0) * 0.98, deck_z(SHIP_X0) + BUL + 0.03)) for sd in np.linspace(-1, 1, 12)], 0.09, M_WOODP, seg=6))

# ---- the deck: a cambered grid, with holes for the open hatches and the cabin trunk (its floor is below the deck)
FORE_H = (10.2, 0.0, 1.7, 1.7); MAIN_H = (-0.6, 0.0, 2.4, 2.1); LAZ_H = (-13.75, -1.05, 0.85, 0.85)
CAB_X0, CAB_X1, CAB_HW = -12.55, -6.1, 2.15                        # the aft cabin trunk (house): x range, half width
FH_X0, FH_X1, FH_HW = 2.0, 6.3, 1.8                                # the forward house (galley and crew)
def in_rect(x, y, r, pad=0.0): return abs(x - r[0]) < r[2] / 2 + pad and abs(y - r[1]) < r[3] / 2 + pad
def deck_mesh():
    xs = np.arange(SHIP_X0 + 0.1, SHIP_X1 - 0.5, 0.2); NY = 34; vs = []; fs = []
    for x in xs:
        w = hb(x) - HULL_T + 0.02
        for j in range(NY + 1):
            yy = -w + 2 * w * j / NY; vs.append((x, yy, deck_z(x) + 0.13 * (1 - (yy / max(w, 0.1)) ** 2) - 0.02))
    for i in range(len(xs) - 1):
        for j in range(NY):
            cx = (xs[i] + xs[i + 1]) / 2; cy = (vs[i * (NY + 1) + j][1] + vs[i * (NY + 1) + j + 1][1]) / 2
            if in_rect(cx, cy, FORE_H) or in_rect(cx, cy, LAZ_H) or (CAB_X0 < cx < CAB_X1 and abs(cy) < CAB_HW): continue
            fs.append((i * (NY + 1) + j, i * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j))
    o = mesh('deck', vs, fs, M_DECK); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.1; sl.offset = -1.0; return ship(o)
DECK = deck_mesh()
def dz_at(x, y):
    w = hb(x) - HULL_T + 0.02; return deck_z(x) + 0.13 * (1 - (y / max(w, 0.1)) ** 2) - 0.02
def on_deck(x, y, h=0.0): return Vector((x, y, dz_at(x, y) + h + 0.03))

# ---- hatches: coamings; the main hatch closed (boards, a tarpaulin, battens); the fore and lazarette hatches open, covers lying beside them
def coaming(nm_, r, h=0.42, t=0.12, m=M_WOODP):
    x, y, lx, ly = r; z0 = dz_at(x, y) - 0.15
    for k, (c_, s_) in enumerate((((x, y + ly / 2 + t / 2), (lx + 2 * t, t)), ((x, y - ly / 2 - t / 2), (lx + 2 * t, t)), ((x + lx / 2 + t / 2, y), (t, ly)), ((x - lx / 2 - t / 2, y), (t, ly)))):
        ship(box(f'{nm_}c{k}', (s_[0], s_[1], h + 0.15), (c_[0], c_[1], z0 + (h + 0.15) / 2), m, bv=0.01))
    return z0 + h + 0.15
FORE_TOP = coaming('foreh', FORE_H); MAIN_TOP = coaming('mainh', MAIN_H, 0.45); LAZ_TOP = coaming('lazh', LAZ_H, 0.3, 0.09)
M_TARP = noisy(mat('tarp', (0.08, 0.08, 0.07), 0.55, coat=0.3), 8.0, 0.4, 0.2); haze(M_TARP)
ship(box('mainhcover', (MAIN_H[2] + 0.2, MAIN_H[3] + 0.2, 0.08), (MAIN_H[0], MAIN_H[1], MAIN_TOP + 0.03), M_TARP, bv=0.03))
for k in range(3): ship(box(f'batten{k}', (0.06, MAIN_H[3] + 0.3, 0.05), (MAIN_H[0] - 1.0 + k * 1.0, MAIN_H[1], MAIN_TOP + 0.08), M_IRON))
def hatch_boards(nm_, c, w, l, n, rot_z, m=M_WOODP):
    """the cover of an open hatch, lying on the deck as loose boards (slightly fanned)"""
    for k in range(n):
        p = c + Vector((math.cos(rot_z) * 0, 0, 0)) + Vector((-math.sin(rot_z), math.cos(rot_z), 0)) * ((k - (n - 1) / 2) * (w / n + 0.02))
        b = box(f'{nm_}{k}', (l, w / n - 0.01, 0.06), (p.x, p.y, dz_at(p.x, p.y) + 0.04 + 0.015 * (k % 2)), m, bv=0.008, rot=(0, R(1.5 * (k % 3 - 1)), rot_z + R(3 * math.sin(k * 2.1))))
        ship(b)
hatch_boards('forecov', Vector((FORE_H[0] + 0.2, 2.08, 0)), 1.9, 1.95, 5, R(8))
hatch_boards('lazcov', Vector((LAZ_H[0] + 0.05, LAZ_H[1] - 0.95, 0)), 0.9, 0.9, 3, R(-20))
# the empty chocks on the main hatch where the yawl sat (athwartships), and her gripes (lashings) hanging slack
for k, xo in enumerate((-0.85, 0.85)):
    c = Vector((MAIN_H[0] + xo, 0.0, MAIN_TOP + 0.07))
    vs_ = []; fs_ = []; NC = 14
    for j in range(NC + 1):
        yy = -1.15 + 2.3 * j / NC; zt = 0.12 + 0.55 * (abs(yy) / 1.15) ** 2
        vs_ += [(c.x - 0.1, c.y + yy, c.z), (c.x + 0.1, c.y + yy, c.z), (c.x + 0.1, c.y + yy, c.z + zt), (c.x - 0.1, c.y + yy, c.z + zt)]
    for j in range(NC):
        a0 = 4 * j; a1 = 4 * (j + 1)
        for q in range(4): fs_.append((a0 + q, a0 + (q + 1) % 4, a1 + (q + 1) % 4, a1 + q))
    fs_.append((0, 1, 2, 3)); fs_.append((4 * NC + 3, 4 * NC + 2, 4 * NC + 1, 4 * NC))
    ship(mesh(f'chock{k}', vs_, fs_, M_DWOOD, smooth_=False))
GRIPES = []
for k, xo in enumerate((-0.5, 0.5)):                                   # each gripe: made fast on one side, slack, lying over the empty chock
    p0 = Vector((MAIN_H[0] + xo, -1.4, MAIN_TOP + 0.1)); p1 = Vector((MAIN_H[0] + xo + 0.15, 0.3, MAIN_TOP + 0.22)); p2 = Vector((MAIN_H[0] + xo + 0.3, 1.2, dz_at(MAIN_H[0], 1.4) + 0.05))
    GRIPES.append(ship(tube(f'gripe{k}', [p0, p0.lerp(p1, 0.5) + Vector((0, 0, 0.12)), p1, p1.lerp(p2, 0.5) + Vector((0, 0, 0.08)), p2, p2 + Vector((0.25, 0.4, 0.0))], 0.03, M_ROPE, seg=8)))

# ---- the forward house (galley forward, crew aft), a door on the starboard side, a small window, the galley stovepipe
def wall_holes(name, p0, u, v, w, h, t, holes, m, nrm=None):
    u = Vector(u).normalized(); v = Vector(v).normalized(); n = Vector(nrm) if nrm else u.cross(v)
    cu = sorted({0.0, w} | {c for h_ in holes for c in (h_[0], h_[2])}); cv = sorted({0.0, h} | {c for h_ in holes for c in (h_[1], h_[3])})
    bm = bmesh.new()
    for i in range(len(cu) - 1):
        for j in range(len(cv) - 1):
            mu = (cu[i] + cu[i + 1]) / 2; mv = (cv[j] + cv[j + 1]) / 2
            if any(h_[0] < mu < h_[2] and h_[1] < mv < h_[3] for h_ in holes): continue
            c0 = Vector(p0) + u * cu[i] + v * cv[j]; du = u * (cu[i + 1] - cu[i]); dv = v * (cv[j + 1] - cv[j]); dn = n * t
            q = [bm.verts.new(c0 + a * du + b * dv + c * dn) for c in (0, 1) for b in (0, 1) for a in (0, 1)]
            for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([q[k] for k in f_])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name, me, m)
FH_Z0 = dz_at((FH_X0 + FH_X1) / 2, 0) - 0.12; FH_H = 2.05; FH_T = 0.1
FH_DOOR = (4.5, 0.75, 1.75)                                          # door: x centre, width, height (starboard wall)
FH_WIN = (5.7, 0.5, 0.42, 1.15)                                     # window on the starboard wall: x centre, w, h, sill height
ship(wall_holes('fh_s', (FH_X0, -FH_HW, FH_Z0), (1, 0, 0), (0, 0, 1), FH_X1 - FH_X0, FH_H, FH_T,
                [(FH_DOOR[0] - FH_X0 - FH_DOOR[1] / 2, 0.0, FH_DOOR[0] - FH_X0 + FH_DOOR[1] / 2, FH_DOOR[2]),
                 (FH_WIN[0] - FH_X0 - FH_WIN[1] / 2, FH_WIN[3], FH_WIN[0] - FH_X0 + FH_WIN[1] / 2, FH_WIN[3] + FH_WIN[2])], M_WOODP, nrm=(0, 1, 0)))
ship(wall_holes('fh_n', (FH_X0, FH_HW - FH_T, FH_Z0), (1, 0, 0), (0, 0, 1), FH_X1 - FH_X0, FH_H, FH_T,
                [(FH_WIN[0] - FH_X0 - FH_WIN[1] / 2, FH_WIN[3], FH_WIN[0] - FH_X0 + FH_WIN[1] / 2, FH_WIN[3] + FH_WIN[2])], M_WOODP, nrm=(0, 1, 0)))
ship(wall_holes('fh_f', (FH_X1 - FH_T, -FH_HW, FH_Z0), (0, 1, 0), (0, 0, 1), 2 * FH_HW, FH_H, FH_T, [], M_WOODP, nrm=(1, 0, 0)))
ship(wall_holes('fh_a', (FH_X0, -FH_HW, FH_Z0), (0, 1, 0), (0, 0, 1), 2 * FH_HW, FH_H, FH_T, [(1.3, 0.0, 2.3, 1.75)], M_WOODP, nrm=(1, 0, 0)))
ship(box('fh_part', (0.06, 2 * FH_HW - 0.2, FH_H), (4.05, 0, FH_Z0 + FH_H / 2), M_WOODP))                      # galley / crew partition
ship(box('fh_roof', (FH_X1 - FH_X0 + 0.3, 2 * FH_HW + 0.3, 0.1), ((FH_X0 + FH_X1) / 2, 0, FH_Z0 + FH_H + 0.05), M_WOODP, bv=0.02))
ship(box('fh_floor', (FH_X1 - FH_X0 - 0.2, 2 * FH_HW - 0.2, 0.05), ((FH_X0 + FH_X1) / 2, 0, FH_Z0 + 0.14), M_DWOOD))
FH_FLOOR = FH_Z0 + 0.165
FH_DOORLEAF = empty('fhdoor', loc=(FH_DOOR[0] + FH_DOOR[1] / 2, -FH_HW + 0.02, FH_Z0 + 0.02)); ship(FH_DOORLEAF)
_dl = box('fhdoorleaf', (FH_DOOR[1] - 0.04, 0.05, FH_DOOR[2] - 0.04), (-(FH_DOOR[1] - 0.04) / 2, 0, (FH_DOOR[2] - 0.04) / 2), M_WOODP, parent=FH_DOORLEAF)
FH_DOORLEAF.rotation_euler.z = R(100)                                # standing open
for k in range(2): ship(box(f'fhwinbar{k}', (0.03, 0.12, FH_WIN[2]), (FH_WIN[0] - 0.09 + 0.18 * k, -FH_HW + 0.03, FH_Z0 + FH_WIN[3] + FH_WIN[2] / 2), M_WOODP))
STOVEPIPE = ship(tube('stovepipe', [Vector((5.6, 0.6, FH_Z0 + FH_H + 0.06)), Vector((5.6, 0.6, FH_Z0 + FH_H + 0.9))], 0.08, M_RUST, seg=12))
ship(lathe('pipecap', [(0.0, 0.0), (0.22, 0.0), (0.12, 0.12), (0.0, 0.14)], 16, M_RUST, None, loc=(5.6, 0.6, FH_Z0 + FH_H + 0.95)))

# ---- the aft cabin trunk: raised 1.35 m over the deck, its floor 0.95 m below; three small windows a side, a skylight, the companion at its forward end
CAB_FL = deck_z(-9.0) - 1.15; CAB_TOP = deck_z(-9.0) + 1.05; CAB_T = 0.12
CWIN = [(-11.2, 0.4, 0.32), (-9.3, 0.4, 0.32), (-7.4, 0.4, 0.32)]       # x centre, w, h (centre at 0.6 m below the top)
for sd, nm_ in ((-1, 's'), (1, 'p')):
    y0 = sd * CAB_HW - (CAB_T if sd > 0 else 0)
    ship(wall_holes(f'cab_{nm_}', (CAB_X0, y0, CAB_FL), (1, 0, 0), (0, 0, 1), CAB_X1 - CAB_X0, CAB_TOP - CAB_FL, CAB_T,
                    [(x - CAB_X0 - w / 2, CAB_TOP - CAB_FL - 0.6 - h / 2, x - CAB_X0 + w / 2, CAB_TOP - CAB_FL - 0.6 + h / 2) for x, w, h in CWIN], M_WOODP, nrm=(0, 1, 0)))
CDOOR = (0.0, 0.85, 1.9)
ship(wall_holes('cab_a', (CAB_X0, -CAB_HW, CAB_FL), (0, 1, 0), (0, 0, 1), 2 * CAB_HW, CAB_TOP - CAB_FL, CAB_T, [], M_WOODP, nrm=(1, 0, 0)))
ship(wall_holes('cab_f', (CAB_X1 - CAB_T, -CAB_HW, CAB_FL), (0, 1, 0), (0, 0, 1), 2 * CAB_HW, CAB_TOP - CAB_FL, CAB_T,
                [(CAB_HW - CDOOR[1] / 2, CAB_TOP - CAB_FL - 1.6, CAB_HW + CDOOR[1] / 2, CAB_TOP - CAB_FL)], M_WOODP, nrm=(1, 0, 0)))
SKY_X, SKY_L, SKY_W = -9.6, 1.6, 1.1
def cab_roof():
    xs = np.linspace(CAB_X0 - 0.1, CAB_X1 + 0.1, 30); NY = 16; vs = []; fs = []
    for x in xs:
        for j in range(NY + 1):
            yy = -(CAB_HW + 0.1) + 2 * (CAB_HW + 0.1) * j / NY; vs.append((x, yy, CAB_TOP + 0.08 * (1 - (yy / (CAB_HW + 0.1)) ** 2)))
    for i in range(len(xs) - 1):
        for j in range(NY):
            cx = (xs[i] + xs[i + 1]) / 2; cy = (vs[i * (NY + 1) + j][1] + vs[i * (NY + 1) + j + 1][1]) / 2
            if abs(cx - SKY_X) < SKY_L / 2 and abs(cy) < SKY_W / 2: continue
            fs.append((i * (NY + 1) + j, i * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j))
    o = mesh('cabroof', vs, fs, M_WOODP); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.08; sl.offset = 1.0; return ship(o)
cab_roof()
for k, (c_, s_) in enumerate((((SKY_X, SKY_W / 2 + 0.05), (SKY_L + 0.2, 0.1)), ((SKY_X, -SKY_W / 2 - 0.05), (SKY_L + 0.2, 0.1)), ((SKY_X + SKY_L / 2 + 0.05, 0), (0.1, SKY_W)), ((SKY_X - SKY_L / 2 - 0.05, 0), (0.1, SKY_W)))):
    ship(box(f'skyc{k}', (s_[0], s_[1], 0.32), (c_[0], c_[1], CAB_TOP + 0.2), M_WOODP))
for sd in (-1, 1):                                                        # the skylight's two sloped glazed lids
    piv = empty(f'skylid{sd}', loc=(SKY_X, 0.0, CAB_TOP + 0.62)); ship(piv)
    piv.rotation_euler.x = sd * R(-28)
    box(f'skyglass{sd}', (SKY_L, SKY_W / 2 + 0.06, 0.02), (0, sd * (SKY_W / 4 + 0.03), 0), M_GLASS, parent=piv)
    for j in range(4): box(f'skybar{sd}{j}', (0.04, SKY_W / 2 + 0.06, 0.05), (-SKY_L / 2 + SKY_L * j / 3, sd * (SKY_W / 4 + 0.03), 0.02), M_WOODP, parent=piv)
    for j in range(3): box(f'skyrod{sd}{j}', (0.015, SKY_W / 2, 0.015), (-SKY_L / 2 + 0.2 + j * (SKY_L - 0.4) / 2, sd * (SKY_W / 4), 0.06), M_BRASS, parent=piv)
for x, w, h in CWIN:                                                      # window frames and glass
    for sd in (-1, 1):
        ship(box(f'cwg{x}{sd}', (w, 0.02, h), (x, sd * (CAB_HW - CAB_T / 2), CAB_TOP - 0.6), M_GLASS))
        ship(box(f'cwf{x}{sd}', (w + 0.1, 0.06, 0.05), (x, sd * (CAB_HW + 0.01), CAB_TOP - 0.6 - h / 2 - 0.02), M_WOODP))
        ship(box(f'cwft{x}{sd}', (w + 0.1, 0.06, 0.05), (x, sd * (CAB_HW + 0.01), CAB_TOP - 0.6 + h / 2 + 0.02), M_WOODP))
# the companion hood (a small house over the stair down into the cabin), open
COMP_X = CAB_X1 + 0.45
ship(box('comp_s', (0.9, 0.08, 1.0), (COMP_X, -0.5, deck_z(COMP_X) + 0.5), M_WOODP)); ship(box('comp_p', (0.9, 0.08, 1.0), (COMP_X, 0.5, deck_z(COMP_X) + 0.5), M_WOODP))
ship(box('comp_r', (1.0, 1.1, 0.07), (COMP_X - 0.05, 0.0, deck_z(COMP_X) + 1.03), M_WOODP, rot=(0, R(-8), 0)))
# ---- the wheel and the binnacle (knocked out of place, glass broken), the lazarette hatch beside them
WHEEL_X = -14.15
ship(box('wheelbox', (0.5, 0.9, 0.55), (WHEEL_X + 0.1, 0, deck_z(WHEEL_X) + 0.42), M_WOODP, bv=0.03))
ship(box('wheelpost', (0.15, 0.15, 1.15), (WHEEL_X + 0.35, 0, deck_z(WHEEL_X) + 0.7), M_WOODP))
WHEEL = empty('wheel', loc=(WHEEL_X + 0.45, 0.0, deck_z(WHEEL_X) + 1.25)); ship(WHEEL)
lathe('wheelhub', [(0.0, -0.08), (0.09, -0.08), (0.09, 0.08), (0.0, 0.08)], 16, M_BRASS, WHEEL).rotation_euler = (0, R(90), 0)
for sd_ in range(2): tube(f'wheelrim{sd_}', [Vector((0.0 + 0.03 * sd_, 0.52 * math.cos(a_), 0.52 * math.sin(a_))) for a_ in np.linspace(0, 2 * math.pi, 49)], 0.035, M_SPAR, WHEEL, seg=8, caps=False)
for k in range(8):
    a_ = 2 * math.pi * k / 8; tube(f'spoke{k}', [Vector((0.02, 0.08 * math.cos(a_), 0.08 * math.sin(a_))), Vector((0.02, 0.78 * math.cos(a_), 0.78 * math.sin(a_)))],
                                   lambda s: 0.03 - 0.012 * s + 0.01 * math.sin(s * 9) * (s > 0.75), M_SPAR, WHEEL, seg=8)
BIN = empty('binnacle', loc=(-13.25, 0.32, deck_z(-13.25) + 0.12)); ship(BIN); BIN.rotation_euler = (R(4), R(-9), R(23))     # shoved off its spot
lathe('binped', [(0.0, 0.0), (0.24, 0.0), (0.24, 0.06), (0.17, 0.1), (0.16, 0.9), (0.26, 0.95), (0.26, 1.0), (0.0, 1.0)], 8, M_WOODP, BIN)
lathe('binhood', [(0.0, 1.0), (0.25, 1.0), (0.25, 1.12), (0.23, 1.25), (0.17, 1.36), (0.08, 1.42), (0.0, 1.44)], 32, M_BRASS, BIN)
lathe('binbowl', [(0.0, 1.0), (0.18, 1.0), (0.19, 1.08), (0.0, 1.08)], 24, M_BRASS, BIN)
_bw = box('binwin', (0.04, 0.22, 0.16), (-0.235, 0.0, 1.17), mat('binholl', (0.01, 0.01, 0.01), 0.3), parent=BIN)   # the window, the glass gone (dark hole)
for k in range(4): box(f'binshard{k}', (0.01, 0.03 + 0.02 * (k % 2), 0.05), (-0.24, -0.08 + 0.05 * k, 1.1 + 0.05 * (k % 3)), M_GLASS, parent=BIN, rot=(R(10 * k), R(20), R(-15 * k)))
for k, sd in enumerate((-1, 1)):
    lathe(f'binball{k}', [(0.0, -0.09), (0.045, -0.078), (0.078, -0.045), (0.09, 0.0), (0.078, 0.045), (0.045, 0.078), (0.0, 0.09)], 16, mat(f'binballm{k}', (0.35, 0.05, 0.03) if sd < 0 else (0.05, 0.15, 0.05), 0.4, coat=0.5), BIN,
          loc=(0.0, sd * 0.38, 1.05))
    box(f'binarm{k}', (0.05, 0.16, 0.03), (0.0, sd * 0.26, 1.02), M_BRASS, parent=BIN)
_rsh = np.random.RandomState(4)
GLASS_SHARDS = []
for k in range(26):                                                    # broken glass on the deck by the binnacle
    p = Vector((-13.4 + _rsh.uniform(-0.6, 0.5), 0.15 + _rsh.uniform(-0.5, 0.6), 0))
    s_ = _rsh.uniform(0.012, 0.045); o = prim('plane', f'shard{k}', M_GLASS, loc=on_deck(p.x, p.y, 0.008), size=1.0, scale=(s_ * 1.6, s_, 1)); ship(o)
    o.rotation_euler = (R(_rsh.uniform(-8, 8)), R(_rsh.uniform(-8, 8)), R(_rsh.uniform(0, 180)))
ship(box('scuff', (0.6, 0.5, 0.004), on_deck(-13.2, -0.05, 0.003), mat('scuffm', (0.12, 0.11, 0.1), 0.7), rot=(0, 0, R(23))))   # the pale mark where it stood

# ---- the masts, yards, bowsprit
FMX, MMX = 7.8, -3.4
def spar(nm_, p0, p1, r0, r1, m=M_SPAR, seg=16):
    return ship(tube(nm_, [Vector(p0).lerp(Vector(p1), s) for s in np.linspace(0, 1, 6)], lambda s: lerp(r0, r1, s), m, seg=seg))
def mast(nm_, x, rake, segs):
    """segs: list of (z0, z1, r0, r1) above the deck; rake in degrees aft"""
    tz = math.tan(R(rake)); base = deck_z(x); out = []
    for k, (z0, z1, r0, r1) in enumerate(segs):
        out.append(spar(f'{nm_}{k}', (x - tz * z0, 0, base + z0), (x - tz * z1, 0, base + z1), r0, r1))
    return lambda z: Vector((x - tz * z, 0, base + z))
FM = mast('fore', FMX, 2.0, [(-0.2, 15.6, 0.3, 0.24), (13.6, 24.2, 0.17, 0.13), (23.4, 29.5, 0.1, 0.07)])
MM = mast('main', MMX, 3.0, [(-0.2, 17.0, 0.31, 0.24), (15.2, 27.5, 0.16, 0.1)])
for nm_, f_, zs in (('fore', FM, (15.2, 23.8)), ('main', MM, (16.6,))):
    for k, z in enumerate(zs):
        c = f_(z); ship(box(f'{nm_}top{k}', (1.1 if k == 0 else 0.6, 2.4 if k == 0 else 1.6, 0.12), (c.x, 0, c.z), M_DWOOD))   # tops and crosstrees
        ship(box(f'{nm_}cap{k}', (0.7, 0.4, 0.3), (c.x + 0.15, 0, c.z + 0.6), M_BLACKS))
    ship(lathe(f'{nm_}truck', [(0.0, 0.0), (0.12, 0.0), (0.12, 0.08), (0.0, 0.1)], 12, M_SPAR, None, loc=f_(29.6 if nm_ == 'fore' else 27.6)))
YARDS = {}
for nm_, z, ln, r_ in (('course', 14.0, 15.0, 0.17), ('ltop', 16.7, 13.4, 0.15), ('utop', 19.7, 11.6, 0.13), ('tgal', 23.0, 9.0, 0.1)):
    c = FM(z) + Vector((0.32, 0, 0)); YARDS[nm_] = (c, ln)
    spar(f'yard_{nm_}', c + Vector((0, -ln / 2, 0)), c + Vector((0, ln / 2, 0)), r_ * 0.55, r_ * 0.55, seg=12)
    spar(f'yardmid_{nm_}', c + Vector((0, -ln * 0.3, 0)), c + Vector((0, ln * 0.3, 0)), r_, r_, seg=12)
    for sd in (-1, 1): ship(tube(f'foot_{nm_}{sd}', [c + Vector((0.12, sd * 0.3, -0.75)), c + Vector((0.12, sd * ln * 0.47, -0.85))], 0.012, M_TAR, seg=5))   # footropes
BSP0 = Vector((SHIP_X1 - 1.4, 0, deck_z(SHIP_X1) + 0.5)); BSP_DIR = Vector((math.cos(R(14)), 0, math.sin(R(14))))
spar('bowsprit', BSP0, BSP0 + BSP_DIR * 10.0, 0.25, 0.17); spar('jibboom', BSP0 + BSP_DIR * 7.0, BSP0 + BSP_DIR * 15.5, 0.12, 0.08)
JIB_END = BSP0 + BSP_DIR * 15.2; BSP_END = BSP0 + BSP_DIR * 9.6
ship(tube('dolphin', [BSP_END + Vector((0, 0, -0.1)), BSP_END + Vector((-0.4, 0, -2.0)), Vector((SHIP_X1 - 0.3, 0, 0.4))], 0.025, M_TAR, seg=6))     # martingale
# the main boom and gaff, the mainsail furled on the boom
MB0 = MM(3.3) + Vector((-0.3, 0, 0)); MB1 = Vector((SHIP_X0 - 1.2, 0.0, deck_z(SHIP_X0) + 3.4))
spar('mainboom', MB0, MB1, 0.17, 0.13)
GF0 = MM(13.2) + Vector((-0.3, 0, 0)); GF1 = GF0 + Vector((-9.0, 0.0, 3.0)); spar('gaff', GF0, GF1, 0.12, 0.08)
_fr = np.random.RandomState(7)
ship(tube('mainfurl', [MB0.lerp(MB1, s) + Vector((0, 0, 0.27 + 0.03 * math.sin(s * 40))) for s in np.linspace(0.02, 0.95, 40)],
          lambda s: 0.24 * (1 - 0.45 * s) * (1 + 0.15 * math.sin(s * 47 + 1.0)), M_FURL, seg=14))
for k in range(9): ship(tube(f'gasket{k}', [MB0.lerp(MB1, 0.08 + 0.1 * k) + Vector((0, math.cos(a_) * 0.29 * (1 - 0.4 * (0.08 + 0.1 * k)), 0.27 + math.sin(a_) * 0.29)) for a_ in np.linspace(-0.5, math.pi + 0.5, 9)], 0.014, M_ROPE, seg=5))
# furled topgallant on its yard
c_, ln_ = YARDS['tgal']
ship(tube('tgfurl', [c_ + Vector((0.12, y, 0.14 + 0.02 * math.sin(y * 7))) for y in np.linspace(-ln_ * 0.44, ln_ * 0.44, 26)], lambda s: 0.13 * (1 - 0.6 * abs(2 * s - 1) ** 2), M_FURL, seg=12))
# remnants: strips of the lost foresail and upper topsail still hanging from their yards (they blow)
STRIPS = []
for nm_, n_, L_ in (('course', 5, (1.0, 3.6)), ('utop', 4, (0.8, 2.6))):
    c_, ln_ = YARDS[nm_]
    for k in range(n_):
        y0 = c_.y + _fr.uniform(-ln_ * 0.42, ln_ * 0.42); l_ = _fr.uniform(*L_); w_ = _fr.uniform(0.18, 0.55)
        STRIPS.append((c_ + Vector((0.14, y0, -0.05)), l_, w_, _fr.uniform(0, 6.28)))
def _grid(nm_, nu, nv, m, parent=None):
    vs = [(0.0, 0.0, 0.0)] * ((nu + 1) * (nv + 1)); fs = [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    o = mesh(nm_, vs, fs, m, parent); uv = o.data.uv_layers.new(name='UVMap')
    for p_ in o.data.polygons:
        for li in p_.loop_indices:
            vi = o.data.loops[li].vertex_index; uv.data[li].uv = ((vi // (nv + 1)) / nu, (vi % (nv + 1)) / nv)
    return ship(o)
STRIP_O = [_grid(f'strip{k}', 2, 10, M_SAILT) for k in range(len(STRIPS))]
# the lower fore-topsail: still bent to its yard, its clews loose: it hangs and flogs
LTS_O = _grid('ltopsail', 22, 12, M_SAILT)
# the jib and the fore-topmast staysail: set, full of wind
JIB_O = _grid('jib', 16, 16, M_SAIL); FTS_O = _grid('ftstay', 16, 16, M_SAIL)
JIB_TACK = JIB_END + Vector((-0.4, 0, 0.05)); JIB_HEAD = FM(26.5) + Vector((0.2, 0, 0)); JIB_CLEW = BSP0 + BSP_DIR * 3.5 + Vector((-1.5, 1.4, 1.8))
FTS_TACK = BSP_END + Vector((-0.3, 0, 0.05)); FTS_HEAD = FM(21.5) + Vector((0.2, 0, 0)); FTS_CLEW = BSP0 + Vector((-1.6, 1.6, 2.2))
# the main staysail lying in a heap on the forward house roof
def _heap():
    nu, nv = 26, 18; vs = []; fs = []; rs = np.random.RandomState(9)
    for i in range(nu + 1):
        for j in range(nv + 1):
            u_ = i / nu; v_ = j / nv; x = FH_X0 + 0.5 + 3.0 * u_; y = -1.3 + 2.7 * v_
            z = FH_Z0 + FH_H + 0.12 + 0.18 * (mnoise.noise(Vector((u_ * 4, v_ * 4, 0.3))) + 1) + 0.08 * mnoise.noise(Vector((u_ * 12, v_ * 12, 1.1)))
            if v_ > 0.92: z -= (v_ - 0.92) * 6.0                          # a fold spills over the edge
            vs.append((x, y, z))
    for i in range(nu):
        for j in range(nv): fs.append((i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j))
    o = mesh('stayheap', vs, fs, M_FURL); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.01; uv = o.data.uv_layers.new(name='UVMap')
    for p_ in o.data.polygons:
        for li in p_.loop_indices: vi = o.data.loops[li].vertex_index; uv.data[li].uv = ((vi // (nv + 1)) / nu, (vi % (nv + 1)) / nv)
    return ship(o)
_heap()

# ---- standing rigging: shrouds with ratlines, stays, backstays (tarred); running rigging: braces, halyards, some hanging loose
def chain_pt(x, sd): return Vector((x, sd * (hb(x) + 0.12), deck_z(x) + 0.35))
def shrouds(nm_, mast_f, z_top, xs, sd, rat_to=0.85):
    tops = []; feet = []
    for k, x in enumerate(xs):
        top = mast_f(z_top) + Vector((0, sd * 0.25, 0)); foot = chain_pt(x, sd)
        ship(tube(f'{nm_}{sd}_{k}', [foot, top], 0.022, M_TAR, seg=6)); tops.append(top); feet.append(foot)
        ship(lathe(f'{nm_}dy{sd}_{k}', [(0.0, -0.1), (0.09, -0.07), (0.1, 0.0), (0.09, 0.07), (0.0, 0.1)], 10, M_BLACKS, None, loc=foot + (top - foot).normalized() * 0.9))   # deadeyes
    h = (tops[0] - feet[0]).length; nr = int(h * rat_to / 0.4)
    pts_all = []
    for r_ in range(1, nr):
        s = r_ * 0.4 / h; pts = [f_.lerp(t_, s) for f_, t_ in zip(feet, tops)]
        ship(tube(f'{nm_}rat{sd}_{r_}', pts, 0.009, M_TAR, seg=4, caps=False))
for sd in (-1, 1):
    shrouds('fshr', FM, 15.0, [FMX - 0.9, FMX - 0.2, FMX + 0.5], sd)
    shrouds('mshr', MM, 16.4, [MMX - 1.2, MMX - 0.5, MMX + 0.2], sd)
    for k, (mf, z0, z1, x) in enumerate(((FM, 15.2, 23.8, FMX - 2.6), (MM, 16.6, 27.0, MMX - 2.8))):
        ship(tube(f'backstay{sd}{k}', [chain_pt(x, sd), mf(z1) + Vector((0, sd * 0.1, 0))], 0.02, M_TAR, seg=6))
        ship(tube(f'tmshr{sd}{k}', [mf(z0) + Vector((0, sd * 1.15, 0.05)), mf(z1 - 0.5) + Vector((0, sd * 0.1, 0))], 0.014, M_TAR, seg=5))
ship(tube('forestay', [FM(15.0) + Vector((0.2, 0, 0)), Vector((SHIP_X1 - 0.4, 0, deck_z(SHIP_X1) + 0.6))], 0.035, M_TAR, seg=8))
ship(tube('ftmstay', [FTS_HEAD, FTS_TACK], 0.024, M_TAR, seg=6)); ship(tube('jibstay', [JIB_HEAD, JIB_TACK], 0.022, M_TAR, seg=6))
ship(tube('mainstay', [MM(16.6) + Vector((0.2, 0, 0)), FM(1.5) + Vector((-0.25, 0, 0))], 0.03, M_TAR, seg=8))
ship(tube('maintmstay', [MM(27.0), FM(23.8)], 0.018, M_TAR, seg=5))
def sag(p0, p1, s, n=14):
    return [Vector(p0).lerp(Vector(p1), u_) + Vector((0, 0, -s * 4 * u_ * (1 - u_))) for u_ in np.linspace(0, 1, n)]
for nm_ in ('course', 'ltop', 'utop', 'tgal'):                          # braces from each yard arm aft to the main shrouds / rail
    c_, ln_ = YARDS[nm_]
    for sd in (-1, 1):
        ship(tube(f'brace_{nm_}{sd}', sag(c_ + Vector((0, sd * ln_ / 2, 0)), MM(9.0 if nm_ in ('course', 'ltop') else 14.0) + Vector((0, sd * 0.3, 0)), 0.6), 0.012, M_ROPE, seg=5))
        ship(tube(f'lift_{nm_}{sd}', [c_ + Vector((0, sd * ln_ / 2, 0)), FM(c_.z - deck_z(FMX) + 1.8) + Vector((0, sd * 0.2, 0))], 0.01, M_TAR, seg=4))
# loose ropes hanging over the sides into the sea (what Deveau saw: rigging hanging loosely over the sides) - each from the rail, out and down
HANG = []
for k, (x, sd, L_) in enumerate(((5.4, -1, 3.6), (-1.5, -1, 4.2), (-7.8, -1, 3.2), (9.0, 1, 3.8), (0.8, 1, 4.4), (-10.5, 1, 3.0), (-12.75, -1, 2.8))):
    top = Vector((x, sd * (hb(x) - 0.02), deck_z(x) + BUL + 0.12))
    HANG.append((top, sd, L_, k))
HANG_O = [ship(tube(f'hang{k}', [Vector((0, 0, -0.01 * i)) for i in range(18)], 0.018, M_ROPE, seg=6)) for k in range(len(HANG))]
for o in HANG_O: o['rope'] = 1
def hang_frame(t):
    for o, (top, sd, L_, k) in zip(HANG_O, HANG):
        pts = []
        for i in range(18):
            s = i / 17; out = sd * (0.18 * math.sin(math.pi * min(s * 3, 1)) + 0.12 * s)
            sw = 0.25 * s * s * math.sin(t * 0.9 + k * 1.7) + 0.08 * s * math.sin(t * 2.3 + k)
            pts.append(top + Vector((sw, out, -L_ * s * (0.2 if s < 0.12 else 1.0) - 0.15 * (s >= 0.12))))
        _retube(o, pts, 0.018, 6)
def _retube(o, pts, r, seg):
    """move an existing tube object's rings to new centre points (same counts)"""
    pts = [Vector(p) for p in pts]; n = len(pts); co = []
    T0 = (pts[1] - pts[0]).normalized(); up = Vector((0, 0, 1)) if abs(T0.z) < 0.9 else Vector((1, 0, 0)); Nn = T0.cross(up).normalized()
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
        for k in range(seg): co.extend(pts[i] + (Nn * math.cos(2 * math.pi * k / seg) + Bn * math.sin(2 * math.pi * k / seg)) * r)
    o.data.vertices.foreach_set('co', [c for c in co]); o.data.update()
# the rope trailing astern: made fast to the taffrail, over the stern and away along the sea behind her, its end frayed
TRAIL_TOP = Vector((SHIP_X0 + 0.15, -0.9, deck_z(SHIP_X0) + BUL + 0.1)); TRAIL_N = 60
TRAIL_O = ship(tube('trail', [Vector((-0.1 * i, 0, 0)) for i in range(TRAIL_N)], 0.02, M_ROPE, seg=6))
ship(box('taffcleat', (0.3, 0.07, 0.06), TRAIL_TOP + Vector((0.1, 0, -0.08)), M_DWOOD))
FRAY = [ship(tube(f'fray{k}', [Vector((0, 0, 0)), Vector((-0.1, 0, 0)), Vector((-0.2, 0, 0)), Vector((-0.3, 0, 0))], 0.006, M_ROPE, seg=4)) for k in range(5)]

# ---- deck gear: the windlass, the pumps (one taken apart), the sounding rod on the deck, buckets, a coil or two, belaying pins
ship(box('windlass', (0.5, 2.6, 0.5), (SHIP_X1 - 2.9, 0, deck_z(SHIP_X1 - 2.9) + 0.45), M_DWOOD, bv=0.05))
for sd in (-1, 1): ship(box(f'wlbitt{sd}', (0.3, 0.3, 1.1), (SHIP_X1 - 2.9, sd * 1.45, deck_z(SHIP_X1 - 2.9) + 0.55), M_DWOOD, bv=0.03))
PUMP_X = MMX - 1.0
for k, sd in enumerate((-1, 1)):
    p = on_deck(PUMP_X, sd * 0.62)
    if k == 0:                                                          # the good pump: a barrel, its spout and brake (handle)
        ship(lathe('pump0', [(0.0, 0.0), (0.16, 0.0), (0.15, 0.95), (0.18, 1.0), (0.0, 1.02)], 16, M_DWOOD, None, loc=p))
        ship(tube('pumpspout0', [p + Vector((0, sd * 0.1, 0.8)), p + Vector((0, sd * 0.42, 0.72))], 0.04, M_DWOOD, seg=8))
        ship(tube('pumpbrake0', [p + Vector((-0.6, 0, 1.25)), p + Vector((0.7, 0, 1.0))], 0.03, M_SPAR, seg=8))
        ship(box('pumpbrake0s', (0.08, 0.08, 0.35), p + Vector((0, 0, 1.12)), M_IRON))
    else:                                                               # the other: its top off, the spear (plunger rod) and box lying beside it
        ship(lathe('pump1', [(0.0, 0.0), (0.16, 0.0), (0.15, 0.62), (0.11, 0.62), (0.11, 0.1), (0.0, 0.1)], 16, M_DWOOD, None, loc=p))
        ship(tube('pumpspear', [on_deck(PUMP_X + 0.25, sd * 1.05, 0.05), on_deck(PUMP_X + 1.95, sd * 1.25, 0.05)], 0.025, M_RUST, seg=8))
        ship(lathe('pumpbox', [(0.0, 0.0), (0.12, 0.0), (0.12, 0.25), (0.0, 0.25)], 12, M_DWOOD, None, loc=on_deck(PUMP_X + 0.6, sd * 1.55, 0.13)))
        bpy.data.objects['pumpbox'].rotation_euler = (R(90), 0, R(25))
        ship(box('pumpcap', (0.36, 0.36, 0.07), on_deck(PUMP_X - 0.45, sd * 1.2, 0.035), M_DWOOD, rot=(0, 0, R(30))))
SOUND_P = on_deck(FORE_H[0] + 0.25, -1.45, 0.02)                    # the makeshift sounding rod, dropped on the deck by the open fore hatch, its line in a tangle
M_RODI = noisy(mat('rodiron', (0.22, 0.2, 0.18), 0.3, metal=0.8), 40.0, 0.4, 0.2)
ship(tube('soundrod', [SOUND_P + Vector((-0.42, -0.4, 0.04)), SOUND_P + Vector((0.42, 0.4, 0.04))], 0.026, M_RUST, seg=10))
ship(box('soundwet', (0.8, 0.04, 0.003), SOUND_P + Vector((0.25, 0.06, -0.012)), mat('wetmark', (0.06, 0.06, 0.06), 0.15), rot=(0, 0, R(14))))   # still wet up to 3.5 ft
_sl = []
for k in range(70):
    a_ = k / 70 * 2 * math.pi * 2.3; r_ = 0.16 + 0.05 * math.sin(k * 0.7)
    _sl.append(SOUND_P + Vector((-0.95 + r_ * math.cos(a_), 0.15 + r_ * math.sin(a_), 0.012 + 0.006 * (k % 5))))
_sl.append(SOUND_P + Vector((-0.6, -0.15, 0.01)))
ship(tube('soundline', _sl, 0.006, M_ROPE, seg=5))
for k, (x, y) in enumerate(((4.0, 1.4), (-5.6, -1.7), (11.5, -1.6))):     # coils of rope on deck
    pts = []
    for j in range(140):
        a_ = j / 140 * 2 * math.pi * 4; r_ = 0.17 + 0.012 * (j // 35)
        pts.append(on_deck(x + r_ * math.cos(a_), y + r_ * math.sin(a_), 0.02 + 0.016 * (j // 35)))
    ship(tube(f'coil{k}', pts, 0.016, M_ROPE, seg=6))
ship(box('pinrailF', (1.6, 0.12, 0.1), (FMX - 0.6, -(hb(FMX) - HULL_T - 0.08), deck_z(FMX) + 0.75), M_DWOOD))
for k in range(6): ship(tube(f'pin{k}', [Vector((FMX - 1.3 + 0.27 * k, -(hb(FMX) - HULL_T - 0.08), deck_z(FMX) + 0.62)), Vector((FMX - 1.3 + 0.27 * k, -(hb(FMX) - HULL_T - 0.08), deck_z(FMX) + 0.95))], 0.02, M_DWOOD, seg=6))
BUCKET = ship(P.place('ph:wooden_bucket_01', loc=on_deck(-5.2, 1.9), rot_deg=40, height=0.32)) if True else None
ship(P.place('ph:wooden_bucket_02', loc=on_deck(3.2, -1.3), rot_deg=10, height=0.3))

# ---- the name on her stern, white letters on the black transom: MARY CELESTE / NEW YORK
F_SERIF = bpy.data.fonts.load(asset('CrimsonPro-Italic.ttf')) if os.path.exists(os.path.join(HERE, 'assets', 'CrimsonPro-Italic.ttf')) else None
def stern_words(nm_, txt, size, z):
    cu = bpy.data.curves.new(nm_, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.006
    if F_SERIF: cu.font = F_SERIF
    o = bpy.data.objects.new(nm_, cu); S.collection.objects.link(o); o.data.materials.append(M_PAINTW)
    o.location = (SHIP_X0 - 0.012, 0.0, z); o.rotation_euler = (R(90), 0, R(-90)); return ship(o)
NAME_O = stern_words('name', 'MARY CELESTE', 0.5, deck_z(SHIP_X0) + 0.3)
PORT_O = stern_words('port', 'NEW YORK', 0.26, deck_z(SHIP_X0) - 0.2)
ship(tube('rudderpost', [Vector((SHIP_X0 - 0.15, 0, -3.0)), Vector((SHIP_X0 - 0.12, 0, deck_z(SHIP_X0) + 0.2))], 0.16, M_HULLP, seg=10))

# ---- sails that move: computed each frame in ship space (wind from the starboard quarter; she drifts with her head swinging)
_SG = {}
def _set_grid(o, P_):
    o.data.vertices.foreach_set('co', P_.reshape(-1)); o.data.update()
def sail_frame(t, gust=1.0):
    # the lower fore-topsail: head on its yard, clews loose: the cloth hangs, bellies forward and flogs (waves run down it)
    c_, ln_ = YARDS['ltop']; nu, nv = 22, 12; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
    for i in range(nu + 1):
        for j in range(nv + 1):
            u_ = i / nu; v_ = j / nv; yy = (u_ - 0.5) * ln_ * (1.0 + 0.05 * v_)
            drop = 2.9 * v_ * (1 - 0.25 * abs(2 * u_ - 1) ** 2)
            belly = (0.9 * math.sin(math.pi * u_) * v_ ** 1.2) * gust
            flog = (0.35 * v_ ** 1.5) * math.sin(t * 5.5 - v_ * 4.0 + u_ * 3.0) + 0.18 * v_ * math.sin(t * 9.1 + u_ * 7.0)
            Pm[i * (nv + 1) + j] = (c_.x + 0.15 + belly + flog, c_.y + yy, c_.z - 0.1 - drop + 0.25 * v_ * v_ * math.sin(t * 3.0 + u_ * 5))
    _set_grid(LTS_O, Pm)
    # headsails: triangles bellied out to port, trembling
    for o, tk, hd, cl, ph in ((JIB_O, JIB_TACK, JIB_HEAD, JIB_CLEW, 0.0), (FTS_O, FTS_TACK, FTS_HEAD, FTS_CLEW, 1.3)):
        nu, nv = 16, 16; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
        for i in range(nu + 1):
            for j in range(nv + 1):
                a_ = i / nu; b_ = j / nv * (1 - a_)                       # barycentric: a along luff (tack->head), b towards the clew
                p = tk.lerp(hd, a_) * (1 - b_ / max(1 - a_, 1e-6) * 0) ; p = tk * (1 - a_ - b_) + hd * a_ + cl * b_
                bl = 4 * b_ * (1 - a_ - b_) / max(1 - a_, 0.05) * 1.1 * gust
                tr = 0.06 * math.sin(t * 7.0 + a_ * 9 + ph) * b_
                Pm[i * (nv + 1) + j] = (p.x - 0.2 * bl, p.y + bl + tr, p.z)
        _set_grid(o, Pm)
    for o, (c_, l_, w_, ph) in zip(STRIP_O, STRIPS):                    # torn strips streaming
        nu, nv = 2, 10; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
        for i in range(nu + 1):
            for j in range(nv + 1):
                u_ = i / nu; v_ = j / nv; s = v_ * l_
                sw = 0.5 * v_ ** 1.4 * math.sin(t * 4.0 + ph - v_ * 3) + 0.4 * v_ * gust
                Pm[i * (nv + 1) + j] = (c_.x + sw, c_.y + (u_ - 0.5) * w_ * (1 - 0.6 * v_) + 0.2 * v_ * math.sin(t * 2.7 + ph), c_.z - s * 0.92)
        _set_grid(o, Pm)
def trail_frame(t):
    """the trailing rope: down the stern into the water and away astern, lying on the swell (ship space, so it follows her)"""
    pts = []
    for i in range(TRAIL_N):
        s = i / (TRAIL_N - 1)
        if s < 0.08: p = TRAIL_TOP.lerp(Vector((SHIP_X0 - 0.35, -0.95, 0.05)), s / 0.08) + Vector((0, 0, 0.3 * math.sin(math.pi * s / 0.08) * 0))
        else:
            d = (s - 0.08) / 0.92 * 26.0
            p = Vector((SHIP_X0 - 0.35 - d, -0.95 - 1.6 * math.sin(d * 0.12 + t * 0.15) - 0.05 * d, -0.06 + 0.12 * math.sin(d * 0.7 - t * 1.2)))
        pts.append(p)
    _retube(TRAIL_O, pts, 0.02, 6)
    end = pts[-1]; d_ = (pts[-1] - pts[-2]).normalized()
    for k, o in enumerate(FRAY):                                        # the frayed end: strands splaying
        a_ = 2 * math.pi * k / 5; sp_ = Vector((0, math.cos(a_), math.sin(a_) * 0.4)) * 0.03
        _retube(o, [end + d_ * 0.02 * j + sp_ * j * (1 + 0.3 * math.sin(t * 2 + k)) for j in range(4)], 0.006, 4)
for o in SHIP_OBJS:
    if o.parent is None: o.parent = SHIP
SHIP_PARTS = [SHIP] + list(SHIP.children_recursive)
def ship_set(t, amp=1.0, heading=0.0, pos=(0.0, 0.0)):
    """she drifts: heaves on the swell, rolls and pitches, and her head swings slowly back and forth (nobody at the wheel)"""
    SHIP.location = Vector((pos[0], pos[1], 0.18 * amp * math.sin(t * 0.8) + 0.07 * math.sin(t * 1.9 + 1.0)))
    SHIP.rotation_euler = (R(3.2) * amp * math.sin(t * 0.62 + 0.4) + R(0.8) * math.sin(t * 1.7),
                           R(1.3) * amp * math.sin(t * 0.8 + 2.0), heading + R(7.0) * math.sin(t * 0.11 + 0.5) + R(1.5) * math.sin(t * 0.31))
    WHEEL.rotation_euler.x = R(35) * math.sin(t * 0.37 + 1.0)            # the unmanned wheel turning on its own
    sail_frame(t); hang_frame(t); trail_frame(t)
def sp(x, y, z):
    """ship space -> world"""
    return SHIP.matrix_world @ Vector((x, y, z))
print('ship parts', len(SHIP_PARTS))
# ================================================================ below deck: the hold under the open fore hatch (barrels of alcohol standing in 3.5 ft of water),
# the galley (neat, stowed, stores for six months; water a foot deep on its floor, per the court testimony), and the aft cabin.
def proto(pid, height=None, scale=1.0):
    """import a prop once, hidden, to copy from"""
    r = P.place(pid, loc=(0, 0, -500), height=height, scale=scale); r.hide_render = True
    for o in r.children_recursive: o.hide_render = True
    return r
def inst(pr, nm_, loc, rot=(0, 0, 0), s=1.0, parent=None):
    """a linked copy of a prop (shares the mesh data)"""
    r = empty(nm_); r.location = loc; r.rotation_euler = rot; sc = pr.scale[0] * s; r.scale = (sc, sc, sc)
    def cp(src, par):
        for c in src.children:
            o = c.copy(); S.collection.objects.link(o); o.parent = par; o.matrix_parent_inverse = c.matrix_parent_inverse.copy(); o.hide_render = False; cp(c, o)
    cp(pr, r)
    if parent: r.parent = parent
    return r
INSIDE_HOLD = []; INSIDE_GAL = []; INSIDE_CAB = []
def ih(o): INSIDE_HOLD.append(o); return ship(o)
def ig(o): INSIDE_GAL.append(o); return ship(o)
def ic(o): INSIDE_CAB.append(o); return ship(o)

# ---- the hold: barrels lying on their sides in tiers (bilge and cantline), the ceiling (inner planking), the water
PR_BARREL = proto('ph:wine_barrel_01', height=0.82)
HOLD_FL = -2.55; HOLD_WL = HOLD_FL + 1.07                                # 3.5 ft of water over the hold floor
_rb = np.random.RandomState(21)
for tier in range(3):
    for i, x in enumerate(np.arange(7.4, 13.2, 0.84)):
        for j, y in enumerate(np.arange(-2.4 + 0.34 * (tier % 2), 2.5, 0.68)):
            if abs(y) > hb(x) - 0.55 - tier * 0.05: continue
            if tier == 2 and abs(x - FORE_H[0] - 0.3) < 0.45 and abs(y - 0.3) < 0.45: continue     # a gap under the hatch: we look down into the dark water between them
            z = HOLD_FL + 0.31 + tier * 0.56
            o = inst(PR_BARREL, f'bar{tier}_{i}_{j}', Vector((x + _rb.uniform(-0.05, 0.05), y, z)), (R(90) + R(_rb.uniform(-4, 4)), 0, R(90) + R(_rb.uniform(-6, 6))))
            ih(o)
ih(box('holdfloor', (8.0, 6.0, 0.08), (10.0, 0, HOLD_FL - 0.04), M_INNER))
M_BILGE = mat('bilge', (0.012, 0.014, 0.01), 0.05, ior=1.33)
_bnt = M_BILGE.node_tree; _bbm = _bnt.nodes.new('ShaderNodeBump'); _bbm.inputs['Strength'].default_value = 0.25
_bnt.links.new(tnoise(_bnt, coord(_bnt, 'Object'), 2.2, 4.0, 0.0), _bbm.inputs['Height']); _bnt.links.new(_bbm.outputs['Normal'], bsdf(M_BILGE).inputs['Normal'])
def _water_grid(nm_, x0, x1, y0, y1, nu, nv, m):
    vs = [(lerp(x0, x1, i / nu), lerp(y0, y1, j / nv), 0.0) for i in range(nu + 1) for j in range(nv + 1)]
    fs = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
    return mesh(nm_, vs, fs, m)
HOLDW = ih(_water_grid('holdwater', 6.8, 13.6, -3.2, 3.2, 40, 36, M_BILGE))
_HW0 = np.array([v.co[:] for v in HOLDW.data.vertices])
def slosh(o, base, z0, t, roll, amp=0.05, k1=1.3, k2=1.7):
    """water that stays level while the ship rolls round it (it tilts against the roll), with a slow slosh"""
    P_ = base.copy(); y = P_[:, 1]; x = P_[:, 0]
    P_[:, 2] = z0 - math.tan(roll) * y * 0.85 + amp * np.sin(x * k1 + t * 1.6) * np.cos(y * k2 - t * 1.1) + 0.6 * amp * np.sin(y * 3.1 + t * 2.2)
    o.data.vertices.foreach_set('co', P_.reshape(-1)); o.data.update()
HOLD_LT = light_at('holdlt', 'AREA', Vector((FORE_H[0], 0, deck_z(FORE_H[0]) + 0.3)), Vector((FORE_H[0], 0, HOLD_FL)), 160.0, (0.8, 0.85, 0.9), 1.5); ih(HOLD_LT)

# ---- the galley: forward part of the forward house. Stove against the forward wall, its pipe up through the roof; shelves of stowed pots and plates;
# the stores: casks, crates, sacks; a lantern; water sloshing a foot deep over the floor
GX0, GX1 = 4.08, FH_X1 - FH_T                                          # galley interior x
STOVE_C = Vector((5.72, 0.6, FH_FLOOR))
M_CAST = noisy(mat('castiron', (0.03, 0.03, 0.032), 0.6, metal=0.7), 40.0, 0.35, 0.2); haze(M_CAST)
ig(box('stove', (0.75, 0.95, 0.72), STOVE_C + Vector((0, 0, 0.36)), M_CAST, bv=0.02))
ig(box('stovetop', (0.8, 1.0, 0.04), STOVE_C + Vector((0, 0, 0.74)), M_CAST))
for k in range(2): ig(lathe(f'stovering{k}', [(0.0, 0.0), (0.13, 0.0), (0.13, 0.015), (0.0, 0.015)], 20, M_CAST, None, loc=STOVE_C + Vector((-0.05, -0.2 + 0.4 * k, 0.76))))
ig(box('stoverail', (0.03, 1.0, 0.03), STOVE_C + Vector((-0.42, 0, 0.82)), M_BRASS))
ig(box('stovedoor', (0.02, 0.4, 0.3), STOVE_C + Vector((-0.38, -0.2, 0.32)), M_CAST))
ig(tube('stovepipein', [Vector((5.6, 0.6, STOVE_C.z + 0.74)), Vector((5.6, 0.6, FH_Z0 + FH_H))], 0.07, M_CAST, seg=12))
PR_POT = proto('ph:brass_pot_01', height=0.22); PR_PLATE = proto('ph:carved_wooden_plate', height=0.03); PR_TEA = proto('ph:tea_set_01', height=0.16)
PR_CRATE = proto('ph:wooden_crate_01', height=0.5); PR_LANT = proto('ph:wooden_lantern_01', height=0.32); PR_BUCK = proto('ph:wooden_bucket_02', height=0.3)
SHELF_Y = FH_HW - FH_T - 0.17
for k, z in enumerate((1.05, 1.45)):                                    # shelves on the port wall, each with a fiddle rail (stowed for sea)
    ig(box(f'gshelf{k}', (1.9, 0.32, 0.03), (5.15, SHELF_Y, FH_FLOOR + z), M_DWOOD))
    ig(box(f'gfiddle{k}', (1.9, 0.02, 0.06), (5.15, SHELF_Y - 0.15, FH_FLOOR + z + 0.04), M_DWOOD))
for k in range(5): ig(inst(PR_PLATE, f'gplate{k}', Vector((4.45 + k * 0.05, SHELF_Y + 0.08, FH_FLOOR + 1.07)), (R(80), 0, R(90))))     # plates stood in a rack
ig(inst(PR_TEA, 'gtea', Vector((5.3, SHELF_Y, FH_FLOOR + 1.065)), (0, 0, R(20))))
for k in range(3): ig(inst(PR_POT, f'gpot{k}', Vector((4.5 + 0.42 * k, SHELF_Y, FH_FLOOR + 1.465)), (0, 0, R(30 * k))))
for k in range(4): ig(tube(f'ghook{k}', [Vector((4.4 + 0.35 * k, SHELF_Y + 0.12, FH_FLOOR + 1.85)), Vector((4.4 + 0.35 * k, SHELF_Y + 0.05, FH_FLOOR + 1.78))], 0.008, M_IRON, seg=5))
for k, (x, y, rz, zz) in enumerate(((4.4, 1.25, 90, 0.0), (4.95, 1.25, 86, 0.0))):
    ig(inst(PR_CRATE, f'gcrate{k}', Vector((x, y, FH_FLOOR + zz)), (0, 0, R(rz)), 0.8))
ig(inst(PR_BARREL, 'gcask', Vector((5.0, -1.25, FH_FLOOR + 0.3)), (R(90), 0, 0), 0.85))
ig(inst(PR_BARREL, 'gcask2', Vector((5.65, -1.3, FH_FLOOR)), (0, 0, R(15)), 0.85))
M_SACK = pbr('ph:hessian_230', 2.0, 'sack', tint=(0.3, 0.27, 0.22), bump=1.0, boxp=True, sat=0.6)
for k, (x, y, rz) in enumerate(((4.35, 0.5, 10), (4.42, 0.02, -15))):                 # flour and bread sacks, slumped against the partition
    sk = ig(box(f'gsack{k}', (0.34, 0.42, 0.55), (x, y, FH_FLOOR + 0.27), M_SACK, rot=(R(6), R(-8), R(rz)))); subsurf(sk, 1)
    sk.data.vertices[0].co.z -= 0.05; sk.modifiers.new('tw', 'SIMPLE_DEFORM').deform_method = 'TAPER'; sk.modifiers['tw'].factor = -0.35
GLANT = ig(inst(PR_LANT, 'glant', Vector((5.0, 0.0, FH_FLOOR + 1.45))))
M_GWAT = mat('galleywater', (0.02, 0.022, 0.02), 0.04, ior=1.33); haze(M_GWAT)
_gnt = M_GWAT.node_tree; _gbm = _gnt.nodes.new('ShaderNodeBump'); _gbm.inputs['Strength'].default_value = 0.2
_gnt.links.new(tnoise(_gnt, coord(_gnt, 'Object'), 4.0, 4.0, 0.0), _gbm.inputs['Height']); _gnt.links.new(_gbm.outputs['Normal'], bsdf(M_GWAT).inputs['Normal'])
GALW = ig(_water_grid('galwater', GX0 + 0.02, GX1 - 0.02, -FH_HW + FH_T + 0.02, FH_HW - FH_T - 0.02, 18, 16, M_GWAT))
_GW0 = np.array([v.co[:] for v in GALW.data.vertices])
GAL_FILL = light_at('galfill', 'AREA', Vector((4.6, -1.2, FH_FLOOR + 1.8)), Vector((5.6, 0.8, FH_FLOOR + 0.6)), 45.0, (0.75, 0.8, 0.9), 1.0); ig(GAL_FILL)
GAL_WIN = light_at('galwin', 'AREA', Vector((5.7, -1.95, FH_FLOOR + 1.35)), Vector((5.6, 1.0, FH_FLOOR + 0.8)), 30.0, (0.78, 0.84, 0.92), 0.5); ig(GAL_WIN)

# ---- the aft cabin: the captain's bunk aft to port, his daughter's things, the melodeon, the sword under the bunk; the table under the skylight with
# the log slate and the log book; the chart desk with the empty instrument cases; a lamp swinging from the beam
M_PANEL = pbr('ph:dark_wood', 1.8, 'panel', tint=(0.7, 0.62, 0.55), bump=0.6, boxp=True, sat=0.55)
M_CFLOOR = pbr('ph:old_wood_floor', 0.8, 'cabfloor', tint=(0.55, 0.5, 0.45), bump=0.8)
M_BLANK = pbr('ph:wool_boucle', 3.0, 'blanket', tint=(0.35, 0.32, 0.3), bump=0.8)
M_SHEET = noisy(mat('sheet', (0.55, 0.53, 0.48), 0.85, sheen=0.4), 30.0, 0.15, 0.05)
M_GING = pbr('ph:gingham_check', 5.0, 'gingham', tint=(0.9, 0.85, 0.85), bump=0.4, coord_='Generated')
ic(box('cabfloor', (CAB_X1 - CAB_X0 - 0.1, 2 * CAB_HW - 0.1, 0.06), ((CAB_X0 + CAB_X1) / 2, 0, CAB_FL + 0.03), M_CFLOOR))
for sd in (-1, 1):                                                       # panelling over the inside of the trunk walls
    ic(box(f'cabwainsc{sd}', (CAB_X1 - CAB_X0 - 0.2, 0.02, 1.0), ((CAB_X0 + CAB_X1) / 2, sd * (CAB_HW - CAB_T - 0.01), CAB_FL + 0.5), M_PANEL))
for k in range(5): ic(box(f'cabbeam{k}', (0.12, 2 * CAB_HW, 0.14), (CAB_X0 + 0.6 + k * 1.3, 0, CAB_TOP - 0.07), M_PANEL))
# the bunk: a boxed double berth along the port side aft, a lee board, a hollow in the blanket and pillow where a small child lay
BK_X0, BK_X1 = CAB_X0 + 0.15, CAB_X0 + 2.15; BK_Y0, BK_Y1 = CAB_HW - CAB_T - 1.25, CAB_HW - CAB_T - 0.02; BK_Z = CAB_FL + 0.62
ic(box('bunkbase', (BK_X1 - BK_X0, BK_Y1 - BK_Y0, 0.05), ((BK_X0 + BK_X1) / 2, (BK_Y0 + BK_Y1) / 2, BK_Z), M_PANEL))
ic(box('bunkfront', (BK_X1 - BK_X0, 0.05, 0.42), ((BK_X0 + BK_X1) / 2, BK_Y0 + 0.025, BK_Z + 0.08), M_PANEL, bv=0.01))     # lee board
ic(box('bunkend', (0.05, BK_Y1 - BK_Y0, 0.9), (BK_X1 + 0.02, (BK_Y0 + BK_Y1) / 2, BK_Z + 0.3), M_PANEL))
def _bedding(nm_, z0, thick, m, dent):
    nu, nv = 30, 18; vs = []; fs = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            u_ = i / nu; v_ = j / nv; x = lerp(BK_X0 + 0.05, BK_X1 - 0.05, u_); y = lerp(BK_Y0 + 0.08, BK_Y1 - 0.03, v_)
            z = z0 + thick * (1 - (2 * v_ - 1) ** 6) * (1 - (2 * u_ - 1) ** 8) + 0.025 * mnoise.noise(Vector((u_ * 6, v_ * 5, 0.7)))
            dx, dy, dl = dent; d_ = ((x - dx) / 0.32) ** 2 + ((y - dy) / 0.17) ** 2
            z -= 0.06 * math.exp(-d_ * 2.0)
            vs.append((x, y, z))
    for i in range(nu):
        for j in range(nv): fs.append((i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1))
    o = mesh(nm_, vs, fs, m); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.015; return ic(o)
DENT = (BK_X0 + 0.75, (BK_Y0 + BK_Y1) / 2 + 0.05, 0)                    # a hollow the size of a small child, near the pillow
_bedding('mattress', BK_Z + 0.03, 0.14, M_SHEET, (0, 0, 0))
_bedding('blanket', BK_Z + 0.16, 0.06, M_BLANK, DENT)
PILLOW = ic(prim('uv_sphere', 'pillow', M_SHEET, loc=(BK_X0 + 0.32, (BK_Y0 + BK_Y1) / 2 + 0.1, BK_Z + 0.27), segments=24, ring_count=12, radius=1.0))
PILLOW.scale = (0.2, 0.33, 0.07); subsurf(PILLOW, 1)
ic(prim('uv_sphere', 'pillowdent', M_SHEET, loc=(BK_X0 + 0.32, (BK_Y0 + BK_Y1) / 2 + 0.05, BK_Z + 0.33), segments=16, ring_count=8, radius=1.0)).scale = (0.08, 0.1, 0.02)
# the child's things: a little gingham dress over the bunk board, a rag doll, wooden blocks, a small toy boat
def dress_mesh():
    nu, nv = 16, 14; vs = []; fs = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            a_ = 2 * math.pi * i / nu; v_ = j / nv; w_ = lerp(0.11, 0.26, v_ ** 0.8); d_ = lerp(0.06, 0.08, v_)
            vs.append((w_ * math.cos(a_), d_ * math.sin(a_) * (0.35 + 0.65 * v_), -0.5 * v_))
    for i in range(nu):
        for j in range(nv): fs.append((i * (nv + 1) + j, i * (nv + 1) + j + 1, ((i + 1) % (nu + 1)) * (nv + 1) + j + 1, ((i + 1) % (nu + 1)) * (nv + 1) + j))
    o = mesh('dress', vs, fs, M_GING); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.006; uvo = o.data.uv_layers.new(name='UVMap'); return o
DRESS = ic(dress_mesh()); DRESS.location = (BK_X1 - 0.45, BK_Y0 + 0.02, BK_Z + 0.55); DRESS.rotation_euler = (R(-8), 0, R(90))     # hung over the lee board
for sd in (-1, 1): ic(tube(f'dsleeve{sd}', [Vector((BK_X1 - 0.45 + sd * 0.1, BK_Y0 + 0.02, BK_Z + 0.55)), Vector((BK_X1 - 0.45 + sd * 0.2, BK_Y0 - 0.01, BK_Z + 0.4))], 0.04, M_GING, seg=8))
M_RAG = noisy(mat('rag', (0.55, 0.45, 0.38), 0.9, sheen=0.5), 50.0, 0.2, 0.05); M_RAGD = mat('ragdress', (0.22, 0.08, 0.07), 0.85, sheen=0.4)
DOLL = empty('doll', loc=(BK_X0 + 1.3, (BK_Y0 + BK_Y1) / 2 - 0.1, BK_Z + 0.25)); ic(DOLL); DOLL.rotation_euler = (R(-80), R(10), R(-30))   # lying on the blanket
prim('uv_sphere', 'dollhead', M_RAG, DOLL, loc=(0, 0, 0.2), segments=16, ring_count=10, radius=0.055)
lathe('dollbody', [(0.0, 0.0), (0.07, 0.02), (0.06, 0.12), (0.035, 0.16), (0.0, 0.17)], 12, M_RAGD, DOLL)
for sd in (-1, 1):
    tube(f'dollarm{sd}', [(sd * 0.03, 0, 0.13), (sd * 0.09, 0.01, 0.06)], 0.014, M_RAG, DOLL, seg=6); tube(f'dollleg{sd}', [(sd * 0.025, 0, 0.02), (sd * 0.035, 0.01, -0.09)], 0.016, M_RAG, DOLL, seg=6)
for k in range(2): prim('uv_sphere', f'dolleye{k}', mat(f'dolleyem{k}', (0.01, 0.01, 0.01), 0.3), DOLL, loc=(-0.02 + 0.04 * k, -0.05, 0.21), segments=8, ring_count=6, radius=0.007)
M_BLOCK = [noisy(mat(f'block{k}', c, 0.6), 30.0, 0.2, 0.05) for k, c in enumerate(((0.35, 0.08, 0.05), (0.1, 0.18, 0.35), (0.5, 0.4, 0.1), (0.4, 0.33, 0.24)))]
_rbk = np.random.RandomState(5)
for k in range(6):
    p = Vector((-10.2 + _rbk.uniform(-0.4, 0.5), 0.9 + _rbk.uniform(-0.4, 0.3), CAB_FL + 0.06 + 0.025))
    ic(box(f'tblock{k}', (0.05, 0.05, 0.05), p + Vector((0, 0, 0.05 * (k == 5))), M_BLOCK[k % 4], bv=0.004, rot=(0, 0, R(_rbk.uniform(0, 90)))))
TOYB = empty('toyboat', loc=(-10.55, 1.25, CAB_FL + 0.06)); ic(TOYB); TOYB.rotation_euler = (R(4), R(12), R(-35))
mesh('toyhull', [(-0.14, 0, 0.0), (0.16, 0, 0.0), (-0.14, 0.05, 0.06), (0.16, 0.0, 0.07), (-0.14, -0.05, 0.06)], [(0, 1, 3, 2), (0, 4, 3, 1), (0, 2, 4), (2, 3, 4)], M_BLOCK[3], TOYB, smooth_=False)
tube('toymast', [(0.0, 0.0, 0.05), (0.0, 0.0, 0.25)], 0.006, M_DWOOD, TOYB, seg=5)
# the melodeon (a small reed organ) against the starboard side: case, lid open on the keys, pedals
MEL = empty('melodeon', loc=(CAB_X0 + CAB_T + 0.3, -0.35, CAB_FL + 0.06)); ic(MEL); MEL.rotation_euler = (0, 0, R(90))   # against the aft bulkhead, beside the bunk
M_ROSE = pbr('ph:dark_wood', 2.5, 'rosewood', tint=(0.5, 0.36, 0.28), bump=0.4, boxp=True, sat=0.6); bsdf(M_ROSE).inputs['Coat Weight'].default_value = 0.5
box('melcase', (1.05, 0.45, 0.32), (0, 0, 0.72), M_ROSE, parent=MEL, bv=0.02)
for sd in (-1, 1): box(f'melleg{sd}', (0.06, 0.4, 0.58), (sd * 0.46, 0.0, 0.29), M_ROSE, parent=MEL)
box('melpedals', (0.6, 0.22, 0.05), (0, -0.12, 0.08), M_ROSE, parent=MEL, rot=(R(-20), 0, 0))
box('mellid', (1.02, 0.3, 0.02), (0, 0.12, 0.98), M_ROSE, parent=MEL, rot=(R(-60), 0, 0))
M_IVORY = mat('ivory', (0.62, 0.58, 0.48), 0.35); M_EBONY = mat('ebony', (0.02, 0.02, 0.02), 0.3)
for k in range(29): box(f'melkey{k}', (0.03, 0.14, 0.02), (-0.43 + k * 0.031, -0.13, 0.885), M_IVORY, parent=MEL)
for k in range(29):
    if k % 7 in (0, 1, 3, 4, 5): box(f'melblk{k}', (0.017, 0.085, 0.02), (-0.43 + k * 0.031 + 0.0155, -0.11, 0.9), M_EBONY, parent=MEL)
for k in range(4): lathe(f'melstop{k}', [(0.0, 0.0), (0.012, 0.0), (0.012, 0.03), (0.0, 0.035)], 10, M_IVORY, MEL, loc=(-0.3 + 0.2 * k, 0.05, 0.92)).rotation_euler = (R(-90), 0, 0)
# the sword: sheathed, on the floor under the bunk (Deveau's 'sword under the bed')
PR_SWORD = proto('ph:wooden_handle_saber', height=None)
SWORD_BED = ic(inst(PR_SWORD, 'swordbed', Vector(((BK_X0 + BK_X1) / 2 + 0.25, BK_Y0 + 0.05, CAB_FL + 0.075)), (R(90), 0, R(-14))))   # half out from under the bunk
ic(box('underbunk', (BK_X1 - BK_X0, BK_Y1 - BK_Y0 - 0.1, 0.02), ((BK_X0 + BK_X1) / 2, (BK_Y0 + BK_Y1) / 2 + 0.05, CAB_FL + 0.065), M_CFLOOR))
# the table under the skylight (fixed to the deck), the log slate and the log book on it; chairs; the chart desk with the empty cases
TBL = Vector((SKY_X, 0.0, CAB_FL + 0.76))
ic(box('ctable', (1.8, 0.95, 0.05), TBL, M_PANEL, bv=0.01))
for k in range(2): ic(box(f'ctablefid{k}', (1.8, 0.02, 0.04), TBL + Vector((0, -0.47 + 0.94 * k, 0.04)), M_PANEL))
ic(box('ctableleg', (0.14, 0.14, 0.72), TBL + Vector((0, 0, -0.37)), M_PANEL))
PR_CHAIR = proto('ph:painted_wooden_chair_01', height=0.9)
ic(inst(PR_CHAIR, 'cchair0', Vector((SKY_X - 0.4, 0.85, CAB_FL + 0.06)), (0, 0, R(185))))
ic(inst(PR_CHAIR, 'cchair1', Vector((SKY_X + 0.6, 0.95, CAB_FL + 0.06)), (R(0), 0, R(200))))
CHAIR_TIP = ic(inst(PR_CHAIR, 'cchair2', Vector((SKY_X + 1.3, -0.3, CAB_FL + 0.06 + 0.22)), (R(82), 0, R(70))))   # one chair knocked over
F_CHALK = bpy.data.fonts.load(asset('NothingYouCouldDo-Regular.ttf')); F_INK = bpy.data.fonts.load(asset('CrimsonPro-Italic.ttf'))
M_SLATE = noisy(mat('slate', (0.035, 0.04, 0.045), 0.7), 18.0, 0.25, 0.15); M_CHALK = mat('chalk', (0.75, 0.75, 0.72), 0.9)
M_PAGE = noisy(mat('page', (0.42, 0.38, 0.3), 0.75), 30.0, 0.12, 0.05); M_INK = mat('ink', (0.03, 0.025, 0.04), 0.4)
def words(nm_, txt, font, size, loc, rot, m_, parent=None, sp=1.0, align='LEFT'):
    cu = bpy.data.curves.new(nm_, 'FONT'); cu.body = txt; cu.font = font; cu.size = size; cu.space_line = sp; cu.align_x = align
    o = bpy.data.objects.new(nm_, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m_)
    if parent: o.parent = parent
    return o
SLATE = empty('slate', loc=TBL + Vector((-0.3, -0.08, 0.035))); ic(SLATE); SLATE.rotation_euler = (0, 0, R(-8))
box('slateboard', (0.42, 0.3, 0.008), (0, 0, 0), M_SLATE, parent=SLATE)
for nm_, sz, lc in (('sfT', (0.46, 0.025, 0.016), (0, 0.162, 0)), ('sfB', (0.46, 0.025, 0.016), (0, -0.162, 0)), ('sfL', (0.025, 0.3, 0.016), (-0.218, 0, 0)), ('sfR', (0.025, 0.3, 0.016), (0.218, 0, 0))):
    box(nm_, sz, lc, M_PANEL, parent=SLATE)
words('slatetxt', 'Nov. 25th    8 A.M.\nEastern point of\nSt. Mary\'s bore\n6 miles S.S.W.', F_CHALK, 0.034, (-0.185, 0.1, 0.0055), (0, 0, 0), M_CHALK, SLATE, sp=1.08)
ic(box('chalkpc', (0.04, 0.008, 0.008), TBL + Vector((-0.02, -0.2, 0.03)), M_CHALK, rot=(0, 0, R(40))))
LOGB = empty('logbook', loc=TBL + Vector((0.4, 0.12, 0.03))); ic(LOGB); LOGB.rotation_euler = (0, 0, R(12))
box('logcov', (0.44, 0.3, 0.008), (0, 0, 0.0), noisy(mat('logcover', (0.12, 0.05, 0.035), 0.55), 25.0, 0.2, 0.1), parent=LOGB)
box('logpages', (0.42, 0.28, 0.02), (0, 0, 0.012), M_PAGE, parent=LOGB)
for k in range(10):
    box(f'logline{k}', (0.16 - 0.04 * (k % 3), 0.0015, 0.0005), (-0.1 + 0.2 * (k >= 5), 0.1 - 0.022 * (k % 5), 0.0225), M_INK, parent=LOGB)
# the chart desk on the starboard side: two cases lying open and empty (the sextant's, the chronometer's), empty pigeonholes
DESK = Vector((-7.6, -(CAB_HW - CAB_T - 0.32), CAB_FL + 0.78))
ic(box('desk', (1.4, 0.6, 0.05), DESK, M_PANEL, bv=0.01)); ic(box('deskbody', (1.4, 0.55, 0.72), DESK + Vector((0, 0.02, -0.38)), M_PANEL))
for i in range(4):
    for j in range(2): ic(box(f'pigeon{i}{j}', (0.32, 0.3, 0.02), DESK + Vector((-0.5 + 0.33 * i, -0.18, 0.25 + 0.22 * j)), M_PANEL))
ic(box('pigeonback', (1.4, 0.02, 0.5), DESK + Vector((0, -0.32, 0.27)), M_PANEL))
M_VELV = noisy(mat('velvet', (0.24, 0.025, 0.04), 0.8, sheen=0.9), 80.0, 0.2, 0.05)
def open_case(nm_, c, size, lid_ang, hollow):
    root = empty(nm_, loc=c); ic(root); root.rotation_euler = (0, 0, R(168))   # hinges towards the wall, open towards you
    w, d, h = size
    for k, (sz, lc) in enumerate((((w, 0.015, h), (0, d / 2, h / 2)), ((w, 0.015, h), (0, -d / 2, h / 2)), ((0.015, d, h), (w / 2, 0, h / 2)), ((0.015, d, h), (-w / 2, 0, h / 2)))):
        box(f'{nm_}w{k}', sz, lc, M_ROSE, parent=root)
    box(f'{nm_}b', (w, d, 0.012), (0, 0, 0.006), M_ROSE, parent=root)
    box(f'{nm_}in', (w - 0.03, d - 0.03, 0.01), (0, 0, h * 0.45), M_VELV, parent=root)
    hollow(root)
    lid = empty(f'{nm_}lidp', root, loc=(0, d / 2, h)); lid.rotation_euler = (R(lid_ang), 0, 0)
    box(f'{nm_}lid', (w, d, 0.02), (0, -d / 2, 0.0), M_ROSE, parent=lid); box(f'{nm_}lidin', (w - 0.03, d - 0.03, 0.005), (0, -d / 2, -0.012), M_VELV, parent=lid)
    for sd in (-1, 1): box(f'{nm_}hinge{sd}', (0.03, 0.01, 0.015), (sd * w * 0.3, d / 2, h), M_BRASS, parent=root)
    return root
def _sext_hollow(r):
    tube(r.name + 'h1', [(-0.12, -0.1, 0.06), (0.0, 0.09, 0.06), (0.12, -0.1, 0.06), (-0.12, -0.1, 0.06)], 0.012, mat(r.name + 'dk', (0.05, 0.01, 0.015), 0.9), r, seg=6)
def _chron_hollow(r):
    tube(r.name + 'h1', [Vector((0.07 * math.cos(a_), 0.07 * math.sin(a_), 0.07)) for a_ in np.linspace(0, 2 * math.pi, 25)], 0.008, M_BRASS, r, seg=6, caps=False)   # the empty gimbal ring
    prim('cylinder', r.name + 'h2', mat(r.name + 'dk2', (0.04, 0.01, 0.012), 0.9), r, loc=(0, 0, 0.064), vertices=24, radius=0.065, depth=0.004)
SEXT_CASE = open_case('sextcase', DESK + Vector((-0.25, 0.08, 0.025)), (0.38, 0.34, 0.13), -115, _sext_hollow)
CHRON_CASE = open_case('chroncase', DESK + Vector((0.35, 0.06, 0.025)), (0.24, 0.24, 0.16), -115, _chron_hollow)
# the sword drawn, laid on the table for the court's eyes (shot 8 only): the blade with dark stains (the court later found them not to be blood)
SWORD_TBL = ic(inst(PR_SWORD, 'swordtbl', TBL + Vector((-0.03, -0.38, 0.03)), (0, R(90), 0)))   # laid flat along the table's long side, forward of the slate and the chalk
bpy.context.view_layer.update()
_pinv = SWORD_TBL.parent.matrix_world.inverted() if SWORD_TBL.parent else Matrix()
_zmin = min((_pinv @ (o.matrix_world @ Vector(c))).z for o in SWORD_TBL.children_recursive if o.type == 'MESH' for c in o.bound_box)
SWORD_TBL.location.z += TBL.z + 0.025 + 0.002 - _zmin                      # resting on the top, not sunk into it
bpy.context.view_layer.update()
SWORD_TBL_PARTS = [SWORD_TBL] + list(SWORD_TBL.children_recursive)
def sword_axis():
    """the drawn sword's two ends (world), from its meshes' points"""
    pts = []
    for o in SWORD_TBL.children_recursive:
        if o.type == 'MESH': pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    c = sum(pts, Vector()) / len(pts); A = np.array([p - c for p in pts]); ev = np.linalg.eigh(A.T @ A)[1][:, -1]; d = Vector(ev)
    ts = [(p - c).dot(d) for p in pts]; return c + d * min(ts), c + d * max(ts)
# stains on the blade (dark, dried; the court's tests later found they were not blood)
M_STAIN = mat('stain', (0.075, 0.03, 0.016), 0.85)
bpy.context.view_layer.update(); _sa, _sb = sword_axis(); _rst = np.random.RandomState(12)
_dg = bpy.context.evaluated_depsgraph_get(); _ax = (_sb - _sa).normalized(); _sd = _ax.cross(Vector((0, 0, 1))).normalized(); _ns = 0
_swn = {o.name for o in SWORD_TBL.children_recursive}
for k in range(5):                                                  # five dried smears, each a few uneven blots across the blade's face
    c0 = _sa.lerp(_sb, 0.24 + 0.09 * k + _rst.uniform(-0.03, 0.03))
    for j in range(5):
        p = c0 + _ax * _rst.uniform(-0.03, 0.03) + _sd * _rst.uniform(-0.03, 0.03)
        _hit, _hl, _hn, _hi, _ho, _hm = S.ray_cast(_dg, p + Vector((0, 0, 0.2)), Vector((0, 0, -1)))
        if not (_hit and _ho is not None and _ho.name in _swn): continue      # only where the ray lands on the blade
        o = prim('uv_sphere', f'stain{_ns}', M_STAIN, loc=_hl + Vector((0, 0, 0.0005)), segments=10, ring_count=5, radius=1.0); _ns += 1
        o.scale = (_rst.uniform(0.006, 0.018), _rst.uniform(0.003, 0.008), 0.0006)
        o.rotation_euler.z = math.atan2(_ax.y, _ax.x) + _rst.uniform(-0.6, 0.6); o.parent = SWORD_TBL; o.matrix_parent_inverse = SWORD_TBL.matrix_world.inverted()
print('stains', _ns)
SWORD_TBL_PARTS = [SWORD_TBL] + list(SWORD_TBL.children_recursive)
# the lamp: a brass oil lamp hanging from the beam over the table; it swings as she rolls (it is out)
LAMP = empty('lamp', loc=(SKY_X + 0.7, 0.3, CAB_TOP - 0.15)); ic(LAMP)
tube('lampchain', [(0, 0, 0), (0, 0, -0.4)], 0.005, M_BRASS, LAMP, seg=5)
lathe('lampbody', [(0.0, -0.4), (0.06, -0.4), (0.07, -0.48), (0.08, -0.56), (0.05, -0.62), (0.0, -0.63)], 20, M_BRASS, LAMP)
lathe('lampchim', [(0.035, -0.26), (0.04, -0.32), (0.055, -0.36), (0.04, -0.4), (0.0, -0.4)], 20, M_GLASS, LAMP)
# the companion stair down from the forward door
for k in range(6):
    ic(box(f'cstep{k}', (0.24, 0.8, 0.04), (CAB_X1 - 0.3 - k * 0.22, 0, CAB_TOP - 0.25 - (k + 1) * (CAB_TOP - 0.25 - CAB_FL) / 7), M_PANEL))
for sd in (-1, 1): ic(box(f'cstring{sd}', (1.5, 0.04, 0.2), (CAB_X1 - 0.85, sd * 0.42, (CAB_TOP + CAB_FL) / 2 - 0.1), M_PANEL, rot=(0, R(-36), 0)))
CAB_FILL = light_at('cabfill', 'AREA', Vector((SKY_X, 0, CAB_TOP + 0.1)), Vector((SKY_X, 0, CAB_FL)), 70.0, (0.75, 0.8, 0.9), 1.3); ic(CAB_FILL)
CAB_BUNK = light_at('cabbunk', 'AREA', Vector((-10.6, -0.2, CAB_FL + 0.5)), Vector((-11.2, 0.9, CAB_FL + 0.05)), 18.0, (0.75, 0.8, 0.9), 0.4); ic(CAB_BUNK)
CAB_DESK = light_at('cabdesk', 'AREA', Vector((-7.3, -0.6, CAB_FL + 1.9)), Vector((-7.6, -1.75, CAB_FL + 0.8)), 45.0, (0.75, 0.8, 0.9), 0.8); ic(CAB_DESK)
CAB_FILL2 = light_at('cabfill2', 'AREA', Vector((-7.0, 0.5, CAB_FL + 1.8)), Vector((-11.5, 0.8, CAB_FL + 0.5)), 22.0, (0.7, 0.76, 0.86), 1.0); ic(CAB_FILL2)
for o in SHIP_OBJS:
    if o.parent is None: o.parent = SHIP
SHIP_PARTS = [SHIP] + list(SHIP.children_recursive)
INSIDE_LIGHTS = [HOLD_LT, GAL_FILL, GAL_WIN, CAB_FILL, CAB_FILL2, CAB_DESK, CAB_BUNK]
for _l in INSIDE_LIGHTS: _l.visible_camera = False; _l.visible_glossy = False
def inside(which):
    HOLD_LT.hide_render = which != 'hold'; GAL_FILL.hide_render = GAL_WIN.hide_render = which != 'galley'; CAB_FILL.hide_render = CAB_FILL2.hide_render = CAB_DESK.hide_render = CAB_BUNK.hide_render = which != 'cabin'

# ================================================================ the Dei Gratia's boat: a clinker-built rowing boat. You sit in the bow; the
# stem post, the gunwales, a thwart and a coil of rope are in the bottom of the frame.
M_HULL = pbr('ph:weathered_plank_siding', 1.6, 'hull', tint=(0.2, 0.17, 0.14), bump=1.2, boxp=True, rough_add=-0.15)
M_HULLIN = pbr('ph:rough_wood', 1.3, 'hullin', tint=(0.42, 0.33, 0.24), bump=0.8, boxp=True)

BOAT = empty('boat'); BL = 5.2; BB = 1.65; BD = 0.7
def _hull():
    vs = []; fs = []; NS = 28; NC = 14
    for i in range(NS + 1):
        s = i / NS; x = (s - 0.5) * BL                                          # stern -> bow
        bw = BB / 2 * (1 - abs(2 * s - 1) ** (2.4 if s > 0.5 else 3.5)) ** 0.55 + (0.0 if s > 0.5 else 0.08 * (1 - s))
        sheer = BD + 0.18 * (2 * s - 1) ** 2 + (0.06 if s > 0.5 else 0.0) * (2 * s - 1)
        keel = 0.04 + 0.12 * (2 * s - 1) ** 4
        for j in range(NC + 1):
            a_ = math.pi * j / NC                                               # round the bottom from port gunwale to starboard gunwale
            yy = -math.cos(a_) * bw; zz = keel + (sheer - keel) * (1 - math.sin(a_) ** 1.6)
            vs.append((x, yy, zz))
    for i in range(NS):
        for j in range(NC): fs.append((i * (NC + 1) + j, i * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j))
    o = mesh('hull', vs, fs, M_HULL, BOAT); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.03; sl.offset = 1.0
    o.data.materials.append(M_HULLIN); sl.material_offset = 1; return o, vs, NS, NC
HULL, _hv, _NS, _NC = _hull()
def hull_pt(s, side):
    i = int(round(s * _NS)); j = 0 if side < 0 else _NC; return Vector(_hv[i * (_NC + 1) + j])
for sd in (-1, 1):                                                              # gunwale rails
    tube(f'gunwale{sd}', [hull_pt(s, sd) + Vector((0, 0, 0.02)) for s in np.linspace(0.02, 1.0, 26)], 0.032, M_HULLIN, BOAT, seg=8)
tube('stem', [hull_pt(1.0, 1) * 0 + Vector((BL / 2 - 0.02, 0, 0.1)), Vector((BL / 2 + 0.03, 0, 0.6)), Vector((BL / 2 + 0.02, 0, 1.0))], 0.05, M_HULLIN, BOAT, seg=8)
box('thwart', (0.24, BB * 0.86, 0.04), (0.9, 0, 0.46), M_HULLIN, parent=BOAT)
box('thwart2', (0.24, BB * 0.95, 0.04), (-0.4, 0, 0.46), M_HULLIN, parent=BOAT)
box('bowdeck', (0.6, 0.5, 0.03), (BL / 2 - 0.45, 0, 0.78), M_HULLIN, parent=BOAT)
for k in range(11):                                                             # ribs
    s = 0.1 + 0.8 * k / 10; x = (s - 0.5) * BL
    tube(f'rib{k}', [Vector((x, -math.cos(a_) * (hull_pt(s, 1).y - 0.03), 0.07 + (hull_pt(s, 1).z - 0.1) * (1 - math.sin(a_) ** 1.6))) for a_ in np.linspace(0.15, math.pi - 0.15, 9)],
         0.018, M_HULLIN, BOAT, seg=6)
_cv = []                                                                        # a coil of rope on the bow deck
for k in range(160):
    a_ = k / 160 * 2 * math.pi * 4; r_ = 0.09 + 0.012 * (k / 40)
    _cv.append(Vector((BL / 2 - 0.5 + r_ * math.cos(a_), 0.05 + r_ * math.sin(a_), 0.81 + 0.012 * (k // 40))))
tube('coil', _cv, 0.012, M_ROPE, BOAT, seg=8)
tube('painter', [Vector((BL / 2 - 0.4, 0.15, 0.82)), Vector((BL / 2 - 0.2, 0.08, 0.9)), Vector((BL / 2 + 0.01, 0.0, 0.92))], 0.012, M_ROPE, BOAT, seg=8)
OARS = []
for sd in (-1, 1):                                                              # oar looms visible at the edges as the crew pulls
    oa = empty(f'oarpiv{sd}', BOAT, loc=(-0.6, sd * BB * 0.47, 0.78))
    tube(f'oar{sd}', [Vector((0.0, sd * -0.9, 0.12)), Vector((0.0, sd * 2.6, -0.5))], 0.03, M_HULLIN, oa, seg=8)
    b_ = box(f'blade{sd}', (0.03, 0.55, 0.16), (0.0, sd * 2.5, -0.47), M_HULLIN, parent=oa); OARS.append(oa)
BOAT_PARTS = [BOAT] + list(BOAT.children_recursive)
BOAT_EYE = Vector((1.25, 0.0, 1.55))                                           # boat space: where your eyes are (sitting on the bow thwart)
def boat_set(p, heading, t, amp=1.0):
    """the boat at p (x, y; it floats), pointing along heading; it pitches and rolls with the swell; the oars pull"""
    BOAT.location = Vector((p.x, p.y, -0.32 + 0.16 * amp * math.sin(t * 1.1) + 0.06 * math.sin(t * 2.3 + 1)))
    BOAT.rotation_euler = (R(4.0) * amp * math.sin(t * 0.9 + 0.5), R(3.0) * amp * math.sin(t * 1.1 + 2.0), heading)
    ph = (t * 0.55) % 1.0
    for sd, oa in zip((-1, 1), OARS):
        sw = math.sin(ph * 2 * math.pi); oa.rotation_euler = (sd * R(8 + 6 * math.cos(ph * 2 * math.pi)), 0, sd * R(-25) * sw)
for o in BOAT_PARTS: o.hide_render = True

# ================================================================ the Dei Gratia's bow (shot 0): you stand on her foredeck; her bulwarks close in to the stem, the bowsprit
# runs out ahead, a stay rises out of frame. She heaves and pitches more than the drifting ship (she is sailing).
OURS = empty('ours')
def ours(o): o.parent = OURS; return o
_ohb = lambda x: 3.4 * max(0.0, 1 - (x / 6.0) ** 2) ** 0.55               # her half-breadth near the bow (x from -6 to 6 = the stem)
for sd in (-1, 1):
    pts = [Vector((x, sd * _ohb(x), 2.25 + 0.04 * x)) for x in np.linspace(-6.0, 5.9, 30)]
    ours(tube(f'orail{sd}', pts, 0.08, M_WOODP, seg=6))
    bm_ = bmesh.new(); prev = None
    for p in pts:
        a_ = [bm_.verts.new(p + Vector((0, 0, -1.1))), bm_.verts.new(p + Vector((0, -sd * 0.12, -1.1))), bm_.verts.new(p + Vector((0, -sd * 0.12, 0.0))), bm_.verts.new(p)]
        if prev:
            for k in range(4): bm_.faces.new((prev[k], prev[(k + 1) % 4], a_[(k + 1) % 4], a_[k]))
        prev = a_
    _me = bpy.data.meshes.new(f'obul{sd}'); bm_.to_mesh(_me); bm_.free(); ours(obj(f'obul{sd}', _me, M_INNER))
_ov = []; _of = []
for i, x in enumerate(np.linspace(-6.0, 5.8, 24)):
    w = _ohb(x) - 0.1; _ov += [(x, -w, 1.15 + 0.03 * x), (x, w, 1.15 + 0.03 * x)]
for i in range(23): _of.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
ours(mesh('odeck', _ov, _of, M_DECK, smooth_=False))
ours(spar('obowsprit', Vector((5.2, 0, 2.3)), Vector((14.0, 0, 4.4)), 0.22, 0.15)) if False else None
ours(tube('obsp', [Vector((5.4, 0, 2.15)), Vector((14.0, 0, 3.3))], lambda s: lerp(0.22, 0.15, s), M_SPAR, seg=14))
ours(tube('ostay', [Vector((13.5, 0, 3.25)), Vector((-2.0, 0, 30.0))], 0.03, M_TAR, seg=6))
ours(tube('ostay2', [Vector((9.0, 0, 3.2)), Vector((-2.5, 0, 26.0))], 0.026, M_TAR, seg=6))
_cv2 = []
for k in range(150):
    a_ = k / 150 * 2 * math.pi * 4; r_ = 0.2 + 0.014 * (k // 38); _cv2.append(Vector((1.8 + r_ * math.cos(a_), -0.9 + r_ * math.sin(a_), 1.2 + 0.016 * (k // 38))))
ours(tube('ocoil', _cv2, 0.017, M_ROPE, seg=6))
OURS_PARTS = [OURS] + list(OURS.children_recursive)
OURS_EYE = Vector((-1.2, -1.9, 2.85))
def ours_set(p, heading, t):
    OURS.location = Vector((p.x, p.y, 0.35 * math.sin(t * 0.95) + 0.12 * math.sin(t * 2.1 + 0.6)))
    OURS.rotation_euler = (R(4.5) * math.sin(t * 0.7 + 1.2), R(3.0) * math.sin(t * 0.95 + 0.3), heading)
for o in OURS_PARTS: o.hide_render = True

# (the telescope's ring is drawn in the finish, not in the scene)
# ================================================================ the reconstruction (night, a gale): the yawl alongside, ten small figures, the line to the ship;
# then the yawl alone, the line slack and parted
M_OIL = mat('oilskin', (0.035, 0.035, 0.03), 0.28, coat=0.6); haze(M_OIL)
M_DARKC = mat('darkcloth', (0.03, 0.03, 0.035), 0.85, sheen=0.3); haze(M_DARKC)
M_DRESSD = mat('darkdress', (0.06, 0.04, 0.035), 0.8, sheen=0.3); haze(M_DRESSD)
M_FACE = mat('face', (0.42, 0.29, 0.23), 0.6); haze(M_FACE)
def figure(nm_, coat_m, s=1.0, hat='cap'):
    r = empty(nm_)
    lathe(nm_ + 'body', [(0.0, 0.0), (0.2 * s, 0.02), (0.22 * s, 0.35 * s), (0.2 * s, 0.6 * s), (0.22 * s, 0.75 * s), (0.12 * s, 0.82 * s), (0.0, 0.84 * s)], 14, coat_m, r)
    prim('uv_sphere', nm_ + 'head', M_FACE, r, loc=(0.02 * s, 0.0, 0.95 * s), segments=14, ring_count=8, radius=0.1 * s)
    if hat == 'cap': lathe(nm_ + 'hat', [(0.0, 1.06 * s), (0.12 * s, 1.03 * s), (0.2 * s, 0.98 * s), (0.0, 0.98 * s)], 14, M_OIL, r)
    elif hat == 'bonnet': lathe(nm_ + 'hat', [(0.0, 1.07 * s), (0.11 * s, 1.04 * s), (0.13 * s, 0.92 * s), (0.0, 0.92 * s)], 14, M_DRESSD, r)
    arms = []
    for sd in (-1, 1):
        a_ = empty(nm_ + f'sh{sd}', r, loc=(0.0, sd * 0.22 * s, 0.72 * s))
        tube(nm_ + f'arm{sd}', [(0, 0, 0), (0.15 * s, 0.0, -0.22 * s), (0.35 * s, 0.0, -0.25 * s)], 0.06 * s, coat_m, a_, seg=6); arms.append(a_)
    return r, arms
CREW = []
for k in range(10):                                                    # seven crew, the captain, his wife, their daughter
    if k == 8: CREW.append(figure(f'fig{k}', M_DRESSD, 0.95, 'bonnet'))
    elif k == 9: CREW.append(figure(f'fig{k}', M_DRESSD, 0.55, 'bonnet'))
    else: CREW.append(figure(f'fig{k}', M_OIL if k % 3 else M_DARKC, 1.0, 'cap'))
CREW_PARTS = [o for f_, _ in CREW for o in [f_] + list(f_.children_recursive)]
SEATS = [(1.6, -0.45), (1.6, 0.45), (0.9, -0.5), (0.9, 0.5), (0.1, -0.5), (0.1, 0.5), (-0.6, -0.45), (-0.6, 0.45), (-1.5, -0.25), (-1.5, 0.15)]   # boat space (x along the boat)
def crew_frame(t, on, row=1.0):
    for o in CREW_PARTS: o.hide_render = not on
    if not on: return
    for k, ((f_, arms), (x, y)) in enumerate(zip(CREW, SEATS)):
        f_.location = BOAT.matrix_world @ Vector((x * 0.95, y, 0.42)); f_.rotation_euler = (BOAT.rotation_euler.x, BOAT.rotation_euler.y, BOAT.rotation_euler.z + math.pi + R(8 * math.sin(t * 0.8 + k)))
        ph = (t * 0.55 + k * 0.03) % 1.0
        for j, a_ in enumerate(arms):
            a_.rotation_euler = (0, R(-10 - 35 * row * math.sin(ph * 2 * math.pi)), 0) if k < 8 else (0, R(-30), R(20 if j else -20))
TOW = tube('towline', [Vector((0, 0, -0.01 * i)) for i in range(30)], 0.025, M_ROPE, seg=6); TOW.hide_render = True
def tow_frame(a_, b_, slack, t, on=True, n=30):
    TOW.hide_render = not on
    if not on: return
    pts = []
    for i in range(n):
        s = i / (n - 1); p = Vector(a_).lerp(Vector(b_), s); p.z -= slack * 4 * s * (1 - s)
        p.z = max(p.z, -0.05 + 0.1 * math.sin(p.x * 0.6 + t)) if slack > 0.5 and 0.1 < s < 0.9 else p.z
        pts.append(p)
    _retube(TOW, pts, 0.025, 6)
# fumes: pale vapour sheets curling up out of the open fore hatch (the alcohol-fumes theory) - transparent, drifting
M_FUME = bpy.data.materials.new('fume'); M_FUME.use_nodes = True; _mnt = M_FUME.node_tree; _mnt.nodes.remove(_mnt.nodes['Principled BSDF'])
_mtr = _mnt.nodes.new('ShaderNodeBsdfTransparent'); _mem = _mnt.nodes.new('ShaderNodeEmission'); _mem.inputs['Color'].default_value = (0.55, 0.62, 0.6, 1); _mem.inputs['Strength'].default_value = 0.9
_mn = tnoise(_mnt, coord(_mnt, 'UV'), 3.0, 6.0, 1.5); _muv = sepz(_mnt, coord(_mnt, 'UV'))
_mal = math_(_mnt, 'MULTIPLY', math_(_mnt, 'MULTIPLY', ramp_v(_mnt, _mn, 0.45, 0.75), math_(_mnt, 'SINE', math_(_mnt, 'MULTIPLY', _muv.outputs['X'], math.pi))), math_(_mnt, 'SUBTRACT', 1.0, _muv.outputs['Y']))
_mal = math_(_mnt, 'MULTIPLY', _mal, objattr(_mnt, 'fa'))
_mmx = _mnt.nodes.new('ShaderNodeMixShader'); _mnt.links.new(_mal, _mmx.inputs['Fac']); _mnt.links.new(_mtr.outputs[0], _mmx.inputs[1]); _mnt.links.new(_mem.outputs[0], _mmx.inputs[2])
_mnt.links.new(_mmx.outputs[0], _mnt.nodes['Material Output'].inputs['Surface'])
FUMES = [_grid(f'fume{k}', 6, 10, M_FUME) for k in range(4)]
for o in FUMES: o.parent = SHIP; o['fa'] = 0.0
def fume_frame(t, amt):
    for k, o in enumerate(FUMES):
        o['fa'] = amt; o.hide_render = amt <= 0.01
        nu, nv = 6, 10; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
        for i in range(nu + 1):
            for j in range(nv + 1):
                u_ = i / nu; v_ = j / nv; h = v_ * 5.0
                Pm[i * (nv + 1) + j] = (FORE_H[0] - 0.6 + 1.2 * u_ + 0.8 * v_ * math.sin(t * 0.7 + k + u_ * 2) - 1.5 * v_, (k - 1.5) * 0.35 + 0.4 * v_ * math.sin(t * 0.5 + k * 1.3), deck_z(FORE_H[0]) + 0.3 + h)
        _set_grid(o, Pm)
# ================================================================ the twelve shots, frame by frame (hard cuts; first person except the night reconstruction)
def eyes(t, amt=1.0):
    return Vector((wob(t, 0.35, 1.0) * 0.012, wob(t, 0.3, 2.0) * 0.012, 0.006 * math.sin(t * 1.6) + wob(t, 0.4, 3.0) * 0.006)) * amt
def aim(t, amt=1.0):
    return Vector((wob(t, 0.45, 4.0), wob(t, 0.4, 5.0), wob(t, 0.5, 6.0) * 0.6)) * 0.012 * amt
def look_h(cp, tgt, lens, fstop, t, amt=1.0, focus=None, up=None, roll=0.0):
    d = (Vector(tgt) - Vector(cp)); L_ = d.length
    look(Vector(cp) + eyes(t, amt), Vector(tgt) + aim(t, amt) * L_, lens, fstop, focus=focus, up=up, roll=roll)
def walk_bob(u, spd=1.0):
    return Vector((0, 0, 0.018 * abs(math.sin(u * 5.2 * spd)) - 0.009)) + Vector((0.006 * math.sin(u * 2.6 * spd), 0, 0))
def toward(cp, a_, b_, k):
    """turn the head from a_ to b_ the way a person does: yaw and pitch each turn smoothly (shortest way round)"""
    da = (Vector(a_) - cp); db = (Vector(b_) - cp)
    ya, yb = math.atan2(da.y, da.x), math.atan2(db.y, db.x); dy = (yb - ya + math.pi) % (2 * math.pi) - math.pi
    pa, pb = math.atan2(da.z, da.xy.length), math.atan2(db.z, db.xy.length)
    yw, pt = ya + dy * k, lerp(pa, pb, k); L_ = lerp(da.length, db.length, k)
    return cp + Vector((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt))) * L_
def chain(cp, pts, t, u):
    """look through a list of (target, t_start, t_end): each turn eases from the previous target to the next"""
    tg = pts[0][0]
    for p_, a_, b_ in pts[1:]: tg = toward(cp, tg, p_, smooth(a_, b_, u))
    return tg
def deck_up(amt=0.45):
    """the camera's up when standing aboard: mostly the world's up, a little of hers (you feel her roll)"""
    return (SHIP.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 1 - amt).normalized()
def aboard(x, y, h=1.63): return sp(x, y, dz_at(x, y) + h)
SHIP_HEAD = R(28)                                                      # her mean heading (world)

# ---- the night: a gale, lightning; rain streaks round the camera
LTN = bpy.data.lights.new('lightning', 'SUN'); LTN.energy = 0.0; LTN.color = (0.75, 0.82, 1.0); LTN.angle = R(8)
LTN_O = bpy.data.objects.new('lightning', LTN); S.collection.objects.link(LTN_O); LTN_O.rotation_euler = (R(35), R(-25), R(80))
STRIKES = [(SH[9] + 0.9, 1.0), (SH[9] + 3.9, 0.8), (SH[9] + 7.2, 1.0), (SH[9] + 9.4, 0.7), (SH[10] + 1.4, 0.9), (SH[10] + 3.9, 0.6)]
def flash(t):
    v = 0.0
    for t0, s_ in STRIKES:
        d = t - t0
        if 0 <= d < 1.2: v += s_ * (math.exp(-d / 0.06) + 0.7 * math.exp(-max(0.0, d - 0.16) / 0.09) * (d > 0.16) + 0.25 * math.exp(-max(0.0, d - 0.42) / 0.2) * (d > 0.42))
    return v
N_RAIN = 1400
_rr = np.random.RandomState(31); _RX = _rr.uniform(-7, 7, N_RAIN); _RY = _rr.uniform(-9, 9, N_RAIN); _RZ0 = _rr.uniform(0, 1, N_RAIN); _RL = _rr.uniform(0.25, 0.6, N_RAIN)
M_RAIN = bpy.data.materials.new('rain'); M_RAIN.use_nodes = True; _rnt = M_RAIN.node_tree; _rnt.nodes.remove(_rnt.nodes['Principled BSDF'])
_rem = _rnt.nodes.new('ShaderNodeEmission'); _rem.inputs['Color'].default_value = (0.6, 0.66, 0.72, 1); _rem.inputs['Strength'].default_value = 0.35
_rtr = _rnt.nodes.new('ShaderNodeBsdfTransparent'); _rmx = _rnt.nodes.new('ShaderNodeMixShader'); _rmx.inputs['Fac'].default_value = 0.35
_rnt.links.new(_rtr.outputs[0], _rmx.inputs[1]); _rnt.links.new(_rem.outputs[0], _rmx.inputs[2]); _rnt.links.new(_rmx.outputs[0], _rnt.nodes['Material Output'].inputs['Surface'])
RAIN = mesh('rain', [(0, 0, 0)] * (N_RAIN * 4), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(N_RAIN)], M_RAIN, smooth_=False); RAIN.hide_render = True
RAIN.visible_shadow = False; RAIN.visible_diffuse = False; RAIN.visible_glossy = False
def rain_frame(t, on, wind=Vector((-0.35, 0.15, -1.0))):
    RAIN.hide_render = not on
    if not on: return
    r_, u_, f_ = (CAM.rotation_quaternion.to_matrix().col[0], CAM.rotation_quaternion.to_matrix().col[1], -CAM.rotation_quaternion.to_matrix().col[2])
    c0 = CAM.location + f_ * 6.0; w = wind.normalized()
    zz = ((_RZ0 - t * 1.6) % 1.0) * 14.0 - 7.0
    P_ = np.zeros((N_RAIN, 4, 3)); side = np.array(r_.cross(w).normalized() if r_.cross(w).length > 1e-3 else Vector((1, 0, 0))) * 0.006
    for i_, (a_, b_) in enumerate(((0.0, -1), (0.0, 1), (1.0, 1), (1.0, -1))):
        P_[:, i_, :] = (np.array(c0)[None, :] + np.array(r_)[None, :] * _RX[:, None] + np.array(f_)[None, :] * _RY[:, None] * 0.6 + np.array((0, 0, 1))[None, :] * zz[:, None]
                        + np.array(w)[None, :] * (_RL[:, None] * a_) + side[None, :] * b_)
    RAIN.data.vertices.foreach_set('co', P_.reshape(-1)); RAIN.data.update()

def weather(night):
    if night:
        set_fog((0.07, 0.085, 0.1), 95.0); SKYB.inputs['Strength'].default_value = 0.16; bg_.inputs['Strength'].default_value = 0.12
        oc.wave_scale = 1.55; oc.choppiness = 1.25
    else:
        set_fog(FOG_COL, 260.0); SKYB.inputs['Strength'].default_value = 0.8; bg_.inputs['Strength'].default_value = 0.72
        oc.wave_scale = 1.4; oc.choppiness = 1.15
def storm_light(t, night):
    fl = flash(t) if night else 0.0
    LTN.energy = 7.0 * fl
    SKYB.inputs['Strength'].default_value *= (1.0 + 3.0 * fl); bg_.inputs['Strength'].default_value *= (1.0 + 2.5 * fl)
    return fl

def frame(f):
    t = f / FPS; k = shot_of(t); u = t - SH[k]; dur = SH[k + 1] - SH[k]; CAM.data.clip_start = 0.03
    sea_time(t); sky_drift(t)
    night = k in RECON; weather(night); storm_light(t, night)
    S.view_settings.exposure = -0.3
    ship_set(t, 1.8 if night else 1.0, SHIP_HEAD)
    show(OURS_PARTS, k == 0); show(BOAT_PARTS, k in (1, 9, 10)); crew_frame(t, k in (9, 10)); fume_frame(t, 0.0); tow_frame((0, 0, 0), (0, 0, 1), 0, t, on=False)
    TRAIL_O.hide_render = night; show(FRAY, not night)
    RAIN.hide_render = True; show(SWORD_TBL_PARTS, k == 8)
    inside({3: 'hold', 4: 'galley', 5: 'cabin', 7: 'cabin', 8: 'cabin'}.get(k, ''))
    bpy.context.view_layer.update()
    sl = math.atan2(math.sin(SHIP.rotation_euler.x), math.cos(SHIP.rotation_euler.x))
    slosh(HOLDW, _HW0, HOLD_WL, t, sl); slosh(GALW, _GW0, FH_FLOOR + 0.28, t, sl, 0.025, 2.5, 3.0)
    LAMP.rotation_euler = (-SHIP.rotation_euler.x * 0.9 + R(2) * math.sin(t * 1.9), -SHIP.rotation_euler.y * 0.9, 0)
    GLANT.rotation_euler = (-SHIP.rotation_euler.x * 0.9, -SHIP.rotation_euler.y * 0.9 + R(3) * math.sin(t * 1.3), 0)
    if k == 0:                                                         # ---- 1: from the Dei Gratia's bow: a ship ahead, drifting; then the telescope (its ring is added in the finish)
        set_fog(FOG_COL, 480.0)
        p = Vector((-118.0, -76.0)).lerp(Vector((-100.0, -64.0)), u / dur); hd = math.atan2(-p.y, -p.x) + R(24)
        ours_set(p, hd, t); bpy.context.view_layer.update()
        cp = OURS.matrix_world @ OURS_EYE; up = (OURS.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 0.55).normalized()
        tg_s = sp(0.0, 0.0, 6.0); tg_d = sp(-2.0, 0.0, 2.9)
        tgl = word_t(1, 10) - 0.4                                     # "...the glass"
        ks = smooth(tgl - 0.3, tgl + 0.5, u)
        lens = lerp(lerp(34, 44, smooth(0.0, tgl - 0.5, u)), 120.0, ks)
        tg = tg_s.lerp(tg_d, ks) + shake(t, 0.7 * ks, 3.0, 1.1) + Vector((0, 0, 1.5 * (1 - ks) * math.sin(t * 0.4)))
        show(OURS_PARTS, ks < 0.6)
        sea_at(cp.x + 50, cp.y + 30); look_h(cp, tg, lens, 11 if ks < 0.5 else 22, t, 1.3, up=up, focus=sp(0, 0, 3))
    elif k == 1:                                                       # ---- 2: rowing over to her stern; the name; up at her empty rail
        p0 = Vector((-40.0, -15.0)); p1 = Vector((-18.6, -4.6)); kk = smooth(0.0, dur + 1.5, u) * 1.08
        pl = p0.lerp(p1, min(kk, 1.0)); pw = sp(pl.x, pl.y, 0.0)
        hd = SHIP.rotation_euler.z + math.atan2(p1.y - p0.y + 1.2, p1.x - p0.x) - R(5) * smooth(4.0, dur, u)
        boat_set(Vector((pw.x, pw.y)), hd, t, 0.9); bpy.context.view_layer.update()
        cp = BOAT.matrix_world @ BOAT_EYE; up = (BOAT.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 0.6).normalized()
        tn = word_t(2, 9) - SH[1]; tl = word_t(2, 16) - SH[1]
        name = sp(SHIP_X0, 0.0, deck_z(SHIP_X0) + 0.25); rail = sp(-11.5, -1.2, 7.0); hull = sp(-6.0, -2.0, 2.2)
        tg = chain(cp, [(hull, 0, 0), (name, tn - 1.4, tn + 0.2), (rail, tl - 0.2, tl + 2.6)], t, u)
        sea_at(cp.x + 25, cp.y + 10); look_h(cp, tg, lerp(30, 24, smooth(tl - 0.2, tl + 2.6, u)), 9, t, 1.2, up=up)
    elif k == 2:                                                       # ---- 3: aboard, in the passage by the cabin, facing aft: the wheel turning by itself; the rope over the rail; the open lazarette; the binnacle
        cp = aboard(-11.3, -2.6).lerp(aboard(-11.85, -2.5), smooth(0.0, dur, u)) + walk_bob(u, 0.6) * (1 - smooth(1.2, 1.6, u))
        a0 = sp(-13.7, 0.0, deck_z(-13.7) + 1.25); a1 = sp(-12.75, -2.9, deck_z(-12.75) + 0.7); a2 = sp(LAZ_H[0], LAZ_H[1], deck_z(LAZ_H[0]) - 0.1); a3 = sp(-13.25, 0.3, deck_z(-13.25) + 1.15)
        tr = word_t(3, 10) - SH[2]; th = word_t(3, 16) - SH[2]; tc = word_t(3, 22) - SH[2]
        tg = chain(cp, [(a0, 0, 0), (a1, tr - 0.6, tr + 0.7), (a2, th - 0.6, th + 0.6), (a3, tc - 0.6, tc + 0.7)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, lerp(22, 27, smooth(tc - 0.6, tc + 1.5, u)), 5.5, t, 0.8, up=deck_up())
    elif k == 3:                                                       # ---- 4: the open fore hatch: down into the flooded hold; then the rod on the deck
        S.view_settings.exposure = 0.6
        cp = aboard(8.75, -1.45).lerp(aboard(9.2, -1.1, 1.42), smooth(0.0, 4.0, u))
        a0 = sp(10.2, 0.1, HOLD_WL + 0.3); a1 = sp(10.6, 0.35, HOLD_WL); a2 = sp(SOUND_P.x + 0.1, SOUND_P.y + 0.05, SOUND_P.z)
        tr = word_t(4, 18) - SH[3]
        tg = chain(cp, [(a0, 0, 0), (a1, 1.0, 4.0), (a2, tr - 0.5, tr + 1.2)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, lerp(24, 28, smooth(1.0, 4.0, u)) + 12 * smooth(tr - 0.5, tr + 1.2, u), 4.5, t, 0.6, up=deck_up(0.3))
    elif k == 4:                                                       # ---- 5: the galley from its door: neat, stowed; the stores; water over the floor
        S.view_settings.exposure = 0.35
        cp = sp(4.5, -2.4, FH_FLOOR + 1.3).lerp(sp(4.5, -1.5, FH_FLOOR + 1.38), smooth(0.0, 2.2, u))   # under the door head (it tops out at FH_Z0+1.75)
        a0 = sp(5.8, 0.55, FH_FLOOR + 0.85); a1 = sp(5.2, 1.35, FH_FLOOR + 1.15); a2 = sp(4.7, 1.1, FH_FLOOR + 0.45)
        tf = word_t(5, 11) - SH[4]
        tg = chain(cp, [(a0, 0, 0), (a1, 1.4, 2.6), (a2, tf - 0.6, tf + 0.9)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, 20, 4.0, t, 0.6, up=deck_up(0.3))
    elif k == 5:                                                       # ---- 6: the captain's cabin: the bunk with the small hollow; her dress, her doll; the organ; the sword
        S.view_settings.exposure = 0.45
        cp = sp(-8.6, -1.05, CAB_FL + 1.55).lerp(sp(-10.75, -0.75, CAB_FL + 1.35), smooth(0.0, dur, u))
        a0 = sp(DENT[0], DENT[1], BK_Z + 0.2); a1 = sp(BK_X1 - 0.6, BK_Y0, BK_Z + 0.25); a2 = sp(-10.3, 0.95, CAB_FL + 0.2)
        a3 = MEL.matrix_world @ Vector((0, 0, 0.85)); a4 = SWORD_BED.matrix_world.translation + Vector((0, 0, 0.02))
        t1 = word_t(6, 13) - SH[5]; t2 = word_t(6, 16) - SH[5]; t3 = word_t(6, 20) - SH[5]; t4 = word_t(6, 25) - SH[5]
        tg = chain(cp, [(a0, 0, 0), (a1, t1 - 0.4, t1 + 0.4), (a2, t2 - 0.2, t2 + 0.6), (a3, t3 - 0.9, t3 + 0.5), (a4, t4 - 0.3, t4 + 1.0)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, lerp(22, 32, smooth(t4 - 0.1, t4 + 1.2, u)), 3.5, t, 0.5, up=deck_up(0.25))
    elif k == 6:                                                       # ---- 7: the main hatch: the empty chocks where the yawl sat, its lashings slack
        cp = aboard(MAIN_H[0] - 0.9, -2.45).lerp(aboard(MAIN_H[0] - 0.7, -2.2), smooth(0.0, dur, u))
        sea_at(cp.x, cp.y); look_h(cp, sp(MAIN_H[0], 0.25, MAIN_TOP + 0.25), 22, 6, t, 0.7, up=deck_up())
    elif k == 7:                                                       # ---- 8: the chart desk: the open, empty instrument cases; (cut) the slate on the table; then nothing
        S.view_settings.exposure = 0.45
        TS = B[8] - 0.05
        if t < TS:
            cp = sp(-7.35, -0.85, CAB_FL + 1.5).lerp(sp(-7.45, -0.95, CAB_FL + 1.42), smooth(0.0, TS - SH[7], u))
            d0 = sp(DESK.x + 0.05, DESK.y + 0.05, DESK.z + 0.02); d1 = sp(DESK.x, DESK.y - 0.2, DESK.z + 0.35)
            tp = word_t(7, 14) - SH[7]
            tg = chain(cp, [(d0, 0, 0), (d1, tp - 0.6, tp + 0.6)], t, u)
            sea_at(cp.x, cp.y); look_h(cp, tg, 26, 3.2, t, 0.45, up=deck_up(0.25))
        else:
            u2 = t - TS; d2 = SH[8] - TS; tn = word_t(8, 17) - TS
            cp = sp(-9.35, -0.75, CAB_FL + 1.32).lerp(sp(-9.6, -0.5, CAB_FL + 1.16), smooth(0.0, tn, u2)).lerp(sp(-9.1, -0.95, CAB_FL + 1.5), smooth(tn - 0.3, d2, u2))
            sl_ = SLATE.matrix_world.translation
            tg = chain(cp, [(sl_, 0, 0), (sp(SKY_X + 1.3, -0.3, CAB_FL + 0.5), tn + 0.4, d2)], t, u2)
            sea_at(cp.x, cp.y); look_h(cp, tg, lerp(30, 36, smooth(0.0, tn, u2)) - 8 * smooth(tn, d2, u2), 3.2, t, 0.45, up=deck_up(0.25))
    elif k == 8:                                                       # ---- 9: the sword drawn on the table: the stains (not blood); the camera slides down the blade
        S.view_settings.exposure = 0.5
        bpy.context.view_layer.update(); a_, b_ = sword_axis()
        kk = smooth(0.0, dur, u); c_ = a_.lerp(b_, lerp(0.2, 0.8, kk)); side = (b_ - a_).cross(Vector((0, 0, 1))).normalized()
        if side.dot(c_ - SHIP.matrix_world @ TBL) < 0: side = -side         # from the table's edge, looking back across it at the slate
        cp = c_ + side * 0.32 + Vector((0, 0, 0.3)) - (b_ - a_).normalized() * 0.12
        sea_at(cp.x, cp.y); look_h(cp, c_ + (b_ - a_).normalized() * 0.08, 34, 2.2, t, 0.3, up=deck_up(0.2))
    elif k == 9:                                                       # ---- 10: the night: fumes from the hatch; the yawl alongside; it falls astern on its line
        S.view_settings.exposure = 0.0
        tf = word_t(10, 2) - SH[9]; tb = word_t(10, 10) - SH[9]
        fume_frame(t, smooth(tf - 0.8, tf + 0.8, u) * (1 - smooth(tb + 1.5, tb + 3.0, u)) * 0.9)
        ka = smooth(tb + 0.3, dur, u)
        yl = Vector((-7.5, -5.3)).lerp(Vector((-32.0, -9.5)), ka ** 1.3); yw = sp(yl.x, yl.y, 0)
        boat_set(Vector((yw.x, yw.y)), SHIP.rotation_euler.z + math.pi + R(6) * math.sin(t * 0.4), t, 1.6); bpy.context.view_layer.update()
        crew_frame(t, True, row=smooth(tb, tb + 1.0, u))
        bow = BOAT.matrix_world @ Vector((BL / 2, 0.0, 0.9))
        tow_frame(sp(TRAIL_TOP.x, TRAIL_TOP.y, TRAIL_TOP.z), bow, lerp(2.5, 0.4, ka), t)
        cp = sp(-26.0, -30.0, 15.5).lerp(sp(-30.0, -24.0, 11.0), smooth(0.0, dur, u))
        tg = sp(-6.0, -2.0, 3.0).lerp(sp(-18.0, -6.0, 1.0), smooth(tb, dur, u))
        look(cp + shake(t, 0.05, 6.0, 0.6), tg, lerp(26, 30, smooth(0.0, dur, u)), 14); sea_at(cp.x * 0.6, cp.y * 0.6)
        rain_frame(t, True)
    elif k == 10:                                                      # ---- 11: the yawl alone in the dark; the line slack and broken; she is gone into the murk
        S.view_settings.exposure = 0.0
        yl = Vector((-120.0, -30.0)); yw = sp(yl.x, yl.y, 0)
        boat_set(Vector((yw.x, yw.y)), SHIP.rotation_euler.z + R(170), t, 1.7); bpy.context.view_layer.update()
        crew_frame(t, True, row=0.25)
        bow = BOAT.matrix_world @ Vector((BL / 2, 0.0, 0.9)); fwd = (BOAT.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        tow_frame(bow, bow + fwd * 9.0 + Vector((0, 0, -1.0)), 0.9, t)
        bh = BOAT.rotation_euler.z; fw = Vector((math.cos(bh), math.sin(bh), 0)); sd_ = Vector((-math.sin(bh), math.cos(bh), 0))
        cp = BOAT.location.copy(); cp.z = 0.0; cp = cp - fw * 7.5 + sd_ * 2.4 + Vector((0, 0, 2.7 + 0.3 * math.sin(t * 0.9)))
        tg = (BOAT.location + fw * 1.0 + Vector((0, 0, 0.6))).lerp(BOAT.location + fw * 16.0 + Vector((0, 0, 1.2)), smooth(0.0, dur, u) * 0.6)
        look(cp + shake(t, 0.05, 5.0, 0.7), tg, 26, 12); sea_at(cp.x, cp.y)
        rain_frame(t, True)
    else:                                                              # ---- 12: the stern: the rope over the taffrail, trailing in the sea to its frayed end; then the empty sea
        cp = aboard(-14.5, -1.05).lerp(aboard(-14.75, -1.0, 1.66), smooth(0.0, 3.0, u))
        near = sp(SHIP_X0 - 0.6, -0.95, 0.3); end = sp(SHIP_X0 - 0.35 - 26.0, -0.95 - 1.3 - 1.3, 0.0)
        mid = sp(SHIP_X0 - 0.35 - 11.0, -2.3, 0.0); sky = sp(SHIP_X0 - 120.0, -12.0, 4.0)
        tr = word_t(12, 9) - SH[11]; tsn = word_t(12, 22) - SH[11]; tq = word_t(12, 26) - SH[11]
        tg = chain(cp, [(sp(TRAIL_TOP.x, TRAIL_TOP.y, TRAIL_TOP.z - 0.3), 0, 0), (near, 0.6, 2.0), (mid, tr - 0.2, tr + 2.0), (end, tr + 1.8, tsn + 0.2), (sky, tq + 0.4, dur - 0.6)], t, u)
        lens = lerp(24, 34, smooth(tr - 0.2, tr + 2.0, u)) + 10 * smooth(tr + 1.8, tsn + 0.2, u) * (1 - smooth(tq + 0.4, dur - 0.6, u)) - 4 * smooth(tq + 0.4, dur - 0.6, u)
        sea_at(cp.x - 20, cp.y); look_h(cp, tg, lens, 7, t, 0.5, up=deck_up())
ALL_OBJS = [o for o in S.objects]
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
    N_ = int(round(TOTAL * FPS))
    if a.only: todo = [int(x) for x in a.only.split(',')]; names = todo
    elif REDO:
        job = a.f0 // REDO['ch']; todo = REDO['frames'][job::REDO['jobs']]; names = [a.f0 + i for i in range(len(todo))]
    elif STRIDE:
        J = STRIDE['jobs']; job = a.f0 // STRIDE['ch']; todo = list(range(job, N_, J)); names = [a.f0 + i for i in range(len(todo))]
    else: todo = list(range(a.f0, min(a.f1, N_))); names = todo
    for f, nm in zip(todo, names):
        frame_blur(f); S.render.filepath = os.path.join(a.out, f'f_{nm:05d}.png'); bpy.ops.render.render(write_still=True); print('frame', f, '->', nm, flush=True)

