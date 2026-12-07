
# ================================================================ the log and the slate. The keepers' log lies open on the kitchen table: the last page is headed
# 13th December 1900 (the last log entries, NRS), a few lines of ink, then nothing. The slate hangs on the north wall by the dresser: the 15th,
# 9 a.m., and the words Muirhead quoted from it ("the lamp was cleaned. The fountain full. Blinds on the windows etc."). Fonts: OFL (assets/).
F_INK = bpy.data.fonts.load(asset('CrimsonPro-Italic.ttf')); F_CHALK = bpy.data.fonts.load(asset('NothingYouCouldDo-Regular.ttf'))
M_PAGE = noisy(mat('page', (0.78, 0.72, 0.58), 0.75), 30.0, 0.12, 0.05)
M_INK = mat('ink', (0.03, 0.025, 0.04), 0.4)
M_LCOVER = noisy(mat('logcover', (0.12, 0.05, 0.035), 0.55, coat=0.2), 25.0, 0.2, 0.1)
M_SLATE = noisy(mat('slate', (0.035, 0.04, 0.045), 0.7), 18.0, 0.25, 0.15)
M_CHALK = mat('chalk', (0.75, 0.75, 0.72), 0.9)
M_RULE = mat('rule', (0.35, 0.42, 0.55), 0.6)
def words(nm_, txt, font, size, loc, rot, m_, parent=None, sp=1.0):
    cu = bpy.data.curves.new(nm_, 'FONT'); cu.body = txt; cu.font = font; cu.size = size; cu.space_line = sp; cu.align_x = 'LEFT'
    o = bpy.data.objects.new(nm_, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m_)
    if parent: o.parent = parent
    return o
# ---- the log book, open, spine along x; page space: x across the spread, y down the page (towards you), z up
LOGB = empty('logbook', loc=TB + Vector((-0.5, -0.28, 0.777))); LOGB.rotation_euler = (0, 0, R(-6)); inn(LOGB)
PW, PH = 0.21, 0.3
def _page(nm_, sg):
    vs = []; fs = []; nu, nv = 14, 6
    for j in range(nv + 1):
        for i in range(nu + 1):
            x = sg * PW * i / nu; y = (j / nv - 0.5) * PH; z = 0.012 + 0.018 * math.sin(math.pi * min(i / nu * 1.6, 1.0)) * (1 - 0.6 * i / nu)   # pages curl up from the spine
            vs.append((x, y, z))
    for j in range(nv):
        for i in range(nu): a0 = j * (nu + 1) + i; fs.append((a0, a0 + 1, a0 + nu + 2, a0 + nu + 1) if sg > 0 else (a0, a0 + nu + 1, a0 + nu + 2, a0 + 1))
    return inn(mesh(nm_, vs, fs, M_PAGE, LOGB))
_page('pageL', -1); _page('pageR', 1)
inn(box('logcov', (2 * PW + 0.03, PH + 0.03, 0.01), (0, 0, 0.004), M_LCOVER, parent=LOGB))
for k in range(4): inn(box(f'logleaf{k}', (2 * PW - 0.01, PH - 0.006, 0.0025), (0, 0, 0.011 - 0.002 * k), M_PAGE, parent=LOGB))   # page edges
def pz(x): return 0.012 + 0.018 * math.sin(math.pi * min(abs(x) / PW * 1.6, 1.0)) * (1 - 0.6 * abs(x) / PW) + 0.0012
for k in range(13):                                                     # faint ruled lines on the right-hand page
    y = PH / 2 - 0.035 - k * 0.019
    inn(tube(f'lrule{k}', [(0.012 + PW * s_, -y, pz(0.012 + PW * s_)) for s_ in np.linspace(0.0, 0.9, 8)], 0.00035, M_RULE, LOGB, seg=4))
# left page: earlier days, full (handwriting too small to read: wavy ink strokes); right page: the 13th, three lines, then blank
_rs2 = np.random.RandomState(13)
def scribble(nm_, x0, x1, y, side):
    pts = []; n = int((x1 - x0) / 0.004)
    for i in range(n):
        x = x0 + (x1 - x0) * i / n; pts.append((side * x, y + 0.0016 * math.sin(i * 2.3 + _rs2.rand() * 3) + 0.0009 * _rs2.randn(), pz(x) + 0.0003))
    inn(tube(nm_, pts, 0.00045, M_INK, LOGB, seg=4))
for k in range(12):
    y = PH / 2 - 0.035 - k * 0.019; xs = 0.02; xe = PW * (0.55 + 0.35 * _rs2.rand())
    scribble(f'lscL{k}', xs, xe, y, -1)
words('logdate', '13th December 1900', F_INK, 0.017, (0.022, PH / 2 - 0.03, 0.0325), (0, 0, 0), M_INK, LOGB)   # above the page curl (it sank into it); inn(bpy.data.objects['logdate'])
for k in range(3):
    y = PH / 2 - 0.035 - (k + 1) * 0.019; scribble(f'lscR{k}', 0.02, PW * (0.8 - 0.15 * k), y, 1)
# ---- the slate on the north wall, right of the dresser
SLATE_P = Vector((-2.85, IY1 - 0.035, FL + 1.42))                   # plain wall between the last kitchen window and the lobby partition
SLATE = empty('slate', loc=SLATE_P); SLATE.rotation_euler = (R(90), R(1.5), 0); inn(SLATE)  # slate space: x across, y up, z out of the wall (towards -y world)
inn(box('slateboard', (0.44, 0.32, 0.012), (0, 0, 0), M_SLATE, parent=SLATE))
for nm_, sz, lc in (('sfT', (0.5, 0.035, 0.022), (0, 0.178, 0)), ('sfB', (0.5, 0.035, 0.022), (0, -0.178, 0)), ('sfL', (0.035, 0.32, 0.022), (-0.235, 0, 0)), ('sfR', (0.035, 0.32, 0.022), (0.235, 0, 0))):
    inn(box(nm_, sz, lc, M_DWOOD, parent=SLATE))
inn(tube('slatecord', [(-0.15, 0.19, 0.0), (0.0, 0.29, 0.003), (0.15, 0.19, 0.0)], 0.0025, M_ROPE if 'M_ROPE' in globals() else M_DWOOD, SLATE, seg=6))
_sl = words('slatetxt', '15th Dec.   9 a.m.\nBar.  ~~~   Ther.  ~~\nWind  ~~~~\nLamp cleaned.\nFountain full.\nBlinds on windows', F_CHALK, 0.028,
            (-0.195, 0.12, 0.0075), (0, 0, 0), M_CHALK, SLATE, sp=1.05); inn(_sl)
inn(box('chalkstick', (0.05, 0.009, 0.009), (0.12, -0.19, 0.012), M_CHALK, parent=SLATE))
inn(box('chalkledge', (0.46, 0.03, 0.012), (0, -0.2, 0.012), M_DWOOD, parent=SLATE))
