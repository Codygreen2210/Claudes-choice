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
BZ = lambda z: 0.12 + z                                     # replica height -> world z
CK = [
    key(0.0, (X0 + 0.55, Y0 - 1.25, BZ(2.0)), (X0, Y0, BZ(2.0)), 30),                         # the blade is already coming down: we ride with it
    key(T_CRASH, (X0 + 0.32, Y0 - 1.5, BZ(0.98)), (X0, Y0, BZ(0.82)), 30),
    key(T_CRASH + 0.25, (X0 + 0.32, Y0 - 1.52, BZ(0.98)), (X0, Y0, BZ(0.82)), 30),
    key(T_NAME0 + 0.1, (X0 + 0.5, Y0 - 3.05, 1.45), (X0, Y0, 1.3), 30),                       # pull back: the whole machine
    key(B[1] - 0.15, (X0 + 0.45, Y0 - 3.1, 1.45), (X0, Y0, 1.3), 30),
    key(B[1] + 0.75, (X1 + 0.05, Y1 - 1.75, 1.3), (X1 + 0.05, Y1, 1.15), 30),                  # Dr. Guillotin and the easel
    key(B[2] - 0.15, (X1 + 0.08, Y1 - 1.7, 1.3), (X1 + 0.06, Y1, 1.15), 30),
    key(B[2] + 0.7, (X2 - 0.06, Y2 - 1.15, TOP2 + 0.5), (X2 - 0.06, Y2, TOP2 + 0.3), 24),    # 1789: the lectern and the balance
    key(B[3] - 0.15, (X2 - 0.04, Y2 - 1.11, TOP2 + 0.5), (X2 - 0.05, Y2, TOP2 + 0.3), 24),
    key(B[3] + 0.65, (X3 - 0.5, Y3 - 0.95, TOP3 + 0.42), (X3 - 0.5, Y3, TOP3 + 0.17), 28),     # the drawing
    key(T_HARP - 0.45, (X3 - 0.48, Y3 - 0.93, TOP3 + 0.42), (X3 - 0.5, Y3, TOP3 + 0.17), 28),
    key(T_HARP + 0.25, (X3 + 0.22, Y3 - 1.02, TOP3 + 0.42), (X3 + 0.22, Y3, TOP3 + 0.14), 24),   # the harpsichord and the model
    key(B[5] - 0.15, (X3 + 0.25, Y3 - 0.99, TOP3 + 0.41), (X3 + 0.23, Y3, TOP3 + 0.14), 24),
    key(B[5] + 0.7, (X4, 2.85, 1.6), (X4, 5.3, 1.62), 26),                                     # the map and the old machines
    key(B[6] - 0.15, (X4 + 0.02, 2.92, 1.6), (X4, 5.3, 1.62), 26),
    key(B[6] + 0.7, (X5 - 0.02, Y5 - 1.6, 1.2), (X5 - 0.02, Y5, 1.05), 26),                   # myth 2: the rumour and the headstone
    key(B[7] - 0.15, (X5 + 0.01, Y5 - 1.56, 1.2), (X5 - 0.01, Y5, 1.05), 26),
    key(B[7] + 0.7, (X6 - 0.02, Y6 - 1.3, TOP6 + 0.46), (X6 - 0.02, Y6, TOP6 + 0.18), 28),   # the family name
    key(B[8] - 0.15, (X6 + 0.01, Y6 - 1.26, TOP6 + 0.46), (X6, Y6, TOP6 + 0.18), 28),
    key(B[8] + 0.7, (X7, 3.25, 1.95), (X7, 5.3, 1.95), 26),                                    # the timeline
    key(T_STAR - 0.8, (X7 + 0.03, 3.3, 1.95), (X7, 5.3, 1.95), 26),
    key(T_STAR - 0.05, (XT7 - 0.02, YT7 - 1.1, TOP7 + 0.45), (XT7, YT7, TOP7 + 0.12), 26),      # the reel, the ticket, the popcorn
    key(B[10] - 0.2, (XT7, YT7 - 1.07, TOP7 + 0.44), (XT7, YT7, TOP7 + 0.12), 26),
    key(T_ENDED - 0.15, (X8, 2.9, 1.7), (X8, 4.1, 1.35), 28),                                   # 1981: ENDED
    key(TOTAL, (X8 + 0.03, 3.02, 1.68), (X8, 4.1, 1.35), 28),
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


def blade_z(t):
    """already falling at frame one (slow motion), speeding up, landing on T_CRASH; a small rebound"""
    if t < T_CRASH:
        u = t / T_CRASH; return GUP - (GUP - GDOWN) * (0.3 * u + 0.7 * u * u)
    d = t - T_CRASH; return GDOWN + 0.012 * abs(math.sin(d * 26)) * math.exp(-d * 10)


def pin_drop(pn, rest, t, t0):
    d = t - t0
    if d < -0.3: pn.location = rest + Vector((0, -0.8, 0.4)); pn.scale = (1e-4,) * 3; return
    pn.scale = (1, 1, 1); u = clamp((d + 0.3) / 0.3, 0, 1); pn.location = rest + Vector((0, -0.8 * (1 - u * u), 0.4 * (1 - u)))
    if d > 0: pn.location = rest + Vector((0, 0.006 * math.exp(-d * 9) * math.sin(d * 40), 0))


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e                         # steady museum light, no flicker
    # ---- exhibit 0: the blade drops; a puff of dust off the lunette
    set_blade(G0, blade_z(t))
    for k, p in enumerate(DUST0):
        d = t - T_CRASH
        if True: p.location = FAR; continue                         # no dust: the puffs read as cotton balls
        a_ = 2 * math.pi * k / len(DUST0) + 0.3; sp = 0.12 + 0.05 * h1(k)
        p.location = LUNC0 + Vector((math.cos(a_) * sp * (1 - math.exp(-d * 4)) * 1.6, -0.06 - 0.12 * d, -0.1 + 0.08 * d + 0.04 * math.sin(a_)))
        p.scale = (0.035 + 0.06 * d,) * 3
    # ---- exhibit 1: MYTH #1; the stamp on 'never'
    SIGN1.scale = (pop(t, T_MYTH1, 0.25, 0.3),) * 3
    STAMP1.scale = slam(t, T_NEVER1)
    # ---- exhibit 2: the card; 1789; the balance levels out on 'same'; the second card
    CARD2A.scale = (pop(t, T_AGAINST, 0.25, 0.3),) * 3
    YEAR2.scale = (pop(t, T_Y1789, 0.25, 0.25),) * 3
    lv = smooth(T_SAME - 0.2, T_SAME + 0.35, t); d = t - T_SAME - 0.15
    BEAM2.rotation_euler = (0, R(14) * (1 - lv) + (R(2.5) * math.sin(d * 12) * math.exp(-d * 4) if d > 0 else 0.0), 0)
    for pv in PANS2: pv.rotation_euler = (0, -BEAM2.rotation_euler.y, 0)
    CARD2B.scale = (pop(t, T_RICH, 0.25, 0.3),) * 3
    # ---- exhibit 3: the drawing draws itself; the cards; the model goes up piece by piece; LOUISETTE
    CARD3A.scale = (pop(t, T_SURGEON, 0.25, 0.3),) * 3
    for k, pv in enumerate(LINES3):
        t0 = T_DREW + 0.16 * k; pv.scale = (max(1e-4, smooth(t0, t0 + 0.22, t)), 1, 1)
    LUNR3.scale = (pop(t, T_DREW + 0.16 * len(LINES3), 0.2, 0.2),) * 3
    CARD3B.scale = (pop(t, T_HARP, 0.25, 0.3),) * 3
    for k, gk in enumerate(('base', 'posts', 'beam', 'lunette', 'bench', 'blade')):
        G3['groups'][gk].scale = (pop(t, T_BUILT + 0.15 * k, 0.2, 0.3),) * 3
    PLATE3.scale = (pop(t, T_LOUISETTE, 0.25, 0.3),) * 3
    # ---- exhibit 4: pins on Halifax and Edinburgh; the two old machines; 200+ YEARS EARLIER
    for (pn, rest, lb), t0 in zip(PINS4, (T_ENG, T_SCOT)):
        pin_drop(pn, rest, t, t0); lb.scale = (pop(t, t0 + 0.1, 0.22, 0.3),) * 3
    for k, (rt, cd) in enumerate(OLD4):
        rt.scale = (pop(t, T_MACH + 0.2 * k, 0.28, 0.25),) * 3; cd.scale = (pop(t, T_MACH + 0.2 * k + 0.1, 0.25, 0.3),) * 3
    SIGN4.scale = (pop(t, T_EARLIER, 0.25, 0.25),) * 3
    # ---- exhibit 5: MYTH #2; the stamp; the headstone rises out of the table; NATURAL CAUSES
    SIGN5.scale = (pop(t, T_MYTH2, 0.25, 0.3),) * 3
    STAMP5.scale = slam(t, T_NEVER2)
    rz_ = smooth(T_DIED - 0.1, T_DIED + 0.45, t); GRAVE5.location.z = TOP5 - 0.42 * (1 - rz_) + (0.004 * math.sin((t - T_DIED - 0.45) * 30) * math.exp(-(t - T_DIED - 0.45) * 8) if t > T_DIED + 0.45 else 0.0)
    CARD5.scale = (pop(t, T_Y1814 + 0.2, 0.25, 0.3),) * 3
    # ---- exhibit 6: the family hops; the letter flies to the official; NO; the name sign flips to NEW NAME
    for k, o in enumerate(FAM6):
        d = t - T_FAMILY - 0.1 * k; o.location.z = TOP6 + (0.02 * abs(math.sin(d * 9)) * math.exp(-d * 3) if d > 0 else 0.0)
    if t < T_ASK7 - 0.2: LET6.location = FAR
    else:
        u = smooth(T_ASK7, T_ASK7 + 0.7, t); LET6.location = LET6_A.lerp(LET6_B, u) + Vector((0, 0, 0.07 * math.sin(math.pi * u)))
        LET6.scale = (1.3 * pop(t, T_ASK7 - 0.2, 0.2, 0.3),) * 3; LET6.rotation_euler = (0, R(8) * math.sin(t * 6) * (1 - u), R(-8) * u)
    NO6.scale = slam(t, T_NO7)
    fl_ = smooth(T_CHANGED, T_CHANGED + 0.5, t); NSB6.rotation_euler = (0, 0, R(180) * fl_)
    NSB6.location.z = 0.1 + 0.04 * math.sin(math.pi * fl_)
    # ---- exhibit 7: the gold bar runs 1792 -> 1977; NEARLY 200 YEARS; 1977; the reel, ticket and popcorn
    BAR7.scale = (max(1e-4, smooth(T_KEPT, T_YEARS + 0.2, t)), 1, 1)
    BIG7.scale = (pop(t, T_YEARS, 0.25, 0.3),) * 3
    TLTX7[1977].scale = (pop(t, T_Y1977, 0.25, 0.3),) * 3
    for k, o in enumerate((REEL7, TIX7, POP7)): o.scale = (pop(t, T_STAR + 0.05 + 0.15 * k, 0.25, 0.3),) * 3
    REELS7.rotation_euler = (0, 0, -R(160) * max(0.0, t - T_STAR))
    # ---- exhibit 8: ENDED; 1981
    STAMP8.scale = slam(t, T_ENDED)
    YEAR8.scale = (pop(t, T_Y1981, 0.25, 0.25),) * 3
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.003, 1.0, 1.3)
    for tn, a_ in ((T_CRASH, 0.012), (T_NEVER1, 0.006), (T_NEVER2, 0.006), (T_NO7, 0.005), (T_ENDED, 0.006)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
