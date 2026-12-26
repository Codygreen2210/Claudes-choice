# case-file film engine: photos in depth, papers on a lamp-lit desk, marker, typing, an evidence board seen by a moving camera
import cv2,numpy as np,math,json,os,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H=map(int,os.environ.get("VT_SIZE","1920x1080").split("x")); B='/root/vt/doc6/'; S=B+'src/'
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1.,max(0.,(x-a)/(b-a)))) if b!=a else float(x>=a)
out=lambda u:1-(1-min(1,max(0,u)))**3; lerp=lambda a,b,u:a+(b-a)*u
F=lambda n,s:_font(n,int(s))
@functools.lru_cache(None)
def _font(n,s): return ImageFont.truetype(B+'fonts/'+dict(type='special-elite-400',cond='oswald-600',condl='oswald-400',mark='permanent-marker-400',hand='reenie-beanie-400',cour='courier-prime-400',courb='courier-prime-700')[n]+'.ttf',s)
CREAM=(222,236,240); RED=(38,34,190); INK=(34,32,32)
def fbm(h,w,oct_,seed):
    g=np.random.default_rng(seed); z=0
    for sy,sx,a in oct_: z=z+a*cv2.resize(g.standard_normal((max(2,int(h/sy)+2),max(2,int(w/sx)+2))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    return z/z.std()
TONE=np.zeros((256,1,3),np.uint8)      # old-print tone for the black and white pictures
for v in range(256): u=v/255; q=.035+.90*(u**1.08); TONE[v,0]=[np.clip(q*c*255,0,255) for c in (.905,.965,1.0)]
COL={'bridge','fell','town','aer','crane','owl','sign'}
@functools.lru_cache(None)
def src(n):
    im=cv2.imread(S+n+'.png'); 
    if n[:2] in('p_','n_'): return im
    if n in COL:
        if 1: g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); im=cv2.addWeighted(im,.66,g,.30,-10)
        return im
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); return cv2.LUT(cv2.merge([g]*3),TONE)
@functools.lru_cache(None)
def big(n):    # a larger, gently sharpened copy for full-screen use (plain resampling, nothing invented)
    im=src(n); k=min(2.,2300/im.shape[1]); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(im,(0,0),2.2); return cv2.addWeighted(im,1.55,b,-.55,0)
@functools.lru_cache(None)
def dep(n): p=S+n+'_d.npy'; return np.load(p) if os.path.exists(p) else None
Gy,Gx=np.mgrid[0:H//8+1,0:W//8+1].astype(np.float32)*8
def photo(n,u,a=(.5,.5,1.06),b=(.5,.5,1.16),par=26,w=W,h=H,im=None):
    """one picture filling w x h; u 0..1 moves from a to b (centre x, centre y, zoom); near things slide more than far ones"""
    im=big(n) if im is None else im; ih,iw=im.shape[:2]; e=u*.75+.25*ss(0,1,u); cx,cy,z=[lerp(p,q,e) for p,q in zip(a,b)]; k=max(w/iw,h/ih)*z; d=dep(n)
    hx,hy=w/2/k,h/2/k; X0=np.clip(cx*iw,hx,iw-hx); Y0=np.clip(cy*ih,hy,ih-hy)
    gx,gy=(Gx,Gy) if (w,h)==(W,H) else [v.astype(np.float32)*8 for v in np.mgrid[0:h//8+1,0:w//8+1][::-1]]
    mx=(gx-w/2)/k; my=(gy-h/2)/k
    if d is not None:
        s=iw/d.shape[1]; dd=cv2.remap(d,((mx+X0)/s).astype(np.float32),((my+Y0)/s).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)-.4; q=(e-.5)*2; mx=mx-dd*par*q*iw/1920-mx*dd*.055*(e); my=my-my*dd*.055*(e)
    f=lambda m:cv2.resize(m,(m.shape[1]*8,m.shape[0]*8),interpolation=1)[:h,:w]
    # resize aligns pixel centres: shift back half a cell
    return cv2.remap(im,f((mx+X0).astype(np.float32)),f((my+Y0).astype(np.float32)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def blend(dst,x0,y0,rgb,a):
    h,w=a.shape[:2]; X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(dst.shape[1],x0+w),min(dst.shape[0],y0+h)
    if X1<=X0 or Y1<=Y0: return
    al=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; al=cv2.merge([al]*3); d=dst[Y0:Y1,X0:X1]; r=rgb[Y0-y0:Y1-y0,X0-x0:X1-x0] if isinstance(rgb,np.ndarray) else np.full(al.shape,rgb,np.uint8)
    d[:]=cv2.add(cv2.multiply(r,al,scale=1/255),cv2.multiply(d,cv2.bitwise_not(al),scale=1/255))
# --- desk and board surfaces
@functools.lru_cache(None)
def desk():
    h,w=1500,2700; g=fbm(h,w,((3,240,1),(9,600,1.2),(40,900,1.4),(1.5,60,.4)),2); r=.5+.10*g; im=np.dstack([18+20*r,27+30*r,40+46*r]); 
    for y in(380,820,1230): im[y-2:y+3]*=.45
    im+=fbm(h,w,((2,2,1),),3)[...,None]*1.2; return np.clip(im,0,255).astype(np.uint8)
@functools.lru_cache(None)
def lamp():
    Y,X=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4; r=np.sqrt(((X-900)/1180)**2+((Y-430)/800)**2); a=np.clip(1.16-.78*r**1.55,.16,1.12); return cv2.resize(a,(W,H))
def surface(cx,cy,z,rot=0):
    A=np.float32([[z*math.cos(rot),-z*math.sin(rot),0],[z*math.sin(rot),z*math.cos(rot),0]]); A[:,2]=[W/2,H/2]-A[:,:2]@np.float32([cx*.55+1350,cy*.55+750]); return cv2.warpAffine(desk(),A,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
@functools.lru_cache(None)
def paper(w,h,seed=1,c=(206,222,228)):
    n=fbm(h,w,((2,2,.5),(60,60,1),(260,260,1.6)),seed); im=np.float32(c)*(1+.018*n[...,None]); e=np.minimum(np.minimum(np.arange(w)[None],np.arange(w)[::-1][None]),np.minimum(np.arange(h)[:,None],np.arange(h)[::-1][:,None])); im*= (1-.10*np.exp(-e/18.))[...,None]; return np.clip(im,0,255).astype(np.uint8)
def printed(im,w,bd=.035,c=(226,236,240)):    # white-bordered print
    k=w/im.shape[1]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); b=int(w*bd); return cv2.copyMakeBorder(im,b,b,b,b,cv2.BORDER_CONSTANT,value=c)
_pr={}
def pr(n,w,bd=.035):
    if (n,w,bd) not in _pr: _pr[(n,w,bd)]=printed(src(n),w,bd)
    return _pr[(n,w,bd)]
def deskcam(cam,u): (a,b)=cam; e=u*.7+.3*ss(0,1,u); return [lerp(p,q,e) for p,q in zip(a,b)]
def table(items,cam,u,t):
    """items: dict(im, x,y (world centre), w (world width), r (deg), t0, frm, marks). cam: ((cx,cy,z,rot),(..)). returns frame + item matrices"""
    cx,cy,z,ro=deskcam(cam,u); f=surface(cx,cy,z*1.0,math.radians(ro)); M=[]; c0,s0=math.cos(math.radians(ro)),math.sin(math.radians(ro))
    f=cv2.multiply(f,cv2.merge([lamp()]*3),dtype=cv2.CV_8U)
    for it in items:
        q=(t-it.get('t0',-9))/.26
        if q<=0: M.append(None); continue
        im=it['im'](t) if callable(it['im']) else it['im']; h,w=im.shape[:2]; lift=1-out(q); k=it['w']/w*z*(1+.14*lift); a=math.radians(it.get('r',0)+ro+it.get('spin',5)*lift); fx,fy=it.get('frm',(0,260)); x=(it['x']-cx+fx*lift)*z; y=(it['y']-cy+fy*lift)*z; x,y=x*c0-y*s0+W/2,x*s0+y*c0+H/2
        A=np.float32([[k*math.cos(a),-k*math.sin(a),0],[k*math.sin(a),k*math.cos(a),0]]); A[:,2]=[x,y]-A[:,:2]@np.float32([w/2,h/2]); M.append(A); cor=np.float32([[0,0],[w,0],[w,h],[0,h]])@A[:,:2].T+A[:,2]
        # shadow
        sh=np.zeros((H//4,W//4),np.uint8); off=np.float32([10+46*lift,14+60*lift])*z; cv2.fillConvexPoly(sh,np.round((cor+off)/4*16).astype(np.int32),255,cv2.LINE_AA,4); sg=(3.2+9*lift)*max(.6,z); sh=cv2.GaussianBlur(sh,(0,0),sg); al=cv2.resize(sh,(W,H),interpolation=1); al=cv2.convertScaleAbs(al,alpha=.72*(1-.35*lift)); blend(f,0,0,(8,8,10),al)
        x0,y0=np.floor(cor.min(0)).astype(int)-1; x1,y1=np.ceil(cor.max(0)).astype(int)+1; x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
        if x1<=x0 or y1<=y0: continue
        im2=im
        if k<.55:
            key=(id(im),'m'); 
            if key not in _pr or callable(it['im']): _pr[key]=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
            im2=_pr[key]; A2=A.copy(); A2[:,:2]*=2
        else: A2=A.copy()
        A2[:,2]-=[x0,y0]; o=cv2.warpAffine(im2,A2,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR if k<1.2 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillConvexPoly(m,np.round((cor-[x0,y0])*16).astype(np.int32),255,cv2.LINE_AA,4)
        if it.get('lit',1): o=cv2.multiply(o,cv2.merge([lamp()[y0:y1,x0:x1]*1.0]*3),dtype=cv2.CV_8U)
        blend(f,x0,y0,o,m)
        if it.get('clip'): clipon(f,np.float32([w*it['clip'],0])@A[:,:2].T+A[:,2],a,z*it.get('cs',1))
        if it.get('pin'): pin(f,np.float32([w*.5,h*.03])@A[:,:2].T+A[:,2],z)
        if it.get('tape'):
            for px in it['tape']: tape(f,np.float32([w*px[0],h*px[1]])@A[:,:2].T+A[:,2],a+math.radians(px[2]),z)
    return f,M
def clipon(f,p,a,z):
    c,s=math.cos(a),math.sin(a)
    def P(L): return np.round((np.float32(L)*z@np.float32([[c,s],[-s,c]])+p)*8).astype(np.int32)
    path=lambda x0,x1,y0,y1,n=10:[(x0,y1)]+[(x0,y0)]+[((x0+x1)/2-(x1-x0)/2*math.cos(math.pi*i/n),y0-(x1-x0)/2*math.sin(math.pi*i/n)) for i in range(n+1)]+[(x1,y1)]
    L=[path(-13,13,-14,52),[(13,52)]+[(1+12*math.cos(math.pi*i/8),52+12*math.sin(math.pi*i/8)) for i in range(9)]+[(-11,2)]]
    for q in L: cv2.polylines(f,[P(np.float32(q)+[4,5])],False,(16,18,22),max(2,int(5*z)),cv2.LINE_AA,3)
    for q in L: cv2.polylines(f,[P(q)],False,(150,156,160),max(2,int(4.5*z)),cv2.LINE_AA,3); cv2.polylines(f,[P(np.float32(q)-[1,1])],False,(214,220,224),max(1,int(1.5*z)),cv2.LINE_AA,3)
def pin(f,p,z): x,y=int(p[0]),int(p[1]); r=int(15*z); cv2.circle(f,(x+int(6*z),y+int(9*z)),r,(10,12,14),-1,16); cv2.circle(f,(x,y),r,(40,40,190),-1,16); cv2.circle(f,(x-int(5*z),y-int(5*z)),max(2,int(5*z)),(150,150,240),-1,16)
def tape(f,p,a,z):
    c,s=math.cos(a),math.sin(a); w,h=72*z,25*z; q=np.float32([[-w,-h],[w,-h],[w,h],[-w,h]])@np.float32([[c,s],[-s,c]])+p; m=np.zeros(f.shape[:2],np.uint8); cv2.fillConvexPoly(m,np.round(q*16).astype(np.int32),120,cv2.LINE_AA,4); x0,y0=np.maximum(q.min(0).astype(int)-2,0); x1,y1=q.max(0).astype(int)+3; blend(f,x0,y0,(168,206,216),m[y0:y1,x0:x1])
def at(A,x,y): return A[:,:2]@np.float32([x,y])+A[:,2]
# --- marker work, drawn on the frame through the paper's matrix
def hl(f,A,x0,y,x1,h,u,col=(70,225,250),alpha=.62):
    """yellow highlighter swept from left to right"""
    if A is None or u<=0: return
    x=lerp(x0,x1,out(u)); g=np.random.default_rng(int(x0+y)); n=9; top=[(lerp(x0,x,i/n),y-h/2+g.uniform(-.05,.05)*h) for i in range(n+1)]; bot=[(lerp(x0,x,i/n)-h*.08,y+h/2+g.uniform(-.05,.05)*h) for i in range(n+1)]; q=np.float32(top+bot[::-1])@A[:,:2].T+A[:,2]
    a=np.maximum(np.floor(q.min(0)).astype(int),0); b=np.minimum(np.ceil(q.max(0)).astype(int)+1,[W,H]); 
    if (b<=a).any(): return
    m=np.zeros((b[1]-a[1],b[0]-a[0]),np.uint8); cv2.fillPoly(m,[np.round((q-a)*16).astype(np.int32)],int(255*alpha),cv2.LINE_AA,4); r=f[a[1]:b[1],a[0]:b[0]]; mul=cv2.multiply(r,np.full_like(r,col),scale=1/255); blend(f,a[0],a[1],mul,m)
def ring(f,A,cx,cy,rx,ry,u,col=RED,th=7,seed=1):
    """red grease pencil circle, a bit over one turn"""
    if A is None or u<=0: return
    g=np.random.default_rng(seed); a0=-2.2; n=max(2,int(60*out(u))); P=[]
    for i in range(n+1): a=a0+6.9*i/60; k=1+.05*math.sin(a*1.3+seed)+.045*(i/60); P.append((cx+rx*k*math.cos(a),cy+ry*k*math.sin(a)))
    q=np.float32(P)@A[:,:2].T+A[:,2]; k=math.hypot(A[0,0],A[1,0]); stroke(f,q,col,th)
def stroke(f,q,col,th):
    q=np.round(np.float32(q)*16).astype(np.int32); cv2.polylines(f,[q],False,col,int(th),cv2.LINE_AA,4)
def arrow(f,p,q,u,col=RED,th=7,bend=.18):
    if u<=0: return
    p,q=np.float32(p),np.float32(q); d=q-p; n=np.float32([-d[1],d[0]]); e=out(u); P=[p+d*s+n*bend*4*s*(1-s) for s in np.linspace(0,e,24)]; stroke(f,P,col,th)
    if e>.97: v=P[-1]-P[-4]; v/=np.linalg.norm(v)+1e-6; L=30; [stroke(f,[P[-1],P[-1]-L*np.float32([v[0]*math.cos(a)-v[1]*math.sin(a),v[0]*math.sin(a)+v[1]*math.cos(a)])],col,th) for a in(.55,-.55)]
# --- words
_tx={}
def mask(txt,font,size,track=0):
    k=(txt,font,size,track)
    if k not in _tx:
        f=F(font,size); xs=[0.]; 
        for i in range(len(txt)): xs.append(f.getlength(txt[:i+1])+track*(i+1))
        im=Image.new('L',(int(xs[-1])+size,int(size*1.7))); d=ImageDraw.Draw(im)
        if track: [d.text((xs[i]+4,size*1.25),c,font=f,fill=255,anchor='ls') for i,c in enumerate(txt)]
        else: d.text((4,size*1.25),txt,font=f,fill=255,anchor='ls')
        _tx[k]=(np.array(im),xs)
    return _tx[k]
def text(f,txt,x,y,size,font='type',col=CREAM,a=1.,anchor='l',track=0,shadow=True,n=None):
    if a<=0 or not txt: return 0
    m,xs=mask(txt,font,size,track); 
    if n is not None: n=max(0,min(len(txt),n)); m=m.copy() if n<len(txt) else m; m=m[:,:int(xs[n])+5] if n<len(txt) else m
    if m.shape[1]<1: return xs[-1]
    w=xs[-1]; x0=int(x-(w/2 if anchor=='c' else w if anchor=='r' else 0)); y0=int(y-int(size*1.25)); mm=cv2.convertScaleAbs(m,alpha=a) if a<1 else m
    if shadow: s=cv2.GaussianBlur(cv2.copyMakeBorder(mm,12,12,12,12,0,value=0),(0,0),5); blend(f,x0-10,y0-9,(6,6,8),cv2.convertScaleAbs(s,alpha=1.25))
    blend(f,x0,y0,col,mm); return w
def typed(f,txt,x,y,size,t,t0,cps=26,font='type',col=CREAM,cur=True,anchor='l',a=1.,shadow=True,box=False):
    n=int((t-t0)*cps)
    if n<=0: return
    if box:
        xs=mask(txt,font,size)[1]; w=xs[-1]; x0=int(x-(w/2 if anchor=='c' else 0)); x1=int(x0+xs[min(n,len(txt))])+20; y0,y1=int(y-size*.98),int(y+size*.36); X0=max(0,x0-20); r=f[max(0,y0):y1,X0:x1]; r[:]=cv2.convertScaleAbs(r,alpha=.10); r+=np.uint8(10); shadow=False
    text(f,txt,x,y,size,font,col,a,anchor,0,shadow,n)
def tint(f,k): return cv2.convertScaleAbs(f,alpha=k)
def dark(f,a=.55): return cv2.convertScaleAbs(f,alpha=1-a)
def credit(f,s,a=1.):
    if not s: return
    w=int(mask(s.upper(),'condl',21,1.2)[1][-1]); r=f[H-66:H-26,40:66+w]; r[:]=cv2.convertScaleAbs(r,alpha=.34)
    text(f,s.upper(),52,H-38,21,'condl',(196,206,210),.85*a,track=1.2)
def tag(f,s,t,t0=0):       # place / time stamp
    if t<t0: return
    a=min(1,(t-t0)/.2); cv2.rectangle(f,(56,60),(62,60+int(92*out((t-t0)/.3))),(40,36,200),-1)
# --- paper cards made here (always labelled as such)
@functools.lru_cache(None)
def card(lines,w=1100,h=520,seed=4,ruled=True,font='type',size=54,col=INK,lead=1.45,top=None,c=(206,222,228),align='l'):
    im=paper(w,h,seed,c).copy()
    if ruled: cv2.line(im,(0,96),(w,96),(96,90,200),3); [cv2.line(im,(0,y),(w,y),(198,186,160),2) for y in range(160,h,64)]
    y=(top or 150)
    for li,l in enumerate(lines):
        s=size; co=col; fo=font
        if isinstance(l,tuple): l,s,co,fo=(list(l)+[size,col,font][len(l)-1:])[:4]
        text(im,l,w/2 if align=='c' else 60,y,s,fo,co,.93,'c' if align=='c' else 'l',shadow=False); n_=lines[li+1] if li+1<len(lines) else 0; ns=(n_[1] if isinstance(n_,tuple) and len(n_)>1 else size); y+=int(max(s*.55+ns*.9,ns*lead))
    return im
NG=[np.clip(fbm(H,W,((1.4,1.4,1),(3,3,.5)),40+i)*4.2,-20,20) for i in range(6)]; NP=[np.maximum(n,0).astype(np.uint8) for n in NG]; NM=[np.maximum(-n,0).astype(np.uint8) for n in NG]; NP=[cv2.merge([n]*3) for n in NP]; NM=[cv2.merge([n]*3) for n in NM]; del NG
_Y,_X=np.mgrid[0:H,0:W].astype(np.float32); VG=np.clip(1.04-.50*(((_X-W/2)/W*1.65)**2+((_Y-H/2)/H*1.5)**2)**1.15,.30,1); VG=cv2.merge([(VG*255).astype(np.uint8)]*3); del _X,_Y
def grade(f,i,vig=True):
    if vig: f=cv2.multiply(f,VG,scale=1/255)
    k=1+.012*math.sin(i*.9)*math.sin(i*.37); f=cv2.convertScaleAbs(f,alpha=k); j=(i//2*7)%6; return cv2.subtract(cv2.add(f,NP[j]),NM[j])
_sk={}
RECL=None; _dir={}; _cap={}
FARM_=B+'farm-sfull/'; FARMR=B+'farm-sfix/'
def _index():
    import json
    for e,q in enumerate(json.load(open('/home/claude/claudes-choice/studio/samples/blender/mothsketch/list.json'))):
        if q: _dir.setdefault(('v_' if q[1] else '')+q[0],{})[q[2]]=e
    fx='/home/claude/claudes-choice/studio/samples/blender/mothsketch/fix.json'
    if os.path.exists(fx):
        for e,q in enumerate(json.load(open(fx))):
            if q: _dir.setdefault(('v_' if q[1] else '')+q[0],{})[q[2]]=100000+e
    for n in list(_dir): _dir[n]=(np.array(sorted(_dir[n])),_dir[n])
def slot(e):              # read one drawing straight out of its farm clip (50 drawings a clip)
    fx=e>=100000; q=e-100000 if fx else e; n=24 if fx else 50; c,i=q//n*n+(100000 if fx else 0),q%n; o=_cap.get('o')
    if o is None or o[0]!=c or o[2]>i:
        v=cv2.VideoCapture(f'{FARMR}clip_{c-100000:05d}.mp4' if fx else f'{FARM_}clip_{c:05d}.mp4'); o=[c,v,0]; _cap['o']=o
    while o[2]<i: o[1].grab(); o[2]+=1
    ok,m=o[1].read(); o[2]+=1
    if not ok: raise RuntimeError(f'missing drawing {e} in clip {c}')
    return m
def sk(shot,t):          # one drawing for every frame of the finished video, found by its exact scene time (ms)
    ms=max(0,int(round(t*1000)))
    if os.environ.get('PREV'):
        n=shot.replace('v_',''); im=src('p_'+(n if os.path.exists(S+f'p_{n}.png') else 'hang')); return cv2.resize(im,(1920,1080))[:,420:1500].repeat(2,0)[120:2040] .copy() if shot[:2]=='v_' and 0 else (cv2.resize(cv2.resize(im,(1920,1080))[:,656:1264],(1080,1920)) if shot[:2]=='v_' else cv2.resize(im,(1920,1080))).copy()
    if RECL is not None: RECL.append((shot,ms)); return np.full((H if shot[:2]=='v_' or W>H else 1080,W if shot[:2]=='v_' or W>H else 1920,3),(148,172,184),np.uint8)
    if not _dir: _index()
    L,D=_dir[shot]; q=int(L[np.abs(L-ms).argmin()]); k=(shot,q)
    if abs(q-ms)>40: print('far drawing',shot,ms,q,flush=True)
    if _sk.get('last',(0,0))[0]!=k: _sk['last']=(k,slot(D[q]))
    return _sk['last'][1].copy()
def labcol(f,x0,y0,x1,y1): return (52,58,66) if f[y0:y1:3,x0:x1:3].mean()>95 else (176,170,164)   # dark pencil on cream paper, light on black
def sklabel(f,a=1.): text(f,'DRAWN FROM THE WITNESS REPORTS' if a<1.5 else 'DRAWN FOR THIS FILM',W-52,H-26,24,'condl',labcol(f,W-420,H-60,W-40,H-20),.92,'r',1.2,False)
