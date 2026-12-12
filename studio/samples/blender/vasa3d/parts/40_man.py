# ================================================================ people: the house MakeHuman man, posed on his rig and BAKED into meshes (each copy swaps in the
# mesh for its pose). Sailors in linen shirts and breeches (a run cycle for the test), the town crowd on the quay, the admiral, and 1950s hard-hat
# divers. Shirt and breeches take each copy's object colour, so one baked mesh dresses a whole crowd. He faces -Y in his own space.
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
def by_objcolor(m, keep=0.3, rough=0.9, sheen=0.4, mult=1.0):
    """the cloth colour comes from each copy's object colour (Object Info), keeping some of the cloth's own shading"""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
    src = lk.from_socket if lk else None
    oi = nt.nodes.new('ShaderNodeObjectInfo'); mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    if src:
        bw = nt.nodes.new('ShaderNodeRGBToBW'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - keep; mr.inputs['To Max'].default_value = (1.0 + keep * 0.3) * mult
        nt.links.new(src, bw.inputs['Color']); nt.links.new(bw.outputs['Val'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mul.inputs['A'])
    else: mul.inputs['A'].default_value = (mult, mult, mult, 1)
    nt.links.new(oi.outputs['Color'], mul.inputs['B']); nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen
    return m
for m_ in SUIT.data.materials: by_objcolor(m_, 0.3)                  # breeches: the copy's colour
RB = RIG.data.bones
def _desc(bn):
    out = {bn}
    for c_ in RB[bn].children: out |= _desc(c_.name)
    return out
_vgn = {g.index: g.name for g in BODY.vertex_groups}
_HANDB = set(); _FOOTB = set()
for s_ in ('L', 'R'): _HANDB |= _desc('wrist.' + s_)
for b_ in RB:
    if b_.name.startswith('foot.') or b_.name.startswith('toe'): _FOOTB |= _desc(b_.name)
_HEADB = _desc('neck01')
def _wsum(v, names): return sum(g.weight for g in v.groups if _vgn.get(g.group, '') in names)
_hw = np.array([_wsum(v, _HEADB) for v in BODY.data.vertices]); _hd = np.array([_wsum(v, _HANDB) for v in BODY.data.vertices])
_ft = np.array([_wsum(v, _FOOTB) for v in BODY.data.vertices]); _wz = np.array([v.co.z for v in BODY.data.vertices])
_gbody = BODY.vertex_groups['body'].index; _inb = np.array([any(g.group == _gbody and g.weight > 0.5 for g in v.groups) for v in BODY.data.vertices])
_jf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and np.mean(_hd[list(p_.vertices)]) < 0.2 and np.mean(_hw[list(p_.vertices)]) < 0.3 and np.mean(_wz[list(p_.vertices)]) > 0.80]
_bf = [p_.index for p_ in BODY.data.polygons if _inb[list(p_.vertices)].all() and (np.mean(_ft[list(p_.vertices)]) > 0.45 or np.mean(_wz[list(p_.vertices)]) < 0.13)]
def _copy_faces(src, faces, name, push):
    bm = bmesh.new(); bm.from_mesh(src.data); keep_ = set(faces); bm.normal_update()
    for v in bm.verts: v.co += v.normal * push
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep_], context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); MANCOL.objects.link(o)
    for g in src.vertex_groups: o.vertex_groups.new(name=g.name)
    o.parent = src.parent; o.matrix_world = src.matrix_world.copy()
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = RIG; md.use_deform_preserve_volume = True
    for p_ in me.polygons: p_.use_smooth = True
    return o
SHIRT = _copy_faces(BODY, _jf, 'shirt', 0.012)
_sl = SHIRT.modifiers.new('thick', 'SOLIDIFY'); _sl.thickness = 0.004; _sl.offset = -1.0; subsurf(SHIRT, 1)
M_SHIRT = noisy(mat('shirt', (0.8, 0.78, 0.7), 0.9, sheen=0.35), 300.0, 0.2, 0.05); by_objcolor(M_SHIRT, 0.25)
SHIRT.data.materials.append(M_SHIRT); SHIRT.hide_render = True
for p_ in SHIRT.data.polygons: p_.material_index = 0               # its faces kept the body's slot numbers (dark spots where they had none)
BODY.data.materials.append(M_SHIRT); _shirt_i = len(BODY.data.materials) - 1     # skin under the shirt wears the shirt too, so nothing pokes through
for i in _jf: BODY.data.polygons[i].material_index = _shirt_i
BODY.data.materials.append(mat('shoes', (0.03, 0.022, 0.015), 0.45, coat=0.3)); _shoe_i = len(BODY.data.materials) - 1
for i in _bf: BODY.data.polygons[i].material_index = _shoe_i
_sbm = bmesh.new(); _sbm.from_mesh(SUIT.data)                      # the t-shirt under the shirt would poke through: keep only the trousers
bmesh.ops.delete(_sbm, geom=[f for f in _sbm.faces if f.calc_center_median().z > 0.95], context='FACES'); _sbm.to_mesh(SUIT.data); _sbm.free()
POSE_BONES = ['upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R',
              'spine01', 'spine03', 'neck01', 'head', 'foot.L', 'foot.R', 'clavicle.L', 'clavicle.R']
def set_pose(d):
    for n in POSE_BONES:
        if n not in PB: continue
        b = PB[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = d.get(n, (0, 0, 0))
# front is -Y; legs swing forward with -X, knees bend with +X on the lower leg; arms forward with +X, L arm down to the side with -Z (R with +Z)
AL = (-0.553, 0.325, -0.553); AR = (-0.553, -0.325, 0.553)          # arms hanging at the sides (searched: wrist under the shoulder)
def _add(a_, b_): return tuple(x + y for x, y in zip(a_, b_))
def p_stand(k=0.0):
    return {'upperarm01.L': AL, 'upperarm01.R': AR, 'lowerarm01.L': (0.2, 0, 0), 'lowerarm01.R': (0.2, 0, 0), 'head': (0.05 * k, 0, 0.15 * (k - 0.5))}
def p_wave(k=0.0):
    d = p_stand(); d['upperarm01.R'] = (0.2, -0.2, -0.55 - 0.2 * math.sin(k * 2 * math.pi)); d['lowerarm01.R'] = (1.0, 0, 0); return d
def p_run(ph):
    s_ = math.sin(2 * math.pi * ph); c_ = math.cos(2 * math.pi * ph)
    return {'spine01': (0.22, 0, 0.05 * s_), 'upperleg01.L': (-0.75 * s_ - 0.1, 0, 0), 'upperleg01.R': (0.75 * s_ - 0.1, 0, 0),
            'lowerleg01.L': (0.35 + 0.85 * max(0, c_), 0, 0), 'lowerleg01.R': (0.35 + 0.85 * max(0, -c_), 0, 0),
            'upperarm01.L': _add(AL, (0.65 * s_, 0, 0.12)), 'upperarm01.R': _add(AR, (-0.65 * s_, 0, -0.12)),
            'lowerarm01.L': (1.3, 0, 0), 'lowerarm01.R': (1.3, 0, 0), 'head': (-0.15, 0, 0), 'foot.L': (0.2 * c_, 0, 0), 'foot.R': (-0.2 * c_, 0, 0)}
def p_dive(k=0.0):
    return {'spine01': (0.35, 0, 0), 'upperarm01.L': _add(AL, (1.45, 0, 0.25)), 'upperarm01.R': _add(AR, (1.45, 0, -0.25)), 'lowerarm01.L': (0.25, 0, 0), 'lowerarm01.R': (0.25, 0, 0),
            'upperleg01.L': (-0.25 - 0.1 * k, 0, 0.08), 'upperleg01.R': (0.1 + 0.1 * k, 0, -0.08), 'lowerleg01.L': (0.35, 0, 0), 'lowerleg01.R': (0.2, 0, 0), 'head': (0.2, 0, 0)}
MAN_PARTS = [BODY, SUIT, SHIRT, HAIR, EYES, LASH, BROW]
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
RUN_N = 8
for k in range(RUN_N): _bk(('run', k), p_run(k / RUN_N))
for k in range(3): _bk(('stand', k), p_stand(k / 2))
for k in range(4): _bk(('wave', k), p_wave(k / 4))
# the divers: a dark canvas suit (body and shirt painted rubber-dark), no hair under the helmet
M_CANVAS = noisy(mat('canvas', (0.11, 0.1, 0.085), 0.85, sheen=0.2), 120.0, 0.25, 0.05)
_save_mats = list(BODY.data.materials)
BODY.data.materials.append(M_CANVAS); _ci = len(BODY.data.materials) - 1
_old_idx = [p_.material_index for p_ in BODY.data.polygons]
for p_ in BODY.data.polygons:
    if _inb[list(p_.vertices)].all() and np.mean(_hw[list(p_.vertices)]) < 0.5: p_.material_index = _ci
MAN_PARTS.remove(HAIR)
for k in range(3): _bk(('dive', k), p_dive(k / 2))
for p_, i_ in zip(BODY.data.polygons, _old_idx): p_.material_index = i_
MAN_PARTS.insert(3, HAIR)
set_pose({}); bpy.context.view_layer.update()
MAN_LOW = {k_: min(v.co.z for v in me_.vertices) for k_, me_ in MAN_BAKED.items()}
HEAD_AT = {}
for k_, me_ in MAN_BAKED.items():
    zs = np.array([v.co.z for v in me_.vertices]); HEAD_AT[k_] = float(zs.max())
def person(name, key, color=(0.8, 0.78, 0.7)):
    o = bpy.data.objects.new(name, MAN_BAKED[key]); S.collection.objects.link(o); o.color = (*color, 1); return o
# a hard-hat diving helmet (brass ball, a round glass port, a collar) and a broad-brimmed hat for the admiral
M_BRASS = mat('brass', (0.78, 0.55, 0.25), 0.3, 1.0)
M_GLASS = mat('helmglass', (0.6, 0.75, 0.8), 0.05, trans=1.0, ior=1.5)
def helmet(name):
    root = empty(name)
    prim('uv_sphere', name + '_ball', M_BRASS, root, loc=(0, 0, 0), segments=24, ring_count=14, radius=0.24)
    prim('cylinder', name + '_port', M_GLASS, root, loc=(0, -0.22, 0.0), rot=(R(90), 0, 0), vertices=20, radius=0.1, depth=0.06)
    prim('cylinder', name + '_collar', M_BRASS, root, loc=(0, 0, -0.24), vertices=24, radius=0.3, depth=0.12)
    return root
M_HAT = noisy(mat('hat', (0.03, 0.028, 0.026), 0.7, sheen=0.3), 80.0, 0.2, 0.05)
HAT_ME = None
def hat(name):
    o = lathe(name, [(0.0, 0.0), (0.4, 0.0), (0.4, 0.015), (0.16, 0.02), (0.15, 0.16), (0.12, 0.2), (0.0, 0.2)], 28, M_HAT)
    return o
