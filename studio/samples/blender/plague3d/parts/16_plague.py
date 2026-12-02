# ================================================================ props for the plague doctor story: the beak mask, a plague doctor, a flea, germs, a jar, a snake, a bed
def plague_mask(name, parent, loc, s=1.0, rz=0.0, hat=True, ml=None):
    """the beak mask on a head about 0.25 wide at s = 1, beak toward -y; head centre at loc.
    returns dict root, jaw (the lower beak's hinge: rotation x > 0 opens it), tip (an empty at the beak's tip)"""
    ml = ml or M_LEATHB
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    prim('uv_sphere', name + '_hd', ml, rt, loc=(0, 0, 0), segments=32, ring_count=20, radius=1.0, scale=(0.12, 0.125, 0.14))
    lathe(name + '_cp', [(0.0, -0.17), (0.2, -0.24), (0.21, -0.25), (0.13, -0.08), (0.0, -0.06)], 32, ml, rt)          # the hood falling to the shoulders
    up = [(0, -0.08 - 0.26 * q_, 0.0 - 0.07 * q_ * q_) for q_ in [k / 12 for k in range(13)]]
    tube(name + '_bu', up, lambda q_: 0.058 * (1 - q_) + 0.007, ml, rt, seg=18)
    jw = empty(name + '_jw', rt, loc=(0, -0.085, -0.035))
    lo = [(0, -0.26 * q_, -0.012 - 0.05 * q_ * q_) for q_ in [k / 12 for k in range(13)]]
    tube(name + '_bl', lo, lambda q_: 0.034 * (1 - q_) + 0.005, ml, jw, seg=14)
    for sx in (-1, 1):
        prim('cylinder', f'{name}_ln{sx}', M_LENS, rt, loc=(0.048 * sx, -0.112, 0.04), rot=(R(90), 0, 0), vertices=24, radius=0.03, depth=0.02)
        ring(f'{name}_lr{sx}', rt, (0.048 * sx, -0.124, 0.04), 0.03, 0.006, M_BRASS)
        prim('uv_sphere', f'{name}_nh{sx}', M_HOLE, rt, loc=(0.016 * sx, -0.27, -0.03), segments=10, ring_count=6, radius=0.0065)
    for k in range(8):                                                                         # brass rivets round the beak's root
        a_ = 2 * math.pi * k / 8
        prim('uv_sphere', f'{name}_rv{k}', M_BRASS, rt, loc=(0.062 * math.cos(a_), -0.09, 0.062 * math.sin(a_) * 0.9), segments=8, ring_count=6, radius=0.006)
    if hat:
        prim('cylinder', name + '_hb', M_HATB, rt, loc=(0, 0, 0.115), vertices=40, radius=0.23, depth=0.014)
        prim('cylinder', name + '_hc', M_HATB, rt, loc=(0, 0, 0.18), vertices=32, radius=0.12, depth=0.12)
        prim('cylinder', name + '_hband', M_BRASS, rt, loc=(0, 0, 0.13), vertices=32, radius=0.122, depth=0.02)
    tip = empty(name + '_tip', rt, loc=(0, -0.34, -0.07))
    return dict(root=rt, jaw=jw, tip=tip)


def plague_doc(name, parent, loc, s=1.0, rz=0.0, coat=None, stick=True):
    """a plague doctor about 1.85 tall at s = 1: long waxed coat, gloves, boots, the beak mask and hat, a stick in the right hand.
    returns dict root, mask (dict), arm (the right shoulder pivot: rotation x swings the stick forward), stick"""
    coat = coat or M_WAXC
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    for sx in (-1, 1):
        prim('cylinder', f'{name}_bt{sx}', M_BOOT, rt, loc=(0.08 * sx, -0.02, 0.1), vertices=16, radius=0.055, depth=0.2)
        prim('uv_sphere', f'{name}_bf{sx}', M_BOOT, rt, loc=(0.08 * sx, -0.06, 0.03), segments=14, ring_count=8, radius=1.0, scale=(0.055, 0.1, 0.035))
    lathe(name + '_ct', [(0.0, 0.12), (0.3, 0.12), (0.27, 0.6), (0.21, 1.15), (0.2, 1.4), (0.12, 1.5), (0.0, 1.52)], 36, coat, rt).scale = (1, 0.8, 1)
    for k in range(5): prim('uv_sphere', f'{name}_bn{k}', M_BRASS, rt, loc=(0, -0.2 + 0.006 * k, 1.35 - 0.18 * k), segments=8, ring_count=6, radius=0.013)
    M_ = plague_mask(name + '_m', rt, (0, 0.0, 1.66), 1.0)
    AR = []
    for sx in (-1, 1):
        ar = empty(f'{name}_ar{sx}', rt, loc=(0.24 * sx, 0, 1.4)); AR.append(ar)
        tube(f'{name}_sl{sx}', [(0, 0, 0), (0.03 * sx, -0.06, -0.3), (0.02 * sx, -0.14, -0.55)], 0.06, coat, ar, seg=14)
        prim('uv_sphere', f'{name}_gl{sx}', M_GLOVE, ar, loc=(0.02 * sx, -0.16, -0.62), segments=16, ring_count=10, radius=1.0, scale=(0.045, 0.05, 0.06))
    st = None
    if stick:
        st = empty(name + '_st', AR[1], loc=(0.02, -0.16, -0.62))
        tube(name + '_stk', [(0, 0, -0.62), (0, 0, 0.32)], 0.012, M_WOODDK, st, seg=8)
        prim('uv_sphere', name + '_stt', M_BRASS, st, loc=(0, 0, 0.33), segments=10, ring_count=6, radius=0.02)
    return dict(root=rt, mask=M_, arm=AR[1], arml=AR[0], stick=st)


def flea(name, parent, loc, s=1.0, rz=0.0):
    """a flea about 1 long at s = 1 (head toward -y), feet on z = 0; returns the root"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz); m = M_FLEA
    prim('uv_sphere', name + '_bd', m, rt, loc=(0, 0.05, 0.42), segments=30, ring_count=18, radius=1.0, scale=(0.2, 0.42, 0.3))
    prim('uv_sphere', name + '_hd', m, rt, loc=(0, -0.38, 0.4), segments=20, ring_count=12, radius=1.0, scale=(0.12, 0.13, 0.13))
    for k in range(4): box(f'{name}_pl{k}', (0.38, 0.06, 0.04), (0, -0.2 + 0.16 * k, 0.7 - 0.02 * k), m, bv=0.015, rot=(R(-12), 0, 0), parent=rt)
    prim('cone', name + '_mp', m, rt, loc=(0, -0.48, 0.3), rot=(R(-30), 0, 0), vertices=10, radius1=0.02, radius2=0.003, depth=0.16)
    for sx in (-1, 1):
        prim('uv_sphere', f'{name}_ey{sx}', M_EYE, rt, loc=(0.07 * sx, -0.46, 0.44), segments=10, ring_count=6, radius=0.022)
        tube(f'{name}_an{sx}', [(0.06 * sx, -0.45, 0.5), (0.1 * sx, -0.52, 0.62), (0.13 * sx, -0.6, 0.66)], 0.008, m, rt, seg=6)
        for k, (y_, h_, reach) in enumerate(((-0.25, 0.3, 0.3), (0.02, 0.3, 0.32), (0.25, 0.32, 0.4))):
            kn = (0.2 * sx + reach * 0.6 * sx, y_ + (0.18 if k == 2 else 0.0), h_ + (0.25 if k == 2 else 0.1))
            tube(f'{name}_lg{sx}{k}', [(0.15 * sx, y_, 0.3), kn, (0.2 * sx + reach * sx, y_ + (0.3 if k == 2 else 0.05), 0.0)], 0.022 if k == 2 else 0.016, m, rt, seg=8)
    return rt


def germ(name, parent, loc, s=1.0):
    """a cartoon germ: a green ball with knobbed spikes, about 0.2 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('uv_sphere', name + '_b', M_GERM, rt, loc=(0, 0, 0), segments=24, ring_count=14, radius=0.08)
    for k in range(18):
        z_ = 1 - 2 * (k + 0.5) / 18; r_ = math.sqrt(1 - z_ * z_); a_ = 2.4 * k
        d_ = Vector((r_ * math.cos(a_), r_ * math.sin(a_), z_))
        tube(f'{name}_sp{k}', [tuple(d_ * 0.07), tuple(d_ * 0.11)], 0.008, M_GERM, rt, seg=6)
        prim('uv_sphere', f'{name}_kn{k}', M_GERM2, rt, loc=tuple(d_ * 0.115), segments=8, ring_count=6, radius=0.014)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_ey{sx}', M_EYE, rt, loc=(0.025 * sx, -0.072, 0.02), segments=10, ring_count=6, radius=0.014)
    return rt


def snake(name, parent, loc, s=1.0):
    """a coiled snake about 0.3 wide at s = 1, head up toward -y"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    pts = [(0.12 * (1 - 0.35 * j / 40) * math.cos(4.0 * math.pi * j / 40), 0.12 * (1 - 0.35 * j / 40) * math.sin(4.0 * math.pi * j / 40), 0.025 + 0.045 * j / 40) for j in range(41)]
    pts += [(0.0, -0.04, 0.12), (0.0, -0.08, 0.17)]
    tube(name + '_b', pts, lambda q_: 0.026 * (1 - 0.6 * q_ * q_) + 0.006, M_SNAKE, rt, seg=12)
    prim('uv_sphere', name + '_h', M_SNAKE, rt, loc=(0, -0.1, 0.18), segments=16, ring_count=10, radius=1.0, scale=(0.03, 0.045, 0.022))
    for sx in (-1, 1): prim('uv_sphere', f'{name}_e{sx}', M_EYE, rt, loc=(0.018 * sx, -0.12, 0.19), segments=8, ring_count=6, radius=0.007)
    tube(name + '_t', [(0, -0.145, 0.178), (0.0, -0.18, 0.175)], 0.003, M_RED, rt, seg=6)
    return rt


def apothecary_jar(name, parent, loc, s=1.0, label='THERIAC'):
    """a white and blue drug jar about 0.36 tall at s = 1 with a label; returns (root, lid)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_j', [(0.0, 0.0), (0.09, 0.0), (0.1, 0.02), (0.08, 0.05), (0.11, 0.15), (0.11, 0.24), (0.08, 0.3), (0.07, 0.32), (0.0, 0.32)], 36, M_CERAM, rt)
    for z_ in (0.06, 0.27): lathe(f'{name}_bd{z_}', [(0.0, z_ - 0.01), (0.112, z_ - 0.01), (0.112, z_ + 0.01), (0.0, z_ + 0.01)], 36, M_BLUEP, rt)
    box(name + '_lb', (0.14, 0.01, 0.07), (0, -0.108, 0.17), M_PAPER, bv=0.004, parent=rt)
    text3d(name + '_lt', label, 0.026, (0, -0.1145, 0.17), (R(90), 0, 0), M_INK, rt, extrude=0.0005)
    lid = empty(name + '_ld', rt, loc=(0, 0, 0.32))
    lathe(name + '_lid', [(0.0, 0.0), (0.075, 0.0), (0.075, 0.02), (0.03, 0.04), (0.02, 0.07), (0.0, 0.075)], 32, M_BLUEP, lid)
    return rt, lid


def bed(name, parent, loc, s=1.0):
    """a plain wooden bed about 1.9 long along x at s = 1 with a sick man under a blanket; returns (root, the man's head empty)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_fr', (1.9, 0.85, 0.3), (0, 0, 0.3), M_WOODDK, bv=0.02, parent=rt)
    box(name + '_hb', (0.06, 0.85, 0.75), (-0.95, 0, 0.45), M_WOODDK, bv=0.02, parent=rt)
    box(name + '_mt', (1.8, 0.78, 0.12), (0, 0, 0.5), M_SHEET, bv=0.04, parent=rt)
    prim('uv_sphere', name + '_pw', M_SHEET, rt, loc=(-0.72, 0, 0.6), segments=20, ring_count=12, radius=1.0, scale=(0.16, 0.3, 0.07))
    box(name + '_bk', (1.3, 0.8, 0.16), (0.22, 0, 0.6), M_BLANKET, bv=0.06, parent=rt)
    hd = empty(name + '_hd', rt, loc=(-0.66, 0, 0.7))
    prim('uv_sphere', name + '_hs', M_SKIN, hd, loc=(0, 0, 0), segments=24, ring_count=14, radius=1.0, scale=(0.1, 0.09, 0.1))
    prim('uv_sphere', name + '_hh', M_WIGB, hd, loc=(-0.03, 0, 0.02), segments=20, ring_count=12, radius=1.0, scale=(0.09, 0.092, 0.09))
    for sy in (-1, 1): box(f'{name}_ey{sy}', (0.01, 0.025, 0.006), (0.06, 0.03 * sy, 0.075), M_HOLE, parent=hd)
    return rt, hd


def stink(name, parent, loc, s=1.0, n=14):
    """a green cloud of bad air with wavy stink lines, about 0.6 wide at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    for k in range(n):
        a_ = 2.4 * k; r_ = 0.24 * math.sqrt((k + 0.5) / n)
        prim('uv_sphere', f'{name}_p{k}', M_STINK, rt, loc=(r_ * math.cos(a_), 0.05 * math.sin(3 * a_), 0.14 * math.sin(a_ * 1.3)), segments=16, ring_count=10, radius=0.05 + 0.05 * h1(k))
    for k in range(3):
        x_ = -0.12 + 0.12 * k
        tube(f'{name}_w{k}', [(x_ + 0.025 * math.sin(j * 1.6), -0.12, 0.12 + 0.03 * j) for j in range(8)], 0.008, M_STINKL, rt, seg=6)
    return rt
