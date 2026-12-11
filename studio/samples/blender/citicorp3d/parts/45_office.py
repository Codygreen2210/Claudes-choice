# ================================================================ the engineer's office (June 1978), a room set far off the map (OFF): a drafting board with his drawing,
# a steel desk with a rotary phone, a desk lamp, a window on a summer day. He stands at the board, the phone at his ear.
OFF = V3(40000.0, 0.0, 2000.0)
def OW(x, y, z): return OFF + V3(x, y, z)
M_CARPET = mat('carpet', (0.2, 0.17, 0.12), 0.95, sheen=0.5); noisy(M_CARPET, 60.0, 0.15, 0.05)
M_WALL = mat('officewall', (0.72, 0.68, 0.6), 0.85)
M_CEIL = mat('ceiling', (0.85, 0.85, 0.82), 0.9)
M_FLUO = emis('fluo', (1.0, 0.97, 0.9), 9.0)
M_WOODB = pbr('ph:plywood', 0.6, 'boardwood', tint=(0.9, 0.85, 0.75))
M_DSTEEL = mat('dsteel', (0.3, 0.32, 0.33), 0.4, 0.8)
OFFICE = []
OFFICE.append(box('o_floor', (9, 8, 0.1), OW(0, -1.0, -0.05), M_CARPET))
OFFICE.append(box('o_ceil', (9, 8, 0.1), OW(0, -1.0, 2.85), M_CEIL))
OFFICE.append(box('o_wall_back', (9, 0.15, 2.9), OW(0, -5.0, 1.4), M_WALL))
OFFICE.append(box('o_wall_l', (0.15, 8, 2.9), OW(-4.5, -1.0, 1.4), M_WALL))
OFFICE.append(box('o_wall_front', (9, 0.15, 2.9), OW(0, 3.0, 1.4), M_WALL))
# the right-hand wall: a ribbon window (an opening with a frame; the day sky shows through)
for (yy, hh, zz) in ((-1.0, 0.9, 0.45), (-1.0, 0.55, 2.62)): OFFICE.append(box('o_wall_r%.1f' % zz, (0.15, 8, hh), OW(4.5, yy, zz), M_WALL))
for k in range(5): OFFICE.append(box('o_mull%d' % k, (0.12, 0.1, 1.45), OW(4.5, -4.6 + 1.8 * k, 1.62), M_DSTEEL))
for k in range(3): OFFICE.append(box('o_fluo%d' % k, (0.6, 1.2, 0.03), OW(-1.0 + 1.6 * k, -1.8, 2.79), M_FLUO))
SUNO = light_at('o_sun', 'AREA', OW(6.5, -1.0, 3.2), OW(0, -1.0, 0.5), 900.0, (1.0, 0.95, 0.86), 3.0)
FILLO = light_at('o_fill', 'AREA', OW(-1.0, 2.6, 2.5), OW(0, -1.0, 1.0), 120.0, (0.95, 0.97, 1.0), 2.0)
OFFICE += [SUNO, FILLO]
# the drafting board: a tilted top on a steel stand, the near edge at the man's hand (0.94 m), rising away from him
BOARD = empty('board', loc=OW(0.0, -0.78, 0.94)); BOARD.rotation_euler = (R(-16), 0, 0)
OFFICE.append(box('o_board', (1.5, 1.0, 0.035), (0, -0.0, 0.0), M_WOODB, parent=BOARD))
OFFICE.append(box('o_board_lip', (1.5, 0.03, 0.04), (0, 0.5, 0.03), M_DSTEEL, parent=BOARD))
for sx in (-0.6, 0.6): OFFICE.append(box('o_leg%.1f' % sx, (0.06, 0.06, 0.9), OW(sx, -0.8, 0.45), M_DSTEEL))
OFFICE.append(box('o_legbar', (1.3, 0.05, 0.05), OW(0, -0.8, 0.25), M_DSTEEL))
# the drawing: four states of the same sheet (plain, wind on a face, wind on a corner, his math)
M_DRAW = mat('drawing', (0.9, 0.9, 0.88), 0.85)
_dnt = M_DRAW.node_tree; _dimg = _dnt.nodes.new('ShaderNodeTexImage'); _dimg.image = bpy.data.images.load(os.path.join(HERE, 'draw_0.png'))
_dnt.links.new(coord(_dnt, 'Generated'), _dimg.inputs['Vector']); _dnt.links.new(_dimg.outputs['Color'], bsdf(M_DRAW).inputs['Base Color'])
DRAW_IMGS = [bpy.data.images.load(os.path.join(HERE, 'draw_%d.png' % i)) for i in range(4)]
PAPER = prim('plane', 'paper', M_DRAW, BOARD, loc=(0.0, 0.0, 0.019), size=1.0, scale=(1.3, 0.92, 1.0)); OFFICE.append(PAPER)
PAPER.rotation_euler = (0, 0, math.pi)                     # the sheet reads the right way up from where he stands (+y side)
def draw_state(i): _dimg.image = DRAW_IMGS[i]
# the steel desk with the phone, to his left
DESK = P.place('ph:metal_office_desk', loc=OW(1.35, -0.45, 0.0), rot_deg=90.0, height=0.76, name='o_desk'); OFFICE.append(DESK)
OFFICE += list(DESK.children_recursive)
LAMP = P.place('ph:desk_lamp_arm_01', loc=OW(-0.95, -1.15, 0.0), rot_deg=-20.0, height=0.0, scale=1.0, name='o_lamp')
LAMP.scale = (1, 1, 1); OFFICE.append(LAMP); OFFICE += list(LAMP.children_recursive)
LAMP.location = OW(1.75, -0.15, 0.765); LAMP.rotation_euler = (0, 0, R(200))     # standing on the desk by the phone
NOTE = P.place('ph:office_notepads', loc=OW(1.6, -0.75, 0.765), rot_deg=15.0, name='o_notes'); OFFICE.append(NOTE); OFFICE += list(NOTE.children_recursive)
# the rotary phone: a cream body, a dial, the cradle; the handset rides his left hand (BONE_AT) with a coiled cord back to the body
M_PHONE = mat('phone', (0.78, 0.72, 0.58), 0.3, coat=0.6); M_DIAL = mat('dial', (0.9, 0.9, 0.88), 0.2, coat=0.5)
PHONE_P = OW(0.95, -0.25, 0.765)
_pv = [(-0.11, -0.12, 0), (0.11, -0.12, 0), (0.11, 0.1, 0), (-0.11, 0.1, 0), (-0.09, -0.08, 0.1), (0.09, -0.08, 0.1), (0.09, 0.06, 0.06), (-0.09, 0.06, 0.06)]
PHONE_B = mesh('phone_body', [tuple(PHONE_P + V3(*v)) for v in _pv], [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], M_PHONE, smooth_=False)
bevel(PHONE_B, 0.015, 3); OFFICE.append(PHONE_B)
OFFICE.append(prim('cylinder', 'phone_dial', M_DIAL, loc=PHONE_P + V3(0, -0.02, 0.085), rot=(R(-18), 0, 0), radius=0.06, depth=0.012, vertices=28))
for k in range(10):
    a_ = R(40 + 28 * k); OFFICE.append(prim('cylinder', 'dialhole%d' % k, M_PHONE, loc=PHONE_P + V3(0.042 * math.cos(a_), -0.02 + 0.042 * math.sin(a_) * math.cos(R(18)), 0.093 + 0.042 * math.sin(a_) * math.sin(R(18))), rot=(R(-18), 0, 0), radius=0.008, depth=0.006, vertices=10))
for s in (-1, 1): OFFICE.append(box('cradle%d' % s, (0.035, 0.05, 0.04), PHONE_P + V3(s * 0.075, 0.03, 0.1), M_PHONE, bv=0.01))
HANDSET = empty('handset')
for nm, sz, lc in (('hs_bar', (0.03, 0.03, 0.17), (0, 0, 0)), ('hs_ear', (0.06, 0.035, 0.045), (0, -0.015, 0.095)), ('hs_mouth', (0.06, 0.035, 0.045), (0, -0.015, -0.095))):
    OFFICE.append(box(nm, sz, lc, M_PHONE, bv=0.012, parent=HANDSET))
OFFICE.append(HANDSET)
CORD = [None]
def phone_frame(key, Mman):
    Hm = Mman @ BONE_AT[key]['head']
    # the handset rides his head (earpiece cap on the ear, mouthpiece in front of the chin); his left palm (PHONE_ARM) presses it on
    ear = Hm @ V3(0.112, 0.062, -0.005); mo = Hm @ V3(0.085, -0.045, 0.105)
    z = (ear - mo).normalized(); xh = Hm.col[0].xyz.normalized(); y = (xh - z * xh.dot(z)).normalized(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = ear - z * 0.095
    HANDSET.matrix_world = M
    a_ = PHONE_P + V3(-0.11, 0.0, 0.04); b_ = (HANDSET.matrix_world @ V3(0, 0, -0.12))
    pts = []
    for i in range(41):
        u = i / 40; p = a_.lerp(b_, u) - V3(0, 0, 0.25 * math.sin(math.pi * u)); d = (b_ - a_).normalized(); n1 = d.cross(V3(0, 0, 1)).normalized(); n2 = d.cross(n1)
        p = p + (n1 * math.cos(u * 70) + n2 * math.sin(u * 70)) * 0.012 * math.sin(math.pi * u) ** 0.3
        pts.append(p)
    if CORD[0] is not None: bpy.data.objects.remove(CORD[0], do_unlink=True)
    CORD[0] = tube('cord', pts, 0.004, M_PHONE, seg=6)
def office_show(on):
    for o in OFFICE:
        if o.type in ('MESH', 'EMPTY'): o.hide_render = not on
        elif o.type == 'LIGHT': o.hide_render = not on
    if CORD[0] is not None: CORD[0].hide_render = not on
