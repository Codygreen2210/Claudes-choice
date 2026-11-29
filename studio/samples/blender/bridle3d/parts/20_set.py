
# ================================================================ set: a museum hall (x -4..30.8), the scold's bridle story in exhibits along the back wall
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


# ================================================================ exhibit 0: the bridle on a display head (x = 0)
X0, Y0 = 0.0, 4.3
def display_bust(name, x, y, h, s, m, label):
    """a display head on a column: one smooth mannequin surface (metaballs melted together, then frozen to a mesh) on lathe shoulders"""
    rt = empty(name, HALL, loc=(x, y, 0))
    lathe(name + 'c', [(0.0, 0.0), (0.24, 0.0), (0.24, 0.06), (0.15, 0.1), (0.12, h - 0.08), (0.2, h - 0.04), (0.2, h), (0.0, h)], 40, M_MARBLE, rt)
    box(name + 'nb', (0.36, 0.012, 0.07), (0, -0.135, h - 0.3), M_GILT, bv=0.003, parent=rt)
    text3d(name + 'nt', label, 0.04, (0, -0.142, h - 0.3), (R(90), 0, 0), M_INK, rt, extrude=0.001)
    up = empty(name + 'u', rt, loc=(0, 0, h)); up.scale = (s, s, s)
    lathe(name + 't', [(0.0, 0.0), (0.07, 0.0), (0.07, 0.04), (0.2, 0.1), (0.23, 0.2), (0.16, 0.3), (0.075, 0.335), (0.0, 0.34)], 48, m, up).scale = (1.0, 0.6, 1.0)
    hz = np.load(asset('head.npz')); v, f = hz['v'], hz['f']          # the sculpt: assets/head_sdf.py
    me = bpy.data.meshes.new(name + 'hm'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 3, np.int32))
    me.update(); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.materials.append(m)
    head = obj(name + 'head', me, None, (0, 0, 0), up)
    return rt, up, head
BUST0, UP0, HEAD0 = display_bust('bust0', X0, Y0, 1.1, 1.4, M_BUSTG, 'BRANKS')
from mathutils.bvhtree import BVHTree
HEAD_BVH = BVHTree.FromPolygons([v.co.copy() for v in HEAD0.data.vertices], [tuple(p_.vertices) for p_ in HEAD0.data.polygons])
vs_ = [v.co for v in HEAD0.data.vertices]; print('HEAD bbox', [round(min(v[i] for v in vs_), 4) for i in range(3)], [round(max(v[i] for v in vs_), 4) for i in range(3)], len(vs_))
BR0 = bridle('br0', UP0, M_IRONB, M_TONGUE, HEAD_BVH)
HEADC = Vector((X0, Y0, 1.1 + 0.52 * 1.4))
wall_sign('sg0', X0, 2.95, "THE SCOLD'S BRIDLE", 2.4, 0.42, 0.15)
track_spot('e0', X0, (X0, Y0, 1.7), 1000, ang=40)
KEY0 = light_at('key0', 'AREA', (X0 - 1.3, Y0 - 1.6, 2.6), HEADC, 120, (1.0, 0.93, 0.85), 0.8)
MUSEUM_LIGHTS.append((KEY0, 120))

# ================================================================ exhibit 1: who were scolds - three lady figures and what they were blamed for (x = 3.6)
X1, Y1 = 3.6, 4.1
TOP1 = table('tab1', X1, Y1, 1.0, 0.6)
LADIES1 = [figure(f'lady1{k}', 'lady', M_DRESS[k], (X1 + (k - 1) * 0.24, Y1 + 0.06, TOP1), 1.75) for k in range(3)]
BUB1 = [bubble(f'bub1{k}', (X1 + (k - 1) * 0.24 + 0.02, Y1 + 0.03, TOP1 + 0.34), tx, 0.034, 0.21, 0.09) for k, tx in enumerate(('GOSSIP', 'ARGUE', 'TALK BACK'))]
CARD1 = tent_card('cd1', (X1, Y1 - 0.24, TOP1), 'COMMON SCOLDS', 0.03, M_INK, 0.34, 0.065)
wall_sign('sg1', X1, 2.35, 'SCOLDS', 1.0, 0.4, 0.16)
track_spot('e1', X1, (X1, Y1, 0.9), 950, ang=42)

# ================================================================ exhibit 2: Scotland, 1567 - a wall map with a pin on Edinburgh (x = 7.2)
X2 = 7.2
MAP2 = empty('map2', HALL, loc=(X2, 5.35, 1.72)); MAP2.scale = (1.25, 1.25, 1.25)
box('map2s', (1.0, 0.02, 1.36), (0, 0, 0), M_SEA, bv=0.005, parent=MAP2)
box('map2f', (1.06, 0.018, 1.42), (0, 0.008, 0), M_GILT, bv=0.006, parent=MAP2)
def ll(pts, lon0, lat0, k):
    c_ = math.cos(math.radians(lat0)); return [((lo - lon0) * c_ * k, (la - lat0) * k) for lo, la in pts]
SCOT_LL = [(-5.0, 58.62), (-4.75, 58.57), (-4.4, 58.53), (-3.52, 58.6), (-3.37, 58.67), (-3.02, 58.64), (-3.08, 58.44), (-3.65, 58.12), (-4.0, 57.86),
           (-3.77, 57.87), (-4.03, 57.68), (-4.22, 57.48), (-3.87, 57.59), (-3.28, 57.72), (-2.96, 57.68), (-2.0, 57.69), (-1.78, 57.5), (-2.09, 57.15),
           (-2.2, 56.96), (-2.47, 56.71), (-2.58, 56.56), (-2.97, 56.46), (-2.59, 56.28), (-3.15, 56.11), (-3.7, 56.03), (-3.17, 55.98), (-2.72, 56.06),
           (-2.52, 56.0), (-2.13, 55.9), (-2.0, 55.77), (-2.3, 55.63), (-2.7, 55.35), (-3.07, 55.0), (-3.26, 54.98), (-4.05, 54.84), (-4.39, 54.68),
           (-4.86, 54.64), (-5.12, 54.84), (-5.03, 54.9), (-4.86, 55.24), (-4.63, 55.46), (-4.82, 55.64), (-4.76, 55.95), (-5.05, 55.85), (-5.3, 55.5),
           (-5.6, 55.42), (-5.8, 55.29), (-5.7, 55.7), (-5.55, 56.05), (-5.47, 56.41), (-5.75, 56.6), (-6.23, 56.73), (-5.83, 57.0), (-5.71, 57.28),
           (-5.82, 57.43), (-5.7, 57.73), (-5.16, 57.9), (-5.25, 58.15), (-5.05, 58.46)]
ENG_LL = [(-2.0, 55.77), (-1.8, 55.5), (-1.55, 55.1), (-1.3, 54.6), (-1.15, 54.0), (-3.6, 54.0), (-3.6, 54.5), (-3.4, 54.9), (-3.07, 55.0), (-2.7, 55.35), (-2.3, 55.63)]
LL2 = (-3.95, 56.32, 0.28)
SCOT = ll(SCOT_LL, *LL2)
flat_poly('scot2', SCOT, M_LAND, MAP2)
flat_poly('eng2', ll(ENG_LL, *LL2), M_LAND2, MAP2, y=-0.012)
text3d('map2t', 'SCOTLAND', 0.07, (-0.03, -0.026, 0.27), (R(90), 0, 0), M_INK, MAP2, extrude=0.001)
text3d('map2e', 'ENGLAND', 0.045, (0.05, -0.026, -0.6), (R(90), 0, 0), M_GREY, MAP2, extrude=0.001)
EDIN = Vector((*ll([(-3.19, 55.95)], *LL2)[0][:1], -0.03, *ll([(-3.19, 55.95)], *LL2)[0][1:]))
PIN2 = empty('pin2', MAP2)
tube('pin2n', [(0, 0, 0), (0, -0.05, 0)], 0.003, M_STEEL, PIN2, seg=6)
prim('uv_sphere', 'pin2h', M_STAMP, PIN2, loc=(0, -0.055, 0), segments=12, ring_count=8, radius=0.022)
EDLBL2 = text3d('map2ed', 'EDINBURGH', 0.042, (EDIN.x + 0.13, -0.026, EDIN.z - 0.06), (R(90), 0, 0), M_INK, MAP2, extrude=0.001)
YEAR2 = wall_sign('sg2', X2, 2.95, '1567', 0.9, 0.36, 0.2)
track_spot('e2', X2, (X2, 5.0, 1.7), 950, ang=50)

# ================================================================ exhibit 3: the first record - the stall, the official's scale, the town cross, an hourglass (x = 10.6)
X3, Y3 = 10.6, 4.05
TOP3 = table('tab3', X3, Y3, 1.3, 0.8)
SX3 = X3 - 0.15
box('stall3', (0.3, 0.13, 0.08), (SX3, Y3 + 0.14, TOP3 + 0.04), M_WOOD, bv=0.004, parent=HALL)
for sx in (-1, 1):
    for sy in (0, 1): tube(f'stp3{sx}{sy}', [(SX3 + 0.14 * sx, Y3 + 0.08 + 0.13 * sy, TOP3), (SX3 + 0.14 * sx, Y3 + 0.08 + 0.13 * sy, TOP3 + 0.27)], 0.004, M_WOODDK, HALL, seg=6)
OFF3 = figure('off3', 'official', M_OFFC, (SX3 - 0.06, Y3 + 0.27, TOP3), 1.5)
# the balance scale on the stall: a post, a beam that tips, two pans on cords
SC3 = Vector((SX3 + 0.05, Y3 + 0.12, TOP3 + 0.08))
tube('scp3', [tuple(SC3), tuple(SC3 + Vector((0, 0, 0.12)))], 0.0035, M_BRASS, HALL, seg=8)
box('scb3', (0.04, 0.03, 0.006), tuple(SC3 + Vector((0, 0, 0.003))), M_BRASS, parent=HALL)
BEAM3 = empty('beam3', HALL, loc=tuple(SC3 + Vector((0, 0, 0.12))))
tube('scbm3', [(-0.075, 0, 0), (0.075, 0, 0)], 0.0028, M_BRASS, BEAM3, seg=8)
PANS3 = []
for sx in (-1, 1):
    pv = empty(f'pan3{sx}', BEAM3, loc=(0.075 * sx, 0, 0))
    for a_ in (0, 2.1, 4.2): tube(f'pc3{sx}{a_}', [(0, 0, 0), (0.022 * math.cos(a_), 0.022 * math.sin(a_), -0.07)], 0.0008, M_BRASS, pv, seg=4)
    lathe(f'pd3{sx}', [(0.0, -0.074), (0.03, -0.074), (0.034, -0.066), (0.03, -0.068), (0.0, -0.07)], 20, M_BRASS, pv)
    PANS3.append(pv)
prim('cylinder', 'wt3', M_IRON, PANS3[0], loc=(0, 0, -0.064), vertices=12, radius=0.01, depth=0.012)
LADY3 = figure('lady3', 'lady', M_SCOLD, (X3 - 0.06, Y3 - 0.1, TOP3), 1.5)
LADY3_A = Vector((X3 - 0.06, Y3 - 0.1, TOP3)); LADY3_B = Vector((X3 + 0.1, Y3 + 0.07, TOP3))
MB3 = mini_bridle('mb3', LADY3, M_IRONB)
BUB3 = bubble('bub3', (X3 + 0.0, Y3 - 0.14, TOP3 + 0.35), 'FAKE\nMEASURES!', 0.03, 0.22, 0.12, tail=-1)
# the town cross: steps, a shaft, a capital and a cross on top
XC3 = Vector((X3 + 0.19, Y3 + 0.18, TOP3))
lathe('mc3s', [(0.0, 0.0), (0.11, 0.0), (0.11, 0.025), (0.08, 0.025), (0.08, 0.05), (0.055, 0.05), (0.055, 0.07), (0.0, 0.07)], 8, M_STONE, HALL, loc=tuple(XC3))
prim('cylinder', 'mc3c', M_STONE, HALL, loc=tuple(XC3 + Vector((0, 0, 0.2))), vertices=12, radius=0.018, depth=0.26)
lathe('mc3k', [(0.0, 0.33), (0.03, 0.33), (0.036, 0.345), (0.0, 0.35)], 12, M_STONE, HALL, loc=tuple(XC3))
box('mc3x', (0.012, 0.012, 0.07), tuple(XC3 + Vector((0, 0, 0.385))), M_STONE, parent=HALL)
box('mc3y', (0.045, 0.012, 0.012), tuple(XC3 + Vector((0, 0, 0.395))), M_STONE, parent=HALL)
CHAIN3 = empty('chain3', HALL)
_c0 = XC3 + Vector((-0.02, -0.01, 0.13)); _c1 = LADY3_B + Vector((0.01, 0.0, 0.07))
for k in range(7):
    u = (k + 0.5) / 7; p = _c0.lerp(_c1, u) + Vector((0, 0, -0.025 * math.sin(math.pi * u)))
    lk = lathe(f'ch3{k}', [(0.006, -0.0015), (0.0095, -0.0015), (0.0095, 0.0015), (0.006, 0.0015)], 12, M_IRON, CHAIN3, loc=tuple(p))
    d_ = (_c1 - _c0).normalized(); lk.rotation_mode = 'QUATERNION'
    lk.rotation_quaternion = d_.to_track_quat('X', 'Z') @ Quaternion((1, 0, 0), R(90) * (k % 2)) @ Quaternion((0, 1, 0), R(90)); lk.scale = (1.0, 1.4, 1.0)
CHAIN3.scale = (1e-4,) * 3
# the hourglass that turns over for "an hour"
HG3 = empty('hg3', HALL, loc=(X3 + 0.2, Y3 - 0.2, TOP3 + 0.075))
for sz in (-1, 1): prim('cylinder', f'hg3d{sz}', M_WOODDK, HG3, loc=(0, 0, 0.068 * sz), vertices=16, radius=0.04, depth=0.012)
for a_ in (0.5, 2.6, 4.7): tube(f'hg3r{a_}', [(0.033 * math.cos(a_), 0.033 * math.sin(a_), -0.064), (0.033 * math.cos(a_), 0.033 * math.sin(a_), 0.064)], 0.003, M_WOODDK, HG3, seg=6)
lathe('hg3g', [(0.001, -0.062), (0.027, -0.06), (0.026, -0.03), (0.006, -0.004), (0.004, 0.0), (0.006, 0.004), (0.026, 0.03), (0.027, 0.06), (0.001, 0.062)], 24, M_GLASS, HG3)
SANDT3 = lathe('hg3st', [(0.0, 0.0), (0.02, 0.0), (0.0, 0.03)], 20, M_SAND, HG3, loc=(0, 0, 0.012))
SANDB3 = lathe('hg3sb', [(0.0, 0.0), (0.022, 0.0), (0.0, 0.022)], 20, M_SAND, HG3, loc=(0, 0, -0.058))
wall_sign('sg3', X3, 2.35, 'EDINBURGH', 1.2, 0.4, 0.14)
track_spot('e3', X3, (X3, Y3, 0.95), 950, ang=44)

# ================================================================ exhibit 4: led through the streets - a little street, a crowd, things thrown (x = 14.0)
X4, Y4 = 14.0, 4.05
TOP4 = table('tab4', X4, Y4, 1.6, 0.8)
box('street4', (1.5, 0.22, 0.006), (X4, Y4 - 0.02, TOP4 + 0.003), M_COBBLE, parent=HALL)
for k in range(6):
    hx = X4 - 0.62 + 0.25 * k; hw = 0.2; hh = 0.16 + 0.04 * (k % 2)
    box(f'hs4{k}', (hw, 0.14, hh), (hx, Y4 + 0.28, TOP4 + hh / 2), M_WALLW, bv=0.004, parent=HALL)
    rf = prim('cone', f'rf4{k}', M_ROOF, HALL, loc=(hx, Y4 + 0.28, TOP4 + hh + 0.045), rot=(0, 0, R(45)), vertices=4, radius1=0.15, radius2=0.0, depth=0.09); rf.scale = (1.0, 0.68, 1.0)
    for wx in (-0.05, 0.05): box(f'wn4{k}{wx}', (0.03, 0.004, 0.04), (hx + wx, Y4 + 0.209, TOP4 + hh * 0.62), M_WOODDK, parent=HALL)
    box(f'dr4{k}', (0.04, 0.004, 0.07), (hx, Y4 + 0.209, TOP4 + 0.035), M_WOODDK, parent=HALL)
CROWD4 = []
for k in range(14):
    row = k % 2; cx = X4 - 0.66 + 0.1 * k + 0.03 * row
    cy = Y4 + (0.15 if row else -0.2)
    p_ = Vector((cx, cy, TOP4)); f_ = figure(f'cr4{k}', 'lady' if k % 3 == 0 else 'man', M_DRESS[k % 5] if k % 3 == 0 else M_COAT[k % 4], p_, 0.9, rz=R(180) if row == 0 else 0.0)
    CROWD4.append((f_, p_))
LADY4 = figure('lady4', 'lady', M_SCOLD, (X4 - 0.6, Y4 - 0.02, TOP4), 1.4, rz=R(-90))
MB4 = mini_bridle('mb4', LADY4, M_IRONB); MB4.scale = (1, 1, 1)
BEAD4 = figure('bead4', 'beadle', M_FIGD, (X4 - 0.45, Y4 - 0.02, TOP4), 1.4, rz=R(-90))
THROW4 = [prim('uv_sphere', f'th4{k}', M_THROW if k % 2 else M_THROW2, HALL, loc=(0, 0, -60), segments=10, ring_count=6, radius=1.0, scale=(0.011, 0.01, 0.009)) for k in range(8)]
wall_sign('sg4', X4, 2.35, 'PUBLIC SHAME', 1.4, 0.4, 0.14)
track_spot('e4', X4, (X4, Y4, 0.95), 1000, ang=46)

# ================================================================ exhibit 5: a husband's request (x = 17.4)
X5, Y5 = 17.4, 4.05
lathe('plt5', [(0.0, 0.0), (0.42, 0.0), (0.42, 0.7), (0.45, 0.72), (0.45, 0.76), (0.0, 0.76)], 48, M_PLATM, HALL, loc=(X5, Y5, 0))
TOP5 = 0.76
HUS5 = figure('hus5', 'man', M_COAT[0], (X5 - 0.17, Y5 + 0.02, TOP5), 1.7)
WIFE5 = figure('wife5', 'lady', M_SCOLD, (X5 - 0.0, Y5 + 0.04, TOP5), 1.7)
OFF5 = figure('off5', 'official', M_OFFC, (X5 + 0.2, Y5 + 0.1, TOP5), 1.7, rz=R(25))
MB5 = mini_bridle('mb5', WIFE5, M_IRONB)
NOTE5 = empty('note5', HALL)
box('nt5p', (0.11, 0.004, 0.075), (0, 0, 0), M_PARCH, parent=NOTE5)
text3d('nt5t', 'REQUEST', 0.017, (0, -0.003, 0.01), (R(90), 0, 0), M_INK, NOTE5, extrude=0.0005)
for k in range(2): box(f'nt5l{k}', (0.07, 0.002, 0.003), (0, -0.003, -0.012 - 0.012 * k), M_GREY, parent=NOTE5)
NOTE5_A = Vector((X5 - 0.17, Y5 - 0.06, TOP5 + 0.15)); NOTE5_B = Vector((X5 + 0.21, Y5 - 0.14, TOP5 + 0.065))
NOTE5.location = (0, 0, -60)
OKS5 = stamp_text('ok5', 'YES', 0.04, (0, -0.005, -0.004), (R(90), 0, R(-10)), M_GREENINK, NOTE5)
wall_sign('sg5', X5, 2.35, 'HUSBANDS COULD ASK', 1.8, 0.4, 0.13)
track_spot('e5', X5, (X5, Y5, 0.95), 950, ang=40)

# ================================================================ exhibit 6: the twist - the law book; the town council and the church court (x = 20.8)
X6 = 20.8
platform(X6, 2.0)
box('lect6', (0.62, 0.46, 0.95), (X6 - 0.4, 4.0, PLAT_Z + 0.475), M_WOODDK, bv=0.01, parent=HALL)
BK6 = empty('bk6', HALL, loc=(X6 - 0.4, 4.0, PLAT_Z + 1.0)); BK6.rotation_euler = (R(32), 0, 0); BK6.scale = (1.75, 1.75, 1.75)
box('bk6sp', (0.02, 0.24, 0.02), (0, 0, 0.0), M_LEATHER, parent=BK6)
PG6 = []
for s_ in (-1, 1):
    pv = empty(f'bk6pv{s_}', BK6, loc=(0, 0, 0.012))
    box(f'bk6c{s_}', (0.2, 0.26, 0.012), (s_ * 0.1, 0, 0), M_WOODDK, bv=0.003, parent=pv)
    box(f'bk6p{s_}', (0.19, 0.25, 0.01), (s_ * 0.1, 0, 0.011), M_PARCH, parent=pv)
    PG6.append((pv, s_))
text3d('bk6t', 'LAWS AND\nPUNISHMENTS', 0.017, (-0.1, 0.05, 0.0175), (0, 0, 0), M_INK, PG6[0][0], extrude=0.0005)
for k in range(5): box(f'bk6la{k}', (0.13, 0.006, 0.001), (-0.1, -0.02 - 0.02 * k, 0.017), M_GREY, parent=PG6[0][0])
for k in range(9): box(f'bk6l{k}', (0.13, 0.006, 0.001), (0.1, 0.09 - 0.022 * k, 0.017), M_GREY, parent=PG6[1][0])
STAMP6 = empty('stamp6', BK6, loc=(0.1, 0.0, 0.03)); STAMP6.rotation_euler = (0, 0, R(10))
text3d('stamp6t', 'NOT\nLEGAL', 0.05, (0, 0, 0), (0, 0, 0), M_STAMP, STAMP6, extrude=0.002); STAMP6.scale = (1e-4,) * 3
TOP6 = table('tab6', X6 + 0.48, 4.05, 0.9, 0.55, 0.78 + PLAT_Z - PLAT_Z) + 0.0
def town_hall(name, loc):
    rt = empty(name, HALL, loc=loc)
    box(name + 'b', (0.22, 0.13, 0.12), (0, 0, 0.06), M_WALLW, bv=0.003, parent=rt)
    rf = prim('cone', name + 'r', M_ROOF, rt, loc=(0, 0, 0.15), rot=(0, 0, R(45)), vertices=4, radius1=0.16, radius2=0.0, depth=0.06); rf.scale = (1.0, 0.62, 1.0)
    box(name + 't', (0.05, 0.05, 0.12), (0, 0, 0.2), M_WALLW, bv=0.002, parent=rt)
    prim('cone', name + 'tr', M_ROOF, rt, loc=(0, 0, 0.285), rot=(0, 0, R(45)), vertices=4, radius1=0.045, radius2=0.0, depth=0.05)
    prim('cylinder', name + 'ck', M_WHITE, rt, loc=(0, -0.026, 0.22), rot=(R(90), 0, 0), vertices=16, radius=0.014, depth=0.003)
    for wx in (-0.07, 0.0, 0.07): box(f'{name}w{wx}', (0.025, 0.004, 0.04), (wx, -0.066, 0.065), M_WOODDK, parent=rt)
    rt.scale = (1e-4,) * 3; return rt
def church(name, loc):
    rt = empty(name, HALL, loc=loc)
    box(name + 'b', (0.13, 0.22, 0.11), (0, 0.03, 0.055), M_STONE, bv=0.003, parent=rt)
    rf = prim('cone', name + 'r', M_ROOF, rt, loc=(0, 0.03, 0.135), rot=(0, 0, R(45)), vertices=4, radius1=0.12, radius2=0.0, depth=0.05); rf.scale = (0.62, 1.0, 1.0)
    box(name + 't', (0.07, 0.07, 0.2), (0, -0.09, 0.1), M_STONE, bv=0.002, parent=rt)
    prim('cone', name + 'sp', M_ROOF, rt, loc=(0, -0.09, 0.25), rot=(0, 0, R(45)), vertices=4, radius1=0.055, radius2=0.0, depth=0.1)
    box(name + 'cx', (0.006, 0.006, 0.04), (0, -0.09, 0.315), M_GILT, parent=rt); box(name + 'cy', (0.022, 0.006, 0.006), (0, -0.09, 0.32), M_GILT, parent=rt)
    box(name + 'd', (0.03, 0.004, 0.05), (0, -0.126, 0.025), M_WOODDK, parent=rt)
    rt.scale = (1e-4,) * 3; return rt
HALL6 = town_hall('th6', (X6 + 0.3, 4.12, TOP6)); CHURCH6 = church('chu6', (X6 + 0.66, 4.12, TOP6))
CD6A = tent_card('cd6a', (X6 + 0.3, 3.88, TOP6), 'TOWN COUNCIL', 0.022, M_INK, 0.2, 0.08); CD6B = tent_card('cd6b', (X6 + 0.66, 3.88, TOP6), 'CHURCH COURT', 0.022, M_INK, 0.2, 0.08)
MB6 = empty('mb6r', HALL, loc=(X6 + 0.48, 4.0, TOP6)); _mb6 = mini_bridle('mb6', MB6, M_IRONB, z=0.03, r=0.03); _mb6.scale = (1, 1, 1); MB6.scale = (1e-4,) * 3
wall_sign('sg6', X6, 2.75, 'THE TWIST', 1.1, 0.38, 0.15)
track_spot('e6', X6, (X6, 4.4, 1.2), 1000, ang=50)

# ================================================================ exhibit 7: a timeline - 1567 to 1856 to 1967; the old law, ENDED (x = 24.4)
X7 = 24.4
TL7 = empty('tl7', HALL, loc=(X7, 5.36, 2.0))
box('tl7b', (1.5, 0.02, 0.95), (0, 0, 0), M_PLAQ, bv=0.006, parent=TL7)
box('tl7f', (1.56, 0.016, 1.01), (0, 0.006, 0), M_GILT, bv=0.006, parent=TL7)
def yx(yr): return -0.6 + 1.2 * (yr - 1567) / 400
box('tl7ax', (1.26, 0.012, 0.01), (0, -0.013, -0.05), M_GILT, parent=TL7)
TLTX7 = {}
for yr, tx in ((1567, '1567\nFIRST RECORD'), (1856, '1856\nLAST KNOWN USE'), (1967, '1967\nNO LONGER\nA CRIME')):
    box(f'tl7m{yr}', (0.02, 0.012, 0.1), (yx(yr), -0.014, -0.05), M_GILT, parent=TL7)
    TLTX7[yr] = text3d(f'tl7t{yr}', tx, 0.068, (yx(yr) + (0.1 if yr == 1567 else (-0.12 if yr == 1967 else 0.0)), -0.016, -0.28 if yr != 1856 else 0.2), (R(90), 0, 0), M_GILT, TL7, extrude=0.002)
    if yr != 1567: TLTX7[yr].scale = (1e-4,) * 3
BAR7A = empty('bar7a', TL7, loc=(yx(1567), -0.016, -0.05)); box('tl7ba', (yx(1856) - yx(1567), 0.012, 0.045), ((yx(1856) - yx(1567)) / 2, 0, 0), M_GILT, parent=BAR7A); BAR7A.scale = (1e-4, 1, 1)
BAR7B = empty('bar7b', TL7, loc=(yx(1856), -0.018, -0.05)); box('tl7bb', (yx(1967) - yx(1856), 0.012, 0.045), ((yx(1967) - yx(1856)) / 2, 0, 0), M_STAMP, parent=BAR7B); BAR7B.scale = (1e-4, 1, 1)
LAW7 = empty('law7', HALL, loc=(X7, 5.34, 1.2))
box('law7p', (0.8, 0.012, 0.3), (0, 0, 0), M_PARCH, parent=LAW7); box('law7f', (0.84, 0.01, 0.34), (0, 0.005, 0), M_WOODDK, parent=LAW7)
text3d('law7t', 'CRIME: BEING A\nCOMMON SCOLD', 0.05, (0, -0.008, 0.0), (R(90), 0, 0), M_INK, LAW7, extrude=0.0008)
STAMP7 = stamp_text('stamp7', 'ENDED', 0.1, (0.05, -0.016, -0.01), (R(90), 0, 0), M_STAMP, LAW7, rz=R(-8))
track_spot('e7', X7, (X7, 5.0, 1.6), 950, ang=50)

# ================================================================ exhibit 8: New Jersey - a wall map, a desk, a gavel; 1970 and 1972 (x = 27.8)
X8 = 27.8
MAP8 = empty('map8', HALL, loc=(X8 + 0.12, 5.35, 1.78)); MAP8.scale = (1.35, 1.35, 1.35)
box('map8s', (0.7, 0.02, 1.0), (0, 0, -0.02), M_SEA, bv=0.005, parent=MAP8)
box('map8f', (0.76, 0.018, 1.06), (0, 0.008, -0.02), M_GILT, bv=0.006, parent=MAP8)
NJ_LL = [(-74.69, 41.36), (-74.2, 41.18), (-73.9, 41.0), (-73.95, 40.85), (-74.1, 40.65), (-74.03, 40.47), (-74.0, 40.22), (-74.07, 39.95), (-74.1, 39.76),
         (-74.25, 39.55), (-74.42, 39.36), (-74.65, 39.12), (-74.95, 38.93), (-74.9, 39.17), (-75.2, 39.25), (-75.55, 39.48), (-75.47, 39.62), (-75.2, 39.85),
         (-74.9, 40.08), (-74.76, 40.22), (-74.95, 40.35), (-75.1, 40.55), (-75.2, 40.85), (-75.13, 40.97), (-74.95, 41.12)]
LL8 = (-74.75, 40.15, 0.33)
NJ = ll(NJ_LL, *LL8)
flat_poly('nj8', NJ, M_LAND, MAP8)
_x0, _x1, _z0, _z1 = -0.33, 0.33, -0.48, 0.48
flat_poly('pa8', ll([(-75.47, 39.62), (-75.2, 39.85), (-74.9, 40.08), (-74.76, 40.22), (-74.95, 40.35), (-75.1, 40.55), (-75.2, 40.85), (-75.13, 40.97),
                     (-74.95, 41.12), (-74.69, 41.36), (-74.2, 41.18), (-73.9, 41.0), (-73.6, 41.0), (-73.6, 41.55), (-76.0, 41.55), (-76.0, 39.62)], *LL8), M_LAND2, MAP8, y=-0.012)
flat_poly('de8', ll([(-75.55, 39.48), (-75.6, 39.3), (-75.4, 39.0), (-75.1, 38.68), (-76.0, 38.68), (-76.0, 39.62), (-75.47, 39.62)], *LL8), M_LAND2, MAP8, y=-0.012)
text3d('map8t', 'NEW\nJERSEY', 0.042, (0.0, -0.026, 0.02), (R(90), 0, 0), M_INK, MAP8, extrude=0.001)
PIN8 = empty('pin8', MAP8)
tube('pin8n', [(0, 0, 0), (0, -0.05, 0)], 0.003, M_STEEL, PIN8, seg=6)
prim('uv_sphere', 'pin8h', M_STAMP, PIN8, loc=(0, -0.055, 0), segments=12, ring_count=8, radius=0.02)
PIN8_REST = Vector((*ll([(-74.2, 40.26)], *LL8)[0][:1], -0.03, *ll([(-74.2, 40.26)], *LL8)[0][1:]))        # Monmouth County, on the coast
X8D, Y8D = X8 + 0.05, 3.75
TOP8 = table('desk8', X8D, Y8D, 1.0, 0.6, 0.8)
GAVP = empty('gavp', HALL, loc=(X8D + 0.43, Y8D - 0.08, TOP8 + 0.053 * 1.5)); GAVP.rotation_euler = (0, 0, R(-62))
_gh = Vector((X8D + 0.43, Y8D - 0.08, 0)) + Quaternion((0, 0, 1), R(-62)) @ Vector((-0.17 * 1.5, 0, 0))
lathe('blk8', [(0.0, 0.0), (0.09, 0.0), (0.09, 0.035), (0.082, 0.042), (0.0, 0.042)], 32, M_WOODDK, HALL, loc=(_gh.x, _gh.y, TOP8))
GAV8 = empty('gav8', GAVP); GAV8.scale = (1.5, 1.5, 1.5)
tube('gv8h', [(0, 0, 0), (-0.16, 0, 0.0)], 0.007, M_WOOD, GAV8, seg=10)
prim('cylinder', 'gv8k', M_WOOD, GAV8, loc=(-0.17, 0, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.022, depth=0.09)
for sy in (-1, 1): prim('cylinder', f'gv8b{sy}', M_BRASS, GAV8, loc=(-0.17, 0.03 * sy, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.0235, depth=0.008)
CD8A = tent_card('cd8a', (X8D - 0.22, Y8D - 0.14, TOP8), '1970\nCHARGED', 0.038, M_INK, 0.23, 0.22, fwd=0.03)
CD8B = tent_card('cd8b', (X8D + 0.04, Y8D - 0.14, TOP8), '1972\nTHROWN OUT', 0.038, M_STAMP, 0.26, 0.22, fwd=0.03)
CD8A.scale = (1e-4,) * 3; CD8B.scale = (1e-4,) * 3
wall_sign('sg8', X8 + 0.12, 2.95, 'NEW JERSEY', 1.3, 0.38, 0.15)
track_spot('e8', X8, (X8, 4.5, 1.2), 1000, ang=50)
