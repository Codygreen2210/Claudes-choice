# comic scenes for the film: same calls, same timing as the old drawings, new flat ink-and-color art underneath
import cv2,numpy as np,math,pickle,json,functools; import living as L; from draw2d import Pad,curve,fill,brush,outline,clip as cclip,feather,INK; import cairocffi as C
from living import ss,lerp; from gear import G,hx,K as KK
W,H=3840,2160; A='/root/vt/doc7/art/'; cv2.setNumThreads(2)
rd=functools.lru_cache(6)(lambda n,g=0:cv2.imread(A+n+'.png',0 if g else 1))
# ---------- fast little tools: everything works on a small box, never the whole frame
def paint(o,P,col,a=1.,mask=None,blur=0):
    """flat shape onto the picture. P in pixels"""
    h,w=o.shape[:2]; P=np.asarray(P,np.float32); pad=int(blur*3+3); x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-pad,0); x1,y1=np.ceil(P.max(0)).astype(int)+pad; x1,y1=min(w,x1),min(h,y1)
    if x1<=x0 or y1<=y0 or a<=0: return
    m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.int32((P-[x0,y0])*16)],255,16,4); m=cv2.GaussianBlur(m,(0,0),blur) if blur else m
    if mask is not None: m=cv2.min(m,mask[y0:y1,x0:x1])
    lay(o,x0,y0,m,col,a)
def lay(o,x0,y0,m,col,a=1.):
    r=o[y0:y0+m.shape[0],x0:x0+m.shape[1]]; k=cv2.merge([cv2.convertScaleAbs(m,alpha=a) if a<1 else m]*3); f=np.empty_like(r); f[:]=col; r[:]=cv2.add(cv2.multiply(f,k,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k),scale=1/255))
def ell(cx,cy,rx,ry=None,rot=0.,n=48): a=np.linspace(0,6.2832,n,endpoint=False); ry=rx if ry is None else ry; x,y=rx*np.cos(a),ry*np.sin(a); c,s=math.cos(rot),math.sin(rot); return np.c_[cx+x*c-y*s,cy+x*s+y*c]
ORG=((20,96,240),(10,92,240),(36,214,255),(170,250,255)); BLU=((214,128,40),(232,160,60),(255,226,170),(255,255,255)); GRNC=((60,200,90),(40,190,80),(150,255,170),(230,255,235))
def ball(o,x,y,r,t,seed,cols=ORG,tail=(0,0),mask=None,rag=.05,v=1.):
    if v<=0.02: return
    fl=1+.05*math.sin(t*13+seed)+.04*math.sin(t*21+seed*3); r*=.35+.65*min(1,v); q=lambda rr,rg,tl=(0,0):L.ring(x,y,r*rr,rg,t,seed,tl)/16.; v=min(1,v)
    paint(o,q(1.95*fl,0),cols[0],.20*v,mask,r*.10); paint(o,q(1.62*fl,.01),cols[0],.34*v,mask,r*.08); paint(o,q(1.28*fl,rag,tail),cols[1],v,mask); paint(o,q(.93,rag*.35),cols[2],v,mask); paint(o,q(.6*fl,0),cols[3],v,mask)
def view(im,cx,cy,w,ow=W,oh=H):
    """camera on a picture: centre and width in its own pixels, kept inside its edges"""
    h_,w_=im.shape[:2]; w=min(w,w_,h_*ow/oh); h=w*oh/ow; cx=min(max(cx,w/2),w_-w/2); cy=min(max(cy,h/2),h_-h/2); k=ow/w; return np.float32([[k,0,ow/2-cx*k],[0,k,oh/2-cy*k]])
def shoot(im,M): k=M[0,0]; return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR if k<1.6 else cv2.INTER_CUBIC)
T_=lambda M,x,y:(M[0,0]*x+M[0,2],M[1,1]*y+M[1,2])
def nudge(o,x,y,r,dx,dy):
    """push a round patch a little: a head that breathes, an eye that darts"""
    R=int(r*1.9); X,Y=int(x),int(y); h,w=o.shape[:2]; x0,y0,x1,y1=max(0,X-R),max(0,Y-R),min(w,X+R),min(h,Y+R)
    if x1-x0<8 or y1-y0<8: return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); g=np.clip((r*1.75-np.hypot(xx-x,yy-y))/(r*.85),0,1); g=g*g*(3-2*g); s=o[y0:y1,x0:x1].copy(); o[y0:y1,x0:x1]=cv2.remap(s,xx-x0-g*dx,yy-y0-g*dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def drop(o,x,y,s): 
    a=np.linspace(0,2*np.pi,40); f=np.clip(-np.sin(a),0,1); P=np.c_[x+np.cos(a)*s*.62*(1-.45*f),y+np.sin(a)*s*(1+1.5*f**6)]; paint(o,(P-[x,y])*1.16+[x,y],(60,60,110)); paint(o,P,(252,253,252))
def lamps(o,LM,t,k,off=(0,0),mask=None):
    for x,y,r,q,ph,rate in LM:
        if not rate or math.sin(t*rate+ph)>=-.15: continue
        if mask is not None and mask[int(min(mask.shape[0]-1,max(0,y))),int(min(mask.shape[1]-1,max(0,x)))]<200: continue
        X,Y=(x-off[0])*k,(y-off[1])*k
        if -40<X<o.shape[1]+40 and -40<Y<o.shape[0]+40: cv2.circle(o,(int(X*8),int(Y*8)),int(r*k*7.4),(int(q[2]*.26),int(q[1]*.26),int(q[0]*.26)),-1,16,3); cv2.circle(o,(int((X-r*k*.3)*8),int((Y-r*k*.34)*8)),int(r*k*1.3),(150,150,160),-1,16,3)
def needles(o,ND,t,k,off=(0,0),mask=None):
    for x,y,r,v,ax,ay,ph in ND:
        if mask is not None and mask[int(np.clip(y,0,mask.shape[0]-1)),int(np.clip(x,0,mask.shape[1]-1))]<200: continue
        X,Y=(x-off[0])*k,(y-off[1])*k
        if not(-40<X<o.shape[1]+40 and -40<Y<o.shape[0]+40): continue
        a=math.radians(150+240*(v+.07*math.sin(t*2.1+ph)+.03*math.sin(t*7.3+ph*2))); p=lambda s:(int((X+r*k*s*math.cos(a))*8),int((Y+r*k*s*math.sin(a))*8)); cv2.line(o,p(-.2),p(.72),(14,9,13),max(1,int(r*k*.12)),16,3); cv2.circle(o,(int(X*8),int(Y*8)),int(r*k*.15*8),(14,9,13),-1,16,3)
def dart(t,keys): return L.dart(t,keys)
# ---------- yellow boxes: the words on screen, typed as comic captions
from PIL import Image,ImageDraw,ImageFont
@functools.lru_cache(200)
def _cap(txt,size,font): 
    f=ImageFont.truetype(f'/root/vt/doc7/npm/{font}.ttf',size); xs=[0.]+[f.getlength(txt[:i+1]) for i in range(len(txt))]; im=Image.new('L',(int(xs[-1])+size,int(size*1.5))); ImageDraw.Draw(im).text((4,int(size*1.12)),txt,font=f,fill=255,anchor='ls'); return np.array(im),xs
def caption(f,txt,x,y,size,t,t0,cps=26,font='type',col=None,cur=True,anchor='l',a=1.,shadow=True,box=False,kind=None):
    n=int((t-t0)*cps)
    if n<=0: return
    quote=font=='type' and (any(q in txt for q in '"') or (anchor=='c' and size>=50)); big=size>=100; fn='comicb'; s=int(size*2*(.62 if font=='cond' else .80)); m,xs=_cap(txt.upper(),s,fn)
    while xs[-1]>3500: s=int(s*.94); m,xs=_cap(txt.upper(),s,fn)
    w=xs[-1]; X=x*2-(w/2 if anchor=='c' else w if anchor=='r' else 0); X=min(max(X,70),W-70-w); Y=y*2; p=int(s*.42); y0,y1=int(Y-s*1.02),int(Y+s*.40); x0,x1=int(X-p),int(X+w+p); u=ss(0,.12,t-t0); hot=col is not None and col[2]>200 and col[1]>150 and col[0]<140; red=col is not None and col[2]>200 and col[1]<110; grn=col is not None and col[1]>200 and col[2]<160
    bg=(250,253,255) if quote else (60,190,255) if hot else (90,110,250) if red else (150,240,170) if grn else (92,226,255); x1=int(lerp(x0+p*2,x1,ss(0,.16,t-t0))); b=max(6,int(s*.075)); cv2.rectangle(f,(x0+int(b*1.6),y0+int(b*1.6)),(x1+int(b*1.6),y1+int(b*1.6)),(14,9,13),-1); cv2.rectangle(f,(x0,y0),(x1,y1),(14,9,13),-1); cv2.rectangle(f,(x0+b,y0+b),(x1-b,y1-b),bg,-1)
    n=min(n,len(txt)); m=m[:,:int(xs[n])+6]; yy=int(Y-s*1.12); xx=int(X)-4; y0c=max(0,yy); m=m[y0c-yy:]; m=m[:max(0,H-y0c)]; m.size and lay(f,xx,y0c,m,(24,16,22))
# ---------- the radar crew: one group drawing, many cuts
PKC=functools.lru_cache(1)(lambda:pickle.load(open(A+'k_crew.pkl','rb')))
def sweepcrew(o,t,k,off=(0,0),per=4.2,p0=-2.0):
    """turning light and seven dots on the crew's table. k = picture pixels per art pixel"""
    ox,oy=off; cx,cy=738-ox,1026-oy; ym=max(0,int((890-oy)*k)); h,w=o.shape[:2]
    if ym>=h: return
    M=cv2.resize(rd('k_crew_s',1)[int(oy+ym/k):int(math.ceil(oy+h/k)),int(ox):int(math.ceil(ox+w/k))],(w,h-ym),interpolation=1); sy,sx=np.mgrid[0:(h-ym)//4+1,0:w//4+1].astype(np.float32)*4; th=(p0+2*math.pi*t/per); lag=np.mod(th-np.arctan2(((sy+ym)-cy*k)/.27,sx-cx*k),2*math.pi)
    for a,c,q in((.95,(120,236,128),.30),(.55,(140,246,150),.42),(.22,(176,255,190),.62)): m=cv2.resize(((lag<a)*255).astype(np.uint8),(w,h-ym),interpolation=1); m=cv2.threshold(m,127,255,0)[1]; lay(o,0,ym,cv2.min(m,M),c,q)
    ln=np.zeros((h-ym,w),np.uint8); cv2.line(ln,(int(cx*k),int(cy*k-ym)),(int((cx+900*math.cos(th))*k),int((cy+243*math.sin(th))*k-ym)),255,max(2,int(5*k)),16); lay(o,0,ym,cv2.min(ln,M),(236,255,240))
    for i,(x,y) in enumerate(((640,966),(671,951),(704,972),(762,957),(797,973),(832,953),(866,968))):
        x+=5*math.sin(t*.5+i); a=math.atan2((y-1026)/.27,x-738); l=((th-a)%(2*math.pi))/(2*math.pi); f=max(.34,1-1.15*l); r=(7+4.5*max(0,1-7*l))*k; X,Y=(x-ox)*k,(y-oy)*k
        for rr,c,q in((2.1,(120,255,255),.35*f),(1.25,(16,70,20),1),(1.,(60+110*f,200+50*f,255),1)): paint(o,ell(X,Y,r*rr,r*rr*.62),c,q)
def crew(t,cam=((1024,585,2040),(1000,590,1880)),u=0.):
    o=rd('k_crew').copy(); LM,ND=PKC(); m=rd('k_crew_m',1); lamps(o,LM,t,2.,mask=m); needles(o,ND,t,2.,mask=m); sweepcrew(o,t,2.)
    for x,y,r,ax,ay,f,p in((345,260,85,2.4,2.6,2.3,0.),(757,330,95,1.2,2.8,1.7,1.),(1080,180,75,1.4,2.4,1.9,2.4),(1420,270,95,2.,2.2,1.6,3.6)): v=math.sin(t*f+p); nudge(o,x*2,y*2,r*1.3,ax*v*2,ay*v*2)
    return shoot(o,view(o,*[lerp(a,b,u)*2 for a,b in zip(*cam)]))
CL=dict(young=((86,112,590),[(342,301,8.5),(406,299,8.5)],[(0,(0,0)),(.35,(2.6,.6)),(.95,(-2.0,1.)),(1.6,(1.5,.4))],[(309,322,22,.3),(423,312,16,1.2)],(),(1.,1.07)),
        boss=((405,168,716),[],[],[],[(693,408,29,27),(803,408,29,27)],(1.,1.08)),right=((1150,140,660),[],[],[],(),(1.07,1.)),
        back=((850,42,540),[(1033,204,8.),(1094,201,8.)],[(0,(0,.6)),(.5,(-2.2,.5)),(1.2,(2.0,.4))],[],(),(1.,1.07)),hand=((430,738,730),[],[],[],(),(1.,1.06)))
@functools.lru_cache(2)
def _crop(n): (x,y,w),*_=CL[n]; h=int(w*9/16); h=min(h,1152-y); return rd('k_crew8')[y*4:(y+h)*4,x*4:(x+w)*4].copy()
def close(n,t,D=2.):
    (x0,y0,w),E,ks,dr,ln,z=CL[n]; o=_crop(n).copy(); LM,ND=PKC(); m=rd('k_crew_m',1); off=(x0,y0); lamps(o,LM,t+3,4.,off,m); needles(o,ND,t+3,4.,off,m); d=dart(t,ks) if ks else (0,0)
    if n=='hand': sweepcrew(o,t+.6,4.,off)
    for x,y,r in E: nudge(o,(x-x0)*4,(y-y0)*4,r*4.,d[0]*4,d[1]*4)
    for i,(x,y,rx,ry) in enumerate(ln):
        X,Y,RX,RY=(x-x0)*4,(y-y0)*4,rx*4,ry*4; M=np.zeros(o.shape[:2],np.uint8); cv2.ellipse(M,(int(X),int(Y)),(int(RX),int(RY)),0,0,360,255,-1,16); q=((t+.25)/1.5)%1.6; b=X-RX*1.8+RX*3.6*q; paint(o,[[b-30,Y-RY],[b+34,Y-RY],[b-6,Y+RY],[b-70,Y+RY]],(200,255,214),.62,M)
    for x,y,v,p in dr: q=((t+p)/2.2)%1; .02<q<.99 and drop(o,(x-x0)*4-6*q,(y-y0)*4+v*4*q*q,22*min(1,q*6)*(1 if q<.92 else(1-q)/.08))
    h_,w_=o.shape[:2]; k=lerp(z[0],z[1],min(1,t/max(.1,D))); return shoot(o,view(o,w_*.48,h_*(.5+.004*math.sin(t*2.2)),w_/k))
# ---------- the 1948 scope man
@functools.lru_cache(1)
def _s48():
    lab=np.load(A+'k_s48_lab.npy'); nm=json.load(open(A+'k_s48_nm.json')); o=rd('k_s48'); h,w=lab.shape; I=lambda *n:np.isin(lab,[i+1 for i,q in enumerate(nm) if q in n]); up=lambda m:cv2.resize((m*255).astype(np.uint8),(o.shape[1],o.shape[0]),interpolation=1); gl=cv2.GaussianBlur(up(I('glass')),(0,0),1.4); a=math.radians(-24); x0,y0,x1,y1=900,470,1480,920; yy,xx=np.mgrid[y0*2:y1*2,x0*2:x1*2].astype(np.float32)/2; dx,dy=xx-1188,yy-694; u=(dx*math.cos(a)+dy*math.sin(a))/258; v=(-dx*math.sin(a)+dy*math.cos(a))/186; an=np.arctan2(v,u); rr=np.hypot(u,v); b=o.copy(); r=b[y0*2:y1*2,x0*2:x1*2]; g=gl[y0*2:y1*2,x0*2:x1*2]; f=np.empty_like(r); f[:]=(74,154,34); f[rr<.72]=(92,180,53); f[rr<.36]=(118,207,87); dk=np.clip((150-r.max(2).astype(np.float32))/70,0,1)[...,None]*.9; f=(f*(1-dk)+np.float32((28,58,10))*dk).astype(np.uint8); k3=cv2.merge([g]*3); r[:]=cv2.add(cv2.multiply(f,k3,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k3),scale=1/255))
    fc=I('skin','hand','shirt')*np.clip((np.mgrid[0:h,0:w][1]-470)/260.,0,1); lt=cv2.GaussianBlur(up(fc),(0,0),2); lt[o.min(2)<50]=0; return b,g,an,lt,pickle.load(open(A+'k_s48.pkl','rb')),rd('k_s48_m',1),(x0,y0,x1,y1)
def s48(t,u=0.,cam=((926,545,1846),(900,770,1640)),dots=7):
    b,g,an,lt,LM,m,(x0,y0,x1,y1)=_s48(); o=b.copy(); a=math.radians(-24); E=lambda r,th:((1188+r*(258*math.cos(th)*math.cos(a)-186*math.sin(th)*math.sin(a)))*2,(694+r*(258*math.cos(th)*math.sin(a)+186*math.sin(th)*math.cos(a)))*2); th=-1.2+2*math.pi*t/3.8; lag=np.mod(th-an,2*math.pi)
    for q,c,k in((1.05,(128,238,136),.34),(.6,(150,248,160),.45),(.25,(190,255,205),.65)): lay(o,x0*2,y0*2,np.where(lag<q,g,0).astype(np.uint8),c,k)
    e=E(.985,th); n=np.float32([e[1]-1388,-(e[0]-2376)]); n/=np.linalg.norm(n); paint(o,[np.float32((2376,1388))+n*2,np.float32(e)+n*6,np.float32(e)-n*6,np.float32((2376,1388))-n*2],(240,255,244))
    for i,(r,q) in enumerate(((.42,-.55),(.55,-.25),(.60,-.72),(.70,-.42),(.74,-.05),(.83,-.60),(.50,.12))[:dots]):
        q+=.05*math.sin(t*.5+i)-.035*t; x,y=E(r,q); l=((th-q)%(2*math.pi))/(2*math.pi); f=max(.35,1-1.2*l); R=20+10*max(0,1-7*l)
        for rr,c,k in((2.,(110,250,255),.45*f),(1.3,(14,30,16),1),(1.,(30+30*f,130+60*f,255),1),(.5,(150,250,255),f)): paint(o,ell(x,y,R*rr,R*rr*.75,a),c,k)
    lamps(o,LM,t,2.,mask=m); nudge(o,930,640,240,5*math.sin(t*2),4*math.sin(t*2+.6)); M=view(o,*[lerp(p,q,u)*2 for p,q in zip(*cam)]); return shoot(o,M)
# ---------- the big scope, straight down: console and dial base drawn once
@functools.lru_cache(1)
def _dial():
    w,h=4400,2476; g=G(w,h); c=g.c; cx,cy,R=2200,1238,1000; c.set_source_rgba(*hx('17324e')); c.paint(); fill(c,[(0,0),(w,0),(w,170),(0,170)],hx('0d2036')); JW=['ff3a2a','ffb21e','3fe07a','4ac8ff']; r=g.r
    for sd in(0,1):
        X=40 if not sd else 3440; g.at(0,0); g.box(X,60,920,h-120,hx('1f5a72' if not sd else '27518c'),12,20); fill(c,[(X+14,74),(X+906,74),(X+906,104),(X+14,104)],(1,1,1,.25)); fill(c,[(X+14,h-420),(X+906,h-420),(X+906,h-74),(X+14,h-74)],(*INK,.38)); [g.screw(a,b,15) for a in(X+44,X+876) for b in(110,h-110)]; x=250 if not sd else w-250-560
        for j in range(5):
            y=170+j*440; hh=400; g.box(x,y,560,hh,hx(['2f7f92','3a4f9a','2b6fa0','4a3a8c','2f7f92'][(j+sd)%5]),8,14); [g.screw(a,b,10) for a in(x+26,x+534) for b in(y+26,y+hh-26)]; k=(j*2+sd)%5
            if k==0: g.dial(x+165,y+190,112,'ffd45a',r.uniform(.25,.75),1,10); g.dial(x+405,y+190,86,'bff0c8',r.uniform(.25,.75),1,8); g.plate(x+280,y+350,240,40,'ffe9b0')
            elif k==1: [g.jewel(x+80+q*100,y+110,32,JW[(q+sd)%4]) for q in range(5)]; [g.toggle(x+80+q*100,y+270,26,1 if (q+j)%2 else -1) for q in range(5)]; g.plate(x+280,y+350,300,36,'8fd8e8')
            elif k==2: g.meter(x+190,y+150,270,170,'ffd45a',.4); g.knob(x+440,y+150,74); [g.jewel(x+80+q*90,y+315,24,JW[(q+1)%4]) for q in range(5)]
            elif k==3: g.at(x+170,y+195); g.speaker(118); g.end(); g.at(0,0); g.knob(x+400,y+120,58,col='5a1f22',cap='e2523f'); g.knob(x+400,y+270,58); g.plate(x+490,y+350,90,30,'ffd24a')
            else: [g.knob(x+110+q*170,y+130,62,col=['23202e','1f3f6b','5a1f22'][q],cap=['6a6488','4a90d0','e2523f'][q]) for q in range(3)]; [g.plate(x+110+q*170,y+250,120,34,['ffe9b0','ff8a5a','8fd8e8'][q]) for q in range(3)]; [g.jewel(x+110+q*170,y+330,24,JW[q]) for q in range(3)]
        g.end()
    D=lambda r_,col:g.disc(cx,cy,r_,col); g.at(0,0); g.disc(cx+24,cy+34,R*1.21,(*INK,.6)); D(R*1.20,KK); D(R*1.185,hx('8e9ab8')); g.arc(cx,cy,R*1.17,3.5,5.4,R*.022,hx('ffffff')); g.arc(cx,cy,R*1.12,.15,1.9,R*.10,hx('46557c')); D(R*1.075,KK); D(R*1.06,hx('c9d4ea')); D(R*1.005,KK); D(R*.992,hx('1c7f40')); D(R*.75,hx('269a4e')); D(R*.5,hx('32b25c')); D(R*.25,hx('4fcb74'))
    for i in range(72): a=i*math.pi/36; f=lambda q:(cx+q*R*math.sin(a),cy-q*R*math.cos(a)); brush(c,[f(1.012),f(1.03),f(1.05 if i%6 else 1.062)],7 if i%6 else 16,None,7 if i%6 else 14,hx('d2241a') if i%6==0 else KK)
    for i in range(4): a=math.pi/4+i*math.pi/2; g.screw(cx+R*1.125*math.sin(a),cy-R*1.125*math.cos(a),R*.026)
    for q in(.25,.5,.75): g.arc(cx,cy,R*q,0,7,7,(.80,1,.84,.75))
    for i in range(8): a=i*math.pi/4; brush(c,[(cx,cy),(cx+R*.5*math.cos(a),cy+R*.5*math.sin(a)),(cx+R*.985*math.cos(a),cy+R*.985*math.sin(a))],7,6,6,(.80,1,.84,.55))
    c.save(); c.arc(cx,cy,R*.99,0,7); c.clip(); [fill(c,[(cx+q,cy-R),(cx+q+w_,cy-R),(cx+q-1300+w_,cy+R),(cx+q-1300,cy+R)],(1,1,1,.10)) for q,w_ in((-120,150),(90,56))]; c.restore()
    for i in range(110): a=-.45+i*.018; l=.05+.045*math.sin(i*2.3)**2; f=lambda q:(cx+q*R*math.cos(a),cy+q*R*math.sin(a)); brush(c,[f(1.185),f(1.185-l/2),f(1.185-l)],13,9,0)
    g.end(); n=N_(g.p.arr()[...,:3]); return n,g.lamps
def N_(o,k=1.,seed=3): r=np.random.default_rng(seed); h,w=o.shape[:2]; md=cv2.resize(r.normal(0,1,(h//5+1,w//5+1)).astype(np.float32),(w,h),interpolation=2); return np.clip(o*(1+.02*k*md)[...,None]+1.8*k*md[...,None],0,255).astype(np.uint8)
def bigscope(t,k,blips,cx=.5,cy=.5,R=.44,spin=5.2,ph=0.,extra=(),gain=1.,ringm=True,clu=None,h0=0):
    b,LM=_dial(); z=R*H/1000.; CX,CY,RR=cx*W,cy*H,R*H; M=np.float32([[z,0,CX-2200*z],[0,z,CY-1238*z]]); o=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(54,32,13)); s=(ph+t/spin)*2*math.pi
    x0,y0,x1,y1=max(0,int(CX-RR)),max(0,int(CY-RR)),min(W,int(CX+RR)),min(H,int(CY+RR)); yy,xx=np.mgrid[y0:y1:4,x0:x1:4].astype(np.float32); lag=np.mod(s-np.arctan2(xx-CX,CY-yy),2*math.pi); g=np.zeros((y1-y0,x1-x0),np.uint8); cv2.circle(g,(int((CX-x0)*8),int((CY-y0)*8)),int(RR*.99*8),255,-1,16,3)
    for q,c,a in((1.0,(120,236,128),.28),(.58,(140,246,150),.40),(.24,(180,255,196),.60)): m=cv2.threshold(cv2.resize(((lag<q)*255).astype(np.uint8),(x1-x0,y1-y0),interpolation=1),127,255,0)[1]; lay(o,x0,y0,cv2.min(cv2.GaussianBlur(m,(5,5),0),g),c,a)
    e=(CX+RR*.985*math.sin(s),CY-RR*.985*math.cos(s)); n=(math.cos(s)*5,math.sin(s)*5); paint(o,[(CX-n[0]*.4,CY-n[1]*.4),(e[0]-n[0],e[1]-n[1]),(e[0]+n[0],e[1]+n[1]),(CX+n[0]*.4,CY+n[1]*.4)],(240,255,244))
    for b_ in blips:
        v=min(1.6,b_[4]); 
        if v<=.03: continue
        a=b_[1]*2*math.pi; x,y=CX+b_[0]*RR*math.sin(a),CY-b_[0]*RR*math.cos(a); l=((s-a)%(2*math.pi))/(2*math.pi); f=max(.42,1-1.05*l); q=RR*.027*(b_[2]/.0125 if b_[2] else 1)*(1+.45*max(0,1-7*l))*(.4+.6*min(1,v)); q=min(q,RR*.056); al=min(1,v*1.4)
        for rr,c,aa in((2.2,(110,250,255),.45*f),(1.26,(14,30,16),1),(1.,(30+30*f,130+70*f,255),1),(.55,(150,250,255),f)): paint(o,ell(x,y,q*rr,q*rr*.72,a),c,aa*al)
    for i,(x,y,r,c,v,co) in enumerate(extra): v>0 and ball(o,x,y,r*1.15,t,i+3,BLU,v=min(1,v))
    for x,y,r,q,p,rate in LM:
        if rate and math.sin(t*rate+p)<-.15: X,Y=T_(M,x,y); 0<X<W and 0<Y<H and (cv2.circle(o,(int(X*8),int(Y*8)),int(r*z*7.4),(int(q[2]*.26),int(q[1]*.26),int(q[0]*.26)),-1,16,3))
    return o
# ---------- sky pieces
@functools.lru_cache(4)
def cloudm(sc,flip,w=W,h=H,x=0,y=0): q=cv2.imread(A+'cloud4.png'); m=((q.max(2)<78)*255).astype(np.uint8); m=cv2.GaussianBlur(m,(0,0),2); m=m[:,::-1].copy() if flip else m; return cv2.warpAffine(m,np.float32([[sc,0,x],[0,sc,y]]),(w,h))
def stars(o,t,n=90,y1=.55,mask=None,seed=5):
    r=np.random.default_rng(seed)
    for _ in range(n):
        x,y,q,p=r.uniform(0,o.shape[1]),r.uniform(10,y1*o.shape[0]),r.uniform(2.4,6),r.uniform(0,6)
        if math.sin(t*2.4+p)>-.6 and (mask is None or mask[int(y),int(x)]>200): cv2.circle(o,(int(x*8),int(y*8)),int(q*8),(255,240,215),-1,16,3)
def litsky(o,B,mask,cl,t,col=((150,70,30),(140,80,96)),edge=((30,60,150),(40,130,250)),R=520,dark=(16,6,5)):
    """the lights tint the sky around them and burn the edges of the clouds"""
    h,w=o.shape[:2]; f=np.full((h//8+1,w//8+1),9.,np.float32); yy,xx=np.mgrid[0:h//8+1,0:w//8+1].astype(np.float32)*8
    for bx,by,v in B: v>.05 and np.minimum(f,np.hypot(xx-bx,(yy-by)*1.15)/(R*min(1,v)),out=f)
    F=cv2.resize(f,(w,h),interpolation=1); any_=f.min()<1.3; sk=lambda r,v:cv2.min(cv2.convertScaleAbs((F<r).astype(np.uint8),alpha=v),mask)
    if any_: lay(o,0,0,sk(.95,90),col[0]); lay(o,0,0,sk(.55,110),col[1])
    if cl is not None:
        lay(o,0,0,cv2.min(cl,mask),dark,.96)
        if any_:
            for dx,dy,q,c in((6,14,1.25,edge[0]),(4,8,.8,edge[1])): e=cv2.subtract(cl[:h-dy,dx:],np.zeros_like(cl[:h-dy,dx:])); a=cl[dy:,:w-dx]; s=np.zeros_like(cl); s[dy:,:w-dx]=cv2.subtract(cl[dy:,:w-dx],cl[:h-dy,dx:]); lay(o,0,0,cv2.min(s,sk(q,255)),c)
# ---------- control tower
@functools.lru_cache(1)
def _tower():
    import p2c_test as T,photo2comic as P,pop
    a=pop.tower()[:3]; o,lab,nm=a; I=lambda *n:(np.isin(lab,[i+1 for i,q in enumerate(nm) if q in n])*255).astype(np.uint8); out=cv2.erode(I('sky','ground','dc3','wing'),np.ones((9,9))); sky=I('sky'); inn=cv2.GaussianBlur(cv2.bitwise_not(out),(0,0),1.4); er=cv2.erode(out,np.ones((11,11))); s=4; e4=(er[::s,::s]>0).astype(np.uint8); _,lb=cv2.distanceTransformWithLabels(1-e4,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); o4=o[::s,::s]; Tb=np.zeros((lb.max()+1,3),np.uint8); Tb[lb[e4>0]]=o4[e4>0]; far=cv2.resize(Tb[lb],(o.shape[1],o.shape[0]),interpolation=1); far[er>0]=o[er>0]; skb=cv2.dilate(sky,np.ones((45,45))); skb[1520:]=0; h,w=sky.shape; cl=cv2.max(cloudm(.78,False,w,h,-80,-640),cloudm(.82,True,w,h,1880,-480))
    lt=cv2.GaussianBlur((I('shirt','arm','hair','skin','sill','frame')*np.clip(1.25-np.mgrid[0:h,0:w][0]/1730.,0,1)*(o.min(2)>28)).astype(np.uint8),(0,0),2.5); return N_(o),N_(far),inn,skb,cl,lt,pop.tower.gear.lamps,pop.tower.mask
def tower(t,k,lights=None,T=9.,man=True,cam=((1940,1330,3840),(2080,1240,3580)),u=None):
    o_,far,inn,skb,cl,lt,LM,m=_tower(); o=far.copy(); h,w=skb.shape; stars(o,t,80,.27,skb); B=[]
    if lights is None: B=[(x-42*t+30*math.sin(t*.9+i*1.7),y+23*math.sin(t*1.3+i*2.1),r,1.) for i,(x,y,r) in enumerate(((2170,450,66),(2600,290,52),(3190,490,58),(920,365,58),(480,548,46)))]
    else: B=[(x*w*.98,y*h*.72,r*2.6,v) for x,y,r,c,v in lights(t)]
    litsky(o,[(x,y,v) for x,y,r,v in B],skb,cv2.warpAffine(cl,np.float32([[1,0,-17*t],[0,1,0]]),(w,h)),t); q=np.random.default_rng(5)
    for (ax,ay),(bx,by),n in(((0,1138),(1346,990),16),((1730,1211),(2884,1346),12),((1596,1000),(3650,971),24),((1730,904),(3650,875),30),((0,904),(1519,875),22)):
        for i in range(n+1):
            if (i+int(t*5))%9: x,y=lerp(ax,bx,i/n),lerp(ay,by,i/n); cv2.circle(o,(int(x),int(y)),int(4.4+(y-846)/47),(90,215,255) if i%4 else (90,110,255),-1,16)
    for i,(x,y,r,v) in enumerate(B): ball(o,x,y,r,t,i+1,ORG,(r*1.7*.92,-r*1.7*.39) if i%2==0 and lights is None else(0,0),skb,v=v)
    j=o_.copy(); lamps(j,LM,t,1.,mask=m); B and lay(j,0,0,lt,(60,150,255),(.20+.07*math.sin(t*9)+.04*math.sin(t*21))*min(1,max(b[3] for b in B)))
    k3=cv2.merge([inn]*3); d=20*(min(1,t/T)-.5)*2; o=cv2.warpAffine(o,np.float32([[1,0,d],[0,1,0]]),(w,h),borderMode=1); o=cv2.add(cv2.multiply(j,k3,scale=1/255),cv2.multiply(o,cv2.bitwise_not(k3),scale=1/255)); nudge(o,2950,1340,230,4*math.sin(t*1.9),4*math.sin(t*1.9+.5)); u=min(1,t/T) if u is None else u; return shoot(o,view(o,*[lerp(a,b,u) for a,b in zip(*cam)]))
# ================= part two
@functools.lru_cache(1)
def _cap4(): im=rd('k_cap'); return im,rd('k_cap_sky',1),rd('k_cap_lit',1),pickle.load(open(A+'k_cap.pkl','rb')),rd('k_cap_wm',1)
def capitol(t,lights,cam=((2048,1010,4000),(2140,960,3500)),u=0.,cols=ORG,tails=True):
    im,sky,lit,win,wm=_cap4(); o=im.copy()
    for i,(x,y,w,h) in enumerate(win):
        if i%5==2 and math.sin(t*(2.+i%4)+i)>.75: r=o[y*2:(y+h)*2,x*2:(x+w)*2]; r[:]=cv2.convertScaleAbs(r,alpha=.45)
    M=view(o,*[lerp(a,b,u) for a,b in zip(*cam)]); k=M[0,0]; vm=max([l[3] for l in lights]+[0]); vm>0 and lay(o,0,0,lit,(70,160,255),(.42+.14*math.sin(t*9)+.08*math.sin(t*23))*min(1,vm)); B=[((x*W-M[0,2])/k,(y*H-M[1,2])/k,r,v) for x,y,r,v in lights]; stars(o,t,60,.4,sky); litsky(o,[(x,y,v) for x,y,r,v in B],sky,None,t,R=430)
    for i,(x,y,r,v) in enumerate(B): ball(o,x,y,r/k,t,i+1,cols,(r/k*1.9*.85,-r/k*1.9*.52) if tails and i%3!=1 else(0,0),sky,v=v)
    return shoot(o,M)
@functools.lru_cache(1)
def _sky4():
    "Washington from across the river: Monument, Capitol, Lincoln Memorial, drawn after the Highsmith night photo"
    w,h=4400,2476; p=Pad(w,h); c=p.c; c.set_source_rgba(*hx('103a80')); c.paint(); fill(c,curve([(0,1180),(700,1130),(1500,1190),(2400,1120),(3300,1180),(4400,1130),(4400,1500),(0,1500)],True,20),hx('1a4892')); hor=1420; r=np.random.default_rng(12)
    P=[(0,hor)]+[(x,hor-40-30*math.sin(x/310.)-22*math.sin(x/97.+1)) for x in range(0,w+60,60)]+[(w,hor+120),(0,hor+120)]; fill(c,P,hx('0b1c44'))
    x=-20
    while x<w:   # low city blocks with lit windows
        bw,bh=r.uniform(70,210),r.uniform(40,120); y=hor+26; col=['142a5c','1b3570','10234e','23407e'][int(r.integers(4))]; fill(c,[(x,y+90),(x,y-bh),(x+bw,y-bh),(x+bw,y+90)],hx(col)); fill(c,[(x+bw*.72,y+90),(x+bw*.72,y-bh),(x+bw,y-bh),(x+bw,y+90)],(*INK,.5)); c.set_line_width(5); c.set_source_rgba(*KK); c.rectangle(x,y-bh,bw,bh+90); c.stroke()
        for a in np.arange(x+14,x+bw-16,24):
            for b in np.arange(y-bh+14,y+20,28):
                if r.random()<.42: c.rectangle(a,b,10,14); c.set_source_rgba(*hx('ffd45a' if r.random()<.8 else 'fff4c8')); c.fill()
        x+=bw+r.uniform(-6,30)
    # Washington Monument
    mx=2330; b=hor+110; fill(c,[(mx-52,b),(mx-34,330),(mx,262),(mx+34,330),(mx+52,b)],hx('f3f6ff')); fill(c,[(mx+8,b),(mx+5,276),(mx+34,330),(mx+52,b)],hx('8f9ed0')); fill(c,[(mx-34,330),(mx,262),(mx+34,330)],hx('ffffff')); fill(c,[(mx+3,330),(mx,262),(mx+34,330)],hx('7686bd')); brush(c,[(mx-52,b),(mx-43,800),(mx-34,330)],12,12,9); brush(c,[(mx+52,b),(mx+43,800),(mx+34,330)],16,17,12); brush(c,[(mx-34,330),(mx,262),(mx+34,330)],9,11,9); brush(c,[(mx-36,332),(mx+36,332)],6,6,6); [c.new_path() or (c.arc(mx+q,306,5,0,7),c.set_source_rgba(*hx('ff3a2a')),c.fill()) for q in(-8,9)]; feather(c,(mx+12,1380),(mx+14,420),34,26,4,.35,4)
    # Lincoln Memorial
    lx,ly=3330,hor+150; fill(c,[(lx-250,ly),(lx-250,ly-26),(lx+250,ly-26),(lx+250,ly)],hx('f3f6ff')); fill(c,[(lx-220,ly-26),(lx-220,ly-170),(lx+220,ly-170),(lx+220,ly-26)],hx('ffcf5a')); 
    for i in range(12): q=lx-206+i*36.4; fill(c,[(q,ly-26),(q,ly-166),(q+18,ly-166),(q+18,ly-26)],hx('ffffff')); fill(c,[(q+11,ly-26),(q+11,ly-166),(q+18,ly-166),(q+18,ly-26)],hx('9fb0dc')); brush(c,[(q,ly-26),(q,ly-166)],3.4,3.4,3.4); brush(c,[(q+18,ly-26),(q+18,ly-166)],4,4,4)
    for y0,y1,m in((ly-206,ly-166,240),(ly-250,ly-206,196)): fill(c,[(lx-m,y1),(lx-m,y0),(lx+m,y0),(lx+m,y1)],hx('eef2ff')); c.set_line_width(7); c.set_source_rgba(*KK); c.rectangle(lx-m,y0,2*m,y1-y0); c.stroke()
    c.rectangle(lx-250,ly-26,500,26); c.stroke()
    # river and dark trees in front
    def trees(y,amp,step,col,sd):
        q=np.random.default_rng(sd); P=[(-50,h+20)]; x=-50
        while x<w+80: P.append((x,y-amp*q.uniform(.35,1)*(1 if int(x/step)%3 else .55))); x+=q.uniform(.4,1)*step
        P.append((w+60,h+20)); fill(c,curve(P,True,8,.6),hx(col))
        for i in range(260): a=q.uniform(-20,w+20); b=y+q.uniform(-amp*.5,60); R=q.uniform(12,34); c.new_path(); c.arc(a,b,R,0,7); c.set_source_rgba(*hx(col)); c.fill()
    trees(1640,64,90,'071230',3)
    fill(c,curve([(0,1690),(900,1666),(2000,1692),(3200,1660),(4400,1684),(4400,2300),(0,2300)],True,20),hx('123c84')); 
    for i in range(150): x=r.uniform(-80,w); y=r.uniform(1720,2120); l=r.uniform(60,320); brush(c,[(x,y),(x+l/2,y+r.uniform(-4,4)),(x+l,y)],0,r.uniform(5,12),0,hx(['2a62b8','ffd45a','071838','4a86d8'][int(r.choice(4,p=[.4,.18,.3,.12]))]))
    for q in range(7): brush(c,[(mx-46+q*13+r.uniform(-9,9),1720+q*44),(mx+r.uniform(-30,30),1734+q*46),(mx+52-q*5,1720+q*44)],0,20,0,hx('dfe8ff'))
    for q in range(6): brush(c,[(lx-210+q*18,1722+q*40),(lx,1728+q*42),(lx+210-q*22,1720+q*40)],0,17,0,hx('ffcf5a'))
    trees(2150,170,150,'05070f',8)
    im=N_(p.arr()[...,:3]); 
    # the real Capitol drawing, small, on its hill
    q=rd('k_cap'); s=.335; k=cv2.resize(q[380:2010,300:2960],None,fx=s,fy=s,interpolation=cv2.INTER_AREA); hv=cv2.cvtColor(k,cv2.COLOR_BGR2HSV); bl=((hv[...,0]>98)&(hv[...,0]<122)&(hv[...,1]>120)&(k.max(2)>60))|((k.max(2)<70)&(np.mgrid[0:k.shape[0],0:k.shape[1]][0]<300)); n,lb=cv2.connectedComponents(cv2.morphologyEx(bl.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3)))); top=np.unique(np.r_[lb[0],lb[:200,0],lb[:200,-1]]); sk=np.isin(lb,top[top>0]); fg=cv2.GaussianBlur(((~sk)*255).astype(np.uint8),(0,0),.8); X,Y=560,hor-k.shape[0]+150; fg[-40:]=cv2.multiply(fg[-40:],np.tile(np.linspace(255,0,40).astype(np.uint8)[:,None],(1,fg.shape[1])),scale=1/255); r_=im[Y:Y+k.shape[0],X:X+k.shape[1]]; k3=cv2.merge([fg]*3); r_[:]=cv2.add(cv2.multiply(k,k3,scale=1/255),cv2.multiply(r_,cv2.bitwise_not(k3),scale=1/255))
    sky=np.zeros((h,w),np.uint8); sky[:hor-60]=255; a=im.astype(int); notsky=(np.abs(a[...,0]-128)+np.abs(a[...,1]-58)+np.abs(a[...,2]-16)>70)&(np.abs(a[...,0]-146)+np.abs(a[...,1]-72)+np.abs(a[...,2]-26)>70); sky[cv2.morphologyEx(notsky.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))>0]=0; sky=cv2.GaussianBlur(sky,(0,0),1.2); cl=cv2.max(cloudm(1.12,False,w,h,-330,-700),cloudm(1.0,True,w,h,2080,-760)); return im,sky,cl
def skyline(t,lights,cam=((2150,1120,3900),(2200,1080,3500)),u=0.,cols=ORG,tails=True,clouds=True):
    im,sky,cl=_sky4(); o=im.copy(); h,w=sky.shape; M=view(o,*[lerp(a,b,u) for a,b in zip(*cam)]); k=M[0,0]; B=[((l[0]*W-M[0,2])/k,(l[1]*H-M[1,2])/k,l[2]/k,l[3]) for l in lights]; stars(o,t,110,.5,sky); litsky(o,[(x,y,v) for x,y,r,v in B if r*k>30],sky,cv2.warpAffine(cl,np.float32([[1,0,-14*t],[0,1,0]]),(w,h),borderMode=cv2.BORDER_REFLECT) if clouds else None,t,R=480)
    for i,(x,y,r,v) in enumerate(B): ball(o,x,y,r,t,i+1,lights[i][4] if len(lights[i])>4 else cols,(r*1.9*.85,-r*1.9*.52) if tails and i%3!=1 else(0,0),sky,v=v)
    return shoot(o,M)
# ---------- the pilot, up close
@functools.lru_cache(1)
def _pil(): return rd('k_pil'),rd('k_pil_m',1),rd('k_pil_lit',1)
def pilot(t,D=2.,vis=(1,1,1,1),z=(1.,1.08),look=((0,(0,0)),(.35,(-9,2)),(1.1,(7,-1)),(1.8,(1,-5)))):
    b,m,lit=_pil(); o=b.copy(); B=[(1330+34*math.sin(t*.8),470+22*math.sin(t*1.1+1),92),(1640-20*math.sin(t*.6),700+26*math.sin(t*.9),50),(1500+16*math.sin(t*.9+2),250+14*math.sin(t*1.3),36),(1290+18*math.sin(t*.7+4),850+16*math.sin(t*1.2+2),42)]
    for i,(x,y,r) in enumerate(B): ball(o,x*2,y*2,r*2*(1+.07*math.sin(t*2.6+i*1.9)),t,20+i,BLU,mask=m,rag=.022,v=vis[i])
    lay(o,0,0,lit,(255,214,150),(.40+.22*math.sin(t*2.6)+.05*math.sin(t*17))*min(1,sum(vis)/2)); d=dart(t,look); [nudge(o,x*2,y*2,r*2,d[0]*2*k,d[1]*2*k) for x,y,r,k in((657,472,33,1),(952,455,30,.8))]
    for x,y,v,s,p in((588,588,80,13,.2),(1020,540,34,9,1.3),(660,300,24,8,2.2)): q=((t+p)/2.6)%1; .02<q<.99 and drop(o,(x-6*q)*2,(y+v*q*q)*2,s*2*min(1,q*5)*(1 if q<.94 else(1-q)/.06))
    return shoot(o,view(o,2010,1130,4000/lerp(z[0],z[1],min(1,t/D))))
# ---------- night air: clouds, city lights far below, speed lines
@functools.lru_cache(2)
def _air(sd=0):
    r=np.random.default_rng(8+sd); return [(r.uniform(-300,4300),r.random(),r.random()) for _ in range(420)],[(r.uniform(0,5200),r.uniform(40,2100),r.uniform(500,1600),r.uniform(4,10)) for _ in range(30)]
@functools.lru_cache(1)
def _night(): 
    p=Pad(); c=p.c; c.set_source_rgb(.03,.035,.075); c.paint(); fill(c,curve([(-100,1640),(900,1600),(2000,1660),(3000,1590),(3940,1650),(3940,2300),(-100,2300)]),hx('0d1436')); return N_(p.arr()[...,:3])
def air(t,dr=-1,lines=True,tilt=-.12,city=True,speed=1.,cl=True):
    o=_night().copy(); C_,Ln=_air()
    if cl:
        for (sc,fl,x,y),v,c in(((1.35,False,-300,-40),92,(100,44,18)),((1.15,True,900,-10),160,(84,38,16))): m=cloudm(sc,fl,W,H,x,y); lay(o,0,0,cv2.warpAffine(m,np.float32([[1,0,-dr*v*t*speed-60*(1 if dr<0 else -1)],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT),c)
    if city:
        for x,d,e in C_: y=1740+400*d**1.2; k=.5+d; X=(x-dr*110*k*t*speed)%4600-300; s=int(9*k+2); cv2.rectangle(o,(int(X),int(y)),(int(X)+s,int(y+s*.8)),(60,200,255) if e<.75 else (180,240,255),-1)
    if lines:
        for x,y,l,w_ in Ln: X=(x-dr*3000*t*speed)%6400-1600; q=tilt*(1 if dr<0 else -1); paint(o,[(X,y),(X+l*.5,y+q*l*.5-w_/2),(X+l,y+q*l),(X+l*.5,y+q*l*.5+w_/2)],(214,150,90),.8)
    return o
@functools.lru_cache(2)
def _jet(sc=2.05,x=330,y=1010,rot=-.13,persp=True):
    import new3 as N; q=N.jet((x,y,rot,sc)).arr()
    if persp: a=np.float32([[330,500],[3700,500],[3700,1500],[330,1500]]); b=np.float32([[120,560],[3560,330],[3560,1010],[120,1960]]); q=cv2.warpPerspective(q,cv2.getPerspectiveTransform(a,b),(W,H),flags=2)
    m=q[...,3].copy(); g=N.grit(q[...,:3],1.1); hv=cv2.cvtColor(g,cv2.COLOR_BGR2HSV); fl=(((hv[...,0]<32)&(hv[...,1]>120)&(np.mgrid[0:H,0:W][1]>3150)&(m>120))*255).astype(np.uint8) if persp else np.zeros((H,W),np.uint8); keep=cv2.bitwise_not(cv2.dilate(fl,np.ones((9,9)))); lit=((g.min(2)>110)*(m/255.)).astype(np.float32); Y,X=np.mgrid[0:H,0:W].astype(np.float32); rb=cv2.GaussianBlur((lit*255*np.clip((Y-(2020-.30*X))/260,0,1)*np.clip((X-240)/1000,0,1)).astype(np.uint8),(0,0),3); m=cv2.min(m,keep); ys,xs=np.where(fl>0); root=(float(xs.min()+20),float(ys[xs<xs.min()+80].mean())) if len(xs) else (3400,660); g=cv2.min(g,cv2.merge([keep]*3)); return g,m,rb,root
def jetput(o,t,x=0.,y=0.,s=1.,flip=False,rot=0.,glow=(255,205,120),gv=.4,ph=0.):
    g,m,rb,root=_jet(); a=.010*math.sin(t*1.3+ph)+rot; f=-1 if flip else 1; M=np.float32([[s*f*math.cos(a),s*math.sin(a)*1,0],[-s*f*math.sin(a),s*math.cos(a),0]]); cx,cy=1900,1080; M[:,2]=np.float32([1920+x+14*math.sin(t*1.5+ph),1080+y+24*math.sin(t*1.9+.6+ph)])-M[:,:2]@np.float32([cx,cy]); X,Y=M[:,:2]@np.float32(root)+M[:,2]; th=math.atan2(*(M[:,:2]@np.float32([1,-.234]))[::-1])
    for ln,wd,c in((660,116,(16,92,250)),(430,72,(40,200,255)),(220,40,(210,250,255))):
        ln*=s*(1+.13*math.sin(t*41+ph)+.09*math.sin(t*67)); P=[(v*ln,-wd*s*(1-v)**.75*(1+.16*math.sin(v*9-t*50))) for v in np.linspace(0,1,14)]; P+=[(p,-w) for p,w in P[::-1]]; paint(o,[(X-60*s*math.cos(th)+p*math.cos(th)-w*math.sin(th),Y-60*s*math.sin(th)+p*math.sin(th)+w*math.cos(th)) for p,w in P],c)
    q=g
    if gv>0: q=g.copy(); lay(q,0,0,rb,glow,gv+.16*math.sin(t*4+3)*min(1,gv*2.5))
    B=np.float32([[0,0,1],[W,0,1],[W,H,1],[0,H,1]])@M.T; x0,y0=np.maximum(np.floor(B.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(B.max(0)).astype(int),[W,H])
    if x1<=x0 or y1<=y0: return
    M2=M.copy(); M2[:,2]-=[x0,y0]; sz=(int(x1-x0),int(y1-y0)); fl=cv2.INTER_AREA if s<.55 else 1; a_=cv2.warpAffine(q,M2,sz,flags=1); k3=cv2.merge([cv2.warpAffine(m,M2,sz,flags=1)]*3); r=o[y0:y1,x0:x1]; r[:]=cv2.add(cv2.multiply(a_,k3,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k3),scale=1/255))
def zoom(o,z,cx=.5,cy=.5): return shoot(o,view(o,W*cx,H*cy,W/z)) if z>1.002 else o
LT4=lambda t:[(2510+100*math.sin(t*.9),300+44*math.sin(t*1.3),124),(3580+48*math.sin(t*.7+2),1700+52*math.sin(t*1.1),108),(660+80*math.sin(t*.8+1),660+44*math.sin(t*1.2+2),148),(1920+120*math.sin(t*.75+3),1840+52*math.sin(t*1.15+1),200)]
def jets(t,k=0): o=air(t); jetput(o,t*.9,760-50*t,-560,.42,gv=0,ph=2.); jetput(o,t,-90+40*t,170,.90,gv=0.); return zoom(o,1.02+.02*t)
def jetlit(t,vis=(1,1,1,1),z0=1.02,front=3):
    o=air(t); B=LT4(t)
    for i,(x,y,r) in enumerate(B): i!=front and ball(o,x,y,r*(1+.05*math.sin(t*4+i)),t,30+i,BLU,rag=.03,v=vis[i])
    jetput(o,t,gv=.4*min(1,sum(vis)/3)); x,y,r=B[3]; ball(o,x,y,r*(1+.05*math.sin(t*4+3)),t,33,BLU,rag=.03,v=vis[3]); return zoom(o,z0+.018*t,.47,.49)
def jetchase(t,vis=(1,1,1,1)):
    "the jet running flat out; the four lights stay just as far ahead"
    o=air(t,speed=1.5); 
    for i,(x,y,r) in enumerate(((360,520,64),(560,860,74),(210,1080,58),(690,360,50))): ball(o,x+36*math.sin(t*.9+i*2),y+30*math.sin(t*1.2+i),r,t,40+i,BLU,(r*2.6,-r*.5),v=vis[i])
    jetput(o,t,640,170,.62,gv=.28); return zoom(o,1.01+.012*t,.4,.5)
def nose(t,k=0):
    "the nose, where the jet keeps its own radar"
    g,m=_nose(); o=air(t,city=False); 
    for i in range(4): q=((t*.9+i/4)%1); R=260+1100*q; a=np.linspace(math.pi*.80,math.pi*1.22,30); P=np.r_[np.c_[1560+R*np.cos(a),1110+R*np.sin(a)],np.c_[1560+(R-26*(1-q)-4)*np.cos(a[::-1]),1110+(R-26*(1-q)-4)*np.sin(a[::-1])]]; paint(o,P,(110,250,150),1-q)
    M=np.float32([[1,0,10*math.sin(t*1.7)],[0,1,14*math.sin(t*2.1)]]); a_=cv2.warpAffine(g,M,(W,H),borderMode=1); k3=cv2.merge([cv2.warpAffine(m,M,(W,H),borderMode=1)]*3); o=cv2.add(cv2.multiply(a_,k3,scale=1/255),cv2.multiply(o,cv2.bitwise_not(k3),scale=1/255)); return zoom(o,1.01+.02*t,.4,.5)
@functools.lru_cache(1)
def _nose(): 
    import new3 as N; q=N.jet((1210,1330,-.11,4.9)).arr(); return N.grit(q[...,:3],1.1),q[...,3].copy()
# ---------- the airliner, a DC-4, from the side (four engines, one fin)
def metal(c,P,hi,sh,bk,o=6,fe=()):
    ME,HI,SH=hx('b4c2d8'),hx('f2f8ff'),hx('5c739e'); fill(c,P,ME); cclip(c,P); fill(c,hi,HI); fill(c,sh,SH); fill(c,bk,KK); [feather(c,*f) for f in fe]; c.restore(); outline(c,P,o,(0,1),1.1)
@functools.lru_cache(1)
def _dc4():
    p=Pad(); c=p.c; c.translate(250,1180); c.rotate(.05); c.scale(1.0,1.0)
    fin=curve([(2560,-60,1),(2700,-330),(2790,-440),(2880,-450),(2940,-390),(2990,-120),(3060,20,1)]); metal(c,fin,[(2560,-60),(2760,-420),(2790,-420),(2640,-60)],[(2850,-480),(3080,-480),(3080,40),(2900,40)],[(3300,0),(3301,0),(3301,1)],9,[((2850,-380),(2880,0),22,-60,6,.2,3)]); brush(c,curve([(2850,-430),(2880,-200),(2900,0)],False),6,7,4)
    fill(c,[(2700,-250),(2930,-250),(2950,-190),(2670,-190)],hx('c8281e'))
    b=curve([(60,40),(90,-40),(200,-120),(380,-168),(700,-186),(1500,-186),(2200,-150),(2700,-70),(3080,10),(3140,40,1),(3060,66),(2700,110),(2200,168),(1500,196),(700,196),(330,176),(150,120)])
    metal(c,b,curve([(180,-90),(500,-150),(1500,-160),(2400,-110),(3100,20),(2400,-70),(1500,-116),(500,-106)]),curve([(60,90),(500,110),(1500,120),(2500,90),(3150,60),(3150,300),(60,300)]),curve([(140,140),(600,164),(1500,172),(2400,140),(3000,90),(3000,320),(140,320)]),12,[((300,160),(1500,172),60,-44,7,1.0,1),((1520,172),(2700,108),60,-42,7,1.0,2)])
    fill(c,curve([(76,-6),(500,-30),(1500,-34),(2500,-10),(3080,26),(2500,14),(1500,2),(500,4)]),hx('c8281e'))
    for i in range(19):
        x=560+i*96; q=ell(x,-72+.012*(i-6)**2,22,28); fill(c,[(a,b_) for a,b_ in q],KK); fill(c,[(x+(a-x)*.76,-72+.012*(i-6)**2+(b_+72-.012*(i-6)**2)*.80) for a,b_ in q],hx('ffd45a' if i%7!=4 else '3a4a70')); 
    cw=curve([(196,-118,1),(300,-160),(400,-172,1),(420,-104,1),(250,-84,1)]); fill(c,cw,hx('123060')); fill(c,[(230,-110),(300,-148),(330,-150),(270,-94)],hx('bfe2ff')); outline(c,cw,8); [brush(c,[(x,-150+q),(x+14,-92)],8,8,8) for x,q in((290,0),(350,-14))]
    ts=curve([(2760,40,1),(3000,10),(3180,14),(3190,34),(3000,62),(2800,70,1)]); metal(c,ts,[(2760,20),(3200,8),(3200,24),(2760,38)],[(2700,46),(3220,34),(3220,90),(2700,90)],[(3300,0),(3301,0),(3301,1)],8)
    # far props, near wing, two engines
    wg=curve([(1180,110,1),(1500,86),(1960,96,1),(1900,180),(1500,232),(1240,200)]); metal(c,wg,[(1180,100),(1960,86),(1960,112),(1180,132)],curve([(1180,160),(1500,176),(1960,140),(1960,300),(1180,300)]),curve([(1240,196),(1500,214),(1900,170),(1900,320),(1240,320)]),11,[((1300,204),(1860,176),30,-30,6,1.0,5)])
    for ex,ey,s in((1080,120,1.),(960,188,1.12)):
        e=curve([(ex-10*s,ey-60*s,1),(ex+60*s,ey-72*s),(ex+240*s,ey-54*s),(ex+400*s,ey-10*s,1),(ex+240*s,ey+58*s),(ex+60*s,ey+72*s),(ex-10*s,ey+60*s,1)]); metal(c,e,[(ex-20*s,ey-44*s),(ex+380*s,ey-26*s),(ex+380*s,ey-10*s),(ex-20*s,ey-16*s)],[(ex-20*s,ey+16*s),(ex+400*s,ey+10*s),(ex+400*s,ey+100*s),(ex-20*s,ey+100*s)],[(ex-20*s,ey+46*s),(ex+300*s,ey+36*s),(ex+300*s,ey+100*s),(ex-20*s,ey+100*s)],9); q=ell(ex-8*s,ey,20*s,60*s); fill(c,[tuple(v) for v in q],KK); q=ell(ex-30*s,ey,30*s,17*s); fill(c,[tuple(v) for v in q],hx('d6e0f0')); outline(c,q,6); brush(c,[(ex+90*s,ey-68*s),(ex+98*s,ey),(ex+90*s,ey+68*s)],6,6,6); brush(c,curve([(ex+130*s,ey+40*s),(ex+230*s,ey+50*s),(ex+330*s,ey+40*s)],False),14,18,0,hx('6a2c1a'))
    a=p.arr(); import new3 as N; return N.grit(a[...,:3],1.),a[...,3].copy()
def putlay(o,g,m,M):
    B=np.float32([[0,0,1],[W,0,1],[W,H,1],[0,H,1]])@M.T; x0,y0=np.maximum(np.floor(B.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(B.max(0)).astype(int),[W,H])
    if x1<=x0 or y1<=y0: return
    M2=M.copy(); M2[:,2]-=[x0,y0]; sz=(int(x1-x0),int(y1-y0)); a_=cv2.warpAffine(g,M2,sz); k3=cv2.merge([cv2.warpAffine(m,M2,sz)]*3); r=o[y0:y1,x0:x1]; r[:]=cv2.add(cv2.multiply(a_,k3,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k3),scale=1/255))
def sim(s,rot,x,y,cx=1920,cy=1080): M=np.float32([[s*math.cos(rot),-s*math.sin(rot),0],[s*math.sin(rot),s*math.cos(rot),0]]); M[:,2]=np.float32([x,y])-M[:,:2]@np.float32([cx,cy]); return M
def prop(o,x,y,r,t): lay(o,max(0,int(x-r*.16)),max(0,int(y-r)),cv2.ellipse(np.zeros((int(2*r),int(r*.32)),np.uint8),(int(r*.16),int(r)),(int(r*.14),int(r*.98)),0,0,360,255,-1,16),(210,220,235),.20+.10*math.sin(t*61)); a=t*37; paint(o,[(x-7,y),(x+math.cos(a)*r*.12-9,y+math.sin(a)*r),(x+math.cos(a)*r*.12+9,y+math.sin(a)*r),(x+7,y)],(18,12,16),.55); paint(o,[(x-7,y),(x-math.cos(a)*r*.12-9,y-math.sin(a)*r),(x-math.cos(a)*r*.12+9,y-math.sin(a)*r),(x+7,y)],(18,12,16),.55)
STK=((.04,.09,.98,.33),(1.02,.16,.05,.07),(.20,.03,.99,.25))
def streak(o,t,starts,paths=STK,r=62,mask=None):
    for i,s0 in enumerate(starts):
        u=(t-s0)/1.5
        if 0<u<1: x0,y0,x1,y1=paths[i%3]; x,y=lerp(x0,x1,u)*W,lerp(y0,y1,u)*H; d=np.float32([x0-x1,(y0-y1)*H/W]); d/=np.linalg.norm(d); v=min(1,u*8,(1-u)*8); ball(o,x,y,r,t,50+i,BLU,mask=mask,v=v)
def airliner(t,k,streaks=()):
    g,m=_dc4(); o=air(t,speed=.55,lines=False); streak(o,t,streaks); M=sim(.90,-.03+.008*math.sin(t*.9),1960-26*t+8*math.sin(t*1.2),1130+22*math.sin(t*.8)); putlay(o,g,m,M); f=lambda x,y:M[:,:2]@np.float32([250+x*math.cos(.05)-y*math.sin(.05),1180+x*math.sin(.05)+y*math.cos(.05)])+M[:,2]
    for x,y,r in((1040,120,170),(915,188,190)): prop(o,*f(x,y),r,t+x)
    math.sin(t*5)>.2 and ball(o,*f(2890,-455),20,t,7,((40,40,220),(40,40,235),(110,120,255),(230,230,255)))
    return zoom(o,1.01+.01*t)
# ---------- out the cockpit glass: two men in black against the sky, dials lit below
@functools.lru_cache(1)
def _pov():
    p=Pad(); c=p.c; g=G(W,H); g.p=p; g.c=c; r=g.r
    # window posts and roof
    fill(c,[(0,0),(W,0),(W,150),(2700,250),(1920,268),(1140,250),(0,150)],hx('1b2a4c')); fill(c,[(1860,240),(1980,240),(2010,1500),(1830,1500)],hx('24365e')); fill(c,[(0,140),(330,190),(150,1560),(0,1560)],hx('1b2a4c')); fill(c,[(W,140),(W-330,190),(W-150,1560),(W,1560)],hx('1b2a4c')); fill(c,[(1950,250),(1980,250),(2010,1500),(1968,1500)],(*INK,.6))
    for P in([(0,150),(1140,250),(1860,268),(1830,1500)],[(W,150),(2700,250),(1980,268),(2010,1500)],[(330,190),(150,1560)],[(W-330,190),(W-150,1560)]): brush(c,P,16,20,16)
    for q in range(9): [g.screw(x,y,9) for x,y in((300+q*170,120+q*9),(W-300-q*170,120+q*9))]
    dash=curve([(0,1500),(700,1420),(1920,1392),(3140,1420),(3840,1500),(3840,2300),(0,2300)],True,20); fill(c,dash,hx('1f4a5e')); fill(c,curve([(0,1500),(700,1420),(1920,1392),(3140,1420),(3840,1500),(3840,1536),(3140,1456),(1920,1428),(700,1456),(0,1536)],True,20),hx('5fa0b4')); fill(c,[(0,1960),(W,1960),(W,2300),(0,2300)],(*INK,.45)); brush(c,curve([(0,1500),(700,1420),(1920,1392),(3140,1420),(3840,1500)],False,20),20,24,20); g.at(0,0)
    for i in range(13): x=250+i*280; g.dial(x,1620+10*math.cos(i*.52),96,['ffd45a','bff0c8','fff0b8'][i%3],r.uniform(.2,.8),i%2,9,1); g.plate(x,1750,90,24,'ffe9b0')
    for i in range(12): x=390+i*280; g.dial(x,1880,74,['bff0c8','ffd45a'][i%2],r.uniform(.2,.8),0,8,1)
    for i in range(26): g.jewel(180+i*140,2020,20,['ff3a2a','ffb21e','3fe07a','4ac8ff'][i%4]); i%2 and g.toggle(180+i*140,2105,22,1)
    for i in range(4): x=1770+i*100; brush(c,[(x,2060),(x-4,1900),(x-10,1800)],26,26,26); brush(c,[(x,2060),(x-4,1900),(x-10,1800)],14,14,14,hx('aab8d0')); g.disc(x-10,1790,40,KK); g.disc(x-10,1790,31,hx(['e6321f','ffb21e','e6321f','ffb21e'][i]))
    g.end()
    q=Pad(); c=q.c     # the two pilots from behind: caps, headphones, collars
    for x,f in((880,1),(2960,-1)):
        T=lambda P:[(x+f*a,b,*z) for a,b,*z in P]; BK,RM=hx('0a0a14'),hx('ffa23a')
        body=curve(T([(-560,2300),(-520,1880),(-400,1700),(-170,1600),(-110,1540,1),(110,1540,1),(190,1610),(420,1720),(540,1900),(590,2300)])); hd=curve(T([(-150,1330),(-128,1200),(130,1200),(158,1330),(140,1470),(96,1570),(-90,1570),(-132,1470)])); cap=curve(T([(-196,1196),(-250,1080),(-170,990),(10,962),(190,984),(268,1070),(214,1190),(170,1226),(-150,1228)])); ear=curve(T([(140,1300),(206,1290),(226,1360),(206,1440),(140,1440)])); ea2=curve(T([(-140,1300),(-206,1290),(-226,1360),(-206,1440),(-140,1440)]))
        for S,w_ in((body,20),(hd,14),(ear,10),(ea2,10),(cap,16)): fill(c,S,RM); path=[(a-f*0,b) for a,b in S]
        for S,dx,dy in((body,-f*16,22),(hd,-f*13,6),(cap,-f*14,18),(ear,-f*11,5),(ea2,-f*8,5)): c.save(); from draw2d import path as pth; pth(c,S); c.clip(); fill(c,[(a+dx,b+dy) for a,b in S],BK); c.restore()
        fill(c,curve(T([(-100,1556),(0,1590),(104,1556),(112,1604),(0,1640),(-112,1604)])),hx('e8ecfa')); fill(c,curve(T([(-196,1180),(0,1212),(208,1180),(200,1226),(0,1254),(-184,1226)])),hx('2a2a48')); brush(c,curve(T([(-190,1300),(-206,1100),(0,930),(212,1100),(196,1300)]),False),20,24,20,(.20,.24,.38)); feather(c,(x-300*f,1800),(x+320*f,1840),18,150,9,1.35,3,hx('24304e')); outline(c,cap,10); outline(c,body,12)
    a=p.arr(); b=q.arr(); return N_(a[...,:3].copy()),a[...,3].copy(),g.lamps,g.needles,b[...,:3].copy(),b[...,3].copy()
def pov(t,starts=(),lights=(),look=.0):
    """from behind the two pilots. starts: when a light goes by; lights: far ones that just hang there"""
    g,m,LM,ND,pg,pm=_pov(); o=air(t*.8,dr=1,lines=False,city=False,speed=.25); stars(o,t,80,.6); streak(o,t,starts,((.06,.16,1.0,.46),(1.0,.18,.06,.40),(.15,.12,1.0,.50)),70)
    for i,(x,y,r,v) in enumerate(lights): ball(o,x*W+20*math.sin(t*.8+i*2),y*H+18*math.sin(t*1.1+i),r,t,60+i,BLU,v=v)
    sw=(6*math.sin(t*1.3),8*math.sin(t*1.7)); d=g.copy(); lamps(d,LM,t,1.); needles(d,ND,t,1.); putlay(o,d,m,sim(1.01,.004*math.sin(t*.9),1920+sw[0],1080+sw[1])); putlay(o,pg,pm,sim(1.0,0,1920-sw[0]*1.4,1092+sw[1]*1.6)); return zoom(o,1.01+.012*t,.5,.42)
# ---------- the B-25: two engines, two fins, glass nose
@functools.lru_cache(1)
def _b25():
    p=Pad(); c=p.c; c.translate(330,1130); c.rotate(-.04)
    f2=curve([(2660,-30,1),(2700,-200),(2780,-250),(2900,-240),(2950,-120),(2930,60),(2840,130),(2720,110)]); 
    b=curve([(40,30),(70,-60),(200,-130),(420,-166),(700,-190),(1400,-176),(2100,-130),(2760,-70),(2990,-34,1),(3000,30,1),(2700,70),(2000,140),(1300,180),(600,176),(230,130),(80,90)])
    metal(c,b,curve([(160,-80),(600,-150),(1500,-140),(2700,-50),(1500,-96),(600,-104)]),curve([(30,70),(500,90),(1500,96),(2600,40),(3010,20),(3010,260),(30,260)]),curve([(150,112),(600,146),(1400,150),(2300,96),(2900,40),(2900,300),(150,300)]),12,[((260,120),(1400,150),56,-44,7,1.0,1),((1420,150),(2700,60),56,-40,7,1.0,2)])
    gn=curve([(44,30),(74,-56),(200,-126),(300,-146,1),(310,96,1),(170,112),(80,84)]); fill(c,gn,hx('123060')); fill(c,curve([(80,-30),(180,-104),(250,-120),(160,-40)]),hx('bfe2ff')); outline(c,gn,9); [brush(c,P,8,8,8) for P in([(170,-108),(178,0),(168,108)],[(46,24),(170,16),(308,10)])]
    ck=curve([(560,-180,1),(640,-250),(800,-264),(940,-230),(1010,-182,1)]); fill(c,ck,hx('123060')); fill(c,[(600,-196),(660,-244),(700,-250),(650,-190)],hx('bfe2ff')); outline(c,ck,9); [brush(c,[(x,-258),(x+8,-184)],8,8,8) for x in(700,800,900)]
    for x in(1500,1640): fill(c,[tuple(v) for v in ell(x,-60,38,30)],KK); fill(c,[tuple(v) for v in ell(x,-60,28,20)],hx('ffd45a'))
    c.save(); c.translate(2150,-10); c.scale(1.5,1.4); NB=hx('122466')
    for q,col in(([(-62,-15),(62,-15),(62,15),(-62,15)],NB),([(-57,-10),(57,-10),(57,10),(-57,10)],hx('f7f7f2')),([(-57,-3.2),(57,-3.2),(57,3.2),(-57,3.2)],hx('cc1f1a'))): fill(c,q,col)
    c.new_path(); c.arc(0,0,30,0,7); c.set_source_rgba(*NB); c.fill(); fill(c,[((26 if i%2==0 else 10)*math.sin(i*math.pi/5),-(26 if i%2==0 else 10)*math.cos(i*math.pi/5)) for i in range(10)],hx('f7f7f2')); c.restore()
    ts=curve([(2560,-40,1),(2760,-60),(2960,-56),(2960,-30),(2760,-16),(2600,-14,1)]); metal(c,ts,[(2560,-62),(2970,-62),(2970,-46),(2560,-46)],[(2560,-34),(2970,-34),(2970,0),(2560,0)],[(3300,0),(3301,0),(3301,1)],8); metal(c,f2,[(2660,-20),(2710,-210),(2760,-230),(2720,100)],[(2850,-260),(2990,-260),(2990,140),(2830,140)],[(3300,0),(3301,0),(3301,1)],11,[((2850,-200),(2840,90),20,-56,6,.2,3)]); brush(c,curve([(2836,-238),(2846,-60),(2826,120)],False),7,8,6)
    wg=curve([(1000,96,1),(1300,70),(1760,84,1),(1700,170),(1340,214),(1060,184)]); metal(c,wg,[(1000,84),(1760,70),(1760,98),(1000,116)],curve([(1000,150),(1340,164),(1760,130),(1760,280),(1000,280)]),curve([(1060,182),(1340,196),(1700,160),(1700,300),(1060,300)]),11,[((1100,186),(1660,164),28,-28,6,1.0,5)])
    ex,ey,s=880,160,1.75; e=curve([(ex-10*s,ey-60*s,1),(ex+60*s,ey-74*s),(ex+240*s,ey-56*s),(ex+470*s,ey-6*s,1),(ex+240*s,ey+58*s),(ex+60*s,ey+74*s),(ex-10*s,ey+60*s,1)]); metal(c,e,[(ex-20*s,ey-46*s),(ex+430*s,ey-20*s),(ex+430*s,ey-8*s),(ex-20*s,ey-16*s)],[(ex-20*s,ey+16*s),(ex+470*s,ey+8*s),(ex+470*s,ey+100*s),(ex-20*s,ey+100*s)],[(ex-20*s,ey+44*s),(ex+340*s,ey+32*s),(ex+340*s,ey+100*s),(ex-20*s,ey+100*s)],12,[((ex+20,ey+80),(ex+640,ey+60),30,-34,7,1.0,8)]); fill(c,[tuple(v) for v in ell(ex-8*s,ey,20*s,60*s)],KK); q=ell(ex-32*s,ey,32*s,18*s); fill(c,[tuple(v) for v in q],hx('d6e0f0')); outline(c,q,8); [brush(c,[(ex+x*s,ey-70*s),(ex+(x+8)*s,ey),(ex+x*s,ey+70*s)],8,8,8) for x in(80,104)]
    a=p.arr(); import new3 as N; return N.grit(a[...,:3],1.),a[...,3].copy()
def bomber(t,k):
    "over the city streets at night; it goes from one spot to the next and finds only traffic"
    g,m=_b25(); o=air(t,speed=.8,lines=False,city=False); r=np.random.default_rng(12)
    paint(o,[(0,1700),(W,1610),(W,1720),(0,1850)],(70,34,22)); paint(o,[(0,1850),(W,1720),(W,H),(0,H)],(40,20,14)); 
    for ln,sp,c in((0,150,(150,235,255)),(1,170,(150,235,255)),(2,-190,(50,50,240)),(3,-160,(50,50,240))):
        for i in range(16): x=(i*300+r.uniform(-70,70)+(sp+190)*t)%4600-300; y=1722+ln*26-.030*x+4; paint(o,ell(x,y,30,13),c,.30); paint(o,ell(x,y,13,8),c)
    for i in range(24): x=(i*190+190*t)%4600-300; y=1690-.0245*x; paint(o,ell(x,y,34,26),(120,215,255),.28); paint(o,ell(x,y,9,9),(215,245,255)); paint(o,[(x-4,y),(x+4,y),(x+4,y+58),(x-4,y+58)],(18,12,16))
    for i in range(130): x=(r.uniform(0,4600)+150*t)%4600-300; y=r.uniform(1900,2150); cv2.rectangle(o,(int(x),int(y)),(int(x)+12,int(y)+9),(60,200,255),-1)
    M=sim(.88,.02*math.sin(t*.8),1900-20*t,900+26*math.sin(t*.9)); putlay(o,g,m,M); cs_,sn=math.cos(-.04),math.sin(-.04); f=lambda x,y:M[:,:2]@np.float32([330+x*cs_-y*sn,1130+x*sn+y*cs_])+M[:,2]; prop(o,*f(818,160),250,t); return zoom(o,1.01+.01*t)
# ---------- black shapes with one bright edge
def shape(c,P,rim,dx,dy,col=(.035,.035,.075,1)):
    from draw2d import path as pth
    fill(c,P,rim); c.save(); pth(c,P); c.clip(); fill(c,[(a+dx,b+dy) for a,b in P],col); c.restore()
@functools.lru_cache(1)
def _roofman():
    p=Pad(); c=p.c; r=np.random.default_rng(3); BK=hx('07091a'); OR=hx('ffa23a')
    # field far below: hangars, runway lamps
    fill(c,[(0,1560),(W,1500),(W,H),(0,H)],hx('0b1640'))
    for x,w_,h_ in((120,620,150),(860,540,130),(1560,700,160),(2400,620,140),(3180,760,170)): P=[(x,1600)]+[(x+w_*q,1600-h_*(.55+.45*math.sin(math.pi*q))) for q in np.linspace(0,1,16)]+[(x+w_,1600)]; fill(c,P,hx('16265a')); fill(c,[(x+w_*.12,1600),(x+w_*.12,1600-h_*.46),(x+w_*.88,1600-h_*.46),(x+w_*.88,1600)],hx('0a1236')); outline(c,P,7); [fill(c,[(x+w_*q,1600-h_*.40),(x+w_*q+34,1600-h_*.40),(x+w_*q+34,1600-h_*.18),(x+w_*q,1600-h_*.18)],hx('ffd45a')) for q in(.2,.46,.72)]
    for i in range(70): x=r.uniform(0,W); y=r.uniform(1640,1800); c.new_path(); c.arc(x,y,r.uniform(4,8),0,7); c.set_source_rgba(*hx(['ffd45a','ff5a4a','8fd8ff'][i%3])); c.fill()
    # the roof edge, vent, mast
    fill(c,[(0,1800),(W,1760),(W,H),(0,H)],hx('1c2350')); fill(c,[(0,1800),(W,1760),(W,1808),(0,1850)],hx('6a5aa8')); brush(c,[(0,1800),(1900,1780),(W,1760)],14,16,14); brush(c,[(0,1852),(1900,1830),(W,1810)],9,9,9); feather(c,(40,1880),(W-40,1842),90,120,10,1.75,3)
    V=[(2900,1810),(2900,1480),(3140,1474),(3140,1800)]; shape(c,V,OR,16,16,hx('10143a')); outline(c,V,10); H2=[(2850,1486),(2860,1400),(3180,1392),(3190,1478)]; shape(c,H2,OR,10,20,hx('171d4c')); outline(c,H2,10)
    # the man with the field glasses, seen from behind and to the side
    x0=1180; T=lambda P:[(x0+a,b,*z) for a,b,*z in P]
    leg=curve(T([(-150,2200,1),(-130,1900),(-150,1640),(150,1640),(190,1900),(210,2200,1)])); tor=curve(T([(-170,1700),(-220,1400),(-216,1180),(-150,1060),(-40,1010),(60,1000),(170,1050),(226,1170),(214,1420),(176,1700)])); nk=curve(T([(-40,1040),(-34,900),(80,890),(96,1030)])); hd=curve(T([(-74,860),(-84,740),(-30,652),(60,630),(142,668),(176,750),(188,800),(160,850),(120,900),(20,930),(-50,912)])); cap=curve(T([(-104,740),(-110,650),(-30,574),(90,566),(170,610),(184,690),(260,716),(258,738),(170,736),(60,716)]))
    arm=curve(T([(110,1080),(210,1090),(330,1130),(420,1010),(384,860),(330,800),(268,806),(262,850),(306,910),(318,980),(286,1010),(200,1000)])); gl=curve(T([(196,742),(236,722),(420,650),(474,664),(486,724),(440,766),(262,832),(206,818)])); hand=curve(T([(262,800),(330,768),(388,790),(392,850),(330,880),(276,868)]))
    for P,dx,dy in((leg,-14,4),(tor,-15,16),(nk,-10,4),(arm,-12,15),(hd,-11,11),(cap,-12,15),(gl,-9,13),(hand,-9,11)): shape(c,P,OR,dx,dy); outline(c,P,9)
    feather(c,(x0-160,1200),(x0+120,1160),20,230,10,1.45,4,hx('26306a')); feather(c,(x0-120,1720),(x0+150,1720),12,260,9,1.6,5,hx('26306a')); brush(c,curve(T([(-206,1640),(0,1668),(186,1640)]),False),20,26,20,hx('3a3f78'))
    a=p.arr(); return a[...,:3].copy(),a[...,3].copy()
def roof(t,k,T=6.8,cut=2.5):
    L=(.76,.27)
    if t<cut:
        o=np.empty((H,W,3),np.uint8); o[:]=(112,48,16); ful=np.full((H,W),255,np.uint8); stars(o,t,110,.7); x,y=W*L[0]+16*math.sin(t*.7),H*L[1]+14*math.sin(t*1.1); litsky(o,[(x,y,1.)],ful,cv2.warpAffine(cv2.max(cloudm(1.1,False,W,H,-500,-300),cloudm(1.15,True,W,H,1500,-260)),np.float32([[1,0,-16*t],[0,1,0]]),(W,H),borderMode=2),t,R=640); ball(o,x,y,92,t,3,ORG); g,m=_roofman(); lit=g; putlay(o,g,m,sim(1.,0,1920,1080+3*math.sin(t*2))); return zoom(o,1.01+.03*t,.45,.42),0
    # through the glasses
    q=t-cut; o=np.empty((H,W,3),np.uint8); o[:]=(112,48,16); ful=np.full((H,W),255,np.uint8); sx,sy=26*math.sin(q*1.7)+14*math.sin(q*4.1),20*math.sin(q*2.1+1)+9*math.sin(q*5.); stars(o,t,70,.95); x,y=1920+sx*1.6,1010+sy*1.6; litsky(o,[(x,y,1.)],ful,cv2.warpAffine(cv2.max(cloudm(1.75,False,W,H,-700,-420),cloudm(1.6,True,W,H,1300,-900)),np.float32([[1,0,-22*q+sx],[0,1,sy]]),(W,H),borderMode=2),t,R=980); ball(o,x,y,250*(1+.03*math.sin(q*3)),t,3,ORG,rag=.06)
    m=_glasses(); return cv2.multiply(o,m,scale=1/255),0
@functools.lru_cache(1)
def _glasses():
    m=np.zeros((H,W),np.uint8); [cv2.circle(m,(x,1080),1010,255,-1,16) for x in(1320,2520)]; m=cv2.GaussianBlur(m,(0,0),7); e=np.zeros((H,W),np.uint8); [cv2.line(e,a,b,150,5,16) for a,b in(((1920-170,1080),(1920-330,1080)),((1920+170,1080),(1920+330,1080)))]; i=np.zeros((H,W),np.uint8); [cv2.circle(i,(x,1080),900,255,-1,16) for x in(1320,2520)]; i=cv2.GaussianBlur(cv2.max(i,cv2.convertScaleAbs(m,alpha=.62)),(0,0),18); m=cv2.min(m,i); return cv2.merge([cv2.max(m,6)]*3)
# ---------- the map, comic colors
import scenes as X0
def dcmap(k,t,c=(-76.985,38.878),z=4300.,dots=(),paths=(),glow=(),rings=(),labels=()):
    p=Pad(); d=p.c; m1=X0.merc(c,z); m=lambda q:m1(q)*2; d.set_source_rgba(*hx('2f6a4a')); d.paint(); r=np.random.default_rng(4); zz=z/4300.; far_=1-ss(1500,3300,z); near=1-far_*.999
    for sx,sy,sz,n_,al,sd in((.16,.12,1.,190,near,4),(.95,.62,5.2,230,far_,5)):
        r=np.random.default_rng(sd)
        for i in range(n_):
            g=(r.normal(-76.98 if sd==4 else -76.4,sx),r.normal(38.95 if sd==4 else 39.1,sy)); s=r.uniform(40,210)*sz*zz; U=r.uniform(.6,1.2,14)
            if al<.02: continue
            q=m(g)
            if -300<q[0]<W+300 and -300<q[1]<H+300: fill(d,curve([(q[0]+s*math.cos(a)*U[2*j],q[1]+s*.6*math.sin(a)*U[2*j+1]) for j,a in enumerate(np.linspace(0,5.5,7))],True,5),hx(['28593f','387a55','245038'][i%3],min(1,al)))
    RV=[(-77.30,39.02),(-77.22,38.985),(-77.16,38.962)]+X0.RIV+[(-77.046,38.72),(-77.09,38.66)]; AN=X0.ANA+[(-76.936,38.942),(-76.931,38.965),(-76.915,39.0)]; B=[m(b) for b in X0.BOR]; dc=[tuple(b) for b in B]+[tuple(m(q)) for q in X0.RIV[::-1] if 38.80<q[1]<38.935]; fill(d,dc,hx('5a8f6a'))
    for a0 in np.arange(-77.12,-76.90,.0085):     # the city's streets
        for P in([m((a0,38.79)),m((a0,39.0))],): d.save(); 
        from draw2d import path as pth
        pth(d,dc); d.clip(); d.set_line_width(max(1.5,4*zz)); d.set_source_rgba(*hx('86b98e')); d.move_to(*P[0]); d.line_to(*P[1]); d.stroke(); b0=38.79+(a0+77.12)*.95; Q=[m((-77.13,b0)),m((-76.90,b0))]; d.move_to(*Q[0]); d.line_to(*Q[1]); d.stroke(); d.restore()
    sm=lambda Q:cv2.GaussianBlur(np.float32([X0.along_(Q,u)[-1] for u in np.linspace(0,1,90)])[None],(9,1),2,borderType=cv2.BORDER_REPLICATE)[0]
    LO=[(-77.09,38.66),(-77.17,38.58),(-77.26,38.46),(-77.24,38.36),(-77.05,38.36),(-76.97,38.27),(-76.78,38.20),(-76.55,38.10),(-76.36,37.98)]; UP=[(-77.92,39.42),(-77.74,39.32),(-77.56,39.27),(-77.46,39.14),(-77.36,39.06),(-77.30,39.02)]
    for Q,w0,w1 in(((LO,.0104,.052),(UP,.0030,.0045)) if far_>.001 else ())+((RV,.0045,.0104),(AN,.0050,.0012)):
        C_=sm(np.float32(Q)); g_=np.gradient(C_,axis=0); n=np.column_stack([-g_[:,1],g_[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True); w=np.linspace(w0,w1,90)[:,None]; a=[tuple(m(x)) for x in C_+n*w]; b=[tuple(m(x)) for x in C_-n*w]; fill(d,a+b[::-1],hx('2f86d8')); f=max(4,11*zz**.5); brush(d,a,f,f*1.2,f); brush(d,b,f*1.2,f*1.5,f*1.2); q=[tuple(m(x)) for x in C_+n*w*.45]; brush(d,q,0,f*.9,0,hx('8fcaff'))
    B2=B+[B[0]]
    for a,b in zip(B2,B2[1:4]):
        for i in range(14): u=lambda s:tuple(a+(b-a)*s); brush(d,[u(i/14),u((i+.3)/14),u((i+.6)/14)],13,13,13); brush(d,[u((i+.05)/14),u((i+.3)/14),u((i+.55)/14)],7,7,7,hx('ffe25c'))
    if 1:
        CB=[(-76.06,39.57),(-76.24,39.36),(-76.42,39.22),(-76.45,39.0),(-76.48,38.85),(-76.53,38.6),(-76.42,38.35),(-76.32,38.05),(-76.3,37.6),(-75.95,37.6),(-76.1,38.2),(-76.3,38.45),(-76.32,38.7),(-76.3,38.95),(-76.18,39.12),(-76.03,39.35),(-75.97,39.56)]; DB=[(-75.44,39.82),(-75.57,39.66),(-75.55,39.5),(-75.42,39.35),(-75.4,39.1),(-75.16,38.86),(-75.05,38.75),(-75.05,37.6),(-73.6,37.6),(-73.6,39.6),(-74.4,39.35),(-74.95,38.95),(-74.92,39.16),(-75.14,39.2),(-75.36,39.4),(-75.51,39.56),(-75.40,39.80)]
        for Q in(CB,DB): q=curve([tuple(m(x)) for x in Q],True,8,.35); fill(d,q,hx('2f86d8')); outline(d,q,9); 
        r=np.random.default_rng(6)
        for i in range(60): a=m((r.uniform(-76.5,-73.8),r.uniform(37.8,39.5))); l=r.uniform(30,90); I_=[cv2.pointPolygonTest(np.float32([m(x) for x in Q]),(float(a[0]),float(a[1])),False)>0 for Q in(CB,DB)]; any(I_) and brush(d,[(a[0],a[1]),(a[0]+l/2,a[1]+4),(a[0]+l,a[1])],0,7,0,hx('8fcaff',far_)) if far_>.02 else None
    r=np.random.default_rng(6)
    if near>.02:
        for i in range(260): q=m((-77.02+r.normal(0,.034),38.905+r.normal(0,.030))); s=r.uniform(7,15)*zz; d.rectangle(q[0],q[1],s,s*.8); d.set_source_rgba(*hx('ffe25c' if i%3 else 'fff8dc',near)); d.fill()
    G=[]
    for a,b,u,col in paths:
        if u<=0: continue
        P=X0.grow([m1(a),m1(b)],u)*2; n=np.float32([-(P[-1]-P[0])[1],(P[-1]-P[0])[0]]); L=np.linalg.norm(n)+1e-6; brush(d,[tuple(q) for q in P],26,26,26); brush(d,[tuple(q) for q in P],14,14,14,hx('ffd22e')); G.append((*P[-1],32,ORG,1.))
    for q_,rr,v in rings:
        if v>0: C_=m(q_); d.set_line_width(16); d.set_source_rgba(*INK,min(1,v)); d.new_path(); d.arc(C_[0],C_[1],rr*2,0,7); d.stroke(); d.set_line_width(8); d.set_source_rgba(*hx('ff5a3a',min(1,v))); d.arc(C_[0],C_[1],rr*2,0,7); d.stroke()
    o=N_(p.arr()[...,:3],1.2)
    for q_,rr,col,v in glow: C_=m(q_); cs_=GRNC if col[1]>col[0]+.3 and col[1]>col[2]+.3 else ORG if col[0]>.9 and col[2]<.8 else BLU; G.append((*C_,rr*3.1,cs_,v))
    for i,(x,y,rr,cs_,v) in enumerate(G): 
        if cs_ is GRNC: paint(o,ell(x,y,rr*1.12),(14,9,13),min(1,v)); paint(o,ell(x,y,rr*.86),(40,150,255),min(1,v)); paint(o,ell(x,y,rr*.46),(160,250,255),min(1,v))
        elif cs_ is BLU: paint(o,ell(x,y,rr*1.1),(14,9,13),min(1,v)); paint(o,ell(x,y,rr*.86),(250,250,255),min(1,v)); paint(o,ell(x,y,rr*.44),(50,50,225),min(1,v))
        else: ball(o,x,y,rr,t,i,cs_,v=v)
    return o,m1
# ---------- how warm air fools a radar
def warm(k,t,ground=0.,layer=0.,bend=0.,truck=0.,roof=0.,boat=0.,dot=0.):
    o=_warmbg().copy(); g=1780.; stars(o,t,70,.30)
    if layer>0:
        n=70; xs=np.linspace(0,W,n); top=np.column_stack([xs,776+24*np.sin(xs/300+t*.35)]); bot=np.column_stack([xs,1040+24*np.sin(xs/340+1+t*.3)]); m=max(2,int(n*min(1,layer))); mid=np.column_stack([xs,870+22*np.sin(xs/260+.6+t*.4)]); paint(o,np.vstack([top[:m],bot[:m][::-1]]),(24,96,236)); paint(o,np.vstack([top[:m],mid[:m][::-1]]),(60,150,255))
        for e in(top,bot): P=e[:m]; paint(o,np.vstack([P+[0,-7],P[::-1]+[0,7]]),(18,12,16))
        for i in range(16): x=(i*260+60*t)%W; y=910+60*math.sin(i*2.1); x<xs[m-1] and paint(o,[(x,y),(x+70,y-9),(x+140,y),(x+70,y+9)],(130,205,255))
    if ground>0:
        for i in range(26): x=180+i*140; y=g-40-26*math.sin(i*2.3+t*1.1); P=np.float32([(x+22*math.sin(a+t*1.4+i),y-a*13) for a in np.linspace(0,5,14)]); w=np.sin(np.linspace(0,math.pi,14))*8+1; paint(o,np.vstack([np.c_[P[:,0]-w,P[:,1]],np.c_[P[:,0]+w,P[:,1]][::-1]]),(255,205,140),ground)
    txs=(1010,1290,1600); GR=(110,250,150)
    def beam(q):
        q=np.float32(q)*2; d=np.gradient(q,axis=0); n=np.c_[-d[:,1],d[:,0]]/(np.linalg.norm(d,axis=1,keepdims=True)+1e-6); 
        for w,c in((30,(18,12,16)),(20,(60,200,90)),(8,(190,255,210))): paint(o,np.vstack([q+n*w/2,(q-n*w/2)[::-1]]),c)
    F=[]
    for j,(xe,on) in enumerate(zip(txs,(truck,roof,boat))):
        if on<=0: continue
        xs=np.linspace(0,1,50); P=np.column_stack([250+(xe-250)*xs,686-(686-458+8*j)*4*xs*(1-xs)+(890-20-686)*xs**2]); q=X0.grow(P,on*1.6); len(q)>1 and beam(q); F.append((P,on,xe,j))
    if bend>0 and truck<=0: q=X0.grow(np.float32([(250,686),(560,531),(870,376),(1190,218),(1500,60)]),bend); len(q)>1 and beam(q)
    for nm,on in(('truck',truck),('house',roof),('boat',boat)):
        if on>0: s,m,(x,y)=_things()[nm]; q=min(1,on*4); h_,w_=m.shape; yy=int(y+(1-q)*60); r=o[yy:yy+h_,x:x+w_]; k3=cv2.merge([cv2.convertScaleAbs(m[:r.shape[0]],alpha=q)]*3); r[:]=cv2.add(cv2.multiply(s[:r.shape[0]],k3,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k3),scale=1/255))
    s,m,(x,y)=_things()['radar']; r=o[y:y+m.shape[0],x:x+m.shape[1]]; k3=cv2.merge([m]*3); r[:]=cv2.add(cv2.multiply(s,k3,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k3),scale=1/255))
    for P,on,xe,j in F:
        if on*1.6<1: q=X0.grow(P,on*1.6)[-1]; ball(o,q[0]*2,q[1]*2,26,t,j,GRNC)
        else: u=((t*.55+j*.33)%1); q=X0.grow(P,u)[-1]; ball(o,q[0]*2,q[1]*2,20,t,j,GRNC); a=.5+.5*math.sin(t*4+j); [cv2.circle(o,(xe*2,int(g-60)),int(R),(110,250,150),7,16) for R in(110+40*a,)]
    if bend>0 and truck<=0 and bend<1: q=X0.grow(np.float32([(250,686),(1500,60)]),bend)[-1]; ball(o,q[0]*2,q[1]*2,26,t,1,GRNC)
    if dot>0:
        cx,cy,R=3220,428,280; [cv2.circle(o,(cx+a,cy+b),q,c,-1,16) for a,b,q,c in((12,16,R+44,(18,12,16)),(0,0,R+40,(18,12,16)),(0,0,R+32,(200,170,150)),(0,0,R+8,(18,12,16)),(0,0,R,(70,140,34)))]; [cv2.circle(o,(cx,cy),int(R*q),(190,255,205),4,16) for q in(.33,.66)]; s=t*1.7; a=np.linspace(s-.7,s,16); paint(o,np.vstack([[cx,cy],np.c_[cx+R*np.sin(a),cy-R*np.cos(a)]]),(140,246,150),.5); cv2.line(o,(cx,cy),(int(cx+R*math.sin(s)),int(cy-R*math.cos(s))),(240,255,244),7,16)
        for i,(x,y) in enumerate(((58,-30),(-22,-70),(-68,38))): v=min(1,max(0,dot*3-i)); q=20*(1+.25*math.sin(s-i)); v>0 and (paint(o,ell(cx+x*2,cy+y*2,q*1.3),(14,30,16),v),paint(o,ell(cx+x*2,cy+y*2,q),(40,170,255),v),paint(o,ell(cx+x*2,cy+y*2,q*.5),(170,250,255),v))
    return o
@functools.lru_cache(1)
def _warmbg():
    p=Pad(); c=p.c; c.set_source_rgba(*hx('0e3478')); c.paint(); fill(c,curve([(0,1120),(1200,1080),(2600,1130),(3840,1090),(3840,1800),(0,1800)],True,20),hx('17478f')); r=np.random.default_rng(2)
    P=[(0,1780)]+[(x,1650-50*math.sin(x/330.)-24*math.sin(x/90.)) for x in range(0,3900,60)]+[(3840,1780)]; fill(c,P,hx('0a1c46')); x=0
    while x<W: w,h=r.uniform(60,150),r.uniform(40,150); y=1690; fill(c,[(x,1780),(x,y-h),(x+w,y-h),(x+w,1780)],hx('12296a')); [(c.rectangle(a,b,10,13),c.set_source_rgba(*hx('ffd45a')),c.fill()) for a in np.arange(x+12,x+w-14,24) for b in np.arange(y-h+12,y,28) if r.random()<.35]; x+=w+r.uniform(0,90)
    fill(c,[(0,1780),(W,1780),(W,H),(0,H)],hx('2f5a3a')); fill(c,curve([(0,1860),(1500,1830),(2900,1870),(3840,1840),(3840,2200),(0,2200)],True,20),hx('1c3a2a')); fill(c,curve([(2980,1782),(3240,1800),(3840,1794),(3840,2000),(3300,2010),(3040,1900)],True,14),hx('2f86d8')); outline(c,curve([(2980,1782),(3240,1800),(3860,1794),(3860,2000),(3300,2010),(3040,1900)],True,14),8); [brush(c,[(x,y),(x+70,y+5),(x+140,y)],0,9,0,hx('8fcaff')) for x,y in((3160,1860),(3420,1900),(3600,1850),(3340,1960))]
    brush(c,[(0,1780),(1900,1784),(W,1780)],14,16,14); feather(c,(30,1800),(2950,1800),110,70,8,1.4,5); return N_(p.arr()[...,:3])
@functools.lru_cache(1)
def _things():
    D={}
    def grab(nm,f):
        p=Pad(); f(p.c); a=p.arr(); ys,xs=np.where(a[...,3]>0); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; D[nm]=(a[y0:y1,x0:x1,:3].copy(),a[y0:y1,x0:x1,3].copy(),(int(x0),int(y0)))
    def bx(c,P,col,sh=None,w=10): fill(c,P,hx(col)); sh and fill(c,sh,(*INK,.45)); outline(c,P,w)
    def truck(c):
        bx(c,[(1890,1760),(1890,1610),(2070,1610),(2070,1760)],'d8362a',[(1890,1716),(2070,1716),(2070,1760),(1890,1760)]); [brush(c,[(x,1616),(x,1752)],6,6,6) for x in(1936,1980,2024)]; bx(c,[(2070,1760),(2070,1640),(2124,1640),(2158,1690),(2190,1700),(2194,1760)],'ff5a3a',[(2070,1724),(2194,1724),(2194,1760),(2070,1760)]); bx(c,[(2084,1688),(2084,1654),(2118,1654),(2140,1688)],'bfe2ff',None,7); fill(c,[(2194,1712),(2330,1680),(2330,1776),(2194,1740)],hx('fff0a0',.55)); [(fill(c,ell(x,1762,30),KK),fill(c,ell(x,1762,15),hx('c9d2e6'))) for x in(1944,2144)]
    def house(c):
        bx(c,[(2470,1780),(2470,1656),(2690,1656),(2690,1780)],'f2e2b0',[(2620,1656),(2690,1656),(2690,1780),(2620,1780)]); bx(c,[(2440,1664),(2580,1556),(2720,1664)],'b03a2a',[(2580,1556),(2720,1664),(2600,1664)]); bx(c,[(2552,1780),(2552,1706),(2608,1706),(2608,1780)],'5a3a7a',None,7); [bx(c,[(x,1730),(x,1690),(x+40,1690),(x+40,1730)],'ffd45a',None,6) for x in(2492,2630)]; bx(c,[(2650,1612),(2650,1548),(2684,1548),(2684,1638)],'8a3b2a',None,7)
    def boat(c):
        bx(c,curve([(3060,1728,1),(3350,1728,1),(3300,1786),(3090,1786)]),'f7f7f2',[(3060,1762),(3350,1762),(3350,1800),(3060,1800)]); bx(c,[(3160,1728),(3160,1676),(3250,1676),(3262,1728)],'2b6fd0',None,8); fill(c,[(3174,1716),(3174,1690),(3210,1690),(3210,1716)],hx('ffd45a')); brush(c,[(3210,1676),(3210,1610)],8,8,8); fill(c,[(3214,1614),(3262,1628),(3214,1644)],hx('ff3a2a'))
    def radar(c):
        bx(c,[(250,1780),(250,1600),(610,1600),(610,1780)],'5a6fb8',[(520,1600),(610,1600),(610,1780),(520,1780)],12); [bx(c,[(x,1716),(x,1650),(x+56,1650),(x+56,1716)],'ffd45a',None,7) for x in(290,390,490)]; bx(c,[(230,1606),(230,1580),(630,1580),(630,1606)],'8d9bd8',None,9); [brush(c,P,16,16,14) for P in([(390,1580),(430,1400)],[(470,1580),(430,1400)],[(408,1500),(452,1500)])]
        a=np.linspace(-1.2,1.2,24); P=[(430-140+130*math.cos(q),1376+140*math.sin(q)) for q in a]; Q=[(430-170+110*math.cos(q),1376+118*math.sin(q)) for q in a[::-1]]; fill(c,P+[(430-140+130*math.cos(1.2),1376+140*math.sin(1.2)),(430-140+130*math.cos(-1.2),1376+140*math.sin(-1.2))],hx('f2f6ff')); fill(c,P+Q,hx('a8b6dc')); outline(c,P+Q,11); brush(c,[(410,1376),(510,1366)],14,12,10); fill(c,ell(512,1366,20),KK); fill(c,ell(512,1366,12),hx('ff3a2a'))
    for n,f in(('truck',truck),('house',house),('boat',boat),('radar',radar)): grab(n,f)
    return D
# ---------- the hill at Flatwoods
@functools.lru_cache(1)
def _hillart():
    BK=hx('06080f'); r=np.random.default_rng(9); p=Pad(4400,2476); c=p.c; w,h=4400,2476     # far: sky glow and tree line
    c.set_source_rgba(*hx('141f52')); c.paint(); fill(c,curve([(0,1100),(1400,900),(2900,560),(3700,420),(4400,520),(4400,2476),(0,2476)],True,20),hx('2a2470')); fill(c,curve([(1400,1240),(2500,820),(3300,560),(3900,560),(4400,760),(4400,2476),(1200,2476)],True,20),hx('6a2a5a')); fill(c,curve([(2300,1160),(2900,860),(3400,720),(3900,760),(4300,980),(4300,2476),(2100,2476)],True,20),hx('c04a26'))
    def pine(x,y,s,col):
        P=[(x,y-s)]; n=9
        for i in range(n): f=(i+1)/n; P+=[(x+s*.30*f*r.uniform(.8,1.15),y-s+s*.95*f),(x+s*.15*f,y-s+s*.95*f-s*.02)]
        P+=[(x+s*.03,y),(x-s*.03,y)]
        for i in range(n)[::-1]: f=(i+1)/n; P+=[(x-s*.15*f,y-s+s*.95*f-s*.02),(x-s*.30*f*r.uniform(.8,1.15),y-s+s*.95*f)]
        fill(c,P,hx(col))
    for i in range(46): x=r.uniform(-60,w); y=1640-.22*x+r.uniform(-20,60); pine(x,y,r.uniform(260,520),'141236')
    H_=[(-20,1900),(500,1800),(1200,1620),(1900,1420),(2600,1180),(3200,980),(3700,860),(4420,900),(4420,2496),(-20,2496)]; fill(c,curve(H_,True,18),hx('0f1130')); 
    for x,s in((3000,900),(3260,1180),(4060,1240),(4280,900),(3920,760),(2760,620)): pine(x,1960-.30*x+110,s,'08091a')
    far=N_(p.arr()[...,:3]); q=Pad(4400,2476); c=q.c     # near: slope and grass
    N=curve([(-20,2210),(700,2080),(1500,1860),(2300,1620),(3000,1420),(3700,1300),(4420,1270),(4420,2496),(-20,2496)],True,18); shape(c,N,hx('ff8a3a'),-2,12,BK); r=np.random.default_rng(3)
    for i in range(520): x=r.uniform(-20,w); j=int(np.argmin(abs(N[:,0]-x)+(N[:,1]>2300)*9999)); y=N[j,1]+r.uniform(-4,30); l=r.uniform(26,86); brush(c,[(x,y+10),(x+l*.12,y-l*.5),(x+l*r.uniform(.1,.5),y-l)],9,6,0,hx('06080f') if i%5 else hx('b8501e'))
    a=q.arr(); return far,a[...,:3].copy(),a[...,3].copy(),N
def person(o,x,y,s,ph,kind,rim=(58,138,255),t=0.):
    """a dark figure climbing to the right: leaning in, legs that really step. x,y = the feet, s = height"""
    sw=math.sin(ph); hip=np.float32([x,y-s*.50+abs(math.cos(ph))*s*.012]); ne=hip+np.float32([s*.085,-s*.315]); hd=ne+np.float32([s*.035,-s*.105]); BK_=(18,12,10)
    def limb(P,w0,w1):
        P=np.float32(P); d=np.gradient(P,axis=0); n=np.c_[-d[:,1],d[:,0]]/(np.linalg.norm(d,axis=1,keepdims=True)+1e-6); w=np.linspace(w0,w1,len(P))[:,None]/2; return np.vstack([P+n*w,(P-n*w)[::-1]])
    def bend(a,b,up,k): m=(a+b)/2+np.float32(k)*s; return curve([tuple(a),tuple(m),tuple(b)],False,8)
    S=[]; slope=-.30
    for g,f in((sw,1),(-sw,0)):
        fx=x+g*s*.155; fy=y+slope*(fx-x)-max(0,math.cos(ph+(0 if f else math.pi)))*s*.055; ft=np.float32([fx,fy]); S.append((limb(bend(hip+[0,s*.02],ft-[0,s*.02],1,(.055,.0)),s*(.135 if kind!='mom' else .10),s*.066),f)); S.append((np.float32([(fx-s*.035,fy+s*.012),(fx-s*.030,fy-s*.035),(fx+s*.04,fy-s*.04),(fx+s*.095,fy-s*.018),(fx+s*.10,fy+s*.004)]),f))
    legs=S; body=curve([(hip[0]-s*.085,hip[1]+s*.045),(hip[0]-s*.09,hip[1]-s*.10),(ne[0]-s*.115,ne[1]+s*.055),(ne[0]-s*.03,ne[1]-s*.01),(ne[0]+s*.07,ne[1]+s*.04),(hip[0]+s*.10,hip[1]-s*.12),(hip[0]+s*.085,hip[1]+s*.045)]); sh=ne+np.float32([-s*.01,s*.055]); a1=limb(bend(sh,sh+np.float32([-sw*s*.13+s*.05,s*.25]),1,(-.03,.02)),s*.068,s*.045)
    if kind=='light': hnd=sh+np.float32([s*.23,s*.045+.01*s*math.sin(t*3)]); a2=limb(bend(sh,hnd,1,(.0,.055)),s*.068,s*.045)
    elif kind=='point': hnd=sh+np.float32([s*.25,-s*.13]); a2=limb(bend(sh,hnd,1,(.02,.03)),s*.064,s*.040)
    else: hnd=None; a2=limb(bend(sh,sh+np.float32([sw*s*.13+s*.06,s*.24]),1,(-.03,.02)),s*.068,s*.045)
    head=ell(hd[0],hd[1],s*.058,s*.072,.12); P=[a1]+[l for l,_ in legs]
    if kind=='mom': P.append(curve([(hip[0]-s*.085,hip[1]-s*.10),(hip[0]-s*.155,hip[1]+s*.245+sw*s*.01),(hip[0]+s*.0,hip[1]+s*.265),(hip[0]+s*.165,hip[1]+s*.225-sw*s*.01),(hip[0]+s*.095,hip[1]-s*.10)])); hair=curve([(hd[0]-s*.10,hd[1]+s*.075),(hd[0]-s*.095,hd[1]-s*.03),(hd[0]-s*.01,hd[1]-s*.09),(hd[0]+s*.055,hd[1]-s*.05),(hd[0]-s*.0,hd[1]+s*.0),(hd[0]-s*.035,hd[1]+s*.085)])
    elif kind=='cap': hair=curve([(hd[0]-s*.066,hd[1]-s*.01),(hd[0]-s*.05,hd[1]-s*.075),(hd[0]+s*.02,hd[1]-s*.085),(hd[0]+s*.055,hd[1]-s*.045),(hd[0]+s*.115,hd[1]-s*.028),(hd[0]+s*.05,hd[1]-s*.018)])
    else: hair=curve([(hd[0]-s*.066,hd[1]+s*.02),(hd[0]-s*.062,hd[1]-s*.06),(hd[0]+s*.01,hd[1]-s*.088),(hd[0]+s*.066,hd[1]-s*.045),(hd[0]+s*.02,hd[1]-s*.02),(hd[0]-s*.03,hd[1]+s*.01)])
    neck=limb([ne+np.float32([-s*.004,s*.03]),hd+np.float32([-s*.008,s*.04])],s*.07,s*.06); A_=P+[body,neck,head,hair,a2]; e=max(4,s*.011)
    for q in A_: paint(o,np.float32(q)+[e*1.1,-e*.9],rim)
    for q in A_: paint(o,q,BK_)
    return hnd
def hill(t,k,T=18.,seen=13.,cut=6.2,roar=1e9):
    """they climb toward the glow; then something is already up there"""
    far,ng,nm,N=_hillart(); e=ss(seen,seen+.7,t); u=min(1,t/T); o=far.copy(); fl=.5+.5*math.sin(t*2.2)*.5+.12*math.sin(t*9); RR=ss(roar,roar+.22,t); SH_=RR*math.exp(-max(0,t-roar)*.55); fl+=.9*RR; s1=seen+.9; tw=t if t<seen else seen+(.9*(1-(1-min(1,(t-seen)/.9))**2))/2; q=np.full((1,1),1); lay_glow(o,t,fl)
    y_=lambda x:float(np.interp(x,N[:220,0],N[:220,1])) if False else float(_ny(x))
    if e>0:   # the eyes, high up between the pines
        bl=1 if ((t-seen)%2.9)<2.75 or RR>0 else .08; X,Y=3560-90*RR,470+6*math.sin(t*1.1)-150*RR; z_=1+.34*RR; hood=curve([(X+dx*z_,Y+dy*z_+(150*RR if dy>1000 else 0)) for dx,dy in((-280,1100),(-260,520),(-225,140),(-170,-120),(0,-300),(170,-120),(225,140),(260,520),(280,1100))]); paint(o,np.float32(hood)+[0,-9],(40,60,150),e); paint(o,hood,(14,8,8),e); hd=ell(X,Y,132*z_,140*z_); paint(o,hd,(24,14,40),e)
        for sx in(-1,1): ball(o,X+sx*58*z_,Y+4,34*(1+.75*RR+.10*RR*math.sin(t*31)),t,9+sx,((20,60,240),(20,70,240),(40,170,255),(190,250,255)),v=e*bl,rag=.03)
    r=o; k3=cv2.merge([nm]*3); 
    P=[('cap',420,560,0.),('kid',800,520,1.7),('light',1190,650,.6),('mom',1560,820,2.4),('point',1960,590,3.4),('kid',2260,500,4.4)]; v=34.
    beam=None; F=[]
    for kd,x,s,ph in P:
        X=x+v*tw-70*RR+9*SH_*math.sin(t*37+ph*3); Y=_ny(X)+16; F.append((kd,X,Y,s,ph))
    kd,X,Y,s,ph=F[2]; 
    o[:]=cv2.add(cv2.multiply(ng,k3,scale=1/255),cv2.multiply(o,cv2.bitwise_not(k3),scale=1/255))
    h0=np.float32([X,Y-s*.50])+np.float32([s*.085,-s*.315])+np.float32([-s*.01,s*.055])+np.float32([s*.23,s*.045+.01*s*math.sin(t*3)]); h0[1]+=abs(math.cos(tw*v/s*6.4+ph))*s*.012
    ax,ay=3560,560+40*math.sin(t*.7)+60*SH_*math.sin(t*23); d=np.float32([ax-h0[0],ay-h0[1]]); d/=np.linalg.norm(d); n=np.float32([-d[1],d[0]]); L=1900
    for j in range(9): q0,q1=j/9.,(j+1)/9.; al=.30*(1-q0)**1.4; paint(o,[h0+d*L*q0+n*(10+300*q0),h0+d*L*q1+n*(10+300*q1),h0+d*L*q1-n*(10+300*q1),h0+d*L*q0-n*(10+300*q0)],(170,240,255),al)
    for kd,X,Y,s,ph in F:
        hnd=person(o,X,Y,s,tw*v/s*6.4+ph,kd,t=t)
        if kd=='light' and hnd is not None: h0=hnd
    ball(o,h0[0]+14,h0[1],17,t,3,((150,230,255),(120,220,255),(200,245,255),(255,255,255)))
    A_=(1750,1480,3300); B_=(2050,1330,3150); C_=(3060,900,2300); w=ss(seen-3.2,seen+1.2,t); cam=[lerp(lerp(a,b,ss(0,seen-2,t)),c,w) for a,b,c in zip(A_,B_,C_)]; g_=ss(roar-.05,roar+.35,t); cam=[lerp(a,b,g_) for a,b in zip(cam,(3080,650,2200))]; cam[0]+=26*SH_*math.sin(t*41); cam[1]+=20*SH_*math.sin(t*53+1); return shoot(o,view(o,*cam)),None
def lay_glow(o,t,v): m=_gm(); lay(o,2000,300,m,(60,150,255),.30+.30*v)
@functools.lru_cache(1)
def _gm(): m=np.zeros((2100,2400),np.uint8); cv2.ellipse(m,(1500,900),(880,560),0,0,360,120,-1,16); cv2.ellipse(m,(1500,930),(540,350),0,0,360,255,-1,16); return m
def _ny(x): 
    N=_hillart()[3]; j=N[:,1]<2480; q=N[j]; i=np.argsort(q[:,0]); return float(np.interp(x,q[i,0],q[i,1]))
# ---------- big comic letters for the title
def bang(o,txt,x,y,size,t,col=(40,214,255),font='bang'):
    m,xs=_cap(txt,size,font); m=m[:,:int(xs[-1])+40]; u=min(1,t/.22); s=1+.55*(1-u)**2; p=40; m=cv2.copyMakeBorder(m,p,p+30,p,p+30,cv2.BORDER_CONSTANT,value=0); ink_=cv2.dilate(m,cv2.getStructuringElement(2,(2*int(size*.035)+1,)*2)); h,w=m.shape
    if s>1.003: m=cv2.resize(m,None,fx=s,fy=s); ink_=cv2.resize(ink_,(m.shape[1],m.shape[0]))
    h,w=m.shape; x0,y0=int(x-w/2),int(y-h/2); d=int(size*.055)
    def L_(q,dx,dy,c): X,Y=max(0,x0+dx),max(0,y0+dy); q=q[Y-(y0+dy):Y-(y0+dy)+H-Y,X-(x0+dx):X-(x0+dx)+W-X]; q.size and lay(o,X,Y,q,c,u)
    for j in range(d,0,-3): L_(ink_,j,j,(30,24,190) if j>4 else (14,9,13))
    L_(ink_,0,0,(14,9,13)); L_(m,0,0,col); hi=m.copy(); hi[int(h*.47):]=0; L_(hi,0,0,(150,244,255))
