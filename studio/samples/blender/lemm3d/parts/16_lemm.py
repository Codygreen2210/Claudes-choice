# ================================================================ props for the lemming story: the lemming (real fur), an old film camera on a tripod, a turntable,
# a broom, evidence-room things (file, film can, typewriter, stamp, cork board, pins and string, a lamp, an old TV)
M_STONE2 = noisy(mat('stone2', (0.36, 0.34, 0.31), 0.85), 14.0, 0.35, 0.1)
M_STONE3 = noisy(mat('stone3', (0.27, 0.25, 0.23), 0.85), 14.0, 0.35, 0.1)
M_PINE = noisy(mat('pine', (0.07, 0.15, 0.06), 0.85), 30.0, 0.3)


def hair_mat(name, melanin, red, rough=0.38, rand=0.15, tip_light=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    hb = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    try: hb.parametrization = 'MELANIN'
    except Exception: pass
    for k_, v_ in (('Melanin', melanin), ('Melanin Redness', red), ('Roughness', rough), ('Random Color', rand), ('Random Roughness', 0.2), ('Coat', 0.15)):
        try: hb.inputs[k_].default_value = v_
        except Exception: pass
    if tip_light:                                          # lighter tips: melanin falls off along the strand
        hi = nt.nodes.new('ShaderNodeHairInfo'); nt.links.new(math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', hi.outputs['Intercept'], tip_light)), melanin), hb.inputs['Melanin'])
    nt.links.new(hb.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m


M_FURB = hair_mat('furback', 0.74, 0.38, tip_light=0.3)        # the brown lemming: warm tawny back with a darker stripe of guard hairs
M_FURD = hair_mat('furdark', 0.9, 0.35, rough=0.32)
M_FURL = hair_mat('furbelly', 0.42, 0.35, rough=0.45, tip_light=0.2)  # pale buff belly
M_SKINL = noisy(mat('lemskin', (0.42, 0.27, 0.18), 0.7, sheen=0.4), 30.0, 0.2)   # the body under the fur
M_LEYE = mat('lemeye', (0.004, 0.003, 0.003), 0.04, coat=1.0)
M_NOSE = mat('lemnose', (0.2, 0.1, 0.09), 0.35, coat=0.4); M_EAR = mat('lemear', (0.16, 0.09, 0.06), 0.6, sheen=0.4); M_PAW = noisy(mat('lempaw', (0.05, 0.035, 0.028), 0.6, sheen=0.2), 60.0, 0.15)
M_CLAW = mat('lemclaw', (0.3, 0.26, 0.2), 0.35)
M_WHISK = mat('whisk', (0.35, 0.32, 0.3), 0.3)
LEM_LEN = 0.12                                                     # nose to rump, metres (a brown lemming is about 12-15 cm)


def _lem_body(name):
    """the lemming's skin: a fat egg, rump round, head blunt and a little lower; nose toward +x, belly on z = 0.004, origin between the feet"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        hx = smooth(0.15, 0.95, x)                                     # 0 on the body, 1 at the head end
        rw = 0.031 * (1 - 0.32 * hx) * (0.92 + 0.08 * smooth(-1, -0.4, -x))   # half width
        rh = 0.029 * (1 - 0.28 * hx)                                   # half height
        X = 0.06 * x + 0.004 * hx
        Z = 0.031 + rh * z - 0.006 * hx + 0.003 * smooth(-0.6, 0.0, x) * (1 - hx) * (z > 0)
        Y = rw * y
        if z < 0: Z = 0.031 + rh * 0.85 * z - 0.006 * hx                  # a flatter belly
        v.co = Vector((X, Y, max(0.006, Z)))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _fur(o, vg, m, count, length, align, seed, dens_child=14, rad=0.00035):
    o.data.materials.append(m); mi = len(o.data.materials)
    ps_ = o.modifiers.new(f'fur{vg}', 'PARTICLE_SYSTEM'); P = o.particle_systems[-1]; st = P.settings
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True; st.emit_from = 'FACE'; st.use_emit_random = True
    k4 = 0.25; st.normal_factor = length * k4; st.object_align_factor = tuple(a_ * k4 for a_ in align); st.factor_random = length * 0.25 * k4; st.material = mi   # hair comes out 4x the velocity
    st.child_type = 'INTERPOLATED'; st.child_percent = 1; st.rendered_child_count = dens_child; st.child_length = 1.0; st.child_length_threshold = 0.25
    st.clump_factor = 0.25; st.roughness_1 = 0.002; st.roughness_2 = 0.003; st.roughness_endpoint = 0.0008; st.child_radius = 0.004
    st.radius_scale = rad; st.root_radius = 1.0; st.tip_radius = 0.15; st.display_step = 3; st.render_step = 3
    try: st.hair_step = 5
    except Exception: pass
    P.seed = seed; P.vertex_group_density = vg; return P


def lemming_parts(name, parent, pose='run', fur=True):
    """one lemming under `parent` (nose toward +x, feet on z = 0, about 12 cm long). pose: run0..run3 (a scurry cycle), sit, swim.
    Returns the body object."""
    rt = empty(name, parent)
    body = obj(name + '_b', _lem_body(name + '_bm'), M_SKINL, parent=rt)
    vgb = body.vertex_groups.new(name='back'); vgl = body.vertex_groups.new(name='belly'); vgd = body.vertex_groups.new(name='stripe')
    for v in body.data.vertices:
        zc = (v.co.z - 0.031) / 0.03; up = smooth(-0.55, 0.05, zc)
        vgb.add([v.index], up, 'REPLACE'); vgl.add([v.index], 1 - up, 'REPLACE')
        vgd.add([v.index], smooth(0.55, 0.95, zc) * smooth(-0.05, 0.0, v.co.x - 0.05) * (1 - abs(v.co.y) / 0.02 if abs(v.co.y) < 0.02 else 0), 'REPLACE')
    if fur:
        _fur(body, 'back', M_FURB, 3000, 0.008, (-0.010, 0, 0.002), 1)
        _fur(body, 'belly', M_FURL, 1200, 0.006, (-0.006, 0, -0.002), 2)
        _fur(body, 'stripe', M_FURD, 500, 0.009, (-0.012, 0, 0.002), 3, dens_child=8)
    hx, hz = 0.06, 0.026                                                     # the face
    for sy in (-1, 1):
        prim('uv_sphere', f'{name}_e{sy}', M_LEYE, rt, loc=(0.047, 0.0128 * sy, 0.036), segments=14, ring_count=8, radius=1.0, scale=(0.0042, 0.0036, 0.004))
        prim('uv_sphere', f'{name}_er{sy}', M_EAR, rt, loc=(0.03, 0.0185 * sy, 0.045), segments=12, ring_count=8, radius=1.0, scale=(0.0028, 0.0014, 0.0032))
        for k in range(6):                                                   # whiskers
            a_ = R(-30 + 12 * k)
            tube(f'{name}_w{sy}{k}', [(0.062, 0.006 * sy, 0.027), (0.07, (0.006 + 0.01) * sy, 0.028 + 0.004 * math.sin(a_)), (0.075, (0.006 + 0.022) * sy, 0.026 + 0.01 * math.sin(a_))],
                 0.00011, M_WHISK, rt, seg=4, caps=False)
    prim('uv_sphere', name + '_n', M_NOSE, rt, loc=(hx + 0.0025, 0, 0.0285), segments=12, ring_count=8, radius=1.0, scale=(0.0028, 0.0038, 0.0028))
    prim('uv_sphere', name + '_t', M_SKINL, rt, loc=(-0.061, 0, 0.026), segments=10, ring_count=6, radius=1.0, scale=(0.008, 0.005, 0.005))
    # feet: a scurry cycle (front pair and back pair swing opposite), each a little paw with claws
    ph = {'run0': 0.0, 'run1': 0.25, 'run2': 0.5, 'run3': 0.75}.get(pose)
    for k, (fx, fy) in enumerate(((0.035, 0.016), (0.035, -0.016), (-0.032, 0.02), (-0.032, -0.02))):
        if pose == 'swim': continue
        sw = 0.0; lift = 0.0
        if ph is not None:
            q = 2 * math.pi * (ph + (0.5 if k in (1, 2) else 0.0)); sw = 0.014 * math.sin(q); lift = 0.006 * max(0.0, math.cos(q))
        if pose == 'sit': fx = fx * (0.7 if k < 2 else 1.0)
        prim('uv_sphere', f'{name}_p{k}', M_PAW, rt, loc=(fx + sw, fy, 0.0035 + lift), segments=12, ring_count=8, radius=1.0, scale=(0.0085, 0.0055, 0.0035))
        for c in range(3): prim('cone', f'{name}_c{k}{c}', M_CLAW, rt, loc=(fx + sw + 0.009, fy + 0.003 * (c - 1), 0.002 + lift), rot=(0, R(95), 0), vertices=6, radius1=0.0009, radius2=0.0, depth=0.004)
    return rt


LEMPOSE = {}
def lemming_collections():
    """one collection per pose, kept out of the scene, for instancing: run0..run3, sit, swim"""
    for p in ('run0', 'run1', 'run2', 'run3', 'sit', 'swim'):
        col = bpy.data.collections.new('lem_' + p); hold = empty('lemhold_' + p); hold.location = (0, 0, 0)
        rt = lemming_parts('lem_' + p, hold, p)
        for o in [hold] + list(hold.children_recursive):
            for c_ in o.users_collection: c_.objects.unlink(o)
            col.objects.link(o)
        LEMPOSE[p] = col
    return LEMPOSE


def lem_inst(name, parent=None, pose='run0', s=1.0):
    """a lemming placed by an empty that instances a pose collection; change .instance_collection to animate the feet"""
    e_ = bpy.data.objects.new(name, None); S.collection.objects.link(e_); e_.instance_type = 'COLLECTION'; e_.instance_collection = LEMPOSE[pose]
    e_.scale = (s, s, s)
    if parent: e_.parent = parent
    return e_


def stone(name, parent, r_, seed, m=None):
    rr = random.Random(seed)
    o = prim('ico_sphere', name, m or (M_STONE2 if seed % 2 else M_STONE3), parent, loc=(0, 0, -50), subdivisions=2, radius=1.0,
             scale=(r_ * rr.uniform(1.1, 1.4), r_ * rr.uniform(0.9, 1.15), r_ * rr.uniform(0.55, 0.75)))
    me = o.data
    for v in me.vertices: v.co *= 1.0 + 0.12 * mnoise.noise(v.co * 3.0 + Vector((seed, seed * 0.3, 0)))
    for p in me.polygons: p.use_smooth = False
    return o


M_CAMB = noisy(mat('cambody', (0.06, 0.06, 0.065), 0.38, 0.75, coat=0.3), 30.0, 0.2, 0.1); M_CHROME = mat('chrome', (0.8, 0.8, 0.82), 0.12, 1.0)
M_LENS = mat('lensg', (0.02, 0.03, 0.04), 0.02, coat=1.0); M_TRIPW = noisy(mat('tripw', (0.28, 0.16, 0.07), 0.45, coat=0.3), 25.0, 0.3)
def film_camera(name, parent, loc, rz=0.0, s=1.0, tilt=-4.0, leg=1.18):
    """a 1950s studio film camera (two film magazines on top like ears, a long lens with a sunshade) on a wooden tripod, lens toward +x; about 1.7 m tall.
    returns dict root, head (pan it), reels (spin them)"""
    rt = empty(name, parent, loc=loc); rt.rotation_euler = (0, 0, rz); rt.scale = (s, s, s)
    for k in range(3):
        a_ = 2 * math.pi * k / 3 + R(30); fx, fy = 0.45 * math.cos(a_), 0.45 * math.sin(a_)
        tube(f'{name}_lg{k}', [(fx * leg / 1.18, fy * leg / 1.18, 0.0), (0.05 * math.cos(a_), 0.05 * math.sin(a_), leg)], 0.018, M_TRIPW, rt, seg=8)
        prim('cone', f'{name}_ft{k}', M_CHROME, rt, loc=(fx * leg / 1.18, fy * leg / 1.18, 0.02), rot=(0, 0, 0), vertices=8, radius1=0.012, radius2=0.018, depth=0.04)
    prim('cylinder', name + '_pl', M_CAMB, rt, loc=(0, 0, leg + 0.02), vertices=24, radius=0.1, depth=0.05)
    hd = empty(name + '_hd', rt, loc=(0, 0, leg + 0.06)); hd.rotation_euler = (0, R(tilt), 0)
    box(name + '_bd', (0.42, 0.2, 0.26), (0.0, 0, 0.15), M_CAMB, bv=0.025, parent=hd)
    box(name + '_vf', (0.22, 0.06, 0.07), (-0.08, -0.13, 0.2), M_CAMB, bv=0.012, parent=hd)
    prim('cylinder', name + '_ep', M_BLACK, hd, loc=(-0.21, -0.13, 0.2), rot=(0, R(90), 0), vertices=16, radius=0.025, depth=0.04)
    prim('cylinder', name + '_ln', M_CAMB, hd, loc=(0.29, 0, 0.13), rot=(0, R(90), 0), vertices=32, radius=0.045, depth=0.18)
    prim('cylinder', name + '_lr', M_CHROME, hd, loc=(0.37, 0, 0.13), rot=(0, R(90), 0), vertices=32, radius=0.05, depth=0.02)
    prim('cylinder', name + '_lg', M_LENS, hd, loc=(0.381, 0, 0.13), rot=(0, R(90), 0), vertices=32, radius=0.04, depth=0.004)
    box(name + '_mb', (0.02, 0.24, 0.2), (0.45, 0, 0.13), M_CAMB, parent=hd)
    for sy in (-1, 1): box(f'{name}_mbs{sy}', (0.12, 0.006, 0.2), (0.4, 0.12 * sy, 0.13), M_CAMB, parent=hd)
    reels = []
    for k, (x_, r_) in enumerate(((-0.1, 0.13), (0.1, 0.13))):
        pv = empty(f'{name}_rp{k}', hd, loc=(x_, 0, 0.42 + 0.02 * k)); pv.rotation_euler = (R(90), 0, 0)
        prim('cylinder', f'{name}_rl{k}', M_CAMB, pv, loc=(0, 0, 0), vertices=40, radius=r_, depth=0.07)
        for j in range(3): box(f'{name}_rh{k}{j}', (0.11, 0.035, 0.074), (0.05 * math.cos(j * 2.09), 0.05 * math.sin(j * 2.09), 0), M_BLACK, rot=(0, 0, j * 2.09), parent=pv)
        prim('cylinder', f'{name}_rc{k}', M_CHROME, pv, loc=(0, 0, 0.0), vertices=16, radius=0.02, depth=0.076); reels.append(pv)
    box(name + '_nk', (0.25, 0.08, 0.06), (0, 0, 0.3), M_CAMB, parent=hd)
    tube(name + '_hn', [(-0.21, 0.0, 0.05), (-0.45, 0.0, -0.05)], 0.012, M_TRIPW, hd, seg=8)
    prim('cylinder', name + '_cr', M_CHROME, hd, loc=(0.0, 0.11, 0.12), rot=(R(90), 0, 0), vertices=12, radius=0.02, depth=0.02)
    tube(name + '_ck', [(0.0, 0.12, 0.12), (0.0, 0.14, 0.12), (0.0, 0.14, 0.05)], 0.006, M_CHROME, hd, seg=6)
    return dict(root=rt, head=hd, reels=reels)
