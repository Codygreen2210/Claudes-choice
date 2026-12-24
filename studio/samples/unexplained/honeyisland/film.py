import sys,subprocess; sys.path.insert(0,'/root/vt/doc4/tools'); from eng import *; from eng import _sk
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
HS='Honey Island Swamp, 2018. Photo: M. Gaylard, CC BY 2.0'; PM='Honey Island Swamp. Photo: Paul Mannix, CC BY-SA 2.0'; CD='Honey Island. Photo: Cory Doctorow, CC BY-SA 2.0'; JP='Honey Island Swamp. Photo: John Perry, CC BY-SA 2.0'; TP='Honey Island Swamp, 2024. Photo: Tioga Pass, CC0'
TW='Control tower in Memphis, 1962. Not Ford and Mills. Photo: Zeamays, CC BY-SA 3.0'; RL='Same kind of film, not the real roll. Photo: Uwe Aranas, CC BY-SA 3.0'; M9='A home movie camera from 1969, not his. Photo: Patafisik, CC BY-SA 4.0'; MU='Abita Springs, Louisiana, 2009. Photo: Infrogmation, CC BY-SA 3.0'; BE='Black bear. Photo: U.S. Fish and Wildlife Service'
CM='Cards made for this film'; DR='Drawn for this film from the written reports, not the real casts'
from foot import prof as fprof
YL=(120,214,240); GRN=(120,200,130); INKR=(40,36,180)
def tmap(P):
    def f(T):
        if T<=P[0][0]: return P[0][1]
        for (a,x),(b,y) in zip(P,P[1:]):
            if T<=b: return x+(y-x)*(T-a)/(b-a)
        return P[-1][1]
    return f
def sm(a,b,s,P,extra=None,lab=True):          # painted scene played through a time map
    m=tmap(P)
    def fn(u,t,T):
        f=sk(s,m(T))
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        if lab: sklabel(f)
        return f
    fn.__qualname__='sketch_'+s; SH.append((a,b,fn))
def pin(f,p,z): x,y=int(p[0]),int(p[1]); r=int(15*z); cv2.circle(f,(x+int(6*z),y+int(9*z)),r,(10,12,14),-1,16); cv2.circle(f,(x,y),r,(40,40,190),-1,16); cv2.circle(f,(x-int(5*z),y-int(5*z)),max(2,int(5*z)),(150,150,240),-1,16)
IDM=np.float32([[1,0,0],[0,1,0]])
def who(l1,l2,l3,seed,w_=900,h=470): return card(((l1,44,(70,66,150)),(l2,80 if len(l2)<16 else 66),(l3,46)),w_,h,seed)
FORD=who('THE HUNTER','HARLAN FORD','Air traffic controller',41,860,450); MILLS=who('HIS HUNTING BUDDY','BILLY MILLS','Air traffic controller',42,860,450); HART=who('IN CAMP THAT NIGHT','JIM HARTSOG','Fighter pilot, World War II',43,900,450); NICK=who('THE SKEPTIC','JOE NICKELL','Investigator and writer',44,860,450); MART=who("FORD'S FRIEND",'ED MARTEN','TV man',45,860,450); COLE=who('THE MONSTER HUNTER','LOREN COLEMAN','Writes about mystery animals',46,960,450); GUID=who('THE SWAMP GUIDE','ROBBIE CHARBONNET','About 45 years out here',47,1000,450)
# --- the foot, from the same outline the painted scenes use
@functools.lru_cache(None)
def footmask(n=900,mir=False):
    U,V_=np.meshgrid(np.linspace(-.150,.150,int(n*.88)),np.linspace(.180,-.160,n)); p,d=fprof(-U if mir else U,V_); return p.astype(np.float32),d.astype(np.float32)
@functools.lru_cache(None)
def castim(sd=1,mir=False,bg=(150,168,172)):
    p,d=footmask(900,mir); h,w=p.shape; im=paper(w,h,60+sd,(178,196,204)).astype(np.float32); al=1/(1+np.exp((d-.006)*1200)); hg=cv2.GaussianBlur(p*26+al*20,(0,0),5)+fbm(h,w,((5,5,1),(16,16,1.4)),70+sd)*.9*al; gx,gy=cv2.Sobel(hg,5,1,0,ksize=3)/8,cv2.Sobel(hg,5,0,1,ksize=3)/8; sh=np.clip(.70-.16*gx-.16*gy,.18,1.12); pl=np.float32([206,226,232])*sh[...,None]
    s=cv2.GaussianBlur(np.roll(al,(16,13),(0,1)),(0,0),14)[...,None]; im=im*(1-.62*s); im=im*(1-al[...,None])+pl*al[...,None]; return np.clip(im,0,255).astype(np.uint8)
@functools.lru_cache(None)
def footline(mir=False,n=900):
    """ink outline of the track on squared paper"""
    p,d=footmask(n,mir); h,w=p.shape; im=paper(w,h,81,(196,214,222)).astype(np.float32); 
    for v in range(0,w,45): im[:,v:v+1]*=.90
    for v in range(0,h,45): im[v:v+1]*=.90
    o=np.exp(-((d)/.0011)**2)[...,None]; ins=1/(1+np.exp(d*900))[...,None]; im=im*(1-.16*ins); im=im*(1-.9*o)+np.float32([44,40,40])*.9*o; return np.clip(im,0,255).astype(np.uint8)
def dark_on(n,p,q,cr,ex,dk=.62): 
    return lambda a,b: full(a,b,n,p,q,20,cr,ex,dk=dk)
PP=lambda n,w_:pr(n,w_,.028)
# ================= cold open
t1=w('cold1','They')-.12
def st0(f,t,T): typed(f,'1963',92,170,120,T,.75,9,'cond',box=True,col=RD); typed(f,'HONEY ISLAND SWAMP, LOUISIANA',92,250,50,T,1.9,26,box=True)
sm(0,t1,'walk',[(0,.2),(t1,.2+t1)],st0)
wu=w('cold1','stands'); wt=w('cold2','turns'); wl=w('cold2','looks'); c3=ST('cold3')-.12
def tall(f,t,T):
    if w('cold2','seven')-.1<T<w('cold2','And')-.1: typed(f,'7 FEET TALL',92,170,96,T,w('cold2','seven')-.05,16,'cond',box=True)
    if w('cold2','gray')-.1<T<w('cold2','And')-.1: typed(f,'“dingy gray hair”' if 0 else 'GRAY HAIR',92,280,72,T,w('cold2','gray')-.05,18,'cond',box=True)
sm(t1,c3,'rise',[(t1,.4),(wu-.15,3.45),(wu+2.3,6.5),(wt-.25,7.25),(wt+2.4,10.1),(c3,14.8)],tall)
c3b=w('cold3','He')-.1; c3c=w('cold3','And')-.1
sm(c3,c3b,'lone',[(c3,0),(c3b,c3b-c3)])
sm(c3b,c3c,'pour',[(c3b,3.2),(c3c,8.6)])
c4=ST('cold4')-.12
full(c3c,c4,'reel',(.5,.5,1.0),(.52,.5,1.22),14,RL)
c4b=w('cold4','It')-.12; c4c=w('cold4','And')-.1; te=EN('cold4')+.35
full(c4,c4b,'sunk',(.5,.5,1.0),(.54,.52,1.18),24,JP)
sm(c4b,te,'shoe',[(c4b,0),(c4c,1.75),(c4c+2.6,4.7),(te,6.4)])
def title(u,t,T):
    on=ss(.30,.37,t)*(1-.7*(.50<t<.57)); it=[dict(im=PP('p_rise',1900),x=0,y=0,w=2000,r=-3),dict(im=castim(1),x=-640,y=190,w=620,r=8),dict(im=PP('p_shoe',700),x=640,y=-190,w=700,r=6,clip=.5)]
    f,_=table(it,((0,0,.98,-1.5),(0,-10,1.08,0)),u,t+9); f=cv2.GaussianBlur(f,(0,0),3); f=tint(f,.05+.40*on)
    a=1 if t>.36 else 0; j=1+.10*(1-out((t-.36)/.35)); text(f,'STILL UNEXPLAINED',W/2,500,int(196*j),'cond',(236,242,246),a,'c',track=6)
    if t>.9: w_=1040*out((t-.9)/.4); cv2.rectangle(f,(int(W/2-w_/2),560),(int(W/2+w_/2),566),RED,-1)
    typed(f,'CASE 3:  THE THING IN HONEY ISLAND SWAMP',W/2,660,54,t,.75,40,anchor='c'); return f
b0=43.55; SH.append((te,b0,title))
# ================= the board
BW,BH=4600,2500
CL=[(600,560,'THE SWAMP',[('cypress',-340,-170,460,-5),('gator',370,-140,440,4),('sunk',-250,340,440,3)]),(1750,480,'IT STOOD UP',[('p_rise',-360,-150,500,4),('tower',380,-140,420,-4),('p_walk',300,330,440,5)]),(2950,600,'THE TRACKS',[('p_cast',-370,-120,300,-5),('p_boar',380,-170,460,5)]),(4000,900,'MONSTER FEVER',[('p_camp',-340,-190,480,-5),('p_blind',340,-200,440,4)]),(3300,1780,'THE FILM',[('p_film',-390,-120,460,-4),('reel',390,-100,330,5)]),(2050,1700,'THE SHOE',[('p_shoe',-370,-180,480,-4),('p_stomp',390,-190,460,4)]),(850,1720,"WHAT'S LEFT",[('bear',-380,-160,460,-4),('gator',390,-170,440,5),('p_lone',-300,350,440,3)])]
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
g1=ST('swamp1')-.1; boardshot(b0,g1,0)
# ================= the map (real coast and rivers)
S0=2250.; LL=lambda lo,la:((lo+90.32)*S0*.864+60,(30.78-la)*S0+60)
GEO=json.load(open(B+'geo/map.json')); WPR=GEO['west']
@functools.lru_cache(None)
def smap():
    h,w_=2100,1960; im=paper(w_,h,8,(150,168,172)).copy(); n=fbm(h,w_,((40,40,1),(120,120,1.2)),21); im=np.clip(im*(.82+.05*n[...,None]),0,255).astype(np.uint8); pt=lambda L_:np.round(np.float32([LL(*p) for p in L_])*8).astype(np.int32)
    land=np.zeros((h,w_),np.uint8); [cv2.fillPoly(land,[pt(q)],255,16,3) for q in GEO['land']]; [cv2.fillPoly(land,[pt(q)],0,16,3) for q in GEO['water']]
    sea=255-land; wv=(np.sin(np.arange(h)[:,None]/7.+n*1.2)*5).astype(np.float32); blend(im,0,0,np.clip(np.float32([128,112,92])+wv[...,None],0,255).astype(np.uint8),cv2.convertScaleAbs(sea,alpha=.92)); e=cv2.morphologyEx(land,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)); blend(im,0,0,(54,48,46),e)
    sw=np.zeros((h,w_),np.uint8); E=GEO['east']; cv2.fillPoly(sw,[pt(E+WPR[::-1])],255,16,3); blend(im,0,0,(92,124,96),cv2.convertScaleAbs(sw,alpha=.80)); g=np.random.default_rng(4)
    for _ in range(900):
        x,y=int(g.uniform(900,1700)),int(g.uniform(400,1450))
        if sw[y,x]>200: cv2.polylines(im,[np.int32([[x-7,y+8],[x,y-11],[x+7,y+8]])],False,(56,80,58),2,16)
    for L_ in(GEO['up'],GEO['east'],WPR): cv2.polylines(im,[pt(smooth(L_))],False,(128,112,92),11,16,3); 
    x,y=LL(-90.07,30.17); text(im,'LAKE',x,y,62,'condl',(70,56,40),.8,'c',8,False); text(im,'PONTCHARTRAIN',x,y+70,62,'condl',(70,56,40),.8,'c',6,False); x,y=LL(-89.47,30.08); text(im,'GULF WATERS',x,y,58,'condl',(70,56,40),.8,'c',8,False)
    x,y=LL(-89.52,30.62); text(im,'MISSISSIPPI',x,y,58,'condl',(96,84,72),.8,'c',10,False); x,y=LL(-90.10,30.58); text(im,'LOUISIANA',x,y,58,'condl',(96,84,72),.8,'c',10,False); return im
def lb(f,p,s,sz,dx,dy,an='l',c=(30,28,150),a=1.): text(f,s,p[0]+dx,p[1]+dy,sz,'cond',c,a,an,shadow=False)
MP='Map drawn for this film. Rivers and coast: Natural Earth. Swamp area is approximate'
# ================= 1 the swamp
s1a=w('swamp1','It')-.12; s1b=w('swamp1',"It's")-.12; s1c=w('swamp1','There')-.12; s1d=w('swamp1','and',1)-.1; s1e=w('swamp1','And')-.1
def sg1(f,t,T,u): typed(f,'HONEY ISLAND SWAMP',92,150,84,t,.3,20,'cond',box=True); typed(f,'near Slidell, Louisiana',92,232,46,t,1.3,26,box=True)
full(g1,s1a,'cypress',(.45,.5,1.0),(.55,.5,1.14),30,HS,sg1)
def m1(f,g,t,T,z):
    p=g(-89.795,30.285); 
    if T>w('swamp1','Slidell')-.1: cv2.circle(f,(int(p[0]),int(p[1])),11,(30,28,150),-1,16); lb(f,p,'SLIDELL',46,-20,14,'r')
    q=g(-90.07,29.97); cv2.circle(f,(int(q[0]),int(q[1])),11,(40,36,36),-1,16); lb(f,q,'NEW ORLEANS',40,20,14,'l',(40,36,36)); p=g(-89.685,30.37)
    if T>s1a+.3: ring(f,IDM,p[0],p[1],82*z,205*z,(T-s1a-.3)/.6); 
    if T>s1a+1.0: lb(f,p,'HONEY ISLAND SWAMP',50,96*z,-150*z)
    if T>w('swamp1','Pearl')-.2: p=g(-89.62,30.30); lb(f,p,'PEARL RIVER',40,40,10,'l',(110,60,30))
mshot(s1a,s1b,(-89.86,30.26,.62),(-89.74,30.33,1.05),m1)
def acr(f,t,T,u): typed(f,'ABOUT 70,000 ACRES',W/2,960,72,T,w('swamp1','seventy')-.1,24,'cond',anchor='c',box=True)
full(s1b,s1c,'knees',(.42,.5,1.0),(.56,.52,1.16),30,CD,acr)
full(s1c,s1d,'gator',(.55,.5,1.05),(.42,.42,1.35),24,TP)
full(s1d,s1e,'hog',(.5,.5,1.0),(.60,.46,1.25),24,HS)
s2=ST('swamp2')-.12; sm(s1e,s2,'boat',[(s1e,.4),(s2,.4+s2-s1e)])
s2a=w('swamp2','So')-.1
@functools.lru_cache(None)
def beecard():
    im=card((('HONEY ISLAND',92,INKR,'cond'),('named for the bees',56,INK,'mark')),900,420,31,False,top=170,align='c').copy(); return im
def bees(f,M,t,T):
    for k in range(9):
        a=t*(1.1+.13*k)+k*1.7; x=W/2+(520+60*math.sin(k*2.1+t*.7))*math.cos(a)+40*math.sin(t*5+k); y=H/2+(250+40*math.sin(k))*math.sin(a*1.27)+26*math.cos(t*6.3+k); fl=(int(t*30)+k)%2; cv2.ellipse(f,(int(x-12),int(y-21)),(26,12 if fl else 21),-35,0,360,(196,206,210),-1,16); cv2.ellipse(f,(int(x+12),int(y-21)),(26,12 if fl else 21),35,0,360,(196,206,210),-1,16); cv2.ellipse(f,(int(x),int(y)),(31,19),0,0,360,(40,150,214),-1,16); [cv2.line(f,(int(x+q),int(y-16)),(int(x+q),int(y+16)),(20,24,30),7,16) for q in(-9,7)]
desk_(s2,s2a,[dict(im=PP('path',900),x=-380,y=-90,w=880,r=-4,t0=-9),dict(im=beecard(),x=260,y=110,w=900,r=2,t0=.5,frm=(500,200),pin=1)],((0,0,.98,0),(10,10,1.06,.4)),bees,PM)
s3=ST('swamp3')-.12; full(s2a,s3,'path',(.5,.55,1.05),(.5,.48,1.3),34,PM)
s3a=w('swamp3','Now')-.12; s3b=w('swamp3','So')-.1; s3c=w('swamp3','These')-.1; b1=EN('swamp3')+.35
desk_(s3,s3a,[dict(im=PP('sign',900),x=-430,y=-60,w=820,r=-4,t0=-9),dict(im=FORD,x=330,y=70,w=900,r=2,t0=w('swamp3','Harlan')-s3-.15,frm=(600,80),clip=.86)],((0,0,1,0),(10,0,1.08,.5)),cr=CD)
def atc(f,t,T,u): typed(f,'AIR TRAFFIC CONTROLLER',W/2,960,66,T,w('swamp3','air')-.1,26,'cond',anchor='c',box=True)
full(s3a,s3b,'tower',(.35,.5,1.0),(.42,.52,1.16),22,TW,atc)
desk_(s3b,s3c,[dict(im=FORD,x=-430,y=-60,w=840,r=-3,t0=-9,clip=.86),dict(im=MILLS,x=400,y=80,w=840,r=2.4,t0=w('swamp3','Billy')-s3b-.2,frm=(600,60),clip=.86)],((0,0,1,0),(0,0,1.06,-.4)),cr=CM)
full(s3c,b1,'tower',(.70,.42,1.25),(.66,.40,1.42),22,TW)
o1=ST('stood1')-.12; boardshot(b1,o1,1)
# ================= 2 it stood up
o1a=w('stood1','So')-.1; o1b=w('stood1','First')-.1; o1c=w('stood1','and')-.05 if 0 else w('stood1','then')-.15; o1d=w('stood1','And')-.12
def plane(f,g,t,T,z):
    u=(T-o1)/(o1a-o1); x,y=lerp(300,1500,u),lerp(820,330,u)
    q=g(-89.678,30.375)
    if T>w('stood1','camp')-.25: ring(f,IDM,q[0],q[1],60,52,(T-w('stood1','camp')+.25)/.4); lb(f,q,'OLD CAMP',50,-120,18,'r')
    for dx,dy,c,k in((46,70,(20,24,22),1.),(0,0,(214,222,226),1.)):
        a=-.39; R=np.float32([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); P=lambda L_:np.round((np.float32(L_)*1.5@R.T+[x+dx,y+dy])*8).astype(np.int32)
        ov=f.copy() if k<1 else f
        for poly in([[-62,-5],[50,-8],[66,0],[50,8],[-62,5]],[[8,-86],[26,-86],[24,86],[6,86]],[[-60,-30],[-48,-30],[-50,30],[-62,30]]): cv2.fillPoly(f,[P(poly)],c,16,3)
    pr_=int(abs(math.sin(t*40))*26)+4; a=-.39; cx,cy=x+100*math.cos(a),y+100*math.sin(a); cv2.line(f,(int(cx+pr_*math.sin(a)),int(cy-pr_*math.cos(a))),(int(cx-pr_*math.sin(a)),int(cy+pr_*math.cos(a))),(236,240,242),3,16)
mshot(o1,o1a,(-89.71,30.36,1.6),(-89.69,30.37,2.0),plane)
full(o1a,o1b,'cypress',(.5,.55,1.1),(.55,.5,1.3),32,HS)
sm(o1b,o1c,'boat',[(o1b,4.2),(o1c,4.2+(o1c-o1b))])
sm(o1c,o1d,'walk',[(o1c,4.6),(o1d,4.6+o1d-o1c)])
o2=ST('stood2')-.12; sm(o1d,o2,'rise',[(o1d,.3),(o2,.3+o2-o1d)])
o2a=w('stood2','Ford')-.1; o2b=w('stood2','And')-.12; o3=ST('stood3')-.12
def hg(f,t,T,u): typed(f,'MILLS: A BIG WILD HOG?',W/2,960,66,T,w('stood2','big')-.3,28,'cond',anchor='c',box=True)
def bg_(f,t,T,u): typed(f,'FORD: A BEAR?',W/2,960,66,T,w('stood2','bear')-.4,24,'cond',anchor='c',box=True)
full(o2,o2a,'hog',(.58,.48,1.25),(.60,.46,1.5),24,HS,hg); full(o2a,o2b,'bear',(.46,.6,1.2),(.46,.62,1.55),24,BE,bg_)
sm(o2b,o3,'rise',[(o2b,7.0),(o3,7.0+(o3-o2b)*1.25)])
o3b=w('stood3','Ford')-.12; o4=ST('stood4')-.12
def note(f,t,T):
    for s,wd,k,p,q,c in(('7 FEET TALL','Seven',0,(1330,300),(1130,250),CREAM),('DIRTY GRAY HAIR','gray',0,(1330,470),(1130,520),CREAM),('BIG YELLOW EYES','yellow',0,(200,300),(860,300),YL),('AWFUL SMELL','smell',0,(200,560),(790,620),GRN)):
        T0=w('stood3',wd,k)-.15
        if T>T0: x=typed(f,s,p[0],p[1],58,T,T0,26,'cond',c,box=True); e=(p[0]-22,p[1]-20) if p[0]>900 else (p[0]+mask(s,'cond',58)[1][-1]+26,p[1]-20); arrow(f,e,q,(T-T0-.2)/.35,c,5,.08)
sm(o3,o3b,'rise',[(o3,10.4),(o3b,15.6)],note)
def mv(f,t,T,u): quote(f,['“It looked like something','from a horror movie.”'],W/2,500,92,T,w('stood3','looked')-.15,22); typed(f,'HARLAN FORD',W/2,770,56,T,w('stood3','movie')-.05,24,'cond',anchor='c',box=True,col=RD)
full(o3b,o4,'cypress',(.5,.5,1.2),(.5,.5,1.34),24,HS,mv,dk=.66)
o4a=w('stood4','And')-.1; o4b=w('stood4','They',1)-.12; o4c=w('stood4','But')-.12; o5=ST('stood5')-.12
o4m=w('stood4','They')-.1
sm(o4,o4m,'rise',[(o4,13.2),(o4m,13.2+o4m-o4)]); sm(o4m,o4a,'stare',[(o4m,1.2),(o4a,1.2+o4a-o4m)]); sm(o4a,o4b,'flee',[(o4a,1.0),(o4b,1.0+(o4b-o4a)*1.05)])
def ftr(f,t,T,u): pass
full(o4b,o4c,'knees',(.3,.62,1.3),(.42,.62,1.5),30,CD)
RN=np.random.default_rng(3); DP_=[(RN.uniform(0,W+200),RN.uniform(0,1),RN.uniform(26,60),RN.uniform(1.5,2.6)) for _ in range(420)]
def rain(f,t,k=1.):
    ov=np.zeros_like(f)
    for x,p,l,v in DP_: y=((p+t*v)%1.2-.1)*H; X=(x-y*.16)%(W+60); cv2.line(ov,(int(X),int(y)),(int(X-l*.16),int(y+l)),(150,160,160),2,16)
    f[:]=cv2.add(f,cv2.convertScaleAbs(ov,alpha=.42*k)); return f
def rn(f,t,T,u): rain(f,t,min(1,t*3)); typed(f,'NO TRACKS LEFT',W/2,960,70,T,w('stood4','washed')-.1,22,'cond',anchor='c',box=True)
full(o4c,o5,'path',(.5,.6,1.3),(.5,.66,1.42),30,PM,rn,dk=.5)
b2=EN('stood5')+.35
@functools.lru_cache(None)
def tl():
    im=paper(1700,520,65).copy(); cv2.line(im,(150,300),(1550,300),(40,40,44),6); [cv2.line(im,(150+int(1400*i/11),282),(150+int(1400*i/11),318),(40,40,44),5) for i in range(12)]; text(im,'1963',150,220,92,'cond',INKR,1,'c',shadow=False); return im
def tlx(f,M,t,T):
    A=M[0]
    if A is None: return
    T0=w('stood5','eleven')-.35; T1=w('stood5','got')-.1; stroke(f,along(np.float32([at(A,150,300),at(A,1550,300)]),out((T-T0)/1.3)) if T>T0 else [at(A,150,300)]*2,RED,12); p=at(A,850,410)
    if T>T0: typed(f,'11 years of silence' if 0 else '11 years',p[0],p[1],84,T,T0+.1,20,'mark',INKR,anchor='c',shadow=False)
    if T>T1: p=at(A,1550,220); typed(f,'1974',p[0],p[1],100,T,T1,12,'cond',INKR,anchor='c',shadow=False)
desk_(o5,b2,[dict(im=tl(),x=0,y=0,w=1640,r=-.8,t0=0,frm=(0,500),clip=.5)],((0,0,.98,0),(0,0,1.06,.4)),tlx,CM)
k1=ST('tracks1')-.12; boardshot(b2,k1,2)
# ================= 3 the tracks
k2=ST('tracks2')-.12
def y74(f,t,T): typed(f,'1974',92,170,120,t,.4,9,'cond',box=True,col=RD)
sm(k1,k2,'boar',[(k1,0),(k2,8.9)],y74)
k2b=w('tracks2','So')-.12; k3=ST('tracks3')-.12
def ftx(f,M,t,T):
    A=M[0]
    if A is None: return
    P=lambda u,v:at(A,(u+.150)/.300*792,(.180-v)/.340*900); T0=w('tracks2','ten')-.35
    if T>T0: e=out((T-T0)/.5); a,b=P(-.128,-.135),P(-.128,.150); stroke(f,[a,a+(b-a)*e],RED,6); [stroke(f,[q-np.float32([18,0]),q+np.float32([18,0])],RED,6) for q in(a,b)]; p=P(-.146,.0); typed(f,'9¾ in.',p[0],p[1],64,T,T0+.2,18,'mark',INKR,anchor='r',shadow=False) if 0 else None
    if T>T0+.2: typed(f,'9¾ INCHES',210,560,72,T,T0+.2,20,'cond',RD,box=True)
    for s,wd,uv,xy in(('3 TOES, WITH CLAWS','claws',(.10,.125),(1340,230)),('LITTLE “THUMB”','thumb',(.098,-.018),(1340,640)),('WEBBED','webbed',(.030,.070),(1340,430))):
        T1=w('tracks2',wd)-.35
        if T>T1: typed(f,s,xy[0],xy[1],62,T,T1,26,'cond',CREAM,box=True); arrow(f,(xy[0]-24,xy[1]-20),P(*uv),(T-T1-.15)/.35,YL,6,.08)
desk_(k2,k2b,[dict(im=footline(),x=0,y=0,w=880,r=0,t0=0,frm=(0,600),clip=.5)],((0,10,.94,0),(0,10,1.0,0)),ftx,DR)
sm(k2b,k3,'pour',[(k2b,.6),(k3,.6+(k3-k2b)*1.25)])
k3a=w('tracks3','And')-.12; k3b=w('tracks3','It')-.12; k4=ST('tracks4')-.12
WLF=card((('LOUISIANA',54,(70,66,150)),('WILDLIFE & FISHERIES',70,INK,'cond'),('Can you name it?',46)),940,430,51); LSU=card((('SCIENTISTS',54,(70,66,150)),('AT L.S.U.',84,INK,'cond'),('Can you name it?',46)),940,430,52)
desk_(k3,k3a,[dict(im=castim(1),x=-560,y=0,w=640,r=-5,t0=.05,frm=(-500,0)),dict(im=castim(2,True),x=60,y=60,w=600,r=4,t0=.35,frm=(0,600)),dict(im=WLF,x=600,y=-170,w=700,r=2,t0=w('tracks3','wildlife')-k3-.2,frm=(600,0)),dict(im=LSU,x=640,y=230,w=700,r=-2,t0=w('tracks3','scientists')-k3-.1,frm=(600,0))],((0,0,.92,0),(10,0,1.0,.4)),cr=DR)
def unk(f,M,t,T): stamp(f,'UNKNOWN',W/2+80,520,250,T,w('tracks3','nobody')-.05,-9)
def stamp(f,s,x,y,sz,T,T0,rot=-8,col=(44,40,196)):
    if T<T0: return
    m,xs=mask(s,'cond',sz); p=30; m=cv2.copyMakeBorder(m[int(sz*.22):int(sz*1.42),:int(xs[-1])+8],p,p,p,p,cv2.BORDER_CONSTANT,value=0); m=m.copy(); cv2.rectangle(m,(6,6),(m.shape[1]-8,m.shape[0]-8),255,int(sz*.06)); n=cv2.resize((np.random.default_rng(5).random((m.shape[0]//3+1,m.shape[1]//3+1))*255).astype(np.uint8),(m.shape[1],m.shape[0]),interpolation=1); m=cv2.min(m,cv2.convertScaleAbs(n,alpha=1.5,beta=60))
    k=1+.5*(1-out((T-T0)/.14)); a=math.radians(rot); A=np.float32([[k*math.cos(a),-k*math.sin(a),0],[k*math.sin(a),k*math.cos(a),0]]); A[:,2]=[x,y]-A[:,:2]@np.float32([m.shape[1]/2,m.shape[0]/2]); blend(f,0,0,col,cv2.convertScaleAbs(cv2.warpAffine(m,A,(W,H)),alpha=.92))
desk_(k3a,k3b,[dict(im=castim(1),x=-560,y=0,w=640,r=-5,t0=-9),dict(im=castim(2,True),x=60,y=60,w=600,r=4,t0=-9),dict(im=WLF,x=600,y=-170,w=700,r=2,t0=-9),dict(im=LSU,x=640,y=230,w=700,r=-2,t0=-9)],((10,0,1.0,.4),(20,0,1.05,.6)),unk,DR)
def crs(f,t,T,u): quote(f,['“a cross between a primate','and a large alligator”'],W/2,860,72,T,w('tracks3','cross')-.1,26)
full(k3b,k4,'gator',(.48,.5,1.15),(.42,.48,1.4),24,TP,crs,dk=.35)
k4a=w('tracks4','If')-.12; k4b=w('tracks4','And')-.12; b3=EN('tracks4')+.35
sm(k4,k4a,'pour',[(k4,8.7),(k4a,9.95)])
NA=card((('A BRAND NEW ANIMAL',74,INKR,'cond'),('Nobody can name it.',58,INK,'mark')),880,430,53,False,top=170,align='c'); NG_=card((('MADE IN A GARAGE',74,INKR,'cond'),('Nobody can name it.',58,INK,'mark')),880,430,54,False,top=170,align='c')
desk_(k4a,b3,[dict(im=castim(1),x=0,y=-40,w=560,r=0,t0=-9),dict(im=NA,x=-540,y=130,w=800,r=-3,t0=w('tracks4','animal')-k4a-.3,frm=(-600,0),pin=1),dict(im=NG_,x=540,y=130,w=800,r=3,t0=w('tracks4','garage')-k4a-.9,frm=(600,0),pin=1)],((0,0,.92,0),(0,0,1.0,.3)),cr=DR)
n1=ST('mania1')-.12; boardshot(b3,n1,3)
# ================= 4 monster fever
n1a=w('mania1','And')-.12; n1b=w('mania1','The',1)-.12 if 0 else w('mania1','host')-.3; n1c=w('mania1','And',1)-.12; n2=ST('mania2')-.12
def headl(f,M,t,T): pass
HD=lambda s,sd:card(((s,86,INK,'cond'),('________________________',30),('________________________',30),('________________________',30)),1000,470,sd,False,top=150,align='c')
desk_(n1,n1a,[dict(im=HD('MONSTER IN THE SWAMP?',91),x=-430,y=-150,w=860,r=-5,t0=.1,frm=(-600,0)),dict(im=HD('STRANGE TRACKS FOUND',92),x=420,y=-60,w=860,r=4,t0=.6,frm=(600,0)),dict(im=HD('WHAT IS IT?',93),x=-40,y=190,w=860,r=-1,t0=1.1,frm=(0,600))],((0,0,.96,0),(0,0,1.05,.5)),cr='Headlines made up for this film')
def tvset(f,t,T,scr,z=1.):
    w_,h=int(1180*z),int(800*z); x0,y0=(W-w_)//2-int(90*z),(H-h)//2-10; bw=int(340*z)
    wd=desk()[100:100+h+int(150*z),200:200+w_+bw+int(60*z)]; X0,Y0=x0-int(50*z),y0-int(55*z); Hh,Ww=wd.shape[:2]; a,b=max(0,Y0),max(0,X0); r=f[a:min(H,Y0+Hh),b:min(W,X0+Ww)]; r[:]=cv2.convertScaleAbs(wd,alpha=1.25)[a-Y0:a-Y0+r.shape[0],b-X0:b-X0+r.shape[1]]
    m=np.zeros((h,w_),np.uint8); YY,XX=np.mgrid[-1:1:h*1j,-1:1:w_*1j].astype(np.float32); m=(np.clip((1-(np.abs(XX)**5+np.abs(YY)**5))*26,0,1)*255).astype(np.uint8); s=cv2.resize(scr,(w_,h),interpolation=cv2.INTER_AREA); g=cv2.remap(s,((XX*(1+.05*YY**2)+1)*w_/2).astype(np.float32),((YY*(1+.05*XX**2)+1)*h/2).astype(np.float32),1); g=cv2.addWeighted(g,.75,cv2.merge([cv2.cvtColor(g,cv2.COLOR_BGR2GRAY)]*3),.35,4); g[::3]=(g[::3]*.72).astype(np.uint8); rb=int((t*190)%(h+200))-100; q0,q1=max(0,rb),min(h,max(0,rb+70)); g[q0:q1]=np.clip(g[q0:q1].astype(np.float32)*1.14,0,255).astype(np.uint8); n=NP[int(t*30)%6][:h,:w_]; g=cv2.add(g,cv2.resize(n,(w_,h)))
    d=np.zeros((h+30,w_+30),np.uint8); d[15:-15,15:-15]=m; d=cv2.dilate(d,np.ones((27,27),np.uint8)); blend(f,x0-15,y0-15,(14,16,18),d); blend(f,x0,y0,g,m); gl=np.clip(1-((XX+.45)**2/.5+(YY+.55)**2/.25),0,1); blend(f,x0,y0,(255,255,255),(gl*26*(m>0)).astype(np.uint8))
    px=x0+w_+int(28*z); cv2.rectangle(f,(px,y0),(px+int(250*z),y0+h),(26,30,34),-1); 
    for k,yy in enumerate((130,340)): c=(px+int(125*z),y0+int(yy*z)); cv2.circle(f,c,int(72*z),(96,104,110),-1,16); cv2.circle(f,c,int(54*z),(44,48,52),-1,16); an=.7+k; cv2.line(f,c,(int(c[0]+50*z*math.cos(an)),int(c[1]+50*z*math.sin(an))),(200,206,210),5,16)
    for q in range(9): yy=y0+int((480+q*30)*z); cv2.line(f,(px+int(30*z),yy),(px+int(220*z),yy),(10,12,14),int(9*z))
def tvs(u,t,T):
    f=np.full((H,W,3),(14,15,16),np.uint8); glow(f,W/2-90,H/2,520,(70,80,60),.5); q=T-n1a
    s=sk('rise',9.0+q*.55) if T<w('mania1','host')-.3 else sk('film',2+q*.4); s=tint(s,.9)
    if w('mania1','In')-.2<T<w('mania1','host')-.3: text(s,'IN SEARCH OF…',W/2,620,230,'cond',(235,240,244),1,'c',6)
    tvset(f,t,T,s,1.0+.05*u); typed(f,'1978',92,170,110,t,.3,10,'cond',box=True,col=RD)
    if T>w('mania1','Leonard')-.2: typed(f,'HOST: LEONARD NIMOY',W/2,1000,66,T,w('mania1','Leonard')-.15,26,'cond',anchor='c',box=True)
    text(f,'TV PICTURE MADE FOR THIS FILM',W-52,H-38,21,'condl',(176,170,164),.9,'r',1.2,False); return f
SH.append((n1a,n1c,tvs))
def sma(f,t,T,u): typed(f,'THE HONEY ISLAND SWAMP MONSTER',W/2,960,76,T,w('mania1','Honey')-.1,24,'cond',anchor='c',box=True)
full(n1c,n2,'museum',(.5,.5,1.0),(.5,.5,1.22),26,MU,sma)
n3=ST('mania3')-.12; sm(n2,n3,'blind',[(n2,.6),(n3,.6+(n3-n2)*1.2)])
n3a=w('mania3','Jim')-.55; n3b=w('mania3','grabs')-.15; n3c=w('mania3','Hartsog',1)-.12; n3d=w('mania3','The')-.12; n3e=w('mania3','And',1)-.12; n4=ST('mania4')-.12
sm(n3,n3a,'camp',[(n3,.1),(w('mania3','eyes'),1.75),(n3a,4.0)])
desk_(n3a,n3b,[dict(im=PP('p_camp',1300),x=-200,y=0,w=1500,r=-3,t0=-9),dict(im=HART,x=330,y=90,w=940,r=2,t0=.05,frm=(600,60),clip=.86)],((0,0,1,0),(10,0,1.05,.4)),cr=CM)
sm(n3b,n3c,'camp',[(n3b,4.1),(n3c,8.6)])
def war(f,M,t,T): typed(f,'HE DIDN’T SCARE EASY',W/2,985,66,T,w('mania3',"didn't")-.3,26,'cond',anchor='c',box=True)
desk_(n3c,n3d,[dict(im=PP('p_camp',1300),x=-200,y=0,w=1500,r=-3,t0=-9),dict(im=HART,x=120,y=20,w=1160,r=1.4,t0=-9,clip=.86)],((30,10,1.0,0),(60,20,1.10,.4)),war,CM)
ssh=w('mania3','shots')-.1
sm(n3d,n3e,'camp',[(n3d,11.55-(ssh-n3d)),(ssh,11.55),(n3e,11.55+n3e-ssh)])
sm(n3e,n4,'camp',[(n3e,14.1),(n4,15.95)],lambda f,t,T:typed(f,'“scared half to death”',W/2,960,76,T,w('mania3','scared')-.1,22,anchor='c',box=True,col=YL))
n4a=w('mania4','A')-.12; n4b=w('mania4','And')-.12; b4=EN('mania4')+.35
TED=lambda s1,s2,sd:card(((s1,88,INKR,'cond'),(s2,50,INK,'mark')),760,380,sd,False,top=160,align='c')
desk_(n4,n4a,[dict(im=PP('knees',1200),x=0,y=0,w=1700,r=-2,t0=-9),dict(im=TED('OTHERS SAW IT','or said they did',61),x=-330,y=-60,w=760,r=-3,t0=.3,frm=(-600,0),pin=1),dict(im=TED('5 FEET TALL','one man said',62),x=380,y=90,w=760,r=3,t0=w('mania4','five')-n4-.2,frm=(600,0),pin=1)],((0,0,1.0,0),(0,0,1.07,.4)),cr=CD)
NC_=[card((('STORY',44,(70,66,150),'cond'),(str(i+1),130,INKR,'cond')),300,300,100+i%5,False,top=72,align='c') for i in range(32)]
def st32(u,t,T):
    T0=w('mania4','thirty')-1.5; n=int(np.clip((T-T0)/1.9,0,1)*32); it=[dict(im=NC_[i],x=-700+(i%8)*200+10*math.sin(i*3),y=-300+(i//8)*200+10*math.cos(i*5),w=190,r=4*math.sin(i*2.3),t0=-9) for i in range(n)]
    f,_=table(it,((0,0,.95,0),(0,0,1.02,.3)),u,t+9)
    if T>w('mania4','stories')-.2: f=dark(f,.45); text(f,'32 STORIES',W/2,600,230,'cond',CREAM,1,'c',4)
    credit(f,'Frances Leary, Memorial University, 2003'); return f
SH.append((n4a,n4b,st32))
RO=card((('REAL?',120,INK,'cond'),('___________',60),('NOT REAL?',120,INK,'cond'),('___________',60)),900,680,63,False,top=170,align='c')
desk_(n4b,b4,[dict(im=RO,x=0,y=0,w=900,r=-1.5,t0=.05,frm=(0,600),clip=.5)],((0,0,.96,0),(0,0,1.08,.5)),lambda f,M,t,T:typed(f,'SHE LEFT IT BLANK',W/2,985,70,T,w('mania4','never')-.05,24,'cond',anchor='c',box=True,col=YL),CM)
f1=ST('film1')-.12; boardshot(b4,f1,4)
# ================= 5 the film
f1a=w('film1','And')-.12; f1b=w('film1',"He'd")-.12; f2=ST('film2')-.12
DIED=who('THE HUNTER','HARLAN FORD','Died in 1980',41,860,450)
desk_(f1,f1a,[dict(im=PP('p_lone',1300),x=-160,y=-20,w=1500,r=-3,t0=-9),dict(im=DIED,x=260,y=90,w=960,r=1.6,t0=.1,frm=(600,60),clip=.86)],((0,0,1,0),(10,10,1.08,.4)),cr=CM)
full(f1a,f1b,'reel',(.5,.5,1.05),(.5,.5,1.35),14,RL)
full(f1b,f2,'m9',(.5,.40,1.05),(.55,.36,1.25),18,M9)
SPK=np.random.default_rng(8)
def super8(im,t,seed=0,zoom=1.,vt=False):
    """aged home-movie frame: soft corners, weave, flicker, dust, scratches"""
    i=int(t*18); g=np.random.default_rng(900+i); fh,fw=(1500,1010) if vt else (int(960*zoom),int(1290*zoom)); H0,W0=im.shape[:2]; cw=min(W0,int(H0*fw/fh)); ch=min(H0,int(cw*fh/fw)); sx=(W0-cw)//2; sy=(H0-ch)//2; s=cv2.resize(im[sy:sy+ch,sx:sx+cw],(fw,fh),interpolation=3); s=cv2.GaussianBlur(s,(0,0),2.0); gr=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY); s=cv2.addWeighted(s,.55,cv2.merge([gr]*3),.5,0); s=cv2.LUT(s,np.clip((np.arange(256)-42)*1.32+16,0,255).astype(np.uint8)); s=np.uint8(np.clip(s.astype(np.float32)*np.float32([.72,.95,1.12])*(1+.08*g.normal()),0,255)); n=cv2.resize(g.standard_normal((fh//3,fw//3)).astype(np.float32),(fw,fh)); s=np.uint8(np.clip(s+n[...,None]*12,0,255))
    for _ in range(g.integers(1,6)): x,y=int(g.uniform(0,fw)),int(g.uniform(0,fh)); cv2.ellipse(s,(x,y),(int(g.uniform(2,9)),int(g.uniform(1,5))),g.uniform(0,180),0,360,(30,34,40) if g.random()<.5 else (210,222,226),-1,16)
    for x in((.31,.78) if (i//9)%3 else (.31,)): X=int(fw*x+3*math.sin(i*.7)); cv2.line(s,(X,0),(X+4,fh),(170,184,192),1,16)
    f=np.full((H,W,3),(8,9,10),np.uint8); m=np.zeros((fh,fw),np.uint8); r=60; cv2.rectangle(m,(r,0),(fw-r,fh),255,-1); cv2.rectangle(m,(0,r),(fw,fh-r),255,-1); [cv2.circle(m,c,r,255,-1,16) for c in((r,r),(fw-r,r),(r,fh-r),(fw-r,fh-r))]; m=cv2.GaussianBlur(m,(0,0),4); dx,dy=int(g.normal(0,2.2)),int(g.normal(0,3)); blend(f,(W-fw)//2+dx,(H-fh)//2+dy,s,m); return f
gn=w('film2','gone'); f3=ST('film3')-.12; f2b=w('film2','And')-.12
def filmsh(a,b,P,ex=None):
    m=tmap(P)
    def fn(u,t,T):
        f=super8(sk('film',m(T)),T); text(f,'RE-CREATED FOR THIS VIDEO. NOT THE REAL FILM.',W/2,H-30,26,'condl',(176,170,164),.95,'c',1.4,False)
        if ex: r=ex(f,t,T); f=r if isinstance(r,np.ndarray) else f
        return f
    fn.__qualname__='sketch_film'; SH.append((a,b,fn))
f2a=w('film2','For')-.12
sm(f2,f2a,'blind',[(f2,2.6),(f2a,2.6+f2a-f2)])
yds=w('film2','hundred')-.2
filmsh(f2a,f3,[(f2a,0.),(f2b,1.1),(w('film2','something')-.1,1.6),(gn,8.4),(f3,9.9)],lambda f,t,T:(typed(f,'ABOUT 100 YARDS AWAY',W/2,120,54,T,yds,26,'cond',anchor='c',box=True) if yds<T<w('film2','something') else None,[text(f,str(min(7,int((T-w('film2','something'))/((gn-w('film2','something'))/7.))+1)),1775,240,170,'cond',RD,1,'c',shadow=True),text(f,'SECONDS',1775,310,46,'cond',CREAM,1,'c',2)] if w('film2','something')<T<gn+.5 else None)[0])
f3a=w('film3','Others')-.12; f3b=w('film3','One')-.12; f3c=w('film3','And',0)-.12 if 0 else w('film3','his')-.35; b5=EN('film3')+.35
def rg(f,t,T): ring(f,IDM,*RINGP,150,190,(T-f3-.4)/.5); typed(f,'THE MONSTER?',W/2,130,72,T,w('film3','monster')-.2,22,'cond',anchor='c',box=True,col=YL)
filmsh(f3,f3a,[(f3,3.05),(f3a,3.05)],rg)
def rg2(f,t,T): ring(f,IDM,*RINGP,150,190,1); typed(f,'A MAN IN A SUIT?',W/2,130,72,T,w('film3','man')-.2,22,'cond',anchor='c',box=True,col=YL)
filmsh(f3a,f3b,[(f3a,3.05),(f3b,3.05)],rg2)
desk_(f3b,f3c,[dict(im=PP('p_film2',1300),x=-120,y=-20,w=1500,r=-3,t0=-9),dict(im=card((('ONE WRITER CALLED IT',54,(70,66,150)),('BIGSUIT',150,INKR,'cond'),('Joe Nickell, 2014',46)),1060,560,66,top=140),x=180,y=60,w=1040,r=1.6,t0=.2,frm=(600,60),clip=.86)],((0,0,1,0),(10,0,1.08,.4)),cr=CM)
def gdq(f,t,T,u): quote(f,['WHY DIDN’T HE','TELL ANYBODY?'],W/2,520,130,T,w('film3','why')-.15,20)
full(f3c,b5,'reel',(.5,.5,1.3),(.5,.5,1.5),12,RL,gdq,dk=.62)
h1=ST('shoe1')-.12; boardshot(b5,h1,5)
# ================= 6 the shoe
h1a=w('shoe1','Two')-.12; h1b=w('shoe1','And',1)-.12; h2=ST('shoe2')-.12
def y03(f,t,T,u): typed(f,'2003',92,170,120,T,w('shoe1','two')-.1,9,'cond',box=True,col=RD)
full(h1,h1a,'path',(.5,.5,1.0),(.5,.5,1.12),30,PM,y03)
full(h1a,h1b,'sunk',(.45,.5,1.0),(.55,.52,1.2),26,JP,lambda f,t,T,u:typed(f,'TWO BIGFOOT HUNTERS, MAKING A MOVIE',W/2,960,64,T,w('shoe1','look')-.1,30,'cond',anchor='c',box=True))
full(h1b,h2,'camp',(.40,.5,1.0),(.48,.42,1.25),30,'A camp on the swamp, not the real house. Photo: M. Gaylard, CC BY 2.0')
h2a=w('shoe2','And')-.1; h2b=w('shoe2','Three')-.1; h2c=w('shoe2','You')-.12; h3=ST('shoe3')-.12
def rz(f,t,T):
    for s,wd,xy in(('3 BIG TOES','Three',(1330,300)),('CLAWS','claws',(1330,420)),('HARD PLASTIC','plastic',(1330,540))): T0=w('shoe2',wd)-.1; typed(f,s,xy[0],xy[1],76,T,T0,22,'cond',YL if s=='CLAWS' else CREAM,box=True)
sm(h2,h2c,'shoe',[(h2,0),(h2a-.05,1.8),(h2a+2.4,4.7),(h2c,8.9)],rz)
mudw=w('shoe2','mud')
sm(h2c,h3,'stomp',[(h2c,0),(w('shoe2','step')+.15,1.12),(mudw+.6,3.3),(h3,7.6)])
h3a=w('shoe3','But')-.12; h4=ST('shoe4')-.12
desk_(h3,h3a,[dict(im=PP('sunk',1200),x=-60,y=0,w=1700,r=-2,t0=-9),dict(im=TED('THEY BELIEVE','in Bigfoot',64),x=-330,y=-40,w=800,r=-3,t0=w('shoe3','believe')-h3-.3,frm=(-600,0),pin=1),dict(im=TED('THEY WANTED IT','to be real',65),x=380,y=90,w=800,r=3,t0=w('shoe3','wanted')-h3-.2,frm=(600,0),pin=1)],((0,0,1,0),(0,0,1.07,.4)),cr=JP)
def mat_(f,M,t,T): stamp(f,'MATCH',W/2,560,300,T,w('shoe3','matched')-.02,-8)
desk_(h3a,h4,[dict(im=PP('p_shoe',900),x=0,y=-20,w=980,r=0,t0=w('shoe3','shoe')-h3a-.3,frm=(0,-500)),dict(im=castim(1),x=-650,y=40,w=470,r=-6,t0=w('shoe3','casts')-h3a-1.1,frm=(-500,0)),dict(im=castim(2,True),x=650,y=40,w=470,r=6,t0=w('shoe3','casts')-h3a-.8,frm=(500,0))],((0,0,.93,0),(0,0,1.0,.3)),mat_,DR)
b6=EN('shoe4')+.35; h4a=w('shoe4','And')-.12
desk_(h4,h4a,[dict(im=PP('sign',900),x=-430,y=-60,w=820,r=-4,t0=-9),dict(im=NICK,x=330,y=70,w=940,r=2,t0=.15,frm=(600,80),clip=.86)],((0,0,1,0),(10,0,1.06,.5)),cr=CD)
desk_(h4a,b6,[dict(im=NICK,x=0,y=0,w=1200,r=-1.5,t0=-9,clip=.86)],((0,0,1,0),(0,0,1.08,.5)),lambda f,M,t,T:stamp(f,'HOAX',W/2+60,560,320,T,w('shoe4','hoax')-.02,-9),'His verdict in Skeptical Inquirer, July 2001')
e1=ST('left1')-.12; boardshot(b6,e1,6)
# ================= 7 what's left
e1a=w('left1','Nobody')-.12; e1b=w('left1','One')-.12; e1c=w('left1','His')-.12; e1d=w('left1','So',1)-.12; e2=ST('left2')-.12
def notso(f,t,T,u): typed(f,'CASE CLOSED?',W/2,500,150,T,w('left1','case')-.1,18,'cond',anchor='c',box=True); typed(f,'NOT SO FAST.',W/2,690,110,T,w('left1','not')-.1,18,'cond',anchor='c',box=True,col=YL)
full(e1,e1a,'path',(.5,.5,1.1),(.5,.5,1.24),28,PM,notso,dk=.58)
QC=lambda s,sd:card(((s,96,INK,'cond'),('?',210,INKR,'cond')),520,520,sd,False,top=130,align='c')
desk_(e1a,e1b,[dict(im=PP('p_shoe',1000),x=0,y=-60,w=1500,r=-2,t0=-9),dict(im=QC('WHO',71),x=-460,y=60,w=560,r=-4,t0=w('left1','who')-e1a-.2,frm=(-400,300),pin=1),dict(im=QC('WHEN',72),x=460,y=60,w=560,r=4,t0=w('left1','when')-e1a-.2,frm=(400,300),pin=1)],((0,0,.96,0),(0,0,1.04,.4)),cr=CM)
sm(e1b,e1c,'stomp',[(e1b,3.0),(e1c,7.6)],lambda f,t,T:typed(f,'ONE STORY: BURIED IN THE MUD',W/2,960,64,T,w('left1','buried')-.1,28,'cond',anchor='c',box=True))
LOC=card((("HIS GRANDDAUGHTER'S MOVIE",54,(70,66,150)),('Locals made it',74,INK,'mark'),('to knock the story down.',62,INK,'mark')),1160,520,73,top=150)
desk_(e1c,e1d,[dict(im=PP('camp',1200),x=-60,y=0,w=1700,r=-2,t0=-9),dict(im=LOC,x=60,y=20,w=1200,r=1.4,t0=.15,frm=(700,0),clip=.88)],((0,0,1,0),(10,0,1.07,.4)),cr=HS)
def prv(f,t,T): typed(f,'SOMEBODY',92,430,84,T,w('left1','proves')-.1,24,'cond',box=True); typed(f,'FAKED TRACKS.',92,540,84,T,w('left1','proves')+.3,24,'cond',box=True); typed(f,'WHO?',92,690,130,T,w('left1','who',1)-.1,12,'cond',box=True,col=YL)
sm(e1d,e2,'shoe',[(e1d,5.2),(e2,8.9)],prv)
e2a=w('left2','But')-.12; e3=ST('left3')-.12
def lb4(f,t,T,u): typed(f,'UP TO 400 POUNDS',W/2,960,72,T,w('left2','four')-.15,24,'cond',anchor='c',box=True)
full(e2,e2a,'bear',(.45,.58,1.1),(.46,.62,1.6),24,BE,lb4)
@functools.lru_cache(None)
def bearpaw():
    im=paper(792,900,82,(196,214,222)).copy(); [cv2.line(im,(v,0),(v,900),(206,196,172),1) for v in range(0,792,45)]; [cv2.line(im,(0,v),(792,v),(206,196,172),1) for v in range(0,900,45)]
    pad=smooth([(250,560),(300,470),(396,440),(500,470),(560,560),(540,680),(470,790),(396,820),(330,790),(268,690),(250,560)]); cv2.fillPoly(im,[np.int32(pad)],(96,100,108),16); cv2.polylines(im,[np.int32(pad)],True,(44,40,40),5,16)
    for x,y,a in((208,400,-28),(290,320,-12),(392,290,0),(494,318,12),(580,395,28)): cv2.ellipse(im,(x,y),(40,54),a,0,360,(96,100,108),-1,16); cv2.ellipse(im,(x,y),(40,54),a,0,360,(44,40,40),5,16); r=math.radians(a); p=(int(x+72*math.sin(r)),int(y-72*math.cos(r))); q=(int(x+104*math.sin(r)),int(y-104*math.cos(r))); cv2.line(im,p,q,(44,40,40),7,16)
    return im
def toes(f,M,t,T):
    for i,(s,T0,c) in enumerate((('BEAR: 5 TOES',w('left2','five')-.2,CREAM),('THE TRACK: 3 TOES + “THUMB”',w('left2','five')+.5,YL))): typed(f,s,(W/2-430,W/2+430)[i],1000,58,T,T0,28,'cond',c,anchor='c',box=True)
desk_(e2a,e3,[dict(im=bearpaw(),x=-440,y=-50,w=680,r=-2,t0=.05,frm=(-500,0),clip=.5),dict(im=footline(),x=440,y=-50,w=680,r=2,t0=.35,frm=(500,0),clip=.5)],((0,0,.96,0),(0,0,1.02,.2)),toes,'Drawn for this film')
e3a=w('left3','Does')-.12; e3b=w('left3','Even')-.12; e3c=w('left3','But')-.12; e4=ST('left4')-.12
def gat(f,t,T,u):
    for s,wd,y in(('BACK FOOT: 4 TOES','four',170),('WEBBED','webbed',270),('ONLY 3 CLAWS','claws',370)): typed(f,s,1230,y-30,66,T,w('left3',wd)-.3,26,'cond',(CREAM,CREAM,YL)[(y-170)//100],box=True)
    if T>w('left3','back')-.2: ring(f,IDM,1330+GOFF[0]-60*u,655+GOFF[1],150,105,(T-w('left3','back')+.2)/.5)
GOFF=(0,0)
full(e3,e3a,'gator',(.60,.56,1.35),(.64,.60,1.62),10,TP,gat)
CHK=[('4 TOES',0),('WEBBED',1),('3 CLAWS',2)]
def chk(f,M,t,T):
    for i,(s,k) in enumerate(CHK):
        T0=e3a+.55+.5*i; typed(f,s,1250,330+170*i,92,T,T0,26,'cond',CREAM,box=True)
        if T>T0+.25: stroke(f,[(1130,300+170*i),(1165,335+170*i),(1220,250+170*i)],(110,220,120),14)
desk_(e3a,e3b,[dict(im=footline(),x=-380,y=0,w=800,r=-2,t0=-9,clip=.5)],((0,0,1.0,0),(0,0,1.05,.3)),chk,DR)
desk_(e3b,e3c,[dict(im=PP('gator',1300),x=-160,y=-20,w=1500,r=-3,t0=-9),dict(im=COLE,x=230,y=90,w=1040,r=1.6,t0=w('left3','Loren')-e3b-.2,frm=(600,60),clip=.86)],((0,0,1,0),(10,0,1.07,.4)),lambda f,M,t,T:typed(f,'TRACKS: MAYBE A GATOR',W/2,1000,64,T,w('left3','gator',2)-.6,26,'cond',anchor='c',box=True) if T>w('left3','tracks')-.1 else None,TP)
sm(e3c,e4,'rise',[(e3c,5.2),(w('left3','stand')+.8,6.6),(w('left3','look')-.35,10.4),(e4,13.6)])
e4a=w('left4','And')-.12; e5=ST('left5')-.12
desk_(e4,e4a,[dict(im=PP('knees',1300),x=-160,y=-20,w=1500,r=-3,t0=-9),dict(im=GUID,x=230,y=90,w=1080,r=1.6,t0=w('left4','Robbie')-e4-.2,frm=(600,60),clip=.86)],((0,0,1,0),(10,0,1.07,.4)),cr=CD)
full(e4a,e5,'cypress',(.6,.5,1.1),(.48,.5,1.28),32,HS,lambda f,t,T,u:typed(f,'45 YEARS. NOTHING STRANGE.',W/2,960,76,T,w('left4','heard')-.2,24,'cond',anchor='c',box=True))
e5a=w('left5','He')-.12; e6=ST('end1')-.12
desk_(e5,e5a,[dict(im=FORD,x=-430,y=-60,w=840,r=-3,t0=-9,clip=.86),dict(im=MART,x=400,y=80,w=840,r=2.4,t0=w('left5','Ed')-e5-.2,frm=(600,60),clip=.86)],((0,0,1,0),(0,0,1.06,-.4)),cr=CM)
MNY=TED('TOOK SOME MONEY','later on',67); MUP=TED("DIDN'T MAKE IT UP",'his friend says',68)
e5c=w('left5','He',1)-.12
desk_(e5a,e5c,[dict(im=FORD,x=0,y=-190,w=700,r=-1,t0=-9,clip=.86),dict(im=MNY,x=-440,y=170,w=780,r=-3,t0=w('left5','money')-e5a-.4,frm=(-600,0),pin=1),dict(im=MUP,x=440,y=170,w=780,r=3,t0=w('left5','think')-e5a-.2,frm=(600,0),pin=1)],((0,0,.96,0),(0,0,1.03,.3)),cr=CM)
def ths(f,t,T,u): quote(f,['“There was something there.”'],W/2,540,110,T,w('left5','there')-.1,20); typed(f,'ED MARTEN',W/2,700,56,T,w('left5','there',1)+.2,24,'cond',anchor='c',box=True,col=RD)
full(e5c,e6,'cypress',(.5,.5,1.2),(.5,.5,1.36),24,HS,ths,dk=.66)
# ================= the end
g2=ST('end2')-.12; x1=w('end1','Some')-.15; x2=w('end1','Seven')-.15; x3=w('end1','One')-.15; x4=w('end1','And')-.15; x5=w('end1','stand')-1.0
desk_(e6,x5,[dict(im=castim(1),x=-640,y=-150,w=430,r=-6,t0=x1-e6,frm=(-400,0)),dict(im=castim(2,True),x=-420,y=140,w=430,r=5,t0=x1-e6+.35,frm=(-200,400)),dict(im=PP('p_film',900),x=60,y=-170,w=640,r=2,t0=x2-e6,frm=(0,-400)),dict(im=PP('p_shoe',900),x=120,y=210,w=640,r=-3,t0=x3-e6,frm=(0,400)),dict(im=FORD,x=700,y=-140,w=580,r=3,t0=x4-e6+.3,frm=(500,0),clip=.86),dict(im=MILLS,x=690,y=200,w=580,r=-3,t0=x4-e6+.6,frm=(500,0),clip=.86)],((0,0,.92,0),(0,0,1.0,.3)),cr=CM)
g2a=w('end2','Maybe',1)-.12; g2b=w('end2','Or')-.12; g2c=w('end2','And')-.12; g3=ST('end3')-.2
sm(x5,g2,'rise',[(x5,3.9),(g2,3.9+(g2-x5)*1.5)])
sm(g2,g2a,'walk',[(g2,2.),(g2a,2.+g2a-g2)])
sm(g2a,g2b,'stomp',[(g2a,0),(g2b,g2b-g2a)])
sm(g2b,g2c,'rise',[(g2b,12.2),(g2c,12.2+min(3.7,g2c-g2b))])
sm(g2c,g3,'lone',[(g2c,.6),(w('end2','trying')-.2,4.55),(g3,9.3)])
def end(u,t,T):
    off=1-ss(TOTAL-1.0,TOTAL-.9,T); it=[dict(im=PP('p_rise',1900),x=0,y=0,w=2000,r=-3),dict(im=castim(1),x=-640,y=190,w=620,r=8),dict(im=PP('p_shoe',700),x=640,y=-190,w=700,r=6,clip=.5)]
    f,_=table(it,((0,0,1.08,0),(0,-10,.98,-1.5)),u,t+9); f=tint(cv2.GaussianBlur(f,(0,0),2),.38*off); Ts=w('end3','This')-.15
    if off>.5:
        if T<Ts: typed(f,'WHAT WAS IN THAT SWAMP?',W/2,560,96,T,w('end3','what')-.1,24,'cond',anchor='c')
        else: text(f,'STILL UNEXPLAINED',W/2,500,150,'cond',(236,242,246),min(1,(T-Ts)/.25),'c',track=5); cv2.rectangle(f,(W//2-400,545),(W//2+400,550),RED,-1); typed(f,'Every photo credited on screen. Sources in the description.',W/2,640,36,T,Ts+1.4,40,anchor='c',col=(180,192,198))
    return f
SH.append((g3,TOTAL+1,end))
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
