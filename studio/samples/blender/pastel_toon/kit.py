# Pastel cel-shade kit for Cycles: toon light + flat tinted shadow + inverted-hull black outline.
import bpy, math, bmesh
from mathutils import Vector, Euler

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = 12
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 8
    s.cycles.diffuse_bounces = 0
    s.cycles.glossy_bounces = 0
    s.cycles.transmission_bounces = 0
    s.cycles.transparent_max_bounces = 8
    s.cycles.filter_width = 1.0
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    s.render.fps = 30
    return s

def hexcol(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

SHADOW_TINT = hexcol('#9a8fe0')   # lavender shadows keep it pastel instead of grey
LIT_GAIN = 1.0
AMB = 0.74

_mats = {}
def toon(name, hexc, amb=None, glow=0.0):
    if name in _mats: return _mats[name]
    col = hexcol(hexc)
    a = AMB if amb is None else amb
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    sh = tuple(c * a * (0.55 + 0.45 * t) for c, t in zip(col, SHADOW_TINT))
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*sh, 1); em.inputs[1].default_value = 1.0
    tb = N.new('ShaderNodeBsdfToon'); tb.component = 'DIFFUSE'
    tb.inputs['Size'].default_value = 0.74; tb.inputs['Smooth'].default_value = 0.0
    lit = tuple(max(0.0, c - s) * LIT_GAIN for c, s in zip(col, sh))
    tb.inputs['Color'].default_value = (*lit, 1)
    add = N.new('ShaderNodeAddShader')
    L.new(em.outputs[0], add.inputs[0]); L.new(tb.outputs[0], add.inputs[1])
    last = add
    if glow > 0:
        g = N.new('ShaderNodeEmission'); g.inputs[0].default_value = (*col, 1); g.inputs[1].default_value = glow
        a2 = N.new('ShaderNodeAddShader'); L.new(add.outputs[0], a2.inputs[0]); L.new(g.outputs[0], a2.inputs[1]); last = a2
    L.new(last.outputs[0], out.inputs[0])
    _mats[name] = m
    return m

def outline_mat():
    if '_outline' in _mats: return _mats['_outline']
    m = bpy.data.materials.new('_outline'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    geo = N.new('ShaderNodeNewGeometry'); lp = N.new('ShaderNodeLightPath')
    # near side of the flipped shell faces away from the camera: make it (and shadow rays) see-through
    mul = N.new('ShaderNodeMath'); mul.operation = 'MAXIMUM'
    L.new(geo.outputs['Backfacing'], mul.inputs[0]); L.new(lp.outputs['Is Shadow Ray'], mul.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent')
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.012, 0.01, 0.02, 1); em.inputs[1].default_value = 1.0
    mx = N.new('ShaderNodeMixShader')
    L.new(mul.outputs[0], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    _mats['_outline'] = m
    return m

def line(obj, w=0.06):
    """Inverted hull outline, w in world metres."""
    sc = max(obj.scale) if max(obj.scale) > 0 else 1
    obj.data.materials.append(outline_mat())
    mod = obj.modifiers.new('outline', 'SOLIDIFY')
    mod.thickness = w / sc; mod.offset = 1.0; mod.use_flip_normals = True
    mod.use_even_offset = False; mod.use_rim = False
    mod.material_offset = len(obj.data.materials) - 1
    return obj

def smooth(obj):
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def link(obj):
    bpy.context.scene.collection.objects.link(obj); return obj

def prim(kind, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), mat=None, name='o', w=0.06, seg=40, outline=True, sm=True, **kw):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    if kind == 'sphere': bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    elif kind == 'ico': bmesh.ops.create_icosphere(bm, subdivisions=kw.get('sub', 3), radius=1)
    elif kind == 'cube': bmesh.ops.create_cube(bm, size=2)
    elif kind == 'cyl': bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=1, radius2=kw.get('top', 1), depth=2)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    o.location = loc; o.scale = scale; o.rotation_euler = rot
    if mat: me.materials.append(mat)
    if sm and kind in ('sphere', 'ico', 'cyl'):
        smooth(o)
        if kind == 'cyl':
            for p in me.polygons:
                if abs(p.normal.z) > 0.9: p.use_smooth = False
    if outline: line(o, w)
    return o

def mesh_obj(name, verts, faces, mat=None, w=0.06, outline=True, sm=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); link(o)
    if mat: me.materials.append(mat)
    if sm: smooth(o)
    if outline: line(o, w)
    return o

def sun(direction_euler, strength=3.2, angle_deg=0.6):
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = strength; d.angle = math.radians(angle_deg)
    o = bpy.data.objects.new('sun', d); link(o); o.rotation_euler = direction_euler
    return o

def sky(top, horizon, ground=None):
    s = bpy.context.scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputWorld')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*hexcol(horizon), 1)
    ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = (*hexcol(top), 1)
    L.new(sep.outputs['Z'], ramp.inputs[0])
    lp = N.new('ShaderNodeLightPath')
    bg = N.new('ShaderNodeBackground'); L.new(ramp.outputs[0], bg.inputs[0])
    dark = N.new('ShaderNodeBackground'); dark.inputs[1].default_value = 0.0
    mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(dark.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])

def camera(lens=32):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.clip_end = 2000
    o = bpy.data.objects.new('cam', c); link(o); bpy.context.scene.camera = o
    return o

def look(cam, pos, target):
    cam.location = pos
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
