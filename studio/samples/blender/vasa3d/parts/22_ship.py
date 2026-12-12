# ================================================================ Vasa: a lofted hull (tall, tumbling home, narrow below the water), two rows of gunports a side
# with red lids and bronze guns (48 on the two gun decks), stepped decks, three masts and a bowsprit, the four sails she set that day, shrouds
# and stays, the gilded stern and the lion at the bow. Ship space: +X bow, +Y port side, z = 0 the waterline. Everything hangs off SHIP.
SHIP = empty('SHIP')
HL = 24.0; BH = 5.85                                   # half length of the hull body (48 m), half beam (11.7 m)
def _u(x): return clamp((x + HL) / (2 * HL), 0.0, 1.0)
def plan(u):
    p = 0.74 + 0.26 * smooth(0.0, 0.3, u)
    if u > 0.55: p *= max(0.0, math.cos(min(1.0, (u - 0.55) / 0.45) * math.pi / 2)) ** 0.75
    return p
def keel_z(u): return -4.8 + 2.4 * smooth(0.78, 1.0, u) ** 1.4 + 0.5 * smooth(0.12, 0.0, u)
def top_z(u): return 7.0 + 7.0 * (1 - smooth(0.0, 0.32, u)) + 2.4 * smooth(0.8, 1.0, u) ** 1.5
def half_w(x, z):
    u = _u(x); p = plan(u); k = keel_z(u)
    if z >= 0: return max(0.14, BH * p * (1 - 0.022 * z))
    zz = clamp(z / k, 0, 1)
    e = lerp(1.05, 2.3, smooth(0.0, 0.32, u)) if u < 0.5 else lerp(2.3, 1.3, smooth(0.6, 1.0, u))     # the run aft and the entry forward are V-shaped
    run = lerp(0.62, 1.0, smooth(0.0, 0.28, u))                                                      # and the stern pinches in under the transom
    return max(0.14, BH * p * lerp(1.0, run, zz ** 0.6) * max(0.0, 1 - zz ** e) ** 0.55)
def hull_pt(x, z, side):
    return V3(x, side * half_w(x, z), z)
def hull_normal(x, z, side):
    e = 0.05; p0 = hull_pt(x, z, side); dx = hull_pt(x + e, z, side) - hull_pt(x - e, z, side); dz = hull_pt(x, z + e, side) - hull_pt(x, z - e, side)
    n = dx.cross(dz).normalized()
    return n if n.y * side > 0 else -n
# ---------------------------------------------------------------- hull skin
NX, NZ = 72, 26
_vs = []; _fs = []
for i in range(NX + 1):
    x = -HL + 2 * HL * i / NX; u = _u(x); k = keel_z(u); tp = top_z(u)
    ring = []
    for j in range(NZ + 1):
        z = tp - (tp - k) * (j / NZ) ** 1.15
        ring.append((x, half_w(x, z), z))
    ring += [(x, -y, z) for (x, y, z) in reversed(ring)]
    _vs += ring
RN = 2 * (NZ + 1)
for i in range(NX):
    for j in range(RN - 1): _fs.append((i * RN + j, i * RN + j + 1, (i + 1) * RN + j + 1, (i + 1) * RN + j))
_fs.append(tuple(range(RN)))                                     # the flat stern (transom)
_fs.append(tuple(NX * RN + j for j in range(RN))[::-1])          # the stem closes
M_HULL = pbr('ph:dark_wooden_planks', 0.42, 'hull', tint=(1.15, 0.92, 0.7), rough_add=0.1)
_nt = M_HULL.node_tree; _b = _nt.nodes['Principled BSDF']
# above the main wale the sides were painted red; a gilded band along the wale
_tc = _nt.nodes.new('ShaderNodeTexCoord'); _sx = _nt.nodes.new('ShaderNodeSeparateXYZ'); _nt.links.new(_tc.outputs['Object'], _sx.inputs[0])
_red = math_(_nt, 'GREATER_THAN', _sx.outputs['Z'], 4.9); _band = math_(_nt, 'MULTIPLY', math_(_nt, 'GREATER_THAN', _sx.outputs['Z'], 2.55), math_(_nt, 'LESS_THAN', _sx.outputs['Z'], 2.85))
_wood = base_col_socket(M_HULL)
_m1 = _nt.nodes.new('ShaderNodeMix'); _m1.data_type = 'RGBA'; _m1.blend_type = 'MULTIPLY'; _nt.links.new(_red, _m1.inputs['Factor']); _nt.links.new(_wood, _m1.inputs['A']); _m1.inputs['B'].default_value = (1.5, 0.42, 0.3, 1)
_m2 = _nt.nodes.new('ShaderNodeMix'); _m2.data_type = 'RGBA'; _nt.links.new(_band, _m2.inputs['Factor']); _nt.links.new(_m1.outputs['Result'], _m2.inputs['A']); _m2.inputs['B'].default_value = (0.75, 0.52, 0.18, 1)
_nt.links.new(_m2.outputs['Result'], _b.inputs['Base Color'])
# x-ray: the skin thins to a ghost so the gun decks show (object property xr 0..1); a hint of it stays at the edges
def xray(m, keep=0.12):
    nt = m.node_tree; out = nt.nodes['Material Output']; b = nt.nodes['Principled BSDF']
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    tc = nt.nodes.new('ShaderNodeTexCoord'); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sz.inputs[0])
    above = math_(nt, 'GREATER_THAN', sz.outputs['Z'], 0.15)          # only the upper works go ghostly: the narrow bottom stays solid
    f = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', objattr(nt, 'xr'), above), math_(nt, 'SUBTRACT', 1.0 - keep, math_(nt, 'MULTIPLY', lw.outputs['Facing'], 0.25)))
    nt.links.new(f, mx.inputs['Fac']); nt.links.new(b.outputs['BSDF'], mx.inputs[1]); nt.links.new(tr.outputs['BSDF'], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m
xray(M_HULL)
HULL = mesh('hull', _vs, _fs, M_HULL, SHIP)
_sd = HULL.modifiers.new('thick', 'SOLIDIFY'); _sd.thickness = 0.18; _sd.offset = -1
XR_OBJS = [HULL]
# ---------------------------------------------------------------- decks: lower and upper gun decks (seen in x-ray), the weather decks stepped up aft
M_DECK = pbr('ph:old_wood_floor', 0.3, 'deck', tint=(0.82, 0.72, 0.6))
def deck(name, z, x0, x1, inset=0.25, m=M_DECK):
    vs = []; fs = []; n = max(2, int((x1 - x0) / 1.2))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; w = half_w(x, z) - inset
        vs += [(x, -w, z), (x, w, z)]
    for i in range(n): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    o = mesh(name, vs, fs, m, SHIP, smooth_=False); sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.2; return o
GUNDECK_LO = deck('deck_lo', 0.55, -20.0, 20.5); GUNDECK_HI = deck('deck_hi', 3.05, -21.0, 21.0)
DECK_MAIN = deck('deck_main', 5.9, -9.0, 22.4); DECK_QTR = deck('deck_qtr', 8.6, -17.5, -8.8); DECK_POOP = deck('deck_poop', 11.4, -23.6, -17.3)
INTERIOR = [GUNDECK_LO, GUNDECK_HI]
# ---------------------------------------------------------------- gunports, lids, guns. 12 a side on each gun deck (48 heavy guns)
M_PORT = mat('porthole', (0.012, 0.01, 0.008), 0.9)
M_LID = noisy(mat('lid', (0.48, 0.05, 0.035), 0.6), 4.0, 0.2, 0.05)
M_BRONZE = mat('bronze', (0.62, 0.42, 0.2), 0.32, 1.0)
_bn = M_BRONZE.node_tree; _bb = _bn.nodes['Principled BSDF']; _bb.inputs['Emission Color'].default_value = (1.0, 0.45, 0.12, 1)
_bn.links.new(math_(_bn, 'MULTIPLY', objattr(_bn, 'glow'), 2.6), _bb.inputs['Emission Strength'])
M_CARR = pbr('ph:rough_wood', 0.8, 'carriage', tint=(0.5, 0.36, 0.25))
def _frame_at(x, z, side):
    p = hull_pt(x, z, side); n = hull_normal(x, z, side); up = V3(0, 0, 1); ax = up.cross(n).normalized(); up2 = n.cross(ax).normalized()
    M = Matrix((ax, n, up2)).transposed().to_4x4(); M.translation = p; return M       # local x along the hull, y out, z up the side
_barrel_prof = [(0.0, 0.0), (0.2, 0.0), (0.24, 0.12), (0.22, 0.4), (0.19, 1.6), (0.15, 2.7), (0.17, 2.85), (0.17, 3.0), (0.12, 3.0), (0.12, 2.9), (0.0, 2.9)]
BARREL_ME = lathe('barrel_src', _barrel_prof, 20, M_BRONZE).data; bpy.data.objects.remove(bpy.data.objects['barrel_src'])
PORTS = []                                             # dicts: side, row, x, lid object, gun, matrix
for row, (zc, xs) in enumerate(((1.35, np.linspace(-15.5, 17.0, 12)), (3.85, np.linspace(-14.2, 18.3, 12)))):
    for side in (-1, 1):
        for x in xs:
            Mf = _frame_at(float(x), zc, side)
            hole = box(f'port{row}{side}{x:.0f}', (0.62, 0.5, 0.62), (0, 0, 0), M_PORT, parent=SHIP); hole.matrix_parent_inverse = Matrix()
            hole.matrix_basis = Mf @ Matrix.Translation((0, -0.2, 0))
            hinge = empty(f'hinge{row}{side}{x:.0f}', SHIP); hinge.matrix_basis = Mf @ Matrix.Translation((0, 0.08, 0.33))
            lid = box(f'lid{row}{side}{x:.0f}', (0.7, 0.08, 0.7), (0, 0, -0.35), M_LID, parent=hinge)
            gun = bpy.data.objects.new(f'gun{row}{side}{x:.0f}', BARREL_ME); S.collection.objects.link(gun); gun.parent = SHIP
            gun.matrix_basis = Mf @ Matrix.Translation((0, 0.55, -0.12)) @ Matrix.Rotation(R(90), 4, 'X')     # muzzle out along +y (the hull normal)
            gun['glow'] = 0.0
            carr = box(f'carr{row}{side}{x:.0f}', (0.75, 1.5, 0.55), (0, 0, 0), M_CARR, parent=SHIP); carr.matrix_basis = Mf @ Matrix.Translation((0, -1.6, -0.62))
            PORTS.append(dict(side=side, row=row, x=float(x), z=zc, hinge=hinge, lid=lid, gun=gun, carr=carr, hole=hole, M=Mf))
GUNS = [p['gun'] for p in PORTS]; CARRS = [p['carr'] for p in PORTS]
def lids_open(k_lo, k_hi=None):
    k_hi = k_lo if k_hi is None else k_hi
    for p in PORTS:
        k = k_lo if p['row'] == 0 else k_hi
        p['hinge'].matrix_basis = p['M'] @ Matrix.Translation((0, 0.08, 0.33)) @ Matrix.Rotation(R(100) * k, 4, 'X')
lids_open(0.0)
# ---------------------------------------------------------------- the gilded stern, galleries, lanterns; the beakhead and the leaping lion
M_CARVE = pbr('ph:carved_wooden_plate', 1.6, 'carving', tint=(1.25, 0.88, 0.42), coord='Object')
_cb = M_CARVE.node_tree.nodes['Principled BSDF']; _cb.inputs['Metallic'].default_value = 0.65
_sv = []; _sf = []
for j in range(12):
    z = 3.0 + 11.2 * j / 11; w = half_w(-HL, z) - 0.05
    _sv += [(-HL - 0.12, -w, z), (-HL - 0.12, w, z)]
for j in range(11): _sf.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
STERN = mesh('stern', _sv, _sf, M_CARVE, SHIP, smooth_=False)
for k_, zz in enumerate((7.2, 10.2)):
    box(f'gallery{k_}', (1.4, 2 * half_w(-HL, zz) - 1.2, 0.35), (-HL - 0.75, 0, zz - 1.0), M_CARVE, parent=SHIP)
    for j_ in range(5):
        box(f'swin{k_}{j_}', (0.12, 0.8, 1.2), (-HL - 0.15, -2.6 + j_ * 1.3, zz), M_PORT, parent=SHIP)
# the king's arms in a gilded oval, a crown over them, carved figures down both edges of the stern, round turrets at the corners
M_RED = noisy(mat('stern_red', (0.42, 0.04, 0.03), 0.5), 3.0, 0.2, 0.05)
ARMS = prim('cylinder', 'arms', M_CARVE, SHIP, loc=(-HL - 0.3, 0, 8.6), rot=(0, R(90), 0), scale=(1.0, 0.7, 1.0), vertices=32, radius=2.0, depth=0.3)
prim('cylinder', 'arms_in', M_RED, SHIP, loc=(-HL - 0.47, 0, 8.6), rot=(0, R(90), 0), scale=(1.0, 0.7, 1.0), vertices=32, radius=1.45, depth=0.1)
for k_, zz in enumerate((8.0, 9.2)):
    prim('cylinder', f'arms_bar{k_}', M_CARVE, SHIP, loc=(-HL - 0.55, 0, zz), rot=(0, R(90), 0), scale=(0.25, 2.2, 1.0), vertices=12, radius=0.6, depth=0.1)
prim('cylinder', 'crown_band', M_CARVE, SHIP, loc=(-HL - 0.4, 0, 11.3), vertices=20, radius=0.9, depth=0.5)
for k_ in range(5):
    a_ = -0.7 + 0.35 * k_; prim('cone', f'crown_pt{k_}', M_CARVE, SHIP, loc=(-HL - 0.4, a_, 11.85), vertices=8, radius1=0.16, radius2=0.0, depth=0.6)
for side in (-1, 1):
    for k_ in range(6):
        zz = 3.6 + 1.7 * k_; w = half_w(-HL, zz)
        prim('uv_sphere', f'figure{side}{k_}', M_CARVE, SHIP, loc=(-HL - 0.35, side * (w - 0.45), zz), scale=(0.35, 0.32, 0.8), segments=12, ring_count=8, radius=1.0)
        prim('uv_sphere', f'fighead{side}{k_}', M_CARVE, SHIP, loc=(-HL - 0.4, side * (w - 0.45), zz + 0.95), segments=10, ring_count=6, radius=0.24)
    prim('cylinder', f'turret{side}', M_CARVE, SHIP, loc=(-HL + 1.2, side * (half_w(-HL + 1.2, 9.0) + 0.5), 9.0), vertices=16, radius=0.9, depth=6.0)
    prim('cone', f'turret_cap{side}', M_CARVE, SHIP, loc=(-HL + 1.2, side * (half_w(-HL + 1.2, 9.0) + 0.5), 12.6), vertices=16, radius1=1.0, radius2=0.1, depth=1.2)
M_LANT = mat('lantern', (0.95, 0.72, 0.3), 0.3, 1.0)
RUDDER = box('rudder', (0.9, 0.42, 9.6), (-HL - 0.55, 0, -0.4), M_HULL, parent=SHIP)
for s_ in (-1, 1):
    prim('uv_sphere', f'lantern{s_}', M_LANT, SHIP, loc=(-HL - 0.6, s_ * 2.8, 15.2), segments=12, ring_count=8, radius=0.55)
BEAK = mesh('beak', [(22.0, -1.2, 3.2), (22.0, 1.2, 3.2), (31.0, 0, 4.6), (22.0, -1.0, 6.4), (22.0, 1.0, 6.4), (31.0, 0, 6.0)],
            [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], M_HULL, SHIP, smooth_=False)
LION = []
for k_, (cx, cz, rx, rz) in enumerate(((31.8, 6.3, 1.6, 0.7), (33.2, 7.0, 0.75, 0.7), (30.4, 5.7, 0.9, 0.45))):
    LION.append(prim('uv_sphere', f'lion{k_}', M_CARVE, SHIP, loc=(cx, 0, cz), scale=(rx, 0.55, rz), segments=16, ring_count=10, radius=1.0))
# ---------------------------------------------------------------- masts, tops, yards, bowsprit
M_SPAR = pbr('ph:rough_wood', 0.6, 'spar', tint=(0.55, 0.42, 0.3))
def spar(name, p0, p1, r0, r1, parent=SHIP):
    return tube(name, [p0, p1], lambda s: lerp(r0, r1, s), M_SPAR, parent, seg=12)
MASTS = {}
for nm, mx_, h1_, h2_, top_ in (('fore', 13.5, 31.0, 41.0, 19.0), ('main', 1.0, 36.0, 49.0, 22.0), ('mizzen', -13.5, 24.0, 31.0, 16.0)):
    spar(nm + '_lower', (mx_, 0, 0.5), (mx_, 0, h1_), 0.55 if nm != 'mizzen' else 0.38, 0.38 if nm != 'mizzen' else 0.26)
    spar(nm + '_top', (mx_, 0, top_ - 1.0), (mx_, 0, h2_), 0.3 if nm != 'mizzen' else 0.2, 0.12)
    disk = prim('cylinder', nm + '_platform', M_SPAR, SHIP, loc=(mx_ - 0.4, 0, top_), vertices=20, radius=2.1 if nm != 'mizzen' else 1.5, depth=0.35)
    MASTS[nm] = dict(x=mx_, top=top_, h2=h2_)
spar('bowsprit', (22.0, 0, 5.8), (41.0, 0, 13.5), 0.45, 0.2)
YARDS = {}
def yard(name, cx, z, half, r=0.32):
    YARDS[name] = dict(x=cx, z=z, half=half); return spar('yard_' + name, (cx + 0.6, -half, z), (cx + 0.6, half, z), r, r * 0.8)
yard('fore_course', 13.5, 17.5, 10.0); yard('fore_top', 13.5, 29.0, 6.8, 0.24)
yard('main_course', 1.0, 20.5, 12.0); yard('main_top', 1.0, 33.5, 8.0, 0.26)
LATEEN = spar('yard_mizzen', (-7.0, 0, 9.5), (-21.5, 0, 26.0), 0.26, 0.16)
# ---------------------------------------------------------------- sails: a cloth grid under each yard, set (0 = furled up on the yard) and bulging with the wind
M_SAIL = pbr('ph:hessian_230', 0.35, 'sail', tint=(1.45, 1.38, 1.22), rough_add=0.2, bump=0.6)
_sl = M_SAIL.node_tree.nodes['Principled BSDF']; _sl.inputs['Subsurface Weight'].default_value = 0.0
_sl.inputs['Transmission Weight'].default_value = 0.0
SAILS = {}
def make_sail(name, kind, **kw):
    nu, nv = 12, 10; vs = [(0, 0, 0)] * ((nu + 1) * (nv + 1)); fs = []
    for i in range(nv):
        for j in range(nu): fs.append((i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j))
    o = mesh('sail_' + name, vs, fs, M_SAIL, SHIP); sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.03; subsurf(o, 1)
    SAILS[name] = dict(o=o, kind=kind, nu=nu, nv=nv, **kw); return o
make_sail('fore_course', 'square', yard='fore_course', drop=11.5, foot=1.08)
make_sail('fore_top', 'square', yard='fore_top', drop=10.0, foot=1.35)
make_sail('main_top', 'square', yard='main_top', drop=11.5, foot=1.35)
make_sail('mizzen', 'lateen', a=V3(-7.4, 0, 10.0), b=V3(-21.0, 0, 25.4), foot=V3(-16.5, 0, 9.0))
def sails_set(k_set, bulge, heel_wind=0.0, t=0.0):
    """k_set 0..1 lets the sail fall from the yard; bulge is how full the wind pushes it (toward +x)"""
    for nm, s_ in SAILS.items():
        o = s_['o']; nu, nv = s_['nu'], s_['nv']; vs = o.data.vertices
        if s_['kind'] == 'square':
            y_ = YARDS[s_['yard']]; drop = s_['drop'] * lerp(0.05, 1.0, k_set); hw0 = y_['half'] * 0.92; hw1 = min(y_['half'] * s_['foot'], y_['half'] + 1.5)
            for i in range(nv + 1):
                v = i / nv
                for j in range(nu + 1):
                    u = j / nu; w = lerp(hw0, hw1, v); yy = lerp(-w, w, u); zz = y_['z'] - 0.35 - drop * v
                    bx = bulge * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 1.15)) * (0.4 + 0.6 * k_set) + 0.12 * k_set * math.sin(t * 2.1 + u * 3 + v * 2) * bulge
                    vs[i * (nu + 1) + j].co = (y_['x'] + 0.95 + bx * 2.4, yy, zz)
        else:
            A_, B2, F_ = s_['a'], s_['b'], s_['foot']; kk = lerp(0.05, 1.0, k_set)
            for i in range(nv + 1):
                v = i / nv
                for j in range(nu + 1):
                    u = j / nu; top = A_.lerp(B2, u); bot = A_.lerp(F_, u) if u < 1e-6 else A_.lerp(F_, 1).lerp(top, 1 - u)
                    p = top.lerp(A_.lerp(F_, u), v * kk)
                    p = p + V3(0, bulge * 1.6 * math.sin(math.pi * u) * math.sin(math.pi * v) * kk, 0)
                    vs[i * (nu + 1) + j].co = p
        o.data.update()
sails_set(0.0, 0.0)
# ---------------------------------------------------------------- shrouds and stays (tarred rope)
M_ROPE = mat('rope', (0.045, 0.035, 0.025), 0.8)
ROPES = []
for nm, m_ in MASTS.items():
    for side in (-1, 1):
        for k_ in range(5):
            x0 = m_['x'] - 1.6 + k_ * 1.0; z0 = top_z(_u(x0)) - 0.4; y0 = side * (half_w(x0, z0) + 0.45)
            ROPES.append(tube(f'shroud_{nm}{side}{k_}', [(x0, y0, z0), (m_['x'] - 0.3, side * 1.6, m_['top'])], 0.035, M_ROPE, SHIP, seg=5, caps=False))
        ROPES.append(tube(f'topshroud_{nm}{side}', [(m_['x'] - 0.4, side * 1.9, m_['top'] + 0.2), (m_['x'], side * 0.35, m_['h2'] - 1.5)], 0.03, M_ROPE, SHIP, seg=5, caps=False))
for a_, b_ in (((1.0, 0, 35.5), (13.5, 0, 6.5)), ((13.5, 0, 30.5), (30.0, 0, 11.0)), ((-13.5, 0, 23.0), (1.0, 0, 9.0)), ((1.0, 0, 47.0), (13.5, 0, 40.0)), ((13.5, 0, 40.0), (39.0, 0, 13.0))):
    ROPES.append(tube('stay', [a_, b_], 0.05, M_ROPE, SHIP, seg=5, caps=False))
# ---------------------------------------------------------------- the ensign at the stern (blue with a yellow cross) and a long pennant on the main
M_FLAG = bpy.data.materials.new('flag'); M_FLAG.use_nodes = True; _fn = M_FLAG.node_tree; _fb = _fn.nodes['Principled BSDF']
_ftc = _fn.nodes.new('ShaderNodeTexCoord'); _fsx = _fn.nodes.new('ShaderNodeSeparateXYZ'); _fn.links.new(_ftc.outputs['UV'], _fsx.inputs[0])
_cu = math_(_fn, 'LESS_THAN', math_(_fn, 'ABSOLUTE', math_(_fn, 'SUBTRACT', _fsx.outputs['X'], 0.36)), 0.07)
_cv = math_(_fn, 'LESS_THAN', math_(_fn, 'ABSOLUTE', math_(_fn, 'SUBTRACT', _fsx.outputs['Y'], 0.5)), 0.1)
_cr = math_(_fn, 'MAXIMUM', _cu, _cv); _fmx = _fn.nodes.new('ShaderNodeMix'); _fmx.data_type = 'RGBA'; _fn.links.new(_cr, _fmx.inputs['Factor'])
_fmx.inputs['A'].default_value = (0.02, 0.14, 0.42, 1); _fmx.inputs['B'].default_value = (0.95, 0.72, 0.05, 1); _fn.links.new(_fmx.outputs['Result'], _fb.inputs['Base Color'])
_fb.inputs['Roughness'].default_value = 0.8
spar('flagstaff', (-HL - 0.3, 0, 13.0), (-HL - 1.6, 0, 21.0), 0.12, 0.08)
def flag_mesh(name, w, h, nu=14, nv=8):
    vs = []; fs = []; uvs = []
    for i in range(nv + 1):
        for j in range(nu + 1): vs.append((0, 0, 0)); uvs.append((j / nu, i / nv))
    for i in range(nv):
        for j in range(nu): fs.append((i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j))
    o = mesh(name, vs, fs, M_FLAG, SHIP); uvl = o.data.uv_layers.new();
    for p_ in o.data.polygons:
        for li in p_.loop_indices: uvl.data[li].uv = uvs[o.data.loops[li].vertex_index]
    o['w'] = w; o['h'] = h; o['nu'] = nu; o['nv'] = nv; sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.02; return o
FLAG = flag_mesh('ensign', 6.0, 3.6)
def flag_set(t, wind=1.0):
    o = FLAG; nu, nv = o['nu'], o['nv']; w, h = o['w'], o['h']; base = V3(-HL - 1.55, 0, 20.6)
    for i in range(nv + 1):
        for j in range(nu + 1):
            u = j / nu; v = i / nv; ph = t * 5.0 - u * 6.0
            o.data.vertices[i * (nu + 1) + j].co = base + V3(-u * w * 0.98, (0.35 * u * math.sin(ph) + 0.12 * math.sin(ph * 1.7 + v * 2)) * wind, -h * (1 - v) + 0.0 * u)
    o.data.update()
flag_set(0.0)
# ---------------------------------------------------------------- odds and ends on deck: hatch gratings, the capstan, the ship's bell frame
for k_, (x_, w_) in enumerate(((7.0, 2.6), (-3.5, 2.2), (16.0, 1.8))):
    box(f'hatch{k_}', (w_, 2.4, 0.4), (x_, 0, 6.15), M_CARR, parent=SHIP)
prim('cylinder', 'capstan', M_CARR, SHIP, loc=(-6.0, 0, 6.6), vertices=16, radius=0.8, depth=1.3)
SHIP_ALL = [o for o in S.objects if o.parent == SHIP or (o.parent and o.parent.parent == SHIP)]
for o in SHIP_ALL: o['xr'] = 0.0
# where the weight sits: a glowing ball that climbs as the guns light up (line 2)
CG = prim('uv_sphere', 'cg', emis('cg', (1.0, 0.15, 0.08), 6.0), SHIP, loc=(0, 0, -1.0), segments=20, ring_count=12, radius=0.7); CG.hide_render = True
