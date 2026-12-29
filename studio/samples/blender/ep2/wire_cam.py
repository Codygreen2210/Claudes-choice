# exec'd by wire.py: camera and tracks.  W world (truck at 0,0), C him (his spot on the ground)
def frame_M(f,t): return (np.eye(3),np.zeros(3)) if f=='W' else (np.eye(3),np.array(st(t)['p'])*np.array([1,1,0]))
C_=lambda t,f,e,l,fov=45,ap=.0,*m:(t,f,P_(*e),P_(*l),fov,UPZ,ap,*m)
CK=[C_(0,'W',(4.1,-6.7,1.15),(-.3,-1.2,1.9),52,.0),C_(.75,'W',(4.0,-6.3,1.45),(.0,-1.3,1.35),50,.0),C_(3.9,'W',(2.55,-4.3,1.75),(.15,-.9,1.20),46,.003),
 C_(4.9,'W',(2.35,-1.35,1.72),(.45,.05,1.24),46,.004),C_(6.6,'W',(2.05,-1.05,1.62),(.55,.10,1.20),44,.004),C_(7.7,'W',(2.0,-1.35,1.62),(.45,.08,1.28),44,.004),
 C_(9.0,'W',(4.7,-3.6,2.3),(.0,-.1,.95),50,.0),C_(13.8,'W',(5.0,-2.4,1.55),(.0,.0,.85),50,.0),
 C_(14.11,'W',(5.0,-2.3,1.5),(.0,.0,.85),50,.0),C_(14.12,'W',(3.7,3.1,1.45),(1.25,.05,.95),50,.002,'cut'),C_(16.2,'W',(3.95,2.5,1.25),(1.28,.08,.92),48,.002),C_(18.61,'W',(3.75,2.0,1.10),(1.32,.10,.86),46,.002),
 C_(18.62,'W',(2.3,-1.25,1.66),(.40,.05,1.30),44,.004,'cut'),C_(20.6,'W',(2.0,-1.05,1.60),(.44,.08,1.33),42,.004),C_(21.75,'W',(10.6,-4.6,1.72),(1.8,.45,1.18),42,.002),C_(23.3,'W',(9.6,-4.9,1.78),(1.0,-.6,1.2),42,.002),C_(24.7,'W',(3.6,-4.5,1.9),(.1,-1.2,1.45),48,.002),C_(26.2,'W',(3.6,-3.7,1.75),(.35,-.6,1.25),48,.002),
 C_(27.3,'W',(4.7,-1.2,1.35),(1.0,.05,1.05),50,.002),C_(28.8,'W',(4.6,.6,1.15),(1.0,.08,1.0),50,.002),C_(30.7,'W',(5.0,2.4,1.0),(1.95,.1,.88),50,.002),C_(31.71,'W',(4.9,2.9,1.25),(2.2,.1,.85),50,.002),
 C_(33.4,'W',(6.6,5.2,6.4),(1.7,.0,.2),54,.0),C_(36.2,'W',(5.2,6.6,8.6),(2.6,.0,.0),58,.0),C_(36.81,'W',(5.2,6.5,8.4),(2.6,.0,.0),58,.0),
 C_(36.82,'C',(1.6,-3.3,1.25),(.10,0,.72),48,.002,'cut'),C_(38.4,'C',(.75,-3.0,.95),(.02,0,.62),46,.002),C_(41.44,'C',(.35,-2.9,.80),(.0,0,.56),44,.002),
 C_(41.45,'C',(2.9,-2.3,1.15),(.12,0,.84),50,.003,'cut'),C_(42.7,'C',(1.55,-1.45,.48),(.12,0,.17),40,.003),C_(44.61,'C',(1.35,-1.45,.42),(.14,0,.15),38,.003),C_(44.62,'C',(3.3,-2.6,1.35),(.25,0,.85),50,.002,'cut'),C_(47.3,'C',(3.2,-2.0,1.25),(.20,0,.92),50,.002),C_(49.6,'C',(3.0,-.9,1.30),(.0,0,1.05),48,.003),C_(VT-.01,'C',(2.5,-.75,1.45),(.0,.0,1.22),44,.004),C_(VT,'W',(-3.6,-14.6,6.6),(-7.2,-7.9,8.7),46,.0,'cut'),C_(VT+2.45,'W',(-3.3,-13.6,7.2),(-7.4,-7.9,8.75),40,.0),C_(VT+3.15,'W',(-1.6,-13.0,5.6),(-6.6,-5.4,6.9),52,.0),C_(TOTAL,'W',(2.4,-9.6,2.0),(-2.6,-2.2,3.2),56,.0)]
TALL='TALL' in os.environ
if TALL: RP={0:((4.0,-6.9,1.35),(.1,-1.3,1.9),56),.75:((3.9,-6.4,1.55),(.15,-1.3,1.45),56),3.9:((2.7,-4.7,1.85),(.2,-1.0,1.30),54)}; CK=[(k[0],k[1],P_(*RP[k[0]][0]),P_(*RP[k[0]][1]),RP[k[0]][2],*k[5:]) if k[0] in RP else k for k in CK]
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32)
for i in range(NF):
    t=i/30; cam[i],ap[i]=camera_path(CK,frame_M,t); d=np.linalg.norm(cam[i,:3]-cam[i,3:6]); a=.0018+sum(h*math.exp(-(t-q)/.2) for q,h in((.70,.034),(24.75,.012),(T_LD,.014)) if t>=q); cam[i,3:6]+=a*min(d,7)*np.array([rnd(t,3,11),rnd(t,5,12),rnd(t,8,10)])
exec(open(BL+'ep2/whip.py').read()); WP=((14.12,1),(18.62,-1),(36.82,1),(41.45,-1),(44.62,1)); [whip(cam,q,g) for q,g in WP]; wp=lambda t:any(q-.27<t<q+.3 for q,_ in WP); sp=np.abs(np.gradient(cam[:,:3],axis=0)).sum(1)*30
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32)
def shad(t):
    s=sec(t); h=np.array(st(t)['p'])
    if s in(0,2): return [.2,-.4,.9,3.3 if t<4.3 or 8.3<t<14.2 or t>23 else 2.0]
    if s in(1,3): return [1.2,.1,.9,2.4]
    if s==4: return [1.6,0,.6,4.2]
    return [h[0],h[1],.8,1.7]
on=lambda a,b_,c,d_:(lambda t:ss(a,b_,t)*(1-ss(c,d_,t)))
CS=[]                                                          # onlookers: three people who are told to stay back
CP=np.zeros((NF,3,7),np.float32); CF=np.zeros((NF,3,3),np.float32); WH=['C','B','E']
for i in range(NF):
    t=i/30; bk_=1.1*ss(21.6,22.9,t)
    for j,(x,y,yw) in enumerate(((7.5,-2.2,-74),(8.1,-1.15,-80),(8.9,-2.45,-72))):
        s0,n=BD[WH[j]].clips['stand']; q=((t*.24+j*.37)%1)*n; a=int(q); show=19.5<t<26.6 or t<14; CP[i,j]=[x+bk_,y-.25*bk_,-.0 if show else -40,b(yw),0,1,0]; CF[i,j]=[s0+a,s0+(a+1)%n,q-a]
TR.update(cam=cam,ap=ap,door=f(door),near=f(lambda t:.05),shut=f(lambda t:1.),expo=f(lambda t:1.+.55*math.exp(-abs(t-.42)/.16)+.35*math.exp(-abs(t-22.9)/.2)+.35*math.exp(-abs(t-33.2)/.2)+.6*math.exp(-abs(t-VT-1.1)/.18)),nsub=f(lambda t:2. if wp(t) else 1.7 if sp[min(NF-1,int(t*30))]>7 else 1.25 if T_J<t<31 or t<1 else 1),shad=f(shad),focus=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1),sec=f(sec),
 xr=f(on(8.5,9.1,13.5,14.05)),gh=f(lambda t:max(on(14.12,14.3,18.4,18.6)(t),on(37.0,37.7,41.2,41.4)(t))),cu=f(lambda t:max(on(15.3,16.2,18.3,18.6)(t),on(38.7,39.6,41.2,41.4)(t))),ring=f(lambda t:0. if t>=VT else on(31.9,33.2,60,61)(t)),fire=f(lambda t:0. if t>=VT else ss(24.6,25.6,t)),line=f(lambda t:ss(.12,.70,t) if t<VT else 0.),brk=f(lambda t:ss(VT+2.35,VT+4.9,t) if t>VT else 1.),lamp=f(lambda t:1.),cp=CP.reshape(NF,-1),cf=CF.reshape(NF,-1))
if TALL: OUT='/root/vt/ep2/wiret/'
write(TR,extra=dict(SWC=list(SWC),SWR=SWR,SWT=SWT,HG=list(HG),DL=DL,FLZ=FLZ,SEAT=SEAT,secs=SECS,LX=LX,LY=LY,TJ=T_J,TLD=T_LD,NC=3,who=WH))
