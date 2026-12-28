import living as L,photo2comic as P,pop,cv2,numpy as np,math,sys,subprocess,time
_s,_t=P.scope48,P.tower
import p2c_test as T
from living import ss,lerp,cap
OW,OH=1920,1080
def make():
    old=[T.Scope(),T.Tower()]; L.CREW='crew.png'; c0=L.Crew(); a=pop.scope48()[:3]; b=pop.tower()[:3]; P.scope48=lambda:a; P.tower=lambda:(*b,None); new=[T.Scope(),T.Tower()]; P.scope48,P.tower=_s,_t; new[1].pop=1; L.CREW='pop_crew.png'; c1=L.Crew(); return [(c0,c1),(old[0],new[0]),(old[1],new[1])]
def pic(p,t):
    if isinstance(p,L.Crew): return cv2.resize(p.at(t+4.6,min(1,t/5.4)),(OW,OH),interpolation=cv2.INTER_AREA)
    return p.view(p.live(t),*p.cam(t*1.1))
C0,C1=cap(['BEFORE'],44),cap(['MORE SHADING AND CONTRAST'],44); YY,XX=T.YY,T.XX; D=5.4
def frame(S,t):
    k=min(2,int(t/D)); u=t-k*D; a,b=S[k]; t0,t1=1.3,2.3
    if u<t0: o=pic(a,u)
    elif u<t1: X=lerp(-260,OW+260,ss(t0,t1,u)); m=np.uint8(255*np.clip((X-(XX+.28*(YY-OH/2)))/3+.5,0,1)); o=T.mix(pic(b,u),pic(a,u),m); cv2.line(o,(int(X+.28*OH/2),0),(int(X-.28*OH/2),OH),(240,250,252),10,16)
    else: o=pic(b,u)
    o=o.copy(); c=C0 if u<(t0+t1)/2 else C1; o[OH-c.shape[0]-34:OH-34,34:34+c.shape[1]]=c; cv2.rectangle(o,(0,0),(OW-1,OH-1),(30,20,25),22); cv2.rectangle(o,(0,0),(OW-1,OH-1),(214,232,240),12); return o
if __name__=='__main__':
    S=make()
    if sys.argv[1]=='s': cv2.imwrite('/tmp/s.jpg',np.vstack([cv2.resize(frame(S,float(t)),(1280,720),interpolation=3) for t in sys.argv[2:]])); sys.exit()
    n=int(3*D*30); t0=time.time(); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','/root/vt/doc7/out/shading and contrast test.mp4'],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(cv2.cvtColor(frame(S,i/30),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait(); print(round((time.time()-t0)/n,2),'s a frame')
