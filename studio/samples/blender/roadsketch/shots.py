# exec'd inside scene.py: the set for each shot and pose(t)
SPH=math.radians
def night(a=.020,moon=.10): sky((.45,.60,.80),a,moon,(.65,.80,1.),-48,30)
def heads(car,e=900):          # headlights that light the road
    o=[]
    for k in(-1,1): l=lamp('SPOT',e,(1,.90,.70),.06,SPH(52)); l.parent=car.body; l.location=(k*.62,2.62,.66); l.rotation_euler=(SPH(90-6),0,0); o.append(l)
    return o
def carL(car,h=1.,tl=0.): 
    car.root.location; bpy.context.view_layer.update(); M=car.body.matrix_world; f=(M.to_3x3()@V3(0,1,0)); o=[]
    for p in car.hlp: q=M@Vector(p); d=(co.location-q).normalized().dot(f); (o.append((*q,1,h*clampf((d+.05)*1.6),'white',26,.25)) if h*d>-.03 else None)
    for p in car.tlp: q=M@Vector(p); d=(co.location-q).normalized().dot(-f); (o.append((*q,1,tl*clampf(d*1.5),'red',20,.25)) if tl*d>.05 else None)
    return o
# fire comes in bursts: on, then off. each entry is (start, end)
def burst(t,B): return max([ss(a,a+.28,t)*(1-ss(b-.35,b,t)) for a,b in B] or [0])
def lift(t,B,up=1.5):           # goes up while it burns, sinks when the fire quits
    z=0
    for a,b in B: z+=up*(ss(a,b+.2,t)-ss(b+.2,b+2.4,t))
    return z
BST=[(.9,2.7),(5.1,6.9),(9.3,11.1),(13.5,15.3),(17.7,19.5)]
if shot=='drive':
    night(.018,.10); road(-40,320); pines(); forest(-30,240,9.5,34); car=Car(1.7,0); HD=heads(car,1500); dm=Diamond(); UP=lamp('POINT',0,(.95,.96,1),4)
    P1=Person('betty'); P2=Person('vickie'); P3=Person('colby')
    for p,x in((P1,-.42),(P2,.45),(P3,.03)): p.x,p.y=x,.0; p.pose(sit=1,z0=.55-p.hz if p is not P3 else .56-p.hz,arms=((.9,0,.1),(.7,0,0),(.9,0,-.1),(.7,0,0)) if p is P1 else None); p.put(); p.o.parent=car.body
    def pose(t):
        y=13.0*t; car.set(1.7,y,0,.006*math.sin(t*2.3),.004*math.sin(t*3.1),.008*math.sin(t*5.3),dist=y); z=lerp(58,27,ss(0,10,t)); dm.pose((-1.5+1.2*math.sin(t*.5),y+150-7*t,z),0,t); dm.G.data.energy=0; UP.location=(0,y+146-7*t,z-8); UP.data.energy=60000
        look((.25+wob(t,.05,.5),y-11.4+.12*t,2.35+wob(t,.04,.7,4)),(.8,y+24,3.5+1.0*(1-ss(0,9,t))+(4 if VT else 0)),wob(t,.006,.6,3),30 if not VT else 24); return dict(L=carL(car,0,.75)+[(dm.p.x,dm.p.y,dm.p.z,1,lerp(1.1,.7,ss(3,9,t)),'white',62,30),(dm.p.x,dm.p.y,dm.p.z,1,.45,'fire',40)],stars=1)
if shot in('hang','leave','empty','brake','close'):
    night(.020,.12); road(-40,300); pines(); forest(-24,200,9.5,36); car=Car(1.7,0); dm=Diamond(); HD=heads(car,900)
if shot=='hang':
    P1=Person('betty',.25,1.25,.05); P2=Person('vickie',3.15,1.05,-.02); FF=lamp('AREA',0,(.9,.94,1),6); GL=lamp('POINT',0,(.92,.95,1),4)
    def pose(t):
        f=burst(t,BST); z=21.0+lift(t,BST)+.25*math.sin(t*.8); dm.pose((0,42,z),f,t,.2); FF.data.energy=420; aimat(FF,(-16,24,12),(0,42,21)); GL.location=(0,38,12); GL.data.energy=2600; car.set(doors=(1.02,1.02))
        q=ss(0,14,t); P1.pose(0,0,-.05-.05*f,.05*math.sin(t*.5),.16,0,0,t); P2.pose(0,0,-.03-.08*f,-.18,.14,0,H(3.15,1.05)*0,t)
        P1.limb(0,(P1.x-.02+.02*f,P1.y+.30,1.52+.02*f),(-1,.1,-.3)); P1.put(); P2.limb(0,(P2.x-.20,P2.y+.26,1.22),(-1,0,-1)); P2.limb(1,(P2.x+.02,P2.y+.25,1.18),(1,0,-1)); P2.put()
        k=.02*f*math.sin(t*37); look((.35+.8*q+wob(t,.03,.4)+k*.4,-12.0+1.7*q,2.35+wob(t,.025,.5,4)),(.75,20,5.4+.4*q+k if not VT else 4.4+k),wob(t,.006,.5,3),23 if not VT else 25); return dict(L=dm.lights()+carL(car,0,.55),stars=1)
if shot=='close':          # the thing itself, seen from the road
    FF=lamp('AREA',0,(.9,.94,1),7); GL=lamp('POINT',0,(.92,.95,1),4)
    def pose(t):
        f=burst(t,BST); z=21.0+lift(t,BST)+.25*math.sin(t*.8); dm.pose((0,42,z),f,t,.2); FF.data.energy=60; aimat(FF,(-22,26,16),(0,42,21)); GL.location=(0,30,8); GL.data.energy=120; k=.05*f*math.sin(t*37); q=ss(0,14,t)
        look((-.6+1.0*q+wob(t,.03,.4),4+wob(t,.02,.5),1.9+wob(t,.025,.5,4)),(.1,42,15.2+.35*(z-21)+k),wob(t,.008,.5,3)+k*.02,36+3*q if not VT else 34); return dict(L=[l[:4]+(l[4]*(.12 if l[5]=='white' else .55),)+l[5:] for l in dm.lights()],stars=1)
if shot=='brake':          # she sees it over the road, and stops short of it
    P1=Person('betty'); P2=Person('vickie'); P3=Person('colby'); FF=lamp('AREA',0,(.9,.94,1),6); GL=lamp('POINT',0,(.92,.95,1),4)
    for p,x in((P1,-.42),(P2,.45),(P3,.03)): p.x,p.y=x,.0; p.pose(sit=1,z0=.55-p.hz if p is not P3 else .56-p.hz,arms=((.9,0,.1),(.7,0,0),(.9,0,-.1),(.7,0,0)) if p is P1 else None); p.put(); p.o.parent=car.body
    def pose(t):
        t-=4.; T=2.6; v=11.5; u=min(t,T); y=-v*T/2+v*u-v*u*u/(2*T); stop=ss(.2,.5,t); jk=.030*stop*(1-ss(T-.1,T+.15,t))-.012*math.sin(clampf((t-T-.1)/.5)*math.pi)
        f=burst(t,[(1.7,3.5)]); z=21.0+lift(t,[(1.7,3.5)])+.25*math.sin(t*.8); dm.pose((0,42,z),f,t,.2); FF.data.energy=420; aimat(FF,(-16,24,12),(0,42,21)); GL.location=(0,38,12); GL.data.energy=2600; car.set(1.7,y,0,0,-jk,-.01*stop*(t<T),(1.02*ss(3.5,4.6,t),1.02*ss(3.8,4.9,t)),y)
        k=.02*f*math.sin(t*37); look((.35+wob(t,.03,.4)+k*.4,-12.0,2.35+wob(t,.025,.5,4)),(.75,20,5.4+k),wob(t,.006,.5,3),23); return dict(L=dm.lights()+carL(car,0,.55+.75*stop),stars=1)
if shot=='betty':
    night(.020,.10); road(-40,120); pines(4); forest(-60,6,9.5,30); car=Car(1.7,0); P1=Person('betty',.30,1.35,0); KEY=lamp('AREA',0,(1,.56,.22),5); KW=lamp('AREA',0,(.92,.95,1),6)
    def pose(t):
        f=burst(t+.5,BST); fk=f*(1+.12*math.sin(t*29)+.08*math.sin(t*17)); aimat(KEY,(-3.5,13,7),(.3,1.3,1.2)); KEY.data.energy=1700*fk; aimat(KW,(1.5,15,10),(.3,1.3,1.2)); KW.data.energy=1300
        car.set(doors=(1.02,1.02)); a=ss(.2,1.0,t)*(1-ss(3.1,3.9,t))+ss(4.5,5.2,t)*(1-ss(7.4,8.2,t)); P1.pose(0,0,-.07*a,.05*math.sin(t*.6)-.10*a,.22-.10*a,.04,0,t,twist=.0)
        P1.limb(1,(lerp(.52,.36,a),lerp(1.42,1.76,a),lerp(.80,1.55,a)),(1,.0,-.4)); P1.ha[1].rotation_euler=(.3*a,.9*a,0); P1.put(); q=ss(0,9,t); look((-.55+.25*q+wob(t,.015,.5),3.55-.25*q,1.30+wob(t,.012,.6,4)),(.42,1.2,1.33),wob(t,.006,.5,3),37 if not VT else 34); return dict(L=[],stars=1)
if shot=='inside':         # through where the windshield would be: grandmother and boy on the front seat
    night(.022,.05); car=Car(0,0); P2=Person('vickie',.44,-.02,.10); P3=Person('colby',.095,.02,-.35); road(-30,20); pines(3); forest(-50,-6,9.5,24); KEY=lamp('AREA',0,(1,.56,.22),2.4); KW=lamp('AREA',0,(.92,.95,1),3)
    def pose(t):
        f=burst(t+.4,BST); fk=f*(1+.14*math.sin(t*29)+.09*math.sin(t*17)); aimat(KEY,(-1.4,7,3.2),(.3,0,1.0)); KEY.data.energy=300*fk; aimat(KW,(1.0,8,4.6),(.3,0,1)); KW.data.energy=260; r=.035*math.sin(t*1.5)
        P2.pose(0,0,.02+r*.6,-.30+.45*ss(4.4,5.4,t)*(1-ss(7.6,8.6,t)),-.24+.20*ss(4.4,5.4,t)*(1-ss(7.6,8.6,t)),.05,.55-P2.hz,t,sit=1,side=-.05); P3.pose(0,0,.10+r,-.75,-.22,.05,.575-P3.hz,t,sit=1,side=.17)
        P2.limb(0,(-.088+.17*r,-.005,.955),(-.5,-.9,.25)); P2.handto(0,Matrix.Rotation(.30,3,'X')@Matrix.Rotation(-.10,3,'Y')); P2.limb(1,(.235,.235,.85),(1,.1,-.6)); P2.handto(1,Matrix(((0,-.2,1),(1,0,0),(0,1,.2)))); P3.limb(1,(.20,.24,.66),(.6,.2,-.6)); P3.limb(0,(.02,.27,.66),(-.9,.2,-.6)); P2.put(); P3.put(); part(P3,P2); part(P2,P3); part(P3,P2)
        q=ss(0,9,t); look((-.16+.20*q+wob(t,.010,.5),1.95-.20*q,1.17+wob(t,.008,.6,4)),(.24,0,.98),wob(t,.006,.5,3),43 if not VT else 36); return dict(L=[])
exec(open(TD+"/shots2.py").read())
