
# ================================================================ set: a museum hall (x -4..30.8), the guillotine story in exhibits along the back wall
def brick_mat(name, c1, c2, mortar, scale=1.0, rough=0.85, plane='xz', bump=0.6, row=0.5, w=0.5, mortar_w=0.02, seed=0.0):
    m = mat(name, c1, rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(coord(nt, 'Object'), mp.inputs['Vector'])
    if plane == 'xz': mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0)
    mp.inputs['Location'].default_value = (seed, seed * 0.7, 0)
    br = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = mortar_w; br.inputs['Brick Width'].default_value = w; br.inputs['Row Height'].default_value = row
    br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1); br.inputs['Mortar'].default_value = (*mortar, 1)
    br.inputs['Mortar Smooth'].default_value = 0.3; br.offset = 0.5
    nz = tnoise(nt, mp.outputs['Vector'], 6.0, 8.0); dirt = tnoise(nt, mp.outputs['Vector'], 1.3, 4.0)
    col = mixc(nt, math_(nt, 'MULTIPLY', nz, 0.45), br.outputs['Color'], tuple(c * 0.55 for c in c2))
    col = mixc(nt, ramp_v(nt, dirt, 0.45, 0.75), col, tuple(c * 0.6 for c in c1))
    nt.links.new(col, b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.02
    nt.links.new(math_(nt, 'ADD', math_(nt, 'MULTIPLY', br.outputs['Fac'], -1.0), math_(nt, 'MULTIPLY', tnoise(nt, mp.outputs['Vector'], 25.0, 6.0), 0.25)), bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return m


def text3d(name, body, size, loc, rot, m, parent=None, extrude=0.004, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    try: cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')
    except Exception: pass
    o = bpy.data.objects.new(name, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    if parent: o.parent = parent
    return o


# ---------------------------------------------------------------- materials
M_WOODF = brick_mat('woodfloor', (0.30, 0.17, 0.08), (0.24, 0.13, 0.06), (0.12, 0.06, 0.03), 1.0, rough=0.35, plane='xy', bump=0.25, row=0.16, w=1.8, mortar_w=0.006, seed=2.0)
M_WOODF.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.35
M_PLASTER = noisy(mat('plaster', (0.50, 0.47, 0.43), 0.8), 3.0, 0.12)
M_WAINS = noisy(mat('wains', (0.13, 0.05, 0.035), 0.6, coat=0.06), 20.0, 0.15)
M_CEIL = noisy(mat('ceil', (0.30, 0.29, 0.27), 0.9), 2.0, 0.1)
M_BRASS = mat('brass', (0.78, 0.55, 0.22), 0.28, 1.0)
M_WOOD = noisy(mat('wood', (0.26, 0.14, 0.065), 0.55, coat=0.15), 14.0, 0.3)
M_WOODDK = noisy(mat('wooddk', (0.08, 0.045, 0.025), 0.5, coat=0.12), 14.0, 0.3)
M_PAPER = noisy(mat('paper', (0.80, 0.74, 0.60), 0.8), 8.0, 0.08)
M_PARCH = noisy(mat('parch', (0.72, 0.6, 0.4), 0.85), 6.0, 0.18)
M_INK = mat('ink', (0.01, 0.01, 0.012), 0.3); M_GREY = mat('greyink', (0.22, 0.22, 0.22), 0.6)
M_GOLD = mat('gold', (0.85, 0.62, 0.25), 0.25, 1.0)
M_PLAQ = mat('plaq', (0.06, 0.05, 0.045), 0.5); M_GILT = mat('gilt', (0.9, 0.7, 0.32), 0.3, 1.0)
M_BLACK = mat('blackm', (0.02, 0.02, 0.02), 0.6); M_IRON = noisy(mat('iron', (0.06, 0.06, 0.065), 0.55, 0.8), 30.0, 0.3)
M_RED = mat('red', (0.55, 0.04, 0.04), 0.6); M_WHITE = mat('white', (0.85, 0.84, 0.80), 0.6)
M_STAMP = mat('stamp', (0.75, 0.04, 0.03), 0.6)
M_GREENINK = mat('greenink', (0.02, 0.32, 0.07), 0.5)
M_REDV = noisy(mat('redv', (0.42, 0.02, 0.03), 0.8, sheen=0.5), 40.0, 0.2)
M_STEEL = mat('steel', (0.6, 0.61, 0.63), 0.25, 1.0); M_LEATHER = noisy(mat('leather', (0.16, 0.08, 0.035), 0.45, coat=0.2), 40.0, 0.2)
M_EYE = mat('eye', (0.01, 0.01, 0.01), 0.05, coat=1.0); M_HOLE = emis('hole', (0, 0, 0), 0.0)
M_MARBLE = noisy(mat('marble', (0.82, 0.8, 0.76), 0.3, coat=0.2), 5.0, 0.08)
M_STONE = noisy(mat('stone', (0.2, 0.18, 0.16), 0.85), 9.0, 0.3)
M_LAND2 = noisy(mat('land2', (0.55, 0.5, 0.42), 0.8), 7.0, 0.12)
M_SEA = noisy(mat('sea', (0.08, 0.22, 0.38), 0.5), 4.0, 0.15); M_LAND = noisy(mat('land', (0.68, 0.56, 0.36), 0.8), 7.0, 0.15)
M_BLUEP = noisy(mat('bluep', (0.03, 0.12, 0.32), 0.7), 5.0, 0.12); M_CHALK = mat('chalk', (0.85, 0.9, 0.95), 0.6)
M_SQ1 = mat('sq1', (0.75, 0.68, 0.52), 0.4); M_SQ2 = mat('sq2', (0.16, 0.09, 0.05), 0.4)
M_PAWNW = mat('pawnw', (0.82, 0.78, 0.68), 0.35, coat=0.3); M_PAWNB = noisy(mat('pawnb', (0.35, 0.2, 0.09), 0.4, coat=0.3), 20.0, 0.3)
M_FLAME = emis('flame', (1.0, 0.16, 0.0), 1.8); M_FLAME2 = emis('flame2', (1.0, 0.42, 0.02), 2.4)
M_STEAM = mat('steam', (0.85, 0.85, 0.85), 0.95, alpha=0.14); M_STEAM.blend_method = 'BLEND'
M_RING = emis_mix('ringm', (1.0, 0.75, 0.35), 6.0, 'fade')
M_WATER = mat('water', (0.06, 0.25, 0.32), 0.04, trans=0.15, ior=1.33, coat=0.6)
_wnt = M_WATER.node_tree; _wb = _wnt.nodes['Principled BSDF']; WATER_MAP = _wnt.nodes.new('ShaderNodeMapping'); _wnt.links.new(coord(_wnt, 'Object'), WATER_MAP.inputs['Vector'])
_wbp = _wnt.nodes.new('ShaderNodeBump'); _wbp.inputs['Strength'].default_value = 0.3; _wbp.inputs['Distance'].default_value = 0.01
_wnt.links.new(tnoise(_wnt, WATER_MAP.outputs['Vector'], 7.0, 3.0, 1.5), _wbp.inputs['Height']); _wnt.links.new(_wbp.outputs['Normal'], _wb.inputs['Normal'])
M_RIPPLE = mat('ripple', (0.8, 0.9, 0.95), 0.1, alpha=0.5); M_RIPPLE.blend_method = 'BLEND'

# ---------------------------------------------------------------- the museum hall
HX0, HX1 = -4.0, 30.8; HW = HX1 - HX0; HC = (HX0 + HX1) / 2
HALL = empty('hall')
box('hfloor', (HW, 13.0, 0.2), (HC, -0.9, -0.1), M_WOODF, parent=HALL)
box('hback', (HW, 0.3, 6.0), (HC, 5.55, 3.0), M_PLASTER, parent=HALL)
box('hwains', (HW, 0.06, 1.0), (HC, 5.38, 0.5), M_WAINS, bv=0.01, parent=HALL)
box('hrail', (HW, 0.08, 0.05), (HC, 5.36, 1.02), M_GILT, parent=HALL)
box('hfront', (HW, 0.3, 6.0), (HC, -7.55, 3.0), M_PLASTER, parent=HALL)
box('hleft', (0.3, 13.0, 6.0), (HX0 - 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hright', (0.3, 13.0, 6.0), (HX1 + 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hceil', (HW, 13.4, 0.3), (HC, -0.9, 6.15), M_CEIL, parent=HALL)
for xb in range(-3, 31, 3): box(f'beam{xb}', (0.3, 13.0, 0.35), (xb + 0.5, -0.9, 5.83), M_WOOD, bv=0.01, parent=HALL)
RAIL = box('rail', (HW - 0.8, 0.08, 0.06), (HC, 0.4, 5.55), M_BLACK, parent=HALL)
MUSEUM_LIGHTS = []                                  # (light, base energy)
SPOTS = {}
def track_spot(key_, x, target, e=900, size=0.12, ang=46):
    p = Vector((x, 0.4, 5.45)); can = prim('cylinder', f'can{key_}', M_BLACK, HALL, loc=p, vertices=16, radius=0.07, depth=0.22)
    can.rotation_mode = 'QUATERNION'; can.rotation_quaternion = (Vector(target) - p).to_track_quat('-Z', 'Y')
    lt = light_at(f'spot{key_}', 'SPOT', p, target, e, (1.0, 0.92, 0.80), size); lt.data.spot_size = R(ang); lt.data.spot_blend = 0.6
    MUSEUM_LIGHTS.append((lt, e)); SPOTS[key_] = (lt, e); return lt
for k, xa in enumerate((-1.0, 5.4, 11.8, 18.2, 24.6, 29.8)):
    MUSEUM_LIGHTS.append((light_at(f'amb{k}', 'AREA', (xa, -2.5, 5.7), (xa, -2.5, 0), 330, (1.0, 0.93, 0.84), 3.0), 330))


def wall_sign(name, x, z, body, w=1.6, h=0.42, size=0.2, m_bg=None, m_txt=None, y=5.37):
    P_ = empty(name, HALL, loc=(x, y, z))
    box(name + 'b', (w, 0.02, h), (0, 0, 0), m_bg or M_PLAQ, bv=0.006, parent=P_)
    box(name + 'f', (w + 0.05, 0.016, h + 0.05), (0, 0.006, 0), M_GILT, bv=0.006, parent=P_)
    text3d(name + 't', body, size, (0, -0.012, 0), (R(90), 0, 0), m_txt or M_GILT, P_, extrude=0.003); return P_


def tent_card(name, loc, body, size, m_txt, w=0.24, h=0.12, rz=0.0, m_card=None, fwd=0.009):
    """a little folded card standing on a table, text on its front (-y) face; pivot at its base"""
    c_ = empty(name, HALL, loc=loc); c_.rotation_euler = (0, 0, rz)
    for s_ in (-1, 1): box(f'{name}{s_}', (w, 0.004, h), (0, s_ * h * 0.2, h * 0.48), m_card or M_PAPER, rot=(R(-12 * s_), 0, 0), parent=c_)
    text3d(name + 't', body, size, (0, -h * 0.2 - fwd, h * 0.47), (R(78), 0, 0), m_txt, c_, extrude=0.001); return c_


PLAT_Z = 0.12
M_PLATM = noisy(mat('platm', (0.10, 0.06, 0.04), 0.5, coat=0.2), 10.0, 0.2)
def platform(x, w, d=1.5, y=4.15):
    box(f'plat{x}', (w, d, PLAT_Z), (x, y, PLAT_Z / 2), M_PLATM, bv=0.01, parent=HALL)


def puffs(name, n, m=None):
    return [prim('uv_sphere', f'{name}{k}', m or M_STEAM, HALL, loc=(0, 0, -50), segments=14, ring_count=8, radius=1.0) for k in range(n)]

def flat_poly(name, pts, m, parent, y=-0.014, th=0.008):
    """a flat island shape on a wall map (local x-z plane), standing out toward -y"""
    vs = [(x_, y, z_) for x_, z_ in pts] + [(x_, y + th, z_) for x_, z_ in pts]; n = len(pts)
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=False)
def flat_xy(name, pts, m, parent, z=0.006, th=0.006):
    vs = [(x_, y_, z) for x_, y_ in pts] + [(x_, y_, z + th) for x_, y_ in pts]; n = len(pts)
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return mesh(name, vs, fs, m, parent, smooth_=False)

M_BUSTG = noisy(mat('bustg', (0.62, 0.6, 0.57), 0.55), 6.0, 0.06)        # the display head (fades see-through for the tongue plate)
M_IRONB = noisy(mat('ironb', (0.075, 0.07, 0.068), 0.42, 0.85), 60.0, 0.35, 0.12); M_LOCKIRON = noisy(mat('lockiron', (0.11, 0.09, 0.075), 0.5, 0.8), 40.0, 0.3)
M_TONGUE = mat('tongue', (0.55, 0.28, 0.28), 0.5)
M_BUBBLE = mat('bubble', (0.92, 0.91, 0.88), 0.5)
M_PORC = mat('porc', (0.86, 0.84, 0.8), 0.3, coat=0.4); M_FIGW = noisy(mat('figw', (0.3, 0.17, 0.08), 0.45, coat=0.3), 20.0, 0.3)
M_FIGD = noisy(mat('figd', (0.07, 0.06, 0.06), 0.45, coat=0.3), 20.0, 0.3)
def paintm(n_, c_): return mat(n_, c_, 0.55, coat=0.25)
M_SKIN = paintm('skin', (0.78, 0.6, 0.48)); M_CAP = paintm('cap', (0.88, 0.86, 0.8)); M_HAT = paintm('hat', (0.03, 0.03, 0.035)); M_TROUS = paintm('trous', (0.1, 0.09, 0.08))
M_SCOLD = paintm('dress_scold', (0.16, 0.22, 0.34))
M_DRESS = [paintm(f'dress{k}', c_) for k, c_ in enumerate(((0.42, 0.12, 0.1), (0.2, 0.3, 0.16), (0.45, 0.34, 0.16), (0.3, 0.16, 0.28), (0.12, 0.26, 0.3)))]
M_COAT = [paintm(f'coat{k}', c_) for k, c_ in enumerate(((0.28, 0.16, 0.08), (0.16, 0.16, 0.18), (0.34, 0.25, 0.13), (0.2, 0.12, 0.1)))]
M_OFFC = paintm('offcoat', (0.42, 0.05, 0.05)); M_BEADC = paintm('beadcoat', (0.08, 0.12, 0.3))
M_COBBLE = brick_mat('cobble', (0.33, 0.31, 0.29), (0.25, 0.24, 0.22), (0.12, 0.11, 0.1), 6.0, rough=0.8, plane='xy', bump=0.5, row=0.5, w=0.7, mortar_w=0.06, seed=4.0)
M_ROOF = noisy(mat('roof', (0.28, 0.1, 0.06), 0.7), 30.0, 0.25); M_WALLW = noisy(mat('wallw', (0.72, 0.66, 0.55), 0.8), 10.0, 0.1)
M_GLASS = mat('glass', (0.9, 0.95, 0.95), 0.03, trans=1.0, ior=1.45); M_SAND = mat('sand', (0.8, 0.62, 0.32), 0.9)
M_THROW = noisy(mat('throw', (0.25, 0.3, 0.08), 0.7), 30.0, 0.4); M_THROW2 = noisy(mat('throw2', (0.35, 0.2, 0.06), 0.7), 30.0, 0.4)
M_AWN = brick_mat('awn', (0.6, 0.06, 0.05), (0.85, 0.82, 0.75), (0.85, 0.82, 0.75), 1.0, rough=0.8, plane='xy', bump=0.0, row=2.0, w=0.08, mortar_w=0.0, seed=0.0)


def table(name, x, y, w, d, h=0.78):
    box(name + 'l', (w - 0.06, d - 0.06, h - 0.02), (x, y, (h - 0.02) / 2), M_WOODDK, bv=0.012, parent=HALL)
    box(name + 't', (w, d, 0.03), (x, y, h - 0.005), M_WOOD, bv=0.006, parent=HALL); return h + 0.01


def stamp_text(name, body, size, loc, rot, m, parent, rz=0.0):
    st = empty(name, parent, loc=loc); st.rotation_euler = rot
    text3d(name + 't', body, size, (0, 0, 0), (0, 0, rz), m, st, extrude=0.002); st.scale = (1e-4,) * 3; return st


M_GWOOD = noisy(mat('gwood', (0.30, 0.055, 0.04), 0.5, coat=0.12), 18.0, 0.25)          # the replica, painted ox-blood red like the French ones
M_OLDW = noisy(mat('oldw', (0.24, 0.15, 0.08), 0.7), 18.0, 0.3)                          # the old British machines, bare oak
M_BLADE = mat('blade', (0.78, 0.79, 0.8), 0.14, 1.0)
M_ROPE = noisy(mat('rope', (0.5, 0.4, 0.25), 0.9), 120.0, 0.3)
M_HARP = noisy(mat('harp', (0.06, 0.16, 0.1), 0.35, coat=0.4), 10.0, 0.15); M_SOUND = noisy(mat('soundb', (0.75, 0.6, 0.38), 0.5), 12.0, 0.2)
M_WIG = mat('wig', (0.86, 0.85, 0.82), 0.8); M_STOCK = mat('stock', (0.85, 0.84, 0.8), 0.6)
M_POP = noisy(mat('pop', (0.95, 0.86, 0.6), 0.8), 60.0, 0.25); M_TICKET = noisy(mat('ticket', (0.85, 0.3, 0.12), 0.6), 10.0, 0.1)
M_REEL = mat('reel', (0.7, 0.71, 0.73), 0.3, 1.0); M_FILM = mat('film', (0.03, 0.025, 0.02), 0.25)
M_GRAVE = noisy(mat('grave', (0.45, 0.44, 0.42), 0.85), 14.0, 0.25)
M_VELVET = noisy(mat('velvet', (0.4, 0.02, 0.03), 0.8, sheen=0.6), 40.0, 0.2)
M_DUST = mat('dust', (0.7, 0.65, 0.55), 0.95, alpha=0.22); M_DUST.blend_method = 'BLEND'


def easel(name, x, y, w, h, zc):
    """a wooden easel with a board (w x h) centred at height zc; returns the board's front empty (text goes on its -y face)"""
    rt = empty(name, HALL, loc=(x, y, 0))
    for sx in (-1, 1): beam_between(f'{name}_l{sx}', (0.22 * sx * w / 0.5, -0.06, 0.0), (0.06 * sx, 0.02, zc + h / 2 + 0.12), 0.03, 0.03, M_WOOD, rt)
    beam_between(name + '_b', (0, 0.4, 0.0), (0, 0.05, zc + h / 2 + 0.1), 0.03, 0.03, M_WOOD, rt)
    box(name + '_sh', (w + 0.08, 0.06, 0.03), (0, -0.07, zc - h / 2 - 0.02), M_WOOD, parent=rt)
    bd = empty(name + '_bd', rt, loc=(0, -0.05, zc)); bd.rotation_euler = (R(-8), 0, 0)
    box(name + '_p', (w, 0.012, h), (0, 0, 0), M_PAPER, bv=0.003, parent=bd)
    box(name + '_f', (w + 0.03, 0.01, h + 0.03), (0, 0.006, 0), M_WOODDK, parent=bd)
    return bd


def chalk_line(name, p0, p1, parent, m=None, th=0.004):
    """a line drawn on a board (local x-z): a pivot at p0 whose +x runs to p1; scale x 0 -> 1 draws it"""
    p0, p1 = Vector((p0[0], 0, p0[1])), Vector((p1[0], 0, p1[1])); d = p1 - p0
    pv = empty(name, parent, loc=tuple(p0)); pv.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
    box(name + 'l', (d.length, 0.002, th), (d.length / 2, 0, 0), m or M_CHALK, parent=pv); pv.scale = (1e-4, 1, 1); return pv


# ================================================================ exhibit 0: the full-size replica, the blade already falling (x = 0)
X0, Y0 = 0.0, 3.95
box('plinth0', (1.5, 1.7, 0.12), (X0, Y0 + 0.45, 0.06), M_PLATM, bv=0.01, parent=HALL)
G0 = guillotine('g0', HALL, (X0, Y0, 0.12), 1.0, M_GWOOD, M_BLADE, M_IRON)
set_blade(G0, GUP)
DUST0 = puffs('dust0', 10, M_DUST)
wall_sign('sg0', X0, 3.25, 'THE GUILLOTINE', 2.2, 0.42, 0.17)
track_spot('e0', X0, (X0, Y0, 1.3), 1100, ang=44)
KEY0 = light_at('key0', 'AREA', (X0 - 1.6, Y0 - 1.8, 2.6), (X0, Y0, 1.4), 160, (1.0, 0.93, 0.85), 1.0)
MUSEUM_LIGHTS.append((KEY0, 160))
LUNC0 = Vector((X0, Y0, 0.12 + LUN_Z))

# ================================================================ exhibit 1: Dr. Guillotin on a pedestal; 'INVENTED IT?' and MYTH (x = 3.6)
X1, Y1 = 3.6, 4.2
lathe('ped1', [(0.0, 0.0), (0.26, 0.0), (0.26, 0.06), (0.17, 0.1), (0.14, 0.88), (0.22, 0.92), (0.22, 0.98), (0.0, 0.98)], 40, M_MARBLE, HALL, loc=(X1 - 0.2, Y1, 0))
TOP1 = 0.98
DOC1 = figure('doc1', 'doctor', M_HAT, (X1 - 0.2, Y1, TOP1), 3.2)
box('ped1p', (0.3, 0.012, 0.07), (X1 - 0.2, Y1 - 0.155, 0.7), M_GILT, bv=0.003, parent=HALL)
text3d('ped1t', 'DR. GUILLOTIN', 0.032, (X1 - 0.2, Y1 - 0.163, 0.7), (R(90), 0, 0), M_INK, HALL, extrude=0.001)
BD1 = easel('eas1', X1 + 0.42, Y1 - 0.15, 0.5, 0.4, 1.15)
text3d('eas1t', 'INVENTED THE\nGUILLOTINE?', 0.05, (0, -0.008, 0.06), (R(90), 0, 0), M_INK, BD1, extrude=0.001)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.11, (0, -0.012, -0.1), (R(90), 0, 0), M_STAMP, BD1, rz=R(-10))
SIGN1 = wall_sign('sg1', X1, 2.45, 'MYTH #1', 1.1, 0.4, 0.16); SIGN1.scale = (1e-4,) * 3
track_spot('e1', X1, (X1, Y1, 1.1), 1000, ang=44)

# ================================================================ exhibit 2: 1789 - against the death penalty; the same for rich and poor (x = 7.2)
X2, Y2 = 7.2, 4.05
TOP2 = table('tab2', X2, Y2, 1.3, 0.75)
box('lect2', (0.12, 0.08, 0.12), (X2 - 0.3, Y2 - 0.02, TOP2 + 0.06), M_WOODDK, bv=0.004, parent=HALL)
box('lect2t', (0.15, 0.1, 0.012), (X2 - 0.3, Y2 - 0.02, TOP2 + 0.125), M_WOOD, rot=(R(-15), 0, 0), parent=HALL)
DOC2 = figure('doc2', 'doctor', M_HAT, (X2 - 0.3, Y2 + 0.07, TOP2), 1.7)
CARD2A = tent_card('cd2a', (X2 - 0.3, Y2 - 0.22, TOP2), 'AGAINST THE\nDEATH PENALTY', 0.024, M_INK, 0.3, 0.09); CARD2A.scale = (1e-4,) * 3
# the big balance: a post, a beam that levels out, two pans with a rich man and a poor man
SC2 = Vector((X2 + 0.15, Y2 + 0.08, TOP2))
lathe('scb2', [(0.0, 0.0), (0.07, 0.0), (0.07, 0.015), (0.02, 0.03), (0.0, 0.03)], 24, M_BRASS, HALL, loc=tuple(SC2))
tube('scp2', [tuple(SC2), tuple(SC2 + Vector((0, 0, 0.44)))], 0.008, M_BRASS, HALL, seg=10)
prim('uv_sphere', 'scf2', M_BRASS, HALL, loc=tuple(SC2 + Vector((0, 0, 0.47))), segments=12, ring_count=8, radius=0.015)
BEAM2 = empty('beam2', HALL, loc=tuple(SC2 + Vector((0, 0, 0.44))))
tube('scbm2', [(-0.19, 0, 0), (0.19, 0, 0)], 0.007, M_BRASS, BEAM2, seg=10)
PANS2 = []
for sx in (-1, 1):
    pv = empty(f'pan2{sx}', BEAM2, loc=(0.19 * sx, 0, 0))
    for a_ in (0, 2.1, 4.2): tube(f'pc2{sx}{a_}', [(0, 0, 0), (0.07 * math.cos(a_), 0.07 * math.sin(a_), -0.2)], 0.0015, M_BRASS, pv, seg=4)
    lathe(f'pd2{sx}', [(0.0, -0.212), (0.08, -0.212), (0.09, -0.195), (0.082, -0.2), (0.0, -0.204)], 28, M_BRASS, pv)
    PANS2.append(pv)
RICH2 = figure('rich2', 'official', M_OFFC, (0, 0, -0.204), 0.95, PANS2[0])
POOR2 = figure('poor2', 'man', M_COAT[3], (0, 0, -0.204), 0.95, PANS2[1])
CARD2B = tent_card('cd2b', (X2 + 0.15, Y2 - 0.24, TOP2), 'SAME FOR\nRICH AND POOR', 0.024, M_INK, 0.3, 0.09); CARD2B.scale = (1e-4,) * 3
YEAR2 = wall_sign('sg2', X2 - 0.05, 1.75, '1789', 0.9, 0.36, 0.2); YEAR2.scale = (1e-4,) * 3
track_spot('e2', X2, (X2, Y2, 0.95), 950, ang=44)

# ================================================================ exhibit 3: the drawing, the harpsichord maker, the model - the Louisette (x = 10.6)
X3, Y3 = 10.6, 4.05
TOP3 = table('tab3', X3, Y3, 1.7, 0.8)
DB3 = empty('db3', HALL, loc=(X3 - 0.5, Y3 + 0.02, TOP3 + 0.2)); DB3.rotation_euler = (R(-28), 0, 0)
box('db3b', (0.42, 0.02, 0.32), (0, 0.012, 0), M_WOODDK, bv=0.004, parent=DB3)
box('db3p', (0.38, 0.004, 0.28), (0, 0.0, 0), M_BLUEP, parent=DB3)
beam_between('db3l', (X3 - 0.5, Y3 + 0.12, TOP3), (X3 - 0.5, Y3 + 0.08, TOP3 + 0.2), 0.02, 0.02, M_WOODDK, HALL)
LINES3 = []
_S3 = 0.1                                   # the drawing: the machine at 0.088 of full size, centred on the board
def _p3(x_, z_): return (x_ * _S3, (z_ - 1.25) * _S3)
for k, (a_, b_) in enumerate((((-0.42, 0.05), (0.42, 0.05)), ((-0.22, 0.05), (-0.22, 2.45)), ((0.22, 0.05), (0.22, 2.45)), ((-0.33, 2.45), (0.33, 2.45)),
                              ((-0.16, 1.95), (0.16, 2.08)), ((-0.16, 1.95), (-0.16, 2.15)), ((0.16, 2.08), (0.16, 2.15)), ((-0.16, 2.15), (0.16, 2.15)),
                              ((-0.17, 0.78), (0.17, 0.78)))):
    LINES3.append(chalk_line(f'cl3{k}', _p3(*a_), _p3(*b_), DB3, th=0.006))
for pv in LINES3: pv.location.y = -0.004
LUNR3 = lathe('cl3r', [(LUN_R * _S3 - 0.0018, 0.0), (LUN_R * _S3 + 0.0018, 0.0), (LUN_R * _S3 + 0.0018, 0.001), (LUN_R * _S3 - 0.0018, 0.001)], 24, M_CHALK, DB3)
LUNR3.rotation_euler = (R(90), 0, 0); LUNR3.location = (_p3(0, 0.78)[0], -0.004, _p3(0, 0.78)[1]); LUNR3.scale = (1e-4,) * 3
SURG3 = figure('surg3', 'man', M_COAT[1], (X3 - 0.78, Y3 - 0.08, TOP3), 1.5, rz=R(-25))
CARD3A = tent_card('cd3a', (X3 - 0.5, Y3 - 0.27, TOP3), 'ANTOINE LOUIS\nSURGEON', 0.022, M_INK, 0.28, 0.085); CARD3A.scale = (1e-4,) * 3
HARP3 = harpsichord('hp3', HALL, (X3 + 0.02, Y3 + 0.12, TOP3), 0.34, rz=R(-12))
MAKER3 = figure('mk3', 'man', M_COAT[2], (X3 + 0.26, Y3 - 0.04, TOP3), 1.5, rz=R(20))
CARD3B = tent_card('cd3b', (X3 + 0.04, Y3 - 0.3, TOP3), 'HARPSICHORD\nMAKER', 0.022, M_INK, 0.26, 0.085); CARD3B.scale = (1e-4,) * 3
box('mp3', (0.3, 0.3, 0.04), (X3 + 0.56, Y3 + 0.06, TOP3 + 0.02), M_PLATM, bv=0.004, parent=HALL)
G3 = guillotine('g3', HALL, (X3 + 0.56, Y3 + 0.02, TOP3 + 0.04), 0.15, M_GWOOD, M_BLADE, M_IRON)
set_blade(G3, GUP)
for gk in G3['groups'].values(): gk.scale = (1e-4,) * 3
PLATE3 = empty('pl3', HALL, loc=(X3 + 0.56, Y3 - 0.105, TOP3 + 0.045)); PLATE3.rotation_euler = (R(-20), 0, 0)
box('pl3b', (0.2, 0.008, 0.045), (0, 0, 0), M_GILT, bv=0.003, parent=PLATE3)
text3d('pl3t', 'LOUISETTE', 0.028, (0, -0.005, 0), (R(90), 0, 0), M_INK, PLATE3, extrude=0.001); PLATE3.scale = (1e-4,) * 3
wall_sign('sg3', X3, 2.4, 'WHO MADE IT', 1.3, 0.4, 0.15)
track_spot('e3', X3, (X3, Y3, 0.95), 1000, ang=48)

# ================================================================ exhibit 4: older blade machines - a map of Britain; Halifax and Edinburgh (x = 14.0)
X4 = 14.0
MAP4 = empty('map4', HALL, loc=(X4, 5.35, 2.28)); MAP4.scale = (1.15, 1.15, 1.15)
box('map4s', (0.9, 0.02, 1.36), (0, 0, 0), M_SEA, bv=0.005, parent=MAP4)
box('map4f', (0.96, 0.018, 1.42), (0, 0.008, 0), M_GILT, bv=0.006, parent=MAP4)
def ll(pts, lon0, lat0, k):
    c_ = math.cos(math.radians(lat0)); return [((lo - lon0) * c_ * k, (la - lat0) * k) for lo, la in pts]
SCOT_LL = [(-5.0, 58.62), (-4.75, 58.57), (-4.4, 58.53), (-3.52, 58.6), (-3.37, 58.67), (-3.02, 58.64), (-3.08, 58.44), (-3.65, 58.12), (-4.0, 57.86),
           (-3.77, 57.87), (-4.03, 57.68), (-4.22, 57.48), (-3.87, 57.59), (-3.28, 57.72), (-2.96, 57.68), (-2.0, 57.69), (-1.78, 57.5), (-2.09, 57.15),
           (-2.2, 56.96), (-2.47, 56.71), (-2.58, 56.56), (-2.97, 56.46), (-2.59, 56.28), (-3.15, 56.11), (-3.7, 56.03), (-3.17, 55.98), (-2.72, 56.06),
           (-2.52, 56.0), (-2.13, 55.9), (-2.0, 55.77), (-2.3, 55.63), (-2.7, 55.35), (-3.07, 55.0), (-3.26, 54.98), (-4.05, 54.84), (-4.39, 54.68),
           (-4.86, 54.64), (-5.12, 54.84), (-5.03, 54.9), (-4.86, 55.24), (-4.63, 55.46), (-4.82, 55.64), (-4.76, 55.95), (-5.05, 55.85), (-5.3, 55.5),
           (-5.6, 55.42), (-5.8, 55.29), (-5.7, 55.7), (-5.55, 56.05), (-5.47, 56.41), (-5.75, 56.6), (-6.23, 56.73), (-5.83, 57.0), (-5.71, 57.28),
           (-5.82, 57.43), (-5.7, 57.73), (-5.16, 57.9), (-5.25, 58.15), (-5.05, 58.46)]
ENGW_LL = [(-2.0, 55.77), (-1.6, 55.6), (-1.45, 55.0), (-1.3, 54.6), (-0.6, 54.5), (-0.1, 54.1), (0.1, 53.6), (0.35, 53.1), (0.9, 52.95), (1.7, 52.7),
           (1.75, 52.4), (1.6, 52.1), (1.2, 51.85), (0.9, 51.7), (0.6, 51.5), (1.4, 51.35), (1.0, 51.0), (0.3, 50.75), (-0.8, 50.75), (-1.5, 50.75),
           (-2.0, 50.6), (-2.5, 50.6), (-3.4, 50.6), (-3.6, 50.25), (-4.2, 50.35), (-5.0, 50.0), (-5.7, 50.05), (-5.3, 50.3), (-4.6, 50.8), (-4.2, 51.2),
           (-3.4, 51.2), (-2.9, 51.4), (-2.6, 51.6), (-3.2, 51.5), (-4.0, 51.6), (-4.9, 51.65), (-5.3, 51.85), (-4.6, 52.1), (-4.1, 52.4), (-4.1, 52.9),
           (-4.7, 52.8), (-4.5, 53.2), (-3.9, 53.3), (-3.1, 53.25), (-3.0, 53.75), (-3.0, 54.1), (-3.4, 54.4), (-3.6, 54.7), (-3.4, 54.9), (-3.07, 55.0),
           (-2.7, 55.35), (-2.3, 55.63)]
LL4 = (-2.6, 54.35, 0.15)
flat_poly('scot4', ll(SCOT_LL, *LL4), M_LAND, MAP4)
flat_poly('eng4', ll(ENGW_LL, *LL4), M_LAND2, MAP4)
text3d('map4s1', 'SCOTLAND', 0.05, (-0.14, -0.026, 0.38), (R(90), 0, 0), M_INK, MAP4, extrude=0.001)
text3d('map4e1', 'ENGLAND', 0.05, (0.1, -0.026, -0.32), (R(90), 0, 0), M_INK, MAP4, extrude=0.001)
def llv(lon, lat): p_ = ll([(lon, lat)], *LL4)[0]; return Vector((p_[0], -0.03, p_[1]))
PINS4 = []
for k, (lon, lat, nm, dx) in enumerate(((-1.86, 53.72, 'HALIFAX', 0.13), (-3.19, 55.95, 'EDINBURGH', 0.15))):
    pn = empty(f'pin4{k}', MAP4)
    tube(f'pin4n{k}', [(0, 0, 0), (0, -0.05, 0)], 0.003, M_STEEL, pn, seg=6)
    prim('uv_sphere', f'pin4h{k}', M_STAMP, pn, loc=(0, -0.055, 0), segments=12, ring_count=8, radius=0.02)
    lb = text3d(f'pin4t{k}', nm, 0.04, (llv(lon, lat).x + dx, -0.026, llv(lon, lat).z - 0.05), (R(90), 0, 0), M_INK, MAP4, extrude=0.001)
    PINS4.append((pn, llv(lon, lat), lb))
TOP4 = table('tab4', X4, 4.35, 1.3, 0.6, 0.8)
OLD4 = []
for k, (xo, nm) in enumerate(((-0.3, 'HALIFAX GIBBET\nENGLAND'), (0.3, 'THE MAIDEN\nSCOTLAND'))):
    rt = empty(f'old4{k}', HALL, loc=(X4 + xo, 4.38, TOP4))
    gk = guillotine(f'og4{k}', rt, (0, 0, 0), 0.22, M_OLDW, M_BLADE, M_IRON, style='old'); set_blade(gk, GUP)
    cd = tent_card(f'cd4{k}', (X4 + xo, 4.12, TOP4), nm, 0.03, M_INK, 0.36, 0.11)
    rt.scale = (1e-4,) * 3; cd.scale = (1e-4,) * 3; OLD4.append((rt, cd))
SIGN4 = wall_sign('sg4', X4, 3.55, '200+ YEARS EARLIER', 1.9, 0.38, 0.14); SIGN4.scale = (1e-4,) * 3
track_spot('e4', X4, (X4, 4.8, 1.5), 1000, ang=52)

# ================================================================ exhibit 5: myth 2 - the rumour sheet; a headstone, 1814 (x = 17.4)
X5, Y5 = 17.4, 4.1
BD5 = easel('eas5', X5 - 0.3, Y5 - 0.1, 0.52, 0.62, 1.2)
text3d('eas5h', 'RUMOR', 0.06, (0, -0.008, 0.22), (R(90), 0, 0), M_STAMP, BD5, extrude=0.001)
text3d('eas5t', 'THE INVENTOR\nWAS KILLED BY\nHIS OWN\nMACHINE', 0.042, (0, -0.008, -0.05), (R(90), 0, 0), M_INK, BD5, extrude=0.001)
STAMP5 = stamp_text('stamp5', 'MYTH', 0.1, (0, -0.012, -0.235), (R(90), 0, 0), M_STAMP, BD5, rz=R(12))
TOP5 = table('tab5', X5 + 0.27, Y5, 0.6, 0.6)
GRAVE5 = empty('grave5', HALL, loc=(X5 + 0.27, Y5 + 0.05, TOP5))
box('gr5b', (0.26, 0.06, 0.24), (0, 0, 0.12), M_GRAVE, bv=0.006, parent=GRAVE5)
prim('cylinder', 'gr5t', M_GRAVE, GRAVE5, loc=(0, 0, 0.24), rot=(R(90), 0, 0), vertices=32, radius=0.13, depth=0.06)
box('gr5f', (0.36, 0.14, 0.03), (0, 0, 0.015), M_GRAVE, bv=0.004, parent=GRAVE5)
text3d('gr5t1', 'J. I. GUILLOTIN', 0.024, (0, -0.032, 0.24), (R(90), 0, 0), M_INK, GRAVE5, extrude=0.001)
text3d('gr5t2', '1738 - 1814', 0.03, (0, -0.032, 0.18), (R(90), 0, 0), M_INK, GRAVE5, extrude=0.001)
CARD5 = tent_card('cd5', (X5 + 0.27, Y5 - 0.2, TOP5), 'NATURAL CAUSES', 0.022, M_INK, 0.28, 0.07); CARD5.scale = (1e-4,) * 3
SIGN5 = wall_sign('sg5', X5, 2.2, 'MYTH #2', 1.1, 0.4, 0.16); SIGN5.scale = (1e-4,) * 3
track_spot('e5', X5, (X5, Y5, 1.1), 1000, ang=46)

# ================================================================ exhibit 6: the family name - a letter to France; NO; they change their own (x = 20.8)
X6, Y6 = 20.8, 4.05
TOP6 = table('tab6', X6, Y6, 1.1, 0.7)
FAM6 = [figure('fam6a', 'man', M_COAT[0], (X6 - 0.32, Y6 + 0.08, TOP6), 2.3), figure('fam6b', 'lady', M_DRESS[4], (X6 - 0.15, Y6 + 0.1, TOP6), 2.3),
        figure('fam6c', 'lady', M_DRESS[2], (X6 - 0.05, Y6 + 0.0, TOP6), 1.5)]
NS6 = empty('ns6', HALL, loc=(X6 - 0.25, Y6 - 0.24, TOP6)); NS6.scale = (1.1, 1.1, 1.1)
for sx in (-1, 1): tube(f'ns6p{sx}', [(0.1 * sx, 0, 0), (0.1 * sx, 0, 0.12)], 0.004, M_WOODDK, NS6, seg=6)
NSB6 = empty('ns6b', NS6, loc=(0, 0, 0.1))
box('ns6bd', (0.26, 0.014, 0.06), (0, 0, 0), M_WOOD, bv=0.003, parent=NSB6)
text3d('ns6f', 'GUILLOTIN', 0.032, (0, -0.009, 0), (R(90), 0, 0), M_GILT, NSB6, extrude=0.001)
text3d('ns6k', 'NEW NAME', 0.032, (0, 0.009, 0), (R(90), 0, R(180)), M_GILT, NSB6, extrude=0.001)
box('desk6', (0.3, 0.16, 0.12), (X6 + 0.27, Y6 + 0.0, TOP6 + 0.06), M_WOODDK, bv=0.004, parent=HALL)
OFF6 = figure('off6', 'official', M_OFFC, (X6 + 0.27, Y6 + 0.15, TOP6), 2.3)
LET6 = empty('let6', HALL)
box('let6p', (0.15, 0.004, 0.1), (0, 0, 0), M_PARCH, parent=LET6)
text3d('let6t', 'PLEASE RENAME\nTHE MACHINE', 0.014, (0, -0.003, 0.016), (R(90), 0, 0), M_INK, LET6, extrude=0.0005)
for k in range(2): box(f'let6l{k}', (0.1, 0.002, 0.003), (0, -0.003, -0.022 - 0.012 * k), M_GREY, parent=LET6)
LET6_A = Vector((X6 - 0.2, Y6 - 0.06, TOP6 + 0.28)); LET6_B = Vector((X6 + 0.29, Y6 - 0.1, TOP6 + 0.14))
LET6.location = (0, 0, -60)
NO6 = stamp_text('no6', 'NO', 0.06, (0, -0.005, -0.004), (R(90), 0, R(-10)), M_STAMP, LET6)
wall_sign('sg6', X6, 2.4, 'THE FAMILY NAME', 1.6, 0.4, 0.14)
track_spot('e6', X6, (X6, Y6, 0.95), 1000, ang=46)

# ================================================================ exhibit 7: the twist - a timeline, 1792 to 1977; a film reel, a ticket, popcorn (x = 24.4)
X7 = 24.4
TL7 = empty('tl7', HALL, loc=(X7, 5.36, 2.0))
box('tl7b', (1.5, 0.02, 0.95), (0, 0, 0), M_PLAQ, bv=0.006, parent=TL7)
box('tl7f', (1.56, 0.016, 1.01), (0, 0.006, 0), M_GILT, bv=0.006, parent=TL7)
def yx(yr): return -0.6 + 1.2 * (yr - 1792) / 185
box('tl7ax', (1.26, 0.012, 0.01), (0, -0.013, -0.05), M_GILT, parent=TL7)
TLTX7 = {}
for yr, tx in ((1792, '1792\nFIRST USE'), (1977, '1977\nLAST USE')):
    box(f'tl7m{yr}', (0.02, 0.012, 0.1), (yx(yr), -0.014, -0.05), M_GILT, parent=TL7)
    TLTX7[yr] = text3d(f'tl7t{yr}', tx, 0.075, (yx(yr) + (0.12 if yr == 1792 else -0.12), -0.016, -0.28), (R(90), 0, 0), M_GILT if yr == 1792 else M_STAMP, TL7, extrude=0.002)
TLTX7[1977].scale = (1e-4,) * 3
BAR7 = empty('bar7', TL7, loc=(yx(1792), -0.016, -0.05)); box('tl7ba', (yx(1977) - yx(1792), 0.012, 0.05), ((yx(1977) - yx(1792)) / 2, 0, 0), M_GILT, parent=BAR7); BAR7.scale = (1e-4, 1, 1)
BIG7 = text3d('tl7big', 'NEARLY 200 YEARS', 0.1, (0, -0.016, 0.2), (R(90), 0, 0), M_GILT, TL7, extrude=0.002); BIG7.scale = (1e-4,) * 3
XT7, YT7 = X7 + 1.15, 4.3
TOP7 = table('tab7', XT7, YT7, 0.8, 0.55, 0.95)
REEL7 = empty('reel7', HALL, loc=(XT7 - 0.2, YT7 + 0.08, TOP7 + 0.2)); REEL7.rotation_euler = (R(90), 0, 0)
box('reel7st', (0.05, 0.05, 0.2), (XT7 - 0.2, YT7 + 0.12, TOP7 + 0.1), M_BLACK, parent=HALL)
REELS7 = empty('reel7s', REEL7)
for sz in (-1, 1): prim('cylinder', f'reel7d{sz}', M_REEL, REELS7, loc=(0, 0, 0.012 * sz), vertices=40, radius=0.15, depth=0.004)
prim('cylinder', 'reel7f', M_FILM, REELS7, loc=(0, 0, 0), vertices=40, radius=0.11, depth=0.022)
prim('cylinder', 'reel7h', M_BLACK, REELS7, loc=(0, 0, 0), vertices=16, radius=0.025, depth=0.03)
for k in range(5):
    a_ = 2 * math.pi * k / 5
    for sz in (-1, 1): prim('cylinder', f'reel7o{k}{sz}', M_BLACK, REELS7, loc=(0.09 * math.cos(a_), 0.09 * math.sin(a_), 0.0145 * sz), vertices=16, radius=0.032, depth=0.002)
TIX7 = empty('tix7', HALL, loc=(XT7 + 0.04, YT7 - 0.14, TOP7 + 0.002)); TIX7.rotation_euler = (R(-25), 0, R(8))
box('tix7p', (0.26, 0.12, 0.003), (0, 0, 0.0015), M_TICKET, parent=TIX7)
text3d('tix7t', 'ADMIT ONE\n1977', 0.036, (0, 0, 0.004), (0, 0, 0), M_PAPER, TIX7, extrude=0.0006)
POP7 = empty('pop7', HALL, loc=(XT7 + 0.24, YT7 + 0.08, TOP7))
_pb = lathe('pop7b', [(0.0, 0.0), (0.055, 0.0), (0.075, 0.17), (0.0, 0.17)], 4, M_STAMP, POP7); _pb.rotation_euler = (0, 0, R(45))
for k in range(14):
    a_ = h1(k) * 6.28; r_ = 0.045 * math.sqrt(h1(k + 9))
    prim('ico_sphere', f'pop7k{k}', M_POP, POP7, loc=(r_ * math.cos(a_), r_ * math.sin(a_), 0.175 + 0.02 * h1(k + 3)), subdivisions=1, radius=0.018 + 0.006 * h1(k + 5))
lathe('pop7w', [(0.072, 0.15), (0.077, 0.15), (0.077, 0.172), (0.072, 0.172)], 4, M_WHITE, POP7).rotation_euler = (0, 0, R(45))
for o_ in (REEL7, TIX7, POP7): o_.scale = (1e-4,) * 3
track_spot('e7', X7, (X7, 5.0, 1.8), 1000, ang=50)
track_spot('e7b', XT7, (XT7, YT7, 1.0), 800, ang=40)

# ================================================================ exhibit 8: 1981 - the death penalty ENDED (x = 27.8)
X8 = 27.8
platform(X8, 1.6)
box('lect8', (0.62, 0.46, 0.95), (X8, 4.0, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK8 = empty('bk8', HALL, loc=(X8, 4.0, PLAT_Z + 1.0)); BK8.rotation_euler = (R(32), 0, 0); BK8.scale = (1.75, 1.75, 1.75)
box('bk8sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK8)
for s_ in (-1, 1):
    box(f'bk8c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_WOODDK, bv=0.003, parent=BK8)
    box(f'bk8p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PARCH, parent=BK8)
text3d('bk8t', 'FRENCH\nLAW', 0.026, (-0.1, 0.04, 0.0295), (0, 0, 0), M_INK, BK8, extrude=0.0005)
text3d('bk8u', 'THE DEATH\nPENALTY', 0.022, (0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK8, extrude=0.0005)
for k in range(4): box(f'bk8la{k}', (0.13, 0.006, 0.001), (-0.1, -0.03 - 0.02 * k, 0.029), M_GREY, parent=BK8)
for k in range(4): box(f'bk8l{k}', (0.13, 0.006, 0.001), (0.1, -0.0 - 0.022 * k, 0.029), M_GREY, parent=BK8)
STAMP8 = empty('stamp8', BK8, loc=(0.1, -0.05, 0.034)); STAMP8.rotation_euler = (0, 0, R(10))
text3d('stamp8t', 'ENDED', 0.05, (0, 0, 0), (0, 0, 0), M_STAMP, STAMP8, extrude=0.002); STAMP8.scale = (1e-4,) * 3
YEAR8 = wall_sign('sg8', X8, 1.85, '1981', 0.9, 0.36, 0.2); YEAR8.scale = (1e-4,) * 3
track_spot('e8', X8, (X8, 4.4, 1.2), 1000, ang=50)
