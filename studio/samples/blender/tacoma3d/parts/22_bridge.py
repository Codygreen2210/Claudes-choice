# ================================================================ the bridge (1940): 2,800 ft main span, 1,100 ft side spans, a 39 ft wide two-lane deck stiffened only by
# 8 ft deep solid plate girders, 195 ft over the water. Built to real size in metres. Towers at x = +-X_T; the deck is a set of meshes whose vertices
# are moved every frame by the motion (rolling waves, then the one-node twist); the falling 600 ft piece is cut out of the main span.
X_T = 426.7; L_MAIN = 2 * X_T; X_ANC = 762.0; DZ = 59.4; TT = 130.0
Y_G = 5.85                                    # girder / cable planes (39 ft apart)
ZC = -0.75                                    # the twist axis (about mid-girder), road-top relative
XA, XB = 80.0, 80.0 + 182.9                   # the 600 ft piece that falls (east half of the main span)
M_PAINT = pbr('ph:green_metal_rust', 0.35, 'paint', tint=(0.55, 0.66, 0.6), sat=0.35, boxp=True); haze(M_PAINT)
M_ROAD = pbr('ph:brushed_concrete', 0.25, 'road', tint=(0.82, 0.8, 0.76), boxp=True); haze(M_ROAD)
M_CONC = pbr('ph:brushed_concrete', 0.08, 'pier', tint=(0.7, 0.68, 0.64), boxp=True); haze(M_CONC)
M_CABLE = mat('cable', (0.16, 0.17, 0.16), 0.45, 0.6); haze(M_CABLE)
M_LAMP = mat('lampglass', (0.85, 0.84, 0.78), 0.2); haze(M_LAMP)
M_STRIPE = mat('stripe', (0.78, 0.76, 0.7), 0.6); haze(M_STRIPE)

# ---------------------------------------------------------------- deck geometry (local: x along, y across, z up from the road top at the centre line)
def _ext(prof, xs, vs, fs, cap0=True, cap1=True):
    """extrude a closed (y, z) profile along xs"""
    n = len(prof); b0 = len(vs)
    for x in xs:
        for (y, z) in prof: vs.append((x, y, z))
    for i in range(len(xs) - 1):
        for k in range(n): k2 = (k + 1) % n; fs.append((b0 + i * n + k, b0 + i * n + k2, b0 + (i + 1) * n + k2, b0 + (i + 1) * n + k))
    if cap0: fs.append(tuple(b0 + k for k in range(n))[::-1])
    if cap1: fs.append(tuple(b0 + (len(xs) - 1) * n + k for k in range(n)))
def _box(c, s, vs, fs, rz=0.0):
    b0 = len(vs); cx, cy, cz = c; sx, sy, sz = s[0] / 2, s[1] / 2, s[2] / 2
    for dz in (-sz, sz):
        for dx, dy in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
            if rz: dx, dy = dx * math.cos(rz) - dy * math.sin(rz), dx * math.sin(rz) + dy * math.cos(rz)
            vs.append((cx + dx, cy + dy, cz + dz))
    fs += [(b0, b0 + 3, b0 + 2, b0 + 1), (b0 + 4, b0 + 5, b0 + 6, b0 + 7), (b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7)]
P_ROAD = [(-3.96, 0.0), (3.96, 0.0), (3.96, -0.22), (-3.96, -0.22)]
def P_CURB(s): return [(s * 3.96, -0.02), (s * 4.12, -0.02), (s * 4.12, 0.2), (s * 3.96, 0.2)][::s]
def P_WALK(s): return [(s * 4.12, -0.06), (s * 5.78, -0.06), (s * 5.78, 0.16), (s * 4.12, 0.16)][::s]
def P_GIRD(s):                                 # an I: bottom flange, web, top flange (8 ft deep)
    pts = [(5.6, -2.0), (6.1, -2.0), (6.1, -1.93), (5.88, -1.93), (5.88, 0.47), (6.1, 0.47), (6.1, 0.54), (5.6, 0.54), (5.6, 0.47), (5.82, 0.47), (5.82, -1.93), (5.6, -1.93)]
    return [(s * y, z) for y, z in pts][::s]
DECK = []                                      # each: dict(obj, base (N,3) local, mat slots)
def deck_piece(name, x0, x1, step=3.0, road=True, sides=True, extras=True):
    vs = []; fs = []; mi = []
    xs = list(np.arange(x0, x1, step)) + [x1]
    def add(fn, m_):
        n0 = len(fs); fn(); mi.extend([m_] * (len(fs) - n0))
    if road: add(lambda: _ext(P_ROAD, xs, vs, fs), 1)
    if sides:
        for s in (-1, 1):
            add(lambda s=s: _ext(P_CURB(s), xs, vs, fs), 1); add(lambda s=s: _ext(P_WALK(s), xs, vs, fs), 1); add(lambda s=s: _ext(P_GIRD(s), xs, vs, fs), 0)
    if extras:
        def fb():
            for x in np.arange(x0 + 2.0, x1 - 1.0, 7.62): _box((x, 0, -1.05), (0.35, 11.5, 1.6), vs, fs)                       # floor beams
        add(fb, 0)
        def lat():
            for x in np.arange(x0 + 2.0, x1 - 8.0, 7.62):                                                                    # lateral bracing (an X between beams)
                for sgn in (-1, 1): _box((x + 3.81, 0, -1.78), (0.18, 13.0, 0.12), vs, fs, rz=sgn * math.atan2(7.62, 11.4))
        add(lat, 0)
        def rail():
            for s in (-1, 1):
                _ext([(s * 5.82, 1.02), (s * 5.88, 1.02), (s * 5.88, 1.08), (s * 5.82, 1.08)][::s], xs, vs, fs)          # a pipe rail on posts over the girder
                for x in np.arange(x0 + 0.6, x1, 2.4): _box((x, s * 5.85, 0.8), (0.06, 0.06, 0.5), vs, fs)
        add(rail, 0)
        def lamps():
            for x in np.arange(x0 + 10.0, x1 - 3.0, 30.48):                                                                 # lamp posts every 100 ft, both sides
                for s in (-1, 1):
                    _box((x, s * 5.85, 3.2), (0.16, 0.16, 5.3), vs, fs); _box((x, s * 5.2, 5.75), (0.1, 1.3, 0.1), vs, fs)
        add(lamps, 0)
        def lampheads():
            for x in np.arange(x0 + 10.0, x1 - 3.0, 30.48):
                for s in (-1, 1): _box((x, s * 4.6, 5.62), (0.36, 0.36, 0.32), vs, fs)
        add(lampheads, 2)
        def stripe():
            for x in np.arange(x0 + 1.0, x1 - 3.0, 9.0): _box((x + 1.5, 0, 0.004), (3.0, 0.12, 0.012), vs, fs)              # the centre line
        add(stripe, 3)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate(); me.update()
    for p_, m_ in zip(me.polygons, mi): p_.material_index = m_; p_.use_smooth = False
    o = obj(name, me, M_PAINT)
    for m_ in (M_ROAD, M_LAMP, M_STRIPE): o.data.materials.append(m_)
    d = dict(obj=o, base=np.array(vs, dtype=np.float64), x0=x0, x1=x1, fall=None); DECK.append(d); return d
# the spans: west side, main (west part, the four falling pieces, east part), east side. The road slab runs through the towers; girders and walks stop at them.
D_WS = deck_piece('deck_ws', -X_ANC, -X_T - 1.9)
D_MW = deck_piece('deck_mw', -X_T + 1.9, XA)
FALLX = [XA, XA + 46.0, XA + 91.0, XA + 138.0, XB]
D_F = [deck_piece(f'deck_f{k}', FALLX[k], FALLX[k + 1]) for k in range(4)]
D_ME = deck_piece('deck_me', XB, X_T - 1.9)
D_ES = deck_piece('deck_es', X_T + 1.9, X_ANC)
for s in (-1, 1): deck_piece(f'deck_tw{s}', s * X_T - 1.95, s * X_T + 1.95, 1.3, True, False, False)        # road slab between the tower legs
# the approach roads on the bluffs (rest on the land)
for s in (-1, 1): box(f'approach{s}', (420, 8.2, 0.5), (s * (X_ANC + 205), 0, DZ - 0.25), M_ROAD)

# ---------------------------------------------------------------- the motion
MOT = dict(gal=0.0, tw=0.0, tw_t0=0.0)          # galloping amplitude (m), twist amplitude (rad), twist phase start
GAL_K = 2 * math.pi / 230.0; GAL_W = 2 * math.pi / 3.4; TW_P = 5.0
def deck_wt(x, t):
    """vertical displacement w (m) and twist th (rad) at x (array ok)"""
    x = np.asarray(x, dtype=np.float64); ax = np.abs(x)
    main = ax < X_T
    env = np.where(main, np.sin(np.pi * (x + X_T) / L_MAIN), 0.55 * np.sin(np.pi * np.clip((ax - X_T) / (X_ANC - X_T), 0, 1)))
    w = MOT['gal'] * env * np.sin(GAL_K * x - GAL_W * t) * np.where(main, 1.0, 0.7)
    th = np.where(main, MOT['tw'] * np.sin(2 * np.pi * (x + X_T) / L_MAIN) * math.sin(2 * math.pi * (t - MOT['tw_t0']) / TW_P), 0.0)
    return w, th
def deform(base, t):
    w, th = deck_wt(base[:, 0], t); c, s = np.cos(th), np.sin(th); y = base[:, 1]; z = base[:, 2] - ZC
    out = np.empty_like(base); out[:, 0] = base[:, 0]; out[:, 1] = y * c - z * s; out[:, 2] = DZ + ZC + y * s + z * c + w
    return out
def deck_mat(x, y, t, z=0.0):
    """world matrix of a thing riding on the deck at (x, y), road-top height z: twisted and pitched with the road"""
    w, th = deck_wt([x - 1.5, x, x + 1.5], t); th0 = float(th[1]); pitch = math.atan2(float(w[2] - w[0]), 3.0)
    p = deform(np.array([[x, y, z]]), t)[0]
    return Matrix.Translation(Vector(p)) @ Matrix.Rotation(th0, 4, 'X') @ Matrix.Rotation(-pitch, 4, 'Y')
def _set_verts(o, arr):
    o.data.vertices.foreach_set('co', arr.astype(np.float32).ravel()); o.data.update()

# ---------------------------------------------------------------- the falling piece: each quarter lets go in turn, drops 195 ft, rolls, and goes under
FALL_DT = [0.0, 0.35, 0.15, 0.55]               # when each part lets go after T_FALL (the middle two first)
FALL_ROT = [(R(14), R(-4)), (R(-9), R(2)), (R(11), R(3)), (R(-16), R(-5))]
def fall_tf(k, t):
    """(started, matrix) for falling piece k at time t: rigid, about its own centre at the moment it let go"""
    t0 = T_FALL + FALL_DT[k]
    if t < t0: return False, None
    tau = t - t0; c = Vector(((FALLX[k] + FALLX[k + 1]) / 2, 0.0, DZ - 0.8))
    t_hit = math.sqrt(2 * (DZ - 1.0) / 9.81)
    drop = 0.5 * 9.81 * tau * tau if tau < t_hit else (DZ - 1.0) + 9.81 * t_hit * 0.18 * (tau - t_hit) + 1.5 * (tau - t_hit) ** 2
    rk = min(1.0, tau / t_hit); rx, ry = FALL_ROT[k]
    M = Matrix.Translation(c - Vector((0, 0, drop))) @ Matrix.Rotation(rx * rk * rk, 4, 'X') @ Matrix.Rotation(ry * rk, 4, 'Y') @ Matrix.Translation(-c)
    return True, M
_FROZEN = {}
def deck_frame(t):
    for d in DECK:
        o = d['obj']; o.hide_render = False
        k = next((i for i, dd in enumerate(D_F) if dd is d), None)
        if k is not None:
            on, M = fall_tf(k, t)
            if on:
                if k not in _FROZEN: _FROZEN[k] = deform(d['base'], T_FALL + FALL_DT[k])
                fr = _FROZEN[k]; Mn = np.array(M); arr = fr @ Mn[:3, :3].T + Mn[:3, 3]
                _set_verts(o, arr); o.hide_render = float(M.translation.z) + DZ < -25.0; continue
            _FROZEN.pop(k, None)
        _set_verts(o, deform(d['base'], t))

# ---------------------------------------------------------------- the main cables (17.5 in) and the suspenders (every 50 ft)
def cable_z0(x):
    ax = abs(x)
    if ax <= X_T: return DZ + 2.6 + (TT - DZ - 2.6) * (x / X_T) ** 2
    u = (ax - X_T) / (X_ANC - X_T); return TT + (DZ + 1.5 - TT) * u - 9.0 * 4 * u * (1 - u)
CXS = np.concatenate([np.linspace(-X_ANC, -X_T, 60, endpoint=False), np.linspace(-X_T, X_T, 240, endpoint=False), np.linspace(X_T, X_ANC, 61)])
CAB_SEG = 10
def _cable_mesh(name):
    vs = []; fs = []; n = CAB_SEG
    for x in CXS:
        for k in range(n): vs.append((float(x), 0.0, 0.0))
    for i in range(len(CXS) - 1):
        for k in range(n): k2 = (k + 1) % n; fs.append((i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p_ in me.polygons: p_.use_smooth = True
    return obj(name, me, M_CABLE)
CABLES = {s: _cable_mesh(f'cable{s}') for s in (-1, 1)}
_ang = np.linspace(0, 2 * np.pi, CAB_SEG, endpoint=False); CAB_R = 0.32
SUSX = np.array([x for x in np.arange(-X_ANC + 15.24, X_ANC - 5, 15.24) if abs(abs(x) - X_T) > 4.0])
def _sus_mesh(name, n):
    vs = [(0, 0, 0)] * (8 * n); fs = []
    for i in range(n):
        b0 = 8 * i; fs += [(b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); return obj(name, me, M_CABLE)
SUS = {s: _sus_mesh(f'sus{s}', len(SUSX)) for s in (-1, 1)}
SUS_R = 0.09
_SUS_FALL = (SUSX > XA - 1) & (SUSX < XB + 1)
SNAP_T = {}                                       # suspender index -> the moment it snaps (east end of the piece first, running west)
_fi = np.where(_SUS_FALL)[0]
for j, i in enumerate(sorted(_fi, key=lambda i: -SUSX[i])): SNAP_T[int(i)] = T_SNAP + 0.11 * j + 0.05 * h1(i)
def edge_dz(x, s, t):
    """how far the girder top at (x, side s) has moved up from rest"""
    b = np.stack([x, np.full_like(x, s * Y_G), np.full_like(x, 0.54)], 1); return deform(b, t)[:, 2] - (DZ + 0.54), deform(b, t)
def cables_frame(t):
    for s in (-1, 1):
        dz, _ = edge_dz(CXS, s, t); dz = np.where(np.abs(CXS) < X_T, dz, dz * 0.3)
        # after the piece goes the cables spring up over it (they lost its weight)
        if t > T_FALL:
            k = smooth(T_FALL, T_FALL + 3.0, t); bump = 9.0 * k * np.exp(-((CXS - (XA + XB) / 2) / 160.0) ** 2); dz = dz * (1 - k * 0.6) + bump
        cz = np.array([cable_z0(x) for x in CXS]) + dz
        arr = np.zeros((len(CXS), CAB_SEG, 3)); arr[:, :, 0] = CXS[:, None]; arr[:, :, 1] = s * Y_G + CAB_R * np.cos(_ang)[None, :]; arr[:, :, 2] = cz[:, None] + CAB_R * np.sin(_ang)[None, :]
        _set_verts(CABLES[s], arr.reshape(-1, 3))
        cz_s = np.interp(SUSX, CXS, cz)
        _, bot = edge_dz(SUSX, s, t)
        top = np.stack([SUSX, np.full_like(SUSX, s * Y_G), cz_s - CAB_R], 1)
        bot = bot.copy()
        for i in np.where(_SUS_FALL)[0]:
            ts = SNAP_T[int(i)]
            if t >= ts:                           # snapped: the upper end whips up and hangs from the cable, short and swinging
                u = t - ts; ln = max(2.5, (top[i, 2] - bot[i, 2]) * math.exp(-u * 3.5)) * (1.0 - smooth(5.0, 6.0, u) * 0.999)   # (gone before the camera comes in close)
                sw = 1.2 * math.exp(-u * 1.2) * math.sin(u * 9.0 + i)
                bot[i] = top[i] + np.array([sw * 0.5, sw, -ln])
            else:
                k_ = next(kk for kk in range(4) if FALLX[kk] <= SUSX[i] <= FALLX[kk + 1] + 1e-6)
                on, M = fall_tf(k_, t)
                if on:
                    p = Vector((SUSX[i], s * Y_G, 0.54)); fr = Vector(deform(np.array([[p.x, p.y, p.z]]), T_FALL + FALL_DT[k_])[0]); bot[i] = np.array(M @ fr)
        n = len(SUSX); arr = np.zeros((n, 8, 3))
        offs = np.array([(-SUS_R, -SUS_R), (SUS_R, -SUS_R), (SUS_R, SUS_R), (-SUS_R, SUS_R)])
        for k in range(4):
            arr[:, k, 0] = bot[:, 0] + offs[k, 0]; arr[:, k, 1] = bot[:, 1] + offs[k, 1]; arr[:, k, 2] = bot[:, 2]
            arr[:, k + 4, 0] = top[:, 0] + offs[k, 0]; arr[:, k + 4, 1] = top[:, 1] + offs[k, 1]; arr[:, k + 4, 2] = top[:, 2]
        _set_verts(SUS[s], arr.reshape(-1, 3))

# ---------------------------------------------------------------- the towers (steel, two legs, struts and X bracing above the traffic) on concrete piers
def tower(sx):
    x0 = sx * X_T; vs = []; fs = []
    def leg(s):                                                         # tapered box leg 2.6 x 3.6 m at the base to 1.9 x 2.6 at the top
        b0 = len(vs); z0, z1 = 8.0, TT + 2.0
        for z, (hy, hx) in ((z0, (1.3, 1.8)), (z1, (0.95, 1.3))):
            for dx, dy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)): vs.append((x0 + dx, s * 6.9 + dy, z))
        fs.extend([(b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7), (b0 + 4, b0 + 5, b0 + 6, b0 + 7)])
    leg(-1); leg(1)
    def strut(z, h): _box((x0, 0, z), (1.6, 12.0, h), vs, fs)
    strut(DZ - 2.9, 1.6); strut(DZ + 7.2, 1.8); strut(TT + 1.2, 2.6); strut(TT - 30.0, 1.4); strut(34.0, 1.4)
    def xbr(z0_, z1_):                                                  # an X between the legs
        for sgn in (-1, 1):
            p0 = Vector((x0, -sgn * 5.9, z0_)); p1 = Vector((x0, sgn * 5.9, z1_)); c_ = (p0 + p1) / 2; ln = (p1 - p0).length; ang = math.atan2(p1.z - p0.z, p1.y - p0.y)
            b0 = len(vs)
            for dz in (-0.35, 0.35):
                for dx, dy in ((-0.45, -ln / 2), (0.45, -ln / 2), (0.45, ln / 2), (-0.45, ln / 2)):
                    yy = dy * math.cos(ang) - dz * math.sin(ang); zz = dy * math.sin(ang) + dz * math.cos(ang); vs.append((c_.x + dx, c_.y + yy, c_.z + zz))
            fs.extend([(b0, b0 + 3, b0 + 2, b0 + 1), (b0 + 4, b0 + 5, b0 + 6, b0 + 7), (b0, b0 + 1, b0 + 5, b0 + 4), (b0 + 1, b0 + 2, b0 + 6, b0 + 5), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0 + 3, b0, b0 + 4, b0 + 7)])
    xbr(DZ + 8.1, TT - 30.7); xbr(TT - 29.3, TT + 0.0); xbr(9.0, 33.3); xbr(34.7, DZ - 3.7)
    me = bpy.data.meshes.new(f'tower{sx}'); me.from_pydata(vs, [], fs); me.validate(); me.update(); o = obj(f'tower{sx}', me, M_PAINT); bevel(o, 0.06, 1)
    for s in (-1, 1): box(f'saddle{sx}{s}', (4.0, 1.6, 1.4), (x0, s * Y_G, TT + 0.2), M_PAINT, bv=0.2)      # cable saddles on the tower tops
    pier = prim('cylinder', f'pier{sx}', M_CONC, loc=(x0, 0, -12.0), radius=1.0, depth=40.0, vertices=48, scale=(7.5, 13.0, 1.0)); bevel(pier, 0.3, 2)
    return o
TOWERS = [tower(-1), tower(1)]
for s in (-1, 1):                                                       # the anchorages: concrete blocks where the cables go into the bluffs
    box(f'anch{s}', (26, 24, 16), (s * (X_ANC + 10.0), 0, DZ - 6.0), M_CONC, bv=0.4)
DECK_OBJS = [d['obj'] for d in DECK]
