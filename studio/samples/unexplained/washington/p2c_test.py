import photo2comic as P,living as L,new3 as N,cv2,numpy as np,math,sys,subprocess,time
from living import ss,lerp,cap,dart
OW,OH=1920,1080
def ov(o,m,c,a=1.): k=cv2.merge([cv2.convertScaleAbs(m,alpha=a)]*3); f=np.empty_like(o); f[:]=c; o[:]=cv2.add(cv2.multiply(f,k,scale=1/255),cv2.multiply(o,cv2.bitwise_not(k),scale=1/255))
def mix(a,b,m): k=cv2.merge([m]*3); return cv2.add(cv2.multiply(a,k,scale=1/255),cv2.multiply(b,cv2.bitwise_not(k),scale=1/255))
def ball(o,cx,cy,r,t,seed,cols,tail,mask):
    h,w=o.shape[:2]; fl=1+.05*math.sin(t*13+seed)+.04*math.sin(t*21+seed*3)
    for rr,c,a,rg in((1.95*fl,cols[0],.20,0),(1.62*fl,cols[0],.34,.01),(1.28*fl,cols[1],1,.05),(.93,cols[2],1,.02),(.60*fl,cols[3],1,0)):
        m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[L.ring(cx,cy,r*rr,rg,t,seed,tail if rr==1.28*fl else(0,0))],255,16,4); m=cv2.GaussianBlur(m,(0,0),r*.1) if rr>1.5 else m; ov(o,cv2.min(m,mask),c,a)
class Base:
    def view(s,im,cx,cy,w):
        h=w*OH/OW; M=np.float32([[OW/w,0,OW/2-cx*OW/w],[0,OW/w,OH/2-cy*OW/w]]); return cv2.warpAffine(im,M,(OW,OH),flags=2 if OW/w>1 else 1,borderMode=cv2.BORDER_REFLECT)
    def warp(s,o,t):
        mx,my=s.X.copy(),s.Y.copy()
        for g,ax,ay,w,p in s.br: v=math.sin(t*w+p); mx-=g*ax*v; my-=g*ay*v
        return cv2.remap(o,mx,my,2,borderMode=cv2.BORDER_REFLECT)
    def setup(s,h,w,B): s.Y,s.X=np.mgrid[0:h,0:w].astype(np.float32); s.br=[(np.exp(-((s.X-x)**2+(s.Y-y)**2)/(2*q*q)),ax,ay,f,p) for x,y,q,ax,ay,f,p in B]
class Scope(Base):
    lab=['REAL PHOTO: WASHINGTON RADAR CENTER, 1948','INKED','COLORED','AND NOW IT MOVES']; cr='Photo: FAA'
    def __init__(s):
        o,lab,nm=P.scope48(); im=cv2.imread(P.A+'ph_scope48.png'); raw=cv2.imread('../src/scope48.png'); s.raw=cv2.resize(raw,(im.shape[1],im.shape[0]),interpolation=2); g=im[...,0]; s.ink=P.ink(g,black=30); s.lineart=(255-s.ink[...,None]*np.array([241,246,242])).astype(np.uint8); s.lineart=np.minimum(s.lineart,np.uint8([226,240,246]))
        gl=(lab==nm.index('glass')+1); s.gl=cv2.GaussianBlur((gl*255).astype(np.uint8),(0,0),.8); s.setup(*g.shape,[(480,360,150,3.4,2.6,2.0,0),(1290,1120,90,2.4,1.6,1.7,1.4)]); a=math.radians(-24); dx,dy=s.X-1188,s.Y-694; u=(dx*math.cos(a)+dy*math.sin(a))/258; v=(-dx*math.sin(a)+dy*math.cos(a))/186; s.an=np.arctan2(v,u); s.rd=np.hypot(u,v); s.e=lambda r,th:(1188+r*(258*math.cos(th)*math.cos(a)-186*math.sin(th)*math.sin(a)),694+r*(258*math.cos(th)*math.sin(a)+186*math.sin(th)*math.cos(a)))
        fl=np.empty_like(o); fl[:]=P.hx('229a4a'); fl[s.rd<.72]=P.hx('35b45c'); fl[s.rd<.36]=P.hx('57cf76'); k=(s.ink*.9*(s.rd<1))[...,None]; fl=(fl*(1-k)+np.array(P.hx('0a3a1c'))*k).astype(np.uint8); s.o=mix(N_g(fl),N_g(o),s.gl); s.col=N_g(o)
        s.lm=(cv2.GaussianBlur(((lab==nm.index('lamp')+1)|np.isin(lab,[i+1 for i,n in enumerate(nm) if n=='lamp'])).astype(np.uint8)*255,(0,0),.8)); fc=np.isin(lab,[i+1 for i,n in enumerate(nm) if n in('skin','hand','shirt')]); s.lt=cv2.GaussianBlur((fc*255*np.clip((s.X-470)/260,0,1)*(o.min(2)>50)).astype(np.uint8),(0,0),1.5)
    def live(s,t):
        o=s.o.copy(); th=-1.2+2*math.pi*t/3.8; lag=np.mod(th-s.an,2*math.pi)
        for a,c,k in((1.05,(128,238,136),.34),(.6,(150,248,160),.45),(.25,(190,255,205),.65)): ov(o,np.where(lag<a,s.gl,0).astype(np.uint8),c,k)
        m=np.zeros(s.gl.shape,np.uint8); e=s.e(.985,th); cv2.line(m,(1188,694),(int(e[0]),int(e[1])),255,5,16); ov(o,m,(240,255,244))
        for i,(r,q) in enumerate(((.42,-.55),(.55,-.25),(.60,-.72),(.70,-.42),(.74,-.05),(.83,-.60),(.50,.12))):
            q+=.05*math.sin(t*.5+i)-.035*t; x,y=s.e(r,q); l=((th-q)%(2*math.pi))/(2*math.pi); f=max(.35,1-1.2*l); R=10+5*max(0,1-7*l)
            for rr,c,k in((2.,(110,250,255),.45*f),(1.3,(14,30,16),1),(1.,(30+30*f,130+60*f,255),1),(.5,(150,250,255),f)): m=np.zeros(s.gl.shape,np.uint8); cv2.ellipse(m,(int(x*16),int(y*16)),(int(R*rr*16),int(R*rr*.75*16)),-24,0,360,255,-1,16,4); ov(o,m,c,k)
        ov(o,s.lt,(160,255,170),.16+.12*math.cos(th-math.pi)); 
        Z=getattr(s,'G',None)
        if Z: Z[0].lampset(o,Z[1],t,Z[2],Z[3])
        elif math.sin(t*5)<0: ov(o,s.lm,(22,12,84),.8)
        return s.warp(o,t)
    def cam(s,t): u=ss(0,7,t); return lerp(926,900,u),lerp(545,770,u),lerp(1846,1640,u)
def N_g(o):
    r=np.random.default_rng(3); h,w=o.shape[:2]; md=cv2.resize(r.normal(0,1,(h//3,w//3)).astype(np.float32),(w,h),interpolation=2); return np.clip(o*(1+.018*md)[...,None]+1.6*md[...,None],0,255).astype(np.uint8)
class Tower(Base):
    lab=['REAL PHOTO: NATIONAL AIRPORT TOWER, 1941','INKED','COLORED, DAY TURNED TO NIGHT','AND NOW IT MOVES']; cr='Photo: Jack Delano, Library of Congress'
    def __init__(s):
        o,lab,nm,_=P.tower(); k=.52; w,h=int(3880*k),int(2576*k); R=lambda a,i=3:cv2.resize(a,(w,h),interpolation=i); im=cv2.imread(P.A+'ph_back.png'); s.raw=cv2.resize(cv2.imread('../src/back.png'),(w,h),interpolation=2); c=P.ink(im[...,0],sig=2.6,black=26); s.ink=R(c); s.lineart=np.minimum((255-s.ink[...,None]*np.array([241,246,242])).astype(np.uint8),np.uint8([226,240,246]))
        I=lambda *n:R((np.isin(lab,[i+1 for i,q in enumerate(nm) if q in n])*255).astype(np.uint8)); out=I('sky','ground','dc3','wing'); s.sky=I('sky'); s.setup(h,w,[(1540,700,110,2.2,2.2,1.9,0),(1420,1010,170,0,2.4,1.9,.4)]); o=R(o); s.col=N_g(o); out=cv2.erode(out,np.ones((5,5))); s.inn=cv2.GaussianBlur(cv2.bitwise_not(out),(0,0),.8)
        _,lb=cv2.distanceTransformWithLabels(cv2.bitwise_not(cv2.erode(out,np.ones((7,7)))),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); er=cv2.erode(out,np.ones((7,7)))>0; T=np.zeros((lb.max()+1,3),np.uint8); T[lb[er]]=o[er]; s.out=N_g(T[lb]); s.in_=s.col
        q=cv2.imread(P.A+'cloud4.png'); m=((q.max(2)<78)*255).astype(np.uint8); m=cv2.GaussianBlur(m,(0,0),2); z=np.zeros((h,w),np.uint8); f=lambda sc,x,y,fl:cv2.warpAffine(m[:,::-1].copy() if fl else m,np.float32([[sc,0,x],[0,sc,y]]),(w,h)); s.cl=cv2.max(f(.40,-40,-330,False),f(.42,980,-250,True)); s.skyb=cv2.dilate(s.sky,np.ones((25,25))); s.skyb[int(790*k):]=0
        r=np.random.default_rng(5); s.st=[(r.uniform(0,w),r.uniform(20,370),r.uniform(1.2,2.8),r.uniform(0,6)) for _ in range(70)]; s.rw=[]; 
        for a,b,n in(((0,592),(700,515),16),((900,630),(1500,700),12),((830,520),(1900,505),24),((900,470),(1900,455),30),((0,470),(790,455),22)): s.rw+=[(lerp(a[0],b[0],i/n),lerp(a[1],b[1],i/n),2.2+(a[1]-440)/90,i) for i in range(n+1)]
        s.lt=cv2.GaussianBlur((R((np.isin(lab,[i+1 for i,q in enumerate(nm) if q in('shirt','hair','skin','sill','frame')])*255).astype(np.uint8))*np.clip(1.25-s.Y/900,0,1)*(o.min(2)>28)).astype(np.uint8),(0,0),1.5)
    def live(s,t):
        o=s.out.copy(); h,w=s.sky.shape
        for x,y,r,p in s.st:
            if math.sin(t*2.4+p)>-.6: cv2.circle(o,(int(x*8),int(y*8)),int(r*8),(255,240,215),-1,16,3)
        c=cv2.warpAffine(s.cl,np.float32([[1,0,-9*t],[0,1,0]]),(w,h)); PO=getattr(s,'pop',0); B=[(x-22*t+16*math.sin(t*.9+i*1.7),y+12*math.sin(t*1.3+i*2.1)) for i,(x,y) in enumerate(((1130,235),(1350,150),(1660,255),(480,190),(250,285)))]
        if PO:
            f=np.full((h//4+1,w//4+1),9.,np.float32); yy,xx=np.mgrid[0:h//4+1,0:w//4+1].astype(np.float32)*4
            for bx,by in B: f=np.minimum(f,np.hypot(xx-bx,(yy-by)*1.15)/250)
            f=cv2.resize(f,(w,h)); sk=lambda q,r,v:np.where((q<r)&(s.skyb>0),v,0).astype(np.uint8); ov(o,sk(f,.95,90),(150,70,30)); ov(o,sk(f,.55,110),(140,80,96))
        ov(o,cv2.min(c,s.skyb),(16,6,5) if PO else (44,20,12),.96)
        if PO:
            for dx,dy,q,cl_,al in((3,-7,1.25,(30,60,150),1.),(2,-4,.8,(40,130,250),1.)): e=cv2.subtract(c,cv2.warpAffine(c,np.float32([[1,0,dx],[0,1,-dy]]),(w,h))); ov(o,cv2.min(cv2.GaussianBlur(e,(0,0),.8),sk(f,q,255)),cl_,al)
        for x,y,r,i in s.rw:
            if (i+int(t*5))%9: cv2.circle(o,(int(x*8),int(y*8)),int(r*8),(90,215,255) if i%4 else (90,110,255),-1,16,3)
        for i,(x,y,r) in enumerate(((1130,235,34),(1350,150,27),(1660,255,30),(480,190,30),(250,285,24))): ball(o,x-22*t+16*math.sin(t*.9+i*1.7),y+12*math.sin(t*1.3+i*2.1),r,t,i+1,L.ORANGE,(r*1.7*math.cos(-.4),r*1.7*math.sin(-.4)) if i%2==0 else(0,0),s.skyb)
        d=10*(ss(0,7,t)-.5)*2; o=cv2.warpAffine(o,np.float32([[1,0,d],[0,1,0]]),(w,h),borderMode=1); j=s.in_.copy(); Z=getattr(s,'G',None); Z and Z[0].lampset(j,Z[1],t,Z[2],Z[3]); ov(j,s.lt,(60,150,255),.20+.07*math.sin(t*9)+.04*math.sin(t*21)); o=mix(j,o,s.inn); return s.warp(o,t)
    def cam(s,t): u=ss(0,7,t); return lerp(1008,1082,u),lerp(690,645,u),lerp(2000,1860,u)
def frame(p,t):
    a,b,c_,T=.9,1.7,2.7,6.6; v=p.cam(t); f=lambda im:p.view(im,*v)
    wipe=lambda t0,t1:lerp(-260,OW+260,ss(t0,t1,t)); edge=lambda X:np.uint8(255*np.clip((X-(XX+(.28*(YY-OH/2))))/3+.5,0,1))
    if t<a: o=f(p.raw); n=0
    elif t<b: X=wipe(a,b-.05); o=mix(f(p.lineart),f(p.raw),edge(X)); n=1; line=X
    elif t<c_: X=wipe(b+.1,c_-.05); o=mix(f(p.col),f(p.lineart),edge(X)); n=2; line=X
    else: o=f(p.live(t-c_)); k=ss(c_,c_+.3,t); o=o if k>=1 else cv2.addWeighted(o,k,f(p.col),1-k,0); n=3
    o=o.copy()
    if a<=t<c_: cv2.line(o,(int(line+.28*OH/2),0),(int(line-.28*OH/2),OH),(30,20,25),9,16)
    c=CP[(p.lab[n])]; o[OH-c.shape[0]-34:OH-34,34:34+c.shape[1]]=c; c=CP[p.cr]; o[34:34+c.shape[0],OW-34-c.shape[1]:OW-34]=c; cv2.rectangle(o,(0,0),(OW-1,OH-1),(30,20,25),22); cv2.rectangle(o,(0,0),(OW-1,OH-1),(214,232,240),12); return o
YY,XX=np.mgrid[0:OH,0:OW].astype(np.float32); CP={}
for q in(Scope,Tower): CP.update({l:cap([l],38) for l in q.lab}); CP[q.cr]=cap([q.cr],24,(214,232,240))
if __name__=='__main__':
    S=[Scope(),Tower()]; D=7.2; F=lambda t:frame(S[int(t//D)],t%D)
    if sys.argv[1]=='s': cv2.imwrite('/tmp/s.jpg',np.vstack([cv2.resize(F(float(t)),(1280,720),interpolation=3) for t in sys.argv[2:]])); sys.exit()
    n=int(2*D*30); t0=time.time(); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','/root/vt/doc7/out/photo to comic test.mp4'],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(cv2.cvtColor(F(i/30),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait(); print(round((time.time()-t0)/n,2),'s a frame')
