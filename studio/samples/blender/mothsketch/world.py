# exec'd inside scene.py: West Virginia, November: a narrow road through the old weapons plant, bare trees, grass-covered domes, the empty power plant. the road runs along +y
ASP=vary(mat('asph',(.055,.055,.058),None,.75,.4),(.036,.036,.038),1.1,.35,.65,.35,40,False,.01); GRS=vary(mat('grass',(.115,.115,.070)),(.066,.064,.040),1.3,.35,.65,.5,9); PLN=mat('pline',(.62,.50,.16)); WLN=mat('wline',(.55,.55,.52)); BRK=vary(mat('bark',(.22,.19,.165)),(.125,.105,.09),3.,.4,.6,.9,11); TUF=mat('tuft',(.24,.22,.13)); CON=vary(mat('conc',(.36,.35,.33),None,.9,.1),(.20,.195,.185),1.2,.35,.65,.4,6); DRK=mat('drk',(.012,.012,.014)); STN=vary(mat('stone',(.42,.41,.39),None,.85,.2),(.28,.275,.26),6,.4,.6,.3,30); WOD=vary(mat('wood',(.30,.25,.19)),(.20,.165,.125),6,.4,.6,.4,30); STL=vary(mat('steel',(.36,.36,.38),None,.55,.5),(.24,.235,.23),9,.4,.6,.3,50); DIR=vary(mat('dirt',(.20,.155,.115)),(.13,.10,.075),4,.4,.6,.9,14)
HWD=2.9; DOM=[]
def H(x,y):
    a=abs(x); z=0.
    if a>HWD+.15: z=-.28*ss(HWD+.2,4.4,a)+.36*ss(4.6,7.5,a)+.10*nz(x,y,2.2,3)*ss(HWD+.3,5,a)
    for dx,dy,r,h in DOM: d=math.hypot(x-dx,y-dy)/r; z+=h*max(0,1-d*d)**.75 if d<1 else 0
    return z
def ground(y0=-60,y1=260,fine=1.5,road_=True,half=170,lines=False):
    xs=sorted({*[s*v for s in(-1,1) for v in(0,1.5,HWD,HWD+.16,3.5,4.1,4.8,5.6,6.6,7.6,9,11,13,15,17,19,21.5,24,27,31,36,46,70,110,half)]}); ys=[y0+i*fine for i in range(int((min(y1,150)-y0)/fine))]+[min(y1,150)+i*12 for i in range(int(max(0,y1-150)/12)+1)]; n=len(xs); V=[(x,y,H(x,y)) for y in ys for x in xs]; F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)]; o=mesh('ground',V,F,[ASP,GRS]); o.data.polygons.foreach_set('material_index',np.array([0 if road_ and abs((V[f[0]][0]+V[f[1]][0])/2)<HWD+.05 else 1 for f in F],np.int32)); o.data.update()
    if lines:
        V=[];F=[]; y=y0
        while y<y1: b=len(V); V+=[(-.06,y,.006),(.06,y,.006),(.06,y+3,.006),(-.06,y+3,.006)]; F.append((b,b+1,b+2,b+3)); y+=12
        mesh('dash',V,F,PLN,False); [mesh('edge',[(s*2.70,y0,.005),(s*2.79,y0,.005),(s*2.79,y1,.005),(s*2.70,y1,.005)],[(0,1,2,3)],WLN,False) for s in(-1,1)]
def tufts(n=9000,y0=-20,y1=75,x0=None,sd=3.4,lo=.14,hi=.42,cx=0,m=None):
    V=[];F=[]; x0=HWD+.2 if x0 is None else x0
    for _ in range(n):
        x=cx+R.choice((-1,1))*(x0+abs(R.gauss(0,sd))); y=R.uniform(y0,y1); h=H(x,y); a=R.random()*6.28
        for _ in range(3): a+=2.1; l=R.uniform(lo,hi); u=V3(math.cos(a),math.sin(a),0)*.025; b=len(V); p=V3(x+R.gauss(0,.05),y+R.gauss(0,.05),h-.01); tp=p+V3(R.gauss(0,.10),R.gauss(0,.10),l); V+=[p-u,p+u,tp]; F.append((b,b+1,b+2))
    return mesh('tufts',V,F,m or TUF,False)
TR=[]
def bares(n=6):
    for q in range(n):
        V=[];F=[]; Ht=R.uniform(11,17)
        def br(p,d,L,r,dep):
            k=5 if dep<2 else 3; P=[p]; 
            for i in range(k): d=(d+V3(R.gauss(0,.13),R.gauss(0,.13),R.gauss(.05,.09))).normalized(); P.append(P[-1]+d*L/k)
            tube(V,F,P,r,r*.55,7 if dep<1 else 5 if dep<2 else 3)
            if dep>=4: return
            for i in range((6,4,4,3)[dep]):
                s=R.uniform(.35,1.) if dep else R.uniform(.38,1.); j=min(k-1,int(s*k)); b=P[j].lerp(P[j+1],s*k-j if s<1 else 1); a=R.random()*6.28; sp=R.uniform(.45,.95); u=d.cross(V3(.3,.9,.2)).normalized(); w_=d.cross(u); nd=(d*math.cos(sp)+(u*math.cos(a)+w_*math.sin(a))*math.sin(sp)+V3(0,0,.18)).normalized(); br(b,nd,L*R.uniform(.42,.62),r*.50*R.uniform(.8,1.05),dep+1)
        br(V3(0,0,-.4),V3(R.gauss(0,.04),R.gauss(0,.04),1).normalized(),Ht*.62,.20,0); TR.append(mesh('tk',V,F,BRK,True,False))
def tree(x,y,s=1.): inst(R.choice(TR),None,(x,y,H(x,y)-.1),(0,0,R.random()*6.28),s)
def forest(y0=-30,y1=170,x0=9.,deep=34,step=4.6,keep=.8,clear=None,sides=(-1,1)):
    y=y0
    while y<y1:
        for sd in sides:
            x=x0
            while x<x0+deep*(1 if y<90 else .6):
                a,b=sd*(x+R.uniform(0,2.)),y+R.uniform(-1.8,1.8)
                if R.random()<keep and not(clear and clear(a,b)): tree(a,b,R.uniform(.75,1.15))
                x+=step*(1+.014*x)
        y+=step*(1+.004*max(0,y))
def hills(y=420,h=46,w=900,m=None,seed=2):
    for q,(yy,hh) in enumerate(((y,h),(y+160,h*1.7))): n=90; xs=np.linspace(-w,w,n); V=[(x,yy,-3) for x in xs]+[(x,yy+30,hh*(.55+.55*nz(x,0,150,seed+q)+.12*nz(x,0,38,seed+q+5))) for x in xs]; mesh('hill',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)],m or GRS)
def dome(x,y,r=7.5,h=3.6): DOM.append((x,y,r,h))        # call before ground()
def domefront(x,y,r=7.5,h=3.6,sd=1):                   # concrete face and steel door of a grass-covered storage dome, facing the road
    k=-1 if x>0 else 1; e=emp(None,(x+k*r*.62,y,H(x+k*r*.80,y)-.2)); box(e,(0,0,1.5),(.5,4.2,3.4),CON,(0,0,0),.05); box(e,(k*.27,0,1.25),(.06,1.9,2.3),DRK); [box(e,(k*.30,q*.48,1.25),(.05,.90,2.2),STL,(0,0,0),.02) for q in(-1,1)]; [box(e,(k*.5,q*2.6,.9),(1.4,.35,2.4),CON,(0,0,q*k*.5),.05) for q in(-1,1)]
def plant(x,y,yaw=0,door=True):      # the empty power plant: four floors of concrete, broken windows, two stacks
    e=emp(None,(x,y,H(x,y)-.1),(0,0,yaw)); W_,D_,H_=30,18,15; box(e,(0,0,H_/2),(W_,D_,H_),CON); box(e,(6,1,H_+2.6),(13,11,5.4),CON); box(e,(0,0,H_+.2),(W_+.6,D_+.6,.5),CON); g=random.Random(3)
    for fc,(n,off) in enumerate(((7,-D_/2),(7,D_/2))):
        for i in range(n):
            for j in range(3):
                X_=-W_/2+2.4+i*(W_-4.8)/(n-1); Z_=3.0+j*4.3; 
                if j==0 and i==3: continue
                box(e,(X_,off,Z_),(2.5,.24,2.7),DRK); 
                for a in range(5): box(e,(X_-1.25+a*.625,off+(-.13 if off<0 else .13),Z_),(.06,.05,2.7),STL)
                for a in range(4): box(e,(X_,off+(-.13 if off<0 else .13),Z_-1.35+a*.9),(2.5,.05,.05),STL)
                for a in range(4):
                    for b in range(3):
                        if g.random()<.33: box(e,(X_-.94+a*.625,off+(-.10 if off<0 else .10),Z_-.9+b*.9),(.56,.02,.84),CON)
    for sd in(-1,1):
        for i in range(4):
            for j in range(3): box(e,(sd*W_/2,-D_/2+2.6+i*4.3,3.0+j*4.3),(.24,2.3,2.7),DRK); [box(e,(sd*(W_/2+.13),-D_/2+2.6+i*4.3-1.15+a*.575,3.0+j*4.3),(.05,.06,2.7),STL) for a in range(5)]; [box(e,(sd*(W_/2+.13),-D_/2+2.6+i*4.3,3.0+j*4.3-1.35+a*.9),(.05,2.3,.05),STL) for a in range(4)]
    box(e,(0,-D_/2,1.7),(3.2,.30,3.4),DRK); box(e,(-1.35,-D_/2-.9,1.6),(1.7,.10,3.1),STL,(0,0,1.25),.02); [cyl(e,(q,3.,H_+9),1.25,24,CON,'z',22,r2=1.0) for q in(-9.5,-3.5)]
    return e
def fence(x,y0,y1,post=None):
    for y in np.arange(y0,y1,3.2): cap(None,(x,y,H(x,y)-.3),(x+R.gauss(0,.03),y,H(x,y)+1.25),.06,WOD)
    for z in(.42,.76,1.10): V,F=[],[]; tube(V,F,[V3(x,y,H(x,y)+z-.03*math.sin((y%3.2)/3.2*3.14)) for y in np.arange(y0,y1,1.6)],.008,.008,4); mesh('wire',V,F,CHR)
def flash(o,p,d): o.location=p; o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
