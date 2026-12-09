# ================================================================ effects: the splash where the road hits the water, the wind lines of the diagram, the glow on the
# solid girder sides, and the wreck on the bottom (now a reef: plumose anemones, sea stars, kelp, rockfish).
# ---------------------------------------------------------------- the splash: spray thrown up along each piece as it hits (a geyser over 100 ft), and a foam patch
M_SPRAY = bpy.data.materials.new('spray'); M_SPRAY.use_nodes = True; _spn = M_SPRAY.node_tree; _spn.nodes.remove(_spn.nodes['Principled BSDF'])
_spd = _spn.nodes.new('ShaderNodeBsdfPrincipled'); _spd.inputs['Base Color'].default_value = (0.86, 0.89, 0.9, 1); _spd.inputs['Roughness'].default_value = 0.6
_spd.inputs['Emission Color'].default_value = (0.7, 0.74, 0.76, 1); _spd.inputs['Emission Strength'].default_value = 0.35
_spt = _spn.nodes.new('ShaderNodeBsdfTransparent'); _spm = _spn.nodes.new('ShaderNodeMixShader'); _spm.inputs['Fac'].default_value = 0.3
_spn.links.new(_spt.outputs[0], _spm.inputs[1]); _spn.links.new(_spd.outputs[0], _spm.inputs[2])
_spn.links.new(_spm.outputs[0], next(n for n in _spn.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface']); haze(M_SPRAY)
_sr = np.random.RandomState(7)
NSP = 2600; _ico = bmesh.new(); bmesh.ops.create_icosphere(_ico, subdivisions=1, radius=1.0); _IV = np.array([v.co[:] for v in _ico.verts]); _IF = [[v.index for v in f.verts] for f in _ico.faces]; _ico.free()
SPR = []                                     # (piece k, x, y, vx, vy, vz, size, delay)
for i in range(NSP):
    k = i % 4; x = _sr.uniform(FALLX[k] + 2, FALLX[k + 1] - 2); y = _sr.uniform(-7, 7)
    jet = _sr.rand() < 0.3                                                  # a third go straight up in tall jets (the geyser, over 100 ft)
    up = _sr.uniform(15.0, 24.0) if jet else _sr.uniform(4.0, 13.0); out = (_sr.uniform(0.5, 3.0) if jet else _sr.uniform(3.0, 14.0)) * (1 if y > 0 else -1)
    SPR.append((k, x, y, _sr.uniform(-2, 2), out, up, _sr.uniform(0.12, 0.55) * (1.4 if jet else 1.0), _sr.uniform(0.0, 0.35)))
_sv = []; _sf = []
for i in range(NSP):
    b0 = len(_sv); _sv += [tuple(v) for v in _IV]; _sf += [tuple(b0 + j for j in f_) for f_ in _IF]
_sme = bpy.data.meshes.new('spray'); _sme.from_pydata(_sv, [], _sf); _sme.update()
for p_ in _sme.polygons: p_.use_smooth = True
SPRAY = obj('spray', _sme, M_SPRAY); SPRAY.hide_render = True
def t_hit(k): return T_FALL + FALL_DT[k] + math.sqrt(2 * (DZ - 1.0) / 9.81)
def spray_frame(t):
    if t < t_hit(0) - 0.2 or t > t_hit(3) + 6.0: SPRAY.hide_render = True; return
    SPRAY.hide_render = False; arr = np.zeros((NSP, len(_IV), 3))
    for i, (k, x, y, vx, vy, vz, sz, dl) in enumerate(SPR):
        u = t - t_hit(k) - dl
        if u <= 0: arr[i] = (x, y, -30.0); continue
        dr = 1.0 - math.exp(-u * 0.35)                                   # air drag on the spray
        px = x + vx * dr / 0.35; py = y + vy * dr / 0.35; pz = vz * u - 0.5 * 9.81 * u * u * 0.8
        s_ = sz * (1.0 + 2.6 * u) * (1.0 if pz > -0.5 else max(0.0, 1.0 + pz / 3.0))
        if pz < -3.0 or s_ <= 0.01: arr[i] = (x, y, -30.0); continue
        arr[i] = _IV * s_ + np.array([px, py, max(pz, -2.0)])
    _set_verts(SPRAY, arr.reshape(-1, 3))
M_FOAMP = bpy.data.materials.new('foampatch'); M_FOAMP.use_nodes = True; _fpn = M_FOAMP.node_tree; _fpn.nodes.remove(_fpn.nodes['Principled BSDF'])
_fpb = _fpn.nodes.new('ShaderNodeBsdfPrincipled'); _fpb.inputs['Base Color'].default_value = (0.8, 0.83, 0.82, 1); _fpb.inputs['Roughness'].default_value = 0.7
_fpt = _fpn.nodes.new('ShaderNodeBsdfTransparent'); _fpm = _fpn.nodes.new('ShaderNodeMixShader')
FOAM_A = _fpn.nodes.new('ShaderNodeValue'); FOAM_A.outputs[0].default_value = 0.0
_fuv = sepz(_fpn, coord(_fpn, 'Generated')); _fr = math_(_fpn, 'LENGTH', 0.0) if False else None
_gx = math_(_fpn, 'SUBTRACT', _fuv.outputs['X'], 0.5); _gy = math_(_fpn, 'SUBTRACT', _fuv.outputs['Y'], 0.5)
_rr = math_(_fpn, 'SQRT', math_(_fpn, 'ADD', math_(_fpn, 'MULTIPLY', _gx, _gx), math_(_fpn, 'MULTIPLY', _gy, _gy)))
_fal = math_(_fpn, 'MULTIPLY', math_(_fpn, 'MULTIPLY', ramp_v(_fpn, _rr, 0.5, 0.25), ramp_v(_fpn, tnoise(_fpn, coord(_fpn, 'Object'), 0.25, 6.0, 1.0), 0.35, 0.6)), FOAM_A.outputs[0])
_fpn.links.new(_fal, _fpm.inputs['Fac']); _fpn.links.new(_fpt.outputs[0], _fpm.inputs[1]); _fpn.links.new(_fpb.outputs[0], _fpm.inputs[2])
_fpn.links.new(_fpm.outputs[0], next(n for n in _fpn.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface']); haze(M_FOAMP)
FOAMP = prim('plane', 'foampatch', M_FOAMP, loc=((XA + XB) / 2, 0, 0.35), size=1.0); FOAMP.hide_render = True
M_MIST = bpy.data.materials.new('mist'); M_MIST.use_nodes = True; _mn_ = M_MIST.node_tree; _mn_.nodes.remove(_mn_.nodes['Principled BSDF'])
_mv = _mn_.nodes.new('ShaderNodeVolumePrincipled'); _mv.inputs['Color'].default_value = (0.9, 0.92, 0.93, 1)
MIST_D = _mn_.nodes.new('ShaderNodeValue'); MIST_D.outputs[0].default_value = 0.0
_mg = sepz(_mn_, coord(_mn_, 'Generated')); _mgx = math_(_mn_, 'SUBTRACT', _mg.outputs['X'], 0.5); _mgy = math_(_mn_, 'SUBTRACT', _mg.outputs['Y'], 0.5); _mgz = math_(_mn_, 'SUBTRACT', _mg.outputs['Z'], 0.5)
_mr = math_(_mn_, 'ADD', math_(_mn_, 'ADD', math_(_mn_, 'MULTIPLY', _mgx, _mgx), math_(_mn_, 'MULTIPLY', _mgy, _mgy)), math_(_mn_, 'MULTIPLY', _mgz, _mgz))
_mden = math_(_mn_, 'MULTIPLY', math_(_mn_, 'MULTIPLY', ramp_v(_mn_, _mr, 0.25, 0.05), ramp_v(_mn_, tnoise(_mn_, coord(_mn_, 'Object'), 0.9, 6.0, 1.2), 0.35, 0.75)), MIST_D.outputs[0])
_mn_.links.new(_mden, _mv.inputs['Density']); _mn_.links.new(_mv.outputs[0], next(n for n in _mn_.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Volume'])
MISTS = []
for k in range(4):
    o = prim('ico_sphere', f'mist{k}', M_MIST, loc=((FALLX[k] + FALLX[k + 1]) / 2, 0, 0), subdivisions=2, radius=1.0); o.hide_render = True; MISTS.append(o)
def mist_frame(t):
    for k, o in enumerate(MISTS):
        u = t - t_hit(k)
        if u < 0 or u > 8.0: o.hide_render = True; continue
        o.hide_render = False; h = 8 + 26 * (1 - math.exp(-u * 1.1)); w = (FALLX[k + 1] - FALLX[k]) * 0.6 + 10 * u
        o.location.z = h * 0.45; o.scale = (w, 10 + 7 * u, h)
        MIST_D.outputs[0].default_value = 0.22 * min(1.0, u * 3.0) * max(0.0, 1.0 - u / 8.0)
def foam_frame(t):
    u = t - t_hit(0)
    if u < 0: FOAMP.hide_render = True; return
    FOAMP.hide_render = False; FOAMP.scale = (230 + 25 * u, 40 + 9 * u, 1); FOAM_A.outputs[0].default_value = min(1.0, u * 1.5) * max(0.25, 1.0 - u / 30.0)

# ---------------------------------------------------------------- the diagram: wind lines across the broken end (x = XA), from the wind side (-y) to the lee side (+y)
WIND_X = XA + 1.2
M_WIND = bpy.data.materials.new('windline'); M_WIND.use_nodes = True; _wn = M_WIND.node_tree; _wn.nodes.remove(_wn.nodes['Principled BSDF'])
_we = _wn.nodes.new('ShaderNodeEmission'); _we.inputs['Color'].default_value = (0.85, 0.93, 1.0, 1); _we.inputs['Strength'].default_value = 2.2
_wt = _wn.nodes.new('ShaderNodeBsdfTransparent'); _wm2 = _wn.nodes.new('ShaderNodeMixShader')
WIND_T = _wn.nodes.new('ShaderNodeValue'); WIND_T.outputs[0].default_value = 0.0
WIND_A = _wn.nodes.new('ShaderNodeValue'); WIND_A.outputs[0].default_value = 0.0
_wy = sepz(_wn, coord(_wn, 'Object')).outputs['Y']
_wph = math_(_wn, 'FRACT', math_(_wn, 'DIVIDE', math_(_wn, 'SUBTRACT', _wy, WIND_T.outputs[0]), 4.0))
_wdash = math_(_wn, 'MULTIPLY', ramp_v(_wn, _wph, 0.0, 0.35), ramp_v(_wn, _wph, 0.75, 0.55))
_wn.links.new(math_(_wn, 'MULTIPLY', _wdash, WIND_A.outputs[0]), _wm2.inputs['Fac']); _wn.links.new(_wt.outputs[0], _wm2.inputs[1]); _wn.links.new(_we.outputs[0], _wm2.inputs[2])
_wn.links.new(_wm2.outputs[0], next(n for n in _wn.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
WIND_Z = [-10.0, -7.6, -5.6, -4.1, -3.0, -2.1, 2.1, 3.0, 4.1, 5.6, 7.6, 10.0]
NWP = 180; WIND_SEG = 6
def _wind_mesh():
    n = len(WIND_Z); vs = [(0.0, 0.0, 0.0)] * (n * NWP * WIND_SEG); fs = []
    for l in range(n):
        b0 = l * NWP * WIND_SEG
        for i in range(NWP - 1):
            for k in range(WIND_SEG): k2 = (k + 1) % WIND_SEG; fs.append((b0 + i * WIND_SEG + k, b0 + i * WIND_SEG + k2, b0 + (i + 1) * WIND_SEG + k2, b0 + (i + 1) * WIND_SEG + k))
    me = bpy.data.meshes.new('wind'); me.from_pydata(vs, [], fs); me.update(); return obj('wind', me, M_WIND)
WIND = _wind_mesh(); WIND.hide_render = True
def wind_frame(t, on, th, zc_w, swirl):
    """streamlines in the (y, z) plane at WIND_X: they part round the deck section (tilted by th about the axis at world height zc_w) and roll into eddies behind it"""
    WIND.hide_render = not on
    if not on: return
    WIND_T.outputs[0].default_value = t * 9.0
    ys = np.linspace(-32.0, 30.0, NWP); out = np.zeros((len(WIND_Z), NWP, WIND_SEG, 3)); ang = np.linspace(0, 2 * np.pi, WIND_SEG, endpoint=False)
    for l, z0 in enumerate(WIND_Z):
        for i, y in enumerate(ys):
            # in the deck's own frame the line runs level at z0, bows away from the section, and near the section turns with it
            bump = math.exp(-(y / 8.0) ** 2); lz = z0 + math.copysign(1.0, z0) * 1.6 * math.exp(-(abs(z0) - 2.0) / 3.0) * bump; ly = y
            if y > 6.0 and abs(z0) < 4.5:                                  # eddies shed off the lee girder, bigger as the twist grows
                u = y - 6.0; amp = (0.3 + swirl * 1.5) * math.exp(-u / 12.0) * min(1.0, u / 3.0)
                ly += amp * math.sin(u * 0.8 - t * 3.0 + l); lz += amp * math.cos(u * 0.8 - t * 3.0 + l)
            a_ = th * math.exp(-(y / 13.0) ** 2); ca, sa = math.cos(a_), math.sin(a_)
            yw = ly * ca - lz * sa; zw = zc_w + ly * sa + lz * ca
            out[l, i, :, 0] = WIND_X + 0.045 * np.cos(ang); out[l, i, :, 1] = yw; out[l, i, :, 2] = zw + 0.045 * np.sin(ang)
    _set_verts(WIND, out.reshape(-1, 3))
# the girder ends glow orange while the narration names "solid steel sides" (two outlines that ride on the broken end)
M_GLOW = emis('glow', (1.0, 0.45, 0.08), 6.0)
GLOWS = []
for s in (-1, 1):
    g_ = empty(f'glow{s}')
    for (dy, dz, sy, sz) in ((0, 1.27, 0.55, 0.08), (0, -1.27, 0.55, 0.08), (-0.27, 0, 0.08, 2.6), (0.27, 0, 0.08, 2.6)):
        box(f'glowb{s}{dy}{dz}', (0.08, sy, sz), (0, dy, dz), M_GLOW, parent=g_)
    GLOWS.append((s, g_))
GLOW_PARTS = [o for _, g_ in GLOWS for o in [g_] + list(g_.children)]
def glow_frame(t, on):
    for o in GLOW_PARTS: o.hide_render = not on
    if not on: return
    for s, g_ in GLOWS: g_.matrix_world = deck_mat(XA - 0.05, s * 5.85, t, -0.73)

# ---------------------------------------------------------------- the wreck on the bottom (55 m down): four broken road pieces, bent, half sunk in the mud, grown over
M_WRECK = pbr('ph:green_metal_rust', 0.5, 'wreck', tint=(0.45, 0.5, 0.42), sat=0.4, boxp=True); haze(M_WRECK)
WRECK = []
_wr = random.Random(3)
for k in range(4):
    d = D_F[k]; base = d['base'].copy(); cx = (FALLX[k] + FALLX[k + 1]) / 2
    bend = _wr.uniform(-0.004, 0.004); tw = _wr.uniform(-0.25, 0.25)
    xl = base[:, 0] - cx; th = tw * xl / 25.0; c, s_ = np.cos(th), np.sin(th)
    y = base[:, 1]; z = base[:, 2]
    arr = np.stack([xl * 0.92, y * c - z * s_, y * s_ + z * c + bend * xl * xl], 1)
    me = d['obj'].data.copy(); me.name = f'wreck{k}'; o = obj(f'wreck{k}', me)
    o.data.materials.clear(); o.data.materials.append(M_WRECK)
    for _ in range(3): o.data.materials.append(M_WRECK)
    _set_verts(o, arr)
    o.location = (cx + _wr.uniform(-6, 6), _wr.uniform(-12, 12), -54.2); o.rotation_euler = (_wr.uniform(-0.5, 0.5), _wr.uniform(-0.12, 0.12), _wr.uniform(-0.35, 0.35))
    WRECK.append(o)
# sea life on the wreck: tall white plumose anemones, orange and purple sea stars, kelp ribbons, a few rockfish
M_ANEM = mat('anemone', (0.95, 0.93, 0.88), 0.6, sheen=0.8, emit=(0.5, 0.55, 0.5), estr=0.15); M_ANEMS = mat('anemstalk', (0.85, 0.8, 0.72), 0.5); M_ANEMO = mat('anemorange', (0.95, 0.5, 0.2), 0.6, sheen=0.8); haze(M_ANEMO); haze(M_ANEM); haze(M_ANEMS)
M_STAR = [mat('star0', (0.85, 0.32, 0.08), 0.7), mat('star1', (0.45, 0.12, 0.35), 0.7)]
for m_ in M_STAR: haze(m_)
M_KELP = mat('kelp', (0.25, 0.22, 0.06), 0.6, trans=0.2); haze(M_KELP)
M_FISH = mat('fish', (0.35, 0.3, 0.2), 0.5); haze(M_FISH)
bpy.context.view_layer.update()
LIFE = []
def _tops(o, n, rng):
    """n random points on the upward faces of a wreck piece (world)"""
    me = o.data; Mw = o.matrix_world; ups = [p_ for p_ in me.polygons if (Mw.to_3x3() @ p_.normal).z > 0.75 and p_.area > 0.05]
    pts = []
    for _ in range(n):
        p_ = rng.choice(ups); pts.append(Mw @ p_.center)
    return pts
_lr = random.Random(11)
_an_proto = lathe('anem_proto', [(0.0, 0.0), (0.1, 0.0), (0.075, 0.25), (0.085, 0.45), (0.12, 0.52), (0.0, 0.54)], 14, M_ANEM)
_cr = random.Random(5)                                                   # the plumose crown: a fluffy cluster of lobes on top
_cb = bmesh.new(); _cb.from_mesh(_an_proto.data)
for j in range(9):
    a_c = 2 * math.pi * j / 9; r_c = 0.11 if j % 3 else 0.05; m_ = Matrix.Translation((r_c * math.cos(a_c), r_c * math.sin(a_c), 0.58 + 0.06 * (j % 2))) @ Matrix.Diagonal((1, 1, 0.85, 1))
    bmesh.ops.create_icosphere(_cb, subdivisions=1, radius=0.09 + 0.02 * _cr.random(), matrix=m_)
_cb.to_mesh(_an_proto.data); _cb.free()
for p_ in _an_proto.data.polygons: p_.use_smooth = True
for o in WRECK:
    for p in _tops(o, 130, _lr):
        a_ = bpy.data.objects.new('anem', _an_proto.data); S.collection.objects.link(a_); a_.location = p; sc = _lr.uniform(0.9, 2.2); a_.scale = (sc, sc, sc * _lr.uniform(1.0, 1.8))
        a_.rotation_euler = (_lr.uniform(-0.2, 0.2), _lr.uniform(-0.2, 0.2), 0); LIFE.append(a_)
        if _lr.random() < 0.3: a_.material_slots[0].link = 'OBJECT'; a_.material_slots[0].material = M_ANEMO      # some of them orange
    for p in _tops(o, 16, _lr):
        st_ = empty('star', loc=p + Vector((0, 0, 0.03))); st_.rotation_euler = (0, 0, _lr.uniform(0, 6.28)); m_ = _lr.choice(M_STAR); sc = _lr.uniform(0.12, 0.22)
        for j in range(5):
            aa_ = 2 * math.pi * j / 5; prim('uv_sphere', 'arm', m_, st_, loc=(math.cos(aa_) * sc * 0.55, math.sin(aa_) * sc * 0.55, 0), rot=(0, 0, aa_), segments=8, ring_count=5, radius=1.0, scale=(sc * 0.6, sc * 0.13, sc * 0.08))
        LIFE.append(st_)
_an_proto.hide_render = True
KELP = []
for o in WRECK:
    for p in _tops(o, 10, _lr):
        ln = _lr.uniform(4.0, 9.0); KELP.append((tube('kelp', [p + Vector((0, 0, ln * i / 11)) for i in range(12)], lambda u: 0.09 * (1 - 0.5 * u), M_KELP, seg=5), p, ln, _lr.uniform(0, 6)))
def kelp_frame(t):
    for (o, p, ln, ph) in KELP:
        pts = [p + Vector((0.6 * (i / 11) ** 1.5 * math.sin(t * 0.8 + ph + i * 0.3), 0.4 * (i / 11) ** 1.5 * math.cos(t * 0.6 + ph), ln * i / 11)) for i in range(12)]
        _retube(o, pts, lambda u: 0.09 * (1 - 0.5 * u), 5)
def _retube(o, pts, r, seg):
    pts = [Vector(p) for p in pts]; n = len(pts); T0 = (pts[1] - pts[0]).normalized()
    up = Vector((0, 0, 1)) if abs(T0.z) < 0.9 else Vector((1, 0, 0)); Nn = T0.cross(up).normalized(); vs = []
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
        rr = r(i / (n - 1)) if callable(r) else r
        for k in range(seg): vs.append(pts[i] + (Nn * math.cos(2 * math.pi * k / seg) + Bn * math.sin(2 * math.pi * k / seg)) * rr)
    vs += [pts[0], pts[-1]]
    o.data.vertices.foreach_set('co', np.array(vs, dtype=np.float32).ravel()[:len(o.data.vertices) * 3]); o.data.update()
FISH = []
for i in range(30):
    f_ = prim('uv_sphere', f'fish{i}', M_FISH, loc=(0, 0, -50), segments=14, ring_count=8, radius=1.0, scale=(0.28, 0.07, 0.11))
    prim('cone', f'fishtail{i}', M_FISH, f_, loc=(-0.3, 0, 0), rot=(0, R(90), 0), radius1=0.09, radius2=0.0, depth=0.14, vertices=8, scale=(1, 0.3, 1))
    FISH.append((f_, _lr.uniform(0, 6.28), _lr.uniform(4, 14), _lr.uniform(-52, -45), _lr.uniform(0.15, 0.3)))
def fish_frame(t):
    for (f_, ph, rad, z, w) in FISH:
        a = ph + t * w; cx_ = WRECK[1].location.x + 12; f_.location = (cx_ + rad * math.cos(a), WRECK[1].location.y - 4 + rad * math.sin(a) * 0.6, z + 0.6 * math.sin(t * 0.5 + ph)); f_.rotation_euler = (0, 0, a + math.pi / 2)
UNDER = WRECK + LIFE + [o for (o, *_r) in KELP] + [o for (o, *_r) in FISH] + [c for (o, *_r) in FISH for c in o.children] + [c for l in LIFE for c in l.children] + [BED]
def under_show(on):
    for o in UNDER: o.hide_render = not on
