# ================================================================ the actors outdoors: the lone lemming at the edge (frame one and the last frame), the old film camera
# behind it, a stream of lemmings pouring off the cliff (the myth), lemmings popping out of burrows and spreading out (the truth), one swimming the river
if not LEMPOSE: lemming_collections()
HERO_P = Vector((edge(0.0) - 0.12, 0.0, 0.0)); HERO_P.z = hgt(HERO_P.x, HERO_P.y)
HERO = lem_inst('hero', None, 'sit'); HERO.location = HERO_P; HERO.rotation_euler = (0, 0, R(-24))       # looking out to sea, a little toward the camera
NATURE.append(HERO)
_tp = Vector((-3.3, 1.8)); FCAM = film_camera('fcam', None, (_tp.x, _tp.y, hgt(_tp.x, _tp.y) - 0.02), rz=R(-22), leg=0.62, tilt=-8.0)
NATURE += [FCAM['root']] + list(FCAM['root'].children_recursive)

# ---- the stream: lemmings run along the worn trail and leap off the edge. Scene time st (seconds); lemming k starts running at ST_K[k]
N_STREAM = 92; rs_ = random.Random(21)
ST_K = [-0.6 + 0.088 * k + rs_.uniform(-0.03, 0.03) for k in range(N_STREAM)]
LANE = [rs_.uniform(-0.2, 0.2) for _ in range(N_STREAM)]; SPD = [rs_.uniform(2.3, 2.9) for _ in range(N_STREAM)]
X0K = [-5.6 - rs_.uniform(0, 0.6) for _ in range(N_STREAM)]; VXK = [rs_.uniform(1.2, 2.0) for _ in range(N_STREAM)]; VZK = [rs_.uniform(0.3, 0.9) for _ in range(N_STREAM)]
SPINK = [Vector((rs_.uniform(-8, 8), rs_.uniform(4, 12), rs_.uniform(-4, 4))) for _ in range(N_STREAM)]
def trail_y(x): return 0.62 + 0.3 * math.sin(x * 0.5)
STREAM = []
for k in range(N_STREAM):
    e_ = lem_inst(f'sl{k}', None, 'run0', rs_.uniform(0.9, 1.1)); STREAM.append(e_); NATURE.append(e_)
SPL = [(prim('cylinder', f'spl{k}', M_FOAM, None, loc=(0, 0, -60), vertices=24, radius=1.0, depth=0.02)) for k in range(N_STREAM)]
NATURE += SPL
G_ = 9.8


def stream_state(k, st):
    """where lemming k is at scene time st: ('wait'|'run'|'fall'|'gone', location, heading, extra)"""
    t0 = ST_K[k]
    if st < t0: return 'wait', None, 0.0, 0.0
    x = X0K[k] + SPD[k] * (st - t0); y = trail_y(x) + LANE[k] * (0.4 + 0.6 * smooth(-5.0, -1.0, x))
    xe = edge(y) - 0.02
    if x < xe:
        z = hgt(x, y) + 0.012 * abs(math.sin((st - t0) * 22 + k))
        hd = math.atan2(trail_y(x + 0.1) - trail_y(x), 0.1); return 'run', Vector((x, y, z)), hd, 0.0
    tl = (xe - X0K[k]) / SPD[k] + t0; dt = st - tl; ze = hgt(xe, y)
    p = Vector((xe + VXK[k] * dt, y + 0.15 * dt, ze + VZK[k] * dt - 0.5 * G_ * dt * dt))
    if p.z > 0.05: return 'fall', p, 0.0, dt
    return 'gone', Vector((p.x, p.y, 0.0)), 0.0, dt - (VZK[k] + math.sqrt(VZK[k] ** 2 + 2 * G_ * ze)) / G_


def stream_frame(st, freeze=False):
    for k, e_ in enumerate(STREAM):
        ph, p, hd, ex = stream_state(k, st)
        sp_ = SPL[k]
        if ph == 'wait': e_.location = (0, 0, -60); sp_.location = (0, 0, -60); continue
        if ph == 'run':
            e_.location = p; e_.rotation_euler = (0, 0, hd); e_.instance_collection = LEMPOSE['run%d' % (int(st * 14 + k) % 4)]; sp_.location = (0, 0, -60)
        elif ph == 'fall':
            e_.location = p; e_.rotation_euler = tuple(SPINK[k] * ex * 0.5); e_.instance_collection = LEMPOSE['run%d' % (int(st * 20 + k) % 4)]; sp_.location = (0, 0, -60)
        else:                                                       # in the water: a white splash ring spreads and fades; the lemming is gone under
            e_.location = (0, 0, -60)
            if ex < 0.9: sp_.location = p + Vector((0, 0, 0.3)); r_ = 0.15 + 1.2 * ex; sp_.scale = (r_, r_, max(1e-4, 1 - ex / 0.9))
            else: sp_.location = (0, 0, -60)


# ---- the meadow: burrow holes; lemmings pop out of them and spread out looking for food
M_HOLE2 = mat('burrow', (0.008, 0.006, 0.005), 0.95)
BURROWS = []; rm_ = random.Random(31)
for j in range(16):
    a_ = rm_.uniform(0, 2 * math.pi); r_ = rm_.uniform(0.2, 1.9); p = MEADOW + Vector((r_ * math.cos(a_), r_ * math.sin(a_)))
    z_ = hgt(p.x, p.y); o = prim('cylinder', f'burrow{j}', M_HOLE2, None, loc=(p.x, p.y, z_ + 0.004), vertices=20, radius=1.0, depth=0.01); o.scale = (0.045, 0.04, 1.0)
    lathe(f'burrowr{j}', [(0.045, -0.005), (0.075, 0.012), (0.1, -0.005)], 20, M_SOIL, None, loc=(p.x, p.y, z_)); BURROWS.append(p); NATURE += [o, bpy.data.objects[f'burrowr{j}']]
N_MEAD = 34; MEAD = []
for k in range(N_MEAD):
    b_ = BURROWS[k % len(BURROWS)]; a_ = rm_.uniform(0, 2 * math.pi)
    e_ = lem_inst(f'ml{k}', None, 'run0', rm_.uniform(0.9, 1.1)); NATURE.append(e_)
    MEAD.append(dict(o=e_, b=b_, a=a_, d=rm_.uniform(0.6, 2.2), t=k * 0.05 + rm_.uniform(0, 0.15), sp=rm_.uniform(0.7, 1.2), w=rm_.uniform(-0.6, 0.6)))


def meadow_frame(t, t_out):
    for k, m_ in enumerate(MEAD):
        e_ = m_['o']; u = t - t_out - m_['t']
        if u < 0: e_.location = (0, 0, -60); continue
        up_ = smooth(0.0, 0.3, u)                                                      # rises out of its hole
        run_ = max(0.0, u - 0.35) * m_['sp']; dist = min(m_['d'], run_); moving = run_ < m_['d']
        a_ = m_['a'] + m_['w'] * math.sin(dist * 1.3)
        p = m_['b'] + Vector((dist * math.cos(m_['a']), dist * math.sin(m_['a']))) + Vector((0.15 * math.sin(dist * 2 + k), 0))
        e_.location = (p.x, p.y, hgt(p.x, p.y) - 0.09 * (1 - up_) + (0.01 * abs(math.sin(u * 20 + k)) if moving else 0.0))
        e_.rotation_euler = (0, 0, a_); e_.instance_collection = LEMPOSE['run%d' % (int(u * 13 + k) % 4)] if moving else LEMPOSE['sit']


# ---- the swimmer: across the river in front of the river shot, head up, a V of ripples behind; climbs out on the far bank
SW_Y = -4.6
SWIM = lem_inst('swimmer', None, 'swim'); NATURE.append(SWIM)
M_RIPW = mat('ripw', (0.85, 0.9, 0.92), 0.15, alpha=0.6); M_RIPW.blend_method = 'BLEND'
RIPS = [lathe(f'rip{j}', [(0.9, 0.0), (1.0, 0.002), (1.1, 0.0)], 32, M_RIPW, None) for j in range(6)]; NATURE += RIPS
def swim_frame(t, t0, t1):
    xa = river_x(SW_Y) + RIVER_W / 2 + 0.15; xb = river_x(SW_Y) - RIVER_W / 2 - 0.1; wz = water_z(SW_Y)
    if t < t0 - 0.6:
        SWIM.location = (xa + 0.5, SW_Y, hgt(xa + 0.5, SW_Y)); SWIM.rotation_euler = (0, 0, math.pi); SWIM.instance_collection = LEMPOSE['sit']
        for o in RIPS: o.location = (0, 0, -60)
        return
    if t < t0:                                                                       # runs down the bank and slips in
        u = smooth(t0 - 0.6, t0, t); x = lerp(xa + 0.5, xa, u); SWIM.location = (x, SW_Y, lerp(hgt(xa + 0.5, SW_Y), wz - 0.03, u))
        SWIM.rotation_euler = (0, R(12) * u, math.pi); SWIM.instance_collection = LEMPOSE['run%d' % (int(t * 13) % 4)]
    elif t < t1:
        u = (t - t0) / (t1 - t0); x = lerp(xa, xb, u)
        SWIM.location = (x, SW_Y + 0.05 * math.sin(u * 6), wz - 0.032 + 0.004 * math.sin(t * 9)); SWIM.rotation_euler = (R(4) * math.sin(t * 9), R(-6), math.pi + 0.15 * math.sin(u * 6))
        SWIM.instance_collection = LEMPOSE['swim']
    else:                                                                            # out on the far bank: a shake and off
        u = t - t1; x = xb - 0.2 * smooth(0, 0.4, u) - 0.6 * max(0, u - 1.0); SWIM.location = (x, SW_Y, hgt(x, SW_Y) + 0.004)
        SWIM.rotation_euler = (R(25) * math.sin(u * 40) * math.exp(-u * 4) if u < 0.9 else 0.0, 0, math.pi)
        SWIM.instance_collection = LEMPOSE['sit'] if u < 1.0 else LEMPOSE['run%d' % (int(t * 13) % 4)]
    for j, o in enumerate(RIPS):                                                     # ripples left behind it, spreading
        tj = t0 + 0.35 * j + 0.35 * int(max(0.0, t - t0) / (0.35 * len(RIPS))) * len(RIPS); age = t - tj
        if age < 0 or age > 2.0 or tj > t1: o.location = (0, 0, -60); continue
        u = (tj - t0) / (t1 - t0); o.location = (lerp(xa, xb, u), SW_Y, wz + 0.003); r_ = 0.03 + 0.09 * age; o.scale = (r_, r_, 1.0)
        M_RIPW.diffuse_color = (1, 1, 1, 1)
