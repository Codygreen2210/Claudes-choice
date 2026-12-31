# exec'd by ice.py: camera and tracks.  W world, T the truck's spot, I the ice, S the semi
def frame_M(f,t): return (np.eye(3),np.zeros(3)) if f=='W' else (np.eye(3),np.array([X_(t),0,0])) if f=='T' else (np.eye(3),np.array([0,SY(t),0])) if f=='S' else (np.eye(3),np.array([0,SY(T_FALL)+7.7+8.2+scroll(max(t,T_LAND))-scroll(T_LAND),0])) if f=='D' else (np.eye(3),np.array(ice(t)[0].translation))
C_=lambda t,f,e,l,fov=45,ap=.0,*m:(t,f,P_(*e),P_(*l),fov,UPZ,ap,*m); TALL='TALL' in os.environ
e_=1/30
CK=[C_(0,'W',(2.7,-11.1,5.5),(.0,-15.6,4.15),46,.0),C_(T_P,'W',(2.5,-8.8,5.1),(.1,-15.3,4.2),46,.0),C_(T_IN-e_,'W',(2.8,-2.4,3.4),(.3,-10.6,4.3),52,.0),
 C_(T_IN,'W',(.02,.42,1.56),(.34,-6.,2.05),56,.0,'cut'),C_(S_[1]-e_,'W',(.06,.10,1.56),(.38,-3.2,1.66),58,.0),
 C_(S_[1],'T',(-.62,-.36,1.60),(.46,.02,1.27),62,.002,'cut'),C_(T_Y2-e_,'T',(-.50,-.38,1.58),(.44,-.03,1.27),58,.002),
 C_(T_Y2,'W',(-3.9,-8.4,1.0),(1.0,.0,1.0),48,.0,'cut'),C_(S_[2]-e_,'W',(-2.7,-7.6,.8),(1.5,.2,1.1),46,.0),
 C_(S_[2],'W',(3.6,13.4,6.0),(-.1,5.6,3.9),46,.0,'cut'),C_(wd(2,'turned'),'W',(3.9,12.4,5.4),(-.1,5.4,3.95),44,.0),C_(wd(2,'thirteen')-.1,'W',(6.6,10.8,2.6),(1.0,5.6,2.4),48,.0),C_(S_[3]-e_,'W',(6.9,9.8,1.5),(1.1,5.4,2.15),48,.0),
 C_(S_[3],'S',(-3.9,2.6,4.5),(.0,7.0,3.7),46,.0,'cut'),C_(T_LET-.2,'S',(-2.7,5.0,4.45),(.0,7.4,4.1),42,.002),C_(S_[4]-e_,'S',(-3.6,3.8,4.7),(.0,9.0,5.0),46,.0),
 C_(S_[4],'W',(5.6,-17.6,2.5),(.0,-13.4,2.5),50,.0,'cut'),C_(T_FLY-.3,'W',(5.2,-16.6,2.2),(.3,-9.4,2.0),54,.0),C_(S_[5]-e_,'I',(1.9,-3.0,.45),(.0,2.4,-.30),54,.0),
 C_(S_[5],'W',(4.3,-8.2,1.9),(.3,-6.5,2.6),48,.0,'cut'),C_(T_HIT-.15,'W',(3.1,-4.6,2.0),(.3,-.9,1.55),46,.0),C_(T_SEAT-e_,'W',(2.5,-3.9,1.95),(.3,-.6,1.45),44,.0),
 C_(T_SEAT,'T',(-.62,-.30,1.62),(.36,.16,1.22),60,.002,'cut'),C_(T_SH-e_,'T',(-.46,-.34,1.60),(.38,.10,1.24),56,.002),
 C_(T_SH,'W',(.6,-6.4,1.7),(-3.2,-.4,1.2),46,.0,'cut'),C_(T_GN-e_,'W',(-1.0,-4.6,1.9),(-3.1,-.6,1.4),44,.0),C_(T_GN,'W',(-1.2,5.6,2.75),(-1.7,-14.,1.5),48,.0,'cut'),C_(S_[6]-e_,'W',(-1.5,5.0,2.65),(-1.5,-16.,1.6),46,.0),
 C_(S_[6],'T',(-.42,-.36,1.52),(.44,-.02,1.26),56,.002,'cut'),C_(T_FT-e_,'T',(-.18,-.34,1.46),(.44,-.12,1.25),52,.002),
 C_(T_FT,'T',(-.08,-.20,.97),(.31,-.62,.72),62,.001,'cut'),C_(T_OUT-e_,'T',(.0,-.25,.93),(.31,-.63,.73),58,.001),
 C_(T_OUT,'W',(-3.3,-8.8,1.7),(-.1,-1.6,1.35),46,.0,'cut'),C_(S_[7]-e_,'W',(-2.7,-7.8,1.5),(-.1,-.6,1.25),46,.0),
 C_(S_[7],'W',(3.2,8.6,3.3),(.1,-9.,2.0),48,.0,'cut'),C_(T_FALL-.7,'W',(8.2,1.0,8.8),(.0,-36.,1.2),50,.0),C_(T_FALL+.5,'W',(9.0,-54.,4.0),(.0,-67.5,3.0),50,.0),C_(T_LAND+.10,'W',(5.6,-56.5,1.9),(.4,-62.8,.8),50,.0),C_(T_LAND+.55,'D',(5.4,6.0,1.7),(.4,0,.3),50,.0),C_(T_NEAR-.15,'D',(4.6,5.0,1.3),(.4,.5,.3),50,.0),C_(T_NEAR+.35,'W',(4.2,-4.5,1.0),(.2,-2.6,.5),50,.0),C_(S_[8]-e_,'W',(4.4,-6.6,.95),(.3,-1.6,.75),46,.0),
 C_(S_[8],'W',(3.0,-3.0,3.0),(-.05,.9,2.25),46,.0,'cut'),C_(S_[8]+3.0,'W',(2.7,-2.5,2.75),(-.05,1.0,2.3),44,.0),C_(TOTAL,'W',(4.2,-5.2,2.1),(-.1,.6,1.75),46,.0)]
if TALL:          # the same shots, framed for a phone held upright
    TL=[(wd(2,'thirteen')-.1,(8.0,11.6,2.8),(1.3,7.9,2.5),58),(S_[3]-e_,(8.4,10.9,1.5),(1.4,7.9,2.2),58),(S_[4],(2.7,-21.8,2.7),(.15,-12.,2.2),52),(T_FLY-.3,(2.4,-19.6,2.4),(.2,-10.,2.0),52),(S_[5],(2.9,-9.0,1.9),(.2,-1.5,1.75),56),(T_HIT-.15,(2.2,-5.3,2.0),(.28,-.8,1.5),52),(T_SEAT-e_,(1.9,-4.5,1.95),(.28,-.6,1.45),50),(S_[6],(-.44,-.40,1.50),(.43,.0,1.30),66),(T_FT-e_,(-.30,-.40,1.46),(.43,-.06,1.27),62),(T_LAND+.10,(4.2,-54.6,2.3),(.4,-61.3,.8),56),(T_GN,(-1.0,6.2,2.9),(-1.9,-14.,1.4),56),(S_[6]-e_,(-1.2,5.7,2.8),(-1.8,-16.,1.5),54)]
    for q,e,l,fo in TL: i=min(range(len(CK)),key=lambda j:abs(CK[j][0]-q)); assert abs(CK[i][0]-q)<1e-6,q; k=list(CK[i]); k[2],k[3],k[4]=P_(*e),P_(*l),fo; CK[i]=tuple(k)
T_NEAR_=T_NEAR
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32)
camera(CK,frame_M,cam,ap,((T_HIT,.05,.22),(T_H2,.03,.2),(T_LAND,.012,.2)))
exec(open(BL+'ep3/whip.py').read()); CU=[(T_IN,1),(S_[1],-1),(T_Y2,1),(S_[2],1),(S_[3],-1),(S_[4],1),(S_[5],-1),(T_SEAT,1),(T_SH,-1),(T_GN,1),(S_[6],1),(T_FT,-1),(T_OUT,1),(S_[7],-1),(S_[8],1)]; [whip(cam,q,g) for q,g in CU]; wp=lambda t:any(q-.27<t<q+.3 for q,_ in CU); sp=np.abs(np.gradient(cam[:,:3],axis=0)).sum(1)*30
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32); on=lambda a,b_,c,d_:(lambda t:ss(a,b_,t)*(1-ss(c,d_,t)))
def shad(t):
    s=sec(t); i=ice(t)[0].translation
    if s==0 and t<T_IN: return [0,(-13 if t<T_P else lerp(-13,-6,ss(T_P,T_IN,t))),2.5,6.5]
    if s==0 or s==1 and t<T_Y2: return [.2,-.4,1.2,2.2]
    if s==2: return [0,6.5,2.2,6.0]
    if s==3: return [0,SY(t)+7.2,4,4.2]
    if s==4: return [0,lerp(-12,-4,ss(S_[4],S_[5],t)),1.5,5.5]
    if s==5: return [.3,-3.5 if t<T_HIT-.4 else -.6,1.4,4.6] if t<T_SEAT else [.3,-.2,1.2,1.6] if t<T_SH else [-3.2,-.3,.8,4.4]
    if s==6: return [.2,-.4,1.1,1.6] if t<T_OUT else [0,-1,.9,4.8]
    if s==7: return [0,-2,1,7] if t<T_FALL-.9 else [0,-64,1.6,9] if t<T_NEAR else [0,-2.5,.6,4.6]
    return [0,.6,1.,4.6]
CP=np.zeros((NF,1,7),np.float32); CF=np.zeros((NF,1,3),np.float32)
exec(open(BL+'ep2/crowdlib.py').read())
for i in range(NF):
    t=i/30; c=BD['C'].clips; s0,n=c['stand']; q=((t*.24)%1)*n; a=int(q); CP[i,0]=[2.35,6.9,0,b(150),0,1,0] if sec(t)==2 else [0,0,-60,0,0,1,0]; CF[i,0]=[s0+a,s0+(a+1)%n,q-a]
I_=[ice(t) for t in tt]
TR.update(cam=cam,ap=ap,near=f(lambda t:.04),shad=f(shad),focus=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1),sec=f(sec),shut=f(lambda t:1.),expo=f(lambda t:.92+.10*math.exp(-abs(t-T_HIT)/.12)),nsub=f(lambda t:2. if wp(t) else 1.7 if sp[min(NF-1,int(t*30))]>7 else 1.3 if sec(t) in(0,4,5) else 1.),
 tr=np.array([F2(trk(t)) for t in tt],np.float32),scroll=f(scroll),steer=f(st_),sy=f(SY),ice=np.array([F2(x[0]) for x in I_],np.float32),bend=f(lambda t:ice(t)[1]),up=f(lambda t:rfoot(t)[1]),
 snow=f(lambda t:K((0,.2),(S_[2],.15),(L0(2)+1.2,1.),(wd(2,'melted')-.1,1.),(wd(2,'froze'),.42),(wd(2,'turned'),.0),(TOTAL,0))(t)),glaze=f(lambda t:ss(wd(2,'froze')-.2,wd(2,'turned')+.3,t) if sec(t)==2 else 1.),
 ft13=f(lambda t:ss(wd(2,'thirteen')-.1,wd(2,'thirteen')+.7,t) if sec(t)==2 else 0),wind=f(lambda t:on(L0(3)+.4,L0(3)+1.4,S_[4]-.05,S_[4])(t) if sec(t)==3 else 0),gap=f(lambda t:ss(wd(7,'hang')-.2 if 0 else S_[7]+1.0,S_[7]+2.6,t)*(1-ss(T_FALL+.2,T_FALL+.8,t)) if sec(t)==7 else 0),
 sweep=f(lambda t:broom(t)[2] if sec(t)==8 else 0),broomB=np.array([[*broom(max(t,S_[8]))[0],*broom(max(t,S_[8]))[1]] for t in tt],np.float32),cp=CP.reshape(NF,-1),cf=CF.reshape(NF,-1),
 belt=belt_track(TR['skin'],lambda t:sec(t)<8,lambda t:[np.array(trk(t)@V(*q)) for q in((.80,.70,1.56),(.165,.40,SEAT+.06),(.70,.42,SEAT+.02))]))
if TALL: OUT=EP+'icet/'
write(TR,extra=dict(SWC=list(SWC),SWR=SWR,SWT=SWT,HG=list(HG),DL=DL,FLZ=FLZ,SEAT=SEAT,secs=SECS,GAS=list(GAS),who=WHO,E=dict(P=T_P,IN=T_IN,Y2=T_Y2,LET=T_LET,HIT=T_HIT,SEAT=T_SEAT,SH=T_SH,FT=T_FT,OUT=T_OUT,H2=T_H2,FALL=T_FALL,LAND=T_LAND,NEAR=T_NEAR,ly=SY(T_FALL)+7.7+8.2,end=TOTAL)))
