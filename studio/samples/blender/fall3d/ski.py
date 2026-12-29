# the ski lift story: line physics, the skier's performance, the worker, camera -> dat/anim.json|bin.   python3 ski.py [--cam]
OUT='/root/vt/fall/ski/'; BLEND='/root/vt/para/man.blend'; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/core.py').read())
QUICK='--cam' in sys.argv; TOTAL=json.load(open(OUT+'times.json'))['total']; NF=int(round(TOTAL*30)); hands_on('gloves'); b=math.radians
# ---------- the line. d = metres uphill of the wheel, uphill is -Y
zg=lambda d:.306*((math.hypot(d-14,8)+d-14)/2-1.0623); sl=lambda d:(zg(d+.1)-zg(d-.1))/.2; zr=lambda d:zg(d)+3.5+6.5*ss(8,50,d)
v=K((0,2.4),(.40,2.4),(.90,0),(2.42,0),(3.4,-1.5),(4.2,-2.0),(7,-2.6),(10,-3.6),(17,-6.2),(24,-8.2),(27.6,-8.6),(28.6,-4.7),(34,-4.3),(38.6,-4.1),(40.4,-4.6),(43.9,-7.2),(45.72,-7.4),(46.95,-.25),(47.15,0),(70,0)); tg=np.arange(0,TOTAL+1,1/240); vg=np.array([v(t) for t in tg]); og=np.r_[0,np.cumsum((vg[1:]+vg[:-1])/480)]
ag=np.gradient(vg,tg); ag=np.convolve(ag,np.ones(24)/24,'same'); ph=np.zeros(len(tg)); w=0.; p=.03
for i in range(1,len(tg)): w+=(-9.8/2.75*math.sin(p)-ag[i]/2.75*math.cos(p)-.55*w)/240; p+=w/240; ph[i]=p
off0=lambda t:float(np.interp(t,tg,og)); phi=lambda t:float(np.interp(t,tg,ph)); T_LIFT=34.40; T_DROP=35.27; T_SL=38.60; SP=14.; D1=130.; D2=15.6
seg=lambda t:0 if t<20 else 1
hs=lambda t:D1+off0(t)-off0(0) if seg(t)==0 else D2+off0(t)-off0(T_SL)          # where the hero's chair is
off=lambda t:hs(t)%SP                                                              # every chair sits a whole number of gaps from his
PIV=np.array([0,.06,3.60])
def chairM(t,s=None): d=hs(t) if s is None else s; return Matrix.Translation((0,-d,zr(d)))@Matrix.Rotation(-phi(t),4,'X')@Matrix.Translation(Vector(-PIV))
FT={k:(Vector(Z['r_ft'+k]),Matrix([tuple(r) for r in Z['A_ft'+k]])) for k in 'LR'}
def foot_to(k,fwd,up):
    f=Vector(fwd).normalized(); u=Vector(up); u=(u-f*u.dot(f)).normalized(); x=f.cross(u); G=Matrix((x,f,u)).transposed(); R0=FT[k][1].transposed(); cur=(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3(); turn('foot.'+k,((G@R0.transposed())@cur.transposed()).to_quaternion())
# ---------- body
PV=Vector(Z['r_pivot']); LB=Vector(Z['r_lapbar'])
bara=K((T_LIFT-.02,0),(T_LIFT+.12,6),(T_LIFT+.42,58),(T_LIFT+.66,96),(T_LIFT+.76,101),(T_LIFT+.90,97),(T_LIFT+1.1,98)); barM=lambda t:Matrix.Translation(PV)@Matrix.Rotation(-b(bara(t)),4,'X')          # in the chair's space
def bar_at(t,x): M=barM(t); return M@(Vector((x,0,0))+LB-PV),(M.to_3x3()@Vector((1,0,0)))
def body(t):
    reset(); seat=1-ss(T_SL-.05,T_SL+.35,t); lk=K((0,0),(1.0,0),(1.5,-34),(2.2,-20),(2.9,-66),(4.2,-70),(20,-66),(28.4,-72),(31.0,-64),(32.4,-20),(33.4,-58),(34.2,-6),(36,0),(60,0))(t); dn=K((0,6),(.7,16),(1.3,0),(3,4),(28.4,6),(33.8,8),(34.6,-10),(35.2,16),(36.4,30),(38.4,26),(39.2,12),(40,2),(60,0))(t); sway=-phi(t)*20*seat; hunch=K((0,3),(.62,3),(.95,20),(1.5,6),(2.6,4),(3.0,-2),(4,0),(28,3),(34.3,2),(34.8,-7),(35.4,8),(37.6,12),(38.5,26),(38.9,34),(39.4,30),(40.5,14),(42,5),(60,3))(t)+sway*.3
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b(hunch*w_)); rx(n,(0,0,1),b(lk*.42*w_*seat))
    rx('neck01',(0,0,1),b(lk*.18)); rx('head',(0,0,1),b(lk*.36+2*rnd(t,3,1.3))); rx('neck01',(1,0,0),b((dn-hunch*.7)*.4)); rx('head',(1,0,0),b((dn-hunch*.7)*.6+1.5*rnd(t,8,1.7)))
def legs(t):
    st=ss(T_SL+.02,T_SL+.36,t); cr=K((T_SL,.16),(T_SL+.30,.13),(T_SL+.46,.30),(T_SL+.8,.20),(41.5,.10),(44,.05),(60,.045))(t); cha=w_grd(t)
    for s,k in((1,'L'),(-1,'R')):
        a=Vector((.150*s,-.548+.022*rnd(t,s*3,1.5)+.05*math.sin(phi(t)*3),.385+.012*rnd(t,s,1.8))); c=Vector((.150*s,-.03,.088+cr)); p=a.lerp(c,st); limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,p,Vector((.20*s,-1.6,1.15)).lerp(Vector((.24*s,-1.3,.55)),st))
        tip=b(K((0,7),(36.9,7),(37.5,-3),(T_SL,2),(T_SL+.3,8),(60,8))(t)+3*rnd(t,s*2,1.4)*(1-st)); f0=Vector((0,-math.cos(tip),math.sin(tip))); f1=Vector((0,-math.cos(cha),math.sin(cha))); f=f0.lerp(f1,st); foot_to(k,f,(0,f.z,-f.y))
w_grd=lambda t:math.atan(sl(max(1,dfree(t))))-b(tiltf(t)) if t>T_SL else 0.
tiltf=K((T_SL,0),(T_SL+.35,4),(60,4))                               # he leans uphill a little after landing
dfree=lambda t:D2+.24-(K((T_SL,0),(T_SL+.15,.36),(T_SL+.3,.74),(T_SL+.5,1.30),(T_SL+1.0,2.75),(T_SL+1.8,4.5),(42.2,5.7),(43.4,6.0),(60,6.0))(t))
PoL,PoR=Vector((.75,.35,.95)),Vector((-.78,.40,1.0))
# fits: both hands on the lap bar, checked against real skin
PoL,PoR=Vector((.60,.48,.52)),Vector((-.60,.48,.52)); XL,XR=.30,-.30; body(5.); legs(5.); cb,ax=bar_at(5,XL); _,SHL,_=hold_bar('L',cb,ax,.0235,Vector((0,-.15,-1)),Vector((0,-1,.1)),PoL,h=.4); RELL=hold_bar.rel; cb2,_=bar_at(5,XR); _,SHR,_=hold_bar('R',cb2,ax,.0235,Vector((0,-.15,-1)),Vector((0,-1,.1)),PoR,h=.4); RELR=hold_bar.rel; BF=lambda c:Matrix.Translation(c)
# the poles lie on the seat by his right leg, grips at the back; he shoves them off the front
PO_A=Vector((0,.9975,.070)).normalized(); _q=Vector((0,0,1)).rotation_difference(PO_A); push=K((T_DROP-.02,0),(T_DROP+.14,.10),(T_DROP+.30,.34),(T_DROP+.42,.52),(60,.52)); T_FREE=T_DROP+.40
def pole_rest(j,t): q=(-1,1)[j]; return Matrix.Translation(Vector((-.425+.021*q,.075+.03*q-push(t),.7455-.070*push(t)-.10*max(0,push(t)-.36))))@(Quaternion(Vector((1,0,0)),b(26)*ss(.40,.52,push(t)))@_q).to_matrix().to_4x4()
bl3=lambda a,c,w_:tuple(x+(y-x)*w_ for x,y in zip(a,c)); POLE={}; HANDS={}
BTN=Vector((-.145,-.470,1.205))                                       # the red button in the worker's space; its face looks at him (+Y)
def pose(t):
    if 43.3<t<47.45: return worker(t)
    body(t); legs(t); S=None
    # ---- both hands stay locked on the bar while it goes up, then the right shoves the poles off, both go to the seat edge, then out for balance
    up=ss(T_LIFT+.10,T_LIFT+.50,t); go=T_LIFT+.50; tb_=min(t,go); a_=b(bara(tb_)); g1=ss(T_SL-.34,T_SL+.36,t); g2=sm(40.6,43.2,t)
    def free(s,k):                                              # where a loose hand goes: seat edge -> out for balance -> hanging. (wrist point, palm, fingers, shape, elbow)
        A=[Vector((.325*s,-.205+SCOOT(t),.785)),Vector((-.06*s,.10,-1)),Vector((.10*s,-1,-.12)),mix('flat','relaxed',.45),Vector((.80*s,.45,1.10))]
        for o,w_ in(([Vector((.52*s+.03*rnd(t,5*s,2),-.30+.03*rnd(t,6*s,2.2),1.10+.05*rnd(t,7*s,1.9))),Vector((-.1*s,-.15,-1)),Vector((.45*s,-1,.05)),mix('relaxed','brace',.5),Vector((.9*s,.35,1.05))],g1),([Vector((.295*s,-.06,.865)),Vector((-1*s,.10,0)),Vector((.1*s,-.18,-1)),'relaxed',Vector((.55*s,.7,1.1))],g2)): A=[A[0].lerp(o[0],w_),A[1].lerp(o[1],w_),A[2].lerp(o[2],w_),mix(A[3],o[3],w_),A[4].lerp(o[4],w_)]
        return A
    for s,k,X_,sh,rl,po in((1,'L',XL,SHL,RELL,PoL),(-1,'R',XR,SHR,RELR,PoR)):
        c_,_=bar_at(tb_,X_); po=po.lerp(Vector((.72*s,.10,.80)),up); T0,f0,ov=lock(k,BF(c_),rl,po,sh,('X',[-a_*q for q in np.linspace(.25,1.15,19)] if a_>.01 else [0.],lambda q:.6*abs(q+a_*.75))); T0=T0.copy(); HANDS[(k,round(t,3))]=(f0,ov); fr=free(s,k); d0=go+(.0 if s>0 else .0); rel=sm(d0,d0+.44,t)
        if s<0:                                                 # by way of the poles
            hp=[Vector((-.430,.085-push(t)*.86,.812+.05*ss(.30,.5,push(t)))),Vector((0,.05,-1)),Vector((-.05,-1,-.05)),mix('flat','cup',.35),Vector((-.75,.70,1.05))]; w2=sm(T_DROP+.34,T_DROP+.74,t); fr=[hp[0].lerp(fr[0],w2)+Vector((-.06,0,.05))*math.sin(math.pi*w2),hp[1].lerp(fr[1],w2),hp[2].lerp(fr[2],w2),mix(hp[3],fr[3],w2),hp[4].lerp(fr[4],w2)]; rel=ss(d0-.02,d0+.50,t)
        if rel<=0: continue
        Tt=T0.lerp(fr[0],rel)+Vector((.17*s*math.sin(math.pi*rel),-.15*math.sin(math.pi*rel)**.7,-.03*math.sin(math.pi*rel))); pq=po.lerp(fr[4],rel); fa,_=aim(k,Tt,pq,fr[1],fr[2],None); hv=bl3(f0,fa,rel); arm(k,Tt,pq); set_hand(k,*hv,mix(mix(sh,'cup',sm(d0-.06,d0+.08,t)),fr[3],rel))
def worker(t):
    """the lift worker: turns, winds up and slaps the big red button with the flat of his right hand"""
    reset(); h=sm(44.55,45.20,t); hit=45.16; back=ss(46.2,47.2,t); lean=16*h*(1-back*.4)
    for n in('spine04','spine03','spine02'): rx(n,(1,0,0),b(lean/3)); rx(n,(0,0,1),b((-10*(1-h)+13*h)/3))
    rx('neck01',(1,0,0),b(6)); rx('head',(1,0,0),b(10-6*back)); rx('head',(0,0,1),b(-12*back))
    for s,k in((1,'L'),(-1,'R')): limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,Vector((.13*s,-.10*(s<0)-.02+.10*(s>0),.088)),Vector((.2*s,-1.3,.5)))
    arm('L',Vector((.40,-.20,1.02)),Vector((.7,.5,1.1))); set_hand('L',26,-6,0,mix('relaxed','loose',.4)); HANDS[('L',t)]=(26,-6,0)
    pr=.016*ss(hit-.03,hit+.02,t)*(1-ss(46.5,46.9,t)); wind=Vector((-.24,-.16,1.40)); face_=BTN+Vector((0,.040-pr,0)); w_=sm(44.72,hit,t)**1.4; c=wind.lerp(face_,w_)+Vector((0,0,.05*math.sin(math.pi*w_)))+Vector((.02,.06,-.02))*back*0
    T_,f,_=put('R',c,Vector((0,-1,-.02)),Vector((.12,-.05,1)),Vector((-.72,.30,1.0)),mix('brace','flat',.55),(0,-.004,-.0265),ease=2); HANDS[('R',t)]=f
def free_W(t):
    """after he leaves the chair: a short drop, then he slides backward and out to the side"""
    d=dfree(t); x=-K((T_SL,0),(T_SL+.35,.10),(T_SL+1.0,1.15),(T_SL+1.9,3.0),(42.2,4.2),(43.4,4.55),(60,4.6))(t); cr=K((T_SL,.16),(T_SL+.30,.13),(T_SL+.46,.30),(T_SL+.8,.20),(41.5,.10),(44,.05),(60,.045))(t); z=zg(d)-(cr-.044)+.004; yw=K((T_SL,0),(T_SL+.4,2),(T_SL+1.3,24),(42,38),(43.4,44),(60,44))(t); return Matrix.Translation((x,-d,z))@Matrix.Rotation(b(yw),4,'Z')@Matrix.Rotation(b(tiltf(t)),4,'X')
SCOOT=K((36.6,0),(37.3,.09),(38.2,.17),(T_SL,.24),(60,.24))
WK=Matrix.Translation((-2.20,-1.0,0))@Matrix.Rotation(b(90),4,'Z')
def World(t):
    if 43.3<t<47.45: return WK
    if t<T_SL: return chairM(t)@Matrix.Translation((0,-SCOOT(t),0))
    w_=ss(T_SL,T_SL+.34,t); F=free_W(t); g=t-T_SL; c=chairM(t)@Matrix.Translation((0,-.24,0)); cz=c.translation.z-5.2*max(0,g-.10)**2; P=c.translation.lerp(F.translation,w_); P.z=max(F.translation.z,min(P.z,cz)) if t<T_SL+.40 else F.translation.z; Q=c.to_quaternion().slerp(F.to_quaternion(),w_); return Matrix.Translation(P)@Q.to_matrix().to_4x4()
# ---------- bake
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif __name__=='__main__' and '--fit' not in sys.argv:
    A=dict(skin=[],M_chair=[],M_bar=[],M_pole0=[],M_pole1=[],chest=[]); drop=None; t0=time.time()
    for i in range(NF):
        t=i/30; pose(t); W=World(t); S=skinW(W); A['skin'].append(S[:,:3].reshape(-1)); C=chairM(t) if t<41.5 else chairM(41.5); A['M_chair'].append(F2(C)); A['M_bar'].append(F2(C@barM(t))); A['chest'].append(list(W@hd('spine02')))
        for j,q in enumerate((-1,1)):
            if t<T_FREE: M=chairM(t)@pole_rest(j,t); A['_p%d'%j]=(M.copy(),); A.setdefault('_v%d'%j,[None]); A['_v%d'%j][0]=(M.translation-A.get('_l%d'%j,M.translation))*30; A['_l%d'%j]=M.translation.copy()
            else:
                g=t-T_FREE; M0=A['_p%d'%j][0]; vel=A['_v%d'%j][0]; c=M0.translation+vel*g*.9+Vector((-.25*(j==0),0,-4.9*g*g)); R_=Matrix.Rotation(b(150)*g*(1+.25*j),3,'X')@Matrix.Rotation(-.5*g*q,3,'Y')@M0.to_3x3(); low=min(c.z,(c+R_@Vector((0,0,-1.1))).z); stop='_s%d'%j
                if stop not in A and low<zg(-c.y)+.05: A[stop]=(A['_m%d'%j],)
                M=A[stop][0] if stop in A else Matrix.Translation(c)@R_.to_4x4()
            A['_m%d'%j]=M.copy(); A['M_pole%d'%j].append(F2(M))
    TR={k:np.array(v_,np.float32) for k,v_ in A.items() if k[0]!='_'}; np.savez(OUT+'dat/raw.npz',**TR); print('baked',round(time.time()-t0,1),'s')
exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/ski_cam.py').read()) if __name__=='__main__' and '--fit' not in sys.argv else None
