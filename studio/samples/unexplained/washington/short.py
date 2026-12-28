# the Short, drawn tall: every scene is staged inside the middle 1215 px of the 4K comic page, then cut to 1080x1920
import sys,os,json,math,subprocess,functools; sys.path.insert(0,'/root/vt/doc7/tools'); import film as F,cs as S,cv2,numpy as np; from cs import *; from scenes import blip,GRN,WHT
F.CUR[:]=[0,1e9]; WJ=json.load(open('/root/vt/doc7/voS/words.json')); WD=WJ['words']; TOTAL=WJ['total']; NF=round(TOTAL*30); CW=1215
def w(b,q,k=0,e=0): return [x for x in WD if x[3]==b and x[0].lower().strip('.,?!:')==q.lower()][k][2 if e else 1]
st=lambda b:WJ['starts'][b][0]; en=lambda b:WJ['starts'][b][1]
def cut(o,xc=1920,cy=1080,hh=2160.):          # hh = how much height is shown
    k=1920/hh; M=np.float32([[k,0,540-xc*k],[0,k,960-cy*k]]); return cv2.warpAffine(o,M,(1080,1920),flags=cv2.INTER_AREA if k<.7 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) if k>=.95 else cv2.resize(cv2.warpAffine(o,np.float32([[1,0,CW/2*hh/2160-xc],[0,1,hh/2-cy]]),(int(CW*hh/2160),int(hh)),borderMode=cv2.BORDER_REPLICATE),(1080,1920),interpolation=cv2.INTER_AREA)
VB=((1600,330,66),(1900,260,88),(1470,600,60),(2190,470,78))
def lines(o,t,th=.80,n=26,sp=3600):
    r=np.random.default_rng(7); d=np.float32([math.cos(th),math.sin(th)]); q=np.float32([-d[1],d[0]])
    for i in range(n): a=r.uniform(-1500,1500); L_=r.uniform(260,760); s=(r.uniform(0,3600)+sp*t*r.uniform(.8,1.2))%3600-1800; p=np.float32([1920,1080])+q*a+d*s; wd=r.uniform(3,7); paint(o,[p,p+d*L_*.5+q*wd,p+d*L_,p+d*L_*.5-q*wd],(214,150,90),.8)
def chase(t,u=0.,vis=(1,1,1,1),s=.405):
    o=air(t,lines=False,speed=1.4); lines(o,t)
    for i,(x,y,r) in enumerate(VB): ball(o,x+34*math.sin(t*1.1+i*2),y+30*math.sin(t*1.4+i),r*1.12,t,40+i,BLU,(r*1.45,r*1.5),v=vis[i])
    jetput(o,t,70-50*u+26*math.sin(t*2.1),500-60*u,s,rot=-1.02,gv=.3*min(1,sum(vis))); return cut(o,1920+12*math.sin(t*7),1080+9*math.sin(t*9),2110-110*u)
def twojets(t,u):
    o=air(t,lines=False,speed=1.3); lines(o,t); jetput(o,t*.9,250,-520-90*u,.24,rot=-1.02,gv=0,ph=2.); jetput(o,t,20-40*u,210-110*u,.42,rot=-1.02,gv=0.); return cut(o,1920,1080,2120-90*u)
DOT=[blip(.42,.30),blip(.52,.22),blip(.35,.10),blip(.60,.35),blip(.55,.05),blip(.30,.24),blip(.47,.12),blip(.62,.18)]
def scope(t,u,grow=1,jet=None):
    b=[[*q[:4],ss(.10+.16*i,.24+.16*i,t) if grow else 1,0] for i,q in enumerate(DOT)]; ex=[]
    if jet is not None: ex=[(W*.5+(-.72+1.25*jet+dx)*575,H*.47-(-.62+1.15*jet+dy)*575,17,WHT,1.,1.) for dx,dy in((0,0),(-.10,.03))]
    return cut(bigscope(t,int(t*30),b,.5,.47,.266+.006*u,ph=.30,spin=2.6,extra=ex),1920,1050,2060-60*u)
def pil(t,u,x0=1500,x1=1640,hh=2100): return cut(pilot(t,3.,z=(1.,1.03)),lerp(x0,x1,u),1090,hh)
def panel(o,xc,cy,w_,h):       # a crop w_ wide (4K px) drawn 1080 wide and h tall
    hh=w_*h/1080.; k=1080/w_; return cv2.warpAffine(cv2.GaussianBlur(o,(0,0),.55/k*.6) if k<.6 else o,np.float32([[k,0,540-xc*k],[0,k,h/2-cy*k]]),(1080,int(h)),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def page2(a,b,g=22):            # two stacked panels with a black gutter and a thin white edge, like a comic page
    f=np.zeros((1920,1080,3),np.uint8); f[:]=(14,9,13); f[:a.shape[0]]=a; f[1920-b.shape[0]:]=b; y=a.shape[0]; f[y:y+7]=(235,240,245); f[1920-b.shape[0]-7:1920-b.shape[0]]=(235,240,245); return f
def scopes(t,u,grow,jet,kind):
    b=[[*q[:4],ss(.10+.16*i,.24+.16*i,t) if grow else 1,0] for i,q in enumerate(DOT)]; ex=[] if jet is None else [(W*.5+(-.72+1.30*jet+dx)*950,H*.5-(-.62+1.12*jet+dy)*950,26,WHT,1.,1.) for dx,dy in((0,0),(-.10,.03))]
    a=panel(bigscope(t,int(t*30),b,.5,.5,.44,ph=.30,spin=2.6,extra=ex),1920,1080,2590-90*u,900); q=panel(crew(t,((1024,590,2040),(1024,590,2040))),lerp(1330,2350,u),1080,2330,994) if kind=='crew' else panel(S.jets(t+2),1560,1080,2330,994); return page2(a,q)
def pilots(t,u): return page2(panel(pilot(t,3.,z=(1.,1.03)),1730-50*u,1080,2060-60*u,1130),panel(jetchase(t+2),1640,1080,3040-60*u,764))
def pilpan(t,u): e=ss(.22,.80,u); return cut(pilot(t,3.,z=(1.,1.02)),lerp(1300,2620,e),1080,2120)
def crewpan(t,u,x0,x1,hh=1900): return cut(crew(t,((1024,590,2040),(1024,590,2040))),lerp(x0,x1,ss(0,1,u)),1130,hh)
def face(n,t,u,xc,hh=2120): return cut(close(n,t,2.6),xc,1080,hh-60*u)
def logp(t,u,T,T0):
    im=F.page(1376); k=.93+.10*u; r=math.radians(-1.2); cx,cy=(880,560); o=np.empty((1920,1080,3),np.uint8); M=np.float32([[k*math.cos(r),-k*math.sin(r),0],[k*math.sin(r),k*math.cos(r),0]]); M[:,2]=np.float32([540,840])-M[:,:2]@np.float32([cx,cy]); o=cv2.warpAffine(im,M,(1080,1920),flags=1,borderMode=cv2.BORDER_CONSTANT,borderValue=(24,30,38)); a=ss(T0,T0+.5,T)
    if a>0: P=np.float32([[494,384],[494+870*a,384],[494+870*a,458],[494,458]])@M[:,:2].T+M[:,2]; q=o.copy(); cv2.fillConvexPoly(q,np.int32(P),(70,225,255),16); o=cv2.multiply(o,q,scale=1/255.) if 0 else cv2.min(o,cv2.addWeighted(q,.92,o,.08,0))
    y,x=np.mgrid[0:240,0:135].astype(np.float32); v=cv2.resize(np.clip(1.10-.000030*((x-67)**2*2.0+(y-100)**2),.45,1.0),(1080,1920)); return cv2.convertScaleAbs(o*v[...,None])
def warmp(t,u,on):
    o=S.warm(0,t+4,1.,1.,0.,min(1.2,on),min(1.2,max(0,on-.25)),0,0); return cut(o,lerp(1150,1700,ss(0,1,u)),1190,1900)
def film_(t0,t,u): f=F.screen(F.vframe(F.SAM,t0+t,F.SF),None,1.0); return cut(f,1920,1060,1980-90*u)
# ---- words on screen, comic style
@functools.lru_cache(400)
def wm(s,size): return S._cap(s,size,'comicb')
def tag(f,s,x,y,size,T,T0,hot=0,c=0):
    n=int((T-T0)*30)
    if n<=0: return
    m,xs=wm(s,size); w_=int(xs[-1]); x=int(540-w_/2) if c else x; p=int(size*.36); u=ss(0,.12,T-T0); y0,y1=int(y-size*.98),int(y+size*.36); x0=x-p; x1=int(lerp(x0+2*p,x+w_+p,u)); cv2.rectangle(f,(x0+9,y0+9),(x1+9,y1+9),(14,9,13),-1); cv2.rectangle(f,(x0,y0),(x1,y1),(14,9,13),-1); cv2.rectangle(f,(x0+5,y0+5),(x1-5,y1-5),(60,190,255) if hot else (92,226,255),-1); n=min(n,len(s)); q=m[:,:int(xs[n])+4]; lay2(f,x-2,int(y-size*1.10),q,(24,16,22))
def lay2(f,x,y,m,c):
    x0,y0=max(0,x),max(0,y); m=m[y0-y:y0-y+1920-y0,x0-x:x0-x+1080-x0]
    if m.size: r=f[y0:y0+m.shape[0],x0:x0+m.shape[1]]; k=cv2.merge([m]*3); r[:]=cv2.add(cv2.multiply(np.full_like(r,c),k,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k),scale=1/255))
CAP=[];cur=[]
for x in WD:
    if cur and (x[3]!=cur[-1][3] or x[1]-cur[-1][2]>.25 or len(' '.join(q[0] for q in cur+[x]))>17 or cur[-1][0][-1] in '.,?!'): CAP.append(cur); cur=[]
    cur.append(x)
CAP.append(cur)
def caps(f,T,y=1395):
    for j,c in enumerate(CAP):
        e=CAP[j+1][0][1]-.05 if j+1<len(CAP) else c[-1][2]+.8
        if c[0][1]-.05<=T<min(e,c[-1][2]+.5):
            s=' '.join(q[0] for q in c).upper().rstrip(',.'); size=92
            while wm(s,size)[1][-1]>960: size-=4
            z=1+.10*(1-min(1,(T-c[0][1]+.05)/.1)); sz=int(size*z); m,xs=wm(s,sz); m=cv2.copyMakeBorder(m[:,:int(xs[-1])+8],16,16,16,16,cv2.BORDER_CONSTANT,value=0); x=int(540-m.shape[1]/2); yy=y-int(sz*1.1); ink_=cv2.dilate(m,cv2.getStructuringElement(2,(25,25))); lay2(f,x+4,yy+5,ink_,(10,6,10)); lay2(f,x,yy,m,(250,253,255)); i=0
            now=max([v for v,q in enumerate(c) if q[1]-.03<=T] or [0])
            for v,q in enumerate(c):
                L_=len(q[0]); 
                if v==now: a,b=int(xs[min(i,len(xs)-1)])+16,int(xs[min(i+L_,len(xs)-1)])+16; mm=np.zeros_like(m); mm[:,a:b]=m[:,a:b]; lay2(f,x,yy,mm,(40,214,255))
                i+=L_+1
def label(f,s): m,xs=F.mask(s,'condl',26,1.2); w_=int(xs[-1]); r=f[178:216,44:64+w_]; r[:]=cv2.convertScaleAbs(r,alpha=.34); lay2(f,54,int(204-26*1.0)-4,m[:,:w_+4],(222,222,218))
DR='DRAWN FROM THE WITNESS REPORTS'; SH=[]
def add(a,b,fn,lab=DR,ex=None,n=''): SH.append((a,b,fn,lab,ex,n))
A2,A3,A4,A5,A6,A7=[st(f's{i}')-.12 for i in range(2,8)]
sc=w('s2',"airport's")-.15; je=w('s2','so')-.12; th=w('s2','They')-.12
add(0,A2,lambda t,u,T:chase(t+.6,u),ex=lambda f,T:[tag(f,'WASHINGTON, DC',60,330,74,T,.35,1),tag(f,'JULY 1952',60,440,60,T,1.3)],n='chase')
add(A2,je,lambda t,u,T:scopes(t,u,1,None,'crew'),ex=None,n='scope')
add(je,th,lambda t,u,T:twojets(t+1,u),n='jets')
add(th,A3,lambda t,u,T:scopes(t+3,u,0,ss(0,1,u),'jets'),ex=lambda f,T:tag(f,'NOTHING THERE',0,330,88,T,w('s2','see')-.2,1,1),n='scope')
four=w('s3',"It's")-.12; go=w('s3','goes')-.35; cl=w('s3','and',1)-.12
add(A3,go,lambda t,u,T:pilots(t,u),n='pilot'); add(go,A4,lambda t,u,T:chase(t+5,u),n='chase')
rq=w('s4','asked')-.12; ar=w('s4',"They're")-.18; nb=w('s4','And',1)-.15; km=(A4+rq)/2
add(A4,rq,lambda t,u,T:crewpan(t,u,1100,2500),n='room')
add(rq,ar,lambda t,u,T:face('back',t,u,1750),n='room')
add(ar,nb,lambda t,u,T:pilpan(t,u),ex=lambda f,T:tag(f,"FROM A RADAR ROOM WITNESS",60,330,50,T,ar+.25),n='pilot')
add(nb,A5,lambda t,u,T:crewpan(t+3,u,2900,1000),n='room')
lo=w('s5','Lights')-.1
add(A5,lo+1.15,lambda t,u,T:logp(t,u,T,lo),'PROJECT BLUE BOOK CASE FILE. NATIONAL ARCHIVES',ex=lambda f,T:tag(f,'THE REAL LOG',60,330,84,T,A5+.2,1),n='doc')
add(lo+1.15,A6,lambda t,u,T:chase(t+9,u,tuple(1-ss(.15+.30*i,.28+.30*i,t) for i in range(4))),n='out')
wa=w('s6','warm')-.25; bu=w('s6','But')-.12
add(A6,wa,lambda t,u,T:film_(30,t,u),'AIR FORCE FILM, JULY 31, 1952. NATIONAL ARCHIVES',ex=lambda f,T:tag(f,'REAL FILM, 1952',60,330,76,T,A6+.15,1),n='reel')
add(wa,bu,lambda t,u,T:warmp(t,u,t*1.5),'DRAWN FOR THIS VIDEO',ex=lambda f,T:tag(f,'WARM AIR?',0,330,96,T,wa+.1,1,1),n='warm')
di=w('s6',"didn't")-.3
add(bu,A7,lambda t,u,T:face('young',t,u,1640) if t<(A7-bu)*.5 else face('right',t-(A7-bu)*.5,u,1500),n='room')
so=w('s7','So')-.12
add(A7,so,lambda t,u,T:logp(t+1,u,T,A7-1) if t<(so-A7)*.45 else film_(44,t,u),'PROJECT BLUE BOOK FILE AND 1952 AIR FORCE FILM. NATIONAL ARCHIVES',ex=lambda f,T:[tag(f,'FULL EPISODE',0,330,110,T,w('s7','full')-.5,1,1),tag(f,'ON THE CHANNEL',0,460,76,T,w('s7','full')-.1,0,1)],n='doc')
add(so,TOTAL+.1,lambda t,u,T:chase(.6-(TOTAL-T),1-u),ex=lambda f,T:tag(f,'WHAT WAS IT?',0,330,104,T,w('s7','chasing')-.3,1,1),n='chase')
CUT=[round(a*30) for a,*_ in SH]+[NF]
def frame(i):
    T=i/30; j=max(q for q in range(len(SH)) if CUT[q]<=i); a,b,fn,lab,ex,n=SH[j]; F.CUR[:]=[a,b]; f=fn(max(0,T-a),min(1,max(0,(T-a)/(b-a))),T); f=np.ascontiguousarray(f); label(f,lab); ex and ex(f,T); caps(f,T,1530 if n=='scope' else 1395); return f
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); o=f'/root/vt/doc7/segS/{a:05d}.mp4'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','16','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',o+'.t.mp4'],stdin=subprocess.PIPE)
    for i in range(a,min(b,NF)): p.stdin.write(cv2.cvtColor(frame(i),4).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(o+'.t.mp4',o); print('ok',a,b)
