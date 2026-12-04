# ---------------------------------------------------------------- exhibit helpers (everything in an exhibit's own frame: x right, y toward its wall, z up)
def plate(name, k, x, y, z, body, w=0.5, size=0.03, h=0.075):
    box(name, (w, 0.012, h), (x, y, z), M_GILT, bv=0.003, parent=EX[k])
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, EX[k], extrude=0.001)


def pedestal(name, k, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, EX[k], loc=(x, y, 0))
    return h


def plinth(name, k, w, d, h, x=0.0, y=0.1):
    """a dark wooden display block with a thin top board; returns its top height"""
    box(name, (w, d, h), (x, y, h / 2), M_WOODDK, bv=0.012, parent=EX[k])
    box(name + 't', (w + 0.03, d + 0.03, 0.025), (x, y, h + 0.012), M_WOOD, bv=0.006, parent=EX[k]); return h + 0.025


def face_center(a_deg):
    """rotation z for a figure standing at angle a round a centre so it faces the centre"""
    return R(a_deg) - math.pi / 2


# ================================================================ exhibit 0: the myth - a stake in flames, the village watching (frame one is right on the flames)
K0 = 0
TOP0 = plinth('pl0b', K0, 1.05, 0.85, 0.95)
prim('cylinder', 'pl0g', M_GRASS, EX[K0], loc=(0, 0.1, TOP0 + 0.01), vertices=64, radius=0.5, depth=0.02)
G0 = TOP0 + 0.02
PY0 = pyre('py0', EX[K0], (0, 0.12, G0), 1.0)
LADY0 = figure('lady0', 'lady', M_DRESS[4], (0, 0.085, G0 + 0.075), 1.55, parent=EX[K0])
FI0 = fire('fi0', EX[K0], (0, 0.11, G0 + 0.01), n=16, rad=0.11, seed=4, lt_e=70.0)
CROWD0 = []
for j, (ang, rd, kind, m_) in enumerate(((-28, 0.36, 'man', M_COAT[0]), (2, 0.38, 'lady', M_DRESS[0]), (28, 0.37, 'official', M_OFFC), (55, 0.36, 'man', M_COAT[1]),
                                          (125, 0.36, 'lady', M_DRESS[2]), (152, 0.37, 'man', M_COAT[2]), (178, 0.38, 'lady', M_DRESS[1]), (208, 0.36, 'man', M_COAT[3]))):
    p_ = (rd * math.cos(R(ang)), 0.1 + rd * math.sin(R(ang)), G0)
    CROWD0.append((figure(f'cr0{j}', kind, m_, p_, 1.45, parent=EX[K0], rz=face_center(ang)), p_, j))
meeting_house('mh0', EX[K0], (0.26, 0.42, G0), 1.25, rz=R(-12))
for j, (x_, y_, s_) in enumerate(((-0.36, 0.36, 1.3), (-0.2, 0.47, 1.0), (0.43, 0.25, 1.1), (-0.44, 0.16, 0.9))): tree(f'tr0{j}', EX[K0], (x_, y_, G0), s_)
plate('pl0', K0, 0, -0.33, 0.8, 'SALEM VILLAGE, 1692', 0.55, 0.03)
wall_sign('sg0', K0, 0, 2.3, 'SALEM, 1692', 1.6, 0.42, 0.18)
track_spot('e0', K0, (0, 0.1, 1.15), 700, ang=40)

# ================================================================ exhibit 1: January 1692 - two girls scream and twist on the floor
K1 = 1
TOP1 = plinth('pl1b', K1, 1.05, 0.8, 0.9)
box('rm1f', (0.95, 0.62, 0.012), (0, 0.1, TOP1 + 0.006), M_WOODF, parent=EX[K1]); G1 = TOP1 + 0.012
box('rm1w', (0.95, 0.03, 0.42), (0, 0.42, G1 + 0.21), M_WALLW, bv=0.004, parent=EX[K1])
box('rm1fp', (0.24, 0.05, 0.2), (0.22, 0.395, G1 + 0.1), M_STONE, bv=0.004, parent=EX[K1])
box('rm1fi', (0.14, 0.01, 0.1), (0.22, 0.369, G1 + 0.06), M_LAMP, parent=EX[K1])
box('rm1wn', (0.14, 0.01, 0.12), (-0.25, 0.404, G1 + 0.26), M_NIGHT, parent=EX[K1])
for sx in (-1, 0, 1): box(f'rm1wb{sx}', (0.006 if sx else 0.15, 0.012, 0.13 if sx else 0.006), (-0.25 + 0.07 * sx, 0.4, G1 + 0.26), M_WOOD, parent=EX[K1])
GIRLS1 = [figure('g1a', 'lady', M_DRESS[0], (-0.12, -0.02, G1), 1.15, parent=EX[K1], rz=R(10)),
          figure('g1b', 'lady', M_DRESS[3], (0.1, 0.02, G1), 1.1, parent=EX[K1], rz=R(-15))]
ADULT1 = [figure('ad1a', 'man', M_COAT[1], (0.36, 0.2, G1), 1.5, parent=EX[K1], rz=R(-60)), figure('ad1b', 'lady', M_DRESS[2], (-0.37, 0.22, G1), 1.45, parent=EX[K1], rz=R(55))]
BANG1 = []                                             # little red "!" marks that pop round the girls' heads
for j in range(6):
    o = text3d(f'bg1{j}', '!', 0.05, (0, 0, 0), (R(90), 0, 0), M_STAMP, EX[K1], extrude=0.004); hide(o); BANG1.append(o)
plate('pl1', K1, 0, -0.31, 0.78, 'BETTY PARRIS, 9\nABIGAIL WILLIAMS, 11', 0.56, 0.026, h=0.1)
wall_sign('sg1', K1, 0, 2.3, 'JANUARY 1692', 1.5, 0.4, 0.17)
track_spot('e1', K1, (0, 0.1, 1.05), 850, ang=40)

# ================================================================ exhibit 2: the list of the accused fills up; 200+
K2 = 2
BD2 = empty('bd2', EX[K2], loc=(0, WALLY - 0.15, 1.72))
box('bd2p', (1.3, 0.02, 1.1), (0, 0, 0), M_PARCH, parent=BD2); box('bd2f', (1.38, 0.016, 1.18), (0, 0.008, 0), M_WOODDK, bv=0.008, parent=BD2)
text3d('bd2h', 'ACCUSED', 0.13, (0, -0.014, 0.42), (R(90), 0, 0), M_SEPINK, BD2, extrude=0.003)
NAMES2 = ['TITUBA', 'SARAH GOOD', 'SARAH OSBORNE', 'MARTHA COREY', 'REBECCA NURSE', 'BRIDGET BISHOP',
          'JOHN PROCTOR', 'GILES COREY', 'MARY EASTEY', 'SUSANNAH MARTIN', 'GEORGE BURROUGHS', 'JOHN WILLARD']
TAGS2 = []
for j, nm in enumerate(NAMES2):
    c_, r_ = j % 3, j // 3
    tg = empty(f'tg2{j}', BD2, loc=(-0.42 + 0.42 * c_, -0.02, 0.22 - 0.17 * r_)); tg.rotation_euler = (0, R(3 * ((j * 7) % 5 - 2)), 0)
    box(f'tg2b{j}', (0.38, 0.01, 0.11), (0, 0, 0), M_PAPER, bv=0.004, parent=tg)
    text3d(f'tg2t{j}', nm, 0.034 if len(nm) < 14 else 0.028, (0, -0.007, 0), (R(90), 0, 0), M_INK, tg, extrude=0.001)
    TAGS2.append(hide(tg))
STAMP2 = stamp_text('stamp2', '200+', 0.3, (0.02, -0.06, -0.05), (R(90), 0, 0), M_STAMP, BD2, rz=R(-10)); hide(STAMP2)
TOP2 = table('tab2', K2, 0, -0.05, 0.9, 0.4, 0.78)
QU2 = empty('qu2', EX[K2], loc=(0.25, -0.08, TOP2))
lathe('qu2i', [(0.0, 0.0), (0.03, 0.0), (0.032, 0.03), (0.02, 0.045), (0.0, 0.045)], 20, M_INK, QU2)
tube('qu2s', [(0.01, 0, 0.03), (0.05, 0.03, 0.22)], 0.003, M_WHITE, QU2, seg=6)
prim('uv_sphere', 'qu2f', M_WHITE, QU2, loc=(0.04, 0.025, 0.17), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
box('bk2', (0.3, 0.22, 0.04), (-0.18, -0.06, TOP2 + 0.02), M_LEATHER, bv=0.006, parent=EX[K2])
track_spot('e2', K2, (0, WALLY - 0.2, 1.65), 950, ang=44, back=1.0)

# ================================================================ exhibit 3: the courtroom - ghosts as proof; the judges believe it; the gavel: 30 guilty
K3 = 3
TOP3 = plinth('pl3b', K3, 1.15, 0.85, 0.85)
box('ct3f', (1.05, 0.7, 0.012), (0, 0.1, TOP3 + 0.006), M_WOODF, parent=EX[K3]); G3 = TOP3 + 0.012
box('ct3d', (0.75, 0.2, 0.06), (0, 0.33, G3 + 0.03), M_WOOD, bv=0.006, parent=EX[K3])
box('ct3b', (0.66, 0.11, 0.15), (0, 0.2, G3 + 0.075), M_WOOD, bv=0.008, parent=EX[K3])
box('ct3bt', (0.7, 0.14, 0.012), (0, 0.2, G3 + 0.156), M_WOODDK, bv=0.004, parent=EX[K3])
JUDGES3 = [figure(f'jd3{j}', 'official', M_OFFC if j == 1 else M_COAT[1], (-0.2 + 0.2 * j, 0.33, G3 + 0.06), 1.4, parent=EX[K3]) for j in range(3)]
GAV3 = gavel('gv3', EX[K3], (0.08, 0.17, G3 + 0.162), 1.35)
GIRL3 = figure('gl3', 'lady', M_DRESS[0], (-0.24, -0.04, G3), 1.15, parent=EX[K3], rz=R(70))
ACC3 = figure('ac3', 'lady', M_DRESS[2], (0.24, -0.05, G3), 1.4, parent=EX[K3], rz=R(-70))
GH3 = ghost('gh3', EX[K3], (0, 0, 0), 0.75); hide(GH3)
GUILTY3 = wall_sign('sg3', K3, 0, 2.1, '30 GUILTY', 1.4, 0.38, 0.17, m_txt=M_STAMP); hide(GUILTY3)
plate('pl3', K3, 0, -0.33, 0.72, 'SPECTRAL EVIDENCE', 0.5, 0.03)
track_spot('e3', K3, (0, 0.15, 1.05), 950, ang=42)

# ================================================================ exhibit 4: the twist begins - the burning picture is a MYTH; English law: hanging
K4 = 4
PA4 = empty('pa4', EX[K4], loc=(-0.1, WALLY - 0.15, 1.72)); PA4.scale = (0.82, 1.0, 0.82)
box('pa4c', (0.85, 0.02, 0.7), (0, 0, 0), M_SEPIA, parent=PA4); box('pa4f', (0.93, 0.016, 0.78), (0, 0.008, 0), M_GILT, bv=0.008, parent=PA4)
box('pa4p', (0.03, 0.01, 0.42), (0, -0.014, -0.02), M_SEPINK, parent=PA4)                          # the stake, drawn flat
for j in range(7):                                                                                  # flat flames
    o = prim('cone', f'pa4fl{j}', (M_FLAME, M_FLAME2)[j % 2], PA4, loc=(-0.15 + 0.05 * j, -0.018, -0.17 + 0.03 * (j % 3)), vertices=12, radius1=0.045, radius2=0.0, depth=0.16)
    o.scale = (1.0, 0.05, 1.0)
PF4 = figure('pf4', 'lady', M_SEPINK, (0, -0.02, -0.2), 2.0, parent=PA4); PF4.scale = (2.0, 0.08, 2.0)
for j, x_ in enumerate((-0.33, -0.2, 0.2, 0.33)):
    f_ = figure(f'pc4{j}', 'man', M_SEPINK, (x_, -0.02, -0.33), 1.2, parent=PA4); f_.scale = (1.2, 0.06, 1.2)
STAMP4 = stamp_text('stamp4', 'MYTH', 0.22, (0, -0.07, 0.04), (R(90), 0, 0), M_STAMP, PA4, rz=R(-12)); hide(STAMP4)
TOP4 = pedestal('pd4', K4, 0.26, -0.12, 1.0, 0.24)
BK4 = empty('bk4', EX[K4], loc=(0.26, -0.12, TOP4 + 0.02)); BK4.rotation_euler = (R(25), 0, 0)
box('bk4s', (0.06, 0.18, 0.03), (0, 0.05, -0.02), M_WOODDK, parent=BK4)
PGL4 = empty('pgl4', BK4, loc=(0, 0, 0.013)); PGR4 = empty('pgr4', BK4, loc=(0, 0, 0))   # the left page hinges at the right page's top, so it folds over on top
box('bk4l', (0.2, 0.26, 0.012), (-0.1, 0, -0.007), M_PAPER, bv=0.002, parent=PGL4); box('bk4r', (0.2, 0.26, 0.012), (0.1, 0, 0.006), M_PAPER, bv=0.002, parent=PGR4)
box('bk4cl', (0.205, 0.27, 0.006), (-0.1, 0, -0.016), M_LEATHER, parent=PGL4); box('bk4cr', (0.205, 0.27, 0.006), (0.1, 0, -0.003), M_LEATHER, parent=PGR4)
text3d('bk4t1', 'ENGLISH\nLAW', 0.035, (-0.1, 0.0, -0.0005), (0, 0, 0), M_INK, PGL4, extrude=0.0008)
text3d('bk4t2', 'WITCHES\nARE\nHANGED', 0.03, (0.1, 0.0, 0.0125), (0, 0, 0), M_STAMP, PGR4, extrude=0.0008)
plate('pl4', K4, 0.26, -0.37, 0.8, 'THE LAW, 1692', 0.4, 0.028)
track_spot('e4', K4, (0, 0.2, 1.4), 950, ang=46)

# ================================================================ exhibit 5: Gallows Hill - 19 candles light one by one
K5 = 5
TOP5 = pedestal('pd5', K5, 0, 0.05, 0.9, 0.42)
prim('uv_sphere', 'hl5', M_PINE, EX[K5], loc=(0, 0.05, TOP5), segments=48, ring_count=24, radius=1.0, scale=(0.37, 0.37, 0.2))
for j, (x_, y_) in enumerate(((-0.2, 0.12), (0.18, 0.18), (-0.05, -0.2), (0.24, -0.1))):
    prim('ico_sphere', f'hl5r{j}', M_STONE, EX[K5], loc=(x_, 0.05 + y_, TOP5 + 0.2 * math.sqrt(max(0, 1 - (x_ * x_ + y_ * y_) / 0.37 ** 2)) - 0.01), subdivisions=1, radius=0.025)
tree('tr5', EX[K5], (0.12, 0.05 + 0.2, TOP5 + 0.2 * math.sqrt(1 - (0.12 ** 2 + 0.2 ** 2) / 0.37 ** 2) - 0.01), 1.4)
CAN5 = []
for j in range(19):
    a_ = 2.39996 * j; rr_ = 0.06 + 0.24 * math.sqrt((j + 0.5) / 19)
    x_, y_ = rr_ * math.cos(a_), rr_ * math.sin(a_)
    z_ = TOP5 + 0.2 * math.sqrt(max(0.0, 1 - (x_ * x_ + y_ * y_) / 0.37 ** 2)) - 0.004
    CAN5.append(candle(f'cn5{j}', EX[K5], (x_, 0.05 + y_, z_), 1.25, m_fl=M_FLAME2, h=0.025))
N19 = wall_sign('sg5', K5, 0, 2.05, '19 HANGED', 1.4, 0.38, 0.17, m_txt=M_STAMP); hide(N19)
plate('pl5', K5, 0, -0.38, 0.8, 'GALLOWS HILL', 0.45, 0.03)
CANL5 = light_at('cnl5', 'POINT', LW(K5, 0, 0.05, TOP5 + 0.35), LW(K5, 0, 0.05, TOP5), 0.0, (1.0, 0.6, 0.25), 0.1)
track_spot('e5', K5, (0, 0.05, 1.05), 800, ang=38)

# ================================================================ exhibit 6: one old farmer got something even worse - Giles Corey in a narrow spot
K6 = 6
TOP6 = pedestal('pd6', K6, 0, 0.05, 1.0, 0.3)
GC6 = figure('gc6', 'man', M_COAT[0], (0, 0.05, TOP6), 2.4, parent=EX[K6]); beard('gc6b', GC6, 2.4)
plate('pl6', K6, 0, -0.27, 0.8, 'GILES COREY', 0.42, 0.032)
track_spot('e6', K6, (0, 0.05, 1.2), 900, ang=30)

# ================================================================ exhibit 7: pressed under stones; two days; "more weight"
K7 = 7
TOP7 = plinth('pl7b', K7, 1.1, 0.8, 0.85)
box('gr7', (0.98, 0.66, 0.016), (0, 0.1, TOP7 + 0.008), M_DIRT, parent=EX[K7]); G7 = TOP7 + 0.016
S7 = 2.6; LIFT7 = 0.074
GC7 = figure('gc7', 'man', M_COAT[0], (0.18, 0.02, G7 + LIFT7), S7, parent=EX[K7]); GC7.rotation_euler = (R(-90), 0, R(90)); beard('gc7b', GC7, S7)
for o_ in GC7.children:
    if o_.name in ('gc7_br', 'gc7_cr'): o_.hide_render = True
prim('uv_sphere', 'gc7hr', M_BEARD, GC7, loc=(0, 0.002, 0.116), segments=14, ring_count=8, radius=1.0, scale=(0.017, 0.017, 0.012))
KEY7 = light_at('key7', 'AREA', LW(K7, -0.5, -0.7, 1.6), LW(K7, 0, 0.02, 0.95), 60, (1.0, 0.92, 0.82), 0.6); MUSEUM_LIGHTS.append((KEY7, 60))
BZ7 = G7 + LIFT7 + 0.0624 + 0.006 + 0.007                     # the board's middle: just over his chest
box('bo7', (0.21, 0.13, 0.014), (0.0, 0.02, BZ7), M_WOOD, bv=0.002, parent=EX[K7])
ST7 = []                                                        # (stone, landing spot, radius)
rr7 = random.Random(11)
spots7 = [(-0.065, -0.03), (0.0, 0.03), (0.07, -0.025), (-0.04, 0.035), (0.045, 0.03), (0.0, -0.035),
          (-0.03, 0.0), (0.04, 0.0), (0.0, 0.01), (-0.06, 0.02), (0.06, -0.005), (0.0, 0.0)]
lay7 = [0, 0, 0, 0, 0, 0, 1, 1, 2, 1, 1, 3]
for j, (x_, y_) in enumerate(spots7):
    r_ = 0.034 if j < 6 else (0.03 if j < 11 else 0.045)
    o = stone(f'st7{j}', EX[K7], r_, j + 3)
    ST7.append((o, Vector((x_, 0.02 + y_, BZ7 + 0.007 + r_ * 0.62 + 0.045 * lay7[j])), r_))
SH7 = figure('sh7', 'official', M_OFFC, (-0.34, 0.2, G7), 1.5, parent=EX[K7], rz=R(-140))
MEN7 = [figure('mn7a', 'man', M_COAT[2], (0.36, 0.24, G7), 1.45, parent=EX[K7], rz=R(150)), figure('mn7b', 'man', M_COAT[3], (0.4, -0.06, G7), 1.4, parent=EX[K7], rz=R(110)),
        figure('mn7c', 'lady', M_DRESS[1], (-0.4, -0.08, G7), 1.4, parent=EX[K7], rz=R(-115))]
tube('arc7', [(0.36 * math.cos(math.pi * q), 0.36, G7 + 0.36 * math.sin(math.pi * q)) for q in [i / 24 for i in range(25)]], 0.003, M_BRASS, EX[K7], seg=6, caps=True)
SUN7 = prim('uv_sphere', 'sun7', M_SUN, EX[K7], loc=(0, 0, -50), segments=16, ring_count=10, radius=0.03)
MOON7 = prim('uv_sphere', 'moon7', M_MOONB, EX[K7], loc=(0, 0, -50), segments=16, ring_count=10, radius=0.026)
plate('pl7', K7, 0, -0.31, 0.7, 'SEPTEMBER 1692', 0.45, 0.03)
track_spot('e7', K7, (0, 0.05, 1.0), 950, ang=40)

# ================================================================ exhibit 8: three days later they hanged his wife - Martha's portrait; the candle goes out
K8 = 8
PT8 = empty('pt8', EX[K8], loc=(0, WALLY - 0.15, 1.75))
box('pt8c', (0.62, 0.02, 0.78), (0, 0, 0), M_SEPIA, parent=PT8); box('pt8f', (0.72, 0.016, 0.88), (0, 0.008, 0), M_GILT, bv=0.01, parent=PT8)
MC8 = figure('mc8', 'lady', M_DRESS[1], (0, -0.02, -0.33), 4.4, parent=PT8); MC8.scale = (4.4, 0.08, 4.4)
RB8 = empty('rb8', PT8, loc=(0.25, -0.03, 0.33)); box('rb8b', (0.36, 0.01, 0.05), (0, 0, 0), M_HAT, rot=(0, R(45), 0), parent=RB8); hide(RB8)
TOP8 = table('tab8', K8, 0, -0.1, 0.55, 0.35, 0.92)
CF8 = candle('cn8', EX[K8], (0.0, -0.12, TOP8), 3.0)
SM8 = puffs('sm8', 6)
plate('pl8', K8, 0, -0.29, 0.78, 'MARTHA COREY\nSEPT. 22, 1692', 0.42, 0.026, h=0.1)
track_spot('e8', K8, (0, 0.2, 1.4), 900, ang=42)
