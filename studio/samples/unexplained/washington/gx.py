# 3D + chalk in 4K, no farm: numpy models, px.so does the pixels
import ctypes as C,numpy as np,cv2,math,os
cv2.setNumThreads(1); K=2; W,H=3840,2160
_l=C.CDLL(os.path.dirname(os.path.abspath(__file__))+'/px.so'); fp=lambda a:a.ctypes.data_as(C.c_void_p); f4=lambda a:np.ascontiguousarray(a,np.float32); F_=C.c_float
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1.,max(0.,(x-a)/(b-a)))) if b!=a else float(x>=a)
lerp=lambda a,b,u:a+(b-a)*u
# ---------- paper and chalk textures, made once
TN=2400; TM=2700
def _tx():
    p='/root/vt/doc7/out/tex.npz'
    if os.path.exists(p): d=np.load(p); return d['th'],d['pap'],d['bm'],d['D']
    def fn(s,seed,ax=1.,ay=1.): q=np.random.default_rng(seed); n=q.standard_normal((int(TM/s/ay)+4,int(TM/s/ax)+4)).astype(np.float32); n=cv2.resize(n,(TM,TM),interpolation=cv2.INTER_CUBIC); return n/n.std()
    def rank(n): srt=np.sort(n.ravel()[::7]); return np.interp(n,srt[::200],np.linspace(0,1,len(srt[::200]))).astype(np.float32)
    rot=lambda n,a:cv2.warpAffine(n,cv2.getRotationMatrix2D((TM/2,TM/2),a,1.45),(TM,TM),borderMode=cv2.BORDER_REFLECT)
    def tile(n): m=TM-TN; w=np.linspace(0,1,m,dtype=np.float32)[None]; n=n.copy(); n[:,:m]=n[:,:m]*w+n[:,TN:]*(1-w); n=n[:,:TN]; w=w.T; n[:m]=n[:m]*w+n[TN:]*(1-w); return n[:TN]
    gr=rank(fn(2.6,1)*.8+fn(6,2)*.45+fn(17,3)*.25); hn=rank(rot(fn(3.4,4,14,1),-52)*.8+gr*1.2+fn(46,5)*.3); th=rank(tile(hn*.60+gr*.40)); sm=rank(tile(fn(150,7,2.4,1)+.6*fn(60,8,2.6,1)+.25*fn(22,9,2,1)))
    pap=np.clip(128+128*((tile(gr)-.5)*.5+(sm-.5)*.9),0,255).astype(np.uint8)
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); e=np.minimum(np.minimum(X,W-X),np.minimum(Y,H-Y))/W*1.78; S=np.tile(sm,(1,2))[:H,:W]; T=np.tile(tile(hn),(1,2))[:H,:W]; bm=(np.clip((e-.010-.035*S-.015*T)/.05,0,1)*255).astype(np.uint8)
    D=np.stack([cv2.GaussianBlur(np.random.default_rng(20+i).standard_normal((H//16+3,W//16+3,2)).astype(np.float32),(0,0),1.6)*7 for i in range(6)])
    th=(th*255).astype(np.uint8); np.savez(p,th=th,pap=pap,bm=bm,D=D.astype(np.float32)); return th,pap,bm,D.astype(np.float32)
TH,PAP,BM,WD=_tx(); _buf={}
def buf(n,sh,t=np.float32):
    if n not in _buf: _buf[n]=np.zeros(sh,t)
    return _buf[n]
def chalk(L,E,k,expo=5.,sat=.8,grit=.92,glow=(),w=W,h=H):
    """L linear light (h,w,3 rgb), E lines u8, k video frame"""
    ph=k/14.; q=int(ph); u=ph-q; u=u*u*(3-2*u); wb=f4(WD[q%6]*(1-u)+WD[(q+1)%6]*u); o=np.empty((h,w,3),np.uint8)
    _l.chalk(w,h,fp(L),fp(E),fp(TH),fp(PAP),TN,fp(wb),wb.shape[1],fp(BM),F_(expo),F_(sat),F_(grit),fp(o))
    if len(glow): g=f4([[x,y,r,c[2],c[1],c[0],v,co] for x,y,r,c,v,co in glow]); _l.glows(w,h,fp(o),fp(TH),TN,fp(g),len(g))
    return o
# ---------- camera
class Cam:
    def __init__(s,eye,tgt,fov=40.,roll=0.,w=W,h=H):
        s.eye=np.float64(eye); f=np.float64(tgt)-s.eye; f/=np.linalg.norm(f); up=np.float64([0,0,1]); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); c,q=math.cos(roll),math.sin(roll); r,u=r*c+u*q,u*c-r*q
        s.R=np.array([r,u,f]); s.f=w/2/math.tan(math.radians(fov)/2); s.w,s.h=w,h
    def pts(s,X): q=(np.asarray(X,np.float64)-s.eye)@s.R.T; z=np.maximum(q[:,2],1e-4); return np.column_stack([s.w/2+s.f*q[:,0]/z,s.h/2-s.f*q[:,1]/z,1/z,q[:,2]]).astype(np.float32)
    def m4(s): A=np.zeros((4,4)); t=-s.R@s.eye; A[0,:3]=s.f*s.R[0]+s.w/2*s.R[2]; A[0,3]=s.f*t[0]+s.w/2*t[2]; A[1,:3]=-s.f*s.R[1]+s.h/2*s.R[2]; A[1,3]=-s.f*t[1]+s.h/2*t[2]; A[3,:3]=s.R[2]; A[3,3]=t[2]; A[2]=A[3]; return A.astype(np.float32)
# ---------- meshes: (V,F tri,mat,obj)
class Mesh:
    def __init__(s): s.V=[];s.T=[];s.M=[];s.O=[];s.N=[];s.n=0;s.o=0
    def add(s,V,F,mat,smooth=True,obj=None):
        V=np.asarray(V,np.float64); F=np.asarray(F,np.int64)
        if F.shape[1]==4: q=F; tri=q[:,3]>=0; F=np.vstack([q[:,:3],q[tri][:,[0,2,3]]]); mat=np.r_[mat,np.asarray(mat)[tri]] if np.ndim(mat) else mat
        if not smooth: V=V[F].reshape(-1,3); F=np.arange(len(V)).reshape(-1,3)
        s.V.append(V); s.T.append(F+s.n); s.M.append(np.full(len(F),mat) if np.ndim(mat)==0 else np.asarray(mat)); s.N.append(normals(V,F)); s.n+=len(V); s.o+=1; s.O.append(np.full(len(F),s.o if obj is None else obj)); return s
    def done(s): s.X=f4(np.vstack(s.V)); s.Tr=np.ascontiguousarray(np.vstack(s.T),np.int32); s.Mt=np.ascontiguousarray(np.concatenate(s.M),np.int32); s.Nr=f4(np.vstack(s.N)); s.Ob=np.ascontiguousarray(np.concatenate(s.O),np.int32); return s
def normals(V,F):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n=np.zeros_like(V); [np.add.at(n,F[:,i],a) for i in range(3)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def grid_f(a,b,closed=True,flip=False):       # a rings of b points
    i,j=np.meshgrid(np.arange(a-1),np.arange(b if closed else b-1),indexing='ij'); i,j=i.ravel(),j.ravel(); k=(j+1)%b; q=np.column_stack([i*b+j,i*b+k,(i+1)*b+k,(i+1)*b+j]); return q[:,::-1] if flip else q
def sub_(P,k):
    P=np.float64(P); Q=np.vstack([P[0],P,P[-1]]); o=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]): u=np.linspace(0,1,k,False)[:,None]; o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.vstack(o+[P[-1:]])
def loft(secs,n=28,p=2.,cap=True,k=1):            # secs: (x, y, z, half width, half height[, power])
    t=np.arange(n)*2*np.pi/n; V=[]
    if k>1: secs=sub_([list(q)+[p]*(6-len(q)) for q in secs],k)
    for q in secs: pw=q[5] if len(q)>5 else p; c,s_=np.cos(t),np.sin(t); V.append(np.column_stack([np.full(n,q[0]),q[1]+q[3]*np.sign(c)*np.abs(c)**(2/pw),q[2]+q[4]*np.sign(s_)*np.abs(s_)**(2/pw)]))
    m=len(V); F=grid_f(m,n); V=np.vstack(V)
    if cap: V=np.vstack([V,V[:n].mean(0),V[-n:].mean(0)]); j=np.arange(n); k=(j+1)%n; F=np.vstack([F,np.column_stack([np.full(n,m*n),k,j,np.full(n,-1)]),np.column_stack([np.full(n,m*n+1),(m-1)*n+j,(m-1)*n+k,np.full(n,-1)])])
    return V,F
def wing(a,b,th=.11,n=14):                     # a,b: (leading x, trailing x, y, z); flat wing between two chords, aerofoil section. vertical fins: swap y and z after
    u=(1-np.cos(np.linspace(0,np.pi,n)))/2; y=5*th*(.2969*np.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1015*u**4); pr=np.vstack([np.column_stack([u,y]),np.column_stack([u[::-1][1:-1],-y[::-1][1:-1]])]); V=[]
    for s in np.linspace(0,1,6):
        q=[lerp(i,j,s) for i,j in zip(a,b)]; c=q[1]-q[0]; V.append(np.column_stack([q[0]+pr[:,0]*c,np.full(len(pr),q[2]),q[3]+pr[:,1]*abs(c)]))
    m=len(pr); F=grid_f(6,m); V=np.vstack(V); V=np.vstack([V,V[-m:].mean(0)]); j=np.arange(m); return V,np.vstack([F,np.column_stack([np.full(m,6*m),5*m+j,5*m+(j+1)%m,np.full(m,-1)])])
def box(c,s,rz=0.,rx=0.):
    V=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*s; c1,s1=math.cos(rx),math.sin(rx); V=V@np.array([[1,0,0],[0,c1,-s1],[0,s1,c1]]).T; c1,s1=math.cos(rz),math.sin(rz); V=V@np.array([[c1,-s1,0],[s1,c1,0],[0,0,1]]).T; return V+np.asarray(c),np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
def lathe(pr,n=36,c=(0,0,0)): t=np.arange(n)*2*np.pi/n; V=np.vstack([np.column_stack([r*np.cos(t),r*np.sin(t),np.full(n,z)]) for r,z in pr])+np.asarray(c); return V,grid_f(len(pr),n)
def ball(c,r,n=20,sc=(1,1,1)): a=np.linspace(-np.pi/2,np.pi/2,n//2+1); return (lambda V,F:(V*np.asarray(sc)+np.asarray(c),F))(*lathe([(max(1e-4,r*math.cos(q)),r*math.sin(q)) for q in a],n))
def tube(p,q,r,n=10,r2=None):
    p,q=np.float64(p),np.float64(q); d=q-p; d/=np.linalg.norm(d); a=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a); t=np.arange(n)*2*np.pi/n; R=np.outer(np.cos(t),a)+np.outer(np.sin(t),b); return np.vstack([p+R*r,q+R*(r if r2 is None else r2)]),grid_f(2,n)
def rotm(yaw=0,pitch=0,roll=0):                 # aircraft: nose +x, left wing +y, up +z
    cy,sy,cp,sp,cr,sr=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll); return np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]])@np.array([[cp,0,-sp],[0,1,0],[sp,0,cp]])@np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]])
def join(parts):                                # [(Mesh done, R, t)] -> one draw list
    o=Mesh(); X=[];N=[];T=[];M=[];O=[];n=0;b=0
    for m,R,t in parts: X.append(m.X@np.float32(R).T+np.float32(t)); N.append(m.Nr@np.float32(R).T); T.append(m.Tr+n); M.append(m.Mt); O.append(m.Ob+b); n+=len(m.X); b+=int(m.Ob.max())+1
    o.X,o.Nr,o.Tr,o.Mt,o.Ob=f4(np.vstack(X)),f4(np.vstack(N)),np.ascontiguousarray(np.vstack(T),np.int32),np.ascontiguousarray(np.concatenate(M),np.int32),np.ascontiguousarray(np.concatenate(O),np.int32); return o
# ---------- draw
def light(p,c,rad=.05,d=(0,0,-1),ci=-2,co=-3,sm=-1,wrap=0.): return [*p,*c,rad,*(np.float64(d)/np.linalg.norm(d)),ci,co,sm,wrap,0,0]
def shadow(ms,p,tgt,fov,n=1536):
    c=Cam(p,tgt,fov,w=n,h=n); iz=np.zeros((n,n),np.float32); i_=np.zeros((n,n),np.int32); S=c.pts(ms.X); _l.raster(n,n,fp(S),fp(ms.Tr),len(ms.Tr),0,F_(.05),fp(iz),fp(i_)); return iz,c.m4()
def draw(ms,cam,mats,lights,amb=(.02,.02,.025),shad=(),r=3,kd=.02,kn=.75,near=.15,bg=None,ebg=None):
    """returns L (h,w,3 linear), E lines, id"""
    w,h=cam.w,cam.h; iz=buf('iz',(h,w)); iz[:]=0; ID=buf('id',(h,w),np.int32); ID[:]=-1; S=cam.pts(ms.X); _l.raster(w,h,fp(S),fp(ms.Tr),len(ms.Tr),0,F_(near),fp(iz),fp(ID)); L=buf('L',(h,w,3)); L[:]=0 if bg is None else bg; nr=buf('nr',(h,w,3),np.uint8); E=buf('E',(h,w),np.uint8)
    lg=f4(lights); SM=f4(np.stack([s[0] for s in shad])) if shad else f4(np.zeros((1,4,4))); Sm=f4(np.stack([s[1] for s in shad])) if shad else f4(np.zeros((1,4,4))); mt=f4(mats)
    _l.shade(w,h,fp(S),fp(ms.X),fp(ms.Nr),fp(ms.Tr),fp(ms.Mt),fp(mt),fp(iz),fp(ID),fp(f4(cam.eye)),fp(lg),len(lg),fp(SM),fp(Sm),SM.shape[1],fp(f4(amb)),fp(L),fp(nr)); _l.edges(w,h,fp(iz),fp(ID),fp(ms.Ob),fp(nr),r,F_(kd),F_(kn),fp(E))
    if ebg is not None: m=ID<0; E[m]=ebg[m]
    return L,E,ID
# ---------- radar scope
_pol={}
def polar(cx,cy,R,tilt=1.,w=W,h=H):
    k=(round(cx),round(cy),round(R),tilt)
    if k not in _pol: _pol.clear(); X,Y=np.meshgrid(np.arange(w,dtype=np.float32)-cx,np.arange(h,dtype=np.float32)-cy); Y=Y/tilt; _pol[k]=f4(np.stack([np.sqrt(X*X+Y*Y)/R,(np.arctan2(X,-Y)/(2*np.pi))%1],-1))
    return _pol[k]
def scope(pol,sweep,blips,clu,tau=.55,gain=1.,name='L'):
    h,w=pol.shape[:2]; o=buf(name,(h,w,3)); b=f4(blips if len(blips) else [[9,0,1,1,0,0]]); _l.scope(w,h,fp(pol),F_(sweep%1),fp(b),len(b),fp(clu),clu.shape[0],fp(TH),TN,F_(tau),F_(gain),fp(o)); return o
def clutter(seed=3,n=1400,ground=.20):
    q=np.random.default_rng(seed); a=cv2.GaussianBlur(q.random((n,n)).astype(np.float32),(0,0),2.2); a=(a-a.mean())/a.std(); b=cv2.GaussianBlur(q.random((n,n)).astype(np.float32),(0,0),26); b=(b-b.mean())/b.std(); r=np.linspace(0,1,n,dtype=np.float32)[:,None]; g=np.exp(-(r/ground)**2)*1.5; m=np.clip(a*.5+b*.5-.55+g*1.3,0,1)*np.clip(g*1.1+.16*(b>.9),0,1); return np.ascontiguousarray((np.clip(m,0,1)*255).astype(np.uint8))
