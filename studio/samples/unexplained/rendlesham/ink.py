# night drawing pass: chalk on black paper, colored light
import sys,os,json,cv2,numpy as np,math; sys.path.insert(0,'/root/vt/doc2/tools')
from exr import rd
cv2.setNumThreads(1); VT=bool(os.environ.get('VERT')); W,H=(1080,1920) if VT else (1920,1080); FL=max(W,H); PX='v_' if VT else ''; R='/root/vt/doc2/art/'
def fn(s,seed,ax=1.,ay=1.):
    q=np.random.default_rng(seed); n=q.standard_normal((int(1400/s/ay)+4,int(2300/s/ax)+4)).astype(np.float32); n=cv2.resize(n,(2300,1400),interpolation=cv2.INTER_CUBIC); return n/n.std()
def rank(n): srt=np.sort(n.ravel()[::7]); return np.interp(n,srt[::200],np.linspace(0,1,len(srt[::200]))).astype(np.float32)
rot=lambda n,a:cv2.warpAffine(n,cv2.getRotationMatrix2D((1150,700),a,1.25),(2300,1400),borderMode=cv2.BORDER_REFLECT)
GR=rank(fn(1.6,1)*.8+fn(4,2)*.45+fn(11,3)*.25); HA=rank(rot(fn(2.2,4,14,1),-52)*.8+GR*1.2+fn(30,5)*.3); SM=rank(fn(90,7,2.4,1)+.6*fn(38,8,2.6,1)+.25*fn(14,9,2,1))
DX,DY=(fn(26,10)*1.6+fn(7,11)*.5).astype(np.float32),(fn(26,12)*1.6+fn(7,13)*.5).astype(np.float32)
OFF=((37,91),(211,17),(119,203)); 
if VT: GR,HA,SM,DX,DY=[np.vstack([a,a[::-1]])[:2300] for a in(GR,HA,SM,DX,DY)]
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
PAP=np.float32([31,25,23])*(1+.16*(GR[:H,:W]-.5)[...,None])*(1+.30*(SM[:H,:W]-.5)[...,None])
_e=np.minimum(np.minimum(X,W-X)/W*1.78,np.minimum(Y,H-Y)/H); EDGE=(np.clip((_e-.010-.035*SM[:H,:W]-.015*HA[:H,:W])/.05,0,1))[...,None]
crop=lambda n,k:n[OFF[k%3][1]:OFF[k%3][1]+H,OFF[k%3][0]:OFF[k%3][0]+W]
C3=dict(white=(255,250,240),red=(56,52,255),blue=(255,150,70),halo=(255,246,236)); q4=lambda:np.zeros((H//4,W//4,3),np.float32); X4,Y4=X[::4,::4],Y[::4,::4]
ST=np.random.default_rng(12); STAR=[(ST.uniform(-1.2,1.2),ST.uniform(.02,1.0)**1.0,ST.random()**3,ST.random()*6.28) for _ in range(420)]
def draw(shot,i,info,fps):
    d=rd(f'{R}{PX}{shot}/{i:04d}.exr'); C=d['ViewLayer.Combined']; Z=d['ViewLayer.Depth.Z']; N=np.dstack([d['ViewLayer.Normal.'+a] for a in 'XYZ']).astype(np.float32); ex=info[str(i)]; t=i/fps; k=i//2; q=k%3
    rgb=np.clip(C[...,:3],0,6).astype(np.float32); m=rgb.max(2); L=(1-np.exp(-m*2.2))**.62; col=rgb/np.maximum(m,1e-4)[...,None]; L=cv2.bilateralFilter(L.astype(np.float32),5,.25,2)
    sky=(Z>1e6).astype(np.float32); lz=np.log(np.clip(Z,.3,9000)).astype(np.float32); lap=np.abs(cv2.Laplacian(lz,cv2.CV_32F)); e=np.clip((lap-.10)*4,0,1); ng=cv2.magnitude(cv2.Sobel(N[...,0],5,1,0)+cv2.Sobel(N[...,2],5,1,0),cv2.Sobel(N[...,0],5,0,1)+cv2.Sobel(N[...,2],5,0,1))*(1-sky); e=np.maximum(e,np.clip((ng-1.6)*.3,0,.6))*np.clip(1.5-lz/3.6,.10,1)
    mx,my=X+crop(DX,q),Y+crop(DY,q); w=lambda a:cv2.remap(cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),mx,my,1,borderMode=cv2.BORDER_REPLICATE)
    L,e,sky,near,col=w(L),w(e),w(sky),w(np.clip(1.9-lz/1.5,0,1)),w(col[...,::-1]); gr,ha=crop(GR,q),crop(HA,q); hor=(1-ex['hor'])*H; fld=shot in('beacon','beam')
    o=PAP.copy()
    # sky: a faint cold smear of chalk near the horizon, and stars
    sm=crop(SM,0); s=(.30 if fld else .24)*np.exp(-np.clip(hor-Y,0,None)/(420 if fld else 300))+.07*sm; sc=np.clip((s*1.5-gr*.16-crop(SM,1)*.10)*1.7,0,.62)*sky; o+=(np.float32([150,118,96])-o)*(sc*.55)[...,None]
    if fld or shot=='descend':
        f=ex['lens']/36*FL
        for a,b,g,p in STAR:
            x=W/2+math.tan(max(-1.3,min(1.3,a-ex['yaw'])))*f; y=hor-math.tan(b)*f*1.0
            if 3<x<W-3 and 3<y<hor-30 and sky[int(y),int(x)]>.9: v=(.35+.65*g)*(.8+.2*math.sin(t*5+p)); r=1.0+1.7*g; cv2.circle(o,(int(x*8),int(y*8)),int(r*8),(235*v+20,232*v+20,226*v+20),-1,cv2.LINE_AA,3)
    # chalk laid on where the light falls
    th=ha*.60+gr*.40; c=np.clip((L*1.32-th*.92-.03)*2.6,0,1); c2=np.clip((L-.62)*2.4-gr*.45,0,1); a=np.clip(c*(.34+.62*L)+c2*.4,0,1)*(1-sky*.999); cc=np.clip(col*.80+.20,0,1)*np.float32([238,242,246]); cc=cc*(.72+.28*np.clip(L,0,1))[...,None]; o+=(cc-o)*a[...,None]
    # outlines: pale on dark, dark on bright
    ln=np.clip((e*1.5-gr*.55)*1.7,0,1); pal=ln*np.clip(1-L*1.35,0,1)*(.50+.40*near); o+=(np.float32([196,182,170])-o)*pal[...,None]; o+=(np.float32([24,20,20])-o)*(ln*np.clip(L*1.8-.55,0,1)*.9)[...,None]
    add=q4()
    # flashlight beams: soft dusty cones
    for x0,y0,z0,x1,y1,z1 in ex['B']:
        if z0<.1 or z1<.1: continue
        A=np.float32([x0*W/4,(1-y0)*H/4]); B=np.float32([x1*W/4,(1-y1)*H/4]); f=ex['lens']/36*FL/4; ra,rb=.03*f/z0,min(2.4*f/z1,260); D=B-A; ln_=np.linalg.norm(D)+1e-3; n=np.float32([-D[1],D[0]])/ln_
        if ln_>4000: continue
        P=np.float32([A+n*ra,B+n*rb,B-n*rb,A-n*ra]); m_=np.zeros((H//4,W//4),np.float32); cv2.fillConvexPoly(m_,np.round(np.clip(P,-8000,8000)*16).astype(np.int32),1.,cv2.LINE_AA,4); al=np.clip(((X4/4-A[0])*D[0]+(Y4/4-A[1])*D[1])/ln_**2,0,1); m_*=(1-al)**1.3; m_=cv2.GaussianBlur(m_,(0,0),5); add+=m_[...,None]*np.float32([150,176,190])*.34
        ds=np.exp(-((X4/4-A[0])**2+(Y4/4-A[1])**2)/(2*(max(2.5,.09*f/z0))**2)); add+=ds[...,None]*np.float32([200,225,240])*.8
    cores=[]
    for x,y,z,oc,s,c_,r in ex['L']:
        if shot=='wink': r*=1.5; s=min(1.6,max(.55 if VT else 0,s*1.6))
        if z<=0 or s<=.02 or not(-.3<x<1.3 and -.3<y<1.3): continue
        px,py=x*W,(1-y)*H; vis=1.
        if oc:
            hx,hy=int(x*Z.shape[1]),int((1-y)*Z.shape[0]); rr=max(2,int(r/3)); g=Z[max(0,hy-rr):max(0,hy+rr+1),max(0,hx-rr):max(0,hx+rr+1)]; vis=float((g>z*.93).mean()) if g.size else .5; vis=max(vis**.8,.55 if shot=='wink' else .30 if c_=='red' else 0)
        v=s*(.12+.88*vis); cl=np.float32(C3[c_]); d2=(X4-px)**2+(Y4-py)**2; big=r*(6.5 if c_!='halo' else 5); fg=np.exp(-d2/(2*(big)**2))*.42+np.exp(-d2/(2*(r*2.0)**2))*.75
        if c_=='halo': fg*=.55
        add+=(fg*v)[...,None]*cl*.62; cores.append((px,py,r,v,vis,cl,c_))
    if 'beam' in ex and ex['beam'][0]>.02:
        b,A,B_=ex['beam']; ax,ay,bx,by=A[0]*W/4,(1-A[1])*H/4,B_[0]*W/4,(1-B_[1])*H/4; P=np.float32([(ax-1.5,ay),(ax+1.5,ay),(bx+17,by),(bx-17,by)]); m_=np.zeros((H//4,W//4),np.float32); cv2.fillConvexPoly(m_,np.round(P*16).astype(np.int32),1.,cv2.LINE_AA,4); m_=cv2.GaussianBlur(m_,(0,0),2.2)+.5*cv2.GaussianBlur(m_,(0,0),9); add+=m_[...,None]*np.float32([255,240,214])*.72*b; gl=np.exp(-(((X4/4-bx)/60)**2+((Y4/4-by)/13)**2)); add+=gl[...,None]*np.float32([255,240,214])*.7*b
    G=cv2.resize(add,(W,H),interpolation=cv2.INTER_LINEAR); ga=np.clip(G.max(2)/255,0,1); tex=np.clip(.50+1.0*(ga*1.5-th*.62),.30,1.25)[...,None]; o=255-(255-o)*(1-np.clip(G*tex/255,0,.97))
    for px,py,r,v,vis,cl,c_ in cores:
        if c_=='halo' or vis<.12 or v<.08: continue
        R_=int(r*2.2+6); x0,y0,x1,y1=max(0,int(px-R_)),max(0,int(py-R_)),min(W,int(px+R_)),min(H,int(py+R_))
        if x1-x0<3 or y1-y0<3: continue
        dd=np.sqrt((X[y0:y1,x0:x1]-px)**2+(Y[y0:y1,x0:x1]-py)**2)/r; rag=crop(GR,q)[y0:y1,x0:x1]; a=np.clip((1.05-dd+.35*(rag-.5))*2.6,0,1)*min(1,v*1.5); hot=np.clip((.62-dd)*2.4,0,1)*min(1,v); kk=cl*1.; kk=kk[None,None]*(1-hot[...,None]*.75)+np.float32([250,252,255])*hot[...,None]*.75; u_=o[y0:y1,x0:x1]; kk=np.maximum(kk,u_) if c_=='white' else kk; u_+=(kk-u_)*a[...,None]
    o=PAP+(o-PAP)*EDGE; return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    for s in sys.argv[1].split(','):
        J=json.load(open(R+PX+s+'/info.json')); F=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else range(J['n'])
        for i in F:
            f=f'{R}{PX}{s}/{i:04d}.jpg'; x=f[:-3]+'exr'
            if (len(sys.argv)<=2 and os.path.exists(f)) or not os.path.exists(x) or os.path.getsize(x)<1000: continue
            cv2.imwrite(f,draw(s,i,J['info'],J['fps']),[1,93])
