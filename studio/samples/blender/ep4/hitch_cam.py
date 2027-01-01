# exec'd by hitch.py: camera and tracks.  W world, B the buddy's truck, H the flying hitch, R his own truck
def frame_M(f,t):
    if f=='W': return np.eye(3),np.zeros(3)
    if f=='B': return np.eye(3),np.array([0,-BY(t),0])
    if f=='H': return np.eye(3),np.array(mount(t)@(BM*.6))
    return np.eye(3),np.array(trk(t).translation)*np.array([0,1,0])
C_=lambda t,f,e,l,fov=45,ap=.0,*m:(t,f,P_(*e),P_(*l),fov,UPZ,ap,*m); TALL='TALL' in os.environ; e_=1/30
yb=2.90+.235; zb=.52-.195                    # the ball, in the buddy truck's space
CK=[C_(0,'W',(3.1,3.9,.62),(.7,1.5,.55),48,.0),C_(T_BK-e_,'W',(3.6,.9,.9),(.6,-.3,.8),48,.0),
 C_(T_BK,'W',(4.8,-3.0,1.35),(.3,-6.4,.8),50,.0,'cut'),C_(T_DR-e_,'W',(3.6,-3.8,1.0),(.1,-7.0,.7),48,.0),
 C_(T_DR,'B',(-1.10,yb-.02,.78),(.0,yb+.10,zb+.10),40,.002,'cut'),C_(T_GO-e_,'B',(-.90,yb+.08,.62),(.0,yb+.06,zb+.06),36,.002),
 C_(T_GO,'W',(5.4,-7.6,1.05),(.0,-7.6,.75),52,.0,'cut'),C_(S_[1]-e_,'W',(6.0,-6.6,1.0),(.0,-6.4,.7),54,.0),
 C_(S_[1],'W',(3.9,-5.4,.75),(-.1,-6.4,.55),52,.0,'cut'),C_(T_BG-.1,'W',(2.3,-7.0,.62),(-.05,-8.6,.45),46,.0),C_(T_BG+.25,'H',(1.7,.9,.35),(.0,.1,.0),46,.0),C_(S_[2]-.45,'H',(1.2,1.7,.40),(.0,-.2,.0),48,.0),C_(S_[2]-e_,'H',(.75,1.55,.32),(.0,-.3,.0),46,.0),
 C_(S_[2],'B',(1.0,yb+.85,zb+.42),(.0,yb-.10,zb+.05),36,.002,'cut'),C_(T_TR-e_,'B',(-.72,yb+.72,zb+.30),(.0,yb-.10,zb+.05),34,.002),
 C_(T_TR,'B',(4.7,yb+3.2,1.5),(.0,yb+.9,.70),46,.0,'cut'),C_(T_YK-e_,'B',(4.0,yb+1.2,1.0),(.0,yb+.45,.55),44,.0),
 C_(T_YK,'B',(1.45,yb+.75,zb+.40),(.0,yb+.10,zb+.06),40,.002,'cut'),C_(S_[3]-e_,'B',(1.10,yb+.35,zb+.26),(.0,yb-.06,zb+.08),36,.002),
 C_(S_[3],'W',(7.2,-6.8,1.7),(.0,-6.6,.75),56,.0,'cut'),C_(T_SN-.15,'W',(6.3,-7.4,1.4),(.0,-7.1,.75),56,.0),C_(T_SN+.4,'H',(3.2,-1.2,.7),(.0,.5,.15),50,.0),C_(T_WN,'W',(3.5,-3.4,1.9),(.3,-.7,1.4),48,.0),C_(S_[4]-e_,'W',(2.6,-3.3,1.95),(.3,-.6,1.45),46,.0),
 C_(S_[4],'B',(1.55,yb+1.1,zb+.55),(.0,yb+.05,zb+.10),40,.002,'cut'),C_(T_D2-e_,'B',(1.25,yb+.8,zb+.40),(.0,yb+.05,zb+.10),40,.002),
 C_(T_D2,'B',(1.1,yb+.55,zb+.45),(.0,2.86,.52),36,.002,'cut'),C_(T_D3-e_,'B',(.85,yb+.35,zb+.35),(.0,2.86,.52),34,.002),
 C_(T_D3,'W',(2.7,-4.9,1.55),(.25,-.8,1.25),44,.0,'cut'),C_(wd(4,'with'),'W',(3.6,-7.0,1.8),(.2,-1.1,1.15),44,.0),C_(S_[5]-e_,'W',(6.0,-13.6,3.5),(.3,-3.6,.9),46,.0),
 C_(S_[5],'B',(.95,yb+.80,zb+.42),(.0,yb,zb+.04),36,.002,'cut'),C_(T_H1-e_,'B',(.80,yb+.62,zb+.32),(.0,yb,zb+.04),34,.002),
 C_(T_H1,'W',(1.7,-5.1,1.05),(-.05,-2.8,.46),44,.002,'cut'),C_(T_H2-e_,'W',(-1.15,-4.2,.70),(-.42,-2.8,.34),40,.002),
 C_(T_H2,'B',(1.35,yb+.95,.95),(.0,yb-.12,.50),40,.002,'cut'),C_(S_[6]-e_,'B',(1.0,yb+.75,.80),(.0,yb-.10,.48),38,.002),
 C_(S_[6],'W',(3.3,-4.2,1.6),(-.1,-6.0,.35),46,.0,'cut'),C_(T_PE-e_,'W',(2.8,-4.0,1.35),(-.15,-5.9,.35),46,.0),
 C_(T_PE,'W',(5.0,-1.0,2.2),(5.6,-7.4,1.1),50,.0,'cut'),C_(T_PE+1.4,'W',(10.0,-6.0,14.0),(5.6,-6.0,.0),56,.0),C_(S_[7]-e_,'W',(9.4,-6.0,16.0),(5.6,-6.0,.0),56,.0),
 C_(S_[7],'W',(3.9,-4.3,1.55),(1.35,-1.45,.72),46,.0,'cut'),C_(T_PU-e_,'W',(4.2,-3.6,1.35),(1.35,-1.4,.72),46,.0),
 C_(T_PU,'W',(5.2,-9.8,1.5),(.1,-4.4,.8),52,.0,'cut'),C_(T_EN-e_,'W',(5.0,-10.4,1.3),(.1,-5.8,.8),52,.0),
 C_(T_EN,'W',(2.35,-8.55,.50),(1.72,-9.55,.06),46,.002,'cut'),C_(TOTAL,'W',(3.0,-8.1,.80),(1.3,-10.2,.30),50,.001)]
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32)
camera(CK,frame_M,cam,ap,((T_TI,.012,.2),(T_BG,.045,.22),(T_SN,.02,.2),(T_WN,.035,.2)))
exec(open(BL+'ep3/whip.py').read()); CU=[(T_BK,1),(T_DR,-1),(T_GO,1),(S_[1],-1),(S_[2],1),(T_TR,-1),(T_YK,1),(S_[3],-1),(S_[4],1),(T_D2,-1),(T_D3,1),(S_[5],-1),(T_H1,1),(T_H2,-1),(S_[6],1),(T_PE,-1),(S_[7],1),(T_PU,-1),(T_EN,1)]; slow_=lambda q:q in(T_D2,T_D3); [whip(cam,q,g,.5 if slow_(q) else 1.25) for q,g in CU]; wp=lambda t:any(q-.27<t<q+.3 for q,_ in CU); sp=np.abs(np.gradient(cam[:,:3],axis=0)).sum(1)*30
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32)
def shad(t):
    s=sec(t); y=-BY(t)
    if s==0: return [0,0,.8,3.6] if t<T_BK else [0,-5,.8,5.5] if t<T_DR else [0,y+3.3,.4,1.2] if t<T_GO else [0,-7,.8,7.5]
    if s==1: return [0,-6,.8,6.5]
    if s==2: return [0,y+yb,.4,1.2] if t<T_TR or t>=T_YK else [0,y+3.2,.8,4.4]
    if s==3: return [0,-6.5,.8,8.] if t<T_SN+.4 else [0,-2,.9,5.]
    if s==4: return [0,y+3.0,.4,1.2] if t<T_D3 else [0,-3,.8,7.]
    if s==5: return [0,y+3.0,.4,1.3] if t<T_H1 or t>=T_H2 else [0,-2.6,.6,2.2]
    if s==6: return [0,-6,.4,3.2] if t<T_PE else [3,-6,.8,10]
    return [1.3,-1.4,.8,2.8] if t<T_PU else [0,-6,.8,8] if t<T_EN else [1.7,-9.8,.2,1.8]
CP=np.zeros((NF,3,7),np.float32); CF=np.zeros((NF,3,3),np.float32); exec(open(BL+'ep2/crowdlib.py').read())
for i in range(NF):
    t=i/30
    for j,w in enumerate(WHO):
        c=BD[w].clips; s0,n=c['stand']; q=((t*.24+j*.37)%1)*n; a=int(q); x,y,yw=((8.9,-5.2,-92),(9.6,-6.5,-84),(9.0,-7.7,-104))[j]; CP[i,j]=[x,y,0,b(yw),0,1,0] if sec(t)==6 and t>=T_PE-.05 else [0,0,-60,0,0,1,0]; CF[i,j]=[s0+a,s0+(a+1)%n,q-a]
ST_=[strap(t) for t in tt]; SCR=np.cumsum([ (20. if sec(t)==2 and T_TR<=t<T_YK else 0.)/30 for t in tt])
spin=lambda t:K((0,0),(T_BK,9.),(T_DR,14.),(S_[1],18.),(S_[2],30.),(TOTAL,30.))(t)
TR.update(cam=cam,ap=ap,near=f(lambda t:.04),shad=f(shad),focus=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1),sec=f(sec),shut=f(lambda t:1.),expo=f(lambda t:.92 if sec(t)!=4 else .60),nsub=f(lambda t:2. if wp(t) else 1.7 if sp[min(NF-1,int(t*30))]>7 else 1.4 if (sec(t)==1 and t>T_BG) or (sec(t)==3 and T_SN<t<T_WN) else 1.),
 tr=np.array([F2(trk(t)) for t in tt],np.float32),tb=np.array([F2(blu(t)) for t in tt],np.float32),bm=np.array([F2(mount(t)) for t in tt],np.float32),strap=np.array([[*a,*c] for a,c,_,_,_ in ST_],np.float32),sag=f(lambda t:strap(t)[2]),hot=f(lambda t:strap(t)[3]),son=f(lambda t:strap(t)[4]),
 scroll=np.array(SCR,np.float32),spinr=f(spin),by=f(BY),ry=f(lambda t:trk(t).translation.y),stress=f(lambda t:ss(T_YK+.75,T_YK+1.3,t) if sec(t)==2 else ss(T_TI,T_BG,t) if sec(t)==1 and t<T_BG else ss(S_[3]+.5,T_SN,t) if sec(t)==3 and t<T_SN else 0),
 ar=f(lambda t:(ss(T_TR+.5,T_TR+.9,t)*(1-ss(T_YK-.4,T_YK-.15,t))) if sec(t)==2 and t<T_YK else 0),ay=f(lambda t:ss(T_YK+.55,T_YK+.85,t) if sec(t)==2 and t>=T_YK else 0),ring=f(ringin),pin=f(pinin),blk=f(lambda t:ss(L0(6)+.45,L0(6)+1.15,t) if sec(t)==6 else 0),zone=f(lambda t:ss(T_PE+1.2,T_PE+1.9,t) if sec(t)==6 else 0),
 xb=f(lambda t:ss(wd(5,'never'),wd(5,'never')+.25,t) if sec(t)==5 and t<T_H1 else 0),hk=f(lambda t:ss(wd(5,'steel')-.1,wd(5,'steel')+.3,t) if sec(t)==5 and T_H1<=t<T_H2 else 0),shov=np.array([[*shovel(max(t,S_[7]))[0],*shovel(max(t,S_[7]))[1]] for t in tt],np.float32),dig=f(lambda t:shovel(t)[2] if sec(t)==7 and t<T_PU else 0),
 cp=CP.reshape(NF,-1),cf=CF.reshape(NF,-1),belt=belt_track(TR['skin'],lambda t:not OUTC(t) and sec(t) in(0,1,7),lambda t:[np.array(trk(t)@V(*q)) for q in((.80,.70,1.56),(.165,.40,SEAT+.06),(.70,.42,SEAT+.02))]))
write(TR,extra=dict(SWC=list(SWC),SWR=SWR,SWT=SWT,HG=list(HG),DL=DL,FLZ=FLZ,SEAT=SEAT,secs=SECS,who=WHO,RC=list(RC),BM=list(BM),HK=list(HK),HIT=list(HIT_),SINK=SINK,E=dict(BK=T_BK,DR=T_DR,GO=T_GO,TI=T_TI,BG=T_BG,TR=T_TR,YK=T_YK,SN=T_SN,WN=T_WN,D2=T_D2,D3=T_D3,H1=T_H1,H2=T_H2,PE=T_PE,PU=T_PU,EN=T_EN,L6=L0(6),end=TOTAL)))
