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
