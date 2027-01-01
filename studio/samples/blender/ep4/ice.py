# a sheet of ice off a semi's roof -> /root/vt/ep4/ice/dat/anim.*     python3 ice.py [--cam|--fit]     he drives toward -y; the road slides past
ST='ice'; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep4/base.py').read()); WHO=['C']
TOTAL=VT+2.6; NF=int(round(TOTAL*30))
SECS=cuts_at(*[L0(i)-.10 for i in range(1,9)])      # it comes / the yank / parked trailer / it lifts / you fly at it / New York / hold it straight / hang back / your own roof
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]-1e-6: i-=1
    return i
S_=SECS+[TOTAL]; fr=lambda t:round(t*30)/30
T_P=wd(0,'peels'); T_IN=round((wd(0,'comes'))*30)/30                       # it peels / cut to his seat
T_Y2=round((wd(1,'but')-.05)*30)/30; T_ROLL=wd(1,'roll'); T_UND=wd(1,'under')
T_LET=wd(3,'lifts'); T_FLY=wd(4,"you're")
T_HIT=wd(5,'windshield')+.10; T_SEAT=round((wd(5,'landed')-.06)*30)/30; T_SH=round((wd(5,'he')-.08)*30)/30
T_FT=round((wd(6,'ease')-.10)*30)/30; T_OUT=round((wd(6,'and')-.12)*30)/30; T_H2=wd(6,'stay')+.05
T_FALL=wd(7,'falls')-.10; T_LAND=T_FALL+1.75
SLOW=lambda t:K((0,1),(T_P-.1,1),(T_P+.35,.30),(T_IN,.30),(S_[1]-.01,.16),(S_[1],.8),(T_Y2,.8),(T_Y2+.5,.45),(S_[2]-.02,.22),(S_[2],1),(S_[3],1),(T_LET-.2,1),(T_LET+.3,.55),(S_[4]-.02,.5),(S_[4],.30),(T_FLY,.30),(S_[5]-.02,.30),(S_[5],1),(T_HIT-.25,.45),(T_HIT+.35,.40),(T_SEAT,.8),(S_[6]-.02,1),(S_[6],1),(T_H2-.30,.7),(T_H2+.35,.55),(T_H2+.8,1),(T_LAND+.10,1),(T_LAND+.55,.42),(S_[8]-.05,.42),(S_[8],1),(TOTAL,1))(t)
SPD=K((0,70),(S_[2]-.02,70),(S_[2],0),(S_[3]-.02,0),(S_[3],40),(S_[3]+2.2,70),(S_[5],70),(T_HIT,70),(T_SEAT,55),(T_SH-.02,20),(T_SH,9),(T_SH+1.3,0),(S_[6]-.02,0),(S_[6],70),(T_FT,70),(T_OUT,62),(S_[7]-.02,48),(S_[7],68),(S_[8]-.02,62),(S_[8],0),(TOTAL,0))
_v=np.array([SPD(i/300)*SLOW(i/300)*.44704 for i in range(int(TOTAL*300)+600)]); _s=np.cumsum(_v)/300; scroll=lambda t:float(np.interp(t*300,np.arange(len(_s)),_s))
X_=K((0,0),(S_[1],0),(S_[1]+.5,.05),(T_Y2,.55),(S_[2]-.02,1.12),(S_[2],0),(T_SH-.02,0),(T_SH,-3.3),(S_[6]-.02,-3.3),(S_[6],0),(TOTAL,0))
YAW=K((0,0),(S_[1],0),(S_[1]+.4,4),(T_Y2-.02,7),(T_Y2,5),(T_Y2+.8,13),(S_[2]-.02,9),(S_[2],0),(TOTAL,0))
ROL=K((0,0),(S_[1],0),(S_[1]+.5,-5),(T_Y2,-8),(T_ROLL+.25,-27),(T_UND+.3,-24),(S_[2]-.02,-15),(S_[2],0),(TOTAL,0))
PIT=K((0,0),(T_HIT,0),(T_HIT+.10,1.6),(T_HIT+.6,.6),(T_SEAT,.8),(T_SH,1.0),(T_SH+1.3,.0),(T_FT,0),(T_OUT,1.0),(S_[7]-.02,.9),(S_[7],0),(TOTAL,0))
WP=[V(sx*.95,y,0) for sx in(-1,1) for y in(-1.72,1.78)]
T_GN=fr(wd(5,'and',2)-.10)
def trk(t):
    s=sec(t)
    if s in(2,): return Matrix.Translation((0,0,-30))
    if s==3: return Matrix.Translation((0,14,0))
    r=ROL(t); j=.18 if s in(0,1,4,5,6,7) and SPD(t)>5 else 0.; M=Matrix.Rotation(b(YAW(t)),4,'Z')@Matrix.Translation((0,0,.95))@Matrix.Rotation(b(PIT(t)),4,'X')@Matrix.Rotation(b(.6*r+.10*j*rnd(t,5,17)),4,'Y')@Matrix.Translation((0,0,-.95))
    if abs(r)>9: M=Matrix.Rotation(b(YAW(t)),4,'Z')@Matrix.Rotation(b(r*.8),4,'Y'); M=Matrix.Translation((0,0,-min((M@c).z for c in WP)))@M
    return Matrix.Translation((X_(t)+.004*j*rnd(t,3,19),0,.006*j*rnd(t,7,23)))@M
# ---------- the big truck and the ice
SY=K((0,-23),(T_P,-23.),(S_[1]-.02,-27),(S_[1],-34),(S_[2]-.02,-36),(S_[2],0),(S_[3]-.02,0),(S_[3],-25),(S_[4]-.02,-25),(S_[4],-40),(S_[5]-.02,-52),(S_[5],-27),(T_HIT,-29),(T_SEAT,-40),(T_SH-.02,-60),(T_SH,-60),(T_GN-.02,-120),(T_GN,-22),(S_[6]-.02,-95),(S_[6],-46),(S_[7]-.02,-58),(S_[7],-25),(T_FALL-.8,-78),(S_[8]-.02,-84),(S_[8],-400),(TOTAL,-400))      # semi's spot along the road
T_NEAR=next((i/30 for i in range(int(T_LAND*30),NF) if SY(T_FALL)+15.9+scroll(i/30)-scroll(T_LAND)>-5.5),S_[8]-.8)
SX=lambda t:0. if sec(t)!=2 else 0.
RZ=4.02
def ice(t):
    """the sheet: where, how it is turned (x, z, y degrees), how far its front edge is bent up, and is it whole"""
    s=sec(t); R=lambda x,z,y:Matrix.Rotation(b(z),4,'Z')@Matrix.Rotation(b(x),4,'X')@Matrix.Rotation(b(y),4,'Y'); T=Matrix.Translation; no=(T((0,0,-50)),0.)
    if s==0:
        y0=SY(0)+7.7
        if t<T_P: return T((.05,SY(t)+7.7,RZ+.04+.03*abs(math.sin(t*19))))@R(-2-3*ss(T_P-1.4,T_P,t),0,0),.42+.30*abs(math.sin(t*11))+.45*ss(T_P-1.2,T_P,t)
        if t<T_IN: u=(t-T_P)/(T_IN-T_P); return T((.05+.35*u,lerp(y0,-9.8,u**1.25),RZ+.05+1.15*math.sin(math.pi*min(1,u*.72))))@R(-60*u-150*u*u,25*u,40*u*u),.45*(1-u)
        u=(t-T_IN)/(S_[1]-T_IN); return T((.40-.02*u,lerp(-15.0,-4.25,u**1.15),lerp(3.35,1.95,u**1.4)))@R(-150-330*u,20+30*u,25+50*u),0.
    if s==1:
        if t<T_Y2: return no
        u=(t-T_Y2)/(S_[2]-T_Y2); return T((-.35-.4*u,lerp(-9.0,3.6,u),lerp(4.15,3.75,u)))@R(-20-150*u,40*u,20),0.
    if s==3:
        y=SY(t)+7.7; f=ss(L0(3)+.9,T_LET,t); w=max(0,t-T_LET)/(S_[4]-T_LET)
        return T((.05,y+1.6*w*w+2.2*w**3,RZ+.02+.10*f*abs(math.sin(t*15))*(1-ss(0,.3,w))+1.9*w**1.1))@R(-26*ss(0,.5,w)-30*w*w,6*w,5*w),(.08+.05*abs(math.sin(t*17)))*(t>L0(3)+.5)+.62*f*(1+.18*math.sin(t*23)*(1-ss(0,.4,w)))*(1-.8*ss(.2,.9,w))
    if s==4:
        u=(t-S_[4])/(S_[5]-S_[4]); q=ss(T_FLY-.2,S_[5],t); return T((.30,lerp(-15.5,-13.,min(1,u*1.6))*(1-q)+q*-3.75,lerp(2.75,1.85,u)))@R(-62-50*u,58-30*u,18+10*u),.12
    if s==5:
        u=(t-S_[5])/(T_HIT-S_[5])
        if u<1: return T((.42,lerp(-17.5,-1.35,u**1.35),lerp(4.9,1.85,u**3.2)))@R(-90-250*u,24*u,30),0.
        return no
    if s==6:
        if t<T_FT-.9: return no
        u=(t-(T_FT-.9))/(T_H2-(T_FT-.9))
        return (T((-.25,lerp(-26,-1.05,min(1,u)**1.2),lerp(4.7,2.05,min(1,u)**3.0)))@R(-60-300*u,40*u,20),0.) if u<1 else no
    if s==7:
        y=lambda q:SY(q)+7.7
        if t<T_FALL: return T((.05,y(t),RZ+.02+.02*abs(math.sin(t*15))))@R(0,0,0),.10+.10*abs(math.sin(t*13))
        u=(t-T_FALL)/(T_LAND-T_FALL)
        if u<1: return T((.05+.5*u,y(T_FALL)+(1.2*u+7*u*u),RZ+.05+1.0*math.sin(math.pi*min(1,u*.8))*(1-u)-(RZ-.05)*u**2.2))@R(-40*u-150*u*u,30*u,35*u),.3*(1-u)
    return no
# ---------- him
BEDZ=.812
st_=lambda t:b(K((0,0),(T_IN,0),(T_IN+.6,3),(S_[1]-.02,-3),(S_[1],0),(S_[1]+.45,24),(T_Y2-.02,22),(T_Y2,20),(S_[2]-.02,24),(S_[2],0),(T_HIT,0),(T_HIT+.3,8),(T_SEAT,-5),(T_SH,-4),(T_SH+1.2,0),(S_[6],0),(S_[6]+.4,2),(T_OUT,0),(T_H2,0),(T_H2+.2,3),(T_H2+.7,0),(TOTAL,0))(t)+.8*rnd(t,9,14)*(.8 if SPD(t)>10 else .1))
GAS=V(.285,-.475,FLZ+AN+.052)
def rfoot(t):
    up=ss(T_FT+.25,T_FT+1.0,t) if sec(t)==6 else ss(T_HIT+.3,T_HIT+.9,t) if sec(t)==5 else 0.; return GAS+V(.0,.055*up,.050*up),up
BR=Pole('broom',.07,.40)
def broom(t):
    """butt and head of the broom: he stands in the bed and pushes the snow off the front of the roof"""
    q=t-S_[8]; per=1.35; c=max(0,q-.10); k=math.floor(c/per); u=c/per-k; f=ss(0,.55,u)*(1-ss(.62,1.,u)); lift=math.sin(math.pi*ss(.60,1.,u))*.16
    if q>4.2: f*=1-ss(4.2,4.8,q); lift*=1-ss(4.2,4.8,q)
    hy=lerp(.78,.24,f); H=V(-.30,hy,2.035+lift); B=V(.24,hy+.97,2.085-.01*f+.5*lift); return B,H,f
def st(t):
    s=sec(t)
    if s==8:
        B,H,f=broom(t); d=stand(.0,1.74,0.,z=BEDZ,sp=.15,lean=2+10*f,hunch=8+7*f,twist=-10+8*f,look=-8+6*math.sin(t*.8),nod=14.); d['p'].y+=.14-.30*f; d['p'].z-=.03+.03*f; d['feet'][0]+=V(0,-.16,0); d['feet'][1]+=V(0,.10,0); return d
    p,up=rfoot(t); d=SIT(feet=[V(.60,-.47,FLZ+AN+.045),p],fp=[-28.,-26.-10*up]); jy=math.exp(-(t-S_[1])/.5)*ss(S_[1],S_[1]+.15,t) if s==1 else math.exp(-(t-T_HIT)/.45)*ss(T_HIT-.05,T_HIT+.08,t) if s==5 and t>T_HIT-.05 else math.exp(-(t-T_H2)/.3)*ss(T_H2-.05,T_H2+.08,t) if s==6 and t>T_H2-.05 else 0
    d['lean']+=-3*jy-(3*ss(T_IN,S_[1],t) if s==0 else 0); d['hunch']+=9*jy+1.2*math.sin(t*2.3); d['look']=K((0,0),(S_[1],0),(S_[1]+.4,14),(S_[2],10),(S_[2]+.1,0),(T_HIT,0),(T_HIT+.15,24),(T_SEAT,20),(T_SEAT+1.0,-16),(T_SH,-24),(S_[6]-.1,-10),(S_[6],0),(TOTAL,0))(t); d['nod']=K((0,2),(T_IN,0),(S_[1],-3),(S_[1]+.4,4),(T_HIT-.1,2),(T_HIT+.12,22),(T_SEAT,18),(T_SEAT+1.,14),(T_SH,10),(S_[6],1),(T_H2,2),(T_H2+.12,12),(T_H2+.6,2),(TOTAL,2))(t); return d
if not QUICK:
    fit_wheel(); BR.fit([S_[8]+.10+1.35*u for u in(0,.2,.35,.5,.8)],st,broom,dict(L=[(.75,.45,.10),(.65,.55,.35)],R=[(-.65,.25,.10),(-.60,.45,.0)]))
def pose(t):
    d=st(t); W=torso(d); s=sec(t)
    if s==8:
        B,H,f=broom(t); h=BR.hold(W,B,H,d); [setq(k,h[k]) for k in 'LR']; return W
    a=st_(t); setq('L',wheel(W,'L',a)); setq('R',wheel(W,'R',a)); return W
def POSE(t):
    W=pose(t); s=sec(t); lids(max(blink(t),.95*math.exp(-abs(t-T_HIT-.10)/.16) if s==5 else 0,.8*math.exp(-abs(t-T_H2-.08)/.10) if s==6 else 0)); return (trk(t)@W) if s<8 else W
GROUND=lambda t:BEDZ if sec(t)==8 else None
SHOWN=lambda t:sec(t) not in(2,3)
LOCALM=lambda t:trk(t).inverted() if sec(t)<8 else None
def THINGS(t):
    if sec(t)<8: return CAB
    B,H,_=broom(t); return dict(cabback=bx(1.86,.06,.72,(0,1.06,.80)),roof=bx(1.62,1.24,.07,(0,.36,1.965)),rails=bx(.10,2.05,.05,(.93,1.66,1.145)))
SKIPHIT=lambda t,f,a:(f=='seatback' and a in('torso','hips'))
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__': TR=bake(POSE,NF)
if not FITS and __name__=='__main__': exec(open(BL+'ep4/ice_cam.py').read())
