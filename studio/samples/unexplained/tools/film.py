import sys,subprocess; sys.path.insert(0,'/root/vt/doc/tools'); from eng import *; from eng import _sk
VO=json.load(open(B+'vo/words.json')); TOTAL=VO['total']; NF=int(TOTAL*30)
AF='U.S. Air Force, Project Blue Book / National Archives'; SH=[]
def shot(a,b):
    def d(fn): SH.append((a,b,fn)); return fn
    return d
def sketch(a,b,s,off,sp=1.,extra=None):
    def fn(u,t,T):
        f=sk(s,off+t*sp); 
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        sklabel(f); return f
    SH.append((a,b,fn))
def full(a,b,n,p,q,par=26,cr=AF,extra=None,im=None):
    def fn(u,t,T):
        f=photo(n,u,p,q,par,im=im() if im else None); 
        if extra: r=extra(f,t,T,u); f=r if isinstance(r,np.ndarray) else f
        credit(f,cr); return f
    SH.append((a,b,fn))
def desk_(a,b,items,cam,extra=None,cr=AF):
    def fn(u,t,T):
        it=items(u,t) if callable(items) else items; f,M=table(it,cam,u,t)
        if extra: r=extra(f,M,t,T); f=r if isinstance(r,np.ndarray) else f
        credit(f,cr); return f
    SH.append((a,b,fn))
def doc(a,b,n,w,cams,marks=(),cr=AF,r=-.8,extra=None,others=(),bd=.0,im=None):
    """camera reads a page. cams: list of (T,(px,py,zoom)) in page pixels; marks: ('h',x0,y,x1,h,T) highlight, ('o',cx,cy,rx,ry,T) ring"""
    im=im if im is not None else src(n); k=w/im.shape[1]; ih,iw=im.shape[:2]; c,s=math.cos(math.radians(r)),math.sin(math.radians(r))
    def pos(px,py): x,y=(px-iw/2)*k,(py-ih/2)*k; return x*c-y*s,x*s+y*c
    def fn(u,t,T):
        q=cams[0][1]; 
        for (ta,ca),(tb,cb) in zip(cams,cams[1:]):
            if T>=ta: e=ss(ta,tb,T); q=[lerp(m,n_,e) for m,n_ in zip(ca,cb)]
        x,y=pos(q[0],q[1]); z=q[2]*(1+.018*t/ max(1,b-a)*3); f,M=table([*others,dict(im=im,x=0,y=0,w=w,r=r)],((x,y,z,0),(x,y,z,0)),u,t+(9 if t>-1 else 0)); A=M[-1]
        for m in marks:
            if m[0]=='h': hl(f,A,m[1],m[2],m[3],m[4],(T-m[5])/.45)
            elif m[0]=='o': ring(f,A,m[1],m[2],m[3],m[4],(T-m[5])/.5,seed=int(m[1]))
        if extra: e=extra(f,A,t,T); f=e if isinstance(e,np.ndarray) else f
        credit(f,cr); return f
    SH.append((a,b,fn))
def quote(f,l,x,y,size,t,t0,cps=24,col=CREAM,lead=1.35):
    for i,s in enumerate(l): typed(f,s,x,y+i*size*lead,size,t,t0+sum(len(q) for q in l[:i])/cps,cps,col=col)
bw=lambda c=0:np.full((H,W,3),(14,13,14),np.uint8)
# ================= cold open
def stamp0(f,t,T):
    typed(f,'APRIL 24, 1964',92,140,58,T,.8,18,box=True); typed(f,'5:45 P.M.',92,226,58,T,3.55,14,box=True,col=(90,86,240))
sketch(0,5.72,'rise',0,1,stamp0)
desk_(5.72,8.2,lambda u,t:[dict(im=printed(photo('zamora',u,(.5,.5,1.02),(.5,.45,1.10),18,764,1078),640),x=-330,y=20,w=700,r=-2.2,t0=0,frm=(-500,200)),dict(im=card((('OFFICER',44,(70,66,150)),('LONNIE ZAMORA',86),('Socorro Police',50)),900,470),x=430,y=70,w=800,r=1.6,t0=.42,frm=(600,80),clip=.86)],((-10,20,1.02,0),(20,10,1.09,.5)))
full(8.2,10.35,'door',(.52,.62,1.02),(.60,.60,1.16),30)
sketch(10.35,13.0,'rise',5.75)
sketch(13.0,15.35,'run',.3)
def radio(f,t,T): 
    f=dark(f,.18); typed(f,'“Look out the window.”',W/2,930,62,T,18.55,20,anchor='c',box=True); return f
sketch(15.35,20.0,'away',1.1,1,radio)
doc(20.0,24.45,'stmt5',1500,[(20,(640,300,1.05)),(24.4,(560,240,1.55))],[('h',222,216,365,30,20.95),('h',558,216,955,30,22.75)],r=-1.1)
full(24.45,30.25,'car',(.62,.5,1.02),(.88,.56,1.62),30)
doc(30.25,36.3,'hynek_devil',1560,[(30.2,(760,300,1.0)),(33.2,(690,232,1.35)),(36,(520,262,1.7))],[('h',1000,215,1200,32,30.35),('h',42,247,988,32,31.0),('h',186,281,562,32,34.15)],r=.7,cr='Report of Dr. J. Allen Hynek, Project Blue Book / National Archives')
P0=[('imprint',-560,-230,560,-6),('arms',430,-250,600,4),('hand',-90,170,420,-3),('three',760,190,400,5),('crouch',-660,260,600,3),('chavez_site',330,150,420,-5),('bush_c',-120,-240,620,2)]
desk_(36.3,39.45,[dict(im=pr(n,int(w)),x=x,y=y,w=w,r=r,t0=.12+i*.36,frm=(200*(-1)**i,320),spin=8*(-1)**i) for i,(n,x,y,w,r) in enumerate(P0)],((0,0,.98,-1),(20,0,1.10,1)))
desk_(39.45,41.55,[dict(im=src('fbi_env'),x=140,y=30,w=1500,r=3,t0=-9),dict(im=src('fbi1'),x=-60,y=430,w=1250,r=-2,t0=.05,frm=(0,700))],((-60,-90,.95,0),(-40,-60,1.10,0)),cr='FBI file 62-HQ-83894')
desk_(41.55,43.55,[dict(im=src('stmt4'),x=520,y=40,w=1250,r=6,t0=-9),dict(im=src('map'),x=560,y=-40,w=900,r=-7,t0=-9),dict(im=src('bbcover'),x=-340,y=20,w=700,r=-3,t0=.05,frm=(-600,0))],((0,0,1.0,0),(-60,0,1.14,-1)),cr='Blue Book report cover photo: Steve Jurvetson, CC BY 2.0')
doc(43.55,45.15,'card',1500,[(43.5,(1900,700,1.5)),(45,(1990,740,2.3))],[('o',2060,788,235,46,43.8)])
# ================= title
def title(u,t,T):
    on=ss(.35,.42,t)*(1-.7*(.55<t<.62)); it=[dict(im=src('fbi_env'),x=0,y=0,w=1950,r=-3),dict(im=src('card'),x=-560,y=330,w=1050,r=7),dict(im=pr('zamora',500),x=640,y=-210,w=480,r=6,clip=.5)]
    f,_=table(it,((0,0,.98,-1.5),(0,-10,1.08,0)),u,t+9); f=cv2.GaussianBlur(f,(0,0),3); f=tint(f,.05+.36*on)
    a=1 if t>.42 else 0; j=1+.10*(1-out((t-.42)/.35)); s=int(196*j); text(f,'STILL UNEXPLAINED',W/2,500,s,'cond',(236,242,246),a,'c',track=6)
    if t>1.15: w=1040*out((t-1.15)/.4); cv2.rectangle(f,(int(W/2-w/2),560),(int(W/2+w/2),566),RED,-1)
    typed(f,'CASE 1:  THE COP WHO SAW IT LAND',W/2,660,54,t,.95,34,anchor='c'); return f
SH.append((45.15,48.75,title))
# ================= the board
BW,BH=4600,2500
CL=[(600,560,'THE CHASE',[('postcard',-330,-170,430,-5),('zamora',350,-120,300,4),('socorro_arrow',-250,330,440,3)]),(1750,480,'THE GULLY',[('sketch1',-360,-130,420,4),('joshua',380,-140,420,-4),('door2',300,330,440,5)]),(2950,600,'THE TRACKS',[('imprint',-370,-150,420,-4),('hand',380,-170,300,5),('legs',-300,330,470,3)]),(4000,900,'THE UFO MAN',[('bbcover',-340,-190,280,-5),('arms',330,-200,420,4),('hynek1',330,300,330,-3)]),(3300,1780,'THE RED MARK',[('sketch2',-390,-160,430,-4),('map',390,-120,330,5),('stmt4',-330,330,430,2)]),(2050,1700,'THE SUSPECTS',[('surveyor',-360,-190,320,-4),('colgate',390,-190,400,4),('nike',370,270,270,-5)]),(850,1720,'THE CARD',[('card',-40,350,640,-2),('staff',-390,-190,360,5),('bush_c',390,-180,420,-4)])]
@functools.lru_cache(None)
def board():
    n=fbm(BH//2,BW//2,((1.5,1.5,1),(4,4,1.1),(14,14,.7),(300,300,.7)),9); n=cv2.resize(n,(BW,BH)); im=np.clip(np.dstack([34+7*n,58+11*n,84+15*n]),0,255).astype(np.uint8)
    def stick(p,x,y,w,r):
        k=w/p.shape[1]; q=cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h=q.shape[0]; a=math.radians(r); A=np.float32([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0]]); A[:,2]=[x,y]-A[:,:2]@np.float32([w/2,h/2]); R=int(max(w,h)*.8); x0,y0=int(x-R),int(y-R); A[:,2]-=[x0,y0]; o=cv2.warpAffine(q,A,(2*R,2*R),flags=1,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(np.full(q.shape[:2],255,np.uint8),A,(2*R,2*R),flags=1); s=cv2.GaussianBlur(m,(0,0),11); blend(im,x0+12,y0+16,(6,8,10),cv2.convertScaleAbs(s,alpha=.75)); blend(im,x0,y0,o,m)
        px,py=int(x+math.sin(a)*(h/2-22)),int(y-math.cos(a)*(h/2-22)); return px,py
    for i,(x,y,ti,ph) in enumerate(CL):
        for n_,dx,dy,w,r in ph: p=stick(printed(src(n_),w,.03 if n_ not in('map','legs','sketch1','sketch2','stmt4','card','hynek1') else .0),x+dx,y+dy,w,r); cv2.circle(im,(p[0]+4,p[1]+6),13,(10,12,14),-1,16); cv2.circle(im,p,12,(40,40,190),-1,16); cv2.circle(im,(p[0]-4,p[1]-4),4,(150,150,240),-1,16)
        c=card(((f'{i+1}',116,(40,36,180),'cond'),(ti,64,INK,'cond')),470,300,10+i,False,top=156,align='c'); stick(c,x+10,y+40,470,(-1.5,1,-1,2,-2,1.2,-.8)[i])
    return im
@functools.lru_cache(None)
def boardm(): return cv2.resize(board(),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def bcam(cx,cy,d,yaw,pit,ro=0):
    """look at board point (cx,cy) from distance d, turned by yaw / pitch"""
    f=1500.; cyw,syw,cp,sp=math.cos(yaw),math.sin(yaw),math.cos(pit),math.sin(pit); R=np.float64([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.float64([[cyw,0,syw],[0,1,0],[-syw,0,cyw]]); c,s=math.cos(ro),math.sin(ro); R=np.float64([[c,-s,0],[s,c,0],[0,0,1]])@R
    K=np.float64([[f,0,W/2],[0,f,H/2],[0,0,1]]); T=np.float64([0,0,d]); return K@np.column_stack([R[:,0],R[:,1],T-R@np.float64([cx,cy,0])])
def boardshot(a,b,i):
    x1,y1=CL[i][0]+10,CL[i][1]+40; x0,y0=(CL[i-1][0],CL[i-1][1]) if i else (1500,1150)
    def fn(u,t,T):
        D=b-a; e=ss(0,D*.74,t); e2=ss(0,D,t); x,y=lerp(x0,x1,e),lerp(y0,y1,e); d=lerp(2100,1040,ss(D*.12,D*.95,t))+520*math.sin(math.pi*min(1,t/(D*.74))); sg=1 if x1>=x0 else -1; Hm=bcam(x,y,d,sg*lerp(.42,.05,e2),lerp(.24,.03,e2),sg*lerp(-.03,.0,e2)); q=.5
        f=cv2.warpPerspective(boardm() if d>1450 else board(),Hm@np.diag([2,2,1.]) if d>1450 else Hm,(W,H),flags=1,borderMode=cv2.BORDER_CONSTANT,borderValue=(10,12,14))
        def pj(p): v=Hm@np.float64([p[0],p[1],1]); return v[:2]/v[2]
        for j in range(1,i+1):
            p,q_=np.float64(CL[j-1][:2])+[10,-96],np.float64(CL[j][:2])+[10,-96]; k=1. if j<i else out((t-.25)/(D*.55)); P=[]
            for s in np.linspace(0,k,20): r=p+(q_-p)*s; r=r+[0,70*math.sin(math.pi*s)*k]; P.append(pj(r))
            stroke(f,np.float32(P)+[3,6],(8,8,10),6); stroke(f,P,(44,40,196),5); [cv2.circle(f,tuple(int(v) for v in pj(c)),int(13*1040/d+3),(40,40,190),-1,16) for c in ([p,q_] if k>.99 else [p])]
        lt=cv2.merge([lamp()]*3); return cv2.multiply(f,lt,scale=1.18,dtype=cv2.CV_8U)
    SH.append((a,b,fn))
boardshot(48.75,50.35,0)
# ================= 1 the chase
full(50.35,53.55,'postcard',(.5,.55,1.0),(.55,.45,1.16),0,'Postcard, 1930s-40s: Tichnor Brothers Collection, Boston Public Library')
full(53.55,57.05,'socorro_arrow',(.42,.45,1.0),(.62,.40,1.30),30)
LL=lambda lo,la,s=300,x0=960,y0=560:(x0+(lo+106.2)*s*.83,y0-(la-34.2)*s)
NMO=[(-109.05,37),(-103,37),(-103.04,32),(-106.62,32),(-106.53,31.78),(-108.21,31.78),(-108.21,31.33),(-109.05,31.33),(-109.05,37)]; RIO=[(-105.72,37),(-105.75,36.4),(-106.1,36.05),(-106.35,35.5),(-106.68,35.1),(-106.75,34.6),(-106.88,34.06),(-107.0,33.6),(-107.2,33.15),(-107.0,32.7),(-106.75,32.3),(-106.53,31.8)]; WS=[(-106.75,33.85),(-106.1,33.85),(-106.05,32.45),(-106.75,32.45)]
@functools.lru_cache(None)
def nm():
    s=300; h,w=2300,1900; im=paper(w,h,8,(150,168,172)).copy(); pt=lambda L:np.round(np.float32([LL(*p,300,1000,1150) for p in L])*8).astype(np.int32)
    n=fbm(h,w,((40,40,1),(120,120,1.2)),21); im=np.clip(im*(.80+.05*n[...,None]),0,255).astype(np.uint8)
    lap=np.abs(cv2.Laplacian(cv2.GaussianBlur((n*3%1).astype(np.float32),(0,0),1),cv2.CV_32F)); im=np.clip(im-lap[...,None]*70,0,255).astype(np.uint8)
    cv2.polylines(im,[pt(RIO)],False,(150,120,70),9,16,3); cv2.polylines(im,[pt(NMO)],True,(48,46,50),7,16,3); cv2.polylines(im,[pt([(-106.6,37),(-106.2,35.7),(-106.65,35.08),(-106.78,34.6),(-106.9,34.06),(-107.25,33.13),(-106.8,32.3),(-106.5,31.8)])],False,(70,72,150),4,16,3)
    for lo,la,n_,sz in((-106.65,35.08,'ALBUQUERQUE',44),(-105.94,35.69,'SANTA FE',36),(-106.78,32.31,'LAS CRUCES',36)): x,y=LL(lo,la,300,1000,1150); cv2.circle(im,(int(x),int(y)),9,(40,40,44),-1,16); text(im,n_,x+20,y+14,sz,'condl',(44,44,48),shadow=False)
    return im
def nmmap(a,b,p,q,ex):
    def fn(u,t,T):
        e=ss(0,1,u); cx,cy,z=[lerp(m,n_,e) for m,n_ in zip(p,q)]; X,Y=LL(cx,cy,300,1000,1150); A=np.float32([[z,0,W/2-z*X],[0,z,H/2-z*Y]]); f=cv2.warpAffine(nm(),A,(W,H),flags=1 if z<1.3 else 2,borderMode=cv2.BORDER_REPLICATE); f=cv2.multiply(f,cv2.merge([lamp()]*3),dtype=cv2.CV_8U); g=lambda lo,la:A[:,:2]@np.float32(LL(lo,la,300,1000,1150))+A[:,2]; ex(f,g,t,T,z); credit(f,'Map drawn for this film'); return f
    SH.append((a,b,fn))
def m1(f,g,t,T,z):
    p=g(-106.9,34.06); ring(f,np.float32([[1,0,0],[0,1,0]]),p[0],p[1],40,34,(T-57.2)/.4); cv2.circle(f,tuple(int(v) for v in p),12,(30,28,170),-1,16); text(f,'SOCORRO',p[0]-60,p[1]+18,64,'cond',(30,28,160),1,'r',shadow=False)
    k=out((T-58.1)/.5)
    if k>0:
        P=np.float32([g(*q) for q in WS]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(P).astype(np.int32)],int(90*k),16); blend(f,0,0,(40,60,190),m); cv2.polylines(f,[np.round(P*8).astype(np.int32)],True,(36,34,170),5,16,3); c=P.mean(0); text(f,'WHITE SANDS',c[0],c[1]-14,54,'cond',(30,28,44),k,'c',shadow=False); text(f,'MISSILE RANGE',c[0],c[1]+48,40,'condl',(30,28,44),k,'c',shadow=False)
nmmap(57.05,60.2,(-106.3,34.4,.9),(-106.6,33.55,1.5),m1)
full(60.2,64.1,'nike',(.5,.75,1.0),(.52,.42,1.22),22,'Missile test, White Sands, 1960: U.S. Army photo, CC BY 2.0')
DZ=card((('LONNIE ZAMORA',80),('Police officer, Socorro, N.M.',46),('On the force: about 5 years',46),('Shift: 2 to 10 p.m.',46)),1000,520,31)
desk_(64.1,68.75,lambda u,t:[dict(im=printed(photo('zamora',u,(.5,.5,1.02),(.5,.42,1.16),24,764,1078),720),x=-390,y=10,w=760,r=-1.5),dict(im=DZ,x=420,y=60,w=900,r=1.5,t0=.35,frm=(700,0),clip=.88)],((0,0,1.0,0),(-20,-10,1.08,0)))
doc(68.75,75.0,'fbi1',1500,[(68.7,(430,560,.9)),(71.6,(470,845,1.6)),(75,(450,862,1.8))],[('h',630,848,812,24,71.7),('h',122,867,740,24,72.3),('h',122,886,252,24,73.8)],'FBI report, May 8, 1964 / file 62-HQ-83894',r=1)
desk_(75.0,77.6,lambda u,t:[dict(im=photo('zamora',u,(.5,.40,1.0),(.5,.42,1.14),26,1300,980),x=0,y=0,w=1980,r=0)],((0,0,1,0),(0,0,1.0,0)))
def st1(f,t,T,u): typed(f,'FRIDAY, APRIL 24, 1964',92,140,50,t,.1,30,box=True); typed(f,'5:45 P.M.',92,216,50,t,.95,20,box=True,col=(90,86,240))
full(77.6,80.55,'court',(.45,.62,1.0),(.52,.66,1.18),24,'Socorro County Courthouse in 2009: AllenS, public domain',st1)
RT=[(200,1625),(145,1511),(108,1400),(108,961),(110,690),(150,640),(200,597),(290,570),(420,546),(508,558),(640,600),(760,610),(900,585),(1010,520),(1075,430),(1098,350)]
def along(P,u):
    P=np.float32(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=u*L[-1]; i=min(len(P)-2,int(np.searchsorted(L,s,'right')-1)); return np.float32([*P[:i+1],P[i]+(P[i+1]-P[i])*((s-L[i])/max(1e-6,L[i+1]-L[i]))])
def route(a,b,u0,u1,T0,T1,lab=()):
    def ex(f,A,t,T):
        q=along(RT,max(.002,lerp(u0,u1,ss(T0,T1,T))))@A[:,:2].T+A[:,2]; stroke(f,q+np.float32([2,4]),(40,40,60),9); stroke(f,q,(36,32,205),8); p=q[-1]; cv2.circle(f,(int(p[0]),int(p[1])),19,(250,250,250),-1,16); cv2.circle(f,(int(p[0]),int(p[1])),13,(36,32,205),-1,16)
        for x,y,s,tl,an in lab:
            if T>tl: r=A[:,:2]@np.float32([x,y])+A[:,2]; text(f,s,r[0],r[1],50,'cond',(36,32,190),min(1,(T-tl)/.2),an,shadow=False)
    return ex
MC='Investigator’s map, Project Blue Book / National Archives'
doc(80.55,83.55,'map',1150,[(80.5,(330,1420,1.45)),(83.5,(330,1240,1.55))],[('h',296,1508,752,34,80.8),('h',296,1537,810,34,81.2)],MC,0,route(0,0,0,.17,81.2,83.5))
def roarword(f,t,T): return None
sketch(83.55,94.25,'chase',0)
doc(94.25,98.5,'map',1150,[(94.2,(1050,230,1.2)),(96,(1180,130,1.9)),(98.4,(1200,130,2.1))],[('o',1318,132,62,44,95.7),('h',1028,14,1340,30,96.0),('h',1028,43,1290,30,96.2)],MC)
doc(98.5,102.3,'map',1150,[(98.5,(330,900,1.3)),(102.3,(300,660,1.6))],[('h',170,130*1.0+843,680,32,98.7),('h',170,1002,680,32,99.0),('h',170,1030,660,32,99.3)],MC,0,route(0,0,.36,.62,99.6,102.0))
sketch(102.3,104.6,'chase',1.2,1.2)
boardshot(104.6,107.6,1)
# ================= 2 the gully
sketch(107.6,116.0,'hill',0)
def st2(f,t,T,u):
    if T>117.4: typed(f,'He saw it from about here.',W/2,930,56,T,117.5,22,anchor='c',box=True)
full(116.0,120.0,'joshua',(.40,.6,1.0),(.56,.5,1.22),40,AF,st2)
sketch(120.0,124.35,'far',0)
doc(124.35,128.75,'sketch1',1500,[(124.3,(760,560,.80)),(128.7,(700,420,1.12))],[('o',505,450,190,270,126.4)],'Zamora’s own sketch, Project Blue Book / National Archives',1)
def close(f,t,T):
    I=_sk['far']['info'][str(min(_sk['far']['n']-1,int((3.6+t)*7.5)))]; z=lerp(1.55,1.9,ss(0,8.7,t)); cx=np.clip(I['egg'][0]*W+10,W/2/z,W-W/2/z); cy=np.clip((1-I['egg'][1])*H+20,H/2/z,H-H/2/z); return cv2.warpAffine(f,np.float32([[z,0,W/2-z*cx],[0,z,H/2-z*cy]]),(W,H),flags=2)
sketch(128.75,137.45,'far',3.6,1,close)
doc(137.45,141.45,'map',1150,[(137.4,(600,520,1.25)),(141.4,(960,400,1.6))],[('h',384,867,875,30,139.9),('o',968,270,52,34,140.3)],MC,0,route(0,0,.62,1,137.8,141.0,((912,238,'IT WAS HERE',140.4,'r'),)))
full(141.45,144.75,'door2',(.60,.55,1.02),(.80,.52,1.34),34)
doc(144.75,148.85,'stmt6',1500,[(144.7,(700,300,1.0)),(147,(640,250,1.35))],[('h',800,232,1255,30,145.3),('h',84,261,1050,30,146.4),('h',84,261,210,30,146.4)],r=-.6)
sketch(148.85,151.75,'near',0)
SK2=lambda T:[('h',0,0,0,0,999)]
doc(151.75,155.1,'sketch2',1650,[(151.7,(780,620,.75)),(155,(760,500,1.0))],[],'Zamora’s own sketch, Project Blue Book / National Archives',-1)
sketch(155.1,159.2,'near',2.75)
doc(159.2,165.15,'sketch2',1650,[(159.2,(760,560,1.0)),(161.8,(755,540,1.15)),(163.6,(755,470,2.0))],[('o',560,590,60,70,159.7),('o',930,590,60,70,160.3),('o',755,470,84,58,162.5)],'Zamora’s own sketch, Project Blue Book / National Archives',-1)
sketch(165.15,172.15,'roar',0)
sketch(172.15,176.9,'run',0)
def duck(u,t,T):
    f=sk('run',4.7); k=out(t/.55); fl=(.5+.5*math.sin(T*31)*math.sin(T*17.3)); g=np.full((H,W,3),(12,12,14),np.uint8); a=np.full((H,W),int(255*k),np.uint8); blend(f,0,0,g,a)
    v=max(0,1-ss(3.2,4.2,t)); r=cv2.resize(_duck(),(W,H)); f=cv2.add(f,cv2.multiply(np.full_like(f,(36,96,200)),cv2.merge([cv2.convertScaleAbs(r,alpha=k*v*(.35+.5*fl))]*3),scale=1/255))
    if T>180.2:
        x=np.arange(0,W+1,6,np.float32); ph=T-x/900*0; am=np.where(True,np.interp(T-(W-x)/620,[179,181.3,181.8,182.2,182.45,183.0,183.35,183.6],[1,1,.04,.03,.55,.42,.02,.0]),0); wv=(np.sin((W-x)*.9+T*55)*.5+np.sin((W-x)*.37+T*31)*.35+np.sin((W-x)*2.1+T*80)*.3); y=540+am*190*wv; stroke(f,np.c_[x,y],tuple(int(c*ss(180.2,180.7,T)) for c in(70,70,225)),4)
        if T>183.7: typed(f,'No sound at all.',W/2,650,60,T,183.85,20,anchor='c')
    return f
@functools.lru_cache(None)
def _duck():      # light leaking between folded arms
    m=np.zeros((270,480),np.uint8); cv2.line(m,(60,40),(300,150),150,7,16); cv2.line(m,(180,235),(430,90),120,5,16); cv2.ellipse(m,(360,60),(60,16),20,0,360,90,-1,16); return cv2.GaussianBlur(m,(0,0),7)
SH.append((176.9,185.2,duck))
def twenty(f,t,T):
    q=int(((T-185.2)+.55)*10+1e-6)/10-.55+185.2; xs,qs,ys=(1430,1095,815,620,465),(189.6,190.4,191.2,192.0,192.8),(672,678,672,665,650)
    if 190.35<T<193.0: x=float(np.interp(q,qs,xs)); y=float(np.interp(q,qs,ys)); ring(f,np.float32([[1,0,x],[0,1,y]]),0,0,120,74,(T-190.4)/.35,th=7)
    if 190.6<T<193.0: typed(f,'DYNAMITE SHACK',min(1250,max(200,x-190)),850,50,T,190.65,24,box=True)
    if T>195.1: typed(f,'“possibly 20 seconds--just a guess”',W/2,930,56,T,196.8,26,anchor='c',box=True)
sketch(185.2,198.7,'away',.55,1,twenty)
boardshot(198.7,201.55,2)
# ================= 3 the tracks
CZ=card((('SGT. SAM CHAVEZ',80),('New Mexico State Police',46),('First to reach him.',46),('Asked to come alone.',46)),1000,520,33)
desk_(201.55,207.9,lambda u,t:[dict(im=printed(photo('chavez',u,(.5,.5,1.02),(.5,.42,1.16),24,764,1072),720),x=390,y=10,w=760,r=1.6),dict(im=CZ,x=-420,y=60,w=900,r=-1.5,t0=.4,frm=(-700,0),clip=.12)],((0,0,1.0,0),(20,-10,1.08,0)))
HC='Report of Dr. J. Allen Hynek, Project Blue Book / National Archives'
doc(207.9,212.9,'hynek_devil',1560,[(207.9,(700,250,1.05)),(212.8,(690,340,1.4))],[('h',985,281,1235,32,209.3),('h',45,315,1250,32,209.7),('h',45,349,945,32,211.6)],HC,.7)
full(212.9,215.4,'bush_c',(.35,.0,1.0),(.52,.36,1.22),26)
full(215.4,218.25,'chavez_site',(.6,.62,1.0),(.62,.20,1.10),26)
doc(218.25,225.0,'fbi1',1500,[(218.2,(430,400,.85)),(221,(480,520,1.45)),(225,(470,540,1.6))],[('h',238,485,798,26,220.6),('h',122,505,790,26,221.0),('h',122,524,760,26,222.2),('h',122,543,700,26,222.8)],'FBI report, May 8, 1964 / file 62-HQ-83894',-1)
def four(f,t,T,u):
    pass
full(225.0,228.35,'site_car_c',(.5,.5,1.0),(.42,.55,1.25),36)
full(228.35,230.2,'hand',(.5,.55,1.0),(.5,.5,1.14),20)
FC='FBI report, May 8, 1964 / file 62-HQ-83894'
doc(230.2,233.0,'fbi2',1560,[(230.2,(650,220,1.25)),(233,(650,200,1.4))],[('h',274,143,1232,30,230.35),('h',374,239,820,30,232.0)],FC,.6)
full(233.0,235.15,'imprint',(.5,.5,1.0),(.52,.5,1.22),40)
doc(235.15,240.6,'fbi2',1560,[(235.1,(650,330,1.15)),(240.6,(650,390,1.4))],[('h',274,335,1172,30,235.7),('h',74,366,616,30,236.3),('h',648,366,1208,30,237.7),('h',74,398,838,30,238.8)],FC,.6)
doc(240.6,246.2,'fbi2',1560,[(240.6,(650,470,1.2)),(243,(650,560,1.45)),(246,(620,580,1.6))],[('h',272,495,1150,30,241.2),('h',234,592,1150,30,243.8),('h',74,624,252,30,245.0)],FC,.6)
full(246.2,251.3,'site_nums_c',(.5,.5,1.0),(.5,.52,1.14),0,AF,lambda f,t,T,u:four(f,t,T,u))
doc(251.3,258.75,'legs',1700,[(251.3,(1250,960,.80)),(254.2,(1400,1050,1.25)),(258,(1850,1010,2.0))],[('o',1395,1546,150,56,253.9),('o',1850,1030,280,130,257.0)],'Hand-drawn plan of the marks, Project Blue Book / National Archives',0)
boardshot(258.75,261.85,3)
# ================= 4 the ufo man
desk_(261.85,265.35,[dict(im=src('map'),x=640,y=-60,w=900,r=8,t0=-9),dict(im=src('bbcover'),x=-300,y=20,w=760,r=-2,t0=.05,frm=(-600,0))],((0,0,.98,0),(-60,0,1.14,0)),cr='Blue Book report cover photo: Steve Jurvetson, CC BY 2.0')
HN=card((('DR. J. ALLEN HYNEK',76),('Astronomer, Northwestern Univ.',44),('Air Force UFO adviser',44),('Job: find the normal answer',44)),1040,520,35)
desk_(265.35,269.9,[dict(im=src('hynek1'),x=420,y=260,w=1050,r=3,t0=-9),dict(im=HN,x=-330,y=20,w=1060,r=-2,t0=.05,frm=(-700,100),clip=.12)],((0,0,1.0,0),(-60,0,1.12,0)),cr=HC)
doc(269.9,278.9,'hynek1',1500,[(269.9,(480,420,.95)),(272.3,(480,560,1.5)),(275.2,(480,560,1.6)),(277.2,(470,640,1.7))],[('h',130,558,330,20,273.2),('h',330,558,765,20,273.9),('h',150,631,662,20,276.9),('h',662,631,800,20,277.6),('h',130,650,520,20,277.9)],HC,-.8)
full(278.9,283.4,'car',(.78,.5,1.25),(.92,.56,1.75),24)
doc(283.4,290.65,'hynek_devil',1560,[(283.4,(700,430,1.1)),(286,(700,500,1.45)),(290.6,(690,530,1.55))],[('h',660,487,1275,32,284.1),('h',42,521,1222,32,285.4),('h',42,555,345,32,287.1),('h',360,555,1310,32,288.5),('h',42,590,150,32,289.5)],HC,.7)
desk_(290.65,292.15,lambda u,t:[dict(im=photo('zamora',u,(.5,.42,1.1),(.5,.42,1.18),20,1300,980),x=0,y=0,w=1980,r=0)],((0,0,1,0),(0,0,1.0,0)))
I2=np.float32([[1,0,0],[0,1,0]])
full(292.15,296.45,'notes',(.5,.5,1.0),(.70,.52,1.38),36)
full(296.45,297.85,'crouch',(.5,.55,1.05),(.44,.55,1.25),30)
def four(f,t,T,u):
    e=u*.75+.25*ss(0,1,u); im=big('site_nums_c'); ih,iw=im.shape[:2]; cx,cy,z=lerp(.5,.5,e),lerp(.5,.52,e),lerp(1.0,1.14,e); k=max(W/iw,H/ih)*z; hx,hy=W/2/k,H/2/k; X0=np.clip(cx*iw,hx,iw-hx); Y0=np.clip(cy*ih,hy,ih-hy)
    for j,(x,y) in enumerate(((173,435),(125,593),(740,363),(973,515))): ring(f,I2,(x/1298*iw-X0)*k+W/2,(y/846*ih-Y0)*k+H/2-20,72,58,(T-248.6-j*.42)/.35,seed=j+2)
def ar(f,t,T,u):
    # follow the photo's own framing for the arms
    e=u*.75+.25*ss(0,1,u); im=big('arms'); ih,iw=im.shape[:2]; cx,cy,z=lerp(.52,.53,e),lerp(.5,.5,e),lerp(1.0,1.28,e); k=max(W/iw,H/ih)*z; hx,hy=W/2/k,H/2/k; X0=np.clip(cx*iw,hx,iw-hx); Y0=np.clip(cy*ih,hy,ih-hy); p=lambda x,y:np.float32([(x*iw-X0)*k+W/2,(y*ih-Y0)*k+H/2]); a=p(.425,.402); b=p(.60,.402)
    arrow(f,a+[-20,-6],a+[-430,-60],(T-298.6)/.5,bend=-.1); arrow(f,b+[20,-6],b+[430,-60],(T-300.9)/.5,bend=.1)
    if T>299.6: text(f,'WHERE IT SAT',a[0]-440,a[1]-110,56,'cond',(36,32,200),min(1,(T-299.6)/.15),'c',shadow=False)
    if T>301.8: text(f,'WHERE IT WENT',b[0]+440,b[1]-110,56,'cond',(36,32,200),min(1,(T-301.8)/.15),'c',shadow=False)
full(297.85,302.95,'arms',(.52,.5,1.0),(.53,.5,1.28),0,AF,ar)
def lab(f,M,t,T):
    for i,(a,b,ta,tb) in enumerate((('DIRT','nothing strange',303.8,304.3),('RADIATION','normal',306.0,307.0),('ROCKET FUEL','none',309.2,310.3),('RADAR','nothing',311.1,312.2))):
        A=M[1]; 
        if A is None: continue
        if T>ta: p=at(A,70,210+i*118); text(f,a,p[0],p[1],56,'type',INK,shadow=False)
        if T>tb: p=at(A,640,210+i*118); k=1+.5*(1-out((T-tb)/.18)); text(f,b.upper(),p[0],p[1],int(58*k),'mark',(40,36,190),shadow=False)
LB=card((('LAB RESULTS',54,(70,66,150)),),1200,680,37)
desk_(302.95,312.75,[dict(im=src('soil'),x=-640,y=60,w=900,r=-4,t0=-9),dict(im=LB,x=300,y=10,w=1240,r=1.2,t0=.1,frm=(800,0),clip=.9)],((60,0,.96,0),(120,0,1.08,0)),lab,'Soil report, May 19, 1964, Project Blue Book / National Archives')
doc(312.75,319.6,'hynek2',1500,[(312.7,(500,820,1.2)),(315,(500,870,1.65)),(319.6,(490,880,1.8))],[('h',540,853,830,20,314.0) if 0 else ('h',500,834,830,20,316.8),('h',160,853,828,20,317.4),('h',160,889,828,20,318.0),('h',160,908,725,20,318.7)],HC,.8)
boardshot(319.6,322.6,4)
# ================= 5 the red mark
def zm(a,b,off):
    def fn(u,t,T):
        im=sk('near',off+t*.7); z=lerp(2.2,3.1,ss(0,1,u)); I=_sk['near']['info'][str(min(_sk['near']['n']-1,int((off+t*.7)*7.5)))]; cx,cy=I['egg'][0]*W+70,(1-I['egg'][1])*H+10; f=cv2.warpAffine(im,np.float32([[z,0,W/2-z*cx],[0,z,H/2-z*cy]]),(W,H),flags=2); sklabel(f); return f
    SH.append((a,b,fn))
zm(322.6,324.4,3.0)
doc(324.4,328.95,'stmt6',1500,[(324.4,(650,330,1.1)),(328.9,(640,395,1.5))],[('h',84,375,398,30,327.0),('h',545,375,1198,30,325.0),('h',84,404,420,30,325.8)],r=.7)
SC='Zamora’s own sketch, Project Blue Book / National Archives'
doc(328.95,333.55,'sketch2',1650,[(328.9,(760,520,1.0)),(331.2,(755,470,1.6)),(333.5,(755,470,3.0))],[('o',755,468,70,50,331.9)],SC,-1)
doc(333.55,335.45,'stmt4',1500,[(333.5,(560,120,1.4)),(335.4,(700,100,2.4))],[('o',705,105,64,44,333.9)],r=.5)
doc(335.45,337.75,'stmt4',1500,[(335.4,(700,80,1.7)),(337.7,(760,60,1.95))],[('h',560,48,905,32,336.4)],r=.5)
doc(337.75,339.9,'map',1150,[(337.7,(1010,1240,1.7)),(339.9,(1030,1245,2.1))],[('h',778,1221,1268,32,338.2),('o',1057,1284,44,46,338.9)],MC)
@functools.lru_cache(None)
def sym(k):
    im=paper(560,640,50+k).copy(); c=(36,34,186); th=16; P=lambda L:cv2.polylines(im,[np.round(np.float32(L)*8).astype(np.int32)],False,c,th,16,3)
    if k==0: P([(280+130*math.cos(a),330-130*math.sin(a)) for a in np.linspace(0,math.pi,24)]); P([(280,345),(280,245)]); P([(235,290),(280,240),(325,290)]); P([(205,400),(355,400)])
    elif k==1: P([(280+140*math.cos(a),380-150*math.sin(a)) for a in np.linspace(0,math.pi,24)]); P([(205,372),(280,262),(355,372),(205,372)]); P([(258,350),(280,318),(302,350)])
    elif k==2: P([(160,420),(280,200),(400,420)]); [P([(280-w,y),(280+w,y)]) for y,w in((290,72),(345,102),(400,132))]
    text(im,('IN HIS SKETCH','IN HIS STATEMENT','TOLD LATER')[k],280,560,40,'type',INK,1,'c',shadow=False); return im
desk_(339.9,346.35,[dict(im=sym(0),x=-600,y=20,w=540,r=-3,t0=.1,frm=(-300,300)),dict(im=sym(1),x=0,y=40,w=540,r=2,t0=.55,frm=(0,400)),dict(im=sym(2),x=600,y=10,w=540,r=-1.5,t0=1.0,frm=(300,300))],((0,20,1.0,-.6),(0,20,1.10,.6)),lambda f,M,t,T:text(f,'WHICH ONE IS REAL?',W/2,140,70,'cond',CREAM,min(1,max(0,(T-344.6)/.3)),'c'),'Marks redrawn from the case file and later accounts')
def bl(f,M,t,T):
    A=M[0]; k=out((T-347.0)/.7)
    if k>0 and A is not None:
        for j,y in enumerate((235,290,345,400)): u=min(1,max(0,k*4-j)); q=np.float32([[90,y],[90+385*u,y+4],[90+385*u,y+58],[90,y+54]])@A[:,:2].T+A[:,2]; cv2.fillConvexPoly(f,np.round(q*16).astype(np.int32),(16,16,18),16,4)
    if T>350.4: p=at(A,280,120); text(f,'NOT PROVEN',p[0],p[1],int(74*(1+.6*(1-out((T-350.4)/.16)))),'cond',(40,36,190),1,'c',shadow=False)
desk_(346.35,354.5,[dict(im=sym(0),x=0,y=0,w=760,r=-1.5)],((0,0,.92,0),(0,0,1.10,1)),bl,'Marks redrawn from the case file')
boardshot(354.5,357.45,5)
# ================= 6 the suspects
def scard(i,t1,x,t0): return dict(im=card(((f'SUSPECT {i}',50,(70,66,150)),(t1,70,INK,'mark')),720,420,60+i,top=160),x=x,y=0,w=560,r=(-2,1,-1.4)[i-1],t0=t0,frm=(0,420),pin=0)
desk_(357.45,362.75,[scard(1,'SECRET TEST',-590,1.0),scard(2,'A PRANK',0,1.35),scard(3,'HE MADE IT UP',590,1.7)],((0,0,1.0,0),(-30,0,1.05,0)),lambda f,M,t,T:ring(f,M[0],330,235,330,150,(T-360.9)/.4) if M[0] is not None else None,'')
full(362.75,367.75,'surveyor',(.5,.62,1.0),(.52,.50,1.25),46,'Surveyor moon lander: NASA')
LG=card((('WHITE SANDS RANGE LOG',62),('24 April 1964',46,(70,66,150)),('Surveyor test, set for that morning',46),('Hung from a small helicopter',46),('Crew: 2',46)),1240,640,39)
desk_(367.75,375.4,[dict(im=pr('nike',600),x=690,y=-20,w=620,r=5,t0=-9),dict(im=LG,x=-250,y=20,w=1240,r=-1.2,t0=.1,frm=(-800,0),clip=.1)],((0,0,.98,0),(-60,0,1.10,0)),lambda f,M,t,T:[hl(f,M[1],52,y,x1,56,(T-ta)/.4) for y,x1,ta in((199,430,371.4),(266,1090,370.0),(333,850,372.2),(400,320,374.0))] and None,'Summary of the log page published by Dave Thomas, NMSR')
def chk(f,M,t,T):
    A=M[0]
    if A is None: return
    for i,(a,ta,ok) in enumerate((('Legs',375.6,1),('Flame',376.2,1),('Two men',376.7,1),('Same time of day',379.6,0),('Same place',380.6,0))):
        if T>ta:
            p=at(A,200,215+i*98); text(f,a,p[0],p[1],60,'type',INK,shadow=False); q=at(A,110,215+i*98); k=out((T-ta-.1)/.2); z=26
            if ok: stroke(f,[q+[-z,-z*.7],q+[-z*.2,0],q+[-z*.2+z*1.3*k,-z*1.7*k]],(70,130,40),9)
            else: stroke(f,[q+[-z,-z*1.6],q+[-z+2*z*k,-z*1.6+2*z*k]],RED,9); stroke(f,[q+[z,-z*1.6],q+[z-2*z*k,-z*1.6+2*z*k]],RED,9)
    if T>380.0: p=at(A,760,509); text(f,'morning / 5:45 p.m.',p[0],p[1],46,'hand' if 0 else 'type',(40,36,180),min(1,(T-380)/.2),shadow=False)
desk_(375.4,383.4,[dict(im=card((('DOES IT FIT?',56,(70,66,150)),),1300,720,41),x=0,y=0,w=1320,r=-.8,t0=.0,frm=(0,500),clip=.92)],((0,0,1.0,0),(40,10,1.12,0)),chk,'')
doc(383.4,391.35,'card',1700,[(383.4,(1500,900,.85)),(386,(1990,1060,1.45)),(391,(1990,1090,1.65))],[('h',1448,972,2486,48,387.6),('h',1448,1026,2425,48,388.1),('h',1448,1080,2460,48,389.3),('h',1448,1135,1690,48,390.0)],'Project Blue Book record card / National Archives',.4)
full(391.35,398.9,'tech',(.5,.55,1.0),(.60,.42,1.32),40,'New Mexico Tech and “M” Mountain today: Puro spana, public domain')
def cg(f,t,T,u):
    if T>401.1: typed(f,'STIRLING COLGATE',W/2,940,60,T,401.1,22,'cond',anchor='c',box=True)
full(398.9,402.25,'colgate',(.5,.5,1.0),(.50,.42,1.7),16,'Stirling Colgate (dark jacket), 1973: Los Alamos, public domain',cg)
def nt(f,M,t,T):
    A=M[1]
    if A is not None:
        for i,s in enumerate(('“I have good indication of','student who has engineered','hoax. Student has left.”')): p=at(A,80,190+i*92); typed(f,s,p[0],p[1],84,T,402.4+i*.95,30,'hand',(120,60,30),shadow=False)
desk_(402.25,406.5,[dict(im=pr('colgate',700),x=680,y=-150,w=700,r=5,t0=-9),dict(im=card(((' ',50),),1100,480,43,False),x=-180,y=40,w=1240,r=-1.6,t0=.0,frm=(-300,300))],((0,0,1.0,0),(-60,10,1.12,0)),nt,'Colgate’s note to Linus Pauling, 1960s: words as published by NMSR')
def bal(u,t,T):
    f=sk('away',0); f[:]=(140,165,176); g=fbm_p(); f=cv2.add(f,g); x=W/2+60*math.sin(t*.9); y=430-40*t; k=(int(T*8)%3)*3
    P=lambda L,c,w:stroke(f,np.float32(L)+[x+k*.6,y-k*.5],c,w)
    bag=[(170*math.sin(a)*(1+.10*math.cos(a)),-190*math.cos(a)+(40*max(0,-math.cos(a))**3)) for a in np.linspace(.35,2*math.pi-.35,50)]; bag=[(p[0],-p[1]) for p in bag]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.float32(bag)+[x,y])*8).astype(np.int32)],150,16,3); blend(f,0,0,(226,238,242),m); P(bag+[bag[0]] if 0 else bag,(36,36,40),6); P([(-58,176),(-46,236)],(36,36,40),4); P([(58,176),(46,236)],(36,36,40),4); P([(-52,240),(52,240)],(36,36,40),6); P([(-10,238),(-10,206),(10,206),(10,238)],(36,36,40),4)
    fl=[(-9,200),(-13,180+4*math.sin(t*30)),(0,150+8*math.sin(t*23)),(13,180),(9,200)]; m[:]=0; cv2.fillPoly(m,[np.round((np.float32(fl)+[x,y])*8).astype(np.int32)],235,16,3); blend(f,0,0,(60,160,250),m); typed(f,'“a candle in a balloon”',W/2,930,62,T,407.5,22,anchor='c',box=True); text(f,'SKETCH FOR THIS FILM',W-52,H-38,21,'condl',(50,52,58),.9,'r',1.2,False); return f
@functools.lru_cache(None)
def fbm_p(): return cv2.merge([np.clip(fbm(H,W,((1.6,1.6,1),(60,60,.8)),77)*5+6,0,20).astype(np.uint8)]*3)
SH.append((406.5,409.05,bal))
doc(409.05,412.7,'stmt5',1500,[(409,(620,260,1.15)),(412.7,(620,230,1.6))],[('h',558,216,955,30,411.2)],r=.8)
CB=card((('From Hynek’s report:',44,(70,66,150)),('“...some charred cardboard',66),('was also found”',66)),1240,480,45)
desk_(412.7,418.05,[dict(im=src('hynek1'),x=460,y=230,w=1100,r=4,t0=-9),dict(im=CB,x=-120,y=-20,w=1300,r=-1.4,t0=.05,frm=(-500,300),clip=.1)],((0,0,1.0,0),(-40,0,1.14,0)),lambda f,M,t,T:hl(f,M[1],215,204,1160,70,(T-414.5)/.5),HC+' (retyped)')
def cnt(f,t,T,u):
    f=dark(f,.42)
    for i,(s,ta) in enumerate((('WINDY DAY',418.4),('A CANDLE DOESN’T ROAR',419.6),('FOUR HOLES IN THE GROUND',421.2))):
        if T>ta: q=out((T-ta)/.25); cv2.rectangle(f,(110,392+i*130),(118,392+i*130+int(76*q)),RED,-1); text(f,s,146-30*(1-q),460+i*130,76,'cond',CREAM,q)
    return f
full(418.05,423.0,'zam_rocks',(.5,.55,1.0),(.4,.5,1.2),40,AF,cnt)
full(423.0,426.75,'site_nums_c',(.65,.5,1.2),(.38,.5,1.05),40)
desk_(426.75,431.95,lambda u,t:[dict(im=scard(1,'SECRET TEST',0,0)['im'],x=-700,y=-250,w=470,r=-9,t0=-9),dict(im=scard(2,'A PRANK',0,0)['im'],x=-720,y=170,w=470,r=6,t0=-9),dict(im=scard(3,'HE MADE IT UP',0,0)['im'],x=470,y=60,w=760,r=2,t0=.7,frm=(600,0)),dict(im=printed(photo('zamora',u,(.5,.5,1.02),(.5,.44,1.12),20,764,1078),640),x=-140,y=0,w=660,r=-2)],((0,0,1.0,0),(40,0,1.10,0)),None,AF)
doc(431.95,435.7,'hynek_honest',1560,[(431.9,(700,170,1.15)),(435.7,(690,170,1.4))],[('h',34,129,792,32,432.5),('h',800,129,1296,32,433.8),('h',34,163,560,32,434.0),('h',555,163,1240,32,434.9),('h',34,197,775,32,435.1)],HC,-.7)
TK=card((('From Hynek’s report:',44,(70,66,150)),('“...his complaint about the UFO sighting',50),('was that it did not allow him to give out',50),('his full quota of tickets for the day.”',50)),1340,520,47)
desk_(435.7,441.55,[dict(im=pr('zamora',560),x=700,y=-60,w=560,r=6,t0=-9),dict(im=TK,x=-200,y=30,w=1380,r=-1.2,t0=.05,frm=(-600,200),clip=.08)],((0,0,1.0,0),(-60,0,1.10,0)),lambda f,M,t,T:[hl(f,M[1],56,y,x1,58,(T-ta)/.45) for y,x1,ta in((341,1230,439.0),)] and None,HC+' (retyped)')
full(441.55,443.8,'joshua',(.62,.5,1.3),(.45,.52,1.1),36)
T1=card((('TIP',50,(70,66,150)),('Gas station, Highway 85',56),('Customer: a “funny looking helicopter”',42),('flew right over his car',42)),1000,500,51); T2=card((('TIP',50,(70,66,150)),('Two men from Dubuque, Iowa',56),('Told their hometown paper',42),('they saw something too',42)),1000,500,52)
def tl(f,M,t,T):
    if T>454.7:
        k=out((T-454.7)/.6); f2=dark(f,.86*ss(454.7,455.2,T)); x0,x1,y=260,1660,560; cv2.line(f2,(x0,y),(int(lerp(x0,x1,k)),y),(210,218,222),5,16)
        for d,s,c,ta in((24,'IT HAPPENS',(200,214,220),454.9),(25,'THE NEWS GETS OUT',(200,214,220),455.4),(28,'GAS STATION STORY',(70,66,230),456.0),(29,'IOWA STORY',(70,66,230),456.5)):
            if T>ta: x=int(lerp(x0,x1,(d-24)/5)); cv2.circle(f2,(x,y),15,c,-1,16); up=d in(24,28); text(f2,f'APRIL {d}',x,y-(96 if up else -92),44,'cond',c,1,'c'); text(f2,s,x,y-(44 if up else -146),38,'type',CREAM,1,'c')
        return f2
desk_(443.8,458.9,[dict(im=T1,x=-430,y=-60,w=880,r=-2.4,t0=.05,frm=(-500,200),clip=.1),dict(im=T2,x=440,y=70,w=880,r=2,t0=6.9,frm=(500,200),clip=.9)],((-120,0,1.05,0),(40,0,1.0,0)),tl,'El Defensor Chieftain, April 28, 1964 / letters in the Blue Book file')
boardshot(458.9,461.85,6)
# ================= 7 the card
KC='Project Blue Book record card / National Archives'
doc(461.85,470.6,'card',1700,[(461.8,(1350,860,.62)),(464.6,(1700,560,1.0)),(466,(2050,330,1.7)),(467.6,(2050,440,1.7)),(469.6,(2080,740,2.2))],[('o',2160,310,250,72,465.5),('o',2170,455,260,76,467.0),('o',2075,790,215,42,468.7)],KC,.3)
@functools.lru_cache(None)
def dots():
    n=12618; c=145; r=math.ceil(n/c); g=np.random.default_rng(3); red=set(g.choice(n-c*3,701,replace=False).tolist()); sx=12.4; x0=(W-c*sx)/2; y0=(H-r*sx*.98)/2; a=bw(); b=bw()
    for i in range(n):
        x,y=x0+(i%c+.5)*sx,y0+(i//c+.5)*sx*.98; cv2.circle(a,(int(x*8),int(y*8)),int(4.2*8),(150,160,164),-1,16,3)
        if i in red: cv2.circle(b,(int(x*8),int(y*8)),int(5.0*8),(60,56,236),-1,16,3)
        else: cv2.circle(b,(int(x*8),int(y*8)),int(4.0*8),(40,42,44),-1,16,3)
    return a,b
def count(u,t,T):
    a,b=dots(); k=out((T-470.7)/3.2); f=bw(); y=int(H*k); f[:y]=a[:y]; k2=ss(475.0,477.3,T); 
    if k2>0: x=int(W*k2); f[:,:x]=b[:,:x]; cv2.line(f,(x,0),(x,H),(90,96,100),2) if k2<1 else None
    n=int(12618*min(1,k)); s=f'{n:,}' if T<476.2 else '701'; q=.86; m=np.zeros((H,W),np.uint8); cv2.rectangle(m,(560,390),(1360,700),int(255*q),-1); m=cv2.GaussianBlur(m,(0,0),26); blend(f,0,0,(10,10,12),m); text(f,s,W/2,590,190,'cond',CREAM if T<476.2 else (80,76,245),1,'c'); text(f,'REPORTS' if T<476.2 else 'STILL UNEXPLAINED',W/2,662,44,'cond',(190,200,206),1,'c',track=3); credit(f,'Numbers: U.S. Air Force / National Archives'); return f
SH.append((470.6,479.7,count))
desk_(479.7,485.8,lambda u,t:[dict(im=src('bbcover'),x=-760,y=80,w=620,r=-7,t0=-9),dict(im=printed(photo('staff',u,(.5,.5,1.0),(.52,.62,1.18),10,1130,850),1130),x=230,y=-20,w=1140,r=1.4,t0=.02,frm=(500,100))],((0,0,.98,0),(120,10,1.12,0)),lambda f,M,t,T:typed(f,'HECTOR QUINTANILLA (SEATED), CHIEF OF BLUE BOOK',W/2,975,46,T,480.3,34,'cond',anchor='c',box=True),'Blue Book staff, 1963: U.S. Air Force')
def pz(u,t,T):
    f=photo('zamora',u,(.5,.40,1.0),(.5,.40,1.08),20); f=dark(f,.62); quote(f,('“He is puzzled by what he saw','and frankly, so are we.”'),300,500,84,T,485.95,22); text(f,'MAJ. HECTOR QUINTANILLA',300,740,44,'cond',(90,86,235),min(1,max(0,(T-488.3)/.3))); credit(f,AF); return f
SH.append((485.8,489.75,pz))
def ph1(f,t,T,u):
    f=dark(f,.30); typed(f,'“There have been so many phone calls.”',W/2,890,62,T,494.5,24,anchor='c'); typed(f,'Zamora to UPI, April 1964',W/2,960,36,T,496.3,40,anchor='c',col=(170,182,188)); return f
full(489.75,499.6,'notes',(.68,.5,1.35),(.74,.50,1.75),20,AF,ph1)
def wr(f,t,T,u):
    if T>505.4: k=out((T-505.4)/.15); im,_=mask('WRONG SPOT','cond',int(210*(1.5-.5*k)),8); A=cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),9,1); m=cv2.warpAffine(cv2.copyMakeBorder(im,160,160,40,40,0,value=0),cv2.getRotationMatrix2D((im.shape[1]/2+40,im.shape[0]/2+160),9,1),(im.shape[1]+80,im.shape[0]+320)); blend(f,int(W/2-m.shape[1]/2),int(560-m.shape[0]/2),(36,32,200),m)
full(499.6,507.05,'boys',(.55,.5,1.0),(.66,.45,1.35),40,AF,wr)
def lz(f,t,T,u):
    if T>512.2: f=dark(f,.35*ss(512.2,513,T)); typed(f,'LONNIE ZAMORA',W/2,880,72,T,512.3,24,'cond',anchor='c'); typed(f,'Died November 2, 2009',W/2,950,46,T,513.0,30,anchor='c')
    return f
full(507.05,514.9,'zam_rocks',(.45,.5,1.0),(.16,.36,2.0),24,AF,lz)
desk_(514.9,525.6,lambda u,t:[dict(im=pr('surveyor',560),x=-610,y=0,w=560,r=-3,t0=.1,frm=(-300,400)),dict(im=pr('tech',700),x=0,y=-20,w=640,r=2,t0=3.35,frm=(0,500)),dict(im=pr('zamora',520),x=620,y=10,w=520,r=-1.5,t0=6.8,frm=(300,400))],((0,0,1.0,-1),(0,0,1.12,1)),None,'NASA / Puro spana / U.S. Air Force')
full(525.6,527.05,'site_car_c',(.45,.55,1.1),(.42,.55,1.2),30)
doc(527.05,531.7,'card',1700,[(527,(1500,800,.8)),(531.5,(2080,770,3.2))],[('o',2075,790,215,42,529.9)],KC,.3)
def end(u,t,T):
    off=1-ss(539.6,539.68,T); it=[dict(im=src('fbi_env'),x=0,y=0,w=1950,r=-3),dict(im=src('card'),x=-560,y=330,w=1050,r=7),dict(im=pr('zamora',500),x=640,y=-210,w=480,r=6,clip=.5)]
    f,_=table(it,((0,0,1.08,0),(0,-10,.98,-1.5)),u,t+9); f=tint(cv2.GaussianBlur(f,(0,0),2),.42*off)
    if off>.5:
        if T<534.3: typed(f,'WHAT DO YOU THINK HE SAW?',W/2,560,96,T,531.95,24,'cond',anchor='c')
        else: text(f,'STILL UNEXPLAINED',W/2,500,150,'cond',(236,242,246),min(1,(T-534.3)/.25),'c',track=5); cv2.rectangle(f,(W//2-400,545),(W//2+400,550),RED,-1); typed(f,'Every photo and page: public records, credited on screen.',W/2,640,36,T,535.9,40,anchor='c',col=(180,192,198))
    return f
SH.append((531.7,TOTAL+1,end))
SH.sort(key=lambda s:s[0])
for (a,b,_),(c,d,_2) in zip(SH,SH[1:]): assert abs(b-c)<.011,(a,b,c)
SFLASH=[]
def frame(i):
    T=i/30; 
    for a,b,fn in SH:
        if a<=T<b: break
    f=fn(min(1,(T-a)/(b-a)),T-a,T); f=grade(f,i)
    if T<.0: pass
    if T>TOTAL-.35: f=tint(f,max(0,(TOTAL-T)/.35))
    return f
def render(i0,i1,o):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-g','60','-bf','2','-threads','1',o+'.tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(o+'.tmp.mp4',o)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        import time; L=[float(a) for a in sys.argv[3].split(',')]; R=[]
        for T in L: t0=time.time(); g=frame(int(T*30)); R.append(cv2.putText(cv2.resize(g,(640,360),interpolation=3),f'{T:.1f}',(8,24),0,.7,(0,255,255),2)); print(T,round(time.time()-t0,2),end=' ')
        while len(R)%3: R.append(R[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,88])
    elif sys.argv[1]=='one': cv2.imwrite(sys.argv[3],frame(int(float(sys.argv[2])*30)),[1,92])
    else: render(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
