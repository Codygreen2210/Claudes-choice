# ================================================================ animation and the one continuous camera move
EV = json.load(open(os.path.join(HERE, 'events.json')))
globals().update({'T_' + k: v for k, v in EV.items()})
bpy.context.view_layer.update()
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
def slam(t, t0):
    u = clamp((t - t0) / 0.12, 0, 1)
    if u <= 0: return (1e-4,) * 3
    d = t - t0 - 0.12; sq = 0.1 * math.exp(-d * 16) * math.cos(d * 40) if d > 0 else 0.0
    s = 2.4 - 1.4 * u * u; return (s * (1 + sq), s, s * (1 - sq))
def wrap_t(t): return t if t < TOTAL / 2 else t - TOTAL

# ---- scene time for the cliff: the cold open runs, REWINDS, runs again; it freezes on "not what actually happens"; at the end it runs into frame one
T_RW0, T_RW1, ST_RW = 2.5, 3.3, -0.4
T_FZ0 = 11.5; ST_FZ = ST_RW + (T_FZ0 - T_RW1)
def scene_t(t):
    if t <= T_RW0: return t
    if t < T_RW1: u = sm((t - T_RW0) / (T_RW1 - T_RW0)); return lerp(T_RW0, ST_RW, u)
    if t < T_FZ0: return ST_RW + (t - T_RW1)
    if t < 30.0: return ST_FZ
    return t - TOTAL
def rewinding(t): return T_RW0 < t < T_RW1

HZ = HERO_P.z; E0 = edge(0.0)
C0 = ((E0 + 0.36, -0.27, HZ + 0.085), (HERO_P.x + 0.01, 0.0, HZ + 0.06), 62)
def co_cam(st):
    """the cold-open camera, driven by scene time (so the rewind runs the camera backwards too)"""
    ks = [key(-1.0, *C0), key(0.0, *C0), key(0.6, (E0 + 0.33, -0.25, HZ + 0.08), (HERO_P.x + 0.01, 0.02, HZ + 0.06), 60),
          key(1.3, (E0 + 0.8, -0.5, HZ + 0.32), (E0 - 0.45, 0.55, HZ + 0.0), 30),                       # back and up: the horde pours past it and over
          key(2.5, (E0 + 0.95, 1.35, HZ + 0.45), (E0 + 0.7, 0.75, HZ - 3.2), 22)]                       # out over the drop, looking down the fall
    return interp(ks, st)
_bc = Vector((E0 + 0.7, 0.8, HZ - 1.4))                                          # the frozen fall, orbited
def orbit(a_, r_=1.9, h=0.6): return (_bc.x + r_ * math.cos(a_), _bc.y + r_ * math.sin(a_), _bc.z + h)
CW = Vector((RX0, -0.55, CAM_RIVER_Z)); CWT = Vector((river_x(SW_Y), SW_Y, water_z(SW_Y) + 0.06))
def BDW(x, z): return BD.matrix_world @ Vector((x, 0, z))
FILEW = FILE.matrix_world @ Vector((0, 0, 0)); TVW = TV.matrix_world @ Vector((-0.04, -0.2, 0.97)); RTW = RT.matrix_world @ Vector((0, 0, RTZ))
CK = [
    key(T_RW1, *C0),
    key(3.9, (E0 + 0.6, -0.45, HZ + 0.08), (HERO_P.x, 0.05, HZ + 0.04), 90),
    key(5.5, (13.5, -13.0, HZ + 2.8), (-1.5, 1.6, HZ - 2.6), 30),                               # out over the sea: the cliff, the stream, the sun
    key(6.7, (12.8, -12.2, HZ + 2.55), (-1.5, 1.6, HZ - 2.6), 30),
    key(7.7, (-3.3, -0.2, HZ + 0.5), (-1.9, 0.65, HZ + 0.02), 34),                               # beside the running stream
    key(9.4, (-1.4, -0.15, HZ + 0.48), (E0 - 0.1, 0.7, HZ - 0.05), 34),
    key(10.7, (E0 + 0.15, -0.55, HZ + 0.75), (E0 + 0.8, 0.8, HZ - 4.0), 26),                     # at the edge, looking down the plunge
    key(T_FZ0, (E0 + 0.25, -0.6, HZ + 0.6), (E0 + 0.8, 0.8, HZ - 3.0), 26),
]
for j in range(9): a_ = R(-110 + 70 * j / 8); CK.append(key(T_FZ0 + 0.25 + 1.45 * j / 8, orbit(a_), tuple(_bc), 30))      # bullet time round the frozen fall
CK += [
    key(13.65, (E0 + 2.2, -1.2, HZ + 1.3), (MEADOW.x, MEADOW.y, HZ + 0.2), 30),                     # rise up over the edge first (never through the cliff)
    key(14.2, (MEADOW.x + 1.5, MEADOW.y + 1.6, HZ + 1.1), (MEADOW.x, MEADOW.y, HZ - 0.1), 28),  # the meadow: they come out of their burrows and spread
    key(15.9, (MEADOW.x + 1.2, MEADOW.y + 1.3, HZ + 0.9), (MEADOW.x - 0.2, MEADOW.y - 0.2, HZ - 0.1), 30),
    key(16.9, (RX0 - 0.5, -2.2, CAM_RIVER_Z - 0.3), CWT, 60),                                   # the river: one swims across
    key(19.4, (RX0 - 0.1, -0.9, CAM_RIVER_Z - 0.05), CWT, 55),
    key(19.9, tuple(CW), tuple(CWT), 45),
    key(21.5, RL(0.12, 3.4, 1.45), RL(0.0, 0.0, SCR_Z + SCR_H / 2), 24),                         # pull back out of the "screen" into the evidence room
    key(22.0, RL(0.25, 3.2, 1.45), RL(0.0, 0.0, SCR_Z + SCR_H / 2), 24),
    key(22.6, RL(1.15, 1.45, 1.45), FILEW + Vector((0, 0, 0.02)), 30),                          # the desk: the case file, the film can
    key(24.7, RL(1.25, 1.55, 1.38), FILEW + Vector((0, 0, 0.02)), 32),
    key(25.5, RL(-1.25, 3.05, 1.62), BDW(0.55, 0.05), 28),                                       # the board: the map, Alberta, no wild lemmings
    key(27.6, RL(-1.45, 3.2, 1.6), BDW(0.45, -0.05), 30),
    key(28.4, RL(0.55, 4.0, 1.45), RTW + Vector((-0.45, 0, 0.05)), 32),                          # the reconstruction: bought, spun on a turntable
    key(30.2, RL(0.62, 4.15, 1.4), RTW + Vector((-0.3, 0, 0.05)), 34),
    key(30.7, RTW + Vector((0.62, -0.78, 0.62)), RTW + Vector((0.58, 0.0, 0.12)), 38),            # ... driven off a riverbank
    key(32.0, RTW + Vector((0.6, -0.7, 0.58)), RTW + Vector((0.58, 0.0, 0.12)), 40),
    key(32.85, RL(1.35, 1.55, 1.3), FILEW, 40),                                                   # EXPOSED on the file
    key(33.5, RL(1.38, 1.62, 1.28), FILEW, 40),
    key(34.2, RL(1.1, 3.2, 1.22), TVW, 42),                                                       # the TV: a Canadian reporter, 1982
    key(37.4, RL(1.25, 3.4, 1.18), TVW, 44),
    key(38.15, RL(0.0, 2.3, 1.35), RL(0.0, 0.0, 1.45), 28),                                       # back to the screen ...
    key(38.75, RL(0.0, -0.35, 1.35), RL(0.0, -4.0, 1.2), 28),                                     # ... and through it
    key(39.05, (-18.0, -3.2, HZ + 2.2), (-6.0, -2.0, HZ + 0.4), 30),                              # a swoop to the cliff
    key(39.4, (-10.0, -1.8, HZ + 2.8), (E0, 0.0, HZ - 0.5), 32),
    key(39.95, (E0 + 1.5, -0.95, HZ + 0.35), (HERO_P.x, 0.0, HZ + 0.04), 60),
    key(40.6, (E0 + 0.4, -0.3, HZ + 0.09), (HERO_P.x + 0.01, 0.0, HZ + 0.06), 60),
    key(TOTAL, *C0),                                                                               # frame one again
]
for a_, b_ in zip(CK, CK[1:]): assert b_[0] > a_[0], ('camera keys out of order', a_[0], b_[0])
def camera(t):
    if t < T_RW1: return co_cam(scene_t(t))
    return interp(CK, t)

T_ROOM_ON, T_ROOM_OFF = 20.1, 38.95
STATION = [light_at('st_board', 'SPOT', RL(-1.4, 2.4, 2.9), BDW(0.0, 0.0), 0.0, (1.0, 0.92, 0.8), 0.1), light_at('st_recon', 'SPOT', RL(0.9, 4.5, 2.9), RTW, 0.0, (1.0, 0.9, 0.78), 0.1)]
for lt in STATION: lt.data.spot_size = R(55); lt.data.spot_blend = 0.7; lt.visible_camera = False
RM += STATION
NIGHT_E = {lt.name: lt.data.energy for lt in RM if lt.type == 'LIGHT'}


def room_frame(t):
    on = T_ROOM_ON <= t <= T_ROOM_OFF
    for o in RM: o.hide_render = not on
    if not on: return
    for o in (TTL + RBL): o.hide_render = False
    STATION[0].data.energy = 260 * smooth(24.5, 25.0, t); STATION[1].data.energy = 300 * smooth(27.5, 28.0, t)
    for k, pv in enumerate(PJREELS): pv.rotation_euler = (0, R(90), t * (3.0 + k))
    FILMV_FAC.inputs[1].default_value = 0.85 + 0.15 * wob(t, 18.0, 2.0)
    FILMV_MAP.inputs['Location'].default_value = (h1(int(t * 24)) * 3, 0, h1(int(t * 24) + 7) * 3)
    BEAM['fade'] = 0.06 * (1.0 + 0.15 * wob(t, 20.0, 1.0))
    # desk: the case file opens; typing
    FCOV.rotation_euler = (0, -R(172) * smooth(T_DISNEY - 0.35, T_DISNEY + 0.15, t), 0)
    msg = 'WHITE WILDERNESS  1958'; n_ = int(clamp((t - 22.2) / 2.2, 0, 1) * len(msg)); TWTXT.data.body = msg[:n_]
    TWP.location = (-0.004 * n_, 0.08, 0.13)
    EXPOSED.scale = slam(t, T_EXPOSED - 0.05)
    # board: strings, Alberta, the crate comes down from lemming country, the note
    for j, o in enumerate(STRINGS): o.scale = (pop(t, T_CREW - 0.3 + 0.15 * j, 0.25, 0.1),) * 3
    ALB.scale = (pop(t, T_ALBERTA - 0.12, 0.3, 0.35),) * 3
    for j, o in enumerate(DOTS): o.scale = (pop(t, T_ALBERTA + 0.1 + 0.06 * j, 0.12, 0.3),) * 3
    u = smooth(T_ALBERTA + 0.15, T_NATURALLY + 0.2, t); CRATE.location = (lerp(0.15, -0.38, u), -0.02, lerp(0.3, -0.22, u) + 0.06 * math.sin(u * 5.4) + 0.012 * abs(math.sin(t * 14)) * (0 < u < 1))
    NOTE1.scale = (pop(t, T_WILD - 0.35, 0.25, 0.35),) * 3
    # reconstruction: the receipt; the turntable spins; the crew man shoves them off the bank into the water
    REC.scale = (pop(t, T_BOUGHT - 0.12, 0.25, 0.3),) * 3
    spin = max(0.0, t - T_SPINNING + 0.35); TTP.rotation_euler = (0, 0, 2.2 * spin * spin / (1 + 0.6 * spin))
    for j, e_ in enumerate(TTL): e_.instance_collection = LEMPOSE['run%d' % (int(t * 14 + j) % 4)]
    sw = smooth(T_DROVE - 0.2, T_DROVE + 0.25, t) * (1 - smooth(T_FOOTAGE, T_FOOTAGE + 0.4, t))
    CREW.location.x = -0.24 + 0.08 * smooth(T_DROVE - 0.3, T_RIVERBANK + 0.3, t); BROOM.rotation_euler = (R(35) * math.sin(t * 12) * sw, 0, 0)
    for j, e_ in enumerate(RBL):
        td = T_DROVE + 0.05 + 0.17 * j; u = t - td; y_ = -0.16 + 0.065 * j
        if u < 0: e_.location = (-0.13 + 0.015 * (j % 2), y_, 0.268); e_.rotation_euler = (0, 0, 0); continue
        x_ = -0.13 + 0.6 * u
        if x_ < 0.06: e_.location = (x_, y_, 0.268); e_.rotation_euler = (0, 0, 0); e_.instance_collection = LEMPOSE['run%d' % (int(t * 16 + j) % 4)]
        else:
            dt = (x_ - 0.06) / 0.6; z_ = 0.268 - 4.9 * dt * dt
            e_.location = (0.06 + 0.25 * dt, y_, max(0.03, z_)); e_.rotation_euler = (0, R(200) * min(dt, 0.3), 0)
            if z_ < 0.03: e_.location = (0.15 + 0.05 * j, y_, 0.035)
    # TV: static, then the reporter and 1982
    on_ = smooth(32.0, 32.3, t); TVL.data.energy = 25 * on_; TVS.hide_render = on_ < 0.5
    st_ = 1 - smooth(T_REPORTER - 0.45, T_REPORTER - 0.25, t); TVST.hide_render = st_ < 0.05
    TVSET.hide_render = False; TV82.scale = (pop(t, T_Y1982 - 0.1, 0.25, 0.35),) * 3


def frame(f):
    t = f / FPS; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); tw = wrap_t(t); st = scene_t(t)
    # ---- the cliff: the lone lemming breathes and sniffs (on the seam time, so the end runs into frame one), the stream runs on scene time
    HERO.rotation_euler = (0, 0, R(-24) + R(5) * math.sin(tw * 1.4) + R(2) * math.sin(tw * 5.3)); HERO.scale = (1.0, 1.0, 1.0 + 0.015 * math.sin(tw * 7.0))
    stream_frame(st)
    for k, pv in enumerate(FCAM['reels']): pv.rotation_euler = (R(90), 0, tw * 2.5)
    SEA.modifiers['ocean'].time = 20.0 + (st if t < 30 else tw)
    FOAM_MAP.inputs['Location'].default_value = (0.3 * math.sin(tw * 0.4), 0.15 * tw, 0)
    RIVER_MAP.inputs['Location'].default_value = (0.0, 1.1 * t, 0.0)
    # ---- the meadow and the river
    meadow_frame(t, T_EXPLODE - 0.25)
    swim_frame(t, 16.95, 19.35)
    room_frame(t)
    cp, ct, lens = camera(t)
    if rewinding(t): cp = cp + shake(t, 0.006, 2.0, 30.0)
    elif T_ROOM_ON + 0.8 < t < T_ROOM_OFF - 0.3: cp = cp + shake(t, 0.004, 1.0, 1.1)          # a little handheld in the expose
    if T_EXPOSED - 0.05 < t < T_EXPOSED + 0.6: cp = cp + shake(t, 0.01, 4.0, 13.0) * math.exp(-(t - T_EXPOSED) * 6.0)
    fs = 3.2 if lens > 80 else (5.6 if t < T_ROOM_ON else 4.0)
    if T_FZ0 < t < T_FZ0 + 1.8: fs = 2.8
    look(cp, ct, lens, fs)
    bpy.context.view_layer.update()
