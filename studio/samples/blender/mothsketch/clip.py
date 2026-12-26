# python3 clip.py : how deep any body goes into another body, the car or itself (mm), over time
import sys,os; S=sys.argv[1]; ts=[float(a) for a in sys.argv[2].split(',')]; sys.argv=['scene.py',S]; __file__=os.path.abspath('scene.py')
src=open('scene.py').read().split("from exr import rd")[0]; exec(src)
from mathutils.bvhtree import BVHTree
def B(o): bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); M=o.matrix_world; V=[M@v.co for v in me.vertices]; b=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear(); return b,V
def inside(b,p):          # odd number of crossings in two directions
    r=0
    for d in(Vector((.31,.52,.79)),Vector((-.6,.2,-.77))):
        n=0; q=p.copy()
        for _ in range(12):
            h=b.ray_cast(q,d)
            if h[0] is None: break
            n+=1; q=h[0]+d*1e-4
        r+=n%2
    return r==2
G=globals(); PS=[(k,G[k]) for k in('P1','P2','P3','T1') if k in G]+(list(G['P'].items()) if isinstance(G.get('P'),dict) else []); cars=[o for o in bpy.data.objects if 'car' in G and o.type=='MESH' and o.name.startswith(('box','side','door','roof','cap','tube','ap','cp','deck'))] if 'car' in G else []
SEG=dict(head=[2],torso=[0,1],armL=[9,10,11],armR=[12,13,14],legs=[3,4,5,6,7,8])
for t in ts:
    pose(t); D={k:B(p.o) for k,p in PS}; out=[]
    for k,p in PS:
        for k2,p2 in PS:
            if k==k2: continue
            for sg,ii in SEG.items():
                sel=np.nonzero(p.W[:,ii].sum(1)>.6)[0][::4]; w=0;c=0
                for q in sel:
                    v=D[k][1][q]
                    if inside(D[k2][0],v): c+=1; w=max(w,D[k2][0].find_nearest(v)[3])
                if c>2: out.append((k,sg,'in',k2,c,round(w*1000)))
        # own hand into own head or body
        sel=np.nonzero((p.W[:,11]+p.W[:,14])>.8)[0][::3]; F2=[tuple(int(a) for a in f if a>=0) for f in p.F if p.W[f[0],[9,10,11,12,13,14]].sum()<.2]; b=BVHTree.FromPolygons(D[k][1],F2); c=[b.find_nearest(D[k][1][q])[3] for q in sel if inside(b,D[k][1][q])]
        if c: out.append((k,'own hand in body',len(c),round(max(c)*1000)))
        for o in cars:
            b,_=B(o); vs=D[k][1][::7]; c=[(b.find_nearest(v)[3]) for v in vs if (lambda h:h[0] is not None and h[3]<.12 and (v-h[0]).dot(h[1])<0)(b.find_nearest(v)) and inside(b,v)]
            if len(c)>2: out.append((k,'in car',o.name,[round(x,2) for x in o.matrix_world.translation],len(c),round(max(c)*1000)))
    print('CLIP',S,t,out,flush=True)
