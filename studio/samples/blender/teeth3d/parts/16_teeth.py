# ================================================================ props for the teeth story: false teeth with springs, a tooth, a hippo, a bust, a bottle, a wallet, a gift box, a jar
ARCH_W, ARCH_D, ARCH_A = 0.42, 0.5, 1.3                     # the horseshoe of a set of teeth (unit size: about 0.85 wide), front toward -y


def arch_at(u):
    """point and tangent angle on the arch, u in 0..1 (0 = the back on -x, 1 = the back on +x); the front middle is u = 0.5"""
    a_ = -ARCH_A + 2 * ARCH_A * u
    return Vector((ARCH_W * math.sin(a_), -ARCH_D * math.cos(a_), 0.0)), math.atan2(ARCH_D * math.sin(a_), ARCH_W * math.cos(a_))


def tooth_dims(u):
    """width (along the arch), depth, height of the tooth at u: thin tall front teeth, wide squat molars"""
    f = abs(u - 0.5) * 2                                    # 0 at the front, 1 at the back
    return lerp(0.07, 0.105, f), lerp(0.055, 0.1, f), lerp(0.115, 0.08, f)


def one_tooth(name, parent, loc, m, w, d, h, up=True, rz=0.0, roots=False):
    """a tooth: a rounded crown (and roots if asked); crown tip at loc, growing down from it (up=True: the upper teeth) or up"""
    rt = empty(name, parent, loc=loc); rt.rotation_euler = (0, 0, rz); sg = 1 if up else -1
    box(name + '_c', (w, d, h), (0, 0, sg * h / 2), m, bv=min(w, d) * 0.32, parent=rt)
    if roots:
        for sx in (-1, 1):
            prim('cone', f'{name}_r{sx}', m, rt, loc=(0.22 * w * sx, 0, sg * (h * 0.85 + h * 0.6)), rot=(0 if up else R(180), 0, 0),
                 vertices=10, radius1=w * 0.26, radius2=w * 0.06, depth=h * 1.2)
    return rt


def dentures(name, parent, loc, s=1.0, mt=None, mb=None, mlow=None, springs=True, n=14, rz=0.0):
    """a set of false teeth, about 0.85 wide at s = 1, front toward -y; closed, the biting line is z = 0.
    returns dict root, up (the upper set's hinge pivot; rotation x < 0 opens it), teeth_up, teeth_lo, springs [(pivot, lower point, upper point)]"""
    mt = mt or M_TOOTH; mb = mb or M_IVORY; mlow = mlow or mb
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    HY = 0.03; up = empty(name + '_up', rt, loc=(0, HY, 0))                 # the hinge, just behind the back teeth
    TU, TL = [], []
    path = [arch_at(k / 24)[0] for k in range(25)]
    for half, par, zb, mm in (('u', up, 1, mb), ('l', rt, -1, mlow)):
        off = Vector((0, -HY, 0)) if half == 'u' else Vector((0, 0, 0))
        tube(f'{name}_b{half}', [tuple(p_ + off + Vector((0, 0.012, zb * 0.15))) for p_ in path], lambda q_: 0.06, mm, par, seg=14)
        if half == 'u':                                                        # the palate plate
            inner = [arch_at(k / 24)[0] * 0.8 for k in range(25)]
            slab_xy(f'{name}_pl', [(p_.x, p_.y - HY + 0.02) for p_ in inner], 0.16, 0.035, mm, par)
        for k in range(n):
            u = (k + 0.5) / n; p_, ang = arch_at(u); w, d, h = tooth_dims(u)
            o = one_tooth(f'{name}_t{half}{k}', par, tuple(p_ + off + Vector((0, 0, 0.004 * zb))), mt, w * 0.92, d, h + 0.03, up=(half == 'u'), rz=ang)
            (TU if half == 'u' else TL).append(o)
    SP = []
    if springs:
        for sx in (-1, 1):
            p_ = arch_at(0.02 if sx < 0 else 0.98)[0]; x_ = p_.x * 1.12
            pl = Vector((x_, p_.y - 0.02, -0.16)); pu = Vector((x_, p_.y - 0.02, 0.16))
            pv = empty(f'{name}_sp{sx}', rt, loc=tuple(pl))
            hel = [(0.028 * math.cos(2 * math.pi * j / 10), 0.028 * math.sin(2 * math.pi * j / 10), j / 90) for j in range(91)]
            tube(f'{name}_spc{sx}', hel, 0.0075, M_GOLD, pv, seg=6)
            for z_ in (0.0, 1.0): prim('cylinder', f'{name}_spe{sx}{z_}', M_GOLD, pv, loc=(0, 0, z_), vertices=12, radius=0.03, depth=0.012)
            for z_, par in ((-0.16, rt), (0.16, up)):
                prim('cylinder', f'{name}_scr{sx}{z_}', M_BRASS, par, loc=(x_ + 0.012 * sx, p_.y - 0.02 - (HY if z_ > 0 else 0), z_), rot=(0, R(90), 0), vertices=12, radius=0.022, depth=0.05)
            SP.append((pv, pl, pu))
    D = dict(root=rt, up=up, teeth_up=TU, teeth_lo=TL, springs=SP, hy=HY); set_open(D, 0.0); return D


def set_open(D, ang):
    """open the upper set by ang (radians) about its hinge; stretch the springs between their two points"""
    D['up'].rotation_euler = (-ang, 0, 0)
    hy = Vector((0, D['hy'], 0)); rx = Matrix.Rotation(-ang, 3, 'X')
    for pv, pl, pu in D['springs']:
        q_ = hy + rx @ (pu - hy); v_ = q_ - pl
        pv.rotation_mode = 'QUATERNION'; pv.rotation_quaternion = v_.to_track_quat('Z', 'Y'); pv.scale = (1, 1, v_.length)


def hippo(name, parent, loc, s=1.0, rz=0.0):
    """a museum hippo figurine about 1 long at s = 1, along x (head toward -x), feet on z = 0"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz); m = M_HIPPO
    def sp(n_, p_, sc): return prim('uv_sphere', name + n_, m, rt, loc=p_, segments=28, ring_count=16, radius=1.0, scale=sc)
    sp('_bd', (0.05, 0, 0.36), (0.45, 0.27, 0.25))
    sp('_hd', (-0.42, 0, 0.42), (0.17, 0.16, 0.15)); sp('_mz', (-0.58, 0, 0.36), (0.13, 0.17, 0.12))
    for sx in (-1, 1):
        sp(f'_ns{sx}', (-0.66, 0.06 * sx, 0.44), (0.025, 0.025, 0.02))
        sp(f'_er{sx}', (-0.36, 0.11 * sx, 0.57), (0.03, 0.025, 0.045))
        prim('uv_sphere', f'{name}_ey{sx}', M_EYE, rt, loc=(-0.47, 0.105 * sx, 0.52), segments=12, ring_count=8, radius=0.022)
        for fx in (-0.25, 0.3):
            tube(f'{name}_lg{sx}{fx}', [(fx, 0.15 * sx, 0.0), (fx, 0.15 * sx, 0.28)], 0.075, m, rt, seg=14)
    for sx in (-1, 1): prim('cone', f'{name}_tk{sx}', M_TOOTH, rt, loc=(-0.66, 0.1 * sx, 0.3), vertices=10, radius1=0.018, radius2=0.002, depth=0.06)
    tube(name + '_tl', [(0.48, 0, 0.42), (0.56, 0, 0.36)], 0.015, m, rt, seg=8)
    return rt


def bust(name, parent, loc, s=1.0, mono=None, fs=1.0):
    """a painted bust of George Washington about 0.75 tall at s = 1 (base on z = 0), face toward -y.
    mono: (light, dark) materials for everything (the dollar bill engraving). fs scales the depth (y) for a flat relief.
    returns dict root, lips (an empty; scale its y to push the lips out), jaw"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s * fs, s)
    LIGHT = (M_SKIN, M_LIP, M_EYEW, M_WHITE, M_WIG)
    def M(m): return m if not mono else (mono[0] if m in LIGHT else mono[1])
    def sp(n_, p_, sc, m, par=None): return prim('uv_sphere', name + n_, M(m), par or rt, loc=p_, segments=32, ring_count=20, radius=1.0, scale=sc)
    lathe(name + '_sh', [(0.0, 0.0), (0.3, 0.0), (0.3, 0.06), (0.28, 0.16), (0.2, 0.26), (0.08, 0.3), (0.0, 0.3)], 40, M(M_COATB), rt).scale = (1, 0.62, 1)
    box(name + '_cv', (0.1, 0.06, 0.12), (0, -0.1, 0.25), M(M_WHITE), bv=0.03, parent=rt)
    tube(name + '_nk', [(0, 0, 0.24), (0, 0, 0.36)], 0.075, M(M_SKIN), rt, seg=20)
    sp('_hd', (0, 0, 0.5), (0.13, 0.14, 0.165), M_SKIN)
    sp('_jw', (0, -0.035, 0.42), (0.105, 0.1, 0.085), M_SKIN)
    sp('_ch', (0, -0.1, 0.385), (0.045, 0.03, 0.035), M_SKIN)
    for sx in (-1, 1): sp(f'_ck{sx}', (0.058 * sx, -0.085, 0.462), (0.04, 0.03, 0.035), M_SKIN)
    prim('cone', name + '_ns', M(M_SKIN), rt, loc=(0, -0.135, 0.5), rot=(R(-80), 0, 0), vertices=16, radius1=0.026, radius2=0.012, depth=0.07)
    sp('_nt', (0, -0.165, 0.475), (0.022, 0.018, 0.018), M_SKIN)
    for sx in (-1, 1):
        sp(f'_ew{sx}', (0.045 * sx, -0.122, 0.535), (0.021, 0.012, 0.013), M_EYEW)
        sp(f'_ei{sx}', (0.045 * sx, -0.132, 0.534), (0.0095, 0.005, 0.0105), M_IRIS)
        sp(f'_el{sx}', (0.045 * sx, -0.124, 0.545), (0.024, 0.012, 0.007), M_SKIN)
        box(f'{name}_eb{sx}', (0.046, 0.012, 0.011), (0.047 * sx, -0.128, 0.566), M(M_BROW), bv=0.004, rot=(0, R(-7 * sx), 0), parent=rt)
        sp(f'_ea{sx}', (0.128 * sx, 0.0, 0.5), (0.018, 0.03, 0.04), M_SKIN)
    LP = empty(name + '_lp', rt, loc=(0, -0.112, 0.435))
    sp('_lu', (0, 0, 0.012), (0.038, 0.018, 0.011), M_LIP, LP); sp('_ll', (0, 0.002, -0.009), (0.034, 0.017, 0.011), M_LIP, LP)
    box(name + '_mo', (0.06, 0.01, 0.002), (0, -0.016, 0.002), M(M_HOLE), parent=LP)
    sp('_wg', (0, 0.025, 0.575), (0.142, 0.148, 0.125), M_WIG)              # the powdered hair: swept back from a high forehead, a roll over each ear, the tail and the bow
    sp('_wf', (0, -0.06, 0.62), (0.115, 0.07, 0.06), M_WIG)
    for sx in (-1, 1):
        for k in range(2):
            tube(f'{name}_rl{sx}{k}', [(0.122 * sx, -0.045, 0.545 - 0.045 * k), (0.137 * sx, -0.005, 0.55 - 0.045 * k), (0.124 * sx, 0.045, 0.545 - 0.045 * k)], 0.022, M(M_WIG), rt, seg=14)
    sp('_tl', (0, 0.15, 0.44), (0.035, 0.03, 0.09), M_WIG)
    for sx in (-1, 1): sp(f'_bw{sx}', (0.035 * sx, 0.16, 0.5), (0.035, 0.012, 0.028), M_HAT)
    return dict(root=rt, lips=LP)


def bottle(name, parent, loc, s=1.0, label='MADEIRA'):
    """a dark wine bottle about 0.32 tall at s = 1 with a paper label; pivot at its base; returns (root, the mouth point empty)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_g', [(0.0, 0.0), (0.042, 0.0), (0.045, 0.01), (0.045, 0.19), (0.038, 0.225), (0.016, 0.26), (0.015, 0.31), (0.018, 0.315), (0.012, 0.32), (0.0, 0.32)], 32, M_BOTGL, rt)
    lathe(name + '_l', [(0.0458, 0.06), (0.0458, 0.15)], 32, M_PAPER, rt)
    text3d(name + '_lt', label, 0.016, (0, -0.0465, 0.105), (R(90), 0, 0), M_INK, rt, extrude=0.0004)
    mo = empty(name + '_mo', rt, loc=(0, 0, 0.32)); return rt, mo


def wine_glass(name, parent, loc, s=1.0):
    """a stemmed glass about 0.17 tall at s = 1; returns (root, the wine pivot: scale its z 0..1 to fill)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_g', [(0.0, 0.0), (0.035, 0.0), (0.035, 0.004), (0.006, 0.01), (0.005, 0.08), (0.03, 0.095), (0.04, 0.13), (0.036, 0.17), (0.034, 0.17), (0.037, 0.13), (0.027, 0.097), (0.0, 0.088)], 32, M_WGLASS, rt)
    wp = empty(name + '_wp', rt, loc=(0, 0, 0.09))
    lathe(name + '_w', [(0.0, 0.0), (0.024, 0.006), (0.033, 0.035), (0.035, 0.055), (0.0, 0.055)], 32, M_WINE, wp)
    return rt, wp


def wallet(name, parent, loc, s=1.0):
    """a leather bifold wallet lying flat, about 0.5 x 0.24 at s = 1 open edge toward +x; returns (root, the top flap's hinge: rotation y < 0 opens it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_b', (0.25, 0.24, 0.022), (0.125, 0, 0.011), M_LEATHER, bv=0.008, parent=rt)
    fl = empty(name + '_fl', rt, loc=(0, 0, 0.022))
    box(name + '_t', (0.25, 0.24, 0.022), (0.125, 0, 0.011), M_LEATHER, bv=0.008, parent=fl)
    for k in range(3): box(f'{name}_sl{k}', (0.2, 0.004, 0.003), (0.13, -0.07 + 0.05 * k, 0.0), M_WOODDK, parent=fl)
    return rt, fl


def gift_box(name, parent, loc, s=1.0):
    """a little box with a red ribbon, about 0.16 wide at s = 1; returns (root, lid hinge at the back: rotation x < 0 opens it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    box(name + '_b', (0.16, 0.12, 0.07), (0, 0, 0.035), M_WOODDK, bv=0.006, parent=rt)
    box(name + '_v', (0.145, 0.105, 0.01), (0, 0, 0.066), M_VELVET, parent=rt)
    for sx in (-1, 1): box(f'{name}_rb{sx}', (0.012, 0.122, 0.072), (0.03 * sx, 0, 0.035), M_RED, parent=rt)
    lid = empty(name + '_lid', rt, loc=(0, 0.06, 0.07))
    box(name + '_lt', (0.165, 0.125, 0.025), (0, -0.0625, 0.0125), M_WOODDK, bv=0.006, parent=lid)
    for sx in (-1, 1): box(f'{name}_lr{sx}', (0.013, 0.127, 0.027), (0.03 * sx, -0.0625, 0.0125), M_RED, parent=lid)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_bw{sx}', M_RED, lid, loc=(0.022 * sx, -0.0625, 0.032), segments=14, ring_count=8, radius=1.0, scale=(0.022, 0.012, 0.012))
    return rt, lid


def jar(name, parent, loc, s=1.0, n=12):
    """a glass jar of loose teeth about 0.2 tall at s = 1"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    lathe(name + '_g', [(0.0, 0.0), (0.07, 0.0), (0.075, 0.01), (0.075, 0.17), (0.06, 0.185), (0.058, 0.2), (0.054, 0.2), (0.056, 0.185), (0.07, 0.17), (0.07, 0.012), (0.0, 0.008)], 32, M_JARG, rt)
    prim('cylinder', name + '_c', M_BRASS, rt, loc=(0, 0, 0.205), vertices=24, radius=0.062, depth=0.018)
    for k in range(n):
        a_ = 2.4 * k; r_ = 0.04 * math.sqrt((k + 0.5) / n)
        o = one_tooth(f'{name}_t{k}', rt, (r_ * math.cos(a_), r_ * math.sin(a_), 0.012 + 0.022 * (k // 5)), M_TOOTH, 0.028, 0.024, 0.032, up=False, rz=a_)
        o.rotation_euler = (R(60 * h1(k) - 30), R(70 * h1(k + 9) - 35), a_)
    return rt
