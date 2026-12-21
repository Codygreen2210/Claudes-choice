# manga engine: panels that slam in, 2.5D depth warp, ink flames, speed lines, dust, cracks, big sound words, caption boxes
import cv2,numpy as np,math,glob,os
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H=1080,1920; M='/root/vt/manga/'; RED=(22,0,222); INK=(12,10,12); PAP=(246,248,248)
_c={}
def lay(n,alpha=True):
    if n not in _c: _c[n]=cv2.imread(M+f'lay/{n}.png',-1 if alpha else 1)
    return _c[n]
def dep(n):
    if n+'_d' not in _c: _c[n+'_d']=np.load(M+f'lay/{n}_d.npy')
    return _c[n+'_d']
def mip(im,key,s):
    if s>=.62: return im,1.
    k=.5 if s>.31 else .25; q=(key,k)
    if q not in _c: _c[q]=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    return _c[q],k
def blend(dst,x0,y0,rgb,a):
    h,w=a.shape; X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(dst.shape[1],x0+w),min(dst.shape[0],y0+h)
    if X1<=X0 or Y1<=Y0: return
    r=rgb[Y0-y0:Y1-y0,X0-x0:X1-x0]; al=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; al=cv2.merge([al]*3); d=dst[Y0:Y1,X0:X1]
    d[:]=cv2.add(cv2.multiply(r,al,scale=1/255),cv2.multiply(d,cv2.bitwise_not(al),scale=1/255))
def paste(dst,im,cx,cy,s=1.,rot=0.,flip=False,alpha=1.,key=None,anchor=(.5,.5),stretch=1.):
    if s<=0 or alpha<=0: return
    if key: im,k=mip(im,key,s); s=s/k
    h,w=im.shape[:2]; ax,ay=w*anchor[0],h*anchor[1]; c,sn=math.cos(math.radians(rot)),math.sin(math.radians(rot)); fx=-1 if flip else 1
    A=np.array([[s*c*fx,-s*sn*stretch],[s*sn*fx,s*c*stretch]]); cor=np.array([[-ax,-ay],[w-ax,-ay],[-ax,h-ay],[w-ax,h-ay]])@A.T+[cx,cy]
    x0,y0=np.floor(cor.min(0)).astype(int); x1,y1=np.ceil(cor.max(0)).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,dst.shape[1]),min(y1,dst.shape[0])
    if x1<=x0 or y1<=y0: return
    t=np.array([cx-x0,cy-y0])-A@np.array([ax,ay]); o=cv2.warpAffine(im,np.hstack([A,t[:,None]]).astype(np.float32),(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    a=o[...,3]; 
    if alpha<1: a=cv2.convertScaleAbs(a,alpha=alpha)
    blend(dst,int(x0),int(y0),o[...,:3],a)
def view(im,cx,cy,z,w=W,h=H,d=None,dx=0,dy=0,dz=0,rot=0):
    """crop of a big drawing centred on (cx,cy) at zoom z; with a depth map, near parts slide more than far ones"""
    if d is None: A=np.float32([[z*math.cos(rot),-z*math.sin(rot),0],[z*math.sin(rot),z*math.cos(rot),0]]); A[:,2]=[w/2,h/2]-A[:,:2]@np.float32([cx,cy]); return cv2.warpAffine(im,A,(w,h),flags=cv2.INTER_AREA if z<.7 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    q=4; Y,X=np.mgrid[0:h//q+1,0:w//q+1].astype(np.float32); X=(X*q-w/2)/z; Y=(Y*q-h/2)/z; mx=X+cx; my=Y+cy; dd=cv2.remap(d,mx/4,my/4,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.45
    mx=mx-dd*dx-X*dd*dz; my=my-dd*dy-Y*dd*dz; full=lambda m:cv2.resize(m,((w//q+1)*q,(h//q+1)*q),interpolation=cv2.INTER_LINEAR)[:h,:w]
    k=1.5; return cv2.remap(im,full(mx)-k*0,full(my),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def flutter(im,t,ax,ay,sgn,amp=26,k=.018,sp=9,reach=420):
    """scarf wave: only the red cloth moves, more the farther it is from the neck (ax,ay)"""
    key=('fl',id(im),ax,ay)
    if key not in _c:
        c=im[...,:3].astype(int); r=((c[...,2]>90)&(c[...,2]-c[...,0]>70)&(im[...,3]>0)).astype(np.uint8); r=cv2.dilate(r,np.ones((61,61),np.uint8)); h,w=r.shape; Y,X=np.mgrid[0:h,0:w].astype(np.float32); D=np.clip(((X-ax)*sgn-40)/reach,0,1.6)*r; _c[key]=(cv2.GaussianBlur(D.astype(np.float32),(0,0),14),X,Y)
    D,X,Y=_c[key]; s=np.abs(X-ax); return cv2.remap(im,X+D*amp*.35*np.sin(s*k*.8-t*sp+1).astype(np.float32),Y+D*amp*np.sin(s*k-t*sp).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
ease=lambda u:(lambda u:u*u*(3-2*u))(min(1,max(0,u))); out=lambda u:1-(1-min(1,max(0,u)))**3
def lerp(a,b,u): return a+(b-a)*u
def panel(cv,poly,content,t,t0,frm=(0,0),bw=9,dur=.17,bc=INK):
    """content: image the size of the polygon's bounding box, or a function (w,h)->image. Slams in at t0."""
    if t<t0: return
    p=np.float32(poly); x0,y0=np.floor(p.min(0)).astype(int); x1,y1=np.ceil(p.max(0)).astype(int); w,h=int(x1-x0),int(y1-y0); im=content(w,h) if callable(content) else content
    u=(t-t0)/dur; s=1.0; off=np.float32([0,0])
    if u<1: s=1+.30*(1-out(u)); off=np.float32(frm)*(1-out(u))
    elif u<2: s=1-.018*math.sin((u-1)*math.pi)
    c=np.float32([(x0+x1)/2,(y0+y1)/2]); A=np.float32([[s,0,c[0]+off[0]-s*w/2],[0,s,c[1]+off[1]-s*h/2]]); q=(p-c)*s+c+off
    im2=cv2.warpAffine(im,A,(W,H)) if s!=1 or off.any() else None; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4)
    if im2 is None: im2=np.zeros((H,W,3),np.uint8); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x1),min(H,y1); im2[Y0:Y1,X0:X1]=im[Y0-y0:Y1-y0,X0-x0:X1-x0]
    blend(cv,0,0,im2,m); cv2.polylines(cv,[np.round(q*16).astype(np.int32)],True,bc,bw,cv2.LINE_AA,4)
def tri(cv,pts,col): cv2.fillPoly(cv,[np.round(np.float32(pts)*16).astype(np.int32)],col,cv2.LINE_AA,4)
def radial(cv,cx,cy,r,seed,n=120,col=INK,wmax=.018,jit=.35,sq=1.25):
    g=np.random.default_rng(seed); R=2400
    for a in np.sort(g.random(n))*6.2832:
        w=g.random()*wmax+.003; r0=r*(1+jit*g.random()); d=lambda b,q:(cx+math.cos(b)*q,cy+math.sin(b)*q*sq); tri(cv,[d(a,r0),d(a-w,R),d(a+w,R)],col)
def streaks(cv,ang,seed,n=60,col=INK,wmax=9,L=(500,1700),clear=None):
    g=np.random.default_rng(seed); h,w=cv.shape[:2]; c,s=math.cos(ang),math.sin(ang); D=math.hypot(w,h)
    for _ in range(n):
        o=(g.random()-.5)*D
        if clear and abs(o)<clear*g.uniform(.8,1.25): continue
        p=(g.random()-.5)*D*1.2; l=g.uniform(*L); k=g.random()**2*wmax+1; x,y=w/2-s*o+c*p,h/2+c*o+s*p; tri(cv,[(x-c*l/2,y-s*l/2),(x-s*k/2,y+c*k/2),(x+c*l/2,y+s*l/2),(x+s*k/2,y-c*k/2)],col)
def _noise():
    if 'N' not in _c:
        g=np.random.default_rng(4); z=0
        for o,a in((4,1.),(8,.42),(16,.10)):
            b=g.random((o,o)).astype(np.float32); b=np.tile(b,(3,3)); b=cv2.resize(b,(1536,1536),interpolation=cv2.INTER_CUBIC)[512:1024,512:1024]; z=z+a*b
        z=(z-z.min())/(z.max()-z.min()); _c['N']=(np.argsort(np.argsort(z.ravel())).reshape(z.shape)/z.size).astype(np.float32)
    return _c['N']
def flames(w,h,t,ang=0,sp=520,stretch=3.2,scale=1.,dark=.30,seed=0):
    N=_noise(); q=2; Y,X=np.mgrid[0:h//q+1,0:w//q+1].astype(np.float32)*q; c,s=math.cos(ang),math.sin(ang); u=(X*c+Y*s)/scale; v=(-X*s+Y*c)/scale
    wv=lambda a,b:cv2.remap(N,np.mod(a,512).astype(np.float32),np.mod(b,512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    b=wv((u-sp*.6*t/scale)/stretch*.7+seed*77,v*.7+31); f=wv((u-sp*t/scale)/stretch+b*120,v+b*150+seed*50); f=cv2.GaussianBlur(f,(0,0),3)
    gx=cv2.Sobel(f,cv2.CV_32F,1,0,scale=.125); gy=cv2.Sobel(f,cv2.CV_32F,0,1,scale=.125); G=np.sqrt(gx*gx+gy*gy)+.0016; o=np.ones_like(f)
    o=np.minimum(o,np.clip((f-dark)/G/1.2+.5,0,1))
    for lv,wd in((dark+.09,2.2),(dark+.24,1.3)): o=np.minimum(o,np.clip(np.abs(f-lv)/G-wd+.6,0,1))
    o=cv2.resize((o*255).astype(np.uint8),((w//q+1)*q,(h//q+1)*q),interpolation=cv2.INTER_CUBIC)[:h,:w]; return cv2.merge([o]*3),f
def puffs(cv,cx,cy,t,seed,n=26,sp=620,r=(40,120),flat=.55,life=1.3,up=.35):
    if t<=0 or t>life: return
    g=np.random.default_rng(seed); P=[]
    for _ in range(n):
        a=g.random()*6.283; v=g.uniform(.25,1)*sp*out(t/life); R=g.uniform(*r)*(.35+.9*out(t/life*1.6))*(1-max(0,t/life-.55)/.45*.95); P.append((cx+math.cos(a)*v,cy+math.sin(a)*v*flat-up*v*g.random(),max(1,R)))
    for x,y,R in P: cv2.circle(cv,(int(x*16),int(y*16)),int((R+6)*16),INK,-1,cv2.LINE_AA,4)
    for x,y,R in P: cv2.circle(cv,(int(x*16),int(y*16)),int(R*16),PAP,-1,cv2.LINE_AA,4)
    for x,y,R in P[::2]: 
        for k in(.55,.72): cv2.ellipse(cv,(int(x),int(y)),(int(R*k),int(R*k)),0,20,95,INK,3,cv2.LINE_AA)
def debris(cv,cx,cy,t,seed,n=24,sp=900,g0=1700,size=(8,34),col=PAP,ang=None):
    if t<=0: return
    g=np.random.default_rng(seed)
    for _ in range(n):
        a=g.random()*6.283 if ang is None else g.uniform(*ang); v=g.uniform(.3,1)*sp; x=cx+math.cos(a)*v*t; y=cy+math.sin(a)*v*t+g0*t*t/2; R=g.uniform(*size); k=int(g.integers(4,7)); an=np.sort(g.random(k))*6.283+g.uniform(-9,9)*t; p=np.float32([(x+math.cos(b)*R*g.uniform(.7,1),y+math.sin(b)*R*g.uniform(.7,1)) for b in an])
        tri(cv,p,col); cv2.polylines(cv,[np.round(p*16).astype(np.int32)],True,INK,4,cv2.LINE_AA,4)
def cracks(cv,cx,cy,u,seed,n=11,R=560,col=INK):
    g=np.random.default_rng(seed)
    for i in range(n):
        a=i/n*6.283+g.uniform(-.2,.2); x,y=cx,cy; L=g.uniform(.5,1)*R*u; k=7
        for j in range(k):
            b=a+g.uniform(-.5,.5); nx,ny=x+math.cos(b)*L/k,y+math.sin(b)*L/k; w=max(2,14*(1-j/k)); s=(-math.sin(b)*w/2,math.cos(b)*w/2); w2=max(1,14*(1-(j+1)/k)); s2=(-math.sin(b)*w2/2,math.cos(b)*w2/2); tri(cv,[(x-s[0],y-s[1]),(x+s[0],y+s[1]),(nx+s2[0],ny+s2[1]),(nx-s2[0],ny-s2[1])],col); x,y=nx,ny
# --- lettering
def _jp(ch,size):
    k=('jp',ch)
    if k not in _c:
        import io; from fontTools.ttLib import TTFont
        for f in glob.glob('/tmp/fx/dela-gothic-one/package/files/*-400-normal.woff2'):
            T=TTFont(f)
            if ord(ch) in T.getBestCmap(): T.flavor=None; p=M+f'fonts/jp_{ord(ch):x}.ttf'; T.save(p); _c[k]=p; break
    return ImageFont.truetype(_c[k],size)
def sfx(txt,sizes,step=(.86,.0),rots=None,fill=(255,255,255),edge=(12,10,12),ow=16,edge2=None,shear=-.18):
    """big sound word: letters change size, tilt and overlap; returns RGBA"""
    key=('sfx',txt,tuple(sizes),step,fill,edge,ow)
    if key in _c: return _c[key]
    cw=int(sum(sizes)*1.3+500); chh=int(max(sizes)*2.4+abs(step[1])*sum(sizes)+400); im=np.zeros((chh,cw,4),np.uint8); x=200.; y=chh/2-(step[1]*sum(sizes))/2; L=[]
    for i,c in enumerate(txt):
        s=int(sizes[i]); f=_jp(c,s) if ord(c)>0x2000 else ImageFont.truetype(M+'fonts/bangers.ttf',s); r=(rots[i] if rots else (7 if i%2 else -6)); g=Image.new('L',(s*2,s*2)); d=ImageDraw.Draw(g); d.text((s,s),c,font=f,fill=255,anchor='mm'); g=np.array(g.rotate(r,resample=Image.BICUBIC)); A=np.float32([[1,shear,-shear*s],[0,1,0]]); g=cv2.warpAffine(g,A,(s*2,s*2)); L.append((g,int(x),int(y),s)); x+=s*step[0]; y+=s*step[1]
    a=np.zeros((chh,cw),np.uint8)
    for g,x,y,s in L: 
        X,Y=x-s//2,y-s; X2=min(cw,X+2*s); a[Y:Y+2*s,X:X2]=np.maximum(a[Y:Y+2*s,X:X2],g[:,:X2-X])
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ow*2+1,ow*2+1)); o=cv2.dilate(a,k); o2=cv2.dilate(o,k) if edge2 else o
    rgb=np.zeros((chh,cw,3),np.float32); rgb[:]=edge2 or edge; A=o[...,None]/255.; rgb=rgb*(1-A)+np.float32(edge)*A; A=a[...,None]/255.; rgb=rgb*(1-A)+np.float32(fill)*A; im=np.dstack([rgb.astype(np.uint8),o2]); ys,xs=np.where(o2>0); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]; _c[key]=im; return im
def pop(cv,im,x,y,t,t0,t1,s=1.,rot=0,shake=5,fr=0):
    if t<t0 or t>t1: return
    u=(t-t0)/.12; k=s*(1+.7*(1-out(u))); g=np.random.default_rng(int(t*15)+int(x)); j=g.uniform(-shake,shake,2); a=1 if t<t1-.1 else max(0,(t1-t)/.1); paste(cv,im,x+j[0],y+j[1],k*(1+.05*(t-t0)),rot,alpha=min(1,a))
def caption(cv,words,t,groups,y=1500):
    """manga narration box; the word being said turns red"""
    for g in groups:
        if g['a']-.04<=t<g['b']:
            f=ImageFont.truetype(M+'fonts/bangers.ttf',76); lines=g['lines']; gap=20; ws=[[f.getlength(words[i][0].upper()) for i in l] for l in lines]; lw=[sum(w)+gap*(len(w)-1) for w in ws]; bw=int(max(lw)+72); bh=int(84*len(lines)+42); key=('cap',g['a'],max([i for l in lines for i in l if words[i][1]-.02<=t] or [-1]))
            if key not in _c:
                im=Image.new('RGBA',(bw+24,bh+24),(0,0,0,0)); d=ImageDraw.Draw(im); d.rectangle([12+8,12+8,bw+20,bh+20],fill=(12,10,12,255)); d.rectangle([6,6,bw+6,bh+6],fill=(255,255,255,255),outline=(12,10,12,255),width=6); cur=key[2]
                for r,l in enumerate(lines):
                    x=6+(bw-lw[r])/2
                    for i,w in zip(l,ws[r]): d.text((x,6+21+84*r+44),words[i][0].upper(),font=f,fill=(222,0,22,255) if i==cur else (12,10,12,255),anchor='lm'); x+=w+gap
                a=np.array(im); _c[key]=np.dstack([a[...,2::-1],a[...,3]])
            u=(t-g['a']+.04)/.1; paste(cv,_c[key],W/2,g.get('y',y),1+.12*(1-out(u)),g.get('rot',0)); return

def tongues(im,T,t,core=None,lines=True,edge=9,both=False):
    """ink fire: T = list of (x,y,angle,length,width,phase,curl). All outlines first, then all the white, so the tongues melt into one body of flame."""
    n=15; u=np.linspace(0,1,n); P=[]
    for x,y,a,L,w,ph,cu in T:
        c,s=math.cos(a),math.sin(a); off=L*(.10*np.sin(u*5.2+ph-t*11)*u+cu*u**2.2); sx=x+c*L*u-s*off; sy=y+s*L*u+c*off; wd=w*(1-u)**.85*(np.sin(np.minimum(1,u*2.4)*1.571) if both else .45+.55*np.sin(np.minimum(1,u*3)*1.571)); P.append((sx,sy,wd,c,s,ph,L))
    def sh(sx,sy,wd,e,tip):
        dx=np.gradient(sx); dy=np.gradient(sy); q=np.hypot(dx,dy)+1e-6; nx,ny=-dy/q,dx/q; k=wd/2+e; a=np.c_[sx+nx*k,sy+ny*k]; b=np.c_[sx-nx*k,sy-ny*k]; t1=np.float32([[sx[-1]+dx[-1]/q[-1]*tip,sy[-1]+dy[-1]/q[-1]*tip]]); return np.vstack([a,t1,b[::-1]])
    f=lambda p,c:cv2.fillPoly(im,[np.round(p*16).astype(np.int32)],c,cv2.LINE_AA,4)
    if core is not None: f(np.float32(core[0]),INK)
    for p in P: f(sh(p[0],p[1],p[2],edge,edge*2.4),INK)
    if core is not None: f(np.float32(core[1]),PAP)
    for p in P: f(sh(p[0],p[1],p[2],0,0),PAP)
    if lines:
        for i,(sx,sy,wd,c,s,ph,L) in enumerate(P):
            if i%2: continue
            k=np.sin(u*math.pi)**1.2*min(13,wd.max()*.13); o=.24*wd*(1 if i%4 else -1); f(sh(sx-s*o,sy+c*o,k,0,0)[:, :],INK)
def firestream(im,t,ang,n=46,seed=0,L=(260,620),Wd=(60,150),sp=1500,band=None,curl=.25):
    """tongues racing across the whole picture; band=(y0,y1) keeps them to a strip (fractions)"""
    g=np.random.default_rng(seed); h,w=im.shape[:2]; c,s=math.cos(ang),math.sin(ang); T=[]
    for i in range(n):
        l=g.uniform(*L); v=sp*g.uniform(.8,1.25); span=w+l*2+200; x=(g.random()*span+v*t)%span-l-100; yy=(g.uniform(*band) if band else g.uniform(-.05,1.05))*h; T.append((x*c,yy+x*s,ang+g.uniform(-.10,.10),l,g.uniform(*Wd),g.random()*6.28,g.uniform(-curl,curl)))
    T.sort(key=lambda q:q[1]); tongues(im,T,t,both=True)
def firebreath(im,t,x0,y0,ang,reach,spread=.30,n=44,seed=0,sp=1700,w0=50):
    """a cone of fire from a mouth"""
    g=np.random.default_rng(seed); T=[]; c,s=math.cos(ang),math.sin(ang)
    for i in range(n):
        b=g.uniform(-1,1); d=((g.random()+t*sp*g.uniform(.85,1.2)/1300)%1)*reach; a=ang+b*spread; l=g.uniform(150,260)+d*.36; T.append((x0+math.cos(a)*d,y0+math.sin(a)*d,a+b*.10,l,34+d*g.uniform(.10,.24),g.random()*6.28,b*.22))
    T.sort(key=lambda q:-math.hypot(q[0]-x0,q[1]-y0)); k=lambda e:[(x0-s*-(w0*.4+e),y0+c*-(w0*.4+e)),(x0+math.cos(ang-spread*.72)*reach,y0+math.sin(ang-spread*.72)*reach-e),(x0+math.cos(ang+spread*.72)*reach,y0+math.sin(ang+spread*.72)*reach+e),(x0-s*(w0*.4+e),y0+c*(w0*.4+e))]
    tongues(im,T,t,(k(10),k(0)))

def flash(im):
    """impact frame: black and white swap, the red stays red"""
    r=cv2.compare(cv2.subtract(im[...,2],im[...,0]),70,cv2.CMP_GT); o=cv2.bitwise_not(im); cv2.copyTo(im,r,o); return o
