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


# ================================================================ the world: Eilean Mor in December. Overcast, cold blue-grey sea, dark slate cliffs, muted turf.
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'props')); import props_bpy as P
P.set_scene_dir(HERE)
SP_ = json.load(open(os.path.join(HERE, 'lines.json')))
def word_t(i, k, end=False):
    """time line i's word k starts (or ends), spread over the line by word length"""
    w = SP_[i].split(); wt = [len(x.strip('.,?!')) + 2.0 for x in w]; a_, b_ = VO[i]
    return a_ + (b_ - a_) * sum(wt[:k + (1 if end else 0)]) / sum(wt)
# the eleven shots (hard cuts); shot k starts at its first narration line and runs SH[k]..SH[k+1]
#  0 boat (lines 0-1)  1 quay (2-3)  2 door (4)  3 kitchen (5)  4 pegs (6)  5 log and slate (7)  6 west landing (8)  7 reconstruction: the wave (9)
#  8 reconstruction: the island in the storm, the theories (10)  9 the empty sea from the west steps (11)  10 the coat, close (12)
SHOT_LINES = [0, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12]; NSH = len(SHOT_LINES)
SH = [0.0] + [B[l] - 0.05 for l in SHOT_LINES[1:]] + [TOTAL]; SH[1] = B[2] - 0.12
RECON = (7, 8)
def shot_of(t):
    for k in range(NSH - 1, -1, -1):
        if t >= SH[k]: return k
    return 0
T_BLACK = VO[-1][1] + 1.35                              # the coat holds, then black
print('shots', [round(x, 2) for x in SH], 'black', round(T_BLACK, 2), 'total', round(TOTAL, 2))

def pbr(pid, scale=1.0, name=None, coord_='Object', tint=None, rough_add=0.0, bump=1.0, boxp=False):
    d = P._dir(pid); m = bpy.data.materials.new(name or pid.split(':', 1)[-1]); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); nt.links.new(coord(nt, coord_), mp.inputs['Vector'])
    def tex(pats, nc):
        f = P._one(d, *pats)
        if not f: return None
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
        n.projection = 'BOX' if boxp else 'FLAT'; n.projection_blend = 0.3; nt.links.new(mp.outputs[0], n.inputs['Vector']); return n
    c = tex(['*_diff_*.*', '*_Color.*', '*_col_*.*'], False); col = c.outputs['Color'] if c else None
    if col is not None and tint is not None:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        nt.links.new(col, mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1); col = mx.outputs['Result']
    if col is not None: nt.links.new(col, b.inputs['Base Color'])
    r = tex(['*_rough_*.*', '*_Roughness.*'], True); arm = None
    if r is None:
        arm = tex(['*_arm_*.*'], True)
        if arm:
            sx_ = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(arm.outputs['Color'], sx_.inputs[0]); r_out = sx_.outputs[1]
            nt.links.new(math_(nt, 'ADD', r_out, rough_add) if rough_add else r_out, b.inputs['Roughness'])
    else: nt.links.new(math_(nt, 'ADD', r.outputs['Color'], rough_add) if rough_add else r.outputs['Color'], b.inputs['Roughness'])
    nmi = tex(['*_nor_gl_*.*', '*_NormalGL.*'], True)
    if nmi:
        nn = nt.nodes.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump; nt.links.new(nmi.outputs['Color'], nn.inputs['Color']); nt.links.new(nn.outputs['Normal'], b.inputs['Normal'])
    m['col'] = col.node.name if col is not None else ''
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def base_out(m):
    """the socket that feeds Base Color (so a material can be darkened or mixed further)"""
    b = bsdf(m); lk = next((l for l in m.node_tree.links if l.to_socket == b.inputs['Base Color']), None); return lk.from_socket if lk else None

FOG_COL = (0.50, 0.55, 0.60)                            # the low cloud and sea mist (matches the sky at the horizon)
FOG = [FOG_COL, 330.0]
def haze(m, dist=None):
    """far things fade into the mist (an emission mix by distance from the camera; object attr 'fogk' scales the distance per shot)"""
    nt = m.node_tree; b = bsdf(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    src = next((l.from_socket for l in nt.links if l.to_socket == out.inputs['Surface']), None)
    cd = nt.nodes.new('ShaderNodeCameraData')
    wv = nt.nodes.new('ShaderNodeValue'); wv.outputs[0].default_value = FOG[1]; FOGN.append(wv)
    dd = math_(nt, 'MAXIMUM', wv.outputs[0], 1.0)
    f = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'EXPONENT', math_(nt, 'DIVIDE', math_(nt, 'MULTIPLY', cd.outputs['View Distance'], -1.0), dd)))
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*FOG[0], 1); em.inputs['Strength'].default_value = 1.0; FOGE.append(em)
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs['Fac']); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface']); return m
FOGN = []; FOGE = []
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

# ---------------------------------------------------------------- the island: a heightfield on a polar grid (dense rings at the cliff), the east gully with the
# landing steps, the west ledge with the west landing
H_TOP = 22.0
def redge(th): return 46.0 + 5.0 * math.sin(3 * th + 1.0) + 2.5 * math.sin(7 * th + 2.0) + 1.2 * math.sin(13 * th + 0.4)
RE_E = redge(0.0); RE_W = redge(math.pi)
XE = RE_E + 1.5                                          # east landing: the stone quay at the gully foot
GULLY_SLOPE = 0.2 / 0.285
WL_Z = 7.0; XW = -(RE_W - 2.5)                           # west landing platform: a ledge 7 m above the sea
WS_Y0 = 2.6; WS_SLOPE = 0.2 / 0.3
def wstair_x(y):
    th = math.atan2(y, -30.0); return -(redge(th) * 0.955) * abs(math.cos(th)) + 0.0
def wstair_z(y): return WL_Z + max(0.0, y - WS_Y0) * WS_SLOPE
def n2(x, y, f, s=0.0): return mnoise.noise(Vector((x * f, y * f, s * 3.1)))
def top_h(x, y):
    r = math.hypot(x, y); th = math.atan2(y, x); u = r / redge(th)
    return H_TOP + 9.0 * (1 - min(u, 1.0) ** 2) + 0.8 * n2(x, y, 0.05, 1) + 0.25 * n2(x, y, 0.21, 2)
TW = Vector((-14.0, 2.0, 0.0)); TW.z = top_h(TW.x, TW.y) - 0.3; G0 = TW.z        # the tower's foot = yard level
def hgt(x, y):
    z = _hgt(x, y)
    fl = smooth(-7.5, -5.5, x - TW.x) * smooth(25.0, 23.0, x - TW.x) * smooth(-8.0, -6.0, y - TW.y) * smooth(11.0, 9.0, y - TW.y)
    return lerp(z, G0 - 0.22 + 0.05 * n2(x, y, 0.5, 3), fl) if fl > 0 else z
def _hgt(x, y):
    r = math.hypot(x, y); th = math.atan2(y, x); re = redge(th); u = r / re
    tp = top_h(x, y)
    k = smooth(1.0, 0.905, u) ** 0.55                    # the cliff
    z = lerp(-10.0, tp, k) + (1.2 * n2(x, y, 0.35, 5) + 0.5 * n2(x, y, 1.1, 6)) * (1 - abs(2 * k - 1)) * 1.6
    # east gully: a cut down to the quay, steps up the middle
    if x > 0:
        g = smooth(6.5, 3.2, abs(y - 0.6 * math.sin(x * 0.05)))
        if g > 0:
            zg = max(1.0, (XE - 3.2 - x) * GULLY_SLOPE + 1.55) - 0.55 + 0.12 * n2(x, y, 0.4, 8)
            z = lerp(z, min(z, zg), g)
    # west: a ledge cut out of the cliff for the landing, and a slope up from it
    if x < 0:
        gw = smooth(7.0, 4.0, abs(y + 2.0)) * smooth(-(RE_W - 6.5), -(RE_W - 3.5), x) * 1.0
        if gw > 0: z = lerp(z, min(z, WL_Z - 0.6), gw)
        if 0.0 < y < 40.0:
            xs = wstair_x(y); d_ = abs(x - xs)
            if d_ < 3.5:
                gs = smooth(2.6, 1.6, d_) * smooth(0.0, 2.5, y)
                z = lerp(z, min(z, wstair_z(y) - 0.5), gs)
    return z
def island_mesh():
    NT = 900; us = []
    u = 0.0
    while u < 0.78: us.append(u); u += 0.03 if u > 0.1 else 0.05
    while u < 1.12: us.append(u); u += 0.0022 if 0.86 < u < 1.04 else 0.004
    vs = [(0.0, 0.0, hgt(0.0, 0.01))]; fs = []
    for i, u in enumerate(us[1:]):
        for k in range(NT):
            th = 2 * math.pi * k / NT; r = u * redge(th); x = r * math.cos(th); y = r * math.sin(th); vs.append((x, y, hgt(x, y)))
    for k in range(NT): fs.append((0, 1 + k, 1 + (k + 1) % NT))
    for i in range(len(us) - 2):
        a0 = 1 + i * NT; a1 = 1 + (i + 1) * NT
        for k in range(NT): k2 = (k + 1) % NT; fs.append((a0 + k, a1 + k, a1 + k2, a0 + k2))
    return vs, fs
_iv, _if = island_mesh(); print('island verts', len(_iv))

# rock: the photo set, triplanar, dark slate; turf on the flat tops (by the slope), wet and black near the water
M_ISL = pbr('ph:rock_surface', 0.55, 'island', tint=(0.36, 0.38, 0.41), bump=1.8, boxp=True, rough_add=0.05)
_nt = M_ISL.node_tree; _b = bsdf(M_ISL); _rock = base_out(M_ISL)
_geo = _nt.nodes.new('ShaderNodeNewGeometry'); _nz = sepz(_nt, _geo.outputs['Normal']); _pz = sepz(_nt, _geo.outputs['Position'])
_tn = tnoise(_nt, _geo.outputs['Position'], 0.9, 6.0, 0.4); _tn2 = tnoise(_nt, _geo.outputs['Position'], 7.0, 4.0, 0.0)
_turf = ramp(_nt, math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _tn, 0.7), math_(_nt, 'MULTIPLY', _tn2, 0.3)),
             [(0.3, (0.11, 0.13, 0.08)), (0.5, (0.20, 0.22, 0.13)), (0.62, (0.25, 0.24, 0.17)), (0.8, (0.16, 0.18, 0.12))])
_flat = ramp_v(_nt, math_(_nt, 'ADD', _nz.outputs['Z'], math_(_nt, 'MULTIPLY', _tn2, 0.12)), 0.78, 0.9)
_col = mixc(_nt, _flat, _rock, _turf)
_wet = ramp_v(_nt, math_(_nt, 'ADD', _pz.outputs['Z'], math_(_nt, 'MULTIPLY', _tn, 1.2)), 3.2, 0.8)
_col = mixc(_nt, math_(_nt, 'MULTIPLY', _wet, 0.5), _col, (0.045, 0.05, 0.055))
_nt.links.new(_col, _b.inputs['Base Color'])
_rr = next((l.from_socket for l in _nt.links if l.to_socket == _b.inputs['Roughness']), None)
_rgh = math_(_nt, 'MAXIMUM', math_(_nt, 'SUBTRACT', _rr if _rr else 0.8, math_(_nt, 'MULTIPLY', _wet, 0.55)), 0.18)
_rgh = mixc(_nt, _flat, _rgh, (0.92, 0.92, 0.92)); _nt.links.new(_rgh, _b.inputs['Roughness'])
haze(M_ISL)
ISL = mesh('island', _iv, _if, M_ISL)
ISL.data.update(); _st = ISL.vertex_groups.new(name='steep')
_vn = np.zeros(len(ISL.data.vertices) * 3); ISL.data.vertices.foreach_get('normal', _vn); _vn = _vn.reshape(-1, 3)
_vz = np.zeros(len(ISL.data.vertices) * 3); ISL.data.vertices.foreach_get('co', _vz); _vz = _vz.reshape(-1, 3)
_w = np.clip((0.86 - _vn[:, 2]) / 0.4, 0, 1) * np.clip((_vz[:, 2] + 2.0) / 3.0, 0, 1)
for _wv in (0.25, 0.5, 0.75, 1.0):
    _idx = [int(i) for i in np.where((_w > _wv - 0.25) & (_w <= _wv))[0]]
    if _idx: _st.add(_idx, _wv, 'REPLACE')
for nm_, kind_, sz_, st_ in (('rk1', 'CLOUDS', 5.0, 1.6), ('rk2', 'VORONOI', 1.6, 0.7), ('rk3', 'CLOUDS', 0.7, 0.25)):
    tx = bpy.data.textures.new(nm_, kind_); tx.noise_scale = sz_
    if kind_ == 'CLOUDS': tx.noise_depth = 4
    else: tx.distance_metric = 'DISTANCE'; tx.noise_intensity = 1.0
    md = ISL.modifiers.new(nm_, 'DISPLACE'); md.texture = tx; md.texture_coords = 'OBJECT'; md.strength = st_; md.mid_level = 0.5; md.vertex_group = 'steep'

# ---------------------------------------------------------------- the sea: a rough Atlantic ocean tile round the island, a far sea to the horizon, surf at the foot
M_SEA = mat('sea', (0.025, 0.045, 0.055), 0.08, ior=1.333)
_snt = M_SEA.node_tree; _sb = bsdf(M_SEA)
_fa = _snt.nodes.new('ShaderNodeAttribute'); _fa.attribute_name = 'foam'
_fn = tnoise(_snt, coord(_snt, 'Object'), 0.9, 8.0, 0.6)
_fn2 = tnoise(_snt, coord(_snt, 'Object'), 4.0, 6.0, 2.0)
_foam = math_(_snt, 'MULTIPLY', ramp_v(_snt, math_(_snt, 'MULTIPLY', _fa.outputs['Fac'], math_(_snt, 'ADD', _fn, 0.2)), 0.35, 0.95), ramp_v(_snt, _fn2, 0.42, 0.6))
_snt.links.new(mixc(_snt, _foam, (0.025, 0.045, 0.055), (0.5, 0.54, 0.56)), _sb.inputs['Base Color'])
_snt.links.new(mixc(_snt, _foam, (0.06, 0.06, 0.06), (0.7, 0.7, 0.7)), _sb.inputs['Roughness'])
_sb.inputs['Subsurface Weight'].default_value = 0.0
haze(M_SEA)
SEA = prim('plane', 'sea', M_SEA, loc=(0.0, 0.0, 0.0), size=1.0)
oc = SEA.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.repeat_x = 2; oc.repeat_y = 2; oc.size = 1.0
oc.spatial_size = 70; oc.resolution = 18; oc.viewport_resolution = 18; oc.wave_scale = 1.6; oc.choppiness = 1.25; oc.wind_velocity = 17.0; oc.random_seed = 11
oc.wave_alignment = 0.35; oc.wave_direction = math.radians(200)
oc.use_foam = True; oc.foam_layer_name = 'foam'; oc.foam_coverage = 0.1
for p_ in SEA.data.polygons: p_.use_smooth = True
bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get()
_sc = np.array([v.co[:] for v in SEA.evaluated_get(_dg).data.vertices]); SEA_OFF = Vector(((_sc[:, 0].min() + _sc[:, 0].max()) / 2, (_sc[:, 1].min() + _sc[:, 1].max()) / 2, 0))
print('sea tile centre offset', SEA_OFF)
_fv = []; _ff = []
for k in range(160):
    a_ = 2 * math.pi * k / 160; _fv += [(69.0 * math.cos(a_), 69.0 * math.sin(a_), -0.05), (6000 * math.cos(a_), 6000 * math.sin(a_), -0.05)]
for k in range(160): k2 = (k + 1) % 160; _ff.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
M_FARSEA = mat('farsea', (0.02, 0.035, 0.045), 0.12, coat=0.4)
_fnt = M_FARSEA.node_tree; _fbm = _fnt.nodes.new('ShaderNodeBump'); _fbm.inputs['Strength'].default_value = 0.35
_fnt.links.new(tnoise(_fnt, coord(_fnt, 'Object'), 0.25, 6.0, 0.8), _fbm.inputs['Height']); _fnt.links.new(_fbm.outputs['Normal'], bsdf(M_FARSEA).inputs['Normal'])
haze(M_FARSEA)
FARSEA = mesh('farsea', _fv, _ff, M_FARSEA, smooth_=False)
def sea_at(x, y):
    """put the fine ocean tile (140 m) centred on (x, y); the far sea ring follows"""
    SEA.location = Vector((x, y, 0)) - SEA_OFF; FARSEA.location = (x, y, 0)
sea_at(60.0, 0.0)
def sea_time(t): oc.time = 30.0 + t

# surf: rings of foam hugging the island's foot (white, broken, drifting)
M_SURF = mat('surf', (0.7, 0.73, 0.75), 0.6); _unt = M_SURF.node_tree; _ub = bsdf(M_SURF); M_SURF.blend_method = 'BLEND'
_ua = _unt.nodes.new('ShaderNodeAttribute'); _ua.attribute_name = 'edge'
_un = tnoise(_unt, coord(_unt, 'Object'), 0.55, 10.0, 1.2); _un2 = tnoise(_unt, coord(_unt, 'Object'), 3.5, 6.0, 0.4)
_ualpha = math_(_unt, 'MULTIPLY', ramp_v(_unt, math_(_unt, 'ADD', math_(_unt, 'MULTIPLY', _un, 0.8), math_(_unt, 'MULTIPLY', _un2, 0.35)), 0.55, 0.75), _ua.outputs['Fac'])
_utr = _unt.nodes.new('ShaderNodeBsdfTransparent'); _umx = _unt.nodes.new('ShaderNodeMixShader'); _uo = _unt.nodes['Material Output']
_unt.links.new(_ualpha, _umx.inputs['Fac']); _unt.links.new(_utr.outputs[0], _umx.inputs[1]); _unt.links.new(_ub.outputs[0], _umx.inputs[2]); _unt.links.new(_umx.outputs[0], _uo.inputs['Surface'])
haze(M_SURF)
SURF = []
def surf_ring(j):
    NT = 700; vs = []; fs = []; ed = []
    for k in range(NT + 1):
        th = 2 * math.pi * k / NT; re = redge(th)
        # find the waterline radius along this ray
        r0 = re * 0.9
        for _ in range(30):
            if hgt(r0 * math.cos(th), r0 * math.sin(th)) < 0.2: break
            r0 += 0.25
        for w_, e_ in ((-0.8, 0.0), (0.6 + 1.6 * j, 1.0), (2.5 + 3.5 * j, 0.0)):
            r_ = r0 + w_; vs.append((r_ * math.cos(th), r_ * math.sin(th), 0.55 + 0.08 * j)); ed.append(e_)
    for k in range(NT):
        a0 = 3 * k; a1 = 3 * (k + 1); fs += [(a0, a1, a1 + 1, a0 + 1), (a0 + 1, a1 + 1, a1 + 2, a0 + 2)]
    o = mesh(f'surf{j}', vs, fs, M_SURF, smooth_=True)
    at = o.data.attributes.new('edge', 'FLOAT', 'POINT'); at.data.foreach_set('value', ed); return o
for j in range(2): SURF.append(surf_ring(j))
def surf_frame(t):
    for j, o in enumerate(SURF):
        o.location.z = 0.35 * math.sin(t * 0.9 + j * 2.0) - 0.15; o.rotation_euler.z = 0.0015 * math.sin(t * 0.3 + j)

# ================================================================ the station: the stone tower with its iron lantern (dark), the flat-roofed keepers' building
# joined to it, the path and the 160-odd steps up the east gully, the east quay, the west landing ledge. One model, seen from every side.
M_TOWER = pbr('ph:large_sandstone_blocks', 0.42, 'tower', tint=(0.78, 0.8, 0.8), bump=1.0, boxp=True); haze(M_TOWER)
M_HARL = pbr('ph:plaster_stone_wall_01', 0.5, 'harl', tint=(0.86, 0.86, 0.83), bump=0.9, boxp=True); haze(M_HARL)
M_DRESS = pbr('ph:large_sandstone_blocks', 0.9, 'dressed', tint=(0.5, 0.51, 0.52), bump=0.8, boxp=True); haze(M_DRESS)           # dressed stone: sills, copings, steps
M_STEP = pbr('ph:PavingStones054', 0.6, 'steps', tint=(0.62, 0.64, 0.66), bump=1.2, boxp=True, rough_add=-0.1); haze(M_STEP)
M_IRON = noisy(mat('iron', (0.035, 0.04, 0.04), 0.55, metal=0.6), 30.0, 0.3, 0.15); haze(M_IRON)
M_RUST = noisy(mat('rustiron', (0.12, 0.06, 0.035), 0.75, metal=0.3), 18.0, 0.45, 0.15); haze(M_RUST)
M_LANT = noisy(mat('lantern', (0.03, 0.055, 0.045), 0.45, metal=0.4, coat=0.3), 20.0, 0.2, 0.1); haze(M_LANT)     # lantern iron, dark green paint
M_GLAZE = mat('glaze', (0.6, 0.65, 0.68), 0.04, trans=1.0, ior=1.5); haze(M_GLAZE)
M_LENS = mat('lens', (0.75, 0.8, 0.78), 0.02, trans=1.0, ior=1.52); haze(M_LENS)
M_COPPER = noisy(mat('roof_cu', (0.07, 0.1, 0.085), 0.6, metal=0.5), 10.0, 0.3, 0.1); haze(M_COPPER)
M_FRAME = noisy(mat('frame_w', (0.72, 0.72, 0.7), 0.5), 25.0, 0.12, 0.08); haze(M_FRAME)                   # white-painted window frames
M_WGLASS = mat('wglass', (0.02, 0.025, 0.03), 0.03, coat=0.6); haze(M_WGLASS)                              # windows seen from outside: dark
M_DOOR = pbr('ph:weathered_plank_siding', 1.2, 'door', tint=(0.36, 0.33, 0.3), bump=1.0, boxp=True)
next(n for n in M_DOOR.node_tree.nodes if n.type == 'MAPPING').inputs['Rotation'].default_value = (math.pi / 2, 0, 0); haze(M_DOOR)
M_ROOF = noisy(mat('roofpitch', (0.09, 0.09, 0.095), 0.8), 12.0, 0.3, 0.1); haze(M_ROOF)

TOW_H = 16.5; TOW_R0 = 2.9; TOW_R1 = 2.35
STATION = []
def keep(o): STATION.append(o); return o

# ---- the tower: tapering ashlar, a corbelled gallery, an iron rail, the 12-sided lantern, a domed roof with its vent ball
keep(lathe('tower', [(TOW_R0 + 0.25, -3.0), (TOW_R0 + 0.25, 0.25), (TOW_R0, 0.35), (TOW_R1, TOW_H), (TOW_R1, TOW_H + 0.01)], 64, M_TOWER, None, loc=TW))
keep(lathe('corbel', [(TOW_R1 - 0.05, TOW_H - 0.9), (TOW_R1 + 0.25, TOW_H - 0.5), (TOW_R1 + 0.6, TOW_H - 0.1), (TOW_R1 + 0.75, TOW_H), (TOW_R1 + 0.75, TOW_H + 0.22),
                    (0.0, TOW_H + 0.22)], 64, M_DRESS, None, loc=TW))
for k in range(36):
    a_ = 2 * math.pi * k / 36; r_ = TOW_R1 + 0.68
    keep(tube(f'grs{k}', [TW + Vector((r_ * math.cos(a_), r_ * math.sin(a_), TOW_H + 0.22)), TW + Vector((r_ * math.cos(a_), r_ * math.sin(a_), TOW_H + 1.25))], 0.014, M_IRON, seg=6))
for zz in (0.7, 1.25):
    keep(tube(f'grr{zz}', [TW + Vector(((TOW_R1 + 0.68) * math.cos(2 * math.pi * k / 72), (TOW_R1 + 0.68) * math.sin(2 * math.pi * k / 72), TOW_H + 0.22 + zz)) for k in range(73)], 0.02, M_IRON, seg=8, caps=False))
LZ = TOW_H + 0.22; LR = 1.75; LH = 3.0
keep(lathe('lantbase', [(LR + 0.05, 0.0), (LR + 0.05, 1.0), (LR - 0.05, 1.0), (LR - 0.05, 1.08), (0.0, 1.08)], 12, M_LANT, None, loc=TW + Vector((0, 0, LZ))))
for k in range(12):                                                   # astragals (the lantern's iron mullions)
    a_ = 2 * math.pi * (k + 0.5) / 12
    keep(tube(f'mull{k}', [TW + Vector((LR * math.cos(a_), LR * math.sin(a_), LZ + 1.0)), TW + Vector((LR * math.cos(a_), LR * math.sin(a_), LZ + LH))], 0.035, M_LANT, seg=6))
for zz in (1.0, 1.0 + (LH - 1.0) / 2, LH):
    keep(tube(f'lring{zz}', [TW + Vector((LR * math.cos(2 * math.pi * (k + 0.5) / 12), LR * math.sin(2 * math.pi * (k + 0.5) / 12), LZ + zz)) for k in range(13)], 0.03, M_LANT, seg=6, caps=False))
keep(lathe('glazing', [(LR * 0.985, 1.0), (LR * 0.985, LH)], 12, M_GLAZE, None, loc=TW + Vector((0, 0, LZ))))
for p_ in bpy.data.objects['glazing'].data.polygons: p_.use_smooth = False
bpy.data.objects['glazing'].rotation_euler.z = math.pi / 12
keep(lathe('lensbody', [(0.0, 1.15), (0.55, 1.2), (0.72, 1.6), (0.75, 2.2), (0.7, 2.8), (0.45, 3.05), (0.0, 3.1)], 32, M_LENS, None, loc=TW + Vector((0, 0, LZ))))
keep(lathe('lensped', [(0.35, 0.0), (0.35, 1.2), (0.0, 1.2)], 16, M_LANT, None, loc=TW + Vector((0, 0, LZ))))
keep(lathe('dome', [(LR + 0.22, LH), (LR + 0.1, LH + 0.12), (LR * 0.8, LH + 0.55), (LR * 0.45, LH + 0.95), (0.25, LH + 1.1), (0.0, LH + 1.12)], 48, M_COPPER, None, loc=TW + Vector((0, 0, LZ))))
keep(lathe('ventstem', [(0.12, LH + 1.0), (0.12, LH + 1.45), (0.0, LH + 1.45)], 16, M_LANT, None, loc=TW + Vector((0, 0, LZ))))
keep(prim('uv_sphere', 'ventball', M_LANT, loc=TW + Vector((0, 0, LZ + LH + 1.62)), radius=0.28))
keep(tube('spike', [TW + Vector((0, 0, LZ + LH + 1.85)), TW + Vector((0, 0, LZ + LH + 2.7))], 0.025, M_LANT, seg=6))
for k in range(4):                                                    # small tower windows up the stair
    a_ = R(30 + 90 * k); z_ = 4.0 + 3.2 * k
    p = TW + Vector(((TOW_R0 - (TOW_R0 - TOW_R1) * z_ / TOW_H) * math.cos(a_), (TOW_R0 - (TOW_R0 - TOW_R1) * z_ / TOW_H) * math.sin(a_), z_))
    o = box(f'twin{k}', (0.32, 0.2, 0.8), p, M_WGLASS, rot=(0, 0, a_)); keep(o)
    keep(box(f'twsill{k}', (0.5, 0.36, 0.08), p + Vector((0, 0, -0.44)), M_DRESS, rot=(0, 0, a_)))
TOWER_TOP = TW + Vector((0, 0, LZ + LH + 1.6))

# ---- the keepers' building: one storey, flat roof with a parapet, harled walls, dressed quoins, sash windows, chimneys. It runs east from the tower.
BX0, BX1, BY0, BY1 = TW.x + 1.6, TW.x + 15.6, TW.y - 4.0, TW.y + 4.0       # outer walls
WT = 0.55; BH = 3.7                                                        # wall thickness, eaves height
DOOR_Y = TW.y + 1.9; DOOR_W = 1.0; DOOR_H = 2.15                            # the front door, in the east wall
def wall_holes(name, p0, u, v, w, h, t, holes, m, nrm=None):
    """a wall panel from p0 along u (w long) and up v (h high), t thick (towards nrm), with rectangular holes (u0, v0, u1, v1)"""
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
WIN = []                                                                    # (name, centre, normal, w, h): every window, for frames, glass and sills
def win_holes(along0, along1, sill, w, h, n):
    xs = [along0 + (along1 - along0) * (k + 0.5) / n for k in range(n)]; return [(x - w / 2, sill, x + w / 2, sill + h) for x in xs]
FOUND = G0 - 2.2
# south wall (faces -y): kitchen window and room windows
def holes_up(hs): return [(a_, b_ + (G0 - FOUND), c_, d_ + (G0 - FOUND)) for a_, b_, c_, d_ in hs]
S_HOLES = holes_up([(x0, 1.0, x1, 2.5) for x0, _, x1, _ in win_holes(1.4, BX1 - BX0 - 1.4, 0, 1.0, 1.5, 4)])
keep(wall_holes('wall_s', (BX0, BY0, FOUND), (1, 0, 0), (0, 0, 1), BX1 - BX0, BH + G0 - FOUND, WT, S_HOLES, M_HARL, nrm=(0, 1, 0)))
N_HOLES = holes_up([(x0, 1.0, x1, 2.5) for x0, _, x1, _ in win_holes(1.4, BX1 - BX0 - 1.4, 0, 1.0, 1.5, 4)][:3])        # (no window in the lobby: the peg rail is there)
keep(wall_holes('wall_n', (BX0, BY1 - WT, FOUND), (1, 0, 0), (0, 0, 1), BX1 - BX0, BH + G0 - FOUND, WT, N_HOLES, M_HARL, nrm=(0, 1, 0)))
E_HOLES = holes_up([(DOOR_Y - BY0 - DOOR_W / 2, 0.0, DOOR_Y - BY0 + DOOR_W / 2, DOOR_H), (1.2, 1.0, 2.2, 2.5)])
keep(wall_holes('wall_e', (BX1 - WT, BY0, FOUND), (0, 1, 0), (0, 0, 1), BY1 - BY0, BH + G0 - FOUND, WT, E_HOLES, M_HARL, nrm=(1, 0, 0)))
keep(wall_holes('wall_w', (BX0, BY0, FOUND), (0, 1, 0), (0, 0, 1), BY1 - BY0, BH + G0 - FOUND, WT, [], M_HARL, nrm=(1, 0, 0)))
for nm_, hs_, p0_, u_, n_ in (('s', S_HOLES, (BX0, BY0, FOUND), (1, 0, 0), (0, -1, 0)), ('n', N_HOLES, (BX0, BY1, FOUND), (1, 0, 0), (0, 1, 0)),
                              ('e', E_HOLES, (BX1, BY0, FOUND), (0, 1, 0), (1, 0, 0))):
    for k, (a_, b_, c_, d_) in enumerate(hs_):
        if nm_ == 'e' and k == 0: continue                                   # the door: done below
        c = Vector(p0_) + Vector(u_) * ((a_ + c_) / 2) + Vector((0, 0, (b_ + d_) / 2)); WIN.append((f'{nm_}{k}', c, Vector(n_), c_ - a_, d_ - b_, Vector(u_)))
# roof: flat (lead/asphalt), a parapet with a dressed coping, two chimney stacks
keep(box('roof', (BX1 - BX0, BY1 - BY0, 0.3), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, G0 + BH - 0.15), M_ROOF))
for nm_, sz_, c_ in (('pS', (BX1 - BX0, 0.35, 0.6), ((BX0 + BX1) / 2, BY0 + 0.175, G0 + BH + 0.3)), ('pN', (BX1 - BX0, 0.35, 0.6), ((BX0 + BX1) / 2, BY1 - 0.175, G0 + BH + 0.3)),
                     ('pE', (0.35, BY1 - BY0, 0.6), (BX1 - 0.175, (BY0 + BY1) / 2, G0 + BH + 0.3))):
    keep(box(nm_, sz_, c_, M_HARL)); keep(box(nm_ + 'c', (sz_[0] + 0.1, sz_[1] + 0.1, 0.1), (c_[0], c_[1], c_[2] + 0.35), M_DRESS))
for k, cx in enumerate((BX0 + 4.2, BX0 + 10.4)):
    keep(box(f'chim{k}', (0.9, 0.6, 1.5), (cx, BY1 - 1.2, G0 + BH + 0.75), M_HARL)); keep(box(f'chimc{k}', (1.0, 0.7, 0.12), (cx, BY1 - 1.2, G0 + BH + 1.55), M_DRESS))
    for j in range(2): keep(lathe(f'pot{k}{j}', [(0.12, 0.0), (0.13, 0.45), (0.15, 0.5), (0.0, 0.5)], 12, mat(f'pot{k}{j}', (0.3, 0.15, 0.1), 0.8), None, loc=(cx - 0.2 + 0.4 * j, BY1 - 1.2, G0 + BH + 1.6)))
for x_, y_ in ((BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)):              # dressed quoins at the corners
    for k in range(9):
        a_ = 0.5 if k % 2 == 0 else 0.3
        keep(box(f'q{x_}{y_}{k}', (a_ if x_ == BX1 else 0.3, 0.3 if x_ == BX1 else a_, 0.38), (x_ + (0.02 if x_ == BX1 else -0.02) - (a_ / 2 - 0.15) * (1 if x_ == BX1 else -1) * 0,
             y_ + (-0.02 if y_ == BY0 else 0.02), G0 + 0.2 + 0.4 * k), M_DRESS))
# windows: white frames, sashes, dark panes, a stone sill
def window(nm_, c, n, w, h, u):
    keep(box(f'sill{nm_}', (w + 0.25 if abs(u.x) > 0.5 else 0.24, 0.24 if abs(u.x) > 0.5 else w + 0.25, 0.09), c + n * 0.05 - Vector((0, 0, h / 2 + 0.04)), M_DRESS))
    for s_ in (-1, 1):
        keep(box(f'fv{nm_}{s_}', (0.07 if abs(u.x) > 0.5 else 0.1, 0.1 if abs(u.x) > 0.5 else 0.07, h), c + u * s_ * (w / 2 - 0.035) - n * 0.12, M_FRAME))
    for dz in (-h / 2 + 0.035, 0.0, h / 2 - 0.035):
        keep(box(f'fh{nm_}{dz}', (w if abs(u.x) > 0.5 else 0.1, 0.1 if abs(u.x) > 0.5 else w, 0.06), c + Vector((0, 0, dz)) - n * 0.12 + n * (0.02 if dz == 0 else 0), M_FRAME))
    for k in (1, 2):
        keep(box(f'fb{nm_}{k}', (0.03 if abs(u.x) > 0.5 else 0.04, 0.04 if abs(u.x) > 0.5 else 0.03, h), c + u * (w * (k / 3 - 0.5)) - n * 0.12, M_FRAME))
    g = box(f'pane{nm_}', (w if abs(u.x) > 0.5 else 0.01, 0.01 if abs(u.x) > 0.5 else w, h), c - n * 0.14, M_WGLASS); keep(g); return g
PANES = [window(*w_) for w_ in WIN]
# the front door: heavy boarded door in a stone surround, an iron latch; it swings inward (hinged on its south edge)
DOOR_C = Vector((BX1 - WT * 0.5, DOOR_Y, G0 + DOOR_H / 2))
keep(box('dsurrL', (0.22, 0.25, DOOR_H + 0.25), Vector((BX1 + 0.04, DOOR_Y - DOOR_W / 2 - 0.12, G0 + DOOR_H / 2 + 0.1)), M_DRESS))
keep(box('dsurrR', (0.22, 0.25, DOOR_H + 0.25), Vector((BX1 + 0.04, DOOR_Y + DOOR_W / 2 + 0.12, G0 + DOOR_H / 2 + 0.1)), M_DRESS))
keep(box('dlintel', (0.24, DOOR_W + 0.7, 0.3), Vector((BX1 + 0.04, DOOR_Y, G0 + DOOR_H + 0.15)), M_DRESS))
keep(box('dstep', (0.7, DOOR_W + 0.6, 0.18), Vector((BX1 + 0.3, DOOR_Y, G0 - 0.09)), M_DRESS))
DOOR = empty('doorhinge', loc=(BX1 - 0.12, DOOR_Y - DOOR_W / 2 + 0.02, G0)); keep(DOOR)
_dl = box('doorleaf', (0.07, DOOR_W - 0.04, DOOR_H - 0.03), (0.0, (DOOR_W - 0.04) / 2, (DOOR_H - 0.03) / 2), M_DOOR, parent=DOOR); keep(_dl)
for k, zz in enumerate((0.35, 1.05, 1.8)):                                  # ledges and strap hinges
    keep(box(f'dledge{k}', (0.03, DOOR_W - 0.12, 0.12), (0.05, (DOOR_W - 0.04) / 2, zz), M_DOOR, parent=DOOR))
    keep(box(f'dstrap{k}', (0.012, 0.55, 0.045), (0.045, 0.3, zz + 0.02), M_IRON, parent=DOOR))
    keep(box(f'dstrapi{k}', (0.012, 0.55, 0.045), (-0.045, 0.3, zz + 0.02), M_IRON, parent=DOOR))
LATCH_P = Vector((0.06, DOOR_W - 0.17, 1.02))                              # (door space) the latch handle on the outside face
keep(tube('latchgrip', [LATCH_P + Vector((0, 0, -0.1)), LATCH_P + Vector((0.035, 0, -0.07)), LATCH_P + Vector((0.04, 0, 0.0)), LATCH_P + Vector((0.035, 0, 0.07)),
                        LATCH_P + Vector((0, 0, 0.1))], 0.009, M_IRON, seg=8)); bpy.data.objects['latchgrip'].parent = DOOR
keep(box('latchplate', (0.008, 0.06, 0.26), LATCH_P + Vector((0.002, 0, 0)), M_IRON, parent=DOOR))
keep(box('latchthumb', (0.05, 0.02, 0.012), LATCH_P + Vector((0.03, 0, 0.13)), M_IRON, parent=DOOR))
keep(box('latchbar', (0.008, 0.2, 0.025), LATCH_P + Vector((-0.11, 0.05, 0.08)), M_IRON, parent=DOOR))
def door_open(a): DOOR.rotation_euler = (0, 0, a)                         # + opens inward (towards -x)

# ---- the yard: flagstones from the steps to the door, a low wall round the yard
YARD = keep(box('yard', (6.0, 9.0, 0.3), Vector((BX1 + 3.0, TW.y + 1.5, G0 - 0.14)), M_STEP))
for nm_, sz_, c_ in (('ywS', (6.0, 0.45, 1.0), (BX1 + 3.0, TW.y - 3.0, G0 + 0.36)), ('ywN', (6.0, 0.45, 1.0), (BX1 + 3.0, TW.y + 6.0, G0 + 0.36)),
                     ('ywE1', (0.45, 3.3, 1.0), (BX1 + 6.0, TW.y - 1.35, G0 + 0.36)), ('ywE2', (0.45, 3.6, 1.0), (BX1 + 6.0, TW.y + 4.2, G0 + 0.36))):
    keep(box(nm_, sz_, c_, M_HARL)); keep(box(nm_ + 'c', (sz_[0] + 0.06, sz_[1] + 0.06, 0.1), (c_[0], c_[1], c_[2] + 0.55), M_DRESS))
YARD_GATE = Vector((BX1 + 6.0, TW.y + 1.0, G0))                            # the gap in the yard wall where the steps' path comes in

# ---- the east steps: from the quay up the gully to the yard gate, stone steps with low side walls and an iron hand rail on the north side
def gully_y(x): return 0.6 * math.sin(x * 0.05)
STEP_PTS = []
x_ = XE - 3.2; z_ = 1.55
while True:
    STEP_PTS.append(Vector((x_, gully_y(x_), z_)))
    zn = z_ + 0.2; xn = x_ - 0.285
    if zn > G0 - 0.02 or xn < YARD_GATE.x + 2.0: break
    x_, z_ = xn, zn
# the path levels out to the gate
_xa = STEP_PTS[-1].x
def _step_mesh():
    bm = bmesh.new()
    def bx(c, s):
        q = [bm.verts.new(Vector(c) + Vector((sx * s[0] / 2, sy * s[1] / 2, sz * s[2] / 2))) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([q[k] for k in f_])
    for i, p in enumerate(STEP_PTS):
        bx((p.x, p.y, p.z - 0.45), (0.33, 1.6 + 0.03 * math.sin(i * 2.1), 0.9))
    # level path to the gate
    n_ = max(2, int((_xa - YARD_GATE.x) / 0.6))
    for k in range(n_):
        x0 = _xa - 0.3 - k * (_xa - YARD_GATE.x) / n_; bx((x0, lerp(STEP_PTS[-1].y, YARD_GATE.y, k / n_), G0 - 0.2 + 0.05 * (1 - k / n_)), (0.62, 1.7, 0.4))
    me = bpy.data.meshes.new('steps'); bm.to_mesh(me); bm.free(); return obj('steps', me, M_STEP)
STEPS = keep(_step_mesh())
def _sidewall(nm_, side):
    pts = [p + Vector((0, side * 1.05, 0)) for p in STEP_PTS[::3]] + [Vector((YARD_GATE.x + 0.5, YARD_GATE.y + side * 1.05, G0))]
    bm = bmesh.new(); prev = None
    for p in pts:
        a_ = [bm.verts.new(p + Vector((0, -0.2, -1.0))), bm.verts.new(p + Vector((0, 0.2, -1.0))), bm.verts.new(p + Vector((0, 0.2, 0.55))), bm.verts.new(p + Vector((0, -0.2, 0.55)))]
        if prev:
            for k in range(4): bm.faces.new((prev[k], prev[(k + 1) % 4], a_[(k + 1) % 4], a_[k]))
        prev = a_
    me = bpy.data.meshes.new(nm_); bm.to_mesh(me); bm.free(); return obj(nm_, me, M_DRESS)
keep(_sidewall('swallS', -1)); keep(_sidewall('swallN', 1))
_rp = [p + Vector((0, 0.85, 0.95)) for p in STEP_PTS[::2]]
keep(tube('handrail', _rp, 0.022, M_IRON, seg=8))
for k, p in enumerate(STEP_PTS[::8]): keep(tube(f'hrpost{k}', [p + Vector((0, 0.85, 0.0)), p + Vector((0, 0.85, 0.97))], 0.018, M_IRON, seg=6))

# ---- the east quay: a stone platform at the gully foot, mooring rings, a bollard; the stair starts here
QUAY_Z = 1.4
keep(box('quay', (7.0, 9.0, 4.0), Vector((XE + 1.0, 0.0, QUAY_Z - 2.0)), M_STEP))
keep(box('quayedge', (0.4, 9.0, 0.16), Vector((XE + 4.3, 0.0, QUAY_Z + 0.02)), M_DRESS))
for k, y_ in enumerate((-3.2, 2.8)):
    keep(lathe(f'bollard{k}', [(0.18, 0.0), (0.16, 0.55), (0.22, 0.62), (0.0, 0.66)], 16, M_IRON, None, loc=(XE + 3.4, y_, QUAY_Z)))
    keep(lathe(f'ring{k}', [(0.09, -0.012), (0.11, 0.0), (0.09, 0.012), (0.07, 0.0)], 16, M_RUST, None, loc=(XE + 4.45, y_ + 1.0, QUAY_Z - 0.2)))
    bpy.data.objects[f'ring{k}'].rotation_euler = (0, math.pi / 2, 0)
QUAY_TOP = Vector((XE + 3.6, 0.0, QUAY_Z))

# ---- the west landing: a concrete platform on the ledge, the crane plinth, iron railings along the sea edge; steps up the slope to the top
WL0 = Vector((XW - 3.5, -2.0, WL_Z))                                       # sea edge of the platform
keep(box('wplat', (7.5, 9.0, 3.0), Vector((XW + 0.2, -2.0, WL_Z - 1.5)), M_STEP))
keep(box('wplatlip', (0.35, 9.0, 0.14), Vector((XW - 3.4, -2.0, WL_Z + 0.07)), M_DRESS))
CRANE = Vector((XW - 1.6, -5.0, WL_Z))
keep(box('craneplinth', (2.2, 2.2, 0.55), CRANE + Vector((0, 0, 0.27)), M_DRESS, bv=0.04))
keep(lathe('cranepost', [(0.16, 0.0), (0.16, 0.9), (0.2, 0.95), (0.0, 0.97)], 16, M_RUST, None, loc=CRANE + Vector((0, 0, 0.55))))
WSTEP_PTS = []
y_ = WS_Y0
while True:
    z_ = wstair_z(y_); x_ = wstair_x(y_)
    WSTEP_PTS.append(Vector((x_, y_, z_)))
    if z_ > top_h(x_ + 2.0, y_) - 0.4 or y_ > 39: break
    y_ += 0.3
def _wsteps():
    bm = bmesh.new()
    for i, p in enumerate(WSTEP_PTS):
        c = p + Vector((0, 0, -0.5))
        q = [bm.verts.new(c + Vector((sx * 0.8, sy * 0.17, sz * 0.5))) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([q[k] for k in f_])
    me = bpy.data.meshes.new('wsteps'); bm.to_mesh(me); bm.free(); return obj('wsteps', me, M_STEP)
keep(_wsteps())
# the seaward retaining wall under the stair, down to the rock
_wp = WSTEP_PTS[::4]
bm_ = bmesh.new(); prev = None
for p in _wp:
    a_ = [bm_.verts.new(Vector((p.x - 0.95, p.y, -1.0))), bm_.verts.new(Vector((p.x - 0.7, p.y, -1.0))), bm_.verts.new(Vector((p.x - 0.7, p.y, p.z + 0.75))), bm_.verts.new(Vector((p.x - 0.95, p.y, p.z + 0.75)))]
    if prev:
        for k in range(4): bm_.faces.new((prev[k], prev[(k + 1) % 4], a_[(k + 1) % 4], a_[k]))
    prev = a_
_me = bpy.data.meshes.new('wsretain'); bm_.to_mesh(_me); bm_.free(); keep(obj('wsretain', _me, M_DRESS))
keep(box('wlink', (3.0, 3.2, 0.4), Vector((wstair_x(WS_Y0) + 0.3, WS_Y0 - 1.2, WL_Z - 0.215)), M_STEP))
WTOP = WSTEP_PTS[-1]
print('station: yard', round(G0, 2), 'steps', len(STEP_PTS), 'west steps', len(WSTEP_PTS), 'west top', WTOP)

# ================================================================ inside the station: the lobby inside the front door (the peg rail and the coat), the kitchen
# through the doorway west of it (range, table, dresser, the cleaned lamps, a clock). Grey daylight from the windows and the open door; no lamp is lit.
IX0, IX1, IY0, IY1 = BX0 + WT, BX1 - WT, BY0 + WT, BY1 - WT            # inside faces of the outer walls
FL = G0 + 0.02; CEIL = G0 + 3.05
LOB_X0 = -1.6; LOB_Y0 = 2.2                                           # lobby: x LOB_X0..IX1, y LOB_Y0..IY1
KIT_X0 = -7.6                                                         # kitchen: x KIT_X0..LOB_X0, y IY0..IY1
KDOOR_Y = DOOR_Y; KDOOR_W = 0.95; KDOOR_H = 2.1
INSIDE = []
def inn(o): INSIDE.append(o); return o
M_FLOOR = pbr('ph:wood_planks', 0.9, 'floor', tint=(0.55, 0.47, 0.4), bump=0.8, boxp=True)
M_PLAST = pbr('ph:plaster_stone_wall_01', 0.6, 'plaster', tint=(0.83, 0.8, 0.72), bump=0.35, boxp=True, rough_add=0.1)
M_DADO = noisy(mat('dado', (0.16, 0.12, 0.09), 0.5, coat=0.25), 20.0, 0.15, 0.08)          # brown-painted boarding to waist height
M_CEIL = pbr('ph:wood_planks', 1.1, 'ceilwood', tint=(0.62, 0.58, 0.5), bump=0.5, boxp=True)
M_WOOD = pbr('ph:rough_wood', 1.4, 'furnwood', tint=(0.62, 0.48, 0.36), bump=0.6, boxp=True)
M_DWOOD = pbr('ph:rough_wood', 1.4, 'darkwood', tint=(0.36, 0.26, 0.19), bump=0.6, boxp=True)
M_SCRUB = pbr('ph:rough_wood', 0.8, 'scrubbed', tint=(0.92, 0.84, 0.72), bump=0.4, boxp=True, rough_add=0.15)  # a scrubbed deal table top
M_CI = noisy(mat('castiron', (0.03, 0.03, 0.032), 0.55, metal=0.7), 40.0, 0.35, 0.2)          # the range: blackleaded cast iron
M_STEEL = mat('steelbright', (0.6, 0.6, 0.6), 0.3, metal=1.0)
M_CROCK = mat('crock', (0.88, 0.87, 0.82), 0.18, coat=0.6)                                     # white ironstone plates and cups
M_BLUE = mat('bluerim', (0.12, 0.2, 0.4), 0.2, coat=0.6)
M_BRASS = mat('brass', (0.75, 0.55, 0.25), 0.25, metal=1.0)
M_IGLASS = mat('iglass', (0.9, 0.92, 0.92), 0.02, trans=1.0, ior=1.5)

# shell: floor, ceiling, the plaster lining of the outer walls (with the same holes), the two partitions with their doorways
inn(box('floor', (IX1 - KIT_X0 + 0.4, IY1 - IY0, 0.06), ((IX1 + KIT_X0) / 2, (IY0 + IY1) / 2, FL - 0.03), M_FLOOR))
inn(box('ceiling', (IX1 - KIT_X0 + 0.4, IY1 - IY0, 0.08), ((IX1 + KIT_X0) / 2, (IY0 + IY1) / 2, CEIL + 0.04), M_CEIL))
for k in range(9): inn(box(f'joist{k}', (0.12, IY1 - IY0, 0.18), (KIT_X0 + 0.5 + k * (IX1 - KIT_X0) / 9, (IY0 + IY1) / 2, CEIL - 0.09), M_CEIL))
def lining(name, p0, u, w, holes, nrm):
    hs = [(a_, b_ - (G0 - FOUND) - (FL - G0), c_, d_ - (G0 - FOUND) - (FL - G0)) for a_, b_, c_, d_ in holes]
    return inn(wall_holes(name, p0, u, (0, 0, 1), w, CEIL - FL, 0.02, [h for h in hs if h[3] > 0], M_PLAST, nrm=nrm))
def shift(hs, du): return [(a_ - du, b_, c_ - du, d_) for a_, b_, c_, d_ in hs]
lining('lin_s', (KIT_X0, IY0, FL), (1, 0, 0), IX1 - KIT_X0, shift(S_HOLES, KIT_X0 - BX0), (0, 1, 0))
lining('lin_n', (KIT_X0, IY1 - 0.02, FL), (1, 0, 0), IX1 - KIT_X0, shift(N_HOLES, KIT_X0 - BX0), (0, 1, 0))
lining('lin_e', (IX1 - 0.02, IY0, FL), (0, 1, 0), IY1 - IY0, shift(E_HOLES, IY0 - BY0), (1, 0, 0))
# west wall of the kitchen (a chimney breast for the range), partitions
inn(wall_holes('kit_w', (KIT_X0 - 0.15, IY0, FL), (0, 1, 0), (0, 0, 1), IY1 - IY0, CEIL - FL, 0.15, [], M_PLAST, nrm=(1, 0, 0)))
RANGE_Y = (IY0 + IY1) / 2 + 0.3
inn(box('breast', (0.5, 2.0, CEIL - FL), (KIT_X0 + 0.25, RANGE_Y, (FL + CEIL) / 2), M_PLAST))
inn(wall_holes('part_k', (LOB_X0, IY0, FL), (0, 1, 0), (0, 0, 1), IY1 - IY0, CEIL - FL, 0.14,
               [(KDOOR_Y - IY0 - KDOOR_W / 2, 0.0, KDOOR_Y - IY0 + KDOOR_W / 2, KDOOR_H)], M_PLAST, nrm=(1, 0, 0)))
inn(wall_holes('part_l', (LOB_X0, LOB_Y0, FL), (1, 0, 0), (0, 0, 1), IX1 - LOB_X0, CEIL - FL, 0.14, [], M_PLAST, nrm=(0, 1, 0)))
# dado boarding round the kitchen and lobby, a skirting
for nm_, sz_, c_ in (('dS', (LOB_X0 - KIT_X0, 0.03, 1.0), ((KIT_X0 + LOB_X0) / 2, IY0 + 0.035, FL + 0.5)),
                     ('dN', (IX1 - KIT_X0, 0.03, 1.0), ((KIT_X0 + IX1) / 2, IY1 - 0.035, FL + 0.5)),
                     ('dLs', (IX1 - LOB_X0, 0.03, 1.0), ((LOB_X0 + IX1) / 2, LOB_Y0 + 0.155, FL + 0.5))):
    inn(box(nm_, sz_, c_, M_DADO)); inn(box(nm_ + 'r', (sz_[0], 0.05, 0.05), (c_[0], c_[1] + (0.01 if c_[1] < 3 else -0.01), FL + 1.02), M_DADO))
for nm_, hs_, p0_, u_, n_ in (('s', S_HOLES, (BX0, BY0 + WT, FOUND), (1, 0, 0), (0, 1, 0)), ('n', N_HOLES, (BX0, BY1 - WT, FOUND), (1, 0, 0), (0, -1, 0))):
    for k, (a_, b_, c_, d_) in enumerate(hs_):
        c = Vector(p0_) + Vector(u_) * ((a_ + c_) / 2) + Vector((0, 0, (b_ + d_) / 2))
        if KIT_X0 < c.x < IX1:                                         # inside: a deep sill board, white shutters folded back
            inn(box(f'isill{nm_}{k}', (c_ - a_ + 0.1, WT * 0.9, 0.04), c + Vector(n_) * (WT * 0.45 - 0.05) - Vector((0, 0, (d_ - b_) / 2 + 0.02)), M_WOOD))
# window glass seen from inside: clear (the exterior dark pane is replaced by clear glass in interior shots)
M_WCLEAR = bpy.data.materials.new('wclear'); M_WCLEAR.use_nodes = True                 # clear glass that lets the light through (no caustics needed)
_gnt = M_WCLEAR.node_tree; _gnt.nodes.remove(_gnt.nodes['Principled BSDF'])
_gtr = _gnt.nodes.new('ShaderNodeBsdfTransparent'); _gtr.inputs['Color'].default_value = (0.92, 0.94, 0.95, 1)
_ggl = _gnt.nodes.new('ShaderNodeBsdfGlossy'); _ggl.inputs['Roughness'].default_value = 0.04
_gmx = _gnt.nodes.new('ShaderNodeMixShader'); _gmx.inputs['Fac'].default_value = 0.1
_gnt.links.new(_gtr.outputs[0], _gmx.inputs[1]); _gnt.links.new(_ggl.outputs[0], _gmx.inputs[2]); _gnt.links.new(_gmx.outputs[0], _gnt.nodes['Material Output'].inputs['Surface'])

# ---- the kitchen: the range in the breast, a kettle; the table and four chairs (one pushed back a little); the dresser with plates; the lamps; the clock
RG = Vector((KIT_X0 + 0.55, RANGE_Y, FL))
inn(box('range', (0.65, 1.25, 0.82), RG + Vector((0, 0, 0.41)), M_CI, bv=0.02))
inn(box('rangetop', (0.72, 1.32, 0.05), RG + Vector((0.02, 0, 0.845)), M_CI, bv=0.01))
for k, dy in enumerate((-0.35, 0.35)):
    inn(box(f'ovendoor{k}', (0.04, 0.48, 0.45), RG + Vector((0.34, dy, 0.42)), M_CI, bv=0.01))
    inn(tube(f'ovenh{k}', [RG + Vector((0.37, dy - 0.15, 0.6)), RG + Vector((0.4, dy - 0.15, 0.6)), RG + Vector((0.4, dy + 0.15, 0.6)), RG + Vector((0.37, dy + 0.15, 0.6))], 0.008, M_STEEL, seg=6))
inn(box('rangerail', (0.03, 1.3, 0.03), RG + Vector((0.4, 0, 0.78)), M_STEEL))
inn(box('rangehood', (0.4, 1.4, 0.15), RG + Vector((0.0, 0, 1.4)), M_CI))
inn(box('mantel', (0.35, 2.1, 0.06), Vector((KIT_X0 + 0.65, RANGE_Y, FL + 1.62)), M_DWOOD))
KETTLE = inn(lathe('kettle', [(0.0, 0.0), (0.13, 0.0), (0.15, 0.06), (0.14, 0.15), (0.09, 0.2), (0.05, 0.21), (0.0, 0.21)], 24, M_CI, None, loc=RG + Vector((0.05, 0.3, 0.87))))
inn(tube('kspout', [RG + Vector((0.18, 0.3, 0.93)), RG + Vector((0.25, 0.3, 1.0)), RG + Vector((0.3, 0.3, 1.04))], 0.018, M_CI, seg=8))
inn(tube('khandle', [RG + Vector((0.05, 0.22, 1.06)), RG + Vector((0.05, 0.3, 1.16)), RG + Vector((0.05, 0.38, 1.06))], 0.01, M_CI, seg=6))
for k, (dx, dy) in enumerate(((0.0, -0.3), (-0.05, 0.05))):            # pans
    inn(lathe(f'pan{k}', [(0.0, 0.0), (0.12, 0.0), (0.13, 0.1), (0.0, 0.1)], 20, M_CI, None, loc=RG + Vector((dx, dy, 0.87))))
TB = Vector((-4.4, 2.0, FL))                                           # table
inn(box('tabletop', (1.7, 0.95, 0.05), TB + Vector((0, 0, 0.75)), M_SCRUB, bv=0.008))
inn(box('apron', (1.55, 0.8, 0.1), TB + Vector((0, 0, 0.67)), M_WOOD))
for sx in (-1, 1):
    for sy in (-1, 1): inn(lathe(f'tleg{sx}{sy}', [(0.035, 0.0), (0.03, 0.55), (0.04, 0.62), (0.04, 0.72), (0.0, 0.72)], 10, M_WOOD, None, loc=TB + Vector((sx * 0.75, sy * 0.38, 0))))
def chair(nm_, p, a_, m_):
    c = empty(nm_, loc=p); c.rotation_euler = (0, 0, a_); inn(c)
    inn(box(nm_ + 'seat', (0.42, 0.4, 0.04), (0, 0, 0.45), m_, parent=c, bv=0.006))
    for sx in (-1, 1):
        for sy in (-1, 1): inn(tube(nm_ + f'l{sx}{sy}', [(sx * 0.18, sy * 0.17, 0.0), (sx * 0.18, sy * 0.17, 0.45)], 0.018, m_, parent=c, seg=8))
        inn(tube(nm_ + f'b{sx}', [(sx * 0.18, 0.18, 0.45), (sx * 0.19, 0.21, 0.92)], 0.017, m_, parent=c, seg=8))
    for zz in (0.62, 0.78, 0.9): inn(box(nm_ + f'rl{zz}', (0.38, 0.025, 0.04 if zz < 0.9 else 0.07), (0, 0.19 + (zz - 0.45) * 0.06, zz), m_, parent=c))
    return c
CHAIRS = [chair('ch0', TB + Vector((-0.45, -0.72, 0)), R(180) + R(4), M_WOOD), chair('ch1', TB + Vector((0.45, -0.72, 0)), R(180) - R(3), M_WOOD),
          chair('ch2', TB + Vector((-0.4, 0.72, 0)), R(2), M_WOOD), chair('ch3', TB + Vector((1.25, 0.15, 0)), R(-75), M_WOOD)]   # ch3: pushed back, turned
# on the table: three plates stacked, cups upside down on their saucers, a bread board, a teapot -- laid away tidily
def plate(nm_, p, r_=0.12):
    return inn(lathe(nm_, [(0.0, 0.0), (r_ * 0.6, 0.0), (r_ * 0.65, 0.004), (r_, 0.018), (r_ * 0.98, 0.021), (r_ * 0.62, 0.01), (0.0, 0.012)], 32, M_CROCK, None, loc=p))
for k in range(4): plate(f'pl{k}', TB + Vector((-0.45, 0.05, 0.775 + 0.014 * k)))
for k in range(3):
    p = TB + Vector((0.15 + 0.2 * k, 0.18, 0.775)); plate(f'sc{k}', p, 0.075)
    inn(lathe(f'cup{k}', [(0.0, 0.07), (0.045, 0.07), (0.05, 0.03), (0.038, 0.0), (0.0, 0.0)], 20, M_CROCK, None, loc=p + Vector((0, 0, 0.012))))
inn(box('breadbd', (0.36, 0.24, 0.025), TB + Vector((0.4, -0.2, 0.787)), M_SCRUB, bv=0.005))
inn(lathe('teapot', [(0.0, 0.0), (0.07, 0.0), (0.1, 0.05), (0.095, 0.12), (0.06, 0.15), (0.03, 0.16), (0.035, 0.18), (0.0, 0.185)], 24, M_BLUE, None, loc=TB + Vector((-0.05, -0.15, 0.775))))
inn(tube('tpspout', [TB + Vector((0.04, -0.15, 0.82)), TB + Vector((0.12, -0.15, 0.88)), TB + Vector((0.16, -0.15, 0.92))], 0.012, M_BLUE, seg=8))
# the dresser on the north wall: base cupboard, a rack of plates on edge, cups on hooks
DR = Vector((-4.6, IY1 - 0.26, FL))
inn(box('drbase', (1.6, 0.5, 0.85), DR + Vector((0, 0, 0.425)), M_DWOOD, bv=0.01))
inn(box('drtop', (1.66, 0.55, 0.04), DR + Vector((0, 0, 0.87)), M_DWOOD))
inn(box('drback', (1.6, 0.04, 1.2), DR + Vector((0, 0.2, 1.5)), M_DWOOD))
for zz in (1.15, 1.5, 1.85): inn(box(f'drsh{zz}', (1.6, 0.25, 0.03), DR + Vector((0, 0.08, zz)), M_DWOOD))
for k, zz in enumerate((1.15, 1.5)):
    for j in range(7):
        pl = plate(f'dp{k}{j}', DR + Vector((-0.66 + 0.22 * j, 0.14, zz + 0.12)), 0.11); pl.rotation_euler = (R(-78), 0, 0)
for j in range(6):
    inn(lathe(f'hcup{j}', [(0.0, 0.0), (0.04, 0.0), (0.05, 0.04), (0.045, 0.07), (0.0, 0.07)], 16, M_CROCK if j % 2 else M_BLUE, None, loc=DR + Vector((-0.6 + 0.24 * j, 0.0, 1.78))))
# the lamps: two brass lamps on the end of the dresser top, trimmed and ready (the station's spare lamps), and a folded cloth
LAMPS = []
for k, dx in enumerate((0.45, 0.7)):
    try:
        lp = P.place('ph:Lantern_01', loc=DR + Vector((dx, -0.08, 0.89)), rot_deg=20 + 40 * k, height=0.36, name=f'lamp{k}'); LAMPS.append(lp); inn(lp)
        for ch_ in lp.children_recursive: inn(ch_)
    except Exception as e_: print('lamp skipped', e_)
inn(box('cloth', (0.25, 0.18, 0.02), DR + Vector((0.15, -0.05, 0.9)), mat('cloth', (0.75, 0.72, 0.65), 0.95, sheen=0.5)))
# the clock: a plain round wall clock over the dresser
CLK = DR + Vector((0.0, 0.17, 2.35))
inn(lathe('clockcase', [(0.0, 0.0), (0.2, 0.0), (0.21, 0.05), (0.2, 0.07), (0.0, 0.07)], 32, M_DWOOD, None, loc=CLK)); bpy.data.objects['clockcase'].rotation_euler = (R(90), 0, 0)
inn(prim('cylinder', 'clockface', mat('dial', (0.9, 0.88, 0.8), 0.4), loc=CLK + Vector((0, -0.071, 0)), rot=(R(90), 0, 0), vertices=32, radius=0.17, depth=0.004))
for k in range(12):
    a_ = 2 * math.pi * k / 12
    inn(box(f'tick{k}', (0.008, 0.003, 0.03), CLK + Vector((0.15 * math.sin(a_), -0.075, 0.15 * math.cos(a_))), M_CI, rot=(0, -a_, 0)))
HANDH = inn(box('handh', (0.012, 0.003, 0.09), CLK + Vector((0, -0.078, 0.035)), M_CI)); HANDM = inn(box('handm', (0.008, 0.003, 0.13), CLK + Vector((0, -0.08, 0.055)), M_CI))
HANDH.rotation_euler = (0, R(-130), 0); HANDM.rotation_euler = (0, R(40), 0)
# a rag rug by the range, a bucket and a coal scuttle
inn(box('rug', (1.2, 0.8, 0.012), RG + Vector((0.95, 0, 0.006)), noisy(mat('rug', (0.16, 0.07, 0.05), 0.95), 60.0, 0.4, 0.05)))
try:
    bk = P.place('ph:wooden_bucket_01', loc=Vector((KIT_X0 + 0.45, IY0 + 0.55, FL)), rot_deg=30, height=0.32, name='bucket'); inn(bk)
    for ch_ in bk.children_recursive: inn(ch_)
except Exception as e_: print('bucket skipped', e_)

# ---- the lobby: the peg rail on the north wall (right of the door as you come in): three turned pegs; the coat on the third. A bench below.
PEG_Y = IY1 - 0.02; PEG_Z = FL + 1.72
inn(box('pegrail', (1.5, 0.03, 0.12), Vector((-0.45, PEG_Y - 0.015, PEG_Z)), M_DWOOD, bv=0.005))
PEGS = [Vector((-1.0 + 0.45 * k, PEG_Y - 0.03, PEG_Z)) for k in range(3)]
for k, p in enumerate(PEGS):
    pg = inn(lathe(f'peg{k}', [(0.0, 0.0), (0.016, 0.0), (0.012, 0.06), (0.022, 0.085), (0.0, 0.095)], 12, M_DWOOD, None, loc=p)); pg.rotation_euler = (R(-100), 0, 0)
inn(box('bench', (1.4, 0.38, 0.04), Vector((-0.45, IY1 - 0.24, FL + 0.44)), M_DWOOD))
for sx in (-1, 1): inn(box(f'benchend{sx}', (0.04, 0.36, 0.44), Vector((-0.45 + sx * 0.66, IY1 - 0.24, FL + 0.22)), M_DWOOD))
for k, dx in enumerate((-0.15, 0.05)):                                  # one pair of indoor shoes under the bench
    sh = inn(prim('uv_sphere', f'shoe{k}', mat(f'shoe{k}', (0.05, 0.035, 0.025), 0.45, coat=0.3), loc=Vector((-0.2 + dx, IY1 - 0.3, FL + 0.04)), segments=16, ring_count=8, radius=1.0))
    sh.scale = (0.05, 0.13, 0.045)
# light: daylight through the windows and the open door (portals help Cycles find it), a soft bounce
PORTALS = []
for nm_, c, n, w, h, u in WIN:
    if KIT_X0 - 0.5 < c.x < IX1 + 1 and (abs(n.y) > 0.5):
        lt = bpy.data.lights.new('pt' + nm_, 'AREA'); lt.shape = 'RECTANGLE'; lt.size = w; lt.size_y = h; lt.cycles.is_portal = True
        o = bpy.data.objects.new('pt' + nm_, lt); S.collection.objects.link(o); o.location = c - n * 0.05
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (n).to_track_quat('Z', 'Y'); PORTALS.append(o); inn(o)
WINLT = []                                                             # the grey sky through each window, as a soft light just outside it
for nm_, c, n, w, h, u in WIN:
    if KIT_X0 - 0.5 < c.x < IX1 + 1 and abs(n.y) > 0.5:
        WINLT.append(inn(light_at('wl' + nm_, 'AREA', c + n * 0.6, c - n, 260.0, (0.82, 0.88, 1.0), max(w, h) * 1.3)))
DOORLT = inn(light_at('doorlt', 'AREA', Vector((BX1 + 1.2, DOOR_Y, G0 + 1.3)), Vector((BX1 - 2, DOOR_Y, G0 + 1.0)), 220.0, (0.82, 0.88, 1.0), 1.8))
for l_ in WINLT + [DOORLT]: l_.visible_camera = False; l_.visible_glossy = False
PEGLT = inn(light_at('peglt', 'AREA', Vector((0.9, IY1 - 1.3, FL + 2.3)), Vector((-0.6, IY1, FL + 1.3)), 45.0, (0.85, 0.9, 1.0), 0.9))   # soft daylight from the open door onto the pegs
PEGLT.visible_camera = False; PEGLT.visible_glossy = False
INFILL = light_at('infill', 'AREA', Vector((-4.2, 2.0, CEIL - 0.1)), Vector((-4.2, 2.0, FL)), 30.0, (0.85, 0.9, 1.0), 3.0); inn(INFILL)
INFILL.visible_camera = False
print('inside built', len(INSIDE))

# ================================================================ the log and the slate. The keepers' log lies open on the kitchen table: the last page is headed
# 13th December 1900 (the last log entries, NRS), a few lines of ink, then nothing. The slate hangs on the north wall by the dresser: the 15th,
# 9 a.m., and the words Muirhead quoted from it ("the lamp was cleaned. The fountain full. Blinds on the windows etc."). Fonts: OFL (assets/).
F_INK = bpy.data.fonts.load(asset('CrimsonPro-Italic.ttf')); F_CHALK = bpy.data.fonts.load(asset('NothingYouCouldDo-Regular.ttf'))
M_PAGE = noisy(mat('page', (0.78, 0.72, 0.58), 0.75), 30.0, 0.12, 0.05)
M_INK = mat('ink', (0.03, 0.025, 0.04), 0.4)
M_LCOVER = noisy(mat('logcover', (0.12, 0.05, 0.035), 0.55, coat=0.2), 25.0, 0.2, 0.1)
M_SLATE = noisy(mat('slate', (0.035, 0.04, 0.045), 0.7), 18.0, 0.25, 0.15)
M_CHALK = mat('chalk', (0.75, 0.75, 0.72), 0.9)
M_RULE = mat('rule', (0.35, 0.42, 0.55), 0.6)
def words(nm_, txt, font, size, loc, rot, m_, parent=None, sp=1.0):
    cu = bpy.data.curves.new(nm_, 'FONT'); cu.body = txt; cu.font = font; cu.size = size; cu.space_line = sp; cu.align_x = 'LEFT'
    o = bpy.data.objects.new(nm_, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m_)
    if parent: o.parent = parent
    return o
# ---- the log book, open, spine along x; page space: x across the spread, y down the page (towards you), z up
LOGB = empty('logbook', loc=TB + Vector((-0.5, -0.28, 0.777))); LOGB.rotation_euler = (0, 0, R(-6)); inn(LOGB)
PW, PH = 0.21, 0.3
def _page(nm_, sg):
    vs = []; fs = []; nu, nv = 14, 6
    for j in range(nv + 1):
        for i in range(nu + 1):
            x = sg * PW * i / nu; y = (j / nv - 0.5) * PH; z = 0.012 + 0.018 * math.sin(math.pi * min(i / nu * 1.6, 1.0)) * (1 - 0.6 * i / nu)   # pages curl up from the spine
            vs.append((x, y, z))
    for j in range(nv):
        for i in range(nu): a0 = j * (nu + 1) + i; fs.append((a0, a0 + 1, a0 + nu + 2, a0 + nu + 1) if sg > 0 else (a0, a0 + nu + 1, a0 + nu + 2, a0 + 1))
    return inn(mesh(nm_, vs, fs, M_PAGE, LOGB))
_page('pageL', -1); _page('pageR', 1)
inn(box('logcov', (2 * PW + 0.03, PH + 0.03, 0.01), (0, 0, 0.004), M_LCOVER, parent=LOGB))
for k in range(4): inn(box(f'logleaf{k}', (2 * PW - 0.01, PH - 0.006, 0.0025), (0, 0, 0.011 - 0.002 * k), M_PAGE, parent=LOGB))   # page edges
def pz(x): return 0.012 + 0.018 * math.sin(math.pi * min(abs(x) / PW * 1.6, 1.0)) * (1 - 0.6 * abs(x) / PW) + 0.0012
for k in range(13):                                                     # faint ruled lines on the right-hand page
    y = PH / 2 - 0.035 - k * 0.019
    inn(tube(f'lrule{k}', [(0.012 + PW * s_, -y, pz(0.012 + PW * s_)) for s_ in np.linspace(0.0, 0.9, 8)], 0.00035, M_RULE, LOGB, seg=4))
# left page: earlier days, full (handwriting too small to read: wavy ink strokes); right page: the 13th, three lines, then blank
_rs2 = np.random.RandomState(13)
def scribble(nm_, x0, x1, y, side):
    pts = []; n = int((x1 - x0) / 0.004)
    for i in range(n):
        x = x0 + (x1 - x0) * i / n; pts.append((side * x, y + 0.0016 * math.sin(i * 2.3 + _rs2.rand() * 3) + 0.0009 * _rs2.randn(), pz(x) + 0.0003))
    inn(tube(nm_, pts, 0.00045, M_INK, LOGB, seg=4))
for k in range(12):
    y = PH / 2 - 0.035 - k * 0.019; xs = 0.02; xe = PW * (0.55 + 0.35 * _rs2.rand())
    scribble(f'lscL{k}', xs, xe, y, -1)
words('logdate', '13th December 1900', F_INK, 0.017, (0.022, PH / 2 - 0.03, 0.0325), (0, 0, 0), M_INK, LOGB)   # above the page curl (it sank into it); inn(bpy.data.objects['logdate'])
for k in range(3):
    y = PH / 2 - 0.035 - (k + 1) * 0.019; scribble(f'lscR{k}', 0.02, PW * (0.8 - 0.15 * k), y, 1)
# ---- the slate on the north wall, right of the dresser
SLATE_P = Vector((-2.85, IY1 - 0.035, FL + 1.42))                   # plain wall between the last kitchen window and the lobby partition
SLATE = empty('slate', loc=SLATE_P); SLATE.rotation_euler = (R(90), R(1.5), 0); inn(SLATE)  # slate space: x across, y up, z out of the wall (towards -y world)
inn(box('slateboard', (0.44, 0.32, 0.012), (0, 0, 0), M_SLATE, parent=SLATE))
for nm_, sz, lc in (('sfT', (0.5, 0.035, 0.022), (0, 0.178, 0)), ('sfB', (0.5, 0.035, 0.022), (0, -0.178, 0)), ('sfL', (0.035, 0.32, 0.022), (-0.235, 0, 0)), ('sfR', (0.035, 0.32, 0.022), (0.235, 0, 0))):
    inn(box(nm_, sz, lc, M_DWOOD, parent=SLATE))
inn(tube('slatecord', [(-0.15, 0.19, 0.0), (0.0, 0.29, 0.003), (0.15, 0.19, 0.0)], 0.0025, M_ROPE if 'M_ROPE' in globals() else M_DWOOD, SLATE, seg=6))
_sl = words('slatetxt', '15th Dec.   9 a.m.\nBar.  ~~~   Ther.  ~~\nWind  ~~~~\nLamp cleaned.\nFountain full.\nBlinds on windows', F_CHALK, 0.028,
            (-0.195, 0.12, 0.0075), (0, 0, 0), M_CHALK, SLATE, sp=1.05); inn(_sl)
inn(box('chalkstick', (0.05, 0.009, 0.009), (0.12, -0.19, 0.012), M_CHALK, parent=SLATE))
inn(box('chalkledge', (0.46, 0.03, 0.012), (0, -0.2, 0.012), M_DWOOD, parent=SLATE))

# ================================================================ the coat: one ordinary man's jacket (brown herringbone tweed, horn buttons) hanging by its
# collar loop on the third peg. Built as a loft (the body), two hanging sleeves, collar, lapels, a button stand and pocket flaps. A faint draft sways it.
M_TWEED = mat('tweed', (0.12, 0.085, 0.06), 0.95, sheen=0.3)
_cn = M_TWEED.node_tree; _cb = bsdf(M_TWEED); _ctc = coord(_cn, 'Object')
_csx = sepz(_cn, _ctc)
_hb = math_(_cn, 'SIGN', math_(_cn, 'SINE', math_(_cn, 'MULTIPLY', _csx.outputs['X'], 2 * math.pi / 0.03)))       # herringbone: diagonal twill that flips every 15 mm
_diag = math_(_cn, 'ADD', math_(_cn, 'MULTIPLY', _csx.outputs['X'], _hb), _csx.outputs['Z'])
_tw = math_(_cn, 'ABSOLUTE', math_(_cn, 'SINE', math_(_cn, 'MULTIPLY', _diag, 2 * math.pi / 0.006)))
_fl = tnoise(_cn, _ctc, 90.0, 4.0, 0.0); _fl2 = tnoise(_cn, _ctc, 6.0, 3.0, 0.0)
_tc = mixc(_cn, _tw, (0.022, 0.016, 0.012), (0.06, 0.043, 0.03))
_tc = mixc(_cn, math_(_cn, 'MULTIPLY', ramp_v(_cn, _fl, 0.66, 0.74), 0.5), _tc, (0.1, 0.075, 0.055))                      # flecks
_tc = mixc(_cn, math_(_cn, 'MULTIPLY', ramp_v(_cn, _fl2, 0.3, 0.7), 0.5), _tc, (0.05, 0.036, 0.026))                    # wear and shading
_cn.links.new(_tc, _cb.inputs['Base Color']); _cb.inputs['Sheen Tint'].default_value = (0.6, 0.5, 0.4, 1)
_tc = mixc(_cn, math_(_cn, 'MULTIPLY', _tw, 0.6), _tc, (0.085, 0.064, 0.046))               # the twill catches the light
_cn.links.new(_tc, _cb.inputs['Base Color'])
_wm = _cn.nodes.new('ShaderNodeMapping'); _wm.inputs['Scale'].default_value = (1.0, 1.0, 0.18); _cn.links.new(_ctc, _wm.inputs['Vector'])
_wr = tnoise(_cn, _wm.outputs[0], 28.0, 5.0, 0.8)                                             # creases: long soft wrinkles hanging down
_cbm = _cn.nodes.new('ShaderNodeBump'); _cbm.inputs['Strength'].default_value = 0.45; _cbm.inputs['Distance'].default_value = 0.0015
_cn.links.new(math_(_cn, 'ADD', math_(_cn, 'ADD', _tw, math_(_cn, 'MULTIPLY', _fl, 0.5)), math_(_cn, 'MULTIPLY', _wr, 1.6)), _cbm.inputs['Height']); _cn.links.new(_cbm.outputs['Normal'], _cb.inputs['Normal'])
M_LINING = mat('lining', (0.22, 0.17, 0.12), 0.5, sheen=0.3)
M_HORN = mat('horn', (0.05, 0.035, 0.025), 0.3, coat=0.5)

COAT = empty('coat', loc=PEGS[2] + Vector((0.0, -0.085, 0.01))); COAT.rotation_euler = (0, 0, math.pi); inn(COAT)
CL = 0.84                                                                  # length from the loop to the hem
def c_z(v): return -0.03 - v * CL
def c_w(v): return 0.045 + 0.225 * sm(min(v / 0.16, 1.0)) + 0.02 * v
def c_back(v): return lerp(0.03, -0.075, sm(min(v / 0.35, 1.0)))          # local y: towards the wall is negative (the back lies on the wall)
def c_depth(v): return lerp(0.035, 0.15, sm(min(v / 0.4, 1.0)))
def c_fold(u, v): return (0.022 * math.sin(u * math.pi * 2.6 + 0.6) + 0.012 * math.sin(u * math.pi * 5.3 + 1.7) + 0.006 * math.sin(u * math.pi * 9.1 + v * 4)) * sm(min(v / 0.45, 1.0))
NV_, NU_ = 70, 40
def _coat_body():
    vs = []; fs = []
    for i in range(NV_ + 1):
        v = i / NV_; z = c_z(v); w = c_w(v); yb = c_back(v); d = c_depth(v)
        ring = []
        for j in range(NU_):                                               # front, left to right
            u = -1 + 2 * j / (NU_ - 1); x = u * w * (1 - 0.04 * math.sin(v * 9 + u))
            yf = yb + d * (1 - abs(u) ** 2.6) ** 0.5 + c_fold(u, v) + 0.006 * math.sin(v * 31 + u * 4) * v
            ring.append((x, yf, z + 0.008 * math.sin(u * 7) * v ** 2))
        for j in range(NU_):                                               # back, right to left (flat on the wall, a little hang)
            u = 1 - 2 * j / (NU_ - 1); x = u * w
            ring.append((x, yb - 0.006 * (1 - u * u), z))
        vs += ring
    M = 2 * NU_
    for i in range(NV_):
        for j in range(M): j2 = (j + 1) % M; fs.append((i * M + j, i * M + j2, (i + 1) * M + j2, (i + 1) * M + j))
    o = mesh('coatbody', vs, fs, M_TWEED, COAT); o.data.materials.append(M_LINING)
    sl = o.modifiers.new('thick', 'SOLIDIFY'); sl.thickness = 0.006; sl.offset = -1.0
    subsurf(o, 1); return o
inn(_coat_body())
def _sleeve(sg):
    pts = []; n = 18
    for k in range(n + 1):
        s = k / n; v = 0.13 + 0.68 * s
        x = sg * (c_w(0.16) + 0.015 - 0.03 * s + 0.01 * math.sin(s * 5)); y = c_back(v) + c_depth(v) * 0.55 + 0.05 * s + 0.012 * math.sin(s * 7)
        pts.append((x, y, c_z(v) + 0.02))
    o = tube(f'sleeve{sg}', pts, lambda s: 0.068 - 0.014 * s + 0.004 * math.sin(s * 23), M_TWEED, COAT, seg=20, caps=False)
    o.data.materials.append(M_LINING); sl = o.modifiers.new('thick', 'SOLIDIFY'); sl.thickness = 0.005; sl.offset = 1.0; subsurf(o, 1)
    return o
SLEEVES = [inn(_sleeve(-1)), inn(_sleeve(1))]
for sg in (-1, 1):                                                         # cuff buttons near each sleeve end
    for j in range(3):
        v = 0.13 + 0.68 * (0.92 - 0.03 * j); x = sg * (c_w(0.16) + 0.015 - 0.03 * 0.92 + 0.01 * math.sin(0.92 * 5)); y = c_back(v) + c_depth(v) * 0.55 + 0.05 * 0.92 + 0.06
        inn(prim('cylinder', f'cuffbtn{sg}{j}', M_HORN, COAT, loc=(x, y, c_z(v) + 0.02), rot=(R(90), 0, 0), vertices=12, radius=0.007, depth=0.004))
# collar and lapels: ONE continuous piece (the old tube collar and flat lapel flaps left holes where they met). Two splines run round the
# neckline -- the roll line (inner edge) and the outer edge -- from the top button up the left front, round the back of the neck and down the
# right; the piece is lofted between them with a rounded roll in the middle, laid on the body surface, with a notch where lapel meets collar.
def yF(x, v): return c_back(v) + c_depth(v) * max(0.0, 1 - abs(x / c_w(v)) ** 2.6) ** 0.5 + c_fold(x / c_w(v), v)
def _cr(pts, n):
    """Catmull-Rom through pts, n samples"""
    P_ = [Vector(pts[0])] + [Vector(p_) for p_ in pts] + [Vector(pts[-1])]; out = []
    for i in range(n):
        s_ = i / (n - 1) * (len(pts) - 1); j = min(int(s_), len(pts) - 2); t_ = s_ - j
        p0, p1, p2, p3 = P_[j], P_[j + 1], P_[j + 2], P_[j + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t_ ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t_ ** 3))
    return out
_IN = [(0.013, 0.37, 0.006), (0.024, 0.26, 0.01), (0.04, 0.15, 0.014), (0.048, 0.105, 0.016), (0.053, 0.08, 0.017), (0.058, 0.05, 0.016)]
_OUT = [(0.017, 0.37, 0.004), (0.092, 0.24, 0.005), (0.104, 0.135, 0.006), (0.074, 0.108, 0.007), (0.094, 0.08, 0.006), (0.092, 0.045, 0.006)]
def _side(spec, sg): return [(sg * x, yF(sg * x, v) + lift, c_z(v)) for x, v, lift in spec]
_bi = (0.0, c_back(0.0) + 0.016, c_z(0.0) + 0.012); _bo = (0.0, c_back(0.02) + 0.004, c_z(0.045))
_sbi = (0.048, c_back(0.01) + 0.02, c_z(0.02)); _sbo = (0.085, c_back(0.03) + 0.012, c_z(0.05))    # round the side of the neck
CIN = _cr(_side(_IN, -1) + [(-_sbi[0], _sbi[1], _sbi[2]), _bi, _sbi] + _side(_IN[::-1], 1), 90)
COUT = _cr(_side(_OUT, -1) + [(-_sbo[0], _sbo[1], _sbo[2]), _bo, _sbo] + _side(_OUT[::-1], 1), 90)
def _collar():
    vs = []; fs = []; NC = 5
    for i, (pi_, po_) in enumerate(zip(CIN, COUT)):
        nrm = Vector((0, 1, 0.35)).normalized(); wdt = (po_ - pi_).length
        for j in range(NC + 1):
            k_ = j / NC; p_ = pi_.lerp(po_, k_) + nrm * (0.011 * math.sin(math.pi * k_) ** 0.7 * min(1.0, wdt / 0.03))   # the roll: a soft rounded fold
            vs.append(tuple(p_))
    for i in range(len(CIN) - 1):
        for j in range(NC): a0 = i * (NC + 1) + j; fs.append((a0, a0 + 1, a0 + NC + 2, a0 + NC + 1))
    o = mesh('collar', vs, fs, M_TWEED, COAT); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.004; sl.offset = -1.0; subsurf(o, 1); return o
inn(_collar())
inn(tube('collarstitch', [p_.lerp(q_, 0.82) + Vector((0, 0.0045, 0.002)) for p_, q_ in zip(CIN[3:-3], COUT[3:-3])], 0.0014, mat('thread', (0.2, 0.155, 0.11), 0.8), COAT, seg=4))   # top-stitching near the edge
# (no piping cord on the roll line: it read as a rope loop)
# the neck opening is closed with lining (it showed through as a hole), and a buttonhole in the left lapel
_nk = [Vector((0.05 * math.cos(a_), c_back(0.015) + 0.022 + 0.016 * math.sin(a_), c_z(0.012))) for a_ in np.linspace(0, 2 * math.pi, 25)[:-1]]
inn(mesh('neckfill', [tuple(p_) for p_ in _nk] + [(0.0, c_back(0.015) + 0.02, c_z(0.02))], [(i, (i + 1) % 24, 24) for i in range(24)], M_LINING, COAT))
_bh = Vector((-0.07, yF(-0.07, 0.16) + 0.012, c_z(0.16)))
inn(tube('lapelhole', [_bh + Vector((-0.009, 0, 0.003)), _bh + Vector((0.009, 0, -0.003))], 0.0016, mat('bhole', (0.03, 0.022, 0.016), 0.9), COAT, seg=5))
# a breast welt pocket on the left, and three small cuff buttons on each sleeve
_bp = Vector((-0.12, yF(-0.12, 0.3) + 0.004, c_z(0.3)))
inn(box('breastwelt', (0.1, 0.006, 0.018), _bp, M_TWEED, parent=COAT, bv=0.002, rot=(0, R(-6), 0)))
inn(tube('placket', [(0.0, c_back(v) + c_depth(v) + 0.006, c_z(v)) for v in np.linspace(0.34, 0.99, 12)], 0.012, M_TWEED, COAT, seg=8))
BUTTONS = []
for k, v in enumerate((0.38, 0.5, 0.62, 0.74)):
    b_ = prim('cylinder', f'button{k}', M_HORN, COAT, loc=(0.035, c_back(v) + c_depth(v) + 0.017, c_z(v)), rot=(R(90), 0, 0), vertices=16, radius=0.012, depth=0.006); BUTTONS.append(inn(b_))
for sg in (-1, 1):
    v = 0.66; inn(box(f'pocket{sg}', (0.15, 0.012, 0.05), (sg * 0.13, c_back(v) + c_depth(v) * 0.9 + 0.012, c_z(v)), M_TWEED, parent=COAT, bv=0.004))
inn(tube('hangloop', [(-0.02, c_back(0.0) - 0.01, -0.035), (-0.012, c_back(0.0) + 0.0, 0.02), (0.012, c_back(0.0) + 0.0, 0.02), (0.02, c_back(0.0) - 0.01, -0.035)], 0.004, M_LINING, COAT, seg=6))
def coat_draft(t, k=1.0):
    COAT.rotation_euler = (R(0.5) * math.sin(t * 0.8) * k, R(0.7) * math.sin(t * 0.55 + 1.0) * k, math.pi + R(0.6) * math.sin(t * 0.43) * k)
    for j, sv in enumerate(SLEEVES): sv.rotation_euler = (R(1.2) * math.sin(t * 0.9 + j * 1.7) * k, 0, 0)

# ================================================================ the relief boat: a tarred clinker-built rowing boat from the tender. You sit in the bow; the
# stem post, the gunwales, a thwart and a coil of rope are in the bottom of the frame.
M_HULL = pbr('ph:weathered_plank_siding', 1.6, 'hull', tint=(0.2, 0.17, 0.14), bump=1.2, boxp=True, rough_add=-0.15)
M_HULLIN = pbr('ph:rough_wood', 1.3, 'hullin', tint=(0.42, 0.33, 0.24), bump=0.8, boxp=True)
M_ROPE = pbr('ph:Rope001', 9.0, 'rope', tint=(0.55, 0.48, 0.38), bump=1.0, boxp=True) if True else None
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

# ================================================================ the west landing after the storm: the iron railing along the sea edge torn and twisted, the
# crane's rail bent, a stone block of over a ton torn out of the lip and thrown up onto the platform, broken masonry. Spray bursts off the rocks below.
WEST = []
def wst(o): WEST.append(o); return o
X_EDGE = XW - 3.3                                                       # the railing line (seaward edge of the platform)
RY0, RY1 = -6.2, 2.2
TWIST = (-3.2, 0.8)                                                     # the stretch the sea tore up
def rail_pt(y, zz, twisted=True):
    """the railing line at y, height zz; in the torn stretch it is bent inland and down, kinked"""
    p = Vector((X_EDGE, y, WL_Z + zz))
    if twisted and TWIST[0] < y < TWIST[1]:
        k = math.sin(math.pi * (y - TWIST[0]) / (TWIST[1] - TWIST[0]))
        p += Vector((0.9 * k * (zz / 1.05) + 0.25 * k * math.sin(y * 7.0), 0.18 * k * math.sin(y * 5.3 + zz), -0.45 * k * (zz / 1.05) - 0.12 * k * abs(math.sin(y * 3.1))))
    return p
for zz, nm_ in ((0.55, 'lo'), (1.05, 'hi')):
    ys = list(np.linspace(RY0, RY1, 60))
    if nm_ == 'hi':                                                     # the top rail is snapped in the middle of the torn stretch
        a_ = [y for y in ys if y < -1.4]; b_ = [y for y in ys if y > -0.9]
        wst(tube('rail' + nm_ + 'a', [rail_pt(y, zz) for y in a_] + [rail_pt(-1.4, zz) + Vector((0.35, 0.1, -0.25))], 0.022, M_RUST, seg=8))
        wst(tube('rail' + nm_ + 'b', [rail_pt(-0.9, zz) + Vector((0.5, -0.15, -0.5))] + [rail_pt(y, zz) for y in b_], 0.022, M_RUST, seg=8))
    else: wst(tube('rail' + nm_, [rail_pt(y, zz) for y in ys], 0.02, M_RUST, seg=8))
for k, y in enumerate(np.linspace(RY0, RY1, 8)):
    wst(tube(f'rpost{k}', [rail_pt(y, 0.0, False)] + [rail_pt(y, zz) for zz in (0.3, 0.55, 0.8, 1.05)], 0.028, M_RUST, seg=8))
    wst(box(f'rfoot{k}', (0.18, 0.18, 0.06), rail_pt(y, 0.0, False) + Vector((0, 0, 0.03)), M_RUST))
# where the life buoy hung: its lashing on the top rail, snapped, the frayed ends blowing (the buoy itself torn away, 110 ft above the sea)
BUOY_ROPE = rail_pt(1.75, 1.05, False)
wst(tube('buoyknot', [BUOY_ROPE + Vector((0.035 * math.cos(a_), 0.012 * math.sin(a_ * 3), 0.035 * math.sin(a_))) for a_ in np.linspace(0, 4 * math.pi, 30)], 0.009, M_ROPE, seg=6))
BUOY_ENDS = []
for j in range(4):
    BUOY_ENDS.append(wst(tube(f'buoyend{j}', [BUOY_ROPE + Vector((0.0, 0.01 * j, -0.03)), BUOY_ROPE + Vector((-0.04 - 0.02 * j, 0.03 * j - 0.03, -0.14)), BUOY_ROPE + Vector((-0.07 - 0.03 * j, 0.05 * j - 0.06, -0.24 - 0.03 * j))],
                         0.006 - 0.001 * j, M_ROPE, seg=5)))
# the crane platform's rail: a square round the plinth, one side bent over flat
for k, (a_, b_) in enumerate(((Vector((-1.25, -1.25)), Vector((1.25, -1.25))), (Vector((1.25, -1.25)), Vector((1.25, 1.25))), (Vector((1.25, 1.25)), Vector((-1.25, 1.25))),
                               (Vector((-1.25, 1.25)), Vector((-1.25, -1.25))))):
    pts = []
    for s in np.linspace(0, 1, 14):
        q = a_.lerp(b_, s); z_ = 0.95; off = Vector((0, 0, 0))
        if k == 3: off = Vector((-0.55 * math.sin(math.pi * s), 0.1 * math.sin(s * 9), -0.6 * math.sin(math.pi * s)))
        pts.append(CRANE + Vector((q.x, q.y, 0.55 + z_)) + off)
    wst(tube(f'crail{k}', pts, 0.02, M_RUST, seg=8))
    wst(tube(f'cpost{k}', [CRANE + Vector((a_.x, a_.y, 0.55)), CRANE + Vector((a_.x, a_.y, 1.5))], 0.025, M_RUST, seg=6))
# the block: torn out of the lip (a raw pale socket left behind) and thrown up onto the platform, tilted, its edge chipped
M_RAW = haze(noisy(mat('rawstone', (0.26, 0.25, 0.23), 0.85), 9.0, 0.3, 0.1))
SOCKET = Vector((X_EDGE - 0.1, -1.6, WL_Z))
wst(box('socket', (0.85, 1.25, 0.66), SOCKET + Vector((0.0, 0.0, -0.32)), mat('sockdark', (0.07, 0.072, 0.07), 0.5)))
for k, (dx, dy) in enumerate(((0.45, 0.0), (0.0, 0.66), (0.0, -0.66))):
    wst(box(f'sockface{k}', (0.06 if dx else 0.85, 1.25 if dx else 0.06, 0.6), SOCKET + Vector((dx, dy, -0.3)), M_RAW))
BLOCK = wst(box('block', (1.15, 0.8, 0.66), Vector((XW - 0.9, -1.0, WL_Z + 0.3)), M_DRESS, bv=0.03, rot=(R(9), R(-6), R(28))))
for v in BLOCK.data.vertices: v.co += Vector((mnoise.noise(v.co * 3.0) * 0.04, mnoise.noise(v.co * 3.0 + Vector((5, 0, 0))) * 0.04, mnoise.noise(v.co * 3.0 + Vector((0, 9, 0))) * 0.03))
wst(box('blockscar', (0.6, 0.02, 0.4), Vector((XW - 0.9, -1.0, WL_Z + 0.3)) + Vector((0.2, -0.41, 0.05)), M_RAW, rot=(R(9), R(-6), R(28))))
rr_ = random.Random(19)
for j in range(34):                                                      # broken masonry and gravel thrown about
    p = Vector((XW + rr_.uniform(-3.0, 1.5), rr_.uniform(-3.8, 1.5), WL_Z)); r_ = rr_.uniform(0.04, 0.22) * (1.0 if j < 12 else 0.5)
    o = prim('ico_sphere', f'rub{j}', M_RAW if j % 4 == 0 else M_DRESS, loc=p + Vector((0, 0, r_ * 0.5)), subdivisions=1, radius=r_)
    o.scale = (rr_.uniform(0.8, 1.5), rr_.uniform(0.7, 1.3), rr_.uniform(0.4, 0.8)); o.rotation_euler = (rr_.uniform(0, 3), rr_.uniform(0, 3), rr_.uniform(0, 3)); wst(o)
# puddles on the platform (it is soaked)
for j in range(6):
    p = Vector((XW + rr_.uniform(-2.8, 3.0), rr_.uniform(-6.0, 2.0), WL_Z + 0.004))
    o = prim('circle', f'pud{j}', mat(f'pud{j}', (0.12, 0.13, 0.14), 0.04), loc=p, vertices=24, radius=1.0, fill_type='NGON')
    o.scale = (rr_.uniform(0.3, 1.0), rr_.uniform(0.2, 0.7), 1); wst(o)

# ---------------------------------------------------------------- spray: bursts of white water off the rocks (droplet clouds moved by numpy each frame)
M_SPRAY = mat('spray', (0.8, 0.83, 0.85), 0.5, alpha=0.3); M_SPRAY.blend_method = 'BLEND'; haze(M_SPRAY)
N_DROP = 1500
_ico = bmesh.new(); bmesh.ops.create_icosphere(_ico, subdivisions=1, radius=1.0); _ic = np.array([v.co[:] for v in _ico.verts]); _if_ = [[v.index for v in f.verts] for f in _ico.faces]; _ico.free()
_dv = np.tile(_ic, (N_DROP, 1)); _dfs = [tuple(i + k * len(_ic) for i in f) for k in range(N_DROP) for f in _if_]
SPRAY = mesh('spray', [tuple(v) for v in _dv], _dfs, M_SPRAY, smooth_=True)
_rs = np.random.RandomState(3)
_DIR = _rs.normal(size=(N_DROP, 3)); _DIR[:, 2] = np.abs(_DIR[:, 2]) * 2.2 + 0.6; _DIR /= np.linalg.norm(_DIR, axis=1, keepdims=True)
_SPD = _rs.uniform(5.0, 15.0, N_DROP); _SZ = _rs.uniform(0.01, 0.05, N_DROP); _BURST = _rs.randint(0, 6, N_DROP); _LAG = _rs.uniform(0, 0.35, N_DROP)
SPRAY_SRC = []                                                           # (centre, period, phase, scale) of up to six burst points, set per shot
def spray_frame(t, srcs):
    pos = np.zeros((N_DROP, 3)); sc = np.zeros(N_DROP)
    for b in range(6):
        idx = _BURST == b
        if b >= len(srcs): pos[idx] = (0, 0, -200); continue
        c, per, ph, k = srcs[b]; age = ((t + ph) % per) - _LAG[idx]
        live = (age > 0) & (age < 2.6)
        p = np.array(c[:]) + _DIR[idx] * (_SPD[idx] * k)[:, None] * age[:, None] * np.exp(-age[:, None] * 0.6) + np.array([0, 0, -4.9]) * (age[:, None] ** 2) * 0.55
        p[:, 0] += 1.5 * age * k                                         # the wind carries it inland
        sz = _SZ[idx] * k * (1 + age * 3.5) * np.clip(1 - age / 2.6, 0, 1)
        p[~live] = (0, 0, -200); sz[~live] = 0.001
        pos[idx] = p; sc[idx] = sz
    co = (_ic[None, :, :] * sc[:, None, None] + pos[:, None, :]).reshape(-1)
    SPRAY.data.vertices.foreach_set('co', co); SPRAY.data.update()

# ---------------------------------------------------------------- the reconstruction: a huge dark wave builds out at sea and runs at the landing (we cut before it
# arrives); three small figures on the landing in 1900 work clothes, two in oilskins, one in shirt sleeves
WV_NU, WV_NW = 150, 70; WV_LEN = 220.0; WV_DEP = 120.0
WAVE_DIR = Vector((1.0, 0.25, 0.0)).normalized()                          # it travels towards the island (east, a little north)
_wu = np.linspace(-WV_LEN / 2, WV_LEN / 2, WV_NU); _ww = np.linspace(-WV_DEP, 30.0, WV_NW)
_WU, _WW = np.meshgrid(_wu, _ww, indexing='ij')
_wfs = [(i * WV_NW + j, i * WV_NW + j + 1, (i + 1) * WV_NW + j + 1, (i + 1) * WV_NW + j) for i in range(WV_NU - 1) for j in range(WV_NW - 1)]
M_WAVE = mat('wave', (0.02, 0.04, 0.05), 0.08, ior=1.333)
_wnt = M_WAVE.node_tree; _wb = bsdf(M_WAVE); _wa = _wnt.nodes.new('ShaderNodeAttribute'); _wa.attribute_name = 'crest'
_wn = tnoise(_wnt, coord(_wnt, 'Object'), 0.35, 8.0, 1.5)
_wf = ramp_v(_wnt, math_(_wnt, 'ADD', _wa.outputs['Fac'], math_(_wnt, 'MULTIPLY', _wn, 0.5)), 0.75, 1.05)
_wnt.links.new(mixc(_wnt, _wf, (0.02, 0.04, 0.05), (0.62, 0.66, 0.68)), _wb.inputs['Base Color']); _wnt.links.new(mixc(_wnt, _wf, (0.06, 0.06, 0.06), (0.75, 0.75, 0.75)), _wb.inputs['Roughness'])
_wtr = _wnt.nodes.new('ShaderNodeBsdfTranslucent'); _wtr.inputs['Color'].default_value = (0.05, 0.16, 0.16, 1)
_wmx = _wnt.nodes.new('ShaderNodeMixShader'); _wnt.links.new(math_(_wnt, 'MULTIPLY', math_(_wnt, 'SUBTRACT', 1.0, _wf), 0.25), _wmx.inputs['Fac'])
_wnt.links.new(_wb.outputs[0], _wmx.inputs[1]); _wnt.links.new(_wtr.outputs[0], _wmx.inputs[2]); _wnt.links.new(_wmx.outputs[0], _wnt.nodes['Material Output'].inputs['Surface'])
haze(M_WAVE)
WAVE = mesh('wave', [(0, 0, 0)] * (WV_NU * WV_NW), _wfs, M_WAVE)
_wcr = WAVE.data.attributes.new('crest', 'FLOAT', 'POINT')
def wave_frame(front_x, amp, lean=0.0):
    """the wave's front at world distance front_x along WAVE_DIR from the landing; amp = height (m); lean: how far the lip pitches forward"""
    W = _WW.copy(); U = _WU
    d = W - 0.0                                                          # local: w = 0 is the crest line
    back = np.exp(-(np.minimum(d, 0) / 26.0) ** 2); front = np.exp(-(np.maximum(d, 0) / (6.5 - 3.5 * lean)) ** 2)
    taper = np.clip(1 - (np.abs(U) / (WV_LEN / 2)) ** 3, 0, 1) * (0.75 + 0.25 * np.cos(U * 0.045 + 1.0))
    h = amp * np.where(d < 0, back, front) * taper
    nz = np.array([[mnoise.noise(Vector((u * 0.05, w * 0.05, front_x * 0.02))) for w in _ww[::7]] for u in _wu[::10]])
    nzf = np.kron(nz, np.ones((10, 7)))[:WV_NU, :WV_NW]
    h = h + nzf * 1.2 * taper - 1.2
    W2 = W + lean * amp * 0.35 * front * (h / max(amp, 1e-3)) ** 2      # the lip throws forward
    org = Vector((XW - 3.5, -2.0, 0.0)) - WAVE_DIR * front_x; side = Vector((-WAVE_DIR.y, WAVE_DIR.x, 0))
    P_ = np.array(org[:])[None, None, :] + U[..., None] * np.array(side[:])[None, None, :] + W2[..., None] * np.array(WAVE_DIR[:])[None, None, :]
    P_[..., 2] = h
    WAVE.data.vertices.foreach_set('co', P_.reshape(-1)); _wcr.data.foreach_set('value', (np.clip(h / max(amp, 1e-3), 0, 1) ** 2 + np.clip(d / 9.0, 0, 1) * 0.0).reshape(-1))
    WAVE.data.update()
WAVE.hide_render = True
# the three keepers, small and far: a simple body (coat skirt, legs), arms, head, a sou'wester for the two in oilskins
M_OIL = mat('oilskin', (0.035, 0.035, 0.03), 0.28, coat=0.6)
M_SHIRT = mat('shirt', (0.62, 0.6, 0.55), 0.8)
M_TROUS = mat('trous', (0.06, 0.06, 0.065), 0.85)
M_FACE = mat('face', (0.45, 0.3, 0.24), 0.6)
def figure(nm_, coat_m, hat=True):
    r = empty(nm_)
    lathe(nm_ + 'body', [(0.0, 0.5), (0.2, 0.52), (0.22, 0.95), (0.2, 1.25), (0.22, 1.42), (0.12, 1.5), (0.0, 1.52)], 16, coat_m, r)
    for sd in (-1, 1):
        tube(nm_ + f'leg{sd}', [(0.0, sd * 0.1, 0.05), (0.0, sd * 0.1, 0.7)], 0.075, M_TROUS, r, seg=8)
        tube(nm_ + f'boot{sd}', [(-0.02, sd * 0.1, 0.05), (0.12, sd * 0.1, 0.05)], 0.06, M_TROUS, r, seg=8)
    arms = []
    for sd in (-1, 1):
        a_ = empty(nm_ + f'sh{sd}', r, loc=(0.0, sd * 0.24, 1.4))
        tube(nm_ + f'arm{sd}', [(0, 0, 0), (0.05, 0.0, -0.3), (0.12, 0.0, -0.56)], 0.065, coat_m, a_, seg=8); arms.append(a_)
    prim('uv_sphere', nm_ + 'head', M_FACE, r, loc=(0.0, 0.0, 1.64), segments=16, ring_count=10, radius=0.11)
    if hat:
        lathe(nm_ + 'hat', [(0.0, 1.78), (0.12, 1.77), (0.14, 1.68), (0.24, 1.62), (0.25, 1.6), (0.0, 1.6)], 16, M_OIL, r)
    return r, arms
FIGS = [figure('kpA', M_OIL), figure('kpB', M_OIL), figure('kpC', M_SHIRT, hat=False)]
FIG_PARTS = [o for f_, _ in FIGS for o in [f_] + list(f_.children_recursive)]
def figs_frame(t, on):
    for o in FIG_PARTS: o.hide_render = not on
    if not on: return
    spots = [(CRANE + Vector((0.9, 0.6, 0.0)), R(160)), (CRANE + Vector((-0.2, 1.4, 0.0)), R(200)), (Vector((XW - 0.2, 0.8, WL_Z)), R(205))]
    for k, ((f_, arms), (p, hd)) in enumerate(zip(FIGS, spots)):
        f_.location = p + Vector((0.05 * math.sin(t * 1.3 + k), 0.04 * math.sin(t * 0.9 + k * 2), 0)); f_.rotation_euler = (R(4) * math.sin(t * 1.1 + k), 0, hd + R(6) * math.sin(t * 0.7 + k))
        for j, a_ in enumerate(arms): a_.rotation_euler = (0, R(-40 - 25 * math.sin(t * 2.2 + k + j * 1.5)), 0)

# ================================================================ you (first person): the house MakeHuman man in 1900 clothes, head hidden, eyes at the camera
# ================================================================ you: the MakeHuman man seen from his own eyes (head hidden, camera at the eyes)
with bpy.data.libraries.load(asset('man.blend'), link=False) as (_src, _dst):
    _dst.objects = [n for n in _src.objects if n.startswith('Human')]
for o in _dst.objects: S.collection.objects.link(o)
RIG = bpy.data.objects['Human.rig']; BODY = bpy.data.objects['Human']; SUIT = bpy.data.objects['Human.male_casualsuit06']
HEADBITS = [o for o in bpy.data.objects if o.name.startswith('Human.') and o not in (BODY, SUIT, RIG)]
for o in HEADBITS: o.hide_render = True                                 # hair, brows, lashes, eyes: never seen from inside the head
RB = RIG.data.bones; PB = RIG.pose.bones
for o in (BODY, SUIT):
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.use_deform_preserve_volume = True
    for p_ in o.data.polygons: p_.use_smooth = True
sol = SUIT.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.0035; sol.offset = 1.0
BODY.add_rest_position_attribute = True
# hide the head and neck (every vertex mostly weighted to neck01 or anything above it)
def _desc(bn):
    out = {bn}
    for c_ in RB[bn].children: out |= _desc(c_.name)
    return out
_HEADB = _desc('neck01'); _vgn = {g.index: g.name for g in BODY.vertex_groups}
_hw = np.zeros(len(BODY.data.vertices))
for v in BODY.data.vertices: _hw[v.index] = sum(g.weight for g in v.groups if _vgn[g.group] in _HEADB)
_keep = BODY.vertex_groups.new(name='fpv_keep'); _keep.add([i for i in range(len(_hw)) if _hw[i] < 0.35], 1.0, 'REPLACE')
_mk = BODY.modifiers.new('fpv_head', 'MASK'); _mk.vertex_group = 'fpv_keep'
subsurf(BODY, 1); subsurf(SUIT, 1)
def retint(m, col, keep=0.55, rough=0.85, sheen=0.35):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
    src = lk.from_socket if lk else None
    bw = nt.nodes.new('ShaderNodeRGBToBW'); mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - keep; mr.inputs['To Max'].default_value = 1.0 + keep * 0.3
    if src: nt.links.new(src, bw.inputs['Color']); nt.links.new(bw.outputs['Val'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mul.inputs['A'])
    mul.inputs['B'].default_value = (*col, 1); nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Tint'].default_value = (*col, 1)
    return m
TROUSER_M = SUIT.data.materials[0]; retint(TROUSER_M, (0.085, 0.085, 0.09), 0.3, 0.95, 0.4)                # dark wool trousers
if len(SUIT.data.materials) > 1: retint(SUIT.data.materials[1], (0.1, 0.1, 0.11), 0.3, 0.95, 0.4)
# ---- 1900 clothes over the house man: a dark wool reefer jacket (his own upper body + arms pushed out) and black leather boots (his feet pushed out)
_ARMB = set()
_HANDB = set(); _FOOTB = set()
for s_ in ('L', 'R'): _HANDB |= _desc('wrist.' + s_)
for s_ in ('L', 'R'):
    for b_ in RB:
        if b_.name.startswith('foot.' + s_) or b_.name.startswith('toe') and b_.name.endswith('.' + s_): _FOOTB |= _desc(b_.name)
def _wsum(v, names): return sum(g.weight for g in v.groups if _vgn.get(g.group, '') in names)
_hd = np.array([_wsum(v, _HANDB) for v in BODY.data.vertices]); _ft = np.array([_wsum(v, _FOOTB) for v in BODY.data.vertices])
_wz = np.array([v.co.z for v in BODY.data.vertices])
_jf = [p_.index for p_ in BODY.data.polygons if np.mean(_hd[list(p_.vertices)]) < 0.2 and np.mean(_hw[list(p_.vertices)]) < 0.3 and np.mean(_wz[list(p_.vertices)]) > 0.86]
_bf = [p_.index for p_ in BODY.data.polygons if np.mean(_ft[list(p_.vertices)]) > 0.45 or (np.mean(_wz[list(p_.vertices)]) < 0.13)]
def _copy_faces(src, faces, name):
    bm = bmesh.new(); bm.from_mesh(src.data); keep_ = set(faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep_], context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    for g in src.vertex_groups: o.vertex_groups.new(name=g.name)
    o.parent = src.parent; o.matrix_world = src.matrix_world.copy()
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = RIG; md.use_deform_preserve_volume = True
    for p_ in me.polygons: p_.use_smooth = True
    return o
JACKET = _copy_faces(BODY, _jf, 'jacket')
_dsp = JACKET.modifiers.new('out', 'DISPLACE'); _dsp.strength = 0.026; _dsp.mid_level = 0.0; _dsp.direction = 'NORMAL'
_sl = JACKET.modifiers.new('thick', 'SOLIDIFY'); _sl.thickness = 0.004; _sl.offset = -1.0
subsurf(JACKET, 1)
JACKET.add_rest_position_attribute = True
JACKET_M = mat('reefer', (0.03, 0.035, 0.05), 0.92, sheen=0.35); _jn = JACKET_M.node_tree; _jb = bsdf(JACKET_M)
_ra = _jn.nodes.new('ShaderNodeAttribute'); _ra.attribute_name = 'rest_position'
_jw = tnoise(_jn, _ra.outputs['Vector'], 260.0, 3.0, 0.0); _jw2 = tnoise(_jn, _ra.outputs['Vector'], 9.0, 4.0, 0.0)
_jbm = _jn.nodes.new('ShaderNodeBump'); _jbm.inputs['Strength'].default_value = 0.3; _jbm.inputs['Distance'].default_value = 0.002
_jn.links.new(_jw, _jbm.inputs['Height']); _jn.links.new(_jbm.outputs['Normal'], _jb.inputs['Normal'])
_jn.links.new(mixc(_jn, ramp_v(_jn, _jw2, 0.3, 0.7), (0.025, 0.028, 0.04), (0.045, 0.05, 0.065)), _jb.inputs['Base Color'])
JACKET.data.materials.append(JACKET_M)
BOOTS = _copy_faces(BODY, _bf, 'boots')
_bd = BOOTS.modifiers.new('out', 'DISPLACE'); _bd.strength = 0.016; _bd.mid_level = 0.0; _bd.direction = 'NORMAL'
_bs = BOOTS.modifiers.new('thick', 'SOLIDIFY'); _bs.thickness = 0.004; _bs.offset = -1.0; subsurf(BOOTS, 1)
BOOT_M = noisy(mat('boots', (0.022, 0.018, 0.015), 0.38, coat=0.35), 120.0, 0.35, 0.2); BOOTS.data.materials.append(BOOT_M)
SKIN_M = next((m_ for m_ in BODY.data.materials if m_ and 'body' in m_.name.lower()), None)
COLD = [True]
def dress(cold=True): JACKET.hide_render = BODY.hide_render; BOOTS.hide_render = BODY.hide_render
# ---- rig controls (from crush/60_pose.py): IK to the wrists, wrist turned by a Copy Rotation, fingers by curl
def ik(bone, target, pole, chain, pole_angle=R(-90)):
    c = PB[bone].constraints.new('IK'); c.target = target; c.pole_target = pole; c.chain_count = chain; c.pole_angle = pole_angle; c.use_tail = True; return c
TGT = {k: empty('tgt_' + k) for k in ('ankR', 'ankL', 'poleR', 'poleL', 'handR', 'handL', 'poleArmR', 'poleArmL')}
for s_ in ('R', 'L'):
    ik('lowerleg02.' + s_, TGT['ank' + s_], TGT['pole' + s_], 4)
    for bn in ('lowerleg02.', 'upperleg02.'):
        pb = PB[bn + s_]; pb.lock_ik_x = pb.lock_ik_y = pb.lock_ik_z = True
    ik('lowerarm02.' + s_, TGT['hand' + s_], TGT['poleArm' + s_], 4)
RIG.rotation_mode = 'XYZ'
def _hand_frame(side):
    b = RB; d = (b['finger3-1.' + side].head_local - b['wrist.' + side].head_local).normalized()
    n = b['finger3-1.' + side].matrix_local.to_3x3().col[2]; n = (n - d * n.dot(d)).normalized()
    return Matrix((d.cross(n), d, n)).transposed()
HAND = {}
for s_ in ('R', 'L'):
    Hr = _hand_frame(s_); Wr = RB['wrist.' + s_].matrix_local.to_3x3()
    e_ = empty('tgt_rot' + s_); e_.rotation_mode = 'QUATERNION'
    c_ = PB['wrist.' + s_].constraints.new('COPY_ROTATION'); c_.target = e_; c_.owner_space = c_.target_space = 'WORLD'; c_.influence = 0.0
    HAND[s_] = (Hr.transposed() @ Wr, e_, c_)
def hand_quat(s_, fdir, pdir):
    O, e_, c_ = HAND[s_]; d = Vector(fdir).normalized(); n = Vector(pdir); n = (n - d * n.dot(d)).normalized(); a_ = d.cross(n)
    return (Matrix((a_, d, n)).transposed() @ O).to_quaternion()
def rot(bn, x=0.0, y=0.0, z=0.0):
    pb = PB[bn]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (R(x), R(y), R(z))
def fingers(s_, curl, spread=0.0, thumb=None):
    for f_ in range(1, 6):
        for seg in (1, 2, 3):
            nm = f'finger{f_}-{seg}.{s_}'
            if nm in PB:
                c__ = (thumb if thumb is not None else curl) if f_ == 1 else curl
                ang = (10, 15, 8)[seg - 1] if f_ == 1 else (40, 55, 30)[seg - 1]; rot(nm, ang * c__, 0, (f_ - 3) * spread * (1 if seg == 1 else 0))
def wpos(bn, tail=False):
    pb = PB[bn]; return RIG.matrix_world @ (pb.tail if tail else pb.head)
HIP0 = (RB['upperleg01.R'].head_local + RB['upperleg01.L'].head_local) * 0.5
EYE0 = (RB['eye.L'].head_local + RB['eye.R'].head_local) * 0.5
PALM_D = 0.068; PALM_T = 0.013
def place_hand(s_, contact, fdir, pdir, w_rot=1.0):
    """middle of his palm on 'contact', fingers along fdir, palm facing pdir"""
    d = Vector(fdir).normalized(); n = Vector(pdir); n = (n - d * n.dot(d)).normalized()
    TGT['hand' + s_].location = Vector(contact) - n * PALM_T - d * PALM_D
    O, e_, c_ = HAND[s_]; c_.influence = w_rot; e_.rotation_quaternion = hand_quat(s_, d, n)
def palm_point(s_):
    """world middle of the palm and its frame (fingers d, palm normal n) from the posed bones"""
    w = wpos('wrist.' + s_); f3 = wpos('finger3-1.' + s_); d = (f3 - w).normalized()
    M_ = (RIG.matrix_world @ PB['finger3-1.' + s_].matrix).to_3x3(); n = M_.col[2]; n = (n - d * n.dot(d)).normalized()
    return w + d * PALM_D + n * PALM_T, d, n

# ---- first person: put him so his eyes sit at the camera, facing where the camera faces (heading only); hands in camera space
def cam_axes():
    M_ = CAM.rotation_quaternion.to_matrix(); return M_.col[0], M_.col[1], -M_.col[2]          # right, up, forward
def cam_pt(x, y, z):
    """camera space (x right, y up, z forward, metres) -> world"""
    r_, u_, f_ = cam_axes(); return CAM.location + r_ * x + u_ * y + f_ * z
def cam_dir(x, y, z):
    r_, u_, f_ = cam_axes(); return (r_ * x + u_ * y + f_ * z).normalized()
HANDS_DOWN = {'R': None, 'L': None}
def fpv(spine=0.0, eye_back=0.04, hide=False):
    """place the body under the camera. eye_back: the camera sits this far in front of the eyes (inside the hidden head)"""
    for o in (BODY, SUIT, JACKET, BOOTS): o.hide_render = hide
    if hide: return
    r_, u_, f_ = cam_axes(); fh = Vector((f_.x, f_.y, 0)).normalized()
    th = math.atan2(fh.x, -fh.y); RIG.rotation_euler = (0, 0, th)
    RIG.location = Vector((0, 0, 0)); bpy.context.view_layer.update()
    for n, k in (('spine03', 0.3), ('spine02', 0.35), ('spine01', 0.35)): rot(n, spine * k)
    eye = RIG.matrix_world @ EYE0; RIG.location = CAM.location - fh * eye_back - (eye - RIG.location) + Vector((0, 0, 0))
    bpy.context.view_layer.update()
    hipw = RIG.matrix_world @ HIP0; rt = Vector((math.cos(th), math.sin(th), 0))
    for s_, sg in (('R', -1), ('L', 1)):                                # feet under the hips (never seen, keeps the legs calm)
        TGT['ank' + s_].location = hipw + rt * (0.11 * sg) - Vector((0, 0, 0.82)) - fh * 0.02
        TGT['pole' + s_].location = hipw + rt * (0.11 * sg) - Vector((0, 0, 0.4)) + fh * 0.6
    for s_, sg in (('R', -1), ('L', 1)): TGT['poleArm' + s_].location = hipw + rt * (0.7 * sg) - fh * 0.35 + Vector((0, 0, 0.1))
def arm_down(s_):
    """a relaxed arm hanging at his side, out of the shot"""
    O, e_, c_ = HAND[s_]; c_.influence = 0.0; sg = -1 if s_ == 'R' else 1
    th = RIG.rotation_euler.z; rt = Vector((math.cos(th), math.sin(th), 0)); fh = Vector((-math.sin(th), math.cos(th), 0)) * -1
    TGT['hand' + s_].location = (RIG.matrix_world @ HIP0) + rt * (0.24 * sg) + Vector((0, 0, -0.02)) + fh * 0.05
    fingers(s_, 0.3)

# ================================================================ the eleven shots, frame by frame (hard cuts between shots; first person except the reconstruction)
LEAN = 25.0                                                         # degrees of forward bend when he reaches for the latch
BOAT_QUAY = Vector((XE + 5.35, 0.6))
def eyes(t, amt=1.0):
    """a person's head: slow sway and breathing (metres)"""
    return Vector((wob(t, 0.35, 1.0) * 0.012, wob(t, 0.3, 2.0) * 0.012, 0.006 * math.sin(t * 1.6) + wob(t, 0.4, 3.0) * 0.006)) * amt
def aim(t, amt=1.0):
    """small natural head turns (radians-ish offsets on the look target, scaled by distance)"""
    return Vector((wob(t, 0.45, 4.0), wob(t, 0.4, 5.0), wob(t, 0.5, 6.0) * 0.6)) * 0.012 * amt
def look_h(cp, tgt, lens, fstop, t, amt=1.0, focus=None, up=None, roll=0.0):
    d = (Vector(tgt) - Vector(cp)); L_ = d.length
    look(Vector(cp) + eyes(t, amt), Vector(tgt) + aim(t, amt) * L_, lens, fstop, focus=focus, up=up, roll=roll)
def walk_bob(u, spd=1.0):
    return Vector((0, 0, 0.018 * abs(math.sin(u * 5.2 * spd)) - 0.009)) + Vector((0.006 * math.sin(u * 2.6 * spd), 0, 0))
def slerp_t(a_, b_, k): return a_.lerp(b_, k)
def toward(cp, a_, b_, k):
    """turn the head from looking at a_ to looking at b_ the way a person does: yaw and pitch each turn smoothly (shortest way round).
    (Blending points whipped the view; a straight slerp between a steep look down and a far look across swung through straight down and spun.)"""
    da = (Vector(a_) - cp); db = (Vector(b_) - cp)
    ya, yb = math.atan2(da.y, da.x), math.atan2(db.y, db.x); dy = (yb - ya + math.pi) % (2 * math.pi) - math.pi
    pa, pb = math.atan2(da.z, da.xy.length), math.atan2(db.z, db.xy.length)
    yw, pt = ya + dy * k, lerp(pa, pb, k); L_ = lerp(da.length, db.length, k)
    return cp + Vector((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt))) * L_
def interior(on):
    show(INSIDE, on); show(WINLT + [DOORLT, INFILL], on)
    for p_ in PANES: p_.data.materials[0] = M_WCLEAR if on else M_WGLASS
def weather(storm):
    if storm:
        set_fog((0.26, 0.3, 0.34), 140.0); SKYB.inputs['Strength'].default_value = 0.5; bg_.inputs['Strength'].default_value = 0.42
        oc.wave_scale = 1.9; oc.choppiness = 1.35
    else:
        set_fog(FOG_COL, 230.0); SKYB.inputs['Strength'].default_value = 0.8; bg_.inputs['Strength'].default_value = 0.72   # horror: thicker murk, a duller sky
        oc.wave_scale = 1.6; oc.choppiness = 1.25

# ---- horror look: lightning. A cold sun from high in the west that flashes (a double strike that dies away), and the sky with it;
# inside, the same flash comes through the windows. Strikes are spread through the outside shots and a few land on reveals inside.
LTN = bpy.data.lights.new('lightning', 'SUN'); LTN.energy = 0.0; LTN.color = (0.75, 0.82, 1.0); LTN.angle = R(8)
LTN_O = bpy.data.objects.new('lightning', LTN); S.collection.objects.link(LTN_O); LTN_O.rotation_euler = (R(35), R(-25), R(80))
WINLT_E = [w_.data.energy for w_ in WINLT]
def strikes():
    """(time, strength) of each flash: a few in the sky outside, and on the reveals inside (all three men are gone; then... nothing)"""
    st = [(SH[0] + 3.2, 1.0), (SH[1] + 6.5, 0.8), (word_t(5, 29), 0.9), (word_t(7, 29), 0.8), (SH[6] + 2.0, 0.8), (word_t(8, 25), 0.7)]
    st += [(SH[7] + 1.2, 1.0), (SH[7] + 4.0, 0.7), (SH[8] + 0.8, 1.0), (SH[8] + 4.6, 0.9), (SH[8] + 8.0, 1.0), (SH[9] + 2.5, 0.6)]
    return st
STRIKES = None
def flash(t):
    global STRIKES
    if STRIKES is None: STRIKES = strikes()
    v = 0.0
    for t0, s_ in STRIKES:
        d = t - t0
        if 0 <= d < 1.2: v += s_ * (math.exp(-d / 0.06) + 0.7 * math.exp(-max(0.0, d - 0.16) / 0.09) * (d > 0.16) + 0.25 * math.exp(-max(0.0, d - 0.42) / 0.2) * (d > 0.42))
    return v
def horror_light(t, inside):
    fl = flash(t)
    LTN.energy = 0.0 if inside else 9.0 * fl
    SKYB.inputs['Strength'].default_value *= (1.0 + 2.2 * fl); bg_.inputs['Strength'].default_value *= (1.0 + 1.5 * fl)
    for w_, e0 in zip(WINLT, WINLT_E): w_.data.energy = e0 * (0.55 + 5.0 * fl) if inside else e0
    return fl

def frame(f):
    t = f / FPS; k = shot_of(t); u = t - SH[k]; CAM.data.clip_start = 0.03; dur = SH[k + 1] - SH[k]
    sea_time(t); surf_frame(t); sky_drift(t)
    S.view_settings.exposure = -0.3; weather(k in RECON)
    inside = k in (3, 4, 5, 10); horror_light(t, inside)
    show(BOAT_PARTS, k in (0, 1)); show(WEST, k in (6, 7, 8, 9)); figs_frame(t, k == 7); WAVE.hide_render = k != 7
    interior(k in (2,) + (3, 4, 5, 10)); door_open(R(78) if inside else 0.0); coat_draft(t, 1.0)
    fpv(hide=True); SPRAY.hide_render = k not in (0, 1, 6, 7, 8, 9)
    if k == 0:                                                         # ---- 1: rowing in towards the east landing, the dark tower up the gully
        p = Vector((XE + 46.0, 6.0)).lerp(Vector((XE + 33.0, 2.6)), u / dur); hd = math.atan2(-0.27, -1.0)
        boat_set(p, hd, t); bpy.context.view_layer.update()
        cp = BOAT.matrix_world @ BOAT_EYE; up = (BOAT.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 0.55).normalized()
        tg = Vector((XE - 18.0, 0.0, 17.0)).lerp(Vector((TW.x, TW.y, G0 + 8.0)), smooth(2.0, dur - 2.0, u) * 0.45)
        sea_at(cp.x - 45, cp.y); look_h(cp, tg, lerp(24, 30, smooth(4.0, dur, u)), 11, t, 1.4, up=up)       # a slow creep in on the dark tower
        spray_frame(t, [(Vector((RE_E - 1.0, -9.0, 0.3)), 4.1, 0.0, 1.0), (Vector((RE_E + 1.0, 8.0, 0.3)), 5.3, 1.7, 0.9), (Vector((RE_E - 2.0, 15.0, 0.3)), 6.2, 3.1, 1.1),
                        (Vector((RE_E + 2.0, -16.0, 0.3)), 4.7, 2.2, 0.8)])
    elif k == 1:                                                       # ---- 2: step up onto the quay; look up the empty steps to the dark tower; hold
        boat_set(BOAT_QUAY, math.pi / 2, t, 0.45); bpy.context.view_layer.update(); fl_ = BOAT.location.z + 0.38
        rise = smooth(0.35, 1.55, u)
        cp = Vector((XE + 5.25, 0.45, fl_ + 1.6)).lerp(Vector((XE + 3.75, 0.35, QUAY_Z + 1.63)), rise) + Vector((-0.35 * smooth(2.4, 4.6, u), 0, 0))
        down = cp + Vector((-1.5, -0.1, -1.7))                          # always a step ahead of you, never straight down (straight down made the view spin)
        upv = Vector((XE - 20.0, 0.6, 16.0)); tow = Vector((TW.x, TW.y, G0 + 9.0)); lan = Vector((TW.x, TW.y, G0 + 16.0))
        tl_ = word_t(3, 5) - SH[1]                                      # "...saw the light was dark": eyes up to the lantern
        tg = toward(cp, toward(cp, toward(cp, down, upv, smooth(1.1, 3.0, u)), tow, smooth(2.7, 4.2, u) * 0.55), lan, smooth(tl_ - 1.2, tl_ + 1.0, u) * 0.6)
        sea_at(cp.x + 20, cp.y); look_h(cp, tg, lerp(22, 27, smooth(4.5, dur, u)), 9, t, 1.0)
        cp += Vector((0, 0, -0.05 * math.sin(math.pi * smooth(0.35, 0.9, u)) - 0.04 * math.sin(math.pi * smooth(0.95, 1.55, u))))   # the two steps up
        spray_frame(t, [(Vector((XE + 4.8, -4.6, 0.2)), 3.3, 0.4, 0.55), (Vector((XE + 4.6, 5.0, 0.2)), 4.4, 2.1, 0.6), (Vector((RE_E - 1.0, -12.0, 0.3)), 5.1, 1.0, 1.0)])
    elif k == 2:                                                       # ---- 3: across the yard; the hand on the latch; the door swings in; step into the lobby
        k_walk = smooth(0.0, 1.35, u); k_in = smooth(2.35, 3.55, u)
        cp = Vector((BX1 + 2.4, DOOR_Y - 0.35, G0 + 1.64)).lerp(Vector((BX1 + 0.36, DOOR_Y + 0.1, G0 + 1.64)), k_walk).lerp(Vector((BX1 - 1.15, DOOR_Y, FL + 1.64)), k_in)
        # (the stop point is close and in line with the latch so the arm reaches it; at BX1 + 0.62 it fell 0.3-0.8 m short)
        cp += walk_bob(u) * (1 - smooth(1.2, 1.5, u)) + walk_bob(u) * smooth(2.3, 2.5, u) * (1 - smooth(3.4, 3.6, u))
        ang = R(78) * smooth(1.65, 2.85, u); door_open(ang); bpy.context.view_layer.update()
        latch_w = DOOR.matrix_world @ LATCH_P
        tg = Vector((BX1, DOOR_Y + 0.2, G0 + 1.47)).lerp(Vector((LOB_X0, KDOOR_Y + 0.1, FL + 1.3)), smooth(1.9, 3.3, u))
        look_h(cp, tg, 22, 6, t, 0.8)
        kh = smooth(0.75, 1.4, u) * (1 - smooth(1.8, 2.2, u))
        fpv(spine=LEAN * kh, eye_back=lerp(0.04, -0.07, kh)); arm_down('L')   # reach for the latch: lean in and slide the body under the camera
        CAM.data.clip_start = lerp(0.03, 0.26, smooth(0.0, 0.3, kh))   # the game trick: clip the collar and neck right under the eyes, keep the hand
        if kh > 0.01:
            dr = (DOOR.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()           # out of the door face
            rt_ = (CAM.matrix_world.to_3x3() @ Vector((1, 0, 0))); rt_ = (rt_ - dr * rt_.dot(dr)).normalized()   # your right, along the door face
            # a real grip on an upright pull: fingers reach in round the bar, palm turned to it, THUMB ON TOP (it was palm-flat with the pinky up)
            place_hand('R', latch_w + dr * 0.035 + rt_ * 0.028, (-dr * 0.8 - rt_ * 0.35 + Vector((0, 0, -0.12))).normalized(), -rt_, w_rot=kh)
            fingers('R', lerp(0.25, 0.85, kh), thumb=lerp(0.2, 0.5, kh))
            if kh < 0.99:
                O_, e_, c_ = HAND['R']; hold_ = TGT['handR'].location.copy(); arm_down('R'); dn_ = TGT['handR'].location.copy()
                TGT['handR'].location = dn_.lerp(hold_, kh); c_.influence = kh
        else: arm_down('R')
        sea_at(BX1 + 60, DOOR_Y)
    elif k == 3:                                                       # ---- 4: the kitchen: quiet; the lamps ready; the stopped clock; the empty chair
        S.view_settings.exposure = 0.25
        cp = Vector((LOB_X0 - 0.1, KDOOR_Y - 0.05, FL + 1.62)).lerp(Vector((LOB_X0 - 0.95, KDOOR_Y - 0.25, FL + 1.6)), smooth(0.0, dur, u))
        a0 = Vector((KIT_X0 + 0.6, RANGE_Y - 0.4, FL + 0.95)); a1 = DR + Vector((0.55, -0.12, 1.02)); a3 = CLK + Vector((0, -0.08, 0)); a2 = CHAIRS[3].location + Vector((-0.3, -0.1, 0.65))
        tl = word_t(5, 9) - SH[3]; tc = word_t(5, 18) - SH[3]; tb = word_t(5, 29) - SH[3]
        tg = toward(cp, toward(cp, toward(cp, a0, a1, smooth(tl - 0.9, tl + 0.5, u)), a3, smooth(tc - 0.9, tc + 0.6, u)), a2, smooth(tb - 0.7, tb + 0.9, u))
        look_h(cp, tg, lerp(21, 26, smooth(tc - 0.9, tc + 0.6, u) * (1 - smooth(tb - 0.7, tb + 0.9, u))), 4.5, t, 0.7); sea_at(TB.x, TB.y)
    elif k == 4:                                                       # ---- 5: the peg rail: two empty pegs, one coat; push in and hold
        S.view_settings.exposure = 0.25
        kk = smooth(0.4, dur - 0.8, u)
        cp = Vector((-0.3, IY1 - 2.5, FL + 1.6)).lerp(Vector((PEGS[2].x + 0.03, IY1 - 1.2, FL + 1.56)), kk)
        tg = Vector((-0.45, IY1, FL + 1.45)).lerp(Vector((PEGS[2].x, IY1 - 0.12, FL + 1.32)), kk)
        look_h(cp, tg, lerp(24, 30, kk), lerp(5.6, 3.5, kk), t, 0.5); sea_at(0, 0)
    elif k == 5:                                                       # ---- 6: the log open on the table (13th December, then blank); up to the slate on the wall
        S.view_settings.exposure = 0.3
        bpy.context.view_layer.update()
        bk = LOGB.matrix_world @ Vector((0.06, 0.03, 0.0)); sl = SLATE.matrix_world @ Vector((0.0, 0.02, 0.0))
        ts = word_t(7, 8) - SH[5]                                       # "...the last notes on the slate"
        c0 = bk + Vector((0.03, -0.42, 0.52)); c1 = bk + Vector((0.08, -0.34, 0.46)); c2 = sl + Vector((-0.35, -1.05, 0.08))
        cp = c0.lerp(c1, smooth(0.0, ts - 1.4, u)).lerp(c2, smooth(ts - 1.4, ts + 2.2, u))
        tg = toward(cp, bk, sl, smooth(ts - 1.5, ts + 1.7, u))
        look_h(cp, tg, lerp(30, 34, smooth(ts + 1.0, dur, u)), 3.2, t, 0.45); sea_at(0, 0)
    elif k == 6:                                                       # ---- 7: down onto the west landing; the twisted railing; the block; the torn rope; the sea
        ys = 6.2 - 4.8 * smooth(0.0, 2.3, u); p0 = Vector((wstair_x(ys) + 0.15, ys, wstair_z(ys) + 1.63))
        p1 = Vector((XW - 0.2, 0.6, WL_Z + 1.63)).lerp(Vector((XW - 1.1, -0.2, WL_Z + 1.63)), smooth(2.6, 4.2, u))
        cp = p0.lerp(p1, smooth(1.7, 2.6, u)) + walk_bob(u) * (1 - smooth(3.9, 4.3, u))
        r_t = Vector((X_EDGE + 0.4, -1.1, WL_Z + 0.75)); b_t = BLOCK.location + Vector((0, 0, 0.1)); s_t = Vector((X_EDGE - 45.0, -9.0, 1.5)); o_t = BUOY_ROPE + Vector((0, 0, -0.1))
        tw = word_t(8, 15) - SH[6]; tbu = word_t(8, 25) - SH[6]; tto = word_t(8, 38) - SH[6]   # "weighing", "life buoy", "torn away"
        tg = toward(cp, toward(cp, toward(cp, r_t, b_t, smooth(tw - 1.0, tw + 0.8, u)), o_t, smooth(tbu - 1.6, tbu + 1.0, u)), s_t, smooth(tto - 1.0, tto + 2.2, u))
        look_h(cp, tg, 21, 9, t, 1.0); sea_at(X_EDGE - 40, -2)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 3.6, 0.6, 1.15), (Vector((X_EDGE - 3.0, 3.5, 0.4)), 4.3, 2.5, 1.0), (Vector((X_EDGE - 2.0, -9.0, 0.4)), 5.0, 1.2, 1.2),
                        (Vector((X_EDGE - 1.5, 9.0, 0.4)), 4.6, 3.6, 0.9)])
    elif k == 7:                                                       # ---- 8: the reconstruction: outside, far, three small figures; a huge wave builds; cut
        S.view_settings.exposure = -0.5
        kk = smooth(0.0, dur, u)
        cp = Vector((XW - 9.0, 30.0, 27.0)).lerp(Vector((XW - 7.0, 21.0, 22.0)), kk)
        tg = Vector((XW - 14.0, -16.0, 2.0)).lerp(Vector((XW - 7.0, -6.0, 5.0)), kk)
        look(cp + shake(t, 0.01, 7.0, 0.4), tg, lerp(30, 38, kk), 11)
        sea_at(XW - 45, -6)
        fx = lerp(150.0, 34.0, smooth(0.0, dur, u) ** 0.9); amp = lerp(3.0, 15.5, smooth(0.5, dur - 0.3, u)); lean = smooth(dur - 2.8, dur, u) * 0.7
        wave_frame(fx, amp, lean)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 3.1, 0.6, 1.3), (Vector((X_EDGE - 3.0, 3.5, 0.4)), 3.8, 2.5, 1.2), (Vector((X_EDGE - 2.0, -9.0, 0.4)), 4.4, 1.2, 1.3),
                        (Vector((X_EDGE - 1.5, 9.0, 0.4)), 4.1, 3.6, 1.1)])
    elif k == 8:                                                       # ---- 9: high over the west landing in the storm, drifting in, the tower dark (the theories)
        S.view_settings.exposure = -0.75
        kk = smooth(0.0, dur, u)
        cp = Vector((XW - 34.0, -44.0, 34.0)).lerp(Vector((XW - 26.0, -30.0, 27.0)), kk)        # high off the south-west, drifting in over the west landing
        tg = Vector((XW - 5.0, -2.0, 6.0)).lerp(Vector((XW - 3.0, 0.0, 9.0)), kk)    # the landing low in frame, the dark tower above it
        look(cp + shake(t, 0.03, 9.0, 0.5), tg, lerp(24, 30, kk), 16)
        sea_at(XW - 30, -15)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 3.1, 0.6, 1.6), (Vector((X_EDGE - 3.0, 3.5, 0.4)), 3.8, 2.5, 1.5), (Vector((X_EDGE - 2.0, -9.0, 0.4)), 4.4, 1.2, 1.6),
                        (Vector((X_EDGE - 1.5, 9.0, 0.4)), 4.1, 3.6, 1.4)])
    elif k == 9:                                                       # ---- 10: from the top of the west steps: the empty sea, then turn back to the tower
        cp = WTOP + Vector((0.7, -0.6, 1.64))
        a_s = math.atan2(-25.0, -60.0); a_t = math.atan2(TW.y - cp.y, TW.x - cp.x)
        if a_t < a_s: a_t += 2 * math.pi
        kk = smooth(0.6, dur - 0.4, u); a_ = lerp(a_s, a_t, kk)
        dist = lerp(60.0, (Vector((TW.x, TW.y)) - cp.xy).length, kk)
        tz = lerp(cp.z - 14.0, G0 + 10.0, smooth(1.5, dur - 0.4, u))
        tg = Vector((cp.x + dist * math.cos(a_), cp.y + dist * math.sin(a_), tz))
        look_h(cp, tg, lerp(22, 26, kk), 11, t, 0.8); sea_at(cp.x - 40, cp.y - 20)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 5.0, 0.6, 0.8), (Vector((X_EDGE - 2.0, 14.0, 0.4)), 6.3, 2.5, 0.8)])
    else:                                                              # ---- 11: the coat, close; a very slow push; hold; black
        S.view_settings.exposure = 0.2
        kk = smooth(0.0, dur, u)
        cp = Vector((PEGS[2].x + 0.05, IY1 - 1.12, FL + 1.5)).lerp(Vector((PEGS[2].x + 0.02, IY1 - 0.86, FL + 1.47)), kk)
        look_h(cp, Vector((PEGS[2].x, IY1 - 0.1, FL + 1.36)), 35, 2.8, t, 0.25); sea_at(0, 0)
        coat_draft(t, 0.6)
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

