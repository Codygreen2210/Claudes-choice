# The camera check for citicorp3d (run before any farm render):  PYTHONPATH=/root/bpy52 python3 camcheck.py [f0 f1] [--step N]
# For every frame: (1) turn speed (> 2.2 deg a frame is flagged; the two white-outs are skipped), (2) the camera within 0.25 m of any
# visible surface (nearest point on each mesh; the skin only counts when it isn't see-through), (3) a blocked view: a ray from the
# camera to what the narration is about at that moment hits something else first.
import runpy, sys, os, math, itertools
here = os.path.dirname(os.path.abspath(__file__))
a = [x for x in sys.argv[1:] if not x.startswith('--')]; step = int(sys.argv[sys.argv.index('--step') + 1]) if '--step' in sys.argv else 1
sys.argv = ['x', '/tmp/x', '0', '1', '--samples', '1', '--scale', '0.1']
g = runpy.run_path(os.path.join(here, 'citicorp3d.py'), run_name='dbg')
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S = bpy.context.scene; V3 = lambda *p: Vector(p)
N_ = int(round(g['TOTAL_FILM'] * g['FPS'])); f0, f1 = (int(a[0]), int(a[1])) if len(a) >= 2 else (0, N_)
T_W = (g['T_WHITE1'], g['T_WHITE2'])
skipn = ('ground', 'region', 'wind', 'spark', 'arc', 'slabs', 'sun', 'hurricane', 'nyc_pin', 'evac_ring', 'cord', 'jplates')
_bvh = {}
def bvh_of(o):
    k_ = o.data.name
    if k_ not in _bvh:
        dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
        _bvh[k_] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
    return _bvh[k_]
def subject(t):
    T = g
    if t < 10.0: return V3(-10, -10, 40)
    if t < 14.6: return V3(0, 0, 150)
    if t < T['T_WHITE1']: return T['DAMPER'].matrix_world.translation
    if t < T['T_WHITE2']: return T['OFF'] + V3(0.0, -0.1, 1.45) if t < 25.0 else T['PC']
    if t < 35.2: return T['HJROOT'].matrix_world @ V3(0, 0, -0.75)
    if t < 37.7: return V3(0, 0, 150)
    if t < 43.0: return T['DAMPER'].matrix_world.translation
    if t < 46.4: return V3(0, -24, 110)
    if t < 50.6: return T['WELDER'].matrix_world @ V3(0, 0, 1.2)
    if t < 53.0: return V3(0, 0, 150)
    if t < 62.7: return None
    if t < 64.6: return V3(0, 0, 150)
    if t < 68.3: return T['NS'] + V3(-0.82, 0, 1.85)
    return V3(0, 0, 180)
own = ('damper', 'engineer', 'welder', 'hood', 'torch', 'hj_', 'bolt', 'kiosk', 'strike', 'bundle', 'twine', 'paper', 'tower', 'steel', 'joints', 'o_board', 'phone', 'hs_')
prev = None; turns = []; hits = {}; blocked = []
for f in range(f0, f1, step):
    t = g['story_t'](f / g['FPS']); g['frame'](f); bpy.context.view_layer.update()
    cp = g['CAM'].matrix_world.translation.copy(); fw = g['CAM'].matrix_world.to_3x3() @ V3(0, 0, -1)
    white = any(abs(t - w) < 0.05 for w in T_W)
    if prev is not None and not white and step == 1:
        an = math.degrees(prev.angle(fw)) if fw.length else 0
        if an > 2.2: turns.append((f, round(t, 2), round(an, 1)))
    prev = fw
    xr = g['BODY_T']['xray']
    for o in S.objects:
        if o.type != 'MESH' or o.hide_render or o.name.startswith(skipn): continue
        if o.name == 'tower' and xr > 0.6: continue
        if o.name == 'city':
            near = any(b[0] - 0.3 < cp.x < b[2] + 0.3 and b[1] - 0.3 < cp.y < b[3] + 0.3 and cp.z < b[4] * 1.6 + 0.3 for b in g['CITY_BL'])
            if near:
                loc, nrm, idx, d = bvh_of(o).find_nearest(cp)
                if d is not None and d < 0.3: hits.setdefault('city', []).append(f)
            continue
        Mi = o.matrix_world.inverted(); lp = Mi @ cp
        bb = o.bound_box; lo = V3(*[min(c[i] for c in bb) for i in range(3)]); hi = V3(*[max(c[i] for c in bb) for i in range(3)])
        sc = max(abs(v) for v in o.matrix_world.to_scale()); pad = 0.3 / max(sc, 1e-6)
        if not all(lo[i] - pad < lp[i] < hi[i] + pad for i in range(3)): continue
        loc, nrm, idx, d = bvh_of(o).find_nearest(lp)
        if d is not None and d * sc < 0.25: hits.setdefault(o.name, []).append((f, round(t, 2)))
    if cp.z < 0.6 and (cp - g['OFF']).length > 50: hits.setdefault('low', []).append(f)
    sj = subject(t)
    if sj is not None and not white:
        for o in S.objects: o.hide_viewport = o.hide_render or o.name.startswith(('wind', 'spark', 'slabs', 'arc')) or (o.name == 'tower' and xr > 0.5)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        d = sj - cp; L = d.length
        if L > 1.0:
            hit, loc, n, i, ob, m = S.ray_cast(dg, cp, d.normalized(), distance=L - 0.8)
            if hit and not ob.name.startswith(own) and not (ob.parent and ob.parent.name.startswith(('hj_root', 'hood', 'torch', 'handset'))):
                blocked.append((f, round(t, 2), ob.name, round((loc - cp).length, 1)))
        for o in S.objects: o.hide_viewport = False
print('TURNS', turns)
for k_, v_ in hits.items(): print('CAMHIT', k_, v_[0], v_[-1], len(v_))
print('BLOCKED', len(blocked))
for k_, gr in itertools.groupby(blocked, key=lambda b: b[2]):
    gr = list(gr); print('  ', k_, gr[0][:2], gr[-1][:2], len(gr))
print('CAMCHECK done')
