# the series' motion sketch: charcoal on paper by day (case 1), chalk on black paper at night (case 2)
import os,sys,cv2,numpy as np,math
cv2.setNumThreads(1); DAYS=('grave','field','lineup'); MACROS=('bar',); FAR=dict(tplant=(3.8,2.2),cruise=(3.6,1.7),chase=(3.4,1.8),rise=(3.6,1.6),crowd=(3.8,1.6),span=(6.2,1.2),fall=(6.2,1.2),river=(6.2,1.2),field=(4.8,1.4),grave=(3.2,1.3),dog=(3.4,1.6),deputy=(3.4,1.6),mom=(3.2,1.6),stand=(3.4,1.8),sweep=(3.4,1.8),gone=(3.4,1.8),run=(3.3,1.6),spread=(3.6,1.6),face=(3.6,1.6),inside=(2.2,1.6),owl=(2.8,1.6),lineup=(4.,1.6)); EXPO=dict(inside=4.,span=9.,fall=9.,river=9.,face=5.)
BGR=dict(fire=(70,150,255),lamp=(70,150,255),white=(250,244,238),red=(60,50,235),grn=(120,230,110))
def fn(s,seed,ax=1.,ay=1.):
    q=np.random.default_rng(seed); n=q.standard_normal((int(2300/s/ay)+4,int(2300/s/ax)+4)).astype(np.float32); n=cv2.resize(n,(2300,2300),interpolation=cv2.INTER_CUBIC); return n/n.std()
def rank(n): srt=np.sort(n.ravel()[::7]); return np.interp(n,srt[::200],np.linspace(0,1,len(srt[::200]))).astype(np.float32)
rot=lambda n,a:cv2.warpAffine(n,cv2.getRotationMatrix2D((1150,1150),a,1.45),(2300,2300),borderMode=cv2.BORDER_REFLECT)
GR=rank(fn(1.6,1)*.8+fn(4,2)*.45+fn(11,3)*.25); HA=rank(rot(fn(2.2,4,14,1),-38)*.8+GR*1.2+fn(30,5)*.3); HB=rank(rot(fn(2.6,6,16,1),22)*.8+GR*1.4); HN=rank(rot(fn(2.2,4,14,1),-52)*.8+GR*1.2+fn(30,5)*.3); SM=rank(fn(90,7,2.4,1)+.6*fn(38,8,2.6,1)+.25*fn(14,9,2,1))
DX,DY=(fn(26,10)*1.6+fn(7,11)*.5).astype(np.float32),(fn(26,12)*1.6+fn(7,13)*.5).astype(np.float32); OFF=((37,91),(211,17),(119,203))
STAR=np.zeros((2000,2000),np.float32); _r=np.random.default_rng(5)
for _ in range(420): cv2.circle(STAR,(int(_r.uniform(0,2000)*8),int(_r.uniform(0,2000)*8)),int(_r.choice([5,7,9,13],p=[.45,.3,.18,.07])*1.15),float(_r.uniform(.35,.95)),-1,16,3)
NF1=rank(fn(20,21,1,3.6)); NF2=rank(fn(9,22,1,4.2)); NF3=rank(fn(60,23,1,1.8))
for _n in(NF1,NF2,NF3): _w=np.linspace(0,1,100,dtype=np.float32)[:,None]; _n[:100]=_n[2200:2300]*(1-_w)+_n[:100]*_w
def fire(o,F,z,W,H):
    """the flame: a torn cone of chalk streaks running down from the nozzle"""
    a,b=np.float32(F['a']),np.float32(F['b']); d=b-a; Ln=float(np.hypot(*d))+1e-3; d/=Ln; nx=np.float32([-d[1],d[0]]); R=F['w1']*1.35; P=np.float32([a-nx*R,a+nx*R,b-nx*R,b+nx*R]); x0,y0=np.maximum(P.min(0).astype(int)-4,0); x1,y1=np.minimum(P.max(0).astype(int)+4,[W,H])
    if x1-x0<4 or y1-y0<4: return
    Y_,X_=np.mgrid[y0:y1,x0:x1].astype(np.float32); u=((X_-a[0])*d[0]+(Y_-a[1])*d[1])/Ln; v=((X_-a[0])*nx[0]+(Y_-a[1])*nx[1]); t=F['t']; wd=F['w0']+(F['w1']-F['w0'])*np.clip(u,0,1)**.85
    g=lambda N,sx,sy,sp,q:cv2.remap(N,(v/F['w1']*sx+1000+q).astype(np.float32),((u*sy-t*sp)%2200).astype(np.float32),1,borderMode=cv2.BORDER_WRAP)
    v=v+F['w1']*.16*(g(NF3,240,420,900,0)-.5)*np.clip(u*1.6,0,1); vv=np.abs(v)/wd; n=.52*g(NF1,330,560,1700,0)+.48*g(NF2,250,460,2150,333); f=F['f']; I=(1-vv**1.9)*1.15-np.clip(u,0,2)**1.5*(1.15-.25*f)+(n-.5)*(.55+1.5*np.clip(u,0,1)); I=np.where(u<-.004,-1,I); al=np.clip((I-.10)*4.5,0,1); zz=cv2.resize(z,(W,H),interpolation=1)[y0:y1,x0:x1]; al*=(zz>(F['z']+(F['zb']-F['z'])*np.clip(u,0,1))*.95)*min(1,f*3)
    gr=GR[y0:y1,x0:x1]; h=np.clip(I*.95+.18*(1-u)-(gr-.5)*.30,0,1)[...,None]; st=np.float32([[30,62,214],[34,112,246],[52,164,255],[120,222,255],[226,246,255]]); q=h*4; i=np.clip(q.astype(int),0,3)[...,0]; fr=q-i[...,None]; c=st[i]*(1-fr)+st[i+1]*fr; al*=np.clip(1.25-gr*.55*(1-h[...,0]),0,1); r=o[y0:y1,x0:x1]; r+=(c-r)*al[...,None]
def puff(o,P,z,W,H):          # soft chalk clouds: x,y (0..1), depth, radius px, strength, drift
    for x,y,zz_,r,v,t in P:
        px,py=x*W,y*H; x0,y0,x1,y1=max(0,int(px-r*2.2)),max(0,int(py-r*1.5)),min(W,int(px+r*2.2)),min(H,int(py+r*1.2))
        if zz_<=0 or x1-x0<4 or y1-y0<4 or v<.01: continue
        Y_,X_=np.mgrid[y0:y1,x0:x1].astype(np.float32); d=((X_-px)/(r*1.6))**2+((Y_-py)/r)**2; n=cv2.remap(SM,((X_-px)*(260/r)+1100+t*26)%2290,((Y_-py)*(260/r)+1100+t*9)%2290,1); g=GR[y0:y1,x0:x1]; a=np.clip((1-d)*1.1+(n-.55)*1.5,0,1)*np.clip(1.25-d,0,1); a=np.clip(a*1.25-g*.62,0,1)*v; a*=cv2.resize(z,(W,H),interpolation=1)[y0:y1,x0:x1]>zz_*.97; q=o[y0:y1,x0:x1]; q+=(np.float32([206,208,210])-q)*a[...,None]
def crack(o,P,W,H,wd,gap):     # a jagged dark line with a bright lip
    P=np.float32(P)*[W,H]; g=np.random.default_rng(8); Q=[]
    for i,(a,b) in enumerate(zip(P,P[1:])): L=np.linalg.norm(b-a); n=np.float32([-(b-a)[1],(b-a)[0]])/max(L,1); Q+=[a,a+(b-a)*.5+n*g.uniform(-.10,.10)*L]
    Q=np.int32(np.float32(Q+[P[-1]])*8)
    if len(Q)<2: return
    u=np.zeros((H,W),np.uint8); cv2.polylines(u,[Q+np.int32([12,-12])],False,255,int(wd*1.7)+2,16,3); o+=(np.float32([200,205,210])-o)*(u.astype(np.float32)/255*.55)[...,None]; u[:]=0; cv2.polylines(u,[Q],False,255,int(wd)+1,16,3); o+=(np.float32([12,10,12])-o)*(u.astype(np.float32)/255)[...,None]
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
_g={}
def grid(W,H):
    if (W,H) not in _g:
        X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); e=np.minimum(np.minimum(X,W-X)/max(W,H)*1.78,np.minimum(Y,H-Y)/max(W,H)*1.78)
        day=np.float32([148,172,184])*(1+.07*(GR[:H,:W]-.5)[...,None])*(1+.05*(SM[:H,:W]-.5)[...,None]); ngt=np.float32([31,25,23])*(1+.16*(GR[:H,:W]-.5)[...,None])*(1+.30*(SM[:H,:W]-.5)[...,None])
        _g[W,H]=(X,Y,day.astype(np.float32),ngt.astype(np.float32),np.clip((e-.012-.045*SM[:H,:W]-.02*HA[:H,:W])/.05,0,1)[...,None],np.clip((e-.010-.035*SM[:H,:W]-.015*HN[:H,:W])/.05,0,1)[...,None])
    return _g[W,H]
def draw(shot,c,z,n,ex,t,k,W=1920,H=1080,ix=None):
    """c linear light, z depth, n normals at any size; t seconds, k = video frame: the lines drift smoothly from one hand-drawn pass to the next, the paper and hatching stay put"""
    X,Y,DAY,NGT,E1,E2=grid(W,H); ox,oy=OFF[0]; crop=lambda a:a[oy:oy+H,ox:ox+W]; ph=k/12.; q=int(ph); u_=ph-q; u_=u_*u_*(3-2*u_); wd=lambda D:(lambda a,b:D[a[1]:a[1]+H,a[0]:a[0]+W]*(1-u_)+D[b[1]:b[1]+H,b[0]:b[0]+W]*u_)(OFF[q%3],OFF[(q+1)%3]); mx,my=X+wd(DX),Y+wd(DY); night=shot not in DAYS; h,w=z.shape
    up=lambda a:cv2.remap(cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),mx,my,1,borderMode=cv2.BORDER_REPLICATE)
    macro=shot in MACROS; sky=(z>800).astype(np.float32); lz=np.log(np.clip(z,.05,900)).astype(np.float32); n=n.astype(np.float32); c=np.clip(c,0,6).astype(np.float32)
    lum=c@np.float32([.3,.55,.15]); fg=ex.get('fur')          # soft tone from the light
    lap=np.abs(cv2.Laplacian(cv2.medianBlur(lz,3) if not macro else lz,cv2.CV_32F)); e1=np.clip((lap-(.10 if not macro else .012))*(4 if not macro else 40),0,1); ng=np.sqrt(sum(cv2.Sobel(n[...,a],cv2.CV_32F,1,0)**2+cv2.Sobel(n[...,a],cv2.CV_32F,0,1)**2 for a in range(3)))*(1-sky)
    far=np.clip((lz-(FAR.get(shot,(2.05,1.5))[0] if not macro else 9))/FAR.get(shot,(2.05,1.5))[1],0,1); near=np.clip(1.9-lz/1.5,0,1)
    ix=np.zeros((h,w),np.float32) if ix is None else ix.astype(np.float32); be=cv2.GaussianBlur((ix==1).astype(np.float32),(0,0),.8); fi=cv2.GaussianBlur(((ix>0)&(ix<4)).astype(np.float32),(0,0),.8); pr=cv2.GaussianBlur((ix==4).astype(np.float32)+.42*(ix==5),(0,0),1.1).astype(np.float32); em=np.clip(np.abs(cv2.Laplacian(((ix>0)&(ix<4)).astype(np.float32),cv2.CV_32F))*.9,0,1)
    if not night:
        ref=ex.get('ref') or .42; L=np.clip(lum/ref,0,1.6)**.62; L=np.where(sky>.5,1.,L).astype(np.float32); u_=w/960; b1=cv2.GaussianBlur(L,(0,0),2.2*u_); b0=cv2.GaussianBlur(L,(0,0),30*u_); wt=1-np.clip(far*1.8,0,1); loc=.50+(b1-b0)*1.5; fine=cv2.GaussianBlur(L,(0,0),.55*u_); dl=np.clip((b1-fine)/(b1+.10)*4.2-.12,0,1)*wt*(1-sky); hl=np.clip((fine-b1)/(b1+.10)*3.2-.22,0,1)*wt*(1-sky); L=b1*(1-.55*wt)+loc*.55*wt; L=L+.10*wt; L=L-(.31-.17*min(1.,float((ix==1).mean())*7))*be+.10*(fi-be)-.75*pr; bgk=1-.45*np.clip(1-fi,0,1)*(not macro); dl=dl*bgk; hl=hl*np.clip(.4+fi,0,1); L=L+(1.04-L)*far*.86*(1-sky)*(1-fi*.8)
        if (ix==6).any(): sf=cv2.GaussianBlur((ix==6).astype(np.float32),(0,0),.7); L=L*(1-sf)+1.08*sf; dl=dl*(1-sf); hl=hl*(1-sf)          # poured plaster always stays white
        e=np.maximum(e1*np.clip(1.15-far*1.25,.05,1),np.clip((ng-1.15)*.45,0,.85)*np.clip(1-far*1.5,0,1)); e=np.maximum(e*(1-.30*(1-fi)*(not macro)),em)
        if (ix==6).any(): e=e*(1-(ix==6).astype(np.float32))
        L,e,sk,dl,hl=up(L),up(np.clip(e,0,1)),up(sky),up(dl),up(hl); gr,ha,hb,smg=crop(GR),crop(HA),crop(HB),SM[37:37+H,91:91+W]; dk=1-L; dk=dk*(1-sk)+np.clip(.10+.35*(smg-.5),0,.5)*sk
        th=ha*.62+gr*.38; a=np.clip((dk*1.10-th*.86-.04)*2.4,0,1)*.84; b=np.clip((dk*1.28-(hb*.6+gr*.4)-.42)*3,0,1)*.92; ch=1-(1-a)*(1-b); wh=np.clip(((L-.82)*3.2*(1-sk*.85)-gr*.62-.02)*2.2,0,1)*.72; ln=np.clip((e*1.5-gr*.42)*1.7,0,1)*.95
        o=DAY.copy(); o+=(np.float32([226,238,242])-o)*wh[...,None]; ink=np.float32([30,30,33]); o+=(ink-o)*(ch*(1-.75*np.clip(hl*1.6-gr*.35,0,1)))[...,None]; o+=(np.float32([206,220,226])-o)*(np.clip(hl*1.5-gr*.55,0,1)*.55*(ch>.3))[...,None]; o+=(ink-o)*(np.clip((dl*1.55-gr*.42)*1.6,0,1)*.92)[...,None]; o+=(ink-o)*ln[...,None]; PAP,ED=DAY,E1
    else:
        m=c.max(2); L=(1-np.exp(-m*(EXPO.get(shot,5.))))**.62; col=c/np.maximum(m,1e-4)[...,None]; kp=np.clip((c[...,0]/np.maximum(c[...,1],1e-4)-1.9)*1.6,0,1)[...,None]; gy=(c.mean(2)/np.maximum(m,1e-4))[...,None]*.35+.65; col=gy+(col-gy)*kp; L=cv2.bilateralFilter(L.astype(np.float32),5,.25,2); L=L*(1-.45*far)
        L=L+.10*be; e=np.maximum(np.maximum(e1*np.clip(1.4-far,.3,1),em),np.clip((ng-1.5)*.32,0,.65)*np.clip(1.2-far*1.2,.1,1)); e=np.maximum(e*(1-.42*(1-fi)*np.clip(far*1.6,0,1)),em); L,e,sk,nr,col=up(L),up(e),up(sky),up(near),up(col[...,::-1]); fU=up(fi); amp=(.45+.45*nr)*(.66+.34*fU)+.42*fU*(1-nr); gr,ha,smg=crop(GR),crop(HN),SM[37:37+H,91:91+W]; o=NGT.copy(); s=np.clip((.20*(1-Y/H)*1.2+.10*smg)*1.5-gr*.16,0,.5)*sk; o+=(np.float32([150,118,96])-o)*(s*.6)[...,None]
        th=ha*.60+gr*.40; a=np.clip((L*1.32-th*.92-.03)*2.6,0,1); b=np.clip((L-.62)*2.4-gr*.45,0,1); a=np.clip(a*(.34+.62*L)+b*.4,0,1)*(1-sk*.98); sa=.85; cc=np.clip(col*sa+1-sa,0,1)*np.float32([238,242,246]); cc=cc*(.72+.28*np.clip(L,0,1))[...,None]; o+=(cc-o)*a[...,None]
        if ex.get('stars'): o+=(np.float32([214,210,206])-o)*(STAR[:H,:W]*np.clip(sk*1.6-.6,0,1))[...,None]
        ln=np.clip((e*1.5-gr*.55)*1.7,0,1); o+=(np.float32([196,182,170])-o)*(ln*np.clip(1-L*1.35,0,1)*amp)[...,None]; o+=(np.float32([24,20,20])-o)*(ln*np.clip(L*1.8-.55,0,1)*.9)[...,None]
        add=np.zeros((H//4+1,W//4+1,3),np.float32); X4,Y4=np.meshgrid(np.arange(W//4+1,dtype=np.float32)*4,np.arange(H//4+1,dtype=np.float32)*4)
        for x,y,z_,oc,v,kd,r in ex.get('L',[]):
            if z_<=0 or v<.03 or not(-.4<x<1.4 and -.4<y<1.4): continue
            px,py=x*W,(1-y)*H; d2=(X4-px)**2+(Y4-py)**2; R_=r*max(W,H)/1920*(1.9 if kd=='fire' else 1.); g=np.exp(-d2/(2*(R_*3.2)**2))*.40+np.exp(-d2/(2*(R_*1.2)**2))*.45; add+=(g*v)[...,None]*np.float32(BGR[kd])*(.8 if kd=='fire' else .75)
        G=cv2.resize(add,(W,H)); ga=np.clip(G.max(2)/255,0,1); tx=np.clip(.55+1.0*(ga*1.5-th*.6),.35,1.2)[...,None]; o=255-(255-o)*(1-np.clip(G*tx/255,0,.95)); PAP,ED=NGT,E2
        if ex.get('F'): fire(o,ex['F'],z,W,H)
        if ex.get('D'): puff(o,ex['D'],z,W,H)
    for x,y,r,v,kd in ex.get('C',[]):            # small lamps on the water, car lights far off
        A_,B_,C__,wt_=dict(lamp=((70,150,245),(90,160,235),(170,225,255),1.),white=((235,225,215),(0,0,0),(255,252,250),0.),red=((60,50,225),(0,0,0),(110,110,255),0.))[kd]
        px,py=x*W,y*H; R_=int(r*7+8); x0,y0,x1,y1=max(0,int(px-R_)),max(0,int(py-R_)),min(W,int(px+R_)),min(H,int(py+R_*2.4))
        if x1-x0<3 or y1-y0<3 or v<.03: continue
        qx,qy=(X[y0:y1,x0:x1]-px)/r,(Y[y0:y1,x0:x1]-py)/r; d=np.hypot(qx,qy); g_=crop(GR)[y0:y1,x0:x1]; u=o[y0:y1,x0:x1]; u+=(np.float32(A_)-u)*(np.exp(-(d/2.6)**2)*.55*v*(.6+.5*g_))[...,None]; u+=(np.float32(B_)-u)*wt_*(np.exp(-(qx/(.9+.1*np.clip(qy,0,9)))**2)*np.clip(1-qy/13,0,1)*(qy>1)*.55*v*(g_>.35))[...,None]; u+=(np.float32(C__)-u)*(np.clip((1.05-d)*max(2,r*.5),0,1)*min(1,v*1.2))[...,None]
    if ex.get('K'): crack(o,ex['K'][0],W,H,ex['K'][1],0)
    for x,y,r,v in ex.get('E',[]):            # the red eyes
        px,py=x*W,y*H; r=max(r,2.6*max(W,H)/1920); R_=int(r*7+14); x0,y0,x1,y1=max(0,int(px-R_)),max(0,int(py-R_)),min(W,int(px+R_)),min(H,int(py+R_))
        if x1-x0<3 or y1-y0<3 or v<.03: continue
        d=np.sqrt((X[y0:y1,x0:x1]-px)**2+(Y[y0:y1,x0:x1]-py)**2)/r; g_=crop(GR)[y0:y1,x0:x1]; u=o[y0:y1,x0:x1]; dm_=np.clip((2.0-d)*1.2,0,1)*.80*min(1,v*1.5); u+=(np.float32([20,16,18])-u)*dm_[...,None]; gl=np.exp(-(d/2.5)**2)*.55*v; u+=(np.float32([44,34,215])-u)*(gl*(.55+.6*g_)*np.clip(d-.6,0,1))[...,None]
        a=np.clip((1.06-d+.20*(g_-.5))*max(2.5,r*.5),0,1)*min(1,v*1.3); u+=(np.float32([48,40,240])-u)*a[...,None]; c_=np.clip((.62-d)*2.2,0,1)*min(1,v)*.85; u+=(np.float32([120,150,255])-u)*c_[...,None]
    return np.clip(PAP+(o-PAP)*ED,0,255).astype(np.uint8)
def eyes(ex,z):
    o=[]
    for key in('eL','eR'):
        p=ex.get('P',{}).get(key)
        if not p or p[2]<=0 or not ex.get('E') or not(0<p[0]<1 and 0<p[1]<1): continue
        h,w=z.shape; x,y=p[0]*w,(1-p[1])*h; q=z[max(0,int(y)-2):int(y)+3,max(0,int(x)-2):int(x)+3]; v=min(1.,float(ex['E']))
        if q.size and (q>p[2]-.09).mean()>.35 and ex.get('face',1)>.12: o.append((p[0],1-p[1],.0175/p[2]*ex['lens']/36*1920,v))
    ex['eyes_']=o
def load(d,i): c=cv2.imread(f'{d}/{i:04d}_c.png',-1); c=(c[...,::-1].astype(np.float32)/65535)**2*8; z=np.exp((cv2.imread(f'{d}/{i:04d}_z.png',-1).astype(np.float32)-24000)/6000); n=cv2.imread(f'{d}/{i:04d}_n.png').astype(np.float32)/127.5-1; return c,z,n,cv2.imread(f'{d}/{i:04d}_i.png',0)
if __name__=='__main__':
    import json
    T=[]; out=sys.argv[1]; tw=int(os.environ.get('TW',960))
    for a in sys.argv[2:]:
        shot,F=a.split(':'); vt=shot.startswith('v_'); D=f'/root/vt/doc4/art/{shot}'; J=json.load(open(D+'/info.json'))
        for i in map(int,F.split(',')):
            c,z,n,ix=load(D+'/r',i); ex=J['info'][str(i)]; eyes(ex,z); im=draw(shot[2:] if vt else shot,c,z,n,ex,i/J['fps'],i,*((1080,1920) if vt else (1920,1080)),ix); T.append(cv2.resize(im,(tw,int(tw*im.shape[0]/im.shape[1])),interpolation=3))
    k=int(os.environ.get('COL',2))
    while len(T)%k: T.append(T[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(T[i:i+k]) for i in range(0,len(T),k)]),[1,92])
