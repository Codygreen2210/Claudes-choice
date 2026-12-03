# ================================================================ props for the Columbus story: a globe, a flat Earth, an armillary sphere, a ship, barrels, a pumpkin
def globe(name, parent, loc, s=1.0, m=None, stand=True):
    """an old globe about 0.5 wide at s = 1 on a wooden stand (floor at z = 0); returns dict root, spin (rotate z to turn it), ball centre z"""
    m = m or M_GLOBE
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); zc = 0.55 if stand else 0.0
    tilt = empty(name + '_tl', rt, loc=(0, 0, zc)); tilt.rotation_euler = (0, R(23), 0)
    sp = empty(name + '_sp', tilt)
    prim('uv_sphere', name + '_b', m, sp, loc=(0, 0, 0), segments=64, ring_count=32, radius=0.25)
    ring(name + '_mr', tilt, (0, 0, 0), 0.272, 0.012, M_BRASS, rot=(R(90), 0, R(90)))
    for sz in (-1, 1): prim('cylinder', f'{name}_ax{sz}', M_BRASS, tilt, loc=(0, 0, 0.27 * sz), vertices=12, radius=0.008, depth=0.05)
    if stand:
        ring(name + '_hz', rt, (0, 0, zc), 0.3, 0.018, M_WOOD, rot=(0, 0, 0))
        for k in range(3):
            a_ = 2 * math.pi * k / 3 + 0.5
            tube(f'{name}_lg{k}', [(0.3 * math.cos(a_), 0.3 * math.sin(a_), zc), (0.26 * math.cos(a_), 0.26 * math.sin(a_), zc * 0.5), (0.3 * math.cos(a_), 0.3 * math.sin(a_), 0.0)], 0.018, M_WOOD, rt, seg=10)
        tube(name + '_pst', [(0, 0, 0.04), (0, 0, zc - 0.27)], 0.025, M_WOOD, rt, seg=12)
        prim('cylinder', name + '_bs', M_WOOD, rt, loc=(0, 0, 0.02), vertices=32, radius=0.2, depth=0.04)
    return dict(root=rt, spin=sp, zc=zc)


def flat_earth(name, parent, loc, s=1.0):
    """the myth: a flat disk of sea and land with water pouring off the edge, a tiny ship near the rim and a sea monster; about 0.9 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_d', M_SEA, rt, loc=(0, 0, 0), vertices=64, radius=0.45, depth=0.03)
    for k, (x_, y_, r_) in enumerate(((-0.12, 0.05, 0.16), (0.15, -0.08, 0.1), (0.05, 0.2, 0.08))):
        prim('uv_sphere', f'{name}_il{k}', M_LAND, rt, loc=(x_, y_, 0.03), segments=20, ring_count=10, radius=1.0, scale=(r_, r_ * 0.8, 0.025))
    for k in range(28):                                                         # streams of sea pouring off the edge
        a_ = 2 * math.pi * k / 28; c_, s_ = math.cos(a_), math.sin(a_); ln = 0.2 + 0.12 * h1(k)
        tube(f'{name}_wf{k}', [(0.45 * c_, 0.45 * s_, 0.012), (0.48 * c_, 0.48 * s_, -0.03), (0.5 * c_, 0.5 * s_, -ln)], lambda q_: 0.014 * (1 - 0.6 * q_), M_FALL, rt, seg=6)
    sh = empty(name + '_sh', rt, loc=(0.3, -0.28, 0.035)); sh.rotation_euler = (0, 0, R(-40)); sh.scale = (0.12, 0.12, 0.12)
    box(name + '_sh_h', (0.5, 0.18, 0.12), (0, 0, 0.06), M_WOODDK, bv=0.05, parent=sh)
    tube(name + '_sh_m', [(0, 0, 0.1), (0, 0, 0.5)], 0.015, M_WOODDK, sh, seg=6); box(name + '_sh_s', (0.02, 0.28, 0.22), (0, 0, 0.33), M_SAIL, parent=sh)
    mo = empty(name + '_mo', rt, loc=(-0.38, -0.22, 0.03)); mo.rotation_euler = (0, 0, R(30))
    tube(name + '_mob', [(-0.08, 0, -0.02), (-0.05, 0, 0.06), (0.0, 0, 0.09), (0.04, 0, 0.05), (0.07, 0, -0.02)], lambda q_: 0.022 * (1 - 0.4 * q_), M_GERM, mo, seg=10)
    prim('uv_sphere', name + '_moh', M_GERM, mo, loc=(-0.09, 0, 0.0), segments=14, ring_count=8, radius=1.0, scale=(0.035, 0.028, 0.028))
    for sy in (-1, 1): prim('uv_sphere', f'{name}_moe{sy}', M_EYE, mo, loc=(-0.11, 0.015 * sy, 0.015), segments=8, ring_count=6, radius=0.006)
    return rt


def armillary(name, parent, loc, s=1.0):
    """a brass armillary sphere (nested rings round a little ball) on a stand, about 0.5 tall at s = 1; returns (root, the spinning cage)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_b', M_WOODDK, rt, loc=(0, 0, 0.02), vertices=32, radius=0.12, depth=0.04)
    tube(name + '_p', [(0, 0, 0.04), (0, 0, 0.18)], 0.015, M_BRASS, rt, seg=10)
    cg = empty(name + '_cg', rt, loc=(0, 0, 0.32))
    for k, rot in enumerate(((R(90), 0, 0), (R(90), 0, R(90)), (0, 0, 0), (R(23), 0, 0), (R(90), 0, R(45)))):
        ring(f'{name}_r{k}', cg, (0, 0, 0), 0.14 - 0.006 * k, 0.006, M_BRASS, rot=rot)
    prim('uv_sphere', name + '_e', M_GLOBE, cg, loc=(0, 0, 0), segments=24, ring_count=14, radius=0.04)
    return rt, cg


def ship(name, parent, loc, s=1.0, rz=0.0):
    """a little three-masted ship about 1 long at s = 1 along x (bow toward +x), waterline at z = 0"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    hl = box(name + '_h', (0.8, 0.26, 0.22), (0, 0, 0.04), M_WOODDK, bv=0.08, parent=rt)
    box(name + '_dk', (0.74, 0.22, 0.02), (0, 0, 0.15), M_WOOD, parent=rt)
    box(name + '_cs', (0.2, 0.24, 0.12), (-0.3, 0, 0.21), M_WOODDK, bv=0.02, parent=rt)
    box(name + '_fc', (0.14, 0.22, 0.08), (0.3, 0, 0.19), M_WOODDK, bv=0.02, parent=rt)
    tube(name + '_bs', [(0.38, 0, 0.16), (0.55, 0, 0.26)], 0.01, M_WOODDK, rt, seg=6)
    for k, (x_, h_) in enumerate(((0.22, 0.55), (-0.02, 0.7), (-0.3, 0.45))):
        tube(f'{name}_m{k}', [(x_, 0, 0.15), (x_, 0, 0.15 + h_)], 0.012, M_WOODDK, rt, seg=8)
        for j, (z_, w_) in enumerate(((0.15 + h_ * 0.45, 0.32), (0.15 + h_ * 0.8, 0.22))):
            if k == 2 and j == 1: continue
            sl = prim('uv_sphere', f'{name}_s{k}{j}', M_SAIL, rt, loc=(x_ + 0.02, 0, z_), segments=16, ring_count=10, radius=1.0, scale=(0.02, w_ / 2, h_ * 0.17))
            box(f'{name}_y{k}{j}', (0.012, w_ + 0.04, 0.012), (x_ + 0.005, 0, z_ + h_ * 0.17), M_WOODDK, parent=rt)
            if j == 0 and k < 2: box(f'{name}_cr{k}', (0.004, 0.06, 0.06), (x_ + 0.042, 0, z_), M_RED, parent=rt)
    box(name + '_fl', (0.002, 0.07, 0.045), (-0.02, 0.035, 0.87), M_RED, parent=rt)
    return rt


def barrel(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_b', [(0.0, 0.0), (0.09, 0.0), (0.11, 0.07), (0.11, 0.09), (0.09, 0.16), (0.0, 0.16)], 24, M_WOOD, rt)
    for z_ in (0.03, 0.13): lathe(f'{name}_h{z_}', [(0.0, z_ - 0.006), (0.104, z_ - 0.006), (0.104, z_ + 0.006), (0.0, z_ + 0.006)], 24, M_IRON, rt)
    return rt


def jack(name, parent, loc, s=1.0):
    """a glowing jack-o-lantern about 0.2 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    for k in range(8):
        a_ = 2 * math.pi * k / 8
        prim('uv_sphere', f'{name}_rb{k}', M_PUMP, rt, loc=(0.045 * math.cos(a_), 0.045 * math.sin(a_), 0), segments=16, ring_count=10, radius=1.0, scale=(0.065, 0.065, 0.07)).rotation_euler = (0, 0, a_)
    tube(name + '_st', [(0, 0, 0.06), (0.01, 0, 0.1)], 0.012, M_STEM, rt, seg=6)
    for sx in (-1, 1): prim('cone', f'{name}_ey{sx}', M_FIRE, rt, loc=(0.035 * sx, -0.105, 0.025), rot=(R(90), 0, 0), vertices=3, radius1=0.022, radius2=0.0, depth=0.02)
    box(name + '_mo', (0.08, 0.02, 0.02), (0, -0.105, -0.03), M_FIRE, parent=rt)
    return rt
