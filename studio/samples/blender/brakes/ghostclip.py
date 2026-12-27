# the red skid car against the guard rail and posts (it must clear them), frame by frame
exec(open('handclip.py').read().split("if __name__=='__main__':")[0])
RL=[o for o in D.objects if o.type=='MESH' and (o.name.startswith('rail') or (o.data and any(m and m.name.startswith('post') for m in o.data.materials)))]; print('rail pieces',len(RL))
gh=[o for o in D.objects if o.type=='MESH' and any(m and m.name=='ghost' for m in o.data.materials)]; print([o.name for o in gh])
import collections
for f in range(int((TGH)*30)+1,int(21.7*30)):
    t=f/30; place(t); still(t); bpy.context.view_layer.update(); c=GHO.matrix_world.translation; bad=[]
    for g in gh:
        V,F=world_tris(g); S=BVHTree.FromPolygons(V,F)
        for o in RL:
            if 'rail' not in o.name and (o.matrix_world.translation-c).length>6: continue
            v,ff=world_tris(o); n=len(S.overlap(BVHTree.FromPolygons(v,ff)))
            if n: bad.append((o.name,n))
    print('t',round(t,2),'CLIP' if bad else 'clear',bad[:3],flush=True)
