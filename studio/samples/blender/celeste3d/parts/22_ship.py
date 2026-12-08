# ================================================================ the Mary Celeste: a two-masted brigantine, 103 ft, 282 tons, refitted in New York in 1872.
# Ship space: x forward (bow +), y to port, z up, origin on the waterline amidships. Everything aboard is parented to SHIP.
# As found (Deveau, Wright; the Gibraltar inquiry): jib and fore-topmast staysail set, foresail and upper fore-topsail gone, the lower fore-topsail
# hanging loose, the main staysail lying on the forward house, everything else furled; fore and lazarette hatches open with their covers on deck,
# the main hatch secure; the yawl gone from across the main hatch; the binnacle knocked out of place, its glass broken; ropes hanging over the sides.
SHIP_OBJS = []
def ship(o): SHIP_OBJS.append(o); return o
def deck_z(x): return 1.55 + 0.62 * (max(0.0, x) / SHIP_X1) ** 2 + 0.38 * (max(0.0, -x) / -SHIP_X0) ** 2
def hb(x):
    if x >= 0: return SHIP_HB * max(0.0, 1 - (x / SHIP_X1) ** 2.3) ** 0.6
    return SHIP_HB * (1 - 0.38 * (-x / -SHIP_X0) ** 2.6)
def keel_z(x):
    if x > 11.0: return lerp(-3.2, -0.9, ((x - 11.0) / (SHIP_X1 - 11.0)) ** 1.6)
    if x < -10.5: return lerp(-3.2, -0.3, ((-x - 10.5) / (-SHIP_X0 - 10.5)) ** 1.5)
    return -3.2
BUL = 0.95                                               # bulwark height above the deck
HULL_T = 0.17                                            # hull / bulwark thickness

# ---- materials
def ship_paint():
    m = bpy.data.materials.new('hullpaint'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    p_ = sepz(nt, coord(nt, 'Object'))
    seam = nt.nodes.new('ShaderNodeTexWave'); seam.wave_type = 'BANDS'; seam.bands_direction = 'Z'; seam.inputs['Scale'].default_value = 0.0
    zz = math_(nt, 'MULTIPLY', p_.outputs['Z'], 5.4)                    # planks ~0.185 m
    band = math_(nt, 'POWER', math_(nt, 'ABSOLUTE', math_(nt, 'SINE', math_(nt, 'MULTIPLY', zz, math.pi))), 0.15)
    bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.25; nt.links.new(band, bm_.inputs['Height'])
    wn = tnoise(nt, coord(nt, 'Object'), 0.8, 8.0, 0.4); wn2 = tnoise(nt, coord(nt, 'Object'), 9.0, 6.0, 0.0)
    nt.links.new(bm_.outputs['Normal'], b.inputs['Normal'])
    top = mixc(nt, math_(nt, 'MULTIPLY', ramp_v(nt, wn, 0.45, 0.75), 0.5), (0.028, 0.03, 0.032), (0.09, 0.085, 0.075))     # black paint, worn
    stripe = math_(nt, 'MULTIPLY', ramp_v(nt, p_.outputs['Z'], 1.45, 1.5), ramp_v(nt, math_(nt, 'MULTIPLY', p_.outputs['Z'], -1.0), -1.72, -1.67))
    top = mixc(nt, stripe, top, (0.55, 0.54, 0.5))                                       # a white plank-sheer stripe at deck level
    wl = ramp_v(nt, math_(nt, 'ADD', p_.outputs['Z'], math_(nt, 'MULTIPLY', wn2, 0.15)), 0.05, 0.25)
    low = mixc(nt, ramp_v(nt, wn, 0.3, 0.7), (0.07, 0.11, 0.07), (0.16, 0.13, 0.07))      # copper sheathing gone green and brown
    nt.links.new(mixc(nt, wl, low, top), b.inputs['Base Color'])
    nt.links.new(mixc(nt, wl, (0.45, 0.45, 0.45), (0.55, 0.55, 0.55)), b.inputs['Roughness'])
    return m
M_HULLP = haze(ship_paint())
M_INNER = pbr('ph:rough_wood', 1.1, 'inner', tint=(0.5, 0.42, 0.33), bump=0.8, boxp=True)
_int = M_INNER.node_tree; _ib = bsdf(M_INNER); _ic0 = base_out(M_INNER); _ip = sepz(_int, coord(_int, 'Object'))
_thr = math_(_int, 'ADD', 1.62, math_(_int, 'MULTIPLY', math_(_int, 'MULTIPLY', _ip.outputs['X'], _ip.outputs['X']), 0.0022))
_up = math_(_int, 'GREATER_THAN', _ip.outputs['Z'], _thr)
_int.links.new(mixc(_int, _up, mixc(_int, 0.55, _ic0, (0.18, 0.14, 0.1)), mixc(_int, 0.75, (0.62, 0.62, 0.58), _ic0)), _ib.inputs['Base Color'])   # bulwarks inside: old white paint
haze(M_INNER)
M_DECK = pbr('ph:wood_floor_deck', 0.55, 'deck', tint=(0.62, 0.62, 0.6), bump=1.0, rough_add=-0.12, sat=0.25); haze(M_DECK)     # wet, grey-bleached deck planks
M_WOODP = pbr('ph:weathered_plank_siding', 1.2, 'housewood', tint=(0.7, 0.7, 0.66), bump=1.0, boxp=True); haze(M_WOODP)   # painted deckhouses, worn
M_DWOOD = pbr('ph:dark_wood', 1.5, 'darkwood', tint=(0.6, 0.55, 0.5), bump=0.8, boxp=True, sat=0.45); haze(M_DWOOD)
M_SPAR = noisy(mat('spar', (0.17, 0.12, 0.08), 0.6, coat=0.15), 6.0, 0.25, 0.1); haze(M_SPAR)                         # varnished spars, gone dull
M_BLACKS = noisy(mat('mastblack', (0.03, 0.03, 0.03), 0.5), 8.0, 0.3, 0.1); haze(M_BLACKS)                          # tarred mastheads, yard arms
M_TAR = noisy(mat('tarred', (0.06, 0.05, 0.04), 0.6), 40.0, 0.3, 0.1); haze(M_TAR)                                 # standing rigging (tarred hemp)
M_ROPE = pbr('ph:Rope001', 9.0, 'rope', tint=(0.55, 0.48, 0.38), bump=1.0, boxp=True); haze(M_ROPE)
M_IRON = noisy(mat('iron', (0.04, 0.04, 0.042), 0.55, metal=0.6), 30.0, 0.3, 0.15); haze(M_IRON)
M_RUST = pbr('ph:rusty_metal_02', 1.5, 'rust', tint=(0.7, 0.6, 0.55), bump=0.8, boxp=True); haze(M_RUST)
M_BRASS = noisy(mat('brass', (0.42, 0.3, 0.12), 0.35, metal=1.0), 30.0, 0.35, 0.2); haze(M_BRASS)
M_GLASS = mat('glass', (0.8, 0.85, 0.85), 0.02, trans=1.0, ior=1.5); haze(M_GLASS)
M_PAINTW = pbr('ph:weathered_plank_siding', 1.6, 'whiteletter', tint=(0.85, 0.84, 0.8), bump=0.3, boxp=True)
def canvas(name, tint=(0.42, 0.4, 0.35), torn=0.0):
    m = pbr('ph:rough_linen', 1.4, name, tint=tint, bump=0.6, coord_='UV'); nt = m.node_tree; b = bsdf(m)
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Subsurface Weight'].default_value = 0.0
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = next(l.from_socket for l in nt.links if l.to_socket == out.inputs['Surface'])
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (*[c * 0.6 for c in tint], 1)
    ad = nt.nodes.new('ShaderNodeMixShader'); ad.inputs['Fac'].default_value = 0.3; nt.links.new(src, ad.inputs[1]); nt.links.new(tl.outputs[0], ad.inputs[2]); src = ad.outputs[0]
    wn = tnoise(nt, coord(nt, 'UV'), 3.0, 6.0, 0.3)
    nt.links.new(mixc(nt, ramp_v(nt, wn, 0.4, 0.7), base_out(m) if base_out(m) else (*tint, 1), (0.25, 0.23, 0.19)), b.inputs['Base Color'])   # stains
    if torn > 0:                                                       # rips and holes: noise cut out of the cloth
        uvs = sepz(nt, coord(nt, 'UV')); hn = tnoise(nt, coord(nt, 'UV'), 4.5, 8.0, 1.8)
        edge = math_(nt, 'ADD', math_(nt, 'MULTIPLY', hn, 1.0), math_(nt, 'MULTIPLY', uvs.outputs['Y'], torn))
        hole = math_(nt, 'GREATER_THAN', edge, 1.05)
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(hole, mx.inputs['Fac']); nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); src = mx.outputs[0]
    nt.links.new(src, out.inputs['Surface']); haze(m); return m
M_SAIL = canvas('sail'); M_SAILT = canvas('sailtorn', torn=0.75); M_FURL = canvas('furled', (0.36, 0.34, 0.29))

# ---- the hull: a loft of superellipse sections from the bulwark top on one side, under the keel, to the other side; solidified inward
def hull_loft():
    xs = list(np.linspace(SHIP_X0, SHIP_X1, 64)); K = 28; vs = []; fs = []
    for x in xs:
        b_ = max(hb(x), 0.04); kz = keel_z(x); tz = deck_z(x) + BUL
        u = x / SHIP_X1 if x > 0 else x / -SHIP_X0
        n_ = 3.4 - 1.7 * max(0.0, u) ** 1.5 - 0.9 * max(0.0, -u) ** 2
        for j in range(K + 1):
            th = math.pi * j / K; c_, s_ = math.cos(th), math.sin(th)
            y_ = b_ * math.copysign(abs(c_) ** (2 / n_), c_); z_ = tz - (tz - kz) * abs(s_) ** (2 / n_)
            if abs(c_) > 0.3: y_ *= 1.0 - 0.04 * (1 - (z_ - kz) / (tz - kz + 1e-6))        # a little flare at the top
            vs.append((x, y_, z_))
    for i in range(len(xs) - 1):
        for j in range(K): fs.append((i * (K + 1) + j, (i + 1) * (K + 1) + j, (i + 1) * (K + 1) + j + 1, i * (K + 1) + j + 1))
    fs.append(tuple(range(K + 1)))                                          # the transom (flat stern)
    o = mesh('hull', vs, fs, M_HULLP); o.data.materials.append(M_INNER)
    sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = HULL_T; sl.offset = -1.0; sl.material_offset = 1; sl.use_rim = True
    return ship(o)
HULL = hull_loft()
def rail_pts(side, x0=SHIP_X0 + 0.2, x1=SHIP_X1 - 0.4, n=60, dz=0.0, inset=0.0):
    out = []
    for x in np.linspace(x0, x1, n):
        out.append(Vector((x, side * (hb(x) * (1 - 0.04 * 0) - inset), deck_z(x) + BUL + dz)))
    return out
for sd in (-1, 1):
    ship(tube(f'caprail{sd}', rail_pts(sd, inset=HULL_T * 0.5, dz=0.03), 0.09, M_WOODP, seg=6))                  # the cap rail along the bulwark top
    ship(tube(f'rubrail{sd}', [p + Vector((0, sd * 0.06, -BUL - 0.05)) for p in rail_pts(sd, n=60)], 0.07, M_BLACKS, seg=6))
    for k, x in enumerate(np.linspace(SHIP_X0 + 0.8, SHIP_X1 - 2.0, 22)):                                      # bulwark stanchions inside
        y_ = sd * (hb(x) - HULL_T - 0.05)
        ship(box(f'stan{sd}_{k}', (0.12, 0.1, BUL - 0.05), (x, y_, deck_z(x) + BUL / 2), M_INNER))
ship(tube('taffrail', [Vector((SHIP_X0 + 0.05, sd * hb(SHIP_X0) * 0.98, deck_z(SHIP_X0) + BUL + 0.03)) for sd in np.linspace(-1, 1, 12)], 0.09, M_WOODP, seg=6))

# ---- the deck: a cambered grid, with holes for the open hatches and the cabin trunk (its floor is below the deck)
FORE_H = (10.2, 0.0, 1.7, 1.7); MAIN_H = (-0.6, 0.0, 2.4, 2.1); LAZ_H = (-13.75, -1.05, 0.85, 0.85)
CAB_X0, CAB_X1, CAB_HW = -12.55, -6.1, 2.15                        # the aft cabin trunk (house): x range, half width
FH_X0, FH_X1, FH_HW = 2.0, 6.3, 1.8                                # the forward house (galley and crew)
def in_rect(x, y, r, pad=0.0): return abs(x - r[0]) < r[2] / 2 + pad and abs(y - r[1]) < r[3] / 2 + pad
def deck_mesh():
    xs = np.arange(SHIP_X0 + 0.1, SHIP_X1 - 0.5, 0.2); NY = 34; vs = []; fs = []
    for x in xs:
        w = hb(x) - HULL_T + 0.02
        for j in range(NY + 1):
            yy = -w + 2 * w * j / NY; vs.append((x, yy, deck_z(x) + 0.13 * (1 - (yy / max(w, 0.1)) ** 2) - 0.02))
    for i in range(len(xs) - 1):
        for j in range(NY):
            cx = (xs[i] + xs[i + 1]) / 2; cy = (vs[i * (NY + 1) + j][1] + vs[i * (NY + 1) + j + 1][1]) / 2
            if in_rect(cx, cy, FORE_H) or in_rect(cx, cy, LAZ_H) or (CAB_X0 < cx < CAB_X1 and abs(cy) < CAB_HW): continue
            fs.append((i * (NY + 1) + j, i * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j))
    o = mesh('deck', vs, fs, M_DECK); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.1; sl.offset = -1.0; return ship(o)
DECK = deck_mesh()
def dz_at(x, y):
    w = hb(x) - HULL_T + 0.02; return deck_z(x) + 0.13 * (1 - (y / max(w, 0.1)) ** 2) - 0.02
def on_deck(x, y, h=0.0): return Vector((x, y, dz_at(x, y) + h + 0.03))

# ---- hatches: coamings; the main hatch closed (boards, a tarpaulin, battens); the fore and lazarette hatches open, covers lying beside them
def coaming(nm_, r, h=0.42, t=0.12, m=M_WOODP):
    x, y, lx, ly = r; z0 = dz_at(x, y) - 0.15
    for k, (c_, s_) in enumerate((((x, y + ly / 2 + t / 2), (lx + 2 * t, t)), ((x, y - ly / 2 - t / 2), (lx + 2 * t, t)), ((x + lx / 2 + t / 2, y), (t, ly)), ((x - lx / 2 - t / 2, y), (t, ly)))):
        ship(box(f'{nm_}c{k}', (s_[0], s_[1], h + 0.15), (c_[0], c_[1], z0 + (h + 0.15) / 2), m, bv=0.01))
    return z0 + h + 0.15
FORE_TOP = coaming('foreh', FORE_H); MAIN_TOP = coaming('mainh', MAIN_H, 0.45); LAZ_TOP = coaming('lazh', LAZ_H, 0.3, 0.09)
M_TARP = noisy(mat('tarp', (0.08, 0.08, 0.07), 0.55, coat=0.3), 8.0, 0.4, 0.2); haze(M_TARP)
ship(box('mainhcover', (MAIN_H[2] + 0.2, MAIN_H[3] + 0.2, 0.08), (MAIN_H[0], MAIN_H[1], MAIN_TOP + 0.03), M_TARP, bv=0.03))
for k in range(3): ship(box(f'batten{k}', (0.06, MAIN_H[3] + 0.3, 0.05), (MAIN_H[0] - 1.0 + k * 1.0, MAIN_H[1], MAIN_TOP + 0.08), M_IRON))
def hatch_boards(nm_, c, w, l, n, rot_z, m=M_WOODP):
    """the cover of an open hatch, lying on the deck as loose boards (slightly fanned)"""
    for k in range(n):
        p = c + Vector((math.cos(rot_z) * 0, 0, 0)) + Vector((-math.sin(rot_z), math.cos(rot_z), 0)) * ((k - (n - 1) / 2) * (w / n + 0.02))
        b = box(f'{nm_}{k}', (l, w / n - 0.01, 0.06), (p.x, p.y, dz_at(p.x, p.y) + 0.04 + 0.015 * (k % 2)), m, bv=0.008, rot=(0, R(1.5 * (k % 3 - 1)), rot_z + R(3 * math.sin(k * 2.1))))
        ship(b)
hatch_boards('forecov', Vector((FORE_H[0] + 0.2, 2.08, 0)), 1.9, 1.95, 5, R(8))
hatch_boards('lazcov', Vector((LAZ_H[0] + 0.05, LAZ_H[1] - 0.95, 0)), 0.9, 0.9, 3, R(-20))
# the empty chocks on the main hatch where the yawl sat (athwartships), and her gripes (lashings) hanging slack
for k, xo in enumerate((-0.85, 0.85)):
    c = Vector((MAIN_H[0] + xo, 0.0, MAIN_TOP + 0.07))
    vs_ = []; fs_ = []; NC = 14
    for j in range(NC + 1):
        yy = -1.15 + 2.3 * j / NC; zt = 0.12 + 0.55 * (abs(yy) / 1.15) ** 2
        vs_ += [(c.x - 0.1, c.y + yy, c.z), (c.x + 0.1, c.y + yy, c.z), (c.x + 0.1, c.y + yy, c.z + zt), (c.x - 0.1, c.y + yy, c.z + zt)]
    for j in range(NC):
        a0 = 4 * j; a1 = 4 * (j + 1)
        for q in range(4): fs_.append((a0 + q, a0 + (q + 1) % 4, a1 + (q + 1) % 4, a1 + q))
    fs_.append((0, 1, 2, 3)); fs_.append((4 * NC + 3, 4 * NC + 2, 4 * NC + 1, 4 * NC))
    ship(mesh(f'chock{k}', vs_, fs_, M_DWOOD, smooth_=False))
GRIPES = []
for k, xo in enumerate((-0.5, 0.5)):                                   # each gripe: made fast on one side, slack, lying over the empty chock
    p0 = Vector((MAIN_H[0] + xo, -1.4, MAIN_TOP + 0.1)); p1 = Vector((MAIN_H[0] + xo + 0.15, 0.3, MAIN_TOP + 0.22)); p2 = Vector((MAIN_H[0] + xo + 0.3, 1.2, dz_at(MAIN_H[0], 1.4) + 0.05))
    GRIPES.append(ship(tube(f'gripe{k}', [p0, p0.lerp(p1, 0.5) + Vector((0, 0, 0.12)), p1, p1.lerp(p2, 0.5) + Vector((0, 0, 0.08)), p2, p2 + Vector((0.25, 0.4, 0.0))], 0.03, M_ROPE, seg=8)))

# ---- the forward house (galley forward, crew aft), a door on the starboard side, a small window, the galley stovepipe
def wall_holes(name, p0, u, v, w, h, t, holes, m, nrm=None):
    u = Vector(u).normalized(); v = Vector(v).normalized(); n = Vector(nrm) if nrm else u.cross(v)
    cu = sorted({0.0, w} | {c for h_ in holes for c in (h_[0], h_[2])}); cv = sorted({0.0, h} | {c for h_ in holes for c in (h_[1], h_[3])})
    bm = bmesh.new()
    for i in range(len(cu) - 1):
        for j in range(len(cv) - 1):
            mu = (cu[i] + cu[i + 1]) / 2; mv = (cv[j] + cv[j + 1]) / 2
            if any(h_[0] < mu < h_[2] and h_[1] < mv < h_[3] for h_ in holes): continue
            c0 = Vector(p0) + u * cu[i] + v * cv[j]; du = u * (cu[i + 1] - cu[i]); dv = v * (cv[j + 1] - cv[j]); dn = n * t
            q = [bm.verts.new(c0 + a * du + b * dv + c * dn) for c in (0, 1) for b in (0, 1) for a in (0, 1)]
            for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([q[k] for k in f_])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name, me, m)
FH_Z0 = dz_at((FH_X0 + FH_X1) / 2, 0) - 0.12; FH_H = 2.05; FH_T = 0.1
FH_DOOR = (4.5, 0.75, 1.75)                                          # door: x centre, width, height (starboard wall)
FH_WIN = (5.7, 0.5, 0.42, 1.15)                                     # window on the starboard wall: x centre, w, h, sill height
ship(wall_holes('fh_s', (FH_X0, -FH_HW, FH_Z0), (1, 0, 0), (0, 0, 1), FH_X1 - FH_X0, FH_H, FH_T,
                [(FH_DOOR[0] - FH_X0 - FH_DOOR[1] / 2, 0.0, FH_DOOR[0] - FH_X0 + FH_DOOR[1] / 2, FH_DOOR[2]),
                 (FH_WIN[0] - FH_X0 - FH_WIN[1] / 2, FH_WIN[3], FH_WIN[0] - FH_X0 + FH_WIN[1] / 2, FH_WIN[3] + FH_WIN[2])], M_WOODP, nrm=(0, 1, 0)))
ship(wall_holes('fh_n', (FH_X0, FH_HW - FH_T, FH_Z0), (1, 0, 0), (0, 0, 1), FH_X1 - FH_X0, FH_H, FH_T,
                [(FH_WIN[0] - FH_X0 - FH_WIN[1] / 2, FH_WIN[3], FH_WIN[0] - FH_X0 + FH_WIN[1] / 2, FH_WIN[3] + FH_WIN[2])], M_WOODP, nrm=(0, 1, 0)))
ship(wall_holes('fh_f', (FH_X1 - FH_T, -FH_HW, FH_Z0), (0, 1, 0), (0, 0, 1), 2 * FH_HW, FH_H, FH_T, [], M_WOODP, nrm=(1, 0, 0)))
ship(wall_holes('fh_a', (FH_X0, -FH_HW, FH_Z0), (0, 1, 0), (0, 0, 1), 2 * FH_HW, FH_H, FH_T, [(1.3, 0.0, 2.3, 1.75)], M_WOODP, nrm=(1, 0, 0)))
ship(box('fh_part', (0.06, 2 * FH_HW - 0.2, FH_H), (4.05, 0, FH_Z0 + FH_H / 2), M_WOODP))                      # galley / crew partition
ship(box('fh_roof', (FH_X1 - FH_X0 + 0.3, 2 * FH_HW + 0.3, 0.1), ((FH_X0 + FH_X1) / 2, 0, FH_Z0 + FH_H + 0.05), M_WOODP, bv=0.02))
ship(box('fh_floor', (FH_X1 - FH_X0 - 0.2, 2 * FH_HW - 0.2, 0.05), ((FH_X0 + FH_X1) / 2, 0, FH_Z0 + 0.14), M_DWOOD))
FH_FLOOR = FH_Z0 + 0.165
FH_DOORLEAF = empty('fhdoor', loc=(FH_DOOR[0] + FH_DOOR[1] / 2, -FH_HW + 0.02, FH_Z0 + 0.02)); ship(FH_DOORLEAF)
_dl = box('fhdoorleaf', (FH_DOOR[1] - 0.04, 0.05, FH_DOOR[2] - 0.04), (-(FH_DOOR[1] - 0.04) / 2, 0, (FH_DOOR[2] - 0.04) / 2), M_WOODP, parent=FH_DOORLEAF)
FH_DOORLEAF.rotation_euler.z = R(100)                                # standing open
for k in range(2): ship(box(f'fhwinbar{k}', (0.03, 0.12, FH_WIN[2]), (FH_WIN[0] - 0.09 + 0.18 * k, -FH_HW + 0.03, FH_Z0 + FH_WIN[3] + FH_WIN[2] / 2), M_WOODP))
STOVEPIPE = ship(tube('stovepipe', [Vector((5.6, 0.6, FH_Z0 + FH_H + 0.06)), Vector((5.6, 0.6, FH_Z0 + FH_H + 0.9))], 0.08, M_RUST, seg=12))
ship(lathe('pipecap', [(0.0, 0.0), (0.22, 0.0), (0.12, 0.12), (0.0, 0.14)], 16, M_RUST, None, loc=(5.6, 0.6, FH_Z0 + FH_H + 0.95)))

# ---- the aft cabin trunk: raised 1.35 m over the deck, its floor 0.95 m below; three small windows a side, a skylight, the companion at its forward end
CAB_FL = deck_z(-9.0) - 1.15; CAB_TOP = deck_z(-9.0) + 1.05; CAB_T = 0.12
CWIN = [(-11.2, 0.4, 0.32), (-9.3, 0.4, 0.32), (-7.4, 0.4, 0.32)]       # x centre, w, h (centre at 0.6 m below the top)
for sd, nm_ in ((-1, 's'), (1, 'p')):
    y0 = sd * CAB_HW - (CAB_T if sd > 0 else 0)
    ship(wall_holes(f'cab_{nm_}', (CAB_X0, y0, CAB_FL), (1, 0, 0), (0, 0, 1), CAB_X1 - CAB_X0, CAB_TOP - CAB_FL, CAB_T,
                    [(x - CAB_X0 - w / 2, CAB_TOP - CAB_FL - 0.6 - h / 2, x - CAB_X0 + w / 2, CAB_TOP - CAB_FL - 0.6 + h / 2) for x, w, h in CWIN], M_WOODP, nrm=(0, 1, 0)))
CDOOR = (0.0, 0.85, 1.9)
ship(wall_holes('cab_a', (CAB_X0, -CAB_HW, CAB_FL), (0, 1, 0), (0, 0, 1), 2 * CAB_HW, CAB_TOP - CAB_FL, CAB_T, [], M_WOODP, nrm=(1, 0, 0)))
ship(wall_holes('cab_f', (CAB_X1 - CAB_T, -CAB_HW, CAB_FL), (0, 1, 0), (0, 0, 1), 2 * CAB_HW, CAB_TOP - CAB_FL, CAB_T,
                [(CAB_HW - CDOOR[1] / 2, CAB_TOP - CAB_FL - 1.6, CAB_HW + CDOOR[1] / 2, CAB_TOP - CAB_FL)], M_WOODP, nrm=(1, 0, 0)))
SKY_X, SKY_L, SKY_W = -9.6, 1.6, 1.1
def cab_roof():
    xs = np.linspace(CAB_X0 - 0.1, CAB_X1 + 0.1, 30); NY = 16; vs = []; fs = []
    for x in xs:
        for j in range(NY + 1):
            yy = -(CAB_HW + 0.1) + 2 * (CAB_HW + 0.1) * j / NY; vs.append((x, yy, CAB_TOP + 0.08 * (1 - (yy / (CAB_HW + 0.1)) ** 2)))
    for i in range(len(xs) - 1):
        for j in range(NY):
            cx = (xs[i] + xs[i + 1]) / 2; cy = (vs[i * (NY + 1) + j][1] + vs[i * (NY + 1) + j + 1][1]) / 2
            if abs(cx - SKY_X) < SKY_L / 2 and abs(cy) < SKY_W / 2: continue
            fs.append((i * (NY + 1) + j, i * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j + 1, (i + 1) * (NY + 1) + j))
    o = mesh('cabroof', vs, fs, M_WOODP); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.08; sl.offset = 1.0; return ship(o)
cab_roof()
for k, (c_, s_) in enumerate((((SKY_X, SKY_W / 2 + 0.05), (SKY_L + 0.2, 0.1)), ((SKY_X, -SKY_W / 2 - 0.05), (SKY_L + 0.2, 0.1)), ((SKY_X + SKY_L / 2 + 0.05, 0), (0.1, SKY_W)), ((SKY_X - SKY_L / 2 - 0.05, 0), (0.1, SKY_W)))):
    ship(box(f'skyc{k}', (s_[0], s_[1], 0.32), (c_[0], c_[1], CAB_TOP + 0.2), M_WOODP))
for sd in (-1, 1):                                                        # the skylight's two sloped glazed lids
    piv = empty(f'skylid{sd}', loc=(SKY_X, 0.0, CAB_TOP + 0.62)); ship(piv)
    piv.rotation_euler.x = sd * R(-28)
    box(f'skyglass{sd}', (SKY_L, SKY_W / 2 + 0.06, 0.02), (0, sd * (SKY_W / 4 + 0.03), 0), M_GLASS, parent=piv)
    for j in range(4): box(f'skybar{sd}{j}', (0.04, SKY_W / 2 + 0.06, 0.05), (-SKY_L / 2 + SKY_L * j / 3, sd * (SKY_W / 4 + 0.03), 0.02), M_WOODP, parent=piv)
    for j in range(3): box(f'skyrod{sd}{j}', (0.015, SKY_W / 2, 0.015), (-SKY_L / 2 + 0.2 + j * (SKY_L - 0.4) / 2, sd * (SKY_W / 4), 0.06), M_BRASS, parent=piv)
for x, w, h in CWIN:                                                      # window frames and glass
    for sd in (-1, 1):
        ship(box(f'cwg{x}{sd}', (w, 0.02, h), (x, sd * (CAB_HW - CAB_T / 2), CAB_TOP - 0.6), M_GLASS))
        ship(box(f'cwf{x}{sd}', (w + 0.1, 0.06, 0.05), (x, sd * (CAB_HW + 0.01), CAB_TOP - 0.6 - h / 2 - 0.02), M_WOODP))
        ship(box(f'cwft{x}{sd}', (w + 0.1, 0.06, 0.05), (x, sd * (CAB_HW + 0.01), CAB_TOP - 0.6 + h / 2 + 0.02), M_WOODP))
# the companion hood (a small house over the stair down into the cabin), open
COMP_X = CAB_X1 + 0.45
ship(box('comp_s', (0.9, 0.08, 1.0), (COMP_X, -0.5, deck_z(COMP_X) + 0.5), M_WOODP)); ship(box('comp_p', (0.9, 0.08, 1.0), (COMP_X, 0.5, deck_z(COMP_X) + 0.5), M_WOODP))
ship(box('comp_r', (1.0, 1.1, 0.07), (COMP_X - 0.05, 0.0, deck_z(COMP_X) + 1.03), M_WOODP, rot=(0, R(-8), 0)))
# ---- the wheel and the binnacle (knocked out of place, glass broken), the lazarette hatch beside them
WHEEL_X = -14.15
ship(box('wheelbox', (0.5, 0.9, 0.55), (WHEEL_X + 0.1, 0, deck_z(WHEEL_X) + 0.42), M_WOODP, bv=0.03))
ship(box('wheelpost', (0.15, 0.15, 1.15), (WHEEL_X + 0.35, 0, deck_z(WHEEL_X) + 0.7), M_WOODP))
WHEEL = empty('wheel', loc=(WHEEL_X + 0.45, 0.0, deck_z(WHEEL_X) + 1.25)); ship(WHEEL)
lathe('wheelhub', [(0.0, -0.08), (0.09, -0.08), (0.09, 0.08), (0.0, 0.08)], 16, M_BRASS, WHEEL).rotation_euler = (0, R(90), 0)
for sd_ in range(2): tube(f'wheelrim{sd_}', [Vector((0.0 + 0.03 * sd_, 0.52 * math.cos(a_), 0.52 * math.sin(a_))) for a_ in np.linspace(0, 2 * math.pi, 49)], 0.035, M_SPAR, WHEEL, seg=8, caps=False)
for k in range(8):
    a_ = 2 * math.pi * k / 8; tube(f'spoke{k}', [Vector((0.02, 0.08 * math.cos(a_), 0.08 * math.sin(a_))), Vector((0.02, 0.78 * math.cos(a_), 0.78 * math.sin(a_)))],
                                   lambda s: 0.03 - 0.012 * s + 0.01 * math.sin(s * 9) * (s > 0.75), M_SPAR, WHEEL, seg=8)
BIN = empty('binnacle', loc=(-13.25, 0.32, deck_z(-13.25) + 0.12)); ship(BIN); BIN.rotation_euler = (R(4), R(-9), R(23))     # shoved off its spot
lathe('binped', [(0.0, 0.0), (0.24, 0.0), (0.24, 0.06), (0.17, 0.1), (0.16, 0.9), (0.26, 0.95), (0.26, 1.0), (0.0, 1.0)], 8, M_WOODP, BIN)
lathe('binhood', [(0.0, 1.0), (0.25, 1.0), (0.25, 1.12), (0.23, 1.25), (0.17, 1.36), (0.08, 1.42), (0.0, 1.44)], 32, M_BRASS, BIN)
lathe('binbowl', [(0.0, 1.0), (0.18, 1.0), (0.19, 1.08), (0.0, 1.08)], 24, M_BRASS, BIN)
_bw = box('binwin', (0.04, 0.22, 0.16), (-0.235, 0.0, 1.17), mat('binholl', (0.01, 0.01, 0.01), 0.3), parent=BIN)   # the window, the glass gone (dark hole)
for k in range(4): box(f'binshard{k}', (0.01, 0.03 + 0.02 * (k % 2), 0.05), (-0.24, -0.08 + 0.05 * k, 1.1 + 0.05 * (k % 3)), M_GLASS, parent=BIN, rot=(R(10 * k), R(20), R(-15 * k)))
for k, sd in enumerate((-1, 1)):
    lathe(f'binball{k}', [(0.0, -0.09), (0.045, -0.078), (0.078, -0.045), (0.09, 0.0), (0.078, 0.045), (0.045, 0.078), (0.0, 0.09)], 16, mat(f'binballm{k}', (0.35, 0.05, 0.03) if sd < 0 else (0.05, 0.15, 0.05), 0.4, coat=0.5), BIN,
          loc=(0.0, sd * 0.38, 1.05))
    box(f'binarm{k}', (0.05, 0.16, 0.03), (0.0, sd * 0.26, 1.02), M_BRASS, parent=BIN)
_rsh = np.random.RandomState(4)
GLASS_SHARDS = []
for k in range(26):                                                    # broken glass on the deck by the binnacle
    p = Vector((-13.4 + _rsh.uniform(-0.6, 0.5), 0.15 + _rsh.uniform(-0.5, 0.6), 0))
    s_ = _rsh.uniform(0.012, 0.045); o = prim('plane', f'shard{k}', M_GLASS, loc=on_deck(p.x, p.y, 0.008), size=1.0, scale=(s_ * 1.6, s_, 1)); ship(o)
    o.rotation_euler = (R(_rsh.uniform(-8, 8)), R(_rsh.uniform(-8, 8)), R(_rsh.uniform(0, 180)))
ship(box('scuff', (0.6, 0.5, 0.004), on_deck(-13.2, -0.05, 0.003), mat('scuffm', (0.12, 0.11, 0.1), 0.7), rot=(0, 0, R(23))))   # the pale mark where it stood

# ---- the masts, yards, bowsprit
FMX, MMX = 7.8, -3.4
def spar(nm_, p0, p1, r0, r1, m=M_SPAR, seg=16):
    return ship(tube(nm_, [Vector(p0).lerp(Vector(p1), s) for s in np.linspace(0, 1, 6)], lambda s: lerp(r0, r1, s), m, seg=seg))
def mast(nm_, x, rake, segs):
    """segs: list of (z0, z1, r0, r1) above the deck; rake in degrees aft"""
    tz = math.tan(R(rake)); base = deck_z(x); out = []
    for k, (z0, z1, r0, r1) in enumerate(segs):
        out.append(spar(f'{nm_}{k}', (x - tz * z0, 0, base + z0), (x - tz * z1, 0, base + z1), r0, r1))
    return lambda z: Vector((x - tz * z, 0, base + z))
FM = mast('fore', FMX, 2.0, [(-0.2, 15.6, 0.3, 0.24), (13.6, 24.2, 0.17, 0.13), (23.4, 29.5, 0.1, 0.07)])
MM = mast('main', MMX, 3.0, [(-0.2, 17.0, 0.31, 0.24), (15.2, 27.5, 0.16, 0.1)])
for nm_, f_, zs in (('fore', FM, (15.2, 23.8)), ('main', MM, (16.6,))):
    for k, z in enumerate(zs):
        c = f_(z); ship(box(f'{nm_}top{k}', (1.1 if k == 0 else 0.6, 2.4 if k == 0 else 1.6, 0.12), (c.x, 0, c.z), M_DWOOD))   # tops and crosstrees
        ship(box(f'{nm_}cap{k}', (0.7, 0.4, 0.3), (c.x + 0.15, 0, c.z + 0.6), M_BLACKS))
    ship(lathe(f'{nm_}truck', [(0.0, 0.0), (0.12, 0.0), (0.12, 0.08), (0.0, 0.1)], 12, M_SPAR, None, loc=f_(29.6 if nm_ == 'fore' else 27.6)))
YARDS = {}
for nm_, z, ln, r_ in (('course', 14.0, 15.0, 0.17), ('ltop', 16.7, 13.4, 0.15), ('utop', 19.7, 11.6, 0.13), ('tgal', 23.0, 9.0, 0.1)):
    c = FM(z) + Vector((0.32, 0, 0)); YARDS[nm_] = (c, ln)
    spar(f'yard_{nm_}', c + Vector((0, -ln / 2, 0)), c + Vector((0, ln / 2, 0)), r_ * 0.55, r_ * 0.55, seg=12)
    spar(f'yardmid_{nm_}', c + Vector((0, -ln * 0.3, 0)), c + Vector((0, ln * 0.3, 0)), r_, r_, seg=12)
    for sd in (-1, 1): ship(tube(f'foot_{nm_}{sd}', [c + Vector((0.12, sd * 0.3, -0.75)), c + Vector((0.12, sd * ln * 0.47, -0.85))], 0.012, M_TAR, seg=5))   # footropes
BSP0 = Vector((SHIP_X1 - 1.4, 0, deck_z(SHIP_X1) + 0.5)); BSP_DIR = Vector((math.cos(R(14)), 0, math.sin(R(14))))
spar('bowsprit', BSP0, BSP0 + BSP_DIR * 10.0, 0.25, 0.17); spar('jibboom', BSP0 + BSP_DIR * 7.0, BSP0 + BSP_DIR * 15.5, 0.12, 0.08)
JIB_END = BSP0 + BSP_DIR * 15.2; BSP_END = BSP0 + BSP_DIR * 9.6
ship(tube('dolphin', [BSP_END + Vector((0, 0, -0.1)), BSP_END + Vector((-0.4, 0, -2.0)), Vector((SHIP_X1 - 0.3, 0, 0.4))], 0.025, M_TAR, seg=6))     # martingale
# the main boom and gaff, the mainsail furled on the boom
MB0 = MM(3.3) + Vector((-0.3, 0, 0)); MB1 = Vector((SHIP_X0 - 1.2, 0.0, deck_z(SHIP_X0) + 3.4))
spar('mainboom', MB0, MB1, 0.17, 0.13)
GF0 = MM(13.2) + Vector((-0.3, 0, 0)); GF1 = GF0 + Vector((-9.0, 0.0, 3.0)); spar('gaff', GF0, GF1, 0.12, 0.08)
_fr = np.random.RandomState(7)
ship(tube('mainfurl', [MB0.lerp(MB1, s) + Vector((0, 0, 0.27 + 0.03 * math.sin(s * 40))) for s in np.linspace(0.02, 0.95, 40)],
          lambda s: 0.24 * (1 - 0.45 * s) * (1 + 0.15 * math.sin(s * 47 + 1.0)), M_FURL, seg=14))
for k in range(9): ship(tube(f'gasket{k}', [MB0.lerp(MB1, 0.08 + 0.1 * k) + Vector((0, math.cos(a_) * 0.29 * (1 - 0.4 * (0.08 + 0.1 * k)), 0.27 + math.sin(a_) * 0.29)) for a_ in np.linspace(-0.5, math.pi + 0.5, 9)], 0.014, M_ROPE, seg=5))
# furled topgallant on its yard
c_, ln_ = YARDS['tgal']
ship(tube('tgfurl', [c_ + Vector((0.12, y, 0.14 + 0.02 * math.sin(y * 7))) for y in np.linspace(-ln_ * 0.44, ln_ * 0.44, 26)], lambda s: 0.13 * (1 - 0.6 * abs(2 * s - 1) ** 2), M_FURL, seg=12))
# remnants: strips of the lost foresail and upper topsail still hanging from their yards (they blow)
STRIPS = []
for nm_, n_, L_ in (('course', 5, (1.0, 3.6)), ('utop', 4, (0.8, 2.6))):
    c_, ln_ = YARDS[nm_]
    for k in range(n_):
        y0 = c_.y + _fr.uniform(-ln_ * 0.42, ln_ * 0.42); l_ = _fr.uniform(*L_); w_ = _fr.uniform(0.18, 0.55)
        STRIPS.append((c_ + Vector((0.14, y0, -0.05)), l_, w_, _fr.uniform(0, 6.28)))
def _grid(nm_, nu, nv, m, parent=None):
    vs = [(0.0, 0.0, 0.0)] * ((nu + 1) * (nv + 1)); fs = [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    o = mesh(nm_, vs, fs, m, parent); uv = o.data.uv_layers.new(name='UVMap')
    for p_ in o.data.polygons:
        for li in p_.loop_indices:
            vi = o.data.loops[li].vertex_index; uv.data[li].uv = ((vi // (nv + 1)) / nu, (vi % (nv + 1)) / nv)
    return ship(o)
STRIP_O = [_grid(f'strip{k}', 2, 10, M_SAILT) for k in range(len(STRIPS))]
# the lower fore-topsail: still bent to its yard, its clews loose: it hangs and flogs
LTS_O = _grid('ltopsail', 22, 12, M_SAILT)
# the jib and the fore-topmast staysail: set, full of wind
JIB_O = _grid('jib', 16, 16, M_SAIL); FTS_O = _grid('ftstay', 16, 16, M_SAIL)
JIB_TACK = JIB_END + Vector((-0.4, 0, 0.05)); JIB_HEAD = FM(26.5) + Vector((0.2, 0, 0)); JIB_CLEW = BSP0 + BSP_DIR * 3.5 + Vector((-1.5, 1.4, 1.8))
FTS_TACK = BSP_END + Vector((-0.3, 0, 0.05)); FTS_HEAD = FM(21.5) + Vector((0.2, 0, 0)); FTS_CLEW = BSP0 + Vector((-1.6, 1.6, 2.2))
# the main staysail lying in a heap on the forward house roof
def _heap():
    nu, nv = 26, 18; vs = []; fs = []; rs = np.random.RandomState(9)
    for i in range(nu + 1):
        for j in range(nv + 1):
            u_ = i / nu; v_ = j / nv; x = FH_X0 + 0.5 + 3.0 * u_; y = -1.3 + 2.7 * v_
            z = FH_Z0 + FH_H + 0.12 + 0.18 * (mnoise.noise(Vector((u_ * 4, v_ * 4, 0.3))) + 1) + 0.08 * mnoise.noise(Vector((u_ * 12, v_ * 12, 1.1)))
            if v_ > 0.92: z -= (v_ - 0.92) * 6.0                          # a fold spills over the edge
            vs.append((x, y, z))
    for i in range(nu):
        for j in range(nv): fs.append((i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j))
    o = mesh('stayheap', vs, fs, M_FURL); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.01; uv = o.data.uv_layers.new(name='UVMap')
    for p_ in o.data.polygons:
        for li in p_.loop_indices: vi = o.data.loops[li].vertex_index; uv.data[li].uv = ((vi // (nv + 1)) / nu, (vi % (nv + 1)) / nv)
    return ship(o)
_heap()

# ---- standing rigging: shrouds with ratlines, stays, backstays (tarred); running rigging: braces, halyards, some hanging loose
def chain_pt(x, sd): return Vector((x, sd * (hb(x) + 0.12), deck_z(x) + 0.35))
def shrouds(nm_, mast_f, z_top, xs, sd, rat_to=0.85):
    tops = []; feet = []
    for k, x in enumerate(xs):
        top = mast_f(z_top) + Vector((0, sd * 0.25, 0)); foot = chain_pt(x, sd)
        ship(tube(f'{nm_}{sd}_{k}', [foot, top], 0.022, M_TAR, seg=6)); tops.append(top); feet.append(foot)
        ship(lathe(f'{nm_}dy{sd}_{k}', [(0.0, -0.1), (0.09, -0.07), (0.1, 0.0), (0.09, 0.07), (0.0, 0.1)], 10, M_BLACKS, None, loc=foot + (top - foot).normalized() * 0.9))   # deadeyes
    h = (tops[0] - feet[0]).length; nr = int(h * rat_to / 0.4)
    pts_all = []
    for r_ in range(1, nr):
        s = r_ * 0.4 / h; pts = [f_.lerp(t_, s) for f_, t_ in zip(feet, tops)]
        ship(tube(f'{nm_}rat{sd}_{r_}', pts, 0.009, M_TAR, seg=4, caps=False))
for sd in (-1, 1):
    shrouds('fshr', FM, 15.0, [FMX - 0.9, FMX - 0.2, FMX + 0.5], sd)
    shrouds('mshr', MM, 16.4, [MMX - 1.2, MMX - 0.5, MMX + 0.2], sd)
    for k, (mf, z0, z1, x) in enumerate(((FM, 15.2, 23.8, FMX - 2.6), (MM, 16.6, 27.0, MMX - 2.8))):
        ship(tube(f'backstay{sd}{k}', [chain_pt(x, sd), mf(z1) + Vector((0, sd * 0.1, 0))], 0.02, M_TAR, seg=6))
        ship(tube(f'tmshr{sd}{k}', [mf(z0) + Vector((0, sd * 1.15, 0.05)), mf(z1 - 0.5) + Vector((0, sd * 0.1, 0))], 0.014, M_TAR, seg=5))
ship(tube('forestay', [FM(15.0) + Vector((0.2, 0, 0)), Vector((SHIP_X1 - 0.4, 0, deck_z(SHIP_X1) + 0.6))], 0.035, M_TAR, seg=8))
ship(tube('ftmstay', [FTS_HEAD, FTS_TACK], 0.024, M_TAR, seg=6)); ship(tube('jibstay', [JIB_HEAD, JIB_TACK], 0.022, M_TAR, seg=6))
ship(tube('mainstay', [MM(16.6) + Vector((0.2, 0, 0)), FM(1.5) + Vector((-0.25, 0, 0))], 0.03, M_TAR, seg=8))
ship(tube('maintmstay', [MM(27.0), FM(23.8)], 0.018, M_TAR, seg=5))
def sag(p0, p1, s, n=14):
    return [Vector(p0).lerp(Vector(p1), u_) + Vector((0, 0, -s * 4 * u_ * (1 - u_))) for u_ in np.linspace(0, 1, n)]
for nm_ in ('course', 'ltop', 'utop', 'tgal'):                          # braces from each yard arm aft to the main shrouds / rail
    c_, ln_ = YARDS[nm_]
    for sd in (-1, 1):
        ship(tube(f'brace_{nm_}{sd}', sag(c_ + Vector((0, sd * ln_ / 2, 0)), MM(9.0 if nm_ in ('course', 'ltop') else 14.0) + Vector((0, sd * 0.3, 0)), 0.6), 0.012, M_ROPE, seg=5))
        ship(tube(f'lift_{nm_}{sd}', [c_ + Vector((0, sd * ln_ / 2, 0)), FM(c_.z - deck_z(FMX) + 1.8) + Vector((0, sd * 0.2, 0))], 0.01, M_TAR, seg=4))
# loose ropes hanging over the sides into the sea (what Deveau saw: rigging hanging loosely over the sides) - each from the rail, out and down
HANG = []
for k, (x, sd, L_) in enumerate(((5.4, -1, 3.6), (-1.5, -1, 4.2), (-7.8, -1, 3.2), (9.0, 1, 3.8), (0.8, 1, 4.4), (-10.5, 1, 3.0), (-12.75, -1, 2.8))):
    top = Vector((x, sd * (hb(x) - 0.02), deck_z(x) + BUL + 0.12))
    HANG.append((top, sd, L_, k))
HANG_O = [ship(tube(f'hang{k}', [Vector((0, 0, -0.01 * i)) for i in range(18)], 0.018, M_ROPE, seg=6)) for k in range(len(HANG))]
for o in HANG_O: o['rope'] = 1
def hang_frame(t):
    for o, (top, sd, L_, k) in zip(HANG_O, HANG):
        pts = []
        for i in range(18):
            s = i / 17; out = sd * (0.18 * math.sin(math.pi * min(s * 3, 1)) + 0.12 * s)
            sw = 0.25 * s * s * math.sin(t * 0.9 + k * 1.7) + 0.08 * s * math.sin(t * 2.3 + k)
            pts.append(top + Vector((sw, out, -L_ * s * (0.2 if s < 0.12 else 1.0) - 0.15 * (s >= 0.12))))
        _retube(o, pts, 0.018, 6)
def _retube(o, pts, r, seg):
    """move an existing tube object's rings to new centre points (same counts)"""
    pts = [Vector(p) for p in pts]; n = len(pts); co = []
    T0 = (pts[1] - pts[0]).normalized(); up = Vector((0, 0, 1)) if abs(T0.z) < 0.9 else Vector((1, 0, 0)); Nn = T0.cross(up).normalized()
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
        for k in range(seg): co.extend(pts[i] + (Nn * math.cos(2 * math.pi * k / seg) + Bn * math.sin(2 * math.pi * k / seg)) * r)
    o.data.vertices.foreach_set('co', [c for c in co]); o.data.update()
# the rope trailing astern: made fast to the taffrail, over the stern and away along the sea behind her, its end frayed
TRAIL_TOP = Vector((SHIP_X0 + 0.15, -0.9, deck_z(SHIP_X0) + BUL + 0.1)); TRAIL_N = 60
TRAIL_O = ship(tube('trail', [Vector((-0.1 * i, 0, 0)) for i in range(TRAIL_N)], 0.02, M_ROPE, seg=6))
ship(box('taffcleat', (0.3, 0.07, 0.06), TRAIL_TOP + Vector((0.1, 0, -0.08)), M_DWOOD))
FRAY = [ship(tube(f'fray{k}', [Vector((0, 0, 0)), Vector((-0.1, 0, 0)), Vector((-0.2, 0, 0)), Vector((-0.3, 0, 0))], 0.006, M_ROPE, seg=4)) for k in range(5)]

# ---- deck gear: the windlass, the pumps (one taken apart), the sounding rod on the deck, buckets, a coil or two, belaying pins
ship(box('windlass', (0.5, 2.6, 0.5), (SHIP_X1 - 2.9, 0, deck_z(SHIP_X1 - 2.9) + 0.45), M_DWOOD, bv=0.05))
for sd in (-1, 1): ship(box(f'wlbitt{sd}', (0.3, 0.3, 1.1), (SHIP_X1 - 2.9, sd * 1.45, deck_z(SHIP_X1 - 2.9) + 0.55), M_DWOOD, bv=0.03))
PUMP_X = MMX - 1.0
for k, sd in enumerate((-1, 1)):
    p = on_deck(PUMP_X, sd * 0.62)
    if k == 0:                                                          # the good pump: a barrel, its spout and brake (handle)
        ship(lathe('pump0', [(0.0, 0.0), (0.16, 0.0), (0.15, 0.95), (0.18, 1.0), (0.0, 1.02)], 16, M_DWOOD, None, loc=p))
        ship(tube('pumpspout0', [p + Vector((0, sd * 0.1, 0.8)), p + Vector((0, sd * 0.42, 0.72))], 0.04, M_DWOOD, seg=8))
        ship(tube('pumpbrake0', [p + Vector((-0.6, 0, 1.25)), p + Vector((0.7, 0, 1.0))], 0.03, M_SPAR, seg=8))
        ship(box('pumpbrake0s', (0.08, 0.08, 0.35), p + Vector((0, 0, 1.12)), M_IRON))
    else:                                                               # the other: its top off, the spear (plunger rod) and box lying beside it
        ship(lathe('pump1', [(0.0, 0.0), (0.16, 0.0), (0.15, 0.62), (0.11, 0.62), (0.11, 0.1), (0.0, 0.1)], 16, M_DWOOD, None, loc=p))
        ship(tube('pumpspear', [on_deck(PUMP_X + 0.25, sd * 1.05, 0.05), on_deck(PUMP_X + 1.95, sd * 1.25, 0.05)], 0.025, M_RUST, seg=8))
        ship(lathe('pumpbox', [(0.0, 0.0), (0.12, 0.0), (0.12, 0.25), (0.0, 0.25)], 12, M_DWOOD, None, loc=on_deck(PUMP_X + 0.6, sd * 1.55, 0.13)))
        bpy.data.objects['pumpbox'].rotation_euler = (R(90), 0, R(25))
        ship(box('pumpcap', (0.36, 0.36, 0.07), on_deck(PUMP_X - 0.45, sd * 1.2, 0.035), M_DWOOD, rot=(0, 0, R(30))))
SOUND_P = on_deck(FORE_H[0] + 0.25, -1.45, 0.02)                    # the makeshift sounding rod, dropped on the deck by the open fore hatch, its line in a tangle
M_RODI = noisy(mat('rodiron', (0.22, 0.2, 0.18), 0.3, metal=0.8), 40.0, 0.4, 0.2)
ship(tube('soundrod', [SOUND_P + Vector((-0.42, -0.4, 0.04)), SOUND_P + Vector((0.42, 0.4, 0.04))], 0.026, M_RUST, seg=10))
ship(box('soundwet', (0.8, 0.04, 0.003), SOUND_P + Vector((0.25, 0.06, -0.012)), mat('wetmark', (0.06, 0.06, 0.06), 0.15), rot=(0, 0, R(14))))   # still wet up to 3.5 ft
_sl = []
for k in range(70):
    a_ = k / 70 * 2 * math.pi * 2.3; r_ = 0.16 + 0.05 * math.sin(k * 0.7)
    _sl.append(SOUND_P + Vector((-0.95 + r_ * math.cos(a_), 0.15 + r_ * math.sin(a_), 0.012 + 0.006 * (k % 5))))
_sl.append(SOUND_P + Vector((-0.6, -0.15, 0.01)))
ship(tube('soundline', _sl, 0.006, M_ROPE, seg=5))
for k, (x, y) in enumerate(((4.0, 1.4), (-5.6, -1.7), (11.5, -1.6))):     # coils of rope on deck
    pts = []
    for j in range(140):
        a_ = j / 140 * 2 * math.pi * 4; r_ = 0.17 + 0.012 * (j // 35)
        pts.append(on_deck(x + r_ * math.cos(a_), y + r_ * math.sin(a_), 0.02 + 0.016 * (j // 35)))
    ship(tube(f'coil{k}', pts, 0.016, M_ROPE, seg=6))
ship(box('pinrailF', (1.6, 0.12, 0.1), (FMX - 0.6, -(hb(FMX) - HULL_T - 0.08), deck_z(FMX) + 0.75), M_DWOOD))
for k in range(6): ship(tube(f'pin{k}', [Vector((FMX - 1.3 + 0.27 * k, -(hb(FMX) - HULL_T - 0.08), deck_z(FMX) + 0.62)), Vector((FMX - 1.3 + 0.27 * k, -(hb(FMX) - HULL_T - 0.08), deck_z(FMX) + 0.95))], 0.02, M_DWOOD, seg=6))
BUCKET = ship(P.place('ph:wooden_bucket_01', loc=on_deck(-5.2, 1.9), rot_deg=40, height=0.32)) if True else None
ship(P.place('ph:wooden_bucket_02', loc=on_deck(3.2, -1.3), rot_deg=10, height=0.3))

# ---- the name on her stern, white letters on the black transom: MARY CELESTE / NEW YORK
F_SERIF = bpy.data.fonts.load(asset('CrimsonPro-Italic.ttf')) if os.path.exists(os.path.join(HERE, 'assets', 'CrimsonPro-Italic.ttf')) else None
def stern_words(nm_, txt, size, z):
    cu = bpy.data.curves.new(nm_, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.006
    if F_SERIF: cu.font = F_SERIF
    o = bpy.data.objects.new(nm_, cu); S.collection.objects.link(o); o.data.materials.append(M_PAINTW)
    o.location = (SHIP_X0 - 0.012, 0.0, z); o.rotation_euler = (R(90), 0, R(-90)); return ship(o)
NAME_O = stern_words('name', 'MARY CELESTE', 0.5, deck_z(SHIP_X0) + 0.3)
PORT_O = stern_words('port', 'NEW YORK', 0.26, deck_z(SHIP_X0) - 0.2)
ship(tube('rudderpost', [Vector((SHIP_X0 - 0.15, 0, -3.0)), Vector((SHIP_X0 - 0.12, 0, deck_z(SHIP_X0) + 0.2))], 0.16, M_HULLP, seg=10))

# ---- sails that move: computed each frame in ship space (wind from the starboard quarter; she drifts with her head swinging)
_SG = {}
def _set_grid(o, P_):
    o.data.vertices.foreach_set('co', P_.reshape(-1)); o.data.update()
def sail_frame(t, gust=1.0):
    # the lower fore-topsail: head on its yard, clews loose: the cloth hangs, bellies forward and flogs (waves run down it)
    c_, ln_ = YARDS['ltop']; nu, nv = 22, 12; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
    for i in range(nu + 1):
        for j in range(nv + 1):
            u_ = i / nu; v_ = j / nv; yy = (u_ - 0.5) * ln_ * (1.0 + 0.05 * v_)
            drop = 2.9 * v_ * (1 - 0.25 * abs(2 * u_ - 1) ** 2)
            belly = (0.9 * math.sin(math.pi * u_) * v_ ** 1.2) * gust
            flog = (0.35 * v_ ** 1.5) * math.sin(t * 5.5 - v_ * 4.0 + u_ * 3.0) + 0.18 * v_ * math.sin(t * 9.1 + u_ * 7.0)
            Pm[i * (nv + 1) + j] = (c_.x + 0.15 + belly + flog, c_.y + yy, c_.z - 0.1 - drop + 0.25 * v_ * v_ * math.sin(t * 3.0 + u_ * 5))
    _set_grid(LTS_O, Pm)
    # headsails: triangles bellied out to port, trembling
    for o, tk, hd, cl, ph in ((JIB_O, JIB_TACK, JIB_HEAD, JIB_CLEW, 0.0), (FTS_O, FTS_TACK, FTS_HEAD, FTS_CLEW, 1.3)):
        nu, nv = 16, 16; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
        for i in range(nu + 1):
            for j in range(nv + 1):
                a_ = i / nu; b_ = j / nv * (1 - a_)                       # barycentric: a along luff (tack->head), b towards the clew
                p = tk.lerp(hd, a_) * (1 - b_ / max(1 - a_, 1e-6) * 0) ; p = tk * (1 - a_ - b_) + hd * a_ + cl * b_
                bl = 4 * b_ * (1 - a_ - b_) / max(1 - a_, 0.05) * 1.1 * gust
                tr = 0.06 * math.sin(t * 7.0 + a_ * 9 + ph) * b_
                Pm[i * (nv + 1) + j] = (p.x - 0.2 * bl, p.y + bl + tr, p.z)
        _set_grid(o, Pm)
    for o, (c_, l_, w_, ph) in zip(STRIP_O, STRIPS):                    # torn strips streaming
        nu, nv = 2, 10; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
        for i in range(nu + 1):
            for j in range(nv + 1):
                u_ = i / nu; v_ = j / nv; s = v_ * l_
                sw = 0.5 * v_ ** 1.4 * math.sin(t * 4.0 + ph - v_ * 3) + 0.4 * v_ * gust
                Pm[i * (nv + 1) + j] = (c_.x + sw, c_.y + (u_ - 0.5) * w_ * (1 - 0.6 * v_) + 0.2 * v_ * math.sin(t * 2.7 + ph), c_.z - s * 0.92)
        _set_grid(o, Pm)
def trail_frame(t):
    """the trailing rope: down the stern into the water and away astern, lying on the swell (ship space, so it follows her)"""
    pts = []
    for i in range(TRAIL_N):
        s = i / (TRAIL_N - 1)
        if s < 0.08: p = TRAIL_TOP.lerp(Vector((SHIP_X0 - 0.35, -0.95, 0.05)), s / 0.08) + Vector((0, 0, 0.3 * math.sin(math.pi * s / 0.08) * 0))
        else:
            d = (s - 0.08) / 0.92 * 26.0
            p = Vector((SHIP_X0 - 0.35 - d, -0.95 - 1.6 * math.sin(d * 0.12 + t * 0.15) - 0.05 * d, -0.06 + 0.12 * math.sin(d * 0.7 - t * 1.2)))
        pts.append(p)
    _retube(TRAIL_O, pts, 0.02, 6)
    end = pts[-1]; d_ = (pts[-1] - pts[-2]).normalized()
    for k, o in enumerate(FRAY):                                        # the frayed end: strands splaying
        a_ = 2 * math.pi * k / 5; sp_ = Vector((0, math.cos(a_), math.sin(a_) * 0.4)) * 0.03
        _retube(o, [end + d_ * 0.02 * j + sp_ * j * (1 + 0.3 * math.sin(t * 2 + k)) for j in range(4)], 0.006, 4)
for o in SHIP_OBJS:
    if o.parent is None: o.parent = SHIP
SHIP_PARTS = [SHIP] + list(SHIP.children_recursive)
def ship_set(t, amp=1.0, heading=0.0, pos=(0.0, 0.0)):
    """she drifts: heaves on the swell, rolls and pitches, and her head swings slowly back and forth (nobody at the wheel)"""
    SHIP.location = Vector((pos[0], pos[1], 0.18 * amp * math.sin(t * 0.8) + 0.07 * math.sin(t * 1.9 + 1.0)))
    SHIP.rotation_euler = (R(3.2) * amp * math.sin(t * 0.62 + 0.4) + R(0.8) * math.sin(t * 1.7),
                           R(1.3) * amp * math.sin(t * 0.8 + 2.0), heading + R(7.0) * math.sin(t * 0.11 + 0.5) + R(1.5) * math.sin(t * 0.31))
    WHEEL.rotation_euler.x = R(35) * math.sin(t * 0.37 + 1.0)            # the unmanned wheel turning on its own
    sail_frame(t); hang_frame(t); trail_frame(t)
def sp(x, y, z):
    """ship space -> world"""
    return SHIP.matrix_world @ Vector((x, y, z))
print('ship parts', len(SHIP_PARTS))
