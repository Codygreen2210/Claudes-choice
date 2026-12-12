# The camera check for vasa3d (run before any farm render):  PYTHONPATH=/root/bpy52 python3 camcheck.py [f0 f1] [--step N]
# For every frame: (1) turn speed (> 2.2 deg a frame is flagged; the two white-outs are skipped), (2) the camera within 0.25 m of any
# visible surface (nearest point on each mesh; the skin only counts when it isn't see-through), (3) a blocked view: a ray from the
# camera to what the narration is about at that moment hits something else first.
import runpy, sys, os, math, itertools
here = os.path.dirname(os.path.abspath(__file__))
a = [x for x in sys.argv[1:] if not x.startswith('--')]; step = int(sys.argv[sys.argv.index('--step') + 1]) if '--step' in sys.argv else 1
sys.argv = ['x', '/tmp/x', '0', '1', '--samples', '1', '--scale', '0.1']
g = runpy.run_path(os.path.join(here, 'vasa3d.py'), run_name='dbg')
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S = bpy.context.scene; V3 = lambda *p: Vector(p)
N_ = int(round(g['TOTAL_FILM'] * g['FPS'])); f0, f1 = (int(a[0]), int(a[1])) if len(a) >= 2 else (0, N_)
T_W = (g['W1'], g['W2'], g['W3'])
skipn = ('murk', 'water', 'puff', 'mudcloud', 'streak', 'gust', 'bub', 'foam', 'letter', 'flash', 'uwfill', 'seabed')
_bvh = {}
def bvh_of(o):
    k_ = o.data.name
    if k_ not in _bvh:
        dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
        _bvh[k_] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
    return _bvh[k_]
def subject(t):
    T = g; SH = T['SHIP']; M = SH.matrix_world
    if 23.6 < t < T['W2']: return T['ADMIRAL'].matrix_world.translation + V3(0, 0, 1.5)
    if 16.4 < t < 23.6: return M @ V3(4, 0, 6.6)
    if 46.0 < t < 50.9: return T['LETTER'].matrix_world.translation
    if 55.8 < t < 60.6: return T['DIVERS'][0]['body'].matrix_world.translation + V3(0, 0, 1.0)
    if 38.0 < t < 40.6: return M @ V3(0, 6.2, 1.4)
    return M @ V3(0, 0, 5.0)
SHIP_NAMES = set(o.name for o in g['SHIP_ALL']) | {'SHIP'}
own = ('sailor', 'admiral', 'adm_hat', 'diver', 'helm', 'hose', 'divelamp', 'letter', 'pour', 'foam', 'bub', 'puff', 'flash', 'cable', 'silt', 'mudcloud', 'cg', 'murk', 'streak', 'gust', 'water', 'pontoon')
prev = None; turns = []; hits = {}; blocked = []
for f in range(f0, f1, step):
    t = g['story_t'](f / g['FPS']); g['frame'](f); bpy.context.view_layer.update()
    cp = g['CAM'].matrix_world.translation.copy(); fw = g['CAM'].matrix_world.to_3x3() @ V3(0, 0, -1)
    white = any(abs(t - w) < 0.05 for w in T_W)
    if prev is not None and not white and step == 1:
        an = math.degrees(prev.angle(fw)) if fw.length else 0
        if an > 2.2: turns.append((f, round(t, 2), round(an, 1)))
    prev = fw
    for o in S.objects:
        if o.type != 'MESH' or o.hide_render or o.name.startswith(skipn): continue
        if o.name == 'hull' and o.get('xr', 0) > 0.6: continue
        Mi = o.matrix_world.inverted(); lp = Mi @ cp
        bb = o.bound_box; lo = V3(*[min(c[i] for c in bb) for i in range(3)]); hi = V3(*[max(c[i] for c in bb) for i in range(3)])
        sc = max(abs(v) for v in o.matrix_world.to_scale()); pad = 0.3 / max(sc, 1e-6)
        if not all(lo[i] - pad < lp[i] < hi[i] + pad for i in range(3)): continue
        loc, nrm, idx, d = bvh_of(o).find_nearest(lp)
        if d is not None and d * sc < 0.25: hits.setdefault(o.name, []).append((f, round(t, 2)))
    sj = subject(t)
    if sj is not None and not white:
        for o in S.objects: o.hide_viewport = o.hide_render or o.name.startswith(skipn)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        d = sj - cp; L = d.length
        if L > 1.0:
            hit, loc, n, i, ob, m = S.ray_cast(dg, cp, d.normalized(), distance=L - 0.8)
            if hit and not ob.name.startswith(own) and ob.name not in SHIP_NAMES and not (ob.parent and (ob.parent.name in SHIP_NAMES or ob.parent.name.startswith(('helm', 'hinge')))):
                blocked.append((f, round(t, 2), ob.name, round((loc - cp).length, 1)))
        for o in S.objects: o.hide_viewport = False
print('TURNS', turns)
for k_, v_ in hits.items(): print('CAMHIT', k_, v_[0], v_[-1], len(v_))
print('BLOCKED', len(blocked))
for k_, gr in itertools.groupby(blocked, key=lambda b: b[2]):
    gr = list(gr); print('  ', k_, gr[0][:2], gr[-1][:2], len(gr))
print('CAMCHECK done')
