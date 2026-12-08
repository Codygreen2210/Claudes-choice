
# ================================================================ the Dei Gratia's boat: a clinker-built rowing boat. You sit in the bow; the
# stem post, the gunwales, a thwart and a coil of rope are in the bottom of the frame.
M_HULL = pbr('ph:weathered_plank_siding', 1.6, 'hull', tint=(0.2, 0.17, 0.14), bump=1.2, boxp=True, rough_add=-0.15)
M_HULLIN = pbr('ph:rough_wood', 1.3, 'hullin', tint=(0.42, 0.33, 0.24), bump=0.8, boxp=True)

BOAT = empty('boat'); BL = 5.2; BB = 1.65; BD = 0.7
def _hull():
    vs = []; fs = []; NS = 28; NC = 14
    for i in range(NS + 1):
        s = i / NS; x = (s - 0.5) * BL                                          # stern -> bow
        bw = BB / 2 * (1 - abs(2 * s - 1) ** (2.4 if s > 0.5 else 3.5)) ** 0.55 + (0.0 if s > 0.5 else 0.08 * (1 - s))
        sheer = BD + 0.18 * (2 * s - 1) ** 2 + (0.06 if s > 0.5 else 0.0) * (2 * s - 1)
        keel = 0.04 + 0.12 * (2 * s - 1) ** 4
        for j in range(NC + 1):
            a_ = math.pi * j / NC                                               # round the bottom from port gunwale to starboard gunwale
            yy = -math.cos(a_) * bw; zz = keel + (sheer - keel) * (1 - math.sin(a_) ** 1.6)
            vs.append((x, yy, zz))
    for i in range(NS):
        for j in range(NC): fs.append((i * (NC + 1) + j, i * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j))
    o = mesh('hull', vs, fs, M_HULL, BOAT); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.03; sl.offset = 1.0
    o.data.materials.append(M_HULLIN); sl.material_offset = 1; return o, vs, NS, NC
HULL, _hv, _NS, _NC = _hull()
def hull_pt(s, side):
    i = int(round(s * _NS)); j = 0 if side < 0 else _NC; return Vector(_hv[i * (_NC + 1) + j])
for sd in (-1, 1):                                                              # gunwale rails
    tube(f'gunwale{sd}', [hull_pt(s, sd) + Vector((0, 0, 0.02)) for s in np.linspace(0.02, 1.0, 26)], 0.032, M_HULLIN, BOAT, seg=8)
tube('stem', [hull_pt(1.0, 1) * 0 + Vector((BL / 2 - 0.02, 0, 0.1)), Vector((BL / 2 + 0.03, 0, 0.6)), Vector((BL / 2 + 0.02, 0, 1.0))], 0.05, M_HULLIN, BOAT, seg=8)
box('thwart', (0.24, BB * 0.86, 0.04), (0.9, 0, 0.46), M_HULLIN, parent=BOAT)
box('thwart2', (0.24, BB * 0.95, 0.04), (-0.4, 0, 0.46), M_HULLIN, parent=BOAT)
box('bowdeck', (0.6, 0.5, 0.03), (BL / 2 - 0.45, 0, 0.78), M_HULLIN, parent=BOAT)
for k in range(11):                                                             # ribs
    s = 0.1 + 0.8 * k / 10; x = (s - 0.5) * BL
    tube(f'rib{k}', [Vector((x, -math.cos(a_) * (hull_pt(s, 1).y - 0.03), 0.07 + (hull_pt(s, 1).z - 0.1) * (1 - math.sin(a_) ** 1.6))) for a_ in np.linspace(0.15, math.pi - 0.15, 9)],
         0.018, M_HULLIN, BOAT, seg=6)
_cv = []                                                                        # a coil of rope on the bow deck
for k in range(160):
    a_ = k / 160 * 2 * math.pi * 4; r_ = 0.09 + 0.012 * (k / 40)
    _cv.append(Vector((BL / 2 - 0.5 + r_ * math.cos(a_), 0.05 + r_ * math.sin(a_), 0.81 + 0.012 * (k // 40))))
tube('coil', _cv, 0.012, M_ROPE, BOAT, seg=8)
tube('painter', [Vector((BL / 2 - 0.4, 0.15, 0.82)), Vector((BL / 2 - 0.2, 0.08, 0.9)), Vector((BL / 2 + 0.01, 0.0, 0.92))], 0.012, M_ROPE, BOAT, seg=8)
OARS = []
for sd in (-1, 1):                                                              # oar looms visible at the edges as the crew pulls
    oa = empty(f'oarpiv{sd}', BOAT, loc=(-0.6, sd * BB * 0.47, 0.78))
    tube(f'oar{sd}', [Vector((0.0, sd * -0.9, 0.12)), Vector((0.0, sd * 2.6, -0.5))], 0.03, M_HULLIN, oa, seg=8)
    b_ = box(f'blade{sd}', (0.03, 0.55, 0.16), (0.0, sd * 2.5, -0.47), M_HULLIN, parent=oa); OARS.append(oa)
BOAT_PARTS = [BOAT] + list(BOAT.children_recursive)
BOAT_EYE = Vector((1.25, 0.0, 1.55))                                           # boat space: where your eyes are (sitting on the bow thwart)
def boat_set(p, heading, t, amp=1.0):
    """the boat at p (x, y; it floats), pointing along heading; it pitches and rolls with the swell; the oars pull"""
    BOAT.location = Vector((p.x, p.y, -0.32 + 0.16 * amp * math.sin(t * 1.1) + 0.06 * math.sin(t * 2.3 + 1)))
    BOAT.rotation_euler = (R(4.0) * amp * math.sin(t * 0.9 + 0.5), R(3.0) * amp * math.sin(t * 1.1 + 2.0), heading)
    ph = (t * 0.55) % 1.0
    for sd, oa in zip((-1, 1), OARS):
        sw = math.sin(ph * 2 * math.pi); oa.rotation_euler = (sd * R(8 + 6 * math.cos(ph * 2 * math.pi)), 0, sd * R(-25) * sw)
for o in BOAT_PARTS: o.hide_render = True

# ================================================================ the Dei Gratia's bow (shot 0): you stand on her foredeck; her bulwarks close in to the stem, the bowsprit
# runs out ahead, a stay rises out of frame. She heaves and pitches more than the drifting ship (she is sailing).
OURS = empty('ours')
def ours(o): o.parent = OURS; return o
_ohb = lambda x: 3.4 * max(0.0, 1 - (x / 6.0) ** 2) ** 0.55               # her half-breadth near the bow (x from -6 to 6 = the stem)
for sd in (-1, 1):
    pts = [Vector((x, sd * _ohb(x), 2.25 + 0.04 * x)) for x in np.linspace(-6.0, 5.9, 30)]
    ours(tube(f'orail{sd}', pts, 0.08, M_WOODP, seg=6))
    bm_ = bmesh.new(); prev = None
    for p in pts:
        a_ = [bm_.verts.new(p + Vector((0, 0, -1.1))), bm_.verts.new(p + Vector((0, -sd * 0.12, -1.1))), bm_.verts.new(p + Vector((0, -sd * 0.12, 0.0))), bm_.verts.new(p)]
        if prev:
            for k in range(4): bm_.faces.new((prev[k], prev[(k + 1) % 4], a_[(k + 1) % 4], a_[k]))
        prev = a_
    _me = bpy.data.meshes.new(f'obul{sd}'); bm_.to_mesh(_me); bm_.free(); ours(obj(f'obul{sd}', _me, M_INNER))
_ov = []; _of = []
for i, x in enumerate(np.linspace(-6.0, 5.8, 24)):
    w = _ohb(x) - 0.1; _ov += [(x, -w, 1.15 + 0.03 * x), (x, w, 1.15 + 0.03 * x)]
for i in range(23): _of.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
ours(mesh('odeck', _ov, _of, M_DECK, smooth_=False))
ours(spar('obowsprit', Vector((5.2, 0, 2.3)), Vector((14.0, 0, 4.4)), 0.22, 0.15)) if False else None
ours(tube('obsp', [Vector((5.4, 0, 2.15)), Vector((14.0, 0, 3.3))], lambda s: lerp(0.22, 0.15, s), M_SPAR, seg=14))
ours(tube('ostay', [Vector((13.5, 0, 3.25)), Vector((-2.0, 0, 30.0))], 0.03, M_TAR, seg=6))
ours(tube('ostay2', [Vector((9.0, 0, 3.2)), Vector((-2.5, 0, 26.0))], 0.026, M_TAR, seg=6))
ours(box('owindlass', (0.5, 2.4, 0.5), (3.3, 0, 1.45), M_WOODP, bv=0.04))
_cv2 = []
for k in range(150):
    a_ = k / 150 * 2 * math.pi * 4; r_ = 0.2 + 0.014 * (k // 38); _cv2.append(Vector((1.8 + r_ * math.cos(a_), -0.9 + r_ * math.sin(a_), 1.2 + 0.016 * (k // 38))))
ours(tube('ocoil', _cv2, 0.017, M_ROPE, seg=6))
OURS_PARTS = [OURS] + list(OURS.children_recursive)
OURS_EYE = Vector((-1.6, -0.55, 2.85))
def ours_set(p, heading, t):
    OURS.location = Vector((p.x, p.y, 0.35 * math.sin(t * 0.95) + 0.12 * math.sin(t * 2.1 + 0.6)))
    OURS.rotation_euler = (R(4.5) * math.sin(t * 0.7 + 1.2), R(3.0) * math.sin(t * 0.95 + 0.3), heading)
for o in OURS_PARTS: o.hide_render = True

# ---- the telescope: a soft black ring in front of the lens (a disc of view, a vignette, a little lens fringe)
M_SCOPE = bpy.data.materials.new('scope'); M_SCOPE.use_nodes = True; _cnt = M_SCOPE.node_tree; _cnt.nodes.remove(_cnt.nodes['Principled BSDF'])
_cr = math_(_cnt, 'LENGTH', 0) if False else None
_cv_ = _cnt.nodes.new('ShaderNodeVectorMath'); _cv_.operation = 'LENGTH'; _cnt.links.new(coord(_cnt, 'Object'), _cv_.inputs[0])
_calpha = ramp_v(_cnt, _cv_.outputs['Value'], 0.86, 1.0)
_cem = _cnt.nodes.new('ShaderNodeEmission'); _cem.inputs['Color'].default_value = (0, 0, 0, 1); _cem.inputs['Strength'].default_value = 0.0
_ctr = _cnt.nodes.new('ShaderNodeBsdfTransparent'); _cmx = _cnt.nodes.new('ShaderNodeMixShader')
_cnt.links.new(_calpha, _cmx.inputs['Fac']); _cnt.links.new(_ctr.outputs[0], _cmx.inputs[1]); _cnt.links.new(_cem.outputs[0], _cmx.inputs[2])
_cnt.links.new(_cmx.outputs[0], _cnt.nodes['Material Output'].inputs['Surface'])
SCOPE = prim('plane', 'scope', M_SCOPE, size=40.0); SCOPE.parent = CAM; SCOPE.hide_render = True
SCOPE.visible_shadow = False; SCOPE.visible_diffuse = False; SCOPE.visible_glossy = False; SCOPE.visible_transmission = False
def scope_set(on, lens, k=1.0):
    """k 0..1: the ring closes in from outside the frame to a full telescope circle"""
    SCOPE.hide_render = not on
    if not on: return
    d = 0.06; half_h = d * 18.0 / lens; half_w = half_h * 0.5625
    r_ = lerp(half_h * 1.25, half_w * 0.97, k)
    SCOPE.location = (0, 0, -d); SCOPE.scale = (r_, r_, 1.0)

# ================================================================ the reconstruction (night, a gale): the yawl alongside, ten small figures, the line to the ship;
# then the yawl alone, the line slack and parted
M_OIL = mat('oilskin', (0.035, 0.035, 0.03), 0.28, coat=0.6); haze(M_OIL)
M_DARKC = mat('darkcloth', (0.03, 0.03, 0.035), 0.85, sheen=0.3); haze(M_DARKC)
M_DRESSD = mat('darkdress', (0.06, 0.04, 0.035), 0.8, sheen=0.3); haze(M_DRESSD)
M_FACE = mat('face', (0.42, 0.29, 0.23), 0.6); haze(M_FACE)
def figure(nm_, coat_m, s=1.0, hat='cap'):
    r = empty(nm_)
    lathe(nm_ + 'body', [(0.0, 0.0), (0.2 * s, 0.02), (0.22 * s, 0.35 * s), (0.2 * s, 0.6 * s), (0.22 * s, 0.75 * s), (0.12 * s, 0.82 * s), (0.0, 0.84 * s)], 14, coat_m, r)
    prim('uv_sphere', nm_ + 'head', M_FACE, r, loc=(0.02 * s, 0.0, 0.95 * s), segments=14, ring_count=8, radius=0.1 * s)
    if hat == 'cap': lathe(nm_ + 'hat', [(0.0, 1.06 * s), (0.12 * s, 1.03 * s), (0.2 * s, 0.98 * s), (0.0, 0.98 * s)], 14, M_OIL, r)
    elif hat == 'bonnet': lathe(nm_ + 'hat', [(0.0, 1.07 * s), (0.11 * s, 1.04 * s), (0.13 * s, 0.92 * s), (0.0, 0.92 * s)], 14, M_DRESSD, r)
    arms = []
    for sd in (-1, 1):
        a_ = empty(nm_ + f'sh{sd}', r, loc=(0.0, sd * 0.22 * s, 0.72 * s))
        tube(nm_ + f'arm{sd}', [(0, 0, 0), (0.15 * s, 0.0, -0.22 * s), (0.35 * s, 0.0, -0.25 * s)], 0.06 * s, coat_m, a_, seg=6); arms.append(a_)
    return r, arms
CREW = []
for k in range(10):                                                    # seven crew, the captain, his wife, their daughter
    if k == 8: CREW.append(figure(f'fig{k}', M_DRESSD, 0.95, 'bonnet'))
    elif k == 9: CREW.append(figure(f'fig{k}', M_DRESSD, 0.55, 'bonnet'))
    else: CREW.append(figure(f'fig{k}', M_OIL if k % 3 else M_DARKC, 1.0, 'cap'))
CREW_PARTS = [o for f_, _ in CREW for o in [f_] + list(f_.children_recursive)]
SEATS = [(1.6, -0.45), (1.6, 0.45), (0.9, -0.5), (0.9, 0.5), (0.1, -0.5), (0.1, 0.5), (-0.6, -0.45), (-0.6, 0.45), (-1.5, -0.25), (-1.5, 0.15)]   # boat space (x along the boat)
def crew_frame(t, on, row=1.0):
    for o in CREW_PARTS: o.hide_render = not on
    if not on: return
    for k, ((f_, arms), (x, y)) in enumerate(zip(CREW, SEATS)):
        f_.location = BOAT.matrix_world @ Vector((x * 0.95, y, 0.42)); f_.rotation_euler = (BOAT.rotation_euler.x, BOAT.rotation_euler.y, BOAT.rotation_euler.z + math.pi + R(8 * math.sin(t * 0.8 + k)))
        ph = (t * 0.55 + k * 0.03) % 1.0
        for j, a_ in enumerate(arms):
            a_.rotation_euler = (0, R(-10 - 35 * row * math.sin(ph * 2 * math.pi)), 0) if k < 8 else (0, R(-30), R(20 if j else -20))
TOW = tube('towline', [Vector((0, 0, -0.01 * i)) for i in range(30)], 0.025, M_ROPE, seg=6); TOW.hide_render = True
def tow_frame(a_, b_, slack, t, on=True, n=30):
    TOW.hide_render = not on
    if not on: return
    pts = []
    for i in range(n):
        s = i / (n - 1); p = Vector(a_).lerp(Vector(b_), s); p.z -= slack * 4 * s * (1 - s)
        p.z = max(p.z, -0.05 + 0.1 * math.sin(p.x * 0.6 + t)) if slack > 0.5 and 0.1 < s < 0.9 else p.z
        pts.append(p)
    _retube(TOW, pts, 0.025, 6)
# fumes: pale vapour sheets curling up out of the open fore hatch (the alcohol-fumes theory) - transparent, drifting
M_FUME = bpy.data.materials.new('fume'); M_FUME.use_nodes = True; _mnt = M_FUME.node_tree; _mnt.nodes.remove(_mnt.nodes['Principled BSDF'])
_mtr = _mnt.nodes.new('ShaderNodeBsdfTransparent'); _mem = _mnt.nodes.new('ShaderNodeEmission'); _mem.inputs['Color'].default_value = (0.55, 0.62, 0.6, 1); _mem.inputs['Strength'].default_value = 0.9
_mn = tnoise(_mnt, coord(_mnt, 'UV'), 3.0, 6.0, 1.5); _muv = sepz(_mnt, coord(_mnt, 'UV'))
_mal = math_(_mnt, 'MULTIPLY', math_(_mnt, 'MULTIPLY', ramp_v(_mnt, _mn, 0.45, 0.75), math_(_mnt, 'SINE', math_(_mnt, 'MULTIPLY', _muv.outputs['X'], math.pi))), math_(_mnt, 'SUBTRACT', 1.0, _muv.outputs['Y']))
_mal = math_(_mnt, 'MULTIPLY', _mal, objattr(_mnt, 'fa'))
_mmx = _mnt.nodes.new('ShaderNodeMixShader'); _mnt.links.new(_mal, _mmx.inputs['Fac']); _mnt.links.new(_mtr.outputs[0], _mmx.inputs[1]); _mnt.links.new(_mem.outputs[0], _mmx.inputs[2])
_mnt.links.new(_mmx.outputs[0], _mnt.nodes['Material Output'].inputs['Surface'])
FUMES = [_grid(f'fume{k}', 6, 10, M_FUME) for k in range(4)]
for o in FUMES: o.parent = SHIP; o['fa'] = 0.0
def fume_frame(t, amt):
    for k, o in enumerate(FUMES):
        o['fa'] = amt; o.hide_render = amt <= 0.01
        nu, nv = 6, 10; Pm = np.zeros(((nu + 1) * (nv + 1), 3))
        for i in range(nu + 1):
            for j in range(nv + 1):
                u_ = i / nu; v_ = j / nv; h = v_ * 5.0
                Pm[i * (nv + 1) + j] = (FORE_H[0] - 0.6 + 1.2 * u_ + 0.8 * v_ * math.sin(t * 0.7 + k + u_ * 2) - 1.5 * v_, (k - 1.5) * 0.35 + 0.4 * v_ * math.sin(t * 0.5 + k * 1.3), deck_z(FORE_H[0]) + 0.3 + h)
        _set_grid(o, Pm)
