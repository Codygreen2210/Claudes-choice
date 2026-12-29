# the coaster story: track, train, the rider's performance, rescue, camera -> dat/anim.json|bin.   python3 coaster.py [--cam|--fit]
import os; EP='EP' in os.environ     # EP=1: the episode's ending (56.6 s on), he stays in the bucket until the skydive
OUT='/root/vt/fall/coasterep/' if EP else '/root/vt/fall/coaster/'; BLEND='/root/vt/brk/man.blend'; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/core.py').read())
QUICK='--cam' in sys.argv; FITS='--fit' in sys.argv; TOTAL=63.4 if EP else json.load(open(OUT+'times.json'))['total']; NF=int(round(TOTAL*30)); hands_on('skin'); b=math.radians
# ---------- track: y,z curve from its bend; x slides across so the way out misses the way in
ds=.02; TP=[]; r_=lambda f:6.15+7.4*((1+math.cos(f))/2)**1.35
def run(y,z,f,n,k):                                             # n metres with bend k(i) per metre
    out=[]
    for i in range(int(n/ds)): f+=k*ds if not callable(k) else k(f)*ds; y-=math.cos(f)*ds; z+=math.sin(f)*ds; out.append((y,z,f))
    return out,y,z,f
seg=[]; y,z,f=62.,27.5,0.
for n,k in((8,0),(15.7,-1/20),(17,0),(15.7,1/20),(9,0)): o,y,z,f=run(y,z,f,n,k); seg+=o
z0=z; f=0.; S0=len(seg); L_=[]
while f<2*math.pi: f+=ds/r_(f); y-=math.cos(f)*ds; z+=math.sin(f)*ds; L_.append((y,z,f))
seg+=L_; S1=len(seg); f=0.
for n,k in((9,0),(12,1/24),(8,0),(24,-1/24),(8,0),(12,1/24),(30,0)): o,y,z,f=run(y,z,f,n,k); seg+=o
P=np.array(seg); P[:,1]+=2.4-z0; top=S0+int(np.argmax([q[1] for q in L_])); P[:,0]-=P[top,0]; ST=np.arange(len(P))*ds; print('loop top',P[top,1].round(1),'m =',round(P[top,1]*3.281),'ft  bottom',P[S0,1].round(2),'track',round(ST[-1]))
XO=lambda f,i:np.interp(i,[S0,S0+len(L_)*.12,S1-len(L_)*.12,S1],[-1.25,-1.10,1.10,1.25])
Xs=np.array([XO(0,i) for i in range(len(P))]); from scipy.ndimage import gaussian_filter1d; Xs=gaussian_filter1d(Xs,120)
def at_s(s): i=min(len(P)-2,max(0,s/ds)); j=int(i); w=i-j; q=P[j]*(1-w)+P[j+1]*w; return np.array([Xs[j]*(1-w)+Xs[j+1]*w,q[0],q[1]]),(P[j,2]*(1-w)+P[j+1,2]*w if abs(P[j,2]-P[j+1,2])<1 else P[j,2])
def track(s): p,f=at_s(s); T=Vector((0,-math.cos(f),math.sin(f))); U=Vector((0,math.sin(f),math.cos(f))); X=Vector((1,0,0)); M=Matrix((X,-T,U)).transposed().to_4x4(); M.translation=Vector(p); return M
ST0=ST[top]; T_STOP=3.18; DS_=K((0,24.5),(.55,17.4),(1.1,11.4),(1.7,6.4),(2.3,2.9),(2.8,1.0),(3.10,.24),(T_STOP,.13),(3.30,.02),(3.50,.09),(3.75,-.01),(4.0,.03),(4.3,0),(70,0)); CAR=2.62; HC_=2; SX,SY=.36,-.62; SEAT_Z=.04
sh=lambda t:ST0-DS_(t); carM=lambda i,t:track(sh(t)+(HC_-i)*CAR)
LIFT=K((0,0),(2.6,.0),(3.2,.012),(3.7,.040),(49.6,.040),(60,.040)); seatM=lambda t:carM(HC_,t)@Matrix.Translation((SX,SY,SEAT_Z))
# ---------- body
PV=Vector(Z['r_pivot']); HB=Vector(Z['r_handle']); T_OPEN=49.62; T_OUT=50.02; T_BACK=99. if EP else 57.05
opn=K((0,0),(T_OPEN,0),(T_OPEN+.50,128),(T_OPEN+.68,123),(T_OPEN+.85,126),(T_BACK-.05,126),(T_BACK,0),(170,0)); push=lambda t:math.sin(max(0,t-41.05)*9.5)*ss(41.0,41.2,t)*(1-ss(42.2,42.5,t)); barM=lambda t:Matrix.Translation(PV)@Matrix.Rotation(-b(opn(t)+1.7*max(0,push(t))),4,'X')
out=lambda t:ss(T_OUT,T_OUT+1.35,t) if t<T_BACK else 0.
def body(t):
    reset(); o=out(t); br=K((0,0),(43.6,0),(44.2,1),(45.3,1),(46.5,.4),(60,.4))(t); breath=math.sin(t*(2.2 if br>.3 else 3.8))*(1.2+1.6*br); lk=K((0,0),(1.6,-6),(2.6,4),(3.6,0),(4.3,30),(5.0,-26),(6.2,-18),(7.4,0),(9,0),(36,0),(38,4),(40.8,0),(41.2,0),(42.4,-14),(43.2,0),(46,-24),(48,-20),(49.2,10),(50.4,20),(51.6,30),(T_BACK-.1,30),(T_BACK,0),(T_BACK+1.15,10),(T_BACK+3.75,0),(T_BACK+13,0))(t); dn=K((0,10),(2.4,4),(3.05,2),(3.35,26),(3.8,-8),(4.6,0),(5.4,-12),(7.4,14),(9,8),(36,6),(41.0,16),(42.6,18),(43.4,4),(45.5,-6),(48,2),(50,0),(51.2,3),(T_BACK-.1,0),(T_BACK,6),(T_BACK+13,6))(t); hunch=K((0,4),(3.0,2),(3.3,13),(3.8,2),(9,2),(41.0,5),(42.4,4),(43.4,1),(49.6,3),(50.2,22),(50.9,24),(51.5,4),(T_BACK-.1,4),(T_BACK,2),(T_BACK+13,2))(t)
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b((hunch+breath*.5+7*push(t))*w_)); rx(n,(0,0,1),b(lk*.10*w_))
    rx('neck01',(0,0,1),b(lk*.35)); rx('head',(0,0,1),b(lk*.60+1.5*rnd(t,3,1.3))); rx('neck01',(1,0,0),b(dn*.4)); rx('head',(1,0,0),b(dn*.6+1.2*rnd(t,8,1.6)))
def legs(t):
    o=out(t); hang=ss(3.2,4.0,t)
    for s,k in((1,'L'),(-1,'R')):
        a=Vector((.125*s,-.405,.385)).lerp(Vector((.135*s+.012*rnd(t,s,1.3),-.440+.03*rnd(t,s*3,1.5),.445+.018*rnd(t,s*5,1.7))),hang); c=Vector((.12*s,-.30,.52)) if o<.5 else Vector((.13*s,-.03,.092)); m=Vector((.13*s,-.34,.50)); p=a.lerp(m,min(1,o*2.4)).lerp(Vector((.13*s,-.03,.092)),ss(.42,.95,o)); limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,p,Vector((.20*s,-1.6,1.15)).lerp(Vector((.2*s,-1.3,.55)),ss(.4,1,o)))
        w=1-ss(.6,1,o); rx('foot.'+k,(1,0,0),b(12*hang*(1-o)))
# ---------- hands: fitted once on the handles, then locked there
PoL,PoR=Vector((.72,.25,.85)),Vector((-.72,.25,.85)); body(10.); legs(10.); REL={};SH_={}; hz=Vector((0,0,1)); LFT=Vector((0,0,-LIFT(10.)))
for s,k,po in((1,'L',PoL),(-1,'R',PoR)): c=Vector((HB.x*s,HB.y,HB.z))+LFT; _,SH_[k],_=hold_bar(k,c,hz,.0125,Vector((-1*s,.10,0)),Vector((-.15*s,-1,0)),po,h=.05,start='fist'); REL[k]=hold_bar.rel
_x=hz; _z=Vector((0,1,0)); _y=_z.cross(_x).normalized(); _z=_x.cross(_y); HF=Matrix((_x,_y,_z)).transposed().to_4x4()
def handleF(s,t): F=(Matrix.Translation((0,0,-LIFT(t)))@barM(t)@Matrix.Translation(-PV)@Matrix.Translation((HB.x*s,HB.y,HB.z))); return F@HF
STR=Vector((0,-.375,1.195)); _,SHS_L,_=hold_bar('L',STR+Vector((0,0,.055)),hz,.013,Vector((-1,.05,0)),Vector((0,-1,.1)),PoL,h=.3,start='fist'); RSL=hold_bar.rel; _,SHS_R,_=hold_bar('R',STR+Vector((0,0,-.055)),hz,.013,Vector((1,.05,0)),Vector((0,-1,.1)),PoR,h=.3,start='fist'); RSR=hold_bar.rel
bl3=lambda a,c,w_:tuple(x+(y-x)*w_ for x,y in zip(a,c)); HANDS={}
def blend_hand(k,A,B_,w):                                         # A,B: (wrist, angles, shape, elbow); arcs between
    if w<=0: q=A
    elif w>=1: q=B_
    else: q=(A[0].lerp(B_[0],w),bl3(A[1],B_[1],w),mix(A[2],B_[2],w),A[3].lerp(B_[3],w))
    arm(k,q[0],q[3]); set_hand(k,*q[1],q[2]); return q
STRt=lambda t:STR+Vector((0,-.06*(1-ss(T_OPEN+.3,T_OPEN+.6,t)),0))
def pose(t):
    body(t); legs(t); L0=Vector((0,0,-LIFT(t)))
    for s,k,po in((1,'L',PoL),(-1,'R',PoR)):
        tq=min(t,T_OPEN-.02) if t<T_BACK else t; T0,tb,ov=lock(k,handleF(s,tq),REL[k],po,SH_[k]); H=(T0.copy(),tb,SH_[k],po); ovs=ov
        # dangling: down for the world is up for him
        T1=Vector((.44*s+.03*rnd(t,s*2,1.1),-.30+.06*rnd(t,s*4,1.3),1.78+.03*rnd(t,s,1.2))); pd=Vector((1.0*s,-.10,1.55)); a1,_=aim(k,T1,pd,Vector((-.5*s,-.75,-.1)),Vector((.05*s,-.25,1)),None); DG=(T1,a1,mix('relaxed','loose',.5),pd)
        # pushing on the low pad
        T2=(barM(t)@(Vector((.137*s,-.206,1.184))-PV))+L0; pp=Vector((.75*s,.15,.80)); a2,_=aim(k,T2,pp,Vector((0,-.55,-1)),Vector((.05*s,-1,.10)),None); PU=(T2,a2,mix('flat','cup',.35),pp)
        w=ss(4.15,4.85,t)*(1-ss(7.0,7.8,t)) if k=='L' else 0.; op=mix(SH_[k],'loose',1)
        if w>0: q=blend_hand(k,(H[0],H[1],mix(SH_[k],'loose',min(1,w*5)),po),DG,w)
        elif False: w=ss(40.45,40.95,t)*(1-ss(42.6,43.25,t)); q=blend_hand(k,(H[0]+Vector((0,.05*math.sin(math.pi*w),0)),H[1],mix(SH_[k],'loose',min(1,w*4)),po),PU,w)
        elif T_OPEN-.16<t<T_BACK:
            w=ss(T_OPEN-.15,T_OPEN+.42,t); F=Matrix.Translation(STRt(t)+Vector((0,0,.066*s)))@HF; Ts,ts,o2=lock(k,F,RSL if s>0 else RSR,po,SHS_L if s>0 else SHS_R); SS=(Ts.copy(),ts,SHS_L if s>0 else SHS_R,po); lt=ss(51.55,52.1,t); st=(Vector((.30*s,-.08,.87)),(12,4,0),mix('relaxed','relaxed',0),Vector((.55*s,.7,1.1)))
            q=blend_hand(k,(H[0]+Vector((.03*s,-.10,0))*math.sin(math.pi*w),H[1],mix(SH_[k],'loose',min(1,w*4)),po),(SS[0]+Vector((.03*s,-.09,0))*math.sin(math.pi*w),SS[1],mix('loose',SS[2],max(0,w*4-3)),po),w) if lt<=0 else blend_hand(k,SS,st,lt)
        else: arm(k,H[0],H[3]); set_hand(k,*H[1],H[2]); q=H
        HANDS[(k,round(t,3))]=(q[1],ovs)
# ---------- where he is: seat, then down on the strap and over onto his feet
CG=Vector((0,-.02,.95)); BK=lambda:Vector(seatM(60.).translation)+Vector((.42,.62,0)); BZ=16.75
def World(t):
    S_=seatM(t)@Matrix.Translation((0,0,LIFT(t)))
    if t<T_OUT or t>=T_BACK: return S_
    g=t-T_OUT; c0=S_@CG; e=BK(); c1=Vector((e.x-.30,e.y-.14,BZ+.972)); u=sm(.10,1.55,g); a=c0.lerp(c1,1); mv=sm(.27,1.12,g); p=Vector((lerp(c0.x,c1.x,mv),lerp(c0.y,c1.y,mv),K((0,c0.z),(.55,c0.z-1.28),(1.05,c0.z-1.62),(1.56,c1.z))(g))); q0=S_.to_quaternion(); an=-math.pi*sm(.42,1.28,g); R=Matrix.Rotation(an,4,'X'); q=R.to_quaternion()@q0; yw=Matrix.Rotation(b(0),4,'Z'); return Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-CG)
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__':
    A=dict(skin=[],M_bar=[],M_seat=[],cars=[]); t0=time.time()
    for i in range(NF):
        t=i/30; pose(t); W=World(t); A['skin'].append(skinW(W)[:,:3].reshape(-1)); A['M_bar'].append(F2(seatM(t)@barM(t))); A['M_seat'].append(F2(seatM(t))); A['cars'].append(np.concatenate([F2(carM(j,t)) for j in range(6)]))
    TR={k:np.array(v_,np.float32) for k,v_ in A.items()}; np.savez(OUT+'dat/raw.npz',**TR); print('baked',round(time.time()-t0,1),'s')
if not FITS and __name__=='__main__': exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/coaster_cam.py').read())
