RST=vary(mat('rust',(.34,.33,.34),None,.55,.5),(.20,.17,.15),9,.42,.62,.5,60,False,.004); PNM=vary(mat('pin',(.42,.42,.43),None,.4,.6),(.30,.28,.27),16,.4,.6,.3,70,False,.002)
def eyebar(y,sg,gap=0.,m=RST,P=None,L=2.6,R1=.35,R0=.150,T=.055,hw_=.155):
    """one steel eyebar: a ring round the pin and a long flat shank going to sg*x. gap opens the lower limb"""
    n=72; g0=-1.68; A=[g0-sgn_*0+2*math.pi*i/n for sgn_ in(1,) for i in range(n+1)]; V=[];F=[]
    def dsp(a,r):          # a runs once round from the crack: far lip stays with the pin, near lip goes with the shank
        u=(a-g0)/(2*math.pi); w=1-ss(.0,.62,u) if sg>0 else ss(.38,1.,u); return gap*w
    for a in A:
        for r,s_ in((R0,-1),(R1,-1),(R1,1),(R0,1)): rr=r; V.append((rr*math.cos(a)+sg*dsp(a,r)+(.004*math.sin(r*90) if gap and a in(A[0],A[-1]) else 0),y+s_*T/2,rr*math.sin(a)-.25*gap*abs(math.cos((a-g0)/2))**6))
    for i in range(n):
        for j in range(4): F.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
    F+=[(3,2,1,0),(n*4,n*4+1,n*4+2,n*4+3)]; b=len(V); xs=[.26,.36,.50,.70,L]
    for x in xs:
        w=hw_+.075*(1-ss(.26,.66,x)); 
        for z,s_ in((-w,-1),(w,-1),(w,1),(-w,1)): V.append((sg*(x+gap),y+s_*T*.499,z))
    for i in range(len(xs)-1):
        for j in range(4): F.append((b+i*4+j,b+i*4+(j+1)%4,b+i*4+4+(j+1)%4,b+i*4+4+j))
    return V,F
if shot=='bar':          # joint C13: two bars going up to the tower, two going down, one pin. the front one is bar 330
    sky((.55,.62,.72),.10,0); KW=lamp('AREA',0,(.94,.96,1),1.2); K2=lamp('AREA',0,(1,.95,.88),1.6); BR=[]
    for y,sg in((-.14,1),(.075,1),(-.065,-1),(.150,-1)): V,F=eyebar(y,sg); BR.append(mesh('eb',V,F,RST,False)); BR[-1].data.transform(Matrix.Rotation(.0,4,'X')); b_=BR[-1].modifiers.new('b','BEVEL'); b_.width=.006; b_.segments=2; b_.limit_method='ANGLE'
    for i,(y,sg) in enumerate(((-.14,1),(.075,1),(-.065,-1),(.150,-1))): BR[i].rotation_euler=(0,-.10 if sg>0 else .16*0-.02,0)
    cyl(None,(0,.0,0),.143,.44,PNM,'y',40); [cyl(None,(0,y,0),.215,.030,PNM,'y',40) for y in(-.238,.238)]; [cyl(None,(0,y,0),.05,.05,CHR,'y',6) for y in(-.262,)]
    bk=mesh('bk',[(-30,14,-20),(30,14,-20),(30,14,20),(-30,14,20)],[(0,1,2,3)],BLK,False)
    TS=5.6
    def pose(t):
        g=.0; u=t-TS
        if u>0: g=.085*(1-math.exp(-u*26))+.30*ss(.10,.8,u)**1.6
        V,F=eyebar(-.14,1,g); BR[0].data.vertices.foreach_set('co',np.array(V,np.float32).ravel()); BR[0].data.update(); shk=.018*math.exp(-max(0,u)*5)*(u>0); BR[0].rotation_euler=(0,-.10+.25*g,0); BR[1].rotation_euler=(0,-.10+shk*math.sin(u*70)+.05*ss(.5,2,u),0)
        key(KW,46,(-1.1,-2.2,1.7),(0,0,0)); key(K2,16,(1.6,-2.4,-1.5),(0,0,-.1)); q=ss(0,TS,t); k=shk*.7; look((lerp(-.34,-.20,q)+wob(t,.004,.5)+k*math.sin(u*61),lerp(-2.15,-1.42,q),lerp(-.05,-.34,q)+wob(t,.004,.6,4)+k*math.cos(u*53)),(lerp(.22,-.01,q),0,lerp(0,-.20,q)),wob(t,.006,.5,3)+k*.2,32 if not VT else 36)
        a=-1.68; R_=Matrix.Rotation(-.10,3,'Y'); c=ss(2.2,TS-.2,t)**1.5; n=max(1,int(1+c*9)); pts=[R_@V3((.212+.138*c*i/n)*math.cos(a)+.012*math.sin(i*2.4)*(0<i<n),-.1685,(.212+.138*c*i/n)*math.sin(a)) for i in range(n+1)]; return dict(K=(pts,.0045+.004*c) if t>2.1 and u<=0 else None)
if shot=='field':          # the pieces of the bridge, laid out in order in a field by the river
    sky((.62,.68,.74),.80,2.4,(1,.95,.86),46,-40); HWD=0.; ground(-60,300,3.,False,220); tufts(7000,-10,60,.0,16,.06,.18); bares(3); forest(120,260,2.,150,8.,.7); hills(330,42,800); B_=Bridge(False); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith(('pier','app','box'))]
    for i,(e,a,b,O) in enumerate(B_.g): e.location=(-9 if i%2 else 9.5,14+(i//2)*48+(i%2)*6,.35); e.rotation_euler=(math.pi/2,0,math.pi/2+.03*math.sin(i*2.3)); e.scale=(.80,.045,.75)
    for i,(e,x) in enumerate(B_.tw): e.location=(27+i*17,16+i*8,.8); e.rotation_euler=(-math.pi/2,0,.05); e.scale=(1,.8,.95)
    for i in range(26): x_=-24-5.5*(i%2); V,F=eyebar(0,1,0.,RST,None,14.,.55,.2,.09,.22); o=mesh('eb',V,F,STL,False); o.rotation_euler=(math.pi/2,0,math.pi/2+R.uniform(-.03,.03)); o.location=(x_,6+7.6*(i//2),.12)
    e=emp(None,(-1.5,44,0),(0,0,.5)); box(e,(0,0,1.3),(2.6,7,1.2),STL,(0,0,0),.05); box(e,(.2,2.6,2.6),(2.2,1.8,1.7),STL,(0,0,0),.05); [cyl(e,(q*1.2,y,.55),.55,.4,TIR,'x',20) for q in(-1,1) for y in(-2.6,-1.3,2.4)]; V=[];F=[]; bt=V3(6.0,-1.0,17); b0=V3(0,-1.5,2.2); [tube(V,F,[b0+V3(dx,dy,0),bt+V3(dx*.4,dy*.4,0)],.09,.07,4) for dx in(-.5,.5) for dy in(-.5,.5)]; [tube(V,F,[b0.lerp(bt,i/14)+V3(.5*(1-.6*i/14)*(-1)**i,-.5*(1-.6*i/14),0),b0.lerp(bt,(i+1)/14)+V3(.5*(1-.6*(i+1)/14)*(-1)**(i+1),-.5*(1-.6*(i+1)/14),0)],.05,.05,3) for i in range(14)]; tube(V,F,[bt,bt+V3(0,0,-12.2)],.03,.03,4); mesh('boom',V,F,DRK,False,P=e); LD=emp(e,bt+V3(0,0,-12.2)); box(LD,(0,0,-.3),(5.,.4,.5),STL)
    P1=Person('man',-2.6,7.5,-.5); P2=Person('digger2',-1.5,8.5,1.9); P3=Person('digger',3.6,17,.3); P4=Person('man',-15,20,-1.2); PS=(P1,P2,P3,P4)
    def pose(t):
        LD.rotation_euler=(.03*math.sin(t),0,.2*math.sin(t*.4)); 
        for i,P in enumerate(PS): 
            if i==2: P.y=17+1.0*t; P.pose(t*5.2,.8,.05,0,0,0,H(P.x,P.y),t)
            else: P.pose(0,0,.04,.25*math.sin(t*.7+i),-.28 if i!=1 else .0,0,H(P.x,P.y),t)
            P.put()
        q=ss(0,12,t); look((-2.0+2.*q+wob(t,.05,.3),-9+3*q,9.5+1.4*q+wob(t,.04,.4,4)),(0,24,.5),wob(t,.004,.4,3),27 if not VT else 28); return dict(ref=.42)
if shot=='owl':          # what an owl looks like when the lights hit it
    HWD=2.9; night(.045,.85,50,-28); ground(-30,130); bares(); forest(8,120,7.,34,4.6,.85); fence(4.2,2.0,40); fence(4.2,-14,1.2); tufts(6000,-6,30); O=Owl(1.05); PX_,PY_=4.2,1.6; zt=H(PX_,PY_)+1.34; cap(None,(PX_,PY_,H(PX_,PY_)-.3),(PX_,PY_,zt-.05),.075,WOD); cyl(None,(PX_,PY_,zt-.02),.078,.03,WOD,'z',18); O.root.location=(PX_,PY_,zt); L1=lamp('AREA',0,(1,.95,.86),.35); KW=lamp('AREA',0,(.9,.94,1),.8)
    def pose(t):
        v=ss(1.0,1.25,t); O.root.rotation_euler=(0,0,2.72+.16*math.sin(t*.6)*ss(3.,4.,t)); key(L1,15*v,(2.3,-3.0,1.1),(PX_,PY_,zt+.3)); key(KW,1.6,(2.0,-.4,3.4),(PX_,PY_,zt+.2)); q=ss(3.4,8.4,t); a=V3(3.52,.02,zt+.44); b=V3(1.6,-4.4,1.75); p=a.lerp(b,q); look((p.x+wob(t,.004+.012*q,.5),p.y,p.z+wob(t,.004+.01*q,.6,4)),(PX_-.02-.15*q,PY_,lerp(zt+.33,zt+.02,q)),wob(t,.006,.5,3),lerp(50,36,q) if not VT else lerp(46,36,q)); return dict(E=O.glow(v),stars=1)
if shot=='lineup':          # an owl, a man, and the thing, on one wall
    sky((.66,.70,.74),.85,1.7,(1,.95,.88),42,-32); HWD=9.; ground(-20,20); W1=vary(mat('wall',(.62,.59,.53),None,.9,.1),(.54,.51,.46),3,.4,.6); box(None,(0,1.0,2.0),(14,.12,4.4),W1); [box(None,(0,.932,.3048*i),(14 if i%2 else 14,.012,.012 if i!=7 else .022),DRK) for i in range(1,10)]; P1=Person('man',.10,.45,math.pi); O=Owl(1.0); O.root.location=(-2.05,.40,0); O.root.rotation_euler=(0,0,math.pi+.15); M=Moth(2.35,.35,math.pi,1.0)
    def pose(t):
        a=ss(3.6,5.0,t); P1.pose(0,0,0,.10*math.sin(t*.6),0,0,0,t); P1.put(); O.root.rotation_euler=(0,0,math.pi+.15+.12*math.sin(t*.8)); M.move((2.35,.35),0,0,0,.08*math.sin(t*.5),.03,fold=1-.10*a,yaw=math.pi+.06,flap=-6,t=t); q=ss(0,10,t); look((lerp(-.25,.15,q)+wob(t,.012,.5),-6.5+.35*q,1.42+wob(t,.01,.6,4)),(lerp(-.25,.15,q),.5,1.28),wob(t,.004,.5,3),34 if not VT else 38); return dict(ref=.46,E=[(x,y,z,r*1.1,v) for x,y,z,r,v in M.glow()])
