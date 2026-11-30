# ================================================================ props: the mortsafe cage, coffins, graves, figures, a skeleton, small helpers
def slab_xz(name, pts, y0, th, m, parent, smooth_=False):
    """a flat outline in the local x-z plane (pts in order, counter-clockwise seen from -y), th thick toward +y from y0"""
    n = len(pts); vs = [(x_, y0, z_) for x_, z_ in pts] + [(x_, y0 + th, z_) for x_, z_ in pts]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=smooth_)


def slab_xy(name, pts, z0, th, m, parent):
    """a flat outline in the local x-y plane (counter-clockwise seen from above), th thick upward from z0"""
    n = len(pts); vs = [(x_, y_, z0) for x_, y_ in pts] + [(x_, y_, z0 + th) for x_, y_ in pts]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=False)


def notch_pts(w, h, r, top=True, seg=18):
    """a board outline w x h (x-z, bottom edge on z=0) with a half-round notch of radius r cut into the middle of its top (or bottom) edge"""
    if top:
        arc = [(r * math.cos(-math.pi * k / seg), h + r * math.sin(-math.pi * k / seg)) for k in range(seg + 1)]
        return [(-w / 2, 0), (w / 2, 0), (w / 2, h)] + arc + [(-w / 2, h)]
    arc = [(-r * math.cos(math.pi * k / seg), r * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
    return [(-w / 2, 0)] + arc + [(w / 2, 0), (w / 2, h), (-w / 2, h)]


def beam_between(name, p0, p1, w, d, m, parent, bv=0.0):
    """a square timber from p0 to p1 (w x d section)"""
    p0, p1 = Vector(p0), Vector(p1); c = (p0 + p1) / 2; L_ = (p1 - p0).length
    o = box(name, (w, d, L_), tuple(c), m, bv=bv, parent=parent)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (p1 - p0).to_track_quat('Z', 'Y'); return o


def figure(name, kind, m, loc, s=1.0, parent=None, rz=0.0):
    """a painted museum figurine about 0.14 tall, base on z = 0, facing -y; m is the dress or coat.
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), doctor (black coat, white wig, no hat),
    robber (dark coat, flat cap), vampire (black suit, pale, slicked hair, a red-lined cape with a high collar)"""
    rt = empty(name, parent or HALL, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    def sph(n_, loc_, r_, mm, sc=(1, 1, 1)): return prim('uv_sphere', name + n_, mm, rt, loc=loc_, segments=18, ring_count=10, radius=r_, scale=sc)
    if kind == 'lady':
        lathe(name + '_sk', [(0.0, 0.0), (0.036, 0.0), (0.036, 0.006), (0.03, 0.03), (0.019, 0.06), (0.0, 0.062)], 28, m, rt)
        lathe(name + '_bd', [(0.0, 0.055), (0.018, 0.058), (0.015, 0.075), (0.017, 0.086), (0.011, 0.093), (0.0, 0.094)], 20, m, rt)
        box(name + '_ap', (0.026, 0.006, 0.05), (0, -0.026, 0.032), M_CAP, rot=(R(-14), 0, 0), parent=rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.018 * sx, 0.0, 0.088), (0.024 * sx, -0.004, 0.066), (0.02 * sx, -0.012, 0.05)], 0.0055, m, rt, seg=8)
        sph('_h', (0, 0, 0.11), 0.0175, M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.112), 0.0026, M_HAT)
        sph('_cp', (0, 0.004, 0.115), 1.0, M_CAP, (0.0195, 0.0195, 0.0175))
        lathe(name + '_fr', [(0.017, -0.002), (0.021, -0.002), (0.021, 0.002), (0.017, 0.002)], 20, M_CAP, rt, loc=(0, 0.003, 0.112)).rotation_euler = (R(-35), 0, 0)
    else:
        coat = m
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_STOCK if kind == 'doctor' else M_TROUS, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_PALE if kind == 'vampire' else M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        if kind == 'doctor':
            sph('_wg', (0, 0.004, 0.113), 1.0, M_WIG, (0.0192, 0.019, 0.016))
            for sx in (-1, 1): sph(f'_wc{sx}', (0.0165 * sx, 0.004, 0.1), 1.0, M_WIG, (0.006, 0.009, 0.006))
            box(name + '_cr', (0.012, 0.004, 0.012), (0, -0.019, 0.087), M_WHITE, parent=rt)
        elif kind == 'robber':
            sph('_cp', (0, -0.003, 0.121), 1.0, M_CAPR, (0.021, 0.024, 0.008))
        elif kind == 'vampire':
            sph('_hr', (0, 0.003, 0.114), 1.0, M_HAT, (0.0185, 0.0185, 0.014))
            def cape(n_, r0, r1, z0, z1, mm, a0=0.55):
                vs, fs, NA = [], [], 16
                for j, (r_, z_) in enumerate(((r0, z0), (r1, z1))):
                    for k in range(NA + 1):
                        a_ = a0 + (2 * math.pi - 2 * a0) * k / NA; vs.append((r_ * math.sin(a_), -r_ * math.cos(a_), z_))
                for k in range(NA): fs.append((k, k + 1, NA + 2 + k, NA + 1 + k))
                return mesh(name + n_, vs, fs, mm, rt, smooth_=True)
            cape('_cpo', 0.03, 0.05, 0.096, 0.004, M_HAT); cape('_cpi', 0.028, 0.047, 0.094, 0.006, M_RED)
            cape('_col', 0.022, 0.03, 0.098, 0.132, M_HAT, 0.9)
        else:
            hz = 0.12; hh = 0.042 if kind == 'official' else 0.024
            prim('cylinder', name + '_br', M_HAT, rt, loc=(0, 0, hz), vertices=24, radius=0.027, depth=0.004)
            prim('cylinder', name + '_cr', M_HAT, rt, loc=(0, 0, hz + hh / 2), vertices=24, radius=0.0155, depth=hh)
        if kind == 'official':
            lathe(name + '_ch', [(0.016, -0.0015), (0.019, -0.0015), (0.019, 0.0015), (0.016, 0.0015)], 20, M_GOLD, rt, loc=(0, -0.004, 0.084)).rotation_euler = (R(-28), 0, 0)
    return rt



def mortsafe(name, parent, loc, s=1.0, rz=0.0, L_=2.1, W_=0.95, H_=1.05):
    """a Scottish mortsafe: an iron cage of spear-topped bars over a grave, long axis along y, base on z = 0.
    returns dict: root, lock (the padlock), shackle (raise its z 0.03 to open it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    m = M_IRONB; hx, hy = W_ / 2, L_ / 2
    for zz in (0.03, H_ * 0.52, H_):
        for sy in (-1, 1): box(f'{name}_rx{zz}{sy}', (W_ + 0.05, 0.045, 0.04), (0, hy * sy, zz), m, bv=0.004, parent=rt)
        for sx in (-1, 1): box(f'{name}_ry{zz}{sx}', (0.045, L_ + 0.05, 0.04), (hx * sx, 0, zz), m, bv=0.004, parent=rt)
    def bar(n_, x_, y_):
        tube(n_, [(x_, y_, 0.0), (x_, y_, H_ + 0.1)], 0.012, m, rt, seg=8)
        prim('cone', n_ + 'c', m, rt, loc=(x_, y_, H_ + 0.13), vertices=8, radius1=0.026, radius2=0.0, depth=0.07)
    nx = max(2, int(round(W_ / 0.12))); ny = max(3, int(round(L_ / 0.13)))
    for k in range(nx + 1):
        x_ = -hx + W_ * k / nx
        for sy in (-1, 1): bar(f'{name}_bx{k}{sy}', x_, hy * sy)
    for k in range(1, ny):
        y_ = -hy + L_ * k / ny
        for sx in (-1, 1): bar(f'{name}_by{k}{sx}', hx * sx, y_)
    for k in range(1, 6):                                   # the lid grid
        tube(f'{name}_gy{k}', [(-hx + W_ * k / 6, -hy, H_), (-hx + W_ * k / 6, hy, H_)], 0.01, m, rt, seg=6)
    for k in range(1, 9):
        tube(f'{name}_gx{k}', [(-hx, -hy + L_ * k / 9, H_), (hx, -hy + L_ * k / 9, H_)], 0.01, m, rt, seg=6)
    lk = empty(name + '_lk', rt, loc=(0, -hy - 0.05, H_ * 0.52 - 0.1))
    box(name + '_lkb', (0.1, 0.045, 0.09), (0, 0, 0), M_BRASS, bv=0.012, parent=lk)
    prim('cylinder', name + '_lkh', M_BLACK, lk, loc=(0, -0.024, -0.01), rot=(R(90), 0, 0), vertices=10, radius=0.008, depth=0.006)
    sh = empty(name + '_sh', lk, loc=(0, 0, 0.045))
    tube(name + '_shu', [(-0.03, 0, -0.03)] + [(-0.03 * math.cos(math.pi * k / 8), 0, 0.035 + 0.03 * math.sin(math.pi * k / 8)) for k in range(9)] + [(0.03, 0, -0.03)], 0.007, M_STEEL, sh, seg=8)
    return dict(root=rt, lock=lk, shackle=sh)


def coffin(name, parent, loc, s=1.0, rz=0.0, m=None):
    """a coffin about 1.9 long at s = 1, along x (head at +x), base on z = 0"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    out = [(-0.95, -0.17), (0.5, -0.28), (0.95, -0.2), (0.95, 0.2), (0.5, 0.28), (-0.95, 0.17)]
    slab_xy(name + '_bx', out, 0.0, 0.34, m or M_WOODDK, rt)
    slab_xy(name + '_ld', [(x_ * 1.025, y_ * 1.07) for x_, y_ in out], 0.34, 0.05, m or M_WOODDK, rt)
    for sx in (-0.5, 0.0, 0.5):
        for sy in (-1, 1): box(f'{name}_hd{sx}{sy}', (0.12, 0.02, 0.03), (sx, (0.26 if sx == 0.5 else 0.215 if sx == 0 else 0.19) * sy, 0.17), M_BRASS, parent=rt)
    return rt


def headstone(name, parent, loc, s, lines_, m=None, rz=0.0):
    """a round-topped headstone about 0.9 tall at s = 1, face toward -y; lines_ is the carved text"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_b', (0.56, 0.12, 0.62), (0, 0, 0.31), m or M_GRAVE, bv=0.012, parent=rt)
    slab_xz(name + '_t', [(0.28 * math.cos(math.pi * k / 24), 0.28 * math.sin(math.pi * k / 24)) for k in range(25)], -0.06, 0.12, m or M_GRAVE, rt).location = (0, 0, 0.6)
    if lines_: text3d(name + '_x', lines_, 0.075, (0, -0.062, 0.55), (R(90), 0, 0), M_INK, rt, extrude=0.002)
    return rt


def mound(name, parent, loc, s=1.0, L_=1.9, W_=0.7, H_=0.14, rz=0.0):
    """a grave's turf frame with a soil mound inside, long axis along y"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_t', (W_ + 0.5, L_ + 0.5, 0.05), (0, 0, 0.025), M_GRASS, bv=0.01, parent=rt)
    prim('uv_sphere', name + '_m', M_SOIL, rt, loc=(0, 0, 0.04), segments=32, ring_count=16, radius=1.0, scale=(W_ / 2, L_ / 2, H_))
    return rt


def shovel(name, parent, loc, s=1.0, rot=(0, 0, 0)):
    """a spade about 1 long at s = 1 along +z from the blade tip at the origin"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = rot
    box(name + '_bl', (0.2, 0.012, 0.26), (0, 0, 0.13), M_STEEL, bv=0.004, parent=rt)
    tube(name + '_h', [(0, 0, 0.24), (0, 0, 0.92)], 0.017, M_WOOD, rt, seg=10)
    box(name + '_g', (0.13, 0.03, 0.03), (0, 0, 0.94), M_WOOD, bv=0.006, parent=rt)
    return rt


def lantern(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_b', (0.12, 0.12, 0.02), (0, 0, 0.01), M_BLACK, parent=rt)
    prim('cylinder', name + '_g', M_LAMP, rt, loc=(0, 0, 0.09), vertices=16, radius=0.045, depth=0.14)
    for sx in (-1, 1):
        for sy in (-1, 1): tube(f'{name}_p{sx}{sy}', [(0.055 * sx, 0.055 * sy, 0.0), (0.055 * sx, 0.055 * sy, 0.17)], 0.005, M_BLACK, rt, seg=6)
    prim('cone', name + '_c', M_BLACK, rt, loc=(0, 0, 0.2), vertices=16, radius1=0.08, radius2=0.02, depth=0.06)
    tube(name + '_r', [(-0.03, 0, 0.23), (0, 0, 0.27), (0.03, 0, 0.23)], 0.004, M_BLACK, rt, seg=6)
    return rt


def handcart(name, parent, loc, s=1.0):
    """a two-wheeled handcart with a tied sack, about 0.9 long at s = 1, along x; returns (root, wheels)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_bd', (0.6, 0.4, 0.04), (0, 0, 0.3), M_WOOD, bv=0.006, parent=rt)
    for sy in (-1, 1): box(f'{name}_sd{sy}', (0.6, 0.02, 0.1), (0, 0.2 * sy, 0.37), M_WOOD, parent=rt)
    for sy in (-1, 1): tube(f'{name}_hn{sy}', [(-0.3, 0.17 * sy, 0.32), (-0.62, 0.17 * sy, 0.4)], 0.012, M_WOOD, rt, seg=8)
    W = []
    for sy in (-1, 1):
        w = empty(f'{name}_w{sy}', rt, loc=(0.1, 0.24 * sy, 0.2)); w.rotation_euler = (R(90), 0, 0)
        lathe(f'{name}_wr{sy}', [(0.17, -0.015), (0.2, -0.015), (0.2, 0.015), (0.17, 0.015)], 28, M_WOODDK, w)
        for k in range(6): tube(f'{name}_wsp{sy}{k}', [(0, 0, 0), (0.18 * math.cos(k * math.pi / 3), 0.18 * math.sin(k * math.pi / 3), 0)], 0.008, M_WOODDK, w, seg=6)
        W.append(w)
    prim('uv_sphere', name + '_sk', M_SACK, rt, loc=(0.02, 0, 0.46), segments=20, ring_count=12, radius=1.0, scale=(0.26, 0.15, 0.13))
    tube(name + '_tie', [(0.27, 0, 0.46), (0.33, 0, 0.5)], 0.02, M_SACK, rt, seg=8)
    return rt, W


def skeleton(name, parent, loc, s=1.0):
    """a museum skeleton standing on z = 0, about 1.7 tall at s = 1, facing -y"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); m = M_BONE
    def bone(n_, p0, p1, r_):
        tube(name + n_, [p0, p1], r_, m, rt, seg=10)
        for p_ in (p0, p1): prim('uv_sphere', name + n_ + str(p_), m, rt, loc=p_, segments=12, ring_count=8, radius=r_ * 1.55)
    prim('uv_sphere', name + '_sk', m, rt, loc=(0, 0.01, 1.6), segments=24, ring_count=16, radius=1.0, scale=(0.078, 0.095, 0.092))
    prim('uv_sphere', name + '_fc', m, rt, loc=(0, -0.03, 1.53), segments=20, ring_count=12, radius=1.0, scale=(0.062, 0.06, 0.06))
    box(name + '_jw', (0.075, 0.06, 0.035), (0, -0.04, 1.465), m, bv=0.015, parent=rt)
    for k in range(6): box(f'{name}_tt{k}', (0.009, 0.006, 0.014), (-0.025 + 0.01 * k, -0.071, 1.487), m, bv=0.002, parent=rt)
    box(name + '_tg', (0.06, 0.004, 0.003), (0, -0.069, 1.494), M_HOLE, parent=rt)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_ey{sx}', M_HOLE, rt, loc=(0.027 * sx, -0.074, 1.565), segments=12, ring_count=8, radius=0.019, scale=(1, 0.45, 0.9))
    prim('cone', name + '_ns', M_HOLE, rt, loc=(0, -0.086, 1.525), rot=(R(90), 0, 0), vertices=3, radius1=0.012, radius2=0.0, depth=0.006).rotation_euler = (R(90), 0, R(180))
    for k in range(18): prim('uv_sphere', f'{name}_vt{k}', m, rt, loc=(0, 0.02 + 0.01 * math.sin(k * 0.35), 0.98 + 0.026 * k), segments=10, ring_count=6, radius=0.017, scale=(1, 1, 0.7))
    for k in range(7):
        z_ = 1.36 - 0.045 * k; rw = 0.1 + 0.025 * math.sin(math.pi * (k + 1) / 8); rd = 0.07 + 0.015 * math.sin(math.pi * (k + 1) / 8)
        pts = [(rw * math.sin(a_), 0.03 - rd * math.cos(a_) + rd, z_ - 0.03 * abs(math.sin(a_))) for a_ in [math.pi * (j / 10 - 0.5) * 1.75 for j in range(11)]]
        pts = [(x_, y_ - 2 * rd + 0.03, z_) for x_, y_, z_ in pts]
        tube(f'{name}_rb{k}', pts, 0.008, m, rt, seg=6)
    box(name + '_st', (0.03, 0.02, 0.2), (0, -0.1, 1.27), m, bv=0.008, parent=rt)
    lathe(name + '_pv', [(0.03, 0.86), (0.13, 0.88), (0.14, 0.95), (0.11, 1.0), (0.04, 0.97)], 24, m, rt).scale = (1, 0.7, 1)
    for sx in (-1, 1):
        bone(f'_cl{sx}', (0.03 * sx, -0.05, 1.42), (0.17 * sx, -0.01, 1.43), 0.011)
        bone(f'_ua{sx}', (0.19 * sx, 0.0, 1.41), (0.23 * sx, 0.01, 1.12), 0.016)
        bone(f'_la{sx}', (0.23 * sx, 0.01, 1.12), (0.25 * sx, -0.04, 0.86), 0.012)
        prim('uv_sphere', f'{name}_hd{sx}', m, rt, loc=(0.255 * sx, -0.05, 0.8), segments=10, ring_count=6, radius=1.0, scale=(0.025, 0.015, 0.05))
        bone(f'_th{sx}', (0.09 * sx, 0.0, 0.88), (0.1 * sx, -0.01, 0.48), 0.02)
        bone(f'_sh{sx}', (0.1 * sx, -0.01, 0.48), (0.1 * sx, 0.0, 0.07), 0.015)
        prim('uv_sphere', f'{name}_ft{sx}', m, rt, loc=(0.1 * sx, -0.05, 0.03), segments=10, ring_count=6, radius=1.0, scale=(0.035, 0.08, 0.025))
    return rt


def phone(name, parent, loc, s=1.0, rx=R(-10)):
    """a big phone prop standing up, about 0.8 tall at s = 1, screen toward -y; returns the screen empty (text goes on it at y = -0.012)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    bd = empty(name + '_bd', rt, loc=(0, 0, 0.42)); bd.rotation_euler = (rx, 0, 0)
    box(name + '_c', (0.42, 0.04, 0.82), (0, 0, 0), M_BLACK, bv=0.05, parent=bd)
    box(name + '_s', (0.38, 0.01, 0.74), (0, -0.018, 0.0), M_SCREEN, bv=0.012, parent=bd)
    box(name + '_n', (0.1, 0.012, 0.02), (0, -0.02, 0.385), M_BLACK, bv=0.006, parent=bd)
    beam_between(name + '_k', (0, 0.25, 0.0), (0, 0.03, 0.3), 0.04, 0.02, M_BLACK, rt)
    return bd


def schoolhouse(name, parent, loc, s=1.0):
    """a little classical building model about 0.5 wide at s = 1, front toward -y, with a dark doorway"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_st', (0.56, 0.36, 0.04), (0, 0, 0.02), M_MARBLE, bv=0.004, parent=rt)
    box(name + '_w', (0.5, 0.3, 0.32), (0, 0.02, 0.2), M_WALLW, bv=0.004, parent=rt)
    for k in range(6): tube(f'{name}_col{k}', [(-0.22 + 0.088 * k, -0.15, 0.04), (-0.22 + 0.088 * k, -0.15, 0.36)], 0.014, M_MARBLE, rt, seg=10)
    box(name + '_en', (0.54, 0.05, 0.04), (0, -0.15, 0.38), M_MARBLE, parent=rt)
    slab_xz(name + '_pd', [(-0.28, 0.0), (0.28, 0.0), (0.0, 0.12)], -0.175, 0.05, M_MARBLE, rt).location = (0, 0, 0.4)
    box(name + '_rf', (0.52, 0.32, 0.03), (0, 0.04, 0.4), M_ROOF, parent=rt)
    box(name + '_dr', (0.09, 0.01, 0.16), (0, -0.131, 0.12), M_HOLE, parent=rt)
    return rt


def low_z(root):
    """lowest point of a prop (all its meshes, modifiers applied) in the root's own frame, as built"""
    bpy.context.view_layer.update(); inv = root.matrix_world.inverted(); z = 1e9
    for o in [root] + list(root.children_recursive):
        if o.type != 'MESH': continue
        mw = inv @ o.matrix_world
        dg = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = dg.to_mesh()
        for v in me.vertices: z = min(z, (mw @ v.co).z)
        dg.to_mesh_clear()
    return z
