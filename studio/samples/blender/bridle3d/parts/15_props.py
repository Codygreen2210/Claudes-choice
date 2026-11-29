# ================================================================ props: iron straps, the bridle, little figures, small helpers
def spline(pts, per=4):
    """Catmull-Rom through pts, per points per span"""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            u = k / per; out.append(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(P[-2]); return out


def strap(name, pts, out_fn, w, th, m, parent=None, bv=0.0012, per=1):
    """a flat iron strap along pts: width w across, thickness th along the outward normal out_fn(p)"""
    pts = spline(pts, per) if per > 1 else [Vector(p) for p in pts]; n = len(pts); rings = []
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        Nn = Vector(out_fn(pts[i])); Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
        p = pts[i]; rings.append([p + Bn * w / 2 + Nn * th / 2, p - Bn * w / 2 + Nn * th / 2, p - Bn * w / 2 - Nn * th / 2, p + Bn * w / 2 - Nn * th / 2])
    vs = [v for r in rings for v in r]; fs = []
    for i in range(n - 1):
        for k in range(4): k2 = (k + 1) % 4; fs.append((i * 4 + k, i * 4 + k2, (i + 1) * 4 + k2, (i + 1) * 4 + k))
    fs.append((3, 2, 1, 0)); fs.append(((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3))
    o = mesh(name, vs, fs, m, parent, smooth_=False)
    if bv: bevel(o, bv, 2)
    return o


def ellipse_pts(c, ra, rb, a0, a1, n, plane='xy'):
    """points on an ellipse arc round c (radius ra on the plane's first axis, rb on its second), angles a0..a1"""
    out = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n; u, v = ra * math.cos(a), rb * math.sin(a)
        out.append(Vector(c) + (Vector((u, v, 0)) if plane == 'xy' else Vector((0, u, v))))
    return out


def rivet(name, p, m, parent, r=0.0042):
    return prim('uv_sphere', name, m, parent, loc=tuple(p), segments=10, ring_count=6, radius=r)


# ---- the bridle, built round the display head (bust 'up' frame, before its scale); every strap point is pushed out to sit just off the skin
def fitter(bvh, c):
    def fit(pts, cc=None):
        out = []
        for p in pts:
            p = Vector(p); loc, nrm, idx, dist = bvh.find_nearest(p)
            if loc is not None and (p - loc).dot(nrm) < (cc or c): p = loc + nrm * (cc or c)
            out.append(p)
        # a light smoothing pass so the pushed points don't wobble
        return [out[0]] + [(out[i - 1] + out[i] * 2 + out[i + 1]) / 4 for i in range(1, len(out) - 1)] + [out[-1]] if len(out) > 2 else out
    return fit
BR_Z = 0.572; BR_CY = 0.0; BR_RX, BR_RY = 0.09, 0.118
def bridle(name, parent, m, mtongue, bvh):
    """returns dict: root, hinges (left, right), plate pivot, spike, lock, tongue"""
    fit = fitter(bvh, 0.0052); rt = empty(name, parent)
    ring_full = fit(ellipse_pts((0, BR_CY, BR_Z), BR_RX, BR_RY, -math.pi / 2, 3 * math.pi / 2, 96))
    front = ring_full[0]; back = ring_full[48]; BACK = back + Vector((0, 0.0, 0))
    # the fixed frame: the hoop over the top, the nose strap, the hinge knuckle at the back
    hoop = fit(ellipse_pts((0, BR_CY, BR_Z), BR_RY, 0.1, 0.0, math.pi, 32, plane='yz'))
    hoop = [Vector((0, back.y, back.z))] + hoop[1:-1] + [Vector((0, front.y, front.z))]
    strap(name + '_hoop', hoop, lambda p: Vector((0, p.y - BR_CY, p.z - BR_Z)), 0.02, 0.005, m, rt)
    nz = [front.z - 0.004 - 0.017 * k for k in range(7)]
    nose = fit([Vector((0, front.y, z_)) + Vector((0, -0.03, 0)) for z_ in nz], 0.0055)
    nose = [Vector((0, min(p.y, front.y), p.z)) for p in nose]
    # pull the strap tight to the face: for each height take the skin's front + clearance, never sinking back past it
    tight = []
    for z_ in nz:
        loc_ = None
        for yy in [front.y - 0.06 + 0.002 * k for k in range(60)]:
            l_, n_, i_, d_ = bvh.find_nearest(Vector((0, yy, z_)))
            if l_ is not None and (Vector((0, yy, z_)) - l_).dot(n_) < 0.0055: loc_ = yy; break
        tight.append(Vector((0, (loc_ if loc_ is not None else front.y) - 0.0, z_)))
    nose = [tight[0]] + [(tight[i - 1] + tight[i] * 2 + tight[i + 1]) / 4 for i in range(1, len(tight) - 1)] + [tight[-1]]
    nose[0] = Vector((0, front.y, front.z - 0.004))
    strap(name + '_nose', nose, lambda p: Vector((0, -1, 0.1)), 0.018, 0.005, m, rt, per=4)
    prim('cylinder', name + '_knk', m, rt, loc=tuple(back + Vector((0, 0.004, 0))), vertices=12, radius=0.0065, depth=0.034)
    rivet(name + '_rvt', hoop[len(hoop) // 2] + Vector((0, 0, 0.003)), m, rt)
    rivet(name + '_rvf', front + Vector((0, -0.003, 0)), m, rt)
    mouth_z = nose[-1].z; MOUTH = nose[-1]
    # the tongue plate on its stem, and the spike under it (pops in on 'spike')
    plate = empty(name + '_plate', rt, loc=(0, 0, mouth_z))
    box(name + '_pls', (0.012, 0.022, 0.004), (0, MOUTH.y + 0.011, 0.0), m, parent=plate)
    box(name + '_pl', (0.044, 0.05, 0.006), (0, MOUTH.y + 0.042, 0.0), M_LOCKIRON, bv=0.0015, parent=plate)
    spike = empty(name + '_spk', plate, loc=(0, MOUTH.y + 0.046, -0.002))
    prim('cone', name + '_spc', m, spike, loc=(0, 0, -0.006), rot=(math.pi, 0, 0), vertices=10, radius1=0.0045, radius2=0.0, depth=0.012)
    spike.scale = (1e-4,) * 3
    tongue = prim('uv_sphere', name + '_tg', mtongue, rt, loc=(0, MOUTH.y + 0.066, mouth_z - 0.0142), segments=24, ring_count=12, radius=1.0, scale=(0.023, 0.036, 0.0105))
    # the two side halves, hinged at the back: half the crown band each, and a cheek strap down to the chin
    hinges = []; chin = None
    for sx in (-1, 1):
        hg = empty(f'{name}_h{sx}', rt, loc=tuple(BACK))
        half = list(reversed(ring_full[:49])) if sx > 0 else ring_full[48:] + [ring_full[0]]
        half = [p for p in half if p.x * sx >= -1e-6]
        strap(f'{name}_ring{sx}', [p - BACK for p in half], lambda p: Vector((p.x, p.y + BACK.y - BR_CY, 0)), 0.022, 0.005, m, hg)
        side = min(half, key=lambda p: abs(p.y - (-0.03)) + (0 if p.x * sx > 0.05 else 1))
        cheek = fit([Vector((sx * x_, y_, z_)) for x_, y_, z_ in ((side.x * sx, side.y, side.z - 0.006), (0.095, -0.045, 0.52), (0.083, -0.06, 0.475), (0.062, -0.075, 0.432),
                                                                       (0.034, -0.088, 0.405), (0.006, -0.094, 0.395))])
        strap(f'{name}_chk{sx}', [p - BACK for p in cheek], lambda p: (p + BACK) - Vector((0, -0.03, 0.47)), 0.016, 0.005, m, hg, per=5)
        rivet(f'{name}_rvc{sx}', side - BACK + Vector((sx * 0.003, 0, 0)), m, hg)
        prim('cylinder', f'{name}_ey{sx}', m, hg, loc=tuple(cheek[-1] + Vector((sx * 0.002, -0.004, -0.003)) - BACK), rot=(0, R(90), 0), vertices=10, radius=0.006, depth=0.008)
        hinges.append(hg); chin = cheek[-1]
    # the padlock on the chin hasp
    lock = empty(name + '_lock', rt, loc=(0, chin.y - 0.006, chin.z - 0.011))
    tube(name + '_lks', [(-0.009, 0, 0.0), (-0.009, 0, 0.012), (0.0, 0, 0.019), (0.009, 0, 0.012), (0.009, 0, 0.0)], 0.0022, m, lock, seg=8)
    box(name + '_lkb', (0.026, 0.01, 0.022), (0, 0, -0.01), M_LOCKIRON, bv=0.003, parent=lock)
    prim('cylinder', name + '_lkh', M_BLACK, lock, loc=(0, -0.0052, -0.012), rot=(R(90), 0, 0), vertices=10, radius=0.0025, depth=0.002)
    lock.scale = (1e-4,) * 3
    l_, n_, i_, d_ = bvh.find_nearest(Vector((0, 0, 0.7))); print('normal check (should be +z):', tuple(round(c, 2) for c in n_))
    print('bridle: front', tuple(round(c, 4) for c in front), 'back', tuple(round(c, 4) for c in back), 'mouth', tuple(round(c, 4) for c in MOUTH), 'chin', tuple(round(c, 4) for c in chin))
    return dict(root=rt, hinges=hinges, plate=plate, spike=spike, lock=lock, tongue=tongue, mouth=MOUTH)


def mini_bridle(name, parent, m, z=0.114, r=0.0245):
    """a tiny bridle for a figure's head (a band, a hoop over the top, a nose strap): pops on as one piece"""
    rt = empty(name, parent, loc=(0, 0, z))
    lathe(name + '_b', [(r, -0.004), (r + 0.002, -0.004), (r + 0.002, 0.004), (r, 0.004)], 24, m, rt)
    tube(name + '_h', [(0, r * math.cos(a_), r * 0.9 * math.sin(a_)) for a_ in [k * math.pi / 10 for k in range(11)]], 0.0018, m, rt, seg=6)
    tube(name + '_n', [(0, -r - 0.001, 0.0), (0, -r - 0.004, -0.012), (0, -r + 0.002, -0.022)], 0.0018, m, rt, seg=6)
    rt.scale = (1e-4,) * 3
    return rt


def figure(name, kind, m, loc, s=1.0, parent=None, rz=0.0):
    """a painted museum figurine about 0.14 tall, base on z = 0, facing -y; m is the dress or coat.
    kind: lady (long dress, apron, white cap), man (coat, hat), official (red coat, gold chain, tall hat), beadle (blue coat, staff)"""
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
        for sx in (-1, 1): tube(f'{name}_lg{sx}', [(0.009 * sx, 0, 0.0), (0.009 * sx, 0, 0.045)], 0.0075, M_TROUS, rt, seg=8)
        for sx in (-1, 1): box(f'{name}_sh{sx}', (0.012, 0.022, 0.006), (0.009 * sx, -0.004, 0.003), M_HAT, parent=rt)
        lathe(name + '_ct', [(0.0, 0.035), (0.024, 0.035), (0.02, 0.06), (0.019, 0.085), (0.013, 0.093), (0.0, 0.094)], 24, coat, rt)
        for sx in (-1, 1): tube(f'{name}_ar{sx}', [(0.021 * sx, 0.0, 0.088), (0.026 * sx, -0.002, 0.065), (0.023 * sx, -0.006, 0.047)], 0.0058, coat, rt, seg=8)
        sph('_h', (0, 0, 0.108), 0.0175, M_SKIN)
        for sx in (-1, 1): sph(f'_e{sx}', (0.0065 * sx, -0.0162, 0.11), 0.0026, M_HAT)
        hz = 0.12; hh = 0.042 if kind == 'official' else 0.024
        prim('cylinder', name + '_br', M_HAT, rt, loc=(0, 0, hz), vertices=24, radius=0.027, depth=0.004)
        prim('cylinder', name + '_cr', M_HAT, rt, loc=(0, 0, hz + hh / 2), vertices=24, radius=0.0155, depth=hh)
        if kind == 'official':
            lathe(name + '_ch', [(0.016, -0.0015), (0.019, -0.0015), (0.019, 0.0015), (0.016, 0.0015)], 20, M_GOLD, rt, loc=(0, -0.004, 0.084)).rotation_euler = (R(-28), 0, 0)
        if kind == 'beadle':
            tube(name + '_st', [(0.03, -0.006, 0.0), (0.03, -0.006, 0.16)], 0.0028, M_WOODDK, rt, seg=6)
            prim('uv_sphere', name + '_sk', M_BRASS, rt, loc=(0.03, -0.006, 0.163), segments=10, ring_count=6, radius=0.006)
    return rt


def bubble(name, loc, body, size, w, h, parent=None, rz=0.0, tail=-1):
    """a speech bubble card standing up, text on its -y face; pops in by scale"""
    rt = empty(name, parent or HALL, loc=loc); rt.rotation_euler = (0, 0, rz)
    box(name + '_c', (w, 0.006, h), (0, 0, 0), M_BUBBLE, bv=min(w, h) * 0.3, parent=rt)
    prim('cone', name + '_t', M_BUBBLE, rt, loc=(tail * w * 0.25, 0, -h / 2 - 0.012), rot=(0, R(tail * 25), 0), vertices=4, radius1=0.012, radius2=0.0, depth=0.03).rotation_euler = (math.pi, R(-tail * 20), 0)
    text3d(name + '_x', body, size, (0, -0.005, 0), (R(90), 0, 0), M_INK, rt, extrude=0.0008)
    rt.scale = (1e-4,) * 3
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
