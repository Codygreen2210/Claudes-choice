# ================================================================ below deck: the hold under the open fore hatch (barrels of alcohol standing in 3.5 ft of water),
# the galley (neat, stowed, stores for six months; water a foot deep on its floor, per the court testimony), and the aft cabin.
def proto(pid, height=None, scale=1.0):
    """import a prop once, hidden, to copy from"""
    r = P.place(pid, loc=(0, 0, -500), height=height, scale=scale); r.hide_render = True
    for o in r.children_recursive: o.hide_render = True
    return r
def inst(pr, nm_, loc, rot=(0, 0, 0), s=1.0, parent=None):
    """a linked copy of a prop (shares the mesh data)"""
    r = empty(nm_); r.location = loc; r.rotation_euler = rot; sc = pr.scale[0] * s; r.scale = (sc, sc, sc)
    def cp(src, par):
        for c in src.children:
            o = c.copy(); S.collection.objects.link(o); o.parent = par; o.matrix_parent_inverse = c.matrix_parent_inverse.copy(); o.hide_render = False; cp(c, o)
    cp(pr, r)
    if parent: r.parent = parent
    return r
INSIDE_HOLD = []; INSIDE_GAL = []; INSIDE_CAB = []
def ih(o): INSIDE_HOLD.append(o); return ship(o)
def ig(o): INSIDE_GAL.append(o); return ship(o)
def ic(o): INSIDE_CAB.append(o); return ship(o)

# ---- the hold: barrels lying on their sides in tiers (bilge and cantline), the ceiling (inner planking), the water
PR_BARREL = proto('ph:wine_barrel_01', height=0.82)
HOLD_FL = -2.55; HOLD_WL = HOLD_FL + 1.07                                # 3.5 ft of water over the hold floor
_rb = np.random.RandomState(21)
for tier in range(3):
    for i, x in enumerate(np.arange(7.4, 13.2, 0.84)):
        for j, y in enumerate(np.arange(-2.4 + 0.34 * (tier % 2), 2.5, 0.68)):
            if abs(y) > hb(x) - 0.55 - tier * 0.05: continue
            if tier == 2 and abs(x - FORE_H[0] - 0.3) < 0.45 and abs(y - 0.3) < 0.45: continue     # a gap under the hatch: we look down into the dark water between them
            z = HOLD_FL + 0.31 + tier * 0.56
            o = inst(PR_BARREL, f'bar{tier}_{i}_{j}', Vector((x + _rb.uniform(-0.05, 0.05), y, z)), (R(90) + R(_rb.uniform(-4, 4)), 0, R(90) + R(_rb.uniform(-6, 6))))
            ih(o)
ih(box('holdfloor', (8.0, 6.0, 0.08), (10.0, 0, HOLD_FL - 0.04), M_INNER))
M_BILGE = mat('bilge', (0.012, 0.014, 0.01), 0.05, ior=1.33)
_bnt = M_BILGE.node_tree; _bbm = _bnt.nodes.new('ShaderNodeBump'); _bbm.inputs['Strength'].default_value = 0.25
_bnt.links.new(tnoise(_bnt, coord(_bnt, 'Object'), 2.2, 4.0, 0.0), _bbm.inputs['Height']); _bnt.links.new(_bbm.outputs['Normal'], bsdf(M_BILGE).inputs['Normal'])
def _water_grid(nm_, x0, x1, y0, y1, nu, nv, m):
    vs = [(lerp(x0, x1, i / nu), lerp(y0, y1, j / nv), 0.0) for i in range(nu + 1) for j in range(nv + 1)]
    fs = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
    return mesh(nm_, vs, fs, m)
HOLDW = ih(_water_grid('holdwater', 6.8, 13.6, -3.2, 3.2, 40, 36, M_BILGE))
_HW0 = np.array([v.co[:] for v in HOLDW.data.vertices])
def slosh(o, base, z0, t, roll, amp=0.05, k1=1.3, k2=1.7):
    """water that stays level while the ship rolls round it (it tilts against the roll), with a slow slosh"""
    P_ = base.copy(); y = P_[:, 1]; x = P_[:, 0]
    P_[:, 2] = z0 - math.tan(roll) * y * 0.85 + amp * np.sin(x * k1 + t * 1.6) * np.cos(y * k2 - t * 1.1) + 0.6 * amp * np.sin(y * 3.1 + t * 2.2)
    o.data.vertices.foreach_set('co', P_.reshape(-1)); o.data.update()
HOLD_LT = light_at('holdlt', 'AREA', Vector((FORE_H[0], 0, deck_z(FORE_H[0]) + 0.3)), Vector((FORE_H[0], 0, HOLD_FL)), 160.0, (0.8, 0.85, 0.9), 1.5); ih(HOLD_LT)

# ---- the galley: forward part of the forward house. Stove against the forward wall, its pipe up through the roof; shelves of stowed pots and plates;
# the stores: casks, crates, sacks; a lantern; water sloshing a foot deep over the floor
GX0, GX1 = 4.08, FH_X1 - FH_T                                          # galley interior x
STOVE_C = Vector((5.72, 0.6, FH_FLOOR))
M_CAST = noisy(mat('castiron', (0.03, 0.03, 0.032), 0.6, metal=0.7), 40.0, 0.35, 0.2); haze(M_CAST)
ig(box('stove', (0.75, 0.95, 0.72), STOVE_C + Vector((0, 0, 0.36)), M_CAST, bv=0.02))
ig(box('stovetop', (0.8, 1.0, 0.04), STOVE_C + Vector((0, 0, 0.74)), M_CAST))
for k in range(2): ig(lathe(f'stovering{k}', [(0.0, 0.0), (0.13, 0.0), (0.13, 0.015), (0.0, 0.015)], 20, M_CAST, None, loc=STOVE_C + Vector((-0.05, -0.2 + 0.4 * k, 0.76))))
ig(box('stoverail', (0.03, 1.0, 0.03), STOVE_C + Vector((-0.42, 0, 0.82)), M_BRASS))
ig(box('stovedoor', (0.02, 0.4, 0.3), STOVE_C + Vector((-0.38, -0.2, 0.32)), M_CAST))
ig(tube('stovepipein', [Vector((5.6, 0.6, STOVE_C.z + 0.74)), Vector((5.6, 0.6, FH_Z0 + FH_H))], 0.07, M_CAST, seg=12))
PR_POT = proto('ph:brass_pot_01', height=0.22); PR_PLATE = proto('ph:carved_wooden_plate', height=0.03); PR_TEA = proto('ph:tea_set_01', height=0.16)
PR_CRATE = proto('ph:wooden_crate_01', height=0.5); PR_LANT = proto('ph:wooden_lantern_01', height=0.32); PR_BUCK = proto('ph:wooden_bucket_02', height=0.3)
SHELF_Y = FH_HW - FH_T - 0.17
for k, z in enumerate((1.05, 1.45)):                                    # shelves on the port wall, each with a fiddle rail (stowed for sea)
    ig(box(f'gshelf{k}', (1.9, 0.32, 0.03), (5.15, SHELF_Y, FH_FLOOR + z), M_DWOOD))
    ig(box(f'gfiddle{k}', (1.9, 0.02, 0.06), (5.15, SHELF_Y - 0.15, FH_FLOOR + z + 0.04), M_DWOOD))
for k in range(5): ig(inst(PR_PLATE, f'gplate{k}', Vector((4.45 + k * 0.05, SHELF_Y + 0.08, FH_FLOOR + 1.07)), (R(80), 0, R(90))))     # plates stood in a rack
ig(inst(PR_TEA, 'gtea', Vector((5.3, SHELF_Y, FH_FLOOR + 1.065)), (0, 0, R(20))))
for k in range(3): ig(inst(PR_POT, f'gpot{k}', Vector((4.5 + 0.42 * k, SHELF_Y, FH_FLOOR + 1.465)), (0, 0, R(30 * k))))
for k in range(4): ig(tube(f'ghook{k}', [Vector((4.4 + 0.35 * k, SHELF_Y + 0.12, FH_FLOOR + 1.85)), Vector((4.4 + 0.35 * k, SHELF_Y + 0.05, FH_FLOOR + 1.78))], 0.008, M_IRON, seg=5))
for k, (x, y, rz, zz) in enumerate(((4.4, 1.25, 90, 0.0), (4.95, 1.25, 86, 0.0))):
    ig(inst(PR_CRATE, f'gcrate{k}', Vector((x, y, FH_FLOOR + zz)), (0, 0, R(rz)), 0.8))
ig(inst(PR_BARREL, 'gcask', Vector((5.0, -1.25, FH_FLOOR + 0.3)), (R(90), 0, 0), 0.85))
ig(inst(PR_BARREL, 'gcask2', Vector((5.65, -1.3, FH_FLOOR)), (0, 0, R(15)), 0.85))
M_SACK = pbr('ph:hessian_230', 2.0, 'sack', tint=(0.3, 0.27, 0.22), bump=1.0, boxp=True, sat=0.6)
for k, (x, y, rz) in enumerate(((4.35, 0.5, 10), (4.42, 0.02, -15))):                 # flour and bread sacks, slumped against the partition
    sk = ig(box(f'gsack{k}', (0.34, 0.42, 0.55), (x, y, FH_FLOOR + 0.27), M_SACK, rot=(R(6), R(-8), R(rz)))); subsurf(sk, 1)
    sk.data.vertices[0].co.z -= 0.05; sk.modifiers.new('tw', 'SIMPLE_DEFORM').deform_method = 'TAPER'; sk.modifiers['tw'].factor = -0.35
GLANT = ig(inst(PR_LANT, 'glant', Vector((5.0, 0.0, FH_FLOOR + 1.45))))
M_GWAT = mat('galleywater', (0.02, 0.022, 0.02), 0.04, ior=1.33); haze(M_GWAT)
_gnt = M_GWAT.node_tree; _gbm = _gnt.nodes.new('ShaderNodeBump'); _gbm.inputs['Strength'].default_value = 0.2
_gnt.links.new(tnoise(_gnt, coord(_gnt, 'Object'), 4.0, 4.0, 0.0), _gbm.inputs['Height']); _gnt.links.new(_gbm.outputs['Normal'], bsdf(M_GWAT).inputs['Normal'])
GALW = ig(_water_grid('galwater', GX0 + 0.02, GX1 - 0.02, -FH_HW + FH_T + 0.02, FH_HW - FH_T - 0.02, 18, 16, M_GWAT))
_GW0 = np.array([v.co[:] for v in GALW.data.vertices])
GAL_FILL = light_at('galfill', 'AREA', Vector((4.6, -1.2, FH_FLOOR + 1.8)), Vector((5.6, 0.8, FH_FLOOR + 0.6)), 45.0, (0.75, 0.8, 0.9), 1.0); ig(GAL_FILL)
GAL_WIN = light_at('galwin', 'AREA', Vector((5.7, -1.95, FH_FLOOR + 1.35)), Vector((5.6, 1.0, FH_FLOOR + 0.8)), 30.0, (0.78, 0.84, 0.92), 0.5); ig(GAL_WIN)

# ---- the aft cabin: the captain's bunk aft to port, his daughter's things, the melodeon, the sword under the bunk; the table under the skylight with
# the log slate and the log book; the chart desk with the empty instrument cases; a lamp swinging from the beam
M_PANEL = pbr('ph:dark_wood', 1.8, 'panel', tint=(0.7, 0.62, 0.55), bump=0.6, boxp=True, sat=0.55)
M_CFLOOR = pbr('ph:old_wood_floor', 0.8, 'cabfloor', tint=(0.55, 0.5, 0.45), bump=0.8)
M_BLANK = pbr('ph:wool_boucle', 3.0, 'blanket', tint=(0.35, 0.32, 0.3), bump=0.8)
M_SHEET = noisy(mat('sheet', (0.55, 0.53, 0.48), 0.85, sheen=0.4), 30.0, 0.15, 0.05)
M_GING = pbr('ph:gingham_check', 5.0, 'gingham', tint=(0.9, 0.85, 0.85), bump=0.4, coord_='Generated')
ic(box('cabfloor', (CAB_X1 - CAB_X0 - 0.1, 2 * CAB_HW - 0.1, 0.06), ((CAB_X0 + CAB_X1) / 2, 0, CAB_FL + 0.03), M_CFLOOR))
for sd in (-1, 1):                                                       # panelling over the inside of the trunk walls
    ic(box(f'cabwainsc{sd}', (CAB_X1 - CAB_X0 - 0.2, 0.02, 1.0), ((CAB_X0 + CAB_X1) / 2, sd * (CAB_HW - CAB_T - 0.01), CAB_FL + 0.5), M_PANEL))
for k in range(5): ic(box(f'cabbeam{k}', (0.12, 2 * CAB_HW, 0.14), (CAB_X0 + 0.6 + k * 1.3, 0, CAB_TOP - 0.07), M_PANEL))
# the bunk: a boxed double berth along the port side aft, a lee board, a hollow in the blanket and pillow where a small child lay
BK_X0, BK_X1 = CAB_X0 + 0.15, CAB_X0 + 2.15; BK_Y0, BK_Y1 = CAB_HW - CAB_T - 1.25, CAB_HW - CAB_T - 0.02; BK_Z = CAB_FL + 0.62
ic(box('bunkbase', (BK_X1 - BK_X0, BK_Y1 - BK_Y0, 0.05), ((BK_X0 + BK_X1) / 2, (BK_Y0 + BK_Y1) / 2, BK_Z), M_PANEL))
ic(box('bunkfront', (BK_X1 - BK_X0, 0.05, 0.42), ((BK_X0 + BK_X1) / 2, BK_Y0 + 0.025, BK_Z + 0.08), M_PANEL, bv=0.01))     # lee board
ic(box('bunkend', (0.05, BK_Y1 - BK_Y0, 0.9), (BK_X1 + 0.02, (BK_Y0 + BK_Y1) / 2, BK_Z + 0.3), M_PANEL))
def _bedding(nm_, z0, thick, m, dent):
    nu, nv = 30, 18; vs = []; fs = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            u_ = i / nu; v_ = j / nv; x = lerp(BK_X0 + 0.05, BK_X1 - 0.05, u_); y = lerp(BK_Y0 + 0.08, BK_Y1 - 0.03, v_)
            z = z0 + thick * (1 - (2 * v_ - 1) ** 6) * (1 - (2 * u_ - 1) ** 8) + 0.025 * mnoise.noise(Vector((u_ * 6, v_ * 5, 0.7)))
            dx, dy, dl = dent; d_ = ((x - dx) / 0.32) ** 2 + ((y - dy) / 0.17) ** 2
            z -= 0.06 * math.exp(-d_ * 2.0)
            vs.append((x, y, z))
    for i in range(nu):
        for j in range(nv): fs.append((i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1))
    o = mesh(nm_, vs, fs, m); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.015; return ic(o)
DENT = (BK_X0 + 0.75, (BK_Y0 + BK_Y1) / 2 + 0.05, 0)                    # a hollow the size of a small child, near the pillow
_bedding('mattress', BK_Z + 0.03, 0.14, M_SHEET, (0, 0, 0))
_bedding('blanket', BK_Z + 0.16, 0.06, M_BLANK, DENT)
PILLOW = ic(prim('uv_sphere', 'pillow', M_SHEET, loc=(BK_X0 + 0.32, (BK_Y0 + BK_Y1) / 2 + 0.1, BK_Z + 0.27), segments=24, ring_count=12, radius=1.0))
PILLOW.scale = (0.2, 0.33, 0.07); subsurf(PILLOW, 1)
ic(prim('uv_sphere', 'pillowdent', M_SHEET, loc=(BK_X0 + 0.32, (BK_Y0 + BK_Y1) / 2 + 0.05, BK_Z + 0.33), segments=16, ring_count=8, radius=1.0)).scale = (0.08, 0.1, 0.02)
# the child's things: a little gingham dress over the bunk board, a rag doll, wooden blocks, a small toy boat
def dress_mesh():
    nu, nv = 16, 14; vs = []; fs = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            a_ = 2 * math.pi * i / nu; v_ = j / nv; w_ = lerp(0.11, 0.26, v_ ** 0.8); d_ = lerp(0.06, 0.08, v_)
            vs.append((w_ * math.cos(a_), d_ * math.sin(a_) * (0.35 + 0.65 * v_), -0.5 * v_))
    for i in range(nu):
        for j in range(nv): fs.append((i * (nv + 1) + j, i * (nv + 1) + j + 1, ((i + 1) % (nu + 1)) * (nv + 1) + j + 1, ((i + 1) % (nu + 1)) * (nv + 1) + j))
    o = mesh('dress', vs, fs, M_GING); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.006; uvo = o.data.uv_layers.new(name='UVMap'); return o
DRESS = ic(dress_mesh()); DRESS.location = (BK_X1 - 0.45, BK_Y0 + 0.02, BK_Z + 0.55); DRESS.rotation_euler = (R(-8), 0, R(90))     # hung over the lee board
for sd in (-1, 1): ic(tube(f'dsleeve{sd}', [Vector((BK_X1 - 0.45 + sd * 0.1, BK_Y0 + 0.02, BK_Z + 0.55)), Vector((BK_X1 - 0.45 + sd * 0.2, BK_Y0 - 0.01, BK_Z + 0.4))], 0.04, M_GING, seg=8))
M_RAG = noisy(mat('rag', (0.55, 0.45, 0.38), 0.9, sheen=0.5), 50.0, 0.2, 0.05); M_RAGD = mat('ragdress', (0.22, 0.08, 0.07), 0.85, sheen=0.4)
DOLL = empty('doll', loc=(BK_X0 + 1.3, (BK_Y0 + BK_Y1) / 2 - 0.1, BK_Z + 0.25)); ic(DOLL); DOLL.rotation_euler = (R(-80), R(10), R(-30))   # lying on the blanket
prim('uv_sphere', 'dollhead', M_RAG, DOLL, loc=(0, 0, 0.2), segments=16, ring_count=10, radius=0.055)
lathe('dollbody', [(0.0, 0.0), (0.07, 0.02), (0.06, 0.12), (0.035, 0.16), (0.0, 0.17)], 12, M_RAGD, DOLL)
for sd in (-1, 1):
    tube(f'dollarm{sd}', [(sd * 0.03, 0, 0.13), (sd * 0.09, 0.01, 0.06)], 0.014, M_RAG, DOLL, seg=6); tube(f'dollleg{sd}', [(sd * 0.025, 0, 0.02), (sd * 0.035, 0.01, -0.09)], 0.016, M_RAG, DOLL, seg=6)
for k in range(2): prim('uv_sphere', f'dolleye{k}', mat(f'dolleyem{k}', (0.01, 0.01, 0.01), 0.3), DOLL, loc=(-0.02 + 0.04 * k, -0.05, 0.21), segments=8, ring_count=6, radius=0.007)
M_BLOCK = [noisy(mat(f'block{k}', c, 0.6), 30.0, 0.2, 0.05) for k, c in enumerate(((0.35, 0.08, 0.05), (0.1, 0.18, 0.35), (0.5, 0.4, 0.1), (0.4, 0.33, 0.24)))]
_rbk = np.random.RandomState(5)
for k in range(6):
    p = Vector((-10.2 + _rbk.uniform(-0.4, 0.5), 0.9 + _rbk.uniform(-0.4, 0.3), CAB_FL + 0.06 + 0.025))
    ic(box(f'tblock{k}', (0.05, 0.05, 0.05), p + Vector((0, 0, 0.05 * (k == 5))), M_BLOCK[k % 4], bv=0.004, rot=(0, 0, R(_rbk.uniform(0, 90)))))
TOYB = empty('toyboat', loc=(-10.55, 1.25, CAB_FL + 0.06)); ic(TOYB); TOYB.rotation_euler = (R(4), R(12), R(-35))
mesh('toyhull', [(-0.14, 0, 0.0), (0.16, 0, 0.0), (-0.14, 0.05, 0.06), (0.16, 0.0, 0.07), (-0.14, -0.05, 0.06)], [(0, 1, 3, 2), (0, 4, 3, 1), (0, 2, 4), (2, 3, 4)], M_BLOCK[3], TOYB, smooth_=False)
tube('toymast', [(0.0, 0.0, 0.05), (0.0, 0.0, 0.25)], 0.006, M_DWOOD, TOYB, seg=5)
# the melodeon (a small reed organ) against the starboard side: case, lid open on the keys, pedals
MEL = empty('melodeon', loc=(CAB_X0 + CAB_T + 0.3, -0.35, CAB_FL + 0.06)); ic(MEL); MEL.rotation_euler = (0, 0, R(90))   # against the aft bulkhead, beside the bunk
M_ROSE = pbr('ph:dark_wood', 2.5, 'rosewood', tint=(0.5, 0.36, 0.28), bump=0.4, boxp=True, sat=0.6); bsdf(M_ROSE).inputs['Coat Weight'].default_value = 0.5
box('melcase', (1.05, 0.45, 0.32), (0, 0, 0.72), M_ROSE, parent=MEL, bv=0.02)
for sd in (-1, 1): box(f'melleg{sd}', (0.06, 0.4, 0.58), (sd * 0.46, 0.0, 0.29), M_ROSE, parent=MEL)
box('melpedals', (0.6, 0.22, 0.05), (0, -0.12, 0.08), M_ROSE, parent=MEL, rot=(R(-20), 0, 0))
box('mellid', (1.02, 0.3, 0.02), (0, 0.12, 0.98), M_ROSE, parent=MEL, rot=(R(-60), 0, 0))
M_IVORY = mat('ivory', (0.62, 0.58, 0.48), 0.35); M_EBONY = mat('ebony', (0.02, 0.02, 0.02), 0.3)
for k in range(29): box(f'melkey{k}', (0.03, 0.14, 0.02), (-0.43 + k * 0.031, -0.13, 0.885), M_IVORY, parent=MEL)
for k in range(29):
    if k % 7 in (0, 1, 3, 4, 5): box(f'melblk{k}', (0.017, 0.085, 0.02), (-0.43 + k * 0.031 + 0.0155, -0.11, 0.9), M_EBONY, parent=MEL)
for k in range(4): lathe(f'melstop{k}', [(0.0, 0.0), (0.012, 0.0), (0.012, 0.03), (0.0, 0.035)], 10, M_IVORY, MEL, loc=(-0.3 + 0.2 * k, 0.05, 0.92)).rotation_euler = (R(-90), 0, 0)
# the sword: sheathed, on the floor under the bunk (Deveau's 'sword under the bed')
PR_SWORD = proto('ph:wooden_handle_saber', height=None)
SWORD_BED = ic(inst(PR_SWORD, 'swordbed', Vector(((BK_X0 + BK_X1) / 2 + 0.25, BK_Y0 + 0.05, CAB_FL + 0.075)), (R(90), 0, R(-14))))   # half out from under the bunk
ic(box('underbunk', (BK_X1 - BK_X0, BK_Y1 - BK_Y0 - 0.1, 0.02), ((BK_X0 + BK_X1) / 2, (BK_Y0 + BK_Y1) / 2 + 0.05, CAB_FL + 0.065), M_CFLOOR))
# the table under the skylight (fixed to the deck), the log slate and the log book on it; chairs; the chart desk with the empty cases
TBL = Vector((SKY_X, 0.0, CAB_FL + 0.76))
ic(box('ctable', (1.8, 0.95, 0.05), TBL, M_PANEL, bv=0.01))
for k in range(2): ic(box(f'ctablefid{k}', (1.8, 0.02, 0.04), TBL + Vector((0, -0.47 + 0.94 * k, 0.04)), M_PANEL))
ic(box('ctableleg', (0.14, 0.14, 0.72), TBL + Vector((0, 0, -0.37)), M_PANEL))
PR_CHAIR = proto('ph:painted_wooden_chair_01', height=0.9)
ic(inst(PR_CHAIR, 'cchair0', Vector((SKY_X - 0.4, 0.85, CAB_FL + 0.06)), (0, 0, R(185))))
ic(inst(PR_CHAIR, 'cchair1', Vector((SKY_X + 0.6, 0.95, CAB_FL + 0.06)), (R(0), 0, R(200))))
CHAIR_TIP = ic(inst(PR_CHAIR, 'cchair2', Vector((SKY_X + 1.3, -0.3, CAB_FL + 0.06 + 0.22)), (R(82), 0, R(70))))   # one chair knocked over
F_CHALK = bpy.data.fonts.load(asset('NothingYouCouldDo-Regular.ttf')); F_INK = bpy.data.fonts.load(asset('CrimsonPro-Italic.ttf'))
M_SLATE = noisy(mat('slate', (0.035, 0.04, 0.045), 0.7), 18.0, 0.25, 0.15); M_CHALK = mat('chalk', (0.75, 0.75, 0.72), 0.9)
M_PAGE = noisy(mat('page', (0.42, 0.38, 0.3), 0.75), 30.0, 0.12, 0.05); M_INK = mat('ink', (0.03, 0.025, 0.04), 0.4)
def words(nm_, txt, font, size, loc, rot, m_, parent=None, sp=1.0, align='LEFT'):
    cu = bpy.data.curves.new(nm_, 'FONT'); cu.body = txt; cu.font = font; cu.size = size; cu.space_line = sp; cu.align_x = align
    o = bpy.data.objects.new(nm_, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m_)
    if parent: o.parent = parent
    return o
SLATE = empty('slate', loc=TBL + Vector((-0.3, -0.08, 0.035))); ic(SLATE); SLATE.rotation_euler = (0, 0, R(-8))
box('slateboard', (0.42, 0.3, 0.008), (0, 0, 0), M_SLATE, parent=SLATE)
for nm_, sz, lc in (('sfT', (0.46, 0.025, 0.016), (0, 0.162, 0)), ('sfB', (0.46, 0.025, 0.016), (0, -0.162, 0)), ('sfL', (0.025, 0.3, 0.016), (-0.218, 0, 0)), ('sfR', (0.025, 0.3, 0.016), (0.218, 0, 0))):
    box(nm_, sz, lc, M_PANEL, parent=SLATE)
words('slatetxt', 'Nov. 25th    8 A.M.\nEastern point of\nSt. Mary\'s bore\n6 miles S.S.W.', F_CHALK, 0.034, (-0.185, 0.1, 0.0055), (0, 0, 0), M_CHALK, SLATE, sp=1.08)
ic(box('chalkpc', (0.04, 0.008, 0.008), TBL + Vector((-0.02, -0.2, 0.03)), M_CHALK, rot=(0, 0, R(40))))
LOGB = empty('logbook', loc=TBL + Vector((0.4, 0.12, 0.03))); ic(LOGB); LOGB.rotation_euler = (0, 0, R(12))
box('logcov', (0.44, 0.3, 0.008), (0, 0, 0.0), noisy(mat('logcover', (0.12, 0.05, 0.035), 0.55), 25.0, 0.2, 0.1), parent=LOGB)
box('logpages', (0.42, 0.28, 0.02), (0, 0, 0.012), M_PAGE, parent=LOGB)
for k in range(10):
    box(f'logline{k}', (0.16 - 0.04 * (k % 3), 0.0015, 0.0005), (-0.1 + 0.2 * (k >= 5), 0.1 - 0.022 * (k % 5), 0.0225), M_INK, parent=LOGB)
# the chart desk on the starboard side: two cases lying open and empty (the sextant's, the chronometer's), empty pigeonholes
DESK = Vector((-7.6, -(CAB_HW - CAB_T - 0.32), CAB_FL + 0.78))
ic(box('desk', (1.4, 0.6, 0.05), DESK, M_PANEL, bv=0.01)); ic(box('deskbody', (1.4, 0.55, 0.72), DESK + Vector((0, 0.02, -0.38)), M_PANEL))
for i in range(4):
    for j in range(2): ic(box(f'pigeon{i}{j}', (0.32, 0.3, 0.02), DESK + Vector((-0.5 + 0.33 * i, -0.18, 0.25 + 0.22 * j)), M_PANEL))
ic(box('pigeonback', (1.4, 0.02, 0.5), DESK + Vector((0, -0.32, 0.27)), M_PANEL))
M_VELV = noisy(mat('velvet', (0.24, 0.025, 0.04), 0.8, sheen=0.9), 80.0, 0.2, 0.05)
def open_case(nm_, c, size, lid_ang, hollow):
    root = empty(nm_, loc=c); ic(root); root.rotation_euler = (0, 0, R(168))   # hinges towards the wall, open towards you
    w, d, h = size
    for k, (sz, lc) in enumerate((((w, 0.015, h), (0, d / 2, h / 2)), ((w, 0.015, h), (0, -d / 2, h / 2)), ((0.015, d, h), (w / 2, 0, h / 2)), ((0.015, d, h), (-w / 2, 0, h / 2)))):
        box(f'{nm_}w{k}', sz, lc, M_ROSE, parent=root)
    box(f'{nm_}b', (w, d, 0.012), (0, 0, 0.006), M_ROSE, parent=root)
    box(f'{nm_}in', (w - 0.03, d - 0.03, 0.01), (0, 0, h * 0.45), M_VELV, parent=root)
    hollow(root)
    lid = empty(f'{nm_}lidp', root, loc=(0, d / 2, h)); lid.rotation_euler = (R(lid_ang), 0, 0)
    box(f'{nm_}lid', (w, d, 0.02), (0, -d / 2, 0.0), M_ROSE, parent=lid); box(f'{nm_}lidin', (w - 0.03, d - 0.03, 0.005), (0, -d / 2, -0.012), M_VELV, parent=lid)
    for sd in (-1, 1): box(f'{nm_}hinge{sd}', (0.03, 0.01, 0.015), (sd * w * 0.3, d / 2, h), M_BRASS, parent=root)
    return root
def _sext_hollow(r):
    tube(r.name + 'h1', [(-0.12, -0.1, 0.06), (0.0, 0.09, 0.06), (0.12, -0.1, 0.06), (-0.12, -0.1, 0.06)], 0.012, mat(r.name + 'dk', (0.05, 0.01, 0.015), 0.9), r, seg=6)
def _chron_hollow(r):
    tube(r.name + 'h1', [Vector((0.07 * math.cos(a_), 0.07 * math.sin(a_), 0.07)) for a_ in np.linspace(0, 2 * math.pi, 25)], 0.008, M_BRASS, r, seg=6, caps=False)   # the empty gimbal ring
    prim('cylinder', r.name + 'h2', mat(r.name + 'dk2', (0.04, 0.01, 0.012), 0.9), r, loc=(0, 0, 0.064), vertices=24, radius=0.065, depth=0.004)
SEXT_CASE = open_case('sextcase', DESK + Vector((-0.25, 0.08, 0.025)), (0.38, 0.34, 0.13), -115, _sext_hollow)
CHRON_CASE = open_case('chroncase', DESK + Vector((0.35, 0.06, 0.025)), (0.24, 0.24, 0.16), -115, _chron_hollow)
# the sword drawn, laid on the table for the court's eyes (shot 8 only): the blade with dark stains (the court later found them not to be blood)
SWORD_TBL = ic(inst(PR_SWORD, 'swordtbl', TBL + Vector((-0.03, -0.38, 0.03)), (0, R(90), 0)))   # laid flat along the table's long side, forward of the slate and the chalk
bpy.context.view_layer.update()
_pinv = SWORD_TBL.parent.matrix_world.inverted() if SWORD_TBL.parent else Matrix()
_zmin = min((_pinv @ (o.matrix_world @ Vector(c))).z for o in SWORD_TBL.children_recursive if o.type == 'MESH' for c in o.bound_box)
SWORD_TBL.location.z += TBL.z + 0.025 + 0.002 - _zmin                      # resting on the top, not sunk into it
bpy.context.view_layer.update()
SWORD_TBL_PARTS = [SWORD_TBL] + list(SWORD_TBL.children_recursive)
def sword_axis():
    """the drawn sword's two ends (world), from its meshes' points"""
    pts = []
    for o in SWORD_TBL.children_recursive:
        if o.type == 'MESH': pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    c = sum(pts, Vector()) / len(pts); A = np.array([p - c for p in pts]); ev = np.linalg.eigh(A.T @ A)[1][:, -1]; d = Vector(ev)
    ts = [(p - c).dot(d) for p in pts]; return c + d * min(ts), c + d * max(ts)
# stains on the blade (dark, dried; the court's tests later found they were not blood)
M_STAIN = mat('stain', (0.075, 0.03, 0.016), 0.85)
bpy.context.view_layer.update(); _sa, _sb = sword_axis(); _rst = np.random.RandomState(12)
_dg = bpy.context.evaluated_depsgraph_get(); _ax = (_sb - _sa).normalized(); _sd = _ax.cross(Vector((0, 0, 1))).normalized(); _ns = 0
_swn = {o.name for o in SWORD_TBL.children_recursive}
for k in range(5):                                                  # five dried smears, each a few uneven blots across the blade's face
    c0 = _sa.lerp(_sb, 0.24 + 0.09 * k + _rst.uniform(-0.03, 0.03))
    for j in range(5):
        p = c0 + _ax * _rst.uniform(-0.03, 0.03) + _sd * _rst.uniform(-0.03, 0.03)
        _hit, _hl, _hn, _hi, _ho, _hm = S.ray_cast(_dg, p + Vector((0, 0, 0.2)), Vector((0, 0, -1)))
        if not (_hit and _ho is not None and _ho.name in _swn): continue      # only where the ray lands on the blade
        o = prim('uv_sphere', f'stain{_ns}', M_STAIN, loc=_hl + Vector((0, 0, 0.0005)), segments=10, ring_count=5, radius=1.0); _ns += 1
        o.scale = (_rst.uniform(0.006, 0.018), _rst.uniform(0.003, 0.008), 0.0006)
        o.rotation_euler.z = math.atan2(_ax.y, _ax.x) + _rst.uniform(-0.6, 0.6); o.parent = SWORD_TBL; o.matrix_parent_inverse = SWORD_TBL.matrix_world.inverted()
print('stains', _ns)
SWORD_TBL_PARTS = [SWORD_TBL] + list(SWORD_TBL.children_recursive)
# the lamp: a brass oil lamp hanging from the beam over the table; it swings as she rolls (it is out)
LAMP = empty('lamp', loc=(SKY_X + 0.7, 0.3, CAB_TOP - 0.15)); ic(LAMP)
tube('lampchain', [(0, 0, 0), (0, 0, -0.4)], 0.005, M_BRASS, LAMP, seg=5)
lathe('lampbody', [(0.0, -0.4), (0.06, -0.4), (0.07, -0.48), (0.08, -0.56), (0.05, -0.62), (0.0, -0.63)], 20, M_BRASS, LAMP)
lathe('lampchim', [(0.035, -0.26), (0.04, -0.32), (0.055, -0.36), (0.04, -0.4), (0.0, -0.4)], 20, M_GLASS, LAMP)
# the companion stair down from the forward door
for k in range(6):
    ic(box(f'cstep{k}', (0.24, 0.8, 0.04), (CAB_X1 - 0.3 - k * 0.22, 0, CAB_TOP - 0.25 - (k + 1) * (CAB_TOP - 0.25 - CAB_FL) / 7), M_PANEL))
for sd in (-1, 1): ic(box(f'cstring{sd}', (1.5, 0.04, 0.2), (CAB_X1 - 0.85, sd * 0.42, (CAB_TOP + CAB_FL) / 2 - 0.1), M_PANEL, rot=(0, R(-36), 0)))
CAB_FILL = light_at('cabfill', 'AREA', Vector((SKY_X, 0, CAB_TOP + 0.1)), Vector((SKY_X, 0, CAB_FL)), 70.0, (0.75, 0.8, 0.9), 1.3); ic(CAB_FILL)
CAB_BUNK = light_at('cabbunk', 'AREA', Vector((-10.6, -0.2, CAB_FL + 0.5)), Vector((-11.2, 0.9, CAB_FL + 0.05)), 18.0, (0.75, 0.8, 0.9), 0.4); ic(CAB_BUNK)
CAB_DESK = light_at('cabdesk', 'AREA', Vector((-7.3, -0.6, CAB_FL + 1.9)), Vector((-7.6, -1.75, CAB_FL + 0.8)), 45.0, (0.75, 0.8, 0.9), 0.8); ic(CAB_DESK)
CAB_FILL2 = light_at('cabfill2', 'AREA', Vector((-7.0, 0.5, CAB_FL + 1.8)), Vector((-11.5, 0.8, CAB_FL + 0.5)), 22.0, (0.7, 0.76, 0.86), 1.0); ic(CAB_FILL2)
for o in SHIP_OBJS:
    if o.parent is None: o.parent = SHIP
SHIP_PARTS = [SHIP] + list(SHIP.children_recursive)
INSIDE_LIGHTS = [HOLD_LT, GAL_FILL, GAL_WIN, CAB_FILL, CAB_FILL2, CAB_DESK, CAB_BUNK]
for _l in INSIDE_LIGHTS: _l.visible_camera = False; _l.visible_glossy = False
def inside(which):
    HOLD_LT.hide_render = which != 'hold'; GAL_FILL.hide_render = GAL_WIN.hide_render = which != 'galley'; CAB_FILL.hide_render = CAB_FILL2.hide_render = CAB_DESK.hide_render = CAB_BUNK.hide_render = which != 'cabin'
