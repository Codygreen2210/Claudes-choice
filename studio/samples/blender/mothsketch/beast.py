# exec'd inside scene.py: the thing they said they saw. gray, no real head, big folding wings, two red eyes two inches wide and six apart. facing +y
FEA=vary(mat('fea',(.40,.40,.42),None,.85,.15),(.25,.25,.27),5,.35,.65); FE2=mat('fea2',(.52,.52,.54),None,.8,.2); FE3=mat('fea3',(.24,.24,.26),None,.85,.15); FOO=mat('foo',(.13,.12,.12),None,.7,.3); EYR=mat('eyr',(.45,.02,.01),(6,.30,.10),.2)
def ringm(S,n=40):      # S: (z, half width x, half depth y, y centre)
    V=[];
    for z,a,b,y in S:
        for j in range(n): t=6.2832*j/n; V.append((a*math.cos(t),y+b*math.sin(t),z))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(S)-1) for j in range(n)]+[tuple((len(S)-1)*n+j for j in range(n))]; return np.array(V),F
def rowsm(K,m=26):     # smooth profile through a few key rows
    K=np.array(K,float); s=np.linspace(0,1,len(K)); q=np.linspace(0,1,m); r=[]
    for c in range(K.shape[1]):
        d=np.gradient(K[:,c],s); i=np.clip(np.searchsorted(s,q)-1,0,len(K)-2); h=s[i+1]-s[i]; u=(q-s[i])/h; r.append((2*u**3-3*u**2+1)*K[i,c]+(u**3-2*u**2+u)*h*d[i]+(-2*u**3+3*u**2)*K[i+1,c]+(u**3-u**2)*h*d[i+1])
    return np.array(r).T
def cards(V,F,n,L,wd,lift,rng,down=(0,0,-1),sel=None):       # small overlapping feathers laid on a surface; returns verts, faces, source vertex per vert
    T=np.array([f[:3] for f in F]+[(f[0],f[2],f[3]) for f in F if len(f)>3 and f[3]>=0]); a,b,c=(V[T[:,i]] for i in range(3)); N=np.cross(b-a,c-a); A=np.linalg.norm(N,axis=1); N/=np.maximum(A,1e-9)[:,None]; C_=(a+b+c)/3; w=A.copy()
    if sel is not None: w=w*sel(C_)
    i=rng.choice(len(T),n,p=w/w.sum()); u=rng.random((n,2)); f=u.sum(1)>1; u[f]=1-u[f]; P=a[i]+(b-a)[i]*u[:,:1]+(c-a)[i]*u[:,1:]; m=N[i]; d=np.array(down,float)[None]+rng.normal(0,.13,(n,3)); d=d-m*(d*m).sum(1)[:,None]; d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; s=np.cross(d,m); l=(L*rng.uniform(.75,1.25,n))[:,None]; q=(wd*rng.uniform(.8,1.2,n))[:,None]; li=lift*rng.uniform(.5,1.4,n)[:,None]
    pts=[P-m*.004,P+d*l*.45+s*q+m*li*l*.5,P+d*l*.85+s*q*.7+m*li*l*.9,P+d*l+m*li*l,P+d*l*.85-s*q*.7+m*li*l*.9,P+d*l*.45-s*q+m*li*l*.5,P+d*l*.5+m*(li*l*.5+.35*q)]
    X=np.stack(pts,1).reshape(-1,3); B=np.arange(n)[:,None]*7; G=np.concatenate([B+np.array(t)[None] for t in((0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6))]); return X,[tuple(int(k) for k in g) for g in G],np.repeat(T[i,0],7)
class Wing:
    SB=[.44,.54,.42]
    def __init__(s,P,k):
        s.k=k; s.f=[]           # feathers: (bone, along, dir angle spread, dir angle fold, length, width, layer)
        for i in range(10): u=i/9; s.f.append((2,.10+.90*u,lerp(-82,-14,u**1.25),lerp(-91,-86,u),lerp(.72,.86,math.sin(u*2.4)),.062,0+.12*i))
        for i in range(13): u=i/12; s.f.append((1,.02+.96*u,lerp(-98,-86,u),lerp(-96,-91,u),lerp(.56,.68,u),.062,1.4+.05*i))
        for i in range(6): u=i/5; s.f.append((0,.12+.85*u,lerp(-104,-97,u),lerp(-94,-95,u),lerp(.34,.52,u),.062,2.2+.05*i))
        for r_,(ln,ly) in enumerate(((.40,2.6),(.26,3.5),(.15,4.3))):
            for b,n in((2,9),(1,13),(0,9)):
                for i in range(n): u=(i+.5*(r_%2))/n; s.f.append((b,.02+.97*u,{2:lerp(-86,-30,u**1.2),1:lerp(-97,-88,u),0:-100}[b],-92,ln*(1.1 if b==2 else 1.),.050-.006*r_,ly+.03*i))
        s.m=6; g=[]; 
        for q in range(len(s.f)):
            b=q*(s.m+1)*3
            for i in range(s.m):
                for j in(0,1): g.append((b+i*3+j,b+i*3+j+1,b+i*3+4+j,b+i*3+3+j))
        n0=len(s.f)*(s.m+1)*3; s.nb=8; s.rows=16; g+=[(n0+i*s.nb+j,n0+i*s.nb+(j+1)%s.nb,n0+(i+1)*s.nb+(j+1)%s.nb,n0+(i+1)*s.nb+j) for i in range(s.rows-1) for j in range(s.nb)]; s.n=n0+s.rows*s.nb; s.n0=n0
        s.o=mesh('wing',np.zeros((s.n,3)),g,[FEA,FE2,FE3],P=P,ix=2); rr=np.random.default_rng(3); mi=np.concatenate([np.repeat([int(rr.choice([2,0,1],p=(.62,.30,.08) if f[6]<1.3 else (.40,.42,.18) if f[6]<3 else (.25,.35,.40))) for f in s.f],s.m*2),np.zeros((s.rows-1)*s.nb)]).astype(np.int32); s.o.data.polygons.foreach_set('material_index',mi); s.o.data.update()
        s.a=np.array([f for f in s.f]); rr=np.random.default_rng(5+k); s.jit=rr.normal(0,1,(len(s.f),2))
    def set(s,S,fold,flap,lift=0.,bend=0.,cup=0.):       # S shoulder in body space. fold 0 open .. 1 shut; flap turns it about the body's long axis (+ forward), bend curls the tips
        A=s.a; f=fold; an=[math.radians(lerp(26+lift,-52,f)),math.radians(lerp(-4+lift*.8,99,min(1,f*1.02))),math.radians(lerp(-14+lift*.55,-93,f))]; ph=math.radians(lerp(flap,-13,ss(0,1,f))); J=[np.zeros(3)]
        ux=np.array([math.cos(ph),math.sin(ph),0.]); uz=np.array([0,0,1.]); nn=np.cross(uz,ux)          # nn points forward (+y) for an open wing
        dr=lambda a:ux*math.cos(a)+uz*math.sin(a)
        for l,a in zip(s.SB,an): J.append(J[-1]+dr(a)*l)
        J=np.array(J); b=A[:,0].astype(int); base=J[b]+(J[b+1]-J[b])*A[:,1:2]
        rel_=np.radians(np.where(b==2,np.degrees(an[2])+14,np.where(b==1,np.degrees(an[1])+4,np.degrees(an[0])-26))*(1-f)*.5); th=np.radians(A[:,2]*(1-f)+A[:,3]*f)+rel_+np.radians(s.jit[:,0]*1.2); L=A[:,4]*(1+.04*s.jit[:,1]); d=ux[None]*np.cos(th)[:,None]+uz[None]*np.sin(th)[:,None]; w=-ux[None]*np.sin(th)[:,None]+uz[None]*np.cos(th)[:,None]
        u=np.linspace(0,1,s.m+1); wp=A[:,5:6]*np.array([.35,.85,1.,1.,.95,.72,.10])[None]*(1+.12*f); off=(A[:,6]*.0065)[:,None]; tipb=(-bend*(u[None]**2)*L[:,None]*np.where(b==2,1.,.55)[:,None]); cu=-cup*.12*(u[None]**2)*L[:,None]
        V=np.zeros((len(A),s.m+1,3,3))
        for j,(sd,h) in enumerate(((-1,0.),(0,.010),(1,0.))): V[:,:,j]=base[:,None]+d[:,None]*(u[None]*L[:,None])[...,None]+w[:,None]*(sd*wp)[...,None]+nn[None,None]*((off-.012)+h+tipb+cu+sd*.004)[...,None]
        pts=[]
        for i in range(s.rows): q=i/(s.rows-1)*2.98; k0=int(q); pts.append((J[k0]+(J[k0+1]-J[k0])*(q-k0),lerp(.062,.018,(i/(s.rows-1))**.7)))
        T=[]
        for i,(p,r) in enumerate(pts):
            e=pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]; e/=np.linalg.norm(e)+1e-9; g=np.cross(e,nn); T+=[p+(g*math.cos(6.2832*j/s.nb)+nn*math.sin(6.2832*j/s.nb)*.75)*r for j in range(s.nb)]
        X=np.vstack([V.reshape(-1,3),np.array(T)]); X[:,0]*=s.k; X+=np.array(S); s.o.data.vertices.foreach_set('co',X.astype(np.float32).ravel()); s.o.data.update(); s.J=J
class Moth(Person):
    def __init__(s,x=0,y=0,yaw=0,sc_=1.):
        s.x,s.y,s.yaw,s.name=x,y,yaw,'moth'; d={k:v for k,v in np.load(TD+'/moth.npz').items()}; J={n:Vector(v) for n,v in zip(d['JN'],d['J'])}; s.J=J; s.root=emp(); hz=J['spine05']; s.hz=hz.z; s.hip=emp(s.root,hz); cz=Vector((0,-.01,hz.z+.12)); s.cz=cz; s.ch=emp(s.hip,cz-hz); NK=Vector((0,.0,1.70)); s.hd=emp(s.ch,NK-cz); s.leg=[];s.arm=[];s.ft=[];s.ha=[]
        for S in 'LR': l=emp(s.hip,J['upperleg01.'+S]-hz); n=emp(l,J['lowerleg01.'+S]-J['upperleg01.'+S]); f=emp(n,J['foot.'+S]-J['lowerleg01.'+S]); s.leg.append((l,n)); s.ft.append(f)
        s.segs=[s.hip,s.ch,s.hd,s.leg[0][0],s.leg[0][1],s.ft[0],s.leg[1][0],s.leg[1][1],s.ft[1]]; bpy.context.view_layer.update(); R0=np.linalg.inv(T4(s.root)); s.inv=[np.linalg.inv(R0@T4(e)) for e in s.segs]
        V=d['V0'].astype(np.float64); W=d['W'].astype(np.float64); F=[tuple(int(q) for q in f if q>=0) for f in d['F']]; gone=(W[:,2]+W[:,9:].sum(1))>.35; F=[f for f in F if not any(gone[q] for q in f)]; W=W[:,:9]; W/=np.maximum(W.sum(1,keepdims=True),1e-6)
        th=W[:,[3,4,6,7]].sum(1)>.5; lg=[(3,4,'L'),(6,7,'R')]              # a little thinner in the shin
        D=rowsm([(1.02,.185,.135,.0),(1.22,.205,.150,-.005),(1.42,.245,.165,-.005),(1.60,.268,.165,-.005),(1.74,.232,.155,.005),(1.86,.178,.145,.018),(1.95,.128,.118,.022),(2.005,.070,.070,.018),(2.018,.015,.015,.015)],34); s.D=D; DV,DF=ringm([tuple(r) for r in D]); DW=np.zeros((len(DV),9)); h=np.clip((DV[:,2]-1.62)/.18,0,1); h=h*h*(3-2*h); lo=np.clip((1.30-DV[:,2])/.25,0,1); DW[:,2]=h; DW[:,0]=(1-h)*lo; DW[:,1]=(1-h)*(1-lo)
        g=np.random.default_rng(11); BF=F; b0=len(V); VV=[V,DV]; WW=[W,DW]; FF=list(F)+[tuple(q+b0 for q in f) for f in DF]; mi=[4 if W[f[0],[5,8]].sum()>.5 else 0 for f in F]+[0]*len(DF); n=b0+len(DV)
        for (v,f,w_,N,L,wd,lf,se) in((V,BF,W,3600,.085,.022,.20,lambda c:((c[:,2]>.13)&(c[:,2]<1.12)).astype(float)),(DV,DF,DW,5200,.095,.024,.24,lambda c:(c[:,2]<1.99).astype(float)*(1+1.2*(c[:,2]>1.6)))):
            X,G,sr=cards(v,f,N,L,wd,lf,g,sel=se); VV.append(X); WW.append(w_[sr]); FF+=[tuple(q+n for q in t) for t in G]; m_=g.choice([0,1,3],N,p=[.52,.30,.18]); m6=np.tile(m_,6); mi+=[int(q) for q in m6]; n+=len(X)
        s.V=np.vstack(VV); s.W=np.vstack(WW); s.F=FF; s.o=mesh('moth',s.V,FF,[FEA,FE2,FE3,FE3,FOO],ix=2); s.o.data.polygons.foreach_set('material_index',np.array(mi,np.int32)); s.o.data.update()
        s.ez=1.845; r=D[np.argmin(abs(D[:,0]-s.ez))]; ex=.0762; ey=r[3]+r[2]*math.sqrt(1-(ex/r[1])**2); s.eyes=[]; 
        for k in(-1,1):
            nrm=Vector((k*ex/r[1]**2,(ey-r[3])/r[2]**2,0)).normalized(); p=Vector((k*ex,ey,s.ez))+nrm*.012-NK; rg=ball(s.hd,p-nrm*.012,.040,FOO,ix=2); rg.rotation_euler=nrm.to_track_quat('Z','Y').to_euler(); rg.scale=(1,1,.35); e=ball(s.hd,p,.0265,EYR,ix=2); e.rotation_euler=rg.rotation_euler; e.scale=(1,1,.45); s.eyes.append((e,Vector(p)))
        s.wing=[Wing(s.ch,k) for k in(-1,1)]; s.k=sc_; s.root.scale=(sc_,)*3; s.move()
    def eyew(s): bpy.context.view_layer.update(); return [s.hd.matrix_world@p for _,p in s.eyes]
    def move(s,p=None,ph=0.,amp=0.,lean=0.,look=0.,tilt=0.,fold=1.,flap=0.,lift=0.,bend=0.,cup=0.,air=0.,pitch=0.,roll=0.,yaw=None,t=0.,z0=0.,crouch=0.,trail=0.):
        """on the ground: p is None or (x,y). in the air: p is where the hips are, pitch leans it forward to lie flat"""
        if yaw is not None: s.yaw=yaw
        w=math.sin(ph); s.hip.location=(.03*w*amp,0,s.hz-.010-.028*amp+.020*abs(math.cos(ph))*amp-.42*crouch); s.hip.rotation_euler=(-lean*.4-.30*crouch,-.07*w*amp,.09*w*amp); s.ch.rotation_euler=(-lean*.7-.04*amp+.012*math.sin(t*2)-.25*crouch,.06*w*amp,-.10*w*amp); s.hd.rotation_euler=(lean*.8+tilt+.45*crouch,0,look)
        for (h,n),f,k in zip(s.leg,s.ft,(1,-1)):
            q=k*w; th=.46*q*amp+.03*amp+1.05*crouch; kn=-(max(0,-math.cos(ph)*k)**1.3+.10)*amp-1.45*crouch-.03; h.rotation_euler=(th-.10*trail+.03*trail*math.sin(t*3+k),-k*.03,0); n.rotation_euler=(kn-.30*trail,0,0); f.rotation_euler=(-(th+kn)*(1-.55*max(0,-math.cos(ph)*k)*amp)*(1-trail)-1.15*trail+(.70*crouch*0),0,0)
        R=Matrix.Rotation(s.yaw,4,'Z')@Matrix.Rotation(roll,4,'Y')@Matrix.Rotation(-pitch,4,'X'); H_=s.hip.location.copy() if False else Vector((0,0,s.hz))
        if air: s.root.matrix_world=Matrix.Translation(Vector(p))@R@Matrix.Scale(s.k,4)@Matrix.Translation(-H_)
        else: x,y=(p[0],p[1]) if p is not None else (s.x,s.y); s.root.matrix_world=Matrix.Translation(Vector((x,y,z0)))@R@Matrix.Scale(s.k,4)
        for wg in s.wing: wg.set((wg.k*lerp(.200,.075,ss(0,1,fold)),lerp(-.075,-.165,ss(0,1,fold)),1.585-s.cz.z),fold,flap,lift,bend,cup)
        bpy.context.view_layer.update(); M=np.array([T4(e)@i for e,i in zip(s.segs,s.inv)]); X=np.einsum('vs,sij->vij',s.W,M[:,:3,:4]); P=np.einsum('vij,vj->vi',X[:,:,:3],s.V)+X[:,:,3]; s.P=P; s.o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.o.data.update()
    def glow(s,v=1.):             # the two eyes: drawn as red discs while they face us
        f=(s.hd.matrix_world.to_3x3()@Vector((0,1,0))).normalized(); return [(*e,.0265*s.k,v*clampf(((co.location-e).normalized().dot(f)-.02)*3)) for e in s.eyew()]
