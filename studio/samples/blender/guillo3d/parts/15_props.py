# ================================================================ props: the guillotine, little figures, a harpsichord, small helpers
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


GUP, GDOWN = 1.95, 0.62          # the blade's low corner: raised, and dropped through the lunette
LUN_Z, LUN_R = 0.78, 0.065
def guillotine(name, parent, loc, s, mw, mblade, miron, style='paris', groups=False):
    """the machine, about 2.5 tall at s = 1, front toward -y, base on z = 0.
    returns dict: root, blade (empty: its z is the blade's low corner), rope, pulley z, and the part groups (for building it up piece by piece)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    G = {k: empty(f'{name}_g{k}', rt) for k in ('base', 'posts', 'beam', 'lunette', 'bench', 'blade')}
    def g(k): return G[k]
    if style == 'paris':
        box(name + '_sf', (0.86, 0.16, 0.1), (0, 0.0, 0.05), mw, bv=0.008, parent=g('base'))
        for sx in (-1, 1): box(f'{name}_ss{sx}', (0.1, 1.16, 0.1), (0.33 * sx, 0.5, 0.05), mw, bv=0.008, parent=g('base'))
        box(name + '_sb', (0.86, 0.1, 0.1), (0, 1.03, 0.05), mw, bv=0.008, parent=g('base'))
    else:   # the old British ones stood on a stone platform
        box(name + '_st', (0.9, 0.9, 0.22), (0, 0.15, 0.11), M_STONE, bv=0.01, parent=g('base'))
    z0 = 0.1 if style == 'paris' else 0.22
    for sx in (-1, 1):
        box(f'{name}_up{sx}', (0.1, 0.12, 2.42 - z0), (0.22 * sx, 0.0, (2.42 + z0) / 2), mw, bv=0.008, parent=g('posts'))
        box(f'{name}_gr{sx}', (0.014, 0.05, 2.2 - z0), (0.166 * sx, 0.0, (2.2 + z0) / 2 + 0.05), miron, parent=g('posts'))
        beam_between(f'{name}_br{sx}', (0.22 * sx, 0.07, 1.45), (0.3 * sx, 0.72, z0), 0.07, 0.07, mw, g('posts'), 0.005)
        beam_between(f'{name}_ft{sx}', (0.27 * sx, 0.0, 0.48), (0.42 * sx, 0.0, z0), 0.06, 0.06, mw, g('posts'), 0.005)
        prim('cylinder', f'{name}_stp{sx}', miron, g('posts'), loc=(0.15 * sx, 0.0, GDOWN + 0.08), rot=(R(90), 0, 0), vertices=12, radius=0.018, depth=0.05)
    box(name + '_cb', (0.66, 0.16, 0.14), (0, 0, 2.42), mw, bv=0.008, parent=g('beam'))
    box(name + '_cc', (0.74, 0.2, 0.04), (0, 0, 2.51), mw, bv=0.006, parent=g('beam'))
    PZ = 2.33
    prim('cylinder', name + '_pl', miron, g('beam'), loc=(0, 0.0, PZ), rot=(0, R(90), 0), vertices=16, radius=0.03, depth=0.03)
    # the lunette: two notched boards just behind the blade's path
    slab_xz(name + '_lb', notch_pts(0.34, 0.16, LUN_R, True), 0.016, 0.06, mw, g('lunette')).location = (0, 0, LUN_Z - 0.16)
    slab_xz(name + '_lt', notch_pts(0.34, 0.15, LUN_R, False), 0.016, 0.06, mw, g('lunette')).location = (0, 0, LUN_Z)
    for sx in (-1, 1):
        for zz in (LUN_Z - 0.1, LUN_Z + 0.09): prim('uv_sphere', f'{name}_lbt{sx}{zz}', miron, g('lunette'), loc=(0.13 * sx, 0.012, zz), segments=10, ring_count=6, radius=0.009)
    if style == 'paris':
        box(name + '_bn', (0.3, 0.92, 0.05), (0, 0.62, 0.66), mw, bv=0.006, parent=g('bench'))
        for yy in (0.3, 0.95):
            for sx in (-1, 1): box(f'{name}_bl{yy}{sx}', (0.05, 0.05, 0.56), (0.11 * sx, yy, 0.37), mw, parent=g('bench'))
    # the blade: a slanted steel plate under a heavy iron weight; its empty sits on the blade's low corner line
    bl = empty(name + '_blade', g('blade'), loc=(0, 0, GUP))
    slab_xz(name + '_bp', [(-0.16, 0.0), (0.16, 0.13), (0.16, 0.2), (-0.16, 0.2)], -0.012, 0.012, mblade, bl)
    tube(name + '_be', [(-0.16, -0.006, 0.0), (0.16, -0.006, 0.13)], 0.0045, mblade, bl, seg=8)
    box(name + '_bw', (0.33, 0.07, 0.15), (0, 0.0, 0.27), miron, bv=0.008, parent=bl)
    for sx in (-1, 0, 1): prim('uv_sphere', f'{name}_bb{sx}', miron, bl, loc=(0.11 * sx, -0.014, 0.185), segments=10, ring_count=6, radius=0.011)
    for sx in (-1, 1): box(f'{name}_bg{sx}', (0.02, 0.04, 0.2), (0.165 * sx, 0.0, 0.25), miron, parent=bl)
    rope = tube(name + '_rp', [(0, 0, 0), (0, 0, 1)], 0.007, M_ROPE, g('blade'), seg=8)
    tube(name + '_rb', [(0, 0.03, PZ), (0, 0.09, PZ - 0.05), (-0.2, 0.1, 1.2), (-0.2, 0.09, 1.0)], 0.007, M_ROPE, g('beam'), seg=8)
    if style == 'paris':
        box(name + '_np', (0.3, 0.012, 0.06), (0, -0.087, 0.05), M_GILT, bv=0.003, parent=g('base'))
    return dict(root=rt, blade=bl, rope=rope, pz=PZ, groups=G)


def set_blade(D, z):
    """put the blade's low corner at z (machine units) and stretch the rope from the weight's top to the pulley"""
    D['blade'].location.z = z; top = z + 0.345; D['rope'].location = (0, 0.0, top); D['rope'].scale = (1, 1, max(1e-3, D['pz'] - 0.03 - top))


def harpsichord(name, parent, loc, s, rz=0.0):
    """a harpsichord, about 1 long at s = 1: keyboard at the front (-y), the curved bentside to the tail, lid up on the spine"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    out = [(0.0, 0.0), (0.4, 0.0), (0.4, 0.16)] + [(0.4 - 0.27 * u ** 1.4, 0.16 + 0.82 * u) for u in [k / 10 for k in range(1, 11)]] + [(0.0, 0.98)]
    out = [(x_ - 0.2, y_ - 0.45) for x_, y_ in out]
    slab_xy(name + '_cs', out, 0.38, 0.12, M_HARP, rt)
    slab_xy(name + '_sb', [(x_ * 0.95, y_ * 0.97) for x_, y_ in out], 0.495, 0.008, M_SOUND, rt)
    lid = empty(name + '_lp', rt, loc=(-0.2, 0, 0.5)); lid.rotation_euler = (0, R(-58), 0)
    slab_xy(name + '_ld', [(x_ + 0.2, y_) for x_, y_ in out], 0.0, 0.012, M_HARP, lid)
    box(name + '_ky', (0.34, 0.11, 0.02), (0, -0.48, 0.47), M_PORC, parent=rt)
    for k in range(9):
        if k in (2, 6): continue
        box(f'{name}_kb{k}', (0.016, 0.06, 0.012), (-0.15 + 0.037 * k, -0.465, 0.485), M_BLACK, parent=rt)
    box(name + '_kc', (0.4, 0.13, 0.05), (0, -0.48, 0.43), M_HARP, parent=rt)
    for px, py in ((-0.17, -0.38), (0.17, -0.38), (-0.17, 0.45), (0.02, 0.45)): tube(f'{name}_lg{px}{py}', [(px, py, 0.0), (px, py, 0.38)], 0.018, M_GILT, rt, seg=10)
    box(name + '_rl', (0.42, 0.016, 0.025), (0, -0.452, 0.495), M_GILT, parent=rt)
    return rt


def figure(name, kind, m, loc, s=1.0, parent=None, rz=0.0):
    """a painted museum figurine about 0.14 tall, base on z = 0, facing -y; m is the dress or coat.
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), doctor (black coat, white wig, no hat)"""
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
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_TROUS if kind != 'doctor' else M_STOCK, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        if kind == 'doctor':
            sph('_wg', (0, 0.004, 0.113), 1.0, M_WIG, (0.0192, 0.019, 0.016))
            for sx in (-1, 1): sph(f'_wc{sx}', (0.0165 * sx, 0.004, 0.1), 1.0, M_WIG, (0.006, 0.009, 0.006))
            box(name + '_cr', (0.012, 0.004, 0.012), (0, -0.019, 0.087), M_WHITE, parent=rt)
        else:
            hz = 0.12; hh = 0.042 if kind == 'official' else 0.024
            prim('cylinder', name + '_br', M_HAT, rt, loc=(0, 0, hz), vertices=24, radius=0.027, depth=0.004)
            prim('cylinder', name + '_cr', M_HAT, rt, loc=(0, 0, hz + hh / 2), vertices=24, radius=0.0155, depth=hh)
        if kind == 'official':
            lathe(name + '_ch', [(0.016, -0.0015), (0.019, -0.0015), (0.019, 0.0015), (0.016, 0.0015)], 20, M_GOLD, rt, loc=(0, -0.004, 0.084)).rotation_euler = (R(-28), 0, 0)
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
