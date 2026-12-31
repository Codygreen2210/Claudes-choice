# exec'd by battery.py: camera and tracks
def frame_M(f,t): return np.eye(3),np.zeros(3)
C_=lambda t,f,e,l,fov=45,ap=.0,*m:(t,f,P_(*e),P_(*l),fov,UPZ,ap,*m); N_=tuple(NE)
STU=(60.,0.,0.); s_=lambda x,y,z:(STU[0]+x,STU[1]+y,STU[2]+z); AIR=(0.,300.,0.)
CK=[C_(0,'W',(.02,-1.62,1.36),(.50,-2.80,1.24),52,.002),C_(T_C1-e_,'W',(.14,-1.66,1.38),(.50,-2.80,1.24),48,.002),
 C_(T_C1,'W',(-3.3,-6.9,1.75),(-.9,-2.2,1.05),46,.0,'cut'),C_(T_C2-e_,'W',(-2.4,-6.4,1.7),(-.7,-2.2,1.08),46,.0),
 C_(T_C2,'W',(.10,-1.95,1.42),(.64,-2.50,1.20),42,.003,'cut'),C_(S_[1]-e_,'W',(.16,-1.93,1.38),(.64,-2.50,1.18),40,.003),
 C_(S_[1],'W',(.02,-1.92,1.36),(.44,-2.42,1.10),42,.003,'cut'),C_(T_XT-e_,'W',(.12,-1.98,1.26),(N_[0],N_[1],1.06),38,.003),
 C_(T_XT,'W',(-2.3,-4.9,1.55),(.35,-3.0,1.30),48,.0,'cut'),C_(S_[2]-e_,'W',(-1.9,-5.2,1.45),(.40,-3.2,1.35),46,.0),
 C_(S_[2],'W',s_(-.75,-2.5,1.15),s_(0,0,.42),42,.002,'cut'),C_(T_HI-e_,'W',s_(.55,-1.9,.75),s_(0,0,.38),42,.002),
 C_(T_HI,'W',(AIR[0]-40,AIR[1]-62,2.5),(AIR[0]+4,AIR[1]+0,30),46,.0,'cut'),C_(T_LK-e_,'W',(AIR[0]-30,AIR[1]-60,2.5),(AIR[0]+12,AIR[1]+0,31),44,.0),
 C_(T_LK,'W',s_(.70,-1.35,1.05),s_(.05,0,.70),42,.002,'cut'),C_(S_[3]-e_,'W',s_(.30,-1.10,1.18),s_(.0,0,.78),42,.002),
 C_(S_[3],'W',(-1.15,-4.4,3.1),(-1.0,-2.15,.95),46,.0,'cut'),C_(T_MA-e_,'W',(-.55,-3.9,2.3),(-.35,-2.25,1.0),46,.0),
 C_(T_MA,'W',(.18,-2.72,1.24),(N_[0]+.03,N_[1],1.03),38,.003,'cut'),C_(S_[4]-e_,'W',(.26,-2.66,1.18),(N_[0]+.03,N_[1],1.03),34,.003),
 C_(S_[4],'W',(-3.0,-6.2,1.7),(.1,-2.4,1.15),46,.0,'cut'),C_(T_B2-.1,'W',(-2.1,-5.4,1.6),(.3,-2.8,1.2),46,.0),C_(T_PC-e_,'W',(-2.3,-5.9,1.7),(.3,-3.1,1.3),48,.0),
 C_(T_PC,'W',(-3.9,-8.6,3.6),(-.2,-3.6,.6),48,.0,'cut'),C_(S_[5]-e_,'W',(-3.4,-9.0,3.0),(-.3,-4.2,.5),48,.0),
 C_(S_[5],'W',(-1.02,-4.15,3.35),(-1.0,-2.10,.95),46,.0,'cut'),C_(CLT[0]+.1,'W',(.25,-3.45,2.05),(.55,-2.30,1.02),42,.0),C_(CLT[1]-.15,'W',(.10,-3.45,2.05),(.45,-2.30,1.02),42,.0),C_(CLT[1]+.55,'W',(-2.35,-3.45,2.05),(-2.0,-2.30,1.02),42,.0),C_(CLT[2]+.6,'W',(-2.45,-3.35,1.98),(-2.05,-2.30,1.02),42,.0),C_(CLT[3]+.1,'W',(-1.1,-3.9,2.6),(-.8,-2.1,1.0),46,.0),C_(T_ON4-.1,'W',(-.60,-3.05,1.86),(.10,-1.98,1.14),46,.002),C_(T_ST-e_,'W',(-.50,-3.0,1.78),(.12,-2.0,1.13),46,.002),
 C_(T_ST,'W',(-.42,-3.15,1.75),(.28,-2.12,1.04),42,.0,'cut'),C_(S_[6]-e_,'W',(-.30,-3.25,1.62),(.30,-2.14,1.06),42,.0),
 C_(S_[6],'W',s_(-1.0,20-2.0,.85),s_(0,20,.34),42,.002,'cut'),C_(T_EY-e_,'W',s_(-.5,20-2.0,.75),s_(0,20,.34),42,.002),
 C_(T_EY,'W',s_(-.75,40-2.1,.95),s_(.15,40,.62),42,.002,'cut'),C_(S_[7]-e_,'W',s_(-.35,40-1.95,.90),s_(.15,40,.62),42,.002),
 C_(S_[7],'W',(1.7,-6.4,1.55),(.15,-2.9,1.30),42,.0,'cut'),C_(S_[7]+1.4,'W',(1.15,-5.2,1.60),(.25,-3.1,1.48),40,.002),C_(TOTAL,'W',(1.05,-4.9,1.62),(.27,-3.2,1.52),38,.002)]
TALL='TALL' in os.environ
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32)
camera(CK,frame_M,cam,ap,((T_B,.05,.24),(T_B2,.04,.24)))
exec(open(BL+'ep3/whip.py').read()); CU=[(T_C1,1),(T_C2,-1),(S_[1],1),(T_XT,-1),(S_[2],1),(T_HI,-1),(T_LK,1),(S_[3],-1),(T_MA,1),(S_[4],-1),(T_PC,1),(S_[5],-1),(T_ST,1),(S_[6],-1),(T_EY,1),(S_[7],-1)]; [whip(cam,q,g) for q,g in CU if q!=T_XT]; wp=lambda t:any(q-.27<t<q+.3 for q,_ in CU if q!=T_XT); sp=np.abs(np.gradient(cam[:,:3],axis=0)).sum(1)*30
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32)
def shad(t):
    s=sec(t)
    if s==0: return [.3,-2.6,1.1,1.4] if t<T_C1 or t>=T_C2 else [-.8,-2,1,4.6]
    if s==1: return [.4,-2.5,1.1,1.1] if t<T_XT else [.3,-3,1,3.2]
    if s==2: return [STU[0],0,.4,1.6] if not T_HI<=t<T_LK else [0,300,20,60]
    if s==3: return [-1,-2.2,.9,2.8] if t<T_MA else [.45,-2.3,1,.8]
    if s==4: return [0,-2.6,1,3.8] if t<T_PC else [0,-4,.6,6.5]
    if s==5: return [-1,-2.2,.9,2.8]
    if s==6: return [STU[0],20,.4,1.4] if t<T_EY else [STU[0],40,.5,1.6]
    return [.2,-2.8,1,2.8]
cl=[clampP(t) for t in tt]
def held_(t): s=sec(t); return 1. if (s==0 or s==1 and t<T_B or s==4 and t<T_B2) else 0.
flick=lambda t:.6+.4*math.sin(t*61)*math.sin(t*37)
TR.update(cam=cam,ap=ap,near=f(lambda t:.03),shad=f(shad),focus=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1),sec=f(sec),shut=f(lambda t:1.),expo=f(lambda t:(.92 if sec(t) not in(2,6) or T_HI<=t<T_LK and sec(t)==2 else 1.15)+.45*math.exp(-abs(t-T_B)/.09)+.4*math.exp(-abs(t-T_B2)/.09)),nsub=f(lambda t:2. if wp(t) else 1.7 if sp[min(NF-1,int(t*30))]>7 else 1.4 if T_B<t<T_B+.8 or T_B2<t<T_B2+.8 else 1.),
 hold=np.array([[*c[1],*c[0]] for c in cl],np.float32),hon=f(held_),head=np.array([np.array(POSE(t)@(gm('head')@REST_['head'].inverted()@V(0,-.16,1.475))) if sec(t) in(0,1,4,7) else (0,0,0) for t in tt],np.float32),
 gas=f(lambda t:1. if sec(t) in(0,1,3,4) else 0.),fly4=np.array([[ss(c-.45,c+.12,t) if sec(t)==5 else (1. if sec(t)==3 or sec(t)==7 else 1. if i<3 and sec(t) in(0,1,4) else 0) for i,c in enumerate(CLT[:3]+[T_ON4])] for t in tt],np.float32),gapc=f(lambda t:ss(S_[3]+.8,T_FI,t) if sec(t)==3 else 0),
 spk=f(lambda t:flick(t) if (T_TO<=t<T_B) or (sec(t)==4 and T_B2-.12<=t<T_B2) or (sec(t)==3 and (T_FI<=t<T_FI+.5 or T_S3-.5<=t<S_[4])) or (sec(t)==5 and (T_ON4<=t<T_ON4+.5 or T_ST+.2<=t<T_ST+1.0)) else 0),water=f(lambda t:ss(T_RN-.25,T_RN+.05,t) if sec(t)==6 and t>=T_EY else 0),tim=f(lambda t:ss(wd(6,'twenty')-.4,wd(6,'minutes'),t) if sec(t)==6 else 0),frz=f(lambda t:ss(S_[6]+.2,wd(6,'swelled')+.4,t) if sec(t)==6 else 0),xb=f(lambda t:ss(wd(6,"don't"),wd(6,"don't")+.2,t) if sec(t)==6 and t<T_EY else 0))
write(TR,extra=dict(SWC=list(SWC),SWR=SWR,SWT=SWT,HG=list(HG),DL=DL,FLZ=FLZ,SEAT=SEAT,secs=SECS,who=WHO,GX=GX,BP=list(BP),PO=list(PO),NE=list(NE),GO=list(GO),GN=list(GN),MET=list(MET),HOPEN=HOPEN,STU=list(STU),AIR=list(AIR),CLT=CLT,E=dict(C1=T_C1,C2=T_C2,TO=T_TO,B=T_B,XT=T_XT,HI=T_HI,LK=T_LK,FI=T_FI,MA=T_MA,S3=T_S3,B2=T_B2,PC=T_PC,ON4=T_ON4,ST=T_ST,EY=T_EY,RN=T_RN,end=TOTAL)))
