# water heater story -> /root/vt/ep2/heater/dat/anim.*     python3 heat.py [--cam|--fit]
OUT='/root/vt/ep2/heater/'; BLEND='/root/vt/brk/man.blend'; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/core.py').read())
QUICK='--cam' in sys.argv; FITS='--fit' in sys.argv; TOTAL=json.load(open('/root/vt/ep2/heat/times.json'))['total']; VT=TOTAL; TOTAL+=1.75+4.6; NF=int(round(TOTAL*30)); hands_on('skin'); b=math.radians; V=lambda x,y,z:Vector((x,y,z))
# ---------- the house: basement floor -2.5, bedroom floor .15, bed against the back wall, the tank three feet from it
BF=-2.5; FZ=.15; HX,HY=.95,1.9; TB=BF+.08; BX=-1.10; MT=FZ+.56; YF=1.42; AN=hd('foot.L').z; HIP=hd('upperleg01.L').z+.02; YP=YF+HIP
T_A,T_ROOF,T_L,T_S=2.60,5.88,27.45,43.70                       # floor bursts, roof bursts, launch from below, shot out of the house
SECS=[0,7.55,29.45,42.02,46.75,48.95,VT+1.75]                          # bed / how it happens / the valve / outside / the man / the test
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]: i-=1
    return i
TZ=K((0,TB),(2.52,TB),(2.60,-1.35),(2.72,-1.05),(3.6,-.35),(4.6,.12),(5.42,.62),(5.60,1.16),(5.88,2.20),(6.3,7.5),(7.0,17.),(7.55,28.))
LN=lambda t:ss(4.72,5.15,t)*(1-ss(5.18,5.52,t))          # it only leans while no floor or ceiling is around it
def tank(t):
    """where the tank's foot is, and its lean"""
    s=sec(t)
    if s==0: r=ss(.0,2.4,t)*(1 if t<2.6 else 0); return [HX+.006*r*math.sin(t*61),HY+.005*r*math.sin(t*73),TZ(t)+.012*r*abs(math.sin(t*47)),.04*math.sin(t*3)*LN(t),.055*LN(t)]
    if s==1:
        if t<T_L: r=.25*ss(17,19.5,t)+.75*ss(19.8,22.2,t); r=r if t<22.35 else 1.; return [HX+.004*r*math.sin(t*57),HY+.004*r*math.sin(t*66),TB+.006*r*abs(math.sin(t*51)),0,0]
        g=t-T_L; return [HX,HY,TB+.35*g+2.3*g**3.0,0,0]
    if s==3:
        if t<T_S: return [HX,HY,TB,0,0]
        g=(t-T_S)/2.35; 
        if g<1: u=max(0,g-.045)/.955; a_=.05; k=(u-a_*(1-math.exp(-u/a_)))/(1-a_*(1-math.exp(-1/a_))); return [HX+(46.-HX)*k,HY+(4.5-HY)*k,2.2+60.*g*(1-g)-1.9*g,.0,k*5.2]      # straight up until it is clear of the roof
        h=t-T_S-2.35; return [46.+1.9*(1-math.exp(-3*h)),4.5,.27+.55*abs(math.sin(min(math.pi,h*5.5)))*math.exp(-2*h),0,5.2+1.08*(1-math.exp(-4*h))]
    return [HX,HY,TB,0,0]
# when its top gets to each thing in the way on the launch from below: joists, ceiling, roof
def when(z): 
    g=0.
    while TB+.35*g+2.3*g**3<z: g+=.001
    return round(T_L+g,3)
T_B2,T_C2,T_R2=when(FZ-.29-1.45),when(2.62-1.45),when(2.18)
# ---------- the man
BYT=(HX-.36,HY); LV0=V(HX-.36,HY,BF+1.345); LVL=.078; T_UP,T_DN=51.80,54.55
lev=lambda t:b(66)*ss(T_UP,T_UP+.35,t)*(1-ss(T_DN,T_DN+.4,t))
SX=HX-.36-LVL-.47; WS=Matrix.Translation((SX,HY+.20,BF))@Matrix.Rotation(b(90),4,'Z'); WSI=WS.inverted()
barP=lambda t:LV0+V(-LVL*math.cos(lev(t)),0,LVL*math.sin(lev(t)))
up=lambda t:(ss(2.72,3.55,t) if t<10 else 1.)
def bedW(t):
    u=up(t); th=lerp(-90,-24,u); z=MT+lerp(.118,.150,u); return Matrix.Translation((BX,YP,z))@Matrix.Rotation(b(th),4,'X')@Matrix.Translation((0,0,-HIP))
def leg_bed(W):
    I=W.inverted()
    for sg,k in((1,'L'),(-1,'R')):
        limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,I@V(BX+.10*sg,YF+AN,MT+.075),I@V(BX+.16*sg,YF+.45,MT+2.)); Rw=Matrix.Rotation(b(-90+8),3,'X'); q=(I.to_3x3()@Rw@(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3().transposed()).to_quaternion(); turn('foot.'+k,q)
def hw(W,k,T,pole,palm,fing,shape): I=W.inverted(); R=I.to_3x3(); return aim(k,I@T,I@pole,R@palm,R@fing,shape)
def blend_hand(k,A,B_,w):
    q=A if w<=0 else B_ if w>=1 else (A[0].lerp(B_[0],w),tuple(x+(y-x)*w for x,y in zip(A[1],B_[1])),mix(A[2],B_[2],w),A[3].lerp(B_[3],w)); arm(k,q[0],q[3]); set_hand(k,*q[1],q[2])
def cand(W,k,T,pole,palm,fing,shape): a_,_=hw(W,k,T,pole,palm,fing,None); I=W.inverted(); return (I@T,a_,mix(shape,shape,0),I@pole)
def pose_bed(t):
    W=bedW(t); u=up(t); br=math.sin(t*1.7); reset(); jolt=math.exp(-max(0,t-2.62)/.16)*(1 if 2.62<t<9 else 0); late=t>40
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b((1.2*br*(1-u)+22*u-14*jolt)*w_)); rx(n,(0,0,1),b((10*u if not late else K((46.6,10),(48.0,4),(49,2))(t))*w_))
    lk=K((0,34),(2.6,30),(2.75,10),(3.3,38),(5.2,44),(7,40))(t) if not late else K((46.6,40),(47.3,44),(47.9,8),(49,2))(t); nd=K((0,4),(2.6,4),(2.8,-6),(3.4,16),(4.6,8),(5.6,-22),(7,-26))(t) if not late else K((46.6,14),(47.35,10),(47.9,26),(49,28))(t)
    rx('neck01',(1,0,0),b(nd*.4)); rx('head',(1,0,0),b(nd*.6)); rx('neck01',(0,0,1),b(lk*.4)); rx('head',(0,0,1),b(lk*.6)); leg_bed(W)
    # asleep: one hand on the blanket over his belly, one beside him.  awake: both hands planted behind him.  after: he checks his own two hands
    zb=MT+.352+.006*br; A={'R':cand(W,'R',V(BX-.02,YP+.13,zb),V(BX-.85,YP+.30,MT+.55),V(0,.1,-1),V(.9,-.35,-.05),mix('relaxed','flat',.5)),'L':cand(W,'L',V(BX+.47,YP-.02,MT+.088),V(BX+.75,YP+.3,MT+.12),V(-.1,0,-1),V(.1,-1,0),mix('relaxed','flat',.4))}
    B_={k:cand(W,k,V(BX+.38*sg,YP+.30,MT+.080),V(BX+.75*sg,YP+.75,MT+.8),V(0,0,-1),V(.75*sg,.3,-.05),mix('brace','flat',.6)) for sg,k in((1,'L'),(-1,'R'))}
    for sg,k in((1,'L'),(-1,'R')):
        if not late: w=ss(2.68,3.9 if k=='L' else 4.25,t); lf=V(0,-.10,0)*math.sin(math.pi*w)+V(.10*sg,0,0)*math.sin(math.pi*w); blend_hand(k,(A[k][0]+lf,*A[k][1:]),(B_[k][0]+lf,*B_[k][1:]),w)
        else:
            sw=.012*math.sin(t*3.1+sg); C=cand(W,k,V(BX+.17*sg,YP-.36+sw,MT+.475+.01*math.sin(t*2.3)),V(BX+.62*sg,YP-.02,MT+.18),V(-.30*sg,.75,.65),V(-.20*sg,-.65,.75),mix('relaxed','brace',.55)); w=ss(47.1,47.95,t); lf=V(.09*sg,-.10,0)*math.sin(math.pi*w); blend_hand(k,(B_[k][0]+lf,*B_[k][1:]),(C[0]+lf,*C[1:]),w)
RELB=None
def fit_lever():
    global SHB,RELB,PLV,off_
    PLV=V(-.55,.55,.80); best=None; R3=WSI.to_3x3(); c=WSI@barP(50.); ax=(R3@V(0,1,0)).normalized()
    for palm in((0,-.4,1),(0,-1,.35),(.3,-.8,.6)):
        for fin in((.6,-.7,.3),(0,-1,.2),(.3,-.8,-.4)):
            stand(50.); 
            try: off,sh,_=hold_bar('R',c,ax,.0075,V(*palm),V(*fin),PLV,h=.045,start='cup',say=False)
            except Exception: continue
            G=handframe('R'); d=bar_d(c,ax,.0075,.045); tips=[d(hskin('R',fsel('R',i,3))).min() for i in(1,2,3)]; al=abs(G.col[0].dot(ax)); q=-al+.7*(abs(_read('R')[1])/45)**2+.5*(abs(_read('R')[0])/70)**2+sum(min(.03,max(0,x))*20 for x in tips)
            if best is None or q<best[0]: best=(q,sh,hold_bar.rel,[round(x*1000) for x in tips],[round(x) for x in _read('R')],round(al,2),palm,fin)
    print('lever grip',best[0],best[3:]); SHB,RELB=best[1],best[2]
def barF(t): R3=WSI.to_3x3(); x=(R3@V(0,1,0)).normalized(); z=V(0,0,1); y=z.cross(x).normalized(); z=x.cross(y); A=Matrix((x,y,z)).transposed().to_4x4(); A.translation=WSI@barP(t); return A
def stand(t):
    reset(); w=ss(50.6,51.6,t); setm('root',Matrix.Translation((0,.02,-.018))@gm('root')); sway=math.sin(t*1.3)
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b((3+6*w+.6*sway)*w_)); rx(n,(0,0,1),b(6*w*w_))
    dn=K((48.9,14),(50.4,22),(51.5,14),(52.4,26),(54.4,24),(55.4,6),(57.7,4))(t); lk=K((48.9,-6),(50.4,-10),(51.6,-4),(54.8,-6),(55.6,-34),(57.7,-38))(t); rx('neck01',(1,0,0),b(dn*.4)); rx('head',(1,0,0),b(dn*.6)); rx('neck01',(0,0,1),b(lk*.4)); rx('head',(0,0,1),b(lk*.6))
    for sg,k in((1,'L'),(-1,'R')): f_=V(sg*.13,-.07 if sg>0 else .10,AN); limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,f_,V(sg*.22,-2.2,.5)); R=(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3(); turn('foot.'+k,R.transposed().to_quaternion())
def pose_stand(t):
    stand(t); Id=Matrix.Identity(4); hl=cand(Id,'L',V(.29,-.02+.008*math.sin(t*1.3),HIP-.10),V(.6,1.2,1.1),V(-1,.15,0),V(0,-.25,-1),'relaxed'); arm('L',hl[0],hl[3]); set_hand('L',*hl[1],hl[2])
    h0=cand(Id,'R',V(-.29,-.03,HIP-.09),V(-.6,1.2,1.1),V(1,.15,0),V(0,-.25,-1),'relaxed'); w=ss(50.75,51.62,t)*(1-ss(55.05,55.8,t))
    if w<=0: arm('R',h0[0],h0[3]); set_hand('R',*h0[1],h0[2]); return
    Tl,tb,ov=lock('R',barF(t),RELB,PLV,SHB); HOV.append((round(t,2),round(ov,1))); H=(Tl.copy(),tb,SHB,PLV)
    if w>=1: arm('R',H[0],H[3]); set_hand('R',*H[1],H[2])
    else: blend_hand('R',h0,(H[0]+V(0,.10,.0)*math.sin(math.pi*w),H[1],mix(H[2],'relaxed',min(1,(1-w)*2.2)),H[3]),w)
def lids(c):
    for k in 'LR': rx('orbicularis03.'+k,(1,0,0),b(27*c)); rx('orbicularis04.'+k,(1,0,0),b(-9*c))
blink=lambda t:max(0,1-abs(((t*.37+.2)%1)*2.7-.12)/.10)
HOV=[]; fit_lever()
def POSE(t): (pose_stand if sec(t)>=5 else pose_bed)(t); lids(1-ss(2.66,2.86,t) if t<3.4 else blink(t))
def World(t): return WS if sec(t)>=5 else bedW(t)
def blanket(t,yc,flat):
    """cloth lying over what is under it: heights from his own shape, smoothed, hanging over the sides"""
    from scipy.ndimage import gaussian_filter,maximum_filter
    pose_bed(t); S=skinW(bedW(t)); P=sv(S,'cloth'); W=SKZ['W_cloth'].astype(float); body=W[:,[i for i,n in enumerate(BONES) if any(k in n for k in('upperarm','lowerarm'))]].sum(1)<.3; P=P[body]; P=P if t<3 else P[(P[:,1]<YP-.02)&(P[:,2]<MT+.34)]; nx,ny=56,64; xs=np.linspace(BX-1.02,BX+1.02,nx); ys=np.linspace(YF-.16,yc,ny); H=np.full((nx,ny),MT+.012); dx,dy=xs[1]-xs[0],ys[1]-ys[0]
    foot=np.vstack([sv(S,'shoes')]); P=np.vstack([P,foot]); m=P[:,1]<yc+.02; ix=np.round((P[m,0]-xs[0])/dx).astype(int).clip(0,nx-1); iy=np.round((P[m,1]-ys[0])/dy).astype(int).clip(0,ny-1); np.maximum.at(H,(ix,iy),P[m,2]+.014); H=maximum_filter(H,(5,3)); H=np.maximum(gaussian_filter(H,(1.6,1.6)),H-.006); X,Y=np.meshgrid(xs,ys,indexing='ij'); e=np.abs(X-BX)-.79; H=np.where(e>0,MT+.012-(e*1.9)**1.0,H); X=np.where(e>0,BX+np.sign(X-BX)*(.79+.03*np.minimum(1,e*8)),X); H+=.006*np.sin(X*23+Y*9)*np.sin(Y*17)+(.045*np.exp(-((Y-yc+.05)/.05)**2)+.03*np.exp(-((Y-yc+.17)/.05)**2))*(e<0)*(1 if flat else .3); e2=(YF-.06)-Y; Hm=H.copy(); 
    return np.stack([X,Y,H],-1).astype(np.float32)
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__':
    A=dict(skin=[],hero=[],tank=[]); t0=time.time()
    for i in range(NF): t=i/30; POSE(t); W=World(t); A['skin'].append(skinW(W)[:,:3].reshape(-1)); A['hero'].append(np.array(W)[:3,3]); A['tank'].append(tank(t))
    TR={k:np.array(v_,np.float32) for k,v_ in A.items()}; TR['blk']=np.stack([blanket(1.0,YP+.24,0),blanket(4.5,YP-.10,1)]).reshape(2,-1); np.savez(OUT+'dat/raw.npz',**TR); print('baked',round(time.time()-t0,1),'s; worst grip give',max(HOV,key=lambda q:q[1]))
if not FITS and __name__=='__main__': exec(open(BL+'ep2/heat_cam.py').read())
