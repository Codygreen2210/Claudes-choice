import sys,subprocess; sys.path.insert(0,'/root/vt/doc2/tools'); from eng import *; from eng import _sk
VO=json.load(open(B+'vo/words.json')); TOTAL=VO['total']; NF=int(TOTAL*30); SH=[]
MEMO='Halt memo, U.S. Air Force, January 13, 1981'; BL='Photo: Bleese, CC BY-SA 4.0'; CH='Photo: Chris Holifield, 2023, CC BY-SA 2.0'; GT='Woodbridge East Gate in 2014. Photo: Taras Young, CC BY-SA 4.0'; LT='Orford Ness lighthouse in 2010. Photo: David Merrett, CC BY 2.0'; LD='The supposed site in 2006. Photo: Simon Leatherdale, CC BY-SA 2.0'; WT='Rendlesham Forest in 2010. Photo: Simon Leatherdale, CC BY-SA 2.0'; PT='Rendlesham Forest in 2014. Photo: Chris Holifield, CC BY-SA 2.0'; RC='Same kind of recorder (a later Sony). Photo: Mk2010, CC BY 4.0'; SC='U.S. Army starlight scope, Vietnam: PFC James L. Morrison, public domain'; MP='Map drawn for this film'; FC='Words from the 1981 statements, retyped for this film'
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
CH_=who('DEPUTY BASE COMMANDER','LT. COL. HALT','81st Combat Support Group',41)
PEN=who('STAFF SERGEANT','JIM PENNISTON','Security police',42,820,440); BUR=who('AIRMAN 1ST CLASS','JOHN BURROUGHS','Security police',43,820,440); CAB=who('AIRMAN','ED CABANSAG','Security police',44,820,440)
# ================= cold open
def st0(f,t,T): typed(f,'DECEMBER 28, 1980',92,140,58,T,.8,18,box=True); typed(f,'1:48 A.M.',92,226,58,T,1.95,14,box=True,col=RD)
sketch(0,4.7,'wink',0,1,st0)
desk_(4.7,7.15,[dict(im=pr('a10',1000),x=-330,y=-40,w=940,r=-3,t0=0,frm=(-500,200)),dict(im=CH_,x=440,y=130,w=800,r=2,t0=.35,frm=(600,80),clip=.86)],((-10,20,1.02,0),(20,10,1.09,.5)),cr='Base jets, 1980: Maj. Dennis A. Guyitt, U.S. Air Force')
sketch(7.15,9.75,'walk',.2)
full(9.75,11.35,'rec',(.5,.5,1.0),(.5,.52,1.14),24,RC)
sketch(11.35,14.2,'wink',5.3)
full(14.2,17.4,'gate',(.5,.55,1.0),(.52,.5,1.14),26,GT)
sketch(17.4,19.6,'walk',2.8)
sketch(19.6,23.95,'wink',9.0,1,lambda f,t,T:quote(f,['“It looks like an eye','winking at you.”'],W/2,870,70,T,w('cold2','looks')-.1,20))
sketch(23.95,28.55,'run',.2)
sketch(28.55,31.55,'glow',2.0)
doc(31.55,33.55,'memo',1300,[(31.5,(640,330,.85)),(33.5,(600,420,1.15))],r=-1.2)
full(33.55,35.3,'rec',(.42,.45,1.1),(.55,.5,1.28),24,RC)
P0=[('light',-520,-230,560,-6),('gate',430,-250,620,4),('memo',-60,150,430,-3),('land',650,220,560,5),('winter',-640,270,600,3),('heli',330,120,460,-5),('sculpt',-140,-250,560,2)]
desk_(35.3,39.75,[dict(im=pr(n,int(q)),x=x,y=y,w=q,r=r,t0=.12+i*.42,frm=(200*(-1)**i,320),spin=8*(-1)**i) for i,(n,x,y,q,r) in enumerate(P0)],((0,0,.98,-1),(20,0,1.10,1)),cr='Every picture credited as it appears')
def title(u,t,T):
    on=ss(.35,.42,t)*(1-.7*(.55<t<.62)); it=[dict(im=pr('winter',1900),x=0,y=0,w=2000,r=-3),dict(im=src('memo'),x=-560,y=330,w=900,r=7),dict(im=pr('light',620),x=640,y=-190,w=620,r=6,clip=.5)]
    f,_=table(it,((0,0,.98,-1.5),(0,-10,1.08,0)),u,t+9); f=cv2.GaussianBlur(f,(0,0),3); f=tint(f,.05+.36*on)
    a=1 if t>.42 else 0; j=1+.10*(1-out((t-.42)/.35)); text(f,'STILL UNEXPLAINED',W/2,500,int(196*j),'cond',(236,242,246),a,'c',track=6)
    if t>1.05: w_=1040*out((t-1.05)/.4); cv2.rectangle(f,(int(W/2-w_/2),560),(int(W/2+w_/2),566),RED,-1)
    typed(f,'CASE 2:  THE LIGHTS IN RENDLESHAM FOREST',W/2,660,54,t,.85,36,anchor='c'); return f
SH.append((39.75,43.15,title))
# ================= the board
BW,BH=4600,2500
CL=[(600,560,'THE BACK GATE',[('gate',-340,-170,460,-5),('a10',360,-130,430,4),('winter',-250,340,440,3)]),(1750,480,'INTO THE TREES',[('path',-360,-130,300,4),('heli',380,-140,420,-4),('track',300,330,440,5)]),(2950,600,'THE THREE HOLES',[('land',-370,-150,460,-4),('winter',380,-170,420,5)]),(4000,900,'THE TAPE',[('rec',-340,-190,440,-5),('scope',330,-200,420,4)]),(3300,1780,'THE MEMO',[('memo',-390,-60,400,-4),('gate',390,-120,430,5)]),(2050,1700,'THE SUSPECTS',[('light',-360,-190,480,-4),('aerial',390,-190,460,4),('land',370,300,400,-5)]),(850,1720,'THE STORY GROWS',[('sculpt',-380,-160,460,-4),('gone',390,-170,420,5),('dism',-320,350,400,3)])]
@functools.lru_cache(None)
def board():
    n=fbm(BH//2,BW//2,((1.5,1.5,1),(4,4,1.1),(14,14,.7),(300,300,.7)),9); n=cv2.resize(n,(BW,BH)); im=np.clip(np.dstack([34+7*n,58+11*n,84+15*n]),0,255).astype(np.uint8)
    def stick(p,x,y,w_,r):
        k=w_/p.shape[1]; q=cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h=q.shape[0]; a=math.radians(r); A=np.float32([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0]]); A[:,2]=[x,y]-A[:,:2]@np.float32([w_/2,h/2]); R=int(max(w_,h)*.8); x0,y0=int(x-R),int(y-R); A[:,2]-=[x0,y0]; o=cv2.warpAffine(q,A,(2*R,2*R),flags=1,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(np.full(q.shape[:2],255,np.uint8),A,(2*R,2*R),flags=1); s=cv2.GaussianBlur(m,(0,0),11); blend(im,x0+12,y0+16,(6,8,10),cv2.convertScaleAbs(s,alpha=.75)); blend(im,x0,y0,o,m)
        return int(x+math.sin(a)*(h/2-22)),int(y-math.cos(a)*(h/2-22))
    for i,(x,y,ti,ph) in enumerate(CL):
        for n_,dx,dy,w_,r in ph: p=stick(printed(src(n_),w_,.03 if n_!='memo' else .0),x+dx,y+dy,w_,r); cv2.circle(im,(p[0]+4,p[1]+6),13,(10,12,14),-1,16); cv2.circle(im,p,12,(40,40,190),-1,16); cv2.circle(im,(p[0]-4,p[1]-4),4,(150,150,240),-1,16)
        c=card(((f'{i+1}',116,(40,36,180),'cond'),(ti,58,INK,'cond')),470,300,10+i,False,top=156,align='c'); stick(c,x+10,y+40,470,(-1.5,1,-1,2,-2,1.2,-.8)[i])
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
g1=ST('gate1'); boardshot(43.15,g1-.06,0)
# ================= the map
S0=5200.; LL=lambda lo,la:((lo-1.25)*S0*.614+120,(52.28-la)*S0+120)
COAST=[(1.15,51.90),(1.28,51.935),(1.33,51.945),(1.352,51.962),(1.375,51.977),(1.392,51.985),(1.412,51.993),(1.432,52.008),(1.447,52.022),(1.458,52.032),(1.476,52.036),(1.503,52.046),(1.535,52.060),(1.560,52.072),(1.577,52.083),(1.583,52.095),(1.588,52.115),(1.594,52.135),(1.604,52.155),(1.612,52.175),(1.617,52.19),(1.622,52.21),(1.625,52.235),(1.631,52.262),(1.640,52.29),(1.66,52.32),(1.70,52.36)]
ORE=[(1.462,52.036),(1.485,52.046),(1.512,52.058),(1.538,52.073),(1.553,52.088),(1.562,52.105),(1.575,52.125),(1.590,52.146),(1.585,52.156),(1.565,52.158),(1.545,52.152),(1.525,52.160),(1.500,52.166)]; DEB=[(1.392,51.985),(1.383,52.003),(1.365,52.020),(1.352,52.040),(1.340,52.060),(1.326,52.078),(1.318,52.092)]
FOR=[(1.405,52.105),(1.425,52.107),(1.445,52.100),(1.452,52.088),(1.446,52.074),(1.428,52.066),(1.41,52.068),(1.398,52.079),(1.425,52.083),(1.428,52.092),(1.408,52.096)]
WB,BW_,ORF,SITE,EG=(1.405,52.089),(1.433,52.128),(1.574,52.0840),(1.446,52.0880),(1.4245,52.0885)
def smooth(L):
    L=[L[0]]+list(L)+[L[-1]]; o=[]
    for a,b,c,d in zip(L,L[1:],L[2:],L[3:]):
        a,b,c,d=map(np.float64,(a,b,c,d)); o+=[.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3) for u in np.linspace(0,1,8,False)]
    return o+[np.float64(L[-1])]
@functools.lru_cache(None)
def smap():
    h,w_=2300,1750; im=paper(w_,h,8,(150,168,172)).copy(); pt=lambda L:np.round(np.float32([LL(*p) for p in smooth(L)])*8).astype(np.int32)
    n=fbm(h,w_,((40,40,1),(120,120,1.2)),21); im=np.clip(im*(.82+.05*n[...,None]),0,255).astype(np.uint8)
    sea=np.zeros((h,w_),np.uint8); cv2.fillPoly(sea,[pt(COAST+[(1.74,52.45),(2.0,52.5),(2.2,52.36),(2.3,52.1),(2.2,51.90),(1.7,51.80),(1.2,51.82)])],255,16,3); wv=(np.sin(np.arange(h)[:,None]/7.+n*1.2)*5).astype(np.float32); blend(im,0,0,np.clip(np.float32([128,112,92])+wv[...,None],0,255).astype(np.uint8),cv2.convertScaleAbs(sea,alpha=.92))
    cv2.polylines(im,[pt(ORE)],False,(128,112,92),16,16,3); cv2.polylines(im,[pt(DEB)],False,(128,112,92),18,16,3); cv2.polylines(im,[pt(COAST)],False,(54,48,46),6,16,3)
    m=np.zeros((h,w_),np.uint8); cv2.fillPoly(m,[pt(FOR)],255,16,3); blend(im,0,0,(96,126,104),cv2.convertScaleAbs(m,alpha=.75)); g=np.random.default_rng(4)
    for _ in range(420):
        x,y=int(g.uniform(300,1100)),int(g.uniform(900,1400))
        if y<h and x<w_ and m[y,x]>200: cv2.polylines(im,[np.int32([[x-7,y+8],[x,y-10],[x+7,y+8]])],False,(60,82,62),2,16)
    for (lo,la),a in((WB,-3),(BW_,-22)):
        x,y=LL(lo,la); d=np.float32([math.cos(math.radians(a)),math.sin(math.radians(a))])*62; p,q=np.float32([x,y])-d,np.float32([x,y])+d; cv2.line(im,tuple(int(v) for v in p),tuple(int(v) for v in q),(44,44,50),13,16)
    x,y=LL(1.68,52.12); text(im,'NORTH',x,y,74,'condl',(70,56,40),.8,'c',8,False); text(im,'SEA',x,y+84,74,'condl',(70,56,40),.8,'c',8,False)
    return im
def mshot(a,b,p,q,ex,sm=1):
    def fn(u,t,T):
        e=ss(0,1,u); cx,cy,z=[lerp(m,n_,e) for m,n_ in zip(p,q)]; X,Y=LL(cx,cy); A=np.float32([[z,0,W/2-z*X],[0,z,H/2-z*Y]]); f=cv2.warpAffine(smap(),A,(W,H),flags=1 if z<1.3 else 2,borderMode=cv2.BORDER_REPLICATE); f=cv2.multiply(f,cv2.merge([lamp()]*3),dtype=cv2.CV_8U); g=lambda lo,la:A[:,:2]@np.float32(LL(lo,la))+A[:,2]; ex(f,g,t,T,z); credit(f,MP); return f
    SH.append((a,b,fn))
def lb(f,p,s,sz,dx,dy,an='l',c=(30,28,150),a=1.): text(f,s,p[0]+dx,p[1]+dy,sz,'cond',c,a,an,shadow=False)
# ================= 1 the back gate
def sg1(f,t,T,u): typed(f,'RENDLESHAM FOREST',92,140,62,t,.3,22,box=True); typed(f,'Suffolk, England',92,226,46,t,1.2,22,box=True)
full(g1-.06,48.75,'track',(.5,.55,1.0),(.5,.48,1.16),30,CH,sg1)
full(48.75,52.75,'winter',(.45,.5,1.0),(.56,.48,1.14),26,WT)
def m1(f,g,t,T,z):
    p=g(1.446,52.093); lb(f,p,'RENDLESHAM FOREST',44,20,-14,c=(40,66,44)); p=g(*ORF)
    for q,n_,T0 in((WB,'WOODBRIDGE',w('gate1','air')),(BW_,'BENTWATERS',w('gate1','out'))):
        if T>T0: x=g(*q); ring(f,np.float32([[1,0,0],[0,1,0]]),x[0],x[1],78*z,46*z,(T-T0)/.4); lb(f,x,n_,58,0,-62*z,'c')
mshot(52.75,ST('gate2')-.1,(1.46,52.095,.95),(1.425,52.104,1.7),m1)
full(ST('gate2')-.1,65.6,'a10',(.45,.5,1.0),(.55,.48,1.16),30,'A-10 jets of the 81st Tactical Fighter Wing, 1980: Maj. Dennis A. Guyitt, U.S. Air Force')
full(65.6,ST('gate3')-.25,'heli',(.55,.5,1.0),(.48,.5,1.14),26,'U.S. Air Force helicopter from RAF Woodbridge: Department of Defense, public domain')
def sg3(f,t,T,u): typed(f,'DECEMBER 26, 1980',W/2,520,84,t,.3,24,anchor='c',box=True); typed(f,'ABOUT 3:00 A.M.',W/2,650,84,t,1.2,18,anchor='c',box=True,col=RD)
full(ST('gate3')-.25,w('gate3','The')-.1,'land',(.5,.5,1.1),(.52,.5,1.22),22,LD,sg3,dk=.72)
gL=w('gate3','And')-.1
full(w('gate3','The')-.1,gL,'gate',(.5,.5,1.0),(.52,.56,1.26),26,GT)
g4=w('gate4','So')-.05
sketch(gL,g4,'descend',0)
desk_(g4,w('gate4','They',1)-.1,[dict(im=PEN,x=-520,y=-210,w=760,r=-3,t0=w('gate4','Jim')-g4-.1,frm=(-600,0),clip=.86),dict(im=BUR,x=330,y=-60,w=760,r=2,t0=w('gate4','John')-g4-.1,frm=(600,-100),clip=.86),dict(im=CAB,x=-230,y=260,w=760,r=1.5,t0=w('gate4','Ed')-g4-.1,frm=(0,500),clip=.86)],((0,0,.95,-.6),(0,0,1.04,.4)),lambda f,M,t,T:typed(f,'“THREE MEN GET THE OKAY TO GO LOOK”' if 0 else 'SENT INTO THE WOODS:',92,140,54,t,.5,24,box=True) if t<30 else None)
b1=EN('gate4')+.45
sketch(w('gate4','They',1)-.1,b1,'walk',.4)
t1=ST('trees1')-.1; boardshot(b1,t1,1)
# ================= 2 into the trees
BST=card((('STATEMENT OF JOHN BURROUGHS',46,(70,66,150)),('January 1981  (retyped)',36,(90,90,96)),('“…like a woman',58),('was screaming…”',58)),1240,560,51)
tn=w('trees1','He')-.05
desk_(t1,tn,[dict(im=BST,x=0,y=0,w=1400,r=-1.2,t0=0,frm=(0,500),clip=.9)],((0,0,1.0,0),(0,-10,1.10,.5)),cr=FC)
tm=w('trees2','A')-.1; sketch(tn,ST('trees2')-.2,'drop',0)
doc(ST('trees2')-.2,tm,'memo',1500,[(107,(620,520,1.0)),(110,(620,620,1.35))],[('h',790,577,1122,30,108.2),('h',820,606,1122,30,109.0),('h',130,633,462,30,109.6)],r=.7)
def gq(f,t,T):
    for a,T0,y in(('“metallic in appearance”',w('trees2','metal'),800),('“triangular in shape”',w('trees2','triangle'),876),('“a pulsing red light on top”',w('trees2','red'),800),('“a bank of blue lights underneath”',w('trees2','blue'),876)):
        if T0<T<(w('trees2','red') if y and 'met' in a or 'tri' in a else EN('trees2')-1.6): typed(f,a,92,y,50,T,T0,34,box=True)
    T0=w('trees2','hovering'); 
    if EN('trees2')-1.6<=T<EN('trees2')+.4: typed(f,'“hovering or on legs”',92,838,50,T,EN('trees2')-1.55,34,box=True)
sketch(tm,ST('trees4')-.2,'glow',0,1,gq)
t4=ST('trees4')-.2; t4b=w('trees4','Penniston')-.1; t4c=w('trees4','Burroughs')-.1
def dif(f,M,t,T): 
    for i,(a,c) in enumerate((('?',0),('?',0))): pass
desk_(t4,t4b,[dict(im=PEN,x=-560,y=40,w=620,r=-4,t0=.1,frm=(-600,0)),dict(im=BUR,x=40,y=-60,w=620,r=1,t0=.3,frm=(0,-500)),dict(im=CAB,x=620,y=60,w=620,r=4,t0=.5,frm=(600,0))],((0,0,.92,0),(0,0,1.0,.5)))
def pst(f,M,t,T):
    if M[1] is None: return
    hl(f,M[1],70,250,1050,56,(T-w('trees4','machine')+.2)/.45)
    if T>w('trees4','fifty')-.1: typed(f,'CLOSEST HE GOT:  50 METERS',W/2,985,60,T,w('trees4','fifty')-.1,28,anchor='c',box=True,col=RD)
PST=card((('STATEMENT OF JIM PENNISTON',46,(70,66,150)),('January 1981  (retyped)',36,(90,90,96)),('“definitely mechanical in nature”',52)),1120,470,52)
desk_(t4b,t4c,[dict(im=PEN,x=-520,y=-300,w=560,r=-5,t0=-9),dict(im=PST,x=60,y=50,w=1280,r=1,t0=.05,frm=(0,600),clip=.9)],((0,-20,.98,0),(20,20,1.07,.4)),pst,FC)
CST=card((('STATEMENT OF ED CABANSAG',46,(70,66,150)),('January 1981  (retyped)',36,(90,90,96)),('“…only a beacon light',52),('off in the distance.”',52)),1000,540,53)
t5=ST('trees5')-.1
desk_(t4c,t5,[dict(im=BUR,x=-480,y=-60,w=820,r=-2.5,t0=.02,frm=(-600,0),clip=.86),dict(im=CST,x=440,y=60,w=940,r=2,t0=w('trees4','Cabansag')-t4c-.05,frm=(600,0),clip=.88)],((0,0,.98,0),(10,0,1.06,-.4)),cr=FC)
sketch(t5,w('trees5','And',1)+.05,'beacon',.1)
b2=EN('trees5')+.6
full(w('trees5','And',1)+.05,b2,'light',(.42,.5,1.0),(.5,.42,1.14),18,LT)
h1=ST('holes1')-.1; boardshot(b2,h1,2)
# ================= 3 the holes
POL=card((('SUFFOLK POLICE',58,(70,66,150)),('Called out just after 4 a.m.',46),('Searched the forest.',46),('Only light seen:',46),('ORFORD NESS LIGHTHOUSE',62,(40,36,180),'mark')),1080,620,55)
hs=w('holes1','But')-.1
desk_(h1,hs,[dict(im=pr('path',560),x=-560,y=-20,w=560,r=-5,t0=.02,frm=(-500,0)),dict(im=POL,x=260,y=10,w=1100,r=1.6,t0=.5,frm=(700,0),clip=.88)],((0,0,.98,0),(10,0,1.07,.5)),cr='From the police log. '+PT)
full(hs,ST('holes2')-.15,'land',(.5,.5,1.0),(.5,.62,1.32),26,LD)
@functools.lru_cache(None)
def dg():
    im=paper(1500,980,61,(196,214,222)).copy()
    for v in range(0,1500,50): cv2.line(im,(v,0),(v,980),(206,196,172),1)
    for v in range(0,980,50): cv2.line(im,(0,v),(1500,v),(206,196,172),1)
    return im
DP=[(430,640),(1070,640),(750,235)]
def dgx(f,M,t,T):
    A=M[0]
    if A is None: return
    k=math.hypot(A[0,0],A[1,0]); Tm=w('holes2','line')-.1
    for j,(x,y) in enumerate(DP):
        p=at(A,x,y)
        if t>.35+.22*j: cv2.circle(f,tuple(int(v) for v in p),int(56*k),(70,72,78),-1,16); cv2.circle(f,(int(p[0]+5*k),int(p[1]+7*k)),int(47*k),(104,108,116),-1,16); cv2.circle(f,tuple(int(v) for v in p),int(56*k),(38,36,40),4,16)
    T7=w('holes2','seven')-.1
    if T>T7:
        a,b=at(A,374,740),at(A,486,740); e=out((T-T7)/.3); q=a+(b-a)*e; stroke(f,[a,q],RED,6); [stroke(f,[v+np.float32([0,-16]),v+np.float32([0,16])],RED,6) for v in(a,q)]; p=at(A,430,800); typed(f,'7 INCHES',p[0],p[1]+10,int(50*k),T,T7+.1,24,'mark',(40,36,190),anchor='c',shadow=False)
    T8=w('holes2','inch')-.1
    if T>T8: p=at(A,1070,800); typed(f,'1½ INCHES DEEP',p[0],p[1]+10,int(50*k),T,T8,24,'mark',(40,36,190),anchor='c',shadow=False)
    if T>Tm:
        L=np.float32([at(A,*q) for q in(DP+[DP[0]])]); q=along(L,out((T-Tm)/2.4) if T<Tm+2.4 else 1); stroke(f,q,(36,32,205),7)
def along(P,u):
    P=np.float32(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=u*L[-1]; i=min(len(P)-2,int(np.searchsorted(L,s,'right')-1)); return np.float32([*P[:i+1],P[i]+(P[i+1]-P[i])*((s-L[i])/max(1e-6,L[i+1]-L[i]))])
h3=ST('holes3')-.15
desk_(ST('holes2')-.15,h3,[dict(im=dg(),x=0,y=0,w=1560,r=-1,t0=.0,frm=(0,600),clip=.5)],((0,0,.98,0),(0,10,1.06,.5)),dgx,'Drawn from the numbers in the memo. Not to scale.')
b3=EN('holes3')+.35
def anim(f,t,T,u): typed(f,'POLICE: AN ANIMAL COULD HAVE DONE IT',W/2,960,58,T,w('holes3','thought')-.1,26,anchor='c',box=True)
full(h3,b3,'track',(.5,.75,1.25),(.5,.70,1.42),30,CH,anim)
p1=ST('tape1')-.1; boardshot(b3,p1,3)
# ================= 4 the tape
pa=w('tape1','As')-.1; pb=w('tape1','So')-.1; pc=w('tape1',"he's")-.05
desk_(p1,pa,[dict(im=pr('a10',900),x=-420,y=-60,w=820,r=-4,t0=-9),dict(im=CH_,x=260,y=60,w=1000,r=1.5,t0=.1,frm=(700,0),clip=.86)],((0,0,1,0),(20,10,1.08,.4)),cr='U.S. Air Force photo, 1980')
def back(f,t,T,u):
    typed(f,'BASE CHRISTMAS PARTY',92,140,54,t,.6,24,box=True)
    if T>w('tape1',"it's")-.1: typed(f,'“It’s back.”',W/2,600,170,T,w('tape1',"it's")-.1,16,anchor='c',box=True)
full(pa,pb,'land',(.45,.5,1.2),(.5,.45,1.36),20,LD,back,dk=.62)
GC=card((('GEIGER COUNTER',62,INK,'mark'),('measures radiation',44)),720,300,63,top=130); LG=card((('LIGHTS',62,INK,'mark'),('flashlights, light-alls',44)),720,300,64,top=130)
desk_(pb,pc,[dict(im=pr('scope',760),x=-520,y=-140,w=720,r=-4,t0=w('tape1','men')-pb-.1,frm=(-600,0)),dict(im=LG,x=360,y=-280,w=600,r=3,t0=w('tape1','lights')-pb-.1,frm=(500,-200)),dict(im=GC,x=-330,y=290,w=640,r=-2,t0=w('tape1','radiation')-pb-.05,frm=(0,500)),dict(im=pr('rec',760),x=440,y=150,w=720,r=4,t0=w('tape1','pocket')-pb-.1,frm=(600,200))],((0,0,.95,0),(10,0,1.05,.5)),cr=SC+'  /  Recorder: Mk2010, CC BY 4.0')
q1=ST('tape2')-.1; sketch(pc,q1,'walk',1.0)
@functools.lru_cache(None)
def tline():
    im=paper(1700,720,65).copy(); text(im,'THE TAPE',90,130,72,'cond',(70,66,150),shadow=False); text(im,'THE NIGHT',90,420,72,'cond',(70,66,150),shadow=False)
    cv2.line(im,(90,560),(1610,560),(40,40,44),6); 
    for i,s in enumerate(('1','2','3','4 A.M.')): x=90+int(1480*i/3); cv2.line(im,(x,540),(x,580),(40,40,44),6); text(im,s,x+(0 if i<3 else -20),640,46,'type',INK,1,'c',shadow=False)
    return im
def tlx(f,M,t,T):
    A=M[0]
    if A is None: return
    e=out((T-w('tape2','eighteen')+.1)/.6)
    if e>0: a,b=at(A,90,215),at(A,90+130*e,215); cv2.line(f,tuple(int(v) for v in a),tuple(int(v) for v in b),(36,32,205),int(60*math.hypot(*A[:,0])),4); p=at(A,260,235); typed(f,'18 minutes',p[0],p[1],62,T,w('tape2','eighteen'),22,'mark',(40,36,190),shadow=False)
    g=np.random.default_rng(5); X=sorted(g.uniform(110,1550,11))
    for i,x in enumerate(X):
        T0=w('tape2','covers')+i*.17
        if T>T0: a,b=at(A,x,500),at(A,x+12,555); cv2.rectangle(f,(int(a[0]),int(a[1])),(int(b[0])+3,int(b[1])),(36,32,205),-1)
qh=w('tape2','First')-.1
desk_(q1,qh,[dict(im=tline(),x=0,y=0,w=1640,r=-.8,t0=.0,frm=(0,500),clip=.5)],((0,0,.98,0),(0,0,1.06,.4)),tlx,'Chart drawn for this film. Clip positions are only for show.')
def meter(f,t,T,x0=1290,y0=560,k=1.):
    w_,h=560,400; im=np.full((h,w_,3),(38,40,44),np.uint8); cv2.rectangle(im,(24,24),(w_-24,h-90),(206,222,228),-1); c=(w_//2,h-70)
    for i in range(11): a=math.radians(210+120*i/10); r1=250; p=(int(c[0]+r1*math.cos(a)),int(c[1]+r1*math.sin(a))); q=(int(c[0]+(r1-(26 if i%5==0 else 15))*math.cos(a)),int(c[1]+(r1-(26 if i%5==0 else 15))*math.sin(a))); cv2.line(im,p,q,(40,40,44),4,16)
    for i,s in((0,'0'),(5,'.25'),(10,'.5')): a=math.radians(210+120*i/10); text(im,s,int(c[0]+206*math.cos(a)),int(c[1]+206*math.sin(a))+14,30,'type',INK,1,'c',shadow=False)
    v=.035+.035*math.exp(-((T-w('tape2','needle')-.55)/.42)**2)+.004*math.sin(t*23)*math.sin(t*9); a=math.radians(210+120*v/.5); cv2.line(im,c,(int(c[0]+240*math.cos(a)),int(c[1]+240*math.sin(a))),(36,32,205),5,16); cv2.circle(im,c,20,(30,30,34),-1,16); text(im,'mR / HOUR',w_//2,h-28,34,'cond',(220,228,232),1,'c',shadow=False)
    blend(f,x0+10,y0+14,(6,6,8),np.full((h,w_),150,np.uint8)); f[y0:y0+h,x0:x0+w_]=im
def mt(f,t,T):
    if T>w('tape2','meter')-.15: meter(f,t,T); typed(f,'“Just minor clicks.”',92,140,58,T,w('tape2','clicks')-.05,22,box=True)
q3=ST('tape3')-.15
sketch(qh,q3,'holes',0,1,mt)
def an(f,t,T,u):
    typed(f,'1:48 A.M.',92,140,58,T,w('tape3','little')-.1,16,box=True,col=RD)
    quote(f,['“They’re very active.','They’re making an awful','lot of noise.”'] if 0 else ['The farm animals start up.'],W/2,560,76,T,w('tape3','farm')-.05,24)
    if T>w('tape3','very')-.1: typed(f,'“very, very active”',W/2,690,96,T,w('tape3','very')-.1,20,anchor='c',box=True,col=(120,214,240))
qq=w('tape3','And')-.05; full(q3,qq,'land',(.6,.5,1.15),(.52,.5,1.3),20,LD,an,dk=.60)
q4=ST('tape4')-.2
full(qq,q4,'land',(.52,.5,1.3),(.52,.5,1.33),20,LD,None,dk=.86)
def rl(f,t,T):
    if T<w('tape4','They')-.1: typed(f,'“a strange small red light”',W/2,960,64,T,w('tape4','strange')-.05,24,anchor='c',box=True,col=RD)
    if w('tape4','yellow')-.1<T<w('tape4','And',1)-.05: typed(f,'“It’s yellow.”' if 0 else 'YELLOW, SAYS ONE MAN',W/2,960,60,T,w('tape4','yellow')-.1,30,anchor='c',box=True,col=(120,214,240))
    if T>w('tape4','looks')-.1: typed(f,'“It looks like an eye.”' if 0 else '“like an eye winking at you”',W/2,960,64,T,w('tape4','like')-.05,24,anchor='c',box=True)
q5=ST('tape5')-.25; sketch(q4,q5,'wink',.2,1,rl)
def sky(f,t,T):
    if w('tape5','Two')-.1<T<w('tape5','one')-.0: typed(f,'2 LIGHTS: NORTH',92,140,56,T,w('tape5','Two')-.1,26,box=True)
    if w('tape5','one')<=T<ST('tape6')-.1: typed(f,'1 LIGHT: SOUTH',92,140,56,T,w('tape5','one'),26,box=True)
    if T>=ST('tape6')-.1: typed(f,'3:15 A.M.',92,140,58,T,ST('tape6'),14,box=True,col=RD)
    if T>w('tape6','Now')-.1: quote(f,['“Now we’re observing','what appears to be a beam','coming down to the ground.”'],92,300,54,T,w('tape6','Now')-.05,20,anchor='l')
q7=ST('tape7')-.25; sketch(q5,q7,'beam',0,1,sky)
b4=EN('tape7')+.35
def four(f,t,T,u):
    typed(f,'4:00 A.M.',92,140,58,t,.3,14,box=True,col=RD); quote(f,['“One object still hovering','over Woodbridge base.”'],W/2,560,76,T,w('tape7','one')-.1,22)
full(q7,b4,'gate',(.5,.4,1.2),(.5,.45,1.34),20,GT,four,dk=.70)
m1_=ST('memo1')-.1; boardshot(b4,m1_,4)
# ================= 5 the memo
m2=ST('memo2')-.15; m3=ST('memo3')-.15
ds=w('memo1','He',1)-.1
doc(m1_,m2,'memo',1500,[(m1_,(640,800,.60)),(m1_+2.4,(700,230,.95)),(w('memo1','He')+.1,(330,290,1.75)),(ds,(330,292,1.8)),(ds+.7,(560,450,1.45)),(ds+1.3,(560,460,1.45)),(m2-.1,(430,900,1.45))],[('h',812,236,944,34,m1_+2.0),('h',128,289,392,34,w('memo1','Unexplained')-.1),('o',588,433,82,26,ds+.7),('o',300,946,92,28,m2-.75)])
MOD=card((('MINISTRY OF DEFENCE',62,(70,66,150)),('A danger to the country?',48),('NO.',88,(40,36,180),'mark'),('A big investigation?',48),('NO.',88,(40,36,180),'mark')),1080,700,71)
desk_(m2,m3,[dict(im=src('memo'),x=-560,y=120,w=760,r=-5,t0=-9),dict(im=MOD,x=300,y=0,w=1040,r=1.6,t0=.3,frm=(700,0),clip=.88)],((0,0,.96,0),(10,0,1.05,.5)))
mg=w('memo3','The')-.1
def foi(f,t,T,*a): typed(f,'1983',W/2,520,210,t,.35,8,'cond',anchor='c',box=True); typed(f,'FREEDOM OF INFORMATION REQUEST',W/2,650,60,T,w('memo3','Freedom')-.2,26,anchor='c',box=True)
def dkdoc(a,b,ex,dk,cam):
    def fn(u,t,T):
        f,_=table([dict(im=src('memo'),x=0,y=0,w=1500,r=-1)],cam,u,t+9); f=dark(f,dk); ex(f,t,T); credit(f,MEMO); return f
    SH.append((a,b,fn))
dkdoc(m3,mg,foi,.66,((0,-300,1.0,0),(0,-200,1.12,.5)))
def fp(f,t,T): typed(f,'THE MEMO GOT OUT.',W/2,470,96,t,.1,22,'cond',anchor='c',box=True); typed(f,'FRONT PAGE, OCTOBER 1983',W/2,620,84,T,w('memo3','front')-.15,24,'cond',anchor='c',box=True,col=RD)
mq=w('memo3','And')-.1
dkdoc(mg,mq,fp,.55,((0,-450,1.5,0),(0,-420,1.7,-.5)))
b5=EN('memo3')+.45; full(mq,b5,'track',(.5,.5,1.12),(.5,.55,1.0),30,CH)
u1=ST('sus1')-.1; boardshot(b5,u1,5)
# ================= 6 the suspects
NC=lambda n,a,b,sd: card(((n,120,(40,36,180),'cond'),(a,54,INK,'mark'),(b,42)),620,470,sd,False,top=160,align='c')
L3=[NC('1','The falling lights','at the gate',81),NC('2','The winking light','in the trees',82),NC('3','The moving stars','in the sky',83)]
uf=w('sus1','Start')-.05; uq=w('sus1','At')-.1
desk_(u1,uf,[dict(im=L3[i],x=-600+i*600,y=(20,-20,20)[i],w=540,r=(-3,1,3)[i],t0=w('sus1',("let's",'one','light')[i])-u1-.05,frm=(0,500),pin=0) for i in range(3)],((0,0,.96,0),(0,0,1.05,.5)))
sketch(uf,uq,'descend',.4)
# chalk sky: used for the fireball and for the star
@functools.lru_cache(None)
def nsky(seed=1,n=520):
    im=np.full((1300,2300,3),(30,24,22),np.float32); q=fbm(1300,2300,((60,300,1),(22,140,.7),(3,3,.35)),seed+30); im+=np.clip(q,-1.2,2.4)[...,None]*np.float32([7,5,4]); y=np.arange(1300)[:,None,None]/1300.; im+=np.float32([46,34,26])*(y**3); im=np.clip(im,0,255).astype(np.uint8); g=np.random.default_rng(seed)
    for _ in range(n): v=g.random()**3; cv2.circle(im,(int(g.uniform(0,2300)*8),int(g.uniform(0,1000)*8)),int((1.1+1.9*v)*8),(int(120+130*v),)*3,-1,16,3)
    h=1150+18*fbm(1,2300,((1,160,1),(1,50,.4)),seed+3)[0]; P=[(0,1300)]+[(x,h[min(2299,x)]) for x in range(0,2301,10)]+[(2300,1300)]; cv2.fillPoly(im,[np.int32(P)],(16,13,12),16)
    for x in range(0,2300,13): k=g.uniform(22,64); y0=int(h[x])+6; cv2.fillPoly(im,[np.int32([[x-9,y0],[x,y0-k],[x+9,y0]])],(16,13,12),16)
    return im
FSH=[]
def skyshot(a,b,fn_):
    def fn(u,t,T):
        z=1.0+.05*u; A=np.float32([[z,0,W/2-z*1150],[0,z,H/2-z*(740)]]); f=cv2.warpAffine(nsky(),A,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE); r=fn_(f,t,T); f=r if isinstance(r,np.ndarray) else f; text(f,'DRAWN FOR THIS FILM',W-52,H-38,21,'condl',(176,170,164),.9,'r',1.2,False); return f
    SH.append((a,b,fn))
def glow(f,x,y,r,col,a):
    R=int(r*3.2); x0,y0,x1,y1=max(0,int(x-R)),max(0,int(y-R)),min(W,int(x+R)),min(H,int(y+R))
    if x1-x0<2 or y1-y0<2 or a<=0: return
    yy,xx=np.mgrid[y0:y1:2,x0:x1:2].astype(np.float32); g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r)); g=cv2.resize(g,(x1-x0,y1-y0),interpolation=1); add=np.clip(g[...,None]*np.float32(col)*a,0,255).astype(np.uint8); f[y0:y1,x0:x1]=cv2.add(f[y0:y1,x0:x1],add)
fm=w('sus1','meteor')-.35; ff=w('sus1','And')-.1
def fire(f,t,T):
    q=(T-fm)/2.3
    typed(f,'2:50 A.M.',92,140,58,t,.2,14,box=True,col=RD)
    if 0<q<1.5:
        e=min(1,q)**.9; p=lambda e:np.float32([lerp(1980,430,e),lerp(120,700,e**1.15)]); fd=1-max(0,(q-1)/.5)
        L=[p(max(0,e-.36*k/26)) for k in range(27)]
        for k in range(26,0,-1): v=(1-k/27)**1.6*fd; cv2.line(f,tuple(int(c) for c in L[k]),tuple(int(c) for c in L[k-1]),tuple(int(c) for c in np.float32([110,190,255])*v+np.float32([40,30,26])*(1-v)),max(1,int(15*(1-k/27))),16)
        x,y=p(e); glow(f,x,y,150,(90,150,210),.75*fd); glow(f,x,y,40,(170,225,255),1*fd); cv2.circle(f,(int(x),int(y)),int(15*fd)+1,(240,252,255),-1,16)
        g=np.random.default_rng(int(T*15)); [cv2.circle(f,(int(L[k][0]+g.normal(0,9)),int(L[k][1]+g.normal(0,9))),2,(120,200,250),-1,16) for k in g.integers(1,20,9)] if fd>.4 else None
    if T>w('sus1','fireball')-.1: typed(f,'A FIREBALL',W/2,960,64,T,w('sus1','fireball')-.1,24,anchor='c',box=True)
skyshot(uq,ff,fire)
TL=paper(1700,560,66)
def tm2(f,M,t,T):
    A=M[0]
    if A is None: return
    a,b=at(A,140,330),at(A,1560,330); stroke(f,[a,b],(40,40,44),6)
    for x,s1,s2,T0,c in((330,'2:50','FIREBALL',ff+.1,(40,36,190)),(1310,'3:00','GUARDS CALL IT IN',w('sus1','guards')-.1,(150,70,30))):
        if T>T0: p=at(A,x,330); cv2.circle(f,tuple(int(v) for v in p),20,c,-1,16); q=at(A,x,250); typed(f,s1,q[0],q[1],84,T,T0,16,'cond',c,anchor='c',shadow=False); q=at(A,x,440); typed(f,s2,q[0],q[1],56,T,T0+.15,26,'mark',c,anchor='c',shadow=False)
    T1=w('sus1','ten',1)-.05
    if T>T1: arrow(f,at(A,420,300),at(A,1215,300),(T-T1)/.7,RED,7,-.10); q=at(A,820,200); typed(f,'10 minutes',q[0],q[1],56,T,T1+.1,22,'mark',(40,36,190),anchor='c',shadow=False)
s2=ST('sus2')-.15
desk_(ff,s2,[dict(im=TL,x=0,y=0,w=1600,r=-.8,t0=-9)],((0,0,.98,0),(0,0,1.05,.4)),tm2,'Fireball time: British Astronomical Association')
s2a=w('sus2','It')-.1; s2b=w('sus2','It',1)-.1; s2c=w('sus2','And')-.15; s3=ST('sus3')-.15
sketch(s2,w('sus2','This')-.15,'wink',2.2)
full(w('sus2','This')-.15,s2a,'light',(.45,.5,1.0),(.48,.45,1.14),18,LT)
def m2x(f,g,t,T,z):
    a,b=g(*SITE),g(*ORF); ring(f,np.float32([[1,0,0],[0,1,0]]),a[0],a[1],30,26,1); lb(f,a,'WHERE THEY STOOD',46,0,-52,'c')
    k=out((T-w('sus2','five')+.1)/1.3)
    if k>0: stroke(f,[a+np.float32([34,0]),a+np.float32([34,0])+(b-a-np.float32([60,0]))*k],RED,6)
    x,y=int(b[0]),int(b[1]); ph=(t+3.6)%5; fl=math.exp(-((ph-2.5)/.22)**2); glow(f,x,y,60,(120,210,250),.35+.9*fl); cv2.circle(f,(x,y),13,(30,28,170),-1,16); lb(f,b,'ORFORD NESS',46,26,-22); lb(f,b,'LIGHTHOUSE',46,26,30)
    m=(a+b)/2
    if T>w('sus2','miles')-.2: typed(f,'ABOUT 5 MILES',m[0],m[1]+72,54,T,w('sus2','miles')-.2,24,'mark',(40,36,190),anchor='c',shadow=False)
mshot(s2a,s2b,(1.50,52.088,1.55),(1.512,52.086,1.95),m2x)
full(s2b,s2c,'aerial',(.5,.5,1.0),(.52,.5,1.16),18,'Orford Ness from the air in 2007. '+BL)
sketch(s2c,s3,'beacon',2.2)
sq=w('sus3','One')-.1
RID=card((('IAN RIDPATH',74),('Science writer',46),('Timed the voices on the tape',46)),900,430,73)
desk_(s3,sq,[dict(im=pr('rec',1000),x=-420,y=-30,w=880,r=-3,t0=-9),dict(im=RID,x=400,y=100,w=860,r=2,t0=w('sus3','Ian')-s3-.1,frm=(600,0),clip=.86)],((0,0,1.0,0),(10,10,1.08,.5)),cr=RC)
# the five-second count, on the clock of the narration
c0=w('sus3','there')-.05; c1=c0+5.; s4=ST('sus4')-.2
def cnt(u,t,T):
    f=tint(photo('light',u,(.45,.42,1.25),(.47,.40,1.40),16),.26); ph=T-c0; fl=0 if T<c0 else math.exp(-(min(abs(ph),abs(ph-5))/.16)**2); glow(f,1010,330,260,(200,235,250),.9*fl)
    typed(f,'“There it is again.”',W/2,560,84,T,c0,24,anchor='c',box=True)
    n=int(max(0,min(5,ph))) if T>=c0 else 0
    for i in range(5):
        x=W//2+(i-2)*170; cv2.circle(f,(x,740),46,(90,86,84),4,16)
        if i<n: k=1+.35*(1-out((ph-i-1)/.25)); cv2.circle(f,(x,740),int(38*k),(48,44,214),-1,16); text(f,str(i+1),x,760,56,'cond',(240,246,250),1,'c',shadow=False)
    if T>c1: typed(f,'“There it is.”',W/2,950,84,T,c1,24,anchor='c',box=True)
    credit(f,'Halt tape, December 1980 / '+LT); return f
SH.append((sq,s4,cnt))
def star(f,t,T):
    Tn=w('sus4','Sirius')-.15; k=ss(w('sus4','When')-.3,w('sus4','When')+2.2,T); z=1+7*k; bx,by=1240,690
    if k>0: f2=cv2.warpAffine(f,np.float32([[z,0,lerp(bx,W/2,k)-z*bx],[0,z,lerp(by,500,k)-z*by]]),(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE); f=cv2.GaussianBlur(f2,(0,0),.5+3*k); bx,by=lerp(bx,W/2,k),lerp(by,500,k)
    g=lambda s:math.sin(t*s)+math.sin(t*s*1.7+1)+math.sin(t*s*2.9+2); j=k*7; x,y=bx+j*g(5.1)/2,by+j*g(6.3)/2; c=np.float32([215,215,215])+k*np.float32([90*g(7),70*g(9.5),90*g(8.3)])/2; c=np.clip(c,60,255); r=lerp(10,74,k)*(1+.10*g(11)/3)
    glow(f,x,y,r*2.4,tuple(c*.8),.9); 
    for a in range(4): q=a*math.pi/4+.1*g(3)*k; L=r*(2.6 if a%2==0 else 1.5)*(1+.2*g(8+a)/3); d=np.float32([math.cos(q),math.sin(q)])*L; cv2.line(f,(int(x-d[0]),int(y-d[1])),(int(x+d[0]),int(y+d[1])),tuple(int(v) for v in np.clip(c*1.05,0,255)),max(2,int(r*.09)),16)
    cv2.circle(f,(int(x*8),int(y*8)),int(r*.55*8),tuple(int(v) for v in np.clip(c*.5+130,0,255)),-1,16,3)
    if T<w('sus4','When')-.1:
        typed(f,'LOOKING SOUTH',92,140,56,T,w('sus4','south')-.3,24,box=True)
        if T>Tn: ring(f,np.float32([[1,0,0],[0,1,0]]),x,y,72,66,(T-Tn)/.4); typed(f,'SIRIUS',x+110,y+22,88,T,Tn,16,'cond',RD)
    elif T>w('sus4','colors')-.2 and T<w('sus4','looks')-.1: typed(f,'BENDING AIR MAKES IT FLASH',W/2,960,60,T,w('sus4','colors')-.2,26,anchor='c',box=True)
    if T>w('sus4','looks')-.1: typed(f,'IT ISN’T MOVING.',W/2,960,64,T,w('sus4','looks')-.05,20,anchor='c',box=True)
    return f
s5=ST('sus5')-.2; skyshot(s4,s5,star)
s5b=w('sus5','And')-.1; bu=ST('but1')-.15
def rab(f,t,T,u): typed(f,'OLD RABBIT SCRAPES?',W/2,960,64,T,w('sus5','old')-.1,22,anchor='c',box=True)
full(s5,s5b,'land',(.5,.68,1.35),(.5,.62,1.15),26,LD,rab)
def rad(f,M,t,T):
    A=M[0]
    if A is None: return
    for y,s,v,T0,c in((190,'NORMAL, THAT NIGHT','0.03 to 0.04',s5b+.1,(60,56,54)),(400,'HIGHEST, ON THE TAPE','0.07',w('sus5','low')-.4,(40,36,190))):
        if T>T0: p=at(A,90,y); typed(f,s,p[0],p[1],46,T,T0,32,'type',INK,shadow=False); a=at(A,90,y+62); b=at(A,90+1300*(.035 if y<300 else .07)/.5*4.2*out((T-T0)/.6),y+62); cv2.line(f,tuple(int(q) for q in a),tuple(int(q) for q in b),c,34,4); p=at(A,1130,y+80); typed(f,v,p[0],p[1],64,T,T0+.2,20,'mark',c,shadow=False)
desk_(s5b,bu,[dict(im=paper(1600,580,67),x=0,y=0,w=1560,r=-.9,t0=.0,frm=(0,500),clip=.5)],((0,0,1.0,0),(0,0,1.06,.4)),rad,'Milliroentgens per hour, as read out on the tape')
# but
bu2=w('but1','Halt')-.15; bu3=w('but1','That')-.1; b_2=ST('but2')-.15
def hole(f,t,T,u): typed(f,'BUT…',W/2,600,190,t,.35,10,'cond',anchor='c',box=True)
full(bu,bu2,'light',(.5,.45,1.2),(.5,.42,1.32),18,LT,hole,dk=.6)
HS=card((('WHAT HALT SAYS',50,(70,66,150)),('The lighthouse was over there.',52),('The light was over here.',52),('They were two different things.',52)),1240,560,74)
desk_(bu2,b_2,[dict(im=pr('a10',800),x=-600,y=-240,w=640,r=-5,t0=-9),dict(im=HS,x=60,y=40,w=1360,r=1.2,t0=.1,frm=(700,0),clip=.88)],((0,0,.98,0),(10,10,1.07,.5)),lambda f,M,t,T:typed(f,'NOT ON THE TAPE',W/2,985,72,T,w('but1',"isn't")-.1,20,'mark',(110,106,250),anchor='c',box=True) if T>bu3 else None,'What Halt has said in later years, put in short form')
b2a=w('but2','And',1)-.1
CHN=card((('STATEMENT OF SGT. J. D. CHANDLER',46,(70,66,150)),('January 2, 1981  (retyped)',36,(90,90,96)),('The beacon “was not the light',52),('or lights he had originally',52),('observed.”',52)),1300,620,75)
def ch2(f,M,t,T):
    if M[1] is None: return
    A=M[1]; T0=w('but2','not')-.1; hl(f,A,412,250,905,54,(T-T0)/.4); hl(f,A,60,326,868,54,(T-T0-.45)/.4); hl(f,A,60,402,340,54,(T-T0-.9)/.3)
desk_(b_2,b2a,[dict(im=PEN,x=-620,y=-300,w=560,r=-5,t0=-9),dict(im=CHN,x=40,y=40,w=1360,r=1,t0=.4,frm=(0,600),clip=.9)],((0,-30,.96,0),(10,20,1.08,.4)),ch2,FC)
b6=EN('but2')+.45
def blue(f,t,T):
    q=(T-w('but2','streaking')+.2)/1.1
    if 0<q<1.35:
        e=min(1,q); fd=1-max(0,(q-1)/.35); p=lambda e:np.float32([lerp(300,1700,e),lerp(520,330,e)+20*math.sin(e*5)])
        for k in range(16): v=(1-k/16)**1.5*fd; a=p(max(0,e-.02*k)); glow(f,a[0],a[1],46*(1-k/22),(230,140,60),.5*v)
        a=p(e); glow(f,a[0],a[1],24,(255,225,190),1*fd)
    typed(f,'“a blue light”' if 0 else 'BURROUGHS: A BLUE LIGHT',92,140,56,T,w('but2','Burroughs'),26,box=True)
sketch(b2a,b6,'walk',.2,1,blue)
r1=ST('grow1')-.1; boardshot(b6,r1,6)
# ================= 7 the story grows
r1a=w('grow1','In')-.1; r1b=w('grow1','None')-.1; r2=ST('grow2')-.15
Y1=card((('1981',110,(40,36,180),'cond'),('“mechanical”',58),('50 meters away',54)),760,520,76,False,top=170,align='c'); Y2=card((('LATER',110,(40,36,180),'cond'),('walked up to it',58),('and touched it',58)),760,520,77,False,top=170,align='c')
desk_(r1,r1a,[dict(im=PEN,x=0,y=-330,w=560,r=-1,t0=-9),dict(im=Y1,x=-440,y=130,w=720,r=-2.5,t0=w('grow1','Penniston')-r1-.1,frm=(-600,0)),dict(im=Y2,x=440,y=130,w=720,r=2.5,t0=w('grow1','walked')-r1-.1,frm=(600,0))],((0,-10,.96,0),(0,10,1.05,.4)),cr='From his 1981 statement and his later interviews')
@functools.lru_cache(None)
def nb():
    im=paper(900,1150,78,(188,210,220)).copy(); [cv2.line(im,(0,y),(900,y),(196,170,140),2) for y in range(120,1150,58)]; cv2.line(im,(110,0),(110,1150),(120,110,200),3); return im
BITS=[''.join(str(b) for b in np.random.default_rng(90+i).integers(0,2,17)) for i in range(16)]
def bits(f,M,t,T):
    if M[0] is None: return
    n=int((T-w('grow1','full')+.2)*70)
    for i,s in enumerate(BITS):
        m=n-i*17
        if m>0:
            p=at(M[0],135,166+58*i); text(f,s[:m],p[0],p[1],int(62*math.hypot(*M[0][:,0])),'hand',(70,40,30),1,'l',5,False)
    typed(f,'2010',1330,560,190,T,r1a+.15,8,'cond',col=RD); typed(f,'THE NOTEBOOK',1330,670,72,T,w('grow1','notebook')-.1,22,'cond')
desk_(r1a,r1b,[dict(im=nb(),x=-330,y=60,w=860,r=-4,t0=w('grow1','notebook')-r1a-.5,frm=(0,600))],((0,0,.94,0),(0,20,1.04,.4)),bits,'A drawing for this film, not the real pages')
desk_(r1b,r2,[dict(im=PST,x=0,y=20,w=1300,r=1,t0=-9,clip=.9)],((0,0,1.0,0),(0,10,1.08,.4)),lambda f,M,t,T:typed(f,'NOT IN HERE.',W/2,985,84,t,.35,20,'mark',(110,106,250),anchor='c',box=True),FC)
r3=ST('grow3')-.15
AF_=card((('AFFIDAVIT, JUNE 2010',50,(70,66,150)),('CHARLES I. HALT',84),('Believes it came from',50),('another world',62,(40,36,180),'mark')),1000,580,79)
desk_(r2,r3,[dict(im=src('memo'),x=-560,y=200,w=820,r=-5,t0=-9),dict(im=AF_,x=300,y=0,w=1040,r=1.6,t0=w('grow2','twenty')-r2-.1,frm=(700,0),clip=.88)],((0,0,.96,0),(10,0,1.06,.5)),lambda f,M,t,T:typed(f,'“COVERED UP”' if 0 else 'HIS CLAIM: A COVER-UP',W/2,985,64,T,w('grow2','governments')-.1,24,anchor='c',box=True) if T>w('grow2','governments')-.1 else None,'Card made for this film')
e1=ST('end1')-.15
def two(f,t,T,u):
    typed(f,'SCARED FOR THEIR JOBS?',W/2,470,84,T,w('grow3','scared')-.15,26,'cond',anchor='c',box=True); typed(f,'OR DID THE STORY GROW?',W/2,620,84,T,w('grow3','story')-.25,26,'cond',anchor='c',box=True,col=(120,214,240))
full(r3,e1,'path',(.5,.55,1.0),(.5,.45,1.14),24,PT,two,dk=.5)
ea=w('end1','and')-.1; eb=w('end1','The')-.1; ec=w('end1','And')-.1; ed=w('end1','The',1)-.1; ee=w('end1','And',1)-.1; en=ST('end2')-.2
full(e1,ea,'track',(.5,.5,1.05),(.5,.55,1.2),30,CH)
full(ea,eb,'sculpt',(.5,.5,1.0),(.52,.48,1.16),24,'Trail sculpture in 2025. Photo: Sandy Gerrard, CC BY-SA 2.0')
full(eb,ec,'gate',(.5,.5,1.18),(.5,.5,1.05),24,GT)
full(ec,ed,'light',(.45,.45,1.1),(.47,.48,1.0),18,LT)
def yr(s,T0): return lambda f,t,T,u: typed(f,s,92,150,84,T,T0,14,'cond',box=True,col=RD)
full(ec,ed,'aerial',(.5,.5,1.0),(.5,.5,1.2),18,'Orford Ness in 2007. '+BL) if 0 else None
full(ed,ee,'aerial',(.5,.5,1.0),(.56,.5,1.18),18,'Orford Ness in 2007. '+BL,yr('SHUT OFF: 2013',w('end1','off')-.2))
full(ee,en,'dism',(.5,.5,1.0),(.5,.45,1.12),16,'July 24, 2020. '+BL,yr('TORN DOWN: 2020',w('end1','twenty',2)-.2))
e2=w('end2','The')-.1; e3=ST('end3')-.3
sketch(en,e2,'beam',0,.84)
full(e2,e3,'gone',(.5,.5,1.0),(.5,.55,1.22),14,'Where the lighthouse stood, August 5, 2020. '+BL)
cl=EN('end3')
def end(u,t,T):
    off=1-ss(TOTAL-1.0,TOTAL-.9,T); it=[dict(im=pr('winter',1900),x=0,y=0,w=2000,r=-3),dict(im=src('memo'),x=-560,y=330,w=900,r=7),dict(im=pr('light',620),x=640,y=-190,w=620,r=6,clip=.5)]
    f,_=table(it,((0,0,1.08,0),(0,-10,.98,-1.5)),u,t+9); f=tint(cv2.GaussianBlur(f,(0,0),2),.36*off); Ts=w('end3','This')-.15
    if off>.5:
        if T<Ts: typed(f,'WHAT WAS IN THOSE TREES?',W/2,560,96,T,w('end3','what')-.1,24,'cond',anchor='c')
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
