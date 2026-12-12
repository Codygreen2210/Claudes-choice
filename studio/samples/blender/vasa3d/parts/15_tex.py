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
