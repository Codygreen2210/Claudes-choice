# ================================================================ Citicorp Center: 48 m square, 59 floors, on four 35 m (114 ft, nine-story) stilts at the middle of each side and a central
# core; the top slopes 45 degrees to the south (279 m at the north edge). Six tiers of V braces on each face (each 8 floors, 30.4 m) carry the loads down
# to the mid-side columns. In an 'x-ray' the silver skin fades and the steel shows. Built round the origin, faces at x, y = +-24.
TW = 24.0; Z0 = 35.0; FLH = 3.8; NFL = 56
def roof_z(y): return 255.0 + y                  # the 45-degree crown
TIER = 8 * FLH; NTIER = 6
XRAY = {'k': 0.0}

# ---------------------------------------------------------------- the skin: silver aluminium bands and dark ribbon windows; 'xray' (object property) fades it
def skin_mat(name, roof=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = bsdf(m); m.blend_method = 'BLEND'
    co = coord(nt, 'Object'); s = sepz(nt, co)
    band = math_(nt, 'LESS_THAN', math_(nt, 'FRACT', math_(nt, 'DIVIDE', math_(nt, 'SUBTRACT', s.outputs['Z'], Z0), FLH)), 0.47)
    if roof: band = math_(nt, 'MULTIPLY', band, 0.0)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); gn = sepz(nt, geo.outputs['Normal'])
    side = math_(nt, 'GREATER_THAN', math_(nt, 'ABSOLUTE', gn.outputs['X']), 0.5)
    u = sepz(nt, mixc(nt, side, s.outputs['X'], s.outputs['Y'])).outputs['X']
    mull = math_(nt, 'LESS_THAN', math_(nt, 'FRACT', math_(nt, 'DIVIDE', u, 1.52)), 0.05)        # thin mullions across the window bands
    glass = math_(nt, 'MULTIPLY', band, math_(nt, 'SUBTRACT', 1.0, mull))
    alu = mixc(nt, tnoise(nt, co, 0.08, 3.0, 0.0), (0.62, 0.63, 0.64), (0.7, 0.71, 0.72))
    nt.links.new(mixc(nt, glass, alu, (0.03, 0.04, 0.05)), b.inputs['Base Color'])
    nt.links.new(mixc(nt, glass, (0.85, 0.85, 0.85, 1), (1.0, 1.0, 1.0, 1)), b.inputs['Metallic'])
    nt.links.new(mixc(nt, glass, (0.32, 0.32, 0.32, 1), (0.06, 0.06, 0.06, 1)), b.inputs['Roughness'])
    # night: the window bands lit in patches (offices); SKIN_K = brightness, SKIN_S = share of offices lit
    k_ = nt.nodes.new('ShaderNodeValue'); k_.outputs[0].default_value = 0.0; s_ = nt.nodes.new('ShaderNodeValue'); s_.outputs[0].default_value = 0.3
    SKIN_K.append(k_); SKIN_S.append(s_)
    cell = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(math_(nt, 'FLOOR', math_(nt, 'DIVIDE', u, 3.05)), cell.inputs['X'])
    nt.links.new(math_(nt, 'FLOOR', math_(nt, 'DIVIDE', s.outputs['Z'], FLH)), cell.inputs['Y']); nt.links.new(gn.outputs['X'], cell.inputs['Z'])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell.outputs[0], wn.inputs['Vector'])
    lit = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', glass, math_(nt, 'LESS_THAN', wn.outputs['Value'], s_.outputs[0])), k_.outputs[0])
    b.inputs['Emission Color'].default_value = (1.0, 0.86, 0.62, 1); nt.links.new(math_(nt, 'MULTIPLY', lit, 1.4), b.inputs['Emission Strength'])
    # x-ray: mix to clear, keeping a faint blue edge
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = next(l.from_socket for l in nt.links if l.to_socket == out.inputs['Surface'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.2
    edge = nt.nodes.new('ShaderNodeEmission'); edge.inputs['Color'].default_value = (0.45, 0.7, 1.0, 1); edge.inputs['Strength'].default_value = 1.1
    ghost = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(math_(nt, 'MULTIPLY', lw.outputs['Facing'], 0.35), ghost.inputs['Fac']); nt.links.new(tr.outputs[0], ghost.inputs[1]); nt.links.new(edge.outputs[0], ghost.inputs[2])
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(objattr(nt, 'xray'), mx.inputs['Fac']); nt.links.new(src, mx.inputs[1]); nt.links.new(ghost.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m
SKIN_K = []; SKIN_S = []
M_SKIN = skin_mat('skin'); haze(M_SKIN)
M_ROOF = skin_mat('crown', roof=True); haze(M_ROOF)
def skin_lit(k, share=0.3):
    """k = how bright the lit offices are (0 by day), share = how many are lit"""
    for v in SKIN_K: v.outputs[0].default_value = k
    for v in SKIN_S: v.outputs[0].default_value = share

# the body: a box with the sloped top (two materials: walls, crown)
_tv = [(-TW, -TW, Z0), (TW, -TW, Z0), (TW, TW, Z0), (-TW, TW, Z0), (-TW, -TW, roof_z(-TW)), (TW, -TW, roof_z(-TW)), (TW, TW, roof_z(TW)), (-TW, TW, roof_z(TW))]
_tf = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
BODY_T = mesh('tower', _tv, _tf, M_SKIN, smooth_=False); BODY_T.data.materials.append(M_ROOF); BODY_T.data.polygons[5].material_index = 1
BODY_T['xray'] = 0.0
# the stilts (silver, 7.3 m square, at the middle of each side) and the core under the tower (dark glass lobby round a stone core)
M_STILT = mat('stilt', (0.66, 0.67, 0.68), 0.3, 0.9); noisy(M_STILT, 0.6, 0.06, 0.05); haze(M_STILT)
STILTS = []
for (cx_, cy_) in ((TW - 3.65, 0), (-TW + 3.65, 0), (0, TW - 3.65), (0, -TW + 3.65)):
    STILTS.append(box('stilt', (7.3, 7.3, Z0), (cx_, cy_, Z0 / 2), M_STILT, bv=0.15))
M_LOBBY = mat('lobby', (0.02, 0.025, 0.03), 0.05, 0.6); haze(M_LOBBY)
M_CORE = mat('core', (0.55, 0.53, 0.5), 0.6); noisy(M_CORE, 2.0, 0.1, 0.05); haze(M_CORE)
CORE_B = box('core_base', (17, 17, Z0), (0, 0, Z0 / 2), M_CORE)
LOBBY = box('lobby', (21, 21, 6.0), (0, 0, 3.0), M_LOBBY)
M_SOFFIT = mat('soffit', (0.6, 0.6, 0.6), 0.4, 0.8); haze(M_SOFFIT)
SOFFIT = box('soffit', (2 * TW - 0.2, 2 * TW - 0.2, 0.4), (0, 0, Z0 - 0.2), M_SOFFIT)

# ---------------------------------------------------------------- the steel (shown in the x-ray): V braces, the mid-side masts, corner posts, floor slabs, the core
M_STEEL = mat('steel', (0.62, 0.12, 0.05), 0.45, 0.3, emit=(1.0, 0.25, 0.08), estr=0.0); haze(M_STEEL)
M_JOINT = mat('joint', (0.25, 0.08, 0.05), 0.4, 0.4); haze(M_JOINT)
M_SLAB = emis_mix('slab', (0.5, 0.75, 1.0), 0.25, 'xray')
def face_pt(f, u, z, inset=1.0):
    """face f (0 south -y, 1 east +x, 2 north +y, 3 west -x): u runs left to right seen from outside"""
    if f == 0: return V3(u, -TW + inset, z)
    if f == 1: return V3(TW - inset, u, z)
    if f == 2: return V3(-u, TW - inset, z)
    return V3(-TW + inset, -u, z)
def beam_verts(p, q, w, vs, fs):
    """a square beam from p to q (w wide), appended to the vs/fs lists"""
    d = (q - p).normalized(); up = V3(0, 0, 1) if abs(d.z) < 0.95 else V3(1, 0, 0); a_ = d.cross(up).normalized() * w / 2; b_ = d.cross(a_).normalized() * w / 2
    i0 = len(vs)
    for e in (p, q):
        for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)): vs.append(tuple(e + a_ * sa + b_ * sb))
    for f_ in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)): fs.append(tuple(i0 + k for k in f_))
_sv = []; _sf = []; _jv = []; _jf = []
JOINTS = []                                      # every joint: (face, tier, side, t, world point, direction)
for f in range(4):
    for k in range(NTIER):
        zb = Z0 + k * TIER; zt = zb + TIER
        for side in (-1, 1):
            p = face_pt(f, side * TW * 0.97, zt); q = face_pt(f, 0.0, zb); beam_verts(p, q, 1.3, _sv, _sf)
            d = (q - p).normalized()
            for t in (0.0, 0.25, 0.5, 0.75):
                c_ = p.lerp(q, t + (0.04 if t == 0 else 0)); beam_verts(c_ - d * 1.1, c_ + d * 1.1, 1.75, _jv, _jf); JOINTS.append((f, k, side, t, c_, d))
        beam_verts(face_pt(f, 0.0, zb), face_pt(f, 0.0, zt), 1.6, _sv, _sf)             # the mast column up the middle of the face
        for side in (-1, 1): beam_verts(face_pt(f, side * TW * 0.97, zb), face_pt(f, side * TW * 0.97, zt), 0.9, _sv, _sf)    # corner posts
_mst = bpy.data.meshes.new('steel'); _mst.from_pydata(_sv, [], _sf); _mst.update(); STEEL = obj('steel', _mst, M_STEEL)
_mjt = bpy.data.meshes.new('joints'); _mjt.from_pydata(_jv, [], _jf); _mjt.update(); JOINTS_O = obj('joints', _mjt, M_JOINT)
print('joints', len(JOINTS))
_lv = []; _lf = []
for i in range(NFL + 1):
    z_ = Z0 + i * FLH
    if z_ > roof_z(-TW): break
    i0 = len(_lv)
    for (x_, y_) in ((-TW + 0.3, -TW + 0.3), (TW - 0.3, -TW + 0.3), (TW - 0.3, TW - 0.3), (-TW + 0.3, TW - 0.3)): _lv.append((x_, y_, z_))
    _lf.append((i0, i0 + 1, i0 + 2, i0 + 3))
_msl = bpy.data.meshes.new('slabs'); _msl.from_pydata(_lv, [], _lf); _msl.update(); SLABS = obj('slabs', _msl, M_SLAB); SLABS['xray'] = 0.0
for _a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(SLABS, _a, False)
CORE_UP = box('core_up', (17, 17, 190.0), (0, 0, Z0 + 95.0), M_CORE)        # (stops below the damper room)
STEEL_SET = [STEEL, JOINTS_O, SLABS, CORE_UP]

# ---------------------------------------------------------------- the damper in the crown: a 410-ton concrete block (8.8 x 8.8 x 2.4 m) on a film of oil,
# held by two big pistons; a power cabinet with green lamps (red when the power fails)
DAMP_C = V3(0, 3.0, 236.0)
M_CONC = pbr('ph:granite_wall', 0.9, 'damper', tint=(0.55, 0.55, 0.55), boxp=True, sat=0.0)
M_OIL = mat('oil', (0.35, 0.2, 0.03), 0.02, coat=1.0, emit=(1.0, 0.6, 0.15), estr=0.6); M_PIST = mat('piston', (0.75, 0.76, 0.78), 0.15, 1.0)
M_LAMPG = emis('lamp_g', (0.2, 1.0, 0.3), 6.0); M_LAMPR = emis('lamp_r', (1.0, 0.1, 0.05), 6.0); M_LAMPO = mat('lamp_off', (0.05, 0.05, 0.05), 0.3)
M_CAB = mat('cabinet', (0.32, 0.35, 0.3), 0.5, 0.4); M_CABLE = mat('cable', (0.02, 0.02, 0.02), 0.5); M_CABLEG = emis('cable_glow', (0.3, 0.9, 1.0), 5.0)
M_DFLOOR = mat('dampfloor', (0.12, 0.13, 0.14), 0.6, 0.5)
DAMP_ROOM = box('damp_floor', (20, 20, 0.6), DAMP_C - V3(0, 0, 1.75), M_DFLOOR)
OILP = box('oil', (11.0, 11.0, 0.1), DAMP_C - V3(0, 0, 1.4), M_OIL)
DAMPER = box('damper_block', (8.8, 8.8, 2.4), DAMP_C - V3(0, 0, 0.18), M_CONC, bv=0.05)
PISTONS = []
for s in (-1, 1):
    PISTONS.append(prim('cylinder', 'piston%d' % s, M_PIST, loc=DAMP_C + V3(s * 6.5, 0, 0), rot=(0, R(90), 0), radius=0.45, depth=4.2, vertices=20))
    box('piston_wall%d' % s, (0.8, 3.0, 3.6), DAMP_C + V3(s * 8.9, 0, 0.4), M_CORE)
CAB = box('cabinet', (2.0, 1.0, 3.0), DAMP_C + V3(-6.0, -6.5, 0.0), M_CAB, bv=0.03)
LAMPS = [prim('uv_sphere', 'lamp%d' % i, M_LAMPG, loc=DAMP_C + V3(-6.6 + 0.4 * i, -7.02, 0.9), segments=12, ring_count=8, radius=0.12) for i in range(4)]
CABLE_PTS = [DAMP_C + V3(-6.0, -6.4, 1.5), DAMP_C + V3(-6.0, -5.0, 2.2), DAMP_C + V3(-3.0, -2.5, 2.0), DAMP_C + V3(-0.5, -1.0, 1.05)]
CABLE = tube('cable', [CABLE_PTS[0].lerp(CABLE_PTS[1], 0)] + [p for p in CABLE_PTS], 0.12, M_CABLEG, seg=10)
DAMP_SET = [DAMP_ROOM, OILP, DAMPER, CAB, CABLE] + PISTONS + LAMPS + [o for o in S.objects if o.name.startswith('piston_wall')]
def damper_set(t, power, on):
    for o in DAMP_SET: o.hide_render = not on
    if not on: return
    sw = 0.45 * math.sin(2 * math.pi * t / 6.8) * power + 0.0             # the block slides back and forth (the tower's sway the other way)
    DAMPER.location = DAMP_C - V3(0, 0, 0.18) + V3(sw, 0, 0)
    for s, pp in zip((-1, 1), PISTONS): pp.location = DAMP_C + V3(s * 6.5 + sw * 0.5, 0, 0)
    for l_ in LAMPS: l_.material_slots[0].material = M_LAMPG if power > 0.5 else M_LAMPR
    CABLE.material_slots[0].material = M_CABLEG if power > 0.5 else M_CABLE

# ---------------------------------------------------------------- St. Peter's church: a granite block with a sharp sloped roof, under the south-west corner
M_GRAN = pbr('ph:granite_wall', 0.45, 'granite', tint=(0.62, 0.62, 0.64), boxp=True, sat=0.3); haze(M_GRAN)
_cv = [(-37, -35, 0), (-11, -35, 0), (-11, -11, 0), (-37, -11, 0), (-37, -35, 9), (-11, -35, 11), (-11, -11, 25), (-37, -11, 13)]
CHURCH = mesh('church', _cv, [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], M_GRAN, smooth_=False)
M_CGL = mat('church_glass', (0.04, 0.05, 0.06), 0.05, 0.5); haze(M_CGL)
box('church_slit', (0.3, 2.2, 16.0), (-10.9, -18.0, 9.0), M_CGL)
box('church_slit2', (2.2, 0.3, 7.0), (-20.0, -35.05, 4.5), M_CGL)
M_CROSS = mat('cross', (0.75, 0.76, 0.78), 0.2, 1.0); haze(M_CROSS)
box('cross_v', (0.35, 0.35, 4.0), (-12.5, -12.5, 26.6), M_CROSS); box('cross_h', (2.0, 0.35, 0.35), (-12.5, -12.5, 27.6), M_CROSS)
