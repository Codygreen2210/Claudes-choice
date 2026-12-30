# exec'd by tire.py: camera and tracks.  W world, T the truck's spot (its x only, not its spin)
def frame_M(f,t): return (np.eye(3),np.zeros(3)) if f=='W' else (np.eye(3),np.array([X_(t),0,0]))
C_=lambda t,f,e,l,fov=45,ap=.0,*m:(t,f,P_(*e),P_(*l),fov,UPZ,ap,*m)
CK=[C_(0,'W',(3.05,-5.6,.62),(.75,-1.7,.62),46,.0),C_(.62,'W',(3.0,-5.3,.62),(.75,-1.65,.66),45,.0),C_(2.3,'W',(2.7,-7.2,1.35),(.7,-.4,.95),48,.0),C_(3.6,'W',(.3,-8.6,1.9),(1.5,.0,1.0),50,.0),C_(5.14,'W',(-.6,-8.2,1.8),(1.7,.2,1.0),48,.0),
 C_(5.15,'T',(-.10,-.20,.96),(.34,-.62,.72),66,.001,'cut'),C_(7.61,'T',(.02,-.27,.92),(.37,-.63,.73),62,.001),
 C_(7.62,'W',(6.6,-8.2,1.7),(.2,-.3,1.0),50,.0,'cut'),C_(9.65,'W',(7.0,-7.2,1.3),(.5,-.1,1.05),50,.0),
 C_(9.66,'T',(2.25,-3.05,.50),(.90,-1.70,.42),44,.002,'cut'),C_(12.2,'T',(2.15,-2.70,.46),(.90,-1.70,.40),42,.002),C_(13.4,'T',(4.2,-1.2,7.6),(.5,-.6,.3),46,.0),C_(15.07,'T',(3.4,-.8,8.4),(.6,-.6,.2),48,.0),
 C_(15.08,'T',(6.3,-1.9,1.25),(.1,-.35,.95),46,.0,'cut'),C_(17.0,'T',(5.4,-2.4,1.05),(.1,-.7,.85),46,.0),C_(18.2,'T',(2.5,-3.2,.52),(.85,-1.75,.38),42,.002),C_(19.0,'T',(2.5,-3.1,.55),(.85,-1.75,.38),42,.002),C_(19.55,'T',(3.6,-2.2,8.4),(.0,-.0,.2),50,.0),C_(20.35,'T',(2.4,-1.4,9.6),(.0,.0,.2),50,.0),
 C_(20.36,'T',(-.60,-.32,1.62),(.46,.00,1.28),62,.002,'cut'),C_(22.2,'T',(-.46,-.30,1.56),(.44,-.04,1.27),58,.002),C_(23.0,'T',(-.06,-.20,.97),(.31,-.62,.72),64,.001),C_(24.97,'T',(.01,-.26,.92),(.30,-.63,.72),60,.001),
 C_(24.98,'W',(3.6,7.8,2.3),(.2,-1.0,.9),48,.0,'cut'),C_(28.4,'W',(4.6,4.6,1.7),(.1,-.6,.9),48,.0),C_(31.0,'W',(4.8,-4.4,1.35),(.1,-.5,.9),46,.0),C_(34.36,'W',(2.0,-7.0,1.7),(-2.7,-.2,.85),50,.0),
 C_(34.37,'W',(-6.6,-7.8,1.6),(.0,-.2,.9),48,.0,'cut'),C_(36.1,'W',(3.9,-3.0,1.2),(.6,.9,.7),48,.0),C_(37.05,'W',(3.1,3.9,.70),(.85,1.8,.48),44,.002),C_(38.0,'W',(3.0,3.7,.80),(.85,1.75,.50),44,.002),C_(38.95,'W',(1.25,-2.75,1.78),(.40,.05,1.27),44,.002),C_(39.9,'W',(1.05,-2.95,1.78),(.38,.05,1.27),42,.002),C_(41.1,'W',(1.6,-8.0,1.75),(.1,.0,1.05),46,.0),C_(41.9,'W',(1.9,-8.6,1.65),(.2,.0,1.0),46,.0),C_(43.01,'W',(2.4,-8.6,1.55),(.75,.0,1.0),46,.0),
 C_(43.02,'W',(.98,-1.30,.66),(.0,.0,.33),44,.001,'cut'),C_(45.4,'W',(.80,-1.12,.50),(.0,-.02,.27),42,.001),C_(48.2,'W',(.50,-.86,.33),(-.01,-.04,.17),42,.001),C_(49.01,'W',(.48,-.83,.32),(-.01,-.04,.17),42,.001),
 C_(49.02,'W',(-1.05,-4.05,.92),(-2.05,-1.70,.55),44,.002,'cut'),C_(50.4,'W',(-1.45,-2.95,.84),(-2.20,-1.73,.57),38,.003),C_(52.2,'W',(-1.52,-2.75,.82),(-2.22,-1.73,.58),36,.003),C_(54.3,'W',(-.2,-4.6,1.35),(-2.0,-1.3,.75),46,.001),C_(TOTAL,'W',(1.3,-6.2,1.75),(-2.3,-.9,.95),50,.0)]
TALL='TALL' in os.environ
if TALL: CK=[k for k in CK]
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32); OX=-3.3
for i in range(NF):
    t=i/30; cam[i],ap[i]=camera_path(CK,frame_M,t); d=np.linalg.norm(cam[i,:3]-cam[i,3:6]); a=.0016+sum(h*math.exp(-(t-q)/.22) for q,h in((T_B,.045),(T_B2,.018),(8.55,.02),(9.0,.02)) if t>=q)+(.004 if T_B<t<5.1 or 20.4<t<24.9 else 0); cam[i,3:6]+=a*min(d,6)*np.array([rnd(t,3,11),rnd(t,5,12),rnd(t,8,10)])
exec(open(BL+'ep3/whip.py').read()); WP=((5.15,1),(7.62,-1),(9.66,1),(15.08,-1),(20.36,1),(24.98,-1),(34.37,1),(43.02,1),(49.02,-1)); [whip(cam,q,g) for q,g in WP]; wp=lambda t:any(q-.27<t<q+.3 for q,_ in WP); sp=np.abs(np.gradient(cam[:,:3],axis=0)).sum(1)*30
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32); on=lambda a,b_,c,d_:(lambda t:ss(a,b_,t)*(1-ss(c,d_,t)))
def shad(t):
    s=sec(t)
    if s in(1,5): return [X_(t)+.3,-.3,.9,1.5]
    if s==8: return [0,0,.3,.9]
    if s==9: return [-2.2,-1.5,.6,3.0]
    if s==3 and t<12.9 or s==4 and 17.6<t<19.2: return [X_(t)+.6,-1.7,.5,2.2]
    return [X_(t),0,.8,4.2]
M12=lambda t:F2(trk(t)); g_=[0.]
for i in range(NF): g_.append(g_[-1]+vel(i/30)/30)
if not QUICK or True: TR['hero']=np.array([np.array(POSE(t).translation)*np.array([1,1,0]) for t in tt],np.float32) if not QUICK else TR['hero']
if 'skin9' not in globals():
    S9=TR['skin'].reshape(NF,-1,3,4).copy(); i9=int(43.02*30); S9[i9:,:,0,3]+=OX; TRs=dict(TR); TRs['skin']=S9.reshape(NF,-1)       # the last scene sits on the shoulder
TRs.update(cam=cam,ap=ap,near=f(lambda t:.04),tr=np.array([M12(t) for t in tt],np.float32),scroll=f(scroll),spin=f(lambda t:scroll(t)/.40),steer=f(st_),shut=f(lambda t:1.),expo=f(lambda t:1.+.35*math.exp(-abs(t-T_B)/.10)),nsub=f(lambda t:2. if wp(t) else 1.7 if sp[min(NF-1,int(t*30))]>7 or sec(t)==2 or 19.2<t<20.4 else 1.25 if t<5.2 else 1),shad=f(shad),focus=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1),sec=f(sec),
 flat=f(lambda t:1. if (T_B<=t<34.37) else 0.),flat2=f(lambda t:1. if T_B2<=t<43.02 else 0.),brk=f(lambda t:rfoot(t)[2] if sec(t)<8 else 0.),bp=f(lambda t:rfoot(t)[1]),
 a1=f(on(10.9,11.4,12.5,12.9)),a2=f(on(13.5,14.0,14.95,15.05)),a3=f(on(15.7,16.3,17.3,17.8)),low=f(lambda t:ss(44.3,45.6,t)),heat=f(lambda t:ss(46.5,48.6,t)),semi=f(lambda t:12.5-2.75*t),belt=belt_track(TR['skin'],lambda t:sec(t)<8,lambda t:[np.array(trk(t)@V(*q)) for q in((.80,.70,1.56),(.165,.40,SEAT+.06),(.70,.42,SEAT+.02))]))
if TALL: OUT=EP+'tiret/'
write(TRs,extra=dict(SWC=list(SWC),SWR=SWR,SWT=SWT,HG=list(HG),DL=DL,FLZ=FLZ,SEAT=SEAT,secs=SECS,TB=T_B,TB2=T_B2,VAL=list(VAL),OX=OX,GAS=list(GAS),BRK=list(BRK),GB=list(GB)))
