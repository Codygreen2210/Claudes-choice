
# ---------------------------------------------------------------- materials for the Columbus story
def globe_mat(name, ocean_side=False):
    """an old painted globe: parchment-green sea, tan lands from noise; ocean_side keeps the +x half all sea (the empty ocean)"""
    m = mat(name, (0.2, 0.36, 0.4), 0.55, coat=0.35); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.2; nz.inputs['Detail'].default_value = 6.0
    co = coord(nt, 'Object'); nt.links.new(co, nz.inputs['Vector'])
    land = ramp_v(nt, nz.outputs['Fac'], 0.54, 0.56)
    if ocean_side:
        sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sx.inputs[0])
        land = math_(nt, 'MULTIPLY', land, ramp_v(nt, sx.outputs[0], 0.06, -0.02))
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 1.6; wv.inputs['Distortion'].default_value = 0.0
    nt.links.new(co, wv.inputs['Vector']); grid = ramp_v(nt, wv.outputs['Fac'], 0.95, 0.99)
    c_ = mixc(nt, land, (0.16, 0.33, 0.4), (0.78, 0.62, 0.34))
    c_ = mixc(nt, math_(nt, 'MULTIPLY', grid, 0.6), c_, (0.25, 0.2, 0.12))
    nt.links.new(c_, b.inputs['Base Color']); return m


def ramp_v_safe(nt, v, a, b): return ramp_v(nt, v, a, b)
M_GLOBE = globe_mat('globe'); M_GLOBEO = globe_mat('globeo', True)
M_SEA = mat('sea', (0.08, 0.28, 0.5), 0.15, coat=0.6); M_LAND = paintm('land', (0.35, 0.55, 0.22)); M_LAND2 = paintm('land2', (0.3, 0.7, 0.2))
M_FALL = mat('fall', (0.4, 0.7, 0.95), 0.1, alpha=0.5, coat=0.5); M_FALL.blend_method = 'BLEND'
M_SAIL = noisy(mat('sail', (0.88, 0.84, 0.72), 0.85), 10.0, 0.08); M_IRON = mat('iron', (0.15, 0.15, 0.16), 0.4, 0.8)
M_PUMP = paintm('pump', (0.95, 0.45, 0.05)); M_STEM = paintm('stem', (0.25, 0.35, 0.1)); M_FIRE = emis('fire', (1.0, 0.6, 0.15), 6.0)
M_GERM = paintm('germ', (0.25, 0.6, 0.15))
M_SUN = emis('sun', (1.0, 0.85, 0.4), 6.0); M_RAY = emis('ray', (1.0, 0.85, 0.35), 3.5); M_WELLG = emis('wellg', (1.0, 0.9, 0.5), 5.0)
M_EDISK = noisy(mat('edisk', (0.15, 0.32, 0.55), 0.6), 4.0, 0.25); M_ERIM = noisy(mat('erim', (0.72, 0.62, 0.42), 0.8), 12.0, 0.15)
M_RING = emis('ringred', (1.0, 0.05, 0.03), 3.0); M_GOLDL = emis('goldl', (1.0, 0.75, 0.2), 3.0)
M_PARCH = noisy(mat('parch', (0.82, 0.72, 0.52), 0.85), 6.0, 0.15); M_BOOKC = noisy(mat('bookc', (0.35, 0.06, 0.05), 0.6, coat=0.2), 30.0, 0.1)
M_BOOT = mat('boot', (0.05, 0.035, 0.025), 0.4, coat=0.4)
M_GLOVE = mat('glove', (0.1, 0.07, 0.05), 0.5, coat=0.2)
M_CAPE = mat('cape', (0.025, 0.022, 0.025), 0.5)


def ring(name, parent, loc, r, th, m, rot=(R(90), 0, 0)):
    o = lathe(name, [(r - th, -th / 2), (r + th, -th / 2), (r + th, th / 2), (r - th, th / 2), (r - th, -th / 2)], 48, m, parent, loc=loc)
    o.rotation_euler = rot; return o


def plate(name, x, y, z, body, w=0.5, size=0.03):
    box(name, (w, 0.012, 0.075), (x, y, z), M_GILT, bv=0.003, parent=HALL)
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, HALL, extrude=0.001)


def pedestal(name, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, HALL, loc=(x, y, 0))
    return h


def wall_text(name, x, z, body, size, m, parent=None):
    return text3d(name, body, size, (x, 5.32, z), (R(90), 0, 0), m, parent or HALL, extrude=0.003)


XS = 3.6
# ================================================================ exhibit 0: the 1492 globe spins in its case (x = 0)
X0, Y0 = 0.0, 4.1
box('ped0', (0.8, 0.7, 0.7), (X0, Y0, 0.35), M_WOODDK, bv=0.012, parent=HALL)
box('vel0', (0.72, 0.62, 0.03), (X0, Y0, 0.715), M_VELVET, parent=HALL)
box('case0', (0.76, 0.66, 1.0), (X0, Y0, 1.23), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case0p{sx}{sy}', (0.025, 0.025, 1.0), (X0 + 0.38 * sx, Y0 + 0.33 * sy, 1.23), M_GILT, parent=HALL)
box('case0t', (0.8, 0.7, 0.03), (X0, Y0, 1.74), M_GILT, parent=HALL)
G0 = globe('g0', HALL, (X0, Y0, 0.73), 1.15)
plate('pl0', X0, Y0 - 0.356, 0.55, 'GLOBE, 1492', 0.42, 0.032)
Y14920 = hide(wall_sign('sg0', X0, 2.55, '1492', 1.0, 0.36, 0.2))
track_spot('e0', X0, (X0, Y0, 1.3), 900, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.4, Y0 - 1.9, 2.2), (X0, Y0, 1.3), 120, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: the school book myth - a flat Earth; MYTH (x = 3.6)
X1, Y1 = XS, 4.1
TOP1 = table('tab1', X1, Y1, 1.4, 0.8)
BK1 = empty('bk1', HALL, loc=(X1 - 0.33, Y1 + 0.05, TOP1 + 0.02)); BK1.rotation_euler = (R(18), 0, 0); BK1.scale = (1.8, 1.8, 1.8)
box('bk1sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK1)
for s_ in (-1, 1):
    box(f'bk1c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_RED, bv=0.003, parent=BK1)
    box(f'bk1p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PAPER, parent=BK1)
text3d('bk1t', 'SCHOOL\nHISTORY', 0.022, (-0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
for k in range(5): box(f'bk1la{k}', (0.14, 0.006, 0.001), (-0.1, -0.02 - 0.02 * k, 0.029), M_GREY, parent=BK1)
text3d('bk1u', 'THEY THOUGHT\nTHE EARTH\nWAS FLAT!', 0.016, (0.1, 0.04, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
FE1 = flat_earth('fe1', HALL, (X1 + 0.22, Y1 + 0.05, TOP1 + 0.28), 0.5); hide(FE1)
prim('cylinder', 'fe1s', M_BRASS, HALL, loc=(X1 + 0.22, Y1 - 0.02, TOP1 + 0.03), vertices=16, radius=0.012, depth=0.06)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.034, (0.1, -0.06, 0.034), (0, 0, 0), M_STAMP, BK1, rz=R(14))
XM1 = empty('xm1', HALL, loc=(X1 + 0.22, Y1 - 0.28, TOP1 + 0.3))
for sg in (-1, 1): box(f'xm1{sg}', (0.04, 0.02, 0.6), (0, 0, 0), M_STAMP, bv=0.008, rot=(0, R(40 * sg), 0), parent=XM1)
hide(XM1)
wall_sign('sg1', X1, 2.0, 'OLD SCHOOL BOOK', 1.5, 0.32, 0.14)
track_spot('e1', X1, (X1, Y1, 1.0), 1000, ang=44)

# ================================================================ exhibit 2: smart people knew it was round long before (x = 7.2)
X2, Y2 = 2 * XS, 4.1
TOP2 = pedestal('ped2', X2 - 0.35, Y2, 1.0, 0.3)
AR2, CG2 = armillary('ar2', HALL, (X2 - 0.35, Y2, TOP2), 1.7)
MS2 = empty('ms2', HALL, loc=(X2 + 0.5, 5.33, 1.6))
box('ms2p', (0.8, 0.02, 1.0), (0, 0, 0), M_PARCH, parent=MS2); box('ms2f', (0.86, 0.016, 1.06), (0, 0.008, 0), M_WOODDK, bv=0.006, parent=MS2)
prim('cylinder', 'ms2e', M_GLOBE, MS2, loc=(0, -0.02, 0.08), rot=(R(90), 0, 0), vertices=48, radius=0.26, depth=0.01)
ring('ms2r', MS2, (0, -0.026, 0.08), 0.26, 0.008, M_INK)
for k in range(3): box(f'ms2l{k}', (0.5, 0.004, 0.012), (0, -0.012, -0.28 - 0.05 * k), M_INK, parent=MS2)
hide(MS2)
RD2 = hide(wall_sign('sg2', X2, 2.55, 'ROUND!', 1.2, 0.36, 0.2))
track_spot('e2', X2, (X2, Y2, 1.4), 1000, ang=46)

# ================================================================ exhibits 3: Eratosthenes - the well, the stick, the angle, the size (x = 10.8)
X3, Y3 = 3 * XS, 4.1
EC = Vector((X3 - 0.15, 5.3, 1.25)); ER = 0.72; AA = R(-27)                 # the wall Earth: centre, radius; Alexandria's angle from the top
ED3 = empty('ed3', HALL, loc=tuple(EC))
prim('cylinder', 'ed3d', M_EDISK, ED3, loc=(0, 0, 0), rot=(R(90), 0, 0), vertices=96, radius=ER, depth=0.03)
ring('ed3r', ED3, (0, -0.017, 0), ER, 0.02, M_ERIM)
for k, (x_, z_, r_) in enumerate(((-0.25, 0.3, 0.2), (0.2, 0.1, 0.25), (-0.1, -0.35, 0.18), (0.35, -0.3, 0.12))):
    prim('cylinder', f'ed3l{k}', M_LAND, ED3, loc=(x_, -0.018, z_), rot=(R(90), 0, 0), vertices=24, radius=r_, depth=0.006).scale = (1.0, 0.75, 1.0)
def rim(a_, h=0.0): return Vector((math.sin(a_) * (ER + h), -0.04, math.cos(a_) * (ER + h)))
WL3 = empty('wl3', ED3, loc=tuple(rim(0.0)))                                 # Syene's well at the top
lathe('wl3s', [(0.03, 0.0), (0.05, 0.0), (0.05, 0.06), (0.03, 0.06)], 24, M_STONE, WL3).rotation_euler = (R(90), 0, 0)
WG3 = prim('cylinder', 'wl3g', M_WELLG, WL3, loc=(0, 0, 0.005), rot=(R(90), 0, 0), vertices=20, radius=0.03, depth=0.004); WG3.scale = (1e-4,) * 3
text3d('wl3t', 'SYENE', 0.045, tuple(rim(0.0, 0.16) + Vector((0.0, 0, 0))), (R(90), 0, 0), M_INK, ED3, extrude=0.002)
SK3 = empty('sk3', ED3, loc=tuple(rim(AA))); SK3.rotation_euler = (0, AA, 0)    # Alexandria's stick, standing out along the rim
tube('sk3s', [(0, 0, 0), (0, 0, 0.16)], 0.008, M_WOODDK, SK3, seg=8)
SH3 = box('sk3h', (0.075, 0.01, 0.012), (-0.04, 0, 0.004), M_HOLE, parent=SK3); SH3.scale = (1e-4, 1, 1)
text3d('sk3t', 'ALEXANDRIA', 0.04, tuple(rim(AA, 0.3) + Vector((-0.05, 0, 0))), (R(90), 0, 0), M_INK, ED3, extrude=0.002)
SUN3 = prim('uv_sphere', 'sun3', M_SUN, HALL, loc=(EC.x + 0.1, 5.25, 2.75), segments=24, ring_count=14, radius=0.12); hide(SUN3)
RAYS3 = []
for k, a_ in enumerate((0.0, AA, R(-12), R(12))):
    p_ = EC + rim(a_)
    top = 2.7; o = tube(f'ray3{k}', [(0, 0, 0), (0, 0, -1)], 0.006, M_RAY, HALL, seg=6)
    o.location = (p_.x, 5.24, top); RAYS3.append((o, top - p_.z - (0.0 if k != 1 else -0.16 * math.cos(AA)))); o.scale = (1, 1, 1e-4)
ANG3 = empty('ang3', ED3, loc=tuple(rim(AA, 0.16)))
lathe('ang3a', [(0.07, -0.003), (0.08, -0.003), (0.08, 0.003), (0.07, 0.003)], 24, M_RING, ANG3).rotation_euler = (R(90), 0, 0)
text3d('ang3t', '7°', 0.07, (0.12, -0.01, 0.06), (R(90), 0, 0), M_RING, ANG3, extrude=0.002); hide(ANG3)
WED3 = empty('wed3', ED3, loc=(0, -0.05, 0))                                 # the slice between the cities, then swept all the way round
for a_ in (0.0, AA): box(f'wed3b{a_}', (0.012, 0.01, ER), (math.sin(a_) * ER / 2, 0, math.cos(a_) * ER / 2), M_GOLDL, rot=(0, a_, 0), parent=WED3)
hide(WED3)
SWP3 = empty('swp3', ED3, loc=(0, -0.055, 0)); box('swp3b', (0.014, 0.01, ER), (0, 0, ER / 2), M_GOLDL, parent=SWP3); hide(SWP3)
X503 = hide(text3d('x503', 'x 50', 0.16, (0.0, -0.06, -0.1), (R(90), 0, 0), M_GOLDL, ED3, extrude=0.003))
ERA3 = figure('era3', 'doctor', M_WHITE, (X3 + 0.75, Y3 - 0.1, 0.0), 6.5, rz=R(-30))
plate('pl3', X3 - 0.15, 5.31, 0.38, 'ERATOSTHENES, ANCIENT GREECE', 0.7, 0.026)
track_spot('e3', X3, (X3, 5.0, 1.6), 1100, ang=46)

# ================================================================ exhibit 4: not the shape - the size (x = 14.4)
X4, Y4 = 4 * XS, 4.1
TOPA4 = pedestal('ped4a', X4 - 0.42, Y4, 0.6, 0.24); TOPB4 = pedestal('ped4b', X4 + 0.42, Y4, 0.6, 0.28)
GA4 = globe('ga4', HALL, (X4 - 0.42, Y4, TOPA4 + 0.24), 0.9, stand=False)
GB4 = globe('gb4', HALL, (X4 + 0.42, Y4, TOPB4 + 0.4), 1.6, stand=False)
plate('pl4a', X4 - 0.42, Y4 - 0.25, 0.5, "COLUMBUS'S EARTH", 0.4, 0.024); plate('pl4b', X4 + 0.42, Y4 - 0.29, 0.5, 'REAL EARTH', 0.4, 0.026)
SH4 = hide(wall_sign('sg4a', X4, 2.35, 'SAME SHAPE', 1.4, 0.32, 0.15))
SZ4 = hide(wall_sign('sg4b', X4, 1.9, 'NOT THE SAME SIZE', 1.8, 0.3, 0.13))
track_spot('e4', X4, (X4, Y4, 1.2), 1000, ang=46)

# ================================================================ exhibit 5: he guessed Japan was 3,000 miles away - really 12,000 (x = 18.0)
X5, Y5 = 5 * XS, 4.1
MP5 = empty('mp5', HALL, loc=(X5 + 0.1, 5.33, 1.6))
box('mp5p', (1.7, 0.02, 1.1), (0, 0, 0), M_PARCH, parent=MP5); box('mp5f', (1.78, 0.016, 1.18), (0, 0.008, 0), M_WOODDK, bv=0.008, parent=MP5)
for k, (x_, z_, w_, h_) in enumerate(((-0.72, 0.12, 0.22, 0.45), (-0.74, -0.25, 0.18, 0.3))):
    prim('cylinder', f'mp5e{k}', M_LAND, MP5, loc=(x_, -0.014, z_), rot=(R(90), 0, 0), vertices=24, radius=1.0, depth=0.006).scale = (w_ / 2, h_ / 2, 1)
text3d('mp5s', 'SPAIN', 0.075, (-0.68, -0.02, 0.43), (R(90), 0, 0), M_INK, MP5, extrude=0.002)
JG5 = empty('jg5', MP5, loc=(-0.12, -0.018, 0.17))                           # where he thought Japan was
prim('cylinder', 'jg5l', M_LAND, JG5, loc=(0, 0, 0), rot=(R(90), 0, 0), vertices=20, radius=1.0, depth=0.006).scale = (0.05, 0.1, 1)
text3d('jg5t', 'JAPAN?', 0.075, (0, -0.004, 0.17), (R(90), 0, 0), M_STAMP, JG5, extrude=0.002); hide(JG5)
JR5 = empty('jr5', MP5, loc=(0.74, -0.018, 0.17))                            # where it really is
prim('cylinder', 'jr5l', M_LAND, JR5, loc=(0, 0, 0), rot=(R(90), 0, 0), vertices=20, radius=1.0, depth=0.006).scale = (0.05, 0.11, 1)
text3d('jr5t', 'JAPAN', 0.075, (-0.04, -0.004, 0.19), (R(90), 0, 0), M_INK, JR5, extrude=0.002); hide(JR5)
AG5 = empty('ag5', MP5, loc=(-0.6, -0.02, 0.17)); box('ag5b', (0.42, 0.006, 0.03), (0.21, 0, 0), M_STAMP, parent=AG5)
text3d('ag5t', '3,000 MILES', 0.075, (0.22, -0.004, -0.1), (R(90), 0, 0), M_STAMP, AG5, extrude=0.002); hide(AG5)
AR5 = empty('ar5', MP5, loc=(-0.6, -0.022, -0.1)); box('ar5b', (0.66, 0.006, 0.035), (0.33, 0, 0), M_GOLDL, parent=AR5)
AR5T = text3d('ar5t', '12,000 MILES', 0.085, (0.12, -0.026, -0.24), (R(90), 0, 0), M_GOLDL, MP5, extrude=0.002); hide(AR5T)
AR5.scale = (1e-4, 1, 1)
CO5 = figure('co5', 'man', M_COAT[0], (X5 - 0.78, Y5 + 0.4, 0.0), 7.5, rz=R(25))
plate('pl5', X5 - 0.78, Y5 + 0.1, 0.55, 'CHRISTOPHER COLUMBUS', 0.55, 0.026); box('pl5s', (0.04, 0.04, 0.5), (X5 - 0.78, Y5 + 0.12, 0.25), M_WOODDK, parent=HALL)
track_spot('e5', X5, (X5, 5.0, 1.5), 1100, ang=48)

# ================================================================ exhibit 6: his ships could not carry enough food and water (x = 21.6)
X6, Y6 = 6 * XS, 4.1
box('wt6b', (1.3, 0.9, 0.7), (X6 - 0.2, Y6, 0.35), M_WOODDK, bv=0.01, parent=HALL)
box('wt6w', (1.24, 0.84, 0.03), (X6 - 0.2, Y6, 0.71), M_SEA, parent=HALL)
SHP6 = ship('shp6', HALL, (X6 - 0.25, Y6, 0.72), 0.75, rz=R(-15))
BR6 = []
for k in range(6):
    bx = X6 + 0.66 + 0.12 * (k % 2) - 0.06; by = Y6 - 0.2 + 0.15 * (k // 2)
    BR6.append(barrel(f'br6{k}', HALL, (bx, by, 0.72), 0.95))
box('dk6', (0.4, 0.62, 0.72), (X6 + 0.66, Y6 - 0.05, 0.36), M_WOOD, bv=0.01, parent=HALL)
NE6 = empty('ne6', HALL, loc=(X6 + 0.62, Y6 - 0.45, 1.05)); STAMP6 = stamp_text('stamp6', 'NOT ENOUGH', 0.09, (0, 0, 0), (R(90), 0, 0), M_STAMP, NE6, rz=R(-8)); hide(STAMP6)
FD6 = hide(wall_sign('sg6a', X6 + 0.65, 1.65, 'FOOD + WATER', 1.2, 0.28, 0.12))
track_spot('e6', X6, (X6, Y6, 0.9), 1000, ang=46)

# ================================================================ exhibit 7: the empty ocean - saved by a land Europe did not know (x = 25.2)
X7, Y7 = 7 * XS, 4.1
TOP7 = pedestal('ped7', X7, Y7, 0.85, 0.35)
G7 = globe('g7', HALL, (X7, Y7, TOP7 + 0.6), 2.2, m=M_GLOBEO, stand=False)
LD7 = empty('ld7', G7['spin'], loc=(0.245, 0.0, 0.02)); LD7.rotation_euler = (0, R(90), 0)
for k, (dy, dz, r_) in enumerate(((0.0, 0.07, 0.07), (0.02, -0.05, 0.05), (-0.03, 0.0, 0.05))):
    prim('uv_sphere', f'ld7{k}', M_LAND2, LD7, loc=(dz, dy, 0.0), segments=16, ring_count=10, radius=1.0, scale=(r_, r_ * 0.7, 0.012))
hide(LD7)
AM7 = hide(wall_sign('sg7', X7, 2.55, 'AMERICA', 1.2, 0.34, 0.17))
OC7 = hide(wall_sign('sg7b', X7, 2.55, 'NOTHING BUT OCEAN', 1.8, 0.34, 0.14))
track_spot('e7', X7, (X7, Y7, 1.4), 1000, ang=42)

# ================================================================ exhibit 8: the twist - a book from 1828 (x = 28.8)
X8, Y8 = 8 * XS, 4.1
lathe('lec8', [(0.0, 0.0), (0.22, 0.0), (0.22, 0.04), (0.06, 0.06), (0.05, 0.95), (0.0, 0.95)], 28, M_WOODDK, HALL, loc=(X8, Y8, 0))
LT8 = empty('lt8', HALL, loc=(X8, Y8, 0.98)); LT8.rotation_euler = (R(22), 0, 0)
box('lt8b', (0.6, 0.42, 0.04), (0, 0, 0), M_WOODDK, bv=0.01, parent=LT8)
BK8 = empty('bk8', LT8, loc=(0, 0, 0.03)); BK8.scale = (1.9, 1.9, 1.9)
box('bk8l', (0.13, 0.19, 0.03), (-0.065, 0, 0.015), M_BOOKC, bv=0.004, parent=BK8)
CV8 = empty('cv8', BK8, loc=(0, 0, 0.03))                                    # the front cover: rotation y < 0 opens it to the left
box('cv8b', (0.13, 0.19, 0.008), (0.065, 0, 0.004), M_BOOKC, bv=0.003, parent=CV8)
text3d('cv8t', 'THE LIFE\nAND VOYAGES\nOF COLUMBUS', 0.011, (0.065, 0.035, 0.0085), (0, 0, 0), M_GILT, CV8, extrude=0.0005)
text3d('cv8w', 'W. IRVING', 0.009, (0.065, -0.05, 0.0085), (0, 0, 0), M_GILT, CV8, extrude=0.0005)
box('bk8r', (0.13, 0.19, 0.03), (0.065, 0, 0.015), M_BOOKC, bv=0.004, parent=BK8); hide(BK8)
PG8 = box('pg8', (0.12, 0.18, 0.002), (0.065, 0, 0.031), M_PAPER, parent=BK8)
text3d('pg8t', 'THEY SAID\nTHE EARTH\nWAS FLAT...', 0.01, (0.065, 0.02, 0.033), (0, 0, 0), M_INK, BK8, extrude=0.0004)
Y18288 = hide(wall_sign('sg8', X8, 2.2, '1828', 1.0, 0.36, 0.2))
track_spot('e8', X8, (X8, Y8, 1.1), 1000, ang=40)

# ================================================================ exhibit 9: Washington Irving made it up - and wrote the Headless Horseman (x = 32.4)
X9, Y9 = 9 * XS, 4.1
TOP9 = table('tab9', X9 - 0.35, Y9, 1.0, 0.65)
IR9 = figure('ir9', 'man', M_COAT[2], (X9 - 0.45, Y9 + 0.42, 0.0), 10.0, rz=R(-8))
PP9 = box('pp9', (0.34, 0.24, 0.005), (X9 - 0.35, Y9 - 0.08, TOP9 + 0.003), M_PAPER, parent=HALL)
for k in range(4): box(f'pp9l{k}', (0.24, 0.006, 0.001), (X9 - 0.35, Y9 - 0.04 - 0.03 * k, TOP9 + 0.006), M_INK, parent=HALL)
QU9 = empty('qu9', HALL, loc=(X9 - 0.15, Y9 - 0.12, TOP9 + 0.02))
tube('qu9s', [(0, 0, 0), (0.04, 0.05, 0.2)], 0.004, M_WHITE, QU9, seg=6)
prim('uv_sphere', 'qu9f', M_WHITE, QU9, loc=(0.03, 0.04, 0.16), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
STAMP9 = stamp_text('stamp9', 'MADE UP', 0.07, (X9 - 0.35, Y9 - 0.1, TOP9 + 0.02), (0, 0, 0), M_STAMP, HALL, rz=R(10)); hide(STAMP9)
plate('pl9', X9 - 0.35, Y9 - 0.34, 0.68, 'WASHINGTON IRVING', 0.5, 0.03)
HH9 = empty('hh9', HALL, loc=(X9 + 0.62, Y9 + 0.05, 0.0)); HH9.rotation_euler = (0, 0, R(-20))     # the Headless Horseman: a cape, no head, a pumpkin held high
for sx in (-1, 1):
    prim('cylinder', f'hh9bt{sx}', M_BOOT, HH9, loc=(0.1 * sx, 0, 0.2), vertices=14, radius=0.055, depth=0.4)
    tube(f'hh9lg{sx}', [(0.1 * sx, 0, 0.38), (0.11 * sx, 0, 0.8)], 0.07, M_CAPE, HH9, seg=12)
lathe('hh9c', [(0.0, 0.75), (0.22, 0.75), (0.2, 1.0), (0.21, 1.3), (0.16, 1.42), (0.0, 1.44)], 28, M_CAPE, HH9).scale = (1, 0.7, 1)
box('hh9sh', (0.56, 0.24, 0.1), (0, 0, 1.38), M_CAPE, bv=0.05, parent=HH9)
lathe('hh9k', [(0.07, 1.42), (0.1, 1.43), (0.12, 1.58), (0.105, 1.58), (0.08, 1.45)], 24, M_CAPE, HH9)
prim('cylinder', 'hh9n', M_HOLE, HH9, loc=(0, 0, 1.47), vertices=20, radius=0.075, depth=0.01)
cp9 = box('hh9cp', (0.62, 0.03, 1.25), (0, 0.16, 0.8), M_CAPE, bv=0.01, rot=(R(-8), 0, 0), parent=HH9)
for k in range(5): box(f'hh9cpf{k}', (0.05, 0.05, 1.2), (-0.26 + 0.13 * k, 0.17 + 0.012 * (k % 2), 0.78), M_CAPE, bv=0.02, rot=(R(-8), 0, 0), parent=HH9)
tube('hh9al', [(-0.27, 0, 1.36), (-0.3, -0.05, 1.08), (-0.26, -0.12, 0.86)], 0.055, M_CAPE, HH9, seg=12)
prim('uv_sphere', 'hh9gl', M_GLOVE, HH9, loc=(-0.26, -0.14, 0.82), segments=12, ring_count=8, radius=0.05)
tube('hh9a', [(0.27, 0, 1.36), (0.36, -0.06, 1.55), (0.38, -0.12, 1.74)], 0.055, M_CAPE, HH9, seg=12)
prim('uv_sphere', 'hh9gr', M_GLOVE, HH9, loc=(0.38, -0.13, 1.77), segments=12, ring_count=8, radius=0.05)
JK9 = jack('jk9', HH9, (0.38, -0.15, 1.88), 1.1)
hide(HH9)
HHS9 = hide(wall_sign('sg9', X9 + 0.55, 2.55, 'THE HEADLESS HORSEMAN', 2.0, 0.34, 0.13))
track_spot('e9', X9, (X9, Y9, 1.2), 1000, ang=48)
