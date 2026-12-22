# charcoal + chalk drawing pass for the re-creation shots
import sys,os,json,cv2,numpy as np,math,glob; sys.path.insert(0,'/root/vt/doc/tools')
from exr import rd
cv2.setNumThreads(1); W,H=1920,1080; R='/root/vt/doc/re/'; g=np.random.default_rng(3)
def fn(s,seed,ax=1.,ay=1.):
    q=np.random.default_rng(seed); n=q.standard_normal((int(1400/s/ay)+4,int(2300/s/ax)+4)).astype(np.float32); n=cv2.resize(n,(2300,1400),interpolation=cv2.INTER_CUBIC); return n/n.std()
def rank(n): o=np.argsort(np.argsort(n.ravel()[::7])); srt=np.sort(n.ravel()[::7]); return np.interp(n,srt[::200],np.linspace(0,1,len(srt[::200]))).astype(np.float32)
rot=lambda n,a:cv2.warpAffine(n,cv2.getRotationMatrix2D((1150,700),a,1.25),(2300,1400),borderMode=cv2.BORDER_REFLECT)
GR=rank(fn(1.6,1)*.8+fn(4,2)*.45+fn(11,3)*.25)                      # paper tooth
HA=rank(rot(fn(2.2,4,14,1),-38)*.8+GR*1.2+fn(30,5)*.3)               # strokes one way
HB=rank(rot(fn(2.6,6,16,1),22)*.8+GR*1.4)                            # and across
SM=rank(fn(90,7,2.4,1)+.6*fn(38,8,2.6,1)+.25*fn(14,9,2,1))           # smudged sky
DX,DY=fn(26,10)*1.6+fn(7,11)*.5,fn(26,12)*1.6+fn(7,13)*.5
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
PAP=np.float32([148,172,184])*(1+.035*(GR[:H,:W]-.5)[...,None]*2)*(1+.05*(SM[:H,:W]-.5)[...,None])
_e=np.minimum(np.minimum(X,W-X)/W*1.78,np.minimum(Y,H-Y)/H); EDGE=np.clip((_e-.012-.045*SM[:H,:W]-.02*HA[:H,:W])/.05,0,1)
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
def crop(n,k): dx,dy=((37,91),(211,17),(119,203))[k%3]; return n[dy:dy+H,dx:dx+W]
_fn=None
def flame(cv,x,y,w,h,t,k,rev=False,a=1.,occ=None):
    """pastel fire hanging down from (x,y): light blue at the top, orange at the tip; rev = narrow at the top (the funnel in the sky)"""
    x0,x1=int(max(0,x-w*1.3)),int(min(W,x+w*1.3)); y0,y1=int(max(0,y-h*.05)),int(min(H,y+h*1.25))
    if x1-x0<4 or y1-y0<4: return
    xx,yy=X[y0:y1,x0:x1],Y[y0:y1,x0:x1]; v=(yy-y)/h; u=(xx-x)/w
    n1=cv2.remap(FN,np.mod(u*150+k*13,511).astype(np.float32),np.mod(v*170-t*620,511).astype(np.float32),1); n2=cv2.remap(FN,np.mod(u*260+90,511).astype(np.float32),np.mod(v*120-t*980,511).astype(np.float32),1)
    hw=(.16+.52*v if rev else .30+.26*np.sin(np.clip(v,0,1)*2.6)-.18*np.clip(v-.55,0,1)); d=1-np.abs(u+.10*(n1-.5)*v*2)/np.maximum(.03,hw*(.72+.55*n2)); b=np.clip(d*2.2,0,1)*sm(-.02,.05,v)*(1-sm(.78+.35*(n1-.3),1.0+.35*(n1-.3),v)); 
    tooth=crop(GR,k)[y0:y1,x0:x1]; c=np.clip((b*1.35-tooth*.62)*2.4,0,1)[...,None]*a
    m=sm(.42,.86,v+.12*(n2-.5))[...,None]; core=np.clip(d-.45,0,1)[...,None]*1.4*(1-m*.4); blue=np.float32([250,196,120]); org=np.float32([40,132,250]); col=blue*(1-m)+org*m; col=col*(1-core)+np.float32([245,250,255])*core
    s=cv[y0:y1,x0:x1]; c=c if occ is None else c*occ[y0:y1,x0:x1,None]; s[:]=s*(1-c)+col*c
def mkfn():
    q=np.random.default_rng(5); z=0
    for o,a in((6,1.),(12,.6),(24,.35)): b=q.random((o,o)).astype(np.float32); b=np.tile(b,(3,3)); z=z+a*cv2.resize(b,(1536,1536),interpolation=cv2.INTER_CUBIC)[512:1024,512:1024]
    z=(z-z.min())/(z.max()-z.min()); return rank2(z)
def rank2(z): s=np.sort(z.ravel()); return np.interp(z,s[::256],np.linspace(0,1,len(s[::256]))).astype(np.float32)
FN=mkfn()
def dust(cv,L,k,col=(196,212,220),occ=None):
    """chalk dust: L=[(x,y,r,a)]"""
    m=np.zeros((H//4,W//4),np.float32)
    for x,y,r,a in L: 
        t=np.zeros_like(m); cv2.circle(t,(int(x/4),int(y/4)),max(1,int(r/4)),float(a),-1); m=1-(1-m)*(1-cv2.GaussianBlur(t,(0,0),max(1,r/9)))
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC); c=np.clip((m*1.3-crop(HB,k)*.55)*1.8,0,1)[...,None]*.9*(1 if occ is None else occ[...,None]); cv[:]=cv*(1-c)+np.float32(col)*c
def cockpit(cv,t,k,b,steer=0.):
    j=b*26; bl=(26,26,28); f=lambda P,c:cv2.fillPoly(cv,[np.round(np.float32(P)*8).astype(np.int32)],c,cv2.LINE_AA,3)
    hood=[(150,1080)]+[(150+x*15.2,930+j*.6-62*math.sin(math.pi*min(1,max(0,x/100)))**.7) for x in range(101)]+[(1670,1080)]; f(hood,(172,186,194)); cv2.polylines(cv,[np.round(np.float32(hood)*8).astype(np.int32)],False,(44,46,50),5,cv2.LINE_AA,3)
    for a in(-150,150): cv2.line(cv,(910+a*3,int(930+j*.6)),(910+int(a*1.6),int(872+j*.6)),(120,130,136),4,cv2.LINE_AA)
    f([(0,0),(250,0),(120,1080),(0,1080)],bl); f([(1920,0),(1748,0),(1850,1080),(1920,1080)],bl); f([(0,0),(1920,0),(1920,54+j*.3),(960,34+j*.3),(0,54+j*.3)],bl)
    f([(0,1080),(0,1000+j)]+[(x,1000+j-14*math.sin(math.pi*x/1920)) for x in range(0,1921,60)]+[(1920,1080)],(18,18,20))
    f([(1010,40),(1330,40),(1318,132+j*.3),(1022,132+j*.3)],(30,30,33)); f([(1026,52),(1314,52),(1304,120+j*.3),(1036,120+j*.3)],(96,104,110))
    cx,cy=560,1190+j; 
    for r,w,c in((330,40,(14,14,16)),(330,6,(120,124,128))): cv2.ellipse(cv,(int(cx),int(cy)),(r,int(r*.86)),steer,180,360,c,w,cv2.LINE_AA)
def draw(shot,i,info,fps):
    d=rd(f'{R}{shot}/{i:04d}.exr'); C=d['ViewLayer.Combined']; Z=d['ViewLayer.Depth.Z']; N=np.dstack([d['ViewLayer.Normal.'+a] for a in 'XYZ']); ex=info[str(i)]; t=i/fps; k=i//(2 if fps>10 else 1)
    up=lambda a,it=cv2.INTER_CUBIC:cv2.resize(a.astype(np.float32),(W,H),interpolation=it)
    rgb=np.clip(C[...,:3],0,2); L=np.clip(rgb.mean(2),0,1.4)**.5; red=np.clip((rgb[...,0]-1.8*rgb[...,1])*2.2,0,1); L=np.where(red>.2,.8,L)
    sky=(Z>1e6).astype(np.float32); lz=np.log(np.clip(Z,.3,9000)); lap=np.abs(cv2.Laplacian(lz.astype(np.float32),cv2.CV_32F)); e1=np.clip((lap-.09)*5,0,1); ng=np.sqrt(sum(cv2.Sobel(N[...,c].astype(np.float32),cv2.CV_32F,1,0)**2+cv2.Sobel(N[...,c].astype(np.float32),cv2.CV_32F,0,1)**2 for c in range(3)))*(1-sky); fade=np.clip(1.25-lz/6.2,0.15,1); e=np.maximum(e1*np.clip(1.5-lz/7,.35,1),np.clip((ng-1.1)*.5,0,1)*fade)
    q=k%3; mx=X+crop(DX,q); my=Y+crop(DY,q); w=lambda a:cv2.remap(up(a),mx,my,1,borderMode=cv2.BORDER_REPLICATE)
    L,e,sky,red,far=w(L),w(np.clip(e,0,1)),w(sky),w(red),w(np.clip((lz-5.8)/2,0,1)); 
    hor=(1-ex['hor'])*H; dk=1-L
    gr,ha,hb,smg=crop(GR,q),crop(HA,q),crop(HB,q),crop(SM,0)
    skd=np.clip(.62-(hor-Y)/900*.0+.25*(1-np.clip((hor-Y)/760,0,1))*-1+.35*np.clip((hor-Y)/700,0,1),0,1)*.75+.42*(smg-.5); dk=dk*(1-sky)+np.clip(skd,0,.9)*sky
    dk=dk*(1-.35*far*(1-sky)); th=ha*.62+gr*.38; c=np.clip((dk*1.12-th*.86-.02)*3.0,0,1)*.93; c2=np.clip((dk*1.25-(hb*.6+gr*.4)-.42)*3,0,1)*.9; ch=1-(1-c)*(1-c2)
    wh=np.clip(((L-.80)*3.4*(1-sky)-gr*.62-.02)*2.2,0,1)*.80
    ln=np.clip((e*1.5-gr*.42)*1.7,0,1)*.95
    o=PAP.copy(); o+= (np.float32([226,238,242])-o)*wh[...,None]; ink=np.float32([30,30,33]); o+=(ink-o)*(ch*(1-.8*red))[...,None]
    if shot=='chase' and ex['flame'][2]>0 and 'flame' in ex:
        fx,fy=ex['flame'][0]*W,(1-ex['flame'][1])*H; a=min(1,max(0,(t-5.2)/.35)); 
        if a>0: gl=np.exp(-(((X-fx)/260)**2+((Y-fy-120)/330)**2))[...,None]*.35*a; o+=(np.float32([90,190,250])-o)*gl; flame(o,fx,fy-150,96,400,t,q,True,a); dust(o,[(fx+math.sin(j*2.1)*95,hor-16+math.cos(j)*12,44,.55*a) for j in range(7)],q)
        cx,cy=ex['car'][0]*W,(1-ex['car'][1])*H; s=1/ex['car'][2]; D=[]
        for j in range(16): p=((t*1.7+j/16)%1); D.append((cx+math.sin(j*2.4)*1500*s*(.25+p),cy-(280+900*p)*s*(.4+.6*((j*7)%5)/5),(420+1500*p)*s,.62*(1-p)))
        dust(o,D,q)
    FL=None
    if 'jet' in ex and ex['jet']>.02:
        bx,by=ex['bot'][0]*W,(1-ex['bot'][1])*H; gx,gy=ex['gnd'][0]*W,(1-ex['gnd'][1])*H; ew=max(60,abs(ex['side'][0]-ex['egg'][0])*W); h=max(ew*.9,min((gy-by)*1.12,ew*3.4)); a=min(1,ex['jet']*1.2)
        occ=w((lz>math.log(max(.5,ex['egg'][2]*.86))).astype(np.float32))
        gl=np.exp(-(((X-gx)/(ew*2.3))**2+((Y-min(gy,by+h))/(ew*1.1))**2))[...,None]*.5*a*(.35+.65*occ[...,None]); o+=(np.float32([90,185,252])-o)*gl
        near=np.clip(1-(gy-by)/(ew*3.4),0,1); D=[(gx+math.cos(j*1.7)*ew*(.4+2.1*((t*.9+j*.137)%1)),gy-ew*.25*((t*.9+j*.137)%1)+math.sin(j*3.1)*ew*.16,ew*(.18+.5*((t*.9+j*.137)%1)),.6*near*(1-((t*.9+j*.137)%1))) for j in range(22)]; dust(o,D,q,occ=occ); FL=(bx,by-ew*.02,ew*1.05,h,t,q,False,a,occ)
    if shot=='run': 
        gl=(.10+.06*math.sin(t*37)*math.sin(t*19)); o+=(np.float32([80,170,250])-o)*gl*np.clip(1-Y/H,0,1)[...,None]
    o+=(ink-o)*(ln*(1-red*.7))[...,None]
    if FL: flame(o,*FL)
    rm=np.clip((red*1.7-gr*.45)*2,0,1)[...,None]; o+=(np.float32([40,38,196])-o)*rm
    if shot=='hill':
        v=abs(ex.get('v',0)); 
        if 2.2<t<5.9: a=min(1,(t-2.2)*2)*min(1,(5.9-t)*1.6); dust(o,[(180+j*150+60*math.sin(t*2+j),1000-300*((t*1.1+j*.19)%1),120+190*((t*1.1+j*.19)%1),.62*a*(1-((t*1.1+j*.19)%1))) for j in range(12)],q)
    if shot in('chase','hill'): b=math.sin(t*17)*.5+math.sin(t*29)*.35; cockpit(o,t,q,b*(1 if shot=='chase' else 1.7),3*math.sin(t*1.7)); tex=np.clip((ha-.72)*3,0,1)[...,None]*.16; o+=(PAP-o)*tex
    o=PAP+(o-PAP)*EDGE[...,None]; return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    for s in sys.argv[1].split(','):
        J=json.load(open(R+s+'/info.json')); F=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else range(J['n'])
        for i in F:
            f=f'{R}{s}/{i:04d}.jpg'
            if (len(sys.argv)<=2 and os.path.exists(f)) or not os.path.exists(f[:-3]+'exr'): continue
            cv2.imwrite(f,draw(s,i,J['info'],J['fps']),[1,93])
