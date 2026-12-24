# grip.npz: a left hand and sleeve really wrapped round a can (radius R, axis +z, lip up). palm on +x, fingers over -y, forearm toward +y
import sys; sys.argv=['x']; exec(open('/root/vt/man/mk.py').read().split("REST={}")[0])
from scipy.optimize import minimize
from scipy.spatial import cKDTree
R=.0360; CL=.0012
bpy.ops.wm.read_homefile(use_empty=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
m=TS.get_default_macro_info_dict(); m.update(dict(gender=1.,age=.62,muscle=.60,weight=.56,height=.56,proportions=.5)); b=HS.create_human(macro_detail_dict=m); HS.add_builtin_rig(b,'default')
HS.add_mhclo_asset(f'{D}/clothes/male_casualsuit05/male_casualsuit05.mhclo',b,asset_type='Clothes',subdiv_levels=0,material_type='MAKESKIN')
r=b.parent; bpy.context.view_layer.update(); P=r.pose.bones; s='.L'
def turn(n,q):
    p=P[n]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@p.matrix; bpy.context.view_layer.update()
def point(n,end,d): h=P[n].head; e=P[end].head; turn(n,(e-h).rotation_difference(Vector(d)))
point('upperarm01'+s,'lowerarm01'+s,(.10,.02,-1)); point('lowerarm01'+s,'wrist'+s,(.05,-.10,-1)); point('wrist'+s,'finger3-1'+s,(0,-.10,-1))
hands=[b]+[c for c in list(r.children)+list(b.children) if c.type=='MESH' and c!=b]
print([o.name for o in hands],[g.name for g in b.vertex_groups if 'finger' in g.name and g.name.endswith('.L')])
# own fast skinning of the left arm: rest-of-this-pose vertices + bone weights
names=[p.name for p in P if p.name.endswith(s) and (p.name.startswith(('finger','metacarpal','wrist','lowerarm','upperarm')))]; bi={n:i for i,n in enumerate(names)}
dg=bpy.context.evaluated_depsgraph_get(); V=[];W=[];F=[];K=[];n0=0
for oi,o in enumerate(hands):
    e=o.evaluated_get(dg); me=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg); v=np.array([o.matrix_world@x.co for x in me.vertices]); w=np.zeros((len(v),len(names))); tot=np.zeros(len(v)); g={i:vg.name for i,vg in enumerate(o.vertex_groups)}
    for i,x in enumerate(me.vertices):
        for q in x.groups:
            nm=g.get(q.group)
            if nm in r.data.bones: tot[i]+=q.weight; 
            if nm in bi: w[i,bi[nm]]+=q.weight
    keep=(tot>0)&(w.sum(1)>.6*np.maximum(tot,1e-9)); ix=-np.ones(len(v),int); ix[keep]=np.arange(keep.sum())
    for p in me.polygons:
        f=[int(ix[a]) for a in p.vertices]
        if min(f)>=0: F.append([a+n0 for a in f]); K.append(oi)
    V.append(v[keep]); W.append(w[keep]/w[keep].sum(1,keepdims=True)); n0+=int(keep.sum()); e.to_mesh_clear()
nb=len(V[0]); V=np.vstack(V); W=np.vstack(W); H4=np.c_[V,np.ones(len(V))]
hd={n:np.array(P[n].head) for n in names}; tl={n:np.array(P[n].tail) for n in names}
par={n:(P[n].parent.name if P[n].parent and P[n].parent.name in bi else None) for n in names}; order=sorted(names,key=lambda n:len(P[n].parent_recursive))
def rod(ax,a): ax=ax/np.linalg.norm(ax); x,y,z=ax; C=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(a)*C+(1-math.cos(a))*C@C
def fk(rot):     # rot: bone -> 3x3 rotation about its head, given in the start pose's world axes
    G={}
    for n in order:
        L=np.eye(4)
        if n in rot: L[:3,:3]=rot[n]; L[:3,3]=hd[n]-rot[n]@hd[n]
        G[n]=(G[par[n]] if par[n] else np.eye(4))@L
    return G
def skin(rot,sel=slice(None)): G=fk(rot); M=np.array([G[n] for n in names]); return np.einsum('vb,bij,vj->vi',W[sel],M[:,:3],H4[sel])
k2,k5,k3=hd['finger2-1'+s],hd['finger5-1'+s],hd['finger3-1'+s]; wr=hd['wrist'+s]
ax=(k2-k5)/np.linalg.norm(k2-k5); fd_=(k3-wr); fd_-=ax*fd_.dot(ax); fd_/=np.linalg.norm(fd_); pn=np.cross(ax,fd_)       # palm normal candidate
thumbtip=tl['finger1-3'+s]; mid=(k2+k5)/2
curlt=lambda sg:skin({f'finger{i}-1'+s:rod(ax*sg,1.0) for i in range(2,6)})
tipv=np.where(W[:,bi['finger3-3'+s]]>.5)[0]; d1=(curlt(1)[tipv].mean(0)-V[tipv].mean(0)); print('curl + moves tip',d1, 'pn',pn)
# fingers close toward the palm side: the side the thumb is on
tside=np.sign((thumbtip-mid).dot(pn)); pn=pn*tside; sg=1 if d1.dot(pn)>0 else -1; print('sg',sg)
isf=lambda i,j:W[:,bi[f'finger{i}-{j}'+s]]>.35
handv=np.where(W[:,[bi[n] for n in names if n.startswith(('finger','metacarpal','wrist'))]].sum(1)>.5)[0]; handv=handv[handv<nb]
palm=np.array([q for q in handv if W[q,[bi[n] for n in names if n.startswith('finger')]].sum()<.4])
base1=np.where(sum(W[:,bi[f'finger{i}-1'+s]] for i in(2,3,4,5))>.5)[0]
cen0=mid+fd_*.012+ax*.0       # the can sits just behind the knuckles
def dist(X,c): d=X-c; d=d-np.outer(d@ax,ax); return np.linalg.norm(d,axis=1)
# push the can out until the palm just touches
lo=.0; 
for off in np.arange(.02,.12,.0005):
    c=cen0+pn*off
    if dist(V[np.r_[palm,base1]],c).min()>R+CL: break
print('can centre offset',off); cen=c
rot={}; done=[]
for i,zt in((3,.010),(2,.030),(4,-.010),(5,-.027)):
    fv=np.where(sum(W[:,bi[f'finger{i}-{j}'+s]] for j in(1,2,3))>.5)[0]; fv=fv[fv<nb]; seg_=[np.where(W[fv][:,bi[f'finger{i}-{j}'+s]]>.6)[0] for j in(1,2,3)]; nn=[f'finger{i}-{j}'+s for j in(1,2,3)]
    def frot(x): return {nn[0]:rod(pn,x[0])@rod(ax*sg,x[1]),nn[1]:rod(ax*sg,x[2]),nn[2]:rod(ax*sg,x[3])}
    def fc(x):
        Y=skin(frot(x),fv); d=dist(Y,cen)-R; pen=np.minimum(d-CL,0); g=[max(0,d[q].min()-CL) for q in seg_]; zz=(Y[seg_[2]].mean(0)-mid)@ax; col=0
        for T in done: dd,_=T.query(Y); col+=(np.minimum(dd-.0022,0)**2).sum()
        lim=sum(max(0,lo_-q)**2+max(0,q-hi)**2 for q,lo_,hi in((x[1],-.1,.55),(x[2],.15,1.7),(x[3],.1,1.1)))
        return 4e5*(pen**2).sum()+120*g[0]+400*g[1]+700*g[2]+3e5*col+60*abs(zz-zt)+14*lim+.25*x[0]**2+8*max(0,abs(x[0])-.25)**2+.15*(x[2]*.6-x[3])**2
    best=None; rg=np.random.default_rng(i)
    for k in range(10):
        q=minimize(fc,np.array([0,.6,.8,.5])+rg.normal(0,.25,4),method='Nelder-Mead',options=dict(maxiter=500,xatol=1e-3,fatol=1e-5))
        if best is None or q.fun<best.fun: best=q
    rot.update(frot(best.x)); Y=skin(rot,fv); done.append(cKDTree(Y)); print('finger',i,'fit',best.x.round(2),'cost',round(best.fun,3),'gap mm',round((dist(Y,cen).min()-R)*1000,2),'near neighbour mm',[round(T.query(Y)[0].min()*1000,1) for T in done[:-1]])
# thumb: two swings and a twist at the root, a bend at each joint; wants to lie on the can, across from the fingers
tv=np.where(sum(W[:,bi[f'finger1-{j}'+s]] for j in(1,2,3))>.5)[0]; tb=[f'finger1-{j}'+s for j in(1,2,3)]; t3=np.where(W[tv][:,bi[tb[2]]]>.6)[0]; t2=np.where(W[tv][:,bi[tb[1]]]>.6)[0]
bend=np.cross(tl[tb[2]]-hd[tb[1]],pn); bend/=np.linalg.norm(bend); X0=None
others=np.array([q for q in handv if q not in set(tv)])
Y0=skin(rot,others); from scipy.spatial import cKDTree
kd=cKDTree(Y0[np.linalg.norm(Y0-mid,axis=1)>0]); near0=set(others)
idx=np.where(W[others][:,[bi[f'finger2-{j}'+s] for j in(1,2,3)]].sum(1)>.6)[0]; kdi=cKDTree(Y0[idx])
def trot(x): return {**rot,tb[0]:rod(ax,x[0])@rod(fd_,x[1])@rod(pn,x[2]),tb[1]:rod(bend,x[3]),tb[2]:rod(bend,x[4])}
def cost(x):
    Y=skin(trot(x),tv); d=dist(Y,cen)-R; pen=np.minimum(d-CL,0); tip=Y[t3]; m2=Y[t2]; dt=np.linalg.norm(tip.mean(0)-cen-(tip.mean(0)-cen).dot(ax)*ax)
    u=(tip.mean(0)-cen); ang=math.atan2(-(u@fd_),-(u@pn))            # 0 = straight across from the palm
    di,_=kdi.query(Y[t3]); 
    return 4e5*(pen**2).sum()+900*max(0,d[t3].min()-CL)+300*max(0,d[t2].min()-CL)+2.0*(ang-1.75)**2+260*max(0,.012-di.min())+18*abs((tip.mean(0)-cen)@ax-.022)+.12*(x@x)+6*max(0,abs(x[3])-.7)**2+6*max(0,abs(x[4])-.8)**2+5*(max(0,abs(x[0])-.8)**2+max(0,abs(x[1])-.8)**2+max(0,abs(x[2])-.8)**2)
best=None; rg=np.random.default_rng(1); print('thumb')
for k in range(26):
    q=minimize(cost,rg.normal(0,.35,5),method='Nelder-Mead',options=dict(maxiter=420,xatol=1e-3,fatol=1e-4))
    if best is None or q.fun<best.fun: best=q; print('thumb',k,round(q.fun,3),q.x.round(2))
X=skin(trot(best.x)); 
# into can space: z along the can toward the thumb side, x out to the palm, y toward the forearm
ex=-pn; ez=ax; ey=np.cross(ez,ex); assert ey.dot(-fd_)>.9,(ey,fd_)
Z=.060; U=X-cen; C=np.stack([U@ex,U@ey,U@ez+Z],1)
g=np.linalg.norm(C[handv][:,:2],axis=1)-R; print('hand gap to can: min mm',round(g.min()*1000,2),'skin within 3 mm of it',int((g<.003).sum()),'hand span on can z',C[handv][:,2].min().round(3),C[handv][:,2].max().round(3)); allg=np.linalg.norm(C[:,:2],axis=1)-R; print('everything',round(allg.min()*1000,2),'y range',C[:,1].min(),C[:,1].max())
FA=np.full((len(F),4),-1,np.int32)
for i,f in enumerate(F): FA[i,:len(f)]=f[:4]
np.savez_compressed('/root/vt/man/grip.npz',V=C.astype(np.float32),F=FA,K=np.array(K,np.int32)); print('ok',C.shape,len(F))
