# truck on the railroad tracks -> /root/vt/ep3/train/dat/anim.*     python3 train.py [--cam|--fit]
# the track runs along x (train comes from +x), the road along y.  The truck sits across the rails, nose toward -y, his door on the train's side
ST='train'; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep3/base.py').read()); exec(open(BL+'ep2/crowdlib.py').read())
VT=json.load(open(OUT+'times.json'))['total']; TE=VT+.75; TOTAL=TE+4.0; NF=int(round(TOTAL*30))
SECS=[0,4.78,9.18,14.05,18.30,22.98,28.48,35.20,40.96,TE]        # stalled / the key / twenty seconds and out / the wrong way / where it throws the truck / the right way / Utah / the blue sign / run / head on (link)
CUTS=[11.84,12.50,38.56]
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]-1e-6: i-=1
    return i
T4,T5,T6=18.80,26.72,32.94                                       # the three hits
XC=1.8                                                          # middle of the road
def gz(x,y): tk=lerp(-.12,-.30,min(1,max(0,(abs(y)-1.45)/.85))); rd=lerp(0,-.30,min(1,max(0,(abs(x-XC)-4.4)/1.2))); return max(tk,rd)
# ---------- the train: x of its nose
def tx(t):
    s=sec(t)
    if s==0: return 420-22*t
    if s==1: return 300-24*(t-4.78)
    if s==2: return 230-22*(t-9.18)
    if s==3: return 66-13.6*(t-14.05)
    if s==4: return 1.02+(T4-t)*24. if t<T4 else 1.02-K((0,0),(.22,2.6),(1.2,6.6),(4.3,17.5))(t-T4)
    if s==5: return 1.02+(T5-t)*20. if t<T5 else 1.02-K((0,0),(.25,3.2),(1.8,14.5))(t-T5)
    if s==6: return 1.02+(T6-t)*24. if t<T6 else 1.02-K((0,0),(.3,3.2),(1.1,7.4),(1.9,9.4),(2.3,9.9))(t-T6)
    if s==7: return K((35.2,150),(38.6,105),(40.0,64),(40.96,58))(t)
    if s==8: return 92-14.6*(t-40.96)
    return 104-25.2*(t-TE)
CORN=[V(x,y,z) for x in(-1.02,1.02) for y,z in((-1.75,0),(1.80,0),(-2.78,.45),(2.82,.45),(-2.72,1.05),(2.72,1.13))]+[V(x,y,2.0) for x in(-.80,.80) for y in(-.20,.97)]
SCOR=[V(x,y,z) for x in(-.92,.92) for y,z in((-1.4,0),(1.4,0),(-2.3,.35),(2.3,.35),(-2.2,.80),(2.2,.95))]+[V(x,y,1.42) for x in(-.60,.60) for y in(-.35,1.1)]
def thrown(t,T0,C,yaw,roll,pit,hop,gap):
    """a truck shoved down the track: always in front of the train, always on top of the ground"""
    u=max(0,t-T0)
    if u<=0: return Matrix.Identity(4)
    R=Matrix.Rotation(b(yaw(u)),4,'Z')@Matrix.Translation((0,0,.9))@Matrix.Rotation(b(pit(u)),4,'X')@Matrix.Rotation(b(roll(u)),4,'Y')@Matrix.Translation((0,0,-.9)); P=[R@c for c in C]; hx=max(p.x for p in P); lo=min(p.z for p in P); x=min(0,tx(t)-hx-gap(u)); w=ss(1,3.6,-x); return Matrix.Translation((x,.35*w*math.sin(u*1.3),-lo-.10*w+hop(u)))@R
def trk(t):
    s=sec(t)
    if s==0: y=1.9*(1-ss(0,.95,t)*.5-min(1,t/.95)*.5) if t<.95 else 0; q=math.exp(-abs(t-1.0)/.16)*(t>.9); return Matrix.Translation((0,y,0))@Matrix.Rotation(b(1.1*q),4,'X')
    if s==1: j=.010*max(0,math.sin((t-5)*2.4*math.pi*2/2))*(5.2<t<6.4); return Matrix.Translation((.3*j*rnd(t,17,3),0,j*.35*rnd(t,21,5)))
    if s==4: return thrown(t,T4,CORN,K((0,0),(.3,-9),(1.2,-52),(2.8,-128),(4.3,-168)),K((0,0),(.3,-13),(1.0,-62),(2.0,-172),(3.0,-262),(4.3,-336)),K((0,0),(4.3,8)),lambda u:.75*math.sin(math.pi*min(1,u/1.7))+.32*max(0,math.sin(math.pi*min(1,max(0,(u-1.7)/1.0)))),K((0,0),(.3,.05),(1.4,2.2),(4.3,4.5)))
    if s==5: return thrown(t,T5,CORN,K((0,0),(.3,-10),(1.0,-60),(1.8,-120)),K((0,0),(.3,-16),(.9,-90),(1.8,-220)),K((0,0),(1.8,8)),lambda u:.9*math.sin(math.pi*min(1,u/1.4)),K((0,0),(.3,.1),(1.0,2.4),(1.8,5.0)))
    return Matrix.Identity(4)
def car(t): return thrown(t,T6,SCOR,K((0,0),(.3,-8),(1.0,-36),(1.9,-58),(2.4,-60)),K((0,0),(.25,-10),(.6,-4),(1.0,0),(2.4,0)),K((0,0),(2.4,0)),lambda u:.35*math.sin(math.pi*min(1,u/.8)),K((0,0),(.3,.05),(1.2,.55),(2.4,1.2))) if sec(t)==6 else Matrix.Identity(4)
# ---------- getting out of the cab (the same climb-down as the power line story, faster)
LX,LY=2.35,.12; EX=K((12.40,26.90),(12.66,27.22),(13.02,27.95),(13.36,28.95),(14.06,30.95)); T_J,T_LD=29.02,30.62
door=lambda t:b(K((26.90,0),(27.20,16),(27.75,83),(28.0,79),(28.2,80),(60,80))(EX(t))) if sec(t)==2 and t>12.4 else b(80) if sec(t) in(3,4,5,8) else 0.
def doorP(t,u,z): a=door(t); return V(HG.x+u*math.sin(a),HG.y+u*math.cos(a),z)
def climb(q):
    t=EX(q); d=SIT(); a=ss(27.45,28.45,t); c=ss(28.72,T_J,t); f=min(1,max(0,(t-T_J)/(T_LD-T_J))); ld=ss(T_LD,T_LD+.16,t)*(1-ss(T_LD+.2,31.55,t)); yaw=90*ss(27.45,28.2,t)
    P1=V(.58,.12,FLZ+.565); p=PS.lerp(P1,a)+V(0,0,.09*math.sin(math.pi*a)); p.z-=.05*c*(1-ss(T_J,T_J+.2,t))
    if t>=T_J: p=V(lerp(.58,LX-.06,ss(0,1,f)*.35+f*.65),LY,lerp(FLZ+.515,.80,f)+.42*f*(1-f)-.17*ld)
    g=V(.87,LY+.062,FLZ+AN+.030),V(.87,LY-.062,FLZ+AN+.030); aL,aR=ss(27.42,28.22,t),ss(27.62,28.45,t); fl=d['feet'][0].lerp(g[0],aL)+V(-.06*math.sin(math.pi*aL),.10*math.sin(math.pi*aL),.22*math.sin(math.pi*aL)); fr=d['feet'][1].lerp(g[1],aR)+V(-.10*math.sin(math.pi*aR),.12*math.sin(math.pi*aR),.22*math.sin(math.pi*aR))
    if t>=T_J: z=lerp(FLZ+AN+.030,AN+.015,ss(.25,1,f))+.35*f*(1-f); x=lerp(.87,LX,f**1.05); fl,fr=V(x+.10*math.sin(math.pi*f),LY+.075,z),V(x-.12*math.sin(math.pi*f),LY-.075,z+.03*math.sin(math.pi*f))
    d.update(p=p,yaw=yaw,lean=lerp(-4.5,24,a)*(1-.75*f)+16*ld,hunch=lerp(6,26,a)-12*f+10*ld,feet=[fl,fr],fp=[-28*(1-a)+8*math.sin(math.pi*f)]*2,look=K((26.9,14),(27.3,30),(28.2,4),(31.7,0))(t),nod=K((26.9,6),(27.4,10),(28.5,20),(30.8,16))(t),knee=lerp(.34,.14,a),kz=lerp(.35,-.1,a)); return d
def lin(p0,p1): 
    p0,p1=V(*p0,0),V(*p1,0); L_=(p1-p0).length; d=(p1-p0)/L_; h=math.degrees(math.atan2(d.x,-d.y)); return lambda s:(p0.x+d.x*s,p0.y+d.y*s,h)
def walkon(path,s,kind='run'):
    d=gait(path,s,kind); d['feet']=[f+V(0,0,gz(f.x,f.y)) for f in d['feet']]; q=sum(gz(d['p'].x+dx,d['p'].y+dy) for dx,dy in((.5,0),(-.5,0),(0,.5),(0,-.5),(0,0)))/5; d['p'].z+=q; return d
P3=lin((-1.55,0),(-60,0)); S3=K((14.05,.3),(15.0,4.3),(18.31,19.6)); P5=lin((1.55,.45),(21.55,20.45)); S5=K((22.98,.1),(24.0,3.6),(28.49,24.)); S8=K((40.96,.2),(41.8,3.0),(TE+.1,25.5)); PD=lin((1.75,6.6),(1.75,-1.2)); SD=K((28.4,7.2),(29.3,6.9),(29.9,6.4),(32.9,.55),(33.6,.0),(60,0))
HX,HY=-4.15,6.05
def st(t):
    s=sec(t); n=math.sin(t*1.9)
    if s<=1 or (s==2 and t<12.40):
        d=SIT(); j=math.exp(-abs(t-1.0)/.25) if s==0 else 0; d['lean']+=6*j+(5*ss(4.9,5.3,t)*(1-ss(6.5,7.0,t)) if s==1 else 0); d['hunch']+=8*j+1.2*n+(7*ss(4.9,5.3,t)*(1-ss(6.5,7.0,t)) if s==1 else 0); d['look']=K((0,0),(1.2,4),(1.7,-30),(2.6,-28),(3.2,34),(4.7,38),(4.78,-8),(6.4,-10),(6.95,48),(9.0,54),(9.18,40),(10.6,44),(11.2,-12),(11.84,-20),(12.4,14))(t); d['nod']=K((0,2),(1.1,12),(1.7,2),(4.7,0),(4.78,14),(6.3,14),(6.9,2),(11.0,4),(11.7,26),(12.2,24),(12.4,6))(t); return d
    if s==2: return climb(t)
    if s==3: d=walkon(P3,S3(t)); d['look']=K((14,0),(15.4,0),(15.9,-48),(16.5,-50),(17.,0),(60,0))(t); return d
    if s==4: return STAND(-60,-60,0.)
    if s==5: return walkon(P5,S5(t))
    if s==6:                                                     # the trooper walks backward, pulling him
        d=walkon(PD,SD(t),'walk'); d.update(lean=13.+1.5*n,hunch=30.,nod=-6.,look=K((28.4,0),(30.2,0),(30.7,40),(31.4,42),(31.9,0),(60,0))(t),knee=.20); d['p'].z-=.05; return d
    if s==7: x,y=HX,HY; z=gz(x,y); yw_=24. if t<38.555 else 60.; d=STAND(x,y,yw_,lean=1+.5*n,hunch=5+n,look=K((35.2,12),(38.55,14),(38.56,-4),(39.6,12),(60,14))(t),nod=K((35.2,2),(38.5,2),(38.8,8),(39.4,0),(60,0))(t),sp=.115); d['p'].z+=z; yw=Matrix.Rotation(b(yw_),3,'Z'); d['feet']=[V(x,y,0)+yw@V(q*.115,.02*q,AN+.012) for q in(1,-1)]; d['feet']=[f+V(0,0,gz(f.x,f.y)) for f in d['feet']]; return d
    if s==8: return walkon(P5,S8(t))
    return STAND(-60,-60,0.)
KEYP=V(.245,-.318,1.060); key=lambda t:K((0,0),(4.9,0),(5.2,38),(5.55,38),(5.75,0),(5.95,38),(6.30,38),(6.5,0),(60,0))(t)
SHP_KEY=dict(f=[(46,52,20),(56,70,34),(62,78,40),(66,80,42)],sp=.2,th=(.50,.60,.62),tb=(10,14))
def pinch(k,W,c,pole,palm,fing,it=6):
    """thumb and first finger closed on a point"""
    I=W.inverted(); T_=c-V(*fing).normalized()*.13; a_=None
    for _ in range(it): hw(W,k,T_,pole,V(*palm),V(*fing),SHP_KEY); m=(tl('finger2-3.'+k)*.5+tl('finger1-3.'+k)*.5); T_=T_+(c-W@m)
    a_,_=hw(W,k,T_,pole,V(*palm),V(*fing),None); return (I@T_,a_,mix(SHP_KEY,SHP_KEY,0),I@pole)
DHU,DHZ=.46,1.10; DH=lambda t:doorP(t,DHU,DHZ)-V(math.cos(door(t))*.085,-math.sin(door(t))*.085,0); DHA=lambda t:V(math.sin(door(t)),math.cos(door(t)),0)
if not QUICK: fit_wheel(); fit('pull','L',SIT(look=14.),V(HG.x,HG.y+DHU,DHZ)-V(.085,0,0),V(0,1,0),.0125,[(.9,0,-.3),(1,0,.2),(.4,0,-1)],[(.1,-.4,-1),(.3,-.8,-.4),(1,-.4,-.1)],[(.75,.62,.80),(.90,.45,.70)],h=.09)
BUK=V(.165,.33,SEAT+.085)
HO=lambda sg:V(sg*.26,.12,-.02)
VIC=-46.; VGAP=1.28; VX=1.75                                               # how far back the pulled man leans
def vicp(t): d=st(t); return d['p'].x,d["p"].y-.42-VGAP       # his heels
ph=[None]
def pose(t):
    d=st(t); W=torso(d); s=sec(t); I=W.inverted(); ph[0]=None
    if s<=1 or (s==2 and t<12.40):
        wl,wr=wheel(W,'L',0.),wheel(W,'R',0.); 
        if s==0: g=ss(1.15,1.35,t)*(1-ss(1.75,2.0,t)); 
        if s==1:
            g=ss(4.78,4.98,t) if t<6 else 1-ss(6.75,7.2,t); a=b(key(t)); q=pinch('R',W,KEYP+V(0,.046,0),V(-.10,.45,.86),(math.cos(a)*.86,-.35,-.5+math.sin(a)*.6),(math.sin(a)*-.35,-.94,.20)); wr=bl(wr,q,g,V(-.02,.05,.01)) if g<1 else q
        if s==2:
            if t>=11.84 or t>11.4: g=ss(11.55,11.98,t)*(1-ss(12.24,12.40,t)); q=pinch('R',W,BUK+V(0,-.012,.030-.010*ss(12.0,12.07,t)*(1-ss(12.1,12.16,t))),V(-.34,.62,1.05),(.20,.35,-1),(.55,.35,-.75)); wr=bl(wr,q,g,V(-.04,.02,.05))
        setq('L',wl); setq('R',wr); return W
    if s==2:
        e=EX(t); T0=12.40; 
        if e<27.22: q=bl(wheel(W,'L',0.),held('pull','L',W,DH(t),DHA(t)),ss(26.90,27.10,e),V(.02,.05,.02)); setq('L',q); setq('R',wheel(W,'R',0.)); return W
        a=ss(27.22,28.2,e); up=math.sin(math.pi*min(1,max(0,(e-28.6)/2.4))); lo=lambda sg,k:loc(k,V(sg*(.36+.16*up),-.20+.06*up,1.04+.18*up),V(sg*.85,.75,1.0),V(-sg*.5,-.2,-1),V(sg*.35,-1,.10),mix('loose','brace',up)); d0=held('pull','L',W,DH(min(t,12.66)),DHA(min(t,12.66))); setq('L',bl(d0,lo(1,'L'),a,V(0,-.05,.05))); W1=Wm(climb(12.70)); r0=wheel(W,'R',0.); setq('R',bl(r0,lo(-1,'R'),ss(27.30,28.1,e),V(.02,.10,.03))); return W
    if s in(3,5,8): setq('L',swing('L',d['sw'],'run')); setq('R',swing('R',d['sw'],'run')); return W
    if s==6:
        vx,vy=vicp(t); c=b(VIC); sh=V(vx,vy-math.sin(c)*1.30,gz(vx,vy)+math.cos(c)*1.30)          # the man's armpits
        g=lambda sg,k:cand(W,k,sh+HO(sg),V(vx+sg*.62,vy+1.55,.95),V(-sg*.55,-.15,.75),V(-sg*.10,-.95,.10),mix('cup','loose',.5)); setq('L',g(1,'L')); setq('R',g(-1,'R')); return W
    hL,hR=hang('L',t*1.1),hang('R',t*1.3+1)
    if s==7:
        H=gm('head')@REST_['head'].inverted(); pc=H@V(-.137,-.052,1.560); n=(H.to_3x3()@V(1,.10,0)).normalized(); dd=(H.to_3x3()@V(.0,.40,1)).normalized(); p1=loc('R',pc-n*.046-dd*.082,V(-.70,-.05,.95),n,dd,mix('cup','relaxed',.75)); lo_=loc('R',V(-.17,-.36,1.16),V(-.62,.35,.85),V(.35,.45,.85),V(.30,-.75,.45),mix('cup','relaxed',.6)); w=ss(38.75,39.25,t); hR=bl(lo_,p1,w,V(-.05,-.08,0)) if t>36 else lo_; setq('R',hR); F=handframe('R'); pp=palm_c('R')+F.col[2]*.034+F.col[1]*.028; M=F.to_4x4(); M.translation=pp; ph[0]=W@M
    setq('L',hL); setq('R',hR); return W
def INCAB(t): return sec(t)<=1 or (sec(t)==2)
def POSE(t):
    W=pose(t); lids(max(blink(t),0)); return (trk(t)@W) if sec(t)<=1 else W
SHOWN=lambda t:sec(t) not in(4,9)
LOCALM=lambda t:trk(t).inverted() if sec(t)<=1 else None
GROUND=lambda t:{3:-.12,5:None,8:None,6:None,7:-.30}.get(sec(t))
def THINGS(t):
    s=sec(t)
    if s<=1 or (s==2 and t<12.4): return CAB
    if s==2: q=dict(CAB); q.pop('doorin'); q.pop('seatback'); a=door(t); M=Matrix.Translation(HG)@Matrix.Rotation(-a,4,'Z'); q['door']=bx(.10,DL-.04,.54,(0,DL/2,.84),M); return q
    if s in(3,5,8): return dict(truck=bx(1.9,5.5,1.0,(0,0,.9)))
    if s==6: return dict(car=bx(1.8,4.6,.9,(0,0,.6),car(t)))
    if s==7: return dict(mast=cyl((-3.4,4.6,-.3),(-3.4,4.6,4.),.07))
    return {}
SKIPHIT=lambda t,f,a:(f=='seatback' and a in('torso','hips'))
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__': TR=bake(POSE,NF,lambda i,t,W:dict(phone=F2(ph[0]) if ph[0] else np.zeros(12)))
if not FITS and __name__=='__main__': exec(open(BL+'ep3/train_cam.py').read())
