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
