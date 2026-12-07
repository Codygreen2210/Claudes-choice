
# ================================================================ the coat: one ordinary man's jacket (brown herringbone tweed, horn buttons) hanging by its
# collar loop on the third peg. Built as a loft (the body), two hanging sleeves, collar, lapels, a button stand and pocket flaps. A faint draft sways it.
M_TWEED = mat('tweed', (0.12, 0.085, 0.06), 0.95, sheen=0.3)
_cn = M_TWEED.node_tree; _cb = bsdf(M_TWEED); _ctc = coord(_cn, 'Object')
_csx = sepz(_cn, _ctc)
_hb = math_(_cn, 'SIGN', math_(_cn, 'SINE', math_(_cn, 'MULTIPLY', _csx.outputs['X'], 2 * math.pi / 0.03)))       # herringbone: diagonal twill that flips every 15 mm
_diag = math_(_cn, 'ADD', math_(_cn, 'MULTIPLY', _csx.outputs['X'], _hb), _csx.outputs['Z'])
_tw = math_(_cn, 'ABSOLUTE', math_(_cn, 'SINE', math_(_cn, 'MULTIPLY', _diag, 2 * math.pi / 0.006)))
_fl = tnoise(_cn, _ctc, 90.0, 4.0, 0.0); _fl2 = tnoise(_cn, _ctc, 6.0, 3.0, 0.0)
_tc = mixc(_cn, _tw, (0.022, 0.016, 0.012), (0.06, 0.043, 0.03))
_tc = mixc(_cn, math_(_cn, 'MULTIPLY', ramp_v(_cn, _fl, 0.66, 0.74), 0.5), _tc, (0.1, 0.075, 0.055))                      # flecks
_tc = mixc(_cn, math_(_cn, 'MULTIPLY', ramp_v(_cn, _fl2, 0.3, 0.7), 0.5), _tc, (0.05, 0.036, 0.026))                    # wear and shading
_cn.links.new(_tc, _cb.inputs['Base Color']); _cb.inputs['Sheen Tint'].default_value = (0.6, 0.5, 0.4, 1)
_tc = mixc(_cn, math_(_cn, 'MULTIPLY', _tw, 0.6), _tc, (0.085, 0.064, 0.046))               # the twill catches the light
_cn.links.new(_tc, _cb.inputs['Base Color'])
_wm = _cn.nodes.new('ShaderNodeMapping'); _wm.inputs['Scale'].default_value = (1.0, 1.0, 0.18); _cn.links.new(_ctc, _wm.inputs['Vector'])
_wr = tnoise(_cn, _wm.outputs[0], 28.0, 5.0, 0.8)                                             # creases: long soft wrinkles hanging down
_cbm = _cn.nodes.new('ShaderNodeBump'); _cbm.inputs['Strength'].default_value = 0.45; _cbm.inputs['Distance'].default_value = 0.0015
_cn.links.new(math_(_cn, 'ADD', math_(_cn, 'ADD', _tw, math_(_cn, 'MULTIPLY', _fl, 0.5)), math_(_cn, 'MULTIPLY', _wr, 1.6)), _cbm.inputs['Height']); _cn.links.new(_cbm.outputs['Normal'], _cb.inputs['Normal'])
M_LINING = mat('lining', (0.22, 0.17, 0.12), 0.5, sheen=0.3)
M_HORN = mat('horn', (0.05, 0.035, 0.025), 0.3, coat=0.5)

COAT = empty('coat', loc=PEGS[2] + Vector((0.0, -0.085, 0.01))); COAT.rotation_euler = (0, 0, math.pi); inn(COAT)
CL = 0.84                                                                  # length from the loop to the hem
def c_z(v): return -0.03 - v * CL
def c_w(v): return 0.045 + 0.225 * sm(min(v / 0.16, 1.0)) + 0.02 * v
def c_back(v): return lerp(0.03, -0.075, sm(min(v / 0.35, 1.0)))          # local y: towards the wall is negative (the back lies on the wall)
def c_depth(v): return lerp(0.035, 0.15, sm(min(v / 0.4, 1.0)))
def c_fold(u, v): return (0.022 * math.sin(u * math.pi * 2.6 + 0.6) + 0.012 * math.sin(u * math.pi * 5.3 + 1.7) + 0.006 * math.sin(u * math.pi * 9.1 + v * 4)) * sm(min(v / 0.45, 1.0))
NV_, NU_ = 70, 40
def _coat_body():
    vs = []; fs = []
    for i in range(NV_ + 1):
        v = i / NV_; z = c_z(v); w = c_w(v); yb = c_back(v); d = c_depth(v)
        ring = []
        for j in range(NU_):                                               # front, left to right
            u = -1 + 2 * j / (NU_ - 1); x = u * w * (1 - 0.04 * math.sin(v * 9 + u))
            yf = yb + d * (1 - abs(u) ** 2.6) ** 0.5 + c_fold(u, v) + 0.006 * math.sin(v * 31 + u * 4) * v
            ring.append((x, yf, z + 0.008 * math.sin(u * 7) * v ** 2))
        for j in range(NU_):                                               # back, right to left (flat on the wall, a little hang)
            u = 1 - 2 * j / (NU_ - 1); x = u * w
            ring.append((x, yb - 0.006 * (1 - u * u), z))
        vs += ring
    M = 2 * NU_
    for i in range(NV_):
        for j in range(M): j2 = (j + 1) % M; fs.append((i * M + j, i * M + j2, (i + 1) * M + j2, (i + 1) * M + j))
    o = mesh('coatbody', vs, fs, M_TWEED, COAT); o.data.materials.append(M_LINING)
    sl = o.modifiers.new('thick', 'SOLIDIFY'); sl.thickness = 0.006; sl.offset = -1.0
    subsurf(o, 1); return o
inn(_coat_body())
def _sleeve(sg):
    pts = []; n = 18
    for k in range(n + 1):
        s = k / n; v = 0.13 + 0.68 * s
        x = sg * (c_w(0.16) + 0.015 - 0.03 * s + 0.01 * math.sin(s * 5)); y = c_back(v) + c_depth(v) * 0.55 + 0.05 * s + 0.012 * math.sin(s * 7)
        pts.append((x, y, c_z(v) + 0.02))
    o = tube(f'sleeve{sg}', pts, lambda s: 0.068 - 0.014 * s + 0.004 * math.sin(s * 23), M_TWEED, COAT, seg=20, caps=False)
    o.data.materials.append(M_LINING); sl = o.modifiers.new('thick', 'SOLIDIFY'); sl.thickness = 0.005; sl.offset = 1.0; subsurf(o, 1)
    return o
SLEEVES = [inn(_sleeve(-1)), inn(_sleeve(1))]
# collar: a rolled band round the top; lapels down the front; the button stand with four horn buttons; pocket flaps
_cy0 = c_back(0.03) + 0.012; _cyf = c_back(0.075) + c_depth(0.075) + 0.006
_cpts = [(-0.058, _cyf, c_z(0.085)), (-0.075, lerp(_cy0, _cyf, 0.55), -0.06), (-0.082, _cy0, -0.04)] + \
        [(0.082 * math.cos(a_), _cy0 - 0.008 * math.sin(a_), -0.034 + 0.012 * math.sin(a_)) for a_ in np.linspace(math.pi * 0.9, math.pi * 0.1, 9)] + \
        [(0.082, _cy0, -0.04), (0.075, lerp(_cy0, _cyf, 0.55), -0.06), (0.058, _cyf, c_z(0.085))]
inn(tube('collar', _cpts, 0.012, M_TWEED, COAT, seg=10))      # stands up behind the neck, then runs down the front into the lapels (open at the throat)
for sg in (-1, 1):                                                         # lapels: tweed flaps folded back from the collar to the top button, a notch at the top
    pts = [(0.0, 0.07), (0.06, 0.075), (0.095, 0.1), (0.1, 0.15), (0.085, 0.23), (0.045, 0.32), (0.018, 0.36)]
    vs = []; fs = []
    for k, (xx, v) in enumerate(pts):
        y0 = c_back(v) + c_depth(v) * (1 - (xx / c_w(v)) ** 2.6) ** 0.5 + c_fold(sg * xx / c_w(v), v) + 0.004
        vs += [(sg * 0.012, y0 + 0.003, c_z(v)), (sg * xx, y0 + 0.008, c_z(v))] if k else [(sg * 0.012, y0, c_z(v)), (sg * 0.03, y0, c_z(v))]
    for k in range(len(pts) - 1): fs.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) if sg > 0 else (2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    lp = mesh(f'lapel{sg}', vs, fs, M_TWEED, COAT); sl = lp.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.004; sl.offset = 1.0; inn(lp)
    inn(tube(f'lapedge{sg}', [(sg * xx, c_back(v) + c_depth(v) * (1 - (xx / c_w(v)) ** 2.6) ** 0.5 + c_fold(sg * xx / c_w(v), v) + 0.011, c_z(v)) for xx, v in pts[1:]], 0.0035, M_TWEED, COAT, seg=6))
inn(tube('placket', [(0.0, c_back(v) + c_depth(v) + 0.006, c_z(v)) for v in np.linspace(0.34, 0.99, 12)], 0.012, M_TWEED, COAT, seg=8))
BUTTONS = []
for k, v in enumerate((0.38, 0.5, 0.62, 0.74)):
    b_ = prim('cylinder', f'button{k}', M_HORN, COAT, loc=(0.035, c_back(v) + c_depth(v) + 0.017, c_z(v)), rot=(R(90), 0, 0), vertices=16, radius=0.012, depth=0.006); BUTTONS.append(inn(b_))
for sg in (-1, 1):
    v = 0.66; inn(box(f'pocket{sg}', (0.15, 0.012, 0.05), (sg * 0.13, c_back(v) + c_depth(v) * 0.9 + 0.012, c_z(v)), M_TWEED, parent=COAT, bv=0.004))
inn(tube('hangloop', [(-0.02, c_back(0.0) - 0.01, -0.035), (-0.012, c_back(0.0) + 0.0, 0.02), (0.012, c_back(0.0) + 0.0, 0.02), (0.02, c_back(0.0) - 0.01, -0.035)], 0.004, M_LINING, COAT, seg=6))
def coat_draft(t, k=1.0):
    COAT.rotation_euler = (R(0.5) * math.sin(t * 0.8) * k, R(0.7) * math.sin(t * 0.55 + 1.0) * k, math.pi + R(0.6) * math.sin(t * 0.43) * k)
    for j, sv in enumerate(SLEEVES): sv.rotation_euler = (R(1.2) * math.sin(t * 0.9 + j * 1.7) * k, 0, 0)
