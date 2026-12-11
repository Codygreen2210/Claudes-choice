# ================================================================ the tower as one leaning group, the hero joint (bolts, the welded plate), the night welding floor, corner wind,
# the plates over 200+ joints, Hurricane Ella, the newsstand during the strike
TOWER = empty('tower_root')
for o in [BODY_T, SOFFIT, CORE_B, LOBBY] + STILTS + STEEL_SET + DAMP_SET:
    o.parent = TOWER
def tower_lean(a_):
    """lean toward the north-west (away from a south-east corner wind), about the base"""
    TOWER.rotation_mode = 'QUATERNION'; TOWER.rotation_quaternion = Quaternion(V3(1, 1, 0).normalized(), -R(a_))

# ---------------------------------------------------------------- the hero joint: south face, tier 1, the left brace, part way down (2 m above the 11th office floor)
HJ_T = 0.5625; _hp = face_pt(0, -TW * 0.97, Z0 + 2 * TIER); _hq = face_pt(0, 0.0, Z0 + TIER)
HJ = _hp.lerp(_hq, HJ_T); HJ_D = (_hq - _hp).normalized(); HJ_N = V3(0, 1, 0); HJ_B = HJ_N.cross(HJ_D).normalized()          # (right-handed: a mirrored frame flips every normal)
HJ_M = Matrix((HJ_D, HJ_B, HJ_N)).transposed().to_4x4(); HJ_M.translation = HJ                  # local x along the brace, z into the building
FLOOR_Z = Z0 + 11 * FLH; CEIL_Z = FLOOR_Z + FLH
print('hero joint', tuple(round(v, 2) for v in HJ), 'floor', FLOOR_Z)
M_BOLT = mat('bolt', (0.35, 0.33, 0.3), 0.35, 0.9); M_SPL = mat('splice', (0.42, 0.11, 0.06), 0.4, 0.4)
M_PLATE = mat('weldplate', (0.3, 0.3, 0.31), 0.35, 0.85, emit=(1.0, 0.35, 0.05), estr=0.0)
M_BEAD = mat('bead', (0.2, 0.2, 0.2), 0.4, 0.8, emit=(1.0, 0.45, 0.08), estr=0.0)
HJROOT = empty('hj_root'); HJROOT.matrix_world = HJ_M; HJROOT.parent = TOWER
HJ_PARTS = [HJROOT]
for sz in (-1, 1):                                    # splice plates on the inside and outside faces
    HJ_PARTS.append(box('hj_spl%d' % sz, (2.6, 1.05, 0.06), (0, 0, sz * 0.68), M_SPL, parent=HJROOT))
for sy in (-1, 1):
    HJ_PARTS.append(box('hj_fl%d' % sy, (2.6, 0.06, 1.05), (0, sy * 0.68, 0), M_SPL, parent=HJROOT))
BOLTS = []                                            # (object, rest location, out direction): bolt heads on both splice plates (the outside ones snap in the what-if)
for side in (-1, 1):
    for i in range(8):
        for j in (-0.28, 0.28):
            loc = V3(-1.05 + 0.3 * i, j, side * 0.72)
            b_ = prim('cylinder', 'bolt%d%d%d' % (i, int(j > 0), side), M_BOLT, HJROOT, loc=loc, radius=0.045, depth=0.05, vertices=6)
            if side < 0: BOLTS.append((b_, loc.copy(), V3(0, 0, -1)))
            HJ_PARTS.append(b_)
WPLATE = box('hj_weldplate', (1.7, 1.15, 0.05), (0, 0, 0.78), M_PLATE, parent=HJROOT); HJ_PARTS.append(WPLATE)
BEADS = []
for (sz, lc) in (((1.7, 0.03, 0.03), (0, 0.575, 0.8)), ((1.7, 0.03, 0.03), (0, -0.575, 0.8)), ((0.03, 1.15, 0.03), (0.85, 0, 0.8)), ((0.03, 1.15, 0.03), (-0.85, 0, 0.8))):
    BEADS.append(box('hj_bead', sz, lc, M_BEAD, parent=HJROOT))
HJ_PARTS += BEADS
def hero_frame(t, show_bolts_snap, plate_k):
    """bolts shake then fly out (the what-if at 'snap'); plate_k: 0 no plate .. 1 welded (glow fades)"""
    for i, (b_, loc, dv) in enumerate(BOLTS):
        u = t - (T_SNAP - 0.35 + 0.05 * (i % 7))
        if show_bolts_snap and u > 0:
            b_.location = loc + dv * (4.0 * u + 0.5 * u * u) + V3(math.sin(i) * 0.6 * u, math.cos(i * 1.7) * 0.6 * u, -4.9 * u * u)
            b_.rotation_euler = (u * 9 * h1(i), u * 7 * h1(i + 3), 0); b_.hide_render = u > 1.2
        else:
            sh = 0.004 * math.sin(t * 90 + i) * smooth(T_GUST - 0.3, T_SNAP - 0.35, t) if show_bolts_snap else 0.0
            b_.location = loc + V3(sh, sh, 0); b_.rotation_euler = (0, 0, 0); b_.hide_render = False
    WPLATE.hide_render = plate_k <= 0.0
    for b_ in BEADS: b_.hide_render = plate_k <= 0.0
    glow = smooth(0.0, 0.15, plate_k) * (1 - smooth(0.6, 1.0, plate_k))
    bsdf(M_BEAD).inputs['Emission Strength'].default_value = 2.5 * glow
    bsdf(M_PLATE).inputs['Emission Strength'].default_value = 0.0

# ---------------------------------------------------------------- the 11th floor inside (seen in the day at 'bolted', at night with the welder): floor, ceiling, desks, windows
M_CARP2 = mat('carpet2', (0.16, 0.17, 0.19), 0.95, sheen=0.4); noisy(M_CARP2, 50.0, 0.12, 0.05)
M_TILE = mat('ceiltile', (0.8, 0.8, 0.78), 0.9)
M_PANEL = emis('panel', (1.0, 0.98, 0.92), 0.0)
M_INWIN = bpy.data.materials.new('inwin'); M_INWIN.use_nodes = True                     # the window wall from inside: clear glass bands, aluminium spandrels
_iw = M_INWIN.node_tree; _iw.nodes.remove(_iw.nodes['Principled BSDF']); _iwo = _iw.nodes['Material Output']
_iws = sepz(_iw, coord(_iw, 'Object'))
_iwb = math_(_iw, 'LESS_THAN', math_(_iw, 'FRACT', math_(_iw, 'DIVIDE', math_(_iw, 'SUBTRACT', _iws.outputs['Z'], Z0), FLH)), 0.47)
_iwg = _iw.nodes.new('ShaderNodeBsdfGlass'); _iwg.inputs['IOR'].default_value = 1.05; _iwg.inputs['Roughness'].default_value = 0.0; _iwg.inputs['Color'].default_value = (0.85, 0.9, 0.92, 1)
_iwa = _iw.nodes.new('ShaderNodeBsdfDiffuse'); _iwa.inputs['Color'].default_value = (0.55, 0.56, 0.57, 1)
_iwm = _iw.nodes.new('ShaderNodeMixShader'); _iw.links.new(_iwb, _iwm.inputs['Fac']); _iw.links.new(_iwa.outputs[0], _iwm.inputs[1]); _iw.links.new(_iwg.outputs[0], _iwm.inputs[2])
_iw.links.new(_iwm.outputs[0], _iwo.inputs['Surface'])
INSIDE = []
INSIDE.append(box('in_floor', (2 * TW - 0.4, 2 * TW - 0.4, 0.3), (0, 0, FLOOR_Z - 0.15), M_CARP2))
INSIDE.append(box('in_ceil', (2 * TW - 0.4, 2 * TW - 0.4, 0.3), (0, 0, CEIL_Z + 0.15), M_TILE))
for k in range(4):
    for j in range(3): INSIDE.append(box('in_panel%d%d' % (k, j), (1.2, 0.6, 0.02), (-18 + 12 * k, -18 + 8 * j, CEIL_Z - 0.01), M_PANEL))
for f, (c_, sz) in enumerate(((V3(0, -TW + 0.12, 0), (2 * TW, 0.03, FLH)), (V3(TW - 0.12, 0, 0), (0.03, 2 * TW, FLH)), (V3(0, TW - 0.12, 0), (2 * TW, 0.03, FLH)), (V3(-TW + 0.12, 0, 0), (0.03, 2 * TW, FLH)))):
    INSIDE.append(box('in_win%d' % f, sz, c_ + V3(0, 0, FLOOR_Z + FLH / 2), M_INWIN))
_desks = []
for k, (dx, dy, rr) in enumerate(((-17.0, -16.5, 0.0), (-4.0, -17.0, 0.0), (6.0, -16.0, 10.0))):
    d_ = P.place('ph:metal_office_desk', loc=(dx, dy, FLOOR_Z), rot_deg=rr, height=0.76, name='in_desk%d' % k); INSIDE.append(d_); INSIDE += list(d_.children_recursive)
for o in INSIDE: o.parent = o.parent or TOWER
IN_WIN0 = next(o for o in INSIDE if o.name == 'in_win0')
# the plywood box round the joint (night): two side walls and a low front, so the welding smoke and glare stay hidden from the tenants
M_PLY = pbr('ph:plywood', 0.5, 'plywood', boxp=True)
PLY = [box('ply_l', (0.04, 3.4, FLH - 0.05), (HJ.x - 2.6, -TW + 1.9, FLOOR_Z + FLH / 2), M_PLY), box('ply_r', (0.04, 2.4, FLH - 0.05), (HJ.x + 3.4, -21.0, FLOOR_Z + FLH / 2), M_PLY),
       box('ply_f', (1.9, 0.04, FLH - 0.05), (HJ.x - 1.65, -TW + 3.6, FLOOR_Z + FLH / 2), M_PLY)]
for o in PLY: o.parent = TOWER
WORKLT = bpy.data.objects.new('worklight', bpy.data.lights.new('worklight', 'POINT')); S.collection.objects.link(WORKLT); WORKLT.parent = TOWER
WORKLT.location = HJ + V3(0.4, 1.0, -0.2); WORKLT.data.color = (0.7, 0.85, 1.0); WORKLT.data.shadow_soft_size = 0.05; WORKLT.data.energy = 0.0
LAMPLT = bpy.data.objects.new('lamplight', bpy.data.lights.new('lamplight', 'AREA')); S.collection.objects.link(LAMPLT); LAMPLT.parent = TOWER
LAMPLT.location = V3(HJ.x, -TW + 3.0, CEIL_Z - 0.2); LAMPLT.data.size = 1.5; LAMPLT.data.color = (1.0, 0.85, 0.6); LAMPLT.data.energy = 0.0
LAMPLT.rotation_euler = (0, 0, 0)
# the welder at the joint, his hood and torch
WELD_AT = Matrix.Translation(V3(HJ.x + 0.05, -21.4, FLOOR_Z))
M_HOOD = mat('hood', (0.05, 0.05, 0.05), 0.5); M_VISOR = mat('visor', (0.02, 0.06, 0.03), 0.05, coat=1.0)
HOOD = empty('hood_root')
box('hood', (0.27, 0.31, 0.33), (0, 0.0, 0.06), M_HOOD, bv=0.05, parent=HOOD); box('visor', (0.14, 0.02, 0.06), (0, -0.162, 0.07), M_VISOR, parent=HOOD)
TORCH = empty('torch_root')
prim('cylinder', 'torch', M_BOLT, TORCH, loc=(0, -0.15, 0), rot=(R(90), 0, 0), radius=0.018, depth=0.34, vertices=12)
prim('cone', 'torch_tip', M_CHROME, TORCH, loc=(0, -0.34, 0), rot=(R(-90), 0, 0), radius1=0.02, radius2=0.006, depth=0.05, vertices=12)
M_ARC = emis('arc', (0.75, 0.88, 1.0), 120.0)
ARC = prim('uv_sphere', 'arc', M_ARC, TORCH, loc=(0, -0.37, 0), segments=12, ring_count=8, radius=0.02)
M_SPARK = emis('spark', (1.0, 0.62, 0.18), 40.0)
SPARKS = [prim('uv_sphere', 'spark%d' % i, M_SPARK, segments=6, ring_count=4, radius=0.007) for i in range(60)]
for o in SPARKS:
    for _a in ('visible_diffuse', 'visible_glossy', 'visible_shadow'): setattr(o, _a, False)
WELD_SET = [WELDER, HOOD, TORCH, ARC, WORKLT] + list(HOOD.children) + list(TORCH.children) + SPARKS
def welder_frame(t, on):
    for o in WELD_SET + PLY: o.hide_render = not on
    if not on: WORKLT.data.energy = 0.0; return
    k = int(t * 2.0) % 3; key = ('weld', k)
    Mt = TOWER.matrix_world @ WELD_AT
    WELDER.data = MAN_BAKED[key]; WELDER.matrix_world = Mt
    HOOD.matrix_world = Mt @ BONE_AT[key]['head'] @ Matrix.Translation((0, 0.08, 0.02)) @ Matrix.Rotation(R(-90), 4, 'X')
    Mw = Mt @ BONE_AT[key]['wrist.R']
    tip0 = HJROOT.matrix_world @ V3(-0.2, 0.575, 0.84)                    # the arc on the plate's top seam                       # the arc sits on the plate's edge
    hand = Mw.translation; dv = (tip0 - hand).normalized()
    TORCH.matrix_world = Matrix.Translation(hand) @ dv.to_track_quat('-Y', 'Z').to_matrix().to_4x4()
    fl = 0.95 + 0.05 * math.sin(t * 61.0) * math.sin(t * 23.0 + 1.0)          # a slight shimmer only (no strobing: photosensitivity)
    WORKLT.location = (TOWER.matrix_world.inverted() @ (tip0 + V3(0, 0.4, 0.2))); WORKLT.data.energy = 70.0 * fl
    tipw = TORCH.matrix_world @ V3(0, -0.37, 0)
    for i, sp in enumerate(SPARKS):
        life = 0.55 + 0.3 * h1(i); ph = (t / life + h1(i + 7)) % 1.0; u = ph * life
        v0 = V3((h1(i + 1) - 0.5) * 3.0, 0.6 + 1.6 * h1(i + 2), 0.6 + 1.8 * h1(i + 3))
        p = tipw + v0 * u + V3(0, 0, -4.9 * u * u)
        if p.z < FLOOR_Z + 0.02: p.z = FLOOR_Z + 0.02
        sp.location = p; sp.scale = (1 + 1.2 * (1 - ph),) * 3

# ---------------------------------------------------------------- plates over 200+ joints (night): every joint gets a plate in a random order, glowing as it's welded
M_JPL = mat('jplate', (0.38, 0.38, 0.4), 0.35, 0.85)
_pnt = M_JPL.node_tree; _pa = _pnt.nodes.new('ShaderNodeAttribute'); _pa.attribute_name = 'tw'
PL_PROG = _pnt.nodes.new('ShaderNodeValue'); PL_PROG.outputs[0].default_value = 0.0
_age = math_(_pnt, 'SUBTRACT', PL_PROG.outputs[0], _pa.outputs['Fac'])
_shown = math_(_pnt, 'GREATER_THAN', _age, 0.0)
_hot = math_(_pnt, 'MULTIPLY', _shown, math_(_pnt, 'SUBTRACT', 1.0, ramp_v(_pnt, _age, 0.0, 0.12)))
bsdf(M_JPL).inputs['Emission Color'].default_value = (1.0, 0.45, 0.08, 1); _pnt.links.new(math_(_pnt, 'MULTIPLY', _hot, 25.0), bsdf(M_JPL).inputs['Emission Strength'])
_pout = _pnt.nodes['Material Output']; _psrc = _pnt.nodes['Principled BSDF'].outputs[0]
_ptr = _pnt.nodes.new('ShaderNodeBsdfTransparent'); _pmx = _pnt.nodes.new('ShaderNodeMixShader')
_pnt.links.new(_shown, _pmx.inputs['Fac']); _pnt.links.new(_ptr.outputs[0], _pmx.inputs[1]); _pnt.links.new(_psrc, _pmx.inputs[2]); _pnt.links.new(_pmx.outputs[0], _pout.inputs['Surface'])
_pv = []; _pf = []; _ptw = []
_rr = random.Random(11); _order = list(range(len(JOINTS))); _rr.shuffle(_order)
for rank, ji in enumerate(_order):
    f, k, side, t_, c_, d_ = JOINTS[ji]; nrm = (c_ - V3(0, 0, c_.z)); nrm = V3(0, 1, 0) if f == 0 else V3(-1, 0, 0) if f == 1 else V3(0, -1, 0) if f == 2 else V3(1, 0, 0)
    n0 = len(_pf); beam_verts(c_ + nrm * 0.95 - d_ * 1.3, c_ + nrm * 0.95 + d_ * 1.3, 1.9, _pv, _pf)
    _ptw += [rank / len(JOINTS)] * (len(_pf) - n0)
_mpl = bpy.data.meshes.new('jplates'); _mpl.from_pydata(_pv, [], _pf); _mpl.update()
_tw = _mpl.attributes.new('tw', 'FLOAT', 'FACE')
for i, v in enumerate(_ptw): _tw.data[i].value = v
JPLATES = obj('jplates', _mpl, M_JPL); JPLATES.parent = TOWER

# ---------------------------------------------------------------- corner wind: streaks blowing from the south-east at the tower's corner
M_WIND = emis_mix('wind', (0.85, 0.92, 1.0), 2.5, 'wk')
WIND = []
WDIR = V3(-1, 1, 0).normalized()
for i in range(70):
    o = box('wind%d' % i, (24.0, 0.22, 0.22), (0, 0, 0), M_WIND); o.rotation_euler = (0, 0, math.atan2(WDIR.y, WDIR.x)); o['wk'] = 0.0; WIND.append(o)
    for _a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(o, _a, False)
def wind_frame(t, k):
    for i, o in enumerate(WIND):
        o.hide_render = k <= 0.01
        if k <= 0.01: continue
        lane = (h1(i) - 0.5) * 120.0; z = 40.0 + 230.0 * h1(i + 9); sp = 55.0 + 25 * h1(i + 4)
        s_ = ((t * sp + 400 * h1(i + 2)) % 360.0) - 180.0
        o.location = V3(TW + 6, -TW - 6, 0) + WDIR * s_ + V3(1, 1, 0).normalized() * lane + V3(0, 0, z)
        o['wk'] = k * smooth(-180, -120, s_) * (1 - smooth(60, 160, s_)) * (0.5 + 0.5 * h1(i + 5))

# ---------------------------------------------------------------- Hurricane Ella and the map pins (seen from up high)
M_HUR = bpy.data.materials.new('hurricane'); M_HUR.use_nodes = True; M_HUR.blend_method = 'BLEND'
_hn = M_HUR.node_tree; _hb = bsdf(M_HUR); _hi = _hn.nodes.new('ShaderNodeTexImage'); _hi.image = bpy.data.images.load(os.path.join(HERE, 'hurricane.png')); _hi.extension = 'CLIP'
_hn.links.new(coord(_hn, 'Generated'), _hi.inputs['Vector']); _hn.links.new(_hi.outputs['Color'], _hb.inputs['Base Color']); _hn.links.new(_hi.outputs['Alpha'], _hb.inputs['Alpha'])
_hb.inputs['Roughness'].default_value = 0.9; _hb.inputs['Emission Color'].default_value = (1, 1, 1, 1); _hn.links.new(math_(_hn, 'MULTIPLY', _hi.outputs['Alpha'], 0.25), _hb.inputs['Emission Strength'])
HUR = prim('plane', 'hurricane', M_HUR, size=1.0, scale=(700000.0, 700000.0, 1.0)); HUR.visible_shadow = False
def ella_xy(t):
    """km east / north of New York: up from off Cape Hatteras, then turning out to sea"""
    pts = [(-40.0, -900.0), (-20.0, -620.0), (40.0, -470.0), (300.0, -380.0), (700.0, -250.0)]
    k = smooth(T_RISE, T_EVAC + 1.0, t) * 2.0 + smooth(T_TURN - 0.2, T_TURN + 3.5, t) * 2.0
    i = min(3, int(k)); u = k - i; a_, b_ = pts[i], pts[i + 1]
    return a_[0] * (1 - u) + b_[0] * u, a_[1] * (1 - u) + b_[1] * u
M_PIN = emis('pin', (1.0, 0.95, 0.85), 30.0); M_RING = emis_mix('evac', (1.0, 0.12, 0.05), 12.0, 'rk')
PIN = prim('uv_sphere', 'nyc_pin', M_PIN, segments=16, ring_count=8, radius=1.0)
_rv = []; _rf = []
for k in range(64):
    a_ = 2 * math.pi * k / 64
    for r_ in (0.9, 1.0): _rv.append((r_ * math.cos(a_), r_ * math.sin(a_), 0.0))
for k in range(64): k2 = (k + 1) % 64; _rf.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
RING = mesh('evac_ring', _rv, _rf, M_RING, smooth_=False); RING['rk'] = 0.0
for o in (PIN, RING): o.visible_shadow = False
def map_frame(t, alt, on):
    HUR.hide_render = not on; PIN.hide_render = not on; RING.hide_render = not on
    if not on: return
    ex, ey = ella_xy(t); HUR.location = V3(ex * 1000.0, ey * 1000.0, 9000.0); HUR.rotation_euler = (0, 0, t * 0.12)
    s_ = max(1.0, alt * 0.006); PIN.location = V3(0, 0, 50.0); PIN.scale = (s_, s_, s_ * 0.3)
    rk = smooth(T_EVAC - 0.2, T_EVAC + 0.4, t) * (1 - smooth(T_TURN + 2.0, T_TURN + 3.0, t))
    pr = 1.0 + 0.25 * math.sin(t * 9.0); RING.scale = (alt * 0.035 * pr, alt * 0.035 * pr, 1.0); RING.location = V3(0, 0, 60.0); RING['rk'] = rk
    RING.hide_render = rk <= 0.01

# ---------------------------------------------------------------- lightning (one flash at the power cut, under 3 a second)
def flash_k(t):
    u = t - (T_DARK - 0.25)
    return max(0.0, 1.0 - abs(u) / 0.07) + 0.6 * max(0.0, 1.0 - abs(u - 0.2) / 0.06)

# ---------------------------------------------------------------- the newsstand on Lexington during the 1978 strike: a green kiosk, bundles of old papers, the sign
NS = V3(AV_X0 + AV_W / 2 + 2.4, -26.0, 0.0)
M_KIOSK = mat('kiosk', (0.08, 0.22, 0.13), 0.5, 0.3, coat=0.3); haze(M_KIOSK)
M_SIGN = mat('strikesign', (0.9, 0.9, 0.9), 0.6)
_snt2 = M_SIGN.node_tree; _si = _snt2.nodes.new('ShaderNodeTexImage'); _si.image = bpy.data.images.load(os.path.join(HERE, 'strike.png'))
_snt2.links.new(coord(_snt2, 'Generated'), _si.inputs['Vector']); _snt2.links.new(_si.outputs['Color'], bsdf(M_SIGN).inputs['Base Color'])
_snt2.links.new(_si.outputs['Color'], bsdf(M_SIGN).inputs['Emission Color']); bsdf(M_SIGN).inputs['Emission Strength'].default_value = 0.15
M_PAPERS = mat('papers', (0.75, 0.73, 0.68), 0.85); M_TWINE = mat('twine', (0.5, 0.38, 0.2), 0.9)
NEWS = [box('kiosk', (1.6, 3.2, 2.5), NS + V3(0, 0, 1.25), M_KIOSK, bv=0.04), box('kiosk_roof', (2.3, 3.8, 0.12), NS + V3(-0.25, 0, 2.6), M_KIOSK, bv=0.03),
        box('kiosk_shelf', (0.6, 3.0, 0.08), NS + V3(-1.05, 0, 1.0), M_KIOSK)]
_sg = prim('plane', 'strike_sign', M_SIGN, loc=NS + V3(-0.82, 0, 1.85), size=1.0, scale=(2.0, 1.0, 1.0)); _sg.rotation_euler = (R(90), 0, R(-90)); NEWS.append(_sg)
for k in range(4):
    bp = NS + V3(-1.3 - 0.45 * (k % 2), -0.9 + 0.62 * k, 0.0)
    NEWS.append(box('bundle%d' % k, (0.42, 0.56, 0.32 + 0.08 * (k % 2)), bp + V3(0, 0, 0.18), M_PAPERS))
    NEWS.append(box('twine%d' % k, (0.44, 0.02, 0.42), bp + V3(0, 0, 0.2), M_TWINE))
