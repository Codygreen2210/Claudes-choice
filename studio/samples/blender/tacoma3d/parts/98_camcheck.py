# ================================================================ CAMCHECK=1: fly the camera through every frame; report frames where it comes within 0.3 m of a thing's box
# (deck pieces are checked against the deck surface at the camera's x instead, since their boxes are huge)
if os.environ.get('CAMCHECK'):
    N_ = int(round(TOTAL_FILM * FPS)); hits = {}; prev = None; turns = []
    _r = [int(x) for x in os.environ.get('CAMRANGE', f'0,{N_}').split(',')]           # CAMRANGE=f0,f1 checks just a stretch
    for f in range(*_r):
        frame(f); bpy.context.view_layer.update(); cp = CAM.matrix_world.translation.copy(); fw = CAM.matrix_world.to_3x3() @ Vector((0, 0, -1))
        if prev is not None:
            a_ = math.degrees(prev.angle(fw)) if prev.length > 0 and fw.length > 0 else 0
            if a_ > 2.2: turns.append((f, round(a_, 1)))
        prev = fw
        for o in S.objects:
            if o.type != 'MESH' or o.hide_render or o.name.startswith(('deck_', 'cable', 'sus', 'land', 'sea', 'farsea', 'wind', 'spray', 'foampatch', 'seabed')): continue
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))); hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
            if all(lo[i] - 0.3 < cp[i] < hi[i] + 0.3 for i in range(3)): hits.setdefault(o.name, []).append(f)
        # the deck: any deck vertex within 0.5 m of the camera
        for d in DECK:
            o = d['obj']
            if o.hide_render: continue
            v = np.array([vv.co[:] for vv in o.data.vertices]); m_ = np.abs(v[:, 0] - cp.x) < 3.0
            if m_.any() and np.min(np.linalg.norm(v[m_] - np.array(cp), axis=1)) < 0.5: hits.setdefault(o.name, []).append(f)
        for s in (-1, 1):
            v = np.array([vv.co[:] for vv in SUS[s].data.vertices]).reshape(-1, 8, 3); c_ = v.mean(1)
            near = np.abs(c_[:, 0] - cp.x) < 1.0
            if near.any():
                for vv in v[near]:
                    lo = vv.min(0); hi = vv.max(0)
                    if all(lo[i] - 0.3 < cp[i] < hi[i] + 0.3 for i in range(3)): hits.setdefault(f'sus{s}', []).append(f)
        gh = ground_h(cp.x, cp.y)
        if cp.z < gh + 1.0: hits.setdefault('ground', []).append(f)
    for k_, v_ in hits.items(): print('CAMHIT', k_, v_[0], v_[-1], len(v_))
    print('TURNS', turns)
    print('CAMCHECK done', len(hits)); sys.exit(0)
