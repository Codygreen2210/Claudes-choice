# ================================================================ the evidence room (the expose half). It stands on the river bank, right behind the river shot:
# its front wall has a tall opening that is the "projection screen" - the nature film seen through it is the real world outside.
# Room frame: x right (world x), y into the room (world +y), z up; origin on the floor at the middle of the screen wall.
if not LEMPOSE: lemming_collections()
RX0 = RIVER_X + 0.55
_fl = max(hgt(RX0 + dx * 0.25, ROOM_Y + 0.15 + dy * 0.25) for dx in range(-13, 14) for dy in range(0, 30))
RO = Vector((RX0, ROOM_Y + 0.15, _fl + 0.03))
ROOM = empty('room', None, loc=tuple(RO)); RW, RD, RH = 6.0, 7.0, 3.2
SCR_W, SCR_H, SCR_Z = 1.62, 2.72, 0.32                  # the screen opening (portrait, like the film we are making)
CAM_RIVER_Z = RO.z + 1.3
def RL(x, y, z): return RO + Vector((x, y, z))

M_RWALL = noisy(mat('rwall', (0.03, 0.036, 0.034), 0.85), 2.5, 0.25)
M_RFLOOR = brick_mat('rfloor', (0.11, 0.07, 0.045), (0.085, 0.055, 0.035), (0.03, 0.02, 0.015), 1.0, rough=0.45, plane='xy', bump=0.2, row=0.14, w=1.6, mortar_w=0.006, seed=5.0)
M_VELV = mat('velv', (0.006, 0.006, 0.006), 0.9, sheen=0.3); M_CORK = noisy(mat('cork', (0.42, 0.28, 0.15), 0.85), 160.0, 0.3, 0.1)
M_STRING = mat('string', (0.6, 0.02, 0.02), 0.6); M_PINR = mat('pinr', (0.7, 0.03, 0.03), 0.25, coat=0.6)
M_PHOTO = noisy(mat('photo', (0.82, 0.8, 0.74), 0.4, coat=0.3), 6.0, 0.05); M_MANILA = noisy(mat('manila', (0.78, 0.66, 0.42), 0.8), 10.0, 0.08)
M_TYPE = mat('typeink', (0.03, 0.03, 0.03), 0.6); M_NOTE = mat('note', (0.95, 0.85, 0.35), 0.8); M_BRASS = mat('brassr', (0.7, 0.5, 0.2), 0.3, 1.0)
M_GREENG = mat('greeng', (0.02, 0.3, 0.12), 0.1, trans=0.6, coat=1.0, emit=(0.3, 1.0, 0.5), estr=0.6)
M_BEAM = emis_mix('beam', (0.8, 0.88, 1.0), 0.06, 'fade'); M_TVG = emis('tvglow', (0.6, 0.75, 0.9), 1.6)
M_SNOW = noisy(mat('snow', (0.85, 0.88, 0.92), 0.6, sheen=0.4), 60.0, 0.05)
def mono(): return '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def typed(name, body, size, loc, rot, m, parent, align='CENTER'):
    o = text3d(name, body, size, loc, rot, m, parent, extrude=0.0006, align=align)
    try: o.data.font = bpy.data.fonts.load(mono())
    except Exception: pass
    return o
RM = []                                                 # every room object (hidden while we are out in the nature film)

# ---- shell: floor, ceiling, walls; the front wall is built round the screen opening
box('r_floor', (RW, RD, 0.1), (0, RD / 2, -0.05), M_RFLOOR, parent=ROOM); box('r_ceil', (RW, RD, 0.1), (0, RD / 2, RH + 0.05), M_RWALL, parent=ROOM)
box('r_back', (RW, 0.12, RH), (0, RD + 0.06, RH / 2), M_RWALL, parent=ROOM)
for sx in (-1, 1): box(f'r_side{sx}', (0.12, RD, RH), (sx * (RW / 2 + 0.06), RD / 2, RH / 2), M_RWALL, parent=ROOM)
fw = (RW - SCR_W) / 2
for sx in (-1, 1): box(f'r_front{sx}', (fw, 0.12, RH), (sx * (SCR_W / 2 + fw / 2), -0.06, RH / 2), M_RWALL, parent=ROOM)
box('r_frontb', (SCR_W, 0.12, SCR_Z), (0, -0.06, SCR_Z / 2), M_RWALL, parent=ROOM)
box('r_frontt', (SCR_W, 0.12, RH - SCR_Z - SCR_H), (0, -0.06, SCR_Z + SCR_H + (RH - SCR_Z - SCR_H) / 2), M_RWALL, parent=ROOM)
for sx in (-1, 1): box(f'r_bord{sx}', (0.14, 0.02, SCR_H + 0.28), (sx * (SCR_W / 2 + 0.07), 0.01, SCR_Z + SCR_H / 2), M_VELV, parent=ROOM)
for sz in (0, 1): box(f'r_bordh{sz}', (SCR_W + 0.28, 0.02, 0.14), (0, 0.01, SCR_Z - 0.07 + sz * (SCR_H + 0.14)), M_VELV, parent=ROOM)
for sx in (-1, 1): box(f'r_frm{sx}', (0.035, 0.05, SCR_H + 0.07), (sx * (SCR_W / 2 + 0.017), 0.015, SCR_Z + SCR_H / 2), M_GILT, parent=ROOM)
for sz in (0, 1): box(f'r_frmh{sz}', (SCR_W + 0.07, 0.05, 0.035), (0, 0.015, SCR_Z - 0.017 + sz * (SCR_H + 0.034)), M_GILT, parent=ROOM)
box('r_skirt', (RW, 0.04, 0.12), (0, RD - 0.02, 0.06), M_WOODDK, parent=ROOM)
# the film look on the screen: a faint flickering haze with grain and scratches over the opening (seen only from inside)
M_FILMV = bpy.data.materials.new('filmveil'); M_FILMV.use_nodes = True; M_FILMV.blend_method = 'BLEND'; _nt = M_FILMV.node_tree; _nt.nodes.remove(_nt.nodes['Principled BSDF'])
_e = _nt.nodes.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (1.0, 0.95, 0.85, 1); FILMV_STR = _e.inputs['Strength']; FILMV_STR.default_value = 0.35
_tr = _nt.nodes.new('ShaderNodeBsdfTransparent'); _mx = _nt.nodes.new('ShaderNodeMixShader'); FILMV_MAP = _nt.nodes.new('ShaderNodeMapping'); _nt.links.new(coord(_nt, 'Object'), FILMV_MAP.inputs['Vector'])
_gr = tnoise(_nt, FILMV_MAP.outputs['Vector'], 420.0, 2.0)
_sc = _nt.nodes.new('ShaderNodeMapping'); _sc.inputs['Scale'].default_value = (60.0, 1.0, 0.4); _nt.links.new(FILMV_MAP.outputs['Vector'], _sc.inputs['Vector'])
_scr = ramp_v(_nt, tnoise(_nt, _sc.outputs['Vector'], 1.0, 1.0), 0.72, 0.76)
_vig = coord(_nt, 'Generated'); _sx = sepz(_nt, _vig)
_v = math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', _sx.outputs['X'], math_(_nt, 'SUBTRACT', 1.0, _sx.outputs['X'])), 4.0), math_(_nt, 'MULTIPLY', math_(_nt, 'MULTIPLY', _sx.outputs['Z'], math_(_nt, 'SUBTRACT', 1.0, _sx.outputs['Z'])), 4.0))
_fac = math_(_nt, 'ADD', math_(_nt, 'ADD', math_(_nt, 'MULTIPLY', _gr, 0.1), math_(_nt, 'MULTIPLY', _scr, 0.25)), math_(_nt, 'MULTIPLY', math_(_nt, 'SUBTRACT', 1.0, ramp_v(_nt, _v, 0.0, 0.55)), 0.55))
FILMV_FAC = _nt.nodes.new('ShaderNodeMath'); FILMV_FAC.operation = 'MULTIPLY'; _nt.links.new(_fac, FILMV_FAC.inputs[0]); FILMV_FAC.inputs[1].default_value = 1.0
_nt.links.new(FILMV_FAC.outputs[0], _mx.inputs['Fac']); _nt.links.new(_tr.outputs[0], _mx.inputs[1]); _nt.links.new(_e.outputs[0], _mx.inputs[2])
_nt.links.new(_mx.outputs[0], _nt.nodes['Material Output'].inputs['Surface'])
M_SUNSTOP = bpy.data.materials.new('sunstop'); M_SUNSTOP.use_nodes = True; _sn = M_SUNSTOP.node_tree; _sn.nodes.remove(_sn.nodes['Principled BSDF'])
_lp = _sn.nodes.new('ShaderNodeLightPath'); _st = _sn.nodes.new('ShaderNodeBsdfTransparent'); _sd = _sn.nodes.new('ShaderNodeBsdfDiffuse'); _sd.inputs['Color'].default_value = (0, 0, 0, 1)
_sm = _sn.nodes.new('ShaderNodeMixShader'); _sn.links.new(math_(_sn, 'SUBTRACT', 1.0, _lp.outputs['Is Camera Ray']), _sm.inputs['Fac']); _sn.links.new(_st.outputs[0], _sm.inputs[1]); _sn.links.new(_sd.outputs[0], _sm.inputs[2])
_sn.links.new(_sm.outputs[0], _sn.nodes['Material Output'].inputs['Surface'])
SUNSTOP = box('r_sunstop', (SCR_W + 0.02, 0.002, SCR_H + 0.02), (0, -0.03, SCR_Z + SCR_H / 2), M_SUNSTOP, parent=ROOM)   # the camera sees through it; no light (sun, sky bounce) comes in through it
FILMV = box('r_veil', (SCR_W, 0.002, SCR_H), (0, 0.004, SCR_Z + SCR_H / 2), M_FILMV, parent=ROOM)

# ---- the projector on a cart, its beam to the screen
PJ = empty('projector', ROOM, loc=(0.0, 4.6, 0.0))
table('pjc', PJ, 0, 0, 0.6, 0.45, 0.95, m_top=M_IRON)
box('pj_b', (0.24, 0.42, 0.26), (0, 0, 1.1), M_CAMB, bv=0.03, parent=PJ)
prim('cylinder', 'pj_l', M_CHROME, PJ, loc=(0, -0.28, 1.1), rot=(R(90), 0, 0), vertices=24, radius=0.05, depth=0.16)
prim('cylinder', 'pj_lg', M_LENS, PJ, loc=(0, -0.361, 1.1), rot=(R(90), 0, 0), vertices=24, radius=0.042, depth=0.004)
PJREELS = []
for k, (y_, z_) in enumerate(((-0.14, 1.48), (0.2, 1.42))):
    tube(f'pj_arm{k}', [(0, y_ * 0.5, 1.22), (0, y_, z_)], 0.012, M_CAMB, PJ, seg=6)
    pv = empty(f'pj_rp{k}', PJ, loc=(0.03, y_, z_)); pv.rotation_euler = (0, R(90), 0)
    prim('cylinder', f'pj_rl{k}', M_CHROME, pv, vertices=40, radius=0.17, depth=0.012)
    prim('cylinder', f'pj_rf{k}', M_FILM, pv, loc=(0, 0, 0.0), vertices=40, radius=0.12 - 0.05 * k, depth=0.016)
    for j in range(3): box(f'pj_sp{k}{j}', (0.3, 0.02, 0.018), (0, 0, 0), M_CHROME, rot=(0, 0, j * 1.047), parent=pv)
    PJREELS.append(pv)
_bv = []; _bf = []; _a = RL(0, 4.24, 1.1) - RO
for (x_, z_) in ((-SCR_W / 2, SCR_Z), (SCR_W / 2, SCR_Z), (SCR_W / 2, SCR_Z + SCR_H), (-SCR_W / 2, SCR_Z + SCR_H)): _bv.append((x_ * 0.98, 0.03, z_ + 0.02 * (1 if z_ < 1 else -1)))
_bv.append(tuple(_a)); _bf = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
BEAM = mesh('pj_beam', _bv, _bf, M_BEAM, ROOM, smooth_=False); BEAM['fade'] = 0.06
PJL = light_at('pj_light', 'SPOT', RL(0, 4.3, 1.1), RL(0, 0, SCR_Z + SCR_H / 2), 30, (0.85, 0.9, 1.0), 0.03); PJL.data.spot_size = R(38); PJL.data.spot_blend = 0.15

# ---- the cork evidence board on the left wall: film stills, a map, notes, red string between red pins
BD = empty('board', ROOM, loc=(-RW / 2 + 0.02, 3.3, 1.65)); BD.rotation_euler = (0, 0, R(-90))      # its front faces +x (into the room); local x runs toward the screen... flipped below
BD.rotation_euler = (0, 0, R(90))
box('bd_cork', (3.2, 0.03, 1.5), (0, 0.0, 0), M_CORK, parent=BD); box('bd_fr', (3.3, 0.02, 1.6), (0, 0.016, 0), M_WOODDK, bv=0.006, parent=BD)
def pin_card(name, x, z, w, h, m, rot=0.0, parent=None):
    c_ = empty(name, parent or BD, loc=(x, -0.02, z)); c_.rotation_euler = (0, R(rot), 0)
    box(name + '_p', (w, 0.004, h), (0, 0, 0), m, parent=c_)
    prim('uv_sphere', name + '_pin', M_PINR, c_, loc=(0, -0.01, h / 2 - 0.03), segments=10, ring_count=6, radius=0.012); return c_
def still(name, x, z, kind, rot=0.0):
    """a film still pinned up: a small painted scene on a white-bordered photo"""
    c_ = pin_card(name, x, z, 0.34, 0.26, M_PHOTO, rot); s_ = empty(name + '_s', c_, loc=(0, -0.003, 0.0))
    box(name + '_sky', (0.3, 0.002, 0.2), (0, 0, 0.0), mat(name + 'skm', (0.55, 0.6, 0.62), 0.8), parent=s_)
    if kind == 'cliff':
        slab_xz(name + '_cl', [(-0.15, -0.1), (0.02, -0.1), (0.0, 0.02), (-0.15, 0.03)], -0.004, 0.001, mat(name + 'clm', (0.12, 0.11, 0.1), 0.8), s_)
        for j in range(6): prim('uv_sphere', f'{name}_d{j}', M_TYPE, s_, loc=(-0.1 + 0.022 * j + (0.02 if j > 3 else 0), -0.005, 0.035 - (0.03 * (j - 3) if j > 3 else 0)), segments=6, ring_count=4, radius=0.007)
    elif kind == 'camera':
        box(name + '_cb', (0.07, 0.002, 0.05), (0.0, -0.004, 0.0), M_TYPE, parent=s_)
        for sx in (-1, 1): prim('cylinder', f'{name}_cr{sx}', M_TYPE, s_, loc=(0.02 * sx, -0.004, 0.045), rot=(R(90), 0, 0), vertices=16, radius=0.022, depth=0.002)
        for sx in (-1, 0, 1): box(f'{name}_tl{sx}', (0.004, 0.002, 0.08), (0.02 * sx, -0.004, -0.06), M_TYPE, rot=(0, R(15 * sx), 0), parent=s_)
    elif kind == 'lemming':
        prim('uv_sphere', name + '_lb', mat(name + 'lbm', (0.35, 0.2, 0.08), 0.8), s_, loc=(0, -0.004, -0.02), segments=16, ring_count=8, radius=1.0, scale=(0.08, 0.002, 0.05))
    return c_
STILLS = [still('st_a', -1.25, 0.38, 'cliff', -3), still('st_b', -0.82, 0.42, 'lemming', 4), still('st_c', -1.2, -0.12, 'camera', 2)]
# the map: lemming country up north (green), Alberta far to the south-west (red); a crate that slides down a dotted path
MP = pin_card('map', 0.55, 0.05, 1.5, 1.05, M_PARCH)
_mp = empty('map_s', MP, loc=(0, -0.004, 0))
slab_xz('map_land', [(-0.68, -0.48), (0.68, -0.48), (0.7, 0.12), (0.45, 0.2), (0.2, 0.15), (-0.05, 0.24), (-0.4, 0.18), (-0.7, 0.1)], -0.002, 0.001, mat('mapland', (0.72, 0.6, 0.4), 0.85), _mp)
M_RANGE = mat('range', (0.2, 0.45, 0.2), 0.8, alpha=0.75); M_RANGE.blend_method = 'BLEND'
RANGE = slab_xz('map_range', [(-0.7, 0.1), (-0.4, 0.18), (-0.05, 0.24), (0.2, 0.15), (0.45, 0.2), (0.7, 0.12), (0.69, 0.42), (-0.7, 0.44)], -0.003, 0.001, M_RANGE, _mp)
typed('map_t1', 'LEMMING COUNTRY', 0.06, (0.0, -0.006, 0.32), (R(90), 0, 0), M_TYPE, _mp)
ALB = empty('map_alb', _mp, loc=(-0.42, -0.006, -0.28))
slab_xz('map_albs', [(-0.1, -0.12), (0.1, -0.12), (0.1, 0.1), (-0.06, 0.12)], -0.002, 0.002, mat('albm', (0.75, 0.08, 0.06), 0.6), ALB)
ALBT = typed('map_t2', 'ALBERTA', 0.055, (0.0, -0.006, -0.2), (R(90), 0, 0), M_STAMP, ALB)
ALBPIN = prim('uv_sphere', 'map_pin', M_PINR, ALB, loc=(0, -0.015, 0.0), segments=12, ring_count=8, radius=0.02)
DOTS = [prim('uv_sphere', f'map_dot{j}', M_STAMP, _mp, loc=(lerp(0.15, -0.38, j / 9), -0.006, lerp(0.3, -0.22, j / 9) + 0.06 * math.sin(j * 0.6)), segments=8, ring_count=4, radius=0.012) for j in range(10)]
CRATE = empty('map_crate', _mp, loc=(0.15, -0.02, 0.3)); box('crate_b', (0.1, 0.03, 0.07), (0, 0, 0), M_WOOD, bv=0.004, parent=CRATE)
typed('crate_t', 'LIVE', 0.025, (0, -0.017, 0), (R(90), 0, 0), M_TYPE, CRATE)
NOTE1 = pin_card('note1', -0.42, -0.58, 0.42, 0.2, M_NOTE, 3, parent=_mp); typed('note1t', 'NO WILD\nLEMMINGS', 0.04, (0, -0.004, -0.01), (R(90), 0, 0), M_TYPE, NOTE1)
NOTE2 = pin_card('note2', -0.95, -0.55, 0.36, 0.2, M_NOTE, -4); typed('note2t', 'WHO\nFILMED\nTHIS?', 0.036, (0, -0.004, -0.01), (R(90), 0, 0), M_TYPE, NOTE2)
def red_string(name, p0, p1, sag=0.06, parent=None):
    p0, p1 = Vector(p0), Vector(p1); pts = [p0.lerp(p1, u / 10) - Vector((0, 0, sag * math.sin(math.pi * u / 10))) for u in range(11)]
    return tube(name, [tuple(p) for p in pts], 0.003, M_STRING, parent or BD, seg=5)
STRINGS = [red_string('rs0', (-1.25, -0.035, 0.38 + 0.1), (-0.82, -0.035, 0.42 + 0.1)), red_string('rs1', (-0.82, -0.035, 0.52), (-1.2, -0.035, -0.02), 0.03),
           red_string('rs2', (-1.2, -0.035, -0.02), (0.13, -0.035, -0.23), 0.05)]
for o in STRINGS: hide(o)
typed('bd_head', 'CASE: THE LEMMING MYTH', 0.08, (0.0, -0.02, 0.66), (R(90), 0, 0), M_TYPE, BD)

# ---- the desk on the right wall: a banker's lamp, the case file, a film can, a typewriter, the stamp
DK = empty('desk', ROOM, loc=(RW / 2 - 0.55, 2.4, 0)); DK.rotation_euler = (0, 0, R(-90))      # its front (-y local) faces -x, into the room
DKZ = table('dk', DK, 0, 0, 1.6, 0.8, 0.78, m_top=M_WOOD)
LAMP = empty('lamp', DK, loc=(0.55, 0.2, DKZ))
prim('cylinder', 'lamp_b', M_BRASS, LAMP, loc=(0, 0, 0.015), vertices=24, radius=0.08, depth=0.03); tube('lamp_p', [(0, 0, 0.02), (0, 0, 0.32)], 0.01, M_BRASS, LAMP, seg=8)
sh_ = prim('cylinder', 'lamp_s', M_GREENG, LAMP, loc=(0, -0.04, 0.36), rot=(R(90), 0, 0), vertices=24, radius=0.075, depth=0.36); sh_.scale = (1.0, 0.55, 1.0)
LAMPL = light_at('lamp_l', 'SPOT', (0, 0, 0), (0, 0, -1), 60, (1.0, 0.78, 0.5), 0.05); LAMPL.data.spot_size = R(95); LAMPL.data.spot_blend = 0.8
FILE = empty('file', DK, loc=(-0.05, -0.05, DKZ + 0.005)); FILE.rotation_euler = (0, 0, R(-6))
box('file_b', (0.48, 0.33, 0.006), (0, 0, 0.003), M_MANILA, parent=FILE)
FCOV = empty('file_cv', FILE, loc=(-0.24, 0, 0.007))
box('file_c', (0.48, 0.33, 0.004), (0.24, 0, 0.002), M_MANILA, parent=FCOV)
box('file_tab', (0.14, 0.04, 0.004), (0.34, 0.18, 0.002), M_MANILA, parent=FCOV)
typed('file_t1', 'WHITE WILDERNESS', 0.04, (0.24, 0.02, 0.0045), (0, 0, 0), M_TYPE, FCOV); typed('file_t2', 'DISNEY  -  1958', 0.03, (0.24, -0.05, 0.0045), (0, 0, 0), M_TYPE, FCOV)
typed('file_t3', 'CASE FILE', 0.022, (0.34, 0.18, 0.0045), (0, 0, 0), M_TYPE, FCOV)
_pg = empty('file_pg', FILE, loc=(0, 0, 0.007))
box('file_pp', (0.42, 0.29, 0.002), (0, 0, 0.0), M_PAPER, parent=_pg)
typed('file_p1', 'TRUE-LIFE ADVENTURE\nWON: BEST DOCUMENTARY\n\nLEMMING SCENE:\nFILMED IN ALBERTA', 0.018, (-0.18, 0.08, 0.0012), (0, 0, 0), M_TYPE, _pg, align='LEFT')
EXPOSED = stamp_text('stamp_ex', 'EXPOSED', 0.1, (0.0, -0.04, 0.004), (0, 0, R(-14)), M_STAMP, _pg)
CAN = empty('filmcan', DK, loc=(-0.55, 0.12, DKZ))
lathe('can_b', [(0.0, 0.0), (0.17, 0.0), (0.17, 0.035), (0.0, 0.035)], 48, M_REEL, CAN)
lathe('can_l', [(0.0, 0.035), (0.175, 0.035), (0.175, 0.05), (0.0, 0.05)], 48, M_REEL, CAN)
box('can_lab', (0.2, 0.06, 0.002), (0, 0, 0.051), M_PAPER, parent=CAN); typed('can_t', 'WHITE WILDERNESS\n1958', 0.018, (0, 0, 0.0525), (0, 0, 0), M_TYPE, CAN)
TW = empty('typewriter', DK, loc=(0.2, 0.15, DKZ)); TW.rotation_euler = (0, 0, R(8))
box('tw_b', (0.34, 0.26, 0.09), (0, 0, 0.045), M_CAMB, bv=0.02, parent=TW); box('tw_k', (0.3, 0.12, 0.04), (0, -0.08, 0.08), M_CAMB, bv=0.01, rot=(R(-15), 0, 0), parent=TW)
TWP = empty('tw_carr', TW, loc=(0, 0.08, 0.13)); prim('cylinder', 'tw_pl', M_BLACK, TWP, rot=(0, R(90), 0), vertices=24, radius=0.03, depth=0.42)
box('tw_pp', (0.22, 0.004, 0.16), (0, 0.01, 0.1), M_PAPER, rot=(R(-12), 0, 0), parent=TWP)
TWTXT = typed('tw_txt', '', 0.014, (-0.1, 0.004, 0.1), (R(78), 0, 0), M_TYPE, TWP, align='LEFT')
for j in range(24):
    r_, c_ = divmod(j, 8); prim('cylinder', f'tw_key{j}', M_CHROME, TW, loc=(-0.12 + 0.034 * c_ + 0.01 * r_, -0.1 + 0.035 * r_, 0.1 + 0.01 * r_), vertices=10, radius=0.011, depth=0.01)
MUG = lathe('mug', [(0.0, 0.0), (0.04, 0.0), (0.042, 0.1), (0.036, 0.1), (0.034, 0.008), (0.0, 0.008)], 24, mat('mugm', (0.7, 0.68, 0.62), 0.3, coat=0.5), DK, loc=(-0.3, -0.25, DKZ))
# ---- the old TV on a stand by the desk: static, then a reporter at a desk and 1982
TV = empty('tv', ROOM, loc=(RW / 2 - 0.5, 4.3, 0.0)); TV.rotation_euler = (0, 0, R(-66))
table('tvst', TV, 0, 0, 0.6, 0.45, 0.7, m_top=M_WOODDK)
box('tv_b', (0.6, 0.45, 0.48), (0, 0.02, 0.95), M_WOODDK, bv=0.02, parent=TV)
TVS = box('tv_s', (0.42, 0.01, 0.32), (-0.04, -0.205, 0.97), M_TVG, bv=0.01, parent=TV)
for k in range(2): prim('cylinder', f'tv_k{k}', M_CHROME, TV, loc=(0.23, -0.21, 1.05 - 0.1 * k), rot=(R(90), 0, 0), vertices=12, radius=0.02, depth=0.02)
for sx in (-1, 1): tube(f'tv_ant{sx}', [(0, 0.05, 1.19), (0.2 * sx, 0.1, 1.45)], 0.004, M_CHROME, TV, seg=5)
TVSET = empty('tv_set', TV, loc=(-0.04, -0.215, 0.97))                # what the TV shows: a reporter at a newsroom desk, "1982"
box('tv_bg', (0.4, 0.002, 0.3), (0, 0, 0), mat('tvbg', (0.08, 0.12, 0.18), 0.8, emit=(0.15, 0.25, 0.4), estr=0.8), parent=TVSET)
M_SIL = mat('tvsil', (0.01, 0.012, 0.02), 0.8)
prim('cylinder', 'tv_head', M_SIL, TVSET, loc=(0.06, -0.004, 0.02), rot=(R(90), 0, 0), vertices=32, radius=0.045, depth=0.002)
slab_xz('tv_body', [(-0.03, -0.15), (0.15, -0.15), (0.14, -0.06), (0.1, -0.035), (0.02, -0.035), (-0.02, -0.06)], -0.005, 0.001, M_SIL, TVSET)
tube('tv_mic', [(-0.035, -0.006, -0.1), (-0.005, -0.006, -0.02)], 0.005, M_SIL, TVSET, seg=6); prim('uv_sphere', 'tv_mich', M_SIL, TVSET, loc=(-0.003, -0.006, -0.012), segments=10, ring_count=6, radius=0.014)
typed('tv_rpt', 'SPECIAL REPORT', 0.024, (-0.06, -0.007, 0.12), (R(90), 0, 0), mat('tvrm', (1, 1, 1), 0.5, emit=(0.9, 0.95, 1.0), estr=2.0), TVSET)
TV82 = typed('tv_82', '1982', 0.06, (-0.1, -0.007, 0.06), (R(90), 0, 0), mat('tv82m', (1, 1, 1), 0.5, emit=(1.0, 0.9, 0.5), estr=3.0), TVSET)
TVST = box('tv_static', (0.41, 0.002, 0.31), (-0.04, -0.217, 0.97), M_FILMV, parent=TV)
TVL = light_at('tv_l', 'AREA', (0, 0, 0), (0, 0, -1), 0.0, (0.6, 0.75, 1.0), 0.4)

# ---- the reconstruction table: a receipt, a snowy turntable with lemmings, a riverbank model with a crew man and a broom
RT = empty('recon', ROOM, loc=(1.15, 5.6, 0))
RTZ = table('rt', RT, 0, 0, 1.9, 0.9, 0.85, m_top=M_WOODDK)
REC = empty('receipt', RT, loc=(-0.72, 0.05, RTZ + 0.002)); REC.rotation_euler = (0, 0, R(12))
box('rec_p', (0.16, 0.3, 0.002), (0, 0, 0.001), M_PAPER, parent=REC)
typed('rec_t', 'GENERAL STORE\n\nLEMMINGS  x 1 LOT\nPAID', 0.014, (-0.065, 0.1, 0.003), (0, 0, 0), M_TYPE, REC, align='LEFT'); hide(REC)
TT = empty('turntable', RT, loc=(-0.25, 0.0, RTZ))
prim('cylinder', 'tt_base', M_CAMB, TT, loc=(0, 0, 0.03), vertices=48, radius=0.32, depth=0.06)
TTP = empty('tt_plat', TT, loc=(0, 0, 0.065))
prim('cylinder', 'tt_disc', M_SNOW, TTP, loc=(0, 0, 0.0), vertices=64, radius=0.3, depth=0.012)
for j in range(10):
    a_ = 2 * math.pi * j / 10; prim('uv_sphere', f'tt_sn{j}', M_SNOW, TTP, loc=(0.2 * math.cos(a_), 0.2 * math.sin(a_), 0.006), segments=10, ring_count=6, radius=1.0, scale=(0.05, 0.04, 0.012))
TTL = []                                                 # lemmings riding the turntable, running against the spin
for j in range(5):
    a_ = 2 * math.pi * j / 5; e_ = lem_inst(f'tt_lem{j}', TTP, 'run0', 0.85); e_.location = (0.19 * math.cos(a_), 0.19 * math.sin(a_), 0.006); e_.rotation_euler = (0, 0, a_ - math.pi / 2)
    TTL.append(e_)
box('tt_lab', (0.26, 0.002, 0.06), (0, -0.33, 0.04), M_PAPER, parent=TT); typed('tt_labt', 'EXHIBIT A', 0.022, (0, -0.332, 0.04), (R(90), 0, 0), M_TYPE, TT)
RB = empty('riverbank', RT, loc=(0.55, 0.0, RTZ))           # the riverbank model: a bank, a drop, a strip of water
slab_xz('rb_bank', [(-0.32, 0.0), (0.06, 0.0), (0.1, 0.22), (0.02, 0.26), (-0.32, 0.26)], -0.25, 0.5, M_SOIL, RB)
box('rb_top', (0.36, 0.5, 0.012), (-0.14, 0.0, 0.262), M_GRASS, parent=RB)
box('rb_water', (0.24, 0.5, 0.04), (0.2, 0.0, 0.02), M_RIVER, parent=RB)
CREW = figure('rb_crew', 'robber', M_COAT[2], (-0.25, 0.05, 0.268), 1.5, parent=RB, rz=R(90))
BROOM = empty('rb_broom', CREW, loc=(0.0, -0.025, 0.075))
tube('br_h', [(0, 0, 0.02), (0.0, -0.09, -0.07)], 0.0016, M_WOOD, BROOM, seg=5)
for j in range(9): tube(f'br_b{j}', [(0.0 + 0.004 * (j - 4), -0.088, -0.068), (0.007 * (j - 4), -0.1, -0.075)], 0.0012, M_ROPE, BROOM, seg=4)
RBL = []
for j in range(6): e_ = lem_inst(f'rb_lem{j}', RB, 'run1', 0.45); RBL.append(e_)
box('rb_lab', (0.26, 0.002, 0.06), (0.0, -0.33, 0.04), M_PAPER, parent=RB); typed('rb_labt', 'EXHIBIT B', 0.022, (0, -0.332, 0.04), (R(90), 0, 0), M_TYPE, RB)
# ---- room light: a dim cold bulb and the light the screen throws back into the room
RBULB = light_at('r_bulb', 'POINT', RL(-0.4, 3.0, 2.9), RL(-0.4, 3.0, 0.0), 7, (0.7, 0.8, 1.0), 0.15)
RSPILL = light_at('r_spill', 'AREA', RL(0, 0.35, SCR_Z + SCR_H / 2), RL(0, 3.0, 1.0), 14, (0.9, 0.85, 0.75), 1.5)
RFILL = light_at('r_fill', 'AREA', RL(0.0, 2.3, 3.0), RL(0.0, 2.3, 0.0), 200, (0.62, 0.72, 0.95), 4.5)   # a dim cold fill so a whip between stations never goes fully black
bpy.context.view_layer.update()
def aim(lt, p, q): lt.location = p; lt.rotation_mode = 'QUATERNION'; lt.rotation_quaternion = (q - p).to_track_quat('-Z', 'Y')
aim(LAMPL, DK.matrix_world @ Vector((0.55, 0.12, DKZ + 0.32)), DK.matrix_world @ Vector((-0.1, -0.05, DKZ)))
aim(TVL, TV.matrix_world @ Vector((-0.04, -0.4, 0.97)), TV.matrix_world @ Vector((-0.04, -1.5, 0.9)))
for o in [ROOM] + list(ROOM.children_recursive): RM.append(o)
for o in S.objects:
    if o.type == 'LIGHT':
        try: o.visible_camera = False
        except Exception: pass
RM += [PJL, LAMPL, TVL, RBULB, RSPILL, RFILL]
