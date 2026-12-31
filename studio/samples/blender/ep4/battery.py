# jump-starting a dead battery -> /root/vt/ep4/battery/dat/anim.*     python3 battery.py [--cam|--fit]
# his dead truck at the origin, nose toward -y, hood up; the good truck parked beside it at x = GX.  He stands at the front, facing +y
ST='battery'; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep4/base.py').read()); WHO=[]
TOTAL=VT+1.6; NF=int(round(TOTAL*30))
SECS=cuts_at(*[L0(i)-.10 for i in range(1,8)])      # one clamp left / it blows / inside / the spark / the car writer / the right order / frozen, eyes / eyebrows
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]-1e-6: i-=1
    return i
S_=SECS+[TOTAL]; fr=lambda t:round(t*30)/30; e_=1/30
GX=-2.55; BP=V(.58,-2.36,.98); PO=BP+V(.095,.045,.012); NE=BP+V(-.095,.045,.012); GO=PO+V(GX,0,0); GN=NE+V(GX,0,0); MET=V(.02,-1.90,1.055)
T_C1=fr(wd(0,'your')-.05); T_C2=fr(wd(0,'with')-.12)
T_TO=wd(1,'battery')-.02; T_B=fr(wd(1,'blow')-.02); T_XT=fr(T_B+.22)
T_HI=fr(wd(2,'the',0)-.10) if 'the' in LJ[2] else 0; T_LK=fr(wd(2,'it',2)-.08) if sum(x.lower().strip('.,')=='it' for x in LJ[2])>2 else fr(wd(2,'leaks')-.25)
T_FI=wd(3,'loop')-.10; T_MA=fr(wd(3,'and')-.08); T_S3=wd(3,'spark',1)
T_B2=wd(4,'shotgun')-.06; T_PC=fr(wd(4,'threw')-.12)
CLT=[wd(5,'red',0),wd(5,'red',1),wd(5,'black',0),wd(5,'black',1)]; T_ON4=wd(5,'metal')+.10; T_ST=fr(wd(5,'it')-.10)
T_EY=fr(wd(6,'and',0)-.10); T_RN=wd(6,'run')
# ---------- the clamp in his hand: jaws (tip) and the top of the handles
def clampP(t):
    s=sec(t); far=V(.70,-2.50,1.16); top=NE+V(0,0,.030)
    if s==0: w=.12*math.sin(t*1.7); J=far+V(.02*math.sin(t*2.1),.03*math.sin(t*1.3),.02*math.sin(t*1.9)); u=0.
    elif s==1: u=ss(S_[1]+.15,T_TO,t); J=far.lerp(top,u)+V(0,0,.05*math.sin(math.pi*u))
    elif s==4: u=ss(S_[4]+.4,T_B2-.15,t); J=far.lerp(top,u)+V(0,0,.05*math.sin(math.pi*u))
    else: J=far; u=0.
    ax=V(-.06,-.46-.04*(1-u),.92).normalized(); return J+ax*.165,J,u
CLP=Pole('clamp',None,.055,.021)
TB=lambda t:T_B if sec(t)==1 else T_B2
def leanp(t):
    n=math.sin(t*1.8); return stand(.46,-3.16,180.,sp=.15,lean=17.+.6*n,hunch=20.+n,twist=2.,look=3+3*math.sin(t*.9),nod=15.)
def st(t):
    s=sec(t); a=leanp(t)
    if s==7: n=math.sin(t*1.7); return stand(.30,-3.25,24.,sp=.13,lean=1.+.4*n,hunch=5+n,look=K((S_[7],-20),(S_[7]+.8,-6),(TOTAL,2))(t),nod=K((S_[7],6),(TOTAL,-1))(t))
    if s in(1,4) and t>TB(t):
        u=t-TB(t); w=ss(0,.34,u); q=stand(.46,-3.62,180.,sp=.15,lean=-13.+5*ss(.4,1.2,u),hunch=12.,twist=10.,look=24.*ss(0,.25,u)-10*ss(.7,1.4,u),nod=20.); r=dict(a); 
        for k in('lean','hunch','twist','look','nod','knee','kz'): r[k]=lerp(a[k],q[k],w)
        r['p']=a['p'].lerp(q['p'],w)+V(0,0,-.05*math.sin(math.pi*w)); sR=ss(.02,.30,u); sL=ss(.24,.58,u); r['feet']=[a['feet'][0].lerp(q['feet'][0],sL)+V(0,0,.09*math.sin(math.pi*sL)),a['feet'][1].lerp(q['feet'][1],sR)+V(0,0,.09*math.sin(math.pi*sR))]; return r
    return a
SHP_PT=dict(f=[(12,18,10),(56,74,36),(66,82,42),(70,84,44)],sp=.35,th=(.46,.70,.52),tb=(26,34))
BRW=np.array(SKZ['V_brow']); BRW=BRW[BRW[:,0]<-.02].mean(0)
def tipat(k,W,tip,pole,palm,fing,shape,it=5):
    I=W.inverted(); T_=tip-V(*fing).normalized()*.17; sh=mix(shape,shape,0)
    for _ in range(it): hw(W,k,T_,pole,V(*palm),V(*fing),sh); T_=T_+(tip-W@tl('finger2-3.'+k))
    a_,_=hw(W,k,T_,pole,V(*palm),V(*fing),None); return (I@T_,a_,sh,I@pole)
if not QUICK:
    q0=S_[1]+.15; CLP.fit([S_[1],q0+.35*(T_TO-q0),q0+.7*(T_TO-q0),T_TO,T_TO],st,clampP,dict(R=[(.75,-.35,.55),(.65,-.45,.62),(.80,-.20,.60),(.60,-.30,.45)]))
SH_=[None]; _r0={}
def restL(W,t): return cand(W,'L',V(.20,-2.665,1.205),V(-.30,-3.55,1.05),V(0,0,-1),V(.10,1,-.05),mix('flat','relaxed',.35))
def armsup(W,t):
    n=math.sin(t*9)*.01; f=lambda sg,k:loc(k,V(sg*.17,-.34+n,1.52+.02*sg),V(sg*.72,.05,1.02),V(-sg*.12,-1,.10),V(-sg*.30,.02,1),mix('brace','relaxed',.35)); return f(1,'L'),f(-1,'R')
def pose(t):
    d=st(t); W=torso(d); s=sec(t); hL,hR=hang('L',t*1.1),hang('R',t*1.3+1); SH_[0]=None
    if s in(0,1,4):
        if s==0 or t<=TB(t): B,J,u=clampP(t); h=CLP.hold(W,B,J,d); setq('R',h['R']); setq('L',restL(W,t)); return W
        tb_=TB(t); u=t-tb_; 
        if (s,'q') not in _r0: d0=st(tb_); W0=torso(d0); B,J,_=clampP(tb_); _r0[(s,'q')]=(restL(W0,tb_),CLP.hold(W0,B,J,d0)['R']); torso(d)
        a,c=_r0[(s,'q')]; uL,uR=armsup(W,t); w=ss(.0,.36,u); setq('L',bl(a,uL,w,V(.05,-.05,0))); setq('R',bl(c,uR,w,V(-.05,-.05,0))); return W
    if s==7:
        H=gm('head')@REST_['head'].inverted(); tip=W@(H@V(BRW[0]-.004,BRW[1]-.012,BRW[2]+.013)); q=tipat('R',W,tip+(W.to_3x3()@V(-.012*math.sin(t*5)*ss(S_[7]+1.2,S_[7]+1.5,t),0,0)),W@V(-.62,-.30,1.05),tuple(W.to_3x3()@V(.55,.75,-.30)),tuple(W.to_3x3()@V(.45,.10,.88)),SHP_PT); w=ss(S_[7]+.55,S_[7]+1.2,t); hR=bl(hR,q,w,V(-.05,-.10,0))
    setq('L',hL); setq('R',hR); return W
def POSE(t):
    W=pose(t); s=sec(t); lids(max(blink(t),1.*ss(TB(t),TB(t)+.06,t)*(1-ss(TB(t)+.9,TB(t)+1.2,t)) if s in(1,4) else 0)); return W
GROUND=lambda t:0. if sec(t) in(0,1,4,7) else None
SHOWN=lambda t:sec(t) in(0,1,4,7)
def THINGS(t): return dict(nose=bx(1.92,.10,.62,(0,-2.62,.82)),bumper=bx(2.0,.16,.20,(0,-2.74,.53)),batt=bx(.27,.18,.18,tuple(BP+V(0,0,-.10))),hood=bx(1.9,1.98,.06,(0,-.95,-.02),Matrix.Translation((0,-.70,1.12))@Matrix.Rotation(b(-HOPEN),4,'X')))
HOPEN=52.
SKIPHIT=lambda t,f,a:False
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__': TR=bake(POSE,NF)
if not FITS and __name__=='__main__': exec(open(BL+'ep4/battery_cam.py').read())
