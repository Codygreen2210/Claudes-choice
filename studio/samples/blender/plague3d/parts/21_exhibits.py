
# ---------------------------------------------------------------- materials for the plague story
M_LEATHB = noisy(mat('leathb', (0.075, 0.055, 0.04), 0.5, coat=0.25), 25.0, 0.18)
M_WAXC = noisy(mat('waxc', (0.035, 0.03, 0.028), 0.22, coat=0.7), 6.0, 0.12)
M_HATB = noisy(mat('hatb', (0.03, 0.028, 0.03), 0.6), 20.0, 0.15)
M_LENS = mat('lens', (0.08, 0.12, 0.1), 0.03, coat=1.0)
M_BOOT = mat('boot', (0.05, 0.035, 0.025), 0.4, coat=0.4); M_GLOVE = mat('glove', (0.1, 0.07, 0.05), 0.5, coat=0.2)
M_FLEA = mat('flea', (0.3, 0.12, 0.05), 0.3, coat=0.6)
M_GERM = paintm('germ', (0.25, 0.6, 0.15)); M_GERM2 = paintm('germ2', (0.85, 0.75, 0.15))
M_STINK = mat('stink', (0.55, 0.8, 0.25), 0.7, alpha=0.32); M_STINKL = paintm('stinkl', (0.3, 0.55, 0.1)); M_STINK.blend_method = 'BLEND'
M_SNAKE = noisy(mat('snake', (0.3, 0.35, 0.12), 0.45, coat=0.3), 60.0, 0.25)
M_CERAM = mat('ceram', (0.88, 0.86, 0.8), 0.2, coat=0.6); M_BLUEP = mat('bluep', (0.06, 0.15, 0.45), 0.25, coat=0.6)
M_BLANKET = noisy(mat('blanket', (0.45, 0.35, 0.22), 0.9), 30.0, 0.15)
M_POSTER = noisy(mat('poster', (0.18, 0.02, 0.02), 0.7), 5.0, 0.2); M_POSTXT = emis('postxt', (1.0, 0.85, 0.6), 1.5)
M_SEPIA = noisy(mat('sepia', (0.78, 0.68, 0.5), 0.85), 7.0, 0.12); M_SEPINK = mat('sepink', (0.2, 0.13, 0.07), 0.7)
M_PETAL = [paintm(f'petal{k}', c_) for k, c_ in enumerate(((0.75, 0.2, 0.3), (0.6, 0.3, 0.7), (0.95, 0.75, 0.2), (0.9, 0.5, 0.6), (0.4, 0.55, 0.2)))]
M_SPICE = paintm('spice', (0.4, 0.2, 0.08)); M_POWDER = mat('powder', (0.55, 0.45, 0.3), 0.9)
M_RING = emis('ringred', (1.0, 0.05, 0.03), 3.0); M_GLINT = emis('glint', (1.0, 0.8, 0.4), 4.0)
M_JARG = mat('jarg', (0.85, 0.92, 0.9), 0.05, alpha=0.2, coat=0.4); M_JARG.blend_method = 'BLEND'
M_WIGB = mat('hairb', (0.18, 0.11, 0.06), 0.7)
M_FLEUR = mat('fleur', (0.9, 0.72, 0.2), 0.3, 1.0); M_BANNER = noisy(mat('banner', (0.05, 0.1, 0.4), 0.8), 10.0, 0.15)


def ring(name, parent, loc, r, th, m, rot=(R(90), 0, 0)):
    """a thin ring, in the local x-z plane by default"""
    o = lathe(name, [(r - th, -th / 2), (r + th, -th / 2), (r + th, th / 2), (r - th, th / 2), (r - th, -th / 2)], 48, m, parent, loc=loc)
    o.rotation_euler = rot; return o


def plate(name, x, y, z, body, w=0.5, size=0.03):
    box(name, (w, 0.012, 0.075), (x, y, z), M_GILT, bv=0.003, parent=HALL)
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, HALL, extrude=0.001)


def pedestal(name, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, HALL, loc=(x, y, 0))
    return h


def head_stand(name, x, y, z, h=0.22):
    """a dark wooden head stand: a round base and a neck post"""
    prim('cylinder', name + '_b', M_WOODDK, HALL, loc=(x, y, z + 0.015), vertices=32, radius=0.12, depth=0.03)
    tube(name + '_n', [(x, y, z + 0.03), (x, y, z + h)], 0.035, M_WOODDK, HALL, seg=16)


def petals(name, parent, n, seed=0):
    """a heap of dried flowers and spices as little bits; returns their (object, rest location) list"""
    rr = random.Random(seed); out = []
    for k in range(n):
        if k % 4 == 3:
            o = prim('cylinder', f'{name}{k}', M_SPICE, parent, loc=(0, 0, 0), rot=(R(rr.uniform(0, 180)), R(rr.uniform(0, 180)), 0), vertices=8, radius=0.006, depth=0.05)
        else:
            o = prim('uv_sphere', f'{name}{k}', M_PETAL[k % 5], parent, loc=(0, 0, 0), segments=10, ring_count=6, radius=1.0, scale=(0.016, 0.012, 0.007))
            o.rotation_euler = (R(rr.uniform(0, 90)), R(rr.uniform(0, 90)), R(rr.uniform(0, 180)))
        out.append((o, Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.random()))))
    return out


XS = 3.4
# ================================================================ exhibit 0: the beak snaps open in a glass case; dried flowers spill (x = 0)
X0, Y0 = 0.0, 4.1
box('ped0', (0.7, 0.6, 1.0), (X0, Y0, 0.5), M_WOODDK, bv=0.012, parent=HALL)
box('vel0', (0.62, 0.52, 0.03), (X0, Y0, 1.015), M_VELVET, parent=HALL)
box('case0', (0.64, 0.54, 0.66), (X0, Y0, 1.36), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case0p{sx}{sy}', (0.025, 0.025, 0.66), (X0 + 0.32 * sx, Y0 + 0.27 * sy, 1.36), M_GILT, parent=HALL)
box('case0t', (0.68, 0.58, 0.03), (X0, Y0, 1.7), M_GILT, parent=HALL)
TOP0 = 1.03
head_stand('hs0', X0, Y0 + 0.08, TOP0, 0.2)
MK0 = plague_mask('mk0', HALL, (X0, Y0 + 0.08, TOP0 + 0.32), 1.15)
PET0 = petals('pt0', HALL, 26, 3)
plate('pl0', X0, Y0 - 0.306, 0.88, 'PLAGUE DOCTOR MASK', 0.5, 0.03)
wall_sign('sg0', X0, 2.7, 'THE PLAGUE DOCTOR', 2.2, 0.42, 0.16)
track_spot('e0', X0, (X0, Y0, 1.25), 900, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.4, Y0 - 1.9, 2.2), (X0, Y0, 1.25), 120, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: movies and games put it in the Black Death; MYTH (x = 3.4)
X1, Y1 = XS, 4.1
PO1 = empty('po1', HALL, loc=(X1 - 0.15, 5.33, 1.55))
box('po1b', (1.0, 0.02, 1.4), (0, 0, 0), M_POSTER, parent=PO1); box('po1f', (1.06, 0.016, 1.46), (0, 0.008, 0), M_GILT, bv=0.005, parent=PO1)
text3d('po1t', 'BLACK DEATH', 0.12, (0, -0.014, 0.52), (R(90), 0, 0), M_POSTXT, PO1, extrude=0.003)
text3d('po1y', '1347', 0.1, (0, -0.014, -0.58), (R(90), 0, 0), M_POSTXT, PO1, extrude=0.003)
PD1 = plague_doc('pd1', PO1, (0, -0.02, -0.5), 0.52, rz=0.0); PD1['root'].scale = (0.52, 0.06, 0.52)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.2, (0, -0.06, 0.0), (R(90), 0, 0), M_STAMP, PO1, rz=R(-12)); hide(STAMP1)
TOP1 = table('tab1', X1 + 0.15, Y1 - 0.25, 1.0, 0.55, 0.75)
GP1 = empty('gp1', HALL, loc=(X1 + 0.3, Y1 - 0.3, TOP1 + 0.03))
box('gp1b', (0.26, 0.11, 0.05), (0, 0, 0), M_HATB, bv=0.02, parent=GP1)
for sx in (-1, 1): prim('uv_sphere', f'gp1g{sx}', M_HATB, GP1, loc=(0.1 * sx, 0.035, -0.005), segments=14, ring_count=8, radius=1.0, scale=(0.055, 0.06, 0.035))
for k, c_ in enumerate((M_RED, M_PETAL[2], M_GERM, M_BLUEP)): prim('cylinder', f'gp1k{k}', c_, GP1, loc=(0.07 + 0.025 * (k % 2), -0.02 + 0.025 * (k // 2), 0.026), vertices=12, radius=0.011, depth=0.01)
prim('cylinder', 'gp1s', M_GREY, GP1, loc=(-0.07, -0.0, 0.03), vertices=12, radius=0.016, depth=0.02)
hide(GP1)
PC1 = empty('pc1', HALL, loc=(X1 - 0.05, Y1 - 0.2, TOP1))
lathe('pc1b', [(0.0, 0.0), (0.07, 0.0), (0.1, 0.22), (0.0, 0.22)], 24, M_STAMP, PC1)
for k in range(10): prim('uv_sphere', f'pc1p{k}', M_PETAL[2], PC1, loc=(0.06 * math.cos(2.4 * k) * ((k % 3) / 2.5), 0.06 * math.sin(2.4 * k) * ((k % 3) / 2.5), 0.23 + 0.02 * (k % 2)), segments=8, ring_count=6, radius=0.03)
hide(PC1)
track_spot('e1', X1, (X1, Y1, 1.3), 1000, ang=44)

# ================================================================ exhibit 2: 1347 ... almost 300 years ... 1619 (x = 6.8)
X2, Y2 = 2 * XS, 4.1
TL2 = empty('tl2', HALL, loc=(X2, 5.35, 1.55))
box('tl2b', (2.0, 0.02, 0.06), (0, 0, 0), M_GREY, parent=TL2)
for k in range(11): box(f'tl2t{k}', (0.012, 0.022, 0.12), (-1.0 + 0.2 * k, 0, 0), M_GREY, parent=TL2)
A2 = empty('a2', TL2, loc=(-0.9, -0.016, 0)); box('a2b', (1.0, 0.02, 0.07), (0.5, 0, 0), M_STAMP, parent=A2)
prim('cone', 'a2h', M_STAMP, A2, loc=(1.0, 0, 0), rot=(0, R(90), 0), vertices=3, radius1=0.09, radius2=0.0, depth=0.12)
L2A = text3d('tl2a', '1347', 0.16, (-0.9, -0.02, 0.24), (R(90), 0, 0), M_INK, TL2, extrude=0.003)
L2B = text3d('tl2c', '1619', 0.16, (0.9, -0.02, 0.24), (R(90), 0, 0), M_INK, TL2, extrude=0.003); hide(L2B)
Y3002 = text3d('tl2y', 'ALMOST 300 YEARS', 0.11, (0, -0.02, -0.25), (R(90), 0, 0), M_STAMP, TL2, extrude=0.003); hide(Y3002)
TOP2 = pedestal('ped2', X2 - 0.5, Y2 - 0.1, 1.0, 0.28)
SK2 = empty('sk2', HALL, loc=(X2 - 0.5, Y2 - 0.1, TOP2))
box('sk2b', (0.3, 0.2, 0.18), (0, 0, 0.09), M_WOODDK, bv=0.015, parent=SK2)                     # a little chest of the dead's coins? no - a tiny plague cart sign
text3d('sk2t', 'BLACK\nDEATH', 0.035, (0, -0.102, 0.09), (R(90), 0, 0), M_GILT, SK2, extrude=0.001)
head_stand('hs2', X2 + 0.5, Y2 - 0.1, 1.0 - 0.0, 0.2); pedestal('ped2b', X2 + 0.5, Y2 - 0.1, 1.0, 0.28)
MK2 = plague_mask('mk2', HALL, (X2 + 0.5, Y2 - 0.1, 1.32), 0.9); hide(MK2['root'])
track_spot('e2', X2, (X2, Y2, 1.4), 1000, ang=46)

# ================================================================ exhibit 3: 1619 - Charles de Lorme, doctor to the king of France (x = 10.2)
X3, Y3 = 3 * XS, 4.1
TOP3 = pedestal('ped3', X3, Y3 - 0.05, 0.3, 0.45)
PD3 = plague_doc('pd3', HALL, (X3, Y3 - 0.05, TOP3), 0.9)
BN3 = empty('bn3', HALL, loc=(X3 - 0.85, 5.32, 2.0))
box('bn3b', (0.6, 0.02, 1.1), (0, 0, 0), M_BANNER, parent=BN3)
for k, (fx, fz) in enumerate(((0, 0.3), (-0.15, -0.05), (0.15, -0.05), (0, -0.35))):
    for sx in (-1, 0, 1):
        prim('uv_sphere', f'bn3f{k}{sx}', M_FLEUR, BN3, loc=(fx + 0.035 * sx, -0.016, fz + (0.02 if sx == 0 else -0.005)), segments=10, ring_count=6, radius=1.0, scale=(0.018 if sx else 0.022, 0.006, 0.05 if sx == 0 else 0.035))
hide(BN3)
CR3 = empty('cr3', HALL, loc=(X3 + 0.75, Y3 - 0.3, 1.05))
lathe('cr3b', [(0.0, 0.0), (0.12, 0.0), (0.12, 0.06), (0.0, 0.06)], 32, M_FLEUR, CR3)
for k in range(6): prim('cone', f'cr3p{k}', M_FLEUR, CR3, loc=(0.11 * math.cos(k * math.pi / 3), 0.11 * math.sin(k * math.pi / 3), 0.1), vertices=8, radius1=0.025, radius2=0.004, depth=0.08)
prim('cylinder', 'cr3s', M_VELVET, HALL, loc=(X3 + 0.75, Y3 - 0.3, 0.5), vertices=24, radius=0.15, depth=1.0)
hide(CR3)
Y16193 = hide(wall_sign('sg3', X3, 2.55, 'PARIS, 1619', 1.4, 0.34, 0.16))
plate('pl3', X3, Y3 - 0.52, 0.22, 'CHARLES DE LORME', 0.5, 0.03)
track_spot('e3', X3, (X3, Y3, 1.3), 1000, ang=44)

# ================================================================ exhibit 4: bad air; the beak stuffed with flowers and spices (x = 13.6)
X4, Y4 = 4 * XS, 4.1
TOP4 = pedestal('ped4', X4 + 0.1, Y4, 0.9, 0.36)
head_stand('hs4', X4 + 0.15, Y4 + 0.12, TOP4, 0.16)
MK4 = plague_mask('mk4', HALL, (X4 + 0.15, Y4 + 0.12, TOP4 + 0.42), 1.9, hat=False)
PET4 = petals('pt4', HALL, 34, 7)
SK4 = stink('sk4', HALL, (X4 - 0.55, Y4 - 0.15, 1.35), 1.0); hide(SK4)
wall_sign('sg4', X4, 2.45, 'BAD AIR?', 1.3, 0.34, 0.16)
track_spot('e4', X4, (X4, Y4, 1.2), 950, ang=44)

# ================================================================ exhibit 5: a mix of more than 55 things, even powdered snake (x = 17.0)
X5, Y5 = 5 * XS, 4.1
TOP5 = table('tab5', X5, Y5, 1.1, 0.65)
JR5, LD5 = apothecary_jar('jr5', HALL, (X5 - 0.18, Y5 + 0.02, TOP5), 1.35)
TG5 = empty('tg5', HALL, loc=(X5 - 0.18, Y5 - 0.2, TOP5 + 0.6)); box('tg5b', (0.24, 0.01, 0.13), (0, 0, 0), M_TAG, bv=0.01, parent=TG5)
text3d('tg5t', '55+', 0.08, (0, -0.007, 0), (R(90), 0, 0), M_STAMP, TG5, extrude=0.002); hide(TG5)
SN5 = hide(snake('sn5', HALL, (X5 + 0.28, Y5 - 0.05, TOP5), 1.1))
MO5 = empty('mo5', HALL, loc=(X5 + 0.25, Y5 - 0.24, TOP5))
lathe('mo5b', [(0.0, 0.0), (0.07, 0.0), (0.09, 0.05), (0.085, 0.09), (0.07, 0.09), (0.06, 0.03), (0.0, 0.025)], 28, M_MARBLE, MO5)
lathe('mo5p', [(0.0, 0.0), (0.062, 0.0), (0.0, 0.04)], 24, M_POWDER, MO5, loc=(0, 0, 0.03))
tube('mo5s', [(0.02, 0.0, 0.04), (0.06, 0.03, 0.17)], 0.014, M_MARBLE, MO5, seg=10)
hide(MO5)
JARS5 = []
for k, (dx, c_) in enumerate(((-0.45, M_SPICE), (0.05, M_PETAL[1]), (0.45, M_PETAL[4]))):
    j = empty(f'sj5{k}', HALL, loc=(X5 + dx, Y5 + 0.22, TOP5))
    lathe(f'sj5g{k}', [(0.0, 0.0), (0.04, 0.0), (0.04, 0.1), (0.03, 0.12), (0.0, 0.12)], 20, M_JARG, j)
    lathe(f'sj5c{k}', [(0.0, 0.0), (0.036, 0.0), (0.036, 0.07), (0.0, 0.07)], 20, c_, j, loc=(0, 0, 0.005))
    JARS5.append(j)
track_spot('e5', X5, (X5, Y5, 1.0), 1000, ang=44)

# ================================================================ exhibit 6: waxed coat, gloves, boots; the stick, so he never touched the sick (x = 20.4)
X6, Y6 = 6 * XS, 4.1
PD6 = plague_doc('pd6', HALL, (X6 - 0.35, Y6 - 0.05, 0.0), 0.95, rz=R(35))
BD6, HD6 = bed('bd6', HALL, (X6 + 0.5, Y6 + 0.2, 0.0), 0.7)
GL6 = [hide(ring(f'gl6r{k}', HALL, (0, 0, 0), 0.09, 0.006, M_GLINT)) for k in range(3)]
track_spot('e6', X6, (X6, Y6, 1.0), 1000, ang=48)

# ================================================================ exhibit 7: fleas and germs, not bad smells; the waxed coat kept a few fleas off (x = 23.8)
X7, Y7 = 7 * XS, 4.1
TOP7 = pedestal('ped7', X7 - 0.45, Y7, 0.85, 0.36)
FL7 = flea('fl7', HALL, (X7 - 0.45, Y7, TOP7), 0.55, rz=R(25))
GM7 = [hide(germ(f'gm7{k}', HALL, (X7 - 0.75 + 0.3 * k, Y7 - 0.35, 1.45 + 0.12 * (k % 2)), 1.0)) for k in range(3)]
SK7 = stink('sk7', HALL, (X7 - 0.15, Y7 - 0.3, 1.75), 0.8); hide(SK7)
XM7 = empty('xm7', HALL, loc=(X7 - 0.15, Y7 - 0.5, 1.75))
for sg in (-1, 1): box(f'xm7{sg}', (0.04, 0.02, 0.5), (0, 0, 0), M_STAMP, bv=0.008, rot=(0, R(40 * sg), 0), parent=XM7)
hide(XM7)
MQ7 = plague_doc('pd7', HALL, (X7 + 0.55, Y7 + 0.05, 0.0), 0.92, rz=R(-15), stick=False)['root']
FLS7 = [prim('uv_sphere', f'fs7{k}', M_FLEA, HALL, loc=(0, 0, 0), segments=10, ring_count=6, radius=1.0, scale=(0.012, 0.018, 0.012)) for k in range(6)]
wall_sign('sg7', X7, 2.5, 'FLEAS + GERMS', 1.6, 0.34, 0.16)
track_spot('e7', X7, (X7, Y7, 1.2), 1000, ang=46)

# ================================================================ exhibit 8: the twist - the famous picture was a joke (x = 27.2)
X8, Y8 = 8 * XS, 4.1
EN8 = empty('en8', HALL, loc=(X8, 5.33, 1.65))
box('en8p', (1.0, 0.02, 1.35), (0, 0, 0), M_SEPIA, parent=EN8); box('en8f', (1.1, 0.016, 1.45), (0, 0.008, 0), M_WOODDK, bv=0.008, parent=EN8)
text3d('en8t', 'Der Doctor Schnabel von Rom', 0.06, (0, -0.014, 0.58), (R(90), 0, 0), M_SEPINK, EN8, extrude=0.002)
PD8 = plague_doc('pd8', EN8, (0, -0.02, -0.6), 0.6, coat=M_SEPINK); PD8['root'].scale = (0.6, 0.05, 0.6)
for k in range(4): box(f'en8l{k}', (0.32, 0.004, 0.012), (0.3 * (1 if k % 2 else -1), -0.012, -0.45 + 0.05 * (k // 2)), M_SEPINK, parent=EN8)
STAMP8 = stamp_text('stamp8', 'JOKE', 0.22, (0, -0.07, 0.1), (R(90), 0, 0), M_STAMP, EN8, rz=R(10)); hide(STAMP8)
plate('pl8', X8, 5.31, 0.82, 'ROME, 1656', 0.4, 0.03)
track_spot('e8', X8, (X8, 5.0, 1.6), 1100, ang=40)

# ================================================================ exhibit 9: 1656 - Paul Furst makes fun of doctors; the poem; money from the dead (x = 30.6)
X9, Y9 = 9 * XS, 4.1
TOP9 = table('tab9', X9 + 0.1, Y9, 1.2, 0.7)
FU9 = figure('fu9', 'man', M_COAT[1], (X9 - 0.3, Y9 + 0.48, 0.0), 10.5, rz=R(-10))
PP9 = empty('pp9', HALL, loc=(X9 + 0.05, Y9 - 0.05, TOP9 + 0.01)); box('pp9b', (0.5, 0.36, 0.006), (0, 0, 0), M_SEPIA, parent=PP9)
PD9 = plague_doc('pd9', PP9, (-0.12, 0.0, 0.004), 0.12, coat=M_SEPINK); PD9['root'].rotation_euler = (R(-90), 0, 0); PD9['root'].scale = (0.12, 0.12, 0.012)
QU9 = empty('qu9', HALL, loc=(X9 + 0.32, Y9 - 0.12, TOP9 + 0.02))
tube('qu9s', [(0, 0, 0), (0.04, 0.05, 0.2)], 0.004, M_WHITE, QU9, seg=6)
prim('uv_sphere', 'qu9f', M_WHITE, QU9, loc=(0.03, 0.04, 0.16), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
SC9 = empty('sc9', HALL, loc=(X9 + 0.15, 5.33, 1.9))
box('sc9b', (1.3, 0.02, 0.8), (0, 0, 0), M_SEPIA, parent=SC9); box('sc9f', (1.36, 0.016, 0.86), (0, 0.008, 0), M_WOODDK, bv=0.006, parent=SC9)
text3d('sc9h', 'THE POEM SAYS:', 0.07, (0, -0.014, 0.25), (R(90), 0, 0), M_SEPINK, SC9, extrude=0.002)
P9A = hide(text3d('sc9a', 'HE SCARES PEOPLE', 0.09, (0, -0.014, 0.05), (R(90), 0, 0), M_STAMP, SC9, extrude=0.002))
P9B = hide(text3d('sc9c', 'HE TAKES MONEY\nFROM THE DEAD', 0.075, (0, -0.014, -0.2), (R(90), 0, 0), M_STAMP, SC9, extrude=0.002))
CO9 = [hide(prim('cylinder', f'co9{k}', M_COIN, HALL, loc=(X9 + 0.45 + 0.03 * (k % 3), Y9 + 0.12 - 0.04 * (k // 3), TOP9 + 0.008 + 0.012 * (k % 2)), vertices=20, radius=0.03, depth=0.008)) for k in range(7)]
Y16569 = hide(wall_sign('sg9', X9 - 0.6, 2.5, '1656', 0.9, 0.34, 0.2))
plate('pl9', X9 + 0.1, Y9 - 0.36, 0.7, 'PAUL FURST', 0.4, 0.03)
track_spot('e9', X9, (X9, Y9, 1.2), 1000, ang=46)

# ================================================================ exhibit 10: most old pictures came from cartoons (x = 34.0)
X10, Y10 = 10 * XS, 4.1
FR10 = []
for k, (dx, dz, sc, rz_) in enumerate(((-0.75, 1.75, 0.42, R(15)), (0.0, 1.95, 0.5, 0.0), (0.75, 1.65, 0.4, R(-20)))):
    f_ = empty(f'fr10{k}', HALL, loc=(X10 + dx, 5.33, dz))
    box(f'fr10p{k}', (0.6, 0.02, 0.85), (0, 0, 0), M_SEPIA, parent=f_); box(f'fr10f{k}', (0.66, 0.016, 0.91), (0, 0.008, 0), M_GILT, bv=0.006, parent=f_)
    pd = plague_doc(f'pd10{k}', f_, (0, -0.02, -0.38), sc, rz=rz_, coat=M_SEPINK); pd['root'].scale = (sc, 0.04, sc)
    FR10.append(hide(f_))
CT10 = hide(wall_sign('sg10', X10, 1.12, 'CARTOONS', 1.4, 0.3, 0.16))
track_spot('e10', X10, (X10, 5.0, 1.6), 1100, ang=44)

# ================================================================ exhibit 11: only two real beak masks are known to exist (x = 37.4)
X11, Y11 = 11 * XS, 4.1
box('ped11', (1.0, 0.6, 0.95), (X11, Y11, 0.475), M_WOODDK, bv=0.012, parent=HALL)
box('vel11', (0.92, 0.52, 0.03), (X11, Y11, 0.965), M_VELVET, parent=HALL)
box('case11', (0.94, 0.54, 0.62), (X11, Y11, 1.29), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case11p{sx}{sy}', (0.025, 0.025, 0.62), (X11 + 0.47 * sx, Y11 + 0.27 * sy, 1.29), M_GILT, parent=HALL)
box('case11t', (0.98, 0.58, 0.03), (X11, Y11, 1.61), M_GILT, parent=HALL)
MK11 = []
for k, sx in enumerate((-1, 1)):
    head_stand(f'hs11{k}', X11 + 0.22 * sx, Y11 + 0.08, 0.98, 0.18)
    MK11.append(plague_mask(f'mk11{k}', HALL, (X11 + 0.22 * sx, Y11 + 0.08, 1.27), 0.95, rz=R(-12 * sx), hat=False, ml=M_LEATHER))
N11 = hide(wall_sign('sg11', X11, 2.3, 'ONLY 2 KNOWN', 1.6, 0.36, 0.17))
plate('pl11', X11, Y11 - 0.306, 0.82, 'THE LAST REAL MASKS', 0.55, 0.028)
track_spot('e11', X11, (X11, Y11, 1.25), 1000, ang=42)
