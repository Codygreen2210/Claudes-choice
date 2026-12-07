
# ================================================================ the station: the stone tower with its iron lantern (dark), the flat-roofed keepers' building
# joined to it, the path and the 160-odd steps up the east gully, the east quay, the west landing ledge. One model, seen from every side.
M_TOWER = pbr('ph:large_sandstone_blocks', 0.42, 'tower', tint=(0.78, 0.8, 0.8), bump=1.0, boxp=True); haze(M_TOWER)
M_HARL = pbr('ph:plaster_stone_wall_01', 0.5, 'harl', tint=(0.86, 0.86, 0.83), bump=0.9, boxp=True); haze(M_HARL)
M_DRESS = pbr('ph:large_sandstone_blocks', 0.9, 'dressed', tint=(0.5, 0.51, 0.52), bump=0.8, boxp=True); haze(M_DRESS)           # dressed stone: sills, copings, steps
M_STEP = pbr('ph:PavingStones054', 0.6, 'steps', tint=(0.62, 0.64, 0.66), bump=1.2, boxp=True, rough_add=-0.1); haze(M_STEP)
M_IRON = noisy(mat('iron', (0.035, 0.04, 0.04), 0.55, metal=0.6), 30.0, 0.3, 0.15); haze(M_IRON)
M_RUST = noisy(mat('rustiron', (0.12, 0.06, 0.035), 0.75, metal=0.3), 18.0, 0.45, 0.15); haze(M_RUST)
M_LANT = noisy(mat('lantern', (0.03, 0.055, 0.045), 0.45, metal=0.4, coat=0.3), 20.0, 0.2, 0.1); haze(M_LANT)     # lantern iron, dark green paint
M_GLAZE = mat('glaze', (0.6, 0.65, 0.68), 0.04, trans=1.0, ior=1.5); haze(M_GLAZE)
M_LENS = mat('lens', (0.75, 0.8, 0.78), 0.02, trans=1.0, ior=1.52); haze(M_LENS)
M_COPPER = noisy(mat('roof_cu', (0.07, 0.1, 0.085), 0.6, metal=0.5), 10.0, 0.3, 0.1); haze(M_COPPER)
M_FRAME = noisy(mat('frame_w', (0.72, 0.72, 0.7), 0.5), 25.0, 0.12, 0.08); haze(M_FRAME)                   # white-painted window frames
M_WGLASS = mat('wglass', (0.02, 0.025, 0.03), 0.03, coat=0.6); haze(M_WGLASS)                              # windows seen from outside: dark
M_DOOR = pbr('ph:weathered_plank_siding', 1.2, 'door', tint=(0.36, 0.33, 0.3), bump=1.0, boxp=True)
next(n for n in M_DOOR.node_tree.nodes if n.type == 'MAPPING').inputs['Rotation'].default_value = (math.pi / 2, 0, 0); haze(M_DOOR)
M_ROOF = noisy(mat('roofpitch', (0.09, 0.09, 0.095), 0.8), 12.0, 0.3, 0.1); haze(M_ROOF)

TOW_H = 16.5; TOW_R0 = 2.9; TOW_R1 = 2.35
STATION = []
def keep(o): STATION.append(o); return o

# ---- the tower: tapering ashlar, a corbelled gallery, an iron rail, the 12-sided lantern, a domed roof with its vent ball
keep(lathe('tower', [(TOW_R0 + 0.25, -3.0), (TOW_R0 + 0.25, 0.25), (TOW_R0, 0.35), (TOW_R1, TOW_H), (TOW_R1, TOW_H + 0.01)], 64, M_TOWER, None, loc=TW))
keep(lathe('corbel', [(TOW_R1 - 0.05, TOW_H - 0.9), (TOW_R1 + 0.25, TOW_H - 0.5), (TOW_R1 + 0.6, TOW_H - 0.1), (TOW_R1 + 0.75, TOW_H), (TOW_R1 + 0.75, TOW_H + 0.22),
                    (0.0, TOW_H + 0.22)], 64, M_DRESS, None, loc=TW))
for k in range(36):
    a_ = 2 * math.pi * k / 36; r_ = TOW_R1 + 0.68
    keep(tube(f'grs{k}', [TW + Vector((r_ * math.cos(a_), r_ * math.sin(a_), TOW_H + 0.22)), TW + Vector((r_ * math.cos(a_), r_ * math.sin(a_), TOW_H + 1.25))], 0.014, M_IRON, seg=6))
for zz in (0.7, 1.25):
    keep(tube(f'grr{zz}', [TW + Vector(((TOW_R1 + 0.68) * math.cos(2 * math.pi * k / 72), (TOW_R1 + 0.68) * math.sin(2 * math.pi * k / 72), TOW_H + 0.22 + zz)) for k in range(73)], 0.02, M_IRON, seg=8, caps=False))
LZ = TOW_H + 0.22; LR = 1.75; LH = 3.0
keep(lathe('lantbase', [(LR + 0.05, 0.0), (LR + 0.05, 1.0), (LR - 0.05, 1.0), (LR - 0.05, 1.08), (0.0, 1.08)], 12, M_LANT, None, loc=TW + Vector((0, 0, LZ))))
for k in range(12):                                                   # astragals (the lantern's iron mullions)
    a_ = 2 * math.pi * (k + 0.5) / 12
    keep(tube(f'mull{k}', [TW + Vector((LR * math.cos(a_), LR * math.sin(a_), LZ + 1.0)), TW + Vector((LR * math.cos(a_), LR * math.sin(a_), LZ + LH))], 0.035, M_LANT, seg=6))
for zz in (1.0, 1.0 + (LH - 1.0) / 2, LH):
    keep(tube(f'lring{zz}', [TW + Vector((LR * math.cos(2 * math.pi * (k + 0.5) / 12), LR * math.sin(2 * math.pi * (k + 0.5) / 12), LZ + zz)) for k in range(13)], 0.03, M_LANT, seg=6, caps=False))
keep(lathe('glazing', [(LR * 0.985, 1.0), (LR * 0.985, LH)], 12, M_GLAZE, None, loc=TW + Vector((0, 0, LZ))))
for p_ in bpy.data.objects['glazing'].data.polygons: p_.use_smooth = False
bpy.data.objects['glazing'].rotation_euler.z = math.pi / 12
keep(lathe('lensbody', [(0.0, 1.15), (0.55, 1.2), (0.72, 1.6), (0.75, 2.2), (0.7, 2.8), (0.45, 3.05), (0.0, 3.1)], 32, M_LENS, None, loc=TW + Vector((0, 0, LZ))))
keep(lathe('lensped', [(0.35, 0.0), (0.35, 1.2), (0.0, 1.2)], 16, M_LANT, None, loc=TW + Vector((0, 0, LZ))))
keep(lathe('dome', [(LR + 0.22, LH), (LR + 0.1, LH + 0.12), (LR * 0.8, LH + 0.55), (LR * 0.45, LH + 0.95), (0.25, LH + 1.1), (0.0, LH + 1.12)], 48, M_COPPER, None, loc=TW + Vector((0, 0, LZ))))
keep(lathe('ventstem', [(0.12, LH + 1.0), (0.12, LH + 1.45), (0.0, LH + 1.45)], 16, M_LANT, None, loc=TW + Vector((0, 0, LZ))))
keep(prim('uv_sphere', 'ventball', M_LANT, loc=TW + Vector((0, 0, LZ + LH + 1.62)), radius=0.28))
keep(tube('spike', [TW + Vector((0, 0, LZ + LH + 1.85)), TW + Vector((0, 0, LZ + LH + 2.7))], 0.025, M_LANT, seg=6))
for k in range(4):                                                    # small tower windows up the stair
    a_ = R(30 + 90 * k); z_ = 4.0 + 3.2 * k
    p = TW + Vector(((TOW_R0 - (TOW_R0 - TOW_R1) * z_ / TOW_H) * math.cos(a_), (TOW_R0 - (TOW_R0 - TOW_R1) * z_ / TOW_H) * math.sin(a_), z_))
    o = box(f'twin{k}', (0.32, 0.2, 0.8), p, M_WGLASS, rot=(0, 0, a_)); keep(o)
    keep(box(f'twsill{k}', (0.5, 0.36, 0.08), p + Vector((0, 0, -0.44)), M_DRESS, rot=(0, 0, a_)))
TOWER_TOP = TW + Vector((0, 0, LZ + LH + 1.6))

# ---- the keepers' building: one storey, flat roof with a parapet, harled walls, dressed quoins, sash windows, chimneys. It runs east from the tower.
BX0, BX1, BY0, BY1 = TW.x + 1.6, TW.x + 15.6, TW.y - 4.0, TW.y + 4.0       # outer walls
WT = 0.55; BH = 3.7                                                        # wall thickness, eaves height
DOOR_Y = TW.y + 1.9; DOOR_W = 1.0; DOOR_H = 2.15                            # the front door, in the east wall
def wall_holes(name, p0, u, v, w, h, t, holes, m, nrm=None):
    """a wall panel from p0 along u (w long) and up v (h high), t thick (towards nrm), with rectangular holes (u0, v0, u1, v1)"""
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
WIN = []                                                                    # (name, centre, normal, w, h): every window, for frames, glass and sills
def win_holes(along0, along1, sill, w, h, n):
    xs = [along0 + (along1 - along0) * (k + 0.5) / n for k in range(n)]; return [(x - w / 2, sill, x + w / 2, sill + h) for x in xs]
FOUND = G0 - 2.2
# south wall (faces -y): kitchen window and room windows
def holes_up(hs): return [(a_, b_ + (G0 - FOUND), c_, d_ + (G0 - FOUND)) for a_, b_, c_, d_ in hs]
S_HOLES = holes_up([(x0, 1.0, x1, 2.5) for x0, _, x1, _ in win_holes(1.4, BX1 - BX0 - 1.4, 0, 1.0, 1.5, 4)])
keep(wall_holes('wall_s', (BX0, BY0, FOUND), (1, 0, 0), (0, 0, 1), BX1 - BX0, BH + G0 - FOUND, WT, S_HOLES, M_HARL, nrm=(0, 1, 0)))
N_HOLES = holes_up([(x0, 1.0, x1, 2.5) for x0, _, x1, _ in win_holes(1.4, BX1 - BX0 - 1.4, 0, 1.0, 1.5, 4)][:3])        # (no window in the lobby: the peg rail is there)
keep(wall_holes('wall_n', (BX0, BY1 - WT, FOUND), (1, 0, 0), (0, 0, 1), BX1 - BX0, BH + G0 - FOUND, WT, N_HOLES, M_HARL, nrm=(0, 1, 0)))
E_HOLES = holes_up([(DOOR_Y - BY0 - DOOR_W / 2, 0.0, DOOR_Y - BY0 + DOOR_W / 2, DOOR_H), (1.2, 1.0, 2.2, 2.5)])
keep(wall_holes('wall_e', (BX1 - WT, BY0, FOUND), (0, 1, 0), (0, 0, 1), BY1 - BY0, BH + G0 - FOUND, WT, E_HOLES, M_HARL, nrm=(1, 0, 0)))
keep(wall_holes('wall_w', (BX0, BY0, FOUND), (0, 1, 0), (0, 0, 1), BY1 - BY0, BH + G0 - FOUND, WT, [], M_HARL, nrm=(1, 0, 0)))
for nm_, hs_, p0_, u_, n_ in (('s', S_HOLES, (BX0, BY0, FOUND), (1, 0, 0), (0, -1, 0)), ('n', N_HOLES, (BX0, BY1, FOUND), (1, 0, 0), (0, 1, 0)),
                              ('e', E_HOLES, (BX1, BY0, FOUND), (0, 1, 0), (1, 0, 0))):
    for k, (a_, b_, c_, d_) in enumerate(hs_):
        if nm_ == 'e' and k == 0: continue                                   # the door: done below
        c = Vector(p0_) + Vector(u_) * ((a_ + c_) / 2) + Vector((0, 0, (b_ + d_) / 2)); WIN.append((f'{nm_}{k}', c, Vector(n_), c_ - a_, d_ - b_, Vector(u_)))
# roof: flat (lead/asphalt), a parapet with a dressed coping, two chimney stacks
keep(box('roof', (BX1 - BX0, BY1 - BY0, 0.3), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, G0 + BH - 0.15), M_ROOF))
for nm_, sz_, c_ in (('pS', (BX1 - BX0, 0.35, 0.6), ((BX0 + BX1) / 2, BY0 + 0.175, G0 + BH + 0.3)), ('pN', (BX1 - BX0, 0.35, 0.6), ((BX0 + BX1) / 2, BY1 - 0.175, G0 + BH + 0.3)),
                     ('pE', (0.35, BY1 - BY0, 0.6), (BX1 - 0.175, (BY0 + BY1) / 2, G0 + BH + 0.3))):
    keep(box(nm_, sz_, c_, M_HARL)); keep(box(nm_ + 'c', (sz_[0] + 0.1, sz_[1] + 0.1, 0.1), (c_[0], c_[1], c_[2] + 0.35), M_DRESS))
for k, cx in enumerate((BX0 + 4.2, BX0 + 10.4)):
    keep(box(f'chim{k}', (0.9, 0.6, 1.5), (cx, BY1 - 1.2, G0 + BH + 0.75), M_HARL)); keep(box(f'chimc{k}', (1.0, 0.7, 0.12), (cx, BY1 - 1.2, G0 + BH + 1.55), M_DRESS))
    for j in range(2): keep(lathe(f'pot{k}{j}', [(0.12, 0.0), (0.13, 0.45), (0.15, 0.5), (0.0, 0.5)], 12, mat(f'pot{k}{j}', (0.3, 0.15, 0.1), 0.8), None, loc=(cx - 0.2 + 0.4 * j, BY1 - 1.2, G0 + BH + 1.6)))
for x_, y_ in ((BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)):              # dressed quoins at the corners
    for k in range(9):
        a_ = 0.5 if k % 2 == 0 else 0.3
        keep(box(f'q{x_}{y_}{k}', (a_ if x_ == BX1 else 0.3, 0.3 if x_ == BX1 else a_, 0.38), (x_ + (0.02 if x_ == BX1 else -0.02) - (a_ / 2 - 0.15) * (1 if x_ == BX1 else -1) * 0,
             y_ + (-0.02 if y_ == BY0 else 0.02), G0 + 0.2 + 0.4 * k), M_DRESS))
# windows: white frames, sashes, dark panes, a stone sill
def window(nm_, c, n, w, h, u):
    keep(box(f'sill{nm_}', (w + 0.25 if abs(u.x) > 0.5 else 0.24, 0.24 if abs(u.x) > 0.5 else w + 0.25, 0.09), c + n * 0.05 - Vector((0, 0, h / 2 + 0.04)), M_DRESS))
    for s_ in (-1, 1):
        keep(box(f'fv{nm_}{s_}', (0.07 if abs(u.x) > 0.5 else 0.1, 0.1 if abs(u.x) > 0.5 else 0.07, h), c + u * s_ * (w / 2 - 0.035) - n * 0.12, M_FRAME))
    for dz in (-h / 2 + 0.035, 0.0, h / 2 - 0.035):
        keep(box(f'fh{nm_}{dz}', (w if abs(u.x) > 0.5 else 0.1, 0.1 if abs(u.x) > 0.5 else w, 0.06), c + Vector((0, 0, dz)) - n * 0.12 + n * (0.02 if dz == 0 else 0), M_FRAME))
    for k in (1, 2):
        keep(box(f'fb{nm_}{k}', (0.03 if abs(u.x) > 0.5 else 0.04, 0.04 if abs(u.x) > 0.5 else 0.03, h), c + u * (w * (k / 3 - 0.5)) - n * 0.12, M_FRAME))
    g = box(f'pane{nm_}', (w if abs(u.x) > 0.5 else 0.01, 0.01 if abs(u.x) > 0.5 else w, h), c - n * 0.14, M_WGLASS); keep(g); return g
PANES = [window(*w_) for w_ in WIN]
# the front door: heavy boarded door in a stone surround, an iron latch; it swings inward (hinged on its south edge)
DOOR_C = Vector((BX1 - WT * 0.5, DOOR_Y, G0 + DOOR_H / 2))
keep(box('dsurrL', (0.22, 0.25, DOOR_H + 0.25), Vector((BX1 + 0.04, DOOR_Y - DOOR_W / 2 - 0.12, G0 + DOOR_H / 2 + 0.1)), M_DRESS))
keep(box('dsurrR', (0.22, 0.25, DOOR_H + 0.25), Vector((BX1 + 0.04, DOOR_Y + DOOR_W / 2 + 0.12, G0 + DOOR_H / 2 + 0.1)), M_DRESS))
keep(box('dlintel', (0.24, DOOR_W + 0.7, 0.3), Vector((BX1 + 0.04, DOOR_Y, G0 + DOOR_H + 0.15)), M_DRESS))
keep(box('dstep', (0.7, DOOR_W + 0.6, 0.18), Vector((BX1 + 0.3, DOOR_Y, G0 - 0.09)), M_DRESS))
DOOR = empty('doorhinge', loc=(BX1 - 0.12, DOOR_Y - DOOR_W / 2 + 0.02, G0)); keep(DOOR)
_dl = box('doorleaf', (0.07, DOOR_W - 0.04, DOOR_H - 0.03), (0.0, (DOOR_W - 0.04) / 2, (DOOR_H - 0.03) / 2), M_DOOR, parent=DOOR); keep(_dl)
for k, zz in enumerate((0.35, 1.05, 1.8)):                                  # ledges and strap hinges
    keep(box(f'dledge{k}', (0.03, DOOR_W - 0.12, 0.12), (0.05, (DOOR_W - 0.04) / 2, zz), M_DOOR, parent=DOOR))
    keep(box(f'dstrap{k}', (0.012, 0.55, 0.045), (0.045, 0.3, zz + 0.02), M_IRON, parent=DOOR))
    keep(box(f'dstrapi{k}', (0.012, 0.55, 0.045), (-0.045, 0.3, zz + 0.02), M_IRON, parent=DOOR))
LATCH_P = Vector((0.06, DOOR_W - 0.17, 1.02))                              # (door space) the latch handle on the outside face
keep(tube('latchgrip', [LATCH_P + Vector((0, 0, -0.1)), LATCH_P + Vector((0.035, 0, -0.07)), LATCH_P + Vector((0.04, 0, 0.0)), LATCH_P + Vector((0.035, 0, 0.07)),
                        LATCH_P + Vector((0, 0, 0.1))], 0.009, M_IRON, seg=8)); bpy.data.objects['latchgrip'].parent = DOOR
keep(box('latchplate', (0.008, 0.06, 0.26), LATCH_P + Vector((0.002, 0, 0)), M_IRON, parent=DOOR))
keep(box('latchthumb', (0.05, 0.02, 0.012), LATCH_P + Vector((0.03, 0, 0.13)), M_IRON, parent=DOOR))
keep(box('latchbar', (0.008, 0.2, 0.025), LATCH_P + Vector((-0.11, 0.05, 0.08)), M_IRON, parent=DOOR))
def door_open(a): DOOR.rotation_euler = (0, 0, a)                         # + opens inward (towards -x)

# ---- the yard: flagstones from the steps to the door, a low wall round the yard
YARD = keep(box('yard', (6.0, 9.0, 0.3), Vector((BX1 + 3.0, TW.y + 1.5, G0 - 0.14)), M_STEP))
for nm_, sz_, c_ in (('ywS', (6.0, 0.45, 1.0), (BX1 + 3.0, TW.y - 3.0, G0 + 0.36)), ('ywN', (6.0, 0.45, 1.0), (BX1 + 3.0, TW.y + 6.0, G0 + 0.36)),
                     ('ywE1', (0.45, 3.3, 1.0), (BX1 + 6.0, TW.y - 1.35, G0 + 0.36)), ('ywE2', (0.45, 3.6, 1.0), (BX1 + 6.0, TW.y + 4.2, G0 + 0.36))):
    keep(box(nm_, sz_, c_, M_HARL)); keep(box(nm_ + 'c', (sz_[0] + 0.06, sz_[1] + 0.06, 0.1), (c_[0], c_[1], c_[2] + 0.55), M_DRESS))
YARD_GATE = Vector((BX1 + 6.0, TW.y + 1.0, G0))                            # the gap in the yard wall where the steps' path comes in

# ---- the east steps: from the quay up the gully to the yard gate, stone steps with low side walls and an iron hand rail on the north side
def gully_y(x): return 0.6 * math.sin(x * 0.05)
STEP_PTS = []
x_ = XE - 3.2; z_ = 1.55
while True:
    STEP_PTS.append(Vector((x_, gully_y(x_), z_)))
    zn = z_ + 0.2; xn = x_ - 0.285
    if zn > G0 - 0.02 or xn < YARD_GATE.x + 2.0: break
    x_, z_ = xn, zn
# the path levels out to the gate
_xa = STEP_PTS[-1].x
def _step_mesh():
    bm = bmesh.new()
    def bx(c, s):
        q = [bm.verts.new(Vector(c) + Vector((sx * s[0] / 2, sy * s[1] / 2, sz * s[2] / 2))) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([q[k] for k in f_])
    for i, p in enumerate(STEP_PTS):
        bx((p.x, p.y, p.z - 0.45), (0.33, 1.6 + 0.03 * math.sin(i * 2.1), 0.9))
    # level path to the gate
    n_ = max(2, int((_xa - YARD_GATE.x) / 0.6))
    for k in range(n_):
        x0 = _xa - 0.3 - k * (_xa - YARD_GATE.x) / n_; bx((x0, lerp(STEP_PTS[-1].y, YARD_GATE.y, k / n_), G0 - 0.2 + 0.05 * (1 - k / n_)), (0.62, 1.7, 0.4))
    me = bpy.data.meshes.new('steps'); bm.to_mesh(me); bm.free(); return obj('steps', me, M_STEP)
STEPS = keep(_step_mesh())
def _sidewall(nm_, side):
    pts = [p + Vector((0, side * 1.05, 0)) for p in STEP_PTS[::3]] + [Vector((YARD_GATE.x + 0.5, YARD_GATE.y + side * 1.05, G0))]
    bm = bmesh.new(); prev = None
    for p in pts:
        a_ = [bm.verts.new(p + Vector((0, -0.2, -1.0))), bm.verts.new(p + Vector((0, 0.2, -1.0))), bm.verts.new(p + Vector((0, 0.2, 0.55))), bm.verts.new(p + Vector((0, -0.2, 0.55)))]
        if prev:
            for k in range(4): bm.faces.new((prev[k], prev[(k + 1) % 4], a_[(k + 1) % 4], a_[k]))
        prev = a_
    me = bpy.data.meshes.new(nm_); bm.to_mesh(me); bm.free(); return obj(nm_, me, M_DRESS)
keep(_sidewall('swallS', -1)); keep(_sidewall('swallN', 1))
_rp = [p + Vector((0, 0.85, 0.95)) for p in STEP_PTS[::2]]
keep(tube('handrail', _rp, 0.022, M_IRON, seg=8))
for k, p in enumerate(STEP_PTS[::8]): keep(tube(f'hrpost{k}', [p + Vector((0, 0.85, 0.0)), p + Vector((0, 0.85, 0.97))], 0.018, M_IRON, seg=6))

# ---- the east quay: a stone platform at the gully foot, mooring rings, a bollard; the stair starts here
QUAY_Z = 1.4
keep(box('quay', (7.0, 9.0, 4.0), Vector((XE + 1.0, 0.0, QUAY_Z - 2.0)), M_STEP))
keep(box('quayedge', (0.4, 9.0, 0.16), Vector((XE + 4.3, 0.0, QUAY_Z + 0.02)), M_DRESS))
for k, y_ in enumerate((-3.2, 2.8)):
    keep(lathe(f'bollard{k}', [(0.18, 0.0), (0.16, 0.55), (0.22, 0.62), (0.0, 0.66)], 16, M_IRON, None, loc=(XE + 3.4, y_, QUAY_Z)))
    keep(lathe(f'ring{k}', [(0.09, -0.012), (0.11, 0.0), (0.09, 0.012), (0.07, 0.0)], 16, M_RUST, None, loc=(XE + 4.45, y_ + 1.0, QUAY_Z - 0.2)))
    bpy.data.objects[f'ring{k}'].rotation_euler = (0, math.pi / 2, 0)
QUAY_TOP = Vector((XE + 3.6, 0.0, QUAY_Z))

# ---- the west landing: a concrete platform on the ledge, the crane plinth, iron railings along the sea edge; steps up the slope to the top
WL0 = Vector((XW - 3.5, -2.0, WL_Z))                                       # sea edge of the platform
keep(box('wplat', (7.5, 9.0, 3.0), Vector((XW + 0.2, -2.0, WL_Z - 1.5)), M_STEP))
keep(box('wplatlip', (0.35, 9.0, 0.14), Vector((XW - 3.4, -2.0, WL_Z + 0.07)), M_DRESS))
CRANE = Vector((XW - 1.6, -5.0, WL_Z))
keep(box('craneplinth', (2.2, 2.2, 0.55), CRANE + Vector((0, 0, 0.27)), M_DRESS, bv=0.04))
keep(lathe('cranepost', [(0.16, 0.0), (0.16, 0.9), (0.2, 0.95), (0.0, 0.97)], 16, M_RUST, None, loc=CRANE + Vector((0, 0, 0.55))))
WSTEP_PTS = []
y_ = WS_Y0
while True:
    z_ = wstair_z(y_); x_ = wstair_x(y_)
    WSTEP_PTS.append(Vector((x_, y_, z_)))
    if z_ > top_h(x_ + 2.0, y_) - 0.4 or y_ > 39: break
    y_ += 0.3
def _wsteps():
    bm = bmesh.new()
    for i, p in enumerate(WSTEP_PTS):
        c = p + Vector((0, 0, -0.5))
        q = [bm.verts.new(c + Vector((sx * 0.8, sy * 0.17, sz * 0.5))) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([q[k] for k in f_])
    me = bpy.data.meshes.new('wsteps'); bm.to_mesh(me); bm.free(); return obj('wsteps', me, M_STEP)
keep(_wsteps())
# the seaward retaining wall under the stair, down to the rock
_wp = WSTEP_PTS[::4]
bm_ = bmesh.new(); prev = None
for p in _wp:
    a_ = [bm_.verts.new(Vector((p.x - 0.95, p.y, -1.0))), bm_.verts.new(Vector((p.x - 0.7, p.y, -1.0))), bm_.verts.new(Vector((p.x - 0.7, p.y, p.z + 0.75))), bm_.verts.new(Vector((p.x - 0.95, p.y, p.z + 0.75)))]
    if prev:
        for k in range(4): bm_.faces.new((prev[k], prev[(k + 1) % 4], a_[(k + 1) % 4], a_[k]))
    prev = a_
_me = bpy.data.meshes.new('wsretain'); bm_.to_mesh(_me); bm_.free(); keep(obj('wsretain', _me, M_DRESS))
keep(box('wlink', (3.0, 3.2, 0.4), Vector((wstair_x(WS_Y0) + 0.3, WS_Y0 - 1.2, WL_Z - 0.215)), M_STEP))
WTOP = WSTEP_PTS[-1]
print('station: yard', round(G0, 2), 'steps', len(STEP_PTS), 'west steps', len(WSTEP_PTS), 'west top', WTOP)
