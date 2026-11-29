# ================================================================ the seven things. Each is built nose-first: it points down -y, its body runs back along +y,
# and NOSE[name] is the local point that stops an inch from the lens.
def loft(name, st, m=None, seg=40, parent=None, cap0=True, cap1=True):
    """stations (y, w, h, zc, n): a superellipse |x/w|^n + |(z-zc)/h|^n = 1 at each y, skinned in order"""
    vs = []; fs = []
    for (y, w, h, zc, n) in st:
        for k in range(seg):
            a_ = 2 * math.pi * k / seg; c_, s_ = math.cos(a_), math.sin(a_)
            vs.append((w * math.copysign(abs(c_) ** (2.0 / n), c_), y, zc + h * math.copysign(abs(s_) ** (2.0 / n), s_)))
    ns = len(st)
    for i in range(ns - 1):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + k2, i * seg + k2))
    if cap0: c0 = len(vs); vs.append((0, st[0][0], st[0][3])); fs += [(c0, k, (k + 1) % seg) for k in range(seg)][::1]
    if cap1:
        c1 = len(vs); vs.append((0, st[-1][0], st[-1][3])); b_ = (ns - 1) * seg; fs += [(c1, b_ + (k + 1) % seg, b_ + k) for k in range(seg)]
    o = mesh(name, vs, fs, m, parent); return o
def spline_st(keys, n_out=60):
    """smooth the station list: Catmull-Rom through (y, w, h, zc, n) keys"""
    P = [np.array(k, float) for k in keys]; out = []
    for i in range(len(P) - 1):
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, len(P) - 1)]
        m_ = max(2, int(n_out * (p2[0] - p1[0]) / (P[-1][0] - P[0][0])))
        for j in range(m_):
            u = j / m_; u2 = u * u; u3 = u2 * u
            q = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)
            q[1:4] = np.maximum(q[1:4], [1e-3, 1e-3, -99]); out.append(tuple(q))
    out.append(tuple(P[-1])); return out
def wing(name, root, tip, m, parent=None, thick=0.11, nchord=14, vertical=False):
    """a symmetric airfoil panel from root to tip: each is (span, y_le, chord, z); vertical=True stands it up (span along z)"""
    def foil(c):
        pts = []
        for k in range(nchord + 1):
            u = 0.5 - 0.5 * math.cos(math.pi * k / nchord)
            t_ = 5 * thick * (0.2969 * math.sqrt(u) - 0.126 * u - 0.3516 * u ** 2 + 0.2843 * u ** 3 - 0.1036 * u ** 4) * c
            pts.append((u * c, t_))
        return pts
    vs = []; fs = []; sec = []
    for (sp, yle, c, zz) in (root, tip):
        f_ = foil(c); ring = [(yle + u, t_) for u, t_ in f_] + [(yle + u, -t_) for u, t_ in f_[::-1][1:-1]]
        for (yy, tt) in ring: vs.append((sp, yy, zz + tt) if not vertical else (zz + tt, yy, sp))
        sec.append(len(ring))
    nr = sec[0]
    for k in range(nr): k2 = (k + 1) % nr; fs.append((k, k2, nr + k2, nr + k))
    fs.append(tuple(range(nr))[::-1]); fs.append(tuple(nr + k for k in range(nr)))
    o = mesh(name, vs, fs, m, parent, smooth_=True); return o
def ellip(name, m, loc, size, parent=None, seg=32):
    o = prim('uv_sphere', name, m, parent, loc=loc, segments=seg, ring_count=seg // 2, radius=1.0, scale=size); return o
def cyl_y(name, m, loc, r, depth, parent=None, seg=32, r2=None):
    if r2 is None: o = prim('cylinder', name, m, parent, loc=loc, rot=(R(90), 0, 0), radius=r, depth=depth, vertices=seg)
    else: o = prim('cone', name, m, parent, loc=loc, rot=(R(90), 0, 0), radius1=r, radius2=r2, depth=depth, vertices=seg)
    for p in o.data.polygons: p.use_smooth = True
    return o
NOSE = {}
def nose_hit(st, hz, dz=0.0, x=0.0):
    """the first point along the body (from the front) whose section covers (x, hz): what stops an inch from the lens when the lens sits there"""
    def f(y, w, h, zc, n): return abs(x / w) ** n + abs((hz - zc - dz) / h) ** n      # <= 1 inside the section
    prev = None
    for (y, w, h, zc, n) in st:
        fv = f(y, w, h, zc, n)
        if fv <= 1.0:
            if prev is None: return Vector((x, y - 0.004, hz))
            py, pf = prev
            if x == 0.0:      # on the centre line the crossing is exact: the skin's top (or bottom) edge runs straight between stations
                pt, ct_ = prev_edge, (zc + dz + h if hz >= zc + dz else zc + dz - h)
                u = clamp((hz - pt) / (ct_ - pt), 0, 1) if abs(ct_ - pt) > 1e-9 else 0.0
            else: u = clamp((pf - 1.0) / (pf - fv), 0, 1) if pf > fv else 0.0
            return Vector((x, py + (y - py) * u - 0.004, hz))    # the mesh is straight between stations; less a hair
        prev = (y, fv); prev_edge = zc + dz + h if hz >= zc + dz else zc + dz - h
    return Vector((x, 0, hz))

# ---- shared materials
def paint(name, col, metal=0.55, rough=0.28, coat=1.0):
    m = mat(name, col, rough, metal, coat=coat); b = N(m)['Principled BSDF']
    try: b.inputs['Coat Roughness'].default_value = 0.04
    except Exception: pass
    return m
M_GLASS_DK = mat('glass_dk', (0.015, 0.02, 0.025), 0.04, 0.0, coat=1.0)
M_BLACK = mat('trim_blk', (0.02, 0.02, 0.022), 0.45)
M_TIRE = noisy(mat('tire', (0.025, 0.025, 0.027), 0.85), 80, 0.3, 0.1)
M_RIM = mat('rim', (0.75, 0.76, 0.78), 0.22, 1.0)
M_CHROME = mat('chrome', (0.9, 0.9, 0.92), 0.08, 1.0)
M_HEAD = emis('headlamp', (1.0, 0.96, 0.88), 9.0)
M_HEADC = mat('headlamp_car', (0.9, 0.92, 0.95), 0.05, 0.0, trans=0.85, ior=1.5, coat=1.0, emit=(1.0, 0.95, 0.85), estr=1.2)

# ================================================================ 1. the car: a red sports sedan (fictional, no badges)
M_CARP = paint('car_paint', (0.42, 0.012, 0.01))
CAR = empty('CAR')
car_st = spline_st([(0.0, 0.66, 0.15, 0.6, 2.6), (0.06, 0.84, 0.25, 0.6, 3.2), (0.22, 0.9, 0.32, 0.61, 4.0), (0.7, 0.925, 0.36, 0.63, 5.0),
                    (1.4, 0.935, 0.38, 0.64, 5.0), (3.4, 0.935, 0.385, 0.645, 5.0), (4.25, 0.9, 0.36, 0.66, 4.2), (4.62, 0.78, 0.24, 0.68, 3.0)], 70)
CARB = loft('car_body', car_st, M_CARP, 48, CAR)
cab_st = spline_st([(1.3, 0.78, 0.03, 0.99, 3.0), (1.5, 0.76, 0.09, 1.03, 3.2), (2.15, 0.69, 0.2, 1.16, 3.4), (3.25, 0.67, 0.2, 1.16, 3.4),
                    (3.9, 0.71, 0.05, 1.0, 3.0)], 40)
CARC = loft('car_cabin', cab_st, M_GLASS_DK, 40, CAR)
# roof skin over the glass (so it reads as a roof with windows below it)
roof_st = spline_st([(1.95, 0.6, 0.035, 1.355, 4), (2.3, 0.64, 0.04, 1.365, 4), (3.15, 0.62, 0.04, 1.365, 4), (3.5, 0.55, 0.03, 1.33, 4)], 20)
CARR = loft('car_roof', roof_st, M_CARP, 32, CAR)
box('car_grille', (1.0, 0.08, 0.2), (0, 0.04, 0.5), M_BLACK, 0.03, parent=CAR)
box('car_lip', (1.5, 0.12, 0.05), (0, 0.06, 0.3), M_BLACK, 0.02, parent=CAR)
for sx in (-1, 1):
    ellip(f'car_hl{sx}', M_HEAD, (sx * 0.6, 0.11, 0.73), (0.2, 0.06, 0.05), CAR)
    ellip(f'car_hlr{sx}', M_CHROME, (sx * 0.6, 0.125, 0.73), (0.23, 0.06, 0.07), CAR)
    box(f'car_mir{sx}', (0.16, 0.08, 0.09), (sx * 0.98, 1.55, 1.02), M_CARP, 0.03, parent=CAR)
    for wy in (0.88, 3.62):
        cyl = prim('cylinder', f'car_tire{sx}{wy}', M_TIRE, CAR, loc=(sx * 0.8, wy, 0.33), rot=(0, R(90), 0), radius=0.335, depth=0.25, vertices=40)
        bevel(cyl, 0.05, 3)
        prim('cylinder', f'car_rim{sx}{wy}', M_RIM, CAR, loc=(sx * 0.93, wy, 0.33), rot=(0, R(90), 0), radius=0.22, depth=0.02, vertices=10)
for o_ in [c for c in S.objects if c.parent == CAR]: o_.location.z -= 0.6
NOSE['car'] = nose_hit(car_st, 0.4, -0.6) + Vector((0, 0, 0.015))     # ride 1.5 cm over the hood skin so camera shake never dips the lens inside it

# ================================================================ 2. the baseball: white leather, red stitched seam, spins backwards
M_LEATHER = noisy(mat('leather', (0.86, 0.83, 0.76), 0.62, sheen=0.3), 300, 0.12, 0.12)
M_STITCH = mat('stitch', (0.62, 0.03, 0.03), 0.6)
BR = 0.0369
BALL = empty('BALL'); BALLS = empty('BALL_spin', BALL, (0, BR, 0))
ellip('ball_skin', M_LEATHER, (0, 0, 0), (BR, BR, BR), BALLS, 64)
def seam(t):
    a_, b_ = 0.68, 0.32; p = Vector((a_ * math.cos(t) + b_ * math.cos(3 * t), a_ * math.sin(t) - b_ * math.sin(3 * t), 2 * math.sqrt(a_ * b_) * math.sin(2 * t)))
    return p.normalized()
sp_ = [seam(2 * math.pi * k / 200) * BR * 1.004 for k in range(201)]
tube('ball_seam', sp_, 0.0007, M_STITCH, BALLS, 6, False)
for k in range(108):
    t = 2 * math.pi * k / 108; p = seam(t); dp = (seam(t + 0.01) - seam(t - 0.01)).normalized(); side = p.cross(dp).normalized()
    for sg in (-1, 1):
        p0 = p * BR * 1.004 + side * sg * 0.0006; p1 = p * BR * 1.004 + side * sg * 0.0034 + dp * 0.0012
        tube(f'ball_st{k}{sg}', [p0, (p0 + p1) / 2 + p * 0.0004, p1], 0.00045, M_STITCH, BALLS, 5, True)
NOSE['ball'] = Vector((0, 0, 0))

# ================================================================ 3. the bullet train: white with a blue stripe, a long duck-bill nose (fictional, no logos)
M_TRAIN = bpy.data.materials.new('train'); M_TRAIN.use_nodes = True
_nt = M_TRAIN.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.22; _b.inputs['Coat Weight'].default_value = 0.6
_sx = sepz(_nt, coord(_nt, 'Object'))
_y, _z = _sx.outputs['Y'], _sx.outputs['Z']
# blue stripe band along the side (bends down onto the nose), the dark window band, the cab windscreen, car joins
_zs = math_(_nt, 'ADD', 0.98, math_(_nt, 'MULTIPLY', math_(_nt, 'MINIMUM', _y, 12.0), 0.012))
_stripe = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, math_(_nt, 'SUBTRACT', _zs, 0.09)), math_(_nt, 'LESS_THAN', _z, math_(_nt, 'ADD', _zs, 0.09)))
_stripe = math_(_nt, 'MULTIPLY', _stripe, math_(_nt, 'GREATER_THAN', _y, 1.2))
_wband = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, 2.25), math_(_nt, 'LESS_THAN', _z, 2.72))
_wrep = math_(_nt, 'LESS_THAN', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', _y, 1.1)), 0.78)
_win = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', _wband, _wrep), math_(_nt, 'GREATER_THAN', _y, 16.0))
_cab = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _y, 8.2), math_(_nt, 'LESS_THAN', _y, 11.4)),
             math_(_nt, 'GREATER_THAN', _z, math_(_nt, 'SUBTRACT', 2.85, math_(_nt, 'MULTIPLY', math_(_nt, 'SUBTRACT', _y, 8.2), 0.12))))
_join = math_(_nt, 'MULTIPLY', math_(_nt, 'LESS_THAN', math_(_nt, 'ABSOLUTE', math_(_nt, 'SUBTRACT', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', math_(_nt, 'ADD', _y, 0.0), 25.0)), 0.5)), 0.0035),
                 math_(_nt, 'GREATER_THAN', _y, 20.0))
_dark = math_(_nt, 'MINIMUM', math_(_nt, 'ADD', math_(_nt, 'ADD', _win, _cab), _join), 1.0)
_col = mixc(_nt, _stripe, (0.9, 0.9, 0.88), (0.02, 0.12, 0.5))
_col = mixc(_nt, _dark, _col, (0.012, 0.016, 0.02))
_nt.links.new(_col, _b.inputs['Base Color'])
TRAIN = empty('TRAIN')
tr_st = spline_st([(0.0, 0.05, 0.04, 0.95, 2.0), (0.35, 0.5, 0.26, 0.95, 2.2), (1.6, 0.98, 0.46, 1.0, 2.2), (4.2, 1.36, 0.78, 1.22, 2.3),
                   (7.2, 1.6, 1.17, 1.56, 2.45), (10.2, 1.68, 1.5, 1.86, 2.55), (13.0, 1.69, 1.64, 2.0, 2.6), (75.0, 1.69, 1.65, 2.0, 2.6)], 90)
TRB = loft('train_body', tr_st, M_TRAIN, 56, TRAIN)
for sx in (-1, 1):
    ellip(f'train_hl{sx}', M_HEAD, (sx * 0.68, 2.0, 1.36), (0.26, 0.2, 0.07), TRAIN).rotation_euler = (R(-28), 0, R(sx * 22))
box('train_skirt', (3.0, 74.0, 0.4), (0, 38.0, 0.55), M_BLACK, 0.05, parent=TRAIN)
for o_ in [c for c in S.objects if c.parent == TRAIN]: o_.location.z -= 0.95
NOSE['train'] = nose_hit(tr_st, 0.55, -0.95)

# ================================================================ 4. the airliner: a twin-engine jet, white with a blue tail (fictional airline)
M_JETW = paint('jet_white', (0.88, 0.89, 0.9), 0.15, 0.3, 0.6)
M_JET = bpy.data.materials.new('jet_body'); M_JET.use_nodes = True
_nt = M_JET.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.3; _b.inputs['Coat Weight'].default_value = 0.5
_sx = sepz(_nt, coord(_nt, 'Object')); _y, _z = _sx.outputs['Y'], _sx.outputs['Z']
# cockpit windscreen: a band across the top of the nose; passenger windows: a row of small dark ovals; the belly a touch grey; a cheat line
_xx = sepz(_nt, coord(_nt, 'Object')).outputs['X']
_rr = math_(_nt, 'SQRT', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _xx, _xx), math_(_nt, 'MULTIPLY', _z, _z)))
_zr = math_(_nt, 'DIVIDE', _z, math_(_nt, 'MAXIMUM', _rr, 0.01))                       # how high round the body (1 = top)
_az = math_(_nt, 'ARCTAN2', _xx, _z)                                                      # round-the-body angle from the top
_ax = math_(_nt, 'ABSOLUTE', _xx)
_zl = math_(_nt, 'ADD', 0.5, math_(_nt, 'MULTIPLY', _y, 0.1))
_ws = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, _zl), math_(_nt, 'LESS_THAN', _z, math_(_nt, 'ADD', _zl, 0.42)))
_ws = math_(_nt, 'MULTIPLY', _ws, math_(_nt, 'LESS_THAN', _y, math_(_nt, 'ADD', 2.2, math_(_nt, 'MULTIPLY', _ax, 0.55))))
_ws = math_(_nt, 'MULTIPLY', _ws, math_(_nt, 'MULTIPLY', math_(_nt, 'LESS_THAN', _ax, 1.3), math_(_nt, 'GREATER_THAN', _zr, 0.28)))
_az = _xx
_fy = math_(_nt, 'SUBTRACT', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', _y, 0.53)), 0.5)
_wo = math_(_nt, 'ADD', math_(_nt, 'POWER', math_(_nt, 'DIVIDE', _fy, 0.2), 2.0), math_(_nt, 'POWER', math_(_nt, 'DIVIDE', math_(_nt, 'SUBTRACT', _z, 0.5), 0.17), 2.0))
_pw = math_(_nt, 'MULTIPLY', math_(_nt, 'LESS_THAN', _wo, 1.0), math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _y, 5.6), math_(_nt, 'LESS_THAN', _y, 31.0)))
_mull = math_(_nt, 'LESS_THAN', math_(_nt, 'ABSOLUTE', math_(_nt, 'SUBTRACT', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', math_(_nt, 'ADD', _ax, 0.06), 0.44)), 0.5)), 0.45)
_dk = math_(_nt, 'MINIMUM', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _ws, _mull), _pw), 1.0)
_line = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _z, 0.08), math_(_nt, 'LESS_THAN', _z, 0.2)), math_(_nt, 'GREATER_THAN', _y, 4.0))
_belly = ramp_v(_nt, _z, -0.5, -1.1)
_c = mixc(_nt, _belly, (0.88, 0.89, 0.9), (0.6, 0.62, 0.65)); _c = mixc(_nt, _line, _c, (0.05, 0.2, 0.62)); _c = mixc(_nt, _dk, _c, (0.01, 0.012, 0.016))
_nt.links.new(_c, _b.inputs['Base Color'])
M_TAIL = paint('jet_tail', (0.03, 0.14, 0.5), 0.2, 0.3, 0.6)
M_FAN = mat('fan', (0.35, 0.36, 0.38), 0.28, 1.0)
M_INTK = mat('intake_dk', (0.02, 0.02, 0.022), 0.6)
FANS = []
M_SPIN = bpy.data.materials.new('spinner'); M_SPIN.use_nodes = True
_nt = M_SPIN.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.35
_sx = sepz(_nt, coord(_nt, 'Object')); _ang = math_(_nt, 'ARCTAN2', _sx.outputs['X'], _sx.outputs['Z'])
_rad = math_(_nt, 'SQRT', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _sx.outputs['X'], _sx.outputs['X']), math_(_nt, 'MULTIPLY', _sx.outputs['Z'], _sx.outputs['Z'])))
_spi = math_(_nt, 'LESS_THAN', math_(_nt, 'FRACT', math_(_nt, 'DIVIDE', math_(_nt, 'ADD', _ang, math_(_nt, 'MULTIPLY', _rad, 9.0)), 6.2832)), 0.16)
_nt.links.new(mixc(_nt, _spi, (0.03, 0.03, 0.035), (0.9, 0.9, 0.9)), _b.inputs['Base Color'])
LINER = empty('LINER')
ln_st = spline_st([(0.0, 0.05, 0.05, -0.28, 2.0), (0.45, 0.72, 0.72, -0.22, 2.0), (1.3, 1.22, 1.24, -0.13, 2.0), (2.7, 1.66, 1.68, -0.04, 2.0),
                   (4.8, 1.94, 1.95, 0.0, 2.0), (30.0, 1.96, 1.96, 0.0, 2.0), (33.5, 1.55, 1.45, 0.32, 2.0), (37.0, 0.62, 0.55, 0.92, 2.0),
                   (38.6, 0.12, 0.12, 1.15, 2.0)], 110)
LNB = loft('liner_body', ln_st, M_JET, 64, LINER)
# wings (low, swept, a little dihedral), engines under them, the fin and tailplane
for sx in (-1, 1):
    wing(f'liner_wing{sx}', (sx * 1.7, 13.2, 7.2, -1.15), (sx * 17.9, 25.4, 1.6, 0.4), M_JETW, LINER, 0.12)
    wing(f'liner_stab{sx}', (sx * 0.9, 32.6, 4.4, 0.9), (sx * 6.3, 36.4, 1.4, 1.35), M_JETW, LINER, 0.1)
    ex = sx * 5.9
    # an open ring: inner wall, round lip, outer skin back to the exhaust
    lathe(f'liner_nac{sx}', [(1.0, 1.1), (1.03, 0.2), (1.07, -0.02), (1.13, -0.05), (1.19, 0.0), (1.22, 0.25), (1.22, 1.6), (1.1, 3.4), (0.7, 4.6), (0.45, 5.0), (0.001, 5.05)],
          48, M_JETW, LINER, loc=(ex, 10.4, -2.15)).rotation_euler = (R(-90), 0, 0)
    prim('cylinder', f'liner_fan{sx}', M_INTK, LINER, loc=(ex, 11.3, -2.15), rot=(R(90), 0, 0), radius=1.02, depth=0.05, vertices=40)
    hub = empty(f'liner_hub{sx}', LINER, (ex, 11.0, -2.15)); FANS.append(hub)
    for kb in range(22):       # fan blades: thin, wide, twisted
        a_ = 2 * math.pi * kb / 22
        bl_ = box(f'liner_blade{sx}{kb}', (0.025, 0.26, 0.78), (0, 0, 0), M_FAN, 0.01, parent=hub)
        bl_.data.transform(Matrix.Translation((0, 0, 0.62))); bl_.rotation_euler = (0, a_, 0)
        bl_.rotation_mode = 'YXZ'; bl_.rotation_euler = (0, a_, 0); bl_.data.transform(Matrix.Rotation(R(38), 4, 'Z'))
    sp__ = ellip(f'liner_spin{sx}', M_SPIN, (ex, 10.95, -2.15), (0.3, 0.42, 0.3), LINER)
    box(f'liner_pylon{sx}', (0.35, 3.2, 1.1), (ex, 13.2, -1.35), M_JETW, 0.1, parent=LINER)
wing('liner_fin', (0.9, 30.2, 6.6, 0.0), (8.6, 36.2, 2.0, 0.0), M_TAIL, LINER, 0.11, vertical=True)
NOSE['liner'] = Vector((-5.9, 10.35 - 0.004, -2.15 + 0.5))    # the left engine's mouth: the fan right in your face

# ================================================================ 5. the fighter jet: grey, twin tails, bubble canopy (fictional markings)
M_GREY = bpy.data.materials.new('fighter'); M_GREY.use_nodes = True
_nt = M_GREY.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.55; _b.inputs['Metallic'].default_value = 0.15
_sx = sepz(_nt, coord(_nt, 'Object')); _y, _z = _sx.outputs['Y'], _sx.outputs['Z']
_nz = tnoise(_nt, coord(_nt, 'Object'), 0.6, 3.0)
_rad = math_(_nt, 'LESS_THAN', _y, 2.7)
_c = mixc(_nt, ramp_v(_nt, _nz, 0.35, 0.65), (0.33, 0.36, 0.4), (0.27, 0.3, 0.34)); _c = mixc(_nt, _rad, _c, (0.2, 0.21, 0.23))
_nt.links.new(_c, _b.inputs['Base Color'])
M_CANOPY = mat('canopy', (0.08, 0.06, 0.03), 0.03, 0.0, coat=1.0)
M_INTAKE = mat('intake', (0.008, 0.008, 0.01), 0.7)
JET = empty('JET')
jt_st = spline_st([(0.0, 0.012, 0.012, 0.0, 2.0), (0.6, 0.15, 0.15, 0.0, 2.0), (1.8, 0.34, 0.33, 0.03, 2.0), (3.4, 0.5, 0.48, 0.07, 2.1),
                   (5.0, 0.6, 0.56, 0.12, 2.3), (8.0, 0.66, 0.6, 0.14, 2.6), (16.0, 0.62, 0.52, 0.16, 2.6), (19.2, 0.5, 0.4, 0.18, 2.4)], 90)
JTB = loft('jet_body', jt_st, M_GREY, 48, JET)
ellip('jet_canopy', M_CANOPY, (0, 6.2, 0.55), (0.43, 2.1, 0.46), JET, 48)
for sx in (-1, 1):
    ib = loft(f'jet_intake{sx}', spline_st([(6.0, 0.4, 0.5, -0.08, 3.2), (7.5, 0.46, 0.56, -0.06, 3.2), (12.5, 0.44, 0.5, 0.0, 3.0), (14.5, 0.3, 0.3, 0.05, 2.6)], 30), M_GREY, 32, JET)
    ib.location.x = sx * 1.0
    box(f'jet_mouth{sx}', (0.66, 0.04, 0.86), (sx * 1.0, 6.04, -0.08), M_INTAKE, 0.1, parent=JET)
    wing(f'jet_wing{sx}', (sx * 1.3, 8.6, 7.6, 0.12), (sx * 6.6, 13.9, 1.6, 0.12), M_GREY, JET, 0.05)
    wing(f'jet_stab{sx}', (sx * 1.5, 16.6, 3.0, 0.0), (sx * 4.4, 18.6, 1.2, 0.0), M_GREY, JET, 0.05)
    fn = wing(f'jet_fin{sx}', (0.4, 15.6, 3.6, 0.0), (3.4, 18.0, 1.3, 0.0), M_GREY, JET, 0.06, vertical=True)
    fn.location.x = sx * 1.35; fn.rotation_euler = (0, R(sx * 12), 0)
    cyl_y(f'jet_noz{sx}', M_BLACK, (sx * 0.55, 19.4, 0.12), 0.48, 1.2, JET, 32, 0.42)
# vapour cone (shows in the slow-motion run): a thin glassy-white cone round the middle of the jet
M_VAPOR = emis_mix('vapor', (0.92, 0.95, 1.0), 0.6, 'vap')
VAPOR = lathe('jet_vapor', [(0.7, 5.2), (1.6, 7.0), (3.4, 9.6), (5.2, 11.2), (5.6, 11.6)], 48, M_VAPOR, JET)
VAPOR.rotation_euler = (R(-90), 0, 0); VAPOR['vap'] = 0.0
NOSE['jet'] = nose_hit(jt_st, 0.42)

# ================================================================ 6. the rifle bullet: a pointed copper-jacket bullet, 7.8 mm across, spinning
M_COPPER = mat('copper', (0.9, 0.45, 0.24), 0.32, 0.65)
BUL = empty('BUL'); BULS = empty('BUL_spin', BUL)
_bp = [(0.00005, 0.0)] + [(0.0039 * math.sqrt(1 - (1 - u) ** 2) ** 1.25, 0.019 * u) for u in [k / 24 for k in range(1, 25)]] + \
      [(0.0039, 0.026), (0.0036, 0.029), (0.0031, 0.031), (0.00005, 0.031)]
bl = lathe('bullet', _bp, 64, M_COPPER, BULS); bl.rotation_euler = (R(-90), 0, 0)
# its shock cone: very faint, only in the slow-motion run
M_SHOCK = mat('shock', (1, 1, 1), 0.0, 0.0, trans=1.0, ior=1.012)
SHOCK = lathe('bullet_shock', [(0.0004, 0.0), (0.03, 0.05), (0.09, 0.15), (0.0, 0.1501)], 48, M_SHOCK, BUL); SHOCK.rotation_euler = (R(-90), 0, 0); SHOCK.hide_render = True
NOSE['bullet'] = Vector((0, 0, 0))

# ================================================================ 7. the meteor: a lumpy rock, white-hot on its front face, a glowing trail of plasma behind it
M_ROCK = bpy.data.materials.new('meteor'); M_ROCK.use_nodes = True
_nt = M_ROCK.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.9
_co = coord(_nt, 'Object'); _sx = sepz(_nt, _co); _nz = tnoise(_nt, _co, 2.2, 8.0, 0.6)
_vr = _nt.nodes.new('ShaderNodeTexVoronoi'); _vr.feature = 'DISTANCE_TO_EDGE'; _vr.inputs['Scale'].default_value = 3.5; _nt.links.new(_co, _vr.inputs['Vector'])
_crk = math_(_nt, 'SUBTRACT', 1.0, ramp_v(_nt, _vr.outputs['Distance'], 0.0, 0.09))
_hot = ramp_v(_nt, math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _sx.outputs['Y'], -0.85), math_(_nt, 'MULTIPLY', _nz, 0.7)), 0.15, 1.1)
_hot = math_(_nt, 'MULTIPLY', _hot, math_(_nt, 'ADD', 0.25, math_(_nt, 'MULTIPLY', _crk, 0.75)))
_vf = _nt.nodes.new('ShaderNodeTexVoronoi'); _vf.feature = 'DISTANCE_TO_EDGE'; _vf.inputs['Scale'].default_value = 40.0; _nt.links.new(_co, _vf.inputs['Vector'])
_fine = math_(_nt, 'SUBTRACT', 1.0, ramp_v(_nt, _vf.outputs['Distance'], 0.0, 0.08))
_hot = math_(_nt, 'MULTIPLY', _hot, math_(_nt, 'ADD', 0.55, math_(_nt, 'MULTIPLY', _fine, 0.6)))
_bmp = _nt.nodes.new('ShaderNodeBump'); _bmp.inputs['Strength'].default_value = 0.6; _bmp.inputs['Distance'].default_value = 0.02
_nt.links.new(math_(_nt, 'ADD', tnoise(_nt, _co, 30.0, 8.0), math_(_nt, 'MULTIPLY', _fine, -0.4)), _bmp.inputs['Height']); _nt.links.new(_bmp.outputs['Normal'], _b.inputs['Normal'])
_nt.links.new(mixc(_nt, _nz, (0.05, 0.04, 0.035), (0.13, 0.1, 0.08)), _b.inputs['Base Color'])
_nt.links.new(ramp(_nt, _hot, [(0.0, (0.0, 0.0, 0.0)), (0.35, (0.8, 0.12, 0.01)), (0.75, (1.0, 0.42, 0.06)), (1.0, (1.0, 0.75, 0.35))]), _b.inputs['Emission Color'])
_b.inputs['Emission Strength'].default_value = 2.2
MET = empty('MET'); METS = empty('MET_spin', MET, (0, 1.05, 0))
mr = prim('ico_sphere', 'meteor_rock', M_ROCK, METS, subdivisions=5, radius=1.0)
for v in mr.data.vertices:
    p = v.co.copy(); d_ = 1.0 + 0.22 * mnoise.noise(p * 1.3) + 0.1 * mnoise.noise(p * 3.7 + Vector((5, 1, 2))) + 0.04 * mnoise.noise(p * 9.0)
    v.co = p * d_ * Vector((1.0, 0.95, 0.9))
mr.data.update()
MET_R = max((v.co.y for v in mr.data.vertices)); MET_Y0 = -min(v.co.y for v in mr.data.vertices)
METS.location = (0, MET_Y0, 0)
NOSE['meteor'] = Vector((0, 0, 0))
# the plasma trail: nested glowing cones behind the rock (+y), brightest in the middle, ragged with noise
M_PLASMA = []
TRAIL = []
for i, (r0, ln, col, st) in enumerate(((1.25, 18.0, (1.0, 0.4, 0.08), 3.5), (0.95, 32.0, (1.0, 0.65, 0.25), 3.0), (0.6, 55.0, (1.0, 0.88, 0.65), 4.5))):
    m = bpy.data.materials.new(f'plasma{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); m.blend_method = 'BLEND'
    e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*col, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    co_ = coord(nt, 'Object'); sx_ = sepz(nt, co_); nz_ = tnoise(nt, co_, 0.45, 6.0, 1.2)
    # fades along the length (local z of the lathe = back along the trail) and toward the rim (facing), ragged by noise
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    along = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'DIVIDE', sx_.outputs['Z'], ln))
    a_ = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', along, math_(nt, 'SUBTRACT', 1.0, lw.outputs['Facing'])), math_(nt, 'ADD', 0.35, nz_))
    a_ = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', a_, objattr(nt, 'glow')), 1.6)
    nt.links.new(math_(nt, 'MULTIPLY', a_, st), e_.inputs['Strength']); nt.links.new(math_(nt, 'MINIMUM', a_, 1.0), mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e_.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    prof = [(0.0005, -0.4)] + [(r0 * (1 - u) ** 0.6 + 0.05, ln * u) for u in [k / 20 for k in range(0, 21)]]
    tl = lathe(f'plasma{i}', prof, 40, m, MET); tl.rotation_euler = (R(-90), 0, 0); tl.location = (0, MET_Y0 * 0.7, 0); tl['glow'] = 1.0; TRAIL.append(tl)
MET_LT = bpy.data.lights.new('met_lt', 'POINT'); MET_LT.energy = 0.0; MET_LT.color = (1.0, 0.6, 0.25); MET_LT.shadow_soft_size = 1.5
MET_LTO = bpy.data.objects.new('met_lt', MET_LT); S.collection.objects.link(MET_LTO); MET_LTO.parent = MET; MET_LTO.location = (0, 0.4, 2.4)
# sparks shed by the rock
M_SPARK = emis('spark', (1.0, 0.7, 0.3), 30.0)
SPARKS = [prim('ico_sphere', f'spark{k}', M_SPARK, MET, subdivisions=1, radius=0.05) for k in range(40)]

# ---- a streak for things too fast to see at real speed (the bullet, the meteor far off): a thin glowing line behind it, one frame long
M_STREAK = emis_mix('streak', (1.0, 0.95, 0.85), 3.0, 'glow')
def rod(name, m, seg=12):
    """a unit rod from the origin along +y (radius 1, length 1), rotation baked in so scale (r, length, r) works"""
    o = prim('cylinder', name, m, None, radius=1.0, depth=1.0, vertices=seg)
    o.data.transform(Matrix.Translation((0, 0, 0.5))); o.data.transform(Matrix.Rotation(R(-90), 4, 'X')); return o
STREAK = rod('streak', M_STREAK); STREAK['glow'] = 0.0      # its head at the origin; it runs back along +y once placed
