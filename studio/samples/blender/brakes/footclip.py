# shoes and jeans against pedals, mat, seat, column, dash: real triangles, plus how far the sole is from the pad.  TS=... python3 footclip.py
exec(open('handclip.py').read().split("if __name__=='__main__':")[0])
FP=[CO[n] for n in('InteriorPedalBrake','InteriorPedalBrakeArm','InteriorPedalAccel','InteriorPedalAccelArm','InteriorFloormats','InteriorFloor','InteriorSteeringBase','InteriorSteeringDashColumn','InteriorSteeringCylinder','InteriorSteeringWheel01','InteriorSteeringWheel02')]
def fcheck(t):
    f=int(round(t*30)); place(clock(f/30)); still(clock(f/30)); bpy.context.view_layer.update(); out=[]
    for nm in('Human.shoes05','Human.male_casualsuit06'):
        V,F=world_tris(D.objects[nm]); S=BVHTree.FromPolygons(V,F)
        for o in FP:
            v,ff=world_tris(o); ov=S.overlap(BVHTree.FromPolygons(v,ff))
            if ov: out.append((nm.split('.')[1][:5],o.name.replace('Interior',''),len(ov)))
        if 'shoes' in nm:
            v,ff=world_tris(FP[0]); b=BVHTree.FromPolygons(v,ff); c=np.mean([list(x) for x in v],0); ds=sorted(b.find_nearest(x)[3] for x in V); gap=(round(ds[0]*1000,1),round(np.mean(ds[:25])*1000,1),sum(d<.004 for d in ds))
    print('t',round(t,2),'pedal',round(pedal(clock(f/30)),2),'sole to pad mm (closest, nearest 25 points, points within 4 mm)',gap,'CLIP' if out else 'clear',out,flush=True)
if __name__=='__main__':
    for t in T_: fcheck(t)
