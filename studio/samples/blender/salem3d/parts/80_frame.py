# ================================================================ animation and the one continuous camera move
def key(t, p, q, lens): return (t, Vector(p), Vector(q), lens)
def interp(keys, t):
    if t <= keys[0][0]: k0 = k1 = keys[0]; u = 0.0
    elif t >= keys[-1][0]: k0 = k1 = keys[-1]; u = 0.0
    else:
        i = max(j for j in range(len(keys)) if keys[j][0] <= t); k0, k1 = keys[i], keys[i + 1]; u = sm((t - k0[0]) / (k1[0] - k0[0]))
    c0, c1 = k0[1], k1[1]; a0, a1 = k0[2], k1[2]
    d0 = (a0 - c0).normalized(); d1 = (a1 - c1).normalized(); cp = c0.lerp(c1, u); dr = d0.slerp(d1, u) if d0.dot(d1) > -0.99 else d1
    fl = lerp((a0 - c0).length, (a1 - c1).length, u)
    return cp, cp + dr * fl, lerp(k0[3], k1[3], u)
def pop(t, t0, dur=0.25, over=0.3):
    u = clamp((t - t0) / dur, 0, 1); return max(1e-4, u + over * math.sin(math.pi * u)) if u > 0 else 1e-4


def unpop(t, t0, dur=0.25):
    return max(1e-4, 1 - smooth(t0, t0 + dur, t))


def slam(t, t0):
    """stamp scale: 2.4x down to 1 in 0.12 s, a squash wobble after; 1e-4 before"""
    u = clamp((t - t0) / 0.12, 0, 1)
    if u <= 0: return (1e-4,) * 3
    d = t - t0 - 0.12; sq = 0.1 * math.exp(-d * 16) * math.cos(d * 40) if d > 0 else 0.0
    s = 2.4 - 1.4 * u * u; return (s * (1 + sq), s, s * (1 - sq))


def hop(t, t0, h=0.02, n=1.0):
    d = t - t0; return h * abs(math.sin(d * 9)) * math.exp(-d * 3.5) if 0 < d < 1.6 * n else 0.0


def snap_ang(t, t0, a_open, wob_=0.06):
    """open at a_open, slams shut at t0 with a little bounce"""
    if t < t0 - 0.12: return a_open * (1 - 0.3 * t / (t0 - 0.12))                  # already creeping shut at frame one
    if t < t0: u = (t - (t0 - 0.12)) / 0.12; return 0.7 * a_open * (1 - u * u)
    d = t - t0; return wob_ * abs(math.sin(d * 20)) * math.exp(-d * 9)


def spring_ang(t, t0, a_):
    """closed, then springs open at t0 with an overshoot"""
    if t < t0: return 0.0
    d = t - t0; return a_ * (1 - math.exp(-d * 9) * math.cos(d * 18))



def spill(objs, src_pt, rest_fn, t, t0, t1, seed=0):
    """bits fly out of src_pt between t0 and t1 (staggered) and land at rest_fn(k)"""
    for k, (o, r_) in enumerate(objs):
        ts = t0 + (t1 - t0) * k / max(1, len(objs) - 1)
        u = clamp((t - ts) / 0.45, 0, 1)
        if t < ts: o.scale = (1e-4,) * 3; continue
        a = src_pt; b = rest_fn(k, r_)
        p = a.lerp(b, u); p.z = a.z + (b.z - a.z) * u * u + 0.12 * math.sin(math.pi * u) * (1 - u)
        o.location = p; o.scale = (1.0,) * 3




def CKL(t, k, p, q, lens):
    """a camera key in exhibit k's own frame"""
    return key(t, LW(k, *p), LW(k, *q), lens)


def wrap_t(t):
    """time measured from the loop seam: runs ... -2, -1, 0, 1, 2 ... across the end and the start of the video, so anything driven by it matches at the seam"""
    return t if t < TOTAL / 2 else t - TOTAL


C0 = ((0.1, -0.6, 1.2), (0.0, 0.1, 1.12), 28)                       # frame one: right on the flames (and the loop's last frame)
CK = [
    CKL(0.0, K0, *C0),
    CKL(T_VILLAGE, K0, (0.16, -1.15, 1.38), (0.0, 0.1, 1.12), 28),                                 # ease back: the village watching
    CKL(B[1] - 0.6, K0, (0.2, -1.6, 1.55), (0.0, 0.12, 1.12), 28),
    CKL(B[1] + 0.5, K1, (-0.05, -1.25, 1.35), (0.0, 0.08, 1.0), 30),                                # the girls
    CKL(B[2] - 0.55, K1, (0.0, -1.02, 1.27), (0.0, 0.08, 0.98), 30),
    CKL(B[2] + 0.5, K2, (0.05, -1.45, 1.68), (0.0, WALLY, 1.66), 30),                               # the list of the accused
    CKL(B[3] - 0.55, K2, (0.02, -1.28, 1.66), (0.0, WALLY, 1.64), 30),
    CKL(B[3] + 0.5, K3, (0.05, -1.35, 1.38), (0.0, 0.12, 1.02), 30),                                # the courtroom and the ghost
    CKL(T_JUDGES, K3, (0.02, -1.2, 1.36), (0.0, 0.15, 1.04), 30),
    CKL(T_GUILTY - 0.6, K3, (0.02, -0.72, 1.24), (0.02, 0.17, 1.03), 32),                             # in on the gavel
    CKL(B[5] - 0.3, K3, (0.02, -0.68, 1.23), (0.02, 0.17, 1.03), 32),
    CKL(B[5] + 0.45, K4, (0.0, -1.5, 1.55), (0.02, 0.3, 1.42), 30),                                # MYTH; the law book
    CKL(T_ENGLISH - 0.4, K4, (0.02, -1.45, 1.55), (0.04, 0.3, 1.42), 30),
    CKL(T_NINETEEN - 0.35, K4, (0.18, -0.95, 1.38), (0.26, 0.0, 1.05), 30),
    CKL(T_NINETEEN + 0.35, K5, (0.0, -1.2, 1.45), (0.0, 0.05, 1.05), 30),                           # Gallows Hill
    CKL(B[6] - 0.4, K5, (0.02, -1.1, 1.42), (0.0, 0.05, 1.05), 30),
    CKL(B[6] + 0.45, K6, (0.04, -1.15, 1.38), (0.0, 0.05, 1.2), 32),                                # Giles Corey
    CKL(B[7] - 0.45, K6, (0.02, -0.9, 1.32), (0.0, 0.05, 1.2), 32),
    CKL(B[7] + 0.5, K7, (0.05, -1.25, 1.42), (0.0, 0.05, 0.98), 30),                                # the stones
    CKL(T_PILED, K7, (0.03, -1.05, 1.32), (0.0, 0.04, 0.98), 30),
    CKL(B[8], K7, (0.0, -0.9, 1.24), (0.0, 0.03, 0.98), 31),
    CKL(T_MORE - 0.2, K7, (-0.02, -0.82, 1.22), (0.0, 0.03, 0.98), 31),
    CKL(B[9] - 0.45, K7, (-0.01, -0.8, 1.21), (0.0, 0.03, 0.98), 31),
    CKL(B[9] + 0.45, K8, (0.0, -1.3, 1.55), (0.0, 0.3, 1.42), 30),                                  # Martha
    CKL(B[10] - 0.25, K8, (0.02, -1.2, 1.53), (0.0, 0.3, 1.42), 30),
    CKL(B[10] + 0.6, K0, (0.18, -1.45, 1.5), (0.0, 0.12, 1.13), 28),                                 # back round to the fire ...
    CKL(TOTAL, K0, *C0),                                                                              # ... and in on the flames: frame one again
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


STONE_T = [T_PILED - 0.1 + (T_TOP + 0.5 - (T_PILED - 0.1)) * j / 5 for j in range(6)] + [B[8] + 0.1 + (T_MORE - 0.35 - B[8] - 0.1) * j / 4 for j in range(5)] + [T_MORE + 0.08]
SPOTE6 = SPOTS['e6']


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); tw = wrap_t(t)
    dim = 1 - 0.6 * smooth(T_WORSE - 0.5, T_WORSE, t) * (1 - smooth(B[7] + 0.2, B[7] + 0.9, t))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e * dim
    SPOTE6[0].data.energy = SPOTE6[1] * (1 + 0.8 * (1 - dim))
    # ---- exhibit 0: the flames race up the stake (driven by the seam time, so the end runs into frame one); the crowd bobs
    lvl = 0.22 + 0.78 * smooth(-1.3, 1.4, tw)
    fire_frame(FI0, tw, lvl, height=0.27, wid=0.075)
    for fg, p_, j in CROWD0: fg.location.z = p_[2] + 0.008 * abs(math.sin(tw * 4.5 + j * 1.3))
    LADY0.rotation_euler = (0, 0.05 * math.sin(tw * 5.0), 0)
    # ---- exhibit 1: the girls tremble, drop to the floor and twist; red marks pop; the grown-ups lean back
    fa = smooth(T_SCREAMED - 0.25, T_SCREAMED + 0.15, t)
    for j, g in enumerate(GIRLS1):
        s_ = (1.15, 1.1)[j]; tr = 0.05 * math.sin(t * 30 + j) * smooth(T_GIRLS - 0.3, T_GIRLS, t) * (1 - fa)
        tw_ = fa * 0.55 * math.sin(t * 8.5 + 2.1 * j) * (1 - 0.6 * smooth(B[2] + 0.5, B[2] + 1.0, t))
        g.rotation_euler = (-R(86) * fa, tw_ + tr, lerp((R(10), R(-15))[j], (R(90), R(-90))[j], fa))
        g.location.z = G1 + 0.037 * s_ * fa + 0.006 * fa * abs(math.sin(t * 8.5 + j))
    for j, o in enumerate(BANG1):
        g = GIRLS1[j % 2]; on = smooth(T_SCREAMED, T_SCREAMED + 0.05, t) * (1 - smooth(B[2] + 0.6, B[2] + 0.8, t))
        ph = ((t - T_SCREAMED - 0.19 * j) % 0.62) / 0.62
        o.location = g.location + Vector((0.06 * (1 if j % 3 else -1) + (-0.05 if j % 2 else 0.05), -0.03, 0.05 + 0.03 * (j // 2)))
        o.scale = (max(1e-4, on * math.sin(math.pi * ph) * 1.2),) * 3
    for j, a_ in enumerate(ADULT1): a_.rotation_euler = (R(8) * fa, 0, (R(-60), R(55))[j])
    # ---- exhibit 2: the names pop onto the board one after another; 200+ slams on
    for j, tg in enumerate(TAGS2): tg.scale = (pop(t, T_NAMING - 0.25 + j * (T_HUNDRED - T_NAMING + 0.1) / 12, 0.18, 0.35),) * 3
    STAMP2.scale = slam(t, T_HUNDRED + 0.05)
    QU2.rotation_euler = (0, 0, 0.15 * math.sin(t * 9) * smooth(B[2] - 0.2, B[2], t))
    # ---- exhibit 3: a ghost swirls; it dives at the girl; the judges nod; the gavel comes down: guilty
    gon = pop(t, T_GHOSTS - 0.25, 0.3, 0.25)
    ang = t * 3.2; base = Vector((0.1 * math.cos(ang), -0.02 + 0.05 * math.sin(ang), G3 + 0.25 + 0.02 * math.sin(t * 5)))
    dv = math.sin(math.pi * clamp((t - T_ATTACK + 0.1) / 0.7, 0, 1)); girl_h = Vector((-0.24, -0.04, G3 + 0.17))
    GH3.location = base.lerp(girl_h + Vector((0.07, 0, 0.03)), 0.85 * dv); GH3.scale = (max(1e-4, 0.75 * gon * (1 - smooth(T_BELIEVED + 0.5, T_BELIEVED + 0.85, t))),) * 3
    GH3.rotation_euler = (0, R(8) * math.sin(t * 4), R(15) * math.sin(t * 2.5) + R(35) * dv)
    GIRL3.rotation_euler = (R(-12) * dv, 0.05 * math.sin(t * 25) * dv, R(70))
    for j, jd in enumerate(JUDGES3): jd.rotation_euler = (R(16) * math.sin(math.pi * clamp((t - T_BELIEVED + 0.1 - 0.08 * j) / 0.45, 0, 1)), 0, 0)
    lift = R(55) * smooth(T_THIRTY - 0.2, T_GUILTY - 0.18, t)
    if t >= T_GUILTY - 0.12: lift = R(55) * (1 - smooth(T_GUILTY - 0.12, T_GUILTY, t)) + R(6) * abs(math.sin((t - T_GUILTY) * 22)) * math.exp(-max(0, t - T_GUILTY) * 9) * (t > T_GUILTY)
    GAV3.rotation_euler = (0, lift, 0)
    GUILTY3.scale = (pop(t, T_GUILTY + 0.05, 0.25, 0.3),) * 3
    # ---- exhibit 4: MYTH slams on the burning picture; the law book flips open
    STAMP4.scale = slam(t, T_NOTONE + 0.08)
    PGL4.rotation_euler = (0, R(180) * (1 - smooth(T_ENGLISH - 0.35, T_ENGLISH + 0.12, t)) + R(1), 0)
    # ---- exhibit 5: nineteen candles light one after another on the hill
    nlit = 0.0
    for j, fl in enumerate(CAN5):
        u = pop(t, T_NINETEEN - 0.15 + 0.045 * j, 0.15, 0.3); nlit += min(1.0, u)
        fk = 0.85 + 0.15 * wob(t, 7.0, j * 1.7)
        fl.scale = (max(1e-4, 0.016 * u), max(1e-4, 0.016 * u), max(1e-4, 0.042 * u * fk))
    CANL5.data.energy = 14.0 * nlit / 19
    # ---- exhibit 6: Giles turns a little toward us in his narrow light
    GC6.rotation_euler = (0, 0, R(-14) + R(14) * smooth(B[6], B[7], t))
    # ---- exhibit 7: stones drop on the board one by one; the sun and moon cross twice (two days)
    for j, (o, land, r_) in enumerate(ST7):
        td = STONE_T[j]; u = (t - td) / 0.32
        if t < td: o.location = (0, 0, -50); continue
        if u < 1: o.location = land + Vector((0, 0, 0.5 * (1 - u * u)))
        else: o.location = land + Vector((0, 0, 0.006 * abs(math.sin((t - td - 0.32) * 26)) * math.exp(-(t - td - 0.32) * 12)))
        o.rotation_euler = (0.3 * (j % 3 - 1) * max(0, 1 - u), 0.2 * ((j * 5) % 3 - 1) * max(0, 1 - u), R(37 * j))
    p2 = clamp((t - B[8] + 0.1) / (T_MORE - 0.15 - B[8] + 0.1), 0, 1) * 2.0
    act = 0.0 < p2 < 2.0
    q_ = (p2 % 1.0); sun_ = q_ < 0.5; qq = (q_ % 0.5) / 0.5
    pos7 = Vector((0.36 * math.cos(math.pi * (1 - qq)), 0.36, G7 + 0.36 * math.sin(math.pi * qq)))
    SUN7.location = pos7 if (act and sun_) else Vector((0, 0, -50)); MOON7.location = pos7 if (act and not sun_) else Vector((0, 0, -50))
    # ---- exhibit 8: the black ribbon; the candle goes out and its smoke rises
    RB8.scale = (pop(t, T_WIFE + 0.05, 0.25, 0.2),) * 3
    out_ = smooth(T_WIFE + 0.2, T_WIFE + 0.38, t); fk = 0.85 + 0.15 * wob(t, 7.0, 3.3)
    CF8.scale = (max(1e-4, 0.012 * (1 - out_)), max(1e-4, 0.012 * (1 - out_)), max(1e-4, 0.032 * fk * (1 - out_)))
    for j, o in enumerate(SM8):
        u = (t - T_WIFE - 0.3 - 0.12 * j) / 1.4
        if u <= 0 or u >= 1: o.location = (0, 0, -50); o.scale = (1e-4,) * 3; continue
        o.location = LW(K8, 0.01 * math.sin(u * 7 + j), -0.12, TOP8 + 0.11 + 0.35 * u); o.scale = ((0.01 + 0.03 * u) * (1 - u * 0.5),) * 3
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.002, 1.0, 1.3)
    for tn, a_ in [(T_GUILTY, 0.006), (T_NOTONE + 0.08, 0.005), (T_MORE + 0.4, 0.008)] + [(td + 0.32, 0.003) for td in STONE_T[:-1]]:
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
