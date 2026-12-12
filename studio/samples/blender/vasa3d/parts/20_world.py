# ================================================================ Stockholm harbour, 1628: sky, sun, the water (glossy from above, clear from below),
# the stone quay under the palace (Tre Kronor), a row of gabled town houses, the far shore, and under the water: the mud 32 m down.
# Harbour axes: +X downstream along the quay (the way she sails), +Y inland (quay at y = 20, town behind), -Y out across the water.
SKY_ENV = P.hdri('ph:kloofendal_48d_partly_cloudy_puresky', strength=1.0, rot_deg=-35)
WNT = S.world.node_tree; WBG = next(n for n in WNT.nodes if n.type == 'BACKGROUND')
SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(SUN)
SUN.data.energy = 3.2; SUN.data.angle = R(1.2); SUN.data.color = (1.0, 0.93, 0.82); SUN.rotation_euler = (R(56), 0, R(-120))   # low from the south-west, late afternoon
def sky_set(k_day=1.0, under=0.0):
    WBG.inputs['Strength'].default_value = lerp(1.0, 0.7, under) * k_day; SUN.data.energy = lerp(3.2, 2.6, under) * k_day

QUAY_Y = 20.0; QUAY_Z = 1.6; SEA_Z = -32.0
SINK = V3(250.0, -120.0, 0.0)                     # where she goes down (about 1,300 m out in life; the harbour here is folded short)
# ---------------------------------------------------------------- the water: one big plane, small wind ripples as bump
def water_mat(name, clear):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.012, 0.032, 0.036, 1); b.inputs['Roughness'].default_value = 0.07; b.inputs['IOR'].default_value = 1.333
    b.inputs['Specular IOR Level'].default_value = 0.5
    if clear: b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Base Color'].default_value = (0.75, 0.9, 0.88, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.35; n1.inputs['Detail'].default_value = 8
    n1.noise_dimensions = '4D'; n1.inputs['Roughness'].default_value = 0.62; nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
    m['wt'] = 1
    W_TIME.append(n1.inputs['W'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.22; bp.inputs['Distance'].default_value = 0.35
    nt.links.new(n1.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    WATER_BUMP.append(bp.inputs['Strength'])
    return m
W_TIME = []; WATER_BUMP = []
M_WATER = water_mat('water', False); M_WATER_UNDER = water_mat('water_under', True)
WATER = mesh('water', [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], M_WATER, smooth_=False)
WATER.data.materials.append(M_WATER_UNDER)
def water_set(t, under):
    for s_ in W_TIME: s_.default_value = t * 0.18
    WATER.data.polygons[0].material_index = 1 if under else 0
    WATER.visible_shadow = not under
# ---------------------------------------------------------------- under the water: green dark murk, the mud floor
M_MUD = pbr('ph:brown_mud', 0.16, 'mud', tint=(0.55, 0.58, 0.5))
SEABED = mesh('seabed', [(-600, -700, SEA_Z), (900, -700, SEA_Z), (900, 300, SEA_Z), (-600, 300, SEA_Z)], [(0, 1, 2, 3)], M_MUD, smooth_=False)
_sb = SEABED.modifiers.new('sub', 'SUBSURF'); _sb.subdivision_type = 'SIMPLE'; _sb.levels = _sb.render_levels = 6
_dt = bpy.data.textures.new('mudlumps', 'CLOUDS'); _dt.noise_scale = 9.0
_dm = SEABED.modifiers.new('lumps', 'DISPLACE'); _dm.texture = _dt; _dm.strength = 1.6; _dm.mid_level = 0.5; _dm.texture_coords = 'GLOBAL'
M_MURK = bpy.data.materials.new('murk'); M_MURK.use_nodes = True; _nt = M_MURK.node_tree; _nt.nodes.remove(_nt.nodes['Principled BSDF'])
_sc = _nt.nodes.new('ShaderNodeVolumeScatter'); _sc.inputs['Color'].default_value = (0.42, 0.72, 0.64, 1); _sc.inputs['Density'].default_value = 0.022; _sc.inputs['Anisotropy'].default_value = 0.6
_ab = _nt.nodes.new('ShaderNodeVolumeAbsorption'); _ab.inputs['Color'].default_value = (0.32, 0.62, 0.52, 1); _ab.inputs['Density'].default_value = 0.03
_ad = _nt.nodes.new('ShaderNodeAddShader'); _nt.links.new(_sc.outputs[0], _ad.inputs[0]); _nt.links.new(_ab.outputs[0], _ad.inputs[1])
_nt.links.new(_ad.outputs[0], _nt.nodes['Material Output'].inputs['Volume'])
MURK_D = (_sc.inputs['Density'], _ab.inputs['Density'])
MURK = box('murk', (420, 420, abs(SEA_Z) + 1.5), (SINK.x, SINK.y, SEA_Z / 2 - 0.8), M_MURK)
MURK.hide_render = True
def murk_set(k_dark, clear=1.0):
    MURK_D[0].default_value = lerp(0.022, 0.034, k_dark) * clear; MURK_D[1].default_value = lerp(0.03, 0.055, k_dark) * clear
# ---------------------------------------------------------------- the quay: cut stone blocks, wooden posts, a plank gangway
M_STONE = pbr('ph:large_sandstone_blocks', 0.22, 'quaystone', tint=(0.62, 0.6, 0.56))
QUAY = box('quay', (420, 10, 6.0), (20, QUAY_Y + 5, QUAY_Z - 3.0), M_STONE, bv=0.15)
M_POST = pbr('ph:rough_wood', 0.9, 'post', tint=(0.42, 0.33, 0.25))
for i_ in range(26):
    px = -140 + i_ * 13.0
    o_ = prim('cylinder', f'post{i_}', M_POST, loc=(px, QUAY_Y + 0.6, QUAY_Z + 0.5), vertices=10, radius=0.22, depth=1.0)
M_PAVE = pbr('ph:PavingStones054', 0.35, 'pave', tint=(0.7, 0.68, 0.64))
PAVE = mesh('pave', [(-190, QUAY_Y + 0.02, QUAY_Z + 0.01), (230, QUAY_Y + 0.02, QUAY_Z + 0.01), (230, 150, QUAY_Z + 0.01), (-190, 150, QUAY_Z + 0.01)], [(0, 1, 2, 3)], M_PAVE, smooth_=False)
# ---------------------------------------------------------------- the town: gabled plaster houses (one mesh), the palace with its tower, the great church
M_ROOF = noisy(mat('roof', (0.11, 0.06, 0.045), 0.75), 6.0, 0.3, 0.1)
def plaster(name, col):
    m = noisy(mat(name, col, 0.9), 2.0, 0.18, 0.05); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    # windows: a grid of dark panes in object space (rows every 3.2 m, a pane every 2.6 m along the front)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
    u = math_(nt, 'ADD', sx.outputs['X'], sx.outputs['Y'])
    wu = math_(nt, 'LESS_THAN', math_(nt, 'FLOORED_MODULO', u, 2.6), 0.95); wv = math_(nt, 'LESS_THAN', math_(nt, 'FLOORED_MODULO', math_(nt, 'ADD', sx.outputs['Z'], 0.9), 3.2), 1.45)
    hi = math_(nt, 'GREATER_THAN', sx.outputs['Z'], 1.2)
    win = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', wu, wv), hi)
    src = base_col_socket(m); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(win, mx.inputs['Factor'])
    nt.links.new(src, mx.inputs['A']); mx.inputs['B'].default_value = (0.02, 0.025, 0.03, 1); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMix'); rr.data_type = 'FLOAT'; nt.links.new(win, rr.inputs['Factor']); rr.inputs['A'].default_value = 0.9; rr.inputs['B'].default_value = 0.15
    nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    return m
WALLS = [plaster('ochre', (0.62, 0.42, 0.2)), plaster('rust', (0.5, 0.2, 0.12)), plaster('cream', (0.74, 0.68, 0.55)), plaster('pale', (0.7, 0.58, 0.32)), plaster('grey', (0.55, 0.53, 0.5))]
def town(name, lots, seed=3):
    """lots: [(x, y, w, d, h, wall_i, facing_y)] -> one mesh of gabled houses (gable end toward the water)"""
    bm = bmesh.new(); rnd = random.Random(seed); mi = []
    for (x, y, w, d, h, wi, _) in lots:
        r_ = min(w * 0.55, 6.0)
        vs = [bm.verts.new(v) for v in ((x - w / 2, y - d / 2, 0), (x + w / 2, y - d / 2, 0), (x + w / 2, y + d / 2, 0), (x - w / 2, y + d / 2, 0),
                                         (x - w / 2, y - d / 2, h), (x + w / 2, y - d / 2, h), (x + w / 2, y + d / 2, h), (x - w / 2, y + d / 2, h),
                                         (x, y - d / 2, h + r_), (x, y + d / 2, h + r_))]
        A, B_, C_, D, E, F, G, H, R1, R2 = vs
        for f_, m_ in (((A, B_, F, E), wi), ((B_, C_, G, F), wi), ((C_, D, H, G), wi), ((D, A, E, H), wi), ((E, F, R1), wi), ((G, H, R2), wi),
                       ((F, G, R2, R1), 5), ((H, E, R1, R2), 5)):
            fc = bm.faces.new(f_); fc.material_index = m_
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m_ in WALLS: me.materials.append(m_)
    me.materials.append(M_ROOF)
    return obj(name, me)
_rnd = random.Random(7); _lots = []
for row, (y0, hmin, hmax) in enumerate(((QUAY_Y + 14, 9, 15), (QUAY_Y + 30, 10, 17), (QUAY_Y + 48, 11, 19), (QUAY_Y + 70, 12, 21))):
    x = -260.0
    while x < 330:
        w = _rnd.uniform(6.5, 11.0)
        if not (row < 2 and 30 < x < 130):                # the palace stands here
            _lots.append((x + w / 2, y0 + _rnd.uniform(-1.5, 1.5), w - 0.3, _rnd.uniform(9, 13), _rnd.uniform(hmin, hmax), _rnd.randrange(5), 1))
        x += w
TOWN = town('town', _lots)
# Tre Kronor: a long stone block, a tall square tower, a spire, three gold crowns on top
M_PAL = pbr('ph:plaster_stone_wall_01', 0.12, 'palace', tint=(0.86, 0.82, 0.74))
PALACE = box('palace', (96, 36, 24), (80, QUAY_Y + 30, 12), M_PAL, bv=0.2)
PAL_ROOF = mesh('palace_roof', [(32, QUAY_Y + 12, 24), (128, QUAY_Y + 12, 24), (128, QUAY_Y + 48, 24), (32, QUAY_Y + 48, 24), (32, QUAY_Y + 30, 32), (128, QUAY_Y + 30, 32)],
                [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], M_ROOF, smooth_=False)
TOWER = box('tower', (13, 13, 50), (80, QUAY_Y + 18, 25), M_PAL, bv=0.15)
SPIRE = prim('cone', 'spire', mat('copper', (0.16, 0.32, 0.26), 0.55, 0.4), loc=(80, QUAY_Y + 18, 61), vertices=8, radius1=7.4, radius2=0.4, depth=22)
M_GOLD = mat('gold', (0.95, 0.7, 0.28), 0.28, 1.0)
for k_, zz in enumerate((73.5, 76.0, 78.5)):
    prim('cylinder', f'crown{k_}', M_GOLD, loc=(80, QUAY_Y + 18, zz), vertices=16, radius=0.95 - 0.12 * k_, depth=0.45)
for o_ in (PALACE, TOWER): o_.data.materials[0] = M_PAL
CHURCH = box('church', (16, 40, 22), (-40, QUAY_Y + 60, 11), WALLS[0])
CH_T = box('church_tower', (9, 9, 44), (-40, QUAY_Y + 38, 22), WALLS[0])
CH_S = prim('cone', 'church_spire', SPIRE.data.materials[0], loc=(-40, QUAY_Y + 38, 52), vertices=8, radius1=5.0, radius2=0.2, depth=16)
# the far shore: Södermalm's cliffs and low houses across the water
_fs = []
for i_ in range(80):
    x_ = -1500 + i_ * 40; _fs.append((x_, -700 + 40 * math.sin(i_ * 0.37), 0))
FAR_M = noisy(mat('farshore', (0.18, 0.2, 0.12), 0.95), 0.02, 0.35, 0.05)
_fv = [];  _ff = []
for i_, (x_, y_, _) in enumerate(_fs):
    hh = 28 + 18 * math.sin(i_ * 0.21) + 8 * math.sin(i_ * 0.9)
    _fv += [(x_, y_ + 30, -1), (x_, y_, hh), (x_, y_ - 160, hh + 10)]
for i_ in range(len(_fs) - 1):
    a_ = i_ * 3; b_ = a_ + 3; _ff += [(a_, b_, b_ + 1, a_ + 1), (a_ + 1, b_ + 1, b_ + 2, a_ + 2)]
FAR = mesh('farshore', _fv, _ff, FAR_M)
_flots = []
_rnd2 = random.Random(11)
for i_ in range(140):
    x_ = -900 + i_ * 13 + _rnd2.uniform(-3, 3); k_ = (x_ + 1500) / 40.0; i0 = int(clamp(k_, 0, len(_fs) - 2)); fr = k_ - i0
    y_ = lerp(_fs[i0][1], _fs[i0 + 1][1], fr) - 12; hh = 28 + 18 * math.sin(i0 * 0.21) + 8 * math.sin(i0 * 0.9)
    _flots.append((x_, y_, _rnd2.uniform(6, 10), 8, _rnd2.uniform(7, 11), _rnd2.randrange(5), -1))
FARTOWN = town('fartown', _flots, 5)
for v_ in FARTOWN.data.vertices:
    x_ = v_.co.x; k_ = (x_ + 1500) / 40.0; i0 = int(clamp(k_, 0, len(_fs) - 2)); v_.co.z += 26 + 18 * math.sin(i0 * 0.21) + 8 * math.sin(i0 * 0.9)
SHORE_OBJS = [QUAY, PAVE, TOWN, PALACE, PAL_ROOF, TOWER, SPIRE, CHURCH, CH_T, CH_S, FAR, FARTOWN] + [o for o in S.objects if o.name.startswith(('post', 'crown'))]
# a soft light from above the wreck so the bottom isn't lost in the dark (the sun through 30 m of water, roughly)
UWFILL = bpy.data.objects.new('uwfill', bpy.data.lights.new('uwfill', 'AREA')); S.collection.objects.link(UWFILL)
UWFILL.data.shape = 'DISK'; UWFILL.data.size = 70.0; UWFILL.data.energy = 220000.0; UWFILL.data.color = (0.6, 0.85, 0.8); UWFILL.hide_render = True
UWFILL.location = (SINK.x, SINK.y, -3.0)
