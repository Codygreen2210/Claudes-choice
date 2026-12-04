# ---------------------------------------------------------------- exhibit helpers (everything in an exhibit's own frame: x right, y toward its wall, z up)
def plate(name, k, x, y, z, body, w=0.5, size=0.03, h=0.075):
    box(name, (w, 0.012, h), (x, y, z), M_GILT, bv=0.003, parent=EX[k])
    text3d(name + 't', body, size, (x, y - 0.008, z), (R(90), 0, 0), M_INK, EX[k], extrude=0.001)


def pedestal(name, k, x, y, h=0.9, r=0.3):
    lathe(name, [(0.0, 0.0), (r, 0.0), (r, 0.06), (r - 0.05, 0.1), (r - 0.07, h - 0.1), (r - 0.01, h - 0.06), (r - 0.01, h), (0.0, h)], 40, M_MARBLE, EX[k], loc=(x, y, 0))
    return h


def plinth(name, k, w, d, h, x=0.0, y=0.1):
    box(name, (w, d, h), (x, y, h / 2), M_WOODDK, bv=0.012, parent=EX[k])
    box(name + 't', (w + 0.03, d + 0.03, 0.025), (x, y, h + 0.012), M_WOOD, bv=0.006, parent=EX[k]); return h + 0.025


def stand(name, k, x, y, h, m=None):
    """a thin black stand from the floor up to height h (a big hand sits on top of it)"""
    prim('cylinder', name + '_b', M_BLACK, EX[k], loc=(x, y, 0.01), vertices=24, radius=0.12, depth=0.02)
    tube(name + '_p', [(x, y, 0.02), (x, y, h)], 0.012, M_BLACK, EX[k], seg=10)


# ================================================================ exhibit 0: the clash in a little Colosseum (frame one is right on the swords)
K0 = 0
TOP0 = plinth('pl0b', K0, 1.25, 1.15, 0.85, y=0.12)
AR0 = arena('ar0', EX[K0], (0, 0.12, TOP0), 1.12, n_fans=(24, 28, 32), seed=1)
G0 = TOP0 + 0.011
PR0 = gladiator('pr0', EX[K0], (-0.085, 0.1, G0), 0.52, rz=R(90), kind='murm')
VE0 = gladiator('ve0', EX[K0], (0.085, 0.1, G0), 0.52, rz=R(-90), kind='thraex')
SP0 = sparks('sp0', EX[K0], 12)
plate('pl0', K0, 0, -0.47, 0.72, 'THE COLOSSEUM, 80 AD', 0.56, 0.03)
wall_sign('sg0', K0, 0, 2.3, 'OPENING DAY', 1.5, 0.4, 0.17)
track_spot('e0', K0, (0, 0.1, 1.0), 900, ang=42)

# ================================================================ exhibit 1: Priscus and Verus; the rule - lift a finger to quit
K1 = 1
for j, (x_, nm, kd) in enumerate(((-0.34, 'PRISCUS', 'murm'), (0.34, 'VERUS', 'thraex'))):
    tp = pedestal(f'pd1{j}', K1, x_, 0.05, 0.9, 0.2)
    g_ = gladiator(f'st1{j}', EX[K1], (x_, 0.05, tp), 0.95, rz=R(14 if j == 0 else -14), kind=kd)
    plate(f'pl1{j}', K1, x_, -0.16, 0.75, nm, 0.3, 0.032)
    if j == 0: ST1A = g_
    else: ST1B = g_
stand('sd1', K1, 0, 0.05, 1.22)
BH1 = big_hand('bh1', EX[K1], (0, 0.05, 1.32), 1.5, rod=False)
SG1 = wall_sign('sg1', K1, 0, 2.15, 'LIFT A FINGER = I QUIT', 1.7, 0.36, 0.13); hide(SG1)
track_spot('e1', K1, (0, 0.05, 1.2), 950, ang=46)

# ================================================================ exhibit 2: they fight so long the crowd begs for both to go free
K2 = 2
TOP2 = plinth('pl2b', K2, 1.2, 0.95, 0.85, y=0.12)
AR2 = arena('ar2', EX[K2], (0, 0.15, TOP2), 1.05, n_fans=(22, 26, 30), arc=(R(10), R(170)), seed=7)
G2 = TOP2 + 0.011
CL2 = []                                               # white cloths waved by the crowd
for j, (f_, z0, ph) in enumerate(AR2['fans']):
    if j % 2: continue
    pv = empty(f'cl2{j}', f_, loc=(0.0, -0.004, 0.04)); o = box(f'cl2b{j}', (0.016, 0.002, 0.012), (0.008, 0, 0.006), M_CLOTH, parent=pv)
    pv.scale = (1e-4,) * 3; CL2.append((pv, ph))
PR2 = gladiator('pr2', EX[K2], (-0.08, 0.08, G2), 0.48, rz=R(90), kind='murm')
VE2 = gladiator('ve2', EX[K2], (0.08, 0.08, G2), 0.48, rz=R(-90), kind='thraex')
HG2 = hourglass('hg2', EX[K2], (0.33, -0.24, TOP2), 1.3)
plate('pl2', K2, 0, -0.38, 0.72, 'HOURS OF FIGHTING', 0.5, 0.03)
track_spot('e2', K2, (0, 0.1, 1.0), 950, ang=44)

# ================================================================ exhibit 3: the emperor Titus must choose; every movie shows the same thing
K3 = 3
TOP3 = plinth('pl3b', K3, 0.75, 0.6, 0.95, x=-0.12, y=0.12)
box('dr3', (0.78, 0.02, 0.35), (-0.12, -0.195, TOP3 - 0.2), M_PURPLE, bv=0.004, parent=EX[K3])                # purple drape on the box
for j in range(5): box(f'dr3g{j}', (0.78, 0.022, 0.012), (-0.12, -0.196, TOP3 - 0.05 - 0.07 * j), M_GOLD, parent=EX[K3]) if j == 0 else None
TI3 = roman('ti3', EX[K3], (-0.12, 0.15, TOP3), 2.1, m_toga=M_TOGA, laurel=True, m_trim=M_PURPLE)
stand('sd3', K3, 0.34, 0.0, 1.22)
BH3 = big_hand('bh3', EX[K3], (0.34, 0.0, 1.32), 1.5, rod=False)
TOP3b = table('tab3', K3, 0.36, -0.15, 0.4, 0.3, 0.8)
CLP3 = clapper('cp3', EX[K3], (0.36, -0.15, TOP3b), 1.0, rz=R(-15)); hide(CLP3.parent)
plate('pl3', K3, -0.12, -0.21, 0.6, 'EMPEROR TITUS', 0.45, 0.032)
track_spot('e3', K3, (0.05, 0.05, 1.3), 950, ang=46)

# ================================================================ exhibit 4: the myth - thumbs down, and the loser dies
K4 = 4
HANDS4 = []
for j in range(5):
    x_ = -0.5 + 0.25 * j
    HANDS4.append(big_hand(f'bh4{j}', EX[K4], (x_ * 0.8, WALLY - 0.4, 1.8 + 0.06 * ((j + 1) % 2)), 1.45))
TOP4 = plinth('pl4b', K4, 0.95, 0.65, 0.8, y=0.0)
box('sd4', (0.8, 0.5, 0.012), (0, 0.0, TOP4 + 0.006), M_SAND2, parent=EX[K4])
LO4 = gladiator('lo4', EX[K4], (0.12, 0.02, TOP4 + 0.012 + 0.03), 0.75, kind='thraex'); LO4['root'].rotation_euler = (R(-90), 0, R(90))
WI4 = gladiator('wi4', EX[K4], (-0.2, 0.0, TOP4 + 0.012), 0.75, rz=R(70), kind='murm')
REDL4 = light_at('redl4', 'AREA', LW(K4, 0, -0.9, 2.4), LW(K4, 0, 0.3, 1.4), 0.0, (1.0, 0.12, 0.08), 1.5)
plate('pl4', K4, 0, -0.34, 0.6, 'THUMBS DOWN = DEATH?', 0.6, 0.03)
track_spot('e4', K4, (0, 0.2, 1.4), 900, ang=50)

# ================================================================ exhibit 5: not what happened - both lifted a finger at the same time
K5 = 5
TOP5 = plinth('pl5b', K5, 0.95, 0.6, 0.85, y=0.05)
box('sd5', (0.85, 0.5, 0.012), (0, 0.05, TOP5 + 0.006), M_SAND2, parent=EX[K5])
PR5 = gladiator('pr5', EX[K5], (-0.16, 0.05, TOP5 + 0.012), 0.8, rz=R(70), kind='murm')
VE5 = gladiator('ve5', EX[K5], (0.16, 0.05, TOP5 + 0.012), 0.8, rz=R(-70), kind='thraex')
BH5 = [big_hand(f'bh5{j}', EX[K5], (x_, WALLY - 0.34, 1.72), 1.15) for j, x_ in enumerate((-0.3, 0.3))]
STAMP5 = stamp_text('stamp5', 'NOPE', 0.17, (0, WALLY - 0.22, 2.02), (R(90), 0, 0), M_STAMP, EX[K5], rz=R(-8)); hide(STAMP5)
plate('pl5', K5, 0, -0.26, 0.72, 'EQUAL THEY YIELDED', 0.5, 0.03)
track_spot('e5', K5, (0, 0.1, 1.3), 950, ang=46)

# ================================================================ exhibit 6: a tie - both won, both free: two wooden swords and two palms
K6 = 6
TOP6 = pedestal('pd6', K6, 0, 0.05, 1.0, 0.36)
box('cu6', (0.5, 0.4, 0.05), (0, 0.05, TOP6 + 0.025), M_VELVET, bv=0.02, parent=EX[K6])
C6 = TOP6 + 0.052
RU6 = [rudis('ru6a', EX[K6], (0.02, 0.0, C6 + 0.01), 1.2, rot=(0, 0, R(30))), rudis('ru6b', EX[K6], (-0.02, 0.0, C6 + 0.022), 1.2, rot=(0, 0, R(150)))]
PA6 = [palm('pa6a', EX[K6], (0.0, 0.14, C6 + 0.006), 1.0, rot=(0, 0, R(12))), palm('pa6b', EX[K6], (0.0, 0.12, C6 + 0.012), 1.0, rot=(0, 0, R(168)))]
for o in RU6 + PA6: hide(o)
FR6 = tent_card('fr6', K6, (0.0, -0.18, C6 - 0.02), 'FREE', 0.05, M_STAMP, w=0.2, h=0.09); hide(FR6)
plate('pl6', K6, 0, -0.32, 0.8, 'BOTH WON', 0.36, 0.034)
track_spot('e6', K6, (0, 0.05, 1.1), 950, ang=36)

# ================================================================ exhibit 7: the only fight ever written down in detail - Martial's poem
K7 = 7
TOP7 = table('tab7', K7, 0, 0.0, 0.85, 0.5, 0.88)
SC7 = scroll('sc7', EX[K7], (0.0, -0.02, TOP7), 0.6, 1.0, title='MARTIAL, 80 AD', lines=6)
SC7['sheet'].scale = (1e-4, 1, 1); SC7['rod'].location.x = -0.3
QU7 = empty('qu7', EX[K7], loc=(0.34, 0.14, TOP7))
lathe('qu7i', [(0.0, 0.0), (0.03, 0.0), (0.032, 0.03), (0.02, 0.045), (0.0, 0.045)], 20, M_INK, QU7)
tube('qu7s', [(0.01, 0, 0.03), (0.05, 0.03, 0.22)], 0.003, M_WHITE, QU7, seg=6)
prim('uv_sphere', 'qu7f', M_WHITE, QU7, loc=(0.04, 0.025, 0.17), segments=12, ring_count=8, radius=1.0, scale=(0.012, 0.01, 0.06)).rotation_euler = (R(-15), R(12), 0)
wall_sign('sg7', K7, 0, 2.0, 'THE ONLY ONE', 1.4, 0.38, 0.16)
plate('pl7', K7, 0, -0.26, 0.82, 'A POEM BY MARTIAL', 0.45, 0.03)
track_spot('e7', K7, (0, 0.0, 1.0), 950, ang=40)

# ================================================================ exhibit 8: old Roman books only say "turned thumb" - nobody knows which way
K8 = 8
TOP8 = table('tab8', K8, 0, -0.05, 0.9, 0.5, 0.82)
SC8 = scroll('sc8', EX[K8], (-0.2, -0.05, TOP8), 0.36, 1.0, title='POLLICE VERSO', lines=4)
TC8 = tent_card('tc8', K8, (0.24, -0.12, TOP8), '= TURNED THUMB', 0.026, M_STAMP, w=0.3, h=0.08)
stand('sd8', K8, 0.05, 0.25, 1.38)
BH8 = big_hand('bh8', EX[K8], (0.05, 0.25, 1.48), 1.7, rod=False)
QM8 = []
for j in range(3):
    o = text3d(f'qm8{j}', '?', 0.11, (0, 0, 0), (R(90), 0, 0), M_STAMP, EX[K8], extrude=0.006); hide(o); QM8.append(o)
track_spot('e8', K8, (0, 0.1, 1.25), 950, ang=46)

# ================================================================ exhibit 9: the twist - a painting from 1872 made thumbs down famous
K9 = 9
PA9 = empty('pa9', EX[K9], loc=(0, WALLY - 0.15, 1.72))
box('pa9c', (1.0, 0.02, 0.66), (0, 0, 0), M_SEPIA, parent=PA9); box('pa9f', (1.1, 0.016, 0.76), (0, 0.008, 0), M_GILT, bv=0.01, parent=PA9)
box('pa9w', (1.0, 0.012, 0.22), (0, -0.012, 0.18), M_TRAVD, parent=PA9)                                      # the stands behind
for j in range(26):                                                                                           # the crowd, flat, thumbs down
    x_ = -0.46 + 0.0368 * j; z_ = 0.12 + 0.07 * (j % 3) * 0.5
    o = prim('uv_sphere', f'pa9h{j}', M_SEPINK, PA9, loc=(x_, -0.02, z_ + 0.06), segments=8, ring_count=6, radius=1.0, scale=(0.012, 0.004, 0.012))
    box(f'pa9t{j}', (0.005, 0.004, 0.02), (x_ + 0.01, -0.02, z_ + 0.02), M_FLAME2 if j % 4 == 0 else M_SEPINK, parent=PA9)
g9a = gladiator('pg9a', PA9, (-0.08, -0.02, -0.3), 1.15, kind='murm'); g9a['root'].scale = (1.15, 0.06, 1.15)
g9b = gladiator('pg9b', PA9, (0.12, -0.02, -0.3), 1.0, kind='thraex'); g9b['root'].rotation_euler = (0, R(-85), 0); g9b['root'].scale = (1.0, 0.06, 1.0)
plate('pl9', K9, 0, WALLY - 0.15, 1.27, 'POLLICE VERSO', 0.45, 0.03)
STAMP9 = stamp_text('stamp9', '1872', 0.26, (0, -0.08, 0.0), (R(90), 0, 0), M_STAMP, PA9, rz=R(-8)); hide(STAMP9)
TOP9 = pedestal('pd9', K9, 0.0, -0.25, 0.9, 0.22)
BH9 = big_hand('bh9', EX[K9], (0.0, -0.25, TOP9 + 0.1), 1.1, rod=False); BH9['root'].rotation_euler = (0, R(180), 0)
track_spot('e9', K9, (0, 0.4, 1.55), 1000, ang=42)
