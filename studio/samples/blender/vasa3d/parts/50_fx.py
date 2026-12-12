# ================================================================ the moving pieces round the ship: salute smoke and muzzle flashes, the gust (streaks and a dark
# patch on the water), the sea pouring in at the open ports, foam, bubbles, the king's letter, the mud of 333 years, the 1950s divers, the
# lifting cables and pontoons, and the museum hall she stands in today.
DOCK = V3(0.0, 11.6, 0.0)
# ---------------------------------------------------------------- salute: a flash at the muzzle, then a puff of grey smoke that grows and drifts
M_SMOKE = bpy.data.materials.new('smoke'); M_SMOKE.use_nodes = True; _sn = M_SMOKE.node_tree; _sn.nodes.remove(_sn.nodes['Principled BSDF'])
_pv = _sn.nodes.new('ShaderNodeVolumePrincipled'); _pv.inputs['Color'].default_value = (0.72, 0.7, 0.66, 1)
_stc = _sn.nodes.new('ShaderNodeTexCoord'); _snz = _sn.nodes.new('ShaderNodeTexNoise'); _snz.inputs['Scale'].default_value = 2.2; _snz.inputs['Detail'].default_value = 4
_sn.links.new(_stc.outputs['Object'], _snz.inputs['Vector'])
_grad = _sn.nodes.new('ShaderNodeTexGradient'); _grad.gradient_type = 'SPHERICAL'; _sn.links.new(_stc.outputs['Object'], _grad.inputs['Vector'])
_den = math_(_sn, 'MULTIPLY', math_(_sn, 'MULTIPLY', ramp_v(_sn, _snz.outputs['Fac'], 0.42, 0.62), ramp_v(_sn, _grad.outputs['Fac'], 0.0, 0.45)), objattr(_sn, 'dens'))
_sn.links.new(_den, _pv.inputs['Density']); _sn.links.new(_pv.outputs[0], _sn.nodes['Material Output'].inputs['Volume'])
PUFFS = []
for i in range(9):
    o = prim('ico_sphere', f'puff{i}', M_SMOKE, subdivisions=2, radius=1.0); o['dens'] = 0.0; o.hide_render = True; PUFFS.append(o)
M_FLASH = emis('flash', (1.0, 0.62, 0.22), 40.0)
FLASHES = [prim('cone', f'flash{i}', M_FLASH, vertices=10, radius1=0.45, radius2=0.0, depth=1.6) for i in range(3)]
for o in FLASHES: o.hide_render = True
SALUTE = [(0.0, 3, 1), (1.9, 7, 1), (3.6, 10, 1)]                  # (time, port number along the row, upper row) the guns that fire in the hook
# ---------------------------------------------------------------- the gust: a darker, rougher patch running over the water, and wind streaks
M_GUST = bpy.data.materials.new('gust'); M_GUST.use_nodes = True; _gn = M_GUST.node_tree; _gb = _gn.nodes['Principled BSDF']
_gb.inputs['Base Color'].default_value = (0.003, 0.007, 0.009, 1); _gb.inputs['Roughness'].default_value = 0.22; _gb.inputs['Specular IOR Level'].default_value = 0.15
_gtc = _gn.nodes.new('ShaderNodeTexCoord'); _ggr = _gn.nodes.new('ShaderNodeTexGradient'); _ggr.gradient_type = 'SPHERICAL'; _gn.links.new(_gtc.outputs['Object'], _ggr.inputs['Vector'])
_gnz = _gn.nodes.new('ShaderNodeTexNoise'); _gnz.inputs['Scale'].default_value = 0.08; _gn.links.new(_gtc.outputs['Object'], _gnz.inputs['Vector'])
_ga = math_(_gn, 'MULTIPLY', math_(_gn, 'MULTIPLY', ramp_v(_gn, _ggr.outputs['Fac'], 0.0, 0.55), ramp_v(_gn, _gnz.outputs['Fac'], 0.35, 0.6)), math_(_gn, 'MULTIPLY', objattr(_gn, 'k'), 0.75))
_gn.links.new(_ga, _gb.inputs['Alpha'])
_gw = _gn.nodes.new('ShaderNodeTexWave'); _gw.inputs['Scale'].default_value = 1.6; _gw.inputs['Distortion'].default_value = 6; _gn.links.new(_gtc.outputs['Object'], _gw.inputs['Vector'])
_gbp = _gn.nodes.new('ShaderNodeBump'); _gbp.inputs['Strength'].default_value = 0.5; _gn.links.new(_gw.outputs['Fac'], _gbp.inputs['Height']); _gn.links.new(_gbp.outputs['Normal'], _gb.inputs['Normal'])
GUST = mesh('gust', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], M_GUST, smooth_=False); GUST.scale = (90, 60, 1); GUST['k'] = 0.0; GUST.hide_render = True
M_STREAK = emis('streak', (0.9, 0.95, 1.0), 0.6)
_snt = M_STREAK.node_tree; _se = next(n for n in _snt.nodes if n.type == 'EMISSION'); _str = _snt.nodes.new('ShaderNodeBsdfTransparent'); _smx = _snt.nodes.new('ShaderNodeMixShader')
_snt.links.new(math_(_snt, 'SUBTRACT', 1.0, math_(_snt, 'MULTIPLY', objattr(_snt, 'k'), 0.55)), _smx.inputs['Fac'])
_snt.links.new(_se.outputs[0], _smx.inputs[2]); _snt.links.new(_str.outputs[0], _smx.inputs[1]); _snt.links.new(_smx.outputs[0], _snt.nodes['Material Output'].inputs['Surface'])
STREAKS = []
_rs = random.Random(21)
for i in range(26):
    o = tube(f'streak{i}', [(0, 0, 0), (9.0, 0, 0)], lambda s: 0.035 * math.sin(math.pi * s), M_STREAK, seg=5); o['k'] = 0.0; o.hide_render = True
    STREAKS.append((o, _rs.uniform(-30, 30), _rs.uniform(-14, 14), _rs.uniform(1.5, 22), _rs.uniform(0, 1)))
# ---------------------------------------------------------------- the sea coming in: a fat glassy tongue from each low port on the port side, and foam
M_POUR = mat('pour', (0.85, 0.93, 0.92), 0.15, trans=0.35, ior=1.33)
_pn = M_POUR.node_tree; _pb = _pn.nodes['Principled BSDF']; _pnz = _pn.nodes.new('ShaderNodeTexNoise'); _pnz.inputs['Scale'].default_value = 6; _pnz.noise_dimensions = '4D'
_ptc = _pn.nodes.new('ShaderNodeTexCoord'); _pn.links.new(_ptc.outputs['Object'], _pnz.inputs['Vector']); POUR_W = _pnz.inputs['W']
_pfoam = ramp_v(_pn, _pnz.outputs['Fac'], 0.38, 0.55); _pmx = _pn.nodes.new('ShaderNodeMix'); _pmx.data_type = 'RGBA'; _pn.links.new(_pfoam, _pmx.inputs['Factor'])
_pmx.inputs['A'].default_value = (0.75, 0.88, 0.86, 1); _pmx.inputs['B'].default_value = (0.95, 0.97, 0.98, 1); _pn.links.new(_pmx.outputs['Result'], _pb.inputs['Base Color'])
_pn.links.new(math_(_pn, 'MULTIPLY', math_(_pn, 'SUBTRACT', 1.0, _pfoam), 0.75), _pb.inputs['Transmission Weight'])
_pbp = _pn.nodes.new('ShaderNodeBump'); _pbp.inputs['Strength'].default_value = 0.6; _pn.links.new(_pnz.outputs['Fac'], _pbp.inputs['Height']); _pn.links.new(_pbp.outputs['Normal'], _pb.inputs['Normal'])
LOW_PORTS = sorted([p for p in PORTS if p['row'] == 0 and p['side'] == 1], key=lambda p: p['x'])
POURS = []
for k_, p in enumerate(LOW_PORTS):
    o = tube(f'pour{k_}', [(0, 0.9, 0.12), (0, 0.25, 0.1), (0, -0.4, -0.05), (0, -1.1, -0.35), (0, -1.8, -0.8)], lambda s: 0.34 + 0.08 * math.sin(s * 9), M_POUR, SHIP, seg=12)
    o.matrix_basis = p['M']; o['k'] = 0.0; o.hide_render = True; POURS.append(o)
M_FOAM = mat('foam', (0.92, 0.95, 0.95), 0.6)
FOAM = []
for k_ in range(30):
    o = prim('ico_sphere', f'foam{k_}', M_FOAM, subdivisions=1, radius=1.0); o.hide_render = True; FOAM.append(o)
M_BUB = mat('bubble', (0.85, 0.95, 1.0), 0.02, trans=1.0, ior=1.1)
BUBBLES = []
_rb = random.Random(5)
for k_ in range(70):
    o = prim('ico_sphere', f'bub{k_}', M_BUB, subdivisions=1, radius=1.0); o.hide_render = True
    BUBBLES.append((o, _rb.uniform(-22, 24), _rb.uniform(-6, 6), _rb.uniform(-2, 9), _rb.uniform(0.04, 0.22), _rb.uniform(0, 1)))
# ---------------------------------------------------------------- the king's letter, drifting down through the water
M_LETTER = bpy.data.materials.new('letter'); M_LETTER.use_nodes = True; _ln = M_LETTER.node_tree; _lb = _ln.nodes['Principled BSDF']
_lim = _ln.nodes.new('ShaderNodeTexImage'); _lim.image = bpy.data.images.load(asset('letter.png')); _ltc = _ln.nodes.new('ShaderNodeTexCoord')
_ln.links.new(_ltc.outputs['UV'], _lim.inputs['Vector']); _ln.links.new(_lim.outputs['Color'], _lb.inputs['Base Color']); _lb.inputs['Roughness'].default_value = 0.85
_ln.links.new(_lim.outputs['Color'], _lb.inputs['Emission Color']); _lb.inputs['Emission Strength'].default_value = 0.25
LETTER = mesh('letter', [(-0.3, 0, -0.4), (0.3, 0, -0.4), (0.3, 0, 0.4), (-0.3, 0, 0.4)], [(0, 1, 2, 3)], M_LETTER, smooth_=False)
_luv = LETTER.data.uv_layers.new()
for li, uv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): _luv.data[li].uv = uv
_sd = LETTER.modifiers.new('t', 'SOLIDIFY'); _sd.thickness = 0.004
_lbend = LETTER.modifiers.new('bend', 'SIMPLE_DEFORM'); _lbend.deform_method = 'BEND'; _lbend.deform_axis = 'Z'; _lbend.angle = R(25)
LETTER.hide_render = True
# ---------------------------------------------------------------- 333 years: the mud banks up round the hull
SILT = mesh('silt', [(-40, -22, 0), (40, -22, 0), (40, 22, 0), (-40, 22, 0)], [(0, 1, 2, 3)], M_MUD, smooth_=False)
_ss = SILT.modifiers.new('sub', 'SUBSURF'); _ss.subdivision_type = 'SIMPLE'; _ss.levels = _ss.render_levels = 6
_st = bpy.data.textures.new('silt', 'CLOUDS'); _st.noise_scale = 4.0
_sdm = SILT.modifiers.new('lumps', 'DISPLACE'); _sdm.texture = _st; _sdm.strength = 1.3; _sdm.texture_coords = 'GLOBAL'
SILT.hide_render = True
M_CLOUD = bpy.data.materials.new('mudcloud'); M_CLOUD.use_nodes = True; _mc = M_CLOUD.node_tree; _mc.nodes.remove(_mc.nodes['Principled BSDF'])
_mcv = _mc.nodes.new('ShaderNodeVolumePrincipled'); _mcv.inputs['Color'].default_value = (0.32, 0.27, 0.18, 1)
_mctc = _mc.nodes.new('ShaderNodeTexCoord'); _mcg = _mc.nodes.new('ShaderNodeTexGradient'); _mcg.gradient_type = 'SPHERICAL'; _mc.links.new(_mctc.outputs['Object'], _mcg.inputs['Vector'])
_mc.links.new(math_(_mc, 'MULTIPLY', ramp_v(_mc, _mcg.outputs['Fac'], 0.0, 0.6), objattr(_mc, 'dens')), _mcv.inputs['Density']); _mc.links.new(_mcv.outputs[0], _mc.nodes['Material Output'].inputs['Volume'])
CLOUDS = []
for k_ in range(6):
    o = prim('ico_sphere', f'mudcloud{k_}', M_CLOUD, subdivisions=2, radius=1.0); o['dens'] = 0.0; o.hide_render = True; CLOUDS.append(o)
# ---------------------------------------------------------------- 1956-61: two hard-hat divers with air hoses and lamps; six cables slung under her; the pontoons
DIVERS = []
M_HOSE = mat('hose', (0.08, 0.07, 0.06), 0.6)
for k_ in range(2):
    body = person(f'diver{k_}', ('dive', 0), (0.12, 0.11, 0.1)); hm = helmet(f'helm{k_}')
    lamp = bpy.data.objects.new(f'divelamp{k_}', bpy.data.lights.new(f'divelamp{k_}', 'SPOT')); S.collection.objects.link(lamp)
    lamp.data.energy = 900; lamp.data.spot_size = R(50); lamp.data.color = (1.0, 0.92, 0.75); lamp.data.shadow_soft_size = 0.1
    hose = tube(f'hose{k_}', [(0, 0, 0), (0, 0, 10), (0, 0, 20), (0, 0, 32)], 0.04, M_HOSE, seg=6)
    DIVERS.append(dict(body=body, helm=hm, lamp=lamp, hose=hose))
    for o in [body, hm, lamp, hose] + list(hm.children): o.hide_render = True
M_STEEL = mat('cable', (0.62, 0.62, 0.6), 0.35, 0.9)
CABLES = []
for k_, cx in enumerate(np.linspace(-14, 14, 6)):
    o = tube(f'cable{k_}', [(cx, -BH - 9, 1.0), (cx, -BH - 2, -2.5), (cx, -3.5, -5.35), (cx, 3.5, -5.35), (cx, BH + 2, -2.5), (cx, BH + 9, 1.0)], 0.14, M_STEEL, SHIP, seg=8)
    o.hide_render = True; CABLES.append(o)
M_PONT = pbr('ph:rusty_metal_02', 0.2, 'pontoon', tint=(0.75, 0.72, 0.7))
PONTOONS = [box(f'pontoon{s_}', (46, 10, 5.0), (0, s_ * (BH + 12), 0.4), M_PONT, bv=0.3) for s_ in (-1, 1)]
for o in PONTOONS: o.hide_render = True
# ---------------------------------------------------------------- the people: 30 sailors for the test, the admiral, the crowd on the quay
SAILORS = []
_rr = random.Random(8)
_cols = [(0.82, 0.8, 0.72), (0.7, 0.66, 0.55), (0.5, 0.52, 0.55), (0.62, 0.5, 0.38), (0.32, 0.36, 0.45), (0.78, 0.74, 0.62)]
for i in range(30):
    o = person(f'sailor{i}', ('run', 0), _cols[i % len(_cols)]); o.hide_render = True
    SAILORS.append(dict(o=o, x=-6.0 + (i % 10) * 2.2 + _rr.uniform(-0.4, 0.4), lane=(i // 10) - 1, ph=_rr.uniform(0, 1), lag=_rr.uniform(0, 0.25), spd=_rr.uniform(0.95, 1.08)))
ADMIRAL = person('admiral', ('stand', 1), (0.06, 0.06, 0.08)); ADMIRAL.hide_render = True
ADM_HAT = hat('adm_hat'); ADM_HAT.hide_render = True
ADM_AT = V3(40.0, QUAY_Y + 2.0, QUAY_Z)
CROWD = []
_rc = random.Random(12)
for i in range(130):
    k = ('wave', _rc.randrange(4)) if _rc.random() < 0.35 else ('stand', _rc.randrange(3))
    o = person(f'crowd{i}', k, (_rc.uniform(0.15, 0.75), _rc.uniform(0.12, 0.6), _rc.uniform(0.1, 0.5))); o.hide_render = True
    x_ = _rc.uniform(-70, 120); y_ = QUAY_Y + _rc.uniform(1.0, 6.0)
    o.location = (x_, y_, QUAY_Z - MAN_LOW[k]); o.rotation_euler = (0, 0, R(_rc.uniform(-30, 30)))   # facing -Y: out to the water
    CROWD.append(dict(o=o, key=k, ph=_rc.uniform(0, 1)))
# ---------------------------------------------------------------- the Vasa Museum: a tall dark hall, galleries round her, low warm spotlights, visitors
MUS = V3(0.0, 6000.0, 0.0)
M_MWALL = noisy(mat('muswall', (0.05, 0.045, 0.04), 0.8), 1.0, 0.25, 0.1)
M_MFLOOR = pbr('ph:concrete_floor_02', 0.2, 'musfloor', tint=(0.35, 0.33, 0.3))
HALL = []
HALL.append(box('mus_floor', (110, 50, 0.5), (MUS.x, MUS.y, MUS.z - 0.25), M_MFLOOR))
for s_ in (-1, 1):
    HALL.append(box(f'mus_wall{s_}', (110, 0.5, 46), (MUS.x, MUS.y + s_ * 25, MUS.z + 23), M_MWALL))
    HALL.append(box(f'mus_end{s_}', (0.5, 50, 46), (MUS.x + s_ * 55, MUS.y, MUS.z + 23), M_MWALL))
    for lv, zz in enumerate((5.0, 10.0, 15.0)):
        HALL.append(box(f'gallery{s_}{lv}', (80, 3.2, 0.35), (MUS.x, MUS.y + s_ * 15.5, MUS.z + zz), M_MWALL))
        HALL.append(box(f'rail{s_}{lv}', (80, 0.08, 1.1), (MUS.x, MUS.y + s_ * 14.0, MUS.z + zz + 0.7), mat('glassrail', (0.7, 0.8, 0.85), 0.05, trans=1.0)))
HALL.append(box('mus_roof', (110, 50, 0.5), (MUS.x, MUS.y, MUS.z + 46), M_MWALL))
CRADLE = box('cradle', (40, 4, 1.4), (MUS.x, MUS.y, MUS.z + 0.7), M_MWALL); HALL.append(CRADLE)
MUS_LIGHTS = []
for k_, (lx, ly, lz) in enumerate(((-30, -14, 22), (0, -14, 24), (28, -14, 22), (-20, 14, 26), (20, 14, 26), (-40, 0, 30), (38, 0, 30))):
    L_ = bpy.data.objects.new(f'muslight{k_}', bpy.data.lights.new(f'muslight{k_}', 'SPOT')); S.collection.objects.link(L_)
    L_.data.energy = 140000; L_.data.spot_size = R(55); L_.data.spot_blend = 0.6; L_.data.color = (1.0, 0.82, 0.6); L_.data.shadow_soft_size = 1.2
    L_.location = MUS + V3(lx, ly, lz); L_.rotation_mode = 'QUATERNION'; L_.rotation_quaternion = (MUS + V3(lx * 0.6, 0, 9) - L_.location).to_track_quat('-Z', 'Y')
    MUS_LIGHTS.append(L_); HALL.append(L_)
for k_, (lx, ly, lz, tx, tz) in enumerate(((44, -12, 18, 33, 7), (44, 12, 18, 33, 7), (30, -14, 20, 26, 6))):      # the bow and the lion get their own lights
    L_ = bpy.data.objects.new(f'muslight_bow{k_}', bpy.data.lights.new(f'muslight_bow{k_}', 'SPOT')); S.collection.objects.link(L_)
    L_.data.energy = 60000; L_.data.spot_size = R(40); L_.data.spot_blend = 0.6; L_.data.color = (1.0, 0.82, 0.6); L_.data.shadow_soft_size = 0.8
    L_.location = MUS + V3(lx, ly, lz); L_.rotation_mode = 'QUATERNION'; L_.rotation_quaternion = (MUS + V3(tx, 0, tz) - L_.location).to_track_quat('-Z', 'Y')
    MUS_LIGHTS.append(L_); HALL.append(L_)
VISITORS = []
_rv = random.Random(31)
for i in range(46):
    lv = _rv.choice((0, 0, 0, 1, 2)); k = ('stand', _rv.randrange(3))
    o = person(f'visitor{i}', k, (_rv.uniform(0.1, 0.7), _rv.uniform(0.1, 0.6), _rv.uniform(0.1, 0.6)))
    if lv == 0: x_, y_, z_ = _rv.uniform(-45, 45), _rv.choice((-1, 1)) * _rv.uniform(10, 20), 0.0
    else: x_, y_, z_ = _rv.uniform(-35, 35), _rv.choice((-1, 1)) * _rv.uniform(14.6, 16.5), 5.0 * lv + 0.18
    o.location = MUS + V3(x_, y_, z_ - MAN_LOW[k]); o.rotation_euler = (0, 0, (0 if y_ > 0 else math.pi) + R(_rv.uniform(-40, 40)))
    VISITORS.append(o); HALL.append(o)
for o in HALL: o.hide_render = True
