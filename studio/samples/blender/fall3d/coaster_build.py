# the coaster rider: the green-shirt man from the brakes video (skin, eyes, hair, clothes with real textures), his shoulder bar with handles and locks, heart and vessels.  -> /root/vt/fall/coaster/dat
import os; FOLD='/root/vt/fall/coaster/'; os.makedirs(FOLD+'dat',exist_ok=True); _P='/home/claude/claudes-choice/studio/samples/blender/para3d/build.py'; _s=open(_P).read(); _s=_s.replace("R='/root/vt/para/'; bpy.ops.wm.open_mainfile(filepath=R+'man.blend')","R='/root/vt/fall/coaster/'; bpy.ops.wm.open_mainfile(filepath='/root/vt/brk/man.blend')")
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
# ---------- the shoulder bar, in his own space while he sits: seat top .712, pivot behind the shoulders
SZ=.712; PV=np.array([0,.235,1.475]); rest['pivot']=(PV,E3,None)
def loose(name,mat,V,T,uv=None): add(name,mat,V,T,bone=BONES[0],uv=uv,group='loose')
side=[(.158,.235,1.475),(.160,.14,1.535),(.160,.02,1.553),(.158,-.10,1.520),(.152,-.195,1.425),(.143,-.250,1.300),(.128,-.272,1.170),(.100,-.280,1.075)]
P,_=cat([(-x,y,z) for x,y,z in side]+[(-.05,-.282,1.040),(0,-.283,1.034),(.05,-.282,1.040)]+side[::-1],150); V_,T_=tube(P,.0185,14); loose('bar','steel',V_-PV,T_)
for s in(-1,1): P,_=cat([(s*x,y,z) for x,y,z in side[1:]],60); V_,T_=tube(P,np.r_[.024,np.full(58,.041),.026],20); loose('pad'+str(s),'pad',V_-PV,T_)
P,_=cat([(-.085,-.281,1.052),(-.04,-.283,1.036),(0,-.284,1.033),(.04,-.283,1.036),(.085,-.281,1.052)],30); V_,T_=tube(P,.034,18); loose('padlow','padred',V_-PV,T_)
HB=np.array([.158,-.352,1.205]); rest['handle']=(HB,E3,None)
for s in(-1,1): P,_=cat([(s*.142,-.262,1.292),(s*.152,-.325,1.288),(s*.158,-.352,1.268),(s*.158,-.352,1.24),(s*.158,-.352,1.17),(s*.158,-.352,1.142),(s*.150,-.325,1.122),(s*.128,-.285,1.118)],50); V_,T_=tube(P,.0125,14); loose('handle'+str(s),'grip',V_-PV,T_)
# ---------- heart and the pipes to the head, carried by the same bones as the flesh round them
def wz(P):
    W=np.zeros((len(P),NB),np.float32); z=P[:,2]; k=np.interp(z,[1.36,1.44,1.50,1.56],[0,1,2,3]); names=['spine01','neck01','neck02','head'] if 'neck02' in BI else ['spine01','neck01','neck01','head']
    for i,q in enumerate(k): a=int(min(2,q)); f=q-a; W[i,BI[names[a]]]+=1-f; W[i,BI[names[a+1]]]+=f
    return W
def pipe(nm,P,r,mt='vein'): P,L=cat(P,60); V_,T_=tube(P,r,12); n=len(P); uv=np.array([[j/12,i/(n-1)] for i in range(n) for j in range(12)]); add(nm,mt,V_,T_,wz(V_),uv,group='xray')
HC=np.array([.022,-.055,1.235]); rest['heart']=(HC,E3,None)
for c_,sz_,rt in(((.0,0,-.012),(.043,.034,.052),.5),((-.024,.004,.018),(.030,.028,.034),-.2),((.020,.006,.026),(.026,.026,.028),.2)): A=np.array([[math.cos(rt),0,-math.sin(rt)],[0,1,0],[math.sin(rt),0,math.cos(rt)]]); V_,T_=blob(HC+np.array(c_),A,np.array(sz_),2.0,32,20); add('heart%d'%len(OUT),'heart',V_,T_,bone='spine01',group='xray')
pipe('aorta',[HC+np.array(q) for q in((0,0,.03),(-.004,-.004,.06),(.004,.006,.085),(.018,.028,.075),(.016,.045,.03),(.006,.050,-.06),(.002,.050,-.18),(0,.048,-.30))],.0105)
for s in(-1,1):
    pipe('carotid%d'%s,[HC+np.array(q) for q in((0.0,.0,.070),(s*.014-.006,.006,.100))]+[np.array(q) for q in((s*.030,-.012,1.400),(s*.036,-.018,1.455),(s*.038,-.030,1.505),(s*.036,-.040,1.550),(s*.030,-.040,1.600),(s*.026,-.045,1.650))],.0072)
    for j,q in enumerate((((s*.036,-.040,1.550),(s*.060,-.070,1.565),(s*.068,-.10,1.600),(s*.060,-.115,1.645)),((s*.030,-.040,1.600),(s*.050,-.020,1.630),(s*.052,.010,1.660),(s*.030,.025,1.690)),((s*.026,-.045,1.650),(s*.018,-.075,1.685),(s*.022,-.09,1.700),(s*.040,-.06,1.705)),((s*.036,-.030,1.52),(s*.052,-.075,1.525),(s*.040,-.115,1.535),(s*.034,-.125,1.565)))): pipe(f'br{j}{s}',[np.array(x) for x in q],.0038)
_w=_s[_s.index('# ---------- write'):]; exec(_w)
