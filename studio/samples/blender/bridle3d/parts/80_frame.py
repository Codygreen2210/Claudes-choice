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
H = HEADC
CK = [
    key(0.0, H + Vector((0.5, -0.78, 0.12)), H + Vector((0.0, 0.0, -0.04)), 40),            # the bridle snaps shut on the head
    key(B[1] - 0.15, H + Vector((0.34, -0.86, 0.06)), H + Vector((0.0, 0.0, -0.05)), 40),
    key(B[1] + 0.75, H + Vector((0.86, -0.12, -0.04)), H + Vector((0.0, -0.06, -0.06)), 40),   # side view: the plate on the tongue
    key(B[2] - 0.15, H + Vector((0.84, -0.18, -0.03)), H + Vector((0.0, -0.06, -0.06)), 40),
    key(B[2] + 0.7, (X1 + 0.02, Y1 - 0.95, TOP1 + 0.4), (X1 + 0.02, Y1, TOP1 + 0.2), 24),         # the three ladies
    key(B[3] - 0.15, (X1 + 0.03, Y1 - 0.91, TOP1 + 0.39), (X1 + 0.02, Y1, TOP1 + 0.2), 24),
    key(B[3] + 0.7, (X2, 2.55, 1.9), (X2, 5.3, 1.95), 26),                                   # Scotland, 1567
    key(B[4] - 0.15, (X2 + 0.02, 2.62, 1.9), (X2, 5.3, 1.95), 26),
    key(B[4] + 0.7, (X3 + 0.01, Y3 - 0.82, TOP3 + 0.55), (X3 + 0.02, Y3 + 0.02, TOP3 + 0.09), 30),   # the stall, the cross, the hourglass
    key(T_FIXED - 0.3, (X3 + 0.02, Y3 - 0.8, TOP3 + 0.55), (X3 + 0.02, Y3 + 0.02, TOP3 + 0.09), 30),
    key(T_FIXED + 0.5, (X3 + 0.04, Y3 - 0.78, TOP3 + 0.55), (X3 + 0.04, Y3 + 0.02, TOP3 + 0.09), 30),
    key(B[5] - 0.15, (X3 + 0.05, Y3 - 0.77, TOP3 + 0.55), (X3 + 0.04, Y3 + 0.02, TOP3 + 0.09), 30),
    key(B[5] + 0.6, (X4 - 0.32, Y4 - 0.92, TOP4 + 0.36), (X4 - 0.3, Y4, TOP4 + 0.1), 31),      # through the street (we follow her)
    key(B[6] - 0.15, (X4 + 0.22, Y4 - 0.9, TOP4 + 0.36), (X4 + 0.26, Y4, TOP4 + 0.1), 31),
    key(B[6] + 0.65, (X5 + 0.01, Y5 - 0.72, TOP5 + 0.38), (X5 + 0.01, Y5 + 0.05, TOP5 + 0.15), 26),   # the husband's request
    key(B[7] - 0.15, (X5 + 0.03, Y5 - 0.69, TOP5 + 0.38), (X5 + 0.01, Y5 + 0.05, TOP5 + 0.15), 26),
    key(B[7] + 0.7, (X6 - 0.4, 3.0, 1.72), (X6 - 0.4, 4.0, PLAT_Z + 1.0), 30),                  # the law book
    key(T_COUNCIL - 0.55, (X6 - 0.38, 3.04, 1.71), (X6 - 0.4, 4.0, PLAT_Z + 1.0), 30),
    key(T_COUNCIL + 0.1, (X6 + 0.48, 3.05, TOP6 + 0.48), (X6 + 0.48, 4.05, TOP6 + 0.14), 30),   # the town council and the church court
    key(B[8] - 0.15, (X6 + 0.5, 3.09, TOP6 + 0.47), (X6 + 0.48, 4.05, TOP6 + 0.14), 30),
    key(B[8] + 0.7, (X7, 3.3, 1.72), (X7, 5.3, 1.72), 24),                                      # the timeline
    key(B[10] + 0.25, (X7 + 0.03, 3.38, 1.72), (X7, 5.3, 1.72), 24),
    key(B[10] + 1.0, (X8 + 0.1, 2.5, 1.45), (X8 + 0.1, 4.6, 1.0), 24),                      # New Jersey
    key(TOTAL, (X8 + 0.12, 2.62, 1.44), (X8 + 0.1, 4.6, 1.0), 24),
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)
FAR = Vector((0, 0, -60))


def pop(t, t0, dur=0.25, over=0.3):
    u = clamp((t - t0) / dur, 0, 1); return max(1e-4, u + over * math.sin(math.pi * u)) if u > 0 else 1e-4


def slam(t, t0):
    """stamp scale: 2.4x down to 1 in 0.12 s, a squash wobble after; 1e-4 before"""
    u = clamp((t - t0) / 0.12, 0, 1)
    if u <= 0: return (1e-4,) * 3
    d = t - t0 - 0.12; sq = 0.1 * math.exp(-d * 16) * math.cos(d * 40) if d > 0 else 0.0
    s = 2.4 - 1.4 * u * u; return (s * (1 + sq), s, s * (1 - sq))


def drop_on(t, t0, h=0.06, dur=0.18):
    """a small thing dropped onto a head: scale pops, falls h, a tiny bounce. returns (scale, dz)"""
    if t < t0 - dur: return 1e-4, h
    u = clamp((t - (t0 - dur)) / dur, 0, 1); dz = h * (1 - u * u)
    if t > t0: d = t - t0; dz = 0.006 * abs(math.sin(d * 18)) * math.exp(-d * 9)
    return max(1e-4, min(1.0, u * 3)), dz


def hinge_angle(t):
    """the side halves: open 78 deg at the start, swing shut by T_SNAP, slam bounce"""
    if t < T_SNAP:
        u = clamp(t / T_SNAP, 0, 1); return R(40) * (1 - u ** 1.8)
    d = t - T_SNAP; return R(5) * math.exp(-d * 11) * abs(math.sin(d * 34))


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e                         # steady museum light, no flicker
    # ---- exhibit 0: the halves swing shut; the padlock; the head goes see-through; the plate presses the tongue; the spike
    a = hinge_angle(t)
    BR0['hinges'][0].rotation_euler = (0, 0, -a); BR0['hinges'][1].rotation_euler = (0, 0, a)
    BR0['lock'].scale = (pop(t, T_LOCK, 0.2, 0.35),) * 3
    BR0['lock'].rotation_euler = (R(18) * math.exp(-max(0, t - T_LOCK - 0.2) * 5) * math.sin(max(0, t - T_LOCK - 0.2) * 16), 0, 0)
    g = smooth(T_GHOST - 0.1, T_GHOST + 0.45, t) * (1 - smooth(T_UNGHOST, T_UNGHOST + 0.4, t))
    N(M_BUSTG)['Principled BSDF'].inputs['Alpha'].default_value = 1.0 - 0.8 * g
    BR0['tongue'].hide_render = g < 0.02
    pr = smooth(T_PRESS - 0.05, T_PRESS + 0.3, t)
    BR0['plate'].location = PLATE_REST + Vector((0, 0, 0.012 * (1 - pr)))
    BR0['tongue'].scale = (TONGUE_SC.x * (1 + 0.08 * pr), TONGUE_SC.y, TONGUE_SC.z * (1 - 0.3 * pr))
    BR0['tongue'].location = TONGUE_REST + Vector((0, 0, -0.0025 * pr))
    BR0['spike'].scale = (pop(t, T_SPIKE, 0.22, 0.3),) * 3
    # ---- exhibit 1: bubbles on gossip / argue / talk back; the SCOLD stamp
    for k, (b_, tk) in enumerate(zip(BUB1, (T_G1, T_G2, T_G3))):
        b_.scale = (pop(t, tk - 0.05, 0.22, 0.35),) * 3
        LADIES1[k].rotation_euler = (0, R(7) * math.sin(max(0, t - tk) * 22) * math.exp(-max(0, t - tk) * 5) if t > tk else 0.0, 0)
    # ---- exhibit 2: the pin drops on Edinburgh; 1567
    d = t - T_PIN2
    if d < -0.3: PIN2.location = EDIN + Vector((0, -0.8, 0.4)); PIN2.scale = (1e-4,) * 3
    else:
        PIN2.scale = (1, 1, 1); u = clamp((d + 0.3) / 0.3, 0, 1); PIN2.location = EDIN + Vector((0, -0.8 * (1 - u * u), 0.4 * (1 - u)))
        if d > 0: PIN2.location = EDIN + Vector((0, 0.006 * math.exp(-d * 9) * math.sin(d * 40), 0))
    EDLBL2.scale = (pop(t, T_PIN2 + 0.1, 0.22, 0.3),) * 3
    YEAR2.scale = (pop(t, T_YEAR2, 0.25, 0.25),) * 3
    # ---- exhibit 3: her bubble; the scale tips; the bridle pops on; she goes to the cross; the chain; the hourglass turns over
    BUB3.scale = (pop(t, T_SAID, 0.22, 0.35) * (1 - smooth(T_LOCKED - 0.3, T_LOCKED - 0.05, t)) + 1e-4,) * 3
    tip = smooth(T_CHEAT - 0.1, T_CHEAT + 0.35, t)
    BEAM3.rotation_euler = (0, R(-16) * tip + R(3) * math.sin(max(0, t - T_CHEAT - 0.25) * 14) * math.exp(-max(0, t - T_CHEAT - 0.25) * 4) * tip, 0)
    for pv in PANS3: pv.rotation_euler = (0, -BEAM3.rotation_euler.y, 0)
    s_, dz = drop_on(t, T_LOCKED); MB3.scale = (s_,) * 3; MB3.location = (0, 0, 0.114 + dz)
    w_ = smooth(T_LOCKED + 0.35, T_FIXED - 0.05, t)
    LADY3.location = LADY3_A.lerp(LADY3_B, w_) + Vector((0, 0, 0.008 * abs(math.sin(w_ * math.pi * 4))))
    LADY3.rotation_euler = (0, 0, lerp(LADY3_RZ, R(25), w_))
    CHAIN3.scale = (pop(t, T_FIXED, 0.22, 0.25),) * 3
    hu = smooth(T_HOUR - 0.05, T_HOUR + 0.4, t); HG3.rotation_euler = (R(180) * hu, 0, 0)
    fl_ = smooth(T_HOUR + 0.4, T_HOUR + 6.0, t)
    # sand: after the flip the old bottom pile is on top and drains down into the new bottom
    SANDB3.scale = (1, 1, max(1e-4, 1 - fl_)); SANDT3.scale = (1, 1, max(1e-4, fl_ if hu >= 1 else 1e-4))
    # ---- exhibit 4: led down the street; the crowd jeers (hops); things thrown, land, roll
    w_ = smooth(B[5] + 0.35, B[6] - 0.1, t)
    xl = X4 - 0.6 + 1.0 * w_
    step_ = 0.006 * abs(math.sin(t * 14)) if B[5] + 0.35 < t < B[6] - 0.1 else 0.0
    LADY4.location = (xl, Y4 - 0.02, TOP4 + step_); BEAD4.location = (xl + 0.15, Y4 - 0.02, TOP4 + 0.006 * abs(math.sin(t * 14 + 1.2)) * (step_ > 0))
    for k, (o, p0) in enumerate(CROWD4):
        j = 0.0
        if t > T_JEER - 0.1: j = 0.022 * max(0.0, math.sin((t - T_JEER) * 13 + k * 1.7)) * smooth(T_JEER - 0.1, T_JEER + 0.2, t) * (1 - smooth(B[6] - 0.4, B[6], t))
        o.location = p0 + Vector((0, 0, j))
        o.rotation_euler = (0, 0, (R(180) if k % 2 == 0 else 0.0) + (math.atan2(xl - p0.x, 0.4) * 0.5 if k % 2 == 0 else -math.atan2(xl - p0.x, 0.4) * 0.5))
    for k, o in enumerate(THROW4):
        t0 = T_THREW + 0.17 * k; d = t - t0
        src = CROWD4_REST[(3 + 2 * k) % len(CROWD4_REST)] + Vector((0, 0, 0.12))
        if d < 0 or d > 1.4: o.location = FAR; continue
        tx = Vector((xl + 0.05 * ((k % 3) - 1) + 0.12, Y4 - 0.02 + 0.06 * ((k % 2) * 2 - 1), TOP4 + 0.01))
        fl_t = 0.42
        if d < fl_t:
            u = d / fl_t; o.location = src.lerp(tx, u) + Vector((0, 0, 0.16 * math.sin(math.pi * u)))
        else:
            e = d - fl_t; o.location = tx + Vector((0.05 * (1 - math.exp(-e * 4)) * (1 if k % 2 else -1), 0, 0.03 * abs(math.sin(e * 12)) * math.exp(-e * 6)))
        o.rotation_euler = (d * 9, d * 7, 0)
    # ---- exhibit 5: the note goes from the husband to the official; YES; the bridle drops on the wife
    d = t - T_ASK
    if d < -0.2: NOTE5.location = FAR
    else:
        u = smooth(T_ASK, T_ASK + 0.6, t); NOTE5.location = NOTE5_A.lerp(NOTE5_B, u) + Vector((0, 0, 0.05 * math.sin(math.pi * u)))
        NOTE5.scale = (1.4 * pop(t, T_ASK - 0.2, 0.2, 0.3),) * 3; NOTE5.rotation_euler = (0, R(8) * math.sin(t * 6) * (1 - u), R(20) * u)
    OKS5.scale = slam(t, T_PUT - 0.1)
    s_, dz = drop_on(t, T_WIFE); MB5.scale = (s_,) * 3; MB5.location = (0, 0, 0.114 + dz)
    # ---- exhibit 6: the book opens; NOT LEGAL; the town hall and the church pop up; the bridle between them
    e = smooth(T_BOOK, T_BOOK + 0.55, t)
    for pv, s_ in PG6:
        if s_ > 0: pv.rotation_euler = (0, -R(178) * (1 - e), 0); pv.location.z = 0.012 + 0.026 * (1 - e)
    STAMP6.scale = slam(t, T_NEVER)
    HALL6.scale = (pop(t, T_COUNCIL, 0.28, 0.25),) * 3; CHURCH6.scale = (pop(t, T_CHURCH, 0.28, 0.25),) * 3
    MB6.scale = (pop(t, T_USED, 0.25, 0.3),) * 3; MB6.rotation_euler = (0, 0, R(30) * t)
    # ---- exhibit 7: the gold bar runs 1567 -> 1856; the red bar on to 1967; ENDED
    BAR7A.scale = (max(1e-4, smooth(T_TL0, T_TL1 + 0.2, t)), 1, 1); TLTX7[1856].scale = (pop(t, T_TL1 + 0.15, 0.25, 0.3),) * 3
    BAR7B.scale = (max(1e-4, smooth(T_TL2 - 0.3, T_TL3, t)), 1, 1); TLTX7[1967].scale = (pop(t, T_TL3, 0.25, 0.3),) * 3
    STAMP7.scale = slam(t, T_ENDED)
    # ---- exhibit 8: the pin on New Jersey; 1970 CHARGED; the gavel bangs twice; 1972 THROWN OUT
    d = t - T_PIN8
    if d < -0.3: PIN8.location = PIN8_REST + Vector((0, -0.8, 0.4)); PIN8.scale = (1e-4,) * 3
    else:
        PIN8.scale = (1, 1, 1); u = clamp((d + 0.3) / 0.3, 0, 1); PIN8.location = PIN8_REST + Vector((0, -0.8 * (1 - u * u), 0.4 * (1 - u)))
        if d > 0: PIN8.location = PIN8_REST + Vector((0, 0.006 * math.exp(-d * 9) * math.sin(d * 40), 0))
    CD8A.scale = (pop(t, T_CHARGED, 0.25, 0.3),) * 3; CD8B.scale = (pop(t, T_THREW8 + 0.1, 0.25, 0.3),) * 3
    ga = 0.0
    for tb in (T_JUDGE + 0.25, T_THREW8):
        if tb - 0.35 < t < tb: ga = R(38) * math.sin(math.pi * 0.5 * (t - (tb - 0.35)) / 0.2) if t < tb - 0.15 else R(38) * (1 - ((t - (tb - 0.15)) / 0.15) ** 2)
        elif tb <= t < tb + 0.25: ga = R(4) * math.exp(-(t - tb) * 14) * abs(math.sin((t - tb) * 40))
    GAV8.rotation_euler = (0, ga, 0)
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003 if t < B[2] else 0.005, 1.0, 1.3)
    for tn, a_ in ((T_SNAP, 0.004), (T_SCOLDS, 0.006), (T_NEVER, 0.006), (T_ENDED, 0.006), (T_JUDGE + 0.25, 0.005), (T_THREW8, 0.006)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0 if t > B[2] else 5.6)
    bpy.context.view_layer.update()
