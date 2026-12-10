# ================================================================ late-1970s New York traffic: boxy sedans and yellow cabs (no badges), built facing +x, wheels on z = 0
M_CHROME = mat('chrome', (0.85, 0.86, 0.88), 0.15, 1.0); haze(M_CHROME)
M_TIRE = mat('tire', (0.03, 0.03, 0.03), 0.75); haze(M_TIRE)
M_CGLASS = mat('carglass', (0.05, 0.06, 0.07), 0.05, 0.3, coat=1.0); haze(M_CGLASS)
M_TAIL = mat('taillamp', (0.5, 0.02, 0.02), 0.3, emit=(1.0, 0.05, 0.02), estr=0.0)
M_HEADL = mat('headlamp', (0.9, 0.9, 0.85), 0.08, emit=(1.0, 0.95, 0.85), estr=0.0)
M_TOPSIGN = mat('cabsign', (0.95, 0.92, 0.85), 0.4, emit=(1.0, 0.9, 0.7), estr=0.0)
def car(name, col, cab=False):
    root = empty(name); paint = mat(name + '_paint', col, 0.3, 0.15, coat=0.8); haze(paint)
    L_, W_, H1 = 5.3, 1.95, 0.95
    box(name + '_body', (L_, W_, 0.62), (0, 0, 0.62), paint, bv=0.08, parent=root)
    box(name + '_hood', (1.7, W_ - 0.05, 0.12), (1.75, 0, 0.94), paint, bv=0.04, parent=root)
    box(name + '_trunk', (1.2, W_ - 0.05, 0.12), (-2.0, 0, 0.94), paint, bv=0.04, parent=root)
    cabin = box(name + '_cabin', (2.4, W_ - 0.16, 0.56), (-0.25, 0, 1.25), M_CGLASS, bv=0.08, parent=root)
    box(name + '_roof', (2.0, W_ - 0.12, 0.08), (-0.3, 0, 1.55), paint, bv=0.03, parent=root)
    for s in (-1, 1):
        for px_ in (0.92, -0.25, -1.42): box(f'{name}_pil{px_}{s}', (0.12, 0.06, 0.5), (px_, s * (W_ / 2 - 0.09), 1.27), paint, parent=root)
    for bx in (2.7, -2.7): box(f'{name}_bump{bx}', (0.14, W_ + 0.04, 0.16), (bx, 0, 0.42), M_CHROME, bv=0.03, parent=root)
    box(name + '_grille', (0.05, 1.3, 0.28), (2.66, 0, 0.72), M_CHROME, parent=root)
    for s in (-1, 1):
        box(f'{name}_hl{s}', (0.05, 0.3, 0.2), (2.67, s * 0.78, 0.72), M_HEADL, parent=root)
        box(f'{name}_tl{s}', (0.05, 0.4, 0.16), (-2.66, s * 0.72, 0.74), M_TAIL, parent=root)
    for wx in (1.65, -1.6):
        for s in (-1, 1):
            prim('cylinder', f'{name}_tire{wx}{s}', M_TIRE, root, loc=(wx, s * 0.86, 0.34), rot=(R(90), 0, 0), radius=0.34, depth=0.24, vertices=24)
            prim('cylinder', f'{name}_hub{wx}{s}', M_CHROME, root, loc=(wx, s * 0.985, 0.34), rot=(R(90), 0, 0), radius=0.16, depth=0.02, vertices=16)
    if cab:
        box(name + '_sign', (0.25, 0.9, 0.24), (-0.3, 0, 1.72), M_TOPSIGN, bv=0.03, parent=root)
        box(name + '_stripe', (L_ - 0.2, W_ + 0.01, 0.06), (0, 0, 0.82), mat(name + '_chk', (0.03, 0.03, 0.03), 0.4), parent=root)
    return root
_CC = [((0.95, 0.66, 0.05), True), ((0.95, 0.66, 0.05), True), ((0.28, 0.17, 0.08), False), ((0.95, 0.66, 0.05), True), ((0.62, 0.58, 0.45), False),
       ((0.3, 0.32, 0.16), False), ((0.95, 0.66, 0.05), True), ((0.35, 0.06, 0.05), False), ((0.1, 0.14, 0.28), False), ((0.95, 0.66, 0.05), True),
       ((0.72, 0.7, 0.66), False), ((0.95, 0.66, 0.05), True)]
CARS = [car('car%d' % i, c_, cb) for i, (c_, cb) in enumerate(_CC)]
CAR_PARTS = {c.name: [c] + list(c.children_recursive) for c in CARS}
def car_show(c, on):
    for o in CAR_PARTS[c.name]: o.hide_render = not on
# routes: Lexington Avenue runs one way south (-y) past the tower; 53rd Street runs one way east (+x) at the south side of the plaza
_LEXL = [AV_X0 - 4.6, AV_X0 - 1.5, AV_X0 + 1.5, AV_X0 + 4.6]
CAR_RUN = []
for i, c in enumerate(CARS):
    if i < 8: CAR_RUN.append(('lex', _LEXL[i % 4], 70.0 + 47.0 * i + (13.0 if i % 2 else 0.0), lerp(11.0, 14.5, h1(i))))
    else: CAR_RUN.append(('st53', ST_Y0 + (-2.2 if i % 2 else 2.2), -260.0 + 58.0 * (i - 8), lerp(9.0, 12.0, h1(i + 5))))
CAR_RUN[0] = ('lex', AV_X0 + 4.6, -66.0, 13.5)
CAR_RUN[1] = ('lex', AV_X0 + 1.5, -30.0, 12.0)          # the cab that sweeps past the camera in the first second
def car_mat(i, t):
    kind, lane, s0, v = CAR_RUN[i]
    if kind == 'lex':
        y = s0 - v * t; y = (y + 420.0) % 840.0 - 420.0 if i else y
        return Matrix.Translation((lane, y, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')
    x = s0 + v * t; x = (x + 420.0) % 840.0 - 420.0
    return Matrix.Translation((x, lane, 0.0))
def cars_frame(t, on, night):
    for i, c in enumerate(CARS):
        car_show(c, on)
        if on: c.matrix_world = car_mat(i, t)
    M_HEADL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8.0 * night
    M_TAIL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4.0 * night
    M_TOPSIGN.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.0 * night
