# ================================================================ the engineer (a 1978 suit, on the phone at his drafting table) and a night welder (work jacket, gloves,
# a welding hood): the house MakeHuman man, posed on his rig and BAKED into meshes; each frame swaps in the right one. He faces -Y in his own space.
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
for m_ in SUIT.data.materials: retint(m_, (0.16, 0.14, 0.12), 0.3)        # brown suit trousers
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
M_JACK = noisy(mat('coat', (0.045, 0.05, 0.065), 0.85, sheen=0.25), 300.0, 0.25, 0.05); JACKET.data.materials.append(M_JACK)
# shoes: his own feet painted as black leather (a pushed-out copy let skin show through on the insides)
BODY.data.materials.append(mat('shoes', (0.022, 0.017, 0.013), 0.32, coat=0.5)); _shoe_i = len(BODY.data.materials) - 1
for i in _bf: BODY.data.polygons[i].material_index = _shoe_i
JACKET.hide_render = True
# the t-shirt under the coat would poke through: drop the shirt's faces (keep the trousers)
_sbm = bmesh.new(); _sbm.from_mesh(SUIT.data)
bmesh.ops.delete(_sbm, geom=[f for f in _sbm.faces if f.calc_center_median().z > 0.95], context='FACES'); _sbm.to_mesh(SUIT.data); _sbm.free()
POSE_BONES = ['upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R', 'spine01', 'spine03', 'neck01', 'head', 'foot.L', 'foot.R']
def set_pose(d):
    for n in POSE_BONES:
        b = PB[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = d.get(n, (0, 0, 0))
# front is -Y; legs swing forward with -X, arms forward with +X, L arm in with -Z (R with +Z)
# (arm angles found by a search that puts the wrist at the target: phone at the left ear, right hand on the drafting board, both hands on the torch)
# left arm: solved so the flat palm presses the handset's bar to his ear (palm 2.8 cm out from the bar, fingers up the bar), per head tilt k
PHONE_ARM = {0.0: [1.4539, -0.6582, -0.4431, 1.6244, 0.2301, -0.4734, 0.488, 0.4826], 0.5: [1.4201, -0.6081, -0.4594, 1.6471, 0.2263, -0.4826, 0.4865, 0.4674], 1.0: [1.5337, -0.6658, -0.6284, 1.7103, 0.3254, -0.493, 0.479, 0.4598]}
def _arm(k):
    a, b = (0.0, 0.5) if k <= 0.5 else (0.5, 1.0); u = (k - a) / (b - a)
    return [x + (y - x) * u for x, y in zip(PHONE_ARM[a], PHONE_ARM[b])]
def p_phone(k=0.0):
    q = _arm(k)
    return {'spine01': (0.22, 0, 0), 'upperarm01.L': tuple(q[0:3]), 'lowerarm01.L': (q[3], q[4], 0.0), 'wrist.L': tuple(q[5:8]),
            'upperarm01.R': (0.75, -0.6, -0.2), 'lowerarm01.R': (0.05 + 0.08 * k, 0, 0), 'wrist.R': (-0.4, 0, 0), 'head': (0.08 + 0.06 * k, 0, -0.06 * k)}
def p_weld(k=0.0):
    return {'spine01': (0.05 + 0.03 * k, 0, 0), 'upperarm01.R': (1.5, 0.0, -0.4), 'lowerarm01.R': (0.05 * k, 0, 0), 'upperarm01.L': (1.2, 0.0, 0.4), 'lowerarm01.L': (0.4, 0, 0),
            'upperleg01.L': (-0.05, 0, 0.06), 'upperleg01.R': (0.08, 0, -0.06), 'neck01': (0.15, 0, 0), 'head': (0.1, 0, 0)}
MAN_PARTS = [BODY, SUIT, JACKET, HAIR, EYES, LASH, BROW]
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
MAN_BAKED = {}; BONE_AT = {}
def _bk(key, d):
    set_pose(d); bpy.context.view_layer.update(); MAN_BAKED[key] = bake('man_' + '_'.join(map(str, key)))
    BONE_AT[key] = {n: RIG.matrix_world @ PB[n].matrix for n in ('wrist.L', 'wrist.R', 'head')}
for k in range(3): _bk(('phone', k), p_phone(k / 2))
# the welder: a work jacket, leather gloves (the hand faces repainted), no hair under the hood
M_GLOVE = mat('glove', (0.2, 0.13, 0.07), 0.8, sheen=0.3)
BODY.data.materials.append(M_GLOVE); _gi = len(BODY.data.materials) - 1
_hand_f = [p_.index for p_ in BODY.data.polygons if np.mean(_hd[list(p_.vertices)]) > 0.5]
_old_mi = {i: BODY.data.polygons[i].material_index for i in _hand_f}
for i in _hand_f: BODY.data.polygons[i].material_index = _gi
M_WORK = noisy(mat('workjacket', (0.09, 0.12, 0.17), 0.9, sheen=0.3), 200.0, 0.2, 0.05)
JACKET.data.materials[0] = M_WORK
MAN_PARTS.remove(HAIR)
for k in range(3): _bk(('weld', k), p_weld(k / 2))
set_pose({}); bpy.context.view_layer.update()
MAN_LOW = {k_: min(v.co.z for v in me_.vertices) for k_, me_ in MAN_BAKED.items()}
ENG = bpy.data.objects.new('engineer', MAN_BAKED[('phone', 0)]); S.collection.objects.link(ENG); ENG.hide_render = True
WELDER = bpy.data.objects.new('welder', MAN_BAKED[('weld', 0)]); S.collection.objects.link(WELDER); WELDER.hide_render = True
