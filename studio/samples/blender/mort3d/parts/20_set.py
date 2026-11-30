
# ================================================================ set: a museum hall (x -4..39.2), the mortsafe story in exhibits along the back wall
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
HX0, HX1 = -4.0, 39.2; HW = HX1 - HX0; HC = (HX0 + HX1) / 2
HALL = empty('hall')
box('hfloor', (HW, 13.0, 0.2), (HC, -0.9, -0.1), M_WOODF, parent=HALL)
box('hback', (HW, 0.3, 6.0), (HC, 5.55, 3.0), M_PLASTER, parent=HALL)
box('hwains', (HW, 0.06, 1.0), (HC, 5.38, 0.5), M_WAINS, bv=0.01, parent=HALL)
box('hrail', (HW, 0.08, 0.05), (HC, 5.36, 1.02), M_GILT, parent=HALL)
box('hfront', (HW, 0.3, 6.0), (HC, -7.55, 3.0), M_PLASTER, parent=HALL)
box('hleft', (0.3, 13.0, 6.0), (HX0 - 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hright', (0.3, 13.0, 6.0), (HX1 + 0.15, -0.9, 3.0), M_PLASTER, parent=HALL)
box('hceil', (HW, 13.4, 0.3), (HC, -0.9, 6.15), M_CEIL, parent=HALL)
for xb in range(-3, 39, 3): box(f'beam{xb}', (0.3, 13.0, 0.35), (xb + 0.5, -0.9, 5.83), M_WOOD, bv=0.01, parent=HALL)
RAIL = box('rail', (HW - 0.8, 0.08, 0.06), (HC, 0.4, 5.55), M_BLACK, parent=HALL)
MUSEUM_LIGHTS = []                                  # (light, base energy)
SPOTS = {}
def track_spot(key_, x, target, e=900, size=0.12, ang=46):
    p = Vector((x, 0.4, 5.45)); can = prim('cylinder', f'can{key_}', M_BLACK, HALL, loc=p, vertices=16, radius=0.07, depth=0.22)
    can.rotation_mode = 'QUATERNION'; can.rotation_quaternion = (Vector(target) - p).to_track_quat('-Z', 'Y')
    lt = light_at(f'spot{key_}', 'SPOT', p, target, e, (1.0, 0.92, 0.80), size); lt.data.spot_size = R(ang); lt.data.spot_blend = 0.6
    MUSEUM_LIGHTS.append((lt, e)); SPOTS[key_] = (lt, e); return lt
for k, xa in enumerate((-1.0, 5.0, 11.0, 17.0, 23.0, 29.0, 35.0, 38.5)):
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


M_SOIL = noisy(mat('soil', (0.13, 0.085, 0.05), 0.95), 25.0, 0.35); M_GRASS = noisy(mat('grass', (0.12, 0.2, 0.06), 0.9), 40.0, 0.4)
M_BONE = noisy(mat('bone', (0.78, 0.72, 0.6), 0.55, coat=0.15), 18.0, 0.12)
M_SCREEN = noisy(mat('screen', (0.92, 0.93, 0.95), 0.3, emit=(0.92, 0.93, 0.95), estr=0.35), 2.0, 0.02)
M_PALE = paintm('pale', (0.82, 0.8, 0.78)); M_CAPR = paintm('capr', (0.2, 0.17, 0.14))
M_LAMP = emis('lamp', (1.0, 0.62, 0.25), 6.0); M_MOON = emis('moon', (0.85, 0.9, 1.0), 2.2)
M_NIGHT = noisy(mat('night', (0.015, 0.03, 0.07), 0.9), 3.0, 0.2); M_SACK = noisy(mat('sack', (0.5, 0.4, 0.26), 0.95), 90.0, 0.3)
M_SHEET = mat('sheet', (0.86, 0.85, 0.82), 0.8); M_CHALKB = noisy(mat('chalkb', (0.06, 0.09, 0.07), 0.85), 4.0, 0.2)
M_NEWS = noisy(mat('news', (0.82, 0.79, 0.7), 0.85), 8.0, 0.06); M_COIN = mat('coin', (0.85, 0.62, 0.25), 0.3, 1.0)
M_TAG = mat('tag', (0.86, 0.78, 0.55), 0.7); M_PIT = mat('pit', (0.025, 0.017, 0.012), 0.95)
M_CASEG = mat('caseg', (0.92, 0.95, 0.95), 0.04, alpha=0.04, coat=0.15); M_CASEG.blend_method = 'BLEND'
def hide(o): o.scale = (1e-4,) * 3; return o

# ================================================================ exhibit 0: a full-size grave; the mortsafe is already dropping onto it (x = 0)
X0, Y0 = 0.0, 3.55
platform(X0, 2.0, 3.0, Y0 + 0.2)
GR0 = mound('gr0', HALL, (X0, Y0, PLAT_Z), 1.0)
HS0 = headstone('hs0', HALL, (X0, Y0 + 1.35, PLAT_Z), 1.0, 'HERE LIES\n1826')
MS0 = mortsafe('ms0', HALL, (X0, Y0, 2.4), 1.0)
MS0_Z = PLAT_Z + 0.05
wall_sign('sg0', X0, 3.0, 'THE MORTSAFE', 2.0, 0.42, 0.17)
track_spot('e0', X0, (X0, Y0, 0.6), 1150, ang=46)
KEY0 = light_at('key0', 'AREA', (X0 - 1.8, Y0 - 2.2, 2.8), (X0, Y0, 0.6), 170, (1.0, 0.93, 0.85), 1.0); MUSEUM_LIGHTS.append((KEY0, 170))

# ================================================================ exhibit 1: the vampire myth - a phone post; a vampire in a little cage; MYTH (x = 3.8)
X1, Y1 = 3.8, 4.15
TOP1 = table('tab1', X1, Y1, 1.15, 0.8)
SCR1 = phone('ph1', HALL, (X1 - 0.27, Y1 + 0.02, TOP1), 0.95)
text3d('ph1h', '@history_posts', 0.026, (0, -0.026, 0.3), (R(90), 0, 0), M_GREY, SCR1, extrude=0.0005)
POST1 = text3d('ph1t', 'THESE GRAVE\nCAGES KEPT\nVAMPIRES IN!', 0.046, (0, -0.026, 0.08), (R(90), 0, 0), M_INK, SCR1, extrude=0.0008); hide(POST1)
HEART1 = text3d('ph1l', '\u2665  \u2665  \u2665', 0.05, (0, -0.026, -0.2), (R(90), 0, 0), M_STAMP, SCR1, extrude=0.0008); hide(HEART1)
STAMP1 = stamp_text('stamp1', 'MYTH', 0.12, (0, -0.03, -0.02), (R(90), 0, 0), M_STAMP, SCR1, rz=R(-12))
mound('gr1', HALL, (X1 + 0.29, Y1 + 0.02, TOP1), 0.36)
MS1 = mortsafe('ms1', HALL, (X1 + 0.29, Y1 + 0.02, TOP1 + 0.018), 0.36)
VAMP1 = figure('vamp1', 'vampire', M_HAT, (X1 + 0.29, Y1 - 0.05, TOP1 + 0.04), 2.4); hide(VAMP1)
track_spot('e1', X1, (X1, Y1, 1.15), 1000, ang=44)

# ================================================================ exhibit 2: keep the living OUT; the early 1800s - doctors needed bodies to study (x = 7.4)
X2, Y2 = 7.4, 4.1
TOP2 = table('tab2', X2, Y2, 1.6, 0.8)
mound('gr2', HALL, (X2 - 0.45, Y2 + 0.05, TOP2), 0.26)
mortsafe('ms2', HALL, (X2 - 0.45, Y2 + 0.05, TOP2 + 0.015), 0.28)
ROB2 = figure('rob2', 'robber', M_COAT[1], (X2 - 0.72, Y2 - 0.08, TOP2), 2.1, rz=R(-55))
SHV2 = shovel('shv2', HALL, (X2 - 0.62, Y2 - 0.12, TOP2 + 0.02), 0.28, (0, R(28), 0))
ATAB2 = (X2 + 0.32, Y2 + 0.05)
box('atab2', (0.42, 0.2, 0.12), (ATAB2[0], ATAB2[1], TOP2 + 0.06), M_WOODDK, bv=0.006, parent=HALL)
prim('uv_sphere', 'sheet2', M_SHEET, HALL, loc=(ATAB2[0], ATAB2[1], TOP2 + 0.125), segments=24, ring_count=12, radius=1.0, scale=(0.19, 0.075, 0.03))
DOC2 = figure('doc2', 'doctor', M_HAT, (ATAB2[0] + 0.02, Y2 + 0.2, TOP2), 2.0)
STU2 = [hide(figure(f'stu2{k}', 'man', M_COAT[k % 4], (ATAB2[0] + dx, Y2 + dy, TOP2), 1.75, rz=R(rz_))) for k, (dx, dy, rz_) in enumerate(((-0.25, -0.1, -40), (0.26, -0.12, 40), (-0.16, 0.22, -15), (0.2, 0.2, 15)))]
YEAR2 = hide(wall_sign('sg2', X2 + 0.3, 1.95, 'EARLY 1800s', 1.3, 0.36, 0.15))
track_spot('e2', X2, (X2, Y2, 0.95), 950, ang=48)

# ================================================================ exhibit 3: the law gave them very few - mostly hanged criminals (x = 11.0)
X3, Y3 = 11.0, 4.05
platform(X3 - 0.28, 0.9)
box('lect3', (0.5, 0.4, 0.95), (X3 - 0.28, 4.05, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK3 = empty('bk3', HALL, loc=(X3 - 0.28, 4.05, PLAT_Z + 1.0)); BK3.rotation_euler = (R(32), 0, 0); BK3.scale = (1.6, 1.6, 1.6)
box('bk3sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK3)
for s_ in (-1, 1):
    box(f'bk3c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_WOODDK, bv=0.003, parent=BK3)
    box(f'bk3p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PARCH, parent=BK3)
text3d('bk3t', 'THE\nLAW', 0.03, (-0.1, 0.05, 0.0295), (0, 0, 0), M_INK, BK3, extrude=0.0005)
for k in range(4): box(f'bk3la{k}', (0.13, 0.006, 0.001), (-0.1, -0.04 - 0.02 * k, 0.029), M_GREY, parent=BK3)
text3d('bk3u', 'BODIES FOR\nDOCTORS:', 0.02, (0.1, 0.07, 0.0295), (0, 0, 0), M_INK, BK3, extrude=0.0005)
HANG3 = text3d('bk3h', 'HANGED\nCRIMINALS', 0.022, (0.1, -0.04, 0.0295), (0, 0, 0), M_STAMP, BK3, extrude=0.0005); hide(HANG3)
TOP3 = table('tab3', X3 + 0.36, Y3 + 0.05, 0.62, 0.7)
COF3 = hide(coffin('cof3', HALL, (X3 + 0.36, Y3 - 0.17, TOP3), 0.15))
DOCS3 = [hide(figure(f'dq3{k}', 'doctor' if k % 2 == 0 else 'man', M_HAT if k % 2 == 0 else M_COAT[k % 4], (X3 + 0.13 + 0.115 * k, Y3 + 0.1 + 0.05 * (k % 2), TOP3), 1.6)) for k in range(5)]
track_spot('e3', X3, (X3, Y3, 1.0), 1000, ang=48)

# ================================================================ exhibit 4: night - grave robbers dig up a fresh grave; the cart (x = 14.6)
X4, Y4 = 14.6, 4.2
box('cab4', (1.7, 1.1, 0.8), (X4, Y4, 0.4), M_WOODDK, bv=0.01, parent=HALL)
CTOP4 = 0.8
box('cab4bk', (1.7, 0.06, 1.3), (X4, Y4 + 0.52, CTOP4 + 0.65), M_NIGHT, parent=HALL)
for sx in (-1, 1): box(f'cab4s{sx}', (0.06, 1.1, 1.3), (X4 + 0.82 * sx, Y4, CTOP4 + 0.65), M_WOODDK, bv=0.006, parent=HALL)
box('cab4t', (1.7, 1.1, 0.06), (X4, Y4, CTOP4 + 1.3), M_WOODDK, bv=0.006, parent=HALL)
box('cab4f', (1.6, 1.0, 0.04), (X4, Y4, CTOP4 + 0.02), M_SOIL, parent=HALL)
prim('cylinder', 'moon4', M_MOON, HALL, loc=(X4 + 0.45, Y4 + 0.48, CTOP4 + 1.0), rot=(R(90), 0, 0), vertices=40, radius=0.13, depth=0.01)
for k in range(22): prim('uv_sphere', f'star4{k}', M_MOON, HALL, loc=(X4 - 0.75 + 1.5 * h1(k), Y4 + 0.485, CTOP4 + 0.55 + 0.7 * h1(k + 40)), segments=6, ring_count=4, radius=0.006 + 0.004 * h1(k + 7))
headstone('hs4', HALL, (X4 - 0.05, Y4 + 0.3, CTOP4 + 0.04), 0.34, '')
box('hole4', (0.26, 0.5, 0.01), (X4 - 0.05, Y4 + 0.0, CTOP4 + 0.041), M_PIT, parent=HALL)
PILE4 = prim('uv_sphere', 'pile4', M_SOIL, HALL, loc=(X4 + 0.28, Y4 + 0.02, CTOP4 + 0.04), segments=24, ring_count=12, radius=1.0, scale=(0.16, 0.2, 0.09))
ROB4 = [figure('rob4a', 'robber', M_COAT[1], (X4 - 0.28, Y4 - 0.1, CTOP4 + 0.04), 2.3, rz=R(-60)), figure('rob4b', 'robber', M_COAT[3], (X4 + 0.12, Y4 - 0.18, CTOP4 + 0.04), 2.3, rz=R(30))]
SHV4 = shovel('shv4', HALL, (X4 - 0.12, Y4 - 0.05, CTOP4 + 0.05), 0.3, (0, R(-25), 0))
LANT4 = lantern('lant4', HALL, (X4 - 0.42, Y4 - 0.28, CTOP4 + 0.04), 0.7)
LL4 = light_at('lamp4', 'POINT', (X4 - 0.42, Y4 - 0.28, CTOP4 + 0.2), (X4, Y4, CTOP4), 14, (1.0, 0.6, 0.25), 0.03); MUSEUM_LIGHTS.append((LL4, 14))
NL4 = light_at('night4', 'AREA', (X4 + 0.3, Y4 - 0.2, CTOP4 + 1.2), (X4, Y4, CTOP4), 55, (0.45, 0.6, 1.0), 0.8); MUSEUM_LIGHTS.append((NL4, 55))
CART4, WH4 = handcart('cart4', HALL, (X4 + 0.48, Y4 - 0.22, CTOP4 + 0.04), 0.36)
CART4_X = X4 + 0.48
track_spot('e4', X4, (X4, Y4, 1.1), 420, ang=40)

# ================================================================ exhibit 5: families fought back - a cutaway grave; the cage comes down and is locked (x = 18.2)
X5, Y5 = 18.2, 4.1
box('cut5base', (1.76, 0.86, 0.25), (X5, Y5, 0.125), M_WOODDK, bv=0.01, parent=HALL)
box('cut5bk', (1.7, 0.55, 0.62), (X5, Y5 + 0.125, 0.56), M_SOIL, parent=HALL)                       # the soil, cut open at the front
box('cut5tp', (1.7, 0.25, 0.14), (X5, Y5 - 0.275, 0.8), M_SOIL, parent=HALL)
box('cut5bt', (1.7, 0.25, 0.08), (X5, Y5 - 0.275, 0.29), M_SOIL, parent=HALL)
for sx in (-1, 1): box(f'cut5sd{sx}', (0.37, 0.25, 0.4), (X5 + 0.665 * sx, Y5 - 0.275, 0.53), M_SOIL, parent=HALL)
TOP5 = 0.87
coffin('cof5', HALL, (X5, Y5 - 0.27, 0.335), 0.42)
CUTL5 = light_at('cut5l', 'AREA', (X5, Y5 - 0.75, 0.6), (X5, Y5 - 0.2, 0.5), 22, (1.0, 0.85, 0.65), 0.5); MUSEUM_LIGHTS.append((CUTL5, 22))
box('cut5g', (1.7, 0.8, 0.04), (X5, Y5, TOP5 + 0.02), M_GRASS, bv=0.006, parent=HALL)
prim('uv_sphere', 'cut5m', M_SOIL, HALL, loc=(X5, Y5 - 0.05, TOP5 + 0.04), segments=24, ring_count=12, radius=1.0, scale=(0.38, 0.14, 0.04))
headstone('hs5', HALL, (X5 + 0.62, Y5 - 0.05, TOP5 + 0.04), 0.32, '', rz=R(-90))
FAM5 = [figure('fam5a', 'man', M_COAT[0], (X5 - 0.74, Y5 - 0.02, TOP5 + 0.04), 2.2, rz=R(-20)), figure('fam5b', 'lady', M_DRESS[4], (X5 - 0.6, Y5 + 0.12, TOP5 + 0.04), 2.2, rz=R(-20)),
        figure('fam5c', 'lady', M_DRESS[2], (X5 - 0.6, Y5 - 0.14, TOP5 + 0.04), 1.5, rz=R(-20))]
for o_ in FAM5: hide(o_)
MS5 = mortsafe('ms5', HALL, (X5 + 0.02, Y5 - 0.05, TOP5 + 0.045), 0.42, rz=R(90))
MS5_Z = TOP5 + 0.045
MS5['lock'].location = (-0.475 - 0.05, 0, 1.05 * 0.52 - 0.1); MS5['lock'].rotation_euler = (0, 0, R(-90))     # the padlock on the long side, facing us
track_spot('e5', X5, (X5, Y5, 0.9), 1000, ang=46)

# ================================================================ exhibit 6: six weeks; the cage is dug up and rented to the next family (x = 21.8)
X6, Y6 = 21.8, 4.1
TOP6 = table('tab6', X6, Y6, 1.5, 0.8)
GA6, GB6 = Vector((X6 - 0.38, Y6 + 0.05, TOP6)), Vector((X6 + 0.38, Y6 + 0.05, TOP6))
for k, g_ in enumerate((GA6, GB6)):
    mound(f'gr6{k}', HALL, tuple(g_), 0.27); headstone(f'hs6{k}', HALL, (g_.x, g_.y + 0.36, TOP6), 0.26, '')
MS6 = mortsafe('ms6', HALL, tuple(GA6 + Vector((0, 0, 0.015))), 0.28)
FAMB6 = hide(figure('fam6', 'lady', M_DRESS[0], (GB6.x - 0.24, GB6.y - 0.12, TOP6), 1.9))
DOC6 = figure('doc6', 'doctor', M_HAT, (GA6.x + 0.25, GA6.y - 0.16, TOP6), 1.9); DOC6_0 = Vector(DOC6.location)
TAG6 = empty('tag6', HALL); box('tag6p', (0.14, 0.004, 0.07), (0, 0, 0), M_TAG, bv=0.004, parent=TAG6)
text3d('tag6t', 'FOR RENT', 0.022, (0, -0.004, 0), (R(90), 0, 0), M_INK, TAG6, extrude=0.0005); hide(TAG6)
CAL6 = empty('cal6', HALL, loc=(X6, 5.36, 1.95))
box('cal6b', (0.7, 0.02, 0.5), (0, 0, 0), M_PAPER, bv=0.005, parent=CAL6); box('cal6f', (0.74, 0.016, 0.54), (0, 0.006, 0), M_WOODDK, bv=0.005, parent=CAL6)
box('cal6r', (0.7, 0.012, 0.1), (0, -0.012, 0.2), M_RED, parent=CAL6)
WK6 = [hide(text3d(f'cal6w{k}', f'WEEK {k + 1}', 0.12, (0, -0.016, -0.05), (R(90), 0, 0), M_INK, CAL6, extrude=0.002)) for k in range(6)]
track_spot('e6', X6, (X6, Y6, 1.1), 1000, ang=50)

# ================================================================ exhibit 7: the twist - Burke and Hare never dug a grave; 1828; the tally to 16; coins (x = 25.4)
X7, Y7 = 25.4, 4.1
lathe('ped7', [(0.0, 0.0), (0.32, 0.0), (0.32, 0.06), (0.27, 0.1), (0.25, 0.8), (0.3, 0.84), (0.3, 0.9), (0.0, 0.9)], 40, M_MARBLE, HALL, loc=(X7 - 0.2, Y7, 0))
TOP7 = 0.9
BH7 = [figure('burke7', 'man', M_COAT[0], (X7 - 0.31, Y7, TOP7), 3.0, rz=R(-10)), figure('hare7', 'man', M_COAT[2], (X7 - 0.09, Y7 + 0.02, TOP7), 3.0, rz=R(12))]
box('ped7p', (0.4, 0.012, 0.07), (X7 - 0.2, Y7 - 0.265, 0.72), M_GILT, bv=0.003, parent=HALL)
text3d('ped7t', 'BURKE & HARE', 0.034, (X7 - 0.2, Y7 - 0.273, 0.72), (R(90), 0, 0), M_INK, HALL, extrude=0.001)
SHV7 = shovel('shv7', HALL, (X7 + 0.3, Y7 - 0.05, 0.0), 1.0, (R(-4), R(-14), 0))
XM7 = empty('xm7', HALL, loc=(X7 + 0.24, Y7 - 0.22, 0.55))
for sg in (-1, 1): box(f'xm7{sg}', (0.05, 0.03, 0.6), (0, 0, 0), M_STAMP, bv=0.01, rot=(0, R(38 * sg), 0), parent=XM7)
hide(XM7)
BD7 = empty('bd7', HALL, loc=(X7 + 0.05, 5.36, 2.05))
box('bd7b', (1.2, 0.02, 0.7), (0, 0, 0), M_CHALKB, bv=0.006, parent=BD7); box('bd7f', (1.26, 0.016, 0.76), (0, 0.006, 0), M_WOODDK, bv=0.006, parent=BD7)
TALLY7 = []
for k in range(16):
    g_, j_ = divmod(k, 5)
    gx = -0.42 + 0.27 * g_
    if j_ < 4: TALLY7.append(chalk_line(f'ty7{k}', (gx + 0.04 * j_, -0.17), (gx + 0.04 * j_, 0.13), BD7, th=0.014))
    else: TALLY7.append(chalk_line(f'ty7{k}', (gx - 0.03, -0.12), (gx + 0.15, 0.08), BD7, th=0.014))
for pv in TALLY7: pv.location.y = -0.012
YEAR7 = hide(wall_sign('sg7', X7 + 0.05, 2.65, '1828', 0.8, 0.32, 0.18))
COINS7 = []
for k in range(7):
    COINS7.append(hide(prim('cylinder', f'coin7{k}', M_COIN, HALL, loc=(X7 + 0.12 + 0.05 * (k % 2), Y7 - 0.25, TOP7 + 0.008 + 0.013 * k), vertices=24, radius=0.032, depth=0.011)))
track_spot('e7', X7, (X7, Y7, 1.2), 1000, ang=50)

# ================================================================ exhibit 8: Burke hanged (the newspaper); his body given to the medical school (x = 29.0)
X8, Y8 = 29.0, 4.1
BD8 = easel('eas8', X8 - 0.38, Y8 - 0.1, 0.5, 0.66, 1.2)
text3d('eas8m', 'NEWS', 0.07, (0, -0.008, 0.24), (R(90), 0, 0), M_INK, BD8, extrude=0.001)
box('eas8r', (0.44, 0.004, 0.006), (0, -0.008, 0.19), M_INK, parent=BD8)
HEAD8 = text3d('eas8h', 'BURKE\nHANGED', 0.075, (0, -0.008, 0.06), (R(90), 0, 0), M_INK, BD8, extrude=0.001); hide(HEAD8)
text3d('eas8d', 'JANUARY 1829', 0.03, (0, -0.008, -0.12), (R(90), 0, 0), M_GREY, BD8, extrude=0.001)
for k in range(4): box(f'eas8l{k}', (0.38, 0.004, 0.008), (0, -0.008, -0.18 - 0.025 * k), M_GREY, parent=BD8)
TOP8 = table('tab8', X8 + 0.3, Y8, 0.85, 0.7)
SCH8 = schoolhouse('sch8', HALL, (X8 + 0.42, Y8 + 0.1, TOP8), 0.8)
text3d('sch8t', 'MEDICAL SCHOOL', 0.024, (X8 + 0.42, Y8 + 0.1 - 0.165, TOP8 + 0.335), (R(90), 0, 0), M_INK, HALL, extrude=0.0005)
COF8 = hide(coffin('cof8', HALL, (X8 + 0.05, Y8 - 0.12, TOP8), 0.1))
COF8_A, COF8_B = Vector((X8 + 0.02, Y8 - 0.16, TOP8)), Vector((X8 + 0.42, Y8 - 0.02, TOP8))
track_spot('e8', X8, (X8, Y8, 1.1), 1000, ang=48)

# ================================================================ exhibit 9: 1832 - the new law PASSED; the cages not needed (x = 32.6)
X9, Y9 = 32.6, 4.1
platform(X9 - 0.3, 0.9)
box('lect9', (0.5, 0.4, 0.95), (X9 - 0.3, 4.05, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK9 = empty('bk9', HALL, loc=(X9 - 0.3, 4.05, PLAT_Z + 1.0)); BK9.rotation_euler = (R(32), 0, 0); BK9.scale = (1.6, 1.6, 1.6)
box('bk9sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK9)
for s_ in (-1, 1):
    box(f'bk9c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0.012), M_WOODDK, bv=0.003, parent=BK9)
    box(f'bk9p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.023), M_PARCH, parent=BK9)
text3d('bk9t', 'NEW LAW\n1832', 0.026, (-0.1, 0.05, 0.0295), (0, 0, 0), M_INK, BK9, extrude=0.0005)
text3d('bk9u', 'BODIES FOR\nDOCTORS\nTHE LEGAL WAY', 0.018, (0.1, 0.06, 0.0295), (0, 0, 0), M_INK, BK9, extrude=0.0005)
STAMP9 = empty('stamp9', BK9, loc=(0.1, -0.06, 0.034)); STAMP9.rotation_euler = (0, 0, R(10))
text3d('stamp9t', 'PASSED', 0.042, (0, 0, 0), (0, 0, 0), M_STAMP, STAMP9, extrude=0.002); hide(STAMP9)
YEAR9 = hide(wall_sign('sg9', X9, 2.35, '1832', 0.9, 0.36, 0.2))
TOP9 = table('tab9', X9 + 0.45, Y9 + 0.05, 0.6, 0.6, 0.7)
mound('gr9', HALL, (X9 + 0.45, Y9 + 0.05, TOP9), 0.26)
MS9 = mortsafe('ms9', HALL, (X9 + 0.45, Y9 + 0.05, TOP9 + 0.015), 0.28)
MS9_0 = Vector((X9 + 0.45, Y9 + 0.05, TOP9 + 0.015))
track_spot('e9', X9, (X9, Y9, 1.1), 1000, ang=48)

# ================================================================ exhibit 10: the payoff - Burke's skeleton in a glass case, still on display (x = 36.2)
X10, Y10 = 36.2, 4.3
box('case10b', (0.9, 0.7, 0.3), (X10, Y10, 0.15), M_WOODDK, bv=0.01, parent=HALL)
box('case10t', (0.9, 0.7, 0.06), (X10, Y10, 2.13), M_WOODDK, bv=0.01, parent=HALL)
box('case10g', (0.86, 0.66, 1.8), (X10, Y10, 1.2), M_CASEG, parent=HALL)
for sx in (-1, 1):
    for sy in (-1, 1): box(f'case10p{sx}{sy}', (0.04, 0.04, 1.8), (X10 + 0.43 * sx, Y10 + 0.33 * sy, 1.2), M_GILT, parent=HALL)
box('case10bk', (0.84, 0.02, 1.78), (X10, Y10 + 0.32, 1.2), M_VELVET, parent=HALL)
SKEL10 = skeleton('sk10', HALL, (X10, Y10, 0.3), 0.98)
tube('sk10st', [(X10, Y10 + 0.12, 0.3), (X10, Y10 + 0.12, 1.25), (X10, Y10 + 0.02, 1.3)], 0.008, M_STEEL, HALL, seg=8)
box('case10pl', (0.42, 0.012, 0.08), (X10, Y10 - 0.356, 0.17), M_GILT, bv=0.003, parent=HALL)
text3d('case10pt', 'WILLIAM BURKE', 0.036, (X10, Y10 - 0.364, 0.17), (R(90), 0, 0), M_INK, HALL, extrude=0.001)
track_spot('e10', X10, (X10, Y10, 1.2), 260, ang=40)
CASEL10 = light_at('case10l', 'SPOT', (X10, Y10 - 1.1, 2.7), (X10, Y10, 1.15), 0.0, (1.0, 0.95, 0.85), 0.1); CASEL10.data.spot_size = R(32); CASEL10.data.spot_blend = 0.5
