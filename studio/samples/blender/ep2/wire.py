# power line story -> /root/vt/ep2/wirest/dat/anim.*     python3 wire.py [--cam|--fit]      truck looks toward -y, driver on +x
OUT='/root/vt/ep2/wirest/'; BLEND='/root/vt/brk/man.blend'; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/core.py').read()); exec(open(BL+'ep2/crowdlib.py').read())
QUICK='--cam' in sys.argv; FITS='--fit' in sys.argv; TOTAL=json.load(open('/root/vt/ep2/wire/times.json'))['total']; VT=TOTAL; TOTAL+=4.6; NF=int(round(TOTAL*30)); hands_on('skin'); b=math.radians; V=lambda x,y,z:Vector((x,y,z)); AN=hd('foot.L').z; HIP=hd('upperleg01.L').z+.02
SECS=[0,14.12,18.62,26.62,31.72,36.82,41.45,VT]                    # inside / ghost: one foot out / phone / the jump / the rings / ghost: one step / the shuffle
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]: i-=1
    return i
FLZ=.58; SEAT=.905; HG=V(.95,-.62,0); DL=1.17                      # cab floor, seat top, door hinge, door length
door=lambda t:0. if t>=VT else b(K((0,0),(14.119,0),(14.12,62),(18.615,62),(18.616,0),(26.90,0),(27.20,16),(27.75,83),(28.0,79),(28.2,80),(60,80))(t))
def doorP(t,u,z): a=door(t); return V(HG.x+u*math.sin(a),HG.y+u*math.cos(a),z)
SWC=V(.42,-.20,1.255); SWR=.185; SWT=b(26)                         # steering wheel
swF=lambda an:SWC+V(math.cos(an)*SWR,math.sin(an)*SWR*math.sin(SWT),math.sin(an)*SWR*math.cos(SWT))
PS=V(.42,.30,SEAT+.105)                                           # pelvis in the seat
LX=2.62; LY=.12                                                   # where he lands
T_J,T_LD=29.02,30.62
# ---------- body path: pelvis, turn, lean, back, feet
def shuffle(t):
    """tiny steps: one foot slides a hand's width, then the other catches up"""
    ph=max(0,(t-41.6))/.44; k=int(ph); u=ph-k; w=ss(.08,.92,u); st=.125; stop=50.2
    n=min(t,stop); ph=max(0,(n-41.6))/.44; k=int(ph); u=ph-k; w=ss(.08,.92,u); a=(k+1)//2; l=((k//2)+(w if k%2==0 else 1))*st; r=((k//2)+(w if k%2==1 else 0))*st
    return l,r,k,u
X6=lambda t:(LX+1.4) if t<44.62 else 10.15
def st(t):
    if t>=VT: t=.01
    s=sec(t); d=dict(p=PS.copy(),yaw=0.,lean=-9.,hunch=6.,feet=[V(.42+.13,-.47,FLZ+AN+.05),V(.42-.10,-.50,FLZ+AN+.05)],fp=[28.,28.],pole=None)
    if s in(0,2):
        j=(0 if t<.70 else math.exp(-(t-.70)/.5)); d['lean']=-9-5*j; d['hunch']=6+14*j+1.0*math.sin(t*2.1)+(6*ss(4.4,5.3,t)*(1-ss(7.1,7.7,t)) if s==0 else 0); return d
    if s==1: w=ss(14.2,14.75,t); d.update(p=V(1.20,.40,.93+.015*math.sin(t*2)),yaw=90.,lean=10.,hunch=12.,feet=[V(1.50,.48,AN+.015),V(.90,.32,FLZ+AN+.052)],fp=[0,18]); return d
    if s==3:
        a=ss(27.45,28.45,t); c=ss(28.72,T_J,t); f=min(1,max(0,(t-T_J)/(T_LD-T_J))); ld=ss(T_LD,T_LD+.16,t)*(1-ss(T_LD+.2,31.55,t)); yaw=90*ss(27.45,28.2,t)
        P0,P1=PS,V(.58,.12,FLZ+.565); p=P0.lerp(P1,a)+V(0,0,.09*math.sin(math.pi*a)); p.z-=.05*c*(1-ss(T_J,T_J+.2,t)); fx=lerp(.87,LX,f); q=V(lerp(.60,LX-.03,f),LY,0)
        if t>=T_J: h0,h1=FLZ+.515,.80; p=V(lerp(.58,LX-.06,ss(0,1,f)*.35+f*.65),LY,lerp(h0,h1,f)+.62*f*(1-f)+ (HIP-.80-.03)*ss(T_LD+.15,31.5,t)-.17*ld); p.x+=.05*ss(T_LD+.1,31.5,t)
        fL=d['feet'][0]; fR=d['feet'][1]; g=V(.87,LY+.062,FLZ+AN+.030),V(.87,LY-.062,FLZ+AN+.030); aL,aR=ss(27.42,28.22,t),ss(27.62,28.45,t); up=.22*math.sin(math.pi*a); FL_=fL.lerp(g[0],aL)+V(-.06*math.sin(math.pi*aL),.10*math.sin(math.pi*aL),.22*math.sin(math.pi*aL)); FR_=fR.lerp(g[1],aR)+V(-.10*math.sin(math.pi*aR),.12*math.sin(math.pi*aR),.22*math.sin(math.pi*aR))
        if t>=T_J: z=lerp(FLZ+AN+.030,AN+.015,ss(.25,1,f))+.50*f*(1-f); x=lerp(.87,LX,f**1.05); FL_,FR_=V(x,LY+.062,z),V(x,LY-.062,z)
        d.update(p=p,yaw=yaw,lean=lerp(-9,24,a)*(1-.75*f)*(1-ss(T_LD+.2,31.5,t))+16*ld,hunch=lerp(6,26,a)-12*f+10*ld-6*ss(T_LD+.2,31.5,t),feet=[FL_,FR_],fp=[28*(1-a)+10*math.sin(math.pi*f)]*2); return d
    if s==4: d.update(p=V(LX-.01,LY,HIP-.035+.006*math.sin(t*2.4)),yaw=90.,lean=3.,hunch=8+1.2*math.sin(t*2.4),feet=[V(LX,LY+.062,AN+.015),V(LX,LY-.062,AN+.015)],fp=[0,0]); return d
    if s==5: w=ss(37.0,37.75,t); d.update(p=V(LX+.36*w,LY,HIP-.035-.055*w),yaw=90.,lean=4.,hunch=6.,feet=[V(LX+.72*w,LY+.085,AN+.015+.10*math.sin(math.pi*w)),V(LX,LY-.085,AN+.015+.055*w)],fp=[-14*math.sin(math.pi*w),26*w]); return d
    l,r,k,u=shuffle(t); x0=X6(t)-(0 if t<44.62 else shuffle(44.62)[1]); m=(l+r)/2; ro=math.sin(math.pi*u)*(1 if k%2 else -1)*(1 if t<50.2 else 0); e=ss(50.2,50.9,t); d.update(p=V(x0+m-.01,LY+.012*ro,HIP-.05+.02*e),yaw=90.+3*ro,lean=4-3*e,hunch=11-6*e,feet=[V(x0+l,LY+.063,AN+.015),V(x0+r,LY-.063,AN+.015)],fp=[0,0]); return d
def Wm(d): return Matrix.Translation(d['p'])@Matrix.Rotation(b(d['yaw']),4,'Z')@Matrix.Rotation(b(d['lean']),4,'X')@Matrix.Translation((0,0,-HIP))
def hw(W,k,T,pole,palm,fing,shape): I=W.inverted(); R=I.to_3x3(); return aim(k,I@T,I@pole,R@palm,R@fing,shape)
def cand(W,k,T,pole,palm,fing,shape): a_,_=hw(W,k,T,pole,palm,fing,None); I=W.inverted(); return (I@T,a_,mix(shape,shape,0),I@pole)
def loc(k,T,pole,palm,fing,shape): a_,_=aim(k,T,pole,palm,fing,None); return (T,a_,mix(shape,shape,0),pole)
def bl(A,B_,w,arc=V(0,0,0)): 
    if w<=0: return A
    if w>=1: return B_
    return (A[0].lerp(B_[0],w)+arc*math.sin(math.pi*w),tuple(x+(y-x)*w for x,y in zip(A[1],B_[1])),mix(A[2],B_[2],w),A[3].lerp(B_[3],w))
def setq(k,q): arm(k,q[0],q[3]); set_hand(k,*q[1],q[2])
def torso(t):
    t=.01 if t>=VT else t
    d=st(t); W=Wm(d); s=sec(t); reset(); lk,nd={0:(K((0,0),(.6,0),(.85,-4),(1.6,6),(3.6,2),(4.4,34),(5.4,42),(6.9,30),(7.5,0),(9,6),(12,-10),(14.2,0))(t),K((0,4),(.7,2),(.9,10),(4,6),(5.2,14),(7.3,2),(14,2))(t)),1:(K((14.1,10),(15.5,-18),(17,-22),(18.6,-10))(t),K((14.1,14),(16,18),(18.6,16))(t)),2:(K((18.6,0),(19.6,-6),(20.7,-4),(21.1,52),(22.3,50),(23,4),(24.4,-2),(26.7,0))(t),K((18.6,2),(20,6),(21.2,-2),(23,4),(24.6,8),(26.7,6))(t)),3:(K((26.6,14),(27.3,30),(28.2,4),(31.7,0))(t),K((26.6,6),(27.4,10),(28.5,22),(29.6,24),(30.8,26),(31.7,14))(t)),4:(K((31.7,0),(33,-24),(35,26),(36.8,4))(t),20.),5:(0.,14.),6:(K((41.4,0),(47.5,0),(48.6,-22),(49.6,12),(50.4,0),(51.8,-26))(t),K((41.4,24),(47.4,20),(48.4,6),(50.2,10),(51,-4),(51.8,2))(t))}[s]
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b(d['hunch']*w_)); rx(n,(0,0,1),b(lk*.12*w_))
    nk=-d['lean']*.6-d['hunch']*.35; rx('neck01',(1,0,0),b((nd+nk)*.4)); rx('head',(1,0,0),b((nd+nk)*.6)); rx('neck01',(0,0,1),b(lk*.38)); rx('head',(0,0,1),b(lk*.52)); I=W.inverted(); yw=Matrix.Rotation(b(d['yaw']),3,'Z')
    for sg,k,f_,fp in((1,'L',d['feet'][0],d['fp'][0]),(-1,'R',d['feet'][1],d['fp'][1])):
        pol=d['p']+yw@V(sg*(.16 if s not in(0,2) else .34),-2.,.35 if s in(0,2) else -.1); limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,I@f_,I@pol); Rw=yw@Matrix.Rotation(b(fp) if s in(0,2) or fp<0 else b(fp),3,'X') if False else yw@Matrix.Rotation(b(-fp if s in(0,2) or (s==3 and t<T_J) else fp),3,'X'); q=(I.to_3x3()@Rw@(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3().transposed()).to_quaternion(); turn('foot.'+k,q)
    return W,s
GR={}
def fit(name,k,t,c,ax,r,palms,fins,poles,h=.06):
    best=None; W,_=torso(t); I=W.inverted(); R3=I.to_3x3(); c_=I@c; a_=(R3@ax).normalized()
    for po in poles:
        for palm in palms:
            for fin in fins:
                torso(t)
                try: off,sh,_=hold_bar(k,c_,a_,r,(R3@V(*palm)).normalized(),(R3@V(*fin)).normalized(),I@V(*po),h=h,start='cup',say=False)
                except Exception: continue
                rel=hold_bar.rel; G=handframe(k); d=bar_d(c_,a_,r,h); tips=[d(hskin(k,fsel(k,i,3))).min() for i in(1,2,3,4,5)]; rd=_read(k); al=abs(G.col[0].dot(a_)); q=-al+sum(min(.03,max(0,x))*14 for x in tips)+.5*(rd[1]/45)**2+.35*(rd[0]/70)**2
                if best is None or q<best[0]: best=(q,sh,rel,I@V(*po),round(al,2),[round(x*1000) for x in tips],[round(x) for x in rd],V(*po))
    print('grip',name,round(best[0],2),'across',best[4],'tips mm',best[5],'turn/bend/side',best[6]); GR[name]=best
def barM(W,c,ax): I=W.inverted(); x=(I.to_3x3()@ax).normalized(); z=V(0,0,1) if abs(x.z)<.8 else V(0,1,0); y=z.cross(x).normalized(); z=x.cross(y); A=Matrix((x,y,z)).transposed().to_4x4(); A.translation=I@c; return A
def held(name,k,W,c,ax): g=GR[name]; I=W.inverted(); po=I@g[7]; T_,tb,ov=lock(k,barM(W,c,ax),g[2],po,g[1]); HOV.append((round(ov,1),name)); return (T_.copy(),tb,g[1],po)
HOV=[]; tng=lambda an:V(-math.sin(an),math.cos(an)*math.sin(SWT),math.cos(an)*math.cos(SWT)); AL,AR=b(28),b(152)
fit('wheelL','L',2.5,swF(AL),tng(AL),.0175,[(-.25,-1,-.1),(-.6,-.7,-.3),(0,-.8,-.6)],[(-.5,-.5,.7),(-.8,-.5,.2),(-.2,-.8,.5)],[(1.0,.35,.75),(.85,.5,.6)],h=.05)
fit('wheelR','R',2.5,swF(AR),tng(AR),.0175,[(.25,-1,-.1),(.6,-.7,-.3),(0,-.8,-.6)],[(.5,-.5,.7),(.8,-.5,.2),(.2,-.8,.5)],[(-.16,.35,.75),(0.,.5,.6)],h=.05)
DHU,DHZ,DHT=.46,1.10,0.
DH=lambda t:doorP(t,DHU,DHZ)-V(math.cos(door(t))*.085,-math.sin(door(t))*.085,0); DHA=lambda t:V(math.sin(door(t))*math.cos(DHT),math.cos(door(t))*math.cos(DHT),math.sin(DHT))   # inside pull handle, runs along the door
fit('pull','L',6.2,DH(6.2),DHA(6.2),.011,[(.9,0,-.3),(1,0,.2),(.4,0,-1)],[(.1,-.4,-1),(.3,-.8,-.4),(1,-.4,-.1)],[(.75,.62,.80),(.90,.45,.70)],h=.09)
DT=lambda t:doorP(t,.80,1.145); fit('top','R',16.,DT(16.),DHA(16.),.028,[(0,-.3,-1),(.3,-.7,-.7),(-.4,-.6,-.7)],[(.8,-.6,-.2),(.4,-1,0),(1,0,-.3)],[(1.05,-.10,.95),(1.2,.0,1.5)],h=.2)
ph=[None]
hi_=lambda t,s:(1-ss(29.35,30.2,t)) if s==3 else 0
def pose(t):
    t=.01 if t>=VT else t
    W,s=torso(t); I=W.inverted(); ph[0]=None
    CH=gm('spine02')@REST_['spine02'].inverted(); C3=CH.to_3x3(); tk=lambda sg,k,x,y,z:loc(k,CH@V(sg*x,y,z),CH@V(sg*(.62+.25*hi_(t,s)),.10,.80+.22*hi_(t,s)),C3@V(-sg*.35,1,.05),C3@V(-sg*.55,.10,.80),'fist'); hi=(1-ss(29.35,30.2,t)) if s==3 else 0; tk2=lambda sg,k:tk(sg,k,.125+.015*hi,-.262-.0*hi,1.225+.165*hi); tuckL=tk2(1,'L'); tuckR=tk2(-1,'R')
    if s==0:
        wl=held('wheelL','L',W,swF(AL),tng(AL)); wr=held('wheelR','R',W,swF(AR),tng(AR)); dh=held('pull','L',W,DH(t),DHA(t)); g=ss(4.6,5.35,t)*(1-ss(7.15,7.85,t)); q=bl(wl,dh,g,V(.05,.04,.05)); 
        if 0<g<1: q=(q[0],q[1],mix(q[2],'loose',min(1,min(g,1-g)*4)),q[3])
        setq('R',wr); setq('L',q); return W
    if s==1:
        dt=held('top','R',W,DT(t),DHA(t)); setq('R',dt); setq('L',cand(W,'L',W@V(.42,-.12,1.02),W@V(.75,.7,1.0),V(0,-.2,-1),W.to_3x3()@V(.45,-.8,-.2),mix('brace','relaxed',.5))); return W
    if s==2:
        H=gm('head')@REST_['head'].inverted(); pc=H@V(-.126,-.052,1.560); n=(H.to_3x3()@V(1,.10,0)).normalized(); dd=(H.to_3x3()@V(.0,.40,1)).normalized(); w=ss(18.7,19.45,t)*(1-ss(23.9,24.7,t)); T_=pc-n*.046-dd*.082; p1=loc('R',T_,V(-.70,-.05,.95),n,dd,mix('cup','relaxed',.75)); lap=cand(W,'R',PS+V(-.15,-.30,.16),PS+V(-.6,.3,.25),V(.1,.1,-1),V(.15,-1,-.05),'relaxed'); rr=held('wheelR','R',W,swF(AR),tng(AR)); q=bl(rr if t>23 else lap,p1,w,V(-.03,-.10,0)); setq('R',q)
        F=handframe('R'); pp=palm_c('R')+F.col[2]*.034+F.col[1]*.028; M=F.to_4x4(); M.translation=pp; ph[0]=W@M
        wl=held('wheelL','L',W,swF(AL),tng(AL)); st_=cand(W,'L',V(.845,.10,1.36),V(.95,.55,1.0),V(1,0,.05),V(0,-.12,1),mix('brace','flat',.4)); g=ss(20.75,21.25,t)*(1-ss(22.3,22.95,t)); tap=.0 if not g>=1 else -.05*max(0,math.sin((t-21.25)*7.2)); q=bl(wl,(st_[0]+(I.to_3x3()@V(tap,0,0)),*st_[1:]),g,V(0,.05,0)); q=(q[0],q[1],mix(q[2],'loose',min(1,min(g,1-g)*3)) if 0<g<1 else q[2],q[3]); setq('L',q); return W
    if s==3:
        wl=held('wheelL','L',W,swF(AL),tng(AL)) if t<27.5 else None; wr=held('wheelR','R',Wm(st(27.30)),swF(AR),tng(AR)) if t>27.30 and t<28.4 else held('wheelR','R',W,swF(AR),tng(AR)) if t<=27.30 else tuckR; dh=held('pull','L',W,DH(min(t,27.22)),DHA(min(t,27.22))); g=ss(26.62,26.88,t); a=ss(27.22,27.95,t); q=bl(wl,dh,g) if t<27.22 else bl(dh,tuckL,a,V(0,-.06,.04)); setq('L',q); setq('R',bl(wr,tuckR,ss(27.30,28.2,t),V(.04,.12,.02)) if t<28.4 else tuckR); return W
    if s==5: w=ss(37.0,37.75,t); fl=loc('L',V(.31,.14*w,.93),V(.62,1.2,1.1),V(-1,.15,0),V(0,-.35,-1),'loose'); fr=loc('R',V(-.31,-.26*w,.97),V(-.62,.8,.9),V(1,.15,0),V(0,-.6,-.8),'loose'); setq('L',bl(tuckL,fl,w)); setq('R',bl(tuckR,fr,w)); return W
    if s==6:
        e=ss(50.3,51.1,t); hl=loc('L',V(.29,-.03,HIP-.10),V(.6,1.2,1.1),V(-1,.15,0),V(0,-.25,-1),'relaxed'); hr=loc('R',V(-.29,-.03,HIP-.10),V(-.6,1.2,1.1),V(1,.15,0),V(0,-.25,-1),'relaxed'); setq('L',bl(tuckL,hl,e,V(.04,-.05,0))); setq('R',bl(tuckR,hr,e,V(-.04,-.05,0))); return W
    setq('L',tuckL); setq('R',tuckR); return W
def lids(c):
    for k in 'LR': rx('orbicularis03.'+k,(1,0,0),b(27*c)); rx('orbicularis04.'+k,(1,0,0),b(-9*c))
blink=lambda t:max(0,1-abs(((t*.37+.3)%1)*2.7-.12)/.10)
def POSE(t): W=pose(t); lids(max(blink(t),.8*math.exp(-abs(t-.86)/.10))); return W
def path_pts(t,W):
    """the way the power goes through a body, for the two ghost moments"""
    j=lambda n:W@hd(n); s=sec(t)
    if s==1: c=DT(t); return [c,j('finger3-1.R'),j('wrist.R'),j('lowerarm01.R'),j('upperarm01.R'),W@((hd('spine01')+hd('spine02'))*.5),j('spine05'),j('upperleg01.L'),j('lowerleg01.L'),j('foot.L'),V(j('foot.L').x+.05,j('foot.L').y,.0)]
    f=lambda k:V(j('foot.'+k).x+.03,j('foot.'+k).y,0.); return [f('R'),j('foot.R'),j('lowerleg01.R')*.5+j('foot.R')*.5,j('lowerleg01.R'),j('upperleg01.R'),W@(hd('upperleg01.R')*.5+hd('upperleg01.L')*.5+V(0,0,.05)),j('upperleg01.L'),j('lowerleg01.L'),j('lowerleg01.L')*.5+j('foot.L')*.5,j('foot.L'),f('L')]
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__':
    A=dict(skin=[],hero=[],cur=[],phone=[]); t0=time.time()
    for i in range(NF):
        t=i/30; W=POSE(t); A['skin'].append(skinW(W)[:,:3].reshape(-1)); A['hero'].append(np.array(st(t)['p'])*np.array([1,1,0])); A['cur'].append(np.array(path_pts(t,W)).reshape(-1)); A['phone'].append(F2(ph[0]) if ph[0] else np.zeros(12))
    TR={k:np.array(v_,np.float32) for k,v_ in A.items()}; np.savez(OUT+'dat/raw.npz',**TR); print('baked',round(time.time()-t0,1),'s; worst grip give',max(HOV))
if not FITS and __name__=='__main__': exec(open(BL+'ep2/wire_cam.py').read())
