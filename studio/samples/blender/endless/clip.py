# real triangles, every block against every other (and the wheels inside a dial against each other).  STEP=3 python3 clip.py
import os; os.environ['NORUN']='1'; exec(open('cube.py').read())
from mathutils.bvhtree import BVHTree
def arr(m): V=np.array([v.co for v in m.vertices]); m.calc_loop_triangles(); return V,[tuple(t.vertices) for t in m.loop_triangles]
def wt(o): return np.array(o.matrix_world)
def tree(o): V,F=arr_[o.data.name]; M=wt(o); return BVHTree.FromPolygons([Vector(p) for p in V@M[:3,:3].T+M[:3,3]],F)
arr_={}
for o in D.objects:
    if o.type=='MESH' and o.data.name not in arr_ and o.name[:5]!='speck': arr_[o.data.name]=arr(o.data)
which=os.environ.get('WHICH','both')
if which in('both','gears'):
    B0=GENS[0].b; hits={}
    for f in range(0,600,23):
        pose(f/60); sc.frame_set(f)
        for i in(0,1,4):                               # a corner, an edge, a middle block: one dial each
            F=B0[i].f[0]; T=[(o,tree(o)) for o in F.o if o.name[:4] not in('hair',)]+[(B0[i].case,tree(B0[i].case))]
            for a in range(len(T)):
                for b in range(a+1,len(T)):
                    n=len(T[a][1].overlap(T[b][1]))
                    if n: k=(i,T[a][0].name.split('.')[0],T[b][0].name.split('.')[0]); hits[k]=max(hits.get(k,0),n)
    print('wheels and dials:',hits or 'clear',flush=True)
if which in('both','blocks'):
    bad={}; n=0
    for f in range(0,600,int(os.environ.get('STEP',3))):
        t=f/60; cull(t); [setattr(F,'on',True) for G in GENS for B in G.b if B.on for F in B.f]; pose(t); sc.frame_set(f); n+=1; L_=[]
        for G in GENS:
            for i,B in enumerate(G.b):
                if B.on: M=wt(B.e); L_.append((G.g,i,M[:3,3],.95*C.scale(t-10*G.g),B))
        cache={}
        def bt(k):
            if k not in cache: B=L_[k][4]; cache[k]=[tree(B.case)]+[tree(o) for F in B.f if C.face_out(L_[k][1],F.a,F.s,t-10*L_[k][0])>1e-4 for o in F.o[2:3]]
            return cache[k]
        for a in range(len(L_)):
            for b in range(a+1,len(L_)):
                if np.linalg.norm(L_[a][2]-L_[b][2])>L_[a][3]+L_[b][3]: continue
                tau=t-10*L_[a][0]
                if L_[a][0]==L_[b][0] and min(tau-C.DT[L_[a][1]],tau-C.DT[L_[b][1]])>.35 and not C.twisting(tau) and f%30: continue      # both locked and still: looked at twice a second
                if any(p.overlap(q) for p in bt(a) for q in bt(b)): bad.setdefault((L_[a][:2],L_[b][:2]),[]).append(round(t,2))
    print('block checks at',n,'moments:',{k:(len(v),v[0],v[-1]) for k,v in bad.items()} or 'all clear',flush=True)
