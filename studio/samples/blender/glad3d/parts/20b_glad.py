# ================================================================ props for the gladiator story: gladiators, big hands, a crowd, an emperor, scrolls, wooden swords, palms
M_FLAMEY = emis('flamey', (1.0, 0.72, 0.28), 4.5)
M_SPARK = emis('spark', (1.0, 0.85, 0.45), 9.0)
M_BRONZE = noisy(mat('bronze', (0.62, 0.42, 0.18), 0.3, 1.0), 30.0, 0.25)
M_STEELB = noisy(mat('steelb', (0.55, 0.56, 0.58), 0.25, 1.0), 40.0, 0.2)
M_GRILL = noisy(mat('grill', (0.04, 0.04, 0.045), 0.45, 0.8), 80.0, 0.3)
M_CLOTH = mat('cloth', (0.86, 0.84, 0.78), 0.8, sheen=0.3)
M_SAND2 = noisy(mat('sand2', (0.78, 0.62, 0.38), 0.95), 30.0, 0.15)
M_TRAV = noisy(mat('trav', (0.8, 0.74, 0.62), 0.8), 8.0, 0.12)               # travertine, the Colosseum's stone
M_TRAVD = noisy(mat('travd', (0.58, 0.5, 0.4), 0.85), 8.0, 0.12)
M_REDC = paintm('redc', (0.7, 0.06, 0.05)); M_BLUEC = paintm('bluec', (0.08, 0.2, 0.55)); M_GREENC = paintm('greenc', (0.1, 0.45, 0.15))
M_SHR = paintm('shr', (0.6, 0.08, 0.06)); M_SHB = paintm('shb', (0.12, 0.25, 0.55))
M_TOGA = paintm('toga', (0.9, 0.88, 0.82)); M_PURPLE = paintm('purple', (0.22, 0.03, 0.2)); M_LAUREL = paintm('laurel', (0.2, 0.45, 0.12))
M_HAND = mat('hand', (0.8, 0.6, 0.47), 0.45, coat=0.15, sheen=0.2); M_NAIL = mat('nail', (0.9, 0.74, 0.66), 0.25, coat=0.5)
M_RUDIS = noisy(mat('rudis', (0.55, 0.36, 0.17), 0.55, coat=0.2), 30.0, 0.3)
M_PALM = noisy(mat('palm', (0.18, 0.42, 0.1), 0.6), 30.0, 0.25)
M_SEPIA = noisy(mat('sepia', (0.78, 0.68, 0.5), 0.85), 7.0, 0.12); M_SEPINK = mat('sepink', (0.2, 0.13, 0.07), 0.7)
M_CROWD = [paintm(f'crowd{k}', c_) for k, c_ in enumerate(((0.75, 0.7, 0.6), (0.55, 0.15, 0.12), (0.2, 0.3, 0.55), (0.6, 0.5, 0.2), (0.35, 0.45, 0.25), (0.8, 0.78, 0.72), (0.45, 0.25, 0.4)))]
M_REDL = emis('redl', (1.0, 0.1, 0.06), 2.0)


def gladiator(name, parent, loc, s=1.0, rz=0.0, kind='murm', m_sh=None):
    """a gladiator about 0.3 tall at s = 1, feet on z = 0, facing -y. kind 'murm' (wide-brim helmet, tall shield, straight sword) or
    'thraex' (griffin crest, small square shield, curved sword, two greaves). returns dict root, hips (rotation x leans him),
    arm_r / arm_l (shoulder pivots: rotation x < 0 raises the arm forward), sword, shield"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    m_sh = m_sh or (M_SHR if kind == 'murm' else M_SHB)
    for sx, dy in ((-1, -0.03), (1, 0.025)):                                 # legs: left one forward
        tube(f'{name}_lg{sx}', [(0.018 * sx, dy, 0.012), (0.017 * sx, dy * 0.6, 0.07), (0.02 * sx, dy * 0.2, 0.135)], 0.0125, M_SKIN, rt, seg=10)
        box(f'{name}_ft{sx}', (0.022, 0.04, 0.012), (0.018 * sx, dy - 0.008, 0.006), M_LEATHER, bv=0.004, parent=rt)
        if sx == -1 or kind == 'thraex':
            tube(f'{name}_gr{sx}', [(0.018 * sx, dy, 0.018), (0.017 * sx, dy * 0.7, 0.068)], 0.0145, M_BRONZE, rt, seg=10)
    hp = empty(name + '_hp', rt, loc=(0, 0, 0.135))
    lathe(name + '_lc', [(0.0, -0.03), (0.034, -0.03), (0.036, -0.01), (0.032, 0.012), (0.0, 0.012)], 24, M_CLOTH, hp)      # loincloth
    lathe(name + '_bt', [(0.033, 0.006), (0.036, 0.006), (0.036, 0.022), (0.033, 0.022)], 24, M_BRONZE, hp)                     # belt
    lathe(name + '_to', [(0.0, 0.0), (0.03, 0.0), (0.033, 0.04), (0.038, 0.075), (0.036, 0.095), (0.02, 0.105), (0.0, 0.108)], 24, M_SKIN, hp)
    hd = empty(name + '_hd', hp, loc=(0, 0, 0.13))
    prim('uv_sphere', name + '_hl', M_STEELB, hd, loc=(0, 0, 0.0), segments=24, ring_count=14, radius=1.0, scale=(0.027, 0.03, 0.03))
    prim('uv_sphere', name + '_gl', M_GRILL, hd, loc=(0, -0.018, -0.002), segments=16, ring_count=10, radius=1.0, scale=(0.02, 0.014, 0.019))
    if kind == 'murm':
        lathe(name + '_br', [(0.024, -0.012), (0.04, -0.016), (0.04, -0.012), (0.024, -0.006)], 32, M_STEELB, hd)
        box(name + '_cr', (0.006, 0.05, 0.03), (0, 0.004, 0.036), M_REDC, bv=0.003, parent=hd)
    else:
        tube(name + '_cr', [(0, 0.03, 0.02), (0, 0.005, 0.042), (0, -0.02, 0.044), (0, -0.032, 0.032)], 0.006, M_BLUEC, hd, seg=8)
        lathe(name + '_br', [(0.024, -0.012), (0.032, -0.014), (0.032, -0.01), (0.024, -0.006)], 32, M_STEELB, hd)
    AR = {}
    for sx in (-1, 1):
        ar = empty(f'{name}_ar{sx}', hp, loc=(0.042 * sx, 0, 0.092))
        m_arm = M_GRILL if sx == 1 else M_SKIN                                 # the sword arm wears a padded guard (manica)
        tube(f'{name}_ua{sx}', [(0, 0, 0), (0.004 * sx, -0.004, -0.04), (0.003 * sx, -0.02, -0.07)], 0.0105, M_SKIN if sx == -1 else M_CLOTH, ar, seg=10)
        tube(f'{name}_fa{sx}', [(0.003 * sx, -0.02, -0.07), (0.002 * sx, -0.05, -0.085)], 0.0095, M_SKIN if sx == -1 else M_CLOTH, ar, seg=10)
        prim('uv_sphere', f'{name}_hn{sx}', M_SKIN, ar, loc=(0.002 * sx, -0.057, -0.088), segments=12, ring_count=8, radius=0.011)
        AR[sx] = ar
    sw = empty(name + '_sw', AR[1], loc=(0.002, -0.057, -0.088))                # the sword points on from the hand (-y)
    box(name + '_sg', (0.006, 0.026, 0.006), (0, 0.01, 0.0), M_LEATHER, parent=sw)
    box(name + '_sx', (0.024, 0.004, 0.008), (0, -0.004, 0.0), M_BRONZE, parent=sw)
    if kind == 'murm': box(name + '_sb', (0.012, 0.075, 0.003), (0, -0.043, 0), M_STEELB, parent=sw)
    else:
        box(name + '_sb', (0.01, 0.045, 0.003), (0, -0.028, 0), M_STEELB, parent=sw)
        b2 = box(name + '_sb2', (0.009, 0.035, 0.003), (0, -0.062, -0.007), M_STEELB, parent=sw); b2.rotation_euler = (R(-25), 0, 0)
    sh = empty(name + '_sh', AR[-1], loc=(-0.004, -0.065, -0.085))
    if kind == 'murm':
        o = prim('cylinder', name + '_sc', m_sh, sh, loc=(0, 0, 0), rot=(0, 0, 0), vertices=24, radius=1.0, depth=1.0); o.scale = (0.05, 0.012, 0.075)
        prim('uv_sphere', name + '_bs', M_BRONZE, sh, loc=(0, -0.012, 0.0), segments=12, ring_count=8, radius=0.012)
    else:
        box(name + '_sc', (0.07, 0.01, 0.075), (0, 0, 0), m_sh, bv=0.004, parent=sh)
        prim('uv_sphere', name + '_bs', M_BRONZE, sh, loc=(0, -0.007, 0.0), segments=12, ring_count=8, radius=0.009)
    return dict(root=rt, hips=hp, arm_r=AR[1], arm_l=AR[-1], sword=sw, shield=sh, head=hd)


def big_hand(name, parent, loc, s=1.0, rod=True, m=None):
    """a giant sculpted fist about 0.12 tall at s = 1 on a rod from behind (+y). root rotation y: 0 thumb up, 90 thumb to our left, 180 thumb down.
    returns dict root, thumb (pivot), index (pivot: scale it up to lift the finger)"""
    m = m or M_HAND
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    if rod:
        ro = tube(name + '_rod', [(0, 0.02, 0), (0, 0.3, 0)], 0.008, M_BLACK, parent, seg=10); ro.location = loc; ro.scale = (s, s, s)
    hd = empty(name + '_hd', rt, loc=(0, 0, 0))
    box(name + '_pm', (0.075, 0.05, 0.08), (0, 0.006, 0.0), m, bv=0.02, parent=hd)
    for j in range(4):                                                      # the curled fingers, knuckles toward us
        z_ = 0.027 - 0.018 * j
        o = prim('cylinder', f'{name}_f{j}', m, hd, loc=(0.004, -0.02, z_), rot=(0, R(90), 0), vertices=16, radius=1.0, depth=1.0); o.scale = (0.0105, 0.0105, 0.07)
        for sx in (-1, 1): prim('uv_sphere', f'{name}_fe{j}{sx}', m, hd, loc=(0.004 + 0.035 * sx, -0.02, z_), segments=12, ring_count=8, radius=0.0105)
    th = empty(name + '_th', hd, loc=(-0.03, -0.006, 0.03))
    tube(name + '_t1', [(0, 0, 0), (-0.004, -0.002, 0.03), (-0.002, -0.004, 0.052)], 0.0125, m, th, seg=12)
    prim('uv_sphere', name + '_tt', m, th, loc=(-0.002, -0.004, 0.052), segments=12, ring_count=8, radius=0.0125)
    prim('uv_sphere', name + '_tn', M_NAIL, th, loc=(-0.002, -0.014, 0.048), segments=10, ring_count=6, radius=1.0, scale=(0.008, 0.003, 0.009))
    ix = empty(name + '_ix', hd, loc=(0.03, -0.018, 0.034)); ix.scale = (1e-4,) * 3
    tube(name + '_i1', [(0, 0, 0), (0.0, 0.0, 0.06)], 0.0105, m, ix, seg=12)
    prim('uv_sphere', name + '_it', m, ix, loc=(0, 0, 0.06), segments=12, ring_count=8, radius=0.0105)
    prim('uv_sphere', name + '_in', M_NAIL, ix, loc=(0, -0.009, 0.056), segments=10, ring_count=6, radius=1.0, scale=(0.007, 0.003, 0.008))
    tube(name + '_wr', [(0.0, 0.01, -0.035), (0.0, 0.012, -0.075)], 0.026, m, hd, seg=16)
    lathe(name + '_cf', [(0.028, -0.07), (0.034, -0.07), (0.034, -0.1), (0.028, -0.1)], 24, M_TOGA, hd, loc=(0, 0.012, 0.0))
    return dict(root=rt, thumb=th, index=ix, hand=hd)


def fan(name, parent, loc, m, s=1.0):
    """a tiny spectator about 0.04 tall: a body and a head; returns its root (bob its z)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    prim('cone', name + '_b', m, rt, loc=(0, 0, 0.012), vertices=10, radius1=0.011, radius2=0.007, depth=0.024)
    prim('uv_sphere', name + '_h', M_SKIN, rt, loc=(0, 0, 0.03), segments=10, ring_count=6, radius=0.0068)
    return rt


def arena(name, parent, loc, s=1.0, n_fans=(22, 26, 30), arc=(R(-20), R(200)), seed=0):
    """a little Colosseum: sand floor, the arena wall, three tiers of seats round the back with fans, arches on the outside.
    returns dict root, fans [(root, base z, phase)], cloth list (empty)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rr = random.Random(seed)
    prim('cylinder', name + '_sd', M_SAND2, rt, loc=(0, 0, 0.005), vertices=64, radius=0.26, depth=0.01)
    def ring_seg(nm, r0, r1, z0, z1, m_, a0, a1, n=40):
        vs, fs = [], []
        for i in range(n + 1):
            a_ = a0 + (a1 - a0) * i / n; c_, s_ = math.cos(a_), math.sin(a_)
            vs += [(r0 * c_, r0 * s_, z0), (r1 * c_, r1 * s_, z0), (r1 * c_, r1 * s_, z1), (r0 * c_, r0 * s_, z1)]
        for i in range(n):
            b0, b1 = 4 * i, 4 * (i + 1)
            for q in range(4): fs.append((b0 + q, b0 + (q + 1) % 4, b1 + (q + 1) % 4, b1 + q))
        fs.append((0, 1, 2, 3)); fs.append((4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n))
        return mesh(nm, vs, fs, m_, rt, smooth_=False)
    ring_seg(name + '_pd', 0.26, 0.29, 0.0, 0.05, M_TRAV, 0, 2 * math.pi, 64)                          # the podium wall round the sand
    tiers = [(0.29, 0.35, 0.05, 0.075), (0.35, 0.41, 0.075, 0.1), (0.41, 0.47, 0.1, 0.125)]
    FANS = []
    for ti, (r0, r1, z0, z1) in enumerate(tiers):
        ring_seg(f'{name}_t{ti}', r0, r1, 0.0, z1, M_TRAVD if ti % 2 else M_TRAV, arc[0], arc[1], 40)
        n = n_fans[ti]
        for j in range(n):
            a_ = arc[0] + (arc[1] - arc[0]) * (j + 0.5 + 0.3 * rr.uniform(-1, 1)) / n; rm = (r0 + r1) / 2 + 0.008
            f_ = fan(f'{name}_f{ti}_{j}', rt, (rm * math.cos(a_), rm * math.sin(a_), z1), M_CROWD[rr.randrange(len(M_CROWD))], 1.0 + 0.15 * rr.random())
            f_.rotation_euler = (0, 0, a_ + math.pi / 2); FANS.append((f_, z1, rr.uniform(0, 6.28)))
    ring_seg(name + '_ow', 0.47, 0.5, 0.0, 0.2, M_TRAV, arc[0], arc[1], 40)                               # the outer wall with arches
    for j in range(16):
        a_ = arc[0] + (arc[1] - arc[0]) * (j + 0.5) / 16
        o = box(f'{name}_ac{j}', (0.035, 0.012, 0.06), (0.502 * math.cos(a_), 0.502 * math.sin(a_), 0.07), M_PIT, parent=rt); o.rotation_euler = (0, 0, a_ + math.pi / 2)
        o = box(f'{name}_ac2{j}', (0.03, 0.012, 0.045), (0.502 * math.cos(a_), 0.502 * math.sin(a_), 0.15), M_PIT, parent=rt); o.rotation_euler = (0, 0, a_ + math.pi / 2)
    return dict(root=rt, fans=FANS)


def roman(name, parent, loc, s=1.0, rz=0.0, m_toga=None, laurel=False, m_trim=None):
    """a Roman in a toga about 0.15 tall at s = 1 (feet on z = 0, facing -y); laurel = a gold-green wreath. returns dict root, arm_r"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    lathe(name + '_tg', [(0.0, 0.0), (0.03, 0.0), (0.026, 0.04), (0.022, 0.08), (0.02, 0.1), (0.012, 0.108), (0.0, 0.11)], 28, m_toga or M_TOGA, rt)
    if m_trim: tube(name + '_tr', [(-0.02, -0.012, 0.1), (0.0, -0.022, 0.06), (0.024, -0.016, 0.01)], 0.004, m_trim, rt, seg=8)
    prim('uv_sphere', name + '_h', M_SKIN, rt, loc=(0, 0, 0.125), segments=18, ring_count=10, radius=0.017)
    prim('uv_sphere', name + '_hr', M_TROUS, rt, loc=(0, 0.004, 0.131), segments=14, ring_count=8, radius=1.0, scale=(0.0175, 0.0175, 0.012))
    for sx in (-1, 1): prim('uv_sphere', f'{name}_e{sx}', M_HAT, rt, loc=(0.006 * sx, -0.016, 0.127), segments=8, ring_count=6, radius=0.0024)
    if laurel: lathe(name + '_lr', [(0.016, -0.003), (0.021, -0.003), (0.021, 0.003), (0.016, 0.003)], 24, M_LAUREL, rt, loc=(0, 0.002, 0.135))
    ar = empty(name + '_ar', rt, loc=(0.022, 0, 0.096))
    tube(name + '_a', [(0, 0, 0), (0.006, -0.01, -0.03), (0.004, -0.03, -0.045)], 0.0065, m_toga or M_TOGA, ar, seg=8)
    prim('uv_sphere', name + '_hn', M_SKIN, ar, loc=(0.004, -0.034, -0.047), segments=10, ring_count=6, radius=0.0065)
    return dict(root=rt, arm_r=ar)


def scroll(name, parent, loc, w=0.4, s=1.0, rz=0.0, m_txt=None, title=None, lines=6):
    """a parchment scroll lying open on a table: a left rod fixed, a right rod that rolls out; returns dict root, sheet (scale x 0..1), rod (move it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    tube(name + '_r0', [(-w / 2, -0.09, 0.012), (-w / 2, 0.09, 0.012)], 0.012, M_WOODDK, rt, seg=12)
    sh = empty(name + '_sh', rt, loc=(-w / 2, 0, 0.003))
    box(name + '_p', (w, 0.16, 0.003), (w / 2, 0, 0), M_PARCH, parent=sh)
    if title: text3d(name + '_tt', title, 0.022, (w / 2, 0.045, 0.002), (0, 0, 0), m_txt or M_SEPINK, sh, extrude=0.0006)
    for j in range(lines):
        box(f'{name}_l{j}', (w * (0.75 - 0.1 * (j % 3)), 0.006, 0.0008), (w / 2, 0.015 - 0.018 * j, 0.002), M_SEPINK, parent=sh)
    rd = empty(name + '_rd', rt, loc=(w / 2, 0, 0.012))
    tube(name + '_r1', [(0, -0.09, 0), (0, 0.09, 0)], 0.014, M_WOODDK, rd, seg=12)
    return dict(root=rt, sheet=sh, rod=rd, w=w)


def rudis(name, parent, loc, s=1.0, rot=(0, 0, 0)):
    """the wooden sword a gladiator got with his freedom, about 0.3 long at s = 1, lying flat (blade along +x)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = rot
    box(name + '_b', (0.22, 0.03, 0.008), (0.06, 0, 0), M_RUDIS, bv=0.003, parent=rt)
    prim('cone', name + '_p', M_RUDIS, rt, loc=(0.18, 0, 0), rot=(0, R(90), 0), vertices=4, radius1=0.021, radius2=0.0, depth=0.04).scale = (0.4, 1.0, 1.0)
    box(name + '_g', (0.012, 0.06, 0.012), (-0.055, 0, 0), M_RUDIS, bv=0.003, parent=rt)
    tube(name + '_h', [(-0.06, 0, 0), (-0.12, 0, 0)], 0.008, M_LEATHER, rt, seg=8)
    prim('uv_sphere', name + '_k', M_RUDIS, rt, loc=(-0.125, 0, 0), segments=10, ring_count=6, radius=0.012)
    return rt


def palm(name, parent, loc, s=1.0, rot=(0, 0, 0)):
    """a palm branch (the winner's prize) about 0.35 long at s = 1, lying flat along +x"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = rot
    tube(name + '_st', [(-0.17, 0, 0), (0.0, 0.0, 0.004), (0.17, 0.01, 0.0)], 0.004, M_PALM, rt, seg=6)
    for j in range(14):
        x_ = -0.1 + 0.019 * j; ln = 0.07 * (1 - abs(j - 6) / 9)
        for sy in (-1, 1):
            o = prim('cone', f'{name}_l{j}{sy}', M_PALM, rt, loc=(x_ + 0.02, sy * ln / 2, 0.003), rot=(R(90) * sy, 0, R(25) * sy), vertices=4, radius1=0.006, radius2=0.0, depth=ln)
            o.scale = (1.0, 0.3, 1.0)
    return rt


def hourglass(name, parent, loc, s=1.0):
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s)
    for z_ in (0.0, 0.14): prim('cylinder', f'{name}_e{z_}', M_WOODDK, rt, loc=(0, 0, z_), vertices=24, radius=0.045, depth=0.012)
    for j in range(3):
        a_ = 2 * math.pi * j / 3; tube(f'{name}_p{j}', [(0.038 * math.cos(a_), 0.038 * math.sin(a_), 0.0), (0.038 * math.cos(a_), 0.038 * math.sin(a_), 0.14)], 0.004, M_WOODDK, rt, seg=6)
    lathe(name + '_g', [(0.0, 0.006), (0.03, 0.01), (0.032, 0.03), (0.006, 0.07), (0.032, 0.11), (0.03, 0.13), (0.0, 0.134)], 24, M_CASEG, rt)
    sb = lathe(name + '_sb', [(0.0, 0.007), (0.028, 0.012), (0.02, 0.035), (0.0, 0.045)], 20, M_SAND2, rt)
    stp = lathe(name + '_st', [(0.0, 0.07), (0.006, 0.072), (0.026, 0.1), (0.027, 0.12), (0.0, 0.125)], 20, M_SAND2, rt)
    return dict(root=rt, bottom=sb, top=stp)


def clapper(name, parent, loc, s=1.0, rz=0.0):
    """a film clapperboard about 0.2 wide at s = 1; returns the top stick's pivot (rotation y opens it)"""
    rt = empty(name, parent, loc=loc); rt.scale = (s, s, s); rt.rotation_euler = (0, 0, rz)
    box(name + '_b', (0.2, 0.012, 0.14), (0, 0, 0.07), M_HAT, bv=0.003, parent=rt)
    for j in range(3): box(f'{name}_ln{j}', (0.17, 0.002, 0.004), (0, -0.007, 0.03 + 0.03 * j), M_WHITE, parent=rt)
    pv = empty(name + '_pv', rt, loc=(-0.1, 0, 0.145))
    box(name + '_s', (0.2, 0.014, 0.025), (0.1, 0, 0.0125), M_HAT, bv=0.002, parent=pv)
    for j in range(5): box(f'{name}_st{j}', (0.018, 0.003, 0.026), (0.02 + 0.04 * j, -0.007, 0.0125), M_WHITE, rot=(0, R(30), 0), parent=pv)
    return pv


def sparks(name, parent, n=10):
    return [prim('uv_sphere', f'{name}{k}', M_SPARK, parent, loc=(0, 0, -50), segments=6, ring_count=4, radius=1.0) for k in range(n)]


def sparks_frame(SP, centre, t, t0, seed=0, spread=0.12, dur=0.35):
    """a burst of sparks from `centre` (a Vector in the parent's frame) starting at t0"""
    u = (t - t0) / dur
    for k, o in enumerate(SP):
        if u <= 0 or u >= 1: o.location = (0, 0, -50); o.scale = (1e-4,) * 3; continue
        a_ = 2.4 * k + seed; el = 0.6 + 0.5 * h1(k + seed); v = spread * (0.6 + 0.6 * h1(k * 3 + seed))
        d_ = Vector((math.cos(a_) * math.cos(el), math.sin(a_) * math.cos(el) * 0.5, math.sin(el)))
        o.location = centre + d_ * v * u - Vector((0, 0, 0.12 * u * u)); o.scale = ((0.004 * (1 - u)) + 1e-4,) * 3
