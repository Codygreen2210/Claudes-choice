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
