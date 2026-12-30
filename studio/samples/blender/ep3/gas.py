# gas in the kitchen -> /root/vt/ep3/gas/dat/anim.*     python3 gas.py [--cam|--fit]
# kitchen: door in the -x wall, switch beside it on the back wall (y=1.80).  street and the two-storey house share the same ground
ST='gas'; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep3/base.py').read())
VT=json.load(open(OUT+'times.json'))['total']; TE=VT+2.0; TOTAL=TE+3.0; NF=int(round(TOTAL*30))
SECS=[0,8.97,12.95,18.12,24.05,29.10,33.55,39.18,44.12,47.55,TE]    # kitchen / the pipe / inside the switch / one spark / the house / the real house / upstairs and down / don'ts / the street / touch nothing / outside again (link)
def sec(t):
    i=len(SECS)-1
    while i and t<SECS[i]-1e-6: i-=1
    return i
SWP=V(-1.02,1.795,1.22)                       # the switch plate in the kitchen: on the back wall, he faces +y to reach it
SW2=V(1.10,1.905,2.92+1.20)                   # upstairs in the other house (floor at 2.92)
T_SW,T_BL=35.02,35.36                         # he flips it / it blows
F2Z=2.92; BZ=-2.30                            # upstairs floor, basement floor
exec(open(BL+'ep2/crowdlib.py').read()); WHO=['A','E','B','D','C']
NBX,NBY=1.04,-.34
nbf=lambda t:lerp(3.1,2.1,ss(37.72,38.85,t))
def nbhand(sg,t):
    """where a neighbor's near hand is (sg +1: the one on his left)"""
    w=WHO[3 if sg>0 else 4]; B_=BD[w]; f0=B_.clips['fallF'][0]; q=nbf(t); a=int(q); P=B_.at(f0+a,f0+a+1,q-a); pt=[x for x in B_.J['parts'] if x['name']=='skin'][0]; P=P[pt['off']:pt['off']+pt['n']]; P=P[(P[:,0]<-.12) if sg>0 else (P[:,0]>.12)]; P=P[P[:,2]>.35]; h=P[P[:,1]<P[:,1].min()+.12].mean(0); y=b(-90. if sg>0 else 90.); return V(sg*NBX+h[0]*math.cos(y)-h[1]*math.sin(y),NBY+h[0]*math.sin(y)+h[1]*math.cos(y),h[2]+.03)
def lin(p0,p1): 
    p0,p1=V(*p0,0),V(*p1,0); L_=(p1-p0).length; d=(p1-p0)/L_; h=math.degrees(math.atan2(d.x,-d.y)); return lambda s:(p0.x+d.x*s,p0.y+d.y*s,h)
PK=lin((-2.75,1.10),(1.2,1.06))               # through the door, along the back wall
WS=K((0,.15),(.6,.80),(1.55,1.62),(2.0,1.72),(60,1.72)); PS_=lin((-1.6,-6.6),(-15.,-6.6))   # down the street (his own way)
WS3=K((44.0,0),(47.6,4.4),(60,8)); NB1,NB2=V(-.62,.30,0),V(.62,.30,0)
def blend(a,b_,w):
    r=dict(a); 
    for k in('yaw','lean','hunch','twist','look','nod','knee','kz'): r[k]=lerp(a[k],b_[k],w)
    r['p']=a['p'].lerp(b_['p'],w); r['feet']=[x.lerp(y,w) for x,y in zip(a['feet'],b_['feet'])]; r['fp']=[lerp(x,y,w) for x,y in zip(a['fp'],b_['fp'])]; return r
def stand(x,y,yaw,sp=.11,**k):
    d=STAND(x,y,yaw,**k); yw=Matrix.Rotation(b(yaw),3,'Z'); z=k.get('z',0.); d['feet']=[V(x,y,0)+yw@V(s*sp,.02*s,AN+.012) for s in(1,-1)]; d.pop('z',None); return d
XT=-1.16                                       # where he stops
def st(t):
    s=sec(t); n=math.sin(t*1.9)
    if s in(0,2,3,7,9):
        w=ss(1.35,2.15,t) if s==0 else 1.; fin=stand(XT,1.05,180.,lean=1.+.6*n,hunch=5+1.2*n+(5*ss(1.7,2.1,t)*(1-ss(2.7,3.1,t)) if s==0 else 0),look=(K((0,0),(1.6,-34),(2.3,-40),(3.0,6),(4.2,4),(5.0,2),(5.7,-30),(9,-34))(t) if s==0 else K((47.5,4),(48.4,2),(49.4,-20),(51,-30),(60,-30))(t)),nod=K((0,0),(1.7,-8),(2.4,-12),(3.1,8),(4.4,10),(5.6,2),(47.5,10),(49,6),(60,0))(t))
        if s==0 and w<1:
            g=gait(PK,WS(t),'walk'); g['yaw']=PK(0)[2]; a=dict(g); a['look']=-6.; a.setdefault('side',0); f2=dict(fin); r=blend(a,f2,w); r['yaw']=lerp(g['yaw'],180.,w); r['sw']=g['sw']; return r
        if s==9 and t>50.2:                    # he turns and walks away from it, back out the door
            u=t-50.2; w=ss(0,.75,u); g=gait(lin((XT,1.05),(-4.2,1.12)),1.05*max(0,u-.25)*ss(.2,.9,u)*1.12,'walk'); r=blend(fin,g,w); r['yaw']=lerp(180.,360-90.,w); r['sw']=g['sw']; return r
        return fin
    if s==6:
        a=stand(SW2.x+.10,SW2.y-.60,180.,lean=1.,hunch=6+n,look=3,nod=8); a['p'].z+=F2Z; a['feet']=[f+V(0,0,F2Z) for f in a['feet']]
        if t<T_BL: return a
        if t<37.62:                             # the floor goes, and he drops with it
            u=t-T_BL; zf=min(.5*7.2*max(0,u-.10)**2,F2Z-BZ-.42); lt=(F2Z-BZ-.42)/7.2*2; tl=.10+math.sqrt(lt); w=ss(.0,.55,u); ld=ss(tl-.05,tl+.14,u); yw=lerp(180.,232.,ss(.05,1.2,u)); x,y=SW2.x+.10-.95*ss(.1,1.2,u),SW2.y-.60-1.35*ss(.1,1.2,u); d=dict(a); wob=math.sin(u*9)
            hp=lerp(HIP-.03,HIP-.30,w); p=V(x,y,F2Z+hp-zf); p.z=lerp(p.z,BZ+.60,ld); R=Matrix.Rotation(b(yw),3,'Z')
            ft=[V(x,y,p.z)+R@V(.20,-.18+.12*wob,-.62),V(x,y,p.z)+R@V(-.17,.10-.10*wob,-.60)]; fl=[V(x,y,BZ)+R@V(.17,-.52,AN+.10),V(x,y,BZ)+R@V(-.16,-.44,AN+.14)]
            d.update(p=p,yaw=yw,lean=lerp(1,-16,w)+lerp(0,-6,ld),hunch=lerp(6,16,w),look=8*wob*(1-ld),nod=lerp(8,14,w),feet=[q.lerp(r_,ld) for q,r_ in zip(ft,fl)],fp=[lerp(0,24,w)*(1-ld)-10*ld,lerp(0,34,w)*(1-ld)-6*ld],knee=.28,kz=.7); d['tilt']=6*wob*(1-ld); return d
        u=ss(37.72,38.85,t); z=lerp(-.98,-.36,u)+.02*math.sin(t*5)*(1-u); return STAND(0,0,0.,p=V(0,.14,z+HIP-.03),lean=6-4*u,hunch=9-3*u,look=8*math.sin(t*2.2),nod=-6+4*math.sin(t*1.6),feet=[V(.10,.10,z+AN-.05),V(-.09,.30,z+AN+.10)],fp=[20.,38.])
    if s==8:
        g=gait(PS_,WS3(t),'walk'); g['look']=K((44,0),(44.8,30),(45.6,24),(46.2,0),(60,0))(t); g['nod']=2; return g
    return stand(0,0,0)
SHP_PT=dict(f=[(12,18,10),(56,74,36),(66,82,42),(70,84,44)],sp=.35,th=(.46,.70,.52),tb=(26,34))          # one finger out, for a switch
def tipat(k,W,tip,pole,palm,fing,shape,it=5):
    """put the index fingertip on a point"""
    I=W.inverted(); T_=tip-V(*fing).normalized()*.17; sh=mix(shape,shape,0)
    for _ in range(it): hw(W,k,T_,pole,V(*palm),V(*fing),sh); T_=T_+(tip-W@tl('finger2-3.'+k))
    a_,_=hw(W,k,T_,pole,V(*palm),V(*fing),None); return (I@T_,a_,sh,I@pole)
ph=[None]; QBL=[None]; _rs={}
def RSC(t):
    """his two hands while the neighbors pull him out: the wrists follow their hands, the wrist angles are smoothed so nothing jerks"""
    if not _rs:
        T_=[37.60+i/30 for i in range(49)]; Q=[]
        for x in T_:
            W=torso(st(x)); up=ss(37.72,38.85,x); f=lambda sg,k:cand(W,k,nbhand(sg,x)+V(-sg*.03,0,-.075),V(sg*.62,.55,lerp(.25,.45,up)),V(0,.25,-1),V(sg*1,-.10,.18),mix('cup','loose',.4)); Q.append((f(1,'L'),f(-1,'R')))
        ker=np.exp(-(np.arange(-9,10)/4.)**2); ker/=ker.sum()
        for h in(0,1): A=np.array([q[h][1] for q in Q]); A=np.stack([np.convolve(np.pad(A[:,c],9,'edge'),ker,'valid') for c in range(3)],1); _rs[h]=[(q[h][0],tuple(a),q[h][2],q[h][3]) for q,a in zip(Q,A)]
    i=max(0,min(47.999,(t-37.60)*30)); a=int(i); return tuple(bl(_rs[h][a],_rs[h][a+1],i-a) for h in(0,1))
def pose(t):
    if sec(t)==6 and T_BL<=t<37.62 and QBL[0] is None: pose(T_BL-1/30)
    d=st(t); W=torso(d); s=sec(t); I=W.inverted(); ph[0]=None; hL,hR=hang('L',t*1.1),hang('R',t*1.3+1)
    if s in(0,2,3,7,9):
        if 'sw' in d and ((s==0 and t<2.15) or s==9):
            w=ss(1.35,2.15,t) if s==0 else 1-ss(0,.75,t-50.2); hL,hR=bl(swing('L',d['sw'],'walk'),hL,w),bl(swing('R',d['sw'],'walk'),hR,w)
        if s==0:
            H=gm('head')@REST_['head'].inverted(); H3=H.to_3x3(); g=ss(1.65,2.15,t)*(1-ss(2.75,3.25,t)); ns=loc('L',H@V(.120,-.195,1.472),V(.62,-.12,.98),H3@V(-.35,.94,.0),H3@V(-.80,-.12,.40),mix('cup','loose',.5)); hL=bl(hL,ns,g,V(.05,-.06,0))
        gap={0:lambda t:lerp(.30,.030,ss(2.95,4.75,t))+.0015*math.sin(t*13)*(t>4.6),2:lambda t:.004,3:lambda t:.004,7:lambda t:.05,9:lambda t:.028+.30*ss(48.9,49.9,t)}[s](t); w=ss(2.75,3.65,t) if s==0 else 1-ss(49.3,50.15,t) if s==9 else 1.
        tip=SWP+V(.0,-.018-gap,-.004); q=tipat('R',W,tip,V(SWP.x+.62,.95,.92),(-.10,-.25,-1),(-.06,1,.06),SHP_PT); hR=bl(hR,q,w,V(-.05,-.05,0))
    elif s==6:
        if t<T_BL:
            f=ss(34.35,34.95,t); fl=ss(T_SW-.10,T_SW,t)*(1-ss(T_SW+.10,T_SW+.3,t)); q=tipat('R',W,SW2+V(0,-.017-.16*(1-f),-.020+.034*ss(T_SW-.07,T_SW+.03,t)),V(SW2.x+.62,SW2.y-.85,F2Z+.92),(-.10,-.25,-1),(-.06,1,.06),SHP_PT); hR=bl(hR,q,ss(33.6,34.3,t),V(-.05,-.05,0)); QBL[0]=hR
        elif t<37.62:
            u=t-T_BL; w=ss(0,.36,u); ld=ss(1.05,1.40,u); hR=QBL[0]; wv=math.sin(u*11); aL=loc('L',V(.50,-.18,1.62+.05*wv),V(.95,.35,1.2),V(.1,-.9,-.3),V(.45,-.15,1),'brace'); aR=loc('R',V(-.52,-.12,1.55-.05*wv),V(-.95,.35,1.2),V(-.1,-.9,-.3),V(-.45,-.15,1),'brace'); eL=loc('L',V(.36,.10,.86),V(.9,.8,1.1),V(-.1,.1,-1),V(.55,-.6,-.1),'flat'); eR=loc('R',V(-.36,.10,.86),V(-.9,.8,1.1),V(.1,.1,-1),V(-.55,-.6,-.1),'flat'); hL,hR=bl(bl(hL,aL,w),eL,ld),bl(bl(hR,aR,w),eR,ld)
        elif t>39.3 or t<37.62: pass
        else:
            hL,hR=RSC(t)
    elif s==8:
        hL,hR=swing('L',d['sw'],'walk'),swing('R',d['sw'],'walk'); H=gm('head')@REST_['head'].inverted(); pc=H@V(-.137,-.052,1.560); n=(H.to_3x3()@V(1,.10,0)).normalized(); dd=(H.to_3x3()@V(.0,.40,1)).normalized(); w=ss(45.55,46.25,t); p1=loc('R',pc-n*.046-dd*.082,V(-.70,-.05,.95),n,dd,mix('cup','relaxed',.75)); hR=bl(hR,p1,w,V(-.05,-.12,0)); setq('R',hR); F=handframe('R'); pp=palm_c('R')+F.col[2]*.034+F.col[1]*.028; M=F.to_4x4(); M.translation=pp; ph[0]=W@M
    setq('L',hL); setq('R',hR); return W
def POSE(t):
    W=pose(t); s=sec(t); lids(max(blink(t),.9*ss(T_BL,T_BL+.08,t)*(1-ss(38.0,38.3,t)) if s==6 else 0)); return W
CUTS=[37.62]
GROUND=lambda t:F2Z if sec(t)==6 and t<T_BL else None if sec(t)==6 else 0.
SHOWN=lambda t:sec(t) in(0,6,8,9)
def THINGS(t):
    s=sec(t)
    if s in(0,9): return dict(backwall=bx(6,.10,2.6,(0,1.855,1.3)),jamb1=bx(.12,.10,2.05,(-2.05,1.74,1.02)),jamb2=bx(.12,.10,2.05,(-2.05,.56,1.02)))
    if s==6 and t<T_BL: return dict(wall=bx(6,.10,2.6,(0,1.965,F2Z+1.3)))
    return {}
TR={}
if QUICK: Zp=np.load(OUT+'dat/raw.npz'); TR={k:Zp[k] for k in Zp.files}
elif not FITS and __name__=='__main__': TR=bake(POSE,NF,lambda i,t,W:dict(phone=F2(ph[0]) if ph[0] else np.zeros(12)))
if not FITS and __name__=='__main__': exec(open(BL+'ep3/gas_cam.py').read())
