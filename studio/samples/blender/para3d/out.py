exec(open('/home/claude/claudes-choice/studio/samples/blender/para3d/anim.py').read())
QUICK='--cam' in sys.argv; TR={}
if QUICK: Zp=np.load(R_+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
F2=lambda M:np.array(M,float)[:3].reshape(-1)
FL={n:(npv(Z['r_'+n]),npv(Z['A_'+n]),Z['w_'+n]) for n in('mfT','mfB','mfL','mfR','rfT','rfB','rfL','rfR')}
def hinge(n,S,ang): c,A,w=FL[n]; _,M=pt(S,c,w); al=Vector(A[0]); H=Matrix.Translation(Vector(c))@Matrix.Rotation(ang,4,al)@Matrix.Translation(-Vector(c)); return M@np.array(H)
if not QUICK:
    t0=time.time(); A=dict(skin=[],M_red=[],M_pack=[],shoulders=[]); 
    for n in FL: A['M_'+n]=[]
    main=[[],[],[],[]]; sp=[[],[],[],[]]; gh=[]; pc=[[],[]]; fr=dict(main=(0,int(16.6*30)),spare=(int(26.8*30),NF),ghost=(int(9.1*30),int(11.9*30)),pc=(int(T_LAUNCH*30),int(29.9*30))); lastred=None; rel0=None
    for i in range(NF):
        t=i/30; Mr=pose(t); W=World(t); S=skinM(t); A['skin'].append(S[:,:3].reshape(-1))
        rest_red=np.array(W@Mr); k=round(t,4)
        if k in RED: M=np.array(W@RED[k]); lastred=(t,M)
        elif lastred and t>=T_RIP-.05:                  # let go: it's light, so it floats up and away from him
            tt=t-lastred[0]; M=np.array(Matrix.Rotation(tt*5,4,'X')@Matrix.Rotation(tt*3,4,'Z')); c=lastred[1][:3,3]; M[:3,:3]=M[:3,:3]@lastred[1][:3,:3]; M[:3,3]=c+np.array([-1.3*tt,-.9*tt,.2*tt+7*tt*tt])
        else: M=rest_red
        R0=np.eye(4); R0[:3,:3]=npv(AR).T; R0[:3,3]=npv(CR); A['M_red'].append(F2(M@np.linalg.inv(R0)))
        A['M_pack'].append(F2(S[BONES.index('spine01')]))
        shL,_=pt(S,Z['r_shoulderL'],Z['w_shoulderL']); shR,_=pt(S,Z['r_shoulderR'],Z['w_shoulderR']); A['shoulders'].append(np.r_[shL,shR]); Rb=Matrix([list(r) for r in np.array(W@Mr.inverted()@Mr)[:3,:3]]) if False else W.to_3x3()
        wind=(1-ss(29.6,30.4,t))
        for n in FL:
            q=sum(ord(c) for c in n); fA=.16*wind*rnd(t,q,9)+.05; a=0.
            if n=='mfT': a=-.36+.35*fA
            elif n=='mfB': a=.12+.45*fA
            elif n=='mfL': a=(.45+1.2*fA)*1+1.15*(1-wind)
            elif n=='mfR': a=-(.45+1.2*fA)-1.15*(1-wind)
            else:
                op=ss(T_LAUNCH,T_LAUNCH+.14,t); sg={'rfT':-1,'rfB':-1,'rfL':-1,'rfR':1}[n]; a=sg*(1.15*(1-op))+sg*(-.35*op)+1.3*fA*op
            A['M_'+n].append(F2(hinge(n,S,a)))
        if i<fr['main'][1]:
            for q,v in zip(main,main_rig(t,shL,shR,Rb)): q.append(v.reshape(-1))
        Pk=S[BONES.index('spine01')]; PACKP=Pk[:3,:3]@(npv(Z['r_pack'])+np.array([0,.04,.0]))+Pk[:3,3]
        if i>=fr['spare'][0]:
            for q,v in zip(sp,spare_rig(t,shL,shR,Rb)): q.append(v.reshape(-1))
        if fr['ghost'][0]<=i<fr['ghost'][1]: gh.append(ghost_rig(t,(shL+shR)/2,PACKP).reshape(-1))
        if fr['pc'][0]<=i<fr['pc'][1]: g_,b_,c_=pc_rig(t,PACKP); pc[0].append(g_.reshape(-1)); pc[1].append(b_.reshape(-1))
    TR={k:np.array(v,np.float32) for k,v in A.items()}
    for nm,L in zip(('mcanopy','mslider','mriser','mlines'),main): TR['c_'+nm]=np.array(L,np.float32)
    for nm,L in zip(('scanopy','sslider','sriser','slines'),sp): TR['c_'+nm]=np.array(L,np.float32)
    TR['c_ghost']=np.array(gh,np.float32); TR['c_pc']=np.array(pc[0],np.float32); TR['c_bridle']=np.array(pc[1],np.float32); np.savez(R_+'dat/raw.npz',**TR); print('baked',round(time.time()-t0,1),'s')
F0={'mcanopy':0,'mslider':0,'mriser':0,'mlines':0,'scanopy':int(26.8*30),'sslider':int(26.8*30),'sriser':int(26.8*30),'slines':int(26.8*30),'ghost':int(9.1*30),'pc':int(T_LAUNCH*30),'bridle':int(T_LAUNCH*30)}
# ================= topology of the caches
def rib_T(nr,m): return np.concatenate([grid_T(m,2,r*m*2) for r in range(nr)])
TOP=dict(mcanopy=grid_T(MNU,MNV),mslider=grid_T(7,7),mriser=rib_T(4,9),mlines=tube_T(NL,LM,4),scanopy=grid_T(RNU,RNB),sslider=grid_T(7,7),sriser=rib_T(4,9),slines=tube_T(len(SPI),SM,4),ghost=grid_T(70,9),pc=grid_T(44,13),bridle=rib_T(1,24))
lin=lambda h:[((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4)]
def col_main():
    a=np.linspace(-1,1,MNU); c=np.floor((a+1)*4.5).clip(0,8).astype(int); pal=[lin('ff5a14'),lin('f7f3ea'),lin('ff5a14'),lin('ffb000'),lin('ff5a14'),lin('ff5a14'),lin('ffb000'),lin('f7f3ea'),lin('ff5a14')]; return np.repeat(np.array([pal[q] for q in c])[:,None],MNV,1).reshape(-1,3)
def col_sp():
    a=np.linspace(-1,1,RNU); c=np.floor((a+1)*3.5).clip(0,6).astype(int); pal=[lin('ffc400'),lin('f7f8f8'),lin('f7f8f8'),lin('14a3c4'),lin('f7f8f8'),lin('f7f8f8'),lin('ffc400')]; q=np.repeat(np.array([pal[x] for x in c])[:,None],RNB,1); q[:,[0,-1]]=.02; return q.reshape(-1,3)
COL=dict(mcanopy=col_main(),scanopy=col_sp())
# ================= camera
P_=lambda *a:np.array(a,float); o=npv(Z['r_pack']); BX=npv(Z['r_box']); CU=npv(Z['r_cut']); print('box',BX,'cut',CU)
UPZ=P_(0,0,1)
CK=[ # t, frame, eye, look at, lens (vertical degrees), up, lens opening
 (0.0,'W',P_(1.25,-3.95,-1.35),P_(.05,0,1.25),64,UPZ,.004),(2.25,'W',P_(.95,-3.75,-1.45),P_(.02,0,1.22),64,UPZ,.004),
 (3.5,'W',P_(2.55,1.5,4.75),P_(.10,.0,.45),58,UPZ,.004),(6.7,'W',P_(2.25,1.9,4.5),P_(.05,.0,.30),56,UPZ,.004),
 (7.9,'W',P_(.72,2.05,.72),P_(0,.12,.10),40,UPZ,.006),(8.95,'W',P_(.60,1.92,.62),P_(0,.12,.10),39,UPZ,.006),
 (9.9,'W',P_(2.0,4.3,.75),P_(.0,.05,1.25),60,UPZ,.003),(11.1,'W',P_(1.75,4.2,.55),P_(0,.05,1.25),60,UPZ,.003),
 (11.95,'W',P_(-.74,-1.22,.12),P_(-.125,-.12,-.09),36,UPZ,.008),(13.72,'W',P_(-.60,-1.10,.04),P_(-.13,-.12,-.09),36,UPZ,.008),
 (14.35,'W',P_(-1.0,-1.85,.05),P_(-.10,-.05,.10),48,UPZ,.005),(14.72,'W',P_(-1.05,-2.0,.0),P_(-.06,0,.18),50,UPZ,.005),(15.35,'W',P_(-1.15,-2.9,-1.0),P_(0,0,.95),66,UPZ,.003),
 (16.75,'C',P_(.55,-.62,-1.55),P_(.07,-.12,-.06),44,P_(0,-.9,.25),.006),(19.2,'C',P_(.42,-.50,-1.30),P_(.09,-.10,-.06),42,P_(0,-.9,.25),.006),
 (19.95,'C',P_(1.95,.25,-.05),P_(0,0,.02),48,P_(0,-.75,.65),.004),
 (20.75,'P',P_(.50,1.30,1.72),P_(0,.13,1.33),40,UPZ,.006),(21.7,'P',P_(.38,1.12,1.62),P_(0,.13,1.32),38,UPZ,.006),
 (22.55,'P',BX+P_(.035,.265,.055),BX+P_(.004,.0,.0),30,UPZ,.003),(24.86,'P',BX+P_(.024,.250,.034),BX+P_(.000,0,.002),29,UPZ,.0025),
 (25.26,'P',CU+P_(.020,.062,-.125),CU+P_(.0,.004,0),30,P_(0,1,.45),.0012),(26.55,'P',CU+P_(.012,.050,-.108),CU+P_(.0,.006,0),29,P_(0,1,.45),.0011),
 (26.98,'W',P_(.70,1.55,.95),P_(0,.05,.30),52,UPZ,.004),(27.40,'W',P_(1.75,3.9,1.15),P_(0,.05,1.35),64,UPZ,.003),(28.02,'W',P_(3.2,7.3,-.5),P_(0,.1,1.45),66,UPZ,.002),(29.0,'W',P_(3.5,7.5,1.9),P_(0,.1,.75),64,UPZ,.002),(29.36,'W',P_(3.45,7.0,2.3),P_(.4,1.2,-1.0),64,UPZ,.002),(29.6,'W',P_(3.0,5.0,1.2),P_(2.2,3.4,-6.0),64,UPZ,.002)]
CK2=[(29.62,'G',P_(1.75,-4.5,1.3),P_(1.25,-3.0,-.2),60,UPZ,.004),(29.95,'G',P_(1.7,-4.45,.62),P_(0,-.4,2.6),58,UPZ,.004),(30.38,'G',P_(1.7,-4.4,.60),P_(0,0,1.28),52,UPZ,.004),(31.15,'G',P_(1.75,-4.0,.75),P_(0,0,1.20),48,UPZ,.005),
 (32.15,'G',P_(2.75,.35,1.45),P_(0,0,1.20),44,UPZ,.005),(33.0,'P',P_(.80,1.42,1.66),P_(-.01,.10,1.30),39,UPZ,.006),(35.2,'P',P_(.30,.95,1.50),P_(-.02,.09,1.27),37,UPZ,.005)]
goff=lambda t:np.array([0,K((29.62,-6.2),(30.0,-2.4),(30.35,-.25),(30.6,0),(40,0))(t),0]) if t>=29.62 else np.array([0,-6.2-(29.62-t)*14,0])
def frame_M(f,t):
    if f=='W': return np.eye(3),np.array(Cpos(t))*.45
    if f=='C': return np.array(Rcam(t)),np.array(Cpos(t))*.6
    if f=='G': return np.eye(3),goff(t)+np.array([0,0,-alt_m(t)])
    k=min(NF-1,max(0,t*30)); i=int(k); w=k-i; M=TR['M_pack'][i]*(1-w)+TR['M_pack'][min(NF-1,i+1)]*w; M=M.reshape(3,4); return M[:,:3],M[:,3]
def camera(t):
    C=CK if t<29.61 else CK2; i=0
    while i<len(C)-2 and t>C[i+1][0]: i+=1
    a,b=C[i],C[i+1]; u=min(1,max(0,(t-a[0])/(b[0]-a[0]))); w=u*u*(3-2*u) if b[0]-a[0]>1.0 or True else u
    if C is CK and i==len(C)-2: w=u*u
    if C is CK2 and i==0: w=1-(1-u)**2
    def ev(k): Rm,T=frame_M(k[1],t); return Rm@k[2]+T,Rm@k[3]+T,Rm@k[5]
    e0,l0,u0=ev(a); e1,l1,u1=ev(b); L=l0*(1-w)+l1*w; d0,d1=e0-l0,e1-l1; r0,r1=np.linalg.norm(d0),np.linalg.norm(d1); q=Vector(d0/r0).rotation_difference(Vector(d1/r1)); dr=np.array(Quaternion().slerp(q,w)@Vector(d0/r0)); r=math.exp(math.log(r0)*(1-w)+math.log(r1)*w)      # swing round him, never through him
    up=u0*(1-w)+u1*w; up/=np.linalg.norm(up); return np.r_[L+dr*r,L,a[4]*(1-w)+b[4]*w,0,up],a[6]*(1-w)+b[6]*w
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32)
for i in range(NF): cam[i],ap[i]=camera(i/30)
# shake: a hit and a fast decay on the big moments, a light buffet while he falls
for i in range(NF):
    t=i/30; d=np.linalg.norm(cam[i,:3]-cam[i,3:6]); a=.0035*(1-ss(29.6,30.2,t))*(1-ss(22,22.5,t)*(1-ss(26.8,27.1,t)))+sum(h*math.exp(-(t-q)/.16) for q,h in((.05,.012),(1.2,.02),(14.74,.012),(26.8,.010),(28.2,.03),(T_LAND+.02,.012)) if t>=q); j=np.array([rnd(t,3,11),rnd(t,5,12),rnd(t,8,10)]); cam[i,3:6]+=a*d*j
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32)
TR.update(cam=cam,ap=ap,alt=f(alt_m),altft=f(lambda t:ALT(t)),goff=f(lambda t:goff(t)),xr=f(lambda t:.90*ss(7.6,8.2,t)*(1-ss(11.3,11.9,t))+.90*ss(20.3,20.9,t) if t<21 else (.90+.10*ss(22.0,22.5,t) if t<26.86 else 0)),gho=f(lambda t:ss(9.12,9.4,t)*(1-ss(11.10,11.42,t))),
 blade=f(lambda t:K((0,0),(T_FIRE+.32,0),(T_FIRE+.62,.40),(T_SNIP-.06,.62),(T_SNIP+.02,.98),(T_SNIP+.12,1.),(40,1))(t)),fire=f(lambda t:0 if t<T_FIRE+.30 else math.exp(-(t-T_FIRE-.30)/.20)),snip=f(lambda t:0 if t<T_SNIP else K((T_SNIP,0),(T_SNIP+.35,.12),(T_SNIP+.52,.5),(T_LAUNCH,1.),(40,1))(t)),
 near=f(lambda t:.008 if 22.0<t<27.0 else .05),shut=f(lambda t:2.2 if 29.42<t<29.78 else (1.0 if not 22.3<t<26.7 else .5)),flash=f(lambda t:0*t),expo=f(lambda t:1.06+.12*ss(22.2,22.6,t)*(1-ss(26.7,27,t))+.22*ss(24.7,25.1,t)*(1-ss(26.7,27,t))),glow=f(lambda t:ss(16.7,17.0,t)*(1-ss(18.4,18.9,t))*(.6+.4*math.sin(t*16))),redglow=f(lambda t:ss(11.9,12.1,t)*(1-ss(12.8,13.0,t))*(.6+.4*math.sin(t*16))),nsub=f(lambda t:3 if 29.40<t<29.80 else (1.6 if 14.6<t<15.4 or 27.9<t<28.4 or 29.2<t<30.0 or 26.75<t<27.3 else 1)))
def shad(t):
    if 22.3<t<26.75: M=frame_M('P',t); c=M[0]@((BX+CU)/2)+M[1]; return [*c,.17]
    if 11.9<t<14.4 or 16.4<t<19.9 or 20.4<t<=22.3 or 32.7<t: return [0,0,0,1.25]
    if 7.6<t<9.1: return [0,0,0,1.3]
    if t<=16.6: return [0,0,1.1,3.0]
    if t>26.7: return [0,0,1.4,4.2] if t<30.6 else [-.4,0,.2,2.6]
    return [0,0,0,1.5]
TR['shad']=f(shad)
TR['focus']=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1)
J=dict(nf=NF,fps=30,tracks={},geo={}); buf=bytearray()
def put(a):
    while len(buf)%4: buf.append(0)
    q=len(buf); buf.extend(a.tobytes()); return q
for k,v in TR.items():
    if k=='shoulders': continue
    v=np.asarray(v,np.float32); f0=F0.get(k[2:],0) if k.startswith('c_') else 0; v2=v.reshape(len(v),-1); J['tracks'][k]=[put(v2),int(v2.size),v2.shape[1],f0,'f']
for k,T in TOP.items(): J['geo'][k]=dict(idx=[put(T.astype(np.uint32)),int(T.size)],col=[put(COL[k].astype(np.float32)),int(COL[k].size)] if k in COL else None)
json.dump(J,open(R_+'dat/anim.json','w')); open(R_+'dat/anim.bin','wb').write(buf); print('wrote',len(buf)/1e6,'MB')
