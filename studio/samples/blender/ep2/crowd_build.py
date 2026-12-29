# one crowd body: thin mesh + weights + pictures.  python3 crowd_build.py A  -> /root/vt/ep2/crowd/A/dat/{rest,skin}.npz, web/ep2crowd/A_*.jpg
import sys,os; WHO=sys.argv[1]; FOLD=f'/root/vt/ep2/crowd/{WHO}/'; os.makedirs(FOLD+'dat',exist_ok=True); _P='/home/claude/claudes-choice/studio/samples/blender/para3d/build.py'; _s=open(_P).read(); _s=_s.replace("R='/root/vt/para/'; bpy.ops.wm.open_mainfile(filepath=R+'man.blend')",f"R='{FOLD}'; bpy.ops.wm.open_mainfile(filepath='/root/vt/ep2/crowd/{WHO}.blend')")
exec(_s[:_s.index('# ---------- body parts that show')]); import bmesh; from PIL import Image as PI; import cv2
WEB='/root/vt/ep2/crowd/web/'; os.makedirs(WEB,exist_ok=True); rest={}
_c=open('/home/claude/claudes-choice/studio/samples/blender/fall3d/coaster_build.py').read(); exec(_c[_c.index('def raw2'):_c.index('def sel(')])
part={o['part']:o for o in D.objects if 'part' in o}
def flat(o):
    for m in list(o.modifiers): o.modifiers.remove(m)
    return D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
def thin(o,me,ratio,kill=None):
    q=D.objects.new('t_'+o.name,me); bpy.context.scene.collection.objects.link(q); [q.vertex_groups.new(name=g.name) for g in o.vertex_groups]
    if kill is not None: bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in kill],context='VERTS'); bm.to_mesh(me); bm.free()
    if len(q.data.shape_keys.key_blocks if q.data.shape_keys else []): q.shape_key_clear()
    if ratio<1: m=q.modifiers.new('d','DECIMATE'); m.ratio=ratio
    V,T,W,U,N,_=raw3(q); return V,T,W,U,N
_r=_c[_c.index('def raw2'):_c.index('def sel(')].replace('def raw2(o,sub=0)','def raw3(o)').replace('    for m in list(o.modifiers): o.modifiers.remove(m)\n','').replace("    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub\n",''); exec(_r)
mc=flat(part['cloth']); ms=flat(part['shoes']); co=lambda m:np.array([v.co[:] for v in m.vertices]); tri=lambda m:(m.calc_loop_triangles(),[t.vertices[:] for t in m.loop_triangles])[1]
BC=[BVHTree.FromPolygons(co(m).tolist(),tri(m)) for m in(mc,ms)]; mb=flat(part['skin']); B_=co(mb); N_=np.array([v.normal[:] for v in mb.vertices]); cov=np.zeros(len(B_),bool)
for i in range(13380): cov[i]=any(b.ray_cast(Vector(B_[i]-N_[i]*.006),Vector(N_[i]),.09)[0] is not None for b in BC)
hand=[g.index for g in part['skin'].vertex_groups if any(k in g.name for k in('finger','wrist','head','neck','jaw','eye','oris','levator','temporalis','special','tongue','risorius'))]
for i in range(13380):
    if B_[i][2]>1.0 and sum(x.weight for x in mb.vertices[i].groups if x.group in hand)>.5 and any('finger' in part['skin'].vertex_groups[x.group].name for x in mb.vertices[i].groups): cov[i]=False
nb=[[] for _ in B_]; [ (nb[e.vertices[0]].append(e.vertices[1]),nb[e.vertices[1]].append(e.vertices[0])) for e in mb.edges]
kill=[i for i in range(len(B_)) if i>=13380 or B_[i][2]<.5 or (cov[i] and all(cov[j] for j in nb[i] if j<13380))]
for i in range(13380):
    if cov[i]: mb.vertices[i].co=Vector(B_[i]-N_[i]*.008)
R_=dict(skin=.34,cloth={'A':.42,'B':.5,'C':.55,'D':.55,'E':.62}[WHO],shoes=.22,hair=dict(A=.8,B=.35,C=.3,D=.28,E=.7)[WHO],eyes=.35); COLS=[]
for k in('skin','cloth','shoes','hair','eyes','brow'):
    if k not in part: continue
    V,T,W,U,N=thin(part[k],mb if k=='skin' else mc if k=='cloth' else ms if k=='shoes' else flat(part[k]),R_.get(k,1),kill if k=='skin' else [i for i,v in enumerate(ms.vertices) if v.co.z>.125] if k=='shoes' and WHO in 'BD' else None)
    if k=='eyes': keep=~((U[T][:,:,0]>.86)&(U[T][:,:,1]<.14)).all(1); T=T[keep]
    add(k,k,V,T,W,U,N=N); print(WHO,k,len(V),'verts',len(T),'tris')
    ims=[n.image for m in part[k].data.materials if m and m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]; im=next((i for i in ims if 'diff' in i.name or 'eye' in i.name or 'brow' in i.name),ims[0]); w,h=im.size; p=np.empty(w*h*im.channels,np.float32); im.pixels.foreach_get(p); p=p.reshape(h,w,im.channels)[::-1]
    if k=='cloth':     # shade only (colour comes from the instance); the maker's logo is painted out
        b8=(p[...,:3]*255).astype(np.uint8); hsv=cv2.cvtColor(b8,cv2.COLOR_RGB2HSV); uu=(U[:,0]%1*w).astype(int).clip(0,w-1); vv=((1-U[:,1]%1)*h).astype(int).clip(0,h-1); top=V[:,2]>V[:,2].max()*.66; hu=np.median(hsv[vv[top],uu[top],0]); g=p[...,:3].max(2).copy(); reg=np.zeros((h,w),np.uint8)
        for t in T:
            if V[t][:,2].min()>V[:,2].max()*.56: cv2.fillConvexPoly(reg,np.c_[uu[t],vv[t]].astype(np.int32),1)
        m=((np.abs(((hsv[...,0].astype(int)-hu+90)%180)-90)>9)&(reg>0)&(WHO!='A')).astype(np.uint8); m=cv2.dilate(m,np.ones((9,9),np.uint8)); g8=cv2.inpaint((g*255).astype(np.uint8),m,7,cv2.INPAINT_TELEA) if m.any() else (g*255).astype(np.uint8); g=g8/255.; md=np.median(g[vv,uu]); g=np.clip(g/max(md,.05)*.55,0,1); g[int(h*.55):,:int(w*.6)]*=(.55 if WHO!='A' else .55/2.2)/.55 if WHO=='A' else 1; mk=np.zeros((h+2,w+2),np.uint8); g9=(g*255).astype(np.uint8).copy(); [cv2.floodFill(g9,mk,q,0,3,3,4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8)) for q in((0,0),(w-1,0),(0,h-1),(w-1,h-40),(w//2,h-3))]; mg=cv2.dilate(mk[1:-1,1:-1],np.ones((7,7),np.uint8))>0; from scipy.ndimage import distance_transform_edt as edt; ii=edt(mg,return_distances=False,return_indices=True); print(WHO,'margin',round(mg.mean(),2)); g=g[ii[0],ii[1]]; PI.fromarray((g*255).astype(np.uint8)).resize((1024,1024)).save(WEB+f'{WHO}_cloth.jpg',quality=88)
        nn=next((i for i in ims if 'normal' in i.name),None)
    else:
        q=PI.fromarray((np.clip(p,0,1)*255).astype(np.uint8)); s=dict(skin=1024,shoes=256,hair=512,eyes=256,brow=128)[k]; q=q.resize((s,s)); q.save(WEB+f'{WHO}_{k}.png') if k in('hair','brow') else q.convert('RGB').save(WEB+f'{WHO}_{k}.jpg',quality=88)
_w=_s[_s.index('# ---------- write'):]; exec(_w)
