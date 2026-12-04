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
    """time measured from the loop seam (... -1, 0, 1 ... across the end and the start), so anything driven by it matches at the seam"""
    return t if t < TOTAL / 2 else t - TOTAL


C0 = ((0.035, -0.2, G0 + 0.1), (0.0, 0.1, G0 + 0.085), 30)            # frame one: right on the swords (and the loop's last frame)
CK = [
    CKL(0.0, K0, *C0),
    CKL(T_COLOSSEUM, K0, (0.08, -0.75, G0 + 0.28), (0.0, 0.14, G0 + 0.08), 29),                       # ease back: the arena and its crowd
    CKL(B[1] - 0.42, K0, (0.12, -1.25, G0 + 0.48), (0.0, 0.18, G0 + 0.08), 28),
    CKL(B[1] + 0.4, K1, (0.0, -1.25, 1.42), (0.0, 0.05, 1.22), 30),                                  # Priscus and Verus; the finger rule
    CKL(T_LIFTS - 0.2, K1, (0.0, -1.1, 1.42), (0.0, 0.05, 1.28), 30),
    CKL(B[2] - 0.42, K1, (0.0, -1.1, 1.42), (0.0, 0.05, 1.38), 31),
    CKL(B[2] + 0.4, K2, (0.03, -0.85, 1.2), (0.0, 0.12, 0.95), 30),                                # the long fight; the crowd begs
    CKL(B[3] - 0.42, K2, (0.02, -0.72, 1.16), (0.0, 0.12, 0.95), 30),
    CKL(B[3] + 0.4, K3, (0.06, -1.15, 1.38), (0.06, 0.05, 1.2), 30),                                # the emperor; every movie
    CKL(T_MOVIE - 0.3, K3, (0.12, -1.08, 1.36), (0.12, 0.0, 1.15), 30),
    CKL(B[4] - 0.3, K3, (0.2, -1.25, 1.35), (0.25, -0.05, 1.05), 30),
    CKL(B[4] + 0.4, K4, (0.0, -0.95, 1.78), (0.0, 0.3, 1.78), 26),                                 # thumbs down ...
    CKL(T_DOWN4 + 0.1, K4, (0.0, -0.9, 1.72), (0.0, 0.3, 1.72), 26),
    CKL(T_LOSER, K4, (0.0, -1.3, 1.4), (0.0, 0.1, 1.05), 30),                                       # ... and the loser dies
    CKL(B[5] - 0.25, K4, (0.0, -1.25, 1.38), (0.0, 0.1, 1.05), 30),
    CKL(B[5] + 0.4, K5, (0.0, -1.25, 1.45), (0.0, 0.15, 1.38), 30),                                   # NOPE: both lift a finger
    CKL(B[6] - 0.42, K5, (0.0, -1.12, 1.42), (0.0, 0.15, 1.36), 30),
    CKL(B[6] + 0.4, K6, (0.04, -0.6, 1.5), (0.0, 0.05, 1.06), 32),                                # wooden swords and palms
    CKL(B[7] - 0.42, K6, (0.02, -0.52, 1.46), (0.0, 0.05, 1.06), 32),
    CKL(B[7] + 0.4, K7, (0.0, -0.75, 1.32), (0.0, 0.0, 0.9), 30),                                   # Martial's poem
    CKL(B[8] - 0.42, K7, (0.0, -0.66, 1.28), (0.0, 0.0, 0.9), 30),
    CKL(B[8] + 0.4, K8, (0.0, -1.35, 1.4), (0.0, 0.05, 1.15), 30),                                  # turned thumb - which way?
    CKL(T_NOBODY - 0.2, K8, (0.0, -1.2, 1.42), (0.03, 0.1, 1.25), 30),
    CKL(B[9] - 0.42, K8, (0.0, -1.05, 1.45), (0.05, 0.2, 1.42), 30),
    CKL(B[9] + 0.4, K9, (0.0, -1.6, 1.6), (0.0, 0.4, 1.55), 30),                                    # the 1872 painting
    CKL(B[10] - 0.25, K9, (0.0, -1.45, 1.6), (0.0, 0.4, 1.58), 30),
    CKL(B[10] + 0.6, K0, (0.12, -1.25, G0 + 0.48), (0.0, 0.18, G0 + 0.08), 28),                     # back round to the arena ...
    CKL(TOTAL, K0, *C0),                                                                              # ... and in on the swords: frame one again
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t): return interp(CK, t)


P0 = 0.9                                                  # one sword blow every 0.9 s in the opening clash
def duel(A, Bd, t, period, off, hit_lean=True):
    """two gladiators facing each other trade blows: returns the time of the last strike (sparks start there)"""
    n = math.floor((t + off) / period); ph = ((t + off) / period) % 1.0; ts = n * period - off
    att, dfn = (A, Bd) if n % 2 == 0 else (Bd, A)
    if ph < 0.15: a_up = 0.0
    elif ph < 0.8: a_up = smooth(0.15, 0.8, ph)
    else: a_up = 1 - smooth(0.8, 1.0, ph)
    att['arm_r'].rotation_euler = (-R(72) - R(85) * a_up, 0, 0)
    blk = max(1 - smooth(0.0, 0.3, ph), smooth(0.75, 1.0, ph))
    dfn['arm_l'].rotation_euler = (-R(45) - R(40) * blk, R(10) * blk, 0)
    att['arm_l'].rotation_euler = (-R(40), 0, 0); dfn['arm_r'].rotation_euler = (-R(55) - R(10) * math.sin(t * 3), 0, 0)
    if hit_lean:
        att['hips'].rotation_euler = (-R(10) * (1 - a_up), 0, 0); dfn['hips'].rotation_euler = (R(6) * blk, 0, 0)
    return ts


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); tw = wrap_t(t)
    for lt, e in MUSEUM_LIGHTS: lt.data.energy = e
    # ---- exhibit 0: the clash (driven by the seam time, so the end runs into frame one); sparks; the crowd jumps up
    ts = duel(PR0, VE0, tw, P0, 0.08)
    sparks_frame(SP0, Vector((0.0, 0.085, G0 + 0.11)), tw, ts + 0.0, seed=int(ts * 7) % 13, spread=0.1)
    for g_, x_ in ((PR0, -0.085), (VE0, 0.085)): g_['root'].location.x = x_ + 0.006 * math.sin(tw * 2.3 + x_ * 40)
    up = smooth(T_JUMPS - 0.2, T_JUMPS + 0.12, tw)
    for f_, z0, ph in AR0['fans']: f_.location.z = z0 + 0.016 * up + 0.004 * abs(math.sin(tw * 6 + ph)) * (0.3 + up)
    # ---- exhibit 1: the statues turn a touch on their names; the big hand lifts a finger; the rule sign
    ST1A['root'].rotation_euler = (0, 0, R(14) - R(14) * math.sin(math.pi * clamp((t - T_PRISCUS) / 0.6, 0, 1)))
    ST1B['root'].rotation_euler = (0, 0, R(-14) + R(14) * math.sin(math.pi * clamp((t - T_VERUS) / 0.6, 0, 1)))
    BH1['index'].scale = (pop(t, T_LIFTS - 0.05, 0.22, 0.3),) * 3; BH1['thumb'].rotation_euler = (R(85) * smooth(T_LIFTS - 0.15, T_LIFTS + 0.05, t), 0, 0)
    BH1['root'].rotation_euler = (0, 0, R(6) * math.sin(t * 2))
    SG1.scale = (pop(t, T_FINGER1 + 0.1, 0.25, 0.3),) * 3
    # ---- exhibit 2: the long fight; the hourglass flips; the crowd waves white cloths
    duel(PR2, VE2, t, 1.25, 0.3)
    th_ = R(180) * smooth(T_LONG - 0.3, T_LONG + 0.15, t); h_ = 0.14 * 1.3
    HG2['root'].rotation_euler = (th_, 0, 0); HG2['root'].location = (0.33, -0.24 + h_ / 2 * math.sin(th_), TOP2 + h_ / 2 - h_ / 2 * math.cos(th_))
    on2 = smooth(T_BEGGING - 0.3, T_BEGGING, t)
    for pv, ph in CL2: pv.scale = (max(1e-4, on2),) * 3; pv.rotation_euler = (0, R(40) * math.sin(t * 9 + ph), 0)
    for f_, z0, ph in AR2['fans']: f_.location.z = z0 + 0.012 * on2 + 0.004 * abs(math.sin(t * 7 + ph)) * on2
    # ---- exhibit 3: Titus lifts his hand; the big thumb wobbles side to side (deciding); the clapperboard pops and claps
    TI3['arm_r'].rotation_euler = (-R(95) * smooth(T_CHOOSE - 0.3, T_CHOOSE + 0.1, t), 0, 0)
    BH3['root'].rotation_euler = (0, R(90) + R(28) * math.sin(t * 3.6), 0)
    CLP3.parent.scale = (pop(t, T_MOVIE - 0.15, 0.25, 0.3),) * 3
    CLP3.rotation_euler = (0, -R(28) * (1 - smooth(T_MOVIE + 0.25, T_MOVIE + 0.33, t)), 0)
    # ---- exhibit 4: five big hands turn thumbs down one after another; red light; the winner stands over the loser
    for j, h_ in enumerate(HANDS4):
        u = smooth(T_TURNS + 0.09 * j, T_TURNS + 0.09 * j + 0.3, t); ov = 0.1 * math.sin(math.pi * clamp((t - T_TURNS - 0.09 * j - 0.3) / 0.25, 0, 1))
        h_['root'].rotation_euler = (0, R(180) * (u + ov) + R(10) * math.sin(t * 2 + j) * (1 - u), 0)
    REDL4.data.energy = 140.0 * smooth(T_DOWN4 - 0.2, T_DOWN4 + 0.2, t)
    WI4['arm_r'].rotation_euler = (-R(150) * smooth(T_LOSER - 0.6, T_LOSER - 0.2, t) * (1 - smooth(T_DIES - 0.05, T_DIES + 0.1, t)) - R(35) * smooth(T_DIES - 0.05, T_DIES + 0.1, t), 0, 0)
    # ---- exhibit 5: NOPE; they stop fighting, lower their weapons; both big hands lift a finger at the same moment
    STAMP5.scale = slam(t, T_NOTWHAT + 0.05)
    if t < T_BOTH5 - 0.1: duel(PR5, VE5, t, 1.1, 0.2)
    else:
        k_ = smooth(T_BOTH5 - 0.1, T_BOTH5 + 0.3, t)
        for g_ in (PR5, VE5):
            g_['arm_r'].rotation_euler = (-R(20) * k_ - R(60) * (1 - k_), 0, 0); g_['arm_l'].rotation_euler = (-R(30), 0, 0); g_['hips'].rotation_euler = (R(8) * k_, 0, 0)
    for h_ in BH5: h_['index'].scale = (pop(t, T_LIFTED, 0.22, 0.3),) * 3; h_['thumb'].rotation_euler = (R(85) * smooth(T_LIFTED - 0.1, T_LIFTED + 0.1, t), 0, 0)
    # ---- exhibit 6: two palms, two wooden swords, FREE
    for j, o in enumerate(PA6): o.scale = (pop(t, T_TIE + 0.1 + 0.15 * j, 0.25, 0.25),) * 3
    for j, o in enumerate(RU6): o.scale = (1.2 * pop(t, T_WIN - 0.25 + 0.2 * j, 0.25, 0.3),) * 3
    FR6.scale = (pop(t, T_FREEDOM, 0.25, 0.3),) * 3
    # ---- exhibit 7: the scroll rolls open
    u7 = smooth(B[7] + 0.25, T_WRITTEN, t); w7 = SC7['w']
    SC7['sheet'].scale = (max(1e-4, u7), 1, 1); SC7['rod'].location.x = -w7 / 2 + w7 * u7; SC7['rod'].rotation_euler = (0, u7 * 18.0, 0)
    QU7.rotation_euler = (0, 0, 0.12 * math.sin(t * 8) * smooth(B[7], B[7] + 0.3, t))
    # ---- exhibit 8: the big thumb swings up, sideways, down and back - nobody knows which way; question marks
    BH8['root'].rotation_euler = (0, R(180) * (0.5 - 0.5 * math.cos(2 * math.pi * max(0.0, t - B[8] - 0.3) / 2.4)), 0)
    for j, o in enumerate(QM8):
        o.location = Vector((-0.2 + 0.2 * j, 0.12, 1.75 + 0.05 * (j % 2) + 0.015 * math.sin(t * 4 + j)))
        o.scale = (pop(t, T_NOBODY - 0.1 + 0.15 * j, 0.22, 0.35),) * 3
    # ---- exhibit 9: 1872 slams onto the painting; the thumbs-down hand turns slowly on its pedestal
    STAMP9.scale = slam(t, T_Y1872 + 0.05)
    BH9['root'].rotation_euler = (0, R(180), R(20) * math.sin(t * 0.9))
    # ---- camera, with a nod on each thud
    cp, ct, lens = camera(t)
    cp = cp + shake(t, 0.002, 1.0, 1.3)
    for tn, a_ in ((T_NOTWHAT + 0.05, 0.005), (T_Y1872 + 0.05, 0.006), (T_DOWN4, 0.004)):
        if t > tn: cp = cp + shake(t, a_, 4.0, 13.0) * math.exp(-(t - tn) * 6.0)
    look(cp, ct, lens, 8.0)
    bpy.context.view_layer.update()
