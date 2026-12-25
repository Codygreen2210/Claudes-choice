# exec'd inside scene.py: a straight Texas farm road at night, pines on both sides. the road runs along +y
ASP=vary(mat('asph',(.050,.050,.053),None,.75,.4),(.034,.034,.036),1.1,.35,.65,.35,40,False,.01); GRS=vary(mat('grass',(.105,.115,.055)),(.060,.062,.032),1.3,.35,.65,.5,9); PLN=mat('pline',(.62,.50,.16)); WLN=mat('wline',(.55,.55,.52)); BRK=vary(mat('bark',(.20,.150,.115)),(.105,.080,.062),3.,.4,.6,.9,11); NDL=mat('needle',(.080,.120,.050)); NDL2=mat('needle2',(.110,.140,.060)); TUF=mat('tuft',(.19,.18,.085))
HWD=3.5
def H(x,y):
    a=abs(x)
    if a<HWD+.15: return 0.
    return -.55*ss(HWD+.2,6.2,a)+.70*ss(6.4,9.5,a)+.10*nz(x,y,2.2,3)*ss(HWD+.3,5,a)
def road(y0=-60,y1=260,dash=True):
    xs=sorted({*[s*v for s in(-1,1) for v in(0,1.7,3.5,3.66,3.9,4.4,5,5.6,6.2,7,8,9.5,12,16,24,40,80,160)]}); ys=[y0+i*1.5 for i in range(int((min(y1,110)-y0)/1.5))]+[110+i*12 for i in range(int(max(0,y1-110)/12)+1)]; n=len(xs); V=[(x,y,H(x,y)) for y in ys for x in xs]; F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)]; o=mesh('ground',V,F,[ASP,GRS]); o.data.polygons.foreach_set('material_index',np.array([0 if abs((V[f[0]][0]+V[f[1]][0])/2)<HWD+.05 else 1 for f in F],np.int32)); o.data.update()
    V=[];F=[]; y=y0
    while y<y1: b=len(V); V+=[(-.06,y,.006),(.06,y,.006),(.06,y+3,.006),(-.06,y+3,.006)]; F.append((b,b+1,b+2,b+3)); y+=12
    mesh('dash',V,F,PLN,False); [mesh('edge',[(s*3.28,y0,.005),(s*3.38,y0,.005),(s*3.38,y1,.005),(s*3.28,y1,.005)],[(0,1,2,3) if s>0 else (0,1,2,3)],WLN,False) for s in(-1,1)]
    V=[];F=[]
    for _ in range(9000):
        x=R.choice((-1,1))*(HWD+.2+abs(R.gauss(0,3.2))); y=R.uniform(y0*.4,75); h=H(x,y); a=R.random()*6.28
        for _ in range(3): a+=2.1; l=R.uniform(.14,.42); u=V3(math.cos(a),math.sin(a),0)*.025; b=len(V); p=V3(x+R.gauss(0,.05),y+R.gauss(0,.05),h-.01); tp=p+V3(R.gauss(0,.10),R.gauss(0,.10),l); V+=[p-u,p+u,tp]; F.append((b,b+1,b+2))
    mesh('tufts',V,F,TUF,False)
TR=[]
def pines(n=6):
    for q in range(n):
        V=[];F=[];LV=[];LF=[]; Ht=R.uniform(17,23); bd=V3(R.uniform(-.8,.8),R.uniform(-.8,.8),0); at=lambda z:V3(bd.x*(z/Ht)**2,bd.y*(z/Ht)**2,z); tube(V,F,[at(z) for z in(-.8,0,1,4,8,12,Ht*.8,Ht)],.27,.05,9); z0=Ht*R.uniform(.42,.58)
        for i in range(34):
            z=lerp(z0,Ht*.99,(i/33)**.9); a=i*2.4+R.uniform(-.4,.4); L=(1.10-.95*((z-z0)/(Ht-z0))**1.3)*R.uniform(2.0,3.6)*(1 if i>5 else .75); d=V3(math.cos(a),math.sin(a),R.uniform(-.10,.30)); p=at(z); B=[p+d*L*s+V3(0,0,.16*L*s*s-.10*L*s) for s in(0,.5,1)]; tube(V,F,B,.055,.014,4)
            for k in range(15):
                s=R.uniform(.30,1.05); c=B[0].lerp(B[-1],s)+V3(R.gauss(0,.24),R.gauss(0,.24),R.gauss(.05,.13)); e=R.uniform(.20,.42)
                for _ in range(3): u=V3(R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.35,.7)).normalized()*e; w=V3(R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)).normalized()*e*.20; b=len(LV); LV+=[c-u*.3-w,c-u*.3+w,c+u]; LF.append((b,b+1,b+2))
        TR.append((mesh('tk',V,F,BRK,True,False),mesh('lv',LV,LF,R.choice((NDL,NDL2)),False,False)))
def tree(x,y,s=1.): r=R.random()*6.28; [inst(m,None,(x,y,H(x,y)-.1),(0,0,r),s) for m in R.choice(TR)]
def forest(y0=-30,y1=170,x0=9.5,deep=40,step=4.2,keep=.80,clear=None):
    y=y0
    while y<y1:
        for sd in(-1,1):
            x=x0
            while x<x0+deep*(1 if y<90 else .5):
                a,b=sd*(x+R.uniform(0,2.)),y+R.uniform(-1.8,1.8)
                if R.random()<keep and not(clear and clear(a,b)): tree(a,b,R.uniform(.82,1.12))
                x+=step*(1+.012*x)
        y+=step*(1+.004*max(0,y))
def fence(x,y0,y1):
    for y in np.arange(y0,y1,3.6): cap(None,(x,y,H(x,y)-.3),(x+R.gauss(0,.03),y,H(x,y)+1.15),.055,BRK)
    for z in(.45,.78,1.08): V,F=[],[]; tube(V,F,[V3(x,y,H(x,y)+z-.03*math.sin((y%3.6)/3.6*3.14)) for y in np.arange(y0,y1,1.2)],.008,.008,4); mesh('wire',V,F,CHR)
