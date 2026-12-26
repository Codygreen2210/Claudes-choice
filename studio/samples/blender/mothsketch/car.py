# exec'd inside scene.py: a 1957 two-door sedan, nose toward +y, wheels on z=0. fins, round headlights, no glass
PNT=mat('paint',(.115,.115,.125),None,.20,.8); CHR=mat('chrome',(.66,.67,.70),None,.16,.9); BLK=mat('blk',(.012,.012,.013),None,.6,.3); TIR=mat('tire',(.022,.022,.023),None,.8,.3); WWL=mat('wwl',(.62,.61,.57),None,.7,.2); TRM=mat('trim',(.14,.13,.125),None,.6,.3); HLM=mat('hl',(.9,.9,.85),(7,6.2,4.6),.2); TLM=mat('tl',(.5,.02,.02),(2.6,.10,.05),.3); HUB=mat('hub',(.50,.50,.52),None,.25,.8); ROF=PNT; ALU=mat('alu',(.50,.50,.52),None,.35,.6)
WF,WR,WRR=1.55,-1.37,.345
def topz(y):     # the outer edge: level front fender, a dip at the door, then up into the fin
    return .965+.022*ss(1.6,2.35,y)-.045*ss(1.0,.1,y)*(1-ss(-.35,-1.2,y))+.118*ss(-.45,-2.35,y)-.03*ss(2.38,2.56,y)
def deckz(y,u):  # hood and trunk, u -1..1 across
    a=abs(u); 
    if y>0: return lerp(1.035-.12*ss(1.3,2.52,y)*1.0,.93,ss(.0,.86,a)**2)+(topz(y)-.93)*ss(.80,1.,a)**1.4-.02*math.exp(-((a-.80)/.08)**2)
    return lerp(1.0-.17*ss(-1.5,-2.55,y),.93-.13*ss(-1.6,-2.55,y),ss(0,.86,a)**2)+(topz(y)-(.93-.13*ss(-1.6,-2.55,y)))*ss(.82,1.,a)**1.3
def hw(y): return .925*(1-.045*ss(1.5,2.55,y)-.035*ss(-1.6,-2.6,y))
def prof(y,s):
    zt=topz(y); zb=.275+.05*ss(1.9,2.55,y)+.08*ss(-1.8,-2.6,y); z=lerp(zb,zt,s); b=1-.035*ss(.75,1,s)**1.4-.05*(1-ss(0,.35,s))+.012*math.exp(-((s-.66)/.10)**2); return hw(y)*b,z
def zx(y,z): return next((prof(y,q/200)[0] for q in range(201) if prof(y,q/200)[1]>=z),prof(y,1)[0])
class Car:
    def __init__(s,x=0,y=0,yaw=0,paint=None,inner=True):
        s.root=emp(None,(x,y,0),(0,0,yaw)); s.body=B=emp(s.root); P_=paint or PNT; ys=sorted(set([round(-2.6+i*.1,3) for i in range(52)]+[2.53])); ns=16
        for k in(-1,1):
            V=[(k*prof(y,j/ns)[0],y,prof(y,j/ns)[1]) for y in ys for j in range(ns+1)]; F=[]
            for i in range(len(ys)-1):
                for j in range(ns):
                    f=(i*(ns+1)+j,(i+1)*(ns+1)+j,(i+1)*(ns+1)+j+1,i*(ns+1)+j+1); f=f if k>0 else f[::-1]; ym=(ys[i]+ys[i+1])/2; zm=prof(ym,(j+.5)/ns)[1]
                    if any(math.hypot(ym-c,(zm-WRR)*(1. if c>0 else 1.12))<.41 for c in(WF,WR)): continue
                    F.append(f)
            mesh('side',V,F,P_,P=B)
            for c in(WF,WR):
                Q=[V3(k*(prof(c+.415*math.cos(a),.35)[0]+.004),c+.415*math.cos(a),WRR+.415*math.sin(a)*(1. if c>0 else .90)) for a in np.linspace(-.18,math.pi+.18,30)]; v,f=[],[]; tube(v,f,Q,.014,.014,6); mesh('lip',v,f,CHR,P=B); cyl(B,(k*.60,c,.37),.46,.30,BLK)
            sp=[(2.36,.800),(1.6,.795),(.8,.770),(-.1,.735),(-.75,.700),(-1.35,.735),(-2.0,.775),(-2.52,.800)]; v,f=[],[]; tube(v,f,[V3(k*(zx(y,z)+.010),y,z) for y,z in[(lerp(a[0],b[0],q/5),lerp(a[1],b[1],q/5)) for a,b in zip(sp,sp[1:]) for q in range(5)]+[sp[-1]]],.013,.013,6); mesh('spear',v,f,CHR,P=B)          # the side spear, and the bright panel under the fin
            lo=[(-.75,.700),(-1.35,.655),(-2.0,.64),(-2.52,.64)]; up=[(-.75,.700),(-1.35,.735),(-2.0,.775),(-2.52,.800)]; q=[]; [q.extend([(k*(zx(y,z)+.006),y,z),(k*(zx(y2,z2)+.006),y2,z2)]) for (y,z),(y2,z2) in[((lerp(a[0],b[0],e/6),lerp(a[1],b[1],e/6)),(lerp(c[0],d[0],e/6),lerp(c[1],d[1],e/6))) for (a,b),(c,d) in zip(zip(lo,lo[1:]),zip(up,up[1:])) for e in range(7)]]; mesh('panel',q,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(q)//2-1)],ALU,P=B)
            v,f=[],[]; tube(v,f,[V3(k*(zx(y,z)+.010),y,z) for y,z in[(lerp(a[0],b[0],e/5),lerp(a[1],b[1],e/5)) for a,b in zip(lo,lo[1:]) for e in range(5)]+[lo[-1]]],.011,.011,6); mesh('spear',v,f,CHR,P=B)
            for y in(.93,-.22): box(B,(k*(zx(y,.6)+.0015),y,.62),(.006,.008,.62),BLK)          # door gaps
            box(B,(k*(zx(-.06,.80)+.016),-.06,.835),(.020,.14,.022),CHR,(0,0,0),.007); box(B,(k*(zx(.80,.9)+.03),.80,1.03),(.10,.05,.085),CHR,(0,0,0),.02)
        def deck(a,b,n=16):
            m=25; V=[];
            for i in range(n+1): y=lerp(a,b,i/n); w_=prof(y,1)[0]; [V.append((w_*(-1+2*j/(m-1)),y,deckz(y,-1+2*j/(m-1)))) for j in range(m)]
            mesh('deck',V,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n) for j in range(m-1)],P_,P=B)
        deck(1.02,2.53); deck(-2.6,-1.42)
        for y,sg in((2.53,1),(-2.60,-1)):
            n=14;m=13; V=[]
            for j in range(n+1):
                for q in range(m): u=-1+2*q/(m-1); s_=j/n; X_,zt=prof(y,1); zb=prof(y,0)[1]; z=lerp(zb,deckz(y,u),s_); V.append((zx(y,min(z,topz(y)-.001))*u,y+sg*.05*(1-u*u)*math.sin(math.pi*min(1,s_*1.1)),z))
            f=[(j*m+q,j*m+q+1,(j+1)*m+q+1,(j+1)*m+q) for j in range(n) for q in range(m-1)]; mesh('fas',V,[q if sg<0 else q[::-1] for q in f],P_,P=B)
        s.hlp=[]
        for q in(-1,1):       # headlights in their hoods, bullets on the bumper, tail lights under the fins
            cyl(B,(q*.735,2.50,.815),.135,.14,CHR,'y',30); cyl(B,(q*.735,2.575,.815),.112,.02,HLM,'y',30); v,f=[],[]; tube(v,f,[V3(q*.735+.137*math.cos(a),2.585,.815+.137*math.sin(a)) for a in np.linspace(-.2,math.pi+.2,20)],.018,.018,6); mesh('hood',v,f,P_,P=B); s.hlp.append((q*.735,2.60,.815))
            cap(B,(q*.43,2.62,.50),(q*.43,2.76,.50),.075,CHR,.028); cyl(B,(q*.30,2.02,deckz(2.02,.33)+.02),.028,.16,CHR,'y',14)
            cyl(B,(q*.775,-2.625,.735),.070,.04,TLM,'y',24); cyl(B,(q*.775,-2.612,.735),.088,.03,CHR,'y',24); box(B,(q*.80,-2.60,.93),(.055,.05,.26),CHR,(0,0,0),.02)
        s.tlp=[(q*.775,-2.65,.735) for q in(-1,1)]
        box(B,(0,2.555,.60),(1.22,.05,.17),BLK,(0,0,0),.03); [box(B,(0,2.585,.545+.022*i),(1.18,.012,.006),CHR) for i in range(6)]; box(B,(0,2.60,.60),(1.30,.03,.028),CHR,(0,0,0),.01); [box(B,(q*.56,2.60,.60),(.12,.05,.10),CHR,(0,0,0),.04) for q in(-1,1)]; box(B,(0,2.595,.70),(1.36,.05,.035),CHR,(0,0,0),.014)
        for y,sg in((2.62,1),(-2.68,-1)):
            Q=[V3(.93*math.sin(a),y-sg*.30*(1-math.cos(a))*1.1,.455+(.0 if sg>0 else .02)) for a in np.linspace(-1.35,1.35,25)]; v,f=[],[]; tube(v,f,Q,.062,.062,8); mesh('bump',v,f,CHR,P=B)
        box(B,(0,-2.66,.62),(.32,.02,.16),mat('plate',(.6,.6,.56)),(0,0,0),.004); box(B,(0,2.05,1.0),(.03,.20,.02),CHR,(0,0,0),.008)
        # greenhouse
        RY0,RY1,RW,RZ=-.95,.36,.640,1.455; n=12;m=15; V=[(RW*(1-.05*abs(2*i/n-1)**3)*(-1+2*j/(m-1)),lerp(RY0,RY1,i/n),RZ+.062*(1-(-1+2*j/(m-1))**2)*(1-.35*abs(2*i/n-1)**3)-.030*abs(2*i/n-1)**3) for i in range(n+1) for j in range(m)]; ro=mesh('roof',V,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n) for j in range(m-1)],[ROF if paint is None else P_,TRM],P=B); so=ro.modifiers.new('s','SOLIDIFY'); so.thickness=.045; so.offset=-1; so.material_offset=1
        for k in(-1,1):
            v,f=[],[]; tube(v,f,[V3(k*.80,1.0,.95),V3(k*.775,.80,1.13),V3(k*.70,.55,1.33),V3(k*(RW-.01),RY1-.01,RZ-.030)],.026,.022,8); mesh('ap',v,f,CHR,P=B); v,f=[],[]; tube(v,f,[V3(k*.835,-.20,.92),V3(k*(RW+.012),-.24,RZ-.014)],.026,.024,6); mesh('bp',v,f,P_,P=B)
            q=[(k*.80,-1.55,.965),(k*.845,-1.08,.945),(k*(RW+.006),-.86,RZ-.022),(k*(RW-.015),RY0-.03,RZ-.034)]; o=mesh('cp',q,[(0,1,2,3) if k>0 else (3,2,1,0)],[P_,TRM],False,P=B); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.05; so.offset=-1; so.material_offset=1
            v,f=[],[]; tube(v,f,[V3(k*(RW+.004),RY1,RZ-.032),V3(k*(RW+.012),0,RZ-.012),V3(k*(RW+.008),RY0+.2,RZ-.022)],.012,.012,6); mesh('dr',v,f,CHR,P=B)
        [box(B,p,z,CHR,(0,0,0),.006) for p,z in(((0,1.0,.965),(1.60,.04,.03)),((0,RY0-.03,RZ-.012),(1.20,.03,.03)),((0,-1.56,.985),(1.56,.03,.02)),((0,RY1+.02,RZ-.016),(1.24,.03,.03)))]
        if inner:
            box(B,(0,-.2,.29),(1.62,3.2,.04),BLK); box(B,(0,-1.62,.62),(1.60,.05,.62),BLK); box(B,(0,1.08,.62),(1.62,.06,.62),BLK); box(B,(0,.93,.905),(1.58,.24,.11),TRM,(.12,0,0),.035)
            box(B,(0,.04,.42),(1.46,.54,.16),TRM,(.10,0,0),.05); s.back=box(B,(0,-.36,.70),(1.46,.13,.50),TRM,(.22,0,0),.06); box(B,(0,-1.02,.43),(1.40,.50,.16),TRM,(.1,0,0),.06); box(B,(0,-1.40,.72),(1.40,.13,.52),TRM,(.22,0,0),.06)
            v,f=[],[]; tube(v,f,[V3(.205*math.cos(a),0,.205*math.sin(a)) for a in np.linspace(0,6.2832,29)],.0125,.0125,7); s.sw=emp(B,(-.40,.56,.905),(.42,0,0)); mesh('sw',v,f,BLK,P=s.sw); box(s.sw,(0,.01,0),(.39,.02,.035),CHR,(0,0,0),.01); cap(s.sw,(0,.02,0),(0,.30,-.02),.025,BLK)
        else: box(B,(0,-.3,.60),(1.70,2.6,.60),BLK)
        s.wh=[]
        for k in(-1,1):
            for c in(WF,WR):
                e=emp(s.root,(k*.795,c,WRR)); prf=[(.20,-.09),(.30,-.095),(.335,-.080),(.345,-.045),(.345,.045),(.335,.080),(.315,.092),(.215,.090),(.205,.06),(.0,.06)]; n=36; V=[(k*xx,r_*math.cos(6.2832*j/n),r_*math.sin(6.2832*j/n)) for r_,xx in prf for j in range(n)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prf)-1) for j in range(n)]; o=mesh('tire',V,F,[TIR,WWL],P=e); o.data.polygons.foreach_set('material_index',np.array([1 if i//n==6 else 0 for i in range(len(F))],np.int32)); cyl(e,(k*.075,0,0),.195,.02,HUB); ball(e,(k*.085,0,0),.085,CHR,(.5,1,1)); [box(e,(k*.086,.14*math.cos(a),.14*math.sin(a)),(.010,.016,.070),BLK,(a-math.pi/2,0,0)) for a in np.linspace(0,6.2832,11)[:-1]]; s.wh.append(e)
        tree_ix(s.root,3)
    def set(s,x=None,y=None,yaw=None,roll=0.,pitch=0.,bob=0.,dist=None):
        if x is not None: s.root.location=(x,y,0); s.root.rotation_euler=(0,0,yaw or 0)
        s.body.rotation_euler=(pitch,roll,0); s.body.location=(0,0,bob)
        if dist is not None: [setattr(e,'rotation_euler',(-dist/WRR,0,0)) for e in s.wh]
    def w(s,p): bpy.context.view_layer.update(); return s.body.matrix_world@Vector(p)
