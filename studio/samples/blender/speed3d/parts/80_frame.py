# ================================================================ animation and the one continuous first-person shot
def key(t, p, q, lens): return (t, Vector(p), Vector(q), lens)
def interp(keys, t):
    if t <= keys[0][0]: k0 = k1 = keys[0]; u = 0.0
    elif t >= keys[-1][0]: k0 = k1 = keys[-1]; u = 0.0
    else:
        i = max(j for j in range(len(keys)) if keys[j][0] <= t); k0, k1 = keys[i], keys[i + 1]; u = sm((t - k0[0]) / (k1[0] - k0[0]))
    c0, c1 = k0[1], k1[1]; a0, a1 = k0[2], k1[2]
    d0 = (a0 - c0).normalized(); d1 = (a1 - c1).normalized(); cp = c0.lerp(c1, u); dr = d0.slerp(d1, u) if d0.dot(d1) > -0.99 else d1
    fl = lerp((a0 - c0).length, (a1 - c1).length, u)
    return cp, cp + dr * fl, lerp(k0[3], k1[3], u), u, k0, k1
LENS = 26
LANE_LENS = {'bullet': 50}
def lane_key(t, k, lens=None):
    L = LV[k]; return key(t, L['P'], L['P'] + L['look'] * 100.0, lens or LANE_LENS.get(L['nm'], LENS))
def mid_key(t, k0, k1, back=2.0, up=0.6):
    """half-way between two lanes, stepped back so we never pass through the frozen thing"""
    A, B_ = LV[k0], LV[k1]; p = (A['P'] + B_['P']) / 2 + Vector((0, -back, up)); d_ = (A['look'] + B_['look']).normalized()
    return key(t, p, p + d_ * 100.0, LENS)
CK = [lane_key(0.0, 0)]
MOVES = [(LV[0]['slow1'] + 0.3, B[2] + 0.75), (LV[1]['slow1'] + 0.35, B[4] + 0.55), (LV[2]['slow1'] + 0.35, B[6] + 1.0),
         (LV[3]['slow1'] + 0.35, B[8] + 0.9), (LV[4]['slow1'] + 0.55, B[10] + 0.6), (LV[5]['slow1'] + 0.25, B[12] + 0.55)]
for k, (t0, t1) in enumerate(MOVES):
    back = {0: 1.6, 1: 1.2, 2: 4.0, 3: 8.0, 4: 6.0, 5: 2.0}[k]; up = {0: 0.3, 1: 0.2, 2: 5.0, 3: -1.6, 4: -4.0, 5: 0.3}[k]
    CK += [lane_key(t0, k), mid_key((t0 + t1) / 2, k, k + 1, back, up), lane_key(t1, k + 1)]
# the meteor: hold, then step back and look up-left at the sky (the shooting star); then the big pull-back on all seven, frozen where they stopped
P7 = LV[6]['P']
CK += [lane_key(T_LOOKUP - 0.1, 6),
       key(T_LOOKUP + 0.9, P7 + Vector((-3.0, -7.0, 0.4)), P7 + Vector((-3.0, -7.0, 0.4)) + Vector((-0.45, 0.62, 0.64)) * 100, 24),
       key(T_REVEAL, P7 + Vector((-3.2, -7.4, 0.45)), P7 + Vector((-3.2, -7.4, 0.45)) + Vector((-0.47, 0.6, 0.64)) * 100, 24),
       key(T_REVEAL + 1.6, Vector((133.0, -18.0, 7.0)), Vector((60.0, 40.0, 7.0)), 18),
       key(TOTAL, Vector((133.8, -19.2, 7.3)), Vector((60.0, 40.0, 7.0)), 18)]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
FAR = Vector((0, 0, -500))
# ---- time of day: sun elevation keyed by line; night comes on as the sun goes under
SUNK = [(0.0, 52), (B[4], 40), (B[6], 22), (B[8], 8), (B[10], -1.0), (B[12], -10.0), (TOTAL, -13.0)]
SUN_ROT = R(250)
def sun_el(t):
    for (ta, ea), (tb, eb) in zip(SUNK, SUNK[1:]):
        if t <= tb: return R(lerp(ea, eb, smooth(ta, tb, t) if tb > ta else 1.0))
    return R(SUNK[-1][1])
TIRES = [o for o in CAR.children if o.name.startswith('car_tire') or o.name.startswith('car_rim')]
for o in TIRES: o.rotation_mode = 'ZYX'
SPARK_H = [(h1(k * 3.1), h1(k * 7.7 + 1), h1(k * 1.3 + 5)) for k in range(len(SPARKS))]


def place(L, d, t):
    """put level L's thing with its nose d metres from the lens, on its line"""
    o = L['o']; o.rotation_quaternion = L['q']
    o.location = L['P'] + L['look'] * EPS + L['dir'] * (d - EPS) - (L['q'] @ NOSE[L['nm']])     # it ends on the line of sight, whatever line it came in on


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    # ---- sky and light
    el = sun_el(t); night = smooth(R(3), R(-9), el) if el < R(3) else 0.0
    try: sky.sun_elevation = el; sky.sun_rotation = SUN_ROT
    except Exception: pass
    SKYSTR.outputs[0].default_value = 0.12 * (1 - 0.6 * night); NIGHT.outputs[0].default_value = night
    SUN.rotation_quaternion = sun_dir(el, SUN_ROT).to_track_quat('-Z', 'Y'); SUN.data.energy = 3.4 * smooth(R(-2), R(10), el)
    SUN.data.color = (1.0, lerp(0.62, 0.96, smooth(R(2), R(25), el)), lerp(0.4, 0.9, smooth(R(2), R(25), el)))
    MOON.data.energy = 0.22 * night
    for fl, nm in FLOODS:
        L_ = next(L for L in LV if L['nm'] == nm)
        fl.data.energy = FLOOD_E[nm] * max(night, 1.0 if nm == 'bullet' else 0.0) * max(smooth(L_['go'] - 0.8, L_['go'], t) * (1 - smooth(L_['slow1'] + 0.4, L_['slow1'] + 1.0, t)), smooth(T_REVEAL, T_REVEAL + 0.8, t))
    # ---- the seven things
    for k, L in enumerate(LV):
        d = dist_at(L, t); md = mode_at(L, t); o = L['o']
        if d is None: o.location = FAR; continue
        place(L, d, t)
        nm = L['nm']
        if nm == 'car':
            for tr in TIRES: tr.rotation_euler = (0, R(90), -d / 0.335)
        elif nm == 'ball':
            BALLS.rotation_euler = (-2 * math.pi * 0.857 * d, 0, R(12))
        elif nm == 'bullet':
            BULS.rotation_euler = (0, 2 * math.pi * d / 0.254, 0)
        elif nm == 'liner':
            for hb in FANS: hb.rotation_euler = (0, d * 0.35, 0)
        elif nm == 'jet':
            VAPOR.hide_render = True
        elif nm == 'meteor':
            METS.rotation_euler = (d * 0.004, d * 0.002, 0)
            MET_LT.energy = 1500.0 if d < 3000 else 0.0
            for i, (a_, b_, c_) in enumerate(SPARK_H):
                ph = (a_ + d * 0.02) % 1.0; sp_ = SPARKS[i]
                sp_.location = ((b_ - 0.5) * 3.0 * ph, MET_Y0 + 2 + ph * 40, (c_ - 0.5) * 3.0 * ph); sp_.scale = (1 - ph,) * 3
    # streak and halo for the things too quick to see at real speed
    STREAK.location = FAR; STREAK['glow'] = 0.0
    for L in (LV[5], LV[6]):
        d = dist_at(L, t)
        if L['nm'] == 'bullet' and d is not None and mode_at(L, t) == 'slow' and d > 0.06:
            # the slow-motion bullet drags a faint trace of bent air behind it (the 'bullet trace' shooters see)
            STREAK.location = L['P'] + L['look'] * EPS + L['dir'] * (d - EPS + 0.03); STREAK.rotation_mode = 'QUATERNION'; STREAK.rotation_quaternion = L['q']
            STREAK.scale = (0.0016, 1.6, 0.0016); STREAK['glow'] = 0.25; continue
        if L['nm'] != 'meteor': continue      # real motion blur draws the other real-speed runs (see 85_blur.py)
        # the meteor is a speck kilometres off: a glowing fireball streak so you can see it coming
        if d is None or mode_at(L, t) != 'real' or d < 3: continue
        ln_ = min(L['v'] / FPS, d * 0.9); r_ = max(0.002, d * (0.0007 if L['nm'] == 'bullet' else 0.004))
        STREAK.location = L['P'] + L['dir'] * d; STREAK.rotation_mode = 'QUATERNION'; STREAK.rotation_quaternion = L['q']
        g_ = 1.0 - d / L['Dreal']; r_ *= 1.0 + 3.0 * g_ * g_          # the fireball swells and brightens as it closes in
        STREAK.scale = (r_, ln_, r_); STREAK['glow'] = 1.0 + 2.0 * g_
    # ---- the shooting star far off (line 13): a slow streak across the high sky
    s_ = smooth(T_STAR - 0.3, T_STAR + 1.6, t)
    if T_STAR - 0.3 < t < T_STAR + 2.0:
        c0 = P7 + Vector((-2600, 3400, 3000)); c1 = P7 + Vector((-4200, 3100, 2500)); hd = c0.lerp(c1, s_); dv = (c1 - c0).normalized()
        SSTAR.location = hd; SSTAR.rotation_mode = 'QUATERNION'; SSTAR.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(-dv)
        SSTAR.scale = (5.0, 420.0 * min(1.0, s_ * 4), 5.0); SSTAR['glow'] = math.sin(math.pi * clamp((t - T_STAR + 0.3) / 2.3, 0, 1))
    else: SSTAR.location = FAR; SSTAR['glow'] = 0.0
    # ---- camera: rests at each lane; a flinch back when a thing stops; a whip to the next lane
    cp, ct, lens, u, k0, k1 = interp(CK, t)
    near = any(dist_at(L, t) is not None and dist_at(L, t) < 0.5 for L in LV)
    cp = cp + shake(t, 0.0015 if near else 0.006, 1.0, 1.1)
    for L in LV:
        for tn in (L['stop'], L['slow1']):
            if tn < t < tn + 0.6: cp = cp - L['dir'] * 0.012 * math.sin(math.pi * (t - tn) / 0.6) + shake(t, 0.004, 4.0, 15.0) * math.exp(-(t - tn) * 8)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
