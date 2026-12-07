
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
