if shot in('span','fall','river'):
    night(.10,2.4,58,-32); river(); hills(520,60,1200); railbridge(); bares(3); g_=random.Random(8)
    for _ in range(260): sd=g_.choice((-1,1)); x=sd*g_.uniform(250,420); y=g_.uniform(-330,320); (None if abs(y)<16 else inst(R.choice(TR),None,(x,y,15.5),(0,0,g_.random()*6),g_.uniform(.8,1.2)))
    SN=[(g_.uniform(0,1),g_.uniform(0,1),g_.uniform(.4,1)) for _ in range(150)]
    def bcam(t,q): look((lerp(150,140,q)+wob(t,.3,.25),lerp(-158,-150,q),lerp(8,11,q)+wob(t,.15,.3,4)),(6,0,43),wob(t,.003,.4,3),27) if not VT else look((lerp(203,197,q)+wob(t,.2,.25),lerp(-78,-74,q),11+wob(t,.15,.3,4)),(24,0,28),wob(t,.003,.4,3),29)
if shot in('span','fall'):
    B_=Bridge()
    def pose(t):
        for i,(c,ln,L_,p0) in enumerate(B_.cars): c.location=p0+V3(ln*.55*math.sin(t*.35+i*1.7),0,0)          # stop and go
        dst=[]; hid=1.
        if shot=='fall':        # Ohio side first, then the rest: down in about a minute, shown quick and from far off
            T0=[.5,.9,1.5,1.9,2.3,2.7,3.1,3.6]
            for (e,a,b,O),t0,sg in zip(B_.g,T0,(1,-1,1,-1,1,-1,1,-1)): u=max(0,t-t0); f=min(1,u/2.6); z=O.z-34*f**1.9*1.25; e.location=(O.x+sg*1.5*f,-3.*f,z); e.rotation_euler=(-.55*f*sg,.34*sg*ss(0,.8,f),.05*sg*f); (dst.append((O.x,-6,3.5,15+16*ss(1.7,3.6,u),.62*ss(1.6,2.1,u)*(1-ss(3.4,6.5,u)))) if u>1.5 else None)
            for (e,x),t0 in zip(B_.tw,(1.2,2.6)): f=ss(0,3.4,max(0,t-t0))**1.6; e.rotation_euler=(-1.35*f,(-.5 if x<0 else .6)*f,0); e.location=(x,0,ZP-16*f**2)
        bcam(t if shot=='span' else t+10,ss(0,12,t) if shot=='span' else 1.); return dict(C=B_.lights(),D=dst)
if shot=='river':        # after. the stone piers, and one light for each of the forty six
    BB=Bridge(False); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith(('seg','tower'))]; LT=[]; g_=random.Random(21)
    while len(LT)<46:
        p=(g_.uniform(-70,128),g_.uniform(-128,-8))
        if all(math.hypot(p[0]-a,(p[1]-b)*.5)>5.5 for a,b in LT) and abs(p[0]-XT)>7: LT.append(p)
    PL_=lamp('POINT',0,(1,.9,.75),2)
    def pose(t):
        q=ss(0,14,t); look((lerp(150,146,q)+wob(t,.3,.25),lerp(-158,-154,q),lerp(11,13,q)+wob(t,.15,.3,4)),(6,0,12),wob(t,.003,.4,3),28) if not VT else look((lerp(203,199,q)+wob(t,.2,.25),lerp(-80,-77,q),15+wob(t,.15,.3,4)),(24,-14,6),wob(t,.003,.4,3),29)
        return dict(C=[(x+.35*t+.5*math.sin(t*.6+i),y+.4*math.sin(t*.5+i*2),.4+.12*math.sin(t*1.2+i),.42,ss(.3+i*.05,1.1+i*.05,t)*(.84+.16*math.sin(t*3.1+i*1.9))) for i,(x,y) in enumerate(LT)],stars=1)
if shot=='deputy':
    [dome(*a) for a in((19,34),)]; night(.045,.9,50,-28); ground(-40,220); tufts(9000,-8,60); bares(); PL=plant(-19,40,.24); forest(-24,170,9.,34,4.8,clear=CLR(-19,38,27)); [domefront(a,b) for a,b,_,_ in DOM]; hills(); WHT=mat('cw',(.42,.42,.43),None,.3,.6); car=Car(2.6,3.2,.12,WHT); HD=heads(car,300,3.0); cyl(car.body,(0,-.30,1.56),.085,.13,mat('bcn',(.5,.02,.02),(2.5,.1,.05)),'z',20); cyl(car.body,(0,-.30,1.485),.10,.03,CHR,'z',20)
    P1=Person('deputy',-.75,.6,.10,2); FL=lamp('SPOT',900,(1,.96,.88),.03,SPH(24)); BC=lamp('SPOT',0,(1,.08,.05),.05,SPH(70)); KW=lamp('AREA',0,(.92,.95,1),2.5); TO=emp(); cyl(TO,(0,0,0),.0165,.17,BLK,'y',18); cyl(TO,(0,.115,0),.030,.06,CHR,'y',20,r2=.022); FC=ball(TO,(0,.146,0),.024,HLM,(1,.3,1)); HT=mat('hat',(.30,.26,.19),None,.8,.2)
    v,f=ringm([(.0,.185,.215,.0),(.012,.180,.210,0),(.014,.100,.118,0),(.07,.097,.115,0),(.115,.080,.100,0),(.122,.030,.05,0)],30); hat=mesh('hat',v,f,HT,P=P1.hd,ix=2); top_=P1.V[P1.W[:,2]>.9][:,2].max(); hat.location=(0,.012,top_-P1.J['neck02'].z-.075); hat.rotation_euler=(.06,0,0)
    def pose(t):
        sw=.42*math.sin(t*.75-.4); P1.pose(0,0,.03,sw*.55,.03,0,0,t,twist=sw*.5); Rz=Matrix.Rotation(P1.yaw+sw,3,'Z'); h0=V3(P1.x,P1.y,0)+Rz@V3(.27,.24,1.02); P1.limb(1,h0,(.8,-.8,-.2)); P1.handto(1,Rz@Matrix.Rotation(.10,3,'X')); P1.put(); bpy.context.view_layer.update(); M=P1.ha[1].matrix_world; g=M@V3(-.030,.004,-.082); dr=(M.to_3x3()@V3(0,1,0)).normalized(); TO.matrix_world=Matrix.Translation(g)@M.to_3x3().to_4x4(); flash(FL,g+dr*.17,dr+V3(0,0,-.01))
        a=t*4.2; BC.data.energy=700; q=car.w((0,-.30,1.62)); flash(BC,q,V3(math.cos(a),math.sin(a),-.06)); d=(co.location-q); d.z=0; bv=max(0,d.normalized().dot(V3(math.cos(a),math.sin(a),0)))**4; key(KW,75,(-4.2,-2.5,3.4),(-.7,.6,1.2)); s_=ss(0,10,t); look((-2.0+.3*s_+wob(t,.02,.5),-3.6+.4*s_,1.65+wob(t,.015,.6,4)),(.65,6,1.55 if not VT else 1.5),wob(t,.006,.5,3),29 if not VT else 30)
        dst=[(3.6+.35*t+dx,33+dy,1.6+dz+.10*t,r_*(.7+.09*t),.55*ss(2.2,4.4,t)*k_) for dx,dy,dz,r_,k_ in((0,0,0,3.4,1),(3.2,2,.5,3.0,.8),(-2.8,1,-.1,2.4,.8))]; return dict(L=[(*q,1,.35+.9*bv,'red',30,.3)]+carL(car,0,.4)+[(*(g+dr*.17),1,.7*clampf(((co.location-g).normalized().dot(dr)+.1)),'white',18,.2)],D=dst,stars=1)
if shot=='grave':          # daylight: three men and a grave, and something gliding out of the trees
    sky((.62,.68,.74),.75,2.6,(1,.95,.86),48,-36); HWD=.0; ground(-40,150,1.2,False); tufts(9000,-9,40,.0,9,.05,.16); bares(); forest(26,140,2.,60,5.0,.85); forest(-6,26,17,30,5.); hills(230,34,600); g_=random.Random(5); M=Moth(); M.o.data.materials[0].node_tree.nodes['Principled BSDF']
    for i in range(26):
        x,y=g_.uniform(-13,13),g_.uniform(3.5,22); 
        if abs(x)<2.6 and y<7: continue
        w_,h_=g_.uniform(.5,.75),g_.uniform(.6,1.05); e=emp(None,(x,y,H(x,y)-.05),(g_.uniform(-.05,.05),g_.uniform(-.05,.05),g_.uniform(-.1,.1))); box(e,(0,0,h_/2),(w_,.13,h_),STN,(0,0,0),.02); (cyl(e,(0,0,h_),w_/2,.13,STN,'y',24) if g_.random()<.6 else None); box(e,(0,0,.05),(w_+.16,.30,.16),STN)
    box(None,(0,2.3,.012),(1.05,2.2,.02),DRK); [box(None,p,s_,DIR,(0,0,0),.02) for p,s_ in(((-.60,2.3,.03),(.16,2.4,.08)),((.60,2.3,.03),(.16,2.4,.08)),((0,1.12,.03),(1.3,.16,.08)))]; v,f=ringm([(-.05,1.05,1.25,0),(.22,.80,1.0,.05),(.42,.48,.62,0),(.55,.14,.2,0)],30); v=v+np.array([[.06*nz(a*3,b*3,.5,4),.06*nz(a*3,b*3,.5,9),0] for a,b,c in v]); mesh('pile',v,f,DIR).location=(1.95,2.6,0)
    for x,y,a,b in((1.70,2.25,.16,.10),(2.25,2.9,-.12,.18)): e=emp(None,(x,y,.18),(a,b,.6)); cyl(e,(0,0,.62),.016,1.15,WOD,'z',12); box(e,(0,0,.02),(.21,.015,.28),STL,(0,0,0),.006); cyl(e,(0,0,1.20),.014,.13,WOD,'x',10)
    P1=Person('digger',-1.35,2.9,-.9); P2=Person('digger2',.95,4.1,2.6); P3=Person('man',-.05,2.35,.2); PS=(P1,P2,P3); SH_=lamp('AREA',0,(1,.95,.88),3)
    def pose(t):
        u=t/6.2; p=V3(lerp(5.5,-3.6,u),lerp(30,-7,u),lerp(10.5,4.3,ss(0,.8,u))+.12*math.sin(t*2)); fl=dict(flap=-2+3*math.sin(t*1.7),lift=9+2*math.sin(t*1.3),bend=.05,cup=.15); d=V3(-9.1,-37,0).normalized(); M.move(p,air=1,fold=.0,pitch=1.30,yaw=math.atan2(-d.x,d.y),trail=1,roll=.10*math.sin(t*.9),t=t,**fl)
        for P,w0,dly in zip(PS,(0,0,-.92),(.7,1.1,1.5)):
            a=ss(dly,dly+.7,t); q=p-V3(P.x,P.y,1.6); az=math.atan2(-q.x,q.y)-P.yaw; az=(az+math.pi)%(2*math.pi)-math.pi; el=math.atan2(q.z,math.hypot(q.x,q.y)); az=max(-1.1,min(1.1,az)); P.pose(0,0,.05*(1-a)-.05*a,az*.75*a,lerp(-.35,min(.75,el*.8),a),0,w0,t,twist=az*.25*a); P.put()
        look((-.3+wob(t,.03,.5),-4.3+.3*u,1.35+wob(t,.02,.6,4)),(.15,6,2.55 if not VT else 2.8),wob(t,.006,.5,3),26 if not VT else 25); return dict(ref=.42)
if shot=='dog':
    night(.055,1.25,50,-28); HWD=0.; ground(-30,150,1.5,False); tufts(13000,2.6,46,.0,7,.10,.30); bares(); forest(48,120,2.,60,5.0,.85); forest(8,48,17,26,5.5); hills(300,40,700); fence(-7.5,-6,60); P1=Person('newell',-.55,.3,-.02,2); FL=lamp('SPOT',0,(1,.96,.88),.03,SPH(26)); KW=lamp('AREA',0,(1,.93,.82),2.); D_=Dog(); K3=lamp('AREA',0,(.92,.95,1),2)
    TO=emp(); cyl(TO,(0,0,0),.0165,.17,BLK,'y',18); cyl(TO,(0,.115,0),.030,.06,CHR,'y',20,r2=.022); ball(TO,(0,.146,0),.024,HLM,(1,.3,1)); EY=V3(1.5,17.5,1.75)
    def pose(t):
        on=ss(1.0,1.15,t); tg=V3(lerp(-5.5,EY.x,ss(1.4,2.9,t)),EY.y,lerp(.6,EY.z,ss(1.4,2.9,t))); h0=V3(P1.x+.29,P1.y+.30,1.10); a=(tg-h0).normalized(); yw=math.atan2(-a.x,a.y); P1.pose(0,0,.02,yw*.7,.04,0,0,t,twist=yw*.5); P1.limb(1,h0,(.8,-.8,-.2)); P1.handto(1,Matrix.Rotation(yw,3,'Z')@Matrix.Rotation(math.asin(a.z),3,'X')); P1.put(); bpy.context.view_layer.update(); M=P1.ha[1].matrix_world; g=M@V3(-.030,.004,-.082); dr=(M.to_3x3()@V3(0,1,0)).normalized(); TO.matrix_world=Matrix.Translation(g)@M.to_3x3().to_4x4(); flash(FL,g+dr*.17,dr); FL.data.energy=6500*on
        u=max(0,t-5.0); s0=V3(.95,1.75,0); d=(V3(EY.x,EY.y,0)-s0).normalized(); w=4.4*max(0,u-.35)+.8*min(u,.35); p=s0+d*w; run=ss(0,.4,u); D_.set((p.x,p.y,H(p.x,p.y)),math.atan2(-d.x,d.y)+(.5*(1-ss(4.3,5.0,t))),u*13.5 if u>0 else .6*math.sin(t*1.7)*.15,run if u>0 else .0); key(K3,48+22*u,(p.x-2.2,p.y-3,3.),(p.x,p.y,.4)); key(KW,46,(-3.0,-3.2,3.0),(-.5,.3,1.2))
        v=on*ss(2.6,2.9,t)*(1-ss(8.6,8.8,t))*(0. if 5.9<(t%7.3)<6.02 else 1.); q=ss(0,9,t); look((.75+wob(t,.02,.5),-3.3+.8*q,1.55+wob(t,.015,.6,4)),(.62,12,.95),wob(t,.006,.5,3),33 if not VT else 31); return dict(E=[(EY.x+k*.105,EY.y,EY.z,.062,v) for k in(-1,1)],L=[(*(g+dr*.17),1,.25*on,'white',16,.2)],stars=1)
if shot=='mom':
    night(.045,.9,50,-28); HWD=0.; ground(-40,120,1.5,False); tufts(9000,2.,40,.0,7,.10,.32); bares(); forest(13,110,2.,50,4.6,.85); forest(-4,13,11,26,5.); car=Car(.35,3.1,math.pi/2,mat('p3',(.30,.30,.31),None,.25,.7)); P1=Person('marcella',-.55,1.05,-.10); T1=Person('tina'); M=Moth(1.75,4.95,math.pi); KW=lamp('AREA',0,(1,.93,.82),1.6); K2=lamp('AREA',0,(1,.95,.86),1.6)
    def pose(t):
        r=ss(1.7,4.6,t); b=ss(2.6,3.3,t); y1=1.05-.45*ss(3.0,4.6,t); P1.y=y1; P1.pose(t*6 if 3.0<t<4.6 else 0,.35*ss(3.0,3.2,t)*(1-ss(4.4,4.6,t)),.02-.10*b,.18-.30*b,.04+.02*r,0,0,t,side=.06); ch=P1.ch
        T1.x,T1.y=P1.x-.245,y1+.05; T1.yaw=P1.yaw-1.15; T1.pose(sit=.62,z0=.98-T1.hz+.10,look=.5*b,t=t,arms=((.9,0,.3),(.9,0,0),(1.2,0,-.5),(.8,0,0))); P1.limb(0,(T1.x+.02,T1.y+.17,1.00),(-1,-.2,-.5)); P1.limb(1,(P1.x+.20,y1+.26,1.10),(1,-.4,-.4)); P1.put(); T1.put(); part(T1,P1,zmin=.2); part(P1,T1,zmin=.3); part(T1,P1,zmin=.2)
        M.move((1.75,4.95),fold=lerp(1.,.62,ss(4.6,6.2,t)),crouch=1-r,z0=0,look=.10*math.sin(t*.6),tilt=.25*(1-r)-.08,yaw=math.pi-.42,flap=-6,t=t); key(KW,64,(-3.2,-2.6,3.0),(-.4,1.3,1.2)); key(K2,58,(2.8,.6,2.9),(1.75,4.9,1.4)); q=ss(0,8,t); look((-1.35+.25*q+wob(t,.02,.5),-2.5+.35*q,1.50+wob(t,.015,.6,4)),(.55,4,1.38 if not VT else 1.25),wob(t,.006,.5,3),31 if not VT else 30); return dict(E=M.glow(ss(.15,.5,r)),stars=1)
def clite(i,c,L,CC):
    if i in(0,1,6): L+=carL(c,.6,.5)
    else: bpy.context.view_layer.update(); M_=c.body.matrix_world; CC+=[(*(M_@Vector(p)),.10,.95,k_) for p,k_ in([(p,'white') for p in c.hlp] if i>5 else [(p,'red') for p in c.tlp])]
if shot=='crowd':
    [dome(*a) for a in((-16,30),(17,52))]; night(.05,1.0,50,-28); ground(-40,260); tufts(9000,-8,60); bares(); PL=plant(-25,92,.28); forest(-24,190,9.,32,4.8,clear=CLR(-25,90,28)); [domefront(a,b) for a,b,_,_ in DOM]; hills(); K_=minis(); CS=[Car(1.35,6+7.6*i,0,None if i%2 else mat('cc%d'%i,(.30,.30,.31),None,.25,.7),False) for i in range(6)]+[Car(-1.35,13+8.2*i,math.pi,None if i%2==0 else mat('cd%d'%i,(.36,.35,.34),None,.25,.7),False) for i in range(5)]; HL=[l for c in(CS[1],CS[3],CS[6],CS[8]) for l in heads(c,420 if not VT else 120,3.)]
    FAR_=[inst(K_[i%3][0],None,(1.35,52+7.*i,0),(0,0,0),1,3) for i in range(12)]+[inst(K_[(i+1)%3][0],None,(-1.35,56+7.4*i,0),(0,0,math.pi),1,3) for i in range(11)]; PP_=[Person(n,x,y,w) for n,x,y,w in(('roger',4.3,7.5,.35),('digger',4.95,8.4,.8),('mary',-4.4,11.5,-.4),('steve',-5.1,17,-.9),('linda',4.6,19,.5),('digger2',-4.5,24,-.2))]; KW=lamp('AREA',0,(.92,.95,1),6); FL=[lamp('SPOT',800,(1,.96,.88),.03,SPH(16)) for _ in range(3)]
    def pose(t):
        L=[]; CC=[]
        for i,c in enumerate(CS): d=(1 if i<6 else -1)*(1.1*t+.4*math.sin(t*.8+i)); y0=(6+7.6*i) if i<6 else 13+8.2*(i-6); c.set(1.35 if i<6 else -1.35,y0+d,0 if i<6 else math.pi,dist=d if i<6 else -d); clite(i,c,L,CC)
        for i,o in enumerate(FAR_): CC+=[(o.location.x+q,o.location.y-2.6,.74,.085 if i<12 else .12,.9,'red' if i<12 else 'white') for q in(-.6,.6)]
        for i,p in enumerate(PP_): p.pose(0,0,0,.3*math.sin(t*.6+i),.05,0,H(p.x,p.y),t); p.put()
        for i,(l,p) in enumerate(zip(FL,(PP_[1],PP_[3],PP_[5]))): a=.5*math.sin(t*.8+i*2); q=V3(p.x,p.y+.35,1.1); flash(l,q,(math.copysign(.8,p.x)+a,1,.10+.05*math.sin(t+i)))
        key(KW,900,(-6,-5,8),(0,9,.8)); q=ss(0,9,t); look((-2.9+.5*q+wob(t,.03,.4),-3.4+1.0*q,3.1+.5*q+wob(t,.02,.5,4)),(-.3,22,1.7),wob(t,.005,.5,3),28 if not VT else 27); return dict(L=L,C=CC,stars=1)
exec(open(TD+'/shots3.py').read())
