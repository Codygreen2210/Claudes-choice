# ================================================================ props: false teeth, a tooth, figures, a hippo, a bust, a bottle, a wallet, small helpers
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
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), doctor (black coat, white wig, no hat), gw (Washington: a doctor with a black hair bow),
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
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_STOCK if kind in ('doctor', 'gw') else M_TROUS, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_PALE if kind == 'vampire' else M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        if kind in ('doctor', 'gw'):
            sph('_wg', (0, 0.004, 0.113), 1.0, M_WIG, (0.0192, 0.019, 0.016))
            if kind == 'gw':                                                        # Washington: the tied-back hair with a black bow
                sph('_pt', (0, 0.019, 0.102), 1.0, M_WIG, (0.006, 0.007, 0.012))
                for sx in (-1, 1): sph(f'_bw{sx}', (0.005 * sx, 0.022, 0.1), 1.0, M_HAT, (0.005, 0.003, 0.004))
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

