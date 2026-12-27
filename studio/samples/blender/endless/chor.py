# The endless cube: every machine generation does the same thing in its own time.  tau = t - 10*g.  At tau=0 it is the finished cube filling the frame; it shrinks 3x every 10 s and
# becomes the middle block of the next one.  Picture, clipping check and sound all read this file.  numpy only.
import numpy as np, json, os, math
LOOP=10.; SIX=.15625                                  # a sixteenth at 96 bpm: 64 of them make the loop
CAM_EL=math.radians(27); CAM_AZ=math.radians(-62)     # where the camera sits, seen from the cube (fixed)
SPIN=math.radians(90)/LOOP
CDIR=np.array([math.cos(CAM_EL)*math.cos(CAM_AZ),math.cos(CAM_EL)*math.sin(CAM_AZ),math.sin(CAM_EL)])
CELLS=[(x,y,z) for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if (x,y,z)!=(0,0,0)]
def scale(tau): return 3.**(-tau/LOOP)
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def Rax(ax,a):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def ss(a,b,x): u=min(1.,max(0.,(x-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
# when each block locks, in sixteenths before the finished cube: a groove that thins out into the last big one
_pat=[-54,-52,-51,-50,-48,-46,-45,-44,-42,-40,-39,-38,-36,-35,-34,-32,-30,-29,-28,-27,-26,-24,-23,-22,-20,-16]
DOCK=[p*SIX for p in _pat]; assert len(DOCK)==26
HOVER,SNAP=.27,.19                                    # it waits lined up, then the magnets take it
# the twists: (axis, side, quarter turns, start, land).  The third one is half way through when the loop comes round
TW=[(2,1,1,-1.86,-1.25),(0,1,-1,-1.17,-.625),(1,-1,1,-.36,.3125),(2,1,-1,.34,.9375)]
def turn(u):                                          # a servo: quick start, long glide, a hair past the stop and back
    if u<=0: return 0.
    if u>=1.35: return 1.
    e=ss(0,1,u); 
    return e+.013*math.sin(math.pi*min(1,(u-.80)/.55))*(1 if u>.80 else 0)
def order():
    # far side first, the block nearest the camera last
    left=list(range(26)); out=[]
    for d in DOCK:
        c=Rz(-SPIN*d)@CDIR; k=[np.dot(CELLS[i],c)+.18*math.sin(i*7.3) for i in left]; j=int(np.argmin(k)); out.append(left.pop(j))
    return out
ORD=order(); DT={i:DOCK[n] for n,i in enumerate(ORD)}
P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paths.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paths.json')) else {}
def fly(i,tau,p):
    """block i before it locks: position and turn in its own cube's frame (block edge = 1)"""
    d=DT[i]; h=np.array(CELLS[i],float); ax=np.array(p['ax'],float); lo=1.16; a=d-HOVER-SNAP
    if tau>=d: return h,np.eye(3)
    if tau>=d-SNAP: u=(tau-(d-SNAP))/SNAP; return h+ax*lo*(1-u**2.6),np.eye(3)
    u=(tau-(a-p['T']))/p['T']; q=1-u
    drift=ax*.05*(1-ss(a,d-SNAP,tau)) if q<=0 else ax*.05
    if q<=0: return h+ax*lo+drift,np.eye(3)
    f=q**1.9 if q<1 else 1+1.9*(q-1)                  # far out it just keeps coming at its own speed
    pos=h+ax*lo+drift+np.array(p['dir'])*p['L']*f+ax*1.9*(1-math.exp(-4.5*q*q)); w=p["sw"]*max(0,q-.12)**2; pos=Rz(w)@pos
    r=max(0,(q-.17)/.83); R=Rz(w)@Rax(p['tax'],p['ta']*(r**1.7 if r<1 else 1+1.7*(r-1))); return pos,R
def block(i,tau,p=None):
    p=p or P[str(i)]
    if tau<TW[0][3]: return fly(i,tau,p)
    x=np.array(CELLS[i],float); R=np.eye(3)
    for ax,side,q,a,b in TW:
        if tau<=a: break
        if round(x[ax])==side: r=Rax(np.eye(3)[ax],q*math.pi/2*turn((tau-a)/(b-a))); x=r@x; R=r@R
        if tau<a+(b-a)*1.35: break
        x=np.round(x); R=np.round(R)
    return x,R
def twisting(tau): return any(a-.02<tau<a+(b-a)*1.35+.02 for _,_,_,a,b in TW)
def born(i,p=None): p=p or P[str(i)]; return DT[i]-HOVER-SNAP-p['T']*1.25      # not in the scene before this (out of frame)
def face_out(i,ax,sg,tau):                            # how far a face's dial stands out: open in flight, pressed home and turned a quarter when the block has locked
    d=DT[i]; outward=CELLS[i][ax]==sg
    if outward: return 1-ss(d+.03,d+.30,tau)
    return 1-ss(d-HOVER-SNAP-.50,d-HOVER-SNAP-.10,tau)
def knock(tau):                                       # each lock nudges the whole machine: sum of little damped shoves, in block units
    v=np.zeros(3); w=0.
    for i in range(26):
        s=tau-DT[i]
        if 0<=s<1.2: a=np.array(P[str(i)]['ax'],float); big=1.7 if DT[i]==DOCK[-1] else 1.; e=math.exp(-7.5*s)*math.sin(23*s)*big; v-=a*.030*e; w+=(.0045 if i%2 else -.0045)*e
    for _,_,q,a,b in TW:
        s=tau-b
        if 0<=s<1.2: w+=.006*q*math.exp(-8*s)*math.sin(25*s)
    return v,w
def flash(i,tau):                                     # light in the seams: on in flight, a burst at the lock, then out; one wave when the last block goes in
    d=DT[i]; f=1.-ss(d,d+.45,tau); s=tau-d; f+=2.2*math.exp(-9*s) if s>=0 else 0
    w=tau-DOCK[-1]-.05*np.abs(np.array(CELLS[i])-np.array(CELLS[ORD[-1]])).sum(); f+=1.5*math.exp(-6*w)*(1-math.exp(-40*w)) if w>0 else 0
    return f
