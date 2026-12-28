import living as L,photo2comic as P,pop,gear,cv2,numpy as np,math,sys,subprocess,time
import p2c_test as T; from living import ss,lerp
OW,OH=1920,1080
class Crew(L.Crew):
    def art(s,t): o=super().art(t); gear.lampset(o,s.G[0],t,s.G[1]); gear.needleset(o,s.G[0],t,s.G[1]); return o
def make():
    c=pop.crew()[0]; cv2.imwrite(P.A+'pop_crew.png',c); L.CREW='pop_crew.png'; k=Crew(); k.red[:]=0; k.G=(pop.crew.gear,cv2.resize(pop.crew.mask,(2048,1152)))
    a=pop.scope48()[:3]; _s,_t=P.scope48,P.tower; b=pop.tower()[:3]; P.scope48=lambda:a; P.tower=lambda:(*b,None); S,W=T.Scope(),T.Tower(); P.scope48,P.tower=_s,_t; S.G=(gear,pop.scope48.gear,pop.scope48.mask,1.); W.G=(gear,pop.tower.gear,cv2.resize(pop.tower.mask,None,fx=.52,fy=.52),.52); W.pop=1; return [k,S,W]
D=5.6
def frame(S,t):
    i=min(2,int(t/D)); u=t-i*D; p=S[i]
    o=cv2.resize(p.at(u+4.6,min(1,u/D)),(OW,OH),interpolation=cv2.INTER_AREA) if i==0 else p.view(p.live(u),*p.cam(u*1.15)); o=o.copy(); cv2.rectangle(o,(0,0),(OW-1,OH-1),(30,20,25),22); cv2.rectangle(o,(0,0),(OW-1,OH-1),(214,232,240),12); return o
if __name__=='__main__':
    S=make()
    if sys.argv[1]=='s': cv2.imwrite('/tmp/s.jpg',np.vstack([cv2.resize(frame(S,float(t)),(1280,720),interpolation=3) for t in sys.argv[2:]])); sys.exit()
    n=int(3*D*30); f0=int(sys.argv[2]) if len(sys.argv)>2 else 0; OUT=sys.argv[3] if len(sys.argv)>3 else '/root/vt/doc7/out/dashboard detail test.mp4'; t0=time.time(); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(f0,n): p.stdin.write(cv2.cvtColor(frame(S,i/30),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); p.wait(); print(round((time.time()-t0)/n,2),'s a frame')
