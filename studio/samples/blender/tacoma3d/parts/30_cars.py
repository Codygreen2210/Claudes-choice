# ================================================================ late-1930s sedans (fictional, no badges), built facing +x, wheels on z = 0. Coatsworth's is black, with
# Tubby (his daughter's cocker spaniel) in the back seat at the left rear window. Joyriders in other colours ride the summer waves.
def loftx(name, st, m, seg=32, parent=None):
    """stations (x, w, h, zc, n): superellipse |y/w|^n + |(z-zc)/h|^n = 1 at each x"""
    vs = []; fs = []
    for (x, w, h, zc, n) in st:
        for k in range(seg):
            a_ = 2 * math.pi * k / seg; c_, s_ = math.cos(a_), math.sin(a_)
            vs.append((x, w * math.copysign(abs(c_) ** (2.0 / n), c_), zc + h * math.copysign(abs(s_) ** (2.0 / n), s_)))
    ns = len(st)
    for i in range(ns - 1):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    c0 = len(vs); vs.append((st[0][0], 0, st[0][3])); fs += [(c0, (k + 1) % seg, k) for k in range(seg)]
    c1 = len(vs); vs.append((st[-1][0], 0, st[-1][3])); b_ = (ns - 1) * seg; fs += [(c1, b_ + k, b_ + (k + 1) % seg) for k in range(seg)]
    o = mesh(name, vs, fs, m, parent); return o
def half_ell(name, m, c, s, parent=None, seg=24):
    """the top half of an ellipsoid (a fender)"""
    vs = []; fs = []; nr = 8
    for j in range(nr + 1):
        ph_ = (math.pi / 2) * j / nr
        for k in range(seg): a_ = 2 * math.pi * k / seg; vs.append((c[0] + s[0] * math.cos(ph_) * math.cos(a_), c[1] + s[1] * math.cos(ph_) * math.sin(a_), c[2] + s[2] * math.sin(ph_)))
    for j in range(nr):
        for k in range(seg): k2 = (k + 1) % seg; fs.append((j * seg + k, j * seg + k2, (j + 1) * seg + k2, (j + 1) * seg + k))
    o = mesh(name, vs, fs, m, parent); sol = o.modifiers.new('th', 'SOLIDIFY'); sol.thickness = 0.03; return o
M_CHROME = mat('chrome', (0.85, 0.86, 0.88), 0.12, 1.0)
M_TIRE = mat('tire', (0.03, 0.03, 0.03), 0.75)
M_CGLASS = mat('carglass', (0.6, 0.65, 0.66), 0.03, trans=1.0, ior=1.5)
M_SEAT = mat('seat', (0.09, 0.07, 0.06), 0.8, sheen=0.4)
M_HEADL = mat('headlamp', (0.9, 0.9, 0.85), 0.08, emit=(1.0, 0.95, 0.85), estr=0.0)
def car(name, col):
    root = empty(name); paint = mat(name + '_paint', col, 0.24, 0.2, coat=1.0); haze(paint)
    # the lower body: a long hood, the body under the windows, a sloped trunk
    st = [(2.42, 0.34, 0.22, 0.82, 2.4), (2.3, 0.4, 0.3, 0.84, 2.6), (1.9, 0.44, 0.33, 0.87, 2.8), (1.2, 0.5, 0.35, 0.9, 3.0), (0.95, 0.74, 0.33, 0.85, 3.2),
          (0.6, 0.82, 0.32, 0.83, 3.6), (-1.0, 0.83, 0.32, 0.83, 3.6), (-1.7, 0.81, 0.31, 0.82, 3.4), (-2.1, 0.74, 0.27, 0.76, 3.0), (-2.38, 0.6, 0.16, 0.66, 2.6)]
    loftx(name + '_body', st, paint, 32, root)
    # the cabin: roof, pillars, glass, two seat backs, a dark floor (seen through the windows)
    rf = box(name + '_roof', (2.3, 1.5, 0.12), (-0.48, 0, 1.69), paint, bv=0.05, parent=root); subsurf(rf, 2)
    for (px, rot_) in ((0.78, R(-22)), (-0.12, 0.0), (-1.58, R(25))):
        for s in (-1, 1): box(f'{name}_pil{px}{s}', (0.1, 0.07, 0.6), (px, s * 0.74, 1.4), paint, rot=(0, rot_, 0), parent=root)
    box(name + '_belt', (2.5, 1.6, 0.06), (-0.45, 0, 1.14), paint, bv=0.02, parent=root)
    door = empty(name + '_door', root, loc=(0.74, 0.8, 0.0))              # the driver's door (left side, +y), hinged at its front edge
    box(name + '_doorp', (0.86, 0.05, 0.6), (-0.43, 0.04, 0.84), paint, bv=0.02, parent=door)
    box(name + '_doorg', (0.8, 0.012, 0.42), (-0.43, -0.065, 1.38), M_CGLASS, parent=door)
    box(name + '_doorh', (0.12, 0.03, 0.025), (-0.75, 0.08, 1.0), M_CHROME, parent=door)
    for s in (-1, 1):
        if s < 0: box(f'{name}_glf{s}', (0.84, 0.012, 0.42), (0.33, s * 0.735, 1.38), M_CGLASS, parent=root)
        box(f'{name}_glr{s}', (1.36, 0.012, 0.42), (-0.85, s * 0.735, 1.38), M_CGLASS, parent=root)
    box(name + '_gwind', (0.012, 1.44, 0.5), (0.86, 0, 1.39), M_CGLASS, rot=(0, R(-22), 0), parent=root)
    box(name + '_grear', (0.012, 1.2, 0.36), (-1.67, 0, 1.4), M_CGLASS, rot=(0, R(25), 0), parent=root)
    box(name + '_seatf', (0.2, 1.36, 0.45), (0.0, 0, 1.3), M_SEAT, bv=0.05, parent=root)
    box(name + '_seatr', (0.25, 1.36, 0.42), (-1.45, 0, 1.28), M_SEAT, bv=0.05, parent=root)
    box(name + '_floor', (2.4, 1.44, 0.04), (-0.45, 0, 1.12), M_SEAT, parent=root)
    # fenders (the 30s teardrops), running boards, wheels, lamps, grille, bumpers
    for fx in (1.55, -1.45):
        for s in (-1, 1): half_ell(f'{name}_fen{fx}{s}', paint, (fx, s * 0.82, 0.42), (0.68, 0.17, 0.36), root)
    for s in (-1, 1): box(f'{name}_rb{s}', (1.9, 0.2, 0.04), (0.05, s * 0.86, 0.38), M_TIRE, parent=root)
    for wx in (1.55, -1.45):
        for s in (-1, 1):
            prim('cylinder', f'{name}_tire{wx}{s}', M_TIRE, root, loc=(wx, s * 0.82, 0.36), rot=(R(90), 0, 0), radius=0.36, depth=0.17, vertices=28)
            prim('cylinder', f'{name}_hub{wx}{s}', M_CHROME, root, loc=(wx, s * 0.915, 0.36), rot=(R(90), 0, 0), radius=0.17, depth=0.02, vertices=20)
    for s in (-1, 1):
        prim('uv_sphere', f'{name}_hl{s}', M_CHROME, root, loc=(2.18, s * 0.6, 0.98), segments=16, ring_count=8, radius=0.13, scale=(1.3, 1, 1))
        prim('cylinder', f'{name}_hlg{s}', M_HEADL, root, loc=(2.34, s * 0.6, 0.98), rot=(0, R(90), 0), radius=0.11, depth=0.02, vertices=20)
    for k in range(9): box(f'{name}_gr{k}', (0.03, 0.025, 0.5), (2.43, -0.28 + 0.07 * k, 0.8), M_CHROME, parent=root)
    for bx in (2.6, -2.52): box(f'{name}_bump{bx}', (0.09, 1.7, 0.12), (bx, 0, 0.5), M_CHROME, bv=0.03, parent=root)
    prim('cylinder', name + '_spare', M_TIRE, root, loc=(-2.5, 0, 0.82), rot=(0, R(90 - 20), 0), radius=0.35, depth=0.18, vertices=28)
    return root
CAR_C = car('car_coats', (0.02, 0.022, 0.025))
JOY = [car('car_joy0', (0.18, 0.32, 0.22)), car('car_joy1', (0.62, 0.55, 0.38)), car('car_joy2', (0.08, 0.13, 0.3)), car('car_joy3', (0.42, 0.06, 0.05))]
CAR_PARTS = {c.name: [c] + list(c.children_recursive) for c in [CAR_C] + JOY}
def car_show(c, on):
    for o in CAR_PARTS[c.name]: o.hide_render = not on

# ---------------------------------------------------------------- Tubby: a buff cocker spaniel, head and front paws up on the rear window sill (left side)
M_DOG = mat('dog', (0.55, 0.36, 0.17), 0.85, sheen=0.8); M_DOGEAR = mat('dogear', (0.42, 0.25, 0.11), 0.9, sheen=0.9); M_DOGD = mat('dogdark', (0.012, 0.01, 0.01), 0.25); M_DOGE = mat('dogeye', (0.02, 0.015, 0.01), 0.05, coat=1.0)
DOG = empty('tubby', CAR_C, loc=(-1.0, 0.36, 1.12))                   # sitting on the back seat, head at the open window (car's +y side)
M_COLLAR = mat('collar', (0.6, 0.06, 0.05), 0.5); M_TONGUE = mat('tongue', (0.85, 0.35, 0.38), 0.35, coat=0.6)
prim('uv_sphere', 'dogbody', M_DOG, DOG, loc=(0.0, -0.05, 0.12), segments=20, ring_count=12, radius=1.0, scale=(0.15, 0.2, 0.15))
prim('uv_sphere', 'doghead', M_DOG, DOG, loc=(0.0, 0.16, 0.38), segments=22, ring_count=14, radius=1.0, scale=(0.09, 0.1, 0.1))
prim('uv_sphere', 'dogmuzzle', M_DOG, DOG, loc=(0.0, 0.27, 0.35), segments=18, ring_count=10, radius=1.0, scale=(0.05, 0.08, 0.05))
prim('uv_sphere', 'dognose', M_DOGD, DOG, loc=(0.0, 0.345, 0.37), segments=12, ring_count=8, radius=1.0, scale=(0.027, 0.02, 0.022))
prim('uv_sphere', 'dogtongue', M_TONGUE, DOG, loc=(0.0, 0.3, 0.305), rot=(R(25), 0, 0), segments=12, ring_count=8, radius=1.0, scale=(0.025, 0.04, 0.008))
prim('cylinder', 'dogcollar', M_COLLAR, DOG, loc=(0.0, 0.1, 0.27), rot=(R(-25), 0, 0), radius=0.072, depth=0.022, vertices=20)
for s in (-1, 1):
    prim('uv_sphere', f'dogear{s}', M_DOGEAR, DOG, loc=(s * 0.085, 0.13, 0.31), rot=(R(-12), s * R(-6), 0), segments=16, ring_count=12, radius=1.0, scale=(0.028, 0.065, 0.135))
    prim('uv_sphere', f'dogeye{s}', M_DOGE, DOG, loc=(s * 0.042, 0.245, 0.41), segments=12, ring_count=8, radius=0.015)
    prim('uv_sphere', f'dogpaw{s}', M_DOG, DOG, loc=(s * 0.06, 0.26, 0.2), segments=12, ring_count=8, radius=1.0, scale=(0.035, 0.07, 0.035))
DOG_PARTS = [DOG] + list(DOG.children_recursive)
# a soft light inside Coatsworth's car so Tubby reads through the glass in the close ride-along
DOGLT = bpy.data.objects.new('doglight', bpy.data.lights.new('doglight', 'POINT')); S.collection.objects.link(DOGLT); DOGLT.parent = CAR_C
DOGLT.location = (-0.3, 0.0, 1.55); DOGLT.data.energy = 0.0; DOGLT.data.shadow_soft_size = 0.4; DOGLT.data.color = (1.0, 0.92, 0.8)
DOGLT.visible_glossy = False
_glr = bpy.data.objects['car_coats_glr1']; _glr.hide_render = True; CAR_PARTS['car_coats'].remove(_glr)      # his rear window (Tubby's side) is rolled down
