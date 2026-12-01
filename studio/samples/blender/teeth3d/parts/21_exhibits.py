
# ---------------------------------------------------------------- materials for the teeth story
M_TOOTH = noisy(mat('tooth', (0.86, 0.83, 0.74), 0.3, coat=0.35), 30.0, 0.05)
M_IVORY = noisy(mat('ivory', (0.8, 0.74, 0.6), 0.35, coat=0.3), 20.0, 0.08)
M_HIPPO = noisy(mat('hippo', (0.36, 0.33, 0.34), 0.55, coat=0.15), 12.0, 0.12)
M_EYEW = mat('eyew', (0.85, 0.84, 0.8), 0.3, coat=0.3); M_IRIS = mat('iris', (0.12, 0.16, 0.22), 0.2, coat=0.6)
M_LIP = paintm('lip', (0.62, 0.32, 0.3))
M_BOTGL = mat('botgl', (0.02, 0.06, 0.03), 0.08, coat=0.8)
M_WINE = mat('wine', (0.32, 0.06, 0.02), 0.1, coat=0.6)
M_WGLASS = mat('wglass', (0.9, 0.95, 0.95), 0.03, alpha=0.18, coat=0.4); M_WGLASS.blend_method = 'BLEND'
M_JARG = mat('jarg', (0.85, 0.92, 0.9), 0.05, alpha=0.2, coat=0.4); M_JARG.blend_method = 'BLEND'
M_BILL = noisy(mat('bill', (0.62, 0.68, 0.55), 0.8), 6.0, 0.06); M_BILLINK = mat('billink', (0.05, 0.16, 0.09), 0.6)
M_COATB = noisy(mat('coatb', (0.035, 0.035, 0.04), 0.7), 30.0, 0.15); M_BROW = paintm('brow', (0.55, 0.53, 0.5)); M_BILLL = mat('billl', (0.4, 0.52, 0.4), 0.7)
M_CANVAS = noisy(mat('canvas', (0.16, 0.1, 0.06), 0.85), 8.0, 0.25)
M_RING = emis('ringred', (1.0, 0.05, 0.03), 3.0); M_GLINT = emis('glint', (1.0, 0.8, 0.4), 4.0)


def val_node(nt, v=0.0):
    n_ = nt.nodes.new('ShaderNodeValue'); n_.outputs[0].default_value = v; return n_


def grain_mat(name, c_light, c_dark, scale=9.0):
    """wood: wavy bands"""
    m = mat(name, c_light, 0.55, coat=0.2); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 7.0; wv.inputs['Detail'].default_value = 3.0
    nt.links.new(coord(nt, 'Object'), wv.inputs['Vector'])
    nt.links.new(mixc(nt, ramp_v(nt, wv.outputs['Fac'], 0.3, 0.9), c_light, c_dark), b.inputs['Base Color']); return m


M_WOODT = grain_mat('woodt', (0.45, 0.28, 0.13), (0.2, 0.1, 0.04))
# the stained ivory: STAIN_V 0..1 browns it, CRACK_V 0..1 draws the dark hairline cracks that look like wood grain
M_STAINT = mat('staint', (0.86, 0.83, 0.74), 0.32, coat=0.35); _nt = M_STAINT.node_tree; _b = _nt.nodes['Principled BSDF']
STAIN_V, CRACK_V = val_node(_nt), val_node(_nt)
_wv = _nt.nodes.new('ShaderNodeTexWave'); _wv.inputs['Scale'].default_value = 7.0; _wv.inputs['Distortion'].default_value = 9.0; _wv.inputs['Detail'].default_value = 4.0
_nt.links.new(coord(_nt, 'Object'), _wv.inputs['Vector'])
_lines = ramp_v(_nt, _wv.outputs['Fac'], 0.8, 0.97)
_c = mixc(_nt, STAIN_V.outputs[0], (0.86, 0.83, 0.74), (0.5, 0.33, 0.16))
_c = mixc(_nt, math_(_nt, 'MULTIPLY', _lines, CRACK_V.outputs[0]), _c, (0.12, 0.06, 0.025))
_nt.links.new(_c, _b.inputs['Base Color'])
# the gums: pink, glowing raw red as GUM_V goes 0..1
M_GUM = mat('gum', (0.62, 0.3, 0.3), 0.4, coat=0.3); _nt = M_GUM.node_tree; _b = _nt.nodes['Principled BSDF']
GUM_V = val_node(_nt)
_b.inputs['Emission Color'].default_value = (1.0, 0.08, 0.04, 1); _nt.links.new(math_(_nt, 'MULTIPLY', GUM_V.outputs[0], 2.5), _b.inputs['Emission Strength'])
M_GUM2 = mat('gum2', (0.62, 0.3, 0.3), 0.4, coat=0.3)


def ring(name, parent, loc, r, th, m, rot=(R(90), 0, 0)):
    """a thin ring (a circle drawn round something), in the local x-z plane by default"""
    o = lathe(name, [(r - th, -th / 2), (r + th, -th / 2), (r + th, th / 2), (r - th, th / 2), (r - th, -th / 2)], 48, m, parent, loc=loc)
    o.rotation_euler = rot; return o


def plate(name, x, y, z, body, w=0.5, size=0.03):
    box(name, (w, 0.012, 0.075), (x, y, z), M_GILT, bv=0.003, parent=HALL)
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, HALL, extrude=0.001)


def pedestal(name, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, HALL, loc=(x, y, 0))
    return h


# ================================================================ exhibit 0: the false teeth snap shut in a glass case (x = 0)
X0, Y0 = 0.0, 4.1
box('ped0', (0.7, 0.6, 1.0), (X0, Y0, 0.5), M_WOODDK, bv=0.012, parent=HALL)
box('vel0', (0.62, 0.52, 0.03), (X0, Y0, 1.015), M_VELVET, parent=HALL)
box('case0', (0.64, 0.54, 0.46), (X0, Y0, 1.26), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case0p{sx}{sy}', (0.025, 0.025, 0.46), (X0 + 0.32 * sx, Y0 + 0.27 * sy, 1.26), M_GILT, parent=HALL)
box('case0t', (0.68, 0.58, 0.03), (X0, Y0, 1.5), M_GILT, parent=HALL)
TOP0 = 1.03
D0 = dentures('d0', HALL, (X0, Y0 - 0.02, TOP0 + 0.215 * 0.4), 0.4)
plate('pl0', X0, Y0 - 0.306, 0.88, "GEORGE WASHINGTON'S\nFALSE TEETH", 0.5, 0.026)
wall_sign('sg0', X0, 2.75, "WASHINGTON'S TEETH", 2.2, 0.42, 0.16)
track_spot('e0', X0, (X0, Y0, 1.1), 900, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.4, Y0 - 1.9, 2.2), (X0, Y0, 1.1), 120, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: the old school book says WOODEN TEETH; the wooden set; MYTH (x = 3.6)
X1, Y1 = 3.6, 4.1
TOP1 = table('tab1', X1, Y1, 1.25, 0.75)
BK1 = empty('bk1', HALL, loc=(X1 - 0.2, Y1 + 0.02, TOP1 + 0.02)); BK1.rotation_euler = (R(18), 0, 0); BK1.scale = (1.9, 1.9, 1.9)
box('bk1sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK1)
for s_ in (-1, 1):
    box(f'bk1c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_RED, bv=0.003, parent=BK1)
    box(f'bk1p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PAPER, parent=BK1)
text3d('bk1t', 'AMERICAN\nHISTORY', 0.022, (-0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
for k in range(5): box(f'bk1la{k}', (0.14, 0.006, 0.001), (-0.1, -0.02 - 0.02 * k, 0.029), M_GREY, parent=BK1)
text3d('bk1u', "WASHINGTON'S\nWOODEN TEETH", 0.017, (0.1, 0.07, 0.0295), (0, 0, 0), M_INK, BK1, extrude=0.0005)
for k in range(3): box(f'bk1lb{k}', (0.14, 0.006, 0.001), (0.1, -0.05 - 0.02 * k, 0.029), M_GREY, parent=BK1)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.034, (0.1, -0.035, 0.034), (0, 0, 0), M_STAMP, BK1, rz=R(14))
DW1 = dentures('dw1', HALL, (X1 + 0.33, Y1 - 0.06, TOP1 + 0.215 * 0.34), 0.34, mt=M_WOODT, mb=M_WOODT, springs=False, rz=R(-14))
set_open(DW1, 0.25); hide(DW1['root'])
XM1 = empty('xm1', HALL, loc=(X1 + 0.33, Y1 - 0.24, TOP1 + 0.15))
for sg in (-1, 1): box(f'xm1{sg}', (0.035, 0.02, 0.36), (0, 0, 0), M_STAMP, bv=0.008, rot=(0, R(40 * sg), 0), parent=XM1)
hide(XM1)
prim('uv_sphere', 'apple1', M_RED, HALL, loc=(X1 + 0.5, Y1 + 0.22, TOP1 + 0.045), segments=20, ring_count=12, radius=0.045)
tube('apple1s', [(X1 + 0.5, Y1 + 0.22, TOP1 + 0.085), (X1 + 0.505, Y1 + 0.22, TOP1 + 0.11)], 0.004, M_WOODDK, HALL, seg=6)
wall_sign('sg1', X1, 2.35, 'OLD SCHOOL BOOK', 1.6, 0.36, 0.15)
track_spot('e1', X1, (X1, Y1, 1.0), 1000, ang=44)

# ================================================================ exhibit 2: the teeth he lost, year by year, down to one (x = 7.2)
X2, Y2 = 7.2, 4.1
TOP2 = pedestal('ped2', X2 - 0.1, Y2, 0.95, 0.34)
D2 = dentures('d2', HALL, (X2 - 0.1, Y2 - 0.02, TOP2 + 0.215 * 0.5 + 0.03), 0.5, mb=M_GUM2, springs=False)
set_open(D2, 0.42)
KEEP2 = D2['teeth_up'][4]
GONE2 = [o for o in D2['teeth_up'] + D2['teeth_lo'] if o is not KEEP2]
random.Random(7).shuffle(GONE2)
GW2 = hide(figure('gw2', 'gw', M_HAT, (X2 + 0.42, Y2 - 0.12, 0.05), 6.0, rz=R(-20)))
box('gw2b', (0.36, 0.36, 0.05), (X2 + 0.42, Y2 - 0.12, 0.025), M_WOODDK, bv=0.008, parent=HALL)
YR2 = empty('yr2', HALL, loc=(X2 - 0.1, 5.37, 2.25))
box('yr2b', (1.0, 0.02, 0.42), (0, 0, 0), M_PLAQ, bv=0.006, parent=YR2); box('yr2f', (1.05, 0.016, 0.47), (0, 0.006, 0), M_GILT, bv=0.006, parent=YR2)
YEARS2 = [hide(text3d(f'yr2t{y_}', str(y_), 0.22, (0, -0.014, 0), (R(90), 0, 0), M_GILT, YR2, extrude=0.003)) for y_ in range(1756, 1790)]
hide(YR2)
AGE2 = hide(wall_sign('ag2', X2 - 0.1, 1.72, 'AGE 24', 0.8, 0.3, 0.14))
RING2 = empty('ring2', HALL); ring('ring2r', RING2, (0, 0, 0), 0.06, 0.006, M_GLINT); hide(RING2)
track_spot('e2', X2, (X2, Y2, 1.1), 950, ang=46)

# ================================================================ exhibit 3: the dentist's bench - a new set of hippo ivory and human teeth (x = 10.8)
X3, Y3 = 10.8, 4.1
TOP3 = table('tab3', X3, Y3, 1.4, 0.8)
GR3 = figure('gr3', 'doctor', M_COAT[2], (X3 - 0.05, Y3 + 0.22, TOP3), 3.4)
D3 = dentures('d3', HALL, (X3 - 0.05, Y3 - 0.12, TOP3 + 0.215 * 0.24), 0.24, rz=R(8)); set_open(D3, 0.3); hide(D3['root'])
HIP3 = hide(hippo('hip3', HALL, (X3 - 0.37, Y3 - 0.02, TOP3), 0.36, rz=R(-25)))
IV3 = hide(box('iv3', (0.12, 0.08, 0.07), (X3 - 0.27, Y3 - 0.2, TOP3 + 0.035), M_IVORY, bv=0.01, parent=HALL))
JAR3 = hide(jar('jar3', HALL, (X3 + 0.33, Y3 - 0.06, TOP3), 1.25))
for k in range(3): one_tooth(f'tl3{k}', HALL, (X3 + 0.2 + 0.05 * k, Y3 - 0.22, TOP3 + 0.002), M_TOOTH, 0.026, 0.022, 0.03, up=True, rz=R(40 * k)).rotation_euler = (R(90), 0, R(40 * k))
tent_card('tc3', (X3 + 0.12, Y3 - 0.3, TOP3), 'DR. JOHN GREENWOOD\nDENTIST', 0.017, M_INK, w=0.3, h=0.11)
track_spot('e3', X3, (X3, Y3, 1.0), 1000, ang=46)

# ================================================================ exhibit 4: the big model - gold springs push it open; the gums rubbed raw (x = 14.4)
X4, Y4 = 14.4, 4.1
TOP4 = pedestal('ped4', X4, Y4, 0.9, 0.42)
D4 = dentures('d4', HALL, (X4, Y4 - 0.02, TOP4 + 0.215 * 0.62), 0.62, mb=M_GUM)
GL4 = [hide(prim('uv_sphere', f'gl4{k}', M_GLINT, HALL, loc=(0, 0, 0), segments=10, ring_count=6, radius=0.02)) for k in range(2)]
wall_sign('sg4', X4, 2.3, 'GOLD SPRINGS', 1.5, 0.36, 0.15)
track_spot('e4', X4, (X4, Y4, 1.1), 950, ang=44)

# ================================================================ exhibit 5: 1796 - the last tooth, given to his dentist as a gift (x = 18.0)
X5, Y5 = 18.0, 4.1
TOP5 = table('tab5', X5, Y5, 1.0, 0.7)
GB5, LID5 = gift_box('gb5', HALL, (X5 - 0.02, Y5 - 0.05, TOP5), 2.0)
LID5.rotation_euler = (R(-105), 0, 0)
T5 = one_tooth('t5', HALL, (X5 - 0.02, Y5 - 0.08, TOP5 + 0.5), M_TOOTH, 0.1, 0.085, 0.11, up=False, roots=True); hide(T5)
TAG5 = empty('tag5', HALL, loc=(X5 + 0.3, Y5 - 0.2, TOP5 + 0.1)); box('tag5p', (0.22, 0.004, 0.09), (0, 0, 0), M_TAG, bv=0.005, parent=TAG5)
text3d('tag5t', 'FOR MY\nDENTIST', 0.024, (0, -0.004, 0), (R(90), 0, 0), M_INK, TAG5, extrude=0.0005); hide(TAG5)
tube('tag5s', [(X5 + 0.19, Y5 - 0.2, TOP5 + 0.12), (X5 + 0.1, Y5 - 0.12, TOP5 + 0.1)], 0.003, M_RED, HALL, seg=6)
Y5S = hide(wall_sign('sg5', X5, 2.1, '1796', 0.9, 0.36, 0.2))
track_spot('e5', X5, (X5, Y5, 1.0), 1000, ang=44)

# ================================================================ exhibit 6: Madeira pours; the ivory stains; dark cracks like wood grain (x = 21.6)
X6, Y6 = 21.6, 4.1
TOP6 = table('tab6', X6, Y6, 1.3, 0.75)
BT6, BM6 = bottle('bt6', HALL, (X6 - 0.42, Y6 - 0.05, TOP6), 1.4)
BT6_0 = Vector(BT6.location)
GL6, WP6 = wine_glass('gl6', HALL, (X6 - 0.12, Y6 - 0.1, TOP6), 1.3); WP6.scale = (1, 1, 1e-3)
POUR6 = tube('pour6', [(0, 0, 0), (0, 0, -1)], 0.008, M_WINE, HALL, seg=8); hide(POUR6)
box('stand6', (0.36, 0.3, 0.06), (X6 + 0.35, Y6 - 0.05, TOP6 + 0.03), M_VELVET, bv=0.01, parent=HALL)
D6 = dentures('d6', HALL, (X6 + 0.35, Y6 - 0.06, TOP6 + 0.06 + 0.215 * 0.34), 0.34, mt=M_STAINT, mb=M_STAINT, rz=R(-6)); set_open(D6, 0.22)
SG6 = hide(wall_sign('sg6', X6 - 0.3, 2.2, 'MADEIRA WINE', 1.5, 0.36, 0.15))
track_spot('e6', X6, (X6, Y6, 1.0), 1000, ang=46)

# ================================================================ exhibit 7: the twist - the bust; the teeth push his lips out (x = 25.2)
X7, Y7 = 25.2, 4.1
TOP7 = pedestal('ped7', X7, Y7, 1.0, 0.3)
BU7 = bust('bu7', HALL, (X7, Y7, TOP7), 1.15)
plate('pl7', X7, Y7 - 0.25, 0.85, 'GEORGE WASHINGTON', 0.45, 0.03)
track_spot('e7', X7, (X7, Y7, 1.5), 900, ang=36)
KEY7 = light_at('key7', 'AREA', (X7 - 1.0, Y7 - 1.6, 2.0), (X7, Y7, 1.5), 60, (1.0, 0.93, 0.85), 0.8); MUSEUM_LIGHTS.append((KEY7, 60))

# ================================================================ exhibit 8: 1796 - Gilbert Stuart paints him; the stiff mouth (x = 28.8)
X8, Y8 = 28.8, 4.1
BD8 = easel('eas8', X8 - 0.15, Y8, 0.78, 0.98, 1.35)
BD8.rotation_euler = (0, 0, 0); BD8.location.y = -0.11
for k_ in list(BD8.children):
    if k_.name == 'eas8_p': k_.data.materials[0] = M_CANVAS
box('eas8g', (0.9, 0.03, 1.1), (0, 0.012, 0), M_GILT, bv=0.02, parent=BD8)
BU8 = bust('bu8', BD8, (0, -0.012, -0.4), 1.05, fs=0.22)
RING8 = empty('ring8', BD8, loc=(0, -0.06, -0.4 + 0.435 * 1.05)); ring('ring8r', RING8, (0, 0, 0), 0.075, 0.006, M_RING); hide(RING8)
ST8 = figure('st8', 'doctor', M_COAT[1], (X8 + 0.55, Y8 - 0.15, 0.0), 6.5, rz=R(-50))
BR8 = empty('br8', HALL, loc=(X8 + 0.38, Y8 - 0.28, 0.98))
tube('br8h', [(0, 0, 0), (-0.16, 0.0, 0.08)], 0.008, M_WOOD, BR8, seg=8); prim('cone', 'br8t', M_HAT, BR8, loc=(-0.175, 0, 0.088), rot=(0, R(-63), 0), vertices=10, radius1=0.011, radius2=0.002, depth=0.04)
Y8S = hide(wall_sign('sg8', X8 - 0.15, 2.45, '1796', 0.9, 0.34, 0.2))
plate('pl8', X8 - 0.15, Y8 - 0.32, 0.4, 'GILBERT STUART, 1796', 0.48, 0.026)
track_spot('e8', X8, (X8, Y8, 1.3), 1000, ang=44)

# ================================================================ exhibit 9: the face on the one dollar bill (x = 32.4)
X9, Y9 = 32.4, 4.1
BILL9 = empty('bill9', HALL, loc=(X9, 5.33, 1.75))
box('bill9p', (2.3, 0.02, 0.98), (0, 0, 0), M_BILL, bv=0.005, parent=BILL9)
for zz, hh in ((0.45, 0.04), (-0.45, 0.04)): box(f'bill9bz{zz}', (2.22, 0.01, hh), (0, -0.012, zz), M_BILLINK, parent=BILL9)
for xx in (-1.09, 1.09): box(f'bill9bx{xx}', (0.04, 0.01, 0.94), (xx, -0.012, 0), M_BILLINK, parent=BILL9)
text3d('bill9a', 'THE UNITED STATES OF AMERICA', 0.085, (0, -0.014, 0.34), (R(90), 0, 0), M_BILLINK, BILL9, extrude=0.002)
for xx, zz in ((-0.92, 0.28), (0.92, 0.28), (-0.92, -0.3), (0.92, -0.3)): text3d(f'bill9n{xx}{zz}', '1', 0.2, (xx, -0.014, zz), (R(90), 0, 0), M_BILLINK, BILL9, extrude=0.003)
OV9 = empty('ov9', BILL9, loc=(0, -0.012, -0.02)); OV9.scale = (0.82, 1, 1.05)
ring('ov9r', OV9, (0, 0, 0), 0.3, 0.012, M_BILLINK)
lathe('ov9f', [(0.0, -0.002), (0.29, -0.002), (0.29, 0.002), (0.0, 0.002)], 48, M_BILL, OV9).rotation_euler = (R(90), 0, 0)
BU9 = bust('bu9', BILL9, (0, -0.016, -0.3), 0.72, mono=(M_BILLL, M_BILLINK), fs=0.12)
ONE9 = text3d('bill9o', 'ONE DOLLAR', 0.12, (0, -0.016, -0.37), (R(90), 0, 0), M_BILLINK, BILL9, extrude=0.003); hide(ONE9)
RING9 = empty('ring9', BILL9, loc=(0, -0.05, -0.3 + 0.435 * 0.72)); ring('ring9r', RING9, (0, 0, 0), 0.06, 0.006, M_RING); hide(RING9)
hide(BILL9)
track_spot('e9', X9, (X9, 5.0, 1.75), 1100, ang=44)

# ================================================================ exhibit 10: check your wallet (x = 36.0)
X10, Y10 = 36.0, 4.1
TOP10 = table('tab10', X10, Y10, 1.1, 0.7)
WL10, FL10 = wallet('wl10', HALL, (X10 - 0.3, Y10 - 0.02, TOP10), 1.6)
NOTE10 = empty('note10', HALL, loc=(X10 + 0.15, Y10 - 0.02, TOP10 + 0.04))
box('note10p', (0.36, 0.16, 0.004), (0, 0, 0), M_BILL, parent=NOTE10)
for sy in (-1, 1): box(f'note10b{sy}', (0.35, 0.006, 0.005), (0, 0.075 * sy, 0.0005), M_BILLINK, parent=NOTE10)
nov = ring('note10r', NOTE10, (0, 0, 0.003), 0.045, 0.003, M_BILLINK, rot=(0, 0, 0)); nov.scale = (0.8, 1.05, 1)
BU10 = bust('bu10', NOTE10, (0, -0.045, 0.003), 0.11, mono=(M_BILLL, M_BILLINK), fs=0.12); BU10['root'].rotation_euler = (R(-90), 0, 0)
NOTE10_0 = Vector(NOTE10.location); hide(NOTE10)
D10 = dentures('d10', HALL, (X10 + 0.27, Y10 - 0.04, TOP10 + 0.045 + 0.215 * 0.16), 0.16); hide(D10['root'])
plate('pl10', X10, Y10 - 0.36, 0.7, 'CHECK YOUR WALLET', 0.46, 0.03)
track_spot('e10', X10, (X10, Y10, 1.0), 1000, ang=44)
