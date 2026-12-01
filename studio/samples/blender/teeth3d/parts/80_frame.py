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
Z0 = TOP0 + 0.09
CK = [
    key(0.0, (X0 + 0.12, Y0 - 0.62, Z0 + 0.16), (X0, Y0, Z0), 30),                              # right on the teeth as they snap shut
    key(T_SNAP + 0.25, (X0 + 0.08, Y0 - 0.78, Z0 + 0.2), (X0, Y0, Z0), 30),
    key(T_GLASS + 0.1, (X0 + 0.25, Y0 - 1.85, 1.75), (X0, Y0, 1.55), 30),                       # ease back: the case, the plate and the sign
    key(B[1] - 0.15, (X0 + 0.22, Y0 - 1.9, 1.75), (X0, Y0, 1.56), 30),
    key(B[1] + 0.7, (X1 + 0.05, Y1 - 1.12, 1.33), (X1 + 0.05, Y1, 0.96), 24),                    # the school book; the wooden set; MYTH
    key(B[2] - 0.15, (X1 + 0.08, Y1 - 1.09, 1.33), (X1 + 0.06, Y1, 0.96), 24),
    key(B[2] + 0.7, (X2 + 0.05, Y2 - 1.4, 1.45), (X2 + 0.05, Y2, 1.38), 28),                     # the teeth fall out year by year
    key(T_PRES + 0.35, (X2 + 0.08, Y2 - 1.36, 1.45), (X2 + 0.06, Y2, 1.38), 28),
    key(T_ONE3 - 0.1, (X2 - 0.17, Y2 - 0.95, 1.2), (X2 - 0.17, Y2, 1.12), 28),                  # in close: one tooth left
    key(B[4] - 0.15, (X2 - 0.17, Y2 - 0.92, 1.2), (X2 - 0.17, Y2, 1.12), 28),
    key(B[4] + 0.7, (X3 - 0.08, Y3 - 1.2, 1.3), (X3 - 0.08, Y3, 0.97), 26),                                    # the dentist's bench
    key(B[5] - 0.15, (X3 - 0.05, Y3 - 1.17, 1.3), (X3 - 0.07, Y3, 0.97), 26),
    key(B[5] + 0.7, (X4 + 0.05, Y4 - 1.3, 1.35), (X4, Y4, 1.02), 28),                            # the big model: the springs
    key(B[6] - 0.15, (X4 + 0.08, Y4 - 1.26, 1.35), (X4 + 0.01, Y4, 1.02), 28),
    key(B[6] + 0.7, (X5, Y5 - 1.1, 1.32), (X5, Y5, 1.0), 28),                                    # 1796: the last tooth into the gift box
    key(B[7] - 0.15, (X5 + 0.03, Y5 - 1.07, 1.32), (X5 + 0.01, Y5, 1.0), 28),
    key(B[7] + 0.7, (X6 - 0.25, Y6 - 1.5, 1.5), (X6 - 0.25, Y6, 1.05), 28),                     # Madeira pours
    key(B[8] - 0.1, (X6 - 0.22, Y6 - 1.47, 1.5), (X6 - 0.24, Y6, 1.05), 28),
    key(B[8] + 0.6, (X6 + 0.33, Y6 - 0.85, 1.15), (X6 + 0.35, Y6, 0.9), 28),                    # in close: the ivory stains, the cracks go dark
    key(B[9] - 0.15, (X6 + 0.34, Y6 - 0.78, 1.13), (X6 + 0.35, Y6, 0.9), 28),
    key(B[9] + 0.7, (X7, Y7 - 1.45, 1.62), (X7, Y7, 1.52), 30),                                   # the twist: the bust; the lips push out
    key(T_LIPS + 0.2, (X7 + 0.02, Y7 - 1.15, 1.55), (X7, Y7, 1.52), 30),
    key(B[10] - 0.15, (X7 + 0.03, Y7 - 1.12, 1.55), (X7, Y7, 1.52), 30),
    key(B[10] + 0.7, (X8 + 0.05, Y8 - 2.0, 1.55), (X8 + 0.05, Y8, 1.4), 28),                     # Gilbert Stuart paints him
    key(T_STIFF - 0.2, (X8, Y8 - 1.9, 1.5), (X8 - 0.05, Y8, 1.4), 28),
    key(T_MOUTH + 0.1, (X8 - 0.15, Y8 - 1.15, 1.32), (X8 - 0.15, Y8, 1.3), 28),                  # in on the mouth
    key(B[11] - 0.15, (X8 - 0.15, Y8 - 1.12, 1.32), (X8 - 0.15, Y8, 1.3), 28),
    key(B[11] + 0.7, (X9, Y9 - 1.75, 1.75), (X9, 5.3, 1.75), 26),                                # the giant dollar bill
    key(B[12] - 0.15, (X9 + 0.02, Y9 - 1.7, 1.75), (X9 + 0.01, 5.3, 1.75), 26),
    key(B[12] + 0.7, (X10 + 0.05, Y10 - 1.0, 1.35), (X10 + 0.05, Y10, 0.82), 28),                               # check your wallet
    key(TOTAL, (X10 + 0.12, Y10 - 0.8, 1.25), (X10 + 0.1, Y10, 0.82), 28),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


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


T_GONE2 = [T_PULL2 + 0.05] + [T_LOST - 0.1 + (T_PRES - 0.1 - (T_LOST - 0.1)) * k / (len(GONE2) - 2) for k in range(len(GONE2) - 1)]
TOOTH_S = {o.name: tuple(o.scale) for o in D2['teeth_up'] + D2['teeth_lo']}
TOOTH_L = {o.name: Vector(o.location) for o in D2['teeth_up'] + D2['teeth_lo']}


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the teeth slam shut (already closing at frame one), then chatter once on the name
    set_open(D0, snap_ang(t, T_SNAP, 0.62) + 0.12 * max(0.0, math.sin(math.pi * clamp((t - T_NAME0) / 0.35, 0, 1))))
    # ---- exhibit 1: the wooden set pops on 'wood'; the red X on 'not'; MYTH stamped on the page
    DW1['root'].scale = (0.26 * pop(t, T_WOOD1 - 0.08, 0.25, 0.3),) * 3
    set_open(DW1, 0.25 + 0.15 * math.sin(max(0.0, t - T_WOOD1) * 9) * math.exp(-max(0.0, t - T_WOOD1) * 3))
    XM1.scale = slam(t, T_NOT1); STAMP1.scale = slam(t, T_MYTH)
    # ---- exhibit 2: the first tooth pops out; AGE 24; then year after year the rest go, down to one; the president; the ring
    for o, t0 in zip(GONE2, T_GONE2):
        k_ = smooth(t0, t0 + 0.18, t); s0 = TOOTH_S[o.name]
        o.scale = tuple(max(1e-4, c * (1 - k_) * (1 + 0.4 * math.sin(math.pi * k_))) for c in s0)
        sg = 1 if o in D2['teeth_lo'] else -1
        o.location = TOOTH_L[o.name] + Vector((0, -0.25 * k_, sg * 0.12 * math.sin(math.pi * k_)))
    YR2.scale = (pop(t, T_PULL2, 0.25, 0.25),) * 3
    nyr = 0 if t < T_LOST - 0.1 else min(33, int(33 * clamp((t - (T_LOST - 0.1)) / (T_PRES - (T_LOST - 0.1)), 0, 1)))
    for k, o in enumerate(YEARS2): o.scale = (1.0 if k == nyr else 1e-4,) * 3
    AGE2.scale = (pop(t, T_AGE, 0.25, 0.3) * unpop(t, T_LOST - 0.2, 0.2),) * 3
    GW2.scale = (6.0 * pop(t, T_PRES - 0.05, 0.25, 0.3),) * 3
    bpy.context.view_layer.update(); RING2.location = KEEP2.matrix_world @ Vector((0, -0.07, 0.06))
    RING2.scale = (pop(t, T_ONE3, 0.22, 0.4) * (1 + 0.08 * math.sin(t * 9)),) * 3
    KEEP2.location = TOOTH_L[KEEP2.name] + Vector((0, 0, -hop(t, T_LEFT, 0.012)))
    # ---- exhibit 3: the new set on 'dentist'; the hippo; the ivory block; the jar of human teeth
    D3['root'].scale = (0.24 * pop(t, T_DENT4, 0.25, 0.3),) * 3
    HIP3.scale = (0.34 * pop(t, T_HIPPO - 0.1, 0.25, 0.35),) * 3; HIP3.location.z = TOP3 + hop(t, T_HIPPO + 0.1, 0.02)
    IV3.scale = (pop(t, T_IVORY, 0.22, 0.3),) * 3
    JAR3.scale = (pop(t, T_HUMAN, 0.25, 0.3),) * 3
    GR3.location.z = TOP3 + hop(t, T_DENT4 + 0.1, 0.02)
    # ---- exhibit 4: the springs push it open on 'open'; it chomps; the gums glow raw
    ch = 0.12 * max(0.0, math.sin((t - T_WIRES) * 7.0)) * smooth(T_WIRES - 0.1, T_WIRES + 0.2, t) if t > T_WIRES else 0.0
    set_open(D4, spring_ang(t, T_OPEN - 0.05, 0.42) - ch)
    GUM_V.outputs[0].default_value = smooth(T_RAW - 0.35, T_RAW + 0.1, t) * (0.75 + 0.25 * math.sin(t * 10))
    for k, (pv, pl, pu) in enumerate(D4['springs']):
        bpy.context.view_layer.update(); GL4[k].location = pv.matrix_world @ Vector((0.03, 0, 0.5))
        GL4[k].scale = (max(1e-4, math.exp(-((t - (T_GOLD + 0.25 + 0.2 * k)) / 0.1) ** 2) * 1.5),) * 3
    # ---- exhibit 5: 1796; the last tooth pops up, wobbles, is pulled, drops into the box; the lid shuts; FOR MY DENTIST
    Y5S.scale = (pop(t, T_Y1796, 0.25, 0.25),) * 3
    T5.scale = (pop(t, T_LAST6 - 0.1, 0.25, 0.3),) * 3
    wig = math.sin(t * 30) * R(10) * smooth(T_LAST6, T_LAST6 + 0.1, t) * (1 - smooth(T_PULL6 - 0.05, T_PULL6, t))
    yk = smooth(T_PULL6 - 0.05, T_PULL6 + 0.12, t); dn = smooth(T_GAVE, T_GAVE + 0.45, t)
    T5.location = (X5 - 0.02, Y5 - 0.08, TOP5 + 0.35 + 0.15 * yk * (1 - dn) - 0.2 * dn * dn)
    T5.rotation_euler = (0, wig + R(25) * yk * (1 - dn), R(30) * dn)
    LID5.rotation_euler = (R(-105) * (1 - smooth(T_GIFT - 0.45, T_GIFT - 0.15, t)), 0, 0)
    GB5.location.z = TOP5 + hop(t, T_GIFT - 0.15, 0.015)
    TAG5.scale = (pop(t, T_GIFT, 0.25, 0.35),) * 3; TAG5.rotation_euler = (0, R(5) * math.sin(t * 3), 0)
    # ---- exhibit 6: the bottle lifts and pours; the glass fills; MADEIRA WINE; the ivory browns; the cracks go dark like grain
    pr = smooth(T_WINE - 0.55, T_WINE - 0.05, t) * (1 - smooth(T_MADEIRA + 0.45, T_MADEIRA + 0.9, t))
    BT6.location = BT6_0.lerp(Vector((X6 - 0.53, Y6 - 0.1, TOP6 + 0.49)), pr); BT6.rotation_euler = (0, R(115) * pr, 0)
    bpy.context.view_layer.update(); mo = BM6.matrix_world.translation
    fl = smooth(T_WINE - 0.1, T_MADEIRA + 0.5, t); WP6.scale = (1, 1, max(1e-3, fl))
    pouring = pr > 0.93
    POUR6.location = mo; POUR6.scale = (1, 1, max(1e-4, mo.z - (TOP6 + 0.09 * 1.3 + 0.055 * 1.3 * fl))) if pouring else (1e-4,) * 3
    SG6.scale = (pop(t, T_MADEIRA, 0.25, 0.25),) * 3
    STAIN_V.outputs[0].default_value = smooth(T_STAIN - 0.2, T_CRACKS + 0.2, t)
    CRACK_V.outputs[0].default_value = smooth(T_CRACKS - 0.1, T_GRAIN + 0.1, t)
    # ---- exhibit 7: the lips push out
    lp = smooth(T_PUSH9, T_LIPS + 0.2, t); lp = lp + 0.15 * math.sin(math.pi * clamp((t - T_LIPS) / 0.3, 0, 1))
    BU7['lips'].scale = (1 + 0.25 * lp, 1 + 2.0 * lp, 1 + 0.3 * lp); BU7['lips'].location.y = -0.112 - 0.024 * lp
    # ---- exhibit 8: 1796 again; the painter's brush dabs; the red ring round the stiff mouth
    Y8S.scale = (pop(t, T_YEAR10 - 0.1, 0.25, 0.25),) * 3
    db = abs(math.sin(t * 5.0)) * smooth(T_STUART - 0.3, T_STUART, t)
    BR8.location = (X8 + 0.38 - 0.05 * db, Y8 - 0.28 + 0.03 * db, 0.98 + 0.02 * math.sin(t * 2.3))
    RING8.scale = slam(t, T_STIFF)
    # ---- exhibit 9: the bill drops on the wall; the face; ONE DOLLAR; the ring round the mouth
    BILL9.scale = (pop(t, T_PNT11 - 0.2, 0.3, 0.2),) * 3
    BU9['root'].scale = (0.72 * pop(t, T_FACE - 0.05, 0.25, 0.3), 0.72 * 0.12, 0.72 * pop(t, T_FACE - 0.05, 0.25, 0.3))
    ONE9.scale = (pop(t, T_DOLLAR, 0.22, 0.3),) * 3
    RING9.scale = slam(t, T_DOLLAR + 0.45)
    # ---- exhibit 10: the wallet opens; the bill slides out; a tiny set of teeth hops on it
    FL10.rotation_euler = (0, R(-172) * smooth(T_WALLET - 0.2, T_WALLET + 0.25, t), 0)
    sl = smooth(T_CARRY - 0.25, T_CARRY + 0.35, t)
    NOTE10.location = NOTE10_0 + Vector((-0.3 * (1 - sl), 0, 0.0)); NOTE10.scale = ((1.0 if t > T_WALLET else 1e-4),) * 3
    D10['root'].scale = (0.16 * pop(t, T_TEETH12 - 0.05, 0.22, 0.35),) * 3
    set_open(D10, 0.35 * max(0.0, math.sin((t - T_TEETH12) * 9)) if t > T_TEETH12 else 0.0)
    D10['root'].location.z = TOP10 + 0.045 + 0.215 * 0.16 + hop(t, T_TEETH12, 0.03, 2.0) + hop(t, T_FOLLOW, 0.03, 2.0)
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_SNAP, 0.006), (T_MYTH, 0.005), (T_OPEN, 0.004), (T_STIFF, 0.004), (T_DOLLAR, 0.005)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
