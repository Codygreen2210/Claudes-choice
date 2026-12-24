# turns the light/depth/normal layers into a painted frame: swamp haze by distance, light shafts, oil-brush filter, dark line, glowing eyes
import sys,os,json,cv2,numpy as np,math,ctypes,subprocess
from concurrent.futures import ThreadPoolExecutor
T_=os.path.dirname(os.path.abspath(__file__)); SO=os.path.join(os.environ.get('SODIR','/dev/shm'),'kuwa.so')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(T_+'/kuwa.c'): subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',SO+f'.{os.getpid()}',T_+'/kuwa.c','-lm']); os.replace(SO+f'.{os.getpid()}',SO)
K=ctypes.CDLL(SO); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); K.kuwa.argtypes=[fp,fp,fp,fp]+[ctypes.c_int]*3+[ctypes.c_float]+[ctypes.c_int]*2; K.lic.argtypes=[fp,fp,fp]+[ctypes.c_int]*5
NT=int(os.environ.get('TH',2)); PO=ThreadPoolExecutor(NT)
def par(f,h): n=NT*4; list(PO.map(lambda k:f(h*k//n,h*(k+1)//n),range(n)))
def nzz(h,w,s,seed,ax=1.): q=np.random.default_rng(seed); n=q.standard_normal((int(h/s)+4,int(w/s/ax)+4)).astype(np.float32); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); return n/n.std()
FN={}
def fogn(h,w):
    if (h,w) not in FN: FN[(h,w)]=sum(a*nzz(h,w*3,s,k,2.2) for s,a,k in((150,1,1),(70,.6,2),(32,.32,3)))/1.2
    return FN[(h,w)]
# look per shot: fog colour near the horizon / high up, thickness per metre, start, exposure, shadow tint, highlight tint, saturation
DAY=dict(f0=(.155,.190,.105),f1=(.075,.110,.075),k=.034,z0=5.5,ex=1.75,sh=(.012,.030,.028),hi=(1.08,1.0,.78),sat=1.18,sun=(1.0,.80,.36),shaft=.42,mx=.96)
NGT=dict(f0=(.060,.135,.140),f1=(.025,.060,.072),k=.050,z0=4,ex=2.5,sh=(.010,.026,.034),hi=(1.0,1.0,.95),sat=1.10,sun=(.40,.75,.80),shaft=.12,mx=.95)
LK=dict(walk=DAY,rise={**DAY,'k':.036,'ex':2.0},flee={**DAY,'k':.036,'ex':1.9},stare={**DAY,'k':.034,'f0':(.18,.19,.10)},boat={**DAY,'k':.026,'f0':(.21,.21,.12)},boar={**DAY,'k':.040,'ex':1.8},pour={**DAY,'k':.25,'z0':1.2,'ex':1.25,'shaft':.0},stomp={**DAY,'k':.25,'z0':1.2,'ex':1.35,'shaft':.0},film={**DAY,'k':.0065,'z0':10,'ex':1.6,'shaft':.2},
 blind={**NGT,'ex':2.3,'k':.034},camp={**NGT,'ex':1.9},lone={**NGT,'ex':2.7,'k':.042},shoe=dict(f0=(.02,.03,.025),f1=(.02,.03,.025),k=.0,z0=9,ex=1.9,sh=(.010,.022,.020),hi=(1.04,1.0,.86),sat=1.08,sun=(1,.8,.5),shaft=0.,mx=0.))
def load(d,i): c=cv2.imread(f'{d}/{i:04d}_c.png',-1); c=(c[...,::-1].astype(np.float32)/65535)**2*8; z=np.exp((cv2.imread(f'{d}/{i:04d}_z.png',-1).astype(np.float32)-24000)/6000); n=cv2.imread(f'{d}/{i:04d}_n.png').astype(np.float32)/127.5-1; return c,z,n
def paint(shot,c,z,n,ex,i,fps,W=1920,H=1080):
    k=LK[shot]; h,w=z.shape; t=i/fps; hor=(1-ex['L'][0][1]) if 0 else .5+math.tan(ex['pit'])*ex['lens']/36*(max(W,H)/H); hor=1-hor if 0 else hor
    Y=np.linspace(0,1,h,dtype=np.float32)[:,None]; up=np.clip((hor-Y)/.55,0,1); fc=(np.float32(k['f0'])*(1-up[...,None])+np.float32(k['f1'])*up[...,None])*np.ones((1,w,1),np.float32)
    sx=None
    for l in ex['L']:
        if l[5] in('sun','moon') and l[2]>0: sx=(l[0]*w,(1-l[1])*h); X=np.arange(w,dtype=np.float32)[None]; r2=((X-sx[0])/w)**2+(((Y*h-sx[1])/w)*1.2)**2; g=np.exp(-r2/.075)*l[4]; fc=fc+np.float32(k['sun'])*g[...,None]*(.40 if l[5]=='sun' else .10)
    f=1-np.exp(-np.clip(z-k['z0'],0,None)*k['k']); a=ex['yaw']*w*1.1*(ex['lens']/36); fn=fogn(h,w); sh=int(w+(a+t*9)%(w*.95)); dr=fn[:,sh:sh+w]; low=np.exp(-np.abs(Y-hor)*5.5); f=np.clip(f*(1+.16*dr*(.4+low))+.12*np.clip(dr+.2,0,2)*low*np.clip((z-5)/10,0,1),0,k['mx'])[...,None]
    o=c*(1-f)+fc*f
    if k['shaft'] and sx:                    # light shafts: smear the open sky away from the light
        q=cv2.resize(np.clip(z/38-.35,0,1)*np.clip(1.2-np.abs((np.arange(w)[None]-sx[0])/w)*1.1,0,1).astype(np.float32),(w//4,h//4),interpolation=cv2.INTER_AREA); s=q.copy(); cx,cy=sx[0]/4,sx[1]/4
        for p in(1.035,1.07,1.14,1.28): M=np.float32([[p,0,cx-p*cx],[0,p,cy-p*cy]]); s=.5*s+.5*cv2.warpAffine(s,M,(w//4,h//4),flags=1,borderMode=cv2.BORDER_REPLICATE)
        s=cv2.resize(cv2.GaussianBlur(s,(0,0),1.2),(w,h),interpolation=1); o=o+np.float32(k['sun'])*(k['shaft']*s*(.75+.25*np.clip(dr,-1,1)))[...,None]*np.clip((z-3.5)/11,0.04,1)[...,None]
    if 'mz' in ex and ex['mz']>.01: o=o*(1+1.2*ex['mz'])+np.float32([.30,.20,.08])*ex['mz']*f
    # tone: soft shoulder, cool shadows, warm lights
    o=o*k['ex']; o=o*(1+o*.10)/(1+o*.62); L=o@np.float32([.27,.62,.11]); o=L[...,None]+(o-L[...,None])*k['sat']; o=np.clip(o,0,1)**(1/2.05); o=o*o*(3-2*o)*.42+o*.58-.012; L=np.clip(o@np.float32([.27,.62,.11]),0,1)[...,None]; o=o+np.float32(k['sh'])*(1-L)**3*2.0; o=o*(1+(np.float32(k['hi'])-1)*L); o=np.clip(o,0,1.05)
    m=lambda a,i_=cv2.INTER_CUBIC:cv2.resize(a.astype(np.float32),(W,H),interpolation=i_); I=np.ascontiguousarray(m(o)); lz=np.log(np.clip(z,.05,400)).astype(np.float32)
    lap=np.abs(cv2.Laplacian(cv2.medianBlur(lz,5),cv2.CV_32F)); e=np.clip((lap-.09)*3,0,1); nb=cv2.medianBlur(n,5); ng=np.sqrt(sum(cv2.Sobel(nb[...,j],5,1,0)**2+cv2.Sobel(nb[...,j],5,0,1)**2 for j in range(3))); e=np.maximum(e,np.clip((ng-1.7)*.25,0,.45))*np.clip(1.25-np.log(np.clip(z,1,200)/ (1 if shot in('pour','stomp','shoe') else 4))*.42,.0,1)*(1-f[...,0])**1.6*np.clip(1.6-o.max(2)*1.2,0,1)
    g=I@np.float32([.3,.5,.2]); g=cv2.GaussianBlur(g,(0,0),1.6); gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1); jt=(i%6)*17; T=np.dstack([cv2.GaussianBlur(a,(0,0),5.0) for a in(gx*gx,gx*gy,gy*gy)]); wn=nzz(H//4+30,W//4+30,26,5); wa=cv2.resize(wn[jt//8:jt//8+H//4,:W//4],(W,H)); T[...,1]+=wa*2.0e-4; T[...,0]+=np.abs(wa)*1.5e-4+1e-5; T=np.ascontiguousarray(T.astype(np.float32))
    det=ex.get('keep',None); rs=np.full((H,W),1.,np.float32); rs*=np.clip(m(np.clip(.62+.16*lz,.55,1.25)),.55,1.25)
    if shot in('pour','stomp','shoe'): rs[:]=.85
    for p in ex.get('eyes_px',[]): x,y,r=p; cv2.circle(rs,(int(x),int(y)),int(r),.25,-1); 
    if ex.get('eyes_px'): rs=cv2.GaussianBlur(rs,(0,0),8)
    A=np.empty_like(I); par(lambda a,b:K.kuwa(I,T,rs,A,H,W,8,260.,a,b),H)
    A=A*.86+I*.14                                          # keep a little of the crisp under-drawing
    no=np.random.default_rng(100+i%5).standard_normal((H,W)).astype(np.float32); B=np.empty_like(no); par(lambda a,b:K.lic(no,T,B,H,W,13,a,b),H); B/=B.std(); b2=cv2.GaussianBlur(B,(0,0),.8); imp=(np.roll(b2,1,0)-np.roll(b2,-1,0))*.6+b2*.5; Lm=A@np.float32([.3,.55,.15]); A*=(1+.040*imp*(.45+.9*np.clip(Lm,0,1)))[...,None]
    wx,wy=(nzz(H//4,W//4,9,20+i%4)*1.1),(nzz(H//4,W//4,9,30+i%4)*1.1); XX,YY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); e2=cv2.remap(cv2.GaussianBlur(m(e,1),(0,0),.7),XX+cv2.resize(wx,(W,H)),YY+cv2.resize(wy,(W,H)),1); e2*=np.clip(.75+.35*B,.1,1.2); A*=(1-.55*np.clip(e2,0,1))[...,None]; A+=np.float32([.010,.022,.020])*np.clip(e2,0,1)[...,None]
    A=np.clip(A,0,1)
    # glows on top of the paint
    S=max(W,H)/1920
    def glow(x,y,r,col,a): 
        R=int(r*3.4); x0,y0,x1,y1=max(0,int(x-R)),max(0,int(y-R)),min(W,int(x+R)),min(H,int(y+R))
        if x1-x0<2 or y1-y0<2: return
        yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))[...,None]*np.float32(col)*a; A[y0:y1,x0:x1]=1-(1-A[y0:y1,x0:x1])*(1-np.clip(g,0,1))
    for x,y,r in ex.get('eyes_px',[]): glow(x,y,r*3.4,(.95,.55,.06),.42*ex.get('E',1)); glow(x,y,r*1.15,(1,.80,.25),.75*ex.get('E',1)); 
    for l in ex['L']:
        if l[5] in('fire','lamp') and l[2]>0 and l[4]>.02: glow(l[0]*W,(1-l[1])*H,l[6]*2.6*S,(1,.50,.14),.30*l[4]); glow(l[0]*W,(1-l[1])*H,l[6]*.9*S,(1,.72,.32),.38*l[4])
    vg=1-.30*(((XX-W/2)/W*1.5)**2+((YY-H/2)/H*1.35)**2)**1.2; A=np.clip(A*vg[...,None],0,1); return (A[...,::-1]*255+.5).astype(np.uint8)
def eyes(ex,z,W,H):          # which eyes are really visible to the camera
    o=[]
    for key in('eL','eR'):
        p=ex.get('P',{}).get(key)
        if not p or p[2]<=0 or not ex.get('E') or not(0<p[0]<1 and 0<p[1]<1): continue
        h,w=z.shape; x,y=p[0]*w,(1-p[1])*h; q=z[max(0,int(y)-2):int(y)+3,max(0,int(x)-2):int(x)+3]
        if q.size and q.min()>p[2]-.09 and ex.get('face',1)>.15: o.append((p[0]*W,(1-p[1])*H,max(2.2,.0255/p[2]*ex['lens']/36*max(W,H))))
    ex['eyes_px']=o
if __name__=='__main__':
    shot=sys.argv[1]; vt=shot.startswith('v_'); s=shot[2:] if vt else shot; D=f'/root/vt/doc4/thumb/art/{shot}'; J=json.load(open(D+'/info.json')); W,H=(1080,1920) if vt else (1920,1080)
    for i in map(int,sys.argv[2].split(',')): c,z,n=load(D+'/r',i); ex=J['info'][str(i)]; eyes(ex,z,W,H); cv2.imwrite(D+f'/{i:04d}.jpg',paint(s,c,z,n,ex,i,J['fps'],W,H),[1,95])
