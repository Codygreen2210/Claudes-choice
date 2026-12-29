# escalator story -> /root/vt/ep2/escal/dat/anim.*     python3 esc.py [--cam|--fit]
OUT='/root/vt/ep2/escal/'; BLEND='/root/vt/brk/man.blend'; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/core.py').read()); exec(open(BL+'ep2/crowdlib.py').read())
QUICK='--cam' in sys.argv; FITS='--fit' in sys.argv; TOTAL=json.load(open('/root/vt/ep2/esc/times.json'))['total']; VT=TOTAL; TOTAL+=2.8; NF=int(round(TOTAL*30)); hands_on('skin'); b=math.radians; V=lambda x,y,z:Vector((x,y,z))
# ---------- the way the steps go: u = metres from the bottom comb, up
TH=b(30); HT=11.; RC=1.6; FL=.95; ds=.01
def _path():
    pts=[(0.,0.)]; an=[0.]; y=z=0.; 
    def go(n,k,a):
        nonlocal y,z
        for _ in range(int(round(n/ds))): a+=k*ds; y+=math.cos(a)*ds; z+=math.sin(a)*ds; pts.append((y,z)); an.append(a)
        return a
    a=go(FL,0,0); a=go(RC*TH,1/RC,a); zc=z; a=go((HT-2*zc)/math.sin(TH),0,TH); a=go(RC*TH,-1/RC,TH); a=go(FL,0,0); return np.array(pts),np.array(an)
PT,PA=_path(); UL=(len(PT)-1)*ds; YT,ZT=PT[-1]; print('length',round(UL,2),'top',round(YT,2),round(ZT,2)); SP=.4064
def pu(u): u=max(-3.,min(UL+3.,u)); i=min(len(PT)-1,max(0,u/ds)); j=min(int(i),len(PT)-2); w=i-j; p=PT[j]*(1-w)+PT[j+1]*w; return np.array([0.,p[0]+min(0,u)+max(0,u-UL),p[1]]),PA[int(round(i))]
# ---------- parts of the story: start, speed curve (m/s)
SEC=[(0.,K((0,.62),(1.95,.62),(2.35,1.5),(3.2,2.7),(4.7,3.2))),(4.62,K((4.6,.55),(9.40,.55),(9.6,1.0),(10.3,2.0))),(10.14,K((10.1,1.0),(12,1.75),(15.4,2.6))),(15.36,K((15.3,2.6),(22.0,2.6),(22.12,1.4),(22.5,.15),(22.62,0),(26.3,0))),(26.1,K((26.,3.0),(30.8,3.0))),(30.62,K((30.6,2.9),(34.42,3.0),(34.55,1.9),(34.86,.12),(34.98,0),(36,0))),(35.66,K((35.6,2.4),(39.72,2.4),(39.85,1.2),(40.1,0),(41,0))),(40.36,K((40.3,2.2),(41.5,2.9),(44.6,3.0))),(44.3,K((44.,2.8),(52,2.8))),(51.42,K((51.4,.62),(58.6,.62)))]
def sec(t):
    i=len(SEC)-1
    while i and t<SEC[i][0]: i-=1
    return i
SG=np.zeros(NF+2); 
for i in range(1,NF+2): t=i/30; SG[i]=SG[i-1]+SEC[sec(t)][1](t)/30
Sg=lambda t:float(np.interp(t*30,np.arange(NF+2),SG)); vel=lambda t:SEC[sec(t)][1](t)
def jerk(t,t0,a=1.,tau=.28): x=t-t0; return 0 if x<0 else a*math.sin(min(x/.16,1)*math.pi/2)*math.exp(-max(0,x-.16)/tau)*math.cos(max(0,x-.16)*5.2)
# ---------- the crowd
NC=64; H1=lambda x,y:(lambda s:s-math.floor(s))(math.sin(x*127.1+y*311.7)*43758.5453); CP=np.zeros((NF,NC,7),np.float32); CF=np.zeros((NF,NC,3),np.float32); CP[...,2]=-50; CP[...,5]=1; WH=[WHOS[i%5] for i in range(NC)]; SCL=[.96+.08*H1(i,9) for i in range(NC)]
UH={0:15.6,5:15.2,9:9.6}                                      # where he stands at the start of his parts
def place(f,i,x,u,clips,yaw=0,pitch=0,z=None,y=None,roll=0): p,_=pu(u); CP[f,i]=[x,p[1] if y is None else y,p[2] if z is None else z,yaw,pitch,SCL[i],roll]; CF[f,i]=clips
def loop(w,c,ph): s,n=BD[w].clips[c]; ph=(ph%1)*n; a=int(ph); return s+a,s+(a+1)%n,ph-a
def fallc(w,k,tt):
    s,n=BD[w].clips['fall'+k]; x=max(0,tt)*12
    if x>13: q=(x-13)*.45; m=q%16; m=m if m<8 else 16-m; x=13+m
    x=min(n-1.001,x); a=int(x); return s+a,s+a+1,x-a
def riders(lo,hi,dens,seed):                                    # step numbers with one or two people
    out=[]; k=int(math.ceil(lo/SP)); side=1
    while k*SP<hi:
        if H1(k,seed)<dens: out.append((k*SP,side)); side=-side
        k+=1
    return out
# where people land: dropped on a height map so nobody sits inside anybody
def pile(n,seed,ids,ymin=-3.3,ymax=-.75):
    G=.05; top=np.zeros((120,120)); r=np.random.default_rng(seed); out=[]
    for j in range(n):
        i=ids[j]; w=WH[i]; best=None
        for _ in range(26):
            k='FBSFB'[int(r.integers(5))]; yaw=r.uniform(-1.25,1.25) if k!='B' else r.uniform(-.8,.8); x=r.uniform(-1.15,1.15); y=r.uniform(ymin,ymax)*(.55+.45*min(1,j/10)); P=BD[w].P[BD[w].clips['fall'+k][0]+17]; R,_t=mtx(0,0,0,yaw,0,SCL[i]); q=P@R.T; ix=((q[:,0]+x)/G+60).astype(int).clip(0,119); iy=((q[:,1]+y)/G+90).astype(int).clip(0,119); lo=np.full((120,120),9.); np.minimum.at(lo,(ix,iy),q[:,2]); m=lo<8; z=max(0,(top[m]-lo[m]).max()-.02); lim=(q[:,1]+y).max(); c=z+max(0,lim+.05)*3+.10*abs(x)
            if best is None or c<best[0]: best=(c,k,yaw,x,y,z,ix,iy,q)
        _,k,yaw,x,y,z,ix,iy,q=best; np.maximum.at(top,(ix,iy),q[:,2]+z); out.append((k,yaw,x,y,z))
    return out
PLAN={}
def crowd(f):
    t=f/30; s=sec(t); t0=SEC[s][0]; dS=Sg(t)-Sg(t0); v=vel(t)
    if s not in PLAN:
        if s in(0,5): L_=[(u,sd) for u,sd in riders(3.5 if s==0 else 7.5,25.2,.93,s+1) if not UH[s]-2.35<u<UH[s]+.55]; PLAN[s]=L_[:NC]
        elif s==1: PLAN[s]=riders(12.,UL+2.4,.7,2)[-26:]
        elif s==2: PLAN[s]=riders(9.6,UL+1.2,.97,3)[:NC]; PLAN[s]=[(u,sd) for u,sd in PLAN[s]]
        elif s==3: PLAN[s]=[]
        elif s in(4,7): L_=riders(.55 if s==4 else 3.1,20,.95,s)[:34 if s==4 else 24]; PLAN[s]=L_; PLAN['p%d'%s]=pile(len(L_),s,list(range(len(L_))))
        elif s==6: PLAN[s]=riders(13.,UL,.55,6)[:24]
        elif s==8: PLAN[s]=[]
        else: PLAN[s]=[(u,sd) for u,sd in riders(1.5,24,.8,11) if not UH[9]-2.35<u<UH[9]+.55]
    for i,(u0,sd) in enumerate(PLAN[s]):
        w=WH[i]; u=u0-dS; x=.245*sd; c='L' if sd>0 else 'R'; ph=H1(i,3)+t*.24; ph2=H1(i,4)+t*.75; r_=loop(w,'ride'+c,ph); p_=loop(w,'pan'+c,ph2); pitch=0
        if s in(4,7) and u<.12:
            # feet reach the comb: down they go, into their own place on the heap
            ta=np.interp(u0-.12,SG[int(t0*30):]-Sg(t0),np.arange(int(t0*30),NF+2)/30); g=t-ta; k,yaw,px,py,pz=PLAN['p%d'%s][i]; e=1-math.exp(-3.4*g); e=min(1,e/(1-math.exp(-3.4*.95))) if g<.95 else 1; hop=.0+pz*min(1,g/.45)+.10*math.sin(math.pi*min(1,g/.6))*(1 if pz>.05 else .4); place(f,i,x+(px-x)*e,0,fallc(w,k,g),yaw*e,0,z=hop if g<.6 else pz,y=.12+(py-.12)*e); continue
        if s==1: m=0 if t<9.45 else ss(9.45,9.8,t)
        elif s==0: m=ss(2.0+.10*H1(i,5),2.45+.2*H1(i,5),t); pitch=-jerk(t,2.02+.06*H1(i,5),b(9))
        elif s==9: m=0
        elif s==6: m=1 if t<40.4 else 0; pitch=jerk(t,39.78,b(12))
        else: m=1
        if s==5: pitch=jerk(t,34.46,b(17))
        if s==2: m=1
        cl=r_ if m<=0 else p_ if m>=1 else (r_[0],p_[0],m)
        if u>UL+2.6 or u<-1.2: continue
        if u<.3 and s in(0,2,9,6): u=max(u,-9)
        place(f,i,x,u,cl,0,pitch)
# ---------- the man
XH=-.235; AN=hd('foot.L').z; HIP=hd('upperleg01.L').z; TS=[0,5,9]
def uh(t): s=sec(t); s=s if s in UH else (0 if t<10 else 5 if t<40 else 9); return UH[s]-(Sg(t)-Sg(SEC[s][0])),s
def heroM(t): u,_=uh(t); p,_a=pu(u); return Matrix.Translation((XH,p[1],p[2]))
SLP=math.tan(TH); RX=-.62-XH; RZ=lambda y:.955+y*SLP          # his right hand rail: always the incline while he is on it
rax=V(0,-math.cos(TH),-math.sin(TH)); PoR=V(-.35,1.2,.9); reset(); limb('upperleg01.L','lowerleg01.L','foot.L',V(.1,0,AN),V(.15,-2,.5)); GY=-.10
def body(t):
    reset(); _,s=uh(t); go=ss(2.0,2.5,t) if s==0 else 0; hold=ss(31.2,31.7,t) if s==5 else 1 if s==9 else 0; plant=ss(31.95,32.35,t) if s==5 else 0; hit=jerk(t,34.46,1.,.34) if s==5 else 0; after=ss(35.0,35.7,t) if s==5 else 0; jk=jerk(t,2.0,1.,.4) if s==0 else 0
    crouch=.02+.055*go+.03*rnd(t,2,2.4)*go+.10*plant*(1-.4*after)+.05*max(0,hit)+(.05*(1-hold) if s==5 else 0); lean=-9*jk-6*go+(-10*plant*(1-after)+30*hit if s==5 else 0)+(-5*(1-hold) if s==5 else 0)
    hunch=4+10*go+(14*plant*(1-.5*after)+16*max(0,hit) if s==5 else 0)+1.2*math.sin(t*2.2); nod=(6-16*go if s==0 else 0)+(8*(1-hold)-10*plant+22*hit+10*after if s==5 else 0)+(4 if s==9 else 0)
    look=K((0,14),(1.6,10),(2.1,-4),(2.7,30),(3.3,-24),(4.4,6))(t) if s==0 else K((30.6,14),(31.2,-26),(31.9,-20),(32.5,4),(34.4,0),(34.9,-6),(35.7,10))(t) if s==5 else K((51.4,-30),(52.4,-26),(53.4,10),(54.6,14),(55.8,-20),(57.2,-6))(t)
    W=Matrix.Translation((0,.02+.04*plant,0))@Matrix.Rotation(b(lean)*.35,4,'X'); setm('root',Matrix.Translation((0,-.05*hit,-crouch))@gm('root'))
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b((hunch+lean*.65)*w_)); rx(n,(0,0,1),b(look*.18*w_)); rx(n,(0,1,0),b((3*go*rnd(t,6,1.9))*w_))
    rx('neck01',(1,0,0),b(nod*.4)); rx('head',(1,0,0),b(nod*.6)); rx('neck01',(0,0,1),b(look*.35)); rx('head',(0,0,1),b(look*.5)); st=ss(0,1,plant)
    fL=V(.10+.03*go,.01,AN+.013); fR=V(-.10-.03*go,-.03,AN+.013); fL=fL.lerp(V(.15,-.352,AN+.013-.203),st)+V(0,0,.09*math.sin(math.pi*st))
    for f_,k,kx in((fL,'L',.2),(fR,'R',-.2)): limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,f_,V(kx,-2.2,.55)); R=(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3(); turn('foot.'+k,R.transposed().to_quaternion())
body(33.); c0=V(RX,GY,RZ(GY)); _,SHR,_=hold_bar('R',c0,rax,.027,V(.6,0,-.8),V(-1,-.3,-.2),PoR,h=.6,start='cup'); REL=hold_bar.rel; body(33.)
def barF(y): x=rax.normalized(); z=V(0,0,1); y_=z.cross(x).normalized(); z=x.cross(y_); A=Matrix((x,y_,z)).transposed().to_4x4(); A.translation=V(RX,y,RZ(y)+.004); return A
def blend_hand(k,A,B_,w):
    if w<=0: q=A
    elif w>=1: q=B_
    else: q=(A[0].lerp(B_[0],w),tuple(x+(y-x)*w for x,y in zip(A[1],B_[1])),mix(A[2],B_[2],w),A[3].lerp(B_[3],w))
    arm(k,q[0],q[3]); set_hand(k,*q[1],q[2]); return q
def pose(t):
    body(t); _,s=uh(t); go=ss(2.0,2.45,t) if s==0 else 0
    def free(sg,k):        # hanging, or thrown out for balance
        A=(V(sg*.29,-.02+.01*math.sin(t*2),HIP-.08),V(sg*.6,1.2,1.1),V(-sg,.15,0),V(0,-.25,-1),'relaxed'); wv=V(sg*(.50+.05*rnd(t,sg,2.6)),-.34+.07*rnd(t,sg*3,2.2),1.16+.09*rnd(t,sg*5,2.4)); B_=(wv,V(sg*1.2,.7,.6),V(-sg*.1,-.5,-.8),V(sg*.5,-.85,.25),mix('brace','relaxed',.35)); r=[]
        for q in(A,B_): a_,_=aim(k,q[0],q[1],q[2],q[3],None); r.append((q[0],a_,mix(q[4],q[4],0),q[1]))
        return r
    L_=free(1,'L'); wl=go if s==0 else (ss(30.0,30.6,t)*(1-.55*ss(35.1,35.7,t)) if s==5 else 0); blend_hand('L',L_[0],L_[1],wl)
    R_=free(-1,'R'); wh=ss(31.15,31.6,t) if s==5 else 1 if s==9 else 0
    if wh<1: q=R_[0] if s==0 and go<=0 else (R_[0][0].lerp(R_[1][0],go if s==0 else 1),tuple(x+(y-x)*(go if s==0 else 1) for x,y in zip(R_[0][1],R_[1][1])),mix(R_[0][2],R_[1][2],go if s==0 else 1),R_[0][3].lerp(R_[1][3],go if s==0 else 1))
    if wh>0: Tl,tb,ov=lock('R',barF(GY),REL,PoR,SHR); H=(Tl.copy(),tb,SHR,PoR); HOV.append((round(t,2),round(ov,1)))
    if wh<=0: blend_hand('R',q,q,0)
    elif wh>=1: arm('R',H[0],H[3]); set_hand('R',*H[1],H[2])
    else: H0=(H[0]+V(.03,.0,.10)*(1-wh),H[1],mix(H[2],'brace',min(1,(1-wh)*2.2)),H[3]); blend_hand('R',q,H0,wh)
HOV=[]
# the hand on the red button: same body, blue shirt, standing on the lower floor facing the stairs
BT=V(-.62,-.52,.62)                                                # button face, looks toward the people walking up to it (-y)
BYW=Matrix.Translation((-.50,-1.12,0))@Matrix.Rotation(b(180),4,'Z')
def poseB(t):
    w=ss(38.55,39.62,t); push=ss(39.62,39.72,t)*(1-ss(40.1,40.4,t)); reset(); setm('root',Matrix.Translation((0,-.02-.06*w,-.03-.10*w))@gm('root'))
    for n in('spine04','spine03','spine02'): rx(n,(1,0,0),b((6+30*w)/3)); rx(n,(0,0,1),b(8*w/3))
    rx('neck01',(1,0,0),b(10*w)); rx('head',(1,0,0),b(12*w)); rx('head',(0,0,1),b(-14+20*w))
    for sg,k in((1,'L'),(-1,'R')): f_=V(sg*.12,-.16*w if sg>0 else .12*w,AN); limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,f_,V(sg*.2,-2.2,.5)); R=(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3(); turn('foot.'+k,R.transposed().to_quaternion())
    I=BYW.inverted(); T=I@BT; p=V(.80,.55,.75); Nn=V(0,-1,-.10)
    # palm heel slaps the button: palm centre lands on the cap
    A=(V(.29,-.04,HIP-.08),V(.7,1.2,1.1),V(-1,.15,0),V(0,-.25,-1)); a_,_=aim('L',*A[:4],None); a0=(A[0],a_,mix('relaxed','relaxed',0),A[1]); off=(0,0,-(.016+.05*(1-ss(39.2,39.62,t))-.012*push)); Tw,tb,G=put('L',T,Nn,V(.25,-.25,1),p,None,off,ease=2); a1=(Tw.copy(),tb,mix('brace','flat',.5),p); blend_hand('L',a0,a1,w)
    a_,_=aim('R',V(-.29,-.03,HIP-.08),V(-.7,1.2,1.1),V(1,.15,0),V(0,-.25,-1),None); set_hand('R',*a_,'relaxed')
def World(t): return BYW if sec(t)==6 else heroM(t)
def lids(c):
    for k in 'LR': rx('orbicularis03.'+k,(1,0,0),b(27*c)); rx('orbicularis04.'+k,(1,0,0),b(-9*c))
blink=lambda t:max(0,1-abs(((t*.37+.55)%1)*2.7-.12)/.10)
def POSE(t): (poseB if sec(t)==6 else pose)(t); lids(blink(t))
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__':
    A=dict(skin=[],hero=[]); t0=time.time()
    for i in range(NF):
        t=i/30; POSE(t); W=World(t); A['skin'].append(skinW(W)[:,:3].reshape(-1)); A['hero'].append(np.array(W)[:3,3]); crowd(i)
    TR={k:np.array(v_,np.float32) for k,v_ in A.items()}; TR['cp']=CP.reshape(NF,-1); TR['cf']=CF.reshape(NF,-1); np.savez(OUT+'dat/raw.npz',**TR); print('baked',round(time.time()-t0,1),'s; worst grip give',max(HOV,key=lambda q:q[1]) if HOV else 0)
if not FITS and __name__=='__main__': exec(open(BL+'ep2/esc_cam.py').read())
