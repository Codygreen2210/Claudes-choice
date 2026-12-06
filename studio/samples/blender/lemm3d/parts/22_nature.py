# ================================================================ the nature film: an Arctic sea cliff at a low golden sun. Metres, real size.
# The plateau (rolling tundra about 12 m up) ends in a cliff along x = edge(y) ~ 0; the sea is x > 0. Inland: a meadow with burrows round MEADOW,
# a small river along x = river_x(y) near x = -24. The sun is low in the west of the picture (-x), so the cliff shots are backlit.
H0 = 12.0
SUN_AZ = R(-40); SUN_EL = R(9.0)                       # where the sun sits (azimuth from +x); light travels the other way
MEADOW = Vector((-12.0, -11.0)); RIVER_X = -24.0; RIVER_W = 2.8; ROOM_Y = 0.0


def n2(x, y, f, seed=0.0): return mnoise.noise(Vector((x * f, y * f, seed)))
def edge(y): return 0.7 * (math.sin(y * 0.11) - 0.0) + 0.35 * (math.sin(y * 0.37 + 1.0) - math.sin(1.0)) + 0.25 * n2(0, y, 0.3, 7.0) - 0.25 * n2(0, 0, 0.3, 7.0)
def river_x(y): return RIVER_X + 0.9 * math.sin(y * 0.13 + 0.4) - 0.9 * math.sin(0.4) + 1.6 * (math.sin(y * 0.06 - 0.5) - math.sin(-0.5))


def hgt(x, y, fine=1.0):
    """tundra height at (x, y): long swells, hummocks, a lip at the cliff edge, the river channel, a flat pad where the evidence room stands"""
    h = H0 + 0.9 * n2(x, y, 0.025, 1.0) + 0.28 * n2(x, y, 0.11, 2.0) + fine * (0.07 * n2(x, y, 0.9, 3.0) + 0.025 * n2(x, y, 3.5, 4.0))
    h += 0.25 * smooth(-6.0, -0.3, x - edge(y)) * (1 - smooth(-0.3, 0.0, x - edge(y)) * 0.4)
    dr = abs(x - river_x(y)); hw = RIVER_W / 2 * (1 + 0.25 * n2(x, y, 0.4, 21.0))
    h -= (0.75 + 0.12 * n2(x, y, 1.5, 22.0)) * (1 - smooth(hw - 0.25, hw + 0.5 + 0.3 * n2(x, y, 0.8, 23.0), dr)) + 0.1 * (1 - smooth(0.0, hw, dr))
    return h
def water_z(y): return hgt(river_x(y) + RIVER_W / 2 + 1.4, y, 0.0) - 0.55


def grid_mesh(name, x0, x1, y0, y1, step, m, fine=1.0, sink=None, to_edge=False):
    """a height-field patch; to_edge: the columns map from x0 to the cliff edge for each row (so the patch ends exactly on the edge)"""
    nx = int(round((x1 - x0) / step)) + 1; ny = int(round((y1 - y0) / step)) + 1; vs = []; fs = []
    for j in range(ny):
        y = y0 + (y1 - y0) * j / (ny - 1); xe = edge(y) if to_edge else x1
        for i in range(nx):
            x = x0 + (xe - x0) * i / (nx - 1); z = hgt(x, y, fine)
            if sink and sink(x, y): z -= 0.6
            vs.append((x, y, z))
    for j in range(ny - 1):
        for i in range(nx - 1): a_ = j * nx + i; fs.append((a_, a_ + 1, a_ + nx + 1, a_ + nx))
    return mesh(name, vs, fs, m)


# ---- the sky and the sun
sky = W_.node_tree.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
for k_, v_ in (('sun_elevation', SUN_EL), ('sun_rotation', SUN_AZ - R(90)), ('altitude', 20.0), ('air_density', 1.2), ('dust_density', 3.0), ('ozone_density', 1.0)):
    try: setattr(sky, k_, v_)
    except Exception: pass
W_.node_tree.links.new(sky.outputs['Color'], WBG.inputs['Color']); WBG.inputs['Strength'].default_value = 0.11
SUN_DIR = Vector((-math.cos(SUN_AZ) * math.cos(SUN_EL), -math.sin(SUN_AZ) * math.cos(SUN_EL), -math.sin(SUN_EL)))      # the way the light travels
SUN = light_at('sun', 'SUN', (0, 0, 60), tuple(Vector((0, 0, 60)) + SUN_DIR), 3.2, (1.0, 0.7, 0.45), 0.02); SUN.data.angle = R(0.8)
NATURE = [SUN]                                         # everything outdoors (hidden while the camera is inside the evidence room, to save time)

# ---- materials: tundra (moss, lichen, dry grass, bare peat), cliff rock, sea, foam, river water
def math_c(nt, col, k):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    nt.links.new(col, mx.inputs['A']); mx.inputs['B'].default_value = (k, k, k, 1); return mx.outputs['Result']
def tundra_mat(name):
    m = mat(name, (0.2, 0.2, 0.1), 0.9); nt = m.node_tree; b = nt.nodes['Principled BSDF']; co = coord(nt, 'Object')
    big = tnoise(nt, co, 0.08, 5.0); mid = tnoise(nt, co, 0.9, 6.0); fine = tnoise(nt, co, 9.0, 8.0)
    c1 = mixc(nt, ramp_v(nt, big, 0.4, 0.62), (0.07, 0.09, 0.03), (0.2, 0.15, 0.07))          # mossy green .. dry tawny grass
    c2 = mixc(nt, ramp_v(nt, mid, 0.6, 0.68), c1, (0.3, 0.29, 0.22))                           # pale lichen patches
    c3 = mixc(nt, ramp_v(nt, fine, 0.6, 0.7), c2, (0.05, 0.035, 0.02))                         # peat showing through
    c4 = mixc(nt, ramp_v(nt, tnoise(nt, co, 2.5, 4.0), 0.66, 0.72), c3, (0.32, 0.09, 0.03))     # rusty bearberry
    mic = tnoise(nt, co, 140.0, 8.0, 0.6); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 260.0; nt.links.new(co, vo.inputs['Vector'])
    c5 = mixc(nt, ramp_v(nt, mic, 0.35, 0.7), math_c(nt, c4, 0.7), math_c(nt, c4, 1.25))                 # moss and lichen speckle up close
    c6 = mixc(nt, ramp_v(nt, tnoise(nt, co, 23.0, 5.0), 0.62, 0.68), c5, (0.38, 0.37, 0.3))              # little pale lichen crusts
    nt.links.new(c6, b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.006
    hb = math_(nt, 'ADD', math_(nt, 'MULTIPLY', fine, 0.6), math_(nt, 'ADD', math_(nt, 'MULTIPLY', mic, 0.8), math_(nt, 'MULTIPLY', vo.outputs['Distance'], -0.04)))
    nt.links.new(hb, bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_TUNDRA = tundra_mat('tundra')
def rock_mat(name):
    m = mat(name, (0.3, 0.28, 0.26), 0.85); nt = m.node_tree; b = nt.nodes['Principled BSDF']; co = coord(nt, 'Object')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 0.22; wv.inputs['Distortion'].default_value = 14.0
    wv.inputs['Detail'].default_value = 4.0; nt.links.new(co, wv.inputs['Vector'])
    c0 = mixc(nt, ramp_v(nt, tnoise(nt, co, 0.25, 6.0), 0.35, 0.65), (0.035, 0.035, 0.035), (0.1, 0.09, 0.08))
    c1 = mixc(nt, math_(nt, 'MULTIPLY', ramp_v(nt, wv.outputs['Fac'], 0.25, 0.75), 0.5), c0, (0.14, 0.12, 0.1))   # rock layers
    c2 = mixc(nt, ramp_v(nt, tnoise(nt, co, 1.2, 6.0), 0.66, 0.7), c1, (0.5, 0.25, 0.04))             # orange lichen
    st_ = nt.nodes.new('ShaderNodeMapping'); st_.inputs['Scale'].default_value = (3.0, 3.0, 0.25); nt.links.new(co, st_.inputs['Vector'])
    c3 = mixc(nt, ramp_v(nt, tnoise(nt, st_.outputs['Vector'], 1.0, 3.0), 0.68, 0.74), c2, (0.55, 0.53, 0.48))   # bird-white streaks running down
    nt.links.new(c3, b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.08
    nt.links.new(math_(nt, 'ADD', wv.outputs['Fac'], tnoise(nt, co, 6.0, 8.0)), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_ROCK = rock_mat('cliffrock')
M_FOAM = mat('foam', (0.82, 0.86, 0.88), 0.6, alpha=0.5); M_FOAM.blend_method = 'BLEND'
_fn = M_FOAM.node_tree; _fb = _fn.nodes['Principled BSDF']; FOAM_MAP = _fn.nodes.new('ShaderNodeMapping'); _fn.links.new(coord(_fn, 'Object'), FOAM_MAP.inputs['Vector'])
_fsc = _fn.nodes.new('ShaderNodeMapping'); _fsc.inputs['Scale'].default_value = (3.0, 0.6, 1.0); _fn.links.new(FOAM_MAP.outputs['Vector'], _fsc.inputs['Vector'])
_fn.links.new(math_(_fn, 'MULTIPLY', ramp_v(_fn, tnoise(_fn, _fsc.outputs['Vector'], 2.5, 8.0, 2.5), 0.5, 0.75), 0.55), _fb.inputs['Alpha'])
M_RIVER = mat('riverw', (0.015, 0.025, 0.025), 0.1, trans=0.3, ior=1.33, coat=0.15)
_rn = M_RIVER.node_tree; _rb = _rn.nodes['Principled BSDF']; RIVER_MAP = _rn.nodes.new('ShaderNodeMapping'); _rn.links.new(coord(_rn, 'Object'), RIVER_MAP.inputs['Vector'])
RIVER_MAP.inputs['Scale'].default_value = (2.0, 0.6, 2.0)
_rbp = _rn.nodes.new('ShaderNodeBump'); _rbp.inputs['Strength'].default_value = 0.45; _rbp.inputs['Distance'].default_value = 0.01
_rn.links.new(tnoise(_rn, RIVER_MAP.outputs['Vector'], 6.0, 6.0, 2.0), _rbp.inputs['Height']); _rn.links.new(_rbp.outputs['Normal'], _rb.inputs['Normal'])
M_RIVERBED = noisy(mat('riverbed', (0.14, 0.12, 0.09), 0.8), 8.0, 0.4)

# ---- the land: a wide coarse field, and fine patches where the camera gets close (the cliff top, the meadow, the river)
FINE = [(-9.0, 0.0, -6.0, 6.0, 0.035, True), (MEADOW.x - 6.0, MEADOW.x + 6.0, MEADOW.y - 6.0, MEADOW.y + 6.0, 0.06, False),
        (RIVER_X - 5.0, RIVER_X + 4.0, -7.5, 3.0, 0.05, False)]
def in_fine(x, y):
    for x0, x1, y0, y1, st_, te in FINE:
        if x0 + 0.3 < x < (edge(y) if te else x1) - 0.3 and y0 + 0.3 < y < y1 - 0.3: return True
    return False
LAND = grid_mesh('land', -170.0, 0.0, -130.0, 130.0, 0.6, M_TUNDRA, fine=0.4, sink=in_fine, to_edge=True); NATURE.append(LAND)
PATCH = []
for k_, (x0, x1, y0, y1, st_, te) in enumerate(FINE):
    PATCH.append(grid_mesh(f'patch{k_}', x0, x1, y0, y1, st_, M_TUNDRA, to_edge=te)); NATURE.append(PATCH[-1])

# ---- the cliff face: rows down from the edge to below the sea, pushed in and out by layered noise (ledges, cracks, a slight lean)
def cliff_face():
    vs = []; fs = []; ys = [y_ * 0.25 for y_ in range(-520, 521)]; nz = 70
    for j, y in enumerate(ys):
        top = hgt(edge(y), y)
        for i in range(nz + 1):
            u = i / nz; z = top * (1 - u) + (-3.0) * u
            inset = 0.9 + 2.8 * n2(y, z * 0.3, 0.06, 10.0) + 1.1 * abs(n2(y * 0.3, 0.0, 0.8, 14.0)) + 0.8 * n2(y, z, 0.2, 11.0) + 0.25 * n2(y, z, 0.9, 12.0) + 0.45 * abs(n2(y, z * 3.0, 0.3, 13.0))
            vs.append((edge(y) - inset * min(1.0, u * 9) - 0.35 * u, y, z))
    for j in range(len(ys) - 1):
        for i in range(nz): a_ = j * (nz + 1) + i; fs.append((a_, a_ + nz + 1, a_ + nz + 2, a_ + 1))
    return mesh('cliff', vs, fs, M_ROCK)
CLIFF = cliff_face(); NATURE.append(CLIFF)
rr_ = random.Random(5); ROCKS = []
for j in range(26):                                     # boulders in the surf along the foot of the cliff
    y_ = rr_.uniform(-60, 60); r0 = rr_.uniform(0.4, 2.2)
    o = prim('ico_sphere', f'boulder{j}', M_ROCK, loc=(edge(y_) + rr_.uniform(0.3, 6.0), y_, rr_.uniform(-0.6, 0.1)), subdivisions=3, radius=r0)
    o.scale = (rr_.uniform(0.9, 1.4), rr_.uniform(0.8, 1.3), rr_.uniform(0.5, 0.8))
    for v in o.data.vertices: v.co *= 1.0 + 0.18 * mnoise.noise(v.co * 1.7 + Vector((j, 0, 0)))
    ROCKS.append(o); NATURE.append(o)

# ---- the sea: an ocean tile in front of the cliff, a darker far sea out to the horizon, foam where it meets the rock
SEA = prim('plane', 'sea', None, loc=(78.0, 0.0, 0.0), size=1.0)
oc = SEA.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.repeat_x = 1; oc.repeat_y = 1; oc.size = 1.0
oc.spatial_size = 160; oc.resolution = 12; oc.wave_scale = 0.9; oc.choppiness = 1.1; oc.wind_velocity = 9.0; oc.random_seed = 7; oc.use_foam = False
SEAM = mat('seasurf', (0.02, 0.07, 0.09), 0.04, trans=0.0, coat=0.0, ior=1.333); SEA.data.materials.append(SEAM)
for p_ in SEA.data.polygons: p_.use_smooth = True
NATURE.append(SEA)
_fv = []; _ff = []
for k in range(128):
    a_ = 2 * math.pi * k / 128; _fv += [(78 + 79.0 * math.cos(a_), 79.0 * math.sin(a_), -0.05), (78 + 4000 * math.cos(a_), 4000 * math.sin(a_), -0.05)]
for k in range(128): k2 = (k + 1) % 128; _ff.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
FARSEA = mesh('farsea', _fv, _ff, mat('farsea', (0.015, 0.05, 0.065), 0.08, coat=0.5), smooth_=False); NATURE.append(FARSEA)
FOAM = []
for j in range(3):                                      # rings of foam hugging the cliff foot, drifting
    vs = []; fs = []; ys = [y_ * 0.5 for y_ in range(-170, 171)]
    for i, y in enumerate(ys):
        x_ = edge(y) + 0.1 + 0.8 * j
        vs += [(x_ - 0.4, y, 0.25 + 0.05 * j), (x_ + 1.6 + 0.6 * n2(0, y, 0.2, j), y, 0.25 + 0.05 * j)]
    for i in range(len(ys) - 1): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    FOAM.append(mesh(f'foam{j}', vs, fs, M_FOAM, smooth_=False)); NATURE.append(FOAM[-1])

# ---- the river: a water strip in the channel (stops at the evidence room's front wall), a stony bed under it
def river_strip(name, y0, y1, m, dz, half):
    vs = []; fs = []; ys = [y0 + (y1 - y0) * k / 220 for k in range(221)]
    for y in ys:
        xr = river_x(y); z = water_z(y) + dz
        vs += [(xr - half, y, z), (xr + half, y, z)]
    for i in range(len(ys) - 1): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    return mesh(name, vs, fs, m, smooth_=False)
RIVER = river_strip('river', -130.0, ROOM_Y + 0.15, M_RIVER, 0.0, RIVER_W / 2 + 0.45); NATURE.append(RIVER)
RIVERB = river_strip('riverbed', -130.0, ROOM_Y + 0.15, M_RIVERBED, -0.3, RIVER_W / 2 + 0.2); NATURE.append(RIVERB)
for j in range(40):                                     # stones in and along the river
    y_ = rr_.uniform(-9.0, -0.3); s_ = rr_.choice((-1, 1)); x_ = river_x(y_) + s_ * rr_.uniform(0.6, 1.9)
    o = stone(f'rst{j}', None, rr_.uniform(0.04, 0.16), 200 + j); z_ = min(hgt(x_, y_), water_z(y_) + 0.03)
    o.location = (x_, y_, z_); NATURE.append(o)

# ---- plants: grass tufts, cotton grass, little willow and heath cushions, scattered by geometry nodes on the land (density from a vertex group)
PLANTS = bpy.data.collections.new('plants')
M_BLADE = mat('blade', (0.16, 0.16, 0.06), 0.55, sheen=0.2, trans=0.0); M_BLADE2 = mat('blade2', (0.33, 0.25, 0.12), 0.6, sheen=0.2)
M_COTTON = mat('cotton', (0.95, 0.94, 0.9), 0.9, sheen=1.0); M_HEATH = noisy(mat('heath', (0.08, 0.12, 0.04), 0.6), 80.0, 0.4)
M_BERRY = mat('berry', (0.04, 0.03, 0.05), 0.2, coat=0.8)
def blade_tuft(name, n, h, lean, seed, m, cotton=False):
    rr = random.Random(seed); vs = []; fs = []
    for k in range(n):
        a_ = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(0, 0.02); hh = h * rr.uniform(0.6, 1.1); ln = lean * rr.uniform(0.4, 1.2); w = 0.0035 * rr.uniform(0.7, 1.2)
        base = len(vs); seg = 4
        for i in range(seg + 1):
            u = i / seg; x_ = (r0 + ln * u * u) * math.cos(a_); y_ = (r0 + ln * u * u) * math.sin(a_); z_ = hh * u
            ww = w * (1 - u * 0.9); px, py = -math.sin(a_) * ww, math.cos(a_) * ww
            vs += [(x_ - px, y_ - py, z_), (x_ + px, y_ + py, z_)]
        for i in range(seg): fs.append((base + 2 * i, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2))
    o = mesh(name, vs, fs, m, smooth_=True)
    if cotton:
        for k in range(rr.randint(2, 4)):
            a_ = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(0.005, 0.03); hh = h * rr.uniform(1.3, 1.8)
            tube(f'{name}_st{k}', [(0, 0, 0), (r0 * math.cos(a_), r0 * math.sin(a_), hh)], 0.0012, M_BLADE2, o, seg=4)
            prim('uv_sphere', f'{name}_ct{k}', M_COTTON, o, loc=(r0 * math.cos(a_), r0 * math.sin(a_), hh + 0.012), segments=10, ring_count=6, radius=1.0, scale=(0.007, 0.007, 0.01))
    return o
def heath(name, seed):
    rr = random.Random(seed); o = empty(name)
    for k in range(14):
        a_ = rr.uniform(0, 2 * math.pi); r_ = rr.uniform(0, 0.07)
        prim('ico_sphere', f'{name}_l{k}', M_HEATH, o, loc=(r_ * math.cos(a_), r_ * math.sin(a_), rr.uniform(0.005, 0.02)), subdivisions=1, radius=rr.uniform(0.008, 0.016))
    for k in range(5):
        a_ = rr.uniform(0, 2 * math.pi); r_ = rr.uniform(0, 0.06)
        prim('uv_sphere', f'{name}_b{k}', M_BERRY, o, loc=(r_ * math.cos(a_), r_ * math.sin(a_), rr.uniform(0.03, 0.05)), segments=8, ring_count=6, radius=0.006)
    return o
_pl = [blade_tuft('tuft0', 26, 0.13, 0.05, 1, M_BLADE), blade_tuft('tuft1', 18, 0.09, 0.04, 2, M_BLADE2), blade_tuft('tuft2', 34, 0.17, 0.07, 3, M_BLADE),
       blade_tuft('tuft3', 22, 0.11, 0.06, 8, M_BLADE2), blade_tuft('tuft4', 16, 0.07, 0.03, 9, M_BLADE), blade_tuft('tuft5', 30, 0.14, 0.05, 10, M_BLADE2),
       blade_tuft('cott0', 14, 0.12, 0.03, 4, M_BLADE, cotton=True), heath('heath0', 6)]
M_MOSS = mat('moss', (0.12, 0.16, 0.04), 0.85, sheen=0.6); _mn = M_MOSS.node_tree; _mb = _mn.nodes['Principled BSDF']
_mbp = _mn.nodes.new('ShaderNodeBump'); _mbp.inputs['Strength'].default_value = 0.9; _mbp.inputs['Distance'].default_value = 0.004
_mn.links.new(tnoise(_mn, coord(_mn, 'Object'), 120.0, 6.0), _mbp.inputs['Height']); _mn.links.new(_mbp.outputs['Normal'], _mb.inputs['Normal'])
_mn.links.new(mixc(_mn, ramp_v(_mn, tnoise(_mn, coord(_mn, 'Object'), 18.0, 4.0), 0.4, 0.7), (0.06, 0.09, 0.02), (0.22, 0.2, 0.06)), _mb.inputs['Base Color'])
M_LICH = noisy(mat('lichenst', (0.4, 0.39, 0.33), 0.9), 30.0, 0.35)
def moss(name, seed):
    rr = random.Random(seed); o = prim('uv_sphere', name, M_MOSS, None, segments=20, ring_count=10, radius=1.0, scale=(rr.uniform(0.06, 0.12), rr.uniform(0.05, 0.1), rr.uniform(0.02, 0.035)))
    for v in o.data.vertices: v.co *= 1.0 + 0.2 * mnoise.noise(v.co * 25.0 + Vector((seed, 0, 0)))
    return o
for j in range(4): _pl.append(moss(f'moss{j}', 30 + j))
for j in range(2):
    o = stone(f'lst{j}', None, 0.05 + 0.03 * j, 40 + j, M_LICH); o.location = (0, 0, 0); _pl.append(o)
for o in _pl:
    for c_ in [o] + list(o.children_recursive):
        for uc in c_.users_collection: uc.objects.unlink(c_)
        PLANTS.objects.link(c_)
    o.location = (0, 0, 0)


def _si(n, name):
    """the enabled input socket called name (older Blender keeps one copy per data type)"""
    c = [x for x in n.inputs if x.name == name and getattr(x, 'enabled', True)]; return c[0] if c else n.inputs[name]
def _so(n):
    c = [x for x in n.outputs if getattr(x, 'enabled', True)]; return c[0]
def scatter(o, density, seed, dens_attr=None, smin=0.6, smax=1.3):
    """geometry nodes on o: plants dropped on its faces (density per square metre, times the vertex group dens_attr if given)"""
    ng = bpy.data.node_groups.new('scat_' + o.name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    nd = ng.nodes; ln = ng.links; gi = nd.new('NodeGroupInput'); go = nd.new('NodeGroupOutput')
    dp = nd.new('GeometryNodeDistributePointsOnFaces'); dp.inputs['Density'].default_value = density; dp.inputs['Seed'].default_value = seed
    ln.new(gi.outputs[0], dp.inputs['Mesh'])
    if dens_attr:
        na = nd.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = dens_attr
        try: ln.new(na.outputs['Attribute'], dp.inputs['Density Factor'])
        except Exception: pass
    ci = nd.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = PLANTS; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ip = nd.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value = True
    ln.new(dp.outputs['Points'], ip.inputs['Points']); ln.new(ci.outputs[0], ip.inputs['Instance'])
    ri = nd.new('FunctionNodeRandomValue'); ri.data_type = 'INT'; _si(ri, 'Min').default_value = 0; _si(ri, 'Max').default_value = len(_pl) - 1; _si(ri, 'Seed').default_value = seed + 1
    ln.new(_so(ri), ip.inputs['Instance Index'])
    rv = nd.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'; _si(rv, 'Min').default_value = (R(-8), R(-8), 0); _si(rv, 'Max').default_value = (R(8), R(8), 2 * math.pi)
    _si(rv, 'Seed').default_value = seed + 2
    try:
        e2r = nd.new('FunctionNodeEulerToRotation'); ln.new(_so(rv), e2r.inputs[0]); ln.new(e2r.outputs[0], ip.inputs['Rotation'])
    except Exception: ln.new(_so(rv), ip.inputs['Rotation'])
    rs = nd.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; _si(rs, 'Min').default_value = smin; _si(rs, 'Max').default_value = smax; _si(rs, 'Seed').default_value = seed + 3
    ln.new(_so(rs), ip.inputs['Scale'])
    jg = nd.new('GeometryNodeJoinGeometry'); ln.new(gi.outputs[0], jg.inputs[0]); ln.new(ip.outputs[0], jg.inputs[0]); ln.new(jg.outputs[0], go.inputs[0])
    md = o.modifiers.new('plants', 'NODES'); md.node_group = ng; return md


def dens_group(o, fn):
    vg = o.vertex_groups.new(name='dens')
    for v in o.data.vertices: vg.add([v.index], clamp(fn(v.co.x, v.co.y, v.co.z), 0.0, 1.0), 'REPLACE')
LEM_TRAIL = lambda x, y: abs(y - 0.62 - 0.3 * math.sin(x * 0.5)) < 0.75 and x > -8.5     # a worn run where the lemmings pour to the edge
dens_group(PATCH[0], lambda x, y, z: 0.015 if LEM_TRAIL(x, y) else 0.12 + 0.88 * (1 - smooth(-2.2, -0.6, x - edge(y))))
dens_group(PATCH[1], lambda x, y, z: 0.55 + 0.45 * smooth(1.5, 4.0, (Vector((x, y)) - MEADOW).length))
dens_group(PATCH[2], lambda x, y, z: smooth(RIVER_W / 2 + 0.1, RIVER_W / 2 + 0.5, abs(x - river_x(y))))
dens_group(LAND, lambda x, y, z: 0.0 if in_fine(x, y) else 1.0)
scatter(PATCH[0], 260.0, 11, 'dens'); scatter(PATCH[1], 120.0, 12, 'dens'); scatter(PATCH[2], 150.0, 13, 'dens'); scatter(LAND, 1.2, 14, 'dens', 1.0, 2.2)
