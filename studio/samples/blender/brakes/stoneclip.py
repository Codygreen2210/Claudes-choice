# flung stones against the wheels and body, real triangles.  TS=... python3 stoneclip.py
exec(open('handclip.py').read().split("if __name__=='__main__':")[0])
PT=[o for n,o in CO.items() if n.startswith('Wheel') or n in('BodyPanelsColor2','BodyHood','BodyDoorLColor1','BodyDoorRColor1','BodyRearPanelsColor1','BodyUnderside')]
for t in T_:
    f=int(round(t*30)); place(clock(f/30)); still(clock(f/30)); bpy.context.view_layer.update(); V,F=world_tris(STN); S=BVHTree.FromPolygons(V,F); bad=[]
    for o in PT:
        v,ff=world_tris(o); ov=S.overlap(BVHTree.FromPolygons(v,ff))
        if ov: bad.append((o.name,len({i//8 for i,_ in ov})))
    print('t',round(t,2),'CLIP' if bad else 'clear',bad[:6],flush=True)
