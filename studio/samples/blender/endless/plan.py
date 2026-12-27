# finds a clear way in for every block: tries paths until none comes near another block, the core, or shows up inside the frame out of nowhere
import numpy as np, json, math, chor as C
rng=np.random.default_rng(11); HB=.492; HF=.60          # half size at rest / in flight with its dials out
def corners(x,R,h): s=np.array([(a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)])*h; return x+s@R.T
def gap(x1,R1,h1,x2,R2,h2):                           # separating axis: positive = that far apart.  h = half sizes, or (half sizes, centre offset) when dials stand out on one side
    if isinstance(h1,tuple): x1=x1+R1@h1[1]; h1=h1[0]
    if isinstance(h2,tuple): x2=x2+R2@h2[1]; h2=h2[0]
    h1=np.ones(3)*h1; h2=np.ones(3)*h2; X=np.cross(R1.T[:,None],R2.T[None]).reshape(9,3); n=np.linalg.norm(X,axis=1); A=np.vstack([R1.T,R2.T,X[n>1e-4]/n[n>1e-4,None]]); return (np.abs(A@(x2-x1))-np.abs(A@R1)@h1-np.abs(A@R2)@h2).max()
def gp(x,R,h,y,Q,k):                                # lined-up blocks may slide past each other with the machine's own .016 gap
    g=gap(x,R,h,y,Q,k); return .05 if g>.012 and abs(R-np.eye(3)).max()<1e-6 and abs(Q-np.eye(3)).max()<1e-6 else g
def seen(x,tau,m=1.0):                                # inside the picture? (half frame 2.55 x 4.5 at the middle, camera 17 away)
    s=C.scale(tau); w=C.Rz(C.SPIN*tau)@x*s; c=C.CDIR; r=np.cross([0,0,1],c); r/=np.linalg.norm(r); u=np.cross(c,r); dep=17-w@c; k=17/max(dep,.1); rad=.9*s; return dep>0 and abs(w@r)*k<2.55+rad*k*m and abs(w@u)*k<4.5+rad*k*m
def half(i,tau):
    H=np.array([[HB+.105*C.face_out(i,a,sg,tau) for sg in(-1,1)] for a in range(3)]); return H.mean(1),(H[:,1]-H[:,0])/2
def tryit(i,p,done):
    d=C.DT[i]; t0=C.born(i,p); 
    if seen(C.fly(i,t0,p)[0],t0,1.03): return -1.5
    worst=9; lk=d-C.HOVER-C.SNAP
    for tau in np.arange(t0,d-1e-6,1/60):
        x,R=C.fly(i,tau,p); h=half(i,tau); s=C.scale(tau); w=C.Rz(C.SPIN*tau)@x*s
        if 17-w@C.CDIR<3.2+.9*s: return -1            # never into the lens
        near=tau>lk-.02
        if not near:
            if np.linalg.norm(x)<3.2: worst=min(worst,gap(x,R,h,np.zeros(3),np.eye(3),.5 if tau>-8.9 else .72))
            for j,q in done:
                if tau<C.born(j,q): continue
                y,Q=C.fly(j,tau,q)
                if np.linalg.norm(x-y)<2.3: worst=min(worst,gp(x,R,h,y,Q,half(j,tau)))
                if worst<.03: return worst
        else:                                         # sliding in: it only has to miss blocks still in the air
            for j,q in done:
                if C.born(j,q)<tau<C.DT[j]:
                    y,Q=C.fly(j,tau,q)
                    if np.linalg.norm(x-y)<2.3: worst=min(worst,gp(x,R,h,y,Q,half(j,tau)))
            if worst<.03: return worst
    return worst
def search(i,done,n):
    d=C.DT[i]; h=np.array(C.CELLS[i],float); c=C.Rz(-C.SPIN*d)@C.CDIR
    for k in range(n):
        ax=[a for a in range(3) if h[a]]; w=np.array([1.05-abs(c[a]) for a in ax]); a=ax[int(rng.choice(len(ax),p=w/w.sum()))]; A=np.zeros(3); A[a]=h[a]
        v=h+rng.normal(0,.55,3)+A*.8; v-=c*(v@c)*(1. if v@c>0 else .75); v/=np.linalg.norm(v)
        if v@A<.15 : continue
        t=rng.normal(size=3); p=dict(ax=A.tolist(),dir=v.tolist(),L=float(rng.uniform(3.6,5.4)),T=float(rng.uniform(1.9,2.7)),sw=float(rng.uniform(-.9,.9)),tax=(t/np.linalg.norm(t)).tolist(),ta=float(rng.uniform(1.2,2.9)))
        g=tryit(i,p,done)
        if g>=.04: return p,k+1,g
    return None,n,0
done=[]; back=1
while len(done)<26:                                   # if a block finds no way in, take the last few back out and choose again
    i=C.ORD[len(done)]; p,k,g=search(i,done,220)
    if p is None: n=min(len(done),1+int(rng.integers(0,1+back))); back=min(back+.5,6); done=done[:len(done)-n]; print('  back',n,flush=True); continue
    done.append((i,p)); back=max(1,back-.2); print(len(done),C.CELLS[i],'locks',round(C.DT[i],2),'tries',k,'clearance',round(float(g),3),flush=True)
json.dump({str(i):p for i,p in done},open('paths.json','w'),indent=0); print('saved')
