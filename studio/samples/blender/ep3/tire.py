# tire blowout story -> /root/vt/ep3/tire/dat/anim.*     python3 tire.py [--cam|--fit]     he drives toward -y; the road slides past
ST='tire'; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep3/base.py').read())
VT=json.load(open(OUT+'times.json'))['total']; TOTAL=VT+2.7; NF=int(round(TOTAL*30))
SECS=[0,5.15,7.62,9.66,15.08,20.36,24.98,34.37,43.02,49.02]        # outside: it blows / foot / spin and flip / dead tire / brake / hands and gas / control and shoulder / the test / inside a tire / the check
T_B=.55; T_B2=37.05; HWY=31.3
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]-1e-6: i-=1
    return i
kk=lambda *a:K(*a)
def mk(pre,*ks): f=K(*ks); return f
RATE=K((0,1),(5.1,1),(7.6,1),(7.63,.62),(9.64,.50),(9.67,.055),(12.6,.055),(13.3,.35),(15.0,.35),(15.1,.22),(17.2,.10),(19.0,.10),(19.4,.55),(20.3,.45),(20.38,1),(60,1))      # slow motion where there is something to see
SPD=K((0,70),(7.62,70),(8.5,58),(9.64,30),(9.67,70),(15.0,70),(15.6,66),(20.3,40),(20.37,70),(28.9,70),(31.5,31),(32.2,27),(33.4,16),(34.36,4),(34.38,70),(41.9,70),(43.0,58),(43.05,0),(60,0))
_v=np.array([SPD(i/300)*RATE(i/300)*.44704 for i in range(int(TOTAL*300)+600)]); _s=np.cumsum(_v)/300; scroll=lambda t:float(np.interp(t*300,np.arange(len(_s)),_s)); vel=lambda t:float(np.interp(t*300,np.arange(len(_v)),_v))
CORN=[V(x,y,z) for x in(-1,1) for y,z in((-1.75,0),(1.80,0),(-2.76,.45),(2.80,.45),(-2.72,1.05),(2.72,1.13))]+[V(x,y,2.0) for x in(-.80,.80) for y in(-.20,.97)]
X_=K((0,0),(.55,0),(1.15,.30),(1.75,-.05),(2.35,.14),(2.95,.10),(4.35,1.02),(4.9,.92),(5.14,.70),(5.15,.0),(7.6,.0),(7.63,.0),(9.64,.5),(9.66,.0),(12.9,.0),(15.05,1.0),(15.08,0),(19.0,0),(20.3,.9),(20.36,0),(24.95,.05),(24.98,.42),(25.7,-.18),(26.5,.10),(27.3,-.03),(28.4,0),(32.6,0),(34.3,-3.25),(34.36,-3.3),(34.37,0),(41.7,0),(42.2,.55),(42.65,1.5),(43.0,1.6),(43.05,-3.3),(60,-3.3))
YAW=K((0,0),(.55,0),(.85,3.2),(1.35,-1.8),(1.9,1.4),(2.5,-.6),(3.0,1),(3.6,8.5),(4.25,5.5),(4.75,-3.5),(5.14,-3),(5.15,0),(7.6,0),(7.63,0),(8.42,92),(9.64,104),(9.66,1),(12.9,1),(14.9,13),(15.05,13),(15.08,1),(17.4,3),(19.05,8),(19.7,150),(20.3,322),(20.36,0),(20.7,2.5),(21.3,-1.5),(22,1),(24.95,.5),(24.98,4.5),(25.5,-3.6),(26.2,2.0),(27.0,-.8),(28,0),(32.6,0),(33.4,-7.5),(34.2,-1),(34.36,0),(34.37,0),(41.72,0),(42.1,9),(42.6,18),(43.0,12),(43.05,0),(60,0))
ROL=K((0,0),(.55,0),(.70,4.6),(1.2,2.2),(1.8,3.6),(3.2,2.8),(3.9,5.0),(4.6,1.6),(5.14,2.8),(5.15,2.8),(7.6,2.8),(8.05,3),(8.38,-4),(8.75,-120),(9.2,-262),(9.64,-385),(9.66,2.8),(15.05,3.4),(15.08,2.8),(19.0,4.4),(19.6,6),(20.3,5),(20.36,2.8),(24.95,2.8),(34.36,2.8),(34.37,0),(37.05,0),(37.25,2.6),(41.7,2.6),(42.3,3.6),(43.0,3.4),(43.05,0),(60,0))
PIT=K((0,0),(.55,0),(.72,1.9),(1.2,1.),(5.14,1.),(5.15,1),(7.6,1),(7.8,3),(8.3,1),(9.64,0),(9.66,1),(15.08,1),(15.75,4.2),(19.0,4.0),(20.3,2),(20.36,1),(34.36,1),(34.37,0),(37.05,0),(37.25,-1.2),(41.7,-1.2),(42.0,.8),(43.0,.6),(43.05,0),(60,0))
def trk(t):
    s=sec(t); r=ROL(t); j=0.
    if s in(0,1,5,6) and t>T_B: j=(.35+.65*math.exp(-max(0,t-T_B)/.8))*(1 if s<6 else (1-ss(27.,33.5,t))*.7+.05)
    sh=V(.006*j*rnd(t,3,19),0,.010*j*rnd(t,7,23)); M=Matrix.Translation((X_(t),0,0))@Matrix.Rotation(b(YAW(t)),4,'Z')@Matrix.Translation((0,0,.95))@Matrix.Rotation(b(PIT(t)),4,'X')@Matrix.Rotation(b(r+.25*j*rnd(t,5,17)),4,'Y')@Matrix.Translation((0,0,-.95))
    if s==2 and t>8.3: lo=min((M@c).z for c in CORN); w=ss(8.3,8.45,t); M=Matrix.Translation((0,0,-lo*w+.10*max(0,math.sin((t-8.5)*4))*w))@M
    M=Matrix.Translation(sh)@M; return M
STEER=K((0,0),(.55,0),(.86,15),(1.4,-10),(2,8),(2.7,-3),(3.4,14),(4.3,-24),(5.14,-14),(5.15,-8),(7.6,-8),(7.63,-30),(9.64,20),(9.66,-8),(15.0,-14),(15.1,-10),(20.3,-20),(20.36,12),(20.8,-12),(21.4,5),(22.2,-7),(24.95,-7),(24.98,-22),(25.8,16),(26.6,-12),(27.5,-7),(32.6,-7),(33.2,14),(34.0,-12),(34.36,0),(34.37,0),(41.7,0),(42.4,-14),(43,-16),(43.05,0),(60,0))      # how far the wheel is turned
st_=lambda t:b(STEER(t)+.8*rnd(t,9,14)*(1 if T_B<t<34.3 and sec(t)!=3 else .2))
GAS=V(.285,-.475,FLZ+AN+.052); BRK=V(.415,-.445,FLZ+AN+.100)       # his right heel-ankle over each pedal
foot_=lambda t:dict([(0,0.)]).get(sec(t),None)
def rfoot(t):
    s=sec(t); w=0.
    if s==0: w=0.
    elif s==1: w=ss(5.42,6.35,t)
    elif s in(2,4): w=1.
    elif s==3: w=.35
    elif s==6: w=ss(31.5,32.25,t)
    elif s==7: w=ss(41.2,41.62,t)
    p=GAS.lerp(BRK,w)+V(0,.035*math.sin(math.pi*w),.075*math.sin(math.pi*w)); pr=0.
    if s==1: p+=V(.004*rnd(t,2,13),0,.020+.006*rnd(t,4,11))*w               # it hovers, shaking, and never lands
    if s in(2,4): pr=1.
    if s==6: pr=.35*ss(32.2,32.6,t)
    if s==7: pr=ss(41.62,41.75,t)
    g=ss(22.6,23.1,t)*(1-ss(28.8,29.6,t)) if s in(5,6) else .6; return p+V(0,-.022*pr,-.020*pr)+V(0,-.012,-.010)*g*(1-w),w,pr
VAL=V(.985,-1.72,.40+.165); SQ=V(1.80,-1.66,.50)
def st(t):
    s=sec(t)
    if s==9 or s==8:
        up=0.; n=math.sin(t*1.7); return dict(p=SQ+V(.0,0,.004*n),yaw=-90.,lean=17.+.8*n,hunch=16.,twist=4.,look=4+3*math.sin(t*.9),nod=12.+3*math.sin(t*1.1+1),feet=[V(1.41,-1.80,AN+.012),V(2.17,-1.50,AN+.133)],fp=[0.,58.],knee=.2,kz=.1,knees=[V(.55,-1.98,1.1),V(1.05,-1.40,-.55)],fyaw=(8,0))
    p,w,pr=rfoot(t); d=SIT(feet=[V(.60,-.47,FLZ+AN+.045),p],fp=[-28.,-26.-6*(1-w)+6*pr]); j=math.exp(-(t-T_B)/.35)*ss(T_B-.02,T_B+.12,t) if T_B<t<5.15 else math.exp(-(t-15.3)/.9) if 15.3<t<20.36 else 0
    d['lean']+=-3*j+(9*ss(15.3,15.9,t) if s==4 else 0)+(4*ss(41.7,42.,t) if s==7 else 0); d['hunch']+=12*j+1.2*math.sin(t*2.3)+(6 if s in(1,5) else 0); d['side']=.0; d['look']=K((0,0),(.8,16),(1.6,-6),(2.6,0),(3.7,26),(4.5,-8),(5.1,0),(5.4,-8),(7.6,-8),(20.36,4),(21.5,-3),(25,8),(26,-6),(27.5,2),(32.4,-4),(32.8,-26),(34.3,-4),(34.4,0),(38.4,2),(39.4,-10),(41.5,0),(60,0))(t); d['nod']=K((0,2),(.6,2),(.9,12),(1.6,4),(5.1,4),(5.6,24),(7.5,26),(7.6,8),(20.3,4),(22.4,4),(23.2,14),(24.9,8),(25,4),(38,3),(60,4))(t); return d
if not QUICK: fit_wheel()
_d=st(50.); GB=VAL+V(.088,0,0); 
if not QUICK: fit('gauge','R',_d,GB,V(1,0,0),.0125,[(0,-.2,-1),(0,-1,-.3),(-.3,-.6,-.7)],[(-.8,-.2,-.5),(-.9,-.4,0),(-.6,-.7,-.3)],[(2.15,-1.05,.55),(2.1,-1.1,.8)],h=.055)
FP=[FLZ]
def pose(t):
    d=st(t); W=torso(d); s=sec(t); I=W.inverted()
    if s>=8:
        setq('R',held('gauge','R',W,GB+V(.0,0,0),V(1,0,0))); kn=W@hd('lowerarm01.L')
        kc=W@hd('lowerleg01.L'); setq('L',cand(W,'L',kc+V(.115,.02,.104),V(2.05,-2.25,.95),V(-.12,0,-1),V(-1,.18,-.28),mix('flat','relaxed',.45))); return W
    a=st_(t); wl,wr=wheel(W,'L',a),wheel(W,'R',a)
    if s==7:
        g=ss(38.55,39.15,t)*(1-ss(42.05,42.5,t)); up=lambda sg,k:cand(W,k,W@V(sg*.40,-.30+.01*math.sin(t*3+sg),1.36+.012*math.sin(t*2.6+sg)),W@V(sg*.75,.45,.85),V(0,-1,.12),V(sg*.12,.10,1),mix('brace','relaxed',.45))
        if g>0: L_,R_=up(1,'L'),up(-1,'R'); wl=bl(wl,L_,g,V(.03,.06,0)); wr=bl(wr,R_,g,V(-.03,.06,0)); sh=min(1,min(g,1-g)*4) if g<1 else 0; wl=(wl[0],wl[1],mix(wl[2],'loose',sh),wl[3]); wr=(wr[0],wr[1],mix(wr[2],'loose',sh),wr[3])
    setq('L',wl); setq('R',wr); return W
def POSE(t):
    W=pose(t); lids(max(blink(t),.8*math.exp(-abs(t-T_B-.12)/.10))); return (trk(t)@W) if sec(t)<8 else W
# what the checker needs: he is measured inside the truck; at the end, next to it
GROUND=lambda t:0. if sec(t)==9 else None
SHOWN=lambda t:sec(t)!=8
LOCALM=lambda t:trk(t).inverted() if sec(t)<8 else None
def THINGS(t):
    if sec(t)<8: return CAB
    return dict(tire=cyl((.72,-1.72,.40),(.955,-1.72,.40),.40),fender=bx(.07,.5,.4,(.95,-.95,.85)),door=bx(.07,1.2,.6,(.95,0,.84)))
SKIPHIT=lambda t,f,a:(f=='seatback' and a in('torso','hips')) or (f=='floor' and a.startswith('shoe') and False)
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__': TR=bake(POSE,NF)
if not FITS and __name__=='__main__': exec(open(BL+'ep3/tire_cam.py').read())
