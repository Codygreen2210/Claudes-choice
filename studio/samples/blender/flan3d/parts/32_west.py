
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
