# ================================================================ Leonard Coatsworth: the house MakeHuman man in a dark 1940 suit and a felt hat. Poses are set on his rig and
# BAKED into meshes (stand, reach, fall, crawl cycle); each frame swaps in the right one. He faces -Y in his own space.
with bpy.data.libraries.load(asset('man.blend'), link=False) as (_src, _dst):
    _dst.objects = [n for n in _src.objects if n.startswith('Human')]
MANCOL = bpy.data.collections.new('man_src'); S.collection.children.link(MANCOL)
for o in _dst.objects: MANCOL.objects.link(o)
RIG = bpy.data.objects['Human.rig']; BODY = bpy.data.objects['Human']; SUIT = bpy.data.objects['Human.male_casualsuit06']
HAIR = bpy.data.objects['Human.short02']; EYES = bpy.data.objects['Human.high-poly']; LASH = bpy.data.objects['Human.eyelashes01']; BROW = bpy.data.objects['Human.eyebrow001']
PB = RIG.pose.bones
for o in (BODY, SUIT):
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.use_deform_preserve_volume = True
for o in MANCOL.objects: o.hide_render = True
def retint(m, col, keep=0.35, rough=0.9, sheen=0.4):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
    src = lk.from_socket if lk else None
    bw = nt.nodes.new('ShaderNodeRGBToBW'); mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - keep; mr.inputs['To Max'].default_value = 1.0 + keep * 0.3
    if src: nt.links.new(src, bw.inputs['Color']); nt.links.new(bw.outputs['Val'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mul.inputs['A'])
    else: mul.inputs['A'].default_value = (1, 1, 1, 1)
    mul.inputs['B'].default_value = (*col, 1); nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Tint'].default_value = (*col, 1)
    return m
for m_ in SUIT.data.materials: retint(m_, (0.11, 0.105, 0.1), 0.3)        # a dark wool suit
# a suit coat (his own upper body and arms pushed out, not the hands or head) and leather shoes (his feet pushed out): from the Flannan man
RB = RIG.data.bones
def _desc(bn):
    out = {bn}
    for c_ in RB[bn].children: out |= _desc(c_.name)
    return out
_vgn = {g.index: g.name for g in BODY.vertex_groups}
_HEADB = _desc('neck01'); _HANDB = set(); _FOOTB = set()
for s_ in ('L', 'R'): _HANDB |= _desc('wrist.' + s_)
for b_ in RB:
    if b_.name.startswith('foot.') or (b_.name.startswith('toe')): _FOOTB |= _desc(b_.name)
def _wsum(v, names): return sum(g.weight for g in v.groups if _vgn.get(g.group, '') in names)
_hw = np.array([_wsum(v, _HEADB) for v in BODY.data.vertices]); _hd = np.array([_wsum(v, _HANDB) for v in BODY.data.vertices])
_ft = np.array([_wsum(v, _FOOTB) for v in BODY.data.vertices]); _wz = np.array([v.co.z for v in BODY.data.vertices])
_gbody = BODY.vertex_groups['body'].index; _inb = np.array([any(g.group == _gbody and g.weight > 0.5 for g in v.groups) for v in BODY.data.vertices])   # real skin, not MakeHuman's hidden helpers
_jf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and np.mean(_hd[list(p_.vertices)]) < 0.2 and np.mean(_hw[list(p_.vertices)]) < 0.3 and np.mean(_wz[list(p_.vertices)]) > 0.80]
_bf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and (np.mean(_ft[list(p_.vertices)]) > 0.45 or np.mean(_wz[list(p_.vertices)]) < 0.13)]
def _copy_faces(src, faces, name, push):
    bm = bmesh.new(); bm.from_mesh(src.data); keep_ = set(faces); bm.normal_update()
    for v in bm.verts: v.co += v.normal * push                           # out along the whole body's own (outward) normals
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep_], context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); MANCOL.objects.link(o)
    for g in src.vertex_groups: o.vertex_groups.new(name=g.name)
    o.parent = src.parent; o.matrix_world = src.matrix_world.copy()
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = RIG; md.use_deform_preserve_volume = True
    for p_ in me.polygons: p_.use_smooth = True
    return o
JACKET = _copy_faces(BODY, _jf, 'jacket', 0.03)
_sl = JACKET.modifiers.new('thick', 'SOLIDIFY'); _sl.thickness = 0.004; _sl.offset = -1.0; subsurf(JACKET, 1)
JACKET.data.materials.append(noisy(mat('coat', (0.075, 0.07, 0.065), 0.9, sheen=0.4), 300.0, 0.25, 0.05))
# shoes: his own feet painted as black leather (a pushed-out copy let skin show through on the insides)
BODY.data.materials.append(mat('shoes', (0.022, 0.017, 0.013), 0.32, coat=0.5)); _shoe_i = len(BODY.data.materials) - 1
for i in _bf: BODY.data.polygons[i].material_index = _shoe_i
JACKET.hide_render = True
# the t-shirt under the coat would poke through: drop the shirt's faces (keep the trousers)
_sbm = bmesh.new(); _sbm.from_mesh(SUIT.data)
bmesh.ops.delete(_sbm, geom=[f for f in _sbm.faces if f.calc_center_median().z > 0.95], context='FACES'); _sbm.to_mesh(SUIT.data); _sbm.free()
# a felt hat (fedora) on the head bone
M_HAT = mat('hat', (0.06, 0.05, 0.045), 0.8, sheen=0.5)
HAT = lathe('hat', [(0.0, 0.135), (0.07, 0.13), (0.095, 0.1), (0.1, 0.03), (0.105, 0.012), (0.17, 0.008), (0.175, 0.0), (0.09, -0.005), (0.0, -0.005)], 28, M_HAT)
MANCOL.objects.link(HAT); S.collection.objects.unlink(HAT)
HAT.parent = RIG; HAT.parent_type = 'BONE'; HAT.parent_bone = 'head'
_hb = RIG.data.bones['head']; HAT.matrix_world = RIG.matrix_world @ Matrix.Translation((0.0, -0.03, 1.6)); HAT.scale = (1.0, 1.12, 1.0)
HAT.hide_render = True
POSE_BONES = ['upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'spine01', 'spine03', 'neck01', 'head', 'foot.L', 'foot.R']
def set_pose(d):
    for n in POSE_BONES:
        b = PB[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = d.get(n, (0, 0, 0))
# front is -Y; legs swing forward with -X, arms forward with +X, L arm in with -Z (R with +Z)
def p_stand(ph=0.0):
    return {'upperarm01.L': (0.05, 0, -0.38), 'upperarm01.R': (0.05, 0, 0.38), 'lowerarm01.L': (0.2, 0, 0), 'lowerarm01.R': (0.2, 0, 0)}
def p_crouch(k):
    return {'upperleg01.L': (-1.3 * k, 0, 0.05), 'upperleg01.R': (-1.2 * k, 0, -0.05), 'lowerleg01.L': (1.9 * k, 0, 0), 'lowerleg01.R': (1.8 * k, 0, 0),
            'spine01': (0.45 * k, 0, 0), 'upperarm01.L': (0.6 * k, 0, -0.38), 'upperarm01.R': (0.5 * k, 0, 0.38), 'lowerarm01.L': (0.6 * k, 0, 0), 'lowerarm01.R': (0.6 * k, 0, 0)}
def p_stagger(ph):
    s_ = math.sin(ph)
    return {'upperleg01.L': (-0.45 * s_ - 0.1, 0, 0.12), 'upperleg01.R': (0.45 * s_ - 0.1, 0, -0.12), 'lowerleg01.L': (0.6 * max(0, math.sin(ph - 1.2)) + 0.2, 0, 0),
            'lowerleg01.R': (0.6 * max(0, math.sin(ph + math.pi - 1.2)) + 0.2, 0, 0), 'upperarm01.L': (0.4, 0, 0.55 + 0.2 * s_), 'upperarm01.R': (0.4, 0, -0.55 + 0.2 * s_),
            'lowerarm01.L': (0.4, 0, 0), 'lowerarm01.R': (0.4, 0, 0), 'spine01': (0.25, 0, 0.1 * s_)}
def p_fall(k):
    return {'upperleg01.L': (-0.5 * k, 0, 0.1), 'upperleg01.R': (-0.2 * k, 0, -0.1), 'lowerleg01.L': (0.9 * k, 0, 0), 'lowerleg01.R': (0.6 * k, 0, 0),
            'upperarm01.L': (1.2 + 0.3 * k, 0, -0.2), 'upperarm01.R': (1.2 + 0.3 * k, 0, 0.2), 'lowerarm01.L': (0.25, 0, 0), 'lowerarm01.R': (0.25, 0, 0),
            'spine01': (0.3 * k, 0, 0), 'neck01': (-0.3 * k, 0, 0)}
def p_crawl(ph):
    """hands and knees, body level: the whole figure is pitched forward 90 degrees on top of this (see man_frame)"""
    s_ = math.sin(ph); c_ = math.cos(ph)
    return {'upperleg01.L': (-1.55 - 0.28 * s_, 0, 0.06), 'upperleg01.R': (-1.55 + 0.28 * s_, 0, -0.06),
            'lowerleg01.L': (1.6 + 0.12 * c_, 0, 0), 'lowerleg01.R': (1.6 - 0.12 * c_, 0, 0),
            'upperarm01.L': (1.45 + 0.28 * s_, 0, -0.25), 'upperarm01.R': (1.45 - 0.28 * s_, 0, 0.25), 'lowerarm01.L': (0.1, 0, 0), 'lowerarm01.R': (0.1, 0, 0),
            'neck01': (-0.55, 0, 0), 'head': (-0.35, 0, 0), 'foot.L': (0.6, 0, 0), 'foot.R': (0.6, 0, 0)}
MAN_PARTS = [BODY, SUIT, JACKET, HAIR, EYES, LASH, BROW, HAT]
def bake(name):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in MAN_PARTS:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); nf0 = len(bm.faces); nv0 = len(bm.verts)
        bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts[nv0:])
        for f in bm.faces[nf0:]: f.material_index += len(mats); f.smooth = True
        mats += list(o.data.materials); ev.to_mesh_clear()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m_ in mats: me.materials.append(m_)
    return me
MAN_BAKED = {}
def _bk(key, d):
    set_pose(d); bpy.context.view_layer.update(); MAN_BAKED[key] = bake('man_' + '_'.join(map(str, key)))
_bk(('stand', 0), p_stand())
for k in range(5): _bk(('crouch', k), p_crouch(k / 4))
for k in range(6): _bk(('stagger', k), p_stagger(2 * math.pi * k / 6))
for k in range(5): _bk(('fall', k), p_fall(k / 4))
NCRAWL = 8
for k in range(NCRAWL): _bk(('crawl', k), p_crawl(2 * math.pi * k / NCRAWL))
set_pose({}); bpy.context.view_layer.update()
# the crawl meshes are pitched forward by 90 degrees and lifted so knees and hands touch the ground (z = 0 in his own space)
def _low(me, Mx):
    vs = np.array([Mx @ v.co for v in me.vertices]); return vs
CRAWL_M = Matrix.Rotation(R(90), 4, 'X')
_lo = min(float((_low(MAN_BAKED[('crawl', k)], CRAWL_M))[:, 2].min()) for k in range(NCRAWL))
CRAWL_M = Matrix.Translation((0, 0, -_lo)) @ CRAWL_M
MAN_LOW = {k_: min(v.co.z for v in me_.vertices) for k_, me_ in MAN_BAKED.items()}     # feet height per pose (to stand him on the road)
MAN = bpy.data.objects.new('coatsworth', MAN_BAKED[('stand', 0)]); S.collection.objects.link(MAN); MAN.rotation_mode = 'XYZ'
MAN.hide_render = True
def man_set(key, Mw):
    MAN.data = MAN_BAKED[key]; MAN.matrix_world = Mw
