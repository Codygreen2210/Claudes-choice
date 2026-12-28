from folk import *
import gx
DARK=[.10,.10,.11,0,0,0,.15,.15]; GLASS=[.02,.03,.02,0,0,0,0,0]; WALL=[.16,.16,.18,0,0,0,0,.05]; PAP=[.55,.55,.55,0,0,0,0,0]; LMP=[0,0,0,1.1,.75,.35,0,0]; LMG=[0,0,0,.35,.9,.45,0,0]
CLU=clutter()
def table_(m,b,h=.93,s=1.16,r=.43):
    m.add(*box((0,0,h/2-.02),(s-.10,s-.10,h-.04)),b,False); m.add(*box((0,0,h-.03),(s,s,.06)),b,False); m.add(*lathe([(r+.045,h),(r+.045,h+.022),(r+.004,h+.022),(r+.002,h+.004)],72),b); m.add(*lathe([(r,h+.005),(.0001,h+.005)],72),b+1,obj=77)
    for i in range(5): m.add(*lathe([(.018,0),(.016,.022),(.0001,.022)],14,(-.36+.18*i,-s/2+.055,h)),b)
def room(b):
    m=Mesh(); table_(m,b); m.add(np.array([[-5,3.1,0],[5,3.1,0],[5,3.1,3.2],[-5,3.1,3.2]]),np.array([[0,1,2,3]]),b+2,False); q=np.random.default_rng(4)
    for i in range(9):         # equipment racks on the back wall
        x=-3.6+i*.9; m.add(*box((x,2.75,1.05),(.84,.62,2.1)),b,False)
        for j in range(4):
            z=.62+.40*j; m.add(*box((x,2.43,z),(.76,.03,.34)),b,False)
            for k in range(3): m.add(*lathe([(.045,0),(.045,.02),(.0001,.02)],14),b) if 0 else None
            if q.random()<.55: m.add(*box((x-.28+.12*q.integers(0,5),2.40,z+.09),(.030,.02,.030)),b+(5 if q.random()<.6 else 4),False)
            m.add(*box((x+.15,2.405,z-.03),(.30,.03,.17)),b+(3 if (i*7+j*3)%5==0 else 0),False)
    m.add(*box((0,2.98,2.45),(3.1,.05,.95)),b+3,False); return m.done()
def disc(cam,h=.935,r=.43,rot=0.):       # radius/angle map of the flat glass, seen from this camera
    X,Y=np.meshgrid(np.arange(cam.w,dtype=np.float32),np.arange(cam.h,dtype=np.float32)); R=cam.R; dx=(X-cam.w/2)/cam.f; dy=(cam.h/2-Y)/cam.f; D=[R[0,i]*dx+R[1,i]*dy+R[2,i] for i in range(3)]; k=(h-cam.eye[2])/np.where(np.abs(D[2])<1e-6,1e-6,D[2]); k=np.where(k<=0,1e6,k); x=(cam.eye[0]+k*D[0])/r; y=(cam.eye[1]+k*D[1])/r; return f4(np.stack([np.sqrt(x*x+y*y),(np.arctan2(x,y)/(2*np.pi)+rot)%1],-1))
def rsc(ppl,cam,k,sw,blips,exp=5.,gk=1.,mats=None,extra=()):   # people round the flat radar table
    b=7*len(ppl); M=mats or sum([PEO() for _ in ppl],[]); M=M+[DARK,GLASS,WALL,PAP,LMP,LMG]; ms=join([(p.mesh(),I3,(0,0,0)) for p in ppl]+[(room(b),I3,(0,0,0)),*extra]); p=(0,0,1.0); sh=shadow(ms,p,(0,.6,1.8),150); key=(.8,-2.6,2.75); s2=shadow(ms,key,(0,.4,1.1),75)
    L,E,ID=draw(ms,cam,M,[light(p,(.15*gk,.24*gk,.13*gk),.30,wrap=.05,sm=0),light(key,(.50,.48,.50),.3,wrap=0.,sm=1),light((-2.6,2.0,2.7),(.35,.35,.42),.3,wrap=0.)],amb=(.004,.004,.006),shad=[sh,s2])
    pol=buf('pol',(cam.h,cam.w,2)); gx._l.disc(cam.w,cam.h,fp(ID),fp(ms.Mt),b+1,fp(f4(cam.eye)),fp(f4(cam.R)),F_(cam.f),F_(.935),F_(.43),fp(pol)); S=scope(pol,sw,blips,CLU,gain=.8,name='S2'); cv2.add(L,S*.9 if 0 else cv2.convertScaleAbs(S) if 0 else S,dst=L)
    return chalk(L,E,k,expo=exp,sat=.64)
