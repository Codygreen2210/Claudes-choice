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
CK = [
    key(0.0, (X0 + 0.55, Y0 - 2.1, 3.05), (X0, Y0 - 0.1, 2.95), 30),                         # the cage is already dropping: we ride down with it
    key(T_DROP, (X0 + 0.5, Y0 - 2.75, 1.55), (X0, Y0 + 0.15, 0.62), 30),
    key(T_DROP + 0.3, (X0 + 0.5, Y0 - 2.78, 1.55), (X0, Y0 + 0.15, 0.62), 30),
    key(T_NAME0 + 0.1, (X0 + 0.35, Y0 - 3.1, 1.95), (X0, Y0 + 0.2, 1.3), 30),                # ease back: the whole grave and the sign
    key(B[1] - 0.15, (X0 + 0.32, Y0 - 3.15, 1.95), (X0, Y0 + 0.2, 1.31), 30),
    key(B[1] + 0.75, (X1 + 0.01, Y1 - 1.64, 1.38), (X1 + 0.01, Y1, 1.17), 28),                                # the phone post and the little vampire cage
    key(B[2] - 0.15, (X1 + 0.04, Y1 - 1.61, 1.38), (X1 + 0.02, Y1, 1.17), 28),
    key(B[2] + 0.6, (X2 - 0.45, Y2 - 1.05, TOP2 + 0.42), (X2 - 0.45, Y2, TOP2 + 0.15), 28),   # the robber's spade hits the cage
    key(T_Y1800 - 0.3, (X2 - 0.43, Y2 - 1.03, TOP2 + 0.42), (X2 - 0.45, Y2, TOP2 + 0.15), 28),
    key(T_Y1800 + 0.5, (X2 + 0.2, Y2 - 1.3, TOP2 + 0.52), (X2 + 0.2, Y2, TOP2 + 0.32), 28),  # EARLY 1800s: the doctor and the students
    key(B[3] - 0.15, (X2 + 0.23, Y2 - 1.27, TOP2 + 0.52), (X2 + 0.21, Y2, TOP2 + 0.32), 28),
    key(B[3] + 0.7, (X3 + 0.04, Y3 - 1.45, 1.85), (X3 + 0.04, Y3, 1.0), 26),                     # the law book; one coffin, many doctors
    key(B[4] - 0.15, (X3 + 0.07, Y3 - 1.42, 1.85), (X3 + 0.05, Y3, 1.0), 26),
    key(B[4] + 0.7, (X4 + 0.02, Y4 - 1.6, 1.3), (X4 + 0.02, Y4, 1.1), 32),                  # night: the grave robbers
    key(B[5] - 0.15, (X4 + 0.05, Y4 - 1.56, 1.3), (X4 + 0.03, Y4, 1.1), 32),
    key(B[5] + 0.7, (X5 - 0.05, Y5 - 2.0, 1.2), (X5 - 0.05, Y5, 0.85), 26),                                # the cutaway grave; the cage is locked on
    key(B[6] - 0.15, (X5 - 0.02, Y5 - 1.96, 1.2), (X5 - 0.04, Y5, 0.85), 26),
    key(B[6] + 0.7, (X6, Y6 - 1.7, 1.45), (X6, Y6, 1.2), 28),                                  # six weeks; rented to the next family
    key(B[7] - 0.15, (X6 + 0.03, Y6 - 1.67, 1.45), (X6 + 0.01, Y6, 1.2), 28),
    key(B[7] + 0.7, (X7 + 0.0, Y7 - 1.7, 1.15), (X7 + 0.0, Y7, 0.85), 28),                     # the twist: Burke and Hare, the clean spade
    key(T_Y1828 - 0.4, (X7 + 0.03, Y7 - 1.67, 1.15), (X7 + 0.01, Y7, 0.85), 28),
    key(T_Y1828 + 0.35, (X7, Y7 - 1.6, 1.6), (X7 + 0.02, 5.3, 1.9), 26),                       # 1828 and the tally to sixteen
    key(B[9] - 0.15, (X7 + 0.03, Y7 - 1.57, 1.6), (X7 + 0.03, 5.3, 1.9), 26),
    key(B[9] + 0.7, (X8 + 0.05, Y8 - 1.8, 1.4), (X8 + 0.05, Y8, 1.08), 26),                    # BURKE HANGED; to the medical school
    key(B[10] - 0.15, (X8 + 0.08, Y8 - 1.77, 1.4), (X8 + 0.06, Y8, 1.08), 26),
    key(B[10] + 0.7, (X9 - 0.03, Y9 - 1.85, 1.6), (X9 - 0.03, Y9, 1.38), 26),                     # 1832: PASSED; the cage not needed
    key(B[11] - 0.15, (X9, Y9 - 1.82, 1.6), (X9 - 0.02, Y9, 1.38), 26),
    key(B[11] + 0.7, (X10, Y10 - 1.95, 1.3), (X10, Y10, 1.15), 28),                            # the case lights up: Burke's skeleton
    key(TOTAL, (X10, Y10 - 1.6, 1.45), (X10, Y10, 1.3), 28),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)
FAR = Vector((0, 0, -60))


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


def drop(t, t_land, z_top, z_rest, t0=None, amp=0.03):
    """falling from z_top (already moving if t0 is None: starts at t = 0), landing at t_land; a small bounce"""
    t0 = 0.0 if t0 is None else t0
    if t < t0: return z_top
    if t < t_land:
        u = (t - t0) / (t_land - t0); return z_top - (z_top - z_rest) * (0.3 * u + 0.7 * u * u)
    d = t - t_land; return z_rest + amp * abs(math.sin(d * 22)) * math.exp(-d * 9)


def hop(t, t0, h=0.02, n=1.0):
    d = t - t0; return h * abs(math.sin(d * 9)) * math.exp(-d * 3.5) if 0 < d < 1.6 * n else 0.0


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e                         # steady museum light, no flicker
    LL4.data.energy = 14 * (1 + 0.12 * wob(t, 6.0, 2.0))                    # (but the robbers' lantern flickers)
    # ---- exhibit 0: the cage drops over the grave
    MS0['root'].location.z = drop(t, T_DROP, 2.4, MS0_Z, None, 0.035)
    # ---- exhibit 1: the post; the hearts; the vampire in the cage rattles; MYTH; the vampire is gone on 'wrong'
    POST1.scale = (pop(t, T_ONLINE, 0.25, 0.25),) * 3; HEART1.scale = (pop(t, T_ONLINE + 1.1, 0.25, 0.35),) * 3
    vs = pop(t, T_VAMP - 0.1, 0.25, 0.3) * unpop(t, T_WRONG + 0.05, 0.3)
    VAMP1.scale = (2.4 * vs,) * 3
    d = t - T_VAMP; VAMP1.rotation_euler = (0, R(7) * math.sin(d * 34) * math.exp(-d * 2.5) if d > 0 else 0.0, 0)
    VAMP1.location.z = TOP1 + 0.04 + hop(t, T_VAMP + 0.1, 0.012)
    STAMP1.scale = slam(t, T_MYTH)
    # ---- exhibit 2: the robber's spade clangs off the cage; EARLY 1800s; the students crowd round the doctor
    sw = sum(math.exp(-((t - (T_LIVING - 0.25 + 0.45 * k)) / 0.09) ** 2) for k in range(2))
    SHV2.rotation_euler = (0, R(28) - R(40) * sw, 0); ROB2.location.z = TOP2 + 0.5 * hop(t, T_LIVING + 0.05, 0.02)
    YEAR2.scale = (pop(t, T_Y1800, 0.25, 0.25),) * 3
    for k, o in enumerate(STU2): o.scale = (1.75 * pop(t, T_DOCS - 0.1 + 0.12 * k, 0.22, 0.3),) * 3
    DOC2.location.z = TOP2 + hop(t, T_STUDY, 0.015)
    # ---- exhibit 3: the doctors line up; one coffin on 'few'; HANGED CRIMINALS on the page
    for k, o in enumerate(DOCS3):
        o.scale = (1.6 * pop(t, T_LAW + 0.1 * k, 0.22, 0.3),) * 3; o.location.z = TOP3 + hop(t, T_FEW + 0.35 + 0.07 * k, 0.012)
    COF3.scale = (0.17 * pop(t, T_FEW - 0.05, 0.25, 0.3),) * 3
    HANG3.scale = (pop(t, T_HANGED, 0.25, 0.3),) * 3
    # ---- exhibit 4: the spade digs, the pile grows; the cart rolls off with the sack
    dg = smooth(B[4] - 0.3, B[4], t) * (1 - smooth(T_NIGHT + 0.3, T_NIGHT + 0.6, t))
    SHV4.rotation_euler = (0, R(-25) + R(22) * dg * math.sin(t * 7.5), 0); SHV4.location.z = CTOP4 + 0.05 + 0.04 * dg * max(0.0, math.sin(t * 7.5 + 1.0))
    for k, o in enumerate(ROB4): o.location.z = CTOP4 + 0.04 + 0.006 * dg * abs(math.sin(t * 7.5 + k))
    PILE4.scale = (0.16, 0.2, 0.05 + 0.05 * smooth(B[4], T_NIGHT + 0.3, t))
    cx = 0.38 * smooth(T_SOLD4, T_SOLD4 + 1.0, t); CART4.location.x = CART4_X + cx
    for w in WH4: w.rotation_euler = (R(90), -cx / 0.072, 0)
    # ---- exhibit 5: the family; the cage drops on and the padlock snaps shut
    for k, o in enumerate(FAM5): o.scale = ((2.2 if k < 2 else 1.5) * pop(t, T_FAMS + 0.12 * k, 0.22, 0.3),) * 3
    MS5['root'].location.z = drop(t, T_LOCKED + 0.02, MS5_Z + 1.5, MS5_Z, T_LOCKED - 0.4, 0.02)
    MS5['root'].scale = ((0.42 if t >= T_LOCKED - 0.4 else 1e-4),) * 3                       # out of sight until it drops
    MS5['shackle'].location.z = 0.045 + 0.035 * (1 - smooth(T_CAGE5 - 0.05, T_CAGE5 + 0.03, t))
    # ---- exhibit 6: the calendar runs to WEEK 6; the cage is dug up and carried to the next grave; FOR RENT; the next family
    wk = 0 if t < T_WEEKS - 0.25 else min(5, int((t - (T_WEEKS - 0.25)) / 0.17) + 1)
    for k, o in enumerate(WK6): o.scale = (1.0 if k == wk else 1e-4,) * 3
    mv = smooth(T_DUG6 + 0.1, T_RENTED + 0.05, t); up = smooth(T_DUG6 - 0.15, T_DUG6 + 0.15, t) * (1 - smooth(T_RENTED - 0.15, T_RENTED + 0.05, t))
    MS6['root'].location = GA6.lerp(GB6, mv) + Vector((0, 0, 0.015 + 0.22 * up + 0.08 * math.sin(math.pi * mv)))
    MS6['root'].rotation_euler = (0, R(6) * math.sin(math.pi * mv), 0)
    TAG6.location = (GB6.x + 0.06, GB6.y - 0.32, TOP6 + 0.17); TAG6.rotation_euler = (0, R(6) * math.sin(t * 3), 0)
    TAG6.scale = (pop(t, T_RENTED + 0.05, 0.25, 0.35),) * 3
    FAMB6.scale = (1.9 * pop(t, T_NEXT, 0.22, 0.3),) * 3
    tr = smooth(T_NOUSE + 0.05, T_NOUSE + 0.4, t); wk_ = smooth(T_NOUSE + 0.35, T_NOUSE + 1.0, t)        # the doctor gives up on this grave and walks off
    DOC6.rotation_euler = (0, 0, R(160) * tr); DOC6.location = DOC6_0 + Vector((0.12 * wk_, 0.12 * wk_, hop(t, T_NOUSE, 0.015) + 0.006 * abs(math.sin(t * 16)) * (wk_ * (1 - wk_) * 4)))
    DOC6.scale = (1.9 * unpop(t, T_NOUSE + 0.85, 0.25),) * 3
    # ---- exhibit 7: Burke and Hare; the red X over the clean spade on 'never'; 1828; the tally to 16; coins on 'sold'
    for k, o in enumerate(BH7): o.location.z = TOP7 + hop(t, T_FAMOUS + 0.1 * k, 0.02)
    XM7.scale = slam(t, T_NEVER)
    YEAR7.scale = (pop(t, T_Y1828, 0.25, 0.25),) * 3
    for k, pv in enumerate(TALLY7):
        t0 = T_BH + (T_SIXTEEN + 0.3 - T_BH) * k / 16; pv.scale = (max(1e-4, smooth(t0, t0 + 0.08, t)), 1, 1)
    for k, o in enumerate(COINS7): o.scale = (pop(t, T_SOLD8 + 0.06 * k, 0.15, 0.25),) * 3
    # ---- exhibit 8: BURKE HANGED; the coffin slides into the medical school
    HEAD8.scale = (pop(t, T_HANG9, 0.25, 0.3),) * 3
    cs = smooth(T_GIVEN, T_SCHOOL + 0.15, t)
    COF8.location = COF8_A.lerp(COF8_B, cs); COF8.rotation_euler = (0, 0, R(35) * cs)
    COF8.scale = (0.1 * pop(t, T_GIVEN - 0.3, 0.22, 0.3) * unpop(t, T_SCHOOL + 0.15, 0.25),) * 3
    # ---- exhibit 9: 1832; PASSED; the cage lifts away - not needed
    YEAR9.scale = (pop(t, T_Y1832, 0.25, 0.25),) * 3
    STAMP9.scale = slam(t, T_LEGAL)
    lf = smooth(T_NOTNEED - 0.1, T_NOTNEED + 0.9, t)
    MS9['root'].location = MS9_0 + Vector((0.1 * lf, 0, 1.4 * lf * lf)); MS9['root'].scale = (0.28 * (1 - 0.6 * lf),) * 3
    MS9['root'].rotation_euler = (0, 0, R(40) * lf)
    # ---- exhibit 10: the case light snaps on: Burke's skeleton
    on = smooth(T_SKEL - 0.1, T_SKEL + 0.05, t); CASEL10.data.energy = 520 * on * (1 + 0.25 * math.exp(-max(0.0, t - T_SKEL) * 12))
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_DROP, 0.012), (T_MYTH, 0.006), (T_LOCKED, 0.007), (T_NEVER, 0.006), (T_LEGAL, 0.005)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
