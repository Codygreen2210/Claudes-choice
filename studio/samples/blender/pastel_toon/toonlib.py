# Shared helpers for the pastel cel-shaded Shorts (taken from kraken.py): tubes, lathes, meshes.
from kit import *
from mathutils import Matrix, Quaternion

def V(*a): return Vector(a)
def lerp(a, b, k): return a + (b - a) * k
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    if parent: e.parent = parent
    return e
def fix_normals(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
def cmesh(name, verts, faces, mat, w=0.06, outline=True, sm=False):
    o = mesh_obj(name, verts, faces, mat, outline=False, sm=sm); fix_normals(o)
    if sm: smooth(o)
    if outline: line(o, w)
    return o
def lathe(name, prof, mat, w=0.05, n=24, axis='x'):
    """prof: [(x, r)] along +x, closed with end points on the axis."""
    vs = []; fs = []
    for x, r in prof:
        for j in range(n):
            a = 2 * math.pi * j / n
            vs.append((x, r * math.cos(a), r * math.sin(a)))
    m = len(prof)
    for i in range(m - 1):
        for j in range(n):
            fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    vs.append((prof[0][0], 0, 0)); vs.append((prof[-1][0], 0, 0)); c0, c1 = len(vs) - 2, len(vs) - 1
    for j in range(n):
        fs.append((c0, (j + 1) % n, j)); fs.append((c1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n))
    return cmesh(name, vs, fs, mat, w=w, sm=True)
def hide(objs, h):
    for o in objs:
        o.hide_render = h

class Tube:
    """A tapered tube whose spine is reset every frame (arms, tentacles, slides)."""
    def __init__(self, name, nseg, mat, w=0.04, nring=10, outline=True, data=None):
        self.n = nseg + 1; self.r = nring
        if data is None:
            vs = []
            for k in range(self.n):
                for j in range(nring):
                    a = 2 * math.pi * j / nring
                    vs.append((k * 1.0, 0.3 * math.cos(a), 0.3 * math.sin(a)))
            fs = [(k * nring + j, (k + 1) * nring + j, (k + 1) * nring + (j + 1) % nring, k * nring + (j + 1) % nring) for k in range(nseg) for j in range(nring)]
            vs += [(0, 0, 0), (nseg, 0, 0)]; c0, c1 = len(vs) - 2, len(vs) - 1
            for j in range(nring):
                fs.append((c0, (j + 1) % nring, j)); fs.append((c1, nseg * nring + j, nseg * nring + (j + 1) % nring))
            self.obj = cmesh(name, vs, fs, mat, w=w, sm=True, outline=outline)
        else:
            self.obj = bpy.data.objects.new(name, data); link(self.obj)
            if outline: line_shared(self.obj, w)
        self.data = self.obj.data
    def set(self, pts, rad):
        n = self.n; R = self.r
        T = []
        for k in range(n):
            a = pts[max(0, k - 1)]; b = pts[min(n - 1, k + 1)]
            d = b - a; T.append(d.normalized() if d.length > 1e-9 else Vector((1, 0, 0)))
        up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((0, 1, 0))
        N = T[0].cross(up).normalized()
        co = []
        for k in range(n):
            if k:
                N = (N - T[k] * N.dot(T[k]))
                N = N.normalized() if N.length > 1e-9 else T[k].orthogonal().normalized()
            Bn = T[k].cross(N)
            p = pts[k]; r = rad[k]
            for j in range(R):
                a = 2 * math.pi * j / R
                q = p + (N * math.cos(a) + Bn * math.sin(a)) * r
                co += (q.x, q.y, q.z)
        co += tuple(pts[0]) + tuple(pts[-1])
        self.data.vertices.foreach_set('co', co); self.data.update()

def line_shared(o, w):
    mod = o.modifiers.new('outline', 'SOLIDIFY')
    mod.thickness = w; mod.offset = 1.0; mod.use_flip_normals = True
    mod.use_even_offset = False; mod.use_rim = False
    mod.material_offset = len(o.data.materials) - 1

def spine(p0, d0, bend_axis, L, nseg, bend):
    """Integrate a spine from p0 along d0, rotating about bend_axis by bend(u) rad per unit u."""
    pts = [p0.copy()]; d = d0.normalized(); ds = L / nseg
    for k in range(nseg):
        u = (k + 0.5) / nseg
        d = (Quaternion(bend_axis, bend(u) / nseg) @ d).normalized()
        pts.append(pts[-1] + d * ds)
    return pts

