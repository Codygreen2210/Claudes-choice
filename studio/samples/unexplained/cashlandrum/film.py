import sys,subprocess; sys.path.insert(0,'/root/vt/doc5/tools'); from eng import *; from eng import _sk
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
FM='Farm Road 3126, Polk County, Texas. A road like it. Photo: TBKS1, CC BY 4.0'; HW='Highway 1276, Polk County, Texas. A road like it. Photo: William L. Farr, CC BY-SA 4.0'; CR='1980 Oldsmobile Cutlass. Same kind of car, not hers. Photo: Mr.choppers, CC BY-SA 3.0'
HV='A Chinook in 1984. Photo: U.S. Department of Defense'; CF='Army Chinooks, 2020. Photo: U.S. Army, Spc. Mathew Pous'; CT='Federal courthouse, Houston. Photo: Carol M. Highsmith, Library of Congress'; MM='Army inspector general memo, 1982'; TWR='Senator John Tower. Photo: U.S. Department of Defense'; BN='Senator Lloyd Bentsen. Photo: U.S. Senate'
WR='An old hospital ward, not the real one. City of Minneapolis Archives, CC BY 2.0'; MT='A radiation meter. Photo: Roger469'; CM='Cards made for this film'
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
        if lab: sklabel(f)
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
BETTY=who('THE DRIVER','BETTY CASH','51. Owns a little diner',41,900,450); VICK=who('HER FRIEND','VICKIE LANDRUM','57',42,900,450); COLB=who("VICKIE'S GRANDSON",'COLBY','Just a little boy',43,900,450); SCH=who('THE MAN ON THE CASE','JOHN SCHUESSLER','Worked on the space program',44,980,450); SAR=who('THE ARMY OFFICER','COL. SARRAN','Ran the Army inquiry',45,900,450); WALK=who('DAYTON POLICE','LAMAR WALKER','Out driving with his wife',46,900,450); KLA=who('THE DOUBTER','PHILIP KLASS','Wrote books about UFO cases',47,960,450)
SUIT=card((('HOUSTON, TEXAS   1984',44,(70,66,150)),('CASH and LANDRUM',84,INK,'cond'),('against',46,INK,'mark'),('THE UNITED STATES OF AMERICA',62,INK,'cond')),1120,560,48,top=140)
# ================= cold open: the drawn night
t2=ST('cold2')-.12
def st0(f,t,T):
    if T>w('cold1','And')-.5: return
    typed(f,'DECEMBER 29, 1980',92,170,96,T,.7,16,'cond',box=True,col=RD); typed(f,'9 PM.  NEAR HUFFMAN, TEXAS',92,250,50,T,1.9,26,box=True)
sm(0,t2,'drive',[(0,.2),(t2,.2+t2)],st0)
c3=ST('cold3')-.12; fr=w('cold2','fire')-.15
def dia(f,t,T):
    if w('cold2','big')-.15<T<fr: typed(f,'AS BIG AS A WATER TOWER',92,960,66,T,w('cold2','big')-.1,26,'cond',box=True)
sm(t2,c3,'hang',[(t2,2.9),(fr,5.1),(c3,5.1+c3-fr)],dia)
c3b=w('cold3','And')-.12
def ct0(f,t,T):
    T0=w('cold3','twenty')-.5
    if T>T0: text(f,str(int(np.clip((T-T0)/.75,0,1)*22)+1),1700,250,230,'cond',CREAM,1,'c',shadow=True); text(f,'HELICOPTERS',1700,320,46,'cond',CREAM,1,'c',2)
sm(c3,c3b,'swarm',[(c3,1.2),(c3b,1.2+(c3b-c3)*1.35)],ct0)
c4=ST('cold4')-.12; sm(c3b,c4,'bed',[(c3b,.3),(c4,.3+c4-c3b)])
c4b=w('cold4','They')-.12; te=EN('cold4')+.35
full(c4,c4b,'court',(.5,.5,1.0),(.52,.52,1.15),18,CT)
def usd(f,M,t,T): typed(f,'$20,000,000',W/2,985,130,T,w('cold4','twenty')-.1,18,'cond',anchor='c',box=True,col=YL)
desk_(c4b,te,[dict(im=PP('court',1200),x=-160,y=-20,w=1600,r=-3,t0=-9),dict(im=SUIT,x=60,y=-20,w=1080,r=1.6,t0=.1,frm=(0,600),clip=.86)],((0,0,1.0,0),(10,20,1.07,.4)),usd,CM)
b0=te+3.05; g1=ST('road1')-.12
def title(u,t,T):
    on=ss(.30,.37,t)*(1-.7*(.50<t<.57)); it=[dict(im=PP('p_hang',1900),x=0,y=0,w=2000,r=-3),dict(im=PP('memo',700),x=-700,y=120,w=560,r=8),dict(im=PP('p_chin',700),x=640,y=-190,w=700,r=6,clip=.5)]
    f,_=table(it,((0,0,.98,-1.5),(0,-10,1.08,0)),u,t+9); f=cv2.GaussianBlur(f,(0,0),3); f=tint(f,.05+.40*on); a=1 if t>.36 else 0; j=1+.10*(1-out((t-.36)/.35)); text(f,'STILL UNEXPLAINED',W/2,500,int(196*j),'cond',(236,242,246),a,'c',track=6)
    if t>.9: w_=1040*out((t-.9)/.4); cv2.rectangle(f,(int(W/2-w_/2),560),(int(W/2+w_/2),566),RED,-1)
    typed(f,'CASE 4:  THE UFO THAT WENT TO COURT',W/2,660,54,t,.75,40,anchor='c'); return f
SH.append((te,b0,title))
BW,BH=4600,2500
CL=[(600,560,'THE ROAD',[('fm',-340,-170,460,-5),('car',370,-140,440,4),('hwy',-250,340,440,3)]),(1700,480,'THE DIAMOND',[('p_hang',-360,-150,500,4),('p_inside',380,-140,460,-4),('p_handle',300,330,440,5)]),(2850,600,'THE HELICOPTERS',[('p_swarm',-380,-150,460,-5),('hover',380,-170,460,5),('p_chin',-280,330,440,3)]),(4000,560,'THE SICKNESS',[('p_bed',-340,-170,480,-5),('p_brush',340,-200,440,4),('ward',300,330,400,-3)]),(4000,1800,'THE ARMY',[('memo',-390,-100,330,-4),('p_twelve',370,-170,480,5),('form',330,330,420,-3)]),(2850,1760,'THE COURT',[('court',-370,-150,470,-4),('towr',390,-170,430,4)]),(1700,1700,'THE DOUBTS',[('meter',-380,-160,450,-4),('p_drive',390,-170,470,5)]),(600,1760,"WHAT'S LEFT",[('p_empty',-370,-160,480,-4),('p_betty',390,-170,460,5),('p_leave',-280,340,440,3)])]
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
S0=2350.; LL=lambda lo,la:((lo+95.80)*S0*.866+60,(30.45-la)*S0+60)
GEO=json.load(open(B+'geo/map.json')); HOU=(-95.37,29.76); NCY=(-95.211,30.155); HUF=(-95.086,30.027); DAY=(-94.885,30.047); SITE=(-95.113,30.098)
F1485=[NCY,(-95.18,30.149),(-95.145,30.130),SITE,(-95.093,30.070),HUF]; HOMEW=F1485+[(-95.03,30.035),(-94.95,30.043),DAY]
@functools.lru_cache(None)
def smap():
    h,w_=2300,2500; im=paper(w_,h,8,(150,168,172)).copy(); n=fbm(h,w_,((40,40,1),(120,120,1.2)),21); im=np.clip(im*(.82+.05*n[...,None]),0,255).astype(np.uint8); pt=lambda L_:np.round(np.float32([LL(*p) for p in L_])*8).astype(np.int32)
    land=np.zeros((h,w_),np.uint8); [cv2.fillPoly(land,[pt(q)],255,16,3) for q in GEO['land']]; [cv2.fillPoly(land,[pt(q)],0,16,3) for q in GEO['lakes']]
    sea=255-land; wv=(np.sin(np.arange(h)[:,None]/7.+n*1.2)*5).astype(np.float32); blend(im,0,0,np.clip(np.float32([128,112,92])+wv[...,None],0,255).astype(np.uint8),cv2.convertScaleAbs(sea,alpha=.92)); e=cv2.morphologyEx(land,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)); blend(im,0,0,(54,48,46),e)
    g=np.random.default_rng(4)
    for _ in range(1500):
        x,y=int(g.uniform(300,2300)),int(g.uniform(60,1400)); la=30.45-(y-60)/S0; 
        if land[y,x]>200 and g.random()<np.clip((la-29.85)*2.6,0,1): cv2.polylines(im,[np.int32([[x-7,y+8],[x,y-11],[x+7,y+8]])],False,(70,92,74),2,16)
    [cv2.polylines(im,[pt(smooth(r))],False,(128,112,92),9,16,3) for r in GEO['riv']]
    for r,c,q in((F1485,(60,66,72),13),(F1485,(150,176,190),7)): cv2.polylines(im,[pt(smooth(r))],False,c,q,16,3)
    x,y=LL(-94.95,29.62); text(im,'GALVESTON BAY',x,y,46,'condl',(70,56,40),.8,'c',6,False); x,y=LL(-94.72,30.30); text(im,'TEXAS',x,y,80,'condl',(96,84,72),.7,'c',14,False); return im
def lb(f,p,s,sz,dx,dy,an='l',c=(30,28,150),a=1.): text(f,s,p[0]+dx,p[1]+dy,sz,'cond',c,a,an,shadow=False)
MP='Map drawn for this film. Coast and rivers: Natural Earth. Roads and the spot are approximate'
def town(f,g,p,s,an='l',c=(40,36,36),sz=44): q=g(*p); cv2.circle(f,(int(q[0]),int(q[1])),10,c,-1,16); lb(f,q,s,sz,18 if an=='l' else -18,14,an,c)
# ================= 1 the road
r1b=w('road1','This',1)-.12; r2=ST('road2')-.12
def ln2(f,t,T,u):
    for s,wd,y in(('TWO LANES','Two',200),('PINES ON BOTH SIDES','pine',300),('NO STREET LIGHTS','no',400)): typed(f,s,92,y,66,T,w('road1',wd)-.1,28,'cond',box=True)
full(g1,r1b,'fm',(.45,.5,1.0),(.52,.5,1.16),30,FM,ln2)
def m1(f,g,t,T,z):
    town(f,g,HOU,'HOUSTON','l',sz=54); town(f,g,NCY,'NEW CANEY','r'); town(f,g,DAY,'DAYTON')
    if T>w('road1','fourteen')-.2: q=g(-95.16,30.137); lb(f,q,'FARM ROAD 1485',46,30,-34,'l',(30,28,150))
    if T>w('road1','Huffman')-.2: town(f,g,HUF,'HUFFMAN','l',(30,28,150),50)
    if T>w('road1','outside')-.2: q=g(*SITE); ring(f,IDM,q[0],q[1],46,46,(T-w('road1','outside')+.2)/.5)
mshot(r1b,r2,(-95.22,29.92,.80),(-95.12,30.04,1.55),m1)
r2b=w('road2','Next')-.12; r3=ST('road3')-.12
desk_(r2,r3,[dict(im=PP('car',900),x=-420,y=-210,w=720,r=-4,t0=-9),dict(im=BETTY,x=360,y=-190,w=800,r=2.4,t0=w('road2','Betty')-r2-.25,frm=(600,0),clip=.86),dict(im=VICK,x=-360,y=230,w=800,r=-2,t0=w('road2','Vickie')-r2-.25,frm=(-600,100),clip=.86),dict(im=COLB,x=480,y=250,w=700,r=2,t0=w('road2',"Vickie's")-r2-.1,frm=(600,100),clip=.86)],((0,0,.92,0),(0,10,.99,.4)),cr=CR)
r3a=w('road3','Now')-.12; r3b=w('road3','in')-.12; r3c=w('road3',"It's")-.12; b1=EN('road3')+.35
full(r3,r3a,'hwy',(.5,.55,1.05),(.5,.5,1.22),30,HW,dk=.42)
def m2(f,g,t,T,z):
    town(f,g,NCY,'NEW CANEY','r'); town(f,g,HUF,'HUFFMAN','r'); 
    if T>w('road3','Dayton')-.35: town(f,g,DAY,'DAYTON','l',(30,28,150),54)
    P=np.float32([g(*p) for p in smooth(HOMEW)]); stroke(f,along(P,out((T-r3a-.1)/1.5)),RED,8)
mshot(r3a,r3b,(-95.05,30.09,1.25),(-95.03,30.08,1.4),m2)
full(r3b,r3c,'car',(.45,.5,1.0),(.55,.52,1.14),20,CR)
def deg(f,t,T): typed(f,'40°F OUTSIDE',92,190,90,T,w('road3','forty')-.1,18,'cond',box=True)
sm(r3c,b1,'drive',[(r3c,2.0),(b1,2.0+b1-r3c)],deg)
f1=ST('fire1')-.12; boardshot(b1,f1,1)
# ================= 2 the diamond
f1b=w('fire1','But')-.12; f1c=w('fire1','there')-.25; f2=ST('fire2')-.12
sm(f1,f1c,'drive',[(f1,3.6),(f1c,3.6+(f1c-f1))],lambda f,t,T:typed(f,'A PLANE?',92,190,96,T,w('fire1','plane')-.1,16,'cond',box=True) if T<f1b else None)
hb=w('fire2','brakes')+.05; go=w('fire2','get')-.2; f3=ST('fire3')-.12
sm(f1c,f2,'brake',[(f1c,.2),(f2,.2+(f2-f1c)*.80)],big_('AS HIGH AS THE TREE TOPS','high','fire1',c=CREAM))
BB=.2+(f2-f1c)*.80; sm(f2,f3,'brake',[(f2,BB),(hb,6.55),(go,7.35),(f3,7.35+(f3-go)*1.25)])
f3m=w('fire3','Dull')-.12; f3e=w('fire3','And')-.12; f4=ST('fire4')-.12; f3w=w('fire3','fire')+.1
sm(f3,f3m,'hang',[(f3,.0),(f3m,f3m-f3)],big_('A DIAMOND','diamond','fire3',sz=90,c=YL))
sm(f3m,f3e,'close',[(f3m,3.05),(f3w,5.1),(f3e,5.1+f3e-f3w)],lambda f,t,T:typed(f,'DULL METAL, LIKE ALUMINUM',92,960,62,T,w('fire3','Dull')-.05,28,'cond',box=True) if T<f3w-.4 else None)
up=w('fire3','it',2)-.05; qt=w('fire3','quit')-.1
def upd(f,t,T):
    if up-.1<T<qt-.5: typed(f,'FIRE: IT GOES UP',92,200,72,T,up-.1,26,'cond',box=True); arrow(f,(1190,330),(1190,130),(T-up)/.4,YL,8,.0)
    if T>qt: typed(f,'NO FIRE: IT SINKS',92,200,72,T,qt,26,'cond',box=True); arrow(f,(1190,130),(1190,330),(T-qt-.1)/.5,YL,8,.0)
sm(f3e,f4,'hang',[(f3e,9.3-(up-f3e)),(up,9.3),(qt,9.3+min(1.75,qt-up)),(f4,9.3+1.75+(f4-qt)*1.0)],upd)
f5=ST('fire5')-.12; f4j=w('fire4',"that's")-.1
def jes(f,t,T): quote(f,['“That’s Jesus.','He won’t hurt us.”'],1500,820,64,T,f4j,18)
sm(f4,f5,'inside',[(f4,.1),(f5,.1+f5-f4)],jes)
f5b=w('fire5','the')-.12; f5c=w('fire5','Vickie')-.12; b2=EN('fire5')+.35; hot=w('fire5','hot')-.1; grab=w('fire5','grab')
sm(f5,f5b,'betty',[(f5,.0),(f5b,f5b-f5)])
sm(f5b,f5c,'handle',[(f5b,1.55-(hot-f5b)*1.0 if hot-f5b<1.5 else .05),(hot,1.55),(w('fire5','leather')-.1,2.7),(grab+.1,5.0),(f5c,6.4)])
lf=w('fire5','left')-.25
sm(f5c,b2,'dash',[(f5c,.0),(w('fire5','hand')+.1,1.05),(lf,4.15),(b2,4.15+b2-lf)])
h1=ST('helo1')-.12; boardshot(b2,h1,2)
# ================= 3 the helicopters
h2=ST('helo2')-.12; hc=w('helo1','come')-.15
sm(h1,h2,'swarm',[(h1,.0),(hc,1.5),(h2,1.5+(h2-hc)*1.0)])
h2b=w('helo2','And')-.12; h2c=w('helo2',"It's")-.12; h3=ST('helo3')-.12
def ct23(f,t,T):
    T0=w('helo2','counts')-.1; n=int(np.clip((T-T0)/.8,0,1)*22)+1
    if T>T0: text(f,str(n),1690,270,260,'cond',CREAM,1,'c'); text(f,'BETTY’S COUNT',1690,345,46,'cond',CREAM,1,'c',2)
sm(h2,h2b,'swarm',[(h2,1.5+(h2-hc)),(h2b,1.5+(h2-hc)+h2b-h2)],ct23)
def chl(f,t,T): typed(f,'2 ROTORS',92,190,84,T,w('helo2','two')-.1,18,'cond',box=True); typed(f,'CHINOOK',92,300,84,T,w('helo2','Chinook')-.1,18,'cond',box=True,col=YL)
sm(h2b,h2c,'chin',[(h2b,3.2),(h2c,3.2+h2c-h2b)],chl)
def ft(f,t,T,u): typed(f,'ALMOST 100 FEET, WITH THE BLADES TURNING',W/2,960,66,T,w('helo2','almost')-.1,30,'cond',anchor='c',box=True)
full(h2c,h3,'hover',(.46,.45,1.0),(.42,.36,1.25),16,HV,ft)
h3b=w('helo3','And')-.12; b3=EN('helo3')+.35
def tw(f,t,T): typed(f,'ABOUT 20 MINUTES',92,960,72,T,w('helo3','twenty')-.15,24,'cond',box=True)
sm(h3,h3b,'leave',[(h3,.0),(w('helo3','From'),4.6),(h3b,9.6)],tw)
sm(h3b,b3,'empty',[(h3b,.0),(b3,b3-h3b)])
s1=ST('sick1')-.12; boardshot(b3,s1,3)
# ================= 4 the sickness
s1b=w('sick1','Their')-.12; s1c=w('sick1','And',1)-.12; s2=ST('sick2')-.12
sm(s1,s1b,'empty',[(s1,2.2),(s1b,2.2+s1b-s1)])
desk_(s1b,s1c,[dict(im=PP('p_empty',1200),x=0,y=0,w=1700,r=-2,t0=-9),dict(im=TED('RED SKIN','like a bad sunburn',61),x=-500,y=-150,w=720,r=-4,t0=w('sick1','red')-s1b-.25,frm=(-600,0),pin=1),dict(im=TED('BURNING EYES','all three of them',62),x=120,y=60,w=720,r=2,t0=w('sick1','eyes')-s1b-.25,frm=(0,600),pin=1),dict(im=TED('THROWING UP','that same night',63),x=560,y=-190,w=720,r=4,t0=w('sick1','throwing')-s1b-.25,frm=(600,0),pin=1)],((0,0,.94,0),(0,0,1.02,.4)),cr=CM)
sm(s1c,s2,'betty',[(s1c,8.4),(s2,8.4+s2-s1c)])
s2b=w('sick2','And')-.12; s2c=w('sick2','The')-.12; s3=ST('sick3')-.12
sm(s2,s2b,'bed',[(s2,2.6),(s2b,2.6+s2b-s2)])
full(s2b,s2c,'ward',(.5,.5,1.0),(.5,.5,1.25),24,WR,big_('A HOUSTON HOSPITAL','Houston','sick2'))
def hosp(f,M,t,T):
    A=M[1]
    if A is None: return
    for i,(s,wd,k) in enumerate((('FIRST TIME: ABOUT 2 WEEKS','stays',0),('HOME','home',0),('RIGHT BACK IN','right',0))): p=at(A,110,205+130*i); typed(f,s,p[0],p[1],72,T,w('sick2',wd,k)-.15,26,'cond',INKR if i==2 else INK,shadow=False)
HC=card((('BETTY CASH   JANUARY 1981',50,(70,66,150)),),1150,560,64,top=72)
desk_(s2c,s3,[dict(im=PP('ward',900),x=-420,y=-60,w=900,r=-4,t0=-9),dict(im=HC,x=240,y=40,w=1120,r=1.5,t0=.05,frm=(700,0),clip=.86)],((0,0,1,0),(10,0,1.06,.4)),hosp,CM)
s4=ST('sick4')-.12; sm(s3,s4,'brush',[(s3,.6),(s4,.6+(s4-s3)*1.35)])
s4b=w('sick4','He',1)-.12; b4=EN('sick4')+.35
desk_(s4,s4b,[dict(im=PP('p_bed',1200),x=-140,y=-20,w=1600,r=-3,t0=-9),dict(im=SCH,x=170,y=80,w=1120,r=1.6,t0=w('sick4','John')-s4-.3,frm=(600,60),clip=.86)],((0,0,1,0),(10,0,1.07,.4)),cr=CM)
full(s4b,b4,'meter',(.5,.48,1.0),(.56,.36,1.35),18,MT,big_('IT LOOKED LIKE RADIATION','looked','sick4',k=1))
a1=ST('army1')-.12; boardshot(b4,a1,4)
# ================= 5 the army
a1b=w('army1','And')-.12; a1c=w('army1','In')-.12; a1d=w('army1','And',1)-.12; a2=ST('army2')-.12
desk_(a1,a1c,[dict(im=PP('bent',800),x=-420,y=0,w=640,r=-4,t0=w('army1','their')-a1-.3,frm=(-600,0),pin=1),dict(im=PP('towr',900),x=400,y=10,w=860,r=3,t0=w('army1','senators')-a1,frm=(600,0),pin=1)],((0,0,.92,0),(0,0,1.0,.3)),lambda f,M,t,T:typed(f,'TEXAS SENATORS BENTSEN AND TOWER',W/2,1000,62,T,w('army1','senators')+.2,30,'cond',anchor='c',box=True),'Photos: U.S. Senate, U.S. Department of Defense')
BAS=card((('AUGUST 17, 1981',54,(70,66,150)),('BERGSTROM AIR FORCE BASE',76,INK,'cond'),('Austin, Texas',56,INK,'mark'),('Their story, on tape',56,INK,'mark')),1160,600,65,top=150)
def reel(f,M,t,T):          # tape reels turning on the card
    q=desk()[300:760,300:930]; blend(f,1268,238,(8,8,10),np.full((480,640),110,np.uint8)); f[230:690,1270:1900]=cv2.convertScaleAbs(q,alpha=1.5,beta=12); cv2.rectangle(f,(1290,250),(1880,670),(44,48,52),-1); cv2.rectangle(f,(1290,250),(1880,670),(110,116,120),3,16); [cv2.rectangle(f,(1330+92*j,600),(1400+92*j,642),(150,156,160) if j!=2 else (60,60,190),-1,16) for j in range(6)]
    for k,(x,y) in enumerate(((1440,430),(1730,430))):
        r=128; cv2.circle(f,(x+5,y+8),r,(12,14,16),-1,16); cv2.circle(f,(x,y),r,(66,72,78),-1,16); cv2.circle(f,(x,y),r,(150,158,162),4,16); cv2.circle(f,(x,y),int(100-26*k+6*t*(1 if k else -1)*.3),(30,36,52),-1,16); cv2.circle(f,(x,y),34,(180,188,192),-1,16)
        for j in range(3): a=t*2.2+j*2.094; cv2.line(f,(x,y),(int(x+31*math.cos(a)),int(y+31*math.sin(a))),(40,44,48),9,16)
    cv2.line(f,(1440,560),(1730,560),(30,36,52),6,16)
def tapes(f,M,t,T): reel(f,M,t,T)
desk_(a1c,a1d,[dict(im=BAS,x=-250,y=60,w=1060,r=-1.4,t0=.05,frm=(-600,0),clip=.5)],((0,0,1,0),(0,0,1.03,.2)),tapes,CM)
def law(f,M,t,T): stamp(f,'GET A LAWYER',W/2,560,190,T,w('army1','get')-.02,-7)
desk_(a1d,a2,[dict(im=BAS,x=0,y=0,w=1240,r=-1.4,t0=-9,clip=.5)],((0,0,1,0),(0,0,1.05,.3)),law,CM)
a2b=w('army2','It')-.12; a2c=w('army2','So')-.12; a3=ST('army3')-.12; a4=ST('army4')-.12
doc(a2,a2b,'memo',1500,[(a2,(480,420,.62)),(a2b,(470,250,1.05))],[('h',30,212,872,26,w('army2','own')-.1),('h',30,236,690,26,w('army2','own')+.35)],MM)
doc(a2b,a2c,'memo',1500,[(a2b,(470,300,1.05)),(a2b+1.2,(450,400,1.22))],[('h',566,362,862,24,w('army2','three')-.2),('h',30,382,862,24,w('army2','clearly')-.2),('o',505,384,66,17,w('army2','twenty')-.1)],MM)
doc(a2c,a3,'memo',1500,[(a2c,(450,640,1.2)),(a2c+1.2,(450,690,1.24))],[('h',395,638,868,24,w('army2','called')-.2),('h',20,660,868,24,w('army2','checked')-.2)],MM)
doc(a3,a4,'memo',1500,[(a3,(450,1040,1.2)),(a3+1.0,(470,1098,1.36))],[('h',488,1088,842,24,w('army3','All')-.15),('h',14,1110,590,24,w('army3','reports')+.2)],MM,extra=lambda f,A,t,T:stamp(f,'NEGATIVE',1330,330,170,T,w('army3','negative')-.02,-8))
a4b=w('army4','And')-.12; a4c=w('army4','He')-.12; a4d=w('army4','The')-.12; a5=ST('army5')-.12
desk_(a4,a4b,[dict(im=PP('hwy',1200),x=-140,y=-20,w=1600,r=-3,t0=-9),dict(im=SAR,x=160,y=80,w=1120,r=1.6,t0=w('army4','Colonel')-a4-.3,frm=(600,60),clip=.86)],((0,0,1,0),(10,0,1.07,.4)),cr=HW)
desk_(a4b,a4c,[dict(im=SAR,x=-430,y=-60,w=820,r=-3,t0=-9,clip=.86),dict(im=WALK,x=380,y=80,w=900,r=2.4,t0=w('army4','Dayton')-a4b-.2,frm=(600,60),clip=.86)],((0,0,1,0),(0,0,1.06,-.4)),cr=CM)
def tv(f,t,T):
    T0=w('army4','twelve')-.3
    if T>T0: text(f,str(int(np.clip((T-T0)/.5,0,1)*11)+1),1690,900,230,'cond',CREAM,1,'c'); text(f,'HELICOPTERS',1690,970,46,'cond',CREAM,1,'c',2)
sm(a4c,a4d,'twelve',[(a4c,.0),(a4d,(a4d-a4c)*1.0)],tv)
sm(a4d,a5,'chin',[(a4d,4.6),(a5,4.6+a5-a4d)])
a5b=w('army5','He')-.12; b5=EN('army5')+.35
desk_(a5,b5,[dict(im=SAR,x=0,y=-190,w=760,r=-1,t0=-9,clip=.86),dict(im=TED('BELIEVABLE','the witnesses',66),x=-440,y=190,w=780,r=-3,t0=w('army5','believable')-a5-.25,frm=(-600,0),pin=1),dict(im=TED('NO HELICOPTERS','in the records',67),x=440,y=190,w=780,r=3,t0=w('army5',"couldn't")-a5-.1,frm=(600,0),pin=1)],((0,0,.96,0),(0,0,1.03,.3)),cr=CM)
k1=ST('court1')-.12; boardshot(b5,k1,5)
# ================= 6 the court
k1b=w('court1','Those')-.12; k2=ST('court2')-.12
desk_(k1,k1b,[dict(im=PP('court',1200),x=-160,y=-20,w=1600,r=-3,t0=-9),dict(im=SUIT,x=60,y=0,w=1100,r=1.6,t0=w('court1','go')-k1-.2,frm=(0,600),clip=.86)],((0,0,1.0,0),(10,20,1.06,.4)),cr=CT)
L3=lambda s,sd:card(((s,70,INK,'cond'),),700,250,sd,False,top=150,align='c')
desk_(k1b,k2,[dict(im=L3('HELICOPTERS: OURS',71),x=-560,y=-200,w=760,r=-3,t0=w('court1','ours')-k1b-.3,frm=(-600,0),pin=1),dict(im=L3('THAT THING: OURS',72),x=20,y=20,w=760,r=2,t0=w('court1','ours',1)-k1b-.3,frm=(0,600),pin=1),dict(im=L3('IT HURT US',73),x=560,y=240,w=760,r=-2,t0=w('court1','hurt')-k1b-.2,frm=(600,0),pin=1)],((0,0,.94,0),(0,10,1.0,.3)),cr=CM)
k2b=w('court2','And')-.12; k3=ST('court3')-.12
full(k2,k2b,'court',(.5,.5,1.1),(.48,.46,1.28),18,CT,lambda f,t,T,u:typed(f,'$20,000,000',W/2,620,220,T,w('court2','twenty')-.1,16,'cond',anchor='c',box=True,col=YL),dk=.45)
AG=lambda s,sd:card(((s,96,INK,'cond'),),620,300,sd,False,top=185,align='c'); 
def nope(f,M,t,T): stamp(f,'NOT OURS',W/2,560,250,T,w('court2',"don't")-.02,-7)
desk_(k2b,k3,[dict(im=AG(s,80+i),x=(-460,460,-460,460)[i],y=(-190,-170,190,210)[i],w=720,r=(-3,2,2,-3)[i],t0=w('court2',wd)-k2b-.15,frm=((-1)**(i+1)*600,0),pin=1) for i,(s,wd) in enumerate((('ARMY','Army'),('NAVY','Navy'),('AIR FORCE','Air'),('NASA','NASA')))],((0,0,.92,0),(0,0,.99,.3)),nope,CM)
k3b=w('court3','So')-.12; b6=EN('court3')+.35
def dis(f,t,T,u): typed(f,'AUGUST 1986',92,190,84,T,w('court3','August')-.05,18,'cond',box=True,col=RD); stamp(f,'THROWN OUT',W/2,600,250,T,w('court3','threw')+.1,-7)
full(k3,k3b,'court',(.5,.5,1.0),(.54,.50,1.18),18,CT,dis)
desk_(k3b,b6,[dict(im=BETTY,x=-430,y=-90,w=840,r=-3,t0=-9,clip=.86),dict(im=VICK,x=420,y=-60,w=840,r=2.4,t0=-9,clip=.86)],((0,0,1,0),(0,0,1.06,-.4)),big_('NO TRIAL.  NO JURY.','never','court3',k=1,c=YL,sz=84),CM)
d1=ST('doubt1')-.12; boardshot(b6,d1,6)
# ================= 7 the doubts
d1b=w('doubt1','A')-.12; d1c=w('doubt1','And')-.12; d1d=w('doubt1','She')-.12; d2=ST('doubt2')-.12
sm(d1,d1b,'close',[(d1,.0),(d1b,(d1b-d1)*.95)],big_("LET'S BE FAIR",'fair','doubt1',lead=.6))
CHT=card((("BETTY'S HOSPITAL RECORDS",56,(70,66,150)),('read later by a doctor',50,INK,'mark'),('NO SIGN OF',80,INK,'cond'),('SERIOUS INJURY',80,INK,'cond')),1120,600,84,top=150)
desk_(d1b,d1c,[dict(im=PP('ward',1200),x=-160,y=0,w=1700,r=-3,t0=-9),dict(im=CHT,x=130,y=30,w=1140,r=1.5,t0=w('doubt1','read')-d1b-.3,frm=(700,0),clip=.86)],((0,0,1,0),(10,0,1.06,.4)),cr=CM)
full(d1c,d1d,'meter',(.55,.40,1.1),(.60,.30,1.5),18,MT,lambda f,t,T,u:typed(f,'A DOSE THAT BIG USUALLY KILLS',W/2,960,68,T,w('doubt1','usually')-.15,30,'cond',anchor='c',box=True))
sm(d1d,d2,'bed',[(d1d,5.6),(d2,5.6+d2-d1d)],lambda f,t,T:typed(f,'SHE LIVED 18 MORE YEARS',W/2,960,72,T,w('doubt1','eighteen')-.2,26,'cond',anchor='c',box=True))
d2b=w('doubt2','It')-.12; d3=ST('doubt3')-.12
ALO=card((('THE NAME FOR IT',50,(70,66,150)),('ALOPECIA',120,INKR,'cond'),('a common kind of hair loss',54,INK,'mark')),1060,520,85,top=140)
sm(d2,w('doubt2',"It's")-.12,'brush',[(d2,4.4),(w('doubt2',"It's")-.12,4.4+w('doubt2',"It's")-.12-d2)])
desk_(w('doubt2',"It's")-.12,d3,[dict(im=PP('p_brush',1200),x=-140,y=0,w=1650,r=-3,t0=-9),dict(im=ALO,x=130,y=40,w=1120,r=1.5,t0=.1,frm=(700,0),clip=.86)],((0,0,1,0),(10,0,1.06,.4)),cr=CM)
d3b=w('doubt3','And')-.12; d3c=w('doubt3','It')-.12; d4=ST('doubt4')-.12
full(d3,d3b,'car',(.55,.52,1.1),(.62,.50,1.3),20,CR,big_('NO RADIATION IN THE CAR','find','doubt3'))
sm(d3b,d3c,'hang',[(d3b,2.9),(d3c,2.9+d3c-d3b)],lambda f,t,T:(typed(f,'WHAT SHAPE WAS IT?',W/2,960,76,T,w('doubt3','shape')-.3,26,'cond',anchor='c',box=True),ring(f,IDM,975,290,170,235,(T-w('doubt3','shape')+.2)/.6))[0])
sm(d3c,d4,'inside',[(d3c,5.0),(d4,5.0+d4-d3c)],big_('THE BOY SAID: A DIAMOND','boy','doubt3',c=YL))
d4b=w('doubt4','But')-.12; d5=ST('doubt5')-.12
def usaf(f,t,T): quote(f,['“UNITED STATES','AIR FORCE”'],1340,800,84,T,w('doubt4','United')-.1,18)
sm(d4,d4b,'chin',[(d4,1.6),(d4b,1.6+d4b-d4)],usaf)
def afa(f,t,T,u): typed(f,'AIR FORCE: NO CHINOOKS',W/2,850,76,T,w('doubt4',"didn't")-.2,28,'cond',anchor='c',box=True); typed(f,'ARMY: YES',W/2,970,76,T,w('doubt4','Army')-.1,24,'cond',anchor='c',box=True,col=YL)
full(d4b,d5,'form',(.40,.5,1.0),(.46,.48,1.2),16,CF,afa)
d5b=w('doubt5','One')-.12; d6=ST('doubt6')-.12
sm(d5,d5b,'drive',[(d5,1.0),(d5b,1.0+d5b-d5)],big_("A PLANE'S LANDING LIGHTS?","plane's",'doubt5'))
desk_(d5b,d6,[dict(im=KLA,x=0,y=0,w=1200,r=-1.5,t0=.05,frm=(0,600),clip=.86)],((0,0,1,0),(0,0,1.08,.5)),lambda f,M,t,T:stamp(f,'HOAX',W/2+60,560,320,T,w('doubt5','hoax')-.02,-9),CM)
b7=EN('doubt6')+.35
@functools.lru_cache(None)
def tl():
    im=paper(1700,520,65).copy(); cv2.line(im,(150,300),(1550,300),(40,40,44),6); [cv2.line(im,(150+int(1400*i/6),282),(150+int(1400*i/6),318),(40,40,44),5) for i in range(7)]; text(im,'1980',150,220,92,'cond',INKR,1,'c',shadow=False); return im
def tlx(f,M,t,T):
    A=M[0]
    if A is None: return
    T0=w('doubt6','went')-.2; stroke(f,along(np.float32([at(A,150,300),at(A,1550,300)]),out((T-T0)/1.0)) if T>T0 else [at(A,150,300)]*2,RED,12)
    if T>T0+.6: p=at(A,1550,220); typed(f,'1986',p[0],p[1],92,T,T0+.6,12,'cond',INKR,anchor='c',shadow=False)
    if T>w('doubt6','lost')-.1: p=at(A,850,220); typed(f,'CASE LOST',p[0],p[1],80,T,w('doubt6','lost')-.1,22,'cond',INK,anchor='c',shadow=False)
    if T>w('doubt6','never')-.1: p=at(A,850,440); typed(f,'MONEY WON: $0',p[0],p[1],92,T,w('doubt6','never')-.1,18,'cond',INKR,anchor='c',shadow=False)
desk_(d6,b7,[dict(im=tl(),x=0,y=0,w=1640,r=-.8,t0=0,frm=(0,500),clip=.5)],((0,0,.98,0),(0,0,1.06,.4)),tlx,CM)
e1=ST('end1')-.12; boardshot(b7,e1,7)
# ================= 8 what's left
e1a=w('end1','A')-.12; e1b=w('end1','And')-.12; e2=ST('end2')-.12
desk_(e1,e1a,[dict(im=BETTY,x=-470,y=-150,w=700,r=-3,t0=w('end1','Three')-e1-.2,frm=(-600,0),clip=.86),dict(im=VICK,x=420,y=-170,w=700,r=3,t0=w('end1','Three')-e1+.1,frm=(600,0),clip=.86),dict(im=COLB,x=-20,y=220,w=700,r=-1,t0=w('end1','Three')-e1+.4,frm=(0,600),clip=.86)],((0,0,.94,0),(0,0,1.0,.3)),cr=CM)
sm(e1a,e1b,'twelve',[(e1a,3.4),(e1b,3.4+e1b-e1a)])
doc(e1b,e2,'memo',1500,[(e1b,(470,1060,1.2)),(e2,(470,1098,1.32))],[('h',488,1088,842,24,-1),('h',14,1110,590,24,-1)],MM)
e2b=w('end2','And')-.12; e2c=w('end2','Eighteen')-.12; e3=ST('end3')-.25
DIED=who('THE DRIVER','BETTY CASH','Died in 1998, at 69',41,900,450)
desk_(e2,e2b,[dict(im=PP('p_betty',1300),x=-260,y=-20,w=1500,r=-3,t0=-9),dict(im=DIED,x=480,y=200,w=820,r=1.6,t0=.15,frm=(600,60),clip=.86)],((0,0,1,0),(10,10,1.07,.4)),cr=CM)
@functools.lru_cache(None)
def cal():
    im=paper(820,900,90,(222,232,236)).copy(); cv2.rectangle(im,(0,0),(820,190),(44,40,176),-1); text(im,'DECEMBER',410,140,130,'cond',(236,242,246),1,'c',shadow=False); text(im,'29',410,700,560,'cond',INK,1,'c',shadow=False); return im
def yrs(f,M,t,T): typed(f,'1980',400,600,190,T,w('end2','twenty')+.1,12,'cond',CREAM,anchor='c',box=True); typed(f,'1998',1520,600,190,T,w('end2','twenty')+.6,12,'cond',YL,anchor='c',box=True)
desk_(e2b,e2c,[dict(im=cal(),x=0,y=0,w=640,r=-1.5,t0=w('end2','December')-e2b-.3,frm=(0,-600),pin=1)],((0,0,1,0),(0,0,1.05,.3)),yrs,CM)
sm(e2c,e3,'empty',[(e2c,8.6),(e3,8.6+e3-e2c)])
def end(u,t,T):
    off=1-ss(TOTAL-1.0,TOTAL-.9,T); it=[dict(im=PP('p_hang',1900),x=0,y=0,w=2000,r=-3),dict(im=PP('memo',700),x=-700,y=120,w=560,r=8),dict(im=PP('p_chin',700),x=640,y=-190,w=700,r=6,clip=.5)]
    f,_=table(it,((0,0,1.08,0),(0,-10,.98,-1.5)),u,t+9); f=tint(cv2.GaussianBlur(f,(0,0),2),.38*off); Ts=w('end3','This')-.15
    if off>.5:
        if T<Ts: typed(f,'WHAT DO YOU THINK THEY SAW?',W/2,560,96,T,w('end3','what')-.1,24,'cond',anchor='c')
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
