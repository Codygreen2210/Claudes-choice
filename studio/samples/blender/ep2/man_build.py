# the man of the show, clothes and all, nothing else. -> /root/vt/ep2/man/dat
import os; FOLD='/root/vt/ep2/man/'; os.makedirs(FOLD+'dat',exist_ok=True); _P='/home/claude/claudes-choice/studio/samples/blender/para3d/build.py'; _s=open(_P).read(); _s=_s.replace("R='/root/vt/para/'; bpy.ops.wm.open_mainfile(filepath=R+'man.blend')","R='/root/vt/ep2/man/'; bpy.ops.wm.open_mainfile(filepath='/root/vt/brk/man.blend')")
exec(_s[:_s.index('# ---------- body parts that show')]); exec(_s[_s.index('def cat(P,n):'):_s.index('def strap(name')]); exec(_s[_s.index('def blob(c,ax_'):_s.index('rest={}\n')]); rest={}; E3=np.eye(3)
TEX='/home/claude/claudes-choice/studio/samples/web/para3d/tex/'
for a,b_,sz in (('young_lightskinned_male_diffuse.png','man_skin.jpg',2048),('male_casualsuit06_diffuse.png','man_cloth.jpg',2048),('male_casualsuit06_normal.png','man_cloth_n.jpg',1024),('shoes05_diffuse.png','man_shoes.jpg',512),('short02_diffuse.png','man_hair.png',1024),('eyebrow001.png','man_brow.png',256),('eyelashes01.png','man_lash.png',256),('brown_eye.png','man_eye.jpg',512)):
    im=D.images[a].copy(); im.scale(sz,sz); im.filepath_raw=TEX+b_; im.file_format='JPEG' if b_.endswith('jpg') else 'PNG'; im.save()
def raw2(o,sub=0):
    """like raw(), but a vertex on a texture seam is split so each side keeps its own spot in the picture"""
    for m in list(o.modifiers): o.modifiers.remove(m)
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); n=len(me.vertices); V=np.empty(n*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); g=[v.name for v in o.vertex_groups]; W=np.zeros((n,NB),np.float32)
    for v in me.vertices:
        for x in v.groups:
            if x.group<len(g) and g[x.group] in BI: W[v.index,BI[g[x.group]]]+=x.weight
    s=W.sum(1,keepdims=True); W/=np.where(s>0,s,1); me.calc_loop_triangles(); ul=me.uv_layers.active.data; key={}; idx=[]; uv=[]; T=[]
    for t in me.loop_triangles:
        r=[]
        for li,vi in zip(t.loops,t.vertices):
            q=ul[li].uv; k=(vi,round(q[0],4),round(q[1],4))
            if k not in key: key[k]=len(idx); idx.append(vi); uv.append((q[0],q[1]))
            r.append(key[k])
        T.append(r)
    idx=np.array(idx); T0=np.array([t.vertices[:] for t in me.loop_triangles]); N0=normals(V,T0); return V[idx],np.array(T),W[idx],np.array(uv),N0[idx],idx
def sel(V,T,W,uv,N,m): u=np.unique(T[m]); mp=-np.ones(len(V),int); mp[u]=np.arange(len(u)); return V[u],mp[T[m]],W[u],uv[u],N[u]
grp=lambda W,*keys: W[:,[i for i,n in enumerate(BONES) if any(k in n for k in keys)]].sum(1)
cV,cT,cW,cU,cN,_=raw2(D.objects['Human.male_casualsuit06'],1); BC=BVHTree.FromPolygons(cV.tolist(),cT.tolist())
V,T,W,U,N,ix=raw2(D.objects['Human'],0); ok=ix<13380; show=ok&((grp(W,'hand','wrist','finger','metacarpal','lowerarm','upperarm')>.5)|((V[:,2]>1.335)&(np.abs(V[:,0])<.20)))
cov=np.zeros(len(V))
for i in np.where(show)[0]:                                    # skin under cloth sits a little deeper
    h=BC.ray_cast(Vector(V[i]-N[i]*.004),Vector(N[i]),.05); cov[i]=h[0] is not None
V=V-N*(cov*.007)[:,None]; a,b,c,d,e=sel(V,T,W,U,N,show[T].all(1)); add('skin','skin',a,b,c,d,N=e)
add('cloth','cloth',cV,cT,cW,cU,N=cN)
for o,nm,mt,s in(('Human.shoes05','shoes','shoes',1),('Human.short02','hair','hair',0),('Human.eyebrow001','brow','brow',0),('Human.eyelashes01','lash','lash',0),('Human.high-poly','eyes','eyes',0)):
    a,b,c,d,e,_=raw2(D.objects[o],s); add(nm,mt,a,b,c,d,N=e)
print('head top',OUT[0]['V'][:,2].max(),'cloth',cV.min(0).round(2),cV.max(0).round(2))
_w=_s[_s.index('# ---------- write'):]; exec(_w)
