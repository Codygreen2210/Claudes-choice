
# ================================================================ inside the station: the lobby inside the front door (the peg rail and the coat), the kitchen
# through the doorway west of it (range, table, dresser, the cleaned lamps, a clock). Grey daylight from the windows and the open door; no lamp is lit.
IX0, IX1, IY0, IY1 = BX0 + WT, BX1 - WT, BY0 + WT, BY1 - WT            # inside faces of the outer walls
FL = G0 + 0.02; CEIL = G0 + 3.05
LOB_X0 = -1.6; LOB_Y0 = 2.2                                           # lobby: x LOB_X0..IX1, y LOB_Y0..IY1
KIT_X0 = -7.6                                                         # kitchen: x KIT_X0..LOB_X0, y IY0..IY1
KDOOR_Y = DOOR_Y; KDOOR_W = 0.95; KDOOR_H = 2.1
INSIDE = []
def inn(o): INSIDE.append(o); return o
M_FLOOR = pbr('ph:wood_planks', 0.9, 'floor', tint=(0.55, 0.47, 0.4), bump=0.8, boxp=True)
M_PLAST = pbr('ph:plaster_stone_wall_01', 0.6, 'plaster', tint=(0.83, 0.8, 0.72), bump=0.35, boxp=True, rough_add=0.1)
M_DADO = noisy(mat('dado', (0.16, 0.12, 0.09), 0.5, coat=0.25), 20.0, 0.15, 0.08)          # brown-painted boarding to waist height
M_CEIL = pbr('ph:wood_planks', 1.1, 'ceilwood', tint=(0.62, 0.58, 0.5), bump=0.5, boxp=True)
M_WOOD = pbr('ph:rough_wood', 1.4, 'furnwood', tint=(0.62, 0.48, 0.36), bump=0.6, boxp=True)
M_DWOOD = pbr('ph:rough_wood', 1.4, 'darkwood', tint=(0.36, 0.26, 0.19), bump=0.6, boxp=True)
M_SCRUB = pbr('ph:rough_wood', 0.8, 'scrubbed', tint=(0.92, 0.84, 0.72), bump=0.4, boxp=True, rough_add=0.15)  # a scrubbed deal table top
M_CI = noisy(mat('castiron', (0.03, 0.03, 0.032), 0.55, metal=0.7), 40.0, 0.35, 0.2)          # the range: blackleaded cast iron
M_STEEL = mat('steelbright', (0.6, 0.6, 0.6), 0.3, metal=1.0)
M_CROCK = mat('crock', (0.88, 0.87, 0.82), 0.18, coat=0.6)                                     # white ironstone plates and cups
M_BLUE = mat('bluerim', (0.12, 0.2, 0.4), 0.2, coat=0.6)
M_BRASS = mat('brass', (0.75, 0.55, 0.25), 0.25, metal=1.0)
M_IGLASS = mat('iglass', (0.9, 0.92, 0.92), 0.02, trans=1.0, ior=1.5)

# shell: floor, ceiling, the plaster lining of the outer walls (with the same holes), the two partitions with their doorways
inn(box('floor', (IX1 - KIT_X0 + 0.4, IY1 - IY0, 0.06), ((IX1 + KIT_X0) / 2, (IY0 + IY1) / 2, FL - 0.03), M_FLOOR))
inn(box('ceiling', (IX1 - KIT_X0 + 0.4, IY1 - IY0, 0.08), ((IX1 + KIT_X0) / 2, (IY0 + IY1) / 2, CEIL + 0.04), M_CEIL))
for k in range(9): inn(box(f'joist{k}', (0.12, IY1 - IY0, 0.18), (KIT_X0 + 0.5 + k * (IX1 - KIT_X0) / 9, (IY0 + IY1) / 2, CEIL - 0.09), M_CEIL))
def lining(name, p0, u, w, holes, nrm):
    hs = [(a_, b_ - (G0 - FOUND) - (FL - G0), c_, d_ - (G0 - FOUND) - (FL - G0)) for a_, b_, c_, d_ in holes]
    return inn(wall_holes(name, p0, u, (0, 0, 1), w, CEIL - FL, 0.02, [h for h in hs if h[3] > 0], M_PLAST, nrm=nrm))
def shift(hs, du): return [(a_ - du, b_, c_ - du, d_) for a_, b_, c_, d_ in hs]
lining('lin_s', (KIT_X0, IY0, FL), (1, 0, 0), IX1 - KIT_X0, shift(S_HOLES, KIT_X0 - BX0), (0, 1, 0))
lining('lin_n', (KIT_X0, IY1 - 0.02, FL), (1, 0, 0), IX1 - KIT_X0, shift(N_HOLES, KIT_X0 - BX0), (0, 1, 0))
lining('lin_e', (IX1 - 0.02, IY0, FL), (0, 1, 0), IY1 - IY0, shift(E_HOLES, IY0 - BY0), (1, 0, 0))
# west wall of the kitchen (a chimney breast for the range), partitions
inn(wall_holes('kit_w', (KIT_X0 - 0.15, IY0, FL), (0, 1, 0), (0, 0, 1), IY1 - IY0, CEIL - FL, 0.15, [], M_PLAST, nrm=(1, 0, 0)))
RANGE_Y = (IY0 + IY1) / 2 + 0.3
inn(box('breast', (0.5, 2.0, CEIL - FL), (KIT_X0 + 0.25, RANGE_Y, (FL + CEIL) / 2), M_PLAST))
inn(wall_holes('part_k', (LOB_X0, IY0, FL), (0, 1, 0), (0, 0, 1), IY1 - IY0, CEIL - FL, 0.14,
               [(KDOOR_Y - IY0 - KDOOR_W / 2, 0.0, KDOOR_Y - IY0 + KDOOR_W / 2, KDOOR_H)], M_PLAST, nrm=(1, 0, 0)))
inn(wall_holes('part_l', (LOB_X0, LOB_Y0, FL), (1, 0, 0), (0, 0, 1), IX1 - LOB_X0, CEIL - FL, 0.14, [], M_PLAST, nrm=(0, 1, 0)))
# dado boarding round the kitchen and lobby, a skirting
for nm_, sz_, c_ in (('dS', (LOB_X0 - KIT_X0, 0.03, 1.0), ((KIT_X0 + LOB_X0) / 2, IY0 + 0.035, FL + 0.5)),
                     ('dN', (IX1 - KIT_X0, 0.03, 1.0), ((KIT_X0 + IX1) / 2, IY1 - 0.035, FL + 0.5)),
                     ('dLs', (IX1 - LOB_X0, 0.03, 1.0), ((LOB_X0 + IX1) / 2, LOB_Y0 + 0.155, FL + 0.5))):
    inn(box(nm_, sz_, c_, M_DADO)); inn(box(nm_ + 'r', (sz_[0], 0.05, 0.05), (c_[0], c_[1] + (0.01 if c_[1] < 3 else -0.01), FL + 1.02), M_DADO))
for nm_, hs_, p0_, u_, n_ in (('s', S_HOLES, (BX0, BY0 + WT, FOUND), (1, 0, 0), (0, 1, 0)), ('n', N_HOLES, (BX0, BY1 - WT, FOUND), (1, 0, 0), (0, -1, 0))):
    for k, (a_, b_, c_, d_) in enumerate(hs_):
        c = Vector(p0_) + Vector(u_) * ((a_ + c_) / 2) + Vector((0, 0, (b_ + d_) / 2))
        if KIT_X0 < c.x < IX1:                                         # inside: a deep sill board, white shutters folded back
            inn(box(f'isill{nm_}{k}', (c_ - a_ + 0.1, WT * 0.9, 0.04), c + Vector(n_) * (WT * 0.45 - 0.05) - Vector((0, 0, (d_ - b_) / 2 + 0.02)), M_WOOD))
# window glass seen from inside: clear (the exterior dark pane is replaced by clear glass in interior shots)
M_WCLEAR = bpy.data.materials.new('wclear'); M_WCLEAR.use_nodes = True                 # clear glass that lets the light through (no caustics needed)
_gnt = M_WCLEAR.node_tree; _gnt.nodes.remove(_gnt.nodes['Principled BSDF'])
_gtr = _gnt.nodes.new('ShaderNodeBsdfTransparent'); _gtr.inputs['Color'].default_value = (0.92, 0.94, 0.95, 1)
_ggl = _gnt.nodes.new('ShaderNodeBsdfGlossy'); _ggl.inputs['Roughness'].default_value = 0.04
_gmx = _gnt.nodes.new('ShaderNodeMixShader'); _gmx.inputs['Fac'].default_value = 0.1
_gnt.links.new(_gtr.outputs[0], _gmx.inputs[1]); _gnt.links.new(_ggl.outputs[0], _gmx.inputs[2]); _gnt.links.new(_gmx.outputs[0], _gnt.nodes['Material Output'].inputs['Surface'])

# ---- the kitchen: the range in the breast, a kettle; the table and four chairs (one pushed back a little); the dresser with plates; the lamps; the clock
RG = Vector((KIT_X0 + 0.55, RANGE_Y, FL))
inn(box('range', (0.65, 1.25, 0.82), RG + Vector((0, 0, 0.41)), M_CI, bv=0.02))
inn(box('rangetop', (0.72, 1.32, 0.05), RG + Vector((0.02, 0, 0.845)), M_CI, bv=0.01))
for k, dy in enumerate((-0.35, 0.35)):
    inn(box(f'ovendoor{k}', (0.04, 0.48, 0.45), RG + Vector((0.34, dy, 0.42)), M_CI, bv=0.01))
    inn(tube(f'ovenh{k}', [RG + Vector((0.37, dy - 0.15, 0.6)), RG + Vector((0.4, dy - 0.15, 0.6)), RG + Vector((0.4, dy + 0.15, 0.6)), RG + Vector((0.37, dy + 0.15, 0.6))], 0.008, M_STEEL, seg=6))
inn(box('rangerail', (0.03, 1.3, 0.03), RG + Vector((0.4, 0, 0.78)), M_STEEL))
inn(box('rangehood', (0.4, 1.4, 0.15), RG + Vector((0.0, 0, 1.4)), M_CI))
inn(box('mantel', (0.35, 2.1, 0.06), Vector((KIT_X0 + 0.65, RANGE_Y, FL + 1.62)), M_DWOOD))
KETTLE = inn(lathe('kettle', [(0.0, 0.0), (0.13, 0.0), (0.15, 0.06), (0.14, 0.15), (0.09, 0.2), (0.05, 0.21), (0.0, 0.21)], 24, M_CI, None, loc=RG + Vector((0.05, 0.3, 0.87))))
inn(tube('kspout', [RG + Vector((0.18, 0.3, 0.93)), RG + Vector((0.25, 0.3, 1.0)), RG + Vector((0.3, 0.3, 1.04))], 0.018, M_CI, seg=8))
inn(tube('khandle', [RG + Vector((0.05, 0.22, 1.06)), RG + Vector((0.05, 0.3, 1.16)), RG + Vector((0.05, 0.38, 1.06))], 0.01, M_CI, seg=6))
for k, (dx, dy) in enumerate(((0.0, -0.3), (-0.05, 0.05))):            # pans
    inn(lathe(f'pan{k}', [(0.0, 0.0), (0.12, 0.0), (0.13, 0.1), (0.0, 0.1)], 20, M_CI, None, loc=RG + Vector((dx, dy, 0.87))))
TB = Vector((-4.4, 2.0, FL))                                           # table
inn(box('tabletop', (1.7, 0.95, 0.05), TB + Vector((0, 0, 0.75)), M_SCRUB, bv=0.008))
inn(box('apron', (1.55, 0.8, 0.1), TB + Vector((0, 0, 0.67)), M_WOOD))
for sx in (-1, 1):
    for sy in (-1, 1): inn(lathe(f'tleg{sx}{sy}', [(0.035, 0.0), (0.03, 0.55), (0.04, 0.62), (0.04, 0.72), (0.0, 0.72)], 10, M_WOOD, None, loc=TB + Vector((sx * 0.75, sy * 0.38, 0))))
def chair(nm_, p, a_, m_):
    c = empty(nm_, loc=p); c.rotation_euler = (0, 0, a_); inn(c)
    inn(box(nm_ + 'seat', (0.42, 0.4, 0.04), (0, 0, 0.45), m_, parent=c, bv=0.006))
    for sx in (-1, 1):
        for sy in (-1, 1): inn(tube(nm_ + f'l{sx}{sy}', [(sx * 0.18, sy * 0.17, 0.0), (sx * 0.18, sy * 0.17, 0.45)], 0.018, m_, parent=c, seg=8))
        inn(tube(nm_ + f'b{sx}', [(sx * 0.18, 0.18, 0.45), (sx * 0.19, 0.21, 0.92)], 0.017, m_, parent=c, seg=8))
    for zz in (0.62, 0.78, 0.9): inn(box(nm_ + f'rl{zz}', (0.38, 0.025, 0.04 if zz < 0.9 else 0.07), (0, 0.19 + (zz - 0.45) * 0.06, zz), m_, parent=c))
    return c
CHAIRS = [chair('ch0', TB + Vector((-0.45, -0.72, 0)), R(180) + R(4), M_WOOD), chair('ch1', TB + Vector((0.45, -0.72, 0)), R(180) - R(3), M_WOOD),
          chair('ch2', TB + Vector((-0.4, 0.72, 0)), R(2), M_WOOD), chair('ch3', TB + Vector((1.25, 0.15, 0)), R(-75), M_WOOD)]   # ch3: pushed back, turned
# on the table: three plates stacked, cups upside down on their saucers, a bread board, a teapot -- laid away tidily
def plate(nm_, p, r_=0.12):
    return inn(lathe(nm_, [(0.0, 0.0), (r_ * 0.6, 0.0), (r_ * 0.65, 0.004), (r_, 0.018), (r_ * 0.98, 0.021), (r_ * 0.62, 0.01), (0.0, 0.012)], 32, M_CROCK, None, loc=p))
for k in range(4): plate(f'pl{k}', TB + Vector((-0.45, 0.05, 0.775 + 0.014 * k)))
for k in range(3):
    p = TB + Vector((0.15 + 0.2 * k, 0.18, 0.775)); plate(f'sc{k}', p, 0.075)
    inn(lathe(f'cup{k}', [(0.0, 0.07), (0.045, 0.07), (0.05, 0.03), (0.038, 0.0), (0.0, 0.0)], 20, M_CROCK, None, loc=p + Vector((0, 0, 0.012))))
inn(box('breadbd', (0.36, 0.24, 0.025), TB + Vector((0.4, -0.2, 0.787)), M_SCRUB, bv=0.005))
inn(lathe('teapot', [(0.0, 0.0), (0.07, 0.0), (0.1, 0.05), (0.095, 0.12), (0.06, 0.15), (0.03, 0.16), (0.035, 0.18), (0.0, 0.185)], 24, M_BLUE, None, loc=TB + Vector((-0.05, -0.15, 0.775))))
inn(tube('tpspout', [TB + Vector((0.04, -0.15, 0.82)), TB + Vector((0.12, -0.15, 0.88)), TB + Vector((0.16, -0.15, 0.92))], 0.012, M_BLUE, seg=8))
# the dresser on the north wall: base cupboard, a rack of plates on edge, cups on hooks
DR = Vector((-4.6, IY1 - 0.26, FL))
inn(box('drbase', (1.6, 0.5, 0.85), DR + Vector((0, 0, 0.425)), M_DWOOD, bv=0.01))
inn(box('drtop', (1.66, 0.55, 0.04), DR + Vector((0, 0, 0.87)), M_DWOOD))
inn(box('drback', (1.6, 0.04, 1.2), DR + Vector((0, 0.2, 1.5)), M_DWOOD))
for zz in (1.15, 1.5, 1.85): inn(box(f'drsh{zz}', (1.6, 0.25, 0.03), DR + Vector((0, 0.08, zz)), M_DWOOD))
for k, zz in enumerate((1.15, 1.5)):
    for j in range(7):
        pl = plate(f'dp{k}{j}', DR + Vector((-0.66 + 0.22 * j, 0.14, zz + 0.12)), 0.11); pl.rotation_euler = (R(-78), 0, 0)
for j in range(6):
    inn(lathe(f'hcup{j}', [(0.0, 0.0), (0.04, 0.0), (0.05, 0.04), (0.045, 0.07), (0.0, 0.07)], 16, M_CROCK if j % 2 else M_BLUE, None, loc=DR + Vector((-0.6 + 0.24 * j, 0.0, 1.78))))
# the lamps: two brass lamps on the end of the dresser top, trimmed and ready (the station's spare lamps), and a folded cloth
LAMPS = []
for k, dx in enumerate((0.45, 0.7)):
    try:
        lp = P.place('ph:Lantern_01', loc=DR + Vector((dx, -0.08, 0.89)), rot_deg=20 + 40 * k, height=0.36, name=f'lamp{k}'); LAMPS.append(lp); inn(lp)
        for ch_ in lp.children_recursive: inn(ch_)
    except Exception as e_: print('lamp skipped', e_)
inn(box('cloth', (0.25, 0.18, 0.02), DR + Vector((0.15, -0.05, 0.9)), mat('cloth', (0.75, 0.72, 0.65), 0.95, sheen=0.5)))
# the clock: a plain round wall clock over the dresser
CLK = DR + Vector((0.0, 0.17, 2.35))
inn(lathe('clockcase', [(0.0, 0.0), (0.2, 0.0), (0.21, 0.05), (0.2, 0.07), (0.0, 0.07)], 32, M_DWOOD, None, loc=CLK)); bpy.data.objects['clockcase'].rotation_euler = (R(90), 0, 0)
inn(prim('cylinder', 'clockface', mat('dial', (0.9, 0.88, 0.8), 0.4), loc=CLK + Vector((0, -0.071, 0)), rot=(R(90), 0, 0), vertices=32, radius=0.17, depth=0.004))
for k in range(12):
    a_ = 2 * math.pi * k / 12
    inn(box(f'tick{k}', (0.008, 0.003, 0.03), CLK + Vector((0.15 * math.sin(a_), -0.075, 0.15 * math.cos(a_))), M_CI, rot=(0, -a_, 0)))
HANDH = inn(box('handh', (0.012, 0.003, 0.09), CLK + Vector((0, -0.078, 0.035)), M_CI)); HANDM = inn(box('handm', (0.008, 0.003, 0.13), CLK + Vector((0, -0.08, 0.055)), M_CI))
HANDH.rotation_euler = (0, R(-130), 0); HANDM.rotation_euler = (0, R(40), 0)
# a rag rug by the range, a bucket and a coal scuttle
inn(box('rug', (1.2, 0.8, 0.012), RG + Vector((0.95, 0, 0.006)), noisy(mat('rug', (0.16, 0.07, 0.05), 0.95), 60.0, 0.4, 0.05)))
try:
    bk = P.place('ph:wooden_bucket_01', loc=Vector((KIT_X0 + 0.45, IY0 + 0.55, FL)), rot_deg=30, height=0.32, name='bucket'); inn(bk)
    for ch_ in bk.children_recursive: inn(ch_)
except Exception as e_: print('bucket skipped', e_)

# ---- the lobby: the peg rail on the north wall (right of the door as you come in): three turned pegs; the coat on the third. A bench below.
PEG_Y = IY1 - 0.02; PEG_Z = FL + 1.72
inn(box('pegrail', (1.5, 0.03, 0.12), Vector((-0.45, PEG_Y - 0.015, PEG_Z)), M_DWOOD, bv=0.005))
PEGS = [Vector((-1.0 + 0.45 * k, PEG_Y - 0.03, PEG_Z)) for k in range(3)]
for k, p in enumerate(PEGS):
    pg = inn(lathe(f'peg{k}', [(0.0, 0.0), (0.016, 0.0), (0.012, 0.06), (0.022, 0.085), (0.0, 0.095)], 12, M_DWOOD, None, loc=p)); pg.rotation_euler = (R(-100), 0, 0)
inn(box('bench', (1.4, 0.38, 0.04), Vector((-0.45, IY1 - 0.24, FL + 0.44)), M_DWOOD))
for sx in (-1, 1): inn(box(f'benchend{sx}', (0.04, 0.36, 0.44), Vector((-0.45 + sx * 0.66, IY1 - 0.24, FL + 0.22)), M_DWOOD))
for k, dx in enumerate((-0.15, 0.05)):                                  # one pair of indoor shoes under the bench
    sh = inn(prim('uv_sphere', f'shoe{k}', mat(f'shoe{k}', (0.05, 0.035, 0.025), 0.45, coat=0.3), loc=Vector((-0.2 + dx, IY1 - 0.3, FL + 0.04)), segments=16, ring_count=8, radius=1.0))
    sh.scale = (0.05, 0.13, 0.045)
# light: daylight through the windows and the open door (portals help Cycles find it), a soft bounce
PORTALS = []
for nm_, c, n, w, h, u in WIN:
    if KIT_X0 - 0.5 < c.x < IX1 + 1 and (abs(n.y) > 0.5):
        lt = bpy.data.lights.new('pt' + nm_, 'AREA'); lt.shape = 'RECTANGLE'; lt.size = w; lt.size_y = h; lt.cycles.is_portal = True
        o = bpy.data.objects.new('pt' + nm_, lt); S.collection.objects.link(o); o.location = c - n * 0.05
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (n).to_track_quat('Z', 'Y'); PORTALS.append(o); inn(o)
WINLT = []                                                             # the grey sky through each window, as a soft light just outside it
for nm_, c, n, w, h, u in WIN:
    if KIT_X0 - 0.5 < c.x < IX1 + 1 and abs(n.y) > 0.5:
        WINLT.append(inn(light_at('wl' + nm_, 'AREA', c + n * 0.6, c - n, 260.0, (0.82, 0.88, 1.0), max(w, h) * 1.3)))
DOORLT = inn(light_at('doorlt', 'AREA', Vector((BX1 + 1.2, DOOR_Y, G0 + 1.3)), Vector((BX1 - 2, DOOR_Y, G0 + 1.0)), 220.0, (0.82, 0.88, 1.0), 1.8))
for l_ in WINLT + [DOORLT]: l_.visible_camera = False; l_.visible_glossy = False
PEGLT = inn(light_at('peglt', 'AREA', Vector((0.9, IY1 - 1.3, FL + 2.3)), Vector((-0.6, IY1, FL + 1.3)), 45.0, (0.85, 0.9, 1.0), 0.9))   # soft daylight from the open door onto the pegs
PEGLT.visible_camera = False; PEGLT.visible_glossy = False
INFILL = light_at('infill', 'AREA', Vector((-4.2, 2.0, CEIL - 0.1)), Vector((-4.2, 2.0, FL)), 30.0, (0.85, 0.9, 1.0), 3.0); inn(INFILL)
INFILL.visible_camera = False
print('inside built', len(INSIDE))
