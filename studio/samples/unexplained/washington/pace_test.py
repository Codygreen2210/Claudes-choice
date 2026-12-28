# pacing test: faces to camera stay under 2.5 seconds, then we cut in
import gear_test as GT,living as L,gear,photo2comic as P,p2c_test as T,cv2,numpy as np,math,sys,subprocess,time,os; from up4 import up; from living import eye,dart,drop,lerp,ss
OW,OH=1920,1080
class Close:
    def __init__(s,n,k,x0,y0,w,eyes=(),keys=(),drops=(),lens=(),cam=(1.,1.07),foc=(.5,.45)):
        h=int(w*9/16); f=P.A+'cu_'+n+'.png'
        im=up(k.b[y0:y0+h,x0:x0+w].copy()); s.im=im; s.o=(x0,y0); s.e=[((x-x0)*4,(y-y0)*4,r*4) for x,y,r in eyes]; s.k=keys; s.dr=[((x-x0)*4,(y-y0)*4,v*4,ph) for x,y,v,ph in drops]; s.ln=[((x-x0)*4,(y-y0)*4,rx*4,ry*4) for x,y,rx,ry in lens]; s.cam=cam; s.foc=foc
        class Z: pass
        s.g=Z(); s.g.lamps=[(x-x0,y-y0,r,q,ph,rate) for x,y,r,q,ph,rate in k.G[0].lamps if x0+6<x<x0+w-6 and y0+6<y<y0+h-6]; s.g.needles=[]; s.m=cv2.resize(k.G[1][y0:y0+h,x0:x0+w],None,fx=4,fy=4)
    def pic(s,t,D):
        o=s.im.copy(); gear.lampset(o,s.g,t+3,s.m,4.); src=o.copy(); d=dart(t,s.k) if s.k else (0,0); [eye(o,src,x,y,r,d[0]*4,d[1]*4) for x,y,r in s.e]
        for x,y,rx,ry in s.ln:
            m=np.zeros(o.shape[:2],np.uint8); cv2.ellipse(m,(int(x),int(y)),(int(rx),int(ry)),0,0,360,255,-1,16); b=np.zeros_like(m); u=((t+.25)/1.5)%1; X=int(x-rx*1.8+rx*3.6*u); cv2.fillPoly(b,[np.int32([[X-30,int(y-ry)],[X+34,int(y-ry)],[X-6,int(y+ry)],[X-70,int(y+ry)]])],255,16); T.ov(o,cv2.min(m,b),(200,255,214),.62)
        for x,y,v,ph in s.dr: u=((t+ph)/2.2)%1; drop(o,x-6*u,y+v*u*u,22*min(1,u*6)*(1 if u<.92 else (1-u)/.08)) if .02<u<.99 else None
        h,w=o.shape[:2]; z=lerp(*s.cam,t/D); fx,fy=s.foc[0]*w,s.foc[1]*h; by=5*math.sin(t*2.3); M=np.float32([[z*OW/w,0,(fx-z*fx)*OW/w],[0,z*OW/w,(fy-z*fy)*OW/w+by*.0]]); return cv2.warpAffine(o,M,(OW,OH),flags=cv2.INTER_AREA if z*OW/w<1 else 2,borderMode=cv2.BORDER_REFLECT)
def make(tower_only=0):
    k,S,W=GT.make(); A=lambda q,t0,D,off:(lambda t:cv2.resize(q.at(t+off,min(1,(t+t0)/D)),(OW,OH),interpolation=cv2.INTER_AREA)); V=lambda q,r,off:(lambda t:q.view(q.live(t+off),*q.cam(off+t*r)))
    if tower_only: return [(10.1,None),(4.6,V(W,1.25,0.))]
    y=Close('young',k,86,112,590,[(342,301,8.5),(406,299,8.5)],[(0,(0,0)),(.35,(2.6,.6)),(.95,(-2.0,1.))],[(309,322,22,.3),(423,312,16,1.2)],foc=(.45,.55))
    b=Close('boss',k,405,168,716,lens=[(693,408,29,27),(803,408,29,27)],foc=(.48,.6)); r=Close('right',k,1150,140,660,cam=(1.07,1.),foc=(.4,.5))
    return [(2.3,A(k,0,5,4.6)),(1.5,lambda t:y.pic(t,1.5)),(1.5,lambda t:b.pic(t,1.5)),(3.4,V(S,1.5,0.)),(1.4,lambda t:r.pic(t,1.4)),(4.6,V(W,1.25,0.))]
def frame(Q,t):
    for D,f in Q:
        if t<D-1e-6: o=f(t).copy(); cv2.rectangle(o,(0,0),(OW-1,OH-1),(30,20,25),22); cv2.rectangle(o,(0,0),(OW-1,OH-1),(214,232,240),12); return o
        t-=D
if __name__=='__main__':
    Q=make(len(sys.argv)>3 and sys.argv[1]=='go'); n=round(sum(d for d,_ in Q)*30); f0=int(sys.argv[2]) if sys.argv[1]=='go' and len(sys.argv)>2 else 0; OUT=sys.argv[3] if f0 else '/root/vt/doc7/out/tower man and pacing test.mp4'
    if sys.argv[1]=='s': R=[cv2.resize(frame(Q,float(t)),(960,540),interpolation=3) for t in sys.argv[2:]]; cv2.imwrite('/tmp/s.jpg',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)])); sys.exit()
    t0=time.time(); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(f0,n): p.stdin.write(cv2.cvtColor(frame(Q,i/30),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait(); print(n/30,round((time.time()-t0)/n,2),'s a frame')
