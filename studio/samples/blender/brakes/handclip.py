# NORUN=1: every triangle of skin on both hands against every triangle of the wheel, spokes, stalks and lever, at the times given.  TS=t,t python3 handclip.py
import os,sys; os.environ['NORUN']='1'; T_=[float(x) for x in os.environ['TS'].split(',')]; __file__=os.path.abspath('brakes.py'); sys.argv=['brakes.py']; exec(open('brakes.py').read())
def world_tris(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); M=o.matrix_world; V=[M@v.co for v in me.vertices]; F=[tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); return V,F
def parity(b,p):
    r=0
    for d in(Vector((.31,.52,.79)),Vector((-.6,.2,-.77)),Vector((.7,-.7,.1))):
        n=0; q=p.copy()
        for _ in range(14):
            h=b.ray_cast(q,d)
            if h[0] is None: break
            n+=1; q=h[0]+d*1e-5
        r+=n%2
    return r>=2
SK=D.objects['Human']; SUB=[m for m in SK.modifiers if m.type=='SUBSURF']
PROPS=[o for n,o in CO.items() if n.startswith('InteriorSteering')]+[o for o in LEV.children_recursive]; bad=0
def check(t,quiet=False):
    global bad
    f=int(round(t*30)); place(clock(f/30)); 
    for x in SUB: x.levels=x.render_levels
    still(clock(f/30)); bpy.context.view_layer.update(); V,F=world_tris(SK); inv=ROOT.matrix_world.inverted(); w=[(CAR.matrix_world@(hd('wrist.'+s)+OFF)) for s in 'LR']; keep=[i for i,f_ in enumerate(F) if min((V[f_[0]]-q).length for q in w)<.23]; H_=BVHTree.FromPolygons(V,[F[i] for i in keep]); out=[]
    for o in PROPS:
        v,ff=world_tris(o)
        if not v or min((v[0]-q).length for q in w)>1.2: continue
        b=BVHTree.FromPolygons(v,ff); ov=H_.overlap(b)
        if ov: ids={F[keep[a]][0] for a,_ in ov}; dp=max([b.find_nearest(V[i])[3] for i in {q for a,_ in ov for q in F[keep[a]]} if parity(b,V[i])] or [0]); out.append((o.name,len({a for a,_ in ov}),'deep mm',round(dp*1000,1)))
    if out: bad+=1
    if out or not quiet: print('CLIP' if out else 'clear',round(t,2),out,flush=True)
if __name__=='__main__':
    for t in T_: check(t,len(T_)>12)
    print('frames checked',len(T_),'with clipping',bad)
