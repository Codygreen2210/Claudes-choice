# living panels from flat 2D comic art: the drawing stays flat ink and color, only small things on it move
import cv2,numpy as np,math,sys,subprocess,time,os
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2); A_='/root/vt/doc7/art/'; W,H=2048,1152
CREW='crew.png'
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1.,max(0.,(x-a)/(b-a))))
lerp=lambda a,b,u:a+(b-a)*u
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def depth(n,im):
    f=A_+n+'_d.npy'
    if not os.path.exists(f):
        import onnxruntime as ort; d=ort.InferenceSession('/root/vt/manga/m/depth.onnx',providers=['CPUExecutionProvider']); x=cv2.resize(im,(518,518),interpolation=3)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]; z=np.squeeze(d.run(None,{d.get_inputs()[0].name:x})[0]); z=(z-z.min())/(z.max()-z.min()); np.save(f,cv2.resize(cv2.GaussianBlur(cv2.dilate(cv2.resize(z.astype(np.float32),(W//4,H//4)),np.ones((5,5))),(0,0),7),(W,H)))
    return np.load(f)
def over(o,m,c,a=1.,box=None):
    """flat color c through mask m (uint8), in place"""
    x0,y0,x1,y1=box or(0,0,W,H); x0,y0=max(0,int(x0)),max(0,int(y0)); x1,y1=min(W,int(x1)),min(H,int(y1))
    if x1<=x0 or y1<=y0: return
    r=o[y0:y1,x0:x1]; k=cv2.convertScaleAbs(m[y0:y1,x0:x1],alpha=a); k3=cv2.merge([k]*3); f=np.empty_like(r); f[:]=c; r[:]=cv2.add(cv2.multiply(f,k3,scale=1/255),cv2.multiply(r,cv2.bitwise_not(k3),scale=1/255))
def ring(cx,cy,r,rag,t,seed,tail=(0,0)):
    a=np.linspace(0,2*np.pi,181)[:-1]; q=np.random.default_rng(seed); w=1+rag*sum(q.uniform(.3,1)*np.sin(k*a+q.uniform(0,6)+t*q.uniform(5,11)*(1 if k%2 else -1)) for k in(3,5,8,13))/2.2; L=math.hypot(*tail)
    if L>0: d=np.cos(a-math.atan2(tail[1],tail[0])); w=w+np.clip(d,0,1)**70*L*(1+.25*math.sin(t*17+seed))/r+np.clip(d,0,1)**14*.55
    return np.int32(np.c_[cx+np.cos(a)*r*w,cy+np.sin(a)*r*w]*16)
def ball(o,cx,cy,r,t,seed,cols,tail=(0,0),mask=None,rag=.05):
    """a hard-edged comic light: two flat halo steps, ragged burning rim, flat body, pale heart"""
    R=int(r*2.6+math.hypot(*tail)); b=(cx-R,cy-R,cx+R,cy+R); fl=1+.05*math.sin(t*13+seed)+.04*math.sin(t*21+seed*3)
    for rr,c,a,rg in((1.95*fl,cols[0],.20,0),(1.62*fl,cols[0],.34,.01),(1.28*fl,cols[1],1,rag),(.93,cols[2],1,rag*.35),(.60*fl,cols[3],1,0)):
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[ring(cx,cy,r*rr,rg,t,seed,tail if rr==1.28*fl else(0,0))],255,16,4)
        if rr>1.5: 
            x0,y0,x1,y1=[int(max(0,v)) for v in b]; m[y0:y1,x0:x1]=cv2.GaussianBlur(m[y0:y1,x0:x1],(0,0),r*.10)
        if mask is not None: m=cv2.min(m,mask)
        over(o,m,c,a,b)
ORANGE=((20,96,240),(10,92,240),(36,214,255),(170,250,255)); BLUE=((214,128,40),(232,160,60),(255,226,170),(255,255,255))
class Panel:
    cam=((.5,.5,1.02),(.5,.5,1.10)); par=16; warp=()
    def at(s,t,u):
        """t seconds, u 0..1 along the move -> finished art at art size, with depth slide and small breathing"""
        o=s.art(t); u=float(u); a,b=s.cam; cx,cy,z=[lerp(p,q,u) for p,q in zip(a,b)]; mx=(XX-W/2)/z+np.clip(cx*W,W/2/z,W-W/2/z); my=(YY-H/2)/z+np.clip(cy*H,H/2/z,H-H/2/z); mx=mx.astype(np.float32); my=my.astype(np.float32); d=cv2.remap(s.d,mx,my,1)-.4; mx-=d*s.par*(u-.5)*2; my-=d*s.par*.3*(u-.5)*2
        for x,y,sg,ax,ay,w,ph in s.warp:
            g=cv2.remap(s.g[(x,y,sg)],mx.astype(np.float32),my.astype(np.float32),1); v=math.sin(t*w+ph); mx-=g*ax*v; my-=g*ay*v
        return cv2.remap(o,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    def prep(s): s.g={(x,y,sg):np.exp(-(((XX-x)**2+(YY-y)**2)/(2.*sg*sg))) for x,y,sg,*_ in s.warp}
def eye(o,src,x,y,r,dx,dy):
    """slide an iris inside its eye"""
    R=int(r*1.9); X,Y=int(x),int(y); yy,xx=np.mgrid[Y-R:Y+R,X-R:X+R].astype(np.float32); g=np.clip((r*1.75-np.hypot(xx-x,yy-y))/(r*.7),0,1); g=g*g*(3-2*g); o[Y-R:Y+R,X-R:X+R]=cv2.remap(src,xx-g*dx,yy-g*dy,2)
def dart(t,keys): 
    v=keys[0][1]
    for a,p in keys[1:]: u=ss(a,a+.12,t); v=(lerp(v[0],p[0],u),lerp(v[1],p[1],u))
    return v
def drop(o,x,y,s_,ink=(60,70,120)):
    a=np.linspace(0,2*np.pi,40); r=np.where(np.sin(a)<0,1+1.5*np.clip(-np.sin(a),0,1)**6,1.); P=np.c_[x+np.cos(a)*s_*.62*np.where(np.sin(a)<0,1-.45*np.clip(-np.sin(a),0,1),1),y+np.sin(a)*s_*r]; cv2.fillPoly(o,[np.int32(P*16)],(250,252,252),16,4); cv2.polylines(o,[np.int32(P*16)],True,ink,1,16,4)
def wipe(im,x,y,rx,ry): m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(x,y),(rx,ry),0,0,360,255,-1); return cv2.inpaint(im,m,5,cv2.INPAINT_TELEA)
class Capitol(Panel):
    cam=((.46,.44,1.0),(.55,.38,1.10)); par=22
    def __init__(s):
        im=cv2.imread(A_+'cap.webp'); s.d=depth('cap',im); hv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((hv[...,0]<34)&(hv[...,1]>90)&(hv[...,2]>120)).astype(np.uint8)*255; m[520:]=0; m[:,:660]=0; m=cv2.dilate(m,np.ones((7,7))); halo=cv2.dilate(m,cv2.getStructuringElement(2,(71,71))); st=np.zeros_like(m); st[196:520,690:1010]=255; st[196:300,690:815]=0; st[196:300,895:1010]=0; halo[(st>0)]=0
        blue=((hv[...,0]>100)&(hv[...,0]<120)&(hv[...,1]>170)&(hv[...,2]>105)&(YY<640)&(halo==0)).astype(np.float32); bb=lambda v:cv2.resize(cv2.GaussianBlur(cv2.resize(v,(W//8,H//8),interpolation=3),(0,0),9),(W,H)); flat=np.clip(bb(im.astype(np.float32)*blue[...,None])/(bb(blue)[...,None]+1e-4)+np.random.default_rng(1).normal(0,2.6,(H,W,1)),0,255); dk=(im.max(2)<70)&(m==0)&(cv2.dilate(m,np.ones((15,15)))==0); k=halo.copy(); k[dk]=0; k=cv2.GaussianBlur(k,(0,0),1.); k3=k[...,None]/255.; s.b=(im*(1-k3)+flat*k3).astype(np.uint8); [s.b.__setitem__((slice(y,y+h),slice(x,x+w)),flat[y:y+h,x:x+w].astype(np.uint8)) for x,y,w,h in((770,186,68,44),(1270,285,60,50),(1130,395,60,60))]
        s.b[(s.b[...,2].astype(int)>s.b[...,0]+4)&(YY<520)&(XX>1040)]=(22,13,12)
        hv=cv2.cvtColor(s.b,cv2.COLOR_BGR2HSV); s.sky=((((hv[...,0]>98)&(hv[...,0]<122)&(hv[...,1]>150))|((s.b.max(2)<75)))&(YY<700)).astype(np.uint8)*255; s.sky[:,690:1020][YY[:,690:1020]>200]=0; s.sky=cv2.morphologyEx(s.sky,cv2.MORPH_CLOSE,np.ones((5,5))); s.sky[200:380,812:900]=0; s.sky=cv2.GaussianBlur(s.sky,(0,0),.8)
        w=((hv[...,0]>22)&(hv[...,0]<34)&(hv[...,1]>170)&(hv[...,2]>200)).astype(np.uint8); w[:560]=0; n,lab,st_,_=cv2.connectedComponentsWithStats(w); s.win=[st_[i][:4] for i in range(1,n) if st_[i][4]>120]; s.wm=w*255
        bl=((im.min(2)>150)&(YY>200)&(XX>300)&(XX<1500)).astype(np.float32)*np.exp(-(((XX-1010)/300)**2+((YY-470)/260)**2)); s.lit=cv2.GaussianBlur((bl*255).astype(np.uint8),(0,0),1.2); s.prep()
    def art(s,t):
        o=s.b.copy()
        for i,(x,y,w,h) in enumerate(s.win):
            if i%5==2 and math.sin(t*(2.+i%4)+i)>.75 : r=o[y:y+h,x:x+w]; r[:]=np.where(s.wm[y:y+h,x:x+w,None]>0,(r*.45).astype(np.uint8),r)
        over(o,s.lit,(70,160,255),.42+.14*math.sin(t*9)+.08*math.sin(t*23))
        P=[(.62,.10,34),(.735,.17,40),(.83,.09,33),(.70,.31,46),(.80,.27,37),(.91,.22,42),(.88,.36,34)]
        for i,(x,y,r) in enumerate(P):
            vx=-15-4*math.sin(t*.7+i); X=x*W+60-15*t+26*math.sin(t*.9+i*1.7); Y=y*H+20*math.sin(t*1.25+i*2.3)+3*t; ball(o,X,Y,r*(1+.05*math.sin(t*3+i)),t,i+1,ORANGE,tail=(r*1.9*math.cos(-.55),r*1.9*math.sin(-.55)) if i%3!=1 else(0,0),mask=s.sky)
        return o
class Crew(Panel):
    cam=((.5,.55,1.0),(.46,.60,1.07)); par=15
    warp=((335,330,95,2.6,3.0,2.3,0.),(757,360,110,1.2,3.2,1.7,1.),(1085,210,80,1.6,2.8,1.9,2.4),(1440,330,110,2.2,2.6,1.6,3.6))
    def __init__(s,P0=-2.0,per=4.2):
        im=cv2.imread(A_+CREW); s.d=depth('crew',im); s.p0,s.per=P0,per
        im=wipe(im,310,335,9,16); m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(421,323),(5,10),0,0,360,255,-1); over(im,cv2.GaussianBlur(m,(0,0),1.),tuple(int(v) for v in np.median(im[318:328,402:412].reshape(-1,3),0)))
        s.c=(738,1026)       # centre pin off the glass
        m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(738,1022),(34,17),0,0,360,255,-1); s.b=cv2.inpaint(im,m,7,cv2.INPAINT_TELEA); cv2.ellipse(s.b,s.c,(7,4),0,0,360,(214,255,226),-1,16)
        b,g,r=[s.b[...,i].astype(int) for i in range(3)]; m=((g>b+28)&(g>r+38)&(YY>902)|((g>215)&(r>120)&(g>r+4)&(YY>930)&(YY<1152)&(XX>180)&(XX<1240))).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5))); n,lab,st,_=cv2.connectedComponentsWithStats(m); m=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)*255
        rim=(np.hypot((XX-738)/690.,(YY-1050)/138.)<1)|(YY>1050); m[~rim]=0; s.m=cv2.GaussianBlur(m,(0,0),.8); s.ang=np.arctan2((YY-s.c[1])/.27,XX-s.c[0]); s.rad=np.hypot((YY-s.c[1])/.27,XX-s.c[0])
        s.bl=[(640,966),(671,951),(704,972),(762,957),(797,973),(832,953),(866,968)]
        hv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); red=(((hv[...,0]<6)|(hv[...,0]>174))&(hv[...,1]>170)&(hv[...,2]>150)&(XX<190)&(YY<480)).astype(np.uint8)*255; s.red=cv2.GaussianBlur(red,(0,0),.7)
        s.glow=(255*np.exp(-(((XX-760)/520)**2+((YY-900)/300)**2))*(np.clip(s.b.max(2)/200.,0,1))).astype(np.uint8); s.glow[s.m>40]=0; s.glow=cv2.GaussianBlur(s.glow,(0,0),2); s.prep()
    def art(s,t):
        o=s.b.copy(); th=(s.p0+2*math.pi*t/s.per); lag=np.mod(th-s.ang,2*math.pi)
        y0=890; L=lag[y0:]; mm=s.m[y0:]; sub=o[y0:]
        for a,c,k in((.95,(120,236,128),.30),(.55,(140,246,150),.42),(.22,(176,255,190),.62)):
            q=np.where(L<a,mm,0).astype(np.uint8); k3=cv2.merge([cv2.convertScaleAbs(q,alpha=k)]*3); f=np.empty_like(sub); f[:]=c; sub[:]=cv2.add(cv2.multiply(f,k3,scale=1/255),cv2.multiply(sub,cv2.bitwise_not(k3),scale=1/255))
        ln=np.zeros((H,W),np.uint8); e=(s.c[0]+900*math.cos(th),s.c[1]+900*.27*math.sin(th)); cv2.line(ln,s.c,(int(e[0]),int(e[1])),255,6,16); over(o,cv2.min(ln,s.m),(236,255,240),1.,(0,890,W,H))
        for i,(x,y) in enumerate(s.bl):
            x+=5*math.sin(t*.5+i); a=math.atan2((y-s.c[1])/.27,x-s.c[0]); l=((th-a)%(2*math.pi))/(2*math.pi); f=max(.34,1-1.15*l); r=7+4.5*max(0,1-7*l)
            for rr,c,k in((2.1,(120,255,255),.35*f),(1.25,(16,70,20),1),(1.,(60+110*f,200+50*f,255),1)): m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(int(x*16),int(y*16)),(int(r*rr*16),int(r*rr*.62*16)),0,0,360,255,-1,16,4); over(o,cv2.min(m,s.m),c,k,(x-40,y-30,x+40,y+30))
        over(o,s.glow,(150,255,170),.13+.09*math.sin(th-1.57)+.02*math.sin(t*19))
        if math.sin(t*5.2)>0: over(o,s.red,(140,150,255),.9,(0,0,200,500))
        else: over(o,s.red,(20,14,70),.75,(0,0,200,500))
        src=o.copy(); d=dart(t,[(0,(0,0)),(5.2,(2.6,.4)),(6.3,(-2.2,.8)),(7.3,(1.2,.8)),(8.4,(0,0)),(12,(2.4,.4))]); [eye(o,src,x,y,8.5,*d) for x,y in((342,301),(406,299))]; d=dart(t,[(0,(0,0)),(5.8,(-2.4,.6)),(7.0,(1.8,.2)),(8.,(0,.6)),(12.6,(-2.,.5))]); [eye(o,src,x,y,8.,*d) for x,y in((1033,204),(1094,201))]
        for x,y,v,ph in((309,322,22,0.),(423,312,16,.6)): u=((t+ph*2)/3.4)%1; yy=y+v*2.2*u**2.2; drop(o,x+(3 if x<400 else -4)*u,yy,5.4*min(1,u*6)*(1 if u<.93 else (1-u)/.07)) if .02<u<.99 else None
        return o
class Pilot(Panel):
    cam=((.5,.5,1.0),(.49,.46,1.08)); par=20; warp=((760,780,210,0.,3.2,2.6,0.),)
    def __init__(s):
        im=cv2.imread(A_+'pilot.png'); s.d=depth('pilot',im); im=wipe(im,585,622,12,42); im=wipe(im,1022,556,9,17)
        g=cv2.GaussianBlur(im,(0,0),3); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32([[1010,0],[1290,0],[1560,110],[1760,290],[1880,520],[1975,800],[2010,1000],[1960,1040],[1500,1050],[1250,1040],[1210,900],[1160,760],[1178,640],[1160,540],[1112,480],[1098,330],[1092,240],[1070,100]])],255,16); s.m=m
        k=cv2.GaussianBlur((255*(np.hypot(XX-1313,YY-505)<250)).astype(np.uint8),(0,0),24); base=np.empty_like(im); base[:]=(58,36,17); k3=cv2.min(k,m)[...,None]/255.; s.b=(im*(1-k3)+base*k3).astype(np.uint8)
        face=((im[...,2]>150)&(im[...,2].astype(int)>im[...,0]+10)|(im.min(2)>150))&(XX>820)&(XX<1130)&(YY>230); s.lit=cv2.GaussianBlur((face*255*np.clip((XX-880)/170,0,1)**1.6).astype(np.uint8),(0,0),1.5)
        hl=((im.min(2)>140)&(XX<430)&(YY<900)); s.prep()
    def art(s,t):
        o=s.b.copy(); B=[(1330+34*math.sin(t*.8),470+22*math.sin(t*1.1+1),92),(1640-20*math.sin(t*.6),700+26*math.sin(t*.9),50),(1500+16*math.sin(t*.9+2),250+14*math.sin(t*1.3),36),(1290+18*math.sin(t*.7+4),850+16*math.sin(t*1.2+2),42)]
        for i,(x,y,r) in enumerate(B): ball(o,x,y,r*(1+.07*math.sin(t*2.6+i*1.9)),t,20+i,BLUE,mask=s.m,rag=.022)
        over(o,s.lit,(255,214,150),.40+.22*math.sin(t*2.6)+.05*math.sin(t*17))
        src=o.copy(); d=dart(t,[(0,(0,0)),(9.9,(-9,2)),(11.,(7,-1)),(12.2,(1,-5)),(13.4,(8,1))]); [eye(o,src,x,y,r,*[v*k for v in d]) for x,y,r,k in((657,472,33,1),(952,455,30,.8))]
        for x,y,v,sz,ph in((588,588,80,13,.2),(1020,540,34,9,1.3),(660,300,24,8,2.2)): u=((t+ph)/3.8)%1; drop(o,x-6*u,y+v*u**2,sz*min(1,u*5)*(1 if u<.94 else(1-u)/.06),(90,120,190)) if .02<u<.99 else None
        return o
def cap(lines,size,col=(255,226,92)):
    f=ImageFont.truetype('/root/vt/doc7/npm/comicb.ttf',size); p=int(size*.55); w=int(max(f.getlength(l) for l in lines)+2*p); h=int(len(lines)*size*1.14+p*1.5); im=Image.new('RGB',(w,h),(25,20,30)); d=ImageDraw.Draw(im); b=max(4,int(size*.08)); d.rectangle((b,b,w-b-1,h-b-1),fill=col); [d.text((p,int(p*.66+i*size*1.14)),l,font=f,fill=(25,20,30)) for i,l in enumerate(lines)]; return np.array(im)[:,:,::-1].copy()
if __name__=='__main__':
    PG=(3840,3040); C_,R_,P_=Capitol(),Crew(),Pilot()
    PAN=[(60,60,3720,1720,C_,.5,.0,cap(['A HOT SATURDAY NIGHT IN JULY, 1952...'],88),0,.3,(0,4.6)),(60,1840,1835,1140,R_,.47,.62,cap(['SEVEN DOTS THAT SHOULD NOT BE THERE.'],52),2,4.6,(3.6,9.4)),(1945,1840,1835,1140,P_,.5,.5,cap(['THE PILOT SAYS THE LIGHTS','ARE ALL AROUND HIM.'],50),1,9.8,(8.8,14.2))]
    KEY=[(0,(1960,860,3340)),(3.5,(1880,900,3560)),(4.5,(978,2384,2210)),(8.7,(978,2366,2130)),(9.6,(2862,2400,2000)),(13.4,(2862,2405,1890)),(15.2,(1920,1520,5480)),(17,(1920,1520,5400))]
    def view(t):
        for (a,p),(b,q) in zip(KEY,KEY[1:]):
            if t<=b: u=ss(a,b,t) if b-a<2 and t<15.2 else (t-a)/(b-a); return [lerp(m,n,u) for m,n in zip(p,q)]
        return KEY[-1][1]
    def page(t,ow=1920,oh=1080):
        vx,vy,vw=view(t); k=ow/vw; o=np.empty((oh,ow,3),np.uint8); o[:]=(26,20,20); q=lambda x,y:(k*(x-vx)+ow/2,k*(y-vy)+oh/2); a,b=q(0,0),q(*PG); cv2.rectangle(o,tuple(int(v) for v in a),tuple(int(v) for v in b),(214,232,240),-1)
        for x,y,w,h,P,cx,cy,cp,low,tc,(ta,tb) in PAN:
            x0,y0=q(x,y); x1,y1=q(x+w,y+h)
            if x1<0 or y1<0 or x0>ow or y0>oh: continue
            im=P.at(t,np.clip((t-ta)/(tb-ta),0,1)); z=max(w/W,h/H); kk=k*z
            if kk<.55: im=cv2.GaussianBlur(im,(0,0),.4/kk)
            sx=np.clip(cx*W,w/2/z,W-w/2/z); sy=np.clip(cy*H,h/2/z,H-h/2/z); c=q(x+w/2,y+h/2); M=np.float32([[kk,0,c[0]-kk*sx],[0,kk,c[1]-kk*sy]]); g=cv2.warpAffine(im,M,(ow,oh),flags=1 if kk<1 else 2); X0,Y0,X1,Y1=[int(round(v)) for v in(x0,y0,x1,y1)]; r=(slice(max(0,Y0),min(oh,Y1)),slice(max(0,X0),min(ow,X1))); o[r]=g[r]; cv2.rectangle(o,(X0,Y0),(X1,Y1),(30,20,25),max(3,int(11*k)),16)
            u=ss(tc,tc+.22,t)
            if u>0:
                s_=k*(1.12-.12*u); c2=cv2.resize(cp,None,fx=s_,fy=s_,interpolation=3 if s_<1 else 2); hh,ww=c2.shape[:2]; X2=int(x0+30*k); Y2=int(y0+30*k) if not low else int(y0-62*k) if low==2 else int(y1-30*k-hh); a0,b0,a1,b1=max(0,Y2),max(0,X2),min(oh,Y2+hh),min(ow,X2+ww)
                if a1>a0 and b1>b0: o[a0:a1,b0:b1]=cv2.addWeighted(c2[a0-Y2:a1-Y2,b0-X2:b1-X2],u,o[a0:a1,b0:b1],1-u,0)
        return o
    if sys.argv[1]=='s': cv2.imwrite('/tmp/s.jpg',np.vstack([page(float(t)) for t in sys.argv[2:]]),[1,90]); sys.exit()
    N=17*30; out='/root/vt/doc7/out/comic look test.mp4'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE); t0=time.time()
    for i in range(N): p.stdin.write(cv2.cvtColor(page(i/30),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait(); print(round((time.time()-t0)/N,2),'s a frame')
