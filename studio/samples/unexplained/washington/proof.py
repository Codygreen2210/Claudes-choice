# three panels made without the art tool, moving
import living as L,new3 as N,cv2,numpy as np,math,subprocess,sys,time
from living import ss,lerp,ball,eye,dart,drop,over,ring,cap
W,H=2048,1152; hf=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); k_=W/3840.
class Face:
    def __init__(s):
        o,(M,)=N.face(1); s.M=M*k_; im=hf(o); s.pt=lambda x,y:tuple(M[:,:2]@np.float32([x*1.6,y*1.6])*k_+M[:,2]*k_); a,b=s.pt(403,562),s.pt(682,532)
        for (x,y),rx,ry,sx in((a,22,44,60),(b,15,34,-34)):
            m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(int(x),int(y)+2),(rx,ry),0,0,360,255,-1); r=im[int(y)-14:int(y)+14,int(x+sx)-8:int(x+sx)+8].reshape(-1,3); over(im,cv2.GaussianBlur(m,(0,0),2.5),tuple(int(v) for v in np.median(r,0)))
        bg=hf(N.grit(N.burst().arr()[...,:3])); d=cv2.absdiff(im,bg).max(2); m=(d>26).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); n,lab,st,_=cv2.connectedComponentsWithStats(m); m=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)*255; q=cv2.bitwise_not(m); n,lab=cv2.connectedComponents(q); m=np.where(np.isin(lab,np.unique(np.r_[lab[0],lab[:,-1],lab[:,0]])) & (q>0),0,255).astype(np.uint8); s.m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),.8); s.im=im; s.bg=bg; s.a,s.b=a,b; s.e=[s.pt(484,481),s.pt(640,474)]
    def at(s,t,u):
        z=1.03+.02*abs(math.sin(t*3.1))+.05*u; M=cv2.getRotationMatrix2D((1560*k_,980*k_),1.4*math.sin(t*2.2),z); o=cv2.warpAffine(s.bg,M,(W,H),borderMode=cv2.BORDER_REFLECT); f=s.im.copy(); src=f.copy(); d=dart(t,[(0,(0,0)),(.7,(-7,2)),(1.6,(6,3)),(2.6,(0,0)),(3.2,(-5,4))]); [eye(f,src,x,y,21,*d) for x,y in s.e]
        for (x,y),v,ph in((s.a,95,.1),(s.b,60,1.2)): w=((t+ph)/2.6)%1; drop(f,x-5*w,y-12+v*w*w,14*min(1,w*6)*(1 if w<.92 else(1-w)/.08)) if .02<w<.99 else None
        z=1.0+.075*ss(0,.35,t)*0+.06*u; j=2.2*math.sin(t*23)*math.exp(-t*1.1); M=np.float32([[z,0,(1-z)*600+j],[0,z,(1-z)*620+3*math.sin(t*2.4)+6]]); g=cv2.warpAffine(f,M,(W,H),flags=2,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(s.m,M,(W,H),borderMode=cv2.BORDER_REPLICATE); return N_lay(o,g,m)
def N_lay(o,g,m): k=cv2.merge([m]*3); return cv2.add(cv2.multiply(g,k,scale=1/255),cv2.multiply(o,cv2.bitwise_not(k),scale=1/255))
class Scope:
    def __init__(s):
        o,pre,ins,(cx,cy,R),hm=N.scope(1,0); s.pre=hf(pre); s.o=hf(o); s.ins=hf(ins); s.hm=cv2.GaussianBlur(hf(hm),(0,0),.7); s.c=(cx*k_,cy*k_); s.ang=np.arctan2(L.YY-s.c[1],L.XX-s.c[0]); s.dots=[(x*k_,y*k_) for x,y in((2210,1240),(2330,1130),(2420,1290),(2560,1180),(2500,1420),(2690,1330),(2320,1430))]; s.R=R*k_
    def at(s,t,u):
        o=s.pre.copy(); th=-2.3+t*2*math.pi/3.6; lag=np.mod(th-s.ang,2*math.pi)
        for a,c,k in((1.0,(120,236,128),.28),(.58,(140,246,150),.40),(.24,(180,255,196),.60)): over(o,np.where(lag<a,s.ins,0).astype(np.uint8),c,k)
        m=np.zeros((H,W),np.uint8); cv2.line(m,tuple(int(v) for v in s.c),(int(s.c[0]+s.R*math.cos(th)),int(s.c[1]+s.R*math.sin(th))),255,8,16); over(o,m,(236,255,240))
        for i,(x,y) in enumerate(s.dots):
            x+=9*t*.8+3*math.sin(t+i); y-=4*t*.6; l=((th-math.atan2(y-s.c[1],x-s.c[0]))%(2*math.pi))/(2*math.pi); f=max(.3,1-1.2*l); r=19+9*max(0,1-7*l)
            for rr,c,k in((2.0,(110,250,255),.45*f),(1.24,(14,30,16),1),(1.,(30+30*f,130+60*f,255),1),(.55,(150,250,255),f)): m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(int(x*16),int(y*16)),(int(r*rr*16),int(r*rr*.64*16)),28,0,360,255,-1,16,4); over(o,cv2.min(m,s.ins),c,k,(x-70,y-70,x+70,y+70))
        dx,dy=5*math.sin(t*1.7),4*math.sin(t*2.3+1)+9*(1-ss(0,.5,t))*-1; M=np.float32([[1,0,dx],[0,1,dy]]); o=N_lay(o,cv2.warpAffine(s.o,M,(W,H),borderMode=1),cv2.warpAffine(s.hm,M,(W,H),borderMode=1)); z=1.02+.06*u; return cv2.warpAffine(o,np.float32([[z,0,(1-z)*W*.55],[0,z,(1-z)*H*.52]]),(W,H),flags=2)
class Jet:
    def __init__(s):
        g,m,M=N.jetlay(); s.g,s.m=hf(g),hf(m); s.bg=hf(N.jetbg()); z=np.zeros((2160,3840,3),np.uint8); c=lambda f,x,y,sc:hf(N.cloud(z.copy(),1.,f,(255,255,255),x,y,sc))[...,0]; s.c1,s.c2=c(False,0,-40,1.35),c(True,900,-10,1.15); hv=cv2.cvtColor(s.g,cv2.COLOR_BGR2HSV); s.fl=(((hv[...,0]<32)&(hv[...,1]>120)&(L.XX>1690)&(s.m>120))*255).astype(np.uint8)
        s.keep=cv2.bitwise_not(cv2.dilate(s.fl,np.ones((5,5)))); s.keep[:,:1690]=255; a=N.tr; q=np.float32([[[1246*2.05,342*2.05-250*2.05]]]); r=np.random.default_rng(8); s.city=[(r.uniform(-300,2400),r.random(),r.random()) for _ in range(330)]; s.lines=[(r.uniform(0,2600),r.uniform(30,1100),r.uniform(250,800),r.uniform(2,5)) for _ in range(30)]
        ys,xs=np.where(s.fl>0); s.root=(xs.min()+10,ys[xs<xs.min()+40].mean()) if len(xs) else (1700,330)
        lit=(s.g.min(2)>110).astype(np.float32)*(s.m/255.); s.rb=cv2.GaussianBlur((lit*255*np.clip((L.YY-(1010-.30*L.XX))/130,0,1)*np.clip((L.XX-120)/500,0,1)).astype(np.uint8),(0,0),1.5)
    def at(s,t,u):
        o=s.bg.copy(); sh=lambda c,v,y:cv2.warpAffine(c,np.float32([[1,0,-60+v*t],[0,1,y]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        over(o,sh(s.c1,46,0),(100,44,18)); over(o,sh(s.c2,80,6),(84,38,16))
        for x,d,e in s.city: y=930+215*d**1.2; k=.4+d; X=(x+55*k*t)%2500-200; c=(60,200,255) if e<.75 else (180,240,255); w=4*k+1; cv2.rectangle(o,(int(X*16),int(y*16)),(int((X+w)*16),int((y+w*.8)*16)),c,-1,16,4)
        for x,y,l,w in s.lines: X=(x+1500*t)%3200-700; q=np.int32(np.float32([(X,y),(X+l*.5,y-.12*l*.5-w/2),(X+l,y-.12*l),(X+l*.5,y-.12*l*.5+w/2)])*16); cv2.fillPoly(o,[q],(214,150,90),16,4)
        B=[(1255+50*math.sin(t*.9),150+22*math.sin(t*1.3),62,0),(1790+24*math.sin(t*.7+2),850+26*math.sin(t*1.1),54,0),(330+40*math.sin(t*.8+1),330+22*math.sin(t*1.2+2),74,0),(960+60*math.sin(t*.75+3),920+26*math.sin(t*1.15+1),104,1)]
        for i,(x,y,r,fr) in enumerate(B): 
            if not fr: ball(o,x,y,r*(1+.05*math.sin(t*4+i)),t,30+i,L.BLUE,rag=.03)
        j=s.g.copy(); over(j,s.rb,(255,205,120),.40+.16*math.sin(t*4+3)); bob=(7*math.sin(t*1.5),12*math.sin(t*1.9+.6)); a=.010*math.sin(t*1.3); M=np.float32([[1,a,bob[0]],[-a,1,bob[1]+a*900]]); x,y=s.root; X,Y=M[:,:2]@np.float32([x,y])+M[:,2]
        for ln,wd,c in((330,58,(16,92,250)),(215,36,(40,200,255)),(110,20,(210,250,255))):
            ln*=1+.13*math.sin(t*41)+.09*math.sin(t*67); th=-.23; P=[]; 
            for v in np.linspace(0,1,14): w=wd*(1-v)**.75*(1+.16*math.sin(v*9-t*50)); P.append((v*ln,-w))
            P+=[(p,-w) for p,w in P[::-1]]; P=[(X-34+p*math.cos(th)-w*math.sin(th),Y+p*math.sin(th)+w*math.cos(th)) for p,w in P]; cv2.fillPoly(o,[np.int32(np.float32(P)*16)],c,16,4)
        o=N_lay(o,cv2.warpAffine(j,M,(W,H),flags=2),cv2.warpAffine(cv2.min(s.m,s.keep),M,(W,H)))
        x,y,r,_=B[3]; ball(o,x,y,r*(1+.05*math.sin(t*4+3)),t,33,L.BLUE,rag=.03); z=1.02+.05*u; return cv2.warpAffine(o,np.float32([[z,0,(1-z)*900],[0,z,(1-z)*560]]),(W,H),flags=2)
CAP=[cap(['CUT FROM THE RADAR ROOM ART'],34),cap(['DRAWN BY CLAUDE, WITH THE BOSS\'S HAND'],34),cap(['DRAWN BY CLAUDE FROM A REAL F-94 PHOTO'],34)]
def frame(t,P,ow=1920,oh=1080):
    D=4.2; TR=.45; o=np.empty((oh,ow,3),np.uint8); o[:]=(214,232,240); i=min(2,int(t/D)); v=i+(ss(D-TR,D,t-i*D) if i<2 else 0); m=22; pw,ph=ow-2*m,oh-2*m
    for k,p in enumerate(P):
        X=int(round((k-v)*(ow-m)+m)); 
        if X>=ow or X+pw<=0: continue
        tt=t-k*D+TR; im=p.at(max(0,tt),np.clip(tt/(D+TR),0,1)); g=cv2.resize(im,(pw,int(pw*H/W)),interpolation=3); y=(g.shape[0]-ph)//2; g=g[max(0,y):max(0,y)+ph]; g=cv2.resize(g,(pw,ph)) if g.shape[0]!=ph else g; c=CAP[k]; g=g.copy(); g[ph-c.shape[0]-22:ph-22,pw-c.shape[1]-22:pw-22]=c; cv2.rectangle(g,(0,0),(pw-1,ph-1),(30,20,25),12); a,b=max(0,X),min(ow,X+pw); o[m:m+ph,a:b]=g[:,a-X:b-X]
    return o
if __name__=='__main__':
    P=[Face(),Scope(),Jet()]
    if sys.argv[1]=='s': cv2.imwrite('/tmp/s.jpg',np.vstack([cv2.resize(frame(float(t),P),(1280,720),interpolation=3) for t in sys.argv[2:]])); sys.exit()
    n=int(12.6*30); t0=time.time(); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','/root/vt/doc7/out/reuse and redraw test.mp4'],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(cv2.cvtColor(frame(i/30,P),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait(); print(round((time.time()-t0)/n,2),'s a frame')
