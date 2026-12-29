# Skydiver + gear for the fast engine. man.blend (MakeHuman) -> dat/mesh.json + mesh.bin (rest pose, weights) + dat/rest.npz for anim.py
import bpy,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R='/root/vt/para/'; bpy.ops.wm.open_mainfile(filepath=R+'man.blend'); D=bpy.data; RIG=D.objects['Human.rig']; BONES=[b.name for b in RIG.data.bones]; BI={n:i for i,n in enumerate(BONES)}; NB=len(BONES)
def raw(o,sub=0):
    """rest positions with shape keys, quads/tris, weights (dense), uv per vertex (seams split later)"""
    for m in list(o.modifiers): o.modifiers.remove(m)
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); n=len(me.vertices); V=np.empty(n*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float)
    g=[v.name for v in o.vertex_groups]; W=np.zeros((n,NB),np.float32)
    for v in me.vertices:
        for x in v.groups:
            if x.group<len(g) and g[x.group] in BI: W[v.index,BI[g[x.group]]]+=x.weight
    F=[tuple(p.vertices) for p in me.polygons]; uv=np.zeros((n,2),np.float32); ul=me.uv_layers.active
    if ul:
        for p in me.polygons:
            for li in p.loop_indices: uv[me.loops[li].vertex_index]=ul.data[li].uv
    s=W.sum(1,keepdims=True); W/=np.where(s>0,s,1); return V,F,W,uv
def tris(F):
    T=[]
    for f in F:
        for i in range(1,len(f)-1): T.append((f[0],f[i],f[i+1]))
    return np.array(T,np.int64).reshape(-1,3)
def normals(V,T):
    N=np.zeros_like(V); a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; n=np.cross((b-a)*1e4,(c-a)*1e4)
    for i in range(3): np.add.at(N,T[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
OUT=[]
def add(name,mat,V,T,W=None,uv=None,bone=None,col=None,N=None,group=None):
    V=np.asarray(V,float); T=np.asarray(T,np.int64); 
    if W is None: W=np.zeros((len(V),NB),np.float32); W[:,BI[bone]]=1
    OUT.append(dict(name=name,mat=mat,V=V,T=T,W=W,uv=np.zeros((len(V),2)) if uv is None else np.asarray(uv,float),col=col,N=normals(V,T) if N is None else N,group=group or name)); return OUT[-1]
def clipf(V,F,W,uv,fld,off,name,mat,**k):
    """keep where fld>0 with a clean straight edge (triangles are split on the line)"""
    T=tris(F); N=normals(V,T); P=V+N*np.asarray(off).reshape(-1,1); P2=list(P);W2=list(W);U2=list(uv); new={}; out=[]
    def mid(a,b):
        q=(min(a,b),max(a,b))
        if q not in new: t=fld[a]/(fld[a]-fld[b]); new[q]=len(P2); P2.append(P[a]+(P[b]-P[a])*t); W2.append(W[a]+(W[b]-W[a])*t); U2.append(uv[a]+(uv[b]-uv[a])*t)
        return new[q]
    for t in T:
        k_=[fld[i]>0 for i in t]; c=sum(k_)
        if c==3: out.append(tuple(t))
        elif c==1: i=k_.index(True); a,b,d=t[i],t[(i+1)%3],t[(i+2)%3]; out.append((a,mid(a,b),mid(a,d)))
        elif c==2: i=k_.index(False); d,a,b=t[i],t[(i+1)%3],t[(i+2)%3]; m1,m2=mid(a,d),mid(b,d); out+=[(a,b,m2),(a,m2,m1)]
    out=np.array(out); u=np.unique(out); mp=-np.ones(len(P2),int); mp[u]=np.arange(len(u)); return add(name,mat,np.array(P2)[u],mp[out],np.array(W2)[u],np.array(U2)[u],**k)
def cut(V,F,W,uv,keep,off,name,mat,**k):
    F2=[f for f in F if all(keep[i] for i in f)]; T=tris(F2); N=normals(V,tris(F)); u=np.unique(T); mp=-np.ones(len(V),int); mp[u]=np.arange(len(u)); P=V+N*np.asarray(off).reshape(-1,1); return add(name,mat,P[u],mp[T],W[u],uv[u],N=None,**k)
grp=lambda W,*keys: W[:,[i for i,n in enumerate(BONES) if any(k in n for k in keys)]].sum(1)
# ---------- body parts that show: sleeves, gloves, gaiter
B=D.objects['Human']; 
for v in B.vertex_groups: pass
bV,bF,bW,bU=raw(B,0); keepb=np.zeros(len(bV),bool); keepb[:13380]=True; print('body',bV.min(0),bV.max(0))
hand=grp(bW,'wrist','finger','metacarpal'); fore=grp(bW,'lowerarm'); up2=grp(bW,'upperarm02'); ax=np.abs(bV[:,0])
# distance along the forearm: 0 elbow .. 1 wrist
def along(s):
    sg=1 if s=='L' else -1; e=np.array(RIG.data.bones['lowerarm01.'+s].head_local); w=np.array(RIG.data.bones['wrist.'+s].head_local); d=w-e; return ((bV-e)@d)/(d@d)
tL,tR=along('L'),along('R'); t=np.where(bV[:,0]>0,tL,tR); arm=(hand+fore+up2)>.5
far=np.where(keepb&arm,0,-9.); sleeve=clipf(bV,bF,bW,bU,np.minimum(np.minimum(ax-.235,.90-t)+far,.05),np.interp(t,[-1.2,-.5,0,.6,.90],[.004,.009,.0115,.010,.0085]),'sleeves','suit')
glove=clipf(bV,bF,bW,bU,np.minimum(t-.80+far,.05),np.interp(t,[.80,.90,.97,1.05],[.0135,.0125,.005,.0016]),'gloves','glove')
gait=clipf(bV,bF,bW,bU,np.where(keepb&(bV[:,1]>-.16)&(ax<.105),np.minimum(bV[:,2]-(1.425+.10*np.maximum(0,bV[:,1]+.02)),1.60-bV[:,2]),-1),.0045,'gaiter','glove')
# one seamless jumpsuit straight off the body: no pockets for the harness to crush, no seam at the shoulder. Closer on the chest, looser down the legs
_ll=grp(bW,'lowerleg'); _ul=grp(bW,'upperleg'); _z=bV[:,2]; _st=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); _isarm=(hand+grp(bW,'lowerarm','upperarm'))>.5
_off=.0115+.0045*_st(.92,.70,_z)*1.0+.006*_st(.55,.30,_z)-.010*_st(.24,.12,_z); _aoff=np.interp(t,[-1.2,-.5,0,.6,.90],[.0115,.0115,.0115,.010,.0085]); _off=np.where(_isarm,_aoff,_off)
_fld=np.where(_isarm,.90-t,np.minimum(1.447+.10*np.maximum(0,bV[:,1]+.02)+np.maximum(0,ax-.075)*4-_z,_z-.085)); _fld=np.where(keepb,np.minimum(_fld,.05),-9.); OUT.remove(sleeve)
_all=clipf(bV,bF,bW,bU,_fld,_off,'suit','suit'); OUT.remove(_all)
def rounder(m,al=.75):
    """split every triangle in four and round the new points off with the corner normals, so bright shoulders don't show facets"""
    V,T,W,U,N=[m[k] for k in('V','T','W','uv','N')]; E=np.sort(np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1); e,iv=np.unique(E,axis=0,return_inverse=True); iv=iv.reshape(3,-1).T+len(V); a,b=e[:,0],e[:,1]; mp=(V[a]+V[b])/2; pr=lambda i:mp-((mp-V[i])*N[i]).sum(1,keepdims=True)*N[i]; q=mp*(1-al)+al*(pr(a)+pr(b))/2; n=N[a]+N[b]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    m['V']=np.r_[V,q]; m['W']=np.r_[W,(W[a]+W[b])/2]; m['uv']=np.r_[U,(U[a]+U[b])/2]; m['N']=np.r_[N,n]; m['T']=np.r_[np.c_[T[:,0],iv[:,0],iv[:,2]],np.c_[iv[:,0],T[:,1],iv[:,1]],np.c_[iv[:,2],iv[:,1],T[:,2]],iv]
rounder(_all); _aw=_all['W'][:,[i for i,n in enumerate(BONES) if 'lowerarm' in n or 'upperarm02' in n or 'wrist' in n]].sum(1)>.5; _m=_aw[_all['T']].all(1)
def _part(name,m): u=np.unique(_all['T'][m]); mp=-np.ones(len(_all['V']),int); mp[u]=np.arange(len(u)); return add(name,'suit',_all['V'][u],mp[_all['T'][m]],_all['W'][u],_all['uv'][u],N=_all['N'][u])
sleeve=_part('sleeves',_m); suit=_part('suit',~_m); sV,sW=suit['V'],suit['W']; print('suit',len(suit['V']),'sleeves',len(sleeve['V']))
oV,oF,oW,oU=raw(D.objects['Human.shoes05'],1); boots=add('boots','boot',oV,tris(oF),oW,oU)
# solid used for wrapping straps: suit + sleeves
CV=np.vstack([sV,sleeve['V']]); CT=np.vstack([suit['T'],sleeve['T']+len(sV)]); CW=np.vstack([sW,sleeve['W']]); BVH=BVHTree.FromPolygons([tuple(v) for v in CV],[tuple(map(int,f)) for f in CT])
def bary(p,f):
    a,b,c=CV[CT[f]]; v0,v1,v2=b-a,c-a,np.array(p)-a; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; q=d00*d11-d01*d01; v=(d11*d20-d01*d21)/q; w=(d00*d21-d01*d20)/q; u=np.clip([1-v-w,v,w],0,1); u/=u.sum(); return u@CW[CT[f]]
def near(p): h=BVH.find_nearest(Vector(p)); return np.array(h[0]),np.array(h[1]),h[2]
def cat(P,n):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        for s in np.linspace(0,1,24,endpoint=False): a,b,c,d=Q[i-1:i+3]; out.append(.5*((2*b)+(c-a)*s+(2*a-5*b+4*c-d)*s*s+(3*b-a-3*c+d)*s**3))
    out.append(P[-1]); out=np.array(out); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(out,axis=0),axis=1))]; return np.array([[np.interp(x,L,out[:,k]) for k in range(3)] for x in np.linspace(0,L[-1],n)]),L[-1]
def strap(name,P,w=.044,th=.0035,lift=.0035,mat='web',closed=False,ns=None):
    c,L=cat(P,ns or 40); ns=len(c); nn=[]; pp=[]
    for q in c: a,b,f=near(q); pp.append(a); nn.append(b)
    pp=np.array(pp); nn=np.array(nn); ker=np.array([1,2,3,2,1])/9
    for _ in range(3): nn=np.array([np.convolve(np.pad(nn[:,k],2,'edge'),ker,'valid') for k in range(3)]).T; nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    V=[];W=[];uv=[]; tan=np.gradient(pp,axis=0); tan/=np.linalg.norm(tan,axis=1,keepdims=True); S=np.linspace(-.5,.5,7); H=np.zeros((ns,7)); wt=np.zeros((ns,7,NB),np.float32); base=np.zeros((ns,7,3)); side=np.cross(nn,tan); side/=np.linalg.norm(side,axis=1,keepdims=True)
    for i in range(ns):
        for j,s in enumerate(S):
            o=pp[i]+side[i]*s*w+nn[i]*.05; h=BVH.ray_cast(Vector(o),Vector(-nn[i]),.12); 
            if h[0] is None: a,b,f=near(pp[i]+side[i]*s*w); H[i,j]=.05-(a-o)@(-nn[i]) if False else 0
            else: f=h[2]; H[i,j]=.05-h[3]; a=np.array(h[0])
            base[i,j]=pp[i]+side[i]*s*w; wt[i,j]=bary(a,f)
    # webbing is stiff across its width: straight line across that clears the body
    for i in range(ns): k=np.polyfit(S,H[i],1); fit=np.polyval(k,S); H[i]=fit+max(0,(H[i]-fit).max())
    for _ in range(2): H2=H.copy(); H2[1:-1]=np.maximum(H[1:-1],(H[:-2]+H[1:-1]+H[2:])/3); H=H2
    top=base+nn[:,None]*(H+lift+th)[...,None]; bot=base+nn[:,None]*(H+lift)[...,None]
    ring=np.concatenate([top,bot[:,::-1]],1); wr=np.concatenate([wt,wt[:,::-1]],1); wr[:]=wr.mean(1,keepdims=True) if False else wr; m=14; V=ring.reshape(-1,3); W=wr.reshape(-1,NB); uv=np.array([[j/m,i/ns*L/w] for i in range(ns) for j in range(m)]); T=[]
    for i in range(ns-1):
        for j in range(m): a,b=i*m+j,i*m+(j+1)%m; T+=[(a,b,b+m),(a,b+m,a+m)]
    T=np.array(T); 
    if (normals(V,T)[3]@nn[0])<0: T=T[:,::-1]
    r=add(name,mat,V,T,W,uv); r['line']=top[:,3]; r['nn']=nn; r['tan']=tan; r['wl']=wt[:,3]; return r
M=lambda P,s:[(x*s,y,z) for x,y,z in P]
ST={}
for s,k in((1,'L'),(-1,'R')):
    ST['mlw'+k]=strap('mlw'+k,M([(.085,.03,1.45),(.098,-.02,1.462),(.108,-.09,1.40),(.112,-.14,1.27),(.112,-.13,1.12),(.128,-.10,1.0),(.150,-.06,.935)],s),ns=64)
    ST['leg'+k]=strap('leg'+k,M([(.150,-.06,.945),(.12,-.12,.86),(.05,-.09,.79),(.045,.03,.775),(.12,.10,.80),(.185,.04,.86),(.165,-.03,.935)],s),ns=60)
    ST['lat'+k]=strap('lat'+k,M([(.150,-.06,.965),(.172,.0,.995),(.150,.07,1.03),(.12,.09,1.05)],s),ns=26)
ST['chest']=strap('chest',[(.112,-.15,1.285),(.05,-.16,1.285),(0,-.15,1.285),(-.05,-.16,1.285),(-.112,-.15,1.285)],w=.026,ns=30,lift=.004)
def blob(c,ax_,sz,p=3.2,nu=28,nv=18):
    """soft box: superellipsoid with axes ax_ (rows), half sizes sz"""
    V=[];T=[]; f=lambda v:np.sign(v)*abs(v)**(2/p)
    for i in range(nv+1):
        a=-math.pi/2+math.pi*i/nv
        for j in range(nu): b=2*math.pi*j/nu; q=np.array([f(math.cos(a))*f(math.cos(b)),f(math.cos(a))*f(math.sin(b)),f(math.sin(a))])*sz; V.append(np.array(c)+q@ax_)
    for i in range(nv):
        for j in range(nu): a,b=i*nu+j,i*nu+(j+1)%nu; T+=[(a,b,b+nu),(a,b+nu,a+nu)]
    T=np.array(T); return np.array(V),(T if np.linalg.det(np.array(ax_,float))>0 else T[:,::-1])      # left-handed axes turn it inside out
def tube(P,r,n=10,closed=False,cap=True):
    P=np.array(P,float); m=len(P); tn=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0); tn/=np.maximum(np.linalg.norm(tn,axis=1,keepdims=True),1e-9); u=np.cross(tn[0],[0,0,1.]); u=np.cross(tn[0],[0,1.,0]) if np.linalg.norm(u)<.1 else u; u/=np.linalg.norm(u); V=[];T=[]; r=np.broadcast_to(r,(m,))
    for i in range(m):
        u=u-tn[i]*(u@tn[i]); u/=np.linalg.norm(u); v=np.cross(tn[i],u)
        for j in range(n): a=2*math.pi*j/n; V.append(P[i]+r[i]*(u*math.cos(a)+v*math.sin(a)))
    for i in range(m if closed else m-1):
        for j in range(n): a,b=i*n+j,i*n+(j+1)%n; c,d=((i+1)%m)*n+j,((i+1)%m)*n+(j+1)%n; T+=[(a,b,d),(a,d,c)]
    if cap and not closed:
        for i0,fl in((0,1),((m-1)*n,0)):
            for j in range(1,n-1): T.append((i0,i0+j+1,i0+j) if fl else (i0,i0+j,i0+j+1))
    return np.array(V),np.array(T)
rest={}
def at(st,z):
    L=st['line']; k=int(np.argmin(np.abs(L[:,2]-z)+(np.abs(L[:,1])>.3)*9)); return L[k],st['nn'][k],st['tan'][k],st['wl'][k]
# red cutaway pillow on his right, silver handle on his left, both on the harness at the ribs
p,n,tg,w=at(ST['mlwR'],1.135); sd=np.cross(n,tg); A=np.array([sd,tg,n]); c=p+n*.0165; V,T=blob(c,A,(.030,.046,.0155),3.0); red=add('red','red',V,T,np.repeat(w[None],len(V),0),group='red'); rest['red']=(c,A,w)
p,n,tg,w=at(ST['mlwL'],1.135); sd=np.cross(n,tg); A=np.array([sd,tg,n]); c=p+n*.013
sq=[]; hw,hh,rc=.027,.041,.014
for cx,cy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
    for a in np.linspace(a0,a0+90,7): sq.append(((hw-rc)*cx+rc*math.cos(math.radians(a)),(hh-rc)*cy+rc*math.sin(math.radians(a)),0))
V,T=tube(np.array([c+np.array(q)@A for q in sq]),.0052,12,closed=True); sil=add('silver','steel',V,T,np.repeat(w[None],len(V),0),group='silver'); rest['silver']=(c,A,w)
V,T=blob(p+n*.004,A,(.018,.012,.0045),3); add('silverkeep','web',V,T,np.repeat(w[None],len(V),0),group='silverkeep')
# three-ring releases on the shoulders
RG={}
for s,k in((1,'L'),(-1,'R')):
    p,n,tg,w=at(ST['mlw'+k],1.415); tg=tg if tg[2]>0 else -tg; sd=np.cross(tg,n)
    for i,(d,r,th) in enumerate(((-.004,.021,.0036),(.021,.0135,.003),(.037,.0085,.0025))):
        c=p+n*.0065+tg*d; q=[c+r*(sd*math.cos(a)+tg*math.sin(a)) for a in np.linspace(0,2*math.pi,28,endpoint=False)]; V,T=tube(np.array(q),th,8,closed=True); add(f'ring{k}{i}','steel',V,T,np.repeat(w[None],len(V),0),group='rings0' if i==0 else 'rings1')
    rest['shoulder'+k]=(p+n*.008+tg*.045,np.array([sd,tg,n]),w)
# ---------- helmet on the head bone
hb=(grp(bW,'head','jaw','eye','oris','orbic','oculi','temporal','levator','risorius','special','tongue')>.6)&keepb; HV=bV[hb]; HV=HV[HV[:,2]>1.47]; c0=np.array([0,-.052,1.620]); print('head',HV.min(0),HV.max(0)); nu,nv=112,72
def sup(d): return (HV-c0)@d
dirs=np.array([[(math.cos(e)*math.sin(a),-math.cos(e)*math.cos(a),math.sin(e)) for a in np.linspace(0,2*math.pi,nu,endpoint=False)] for e in np.linspace(-1.30,math.pi/2,nv)]); rad=np.array([[max(.03,sup(d).max()) for d in r] for r in dirs])
el=np.linspace(-1.30,math.pi/2,nv)[:,None]; az=(np.linspace(0,2*math.pi,nu,endpoint=False)+math.pi)%(2*math.pi)-math.pi
from scipy.ndimage import gaussian_filter
rad=gaussian_filter(rad,(3,3),mode=('nearest','wrap')); rad[-1]=rad[-1].mean(); shell=rad+.021
f=np.exp(-(az[None]/.75)**4); shell=shell+f*np.exp(-((el+.42)/.33)**2)*.024               # chin bar pushed forward
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
open_=(1-ss(1.16,1.22,np.abs(az)))[None]*ss(-.26,-.22,el+0*az[None])*(1-ss(.40,.44,el+0*az[None])); bott=-.80+.13*np.cos(az)[None]
P=c0+dirs*(shell-.0045*open_)[...,None]; uv=np.array([[j/nu,i/nv] for i in range(nv) for j in range(nu)]); q=[];vq=[];tr=[]
for i in range(nv-1):
    for j in range(nu):
        a,b=i*nu+j,i*nu+(j+1)%nu; e=el[i,0]; m=open_[i:i+2].mean() if False else open_[i,j]
        if e<bott[0,j]: continue
        (vq if m>.6 else q).extend([(a,b,b+nu),(a,b+nu,a+nu)])
FV=P.reshape(-1,3)
def used(V,T,uv): u=np.unique(T); mp=np.zeros(len(V),int); mp[u]=np.arange(len(u)); return V[u],mp[np.array(T)],uv[u]
Nh=normals(FV,np.array(q+vq)); 
for nm,mt,tt in(('helmet','helmet',q),('visor','visor',vq)):
    tt=np.array(tt); u=np.unique(tt); V,T,U=used(FV,tt,uv); add(nm,mt,V,T,bone='head',uv=U,N=Nh[u],group='helmet')
tt=np.array(q+vq); u=np.unique(tt); V,T,U=used(c0+(FV-c0)*.955,tt[:,::-1],uv); add('lining','glove',V,T,bone='head',group='helmet')
# edge trim round the visor and the bottom rim
edge=[];
for a in np.linspace(-1.19,1.19,40): edge.append((a,-.24))
for e in np.linspace(-.20,.38,12): edge.append((1.21,e))
for a in np.linspace(1.19,-1.19,40): edge.append((a,.42))
for e in np.linspace(.38,-.20,12): edge.append((-1.21,e))
from scipy.interpolate import RegularGridInterpolator
RI=RegularGridInterpolator((el[:,0],np.linspace(-math.pi,math.pi,nu+1)),np.concatenate([np.roll(shell,nu//2,1),np.roll(shell,nu//2,1)[:,:1]],1))
def onshell(a,e,o=0): r=float(RI((e,(a+math.pi)%(2*math.pi)-math.pi)))+o; return c0+r*np.array([math.cos(e)*math.sin(a),-math.cos(e)*math.cos(a),math.sin(e)])
V,T=tube(np.array([onshell(a,e,-.001) for a,e in edge]),.0036,8,closed=True); add('vtrim','rubber',V,T,bone='head',group='helmet')
V,T=tube(np.array([onshell(a,-.80+.13*math.cos(a)+.0,-.003) for a in np.linspace(0,2*math.pi,90,endpoint=False)]),.0055,8,closed=True); add('btrim','rubber',V,T,bone='head',group='helmet')
# ---------- the pack: a soft box standing off the back; reserve tray on top, main tray below
nx,nz=57,85; X=np.linspace(-.150,.150,nx); Z=np.linspace(1.005,1.462,nz); Y=np.zeros((nz,nx)); WB=np.zeros((nz,nx,NB),np.float32)
for i,z in enumerate(Z):
    for j,x in enumerate(X):
        h=BVH.ray_cast(Vector((x*.86,1,z)),Vector((0,-1,0)),3); 
        if h[0] is None: a,b,fi=near((x*.8,.1,z)); Y[i,j]=a[1]; WB[i,j]=bary(a,fi)
        else: Y[i,j]=h[0][1]; WB[i,j]=bary(h[0],h[2])
Y0=np.maximum(gaussian_filter(Y,(12,7),mode='nearest'),0)+.0; Y0=Y0+max(0,(Y-Y0).max())+.001; WB=gaussian_filter(WB,(4,4,0),mode='nearest'); WB/=WB.sum(2,keepdims=True); yref=float(Y0[int(nz*.7),nx//2]); print('back y',Y.min(),Y.max(),'gap',(Y0-Y).max())
zs=1.232
def tray(z0,z1,dep,name,mat,pw=7,q=2.6,w=.146,uvs=1):
    I=[i for i,z in enumerate(Z)]; nz2,nx2=44,57; zz=np.linspace(z0,z1,nz2); xx=np.linspace(-w,w,nx2); V=[];W=[];uv=[]
    # edges rounded: sample denser near the borders
    e=lambda n:np.sin(np.linspace(-math.pi/2,math.pi/2,n)); eu=np.sign(e(nx2))*(1-(1-np.abs(e(nx2)))**1.0); ev=e(nz2); yi=RegularGridInterpolator((Z,X),Y0,bounds_error=False,fill_value=None); wi=RegularGridInterpolator((Z,X),WB,bounds_error=False,fill_value=None)
    for v in ev:
        for u in eu:
            z=(z0+z1)/2+(z1-z0)/2*v; tap=1-.10*((z-1.0)/.46)**2; x=w*u*tap; f=((1-abs(u)**pw)*(1-abs(v)**pw))**(1/q); zc,xc=np.clip(z,Z[0],Z[-1]),np.clip(x,X[0],X[-1]); y=float(yi((zc,xc)))+dep(u,v)*f; V.append((x,y,z)); W.append(wi((zc,xc))); uv.append((u*.5+.5,v*.5+.5))
    T=[]
    for i in range(nz2-1):
        for j in range(nx2-1): a=i*nx2+j; T+=[(a,a+1+nx2,a+1),(a,a+nx2,a+nx2+1)]
    V=np.array(V);W=np.array(W,np.float32); W/=W.sum(1,keepdims=True); T=np.array(T); 
    if normals(V,T)[len(V)//2][1]<0: T=T[:,::-1]
    return add(name,mat,V,T,W,np.array(uv),group=name)
tr=tray(zs+.004,1.470,lambda u,v:.098-.012*u*u-.010*v,'tray_full','pack')
te=tray(zs+.004,1.470,lambda u,v:.020,'tray_open','pack')
tm=tray(1.008,zs-.004,lambda u,v:.018+.004*math.cos(5*u)*math.cos(4*v),'main_open','pack')
back=tray(1.000,1.478,lambda u,v:.007,'backpad','web',w=.152)
# yellow piping on the reserve tray edge and pin cover
def ontray(st,u,v,o=0,z0=zs+.004,z1=1.470):
    nz2,nx2=44,57; e=lambda n:np.sin(np.linspace(-math.pi/2,math.pi/2,n)); P=st['V'].reshape(nz2,nx2,3); N=st['N'].reshape(nz2,nx2,3); WW=st['W'].reshape(nz2,nx2,NB); f=lambda G:RegularGridInterpolator((e(nz2),e(nx2)),G)((v,u)); n=f(N); return f(P)+n/np.linalg.norm(n)*o,f(WW),n/np.linalg.norm(n)
def patch(st,poly,th,name,mat,n=26,**k):
    """a flap lying on the tray: poly(s,t)->(u,v)"""
    V=[];W=[];uv=[]
    for i in range(n):
        for j in range(n): s,t_=i/(n-1),j/(n-1); u,v=poly(s,t_); ed=min(s,1-s,t_,1-t_); p,w,nn=ontray(st,u,v,th*min(1,(ed/.07))**.5+.0004); V.append(p);W.append(w);uv.append((s,t_))
    T=[]
    for i in range(n-1):
        for j in range(n-1): a=i*n+j; T+=[(a,a+1,a+n+1),(a,a+n+1,a+n)]
    V=np.array(V);T=np.array(T); T=T if normals(V,T)[n*n//2][1]>0 else T[:,::-1]; return add(name,mat,V,T,np.array(W,np.float32),np.array(uv),**k)
patch(tr,lambda s,t_:((s-.5)*1.0*(1-.35*t_),.84-1.35*t_),.0045,'pinflap','packtrim',group='tray_full')
patch(tr,lambda s,t_:((s-.5)*1.62,-.62-.24*t_),.0035,'lowflap','pack2',group='tray_full')
for sgn in(-1,1):
    pts=[ontray(tr,sgn*.80,v,.001) for v in np.linspace(-.80,.86,30)]; V,T=tube([q[0] for q in pts],.0024,8); add(f'pipe{sgn}','yellow',V,T,np.repeat(np.array([q[1] for q in pts]),8,0),group='tray_full')
pts=[ontray(tr,u,-.80,.001) for u in np.linspace(-.80,.80,30)]; V,T=tube([q[0] for q in pts],.0024,8); add('pipeb','yellow',V,T,np.repeat(np.array([q[1] for q in pts]),8,0),group='tray_full')
# flaps of the emptied main tray and (later) the opened spare tray: rest flat, hinged; anim gives hinge angles through 'flap' nodes
wm=WB[int(nz*.35),nx//2]; wr=WB[int(nz*.75),nx//2]
def flap(name,c,along_,out,ln,wd,mat,w,taper=.72):
    n,m=14,18; V=[];uv=[]
    for i in range(n):
        for j in range(m): s=i/(n-1); t_=j/(m-1)*2-1; k=1-(1-taper)*s; V.append(np.array(c)+np.array(along_)*t_*wd/2*k*(1-.12*max(0,s-.8)*5*abs(t_)**4)+np.array(out)*s*ln); uv.append((j/(m-1),s))
    T=[]
    for i in range(n-1):
        for j in range(m-1): a=i*m+j; T+=[(a,a+1,a+m+1),(a,a+m+1,a+m)]
    r=add(name,mat,np.array(V),np.array(T),np.repeat(w[None],n*m,0),np.array(uv),group=name); rest[name]=(np.array(c,float),np.array([along_,out,np.cross(along_,out)],float),w)
def ys(z,x=0): return float(Y0[np.argmin(np.abs(Z-z)),np.argmin(np.abs(X-x))])
flap('mfT',(0,ys(1.225)+.026,1.224),(1,0,0),(0,.35,-.94),.13,.23,'packin',wm); flap('mfB',(0,ys(1.015)+.012,1.012),(1,0,0),(0,.5,-.87),.14,.23,'packin',wm); flap('mfL',(.142,ys(1.11,.142)+.010,1.11),(0,0,1),(.9,.43,0),.12,.18,'packin',wm); flap('mfR',(-.142,ys(1.11,-.142)+.010,1.11),(0,0,1),(-.9,.43,0),.12,.18,'packin',wm)
flap('rfT',(0,ys(1.455)+.016,1.462),(1,0,0),(0,.8,.6),.12,.22,'packin',wr); flap('rfB',(0,ys(1.245)+.020,1.240),(1,0,0),(0,.85,-.5),.13,.24,'packin',wr); flap('rfL',(.135,ys(1.35,.135)+.012,1.35),(0,0,1),(.85,.5,0),.12,.18,'packin',wr); flap('rfR',(-.135,ys(1.35,-.135)+.012,1.35),(0,0,1),(-.85,.5,0),.12,.18,'packin',wr)
# ---------- inside the spare tray (rigid on the upper spine): folded spare, the box, the cutter and the loop. o = tray floor centre, +Y out
o=np.array([0,yref+.012,1.35]); rest['pack']=(o,np.eye(3),None); BN='spine01'; E3=np.eye(3)
for i in range(5):
    V,T=blob(o+np.array([0,.012+.0125*i,.012]),E3,(.118-.004*i,.0088,.078-.003*i),4.5,40,16); V[:,2]+=.0025*np.sin(V[:,0]*70+i*2); V[:,1]+=np.interp(V[:,2],Z,Y0[:,nx//2])-yref-.004; add(f'fold{i}','spare',V,T,bone=BN,group='folded')
V,T=blob(o+np.array([-.058,.034,-.078]),E3,(.044,.0165,.0235),7,40,24); add('box','aad',V,T,bone=BN,group='aad'); rest['box']=(o+np.array([-.058,.034,-.078]),E3,None)
g=np.array([[x,.0172,z] for z in(-.0135,.0135) for x in(-.030,.030)])+o+np.array([-.058,.034,-.078]); add('screen','screen',g,[(0,2,1),(1,2,3)],bone=BN,uv=[(1,0),(0,0),(1,1),(0,1)],group='aad')
cc=o+np.array([.052,.036,-.074]); rest['cut']=(cc,E3,None)
cab=[o+np.array([-.014,.034,-.078])]+[o+np.array(q) for q in((.0,.036,-.086),(.012,.038,-.088),(.024,.037,-.078),(.032,.036,-.074))]; cb,_=cat(cab,30); V,T=tube(cb,.0017,10); add('cable','rubber',V,T,bone=BN,group='aad')
# suit cloth under a strap is pressed in 11 mm, so it can't poke through when he moves
_hv=[];_ht=[];_o=0
for m in OUT:
    if m['name'][:3] in('mlw','leg','lat','che'): _hv.append(m['V']);_ht.append(m['T']+_o);_o+=len(m['V'])
HB=BVHTree.FromPolygons(np.vstack(_hv).tolist(),np.vstack(_ht).tolist())
for m in OUT:
    if m['name'] in('suit','sleeves'):
        cov=np.zeros(len(m['V']))                                  # full under the strap, easing out over 16 mm past its edge, so the cloth slopes in instead of tearing
        for q,(v,n) in enumerate(zip(m['V'],m['N'])):
            h=HB.find_nearest(Vector(v),.07)
            if h[0] is None: continue
            e=np.array(h[0])-v; up=float(e@n); td=float(np.linalg.norm(e-up*n))
            if up>-.014: x=min(1,max(0,td/.021)); cov[q]=1-x*x*(3-2*x)
        print(m['name'],'tucked',int(cov.sum())); m['V']=m['V']-m['N']*(cov*.017)[:,None]
# ---------- write
def pack(path):
    J=dict(bones=BONES,meshes=[],nb=NB); buf=bytearray()
    def put(a): 
        while len(buf)%4: buf.append(0)
        o_=len(buf); buf.extend(a.tobytes()); return [o_,int(a.size)]
    for m in OUT:
        W=m['W']; ix=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,ix,1); w/=np.maximum(w.sum(1,keepdims=True),1e-9); J['meshes'].append(dict(name=m['name'],mat=m['mat'],group=m['group'],pos=put(m['V'].astype(np.float32)),nrm=put(m['N'].astype(np.float32)),uv=put(m['uv'].astype(np.float32)),idx=put(m['T'].astype(np.uint32)),si=put(ix.astype(np.uint16)),sw=put(w.astype(np.float32))))
    open(path+'.json','w').write(json.dumps(J)); open(path+'.bin','wb').write(buf); print('wrote',len(OUT),'meshes',sum(len(m['V']) for m in OUT),'verts',len(buf)/1e6,'MB')
pack(R+'dat/mesh')
np.savez(R+'dat/rest.npz',names=np.array(BONES),mats=np.array([np.array(b.matrix_local) for b in RIG.data.bones]),lens=np.array([b.length for b in RIG.data.bones]),par=np.array([BI[b.parent.name] if b.parent else -1 for b in RIG.data.bones]),**{'r_'+k:np.array(v[0]) for k,v in rest.items()},**{'A_'+k:np.array(v[1]) for k,v in rest.items()},**{'w_'+k:np.array(v[2]) for k,v in rest.items() if v[2] is not None})
np.savez(R+'dat/skin.npz',names=np.array([m['name'] for m in OUT]),**{f'V_{m["name"]}':m['V'].astype(np.float32) for m in OUT},**{f'T_{m["name"]}':m['T'].astype(np.int32) for m in OUT},**{f'W_{m["name"]}':m['W'].astype(np.float16) for m in OUT})
