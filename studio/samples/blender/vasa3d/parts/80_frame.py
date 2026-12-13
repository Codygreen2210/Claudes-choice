# ================================================================ the story clock, the ship's motion, the camera, and frame(t)
VOt = VO
W1, W2, W3 = 6.64, 28.76, 65.5                     # white-outs: hook -> a month before at the quay; -> launch day; -> the museum today
def white_k(t): return max(math.exp(-((t - w_) / 0.17) ** 2) for w_ in (W1, W2, W3))
# ---------------------------------------------------------------- the age of the wood (0 new, 1 after 333 years in the mud): darkens every ship material
AGE_MATS = [M_HULL, M_DECK, M_LID, M_CARVE, M_SPAR, M_CARR, M_SAIL, M_ROPE, M_LANT]
for m_ in AGE_MATS:
    nt = m_.node_tree; b = nt.nodes['Principled BSDF']; src = base_col_socket(m_)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; nt.links.new(objattr(nt, 'age'), mx.inputs['Factor'])
    if src: nt.links.new(src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = b.inputs['Base Color'].default_value
    mx.inputs['B'].default_value = (0.26, 0.2, 0.15, 1); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
M_BRONZE.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.32
TOPS = [o for o in SHIP_ALL if o.name.endswith(('_top', '_platform')) or o.name.startswith(('yard_', 'topshroud', 'stay', 'flagstaff'))] + [bpy.data.objects['yard_mizzen']]
SAIL_OBJS = [s_['o'] for s_ in SAILS.values()]
# the murk box spans the quay (line 2 dips under the bow) and the wreck
MURK.location = (125.0, -54.0, SEA_Z / 2 - 0.8); MURK.scale = (580 / 420, 360 / 420, 1.0)
# ---------------------------------------------------------------- her path out: a curve from the quay to where she sinks, walked by arc length
_P0, _P1, _P2 = DOCK.copy(), V3(130.0, 6.0, 0.0), SINK.copy()
def _bez(u): return _P0 * (1 - u) ** 2 + _P1 * 2 * (1 - u) * u + _P2 * u * u
_us = np.linspace(0, 1, 400); _pts = [_bez(u) for u in _us]; _arc = np.concatenate([[0], np.cumsum([(_pts[i + 1] - _pts[i]).length for i in range(399)])])
PATH_L = float(_arc[-1])
def path_at(s):
    u = float(np.interp(clamp(s, 0, PATH_L), _arc, _us)); p = _bez(u); d = _bez(min(1, u + 1e-3)) - _bez(max(0, u - 1e-3))
    return p, math.atan2(d.y, d.x)
T_CAST, T_GUST1, T_GUST2, T_DOWN, T_BOTTOM = 29.6, 34.0, 37.4, 40.6, 45.0
def s_launch(t):
    return 2.0 * smooth(T_CAST, 31.2, t) + (PATH_L - 14.0) * smooth(31.0, 33.8, t) + min(12.0, 1.4 * max(0.0, t - 33.8))
BOTTOM_Z = SEA_Z + 4.8 + 0.4
T_LIFT0, T_LIFT1 = 61.0, 64.3; LIFT_Z = -2.4
def test_y(t, lag=0.0):
    """the 30 men's side-to-side run on the quay (a month before): their offset across the deck, +y = port"""
    return 3.6 * math.sin(2 * math.pi * (t - 16.4 - lag) / 3.6) * smooth(16.2, 16.9, t) * (1 - smooth(23.1, 23.9, t))
def test_amp(t): return R(1.5) + R(10.5) * smooth(16.8, 22.6, t) ** 1.3
def ship_state(t):
    """where she is and how she lies: loc, yaw, roll (negative = port side down), pitch (negative = bow down), and what scene we're in"""
    if t < W1:                                   # the hook: out in the harbour on launch day, guns firing a salute
        p, yaw = path_at(55.0 + 1.6 * t); roll = R(-1.5) + R(0.6) * math.sin(t * 1.3); return dict(loc=p, yaw=yaw, roll=roll, pitch=R(0.3) * math.sin(t * 0.9), mode='hook')
    if t < W2:                                   # a month before, at the quay: the stability test
        roll = -test_amp(t) * test_y(t, 0.45) / 3.6 * (1 - smooth(23.2, 27.5, t)) + R(0.3) * math.sin(t * 1.1)
        return dict(loc=DOCK.copy(), yaw=0.0, roll=roll, pitch=0.0, mode='dock')
    if t < T_DOWN:                               # launch day: off the quay, the gusts, the sea in at the ports
        p, yaw = path_at(s_launch(t))
        g1 = R(-11) * (smooth(T_GUST1, 35.0, t) - smooth(35.0, 36.6, t) * 0.72)
        g2 = R(-16) * smooth(T_GUST2, 38.4, t) + R(-16) * smooth(38.4, 39.6, t) + R(-18) * smooth(39.6, T_DOWN, t)
        roll = g1 * (1 - smooth(T_GUST2 - 0.4, T_GUST2 + 0.2, t)) + (R(-3) * smooth(36.0, 37.0, t)) * (1 - smooth(T_GUST2 - 0.4, T_GUST2 + 0.2, t)) + g2 + R(0.5) * math.sin(t * 1.2)
        return dict(loc=p, yaw=yaw, roll=roll, pitch=R(-2) * smooth(38.5, T_DOWN, t), mode='launch')
    p, yaw = path_at(PATH_L)
    if t < T_LIFT0:                              # down, then 333 years on the bottom
        k = smooth(T_DOWN, T_BOTTOM, t); kk = k ** 1.6
        z = lerp(0.0, BOTTOM_Z, kk); roll = lerp(R(-50), R(-4), smooth(T_DOWN + 1.0, T_BOTTOM, t)); pitch = R(-7) * math.sin(math.pi * k) + R(1.5) * k
        return dict(loc=V3(p.x, p.y, z), yaw=yaw, roll=roll, pitch=pitch, mode='under')
    if t < W3:                                   # 1961: up she comes
        k = smooth(T_LIFT0, T_LIFT1, t); z = lerp(BOTTOM_Z, LIFT_Z, k); roll = lerp(R(-4), R(-1), k)
        return dict(loc=V3(p.x, p.y, z), yaw=yaw, roll=roll, pitch=R(1.5) * (1 - k), mode='lift')
    return dict(loc=MUS + V3(0, 0, 6.2), yaw=0.0, roll=0.0, pitch=0.0, mode='museum')
def ship_frame(t):
    st = ship_state(t); M = Matrix.Translation(st['loc']) @ Matrix.Rotation(st['yaw'], 4, 'Z'); return M
# ---------------------------------------------------------------- camera keys: (time, position, target, lens, space) space 's' rides with the ship (no roll), 'w' is the world
CK = [
    (0.0, V3(-3.0, -13.5, 4.8), V3(-5.0, -6.3, 3.9), 26, 's'),
    (2.4, V3(4.0, -33.0, 8.0), V3(0, -2, 9.0), 24, 's'),
    (5.0, V3(26.0, -52.0, 14.0), V3(0, 0, 14.0), 22, 's'),
    (6.64, V3(30.0, -56.0, 15.0), V3(0, 0, 14.5), 22, 's'),
    (6.65, V3(-24.0, -16.0, 6.0), V3(0.0, 11.6, 4.0), 22, 'w'),
    (9.6, V3(-14.0, -16.0, 7.0), V3(2.0, 11.6, 3.5), 24, 'w'),
    (13.0, V3(40.0, -14.0, 2.2), V3(0.0, 11.6, 3.0), 24, 'w'),
    (14.1, V3(37.0, 6.5, -2.3), V3(0.0, 11.6, -1.4), 18, 'w'),
    (15.3, V3(37.5, 7.0, -2.0), V3(0.0, 11.6, -1.0), 18, 'w'),
    (16.4, V3(30.0, -6.0, 11.0), V3(4.0, 11.6, 6.5), 24, 'w'),
    (19.0, V3(26.0, -9.0, 13.0), V3(3.0, 11.6, 6.0), 23, 'w'),
    (22.6, V3(18.0, -15.0, 11.0), V3(2.0, 11.6, 6.0), 21, 'w'),
    (24.3, V3(42.0, -2.0, 8.0), V3(8.0, 12.0, 6.0), 22, 'w'),
    (25.9, V3(46.8, 26.0, 3.1), V3(20.0, 15.5, 4.8), 26, 'w'),
    (28.75, V3(47.4, 26.6, 3.2), V3(20.0, 15.5, 5.0), 26, 'w'),
    (28.77, V3(-30.0, 24.0, 6.5), V3(6.0, 11.6, 8.0), 22, 'w'),
    (31.0, V3(-20.0, 24.0, 24.0), V3(22.0, 2.0, 10.0), 20, 'w'),
    (32.3, V3(-60.0, -10.0, 45.0), V3(10.0, 0.0, 4.0), 20, 's'),
    (34.3, V3(-36.0, -56.0, 16.0), V3(0.0, 0.0, 8.0), 22, 's'),
    (35.7, V3(-30.0, -48.0, 12.0), V3(0.0, 0.0, 9.0), 22, 's'),
    (37.2, V3(-48.0, -4.0, 10.0), V3(0.0, 0.0, 6.0), 22, 's'),
    (38.7, V3(-12.0, 16.0, 2.6), V3(0.0, 5.5, 0.0), 22, 's'),
    (40.4, V3(-8.0, 14.0, 1.8), V3(2.0, 5.0, -0.4), 22, 's'),
    (41.4, V3(-12.0, 22.0, -1.0), V3(0.0, 3.0, -1.0), 22, 's'),
    (43.2, V3(-16.0, 20.0, 1.0), V3(0.0, 0.0, 0.0), 20, 's'),
    (45.6, V3(-18.0, 20.0, 3.5), V3(0.0, 0.0, 1.0), 20, 's'),
    (47.0, V3(-14.0, 16.0, 2.5), V3(-2.0, 0.0, 3.0), 26, 's'),
    (50.6, V3(-15.0, 15.0, 2.8), V3(-2.0, 0.0, 3.0), 26, 's'),
    (52.0, V3(-30.0, 18.0, 6.0), V3(0.0, 0.0, 2.0), 20, 's'),
    (54.6, V3(-30.0, -4.0, 7.0), V3(0.0, -2.0, 0.0), 20, 's'),
    (56.6, V3(-2.0, -13.5, -2.4), V3(5.5, -5.6, -3.4), 26, 's'),
    (58.4, V3(-4.0, -15.0, -1.8), V3(4.0, -4.5, -3.2), 24, 's'),
    (60.6, V3(-14.0, -22.0, 1.0), V3(0.0, 0.0, -1.5), 20, 's'),
    (62.0, V3(-34.0, -18.0, -20.0), V3(0.0, 0.0, -17.0), 20, 'k'),
    (63.4, V3(-44.0, -10.0, -3.2), V3(0.0, 0.0, -4.5), 20, 'k'),
    (65.49, V3(-48.0, -12.0, 5.0), V3(0.0, 0.0, 1.5), 20, 'k'),
    (65.51, MUS + V3(-44.0, -13.0, 4.0), MUS + V3(-10.0, 0.0, 8.0), 17, 'w'),
    (69.5, MUS + V3(-20.0, -13.0, 10.0), MUS + V3(6.0, 0.0, 9.0), 17, 'w'),
    (72.6, MUS + V3(-2.0, -12.5, 9.2), MUS + V3(18.0, 0.0, 8.0), 19, 'w'),
    (TOTAL + 0.1, MUS + V3(0.5, -12.0, 9.0), MUS + V3(20.0, 0.0, 7.8), 19, 'w'),
]
def _to_w(p, sp, t):
    if sp == 'w': return p.copy()
    if sp == 'k': return V3(SINK.x, SINK.y, 0) + Matrix.Rotation(path_at(PATH_L)[1], 3, 'Z') @ p      # the wreck site, fixed (the lift)
    return ship_frame(t) @ p
def ease(x): return x * x * x * (x * (6 * x - 15) + 10)
def camera_at(t):
    t = clamp(t, CK[0][0], CK[-1][0] - 1e-4)
    i = max(k for k in range(len(CK)) if CK[k][0] <= t); a_, b_ = CK[i], CK[min(i + 1, len(CK) - 1)]
    if b_[0] - a_[0] < 0.05: return _to_w(a_[1], a_[4], t), _to_w(a_[2], a_[4], t), a_[3]
    k = ease((t - a_[0]) / (b_[0] - a_[0]))
    return _to_w(a_[1], a_[4], t).lerp(_to_w(b_[1], b_[4], t), k), _to_w(a_[2], a_[4], t).lerp(_to_w(b_[2], b_[4], t), k), lerp(a_[3], b_[3], k)
# ---------------------------------------------------------------- frame
HARBOUR = SHORE_OBJS + [WATER, SEABED]
def _vis(objs, on):
    for o in objs: o.hide_render = not on
def set_age(a_):
    for o in SHIP_ALL: o['age'] = a_
def frame(f):
    t = story_t(f / FPS); st = ship_state(t); mode = st['mode']
    # ---- the ship
    SHIP.location = st['loc']; SHIP.rotation_mode = 'XYZ'; SHIP.rotation_euler = (st['roll'], st['pitch'], st['yaw'])
    def ship_M(): return Matrix.Translation(SHIP.location) @ SHIP.rotation_euler.to_matrix().to_4x4()
    launch_day = mode in ('hook', 'launch')
    if mode == 'hook': sails_set(1.0, 0.85, t=t); lids_open(1.0)
    elif mode == 'dock': sails_set(0.0, 0.0, t=t); lids_open(0.0)
    elif mode == 'launch':
        gust = 0.4 * (smooth(T_GUST1, 34.6, t) - smooth(35.0, 36.4, t)) + 0.7 * smooth(T_GUST2, 37.8, t)
        sails_set(smooth(T_CAST, 31.6, t), 0.55 + gust, t=t); lids_open(1.0)
    else: sails_set(1.0, 0.15, t=t); lids_open(1.0)
    flag_set(t, 0.5 if mode == 'dock' else 1.0 + (0.6 if mode == 'launch' and t > T_GUST1 else 0.0))
    age = smooth(51.4, 55.0, t) if t < W3 else 1.0; set_age(age)
    gone_sails = t > 52.2 and mode in ('under', 'lift', 'museum'); gone_tops = t > 53.4 and mode in ('under', 'lift', 'museum')
    gone_ropes = t > 52.8 and mode in ('under', 'lift')
    _vis(SAIL_OBJS, not gone_sails); _vis(TOPS, not gone_tops); _vis([FLAG], not gone_sails)
    _vis([r_ for r_ in ROPES if r_ not in TOPS], not gone_ropes)
    # x-ray and the glowing guns (lines 1-2), the climbing weight
    xr = smooth(7.1, 8.1, t) * (1 - smooth(15.4, 16.2, t)) if mode == 'dock' else 0.0
    for o in XR_OBJS: o['xr'] = xr
    for o in (DECK_MAIN, DECK_QTR, DECK_POOP): o['xr'] = xr * 0.85
    xr_gl = smooth(7.9, 9.2, t) * (1 - smooth(15.2, 16.0, t)) if mode == 'dock' else 0.0
    for p_ in PORTS: p_['gun']['glow'] = xr_gl * (0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 5 + p_['x'] * 0.4))) * (1.0 if p_['row'] == 1 else 0.7)
    CG.hide_render = not (mode == 'dock' and 11.8 < t < 15.9)
    CG.location = (0, 0, lerp(-1.2, 2.8, smooth(12.0, 13.6, t)))
    # ---- sailors (the test), the admiral
    on_test = mode == 'dock' and 15.8 < t < W2
    for s_ in SAILORS:
        o = s_['o']; o.hide_render = not on_test
        if not on_test: continue
        y_ = test_y(t * s_['spd'] + (1 - s_['spd']) * 16.4, s_['lag']) + s_['lane'] * 1.1; vy = test_y(t + 0.05, s_['lag']) - test_y(t - 0.05, s_['lag'])
        running = 16.6 < t < 23.6
        key = ('run', int(((s_['ph'] + (t - 16.4) * 1.7) % 1.0) * RUN_N)) if running else ('stand', 1)
        o.data = MAN_BAKED[key]
        face = 0.0 if vy < 0 else math.pi
        if not running: face = math.pi * 0.5 + R(20) * math.sin(s_['ph'] * 9)      # stopped: they turn to look aft at the admiral
        Ml = Matrix.Translation(V3(s_['x'], y_, 5.95 - MAN_LOW[key] + 0.15)) @ Matrix.Rotation(face, 4, 'Z')
        o.matrix_world = ship_M() @ Ml
    on_adm = mode == 'dock' and 23.0 < t < W2
    ADMIRAL.hide_render = not on_adm; ADM_HAT.hide_render = not on_adm
    if on_adm:
        k_ = ('stand', 1); ADMIRAL.data = MAN_BAKED[k_]; ADMIRAL.location = ADM_AT - V3(0, 0, MAN_LOW[k_]); ADMIRAL.rotation_euler = (0, 0, R(-75))
        ADM_HAT.location = ADMIRAL.location + V3(0.0, 0.02, HEAD_AT[k_] - 0.1); ADM_HAT.rotation_euler = (R(-4), 0, R(-75))
    # ---- the crowd on launch day
    on_crowd = launch_day and t < T_DOWN + 1.0
    for c_ in CROWD:
        o = c_['o']; o.hide_render = not on_crowd
        if on_crowd and c_['key'][0] == 'wave': o.data = MAN_BAKED[('wave', int((c_['ph'] + t * 0.9) % 1.0 * 4))]
    # ---- salute (hook): flash, then a growing drifting puff
    for o in PUFFS: o.hide_render = True
    for o in FLASHES: o.hide_render = True
    if mode == 'hook':
        ups = sorted([p_ for p_ in PORTS if p_['row'] == 1 and p_['side'] == -1], key=lambda p_: p_['x'])
        for k_, (t0, idx, _) in enumerate(SALUTE):
            p_ = ups[idx]; dt = t - t0; Mw = ship_M() @ p_['M']
            muzzle = Mw @ V3(0, 1.4, 0); out = (Mw.to_3x3() @ V3(0, 1, 0)).normalized()
            if -0.04 < dt < 0.1:
                fl = FLASHES[k_]; fl.hide_render = False; fl.location = muzzle + out * 0.6; fl.rotation_mode = 'QUATERNION'; fl.rotation_quaternion = (-out).to_track_quat('Z', 'Y')
                fl.scale = (1, 1, 1.0 + 4 * max(0, dt))
            for j_ in range(3):
                pf = PUFFS[k_ * 3 + j_]; d_ = dt - j_ * 0.05
                if d_ > 0 and d_ < 6.0:
                    pf.hide_render = False; r_ = 0.6 + 2.6 * (1 - math.exp(-d_ * 1.6)) + 0.35 * d_
                    pf.location = muzzle + out * (1.5 + 5.0 * (1 - math.exp(-d_ * 2.0)) + j_ * 1.2) + V3(0, 0, 0.5 * d_ + j_ * 0.4) + V3(-0.9 * d_, 0, 0)
                    pf.scale = (r_, r_ * 0.9, r_ * 0.85); pf['dens'] = 2.2 * math.exp(-d_ * 0.38) * smooth(-0.02, 0.12, d_)
    # ---- the gusts
    gk = 0.0; gc = None
    if mode == 'launch':
        for tg, amp in ((T_GUST1, 0.6), (T_GUST2, 1.0)):
            k_ = smooth(tg - 1.0, tg + 0.2, t) * (1 - smooth(tg + 1.4, tg + 2.6, t))
            if k_ > gk: gk = k_ * amp; gc = (tg, amp)
    GUST.hide_render = True
    Ms = ship_frame(t)
    if gk >= 0.02:
        tg, amp = gc; GUST['k'] = gk; GUST.location = Ms @ V3(0, lerp(-110, 10, smooth(tg - 1.8, tg + 0.8, t)), 0.04); GUST.rotation_euler = (0, 0, st['yaw'])
    for o, ox, oz, sp_, ph in STREAKS:
        o.hide_render = gk < 0.05
        if gk >= 0.05:
            o['k'] = gk; yy = -40 + ((t * 26 * (0.8 + 0.4 * ph) + ph * 80) % 80)
            o.location = Ms @ V3(ox, yy, sp_ + 2); o.rotation_euler = (0, 0, st['yaw'] + math.pi / 2)
    # ---- the sea pours in at the low ports; foam along her side; the splash as she goes
    pour = smooth(38.1, 38.8, t) * (1 - smooth(41.2, 42.0, t)) if mode in ('launch', 'under') else 0.0
    POUR_W.default_value = t * 3.0
    for k_, o in enumerate(POURS):
        kk = pour * clamp(1.4 - abs(LOW_PORTS[k_]['x'] - 2) / 24, 0.4, 1.0); o.hide_render = kk < 0.03
        o.matrix_basis = LOW_PORTS[k_]['M'] @ Matrix.Scale(max(0.05, kk), 4, V3(0, 1, 0)) @ Matrix.Scale(lerp(0.6, 1.0, kk), 4, V3(1, 0, 0))
    foam = smooth(38.0, 38.8, t) * (1 - smooth(42.0, 43.0, t)) if mode in ('launch', 'under') else (smooth(63.4, 64.2, t) * (1 - smooth(64.6, 65.4, t)) if mode == 'lift' else 0.0)
    nport = len(LOW_PORTS)
    for k_, o in enumerate(FOAM):
        o.hide_render = foam < 0.03
        if foam >= 0.03 and k_ < nport and mode != 'lift':        # white water swirling in at each low port as it meets the sea
            pw = ship_M() @ (LOW_PORTS[k_]['M'] @ V3(0, 0.5, 0)); r_ = foam * (0.55 + 0.25 * math.sin(t * 7 + k_)) * clamp(1.2 - abs(pw.z) * 0.8, 0, 1)
            o.hide_render = r_ < 0.05; o.location = V3(pw.x, pw.y, 0.04); o.scale = (r_ * 1.5, r_ * 1.5, r_ * 0.35); continue
        if foam >= 0.03:
            u_ = k_ / len(FOAM); x_ = lerp(-22, 24, u_); side = 1 if (mode != 'lift' or k_ % 2) else -1
            pw = Ms @ V3(x_, side * (half_w(x_, 0.0) + 0.4 + 0.8 * h1(k_)), 0.0); r_ = foam * (0.45 + 0.7 * h1(k_ + 7)) * (1 + 0.2 * math.sin(t * 6 + k_))
            o.location = V3(pw.x, pw.y, 0.03); o.scale = (r_ * 1.8, r_, r_ * 0.3)
    # ---- under the water: bubbles off the hull as she goes down
    bub_on = mode == 'under' and t < T_BOTTOM + 1.5
    for o, bx, by, bz, br, ph in BUBBLES:
        o.hide_render = not bub_on
        if bub_on:
            cyc = (t * 0.6 + ph) % 1.0; base = ship_M() @ V3(bx, by, bz)
            o.location = V3(base.x + 0.6 * math.sin(t * 3 + ph * 9), base.y, min(-0.15, base.z + cyc * 9.0)); o.scale = (br, br, br * 0.85)
    # ---- the king's letter drifts down in front of the lens (line 10)
    cp, ct, lens = camera_at(t)
    on_letter = 46.0 < t < 50.9
    LETTER.hide_render = not on_letter
    if on_letter:
        fwd = (ct - cp).normalized(); rt = fwd.cross(V3(0, 0, 1)).normalized(); up = rt.cross(fwd)
        u_ = (t - 46.0) / 4.9; pos = cp + fwd * 2.1 + up * lerp(1.6, -1.5, u_) + rt * (0.25 * math.sin(t * 1.7))
        LETTER.location = pos; LETTER.rotation_mode = 'QUATERNION'
        q = (-fwd).to_track_quat('Y', 'Z'); q = q @ Quaternion((0, 0, 1), R(180)) @ Quaternion((0, 1, 0), R(12) * math.sin(t * 2.1)) @ Quaternion((1, 0, 0), R(-10) + R(8) * math.sin(t * 1.3))
        LETTER.rotation_quaternion = q
    # ---- the mud (years), the divers, cables, pontoons
    SILT.hide_render = not (mode in ('under', 'lift') and t > 50.0)
    if not SILT.hide_render:
        SILT.location = ship_frame(min(t, T_LIFT0)) @ V3(0, 0, 0); SILT.location.z = lerp(SEA_Z - 2.6, SEA_Z - 0.4, smooth(51.4, 55.0, t)); SILT.rotation_euler = (0, 0, st['yaw'])
    for k_, o in enumerate(CLOUDS): o.hide_render = True
    dv_on = mode == 'under' and 55.6 < t < 60.8
    for k_, dv in enumerate(DIVERS):
        on = dv_on and (k_ == 0 or t > 56.4)
        for o in [dv['body'], dv['helm'], dv['lamp'], dv['hose']] + list(dv['helm'].children): o.hide_render = not on
        if not on: continue
        side = -1 if k_ == 0 else 1; xk = 6.0 if k_ == 0 else -8.0; key = ('dive', int((t * 1.3 + k_ * 0.5) % 1.0 * 3))
        dv['body'].data = MAN_BAKED[key]
        fp = Ms @ V3(xk, side * (BH * 0.62 + 1.9), 0.0); feet = V3(fp.x, fp.y, SEA_Z + 1.2)          # standing in the trench they dig beside the keel
        yaw_d = st['yaw'] + (0.0 if side < 0 else math.pi)
        dv['body'].location = feet - V3(0, 0, MAN_LOW[key]); dv['body'].rotation_euler = (0, 0, yaw_d + math.pi)
        head = dv['body'].matrix_world @ V3(0, 0.04, HEAD_AT[key] - 0.08)
        dv['helm'].location = head + V3(0, 0, -0.02); dv['helm'].rotation_euler = (R(-10), 0, yaw_d + math.pi)
        aim = Ms @ V3(xk, 0, -3.5)
        dv['lamp'].location = head + V3(0, 0, 0.2); dv['lamp'].rotation_mode = 'QUATERNION'; dv['lamp'].rotation_quaternion = (aim - dv['lamp'].location).to_track_quat('-Z', 'Y')
        dv['hose'].location = head + V3(0, 0, 0.25); dv['hose'].scale = (1, 1, (0 - head.z) / 32.0); dv['hose'].rotation_euler = (R(4) * math.sin(t + k_), 0, 0)
        for j_ in range(3):
            c_ = CLOUDS[k_ * 3 + j_]; c_.hide_render = False; d_ = (t * 0.5 + j_ / 3) % 1.0
            c_.location = feet + (aim - feet).normalized() * 1.2 + V3(0, 0, 0.6 + d_ * 1.4); r_ = 0.8 + 2.2 * d_; c_.scale = (r_, r_, r_ * 0.7); c_['dens'] = 0.6 * (1 - d_)
    n_cab = int(clamp((t - 56.8) / 0.55, 0, 6)) if mode in ('under', 'lift') and t > 56.8 else 0
    for k_, o in enumerate(CABLES): o.hide_render = k_ >= n_cab
    pon = mode in ('under', 'lift') and t > 58.2
    for k_, o in enumerate(PONTOONS):
        o.hide_render = not pon
        if pon: o.location = ship_frame(t) @ V3(0, (-1 if k_ == 0 else 1) * (BH + 12), 0); o.location.z = 0.4 + 0.25 * math.sin(t * 0.7 + k_); o.rotation_euler = (0, 0, st['yaw'])
    if pon:                                                     # the cables run from the pontoons down under her
        for o in CABLES: o.scale = (1, 1, 1)
    # ---- where we are: harbour or museum, under water or not; light; exposure
    museum = mode == 'museum'
    _vis(HARBOUR, not museum); _vis(HALL, museum)
    for v_ in VISITORS: v_.hide_render = not museum
    under = (not museum) and cp.z < -0.05
    water_set(t, under); MURK.hide_render = not under
    UWFILL.hide_render = not (under and mode in ('under', 'lift'))
    if not UWFILL.hide_render: UWFILL.location = (st['loc'].x, st['loc'].y, -3.0)
    murk_set(smooth(51.4, 55.0, t) * (1 - smooth(55.4, 56.4, t)) * 0.8, 0.55 if mode == 'dock' else (0.6 if mode == 'lift' else (0.6 + 0.4 * smooth(45.5, 47.5, t) if mode == 'under' else 1.0)))
    if museum: WBG.inputs['Strength'].default_value = 0.05; SUN.data.energy = 0.0
    else:
        flick = 1.0 + (0.22 * math.sin(t * 9.0) * smooth(51.6, 52.2, t) * (1 - smooth(54.6, 55.1, t)) if mode == 'under' else 0.0)
        sky_set(flick, 1.0 if under else 0.0)
    for w_ in WATER_BUMP: w_.default_value = 0.22 + 0.25 * gk
    exp_ = (0.3 if museum else 0.0) + (0.35 if under else 0.0) + 7.0 * white_k(t)
    S.view_settings.exposure = exp_
    # ---- the camera
    look(cp, ct, lens, 11.0 if under else 14.0, focus=ct)
