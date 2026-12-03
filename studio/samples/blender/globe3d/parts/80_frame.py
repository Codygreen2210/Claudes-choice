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




CK = [
    key(0.0, (X0 + 0.3, Y0 - 1.1, 1.5), (X0, Y0, 1.33), 30),                                      # right on the spinning globe
    key(T_Y1492 - 0.1, (X0 + 0.15, Y0 - 1.3, 1.5), (X0, Y0, 1.35), 30),
    key(T_SAILED + 0.1, (X0 + 0.22, Y0 - 1.95, 1.7), (X0, Y0, 1.5), 30),                          # ease back: the case, the plate, 1492
    key(B[1] - 0.15, (X0 + 0.2, Y0 - 2.0, 1.7), (X0, Y0, 1.52), 30),
    key(B[1] + 0.7, (X1 - 0.02, Y1 - 1.3, 1.55), (X1 - 0.02, Y1, 0.98), 24),                    # the school book; the flat Earth; MYTH
    key(B[2] - 0.15, (X1 + 0.01, Y1 - 1.25, 1.55), (X1 - 0.01, Y1, 0.98), 24),
    key(B[2] + 0.7, (X2 + 0.05, Y2 - 1.9, 1.55), (X2 + 0.05, Y2 + 0.5, 1.45), 26),               # round, long before
    key(B[3] - 0.15, (X2 + 0.08, Y2 - 1.85, 1.55), (X2 + 0.06, Y2 + 0.5, 1.45), 26),
    key(B[3] + 0.8, (EC.x + 0.15, Y3 - 1.6, 1.6), (EC.x + 0.15, 5.3, 1.55), 26),                   # Eratosthenes: the wall Earth
    key(T_NOON - 0.3, (EC.x + 0.12, Y3 - 1.55, 1.6), (EC.x + 0.13, 5.3, 1.55), 26),
    key(T_STRAIGHT + 0.3, (EC.x, 3.95, 2.25), (EC.x, 5.3, 2.05), 28),                              # in on the well
    key(T_ANOTHER - 0.1, (EC.x + 0.02, 3.98, 2.24), (EC.x + 0.01, 5.3, 2.05), 28),
    key(T_STICK + 0.3, (EC.x - 0.32, 4.0, 2.05), (EC.x - 0.36, 5.3, 1.93), 28),                   # over to the stick and its shadow
    key(T_ANGLE + 0.2, (EC.x - 0.3, 4.02, 2.04), (EC.x - 0.35, 5.3, 1.93), 28),
    key(T_BIG + 0.3, (EC.x + 0.15, Y3 - 1.65, 1.5), (EC.x + 0.15, 5.3, 1.45), 26),                  # back out: the slice swept all the way round
    key(B[6] - 0.15, (EC.x + 0.17, Y3 - 1.62, 1.5), (EC.x + 0.16, 5.3, 1.45), 26),
    key(B[6] + 0.7, (X4, Y4 - 1.5, 1.4), (X4, Y4, 1.08), 26),                                   # shape vs size
    key(T_SIZE + 0.45, (X4 + 0.03, Y4 - 1.45, 1.4), (X4 + 0.01, Y4, 1.08), 26),          # hold until the real Earth has swelled
    key(B[7] + 0.75, (X5 + 0.05, Y5 - 1.05, 1.55), (X5 + 0.05, 5.3, 1.45), 24),                     # the map: 3,000 vs 12,000 miles
    key(B[8] - 0.15, (X5 + 0.08, Y5 - 1.0, 1.55), (X5 + 0.07, 5.3, 1.45), 24),
    key(B[8] + 0.7, (X6 + 0.15, Y6 - 1.65, 1.5), (X6 + 0.15, Y6, 0.98), 26),                    # the ship; the barrels run out
    key(B[9] - 0.15, (X6 + 0.18, Y6 - 1.6, 1.5), (X6 + 0.16, Y6, 0.98), 26),
    key(B[9] + 0.7, (X7, Y7 - 2.3, 1.7), (X7, Y7, 1.5), 26),                                    # the empty ocean; America
    key(T_SAVED - 0.2, (X7 + 0.02, Y7 - 2.1, 1.65), (X7 + 0.01, Y7, 1.5), 26),
    key(B[10] - 0.15, (X7 + 0.03, Y7 - 2.05, 1.65), (X7 + 0.02, Y7, 1.5), 26),
    key(B[10] + 0.7, (X8, Y8 - 1.0, 1.55), (X8, Y8, 1.15), 26),                                    # the twist: the 1828 book
    key(B[11] - 0.15, (X8 + 0.02, Y8 - 0.96, 1.53), (X8 + 0.01, Y8, 1.15), 26),
    key(B[11] + 0.7, (X9 - 0.2, Y9 - 1.95, 1.5), (X9 - 0.2, Y9, 1.15), 26),                      # Irving at his desk
    key(T_HEADLESS - 0.3, (X9 - 0.15, Y9 - 1.95, 1.5), (X9 - 0.15, Y9, 1.15), 26),
    key(T_HORSEMAN + 0.6, (X9 + 0.35, Y9 - 2.15, 1.55), (X9 + 0.35, Y9, 1.3), 26),                # the Headless Horseman
    key(TOTAL, (X9 + 0.4, Y9 - 2.0, 1.55), (X9 + 0.38, Y9, 1.32), 26),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the globe spins fast from frame one and slows; 1492; a nudge on 'sailed'
    G0['spin'].rotation_euler = (0, 0, 14.0 * (1 - math.exp(-t / 1.6)) + 0.4 * smooth(T_SAILED - 0.1, T_SAILED + 0.4, t))
    Y14920.scale = (pop(t, T_Y1492, 0.25, 0.25),) * 3
    # ---- exhibit 1: the flat Earth pops up and turns; MYTH; the red X
    FE1.scale = (0.5 * pop(t, T_FLAT - 0.1, 0.3, 0.25),) * 3; FE1.rotation_euler = (R(38), 0, 0); FE1.rotation_mode = 'XYZ'
    STAMP1.scale = slam(t, T_NONE); XM1.scale = slam(t, T_NONE + 0.35)
    # ---- exhibit 2: the armillary turns; the old round-Earth page; ROUND!
    CG2.rotation_euler = (0, 0, t * 0.5)
    MS2.scale = (pop(t, T_SMART - 0.1, 0.3, 0.2),) * 3; RD2.scale = (pop(t, T_ROUND2, 0.25, 0.3),) * 3
    # ---- exhibit 3: Eratosthenes; the sun and its rays; the well lights up; the stick's shadow; 7 degrees; the slice swept round x 50
    ERA3.location.z = hop(t, T_GREEK, 0.03) + hop(t, T_MEASURED + 0.1, 0.02)
    SUN3.scale = (pop(t, T_NOON - 0.2, 0.3, 0.25) * (1 + 0.04 * math.sin(t * 6)),) * 3
    for k, (o, ln) in enumerate(RAYS3):
        u = smooth(T_NOON + 0.05 * k, T_NOON + 0.5 + 0.05 * k, t); o.scale = (1, 1, max(1e-4, ln * u))
    fl_w = math.exp(-((t - T_WELL3 - 0.15) / 0.18) ** 2); fl_s = math.exp(-((t - T_SHADOW3 - 0.15) / 0.18) ** 2)          # quick flashes as they're named
    WG3.scale = (max(1e-4, max(pop(t, T_STRAIGHT + 0.25, 0.2, 0.4), 1.3 * fl_w)) * (1 + 0.1 * math.sin(t * 12)),) * 3
    SH3.scale = (max(1e-4, max(smooth(T_SHADOW4 - 0.3, T_SHADOW4 + 0.2, t), fl_s)), 1, 1)
    ANG3.scale = (pop(t, T_ANGLE - 0.05, 0.25, 0.35),) * 3
    WED3.scale = (pop(t, T_BIG - 0.1, 0.2, 0.2),) * 3
    sw = smooth(T_BIG + 0.3, T_CLOSE - 0.1, t)
    SWP3.scale = ((1.0 if t > T_BIG + 0.25 else 1e-4),) * 3; SWP3.rotation_euler = (0, -2 * math.pi * sw, 0)
    X503.scale = (pop(t, T_CLOSE - 0.5, 0.25, 0.35),) * 3
    # ---- exhibit 4: SAME SHAPE; NOT THE SAME SIZE - the real Earth swells
    for g in (GA4, GB4): g['spin'].rotation_euler = (0, 0, t * 0.6)
    SH4.scale = (pop(t, T_SHAPE - 0.1, 0.25, 0.25),) * 3; SZ4.scale = (pop(t, T_SIZE - 0.1, 0.25, 0.25),) * 3
    gs = 0.9 + 0.7 * smooth(T_SIZE - 0.1, T_SIZE + 0.5, t) + 0.06 * math.sin(math.pi * clamp((t - T_SIZE - 0.3) / 0.4, 0, 1))
    GB4['root'].scale = (gs,) * 3; GB4['root'].location.z = TOPB4 + 0.4 * gs / 1.6
    # ---- exhibit 5: Columbus; JAPAN? at 3,000 miles; the real Japan at 12,000
    CO5.location.z = hop(t, T_JAPAN - 0.1, 0.03)
    JG5.scale = (pop(t, T_JAPAN - 0.05, 0.25, 0.3),) * 3
    AG5.scale = (max(1e-4, smooth(T_THREE - 0.2, T_THREE + 0.4, t)), 1, 1) if t > T_THREE - 0.2 else (1e-4,) * 3
    JR5.scale = (pop(t, T_TWELVE - 0.5, 0.25, 0.3),) * 3
    AR5.scale = (max(1e-4, 2.02 * smooth(T_TWELVE - 0.4, T_TWELVE + 0.5, t)), 1, 1)
    AR5T.scale = (pop(t, T_TWELVE + 0.2, 0.25, 0.3),) * 3
    # ---- exhibit 6: the ship bobs; FOOD + WATER; the barrels go one by one; NOT ENOUGH
    SHP6.location.z = 0.72 + 0.008 * math.sin(t * 2.2); SHP6.rotation_euler = (R(2.5) * math.sin(t * 1.7), R(1.5) * math.sin(t * 1.3), R(-15))
    FD6.scale = (pop(t, T_FOOD - 0.15, 0.25, 0.25),) * 3
    for k, b in enumerate(BR6):
        tb = T_FOOD + (T_THERE8 - T_FOOD) * k / 5; b.scale = (1.3 * unpop(t, tb, 0.18),) * 3; b.location.z = hop(t, tb - 0.25, 0.04)
    STAMP6.scale = slam(t, T_THERE8 + 0.1)
    # ---- exhibit 7: the big globe turns its empty side to us; NOTHING BUT OCEAN; a land rises - AMERICA
    rz = R(-90) - R(60) * (1 - smooth(T_LOOK - 0.2, T_OCEAN, t)) + R(4) * math.sin(t * 0.8)
    G7['spin'].rotation_euler = (0, 0, rz)
    OC7.scale = (pop(t, T_OCEAN - 0.1, 0.25, 0.25) * unpop(t, T_LAND - 0.15, 0.15),) * 3
    LD7.scale = (pop(t, T_LAND - 0.1, 0.35, 0.3),) * 3; AM7.scale = (pop(t, T_LAND + 0.05, 0.25, 0.3),) * 3
    # ---- exhibit 8: the book appears; its cover opens; 1828
    BK8.scale = (1.9 * pop(t, T_STORY - 0.3, 0.3, 0.2),) * 3
    CV8.rotation_euler = (0, R(-178) * smooth(T_BOOK10 - 0.15, T_BOOK10 + 0.35, t), 0)
    Y18288.scale = (pop(t, T_Y1828 - 0.05, 0.25, 0.25),) * 3
    # ---- exhibit 9: Irving writes; MADE UP; the Headless Horseman rises, his pumpkin flickers
    IR9.location.z = hop(t, T_IRVING, 0.03)
    sc_ = smooth(T_IRVING, T_IRVING + 0.3, t)
    QU9.location = (X9 - 0.15 + 0.03 * math.sin(t * 13) * sc_, Y9 - 0.12 + 0.015 * math.sin(t * 7) * sc_, TOP9 + 0.02 + 0.008 * abs(math.sin(t * 13)) * sc_)
    STAMP9.scale = slam(t, T_INVENTED + 0.25)
    HH9.scale = (pop(t, T_HEADLESS - 0.15, 0.35, 0.25),) * 3; HH9.location.z = hop(t, T_FOLLOW + 0.1, 0.04, 2.0)
    JK9.scale = ((1 + 0.06 * math.sin(t * 17) + 0.04 * math.sin(t * 29)),) * 3
    HHS9.scale = (pop(t, T_HORSEMAN, 0.25, 0.3),) * 3
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_NONE, 0.005), (T_THERE8 + 0.1, 0.004), (T_TWIST, 0.005), (T_INVENTED + 0.25, 0.006)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
