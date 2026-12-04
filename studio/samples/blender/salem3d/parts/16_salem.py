# ================================================================ props for the Salem story: flames, a pyre, a ghost, a gavel, a hill with candles, stones
M_FLAMEY = emis('flamey', (1.0, 0.72, 0.28), 4.5)                 # the hot yellow core of a flame
M_EMBER = emis('ember', (1.0, 0.45, 0.08), 6.0)
M_STICK = noisy(mat('stick', (0.22, 0.13, 0.06), 0.85), 40.0, 0.35)
M_POST = noisy(mat('post', (0.17, 0.1, 0.05), 0.75), 30.0, 0.3)
M_ROPE2 = noisy(mat('rope2', (0.55, 0.45, 0.28), 0.9), 120.0, 0.3)
M_DIRT = noisy(mat('dirt', (0.2, 0.14, 0.08), 0.95), 18.0, 0.35)
M_GHOST = mat('ghost', (0.85, 0.95, 1.0), 0.4, emit=(0.55, 0.8, 1.0), estr=1.2, alpha=0.55); M_GHOST.blend_method = 'BLEND'
M_STONE2 = noisy(mat('stone2', (0.36, 0.34, 0.31), 0.85), 14.0, 0.35, 0.1)
M_STONE3 = noisy(mat('stone3', (0.27, 0.25, 0.23), 0.85), 14.0, 0.35, 0.1)
M_HILL = noisy(mat('hill', (0.17, 0.24, 0.08), 0.9), 25.0, 0.35)
M_WAX = mat('wax', (0.92, 0.88, 0.78), 0.4, sheen=0.2)
M_BEARD = mat('beard', (0.86, 0.85, 0.82), 0.8)
M_MEET = noisy(mat('meet', (0.45, 0.35, 0.22), 0.8), 20.0, 0.2)
M_SKY = noisy(mat('sky', (0.12, 0.08, 0.06), 0.8), 4.0, 0.2)
M_PINE = noisy(mat('pine', (0.07, 0.15, 0.06), 0.85), 30.0, 0.3)
M_SEPIA = noisy(mat('sepia', (0.78, 0.68, 0.5), 0.85), 7.0, 0.12); M_SEPINK = mat('sepink', (0.2, 0.13, 0.07), 0.7)
M_SUN = emis('sun', (1.0, 0.8, 0.3), 4.0); M_MOONB = emis('moonb', (0.8, 0.86, 1.0), 2.5)


def flame_tongue(name, parent, m):
    """a teardrop flame 1 tall and 1 wide at scale 1 (base at its origin); scale it per frame"""
    prof = [(0.0, 0.0), (0.32, 0.05), (0.48, 0.18), (0.44, 0.36), (0.3, 0.58), (0.14, 0.8), (0.04, 0.94), (0.0, 1.0)]
    return lathe(name, prof, 20, m, parent)


def fire(name, parent, loc, n=14, rad=0.07, seed=0, lt_e=60.0):
    """a fire: n flame tongues round a ring (outer red, inner orange, a yellow core), embers and a flickering light.
    returns dict root, tongues [(obj, (x, y), base h, seed)], embers, light"""
    rt = empty(name, parent, loc=loc); rr = random.Random(seed); T_ = []
    for k in range(n):
        a_ = 2 * math.pi * k / n + rr.uniform(-0.2, 0.2); r_ = rad * (0.4 + 0.6 * rr.random())
        m = (M_FLAME, M_FLAME2, M_FLAMEY)[k % 3]
        o = flame_tongue(f'{name}_t{k}', rt, m); T_.append((o, (r_ * math.cos(a_), r_ * math.sin(a_)), 0.9 + 0.5 * rr.random(), rr.uniform(0, 50)))
    for k in range(4):                                   # the bright core
        o = flame_tongue(f'{name}_c{k}', rt, M_FLAMEY); T_.append((o, (0.015 * math.cos(k * 1.6), 0.015 * math.sin(k * 1.6)), 1.3, rr.uniform(0, 50)))
    EM = [(prim('uv_sphere', f'{name}_e{k}', M_EMBER, rt, loc=(0, 0, 0), segments=6, ring_count=4, radius=1.0), rr.random(), rr.uniform(-1, 1), rr.uniform(-1, 1)) for k in range(12)]
    lt = bpy.data.lights.new(name + '_l', 'POINT'); lt.energy = lt_e; lt.color = (1.0, 0.55, 0.2); lt.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(name + '_l', lt); S.collection.objects.link(lo); lo.parent = rt; lo.location = (0, 0, 0.12)
    return dict(root=rt, tongues=T_, embers=EM, light=lo, light_e=lt_e, rad=rad)


def fire_frame(F, t, level, height=0.22, wid=0.05):
    """flames at `level` (0 out .. 1 full); t should be the wrapped time so the loop seam matches"""
    for o, (x_, y_), hb, sd in F['tongues']:
        f_ = 0.75 + 0.25 * wob(t, 6.0, sd) + 0.12 * math.sin(t * 17 + sd)
        h_ = max(1e-4, height * hb * f_ * level); w_ = max(1e-4, wid * (0.8 + 0.3 * wob(t, 4.0, sd + 9)) * min(1.0, 0.3 + level))
        o.scale = (w_, w_, h_); o.location = (x_ * (0.6 + 0.4 * level), y_ * (0.6 + 0.4 * level), 0.0)
        o.rotation_euler = (0.25 * wob(t, 3.0, sd + 2), 0.25 * wob(t, 3.0, sd + 5), 0)
    for k, (o, ph, dx, dy) in enumerate(F['embers']):
        u = (t * 0.7 + ph) % 1.0
        o.location = (F['rad'] * dx + 0.04 * math.sin(u * 9 + k), F['rad'] * dy, 0.05 + 0.55 * u * level)
        o.scale = ((0.006 * (1 - u) * (level > 0.05)) + 1e-4,) * 3
    F['light'].data.energy = F['light_e'] * level * (0.8 + 0.25 * wob(t, 9.0, 3.0))


def pyre(name, parent, loc, s=1.0, seed=1):
    """a stake in a pile of sticks on a dirt patch: post about 0.5 tall at s = 1; returns dict root, post_top, base"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rr = random.Random(seed)
    prim('cylinder', name + '_dirt', M_DIRT, rt, loc=(0, 0, 0.004), vertices=40, radius=0.22, depth=0.008)
    prim('cylinder', name + '_post', M_POST, rt, loc=(0, 0.035, 0.26), vertices=12, radius=0.016, depth=0.52)
    for k in range(46):                                   # sticks leaning into the post
        a_ = 2 * math.pi * k / 46 + rr.uniform(-0.1, 0.1); r0 = rr.uniform(0.09, 0.15); top = rr.uniform(0.05, 0.12)
        p0 = (r0 * math.cos(a_), 0.035 + r0 * math.sin(a_), 0.006); p1 = (0.03 * math.cos(a_), 0.035 + 0.03 * math.sin(a_), top)
        tube(f'{name}_s{k}', [p0, p1], 0.005 + 0.003 * rr.random(), M_STICK, rt, seg=6)
    return dict(root=rt)


def ghost(name, parent, loc, s=1.0):
    """a see-through glowing ghost about 0.2 tall at s = 1: a round head, a wavy sheet hem, two dark eyes and a mouth"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prof = [(0.0, 0.2), (0.04, 0.198), (0.065, 0.18), (0.07, 0.15), (0.062, 0.1), (0.07, 0.05), (0.085, 0.0)]
    lathe(name + '_b', prof, 32, M_GHOST, rt)
    for sx in (-1, 1): prim('uv_sphere', f'{name}_e{sx}', M_HAT, rt, loc=(0.022 * sx, -0.062, 0.15), segments=10, ring_count=6, radius=1.0, scale=(0.011, 0.006, 0.016))
    prim('uv_sphere', name + '_m', M_HAT, rt, loc=(0, -0.066, 0.11), segments=10, ring_count=6, radius=1.0, scale=(0.012, 0.006, 0.018))
    for sx in (-1, 1): tube(f'{name}_a{sx}', [(0.06 * sx, 0, 0.12), (0.11 * sx, -0.03, 0.15), (0.13 * sx, -0.05, 0.19)], 0.014, M_GHOST, rt, seg=8)
    lt = bpy.data.lights.new(name + '_l', 'POINT'); lt.energy = 4.0; lt.color = (0.6, 0.85, 1.0); lt.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(name + '_l', lt); S.collection.objects.link(lo); lo.parent = rt; lo.location = (0, -0.1, 0.12)
    return rt


def gavel(name, parent, loc, s=1.0):
    """a judge's gavel lying on its block; returns the pivot (rotation y lifts the head)"""
    prim('cylinder', name + '_blk', M_WOODDK, parent, loc=loc, vertices=24, radius=0.05 * s, depth=0.02 * s)
    pv = empty(name + '_pv', parent, loc=(loc[0] + 0.12 * s, loc[1], loc[2] + 0.025 * s))
    tube(name + '_h', [(0, 0, 0), (-0.12 * s, 0, 0)], 0.008 * s, M_WOOD, pv, seg=10)
    o = prim('cylinder', name + '_hd', M_WOOD, pv, loc=(-0.12 * s, 0, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.022 * s, depth=0.08 * s)
    return pv


def stone(name, parent, r_, seed, m=None):
    rr = random.Random(seed)
    o = prim('ico_sphere', name, m or (M_STONE2 if seed % 2 else M_STONE3), parent, loc=(0, 0, -50), subdivisions=2, radius=1.0,
             scale=(r_ * rr.uniform(1.1, 1.4), r_ * rr.uniform(0.9, 1.15), r_ * rr.uniform(0.55, 0.75)))
    me = o.data
    for v in me.vertices: v.co *= 1.0 + 0.12 * mnoise.noise(v.co * 3.0 + Vector((seed, seed * 0.3, 0)))
    for p in me.polygons: p.use_smooth = False
    return o


def candle(name, parent, loc, s=1.0, m_fl=None, h=0.04):
    """a small candle h tall; returns its flame object (scale it to light it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_w', M_WAX, rt, loc=(0, 0, h / 2), vertices=12, radius=0.008, depth=h)
    f_ = flame_tongue(name + '_f', rt, m_fl or M_FLAMEY); f_.location = (0, 0, h + 0.002); f_.scale = (1e-4,) * 3
    return f_


def tree(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cylinder', name + '_tr', M_WOODDK, rt, loc=(0, 0, 0.03), vertices=8, radius=0.008, depth=0.06)
    for k, (z_, r_) in enumerate(((0.06, 0.05), (0.1, 0.038), (0.135, 0.025))): prim('cone', f'{name}_c{k}', M_PINE, rt, loc=(0, 0, z_), vertices=12, radius1=r_, radius2=0.0, depth=0.07)
    return rt


def meeting_house(name, parent, loc, s=1.0, rz=0.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_b', (0.2, 0.14, 0.1), (0, 0, 0.05), M_MEET, bv=0.004, parent=rt)
    o = prim('cylinder', name + '_r', M_ROOF, rt, loc=(0, 0, 0.1), rot=(0, R(90), 0), vertices=3, radius=0.1, depth=0.22); o.scale = (1.0, 0.85, 1.0)
    box(name + '_d', (0.035, 0.004, 0.06), (0, -0.071, 0.03), M_WOODDK, parent=rt)
    for sx in (-1, 1): box(f'{name}_w{sx}', (0.03, 0.004, 0.03), (0.06 * sx, -0.071, 0.06), M_LAMP, parent=rt)
    box(name + '_bt', (0.04, 0.04, 0.07), (0, 0, 0.17), M_MEET, parent=rt); prim('cone', name + '_sp', M_ROOF, rt, loc=(0, 0, 0.23), vertices=4, radius1=0.035, radius2=0.0, depth=0.06)
    return rt


def beard(name, fig, s):
    """an old man's white beard and hair on a figure() made at scale s (the figure root is `fig`)"""
    prim('uv_sphere', name + '_bd', M_BEARD, fig, loc=(0, -0.012, 0.096), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.008, 0.014))
    for sx in (-1, 1): prim('uv_sphere', f'{name}_hr{sx}', M_BEARD, fig, loc=(0.016 * sx, 0.002, 0.108), segments=10, ring_count=6, radius=1.0, scale=(0.005, 0.009, 0.008))
