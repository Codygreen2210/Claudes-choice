# exec'd inside scene.py: a dog, a barred owl, small traffic, the Silver Bridge
class Dog:
    def __init__(s):
        s.root=emp(); C1=vary(mat('dg1',(.42,.35,.27),None,.8,.15),(.20,.16,.125),7,.4,.6); C2=mat('dg2',(.55,.47,.36),None,.8,.15); C3=mat('dg3',(.055,.048,.042),None,.8,.15); s.bd=emp(s.root,(0,0,.56))
        def loft_(P,rows,m,par,n=900,L=.05,seed=1):      # rows: (y, z, half width, half height)
            K=rowsm(rows,24); V=[(b*math.cos(6.2832*j/22),y,z+c*math.sin(6.2832*j/22)) for y,z,b,c in K for j in range(22)]; F=[(i*22+j,i*22+(j+1)%22,(i+1)*22+(j+1)%22,(i+1)*22+j) for i in range(23) for j in range(22)]+[tuple(range(22))[::-1],tuple(23*22+j for j in range(22))]; V=np.array(V); X,G,_=cards(V,F,n,L,.010,.20,np.random.default_rng(seed),down=(0,-1,-.35)); mi=[0]*len(F)+[int(q) for q in np.tile(np.random.default_rng(2).choice([0,1,2],n,p=[.5,.25,.25]),6)]; o=mesh('dog',np.vstack([V,X]),F+[tuple(q+len(V) for q in f) for f in G],[C1,C2,C3],P=par,ix=2); o.data.polygons.foreach_set('material_index',np.array(mi,np.int32)); o.data.update(); return o
        loft_(s,[(-.46,.02,.03,.04),(-.40,.02,.095,.115),(-.22,.03,.105,.115),(0,.01,.115,.135),(.20,.0,.125,.165),(.36,.04,.105,.150),(.46,.10,.07,.09)],0,s.bd); s.nk=emp(s.bd,(0,.36,.10)); loft_(s,[(-.06,-.03,.085,.10),(.10,.10,.078,.09),(.22,.20,.075,.082),(.30,.23,.078,.078),(.37,.215,.052,.052),(.47,.185,.036,.036),(.52,.180,.018,.020)],0,s.nk,500,.035,4); ball(s.nk,(0,.525,.187),.016,C3,ix=2)
        for k in(-1,1): e=mesh('ear',[(k*.030,.24,.285),(k*.080,.25,.265),(k*.065,.215,.275),(k*.066,.245,.395)],[(0,1,3),(1,2,3),(2,0,3)],C3,False,P=s.nk,ix=2)
        s.tl=emp(s.bd,(0,-.44,.05)); v,f=[],[]; tube(v,f,[V3(0,-.0,0),V3(0,-.14,-.05),V3(0,-.28,-.10),V3(0,-.42,-.10)],.032,.018,8,lambda i,a:(.03,.052,.050,.012)[i]); mesh('tail',v,f,C1,P=s.tl,ix=2); s.lg=[]
        for k in(-1,1):
            for y,fr in((.27,1),(-.33,0)):
                a=emp(s.bd,(k*.075,y,-.04)); cap(a,(0,0,.02),(0,(-.03 if fr else .05),-.24),.062 if not fr else .050,C1,.030,ix=2); b=emp(a,(0,(-.03 if fr else .05),-.24)); cap(b,(0,0,0),(0,(.02 if fr else -.07),-.24),.030,C2,.020,ix=2); cap(b,(0,(.02 if fr else -.07),-.25),(0,(.08 if fr else -.01),-.262),.026,C2,.022,ix=2); s.lg.append((a,b,k,fr))
    def set(s,p,yaw,ph=0.,run=1.):
        s.root.location=p; s.root.rotation_euler=(0,0,yaw); c=math.cos(ph); s.bd.location=(0,0,.56+.06*run*math.sin(ph+.6)); s.bd.rotation_euler=(.14*run*math.sin(ph),0,0); s.nk.rotation_euler=(-.10*run*math.sin(ph)-.62*(1-run)-.25*run,0,0); s.tl.rotation_euler=(-.25*run-.5+.15*math.sin(ph),0,.2*math.sin(ph*.7))
        for a,b,k,fr in s.lg: q=math.sin(ph+(0 if fr else 2.6)+k*.35); r=math.cos(ph+(0 if fr else 2.6)+k*.35); a.rotation_euler=(.85*run*q,0,0); b.rotation_euler=((-.9 if fr else -.55)*run*max(0,r)-.05,0,0)
class Owl:
    def __init__(s,k=1.):
        s.root=emp(); s.root.scale=(k,)*3; A=mat('ow1',(.62,.58,.52),None,.85,.1); B_=mat('ow2',(.17,.135,.105),None,.85,.1); D_=mat('ow3',(.42,.37,.31),None,.85,.1); BK=mat('beak',(.60,.50,.22),None,.4,.4); g=np.random.default_rng(6)
        D=rowsm([(0,.045,.04,-.02),(.05,.082,.075,-.01),(.16,.110,.100,0),(.28,.118,.105,0),(.36,.108,.098,.004),(.42,.102,.094,.008),(.47,.080,.078,.006),(.50,.045,.046,.002),(.508,.010,.012,0)],30); V,F=ringm([tuple(r) for r in D]); X,G,_=cards(V,F,3600,.030,.0085,.16,g,sel=lambda c:(c[:,2]<.5).astype(float)*(1-.97*((c[:,1]>.05)&(abs(c[:,2]-.435)<.045)&(abs(c[:,0])<.085)))); c0=X.reshape(-1,7,3)[:,0]; front=(c0[:,1]>.03)&(c0[:,2]<.34); bar=np.where(front,np.where(np.sin(c0[:,0]*260)>.25,1,0),np.where(np.sin(c0[:,2]*150+np.sin(c0[:,0]*40))>.05,1,2)); mi=[2]*len(F)+[int(q) for q in np.tile(bar,6)]
        o=mesh('owl',np.vstack([V,X]),F+[tuple(q+len(V) for q in f) for f in G],[A,B_,D_],P=s.root,ix=2); o.data.polygons.foreach_set('material_index',np.array(mi,np.int32)); o.data.update(); s.eyes=[]
        for k_ in(-1,1):
            c=V3(k_*.036,.088,.436); n=V3(k_*.30,1,.02).normalized(); u=n.cross(V3(0,0,1)).normalized(); w=u.cross(n); v=[c+n*.010];f=[];m=[]; nr=6
            for i in range(1,nr+1): r=.044*i/nr; v+=[c+(u*math.cos(6.2832*j/28)+w*math.sin(6.2832*j/28)*1.12)*r+n*(.010-.012*(i/nr)**.6*0+.006*math.sin(i/nr*3.14)-.010*(i==nr)) for j in range(28)]
            for j in range(28): f.append((0,1+j,1+(j+1)%28)); m.append(0)
            for i in range(nr-1):
                for j in range(28): f.append((1+i*28+j,1+i*28+(j+1)%28,1+(i+1)*28+(j+1)%28,1+(i+1)*28+j)); m.append(1 if i in(1,3) or i==nr-2 else 0)
            q=mesh('disc',v,f,[A,B_],P=s.root,ix=2); q.data.polygons.foreach_set('material_index',np.array(m,np.int32)); q.data.update(); e=c+n*.012; ball(s.root,e,.0125,BLK,ix=2); s.eyes.append((e+n*.010,n))
        v,f=[],[]; tube(v,f,[V3(0,.092,.432),V3(0,.112,.420),V3(0,.110,.398)],.011,.003,8); mesh('beak',v,f,BK,P=s.root,ix=2); [cap(s.root,(k_*.035+q*.012,.045,.006),(k_*.035+q*.014,.075,-.012),.007,D_,.004,ix=2) for k_ in(-1,1) for q in(-1,0,1)]
    def glow(s,v=1.): bpy.context.view_layer.update(); M=s.root.matrix_world; k=s.root.scale[0]; return [(*(M@e),.0115*k,v*clampf(((co.location-M@e).normalized().dot((M.to_3x3()@n).normalized())-.05)*3)) for e,n in s.eyes]
def minis():
    """light low-detail cars and a truck for the bridge"""
    o=[]
    for k,(c,L_) in enumerate((((.16,.16,.17),4.9),((.38,.37,.36),4.7),((.26,.24,.23),5.1))):
        m=mat('mc%d'%k,c,None,.3,.6); V=[];F=[]
        def bx(c_,s_,tp=1.): b=len(V); [V.append((c_[0]+x*.5*s_[0]*(tp if z>0 else 1),c_[1]+y*.5*s_[1]*(tp if z>0 else 1),c_[2]+z*.5*s_[2])) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; F.extend([tuple(b+q for q in f) for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))])
        bx((0,0,.62),(1.85,L_,.62)); bx((0,-.25,1.20),(1.62,2.5,.56),.80); [bx((q*.8,y,.32),(.22,.64,.64)) for q in(-1,1) for y in(1.45,-1.35)]; o.append((mesh('mini',V,F,m,False,False),L_))
    m=mat('mct',(.42,.41,.39)); V=[];F=[]; bx2=[((0,-.9,2.0),(2.4,6.2,2.7)),((0,3.2,1.45),(2.2,1.9,1.9)),((0,0,.6),(1.2,8.2,.3))]+[((q*.95,y,.48),(.3,.95,.95)) for q in(-1,1) for y in(3.0,-2.6,-1.4)]
    for c_,s_ in bx2: b=len(V); [V.append((c_[0]+x*.5*s_[0],c_[1]+y*.5*s_[1],c_[2]+z*.5*s_[2])) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; F.extend([tuple(b+q for q in f) for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))])
    o.append((mesh('mini',V,F,m,False,False),8.4)); return o
XT,XE,ZP,ZT=106.7,222.5,13.,60.
def zd(x): return 29.+4.*(1-min(1,abs(x)/XE)**2)          # the deck rises a little to the middle
def zc(x):          # the eyebar chain
    a=abs(x); 
    if a<=XT: return lerp(zd(0)+7.0,ZT,(a/XT)**2)
    u=(a-XT)/(XE-XT); return lerp(ZT,zd(XE)+3.0,u)-8.5*4*u*(1-u)*.5
def ztop(x): a=abs(x); return min(zd(x)+6.2+1.6*math.sin(math.pi*clampf(a/XT))**2 if a<XT else zd(x)+lerp(6.2,3.0,(a-XT)/(XE-XT)),zc(x))
class Bridge:
    WD=4.6
    def __init__(s,cars=True):
        s.root=emp(); s.g=[]; cuts=[-XE,-164.,-XT,-53.,0.,53.,XT,164.,XE]; 
        for a,b in zip(cuts,cuts[1:]):
            cx=(a+b)/2; e=emp(s.root,(cx,0,zd(cx))); V=[];F=[]; O=V3(cx,0,zd(cx)); n=max(2,round((b-a)/7.6)); xs=np.linspace(a,b,n+1); T=lambda p,q,r:tube(V,F,[V3(*p)-O,V3(*q)-O],r,r,4)
            for sd in(-s.WD,s.WD):
                for i,(x,x2) in enumerate(zip(xs,xs[1:])):
                    T((x,sd,zd(x)),(x2,sd,zd(x2)),.50); T((x,sd,ztop(x)),(x2,sd,ztop(x2)),.40); T((x,sd,zc(x)),(x2,sd,zc(x2)),.55); T((x,sd,zd(x)),(x,sd,ztop(x)),.24); T((x,sd,zd(x)) if i%2 else (x,sd,ztop(x)),(x2,sd,ztop(x2)) if i%2 else (x2,sd,zd(x2)),.27)
                    if zc(x)>ztop(x)+.6 and i%2==0: T((x,sd,ztop(x)),(x,sd,zc(x)),.20)
            for x in xs: T((x,-s.WD,zd(x)),(x,s.WD,zd(x)),.22)
            bb=len(V); V+=[V3(x,y,zd(x)+.12+dz)-O for x in xs for y,dz in((-3.6,0),(3.6,0),(3.6,-.4),(-3.6,-.4))]; F+=[(bb+i*4+j,bb+i*4+(j+1)%4,bb+i*4+4+(j+1)%4,bb+i*4+4+j) for i in range(n) for j in range(4)]; mesh('seg',V,F,STL,False,P=e); s.g.append((e,a,b,O.copy()))
        s.tw=[]
        for x in(-XT,XT):
            e=emp(s.root,(x,0,ZP)); V=[];F=[]; O=V3(x,0,ZP); H_=ZT-ZP
            for sd in(-s.WD-.6,s.WD+.6): [tube(V,F,[V3(dx*1.4,sd,0),V3(dx*.75,sd*.94,H_)],.85,.70,6) for dx in(-1,1)]; [tube(V,F,[V3(lerp(1.4,.75,z/H_),sd,z),V3(-lerp(1.4,.75,(z+3)/H_),sd,z+3)],.12,.12,4) for z in np.arange(0,H_-3,3)]
            lv=[0,8,zd(x)-ZP-2.2,zd(x)-ZP+8.5,31,39,H_-.4]
            for a,b in zip(lv,lv[1:]):
                [tube(V,F,[V3(0,-s.WD-.6,z),V3(0,s.WD+.6,z)],.55,.55,5) for z in(a,b)]
                if not(a<zd(x)-ZP<b): [tube(V,F,[V3(0,q*(-s.WD-.6),a),V3(0,q*(s.WD+.6),b)],.42,.42,5) for q in(-1,1)]
            mesh('tower',V,F,STL,False,P=e); s.tw.append((e,x))
            v,f=ringm([(-4,3.6,9.4,0),(ZP-1.6,2.6,7.6,0),(ZP-1.5,3.1,8.2,0),(ZP,3.1,8.2,0)],20); o=mesh('pier',v,f,STN,False); o.location=(x,0,0)
        for sd in(-1,1):       # the stub ends on land
            x=sd*XE; box(None,(x+sd*3,0,13),(7,12,28),STN); [box(None,(x+sd*(24+36*i),0,12.5),(4,9,30),STN) for i in range(5)]; V=[];F=[]; [tube(V,F,[V3(x+sd*q,y,zd(x)-.03*max(0,q-60)),V3(x+sd*(q+8),y,zd(x)-.03*max(0,q-52))],.25,.25,4) for q in range(0,176,8) for y in(-4,4)]; b=len(V); V+=[V3(x+sd*q,y,zd(x)-.03*max(0,q-60)+.1) for q in range(0,185,8) for y in(-4,4)]; F+=[(b+2*i,b+2*i+1,b+2*i+3,b+2*i+2) for i in range(22)]; mesh('app',V,F,STL,False)
        s.cars=[]
        if cars:
            K=minis(); g=random.Random(12); xsL=[]; P=[]; 
            for i in range(37):
                fall=i<31; ln=1 if i%2 else -1
                for _ in range(400):
                    x=g.uniform(-XE+6,XE-6) if fall else g.choice((-1,1))*g.uniform(XE+6,XE+70)
                    if all(abs(x-q)>9.5 or l!=ln for q,l in P): break
                P.append((x,ln)); me,L_=K[3] if i in(4,13,22) else K[g.randrange(3)]; j=next((q for q,(e,a,b,O) in enumerate(s.g) if a<=x<b),None); par=s.g[j][0] if j is not None else s.root; O=s.g[j][3] if j is not None else V3(0,0,0); o=inst(me,par,V3(x,-ln*1.75,(zd(x) if abs(x)<XE else zd(XE)-.03*max(0,abs(x)-XE-60))+.15)-O,(0,0,-ln*math.pi/2),1,3); s.cars.append((o,ln,L_,o.location.copy()))
    def lights(s,v=1.):
        bpy.context.view_layer.update(); o=[]
        for c,ln,L_,_ in s.cars:
            M=c.matrix_world; 
            for q,kd in((L_/2+.1,'white'),(-L_/2-.1,'red')):
                p=M@V3(0,q,.72); d=(co.location-p).normalized().dot((M.to_3x3()@V3(0,1 if q>0 else -1,0))); a=clampf(d*1.4+.25)*v
                if p.z>.3 and a>.04: o.append((*p,.40,a,kd))
        return o
def river():
    W_=vary(mat('water',(.016,.018,.021),None,.45,.25),(.007,.008,.010),.05,.4,.6,.5,.35,False,.35); mesh('water',[(-900,-700,0),(900,-700,0),(900,400,0),(-900,400,0)],[(0,1,2,3)],W_,False)
    V=[];F=[]; g=random.Random(4)
    for sd in(-1,1):       # the two banks
        xs=[sd*q for q in(205,222,245,300,900)]; ys=np.arange(-700,401,20); b=len(V); V+=[(x+(12*nz(y,0,60,3+sd) if i<2 else 0),y,(-3,7,14,17,20)[i]) for y in ys for i,x in enumerate(xs)]; F+=[(b+j*5+i,b+j*5+i+1,b+j*5+i+6,b+j*5+i+5) for j in range(len(ys)-1) for i in range(4)]
    mesh('bank',V,F,GRS)
def railbridge(y=150):
    V=[];F=[]; T=lambda p,q,r:tube(V,F,[V3(*p),V3(*q)],r,r,4); X_=[-230,-120,20,150,240]
    for a,b in zip(X_,X_[1:]):
        n=10; xs=np.linspace(a+3,b-3,n+1); h=lambda i:6+7*math.sin(math.pi*i/n)
        for sd in(-3,3): [(T((xs[i],y+sd,22),(xs[i+1],y+sd,22),.5),T((xs[i],y+sd,22+h(i)),(xs[i+1],y+sd,22+h(i+1)),.4),T((xs[i],y+sd,22),(xs[i],y+sd,22+h(i)),.25),T((xs[i],y+sd,22 if i%2 else 22+h(i)),(xs[i+1],y+sd,22+h(i+1) if i%2 else 22),.25)) for i in range(n)]
    mesh('rail',V,F,STL,False); [box(None,(x,y,9),(5,12,26),STN) for x in X_]
def frame330(d=0.,crk=0.):
    pass
