# ================================================================ the set: a huge flat salt pan with far blue hills. Seven lanes side by side, each where one thing
# comes at you: a road, a ball field, a railway, two lanes up in the air, a long open lane, and a patch of sky. Day turns to night across the video.
CAM.data.clip_start = 0.004; CAM.data.dof.use_dof = False
# ---- lanes: (x of the lens, height of the lens, which way it looks)
LANE = {'car': (0.0, 1.0), 'ball': (10.0, 1.25), 'train': (19.0, 0.18 + 0.95 + 0.55), 'liner': (52.0, 12.0), 'jet': (96.0, 12.0), 'bullet': (112.0, 1.6),
        'meteor': (121.0, 1.6)}
MET_DIR = Vector((0, math.cos(R(32)), math.sin(R(32))))    # the lens looks up this line
MET_COME = (Quaternion((0, 0, 1), R(15)) @ Quaternion((1, 0, 0), R(6)) @ MET_DIR).normalized()   # the meteor comes in a little off it, up-left, so its trail shows
BALL_REL = Vector((LANE['ball'][0], 18.44, 1.85))           # where the pitch leaves the hand (no pitcher - just the ball)
# ---- sky: day to night; a star field fades in once the sun is down
sky = W_.node_tree.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
for k_, v_ in (('sun_elevation', R(50)), ('sun_rotation', R(250)), ('altitude', 50.0), ('air_density', 1.0), ('aerosol_density', 1.2)):
    try: setattr(sky, k_, v_)
    except Exception: pass
wnt = W_.node_tree
_tc = wnt.nodes.new('ShaderNodeTexCoord'); _vo = wnt.nodes.new('ShaderNodeTexVoronoi'); _vo.inputs['Scale'].default_value = 420.0
wnt.links.new(_tc.outputs['Generated'], _vo.inputs['Vector'])
_st = math_(wnt, 'POWER', math_(wnt, 'MAXIMUM', math_(wnt, 'SUBTRACT', 1.0, math_(wnt, 'MULTIPLY', _vo.outputs['Distance'], 14.0)), 0.0), 30.0)
_st = math_(wnt, 'MULTIPLY', _st, math_(wnt, 'GREATER_THAN', sepz(wnt, _tc.outputs['Generated']).outputs['Z'], 0.02))
NIGHT = wnt.nodes.new('ShaderNodeValue'); NIGHT.outputs[0].default_value = 0.0
SKYSTR = wnt.nodes.new('ShaderNodeValue'); SKYSTR.outputs[0].default_value = 0.35
_skyc = wnt.nodes.new('ShaderNodeVectorMath'); _skyc.operation = 'SCALE'; wnt.links.new(sky.outputs['Color'], _skyc.inputs[0]); wnt.links.new(SKYSTR.outputs[0], _skyc.inputs['Scale'])
_nightc = mixc(wnt, math_(wnt, 'MINIMUM', math_(wnt, 'MULTIPLY', _st, 6.0), 1.0), (0.004, 0.007, 0.02), (1.0, 0.97, 0.9))
_nightc2 = wnt.nodes.new('ShaderNodeVectorMath'); _nightc2.operation = 'SCALE'; wnt.links.new(_nightc, _nightc2.inputs[0]); wnt.links.new(NIGHT.outputs[0], _nightc2.inputs['Scale'])
_add = wnt.nodes.new('ShaderNodeVectorMath'); _add.operation = 'ADD'; wnt.links.new(_skyc.outputs[0], _add.inputs[0]); wnt.links.new(_nightc2.outputs[0], _add.inputs[1])
wnt.links.new(_add.outputs[0], WBG.inputs['Color']); WBG.inputs['Strength'].default_value = 1.0
SUN = light_at('sun', 'SUN', (0, 0, 50), (0, 1, 0), 3.0, (1.0, 0.96, 0.9), 0.02); SUN.data.angle = R(1.0)
MOON = light_at('moon', 'SUN', (0, 0, 50), (0.3, 1.0, -0.4), 0.0, (0.55, 0.65, 1.0), 0.02); MOON.data.angle = R(1.5)
def sun_dir(el, rot):
    """the way the sun's light travels, for the sky node's elevation and rotation (rotation 0 = sun on +x... matched by test frames)"""
    return -Vector((math.cos(el) * math.cos(rot), math.cos(el) * math.sin(rot), math.sin(el)))

# ---- the salt pan: off-white, crazed with cracks, faint tyre and water stains; it goes to the horizon
M_SALT = bpy.data.materials.new('salt'); M_SALT.use_nodes = True
_nt = M_SALT.node_tree; _b = _nt.nodes['Principled BSDF']; _b.inputs['Roughness'].default_value = 0.85
_co = coord(_nt, 'Object'); _vo = _nt.nodes.new('ShaderNodeTexVoronoi'); _vo.feature = 'DISTANCE_TO_EDGE'; _vo.inputs['Scale'].default_value = 0.9
_nt.links.new(_co, _vo.inputs['Vector']); _crack = math_(_nt, 'LESS_THAN', _vo.outputs['Distance'], 0.03)
_n1 = tnoise(_nt, _co, 0.05, 4.0); _n2 = tnoise(_nt, _co, 1.5, 6.0)
_c = mixc(_nt, ramp_v(_nt, _n1, 0.35, 0.7), (0.6, 0.58, 0.54), (0.5, 0.47, 0.43)); _c = mixc(_nt, math_(_nt, 'MULTIPLY', _n2, 0.35), _c, (0.42, 0.39, 0.35))
_c = mixc(_nt, math_(_nt, 'MULTIPLY', _crack, 0.6), _c, (0.38, 0.35, 0.31)); _nt.links.new(_c, _b.inputs['Base Color'])
_bm = _nt.nodes.new('ShaderNodeBump'); _bm.inputs['Strength'].default_value = 0.25; _nt.links.new(math_(_nt, 'ADD', _crack, math_(_nt, 'MULTIPLY', _n2, 0.3)), _bm.inputs['Height'])
_nt.links.new(_bm.outputs['Normal'], _b.inputs['Normal'])
GROUND = prim('plane', 'ground', M_SALT, loc=(60, 4000, 0), size=1.0, scale=(30000, 30000, 1))
# far hills: a low lumpy ring on the horizon, hazy blue
M_HILL = noisy(mat('hills', (0.3, 0.33, 0.4), 0.95), 0.002, 0.3, 0.05, 'Object')
hv = []; hf = []; NH = 400
for k in range(NH):
    a_ = 2 * math.pi * k / NH; r_ = 9000.0; h_ = 180 + 260 * max(0.0, mnoise.noise(Vector((math.cos(a_) * 3, math.sin(a_) * 3, 0.5)))) + 90 * mnoise.noise(Vector((math.cos(a_) * 11, math.sin(a_) * 11, 2.0)))
    hv += [(60 + math.cos(a_) * r_, 4000 + math.sin(a_) * r_, -5), (60 + math.cos(a_) * (r_ - 900), 4000 + math.sin(a_) * (r_ - 900), max(h_, 40) * 0.35),
           (60 + math.cos(a_) * (r_ - 1800), 4000 + math.sin(a_) * (r_ - 1800), -5)]
for k in range(NH):
    k2 = (k + 1) % NH; a0, a1 = k * 3, k2 * 3
    hf += [(a0, a1, a1 + 1, a0 + 1), (a0 + 1, a1 + 1, a1 + 2, a0 + 2)]
mesh('hills', hv, hf, M_HILL)

# ---- lane 1: a two-lane blacktop road, the lens stands in the right lane
M_ASPH = noisy(mat('asphalt', (0.07, 0.07, 0.075), 0.8), 6.0, 0.35, 0.1)
M_PAINTY = mat('paint_y', (0.85, 0.62, 0.08), 0.6); M_PAINTW = mat('paint_w', (0.85, 0.85, 0.82), 0.6)
box('road', (7.2, 6000, 0.04), (1.7, 2980, 0.0), M_ASPH)
box('road_edgeL', (0.12, 6000, 0.01), (-1.75, 2980, 0.022), M_PAINTW); box('road_edgeR', (0.12, 6000, 0.01), (5.15, 2980, 0.022), M_PAINTW)
dash = box('road_dash', (0.12, 3.0, 0.01), (1.7, -10, 0.022), M_PAINTY)
ar = dash.modifiers.new('arr', 'ARRAY'); ar.count = 700; ar.relative_offset_displace = (0, 4.0, 0)

# ---- lane 2: a ball field patch - grass, the pitcher's mound, home plate under the lens, chalk lines
M_GRASS = noisy(mat('grass', (0.12, 0.3, 0.07), 0.9), 3.0, 0.3, 0.05)
M_DIRT = noisy(mat('infield', (0.45, 0.27, 0.14), 0.95), 4.0, 0.25, 0.05)
bx_ = LANE['ball'][0]
box('field_grass', (10.5, 46, 0.04), (bx_ + 0.6, 14, 0.0), M_GRASS)   # kept clear of the road (coplanar boxes shadow each other)
mnd = prim('cylinder', 'mound', M_DIRT, loc=(bx_, 18.44, 0.0), radius=2.74, depth=0.5, vertices=48); bevel(mnd, 0.22, 4)
prim('cylinder', 'homedirt', M_DIRT, loc=(bx_, 0.0, 0.0), radius=3.96, depth=0.07, vertices=48)
box('rubber', (0.61, 0.15, 0.03), (bx_, 18.44, 0.26), M_PAINTW)
mesh('plate', [(bx_ - 0.216, -0.6, 0.04), (bx_ + 0.216, -0.6, 0.04), (bx_ + 0.216, -0.38, 0.04), (bx_, -0.16, 0.04), (bx_ - 0.216, -0.38, 0.04)], [(0, 1, 2, 3, 4)], M_PAINTW)
for sx in (-1, 1):
    box(f'box_line{sx}', (0.08, 1.8, 0.01), (bx_ + sx * 0.95, -0.4, 0.04), M_PAINTW)

# ---- lane 3: the railway - ballast, sleepers, two rails running off to the horizon
M_BALLAST = noisy(mat('ballast', (0.36, 0.34, 0.32), 0.95), 18.0, 0.45, 0.05)
M_SLEEPER = noisy(mat('sleeper', (0.42, 0.41, 0.39), 0.9), 10.0, 0.2, 0.05)
M_RAIL = mat('rail', (0.5, 0.48, 0.46), 0.3, 1.0)
tx_ = LANE['train'][0]
bl_ = box('ballast', (4.2, 6000, 0.3), (tx_, 2980, 0.0), M_BALLAST, 0.12)
sl = box('sleeper', (2.6, 0.24, 0.16), (tx_, -12, 0.2), M_SLEEPER, 0.02); ar = sl.modifiers.new('arr', 'ARRAY'); ar.count = 1400; ar.relative_offset_displace = (0, 2.5, 0)
for sx in (-1, 1):
    box(f'rail{sx}', (0.075, 6000, 0.15), (tx_ + sx * 0.7175, 2980, 0.18 - 0.075 + 0.0), M_RAIL, 0.01)

# ---- marker posts along each ground lane every 50 m (they give the eye something to measure speed by), and sign boards with the speed
M_POST = mat('post', (0.95, 0.35, 0.05), 0.5)
for ln_, off in (('car', 5.9), ('ball', None), ('train', 3.2), ('bullet', 3.0)):
    if off is None: continue
    p_ = box(f'posts_{ln_}', (0.12, 0.12, 1.0), (LANE[ln_][0] + off, 50, 0.5), M_POST); ar = p_.modifiers.new('arr', 'ARRAY'); ar.count = 80
    ar.relative_offset_displace = (0, 50 / 0.12, 0)
FONT_ = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else None
def text3d(name, s, loc, size, m, rot=(R(90), 0, 0), parent=None, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = 0.004
    if FONT_: cu.font = FONT_
    o = bpy.data.objects.new(name, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    if parent: o.parent = parent
    return o

# ---- flood lights (they come on as it gets dark and light each frozen thing for the last pull-back)
FLOODS = []
for nm in ('car', 'ball', 'train', 'liner', 'jet', 'bullet', 'meteor'):
    x_, z_ = LANE[nm]
    tgt = Vector((x_, {'car': 2.0, 'ball': 0.2, 'train': 14.0, 'liner': 14.0, 'jet': 8.0, 'bullet': 0.2, 'meteor': 1.0}[nm], z_ + (0.4 if nm == 'meteor' else 0)))
    fl = light_at(f'flood_{nm}', 'SPOT', (x_ - 6.0, -9.0, z_ + 9.0), tgt, 0.0, (1.0, 0.9, 0.75), 0.4)
    fl.data.spot_size = R(40); fl.data.spot_blend = 0.5; FLOODS.append((fl, nm))
FLOOD_E = {'car': 15000, 'ball': 2000, 'train': 40000, 'liner': 150000, 'jet': 90000, 'bullet': 9000, 'meteor': 0}

# ---- the shooting star seen far off at the end: a thin glowing streak high in the night sky
M_SSTAR = emis_mix('sstar', (0.85, 0.92, 1.0), 25.0, 'glow')
SSTAR = rod('sstar', M_SSTAR, 8); SSTAR['glow'] = 0.0
