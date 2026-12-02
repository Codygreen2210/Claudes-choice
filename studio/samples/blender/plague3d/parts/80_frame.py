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


CK = [
    key(0.0, (X0 + 0.25, Y0 - 0.85, 1.45), (X0, Y0, 1.34), 30),                                 # right on the beak as it snaps open
    key(T_SPILL + 0.2, (X0 + 0.12, Y0 - 0.95, 1.38), (X0, Y0, 1.25), 30),
    key(T_NAME0 + 0.1, (X0 + 0.2, Y0 - 1.9, 1.75), (X0, Y0, 1.55), 30),                          # ease back: the case, the plate and the sign
    key(B[1] - 0.15, (X0 + 0.18, Y0 - 1.95, 1.75), (X0, Y0, 1.56), 30),
    key(B[1] + 0.7, (X1 - 0.05, Y1 - 1.45, 1.45), (X1 - 0.05, Y1 + 0.6, 1.32), 26),               # the movie poster; MYTH
    key(B[2] - 0.15, (X1 - 0.02, Y1 - 1.4, 1.45), (X1 - 0.04, Y1 + 0.6, 1.32), 26),
    key(B[2] + 0.7, (X2, Y2 - 2.0, 1.5), (X2, Y2 + 0.6, 1.4), 26),                               # 1347 ... 1619
    key(B[3] - 0.15, (X2 + 0.03, Y2 - 1.95, 1.5), (X2 + 0.01, Y2 + 0.6, 1.4), 26),
    key(B[3] + 0.7, (X3 + 0.05, Y3 - 2.2, 1.6), (X3 + 0.05, Y3, 1.45), 26),                      # Charles de Lorme
    key(T_KING - 0.4, (X3 + 0.02, Y3 - 2.1, 1.6), (X3, Y3, 1.45), 26),
    key(B[4] - 0.15, (X3 + 0.12, Y3 - 2.05, 1.62), (X3 + 0.08, Y3, 1.45), 26),
    key(B[4] + 0.7, (X4 - 0.1, Y4 - 1.55, 1.5), (X4 - 0.1, Y4, 1.35), 28),                      # bad air; the beak stuffed
    key(T_BEAK4 - 0.2, (X4 - 0.08, Y4 - 1.5, 1.5), (X4 - 0.08, Y4, 1.35), 28),
    key(T_FLOWERS + 0.2, (X4 + 0.05, Y4 - 1.15, 1.45), (X4 + 0.05, Y4, 1.32), 28),
    key(B[5] - 0.15, (X4 + 0.07, Y4 - 1.12, 1.45), (X4 + 0.06, Y4, 1.32), 28),
    key(B[5] + 0.7, (X5, Y5 - 1.25, 1.35), (X5, Y5, 0.98), 26),                                  # the jar: 55+; the snake
    key(B[6] - 0.15, (X5 + 0.04, Y5 - 1.21, 1.35), (X5 + 0.02, Y5, 0.98), 26),
    key(B[6] + 0.7, (X6 + 0.08, Y6 - 2.7, 1.45), (X6 + 0.08, Y6, 0.95), 26),                                    # the coat, gloves, boots; the stick
    key(B[7] - 0.15, (X6 + 0.12, Y6 - 2.62, 1.45), (X6 + 0.1, Y6, 0.95), 26),
    key(B[7] + 0.7, (X7 - 0.15, Y7 - 1.95, 1.55), (X7 - 0.15, Y7, 1.35), 26),                   # fleas and germs, not smells
    key(T_WAXC - 0.3, (X7 - 0.1, Y7 - 1.9, 1.55), (X7 - 0.1, Y7, 1.35), 26),
    key(T_WAXC + 0.4, (X7 + 0.45, Y7 - 1.9, 1.4), (X7 + 0.5, Y7, 1.2), 28),                   # the coat: fleas bounce off
    key(B[8] - 0.15, (X7 + 0.47, Y7 - 1.86, 1.4), (X7 + 0.5, Y7, 1.2), 28),
    key(B[8] + 0.7, (X8, Y8 - 1.1, 1.62), (X8, 5.3, 1.62), 26),                                 # the twist: the engraving; JOKE
    key(T_FURST + 0.05, (X8 + 0.02, Y8 - 1.05, 1.62), (X8 + 0.01, 5.3, 1.62), 26),               # hold on the joke picture until his name
    key(T_FURST + 0.75, (X9 - 0.15, Y9 - 1.9, 1.5), (X9 - 0.15, Y9 + 0.3, 1.35), 26),                # Paul Furst; the poem; the money
    key(B[10] - 0.15, (X9 - 0.12, Y9 - 1.85, 1.5), (X9 - 0.13, Y9 + 0.3, 1.35), 26),
    key(B[10] + 0.7, (X10, Y10 - 2.0, 1.5), (X10, 5.3, 1.48), 26),                                # cartoons
    key(B[11] - 0.15, (X10 + 0.03, Y10 - 1.95, 1.5), (X10 + 0.01, 5.3, 1.48), 26),
    key(B[11] + 0.7, (X11, Y11 - 1.55, 1.45), (X11, Y11, 1.25), 28),                             # the two real masks
    key(TOTAL, (X11 + 0.05, Y11 - 1.2, 1.4), (X11 + 0.02, Y11, 1.25), 28),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


def rest0(k, r_): return Vector((X0 + 0.24 * r_.x, Y0 - 0.12 + 0.09 * r_.y, TOP0 + 0.008 + 0.006 * r_.z))
def rest4(k, r_):
    bpy.context.view_layer.update(); a = MK4['root'].matrix_world @ Vector((0, -0.12, -0.01)); b = MK4['tip'].matrix_world.translation
    return a.lerp(b, 0.15 + 0.6 * r_.z) + Vector((0.01 * r_.x, 0, 0))


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the beak creeps, then snaps open; dried flowers spill out onto the velvet; a clack on the name
    op = 0.08 * t / T_SNAP if t < T_SNAP else 0.55 * (1 - math.exp(-(t - T_SNAP) * 14) * math.cos((t - T_SNAP) * 25))
    op -= 0.25 * math.sin(math.pi * clamp((t - T_NAME0) / 0.3, 0, 1))
    MK0['jaw'].rotation_euler = (max(0.0, op), 0, 0)
    bpy.context.view_layer.update()
    spill(PET0, MK0['tip'].matrix_world.translation, rest0, t, T_SNAP + 0.05, T_SPILL + 0.3)
    # ---- exhibit 1: popcorn; the game pad; MYTH stamped on the poster
    PC1.scale = (pop(t, T_MOVIES - 0.05, 0.25, 0.3),) * 3; GP1.scale = (pop(t, T_GAMES - 0.05, 0.25, 0.3),) * 3
    GP1.location.z = TOP1 + 0.03 + hop(t, T_GAMES + 0.2, 0.02)
    STAMP1.scale = slam(t, T_NODOC)
    # ---- exhibit 2: the arrow grows from 1347; the mask appears; 1619; almost 300 years
    A2.scale = (max(1e-4, smooth(T_Y1300 + 0.2, T_Y300 + 0.4, t)), 1, 1)
    MK2['root'].scale = (0.9 * pop(t, T_BEAK2 - 0.05, 0.25, 0.3),) * 3
    L2B.scale = (pop(t, T_Y300 + 0.3, 0.22, 0.3),) * 3; Y3002.scale = (pop(t, T_Y300 - 0.1, 0.25, 0.25),) * 3
    # ---- exhibit 3: PARIS 1619; the doctor nods on his name; the king's crown and banner
    Y16193.scale = (pop(t, T_Y1619, 0.25, 0.25),) * 3
    PD3['mask']['root'].rotation_euler = (R(12) * math.sin(math.pi * clamp((t - T_LORME) / 0.5, 0, 1)), 0, 0)
    PD3['root'].location.z = TOP3 + hop(t, T_MADE3, 0.02)
    BN3.scale = (pop(t, T_KING - 0.1, 0.3, 0.2),) * 3; CR3.scale = (pop(t, T_KING, 0.25, 0.35),) * 3
    CR3.rotation_euler = (0, 0, t * 0.8)
    # ---- exhibit 4: the bad air drifts in; the beak opens; flowers and spices pour in; it shuts
    SK4.scale = (pop(t, T_BADAIR - 0.1, 0.35, 0.2) * (1 - 0.95 * smooth(T_FLOWERS, T_SPICES + 0.4, t)),) * 3
    SK4.location = (X4 - 0.55 + 0.35 * smooth(T_BADAIR, T_BEAK4 + 0.5, t), Y4 - 0.15, 1.35 + 0.05 * math.sin(t * 2))
    MK4['jaw'].rotation_euler = (0.5 * smooth(T_BEAK4 - 0.1, T_BEAK4 + 0.2, t) * (1 - smooth(T_SPICES + 0.6, T_SPICES + 0.85, t)), 0, 0)
    bpy.context.view_layer.update()
    top4 = MK4['root'].matrix_world @ Vector((0.0, -0.2, 0.35))
    for k, (o, r_) in enumerate(PET4):
        ts = T_FLOWERS - 0.15 + (T_SPICES + 0.4 - (T_FLOWERS - 0.15)) * k / (len(PET4) - 1); u = clamp((t - ts) / 0.5, 0, 1)
        if t < ts: o.scale = (1e-4,) * 3; continue
        b = rest4(k, r_); o.location = (top4 + Vector((0.08 * r_.x, 0.04 * r_.y, 0))).lerp(b, u * u); o.scale = ((1.0 if u < 1 else 0.85) * 1.8,) * 3
    # ---- exhibit 5: the lid lifts; 55+; the snake; the mortar of powder; little jars hop
    LD5.location.z = 0.32 + 0.12 * math.sin(math.pi * clamp((t - T_MIX + 0.1) / 0.8, 0, 1))
    TG5.scale = (pop(t, T_FIFTY - 0.05, 0.25, 0.35),) * 3
    SN5.scale = (1.1 * pop(t, T_SNAKE - 0.1, 0.25, 0.3),) * 3; SN5.rotation_euler = (0, 0, R(8) * math.sin(t * 3))
    MO5.scale = (pop(t, T_SNAKE + 0.25, 0.25, 0.3),) * 3
    for k, j in enumerate(JARS5): j.location.z = TOP5 + hop(t, T_MIX + 0.1 * k, 0.015)
    # ---- exhibit 6: glints sweep the coat, gloves and boots; the stick reaches out and taps the sick man
    bpy.context.view_layer.update()
    gp = [PD6['root'].matrix_world @ Vector(v_) for v_ in ((0, -0.2, 1.0), (0.24, -0.17, 0.78), (0.08, -0.08, 0.1))]
    for k, (tk, p_) in enumerate(((T_COAT, gp[0]), (T_GLOVES, gp[1]), (T_BOOTS, gp[2]))):
        GL6[k].location = p_ + Vector((0, -0.1, 0)); GL6[k].scale = (max(1e-4, pop(t, tk - 0.05, 0.2, 0.4) * unpop(t, tk + 0.6, 0.25)) * (1.6 if k == 0 else 1.0),) * 3
    rk = smooth(T_STICK - 0.3, T_STICK + 0.2, t); tp = math.sin(math.pi * clamp((t - T_TOUCH + 0.25) / 0.35, 0, 1))
    PD6['arm'].rotation_euler = (R(-55) * rk, 0, 0); PD6['stick'].rotation_euler = (R(-70) * rk - R(10) * tp, 0, 0)
    HD6.location.z = 0.7 + 0.02 * math.sin(math.pi * clamp((t - T_TOUCH) / 0.25, 0, 1))
    # ---- exhibit 7: the flea hops; germs pop; a green cloud with a red X; tiny fleas bounce off the waxed coat
    FL7.location.z = TOP7 + 3 * hop(t, T_FLEAS, 0.05); FL7.rotation_euler = (0, 0, R(25) + R(10) * math.sin(t * 1.5))
    for k, g in enumerate(GM7): g.scale = (pop(t, T_GERMS + 0.1 * k, 0.22, 0.35),) * 3; g.rotation_euler = (0, 0, t * (1 + 0.3 * k))
    SK7.scale = (0.8 * pop(t, T_SMELLS - 0.3, 0.3, 0.2),) * 3; XM7.scale = slam(t, T_SMELLS + 0.15)
    bpy.context.view_layer.update(); cc = MQ7.matrix_world @ Vector((0, -0.22, 1.0))
    for k, fo in enumerate(FLS7):
        ts = T_WAXC + 0.15 * k; u = (t - ts) / 0.9
        if u <= 0 or u >= 1: fo.scale = (1e-4,) * 3; continue
        a = cc + Vector((-0.6 + 0.1 * k, -0.6, 0.25 - 0.08 * k)); hit = cc + Vector((0.03 * (k - 3), 0, 0.12 * math.sin(k)))
        back = hit + Vector((-0.3 + 0.12 * k, -0.7, -0.2))
        fo.location = a.lerp(hit, u / 0.45) if u < 0.45 else hit.lerp(back, (u - 0.45) / 0.55) + Vector((0, 0, 0.15 * math.sin(math.pi * (u - 0.45) / 0.55)))
        fo.scale = (1.6,) * 3
    # ---- exhibit 8: the engraving; JOKE
    EN8.location.y = 5.33; STAMP8.scale = slam(t, T_JOKE)
    # ---- exhibit 9: 1656; Furst hops; the quill scribbles; the poem lines; coins
    Y16569.scale = (pop(t, T_FURST + 0.6, 0.25, 0.25),) * 3
    FU9.location.z = hop(t, T_FURST + 0.8, 0.03)
    sc_ = smooth(T_FURST + 0.6, T_FURST + 0.9, t)
    QU9.location = (X9 + 0.32 + 0.03 * math.sin(t * 13) * sc_, Y9 - 0.12 + 0.015 * math.sin(t * 7) * sc_, TOP9 + 0.02 + 0.008 * abs(math.sin(t * 13)) * sc_)
    P9A.scale = (pop(t, T_SCARED - 0.1, 0.25, 0.3),) * 3; P9B.scale = (pop(t, T_MONEY - 0.1, 0.25, 0.3),) * 3
    for k, c in enumerate(CO9): c.scale = (pop(t, T_MONEY + 0.12 * k, 0.15, 0.4),) * 3
    # ---- exhibit 10: the cartoons pop up one by one; CARTOONS
    for k, fr in enumerate(FR10): fr.scale = (pop(t, T_PICS - 0.3 + 0.3 * k, 0.25, 0.25),) * 3
    CT10.scale = (pop(t, T_CARTOONS, 0.25, 0.3),) * 3
    # ---- exhibit 11: ONLY 2 KNOWN; the beaks clack on 'follow'
    N11.scale = (pop(t, T_TWO, 0.25, 0.3),) * 3
    for k, m_ in enumerate(MK11):
        m_['jaw'].rotation_euler = (0.35 * max(0.0, math.sin((t - T_FOLLOW - 0.12 * k) * 9)) * smooth(T_FOLLOW, T_FOLLOW + 0.1, t) * (1 - smooth(TOTAL - 0.6, TOTAL - 0.3, t)), 0, 0)
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_SNAP, 0.006), (T_NODOC, 0.005), (T_SMELLS + 0.15, 0.004), (T_JOKE, 0.006)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
