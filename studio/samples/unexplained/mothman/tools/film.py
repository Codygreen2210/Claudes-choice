import sys,subprocess; sys.path.insert(0,'/root/vt/doc6/tools'); from eng import *; from eng import _sk
VO=json.load(open(B+'vo/words.json')); TOTAL=VO['total']; NF=int(TOTAL*30); SH=[]
RINGP=(592,590); MEMO=''
def w(b,word,k=0,end=0):
    c=[x for x in VO['words'] if x[3]==b and (x[0].strip('.,?!:')==word or word[0].islower() and x[0].lower().strip('.,?!:')==word)]; assert len(c)>k,(b,word); return c[k][2 if end else 1]
ST=lambda b:VO['starts'][b][0]; EN=lambda b:VO['starts'][b][1]
def sketch(a,b,s,off,sp=1.,extra=None):
    def fn(u,t,T):
        f=sk(s,off+t*sp)
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        sklabel(f); return f
    fn.__qualname__='sketch_'+s; SH.append((a,b,fn))
def full(a,b,n,p,q,par=26,cr='',extra=None,im=None,dk=0):
    def fn(u,t,T):
        f=photo(n,u,p,q,par,im=im() if im else None)
        if dk: f=dark(f,dk)
        if extra: r=extra(f,t,T,u); f=r if isinstance(r,np.ndarray) else f
        credit(f,cr); return f
    SH.append((a,b,fn))
def desk_(a,b,items,cam,extra=None,cr=''):
    def fn(u,t,T):
        it=items(u,t) if callable(items) else items; f,M=table(it,cam,u,t)
        if extra: r=extra(f,M,t,T); f=r if isinstance(r,np.ndarray) else f
        credit(f,cr); return f
    SH.append((a,b,fn))
def doc(a,b,n,w_,cams,marks=(),cr=MEMO,r=-.8,extra=None,others=()):
    im=src(n); k=w_/im.shape[1]; ih,iw=im.shape[:2]; c,s=math.cos(math.radians(r)),math.sin(math.radians(r))
    def pos(px,py): x,y=(px-iw/2)*k,(py-ih/2)*k; return x*c-y*s,x*s+y*c
    def fn(u,t,T):
        q=cams[0][1]
        for (ta,ca),(tb,cb) in zip(cams,cams[1:]):
            if T>=ta: e=ss(ta,tb,T); q=[lerp(m,n_,e) for m,n_ in zip(ca,cb)]
        x,y=pos(q[0],q[1]); z=q[2]*(1+.018*t/max(1,b-a)*3); f,M=table([*others,dict(im=im,x=0,y=0,w=w_,r=r)],((x,y,z,0),(x,y,z,0)),u,t+9); A=M[-1]
        for m in marks:
            if m[0]=='h': hl(f,A,m[1],m[2],m[3],m[4],(T-m[5])/.45)
            elif m[0]=='o': ring(f,A,m[1],m[2],m[3],m[4],(T-m[5])/.5,seed=int(m[1]))
        if extra: e=extra(f,A,t,T); f=e if isinstance(e,np.ndarray) else f
        credit(f,cr); return f
    SH.append((a,b,fn))
BLU=(236,178,110); RD=(90,86,240)
def quote(f,l,x,y,size,T,T0,cps=24,col=CREAM,lead=1.42,anchor='c'):
    n=0
    for i,s in enumerate(l): typed(f,s,x,y+i*size*lead,size,T,T0+n/cps,cps,col=col,anchor=anchor,box=True); n+=len(s)
def who(l1,l2,l3,seed,w_=900,h=470): return card(((l1,44,(70,66,150)),(l2,80 if len(l2)<16 else 66),(l3,46)),w_,h,seed)
def along(P,u):
    P=np.float32(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=u*L[-1]; i=min(len(P)-2,int(np.searchsorted(L,s,'right')-1)); return np.float32([*P[:i+1],P[i]+(P[i+1]-P[i])*((s-L[i])/max(1e-6,L[i+1]-L[i]))])
def glow(f,x,y,r,col,a):
    R=int(r*3.2); x0,y0,x1,y1=max(0,int(x-R)),max(0,int(y-R)),min(W,int(x+R)),min(H,int(y+R))
    if x1-x0<2 or y1-y0<2 or a<=0: return
    yy,xx=np.mgrid[y0:y1:2,x0:x1:2].astype(np.float32); g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r)); g=cv2.resize(g,(x1-x0,y1-y0),interpolation=1); add=np.clip(g[...,None]*np.float32(col)*a,0,255).astype(np.uint8); f[y0:y1,x0:x1]=cv2.add(f[y0:y1,x0:x1],add)
OWN=('span','fall','river','bar','field','lineup','owl')
TWN='Point Pleasant today. Photo: Carol M. Highsmith, Library of Congress'; TN='West Virginia Ordnance Works, 1940s. Photo: U.S. Army Corps of Engineers'; AR='Point Pleasant from the air, 2019. Photo: Antony-22, CC BY-SA 4.0'; BRC='The Silver Bridge. Old postcard, no known copyright limits, via DPLA'
WRC='The wreck, Ohio side, 1967. Public domain'; CRC='Sandhill cranes. Photo: U.S. Fish and Wildlife Service'; OWC='A barred owl. Photo: National Park Service, R. Cammauf'; SGC='State marker, Point Pleasant. Photo: Richie Diesterheft, CC BY 2.0'; CM='Cards made for this film'
YL=(120,214,240); GRN=(120,200,130); INKR=(40,36,180); IDM=np.float32([[1,0,0],[0,1,0]])
def tmap(P):
    def f(T):
        if T<=P[0][0]: return P[0][1]
        for (a,x),(b,y) in zip(P,P[1:]):
            if T<=b: return x+(y-x)*(T-a)/(b-a)
        return P[-1][1]
    return f
def sm(a,b,s,P,extra=None,lab=True):
    m=tmap(P)
    def fn(u,t,T):
        f=sk(s,m(T))
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        if lab: sklabel(f,1. if s not in OWN else 2.)
        return f
    fn.__qualname__='sketch_'+s; SH.append((a,b,fn))
def pin(f,p,z): x,y=int(p[0]),int(p[1]); r=int(15*z); cv2.circle(f,(x+int(6*z),y+int(9*z)),r,(10,12,14),-1,16); cv2.circle(f,(x,y),r,(40,40,190),-1,16); cv2.circle(f,(x-int(5*z),y-int(5*z)),max(2,int(5*z)),(150,150,240),-1,16)
def stamp(f,s,x,y,sz,T,T0,rot=-8,col=(44,40,196)):
    if T<T0: return
    m,xs=mask(s,'cond',sz); p=30; m=cv2.copyMakeBorder(m[int(sz*.22):int(sz*1.42),:int(xs[-1])+8],p,p,p,p,cv2.BORDER_CONSTANT,value=0); m=m.copy(); cv2.rectangle(m,(6,6),(m.shape[1]-8,m.shape[0]-8),255,int(sz*.06)); n=cv2.resize((np.random.default_rng(5).random((m.shape[0]//3+1,m.shape[1]//3+1))*255).astype(np.uint8),(m.shape[1],m.shape[0]),interpolation=1); m=cv2.min(m,cv2.convertScaleAbs(n,alpha=1.5,beta=60))
    k=1+.5*(1-out((T-T0)/.14)); a=math.radians(rot); A=np.float32([[k*math.cos(a),-k*math.sin(a),0],[k*math.sin(a),k*math.cos(a),0]]); A[:,2]=[x,y]-A[:,:2]@np.float32([m.shape[1]/2,m.shape[0]/2]); blend(f,0,0,col,cv2.convertScaleAbs(cv2.warpAffine(m,A,(W,H)),alpha=.92))
PP=lambda n,w_:pr(n,w_,.028)
TED=lambda s1,s2,sd:card(((s1,88 if len(s1)<13 else 72,INKR,'cond'),(s2,50,INK,'mark')),760,380,sd,False,top=160,align='c')
big_=lambda s,wd,b,y=960,sz=70,k=0,c=CREAM,cps=24,lead=.1: (lambda f,t,T,u=0,**q: typed(f,s,W/2,y,sz,T,w(b,wd,k)-lead,cps,'cond',c,anchor='c',box=True))
def tl_(s,b,wd,k=0,x=92,y=190,sz=84,c=CREAM,cps=22,lead=.12): return lambda f,t,T,u=0: typed(f,s,x,y,sz,T,w(b,wd,k)-lead,cps,'cond',box=True,col=c)
def many(*q): return lambda f,t,T,u=0:[g(f,t,T) for g in q] and None
ROG=who('DRIVING','ROGER & LINDA SCARBERRY','A young married couple',41,1060,450); STV=who('IN THE BACK','STEVE & MARY MALLETTE','Their friends',42,1060,450); HAL=who('MASON COUNTY','DEPUTY MILLARD HALSTEAD','Took the call',43,1060,450); KEEL=who('THE WRITER','JOHN KEEL','Came to town to look into it',47,980,450); SMI=who('WVU BIRD MAN','ROBERT L. SMITH','His answer: a sandhill crane',48,1000,450)
# ================= cold open
a1=w('cold1','And')-.12; c2=ST('cold2')-.12; a2=w('cold1','two',1)-.10
def st0(f,t,T): typed(f,'NOVEMBER 15, 1966',92,170,96,T,.7,16,'cond',box=True,col=RD); typed(f,'ALMOST MIDNIGHT.  WEST VIRGINIA',92,250,50,T,1.9,26,box=True)
sm(0,a1,'cruise',[(0,1.0),(a1,1.0+a1)],st0)
sm(a1,a2,'stand',[(a1,.0),(a2,(a2-a1))])
sm(a2,c2,'face',[(a2,1.0),(c2,1.0+c2-a2)])
c3=ST('cold3')-.12
sm(c2,c3,'chase',[(c2,.3),(c3,.3+c3-c2)],lambda f,t,T:typed(f,'100 MILES AN HOUR',92,190,96,T,w('cold2','hundred')-.1,24,'cond',box=True,col=YL))
c3b=w('cold3','And')-.12; c3c=w('cold3','Forty')-.12; c4=ST('cold4')-.12
sm(c3,c3b,'crowd',[(c3,.5),(c3b,.5+c3b-c3)],tl_('13 MONTHS','cold3','thirteen',sz=110))
sm(c3b,w('cold3','falls')-.05,'span',[(c3b,1.),(w('cold3','falls')-.05,1.+w('cold3','falls')-c3b)],big_('10 DAYS BEFORE CHRISTMAS','ten','cold3',y=985,sz=76))
fl=w('cold3','falls')-.05; sm(fl,c3c,'fall',[(fl,.75),(c3c,.75+(c3c-fl)*1.35)])
sm(c3c,c4,'river',[(c3c,2.2),(c4,2.2+c4-c3c)],big_('46 PEOPLE','Forty','cold3',y=250,sz=130,cps=14))
te=EN('cold4')+.35; c4b=w('cold4','So')-.12
sm(c4,c4b,'gone',[(c4,1.),(c4b,1.+c4b-c4)]); sm(c4b,te,'face',[(c4b,3.6),(te,3.6+te-c4b)],many(tl_('A WARNING?','cold4','warn',y=940,sz=110),tl_('OR SOMETHING ELSE?','cold4','something',x=1010,y=940,sz=96,c=YL)))
b0=te+3.05; g1=ST('place1')-.12
def title(u,t,T):
    on=ss(.30,.37,t)*(1-.7*(.50<t<.57)); it=[dict(im=PP('p_spread',1900),x=0,y=0,w=2000,r=-3),dict(im=PP('wreck',700),x=-720,y=170,w=640,r=8),dict(im=PP('p_face',700),x=680,y=-210,w=700,r=6,clip=.5)]
    f,_=table(it,((0,0,.98,-1.5),(0,-10,1.08,0)),u,t+9); f=cv2.GaussianBlur(f,(0,0),3); f=tint(f,.05+.40*on); a=1 if t>.36 else 0; j=1+.10*(1-out((t-.36)/.35)); text(f,'STILL UNEXPLAINED',W/2,500,int(196*j),'cond',(236,242,246),a,'c',track=6)
    if t>.9: w_=1040*out((t-.9)/.4); cv2.rectangle(f,(int(W/2-w_/2),560),(int(W/2+w_/2),566),RED,-1)
    typed(f,'CASE 5:  MOTHMAN AND THE SILVER BRIDGE',W/2,660,54,t,.75,40,anchor='c'); return f
SH.append((te,b0,title))
BW,BH=4600,2500
CL=[(600,560,'THE TOWN',[('town',-340,-170,460,-5),('tnt',370,-140,340,4),('aer',-250,340,440,3)]),(1700,480,'THE THING',[('p_spread',-360,-150,500,4),('p_face',380,-140,460,-4),('p_stand',300,330,440,5)]),(2850,600,'THE CHASE',[('p_chase',-380,-150,460,-5),('p_inside',380,-170,460,5),('p_deputy',-280,330,440,3)]),(4000,560,'THE STORIES',[('p_grave',-340,-170,480,-5),('p_mom',340,-200,440,4),('p_dog',300,330,440,-3)]),(4000,1800,'THE BRIDGE',[('bridge',-390,-120,460,-4),('p_span',370,-170,480,5),('wreck',330,330,420,-3)]),(2850,1760,'THE STEEL BAR',[('p_bar',-370,-150,470,-4),('p_field',390,-170,450,4)]),(1700,1700,'THE CLUE',[('crane',-380,-160,450,-4),('owl',390,-170,470,5)]),(600,1760,"WHAT'S LEFT",[('p_river',-370,-160,480,-4),('p_gone',390,-170,460,5),('p_crowd',-280,340,440,3)])]
@functools.lru_cache(None)
def board():
    n=fbm(BH//2,BW//2,((1.5,1.5,1),(4,4,1.1),(14,14,.7),(300,300,.7)),9); n=cv2.resize(n,(BW,BH)); im=np.clip(np.dstack([34+7*n,58+11*n,84+15*n]),0,255).astype(np.uint8)
    def stick(p,x,y,w_,r):
        k=w_/p.shape[1]; q=cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h=q.shape[0]; a=math.radians(r); A=np.float32([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0]]); A[:,2]=[x,y]-A[:,:2]@np.float32([w_/2,h/2]); R=int(max(w_,h)*.8); x0,y0=int(x-R),int(y-R); A[:,2]-=[x0,y0]; o=cv2.warpAffine(q,A,(2*R,2*R),flags=1,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(np.full(q.shape[:2],255,np.uint8),A,(2*R,2*R),flags=1); s=cv2.GaussianBlur(m,(0,0),11); blend(im,x0+12,y0+16,(6,8,10),cv2.convertScaleAbs(s,alpha=.75)); blend(im,x0,y0,o,m)
        return int(x+math.sin(a)*(h/2-22)),int(y-math.cos(a)*(h/2-22))
    for i,(x,y,ti,ph) in enumerate(CL):
        for n_,dx,dy,w_,r in ph: p=stick(printed(src(n_),w_,.03 if n_!='memo' else .0),x+dx,y+dy,w_,r); cv2.circle(im,(p[0]+4,p[1]+6),13,(10,12,14),-1,16); cv2.circle(im,p,12,(40,40,190),-1,16); cv2.circle(im,(p[0]-4,p[1]-4),4,(150,150,240),-1,16)
        c=card(((f'{i+1}',116,(40,36,180),'cond'),(ti,58,INK,'cond')),470,300,10+i,False,top=156,align='c'); stick(c,x+10,y+40,470,(-1.5,1,-1,2,-2,1.2,-.8)[i%7])
    return im
@functools.lru_cache(None)
def boardm(): return cv2.resize(board(),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def bcam(cx,cy,d,yaw,pit,ro=0):
    f=1500.; cyw,syw,cp,sp=math.cos(yaw),math.sin(yaw),math.cos(pit),math.sin(pit); R=np.float64([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.float64([[cyw,0,syw],[0,1,0],[-syw,0,cyw]]); c,s=math.cos(ro),math.sin(ro); R=np.float64([[c,-s,0],[s,c,0],[0,0,1]])@R
    K=np.float64([[f,0,W/2],[0,f,H/2],[0,0,1]]); T=np.float64([0,0,d]); return K@np.column_stack([R[:,0],R[:,1],T-R@np.float64([cx,cy,0])])
BT=[]
def boardshot(a,b,i):
    BT.append((a,b)); x1,y1=CL[i][0]+10,CL[i][1]+40; x0,y0=(CL[i-1][0],CL[i-1][1]) if i else (1500,1150)
    def fn(u,t,T):
        D=b-a; e=ss(0,D*.74,t); e2=ss(0,D,t); x,y=lerp(x0,x1,e),lerp(y0,y1,e); d=lerp(2100,1040,ss(D*.12,D*.95,t))+520*math.sin(math.pi*min(1,t/(D*.74))); sg=1 if x1>=x0 else -1; Hm=bcam(x,y,d,sg*lerp(.42,.05,e2),lerp(.24,.03,e2),sg*lerp(-.03,.0,e2))
        f=cv2.warpPerspective(boardm() if d>1450 else board(),Hm@np.diag([2,2,1.]) if d>1450 else Hm,(W,H),flags=1,borderMode=cv2.BORDER_CONSTANT,borderValue=(10,12,14))
        def pj(p): v=Hm@np.float64([p[0],p[1],1]); return v[:2]/v[2]
        for j in range(1,i+1):
            p,q_=np.float64(CL[j-1][:2])+[10,-96],np.float64(CL[j][:2])+[10,-96]; k=1. if j<i else out((t-.25)/(D*.55)); P=[]
            for s in np.linspace(0,k,20): r=p+(q_-p)*s; r=r+[0,70*math.sin(math.pi*s)*k]; P.append(pj(r))
            stroke(f,np.float32(P)+[3,6],(8,8,10),6); stroke(f,P,(44,40,196),5); [cv2.circle(f,tuple(int(v) for v in pj(c)),int(13*1040/d+3),(40,40,190),-1,16) for c in ([p,q_] if k>.99 else [p])]
        lt=cv2.merge([lamp()]*3); return cv2.multiply(f,lt,scale=1.18,dtype=cv2.CV_8U)
    SH.append((a,b,fn))
def smooth(L):
    L=[L[0]]+list(L)+[L[-1]]; o=[]
    for a,b,c,d in zip(L,L[1:],L[2:],L[3:]):
        a,b,c,d=map(np.float64,(a,b,c,d)); o+=[.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3) for u in np.linspace(0,1,8,False)]
    return o+[np.float64(L[-1])]
def mshot(a,b,p,q,ex,sm=1):
    def fn(u,t,T):
        e=ss(0,1,u); cx,cy,z=[lerp(m,n_,e) for m,n_ in zip(p,q)]; X,Y=LL(cx,cy); A=np.float32([[z,0,W/2-z*X],[0,z,H/2-z*Y]]); f=cv2.warpAffine(smap(),A,(W,H),flags=1 if z<1.3 else 2,borderMode=cv2.BORDER_REPLICATE); f=cv2.multiply(f,cv2.merge([lamp()]*3),dtype=cv2.CV_8U); g=lambda lo,la:A[:,:2]@np.float32(LL(lo,la))+A[:,2]; ex(f,g,t,T,z); credit(f,MP); return f
    SH.append((a,b,fn))
def lb(f,p,s,sz,dx,dy,an='l',c=(30,28,150),a=1.): text(f,s,p[0]+dx,p[1]+dy,sz,'cond',c,a,an,shadow=False)
boardshot(b0,g1,0)
# ================= the map
S0=1500.; LL=lambda lo,la:((lo+82.95)*S0*.778+60,(39.90-la)*S0+60)
GEO=json.load(open(B+'geo/map.json')); PPT=(-82.137,38.844); TNT=(-82.085,38.935); SAL=(-80.60,39.28); CHA=(-81.63,38.35)
@functools.lru_cache(None)
def smap():
    h,w_=2620,3400; im=paper(w_,h,8,(150,168,172)).copy(); n=fbm(h,w_,((40,40,1),(120,120,1.2)),21); im=np.clip(im*(.82+.05*n[...,None]),0,255).astype(np.uint8); pt=lambda L_:np.round(np.float32([LL(*p) for p in L_])*8).astype(np.int32); g=np.random.default_rng(4)
    for _ in range(2600): x,y=int(g.uniform(60,w_-60)),int(g.uniform(60,h-60)); q=int(g.uniform(8,15)); cv2.polylines(im,[np.int32([[x-2*q,y+q],[x-q//2,y-q//3],[x,y-q],[x+q//2,y-q//3],[x+2*q,y+q]])],False,(92,116,112),2,16)
    [(cv2.polylines(im,[pt(smooth(r))],False,(96,82,66),q+5,16,3),cv2.polylines(im,[pt(smooth(r))],False,(168,146,120),q,16,3)) for r,q in[(r,22 if len(r)>200 else 13 if len(r) in(66,) else 6) for r in GEO['riv']]]
    x,y=LL(-82.52,39.25); text(im,'OHIO',x,y,120,'condl',(96,84,72),.7,'c',20,False); x,y=LL(-81.35,38.78); text(im,'WEST VIRGINIA',x,y,120,'condl',(96,84,72),.7,'c',16,False); return im
def lb(f,p,s,sz,dx,dy,an='l',c=(30,28,150),a=1.): text(f,s,p[0]+dx,p[1]+dy,sz,'cond',c,a,an,shadow=False)
MP='Map drawn for this film. Rivers: Natural Earth. The spots are approximate'
def town(f,g,p,s,an='l',c=(40,36,36),sz=44): q=g(*p); cv2.circle(f,(int(q[0]),int(q[1])),12,c,-1,16); lb(f,q,s,sz,22 if an=='l' else -22,16,an,c)
# ================= 1 the town
p1b=w('place1','It')-.12; p1c=w('place1','Back')-.12; p2=ST('place2')-.12
full(g1,p1b,'town',(.45,.5,1.0),(.52,.5,1.10),26,TWN,big_('POINT PLEASANT, WEST VIRGINIA','Point','place1',y=960,sz=76))
def riv(f,t,T,u): q=lambda x,y:None
full(p1b,p1c,'aer',(.60,.54,1.15),(.64,.53,1.45),0,AR,lambda f,t,T,u:(typed(f,'THE OHIO RIVER',92,190,64,T,w('place1','two')-.1,30,'cond',box=True),typed(f,'THE KANAWHA RIVER',92,290,64,T,w('place1','rivers')+.1,30,'cond',box=True))[0])
full(p1c,p2,'town',(.60,.55,1.15),(.70,.55,1.35),26,TWN,big_('ABOUT 6,000 PEOPLE','thousand','place1',sz=84,lead=.5))
p2b=w('place2','In',0)-.12; p2c=w('place2','When')-.12; p2d=w('place2','But')-.12; p3=ST('place3')-.12
def m1(f,g,t,T,z):
    town(f,g,PPT,'POINT PLEASANT','r',sz=60)
    if T>w('place2','T.N.T')-.3: q=g(*TNT); lb(f,q,'THE T.N.T. AREA',64,60,14,'l'); ring(f,IDM,q[0],q[1],40,40,(T-w('place2','T.N.T')+.3)/.5)
mshot(p2,p2b,(-82.15,38.87,1.5),(-82.09,38.895,3.6),m1)
full(p2b,p2c,'tnt',(.5,.30,1.0),(.5,.62,1.12),16,TN,many(tl_('WORLD WAR TWO','place2','World'),tl_('THIS IS THE REAL PLACE','place2','real',y=290,sz=64,c=YL)))
full(p2c,p2d,'lab',(.5,.55,1.0),(.42,.55,1.16),22,TN,big_('SHUT DOWN','shut','place2',sz=96))
sm(p2d,p3,'cruise',[(p2d,16.0),(p3,16.0+p3-p2d)])
p3b=w('place3','And')-.12; b1=EN('place3')+.35
sm(p3,p3b,'cruise',[(p3,5.0),(p3b,5.0+p3b-p3)])
desk_(p3b,b1,[dict(im=PP('p_inside',1300),x=-60,y=-150,w=1300,r=-2.5,t0=-9),dict(im=ROG,x=-400,y=230,w=860,r=-2,t0=w('place3','Roger')-p3b-.25,frm=(-600,100),clip=.86),dict(im=STV,x=440,y=250,w=860,r=2,t0=w('place3','Steve')-p3b-.35,frm=(600,100),clip=.86)],((0,0,.96,0),(0,30,1.03,.4)),cr=CM)
n1=ST('night1')-.12; boardshot(b1,n1,1)
# ================= 2 the thing
n1b=w('night1','And')-.12; n2=ST('night2')-.12
sm(n1,n1b,'cruise',[(n1,21.0),(n1b,21.0+n1b-n1)]); sm(n1b,n2,'stand',[(n1b,.1),(n2,.1+n2-n1b)])
n2t=w('night2','It')-.12; n2w=w('night2','And')-.12; n2h=w('night2','And',1)-.12; n3=ST('night3')-.12
NEWS=card((('THE NEXT DAY   NOVEMBER 16, 1966',46,(70,66,150)),('WHAT THEY TOLD THE PAPER',84,INK,'cond')),1120,420,48,top=140)
desk_(n2,n2t,[dict(im=PP('p_stand',1300),x=-100,y=-60,w=1500,r=-3,t0=-9),dict(im=NEWS,x=120,y=270,w=960,r=1.6,t0=.05,frm=(0,600),clip=.86)],((0,0,1,0),(10,10,1.07,.4)),cr=CM)
def tall(f,t,T):          # height line beside it
    u=out((T-w('night2','six')+.2)/.5)
    if u>0: x=1165; y0,y1=870,305; stroke(f,[(x,y0),(x,y0+(y1-y0)*u)],YL,6); [stroke(f,[(x-18,y),(x+18,y)],YL,6) for y in((y0,y1) if u>.95 else (y0,))]; typed(f,'6 TO 7 FEET',x+44,560,84,T,w('night2','seven')-.15,22,'cond',box=True,col=YL)
sm(n2t,n2w,'spread',[(n2t,.2),(n2w-1.35,2.9),(n2w,3.6)],tall)
def wide(f,t,T):
    u=out((T-w('night2','wings',1)+.1)/.6)
    if u>0: y=205; stroke(f,[(960-590*u,y),(960+590*u,y)],YL,6); [stroke(f,[(960+s*590*u,y-18),(960+s*590*u,y+18)],YL,6) for s in(-1,1)]; typed(f,'10 FEET ACROSS',960,155,84,T,w('night2','ten')-.15,22,'cond',anchor='c',box=True,col=YL)
n2g=w('night2','It',2)-.12
sm(n2w,n2g,'spread',[(n2w,3.6),(n2g,6.2)],wide); sm(n2g,n2h,'spread',[(n2g,6.2),(n2h,6.2+n2h-n2g)],tl_('GRAY','night2','gray',sz=110))
def eyes_(f,t,T):
    if T>w('night2','inches')-.4: typed(f,'2 INCHES WIDE',92,940,84,T,w('night2','inches')-.4,22,'cond',box=True,col=YL)
    typed(f,'6 INCHES APART',1150,940,84,T,w('night2','six',1)-.1,22,'cond',box=True,col=YL)
sm(n2h,n3,'face',[(n2h,.2),(n3,.2+n3-n2h)],eyes_)
b2=EN('night3')+.35; sm(n3,b2,'run',[(n3,.35),(b2,.35+(b2-n3)*.93)],tl_('CLUMSY','night3','clumsy',sz=110))
h1=ST('chase1')-.12; boardshot(b2,h1,2)
# ================= 3 the chase
h1r=w('chase1','They')-.12; h1c=w('chase1','And')-.12; h1d=w('chase1','They',1)-.12; h1e=w('chase1','It')-.12; h2=ST('chase2')-.12
sm(h1,h1r,'rise',[(h1,2.3),(h1r,2.3+h1r-h1)])
R62=[TNT,(-82.105,38.915),(-82.118,38.89),(-82.130,38.865),PPT]
def m2(f,g,t,T,z):
    town(f,g,PPT,'POINT PLEASANT','r',sz=60); town(f,g,TNT,'T.N.T. AREA','l',(30,28,150),60); P=np.float32([g(*p) for p in smooth(R62)]); stroke(f,along(P,out((T-w('chase1','Route')+.1)/2.2)),RED,10)
    if T>w('chase1','Route'): q=g(-82.112,38.893); lb(f,q,'ROUTE 62',60,40,30,'l',(30,28,150))
mshot(h1r,h1c,(-82.11,38.893,3.4),(-82.115,38.885,3.9),m2)
sm(h1c,h1d,'chase',[(h1c,3.),(h1d,3.+h1d-h1c)]); sm(h1d,h1e,'inside',[(h1d,.2),(h1e,.2+h1e-h1d)]); sm(h1e,h2,'chase',[(h1e,5.2),(h2,5.2+h2-h1e)])
h2b=w('chase2','And',1)-.12; h2c=w('chase2','It')-.12; h3=ST('chase3')-.12; up_=w('chase2','up')
sm(h2,h2b,'cruise',[(h2,9.),(h2b,9.+h2b-h2)],tl_('THEY GO BACK','chase2','go',sz=96))
fo=w('chase2','top'); sm(h2b,h3,'rise',[(h2b,.1),(h2c+.1,2.35),(fo+.1,4.05),(up_-.15,4.45),(h3,4.45+(h3-up_+.15)*.95)])
h3b=w('chase3','And')-.12; h3m=w('chase3','Deputy')-.12; b3=EN('chase3')+.35
desk_(h3,h3b-1.3,[dict(im=PP('p_deputy',1300),x=-140,y=-40,w=1500,r=-3,t0=-9),dict(im=HAL,x=330,y=250,w=960,r=1.6,t0=w('chase3','Deputy')-h3-.2,frm=(600,60),clip=.86)],((0,0,1,0),(10,10,1.07,.4)),cr=CM)
sm(h3b-1.3,b3,'deputy',[(h3b-1.3,.0),(w('chase3','cloud'),3.9),(b3,3.9+b3-w('chase3','cloud'))],many(tl_('2 IN THE MORNING','chase3','two',sz=84),tl_('NO MONSTER.  JUST DUST','chase3','dust',y=960,sz=84,c=YL)))
t1=ST('town1')-.12; boardshot(b3,t1,3)
# ================= 4 the stories
@functools.lru_cache(None)
def paperim():          # our own drawing of the front page: only the headline and date are from the real one
    im=paper(1500,980,77,(214,226,230)).copy(); text(im,'NOVEMBER 16, 1966',750,92,40,'cour',INK,.9,'c',shadow=False); cv2.line(im,(60,120),(1440,120),INK,3); g=np.random.default_rng(3)
    for c_ in range(4):
        for y in range(620,930,20):
            if c_==3 or True: x=70+c_*345; cv2.line(im,(x,y),(x+int(g.uniform(250,318) if g.random()<.25 else 318),y),(120,118,116),6)
    return im
def headl(f,M,t,T):
    A=M[-1]
    if A is None: return
    k=math.hypot(A[0,0],A[1,0]); 
    for s,wd,y,sz in(('COUPLES SEE MAN-SIZED BIRD','Couples',270,112),('...CREATURE','Creature',400,112),('...SOMETHING','Something',530,112)): p=at(A,75,y); typed(f,s,p[0],p[1],int(sz*k),T,w('town1',wd)-.12,30,'cond',INK,shadow=False)
t1b=w('town1','And')-.12; t2=ST('town2')-.12
full(t1,t1b,'town',(.62,.5,1.2),(.52,.5,1.1),26,TWN); desk_(t1b,t2,[dict(im=paperim(),x=0,y=20,w=1460,r=-1.6,t0=.0,frm=(0,600))],((0,-30,1.0,0),(0,-60,1.10,.5)),headl,'Real headline, Point Pleasant Register. Page drawn for this film')
t3=ST('town3')-.12; t2b=w('town2','And',1)-.12
sm(t2,t2b,'grave',[(t2,.0),(w('town2','saw'),1.2),(w('town2','over'),4.6),(t2b,5.6)],None)
CAL2=card((('NOVEMBER 12',110,INKR,'cond'),('three days before',60,INK,'mark')),900,420,66,False,top=190,align='c')
desk_(t2b,t3,[dict(im=PP('p_grave',1300),x=-100,y=-20,w=1650,r=-3,t0=-9),dict(im=CAL2,x=120,y=60,w=960,r=2,t0=.08,frm=(600,0),pin=1)],((0,0,1,0),(10,0,1.06,.4)),cr=CM)
t3b=w('town3','He')-.12; t3c=w('town3','So')-.12; t4=ST('town4')-.12
def m3(f,g,t,T,z):
    a,b=g(*PPT),g(*SAL); cv2.circle(f,(int(a[0]),int(a[1])),12,(40,36,36),-1,16); lb(f,a,'POINT PLEASANT',54,30,62,'l',(40,36,36)); stroke(f,along(np.float32([a,b]),out((T-t3-.5)/1.3)),RED,8)
    if T>w('town3','ninety')-.4: cv2.circle(f,(int(b[0]),int(b[1])),12,(30,28,150),-1,16); lb(f,b,'SALEM',60,20,-40,'r',(30,28,150)); m=(a+b)/2; lb(f,m,'ABOUT 90 MILES',60,-150,-70,'c',(30,28,150))
mshot(t3,t3b,(-81.36,39.02,.80),(-81.36,39.05,.86),m3)
sm(t3b,t3c,'dog',[(t3b,.0),(t3c,.9)],None)
rn=w('town3','ran')-.05; bk=w('town3','back'); sm(t3c,t4,'dog',[(t3c,.9),(bk-1.6,2.6-.25),(rn,4.95),(t4,4.95+t4-rn)],tl_('BANDIT','town3','Bandit',sz=96))
sg=w('town4','stands')-.35; t5=ST('town5')-.12; t4b=w('town4','Then')-.12
desk_(t4,w('town4','She')-.12,[dict(im=PP('p_mom',1300),x=-100,y=-60,w=1600,r=-3,t0=-9),dict(im=who('NOVEMBER 16','MARCELLA BENNETT','Visiting friends',49,960,450),x=160,y=150,w=1060,r=1.6,t0=w('town4','Marcella')-t4-.25,frm=(600,60),clip=.86)],((0,0,1,0),(10,10,1.07,.4)),cr=CM)
sm(w('town4','She')-.12,t4b,'mom',[(w('town4','She')-.12,.0),(sg,1.6),(t4b,1.6+t4b-sg)]); sm(t4b,t5,'face',[(t4b,5.),(t5,5.+t5-t4b)])
t5b=w('town5','Batman')-.12; t5g=w('town5','And')-.12; b4=EN('town5')+.35
sm(t5,t5b,'crowd',[(t5,.2),(t5b,.2+t5b-t5)],big_('THE HUNT IS ON','hunt','town5',sz=84))
def mm(f,M,t,T): stamp(f,'MOTHMAN',W/2,560,330,T,w('town5','Mothman')-.02,-7)
desk_(t5b,b4,[dict(im=PP('p_spread',1300),x=0,y=0,w=1800,r=-2,t0=-9)],((0,0,1,0),(0,0,1.08,.4)),mm,CM)
r1=ST('bridge1')-.12; boardshot(b4,r1,4)
# ================= 5 the bridge
@functools.lru_cache(None)
def cal():
    im=paper(820,900,90,(222,232,236)).copy(); cv2.rectangle(im,(0,0),(820,190),(44,40,176),-1); text(im,'DECEMBER',410,140,130,'cond',(236,242,246),1,'c',shadow=False); text(im,'15',410,680,540,'cond',INK,1,'c',shadow=False); text(im,'FRIDAY  1967',410,840,96,'cond',INK,1,'c',shadow=False); return im
r2=ST('bridge2')-.12
desk_(r1,r2,[dict(im=PP('bridge',1300),x=-160,y=0,w=1750,r=-3,t0=-9),dict(im=cal(),x=60,y=0,w=640,r=1.5,t0=w('bridge1','December')-r1-.25,frm=(0,-600),pin=1)],((0,0,1,0),(0,0,1.06,.3)),lambda f,M,t,T:typed(f,'10 DAYS BEFORE CHRISTMAS',W/2,1010,64,T,w('bridge1','Ten')-.1,26,'cond',anchor='c',box=True),BRC)
r2b=w('bridge2','They')-.12; r2c=w('bridge2','And')-.12; r3=ST('bridge3')-.12
full(r2,r2b,'bridge',(.35,.42,1.05),(.60,.42,1.15),20,BRC,big_('THE SILVER BRIDGE','Silver','bridge2',sz=96))
full(r2b,r2c,'fell',(.52,.50,1.4),(.60,.50,1.6),10,BRC,big_('BUILT IN 1928','nineteen','bridge2',sz=84))
sm(r2c,r3,'span',[(r2c,.0),(r3,r3-r2c)],many(tl_('5 PM.  RUSH HOUR','bridge2','five'),tl_('37 CARS AND TRUCKS','bridge2','thirty',y=290,c=YL)))
cr_=w('bridge3','crack')+.02; r3b=w('bridge3','And')-.12; r4=ST('bridge4')-.12
sm(r3,r3b,'bar',[(r3,5.6-(cr_-r3)),(r3b,5.6+r3b-cr_)]); sm(r3b,r4,'fall',[(r3b,.55),(r4,.55+(r4-r3b)*1.25)])
r4b=w('bridge4','Forty')-.12; r4c=w('bridge4','A')-.12; b5=EN('bridge4')+1.0
WRK_=dict(im=PP('wreck',1300),x=0,y=0,w=1250,r=-1.6,t0=-9,pin=1)
desk_(r4,r4b,[WRK_],((0,0,1.0,0),(0,10,1.10,.4)),lambda f,M,t,T:typed(f,'31 WENT DOWN WITH IT',W/2,1000,70,T,w('bridge4','Thirty')-.1,24,'cond',anchor='c',box=True),WRC)
sm(r4b,b5,'river',[(r4b,.0),(b5,b5-r4b)],lambda f,t,T:typed(f,'46 PEOPLE',W/2,250,120,T,w('bridge4','Forty')-.1,14,'cond',anchor='c') if T<r4c+.6 else None,lab=False)
k1=ST('cause1')-.12; boardshot(b5,k1,5)
# ================= 6 the steel bar
k1a=w('cause1','Some')-.12; k1b=w('cause1','And',1)-.12; k2=ST('cause2')-.12
@functools.lru_cache(None)
def tl():
    im=paper(1700,520,65).copy(); cv2.line(im,(150,300),(1550,300),(40,40,44),6); [cv2.line(im,(150+int(1400*i/13),282),(150+int(1400*i/13),318),(40,40,44),5) for i in range(14)]; return im
def tlx(f,M,t,T):
    A=M[0]
    if A is None: return
    a_,b_,c_=w('cause1','shows')-.2,w('cause1','Thirteen')-.1,w('cause1','nobody')-.1
    if T>a_: p=at(A,150,190); typed(f,'IT SHOWS UP',p[0]-40,p[1],62,T,a_,26,'cond',INKR,shadow=False); p=at(A,150,400); typed(f,'NOV 1966',p[0]-40,p[1],54,T,a_+.2,26,'cond',INK,shadow=False)
    if T>b_: stroke(f,along(np.float32([at(A,150,300),at(A,1550,300)]),out((T-b_)/.9)),RED,12)
    if T>b_+.6: p=at(A,1550,190); typed(f,'THE BRIDGE FALLS',p[0]+30,p[1],62,T,w('cause1','bridge')-.1,26,'cond',INKR,shadow=False,anchor='c') if False else text(f,'THE BRIDGE FALLS',p[0]+60,p[1],62,'cond',INKR,min(1,max(0,(T-w('cause1','bridge')+.1)/.15)),'r',shadow=False); p=at(A,1550,400); text(f,'DEC 1967',p[0]+60,p[1],54,'cond',INK,min(1,max(0,(T-w('cause1','bridge')+.1)/.15)),'r',shadow=False)
    if T>c_: p=at(A,850,470); typed(f,'THEN NOBODY SEES IT',p[0],p[1],62,T,c_,26,'cond',INK,shadow=False,anchor='c')
desk_(k1,k1a,[dict(im=tl(),x=0,y=0,w=1640,r=-.8,t0=0,frm=(0,500),clip=.5)],((0,0,.98,0),(0,0,1.05,.4)),tlx,CM)
sm(k1a,k1b,'face',[(k1a,6.),(k1b,6.+k1b-k1a)],big_('A WARNING?','warning','cause1',sz=110,lead=.35))
BOOK=card((('A BOOK, 1975',46,(70,66,150)),('THE MOTHMAN PROPHECIES',88,INKR,'cond'),('by John Keel',56,INK,'mark')),1160,480,64,top=140)
desk_(k1b,k2,[dict(im=KEEL,x=-420,y=-140,w=880,r=-3,t0=w('cause1','John')-k1b-.35,frm=(-600,0),clip=.86),dict(im=BOOK,x=300,y=170,w=1160,r=2,t0=w('cause1','book')-k1b-.3,frm=(600,60),clip=.86)],((0,0,.94,0),(0,0,1.0,.3)),cr=CM)
k3=ST('cause3')-.12
sm(k2,k3,'field',[(k2,.0),(k3,k3-k2)],many(tl_('THE BRIDGE IS NOT A MYSTERY','cause2','mystery',lead=.7,sz=76)))
k3b=w('cause3','This')-.12; k3c=w('cause3','And')-.12; k4=ST('cause4')-.12; k5=ST('cause5')-.12
@functools.lru_cache(None)
def diag(full_=1):          # a cable of many wires next to two flat bars
    im=paper(1700,860,71).copy(); text(im,'MOST BIG BRIDGES',430,120,66,'cond',INK,1,'c',shadow=False); full_ and text(im,'THE SILVER BRIDGE',1270,120,66,'cond',INKR,1,'c',shadow=False); g=np.random.default_rng(2); cv2.line(im,(850,60),(850,800),(150,150,150),3)
    for r_ in range(11):
        for j in range(max(1,int(6.28*r_))): a=6.2832*j/max(1,int(6.28*r_)); cv2.circle(im,(int(430+r_*21*math.cos(a)),int(440+r_*21*math.sin(a))),10,(70,70,74),2,16); cv2.circle(im,(int(430+r_*21*math.cos(a)),int(440+r_*21*math.sin(a))),4,(130,130,134),-1,16)
    text(im,'THOUSANDS OF WIRES',430,770,58,'cond',INK,1,'c',shadow=False)
    if not full_: return im
    for x in(1180,1300): cv2.rectangle(im,(x,240),(x+58,640),(176,182,186),-1,16); cv2.rectangle(im,(x,240),(x+58,640),INK,6,16); [cv2.line(im,(x+4,y),(x+54,y+26),(140,146,150),2,16) for y in range(250,612,24)]
    text(im,'JUST TWO BARS',1270,770,58,'cond',INKR,1,'c',shadow=False); return im
desk_(k3,k3c,[dict(im=lambda t:diag(int(t>k3b-k3+.1)),x=0,y=0,w=1640,r=-.8,t0=0,frm=(0,500))],((0,0,.98,0),(0,0,1.06,.3)),cr=CM)
dp=w('cause3','It')-.05; sm(k3c,k4,'bar',[(k3c,.2),(w('cause3','crack'),2.6),(k4,4.6)],many(tl_('BAR 330','cause3','number',sz=100),tl_('1/10 OF AN INCH DEEP.  DRAWN BIGGER HERE','cause3','tenth',x=92,y=985,sz=66,c=YL,cps=30)))
sm(k4,w('cause4','And')-.12,'bar',[(k4,5.6-(w('cause4','broke')-k4)),(w('cause4','And')-.12,5.6+w('cause4','And')-.12-w('cause4','broke'))]); sm(w('cause4','And')-.12,k5,'fall',[(w('cause4','And')-.12,.75),(k5,.75+(k5-w('cause4','And')+.12)*1.2)])
k5b=w('cause5','Now')-.12; b6=EN('cause5')+.35; k5c=w('cause5','Every')-.12
full(k5,k5b,'sign',(.52,.40,1.0),(.52,.62,1.15),0,SGC,tl_('NO NATIONAL RULE','cause5','no',y=150,sz=76))
full(k5b,k5c,'aer',(.38,.52,1.2),(.36,.52,1.4),0,AR,tl_('NOW THERE IS','cause5','Now',sz=100,lead=.05,cps=40))
sm(k5c,b6,'river',[(k5c,4.6),(b6,4.6+b6-k5c)],big_('FORTY-SIX PEOPLE','forty','cause5',y=250,sz=100,cps=16),lab=False)
d1=ST('doubt1')-.12; boardshot(b6,d1,6)
# ================= 7 the clue
d1b=w('doubt1','The')-.12; d1c=w('doubt1','It',0)-.12; d2=ST('doubt2')-.12; d1e=w('doubt1','And',1)-.12
sm(d1,w('doubt1','And')-.12,'gone',[(d1,1.5),(w('doubt1','And')-.12,1.5+w('doubt1','And')-.12-d1)],big_('SHERIFF: A BIG HERON','heron','doubt1',sz=84,lead=.5))
desk_(w('doubt1','And')-.12,w('doubt1','A')-.12,[dict(im=PP('crane',1300),x=-160,y=-20,w=1600,r=-3,t0=-9),dict(im=SMI,x=170,y=110,w=1100,r=1.6,t0=.15,frm=(600,60),clip=.86)],((0,0,1,0),(10,0,1.07,.4)),cr=CRC)
def crn(f,t,T,u): typed(f,'ABOUT 4 FEET TALL',92,190,76,T,w('doubt1','four')-.15,26,'cond',box=True); typed(f,'WINGS ALMOST 7 FEET ACROSS',92,295,76,T,w('doubt1','seven')-.4,28,'cond',box=True)
full(w('doubt1','A')-.12,d1e,'crane',(.55,.5,1.0),(.58,.48,1.14),20,CRC,crn); full(d1e,d2,'crane',(.68,.36,1.9),(.69,.34,2.5),12,CRC,big_('RED SKIN AROUND THE EYES','red','doubt1',sz=76))
d2b=w('doubt2','They')-.12; d3=ST('doubt3')-.12
desk_(d2,d2b,[dict(im=paperim(),x=0,y=20,w=1460,r=-1.6,t0=.0,frm=(0,600))],((0,-30,1.0,0),(0,-60,1.12,.5)),lambda f,M,t,T:(headl(f,M,T-0,T+999) and None) or (stamp(f,'THE CLUE',W/2+260,760,170,T,w('doubt2','clue')-.02,-7) or None),'Real headline, Point Pleasant Register. Page drawn for this film')
rd=w('doubt2','red')-.05; sm(d2b,d3,'sweep',[(d2b,3.1-(rd-1.1-d2b)),(rd-1.1,3.1),(d3,3.1+d3-rd+1.1)],big_('THE EYES ONLY GLOWED WHEN LIGHTS HIT THEM','lights','doubt2',sz=66,lead=.55,cps=34))
d3b=w('doubt3','An')-.12; d3c=w('doubt3','And')-.12; d4=ST('doubt4')-.12
sm(d3,d3b,'sweep',[(d3,5.0),(d3b,5.0+d3b-d3)],big_('ANIMAL EYES DO THAT',"animal's",'doubt3',sz=84)); sm(d3b,d3c,'owl',[(d3b,.45),(d3c,.45+d3c-d3b)])
full(d3c,d4,'owl',(.42,.45,1.5),(.41,.42,2.1),16,OWC,many(tl_('NO NECK',"doubt3","doesn't",sz=96),tl_('BIG ROUND TOP','doubt3','round',y=310,sz=76),tl_('TWO BIG EYES','doubt3','two',y=415,sz=76,c=YL)))
d4b=w('doubt4','And')-.12; d4c=w('doubt4','Roger')-.12; b7=EN('doubt4')+.35
def ln(f,t,T): typed(f,'BARRED OWL',300,1010,50,T,w('doubt4','barred')-.1,26,'cond',INK,anchor='c',shadow=False); text(f,'A MAN',985,1010,50,'cond',INK,1,'c',shadow=False); typed(f,'WHAT THEY SAW',1600,1010,50,T,w('doubt4','This')-.1,26,'cond',INKR,anchor='c',shadow=False); ring(f,IDM,1600,520,225,350,(T-w('doubt4','man')+.2)/.5)
sm(d4,d4b,'lineup',[(d4,.6),(d4b,.6+d4b-d4)],ln)
sm(d4b,d4c,'inside',[(d4b,4.4),(d4c,4.4+d4c-d4b)],big_('4 PEOPLE SAW IT','four','doubt4',sz=96))
desk_(d4c,b7,[dict(im=ROG,x=-60,y=-150,w=1060,r=-2,t0=-9,clip=.86)],((0,0,1,0),(0,10,1.06,.3)),lambda f,M,t,T:typed(f,'ALL FOUR SAW IT',W/2,880,120,T,w('doubt4','all')-.1,20,'cond',anchor='c',box=True,col=YL),CM)
e1=ST('end1')-.12; boardshot(b7,e1,7)
# ================= 8 what's left
e1b=w('end1','A')-.12; e1c=w('end1','And')-.12; e2=ST('end2')-.12
sm(e1,e1b,'inside',[(e1,7.6),(e1b,7.6+e1b-e1)]); full(e1b,e1c,'bridge',(.55,.42,1.15),(.45,.42,1.05),20,BRC); 
desk_(e1c,e2,[dict(im=PP('p_spread',1000),x=-430,y=-20,w=900,r=-4,t0=-9,pin=1),dict(im=PP('wreck',1000),x=450,y=20,w=860,r=3,t0=-9,pin=1)],((0,0,1,0),(0,0,1.05,.3)),lambda f,M,t,T:M[0] is not None and stroke(f,along(np.float32([at(M[0],500,20),at(M[1],500,20)]),out((T-w('end1','tied')+.2)/.6)),(44,40,196),7) if T>w('end1','tied')-.2 else None,WRC)
e2b=w('end2','But')-.12; e3=ST('end3')-.25
sm(e2,e2b,'bar',[(e2,2.4),(e2b,2.4+(e2b-e2)*.65)]); sm(e2b,e3,'gone',[(e2b,3.),(e3,3.+e3-e2b)])
def end(u,t,T):
    off=1-ss(TOTAL-1.0,TOTAL-.9,T); it=[dict(im=PP('p_spread',1900),x=0,y=0,w=2000,r=-3),dict(im=PP('wreck',700),x=-720,y=170,w=640,r=8),dict(im=PP('p_face',700),x=680,y=-210,w=700,r=6,clip=.5)]
    f,_=table(it,((0,0,1.08,0),(0,-10,.98,-1.5)),u,t+9); f=tint(cv2.GaussianBlur(f,(0,0),2),.38*off); Ts=w('end3','This')-.15
    if off>.5:
        if T<Ts: typed(f,'WHAT DO YOU THINK IT WAS?',W/2,560,96,T,w('end3','what')-.1,24,'cond',anchor='c')
        else: text(f,'STILL UNEXPLAINED',W/2,500,150,'cond',(236,242,246),min(1,(T-Ts)/.25),'c',track=5); cv2.rectangle(f,(W//2-400,545),(W//2+400,550),RED,-1); typed(f,'Every photo credited on screen. Sources in the description.',W/2,640,36,T,Ts+1.4,40,anchor='c',col=(180,192,198))
    return f
SH.append((e3,TOTAL+1,end))
SH.sort(key=lambda s:s[0])
for (a,b,_),(c,d,_2) in zip(SH,SH[1:]): assert abs(b-c)<.011 and b>a,(a,b,c)
def frame(i):
    T=i/30
    for a,b,fn in SH:
        if a<=T<b: break
    f=fn(min(1,(T-a)/(b-a)),T-a,T); f=grade(f,i,not fn.__qualname__.startswith('sketch'))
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
    elif sys.argv[1]=='list': [print(j,round(a,2),round(b,2),round(b-a,2),fn.__qualname__) for j,(a,b,fn) in enumerate(SH)]
    else: render(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
