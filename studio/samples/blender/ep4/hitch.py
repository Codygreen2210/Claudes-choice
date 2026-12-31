# pulling a stuck truck by the hitch ball -> /root/vt/ep4/hitch/dat/anim.*     python3 hitch.py [--cam|--fit]
# the stuck truck sits at the origin, nose toward -y.  His buddy's truck is ahead of it, its back end toward him
ST='hitch'; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep4/base.py').read()); WHO=['A','E','B']
TOTAL=VT+2.4; NF=int(round(TOTAL*30))
SECS=cuts_at(*[L0(i)-.10 for i in range(1,8)])      # hook up and go / it breaks / what a ball is for / the rubber band / the dad / where to hook / blanket and people / dig and pull
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]-1e-6: i-=1
    return i
S_=SECS+[TOTAL]; fr=lambda t:round(t*30)/30
T_BK=fr(wd(0,'so')-.05); T_DR=fr(wd(0,'drops')-.12); T_GO=fr(wd(0,'hits')-.10)
T_TI=wd(1,'tight'); T_BG=wd(1,'bang')
T_TR=fr(wd(2,'but')-.08); T_YK=fr(wd(2,'it')-.10)
T_SN=wd(3,'snaps'); T_WN=wd(3,'stuck')-.12
T_D2=fr(wd(4,'the')-.12); T_D3=fr(wd(4,'and',0)-.10)
T_H1=fr(wd(5,'hook',1)-.10); T_H2=fr(wd(5,'or')-.08)
T_PE=fr(wd(6,'and')-.10); T_PU=fr(wd(7,'and')-.10); T_EN=fr(wd(7,'beats')-.10)
SINK=-.25; HK=V(-.44,-2.86,.50)                      # his tow hook, on his own truck
RC=V(0,2.90,.52)                                    # the hole of the hitch on the buddy's truck
BM=V(0,.235,-.165)                                  # from that hole to the middle of the ball
TAUT=11.9; TM=lambda y,z=0.:Matrix.Translation((0,y,z))
HIT_=V(.36,-.60,1.60)                                # where the chunk meets the glass (his own truck's space)
def BY(t):
    """how far ahead the buddy's truck is (its middle)"""
    s=sec(t)
    if s==0: return K((0,30),(T_BK,17.5),(T_DR-.02,11.2),(T_DR,11.2),(T_GO,11.2),(S_[1],11.75))(t) if t>=T_BK else 60
    if s==1: return K((S_[1],11.75),(T_TI+.05,12.0),(T_BG,12.25),(T_BG+.2,12.9),(S_[2],13.5))(t)
    if s==2: return K((S_[2],11.9),(T_YK-.02,11.9),(T_YK,11.9),(T_YK+.7,11.95),(T_YK+1.15,12.25),(S_[3],12.2))(t)
    if s==3: return K((S_[3],11.95),(T_SN-.05,13.0),(T_SN+.4,13.6),(S_[4],14.4))(t)
    if s==4: return 15.4 if t>=T_D2 else 11.6
    if s==5: return 11.9
    if s==6: return 11.9
    return K((S_[7],11.9),(T_PU,11.9),(T_PU+.5,11.95),(T_EN,13.6),(TOTAL,19.5))(t)
def trk(t):
    s=sec(t); dy=0.; z=SINK; pt=0.; r=0.; j=0.
    if s==0: j=1. if t<T_BK else .5; pt=-1.2
    if s==1: dy=-.10*ss(T_TI,T_TI+.12,t); pt=-1.2+1.6*math.exp(-abs(t-T_TI-.1)/.12)-1.4*ss(T_TI,T_BG,t)*(1-ss(T_BG,T_BG+.2,t)); j=.4*(t<T_BG)
    if s==3: dy=-.12*ss(S_[3],T_SN,t)*(1-ss(T_SN,T_SN+.15,t)); pt=-1.6*ss(S_[3],T_SN,t)*(1-ss(T_SN,T_SN+.2,t))
    if s==7: q=BY(t)-11.95; dy=-max(0,q); z=lerp(SINK,0.,ss(.25,2.0,q)); pt=-2.6*ss(0,.5,q)*(1-ss(1.2,2.3,q)); j=.3*ss(.1,.4,q)
    return Matrix.Translation((.006*j*rnd(t,3,19),dy,z+.010*j*rnd(t,7,23)))@Matrix.Translation((0,0,.9))@Matrix.Rotation(b(pt),4,'X')@Matrix.Rotation(b(r+.5*j*rnd(t,5,17)),4,'Y')@Matrix.Translation((0,0,-.9))
def blu(t):
    s=sec(t); y=-BY(t); pt=0.
    if s==0: pt=-1.4*ss(T_GO,T_GO+.4,t)
    if s==1: pt=-1.4-1.8*ss(T_TI,T_TI+.1,t)*(1-ss(T_BG,T_BG+.12,t))+1.6*ss(T_BG,T_BG+.15,t)*(1-ss(T_BG+.2,T_BG+.7,t))
    if s==2: pt=-.8*ss(T_YK+.6,T_YK+1.1,t)
    if s==3: pt=-2.2*ss(S_[3],T_SN,t)*(1-ss(T_SN,T_SN+.15,t))
    if s==7: pt=-.7*ss(T_PU,T_PU+.5,t)
    return Matrix.Translation((0,y,0))@Matrix.Translation((0,0,.9))@Matrix.Rotation(b(pt),4,'X')@Matrix.Translation((0,0,-.9))
# ---------- the ball mount: on the truck, or flying
def fly(t,T0,T1,yaw=0.):
    a=blu(T0)@(RC); e=trk(T1)@HIT_-BM*.4; u=(t-T0)/(T1-T0); return a,e,u
def mount(t):
    s=sec(t); B0=blu(t)@Matrix.Translation(RC)
    if s==1 and t>=T_BG:
        a,e,u=fly(t,T_BG,S_[2]+.35); u=u**1.15; return Matrix.Translation(a.lerp(e,u)+V(.10*math.sin(u*3),0,.42*math.sin(math.pi*u)))@Matrix.Rotation(-5.2*u,4,'X')@Matrix.Rotation(1.3*u,4,'Z')
    if s==3 and t>=T_SN:
        a,e,u=fly(t,T_SN,T_WN)
        if u<1: return Matrix.Translation(a.lerp(e,u**1.1)+V(.10*math.sin(u*3),0,.42*math.sin(math.pi*u)))@Matrix.Rotation(-11.*u,4,'X')@Matrix.Rotation(1.8*u,4,'Z')
        return Matrix.Translation((0,0,-20))
    if s==4 and t>=T_D2: return Matrix.Translation((0,0,-20))
    if s==5 and t>=T_H2: q=ss(T_H2+.05,T_H2+.55,t); q2=ss(T_H2+.45,T_H2+.90,t); return B0@Matrix.Translation((-1.5*q2,.42*q,-.05*q2)) if q2<1 else Matrix.Translation((0,0,-20))
    if s>=6: return Matrix.Translation((1.75,-9.45,.030))@Matrix.Rotation(b(150),4,'Z')@Matrix.Rotation(b(84),4,'Y')@Matrix.Translation((0,0,.11)) if s==7 else Matrix.Translation((0,0,-20))
    return B0
ringin=lambda t:(1-ss(T_H2+.80,T_H2+1.55,t)) if sec(t)==5 else 0.
pinin=lambda t:(1-ss(T_H2+1.55,T_H2+2.0,t)) if sec(t)==5 else 0.
def strap(t):
    """two ends of the strap, how much it hangs, and how hot it is"""
    s=sec(t); B_=trk(t)@HK; M=mount(t); A=M@BM; sag=0.; hot=0.; on=1.
    if s==0:
        if t<T_DR: on=0.
        elif t<T_GO: A=loop(t); sag=.9
        else: sag=lerp(.55,.05,ss(T_GO,S_[1],t))
        if on: B_=V(-.44,-2.9,.26)
    elif s==1: sag=.05*(1-ss(S_[1],T_TI,t)) if t<T_BG else .10+.5*ss(T_BG,S_[2],t); hot=ss(T_TI,T_BG,t)*(1-ss(T_BG,T_BG+.1,t))
    elif s==2: on=1. if t>=T_YK else 0.; sag=.30*(1-ss(T_YK+.55,T_YK+.80,t)); hot=ss(T_YK+.8,T_YK+1.2,t)
    elif s==3: hot=ss(S_[3]+.3,T_SN-.1,t) if t<T_SN else 0; sag=0. if t<T_SN else .12+.5*ss(T_SN,T_WN,t); on=1. if t<T_WN else 0.
    elif s==4: on=1. if t<T_D2 else 0.; sag=.55
    elif s==5:
        if t<T_H1: sag=.5
        elif t<T_H2: A=V(-1.6,-9.,.75); sag=.35
        else: A=blu(t)@(RC+V(0,.235+.6*ringin(t),-.045)); on=ss(T_H2+2.1,T_H2+2.4,t); sag=.35
    elif s==6: A=blu(t)@(RC+V(0,.235,-.045)); sag=.10+.10*ss(L0(6)+1.0,L0(6)+1.3,t)
    else: A=blu(t)@(RC+V(0,.235,-.045)); sag=.18*(1-ss(T_PU,T_PU+.5,t))
    return A,B_,sag,hot,on
# ---------- him: at the wheel, his buddy squatting at the ball, and digging
def loop(t):
    """where the held end of the strap is while it goes over the ball"""
    b0=blu(T_DR)@(RC+BM); u=ss(T_DR+.10,T_DR+.75,t); return b0+V(.0,.045,.0)+V(.02,.16,.24)*(1-u)+V(0,0,.10*math.sin(math.pi*u))
QB=V(.0,-7.42,.50)
LP=Pole('loop',None,.05,.010); loopbar=lambda t:(loop(t)+V(-.05,.075,.03),loop(t)+V(.05,.075,.03))
SH=Pole('shovel',.06,.46,.016)
def shovel(t):
    q=max(0,t-S_[7]-.05); per=1.55; u=(q/per)%1; dg=ss(0,.30,u)*(1-ss(.36,.60,u)); up=ss(.36,.60,u)*(1-ss(.72,1.,u))
    H=V(1.22,-1.88,.10)+V(-.13,-.05,-.13)*dg+V(.30,-.05,.36)*up; B=V(1.99,-1.20,1.00)+V(-.07,-.06,-.06)*dg+V(.05,.02,.10)*up; return B,H,u
def st(t):
    s=sec(t); n=math.sin(t*1.7)
    if s==0 and T_DR<=t<T_GO: return dict(p=QB+V(.0,0,.004*n),yaw=0.,lean=22.+.8*n,hunch=20.,twist=-3.,look=-2,nod=16.,feet=[QB+V(.20,-.36,-.50+AN+.012),QB+V(-.12,.36,-.50+AN+.133)],fp=[0.,58.],knee=.2,kz=.1,knees=[V(.36,-8.6,1.0),V(-.10,-8.15,-.55)],fyaw=(8,0))
    if s==7 and t<T_PU:
        B,H,u=shovel(t); dg=ss(0,.30,u)*(1-ss(.36,.60,u)); d=stand(1.84,-.86,-6.,sp=.20,lean=22.+6*dg,hunch=17.+5*dg,twist=-4.,look=0.,nod=10.); d['p'].z-=.06+.03*dg; return d
    d=SIT(); j=math.exp(-(t-T_TI)/.3)*ss(T_TI-.02,T_TI+.08,t) if s==1 else 0; k=ss(T_BG+.15,T_BG+.6,t) if s==1 else 0
    d['lean']+=5*j-5*k; d['hunch']+=8*j+1.2*n-2*k+(4 if s==0 else 0); d['look']=K((0,0),(.8,-12),(2.,10),(S_[1],2),(T_BG,0),(S_[7],0),(T_PU,0),(T_EN,-14),(TOTAL,6))(t); d['nod']=K((0,4),(1.,-4),(2.,6),(S_[1],2),(T_BG,0),(T_BG+.4,-6),(S_[2],-4),(S_[7],2),(TOTAL,2))(t); return d
if not QUICK:
    fit_wheel(); SH.fit([S_[7]+.05+1.55*u for u in(0,.18,.32,.48,.62,.85)],st,shovel,dict(L=[(.45,.55,.0),(.70,.20,.10)],R=[(-.35,.70,.05),(-.55,.35,.0),(-.65,.10,.15),(-.50,.50,.30),(-.30,.80,.25)]))
    LP.fit([T_DR,T_DR+.2,T_DR+.4,T_DR+.55,T_DR+.75],st,loopbar,dict(R=[(-.80,.05,.20),(-.75,-.10,.30),(-.70,.15,.10)]))
def pose(t):
    d=st(t); W=torso(d); s=sec(t)
    if s==0 and T_DR<=t<T_GO:
        u=ss(T_DR+.85,T_DR+1.15,t); setq('R',LP.hold(W,*loopbar(t),d)['R']); kc=W@hd('lowerleg01.L'); setq('L',cand(W,'L',kc+V(-.01,.115,.104),V(.62,-7.0,.95),V(0,-.12,-1),V(-.18,-1,-.28),mix('flat','relaxed',.45))); return W
    if s==7 and t<T_PU: B,H,_=shovel(t); h=SH.hold(W,B,H,d); [setq(k,h[k]) for k in 'LR']; return W
    a=b(3*rnd(t,9,9)*(1 if s==0 and t<T_BK else .2)); setq('L',wheel(W,'L',a)); setq('R',wheel(W,'R',a)); return W
OUTC=lambda t:(sec(t)==0 and T_DR<=t<T_GO) or (sec(t)==7 and t<T_PU)
def POSE(t):
    W=pose(t); lids(max(blink(t),.9*math.exp(-abs(t-T_BG-.08)/.10) if sec(t)==1 else 0)); return W if OUTC(t) else trk(t)@W
CUTS=[T_BK,T_DR,T_GO,T_PU]
GROUND=lambda t:0. if OUTC(t) else None
SHOWN=lambda t:sec(t) in(0,1,7)
LOCALM=lambda t:None if OUTC(t) else trk(t).inverted()
def THINGS(t):
    if not OUTC(t): return CAB
    if sec(t)==7: return dict(fender=bx(.07,1.96,.66,(.95,-1.64,.52)),tire=cyl((.72,-1.72,.15),(.955,-1.72,.15),.40))
    return dict(bumper=bx(1.98,.18,.14,tuple(blu(t)@V(0,2.78,.55))),tail=bx(1.9,.06,.62,tuple(blu(t)@V(0,2.68,.82))))
SKIPHIT=lambda t,f,a:(f=='seatback' and a in('torso','hips'))
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__': TR=bake(POSE,NF)
if not FITS and __name__=='__main__': exec(open(BL+'ep4/hitch_cam.py').read())
