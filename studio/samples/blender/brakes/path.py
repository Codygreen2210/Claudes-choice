# where the car is at every moment. MPH keys -> metres along the road -> the road, then the gravel ramp. pure numpy, also used by the sound
import numpy as np, math
MPH=[(-3,69.),(0,71),(3,74),(6,77),(11,81),(12.6,80),(14.1,76),(16.2,62),(18.4,50),(20.4,46.5),(22.72,45)]
T_G,T_STOP=22.72,26.62                       # front wheels into the gravel, car at rest
def mph(t):
    if t<T_G: return float(np.interp(t,[k[0] for k in MPH],[k[1] for k in MPH]))
    u=min(1,(t-T_G)/(T_STOP-T_G)); return 45*(1-u)**1.35
_t=np.arange(-6,40,1/240); _v=np.array([mph(t)*.44704 for t in _t]); _s=np.concatenate([[0],np.cumsum((_v[1:]+_v[:-1])/2/240)]); _s-=np.interp(0,_t,_s)
def dist(t): return float(np.interp(t,_t,_s))
S_G=dist(T_G)+1.49                            # the gravel's edge (front axle is 1.49 m ahead of the car's middle)
S_B=S_G-16                                    # the ramp leaves the road
DS=1.; Sx=np.arange(-240,S_B+420,DS)
def kap(s): return (.0030*np.sin(s*2*math.pi/235)+.0016*np.sin(s*2*math.pi/97+1))*np.clip((S_B-35-s)/70,0,1)*np.clip((s+230)/60,0,1)+(1/62.)*np.clip((s-S_B+4)/14,0,1)*np.clip((S_B+150-s)/20,0,1)      # + = left
_k=np.array([kap(s) for s in Sx]); _h=np.concatenate([[0],np.cumsum((_k[1:]+_k[:-1])/2)]); _h-=np.interp(0,Sx,_h)
GR=-.085; X_=np.zeros((len(Sx),3)); X_[1:,0]=np.cumsum(-np.sin((_h[1:]+_h[:-1])/2)); X_[1:,1]=np.cumsum(np.cos((_h[1:]+_h[:-1])/2)); X_[:,2]=Sx*GR; X_-=np.array([np.interp(0,Sx,X_[:,i]) for i in range(3)])
def road(s):                                   # centre point, forward, right
    p=np.array([np.interp(s,Sx,X_[:,i]) for i in range(3)]); h=float(np.interp(s,Sx,_h)); return p,np.array([-math.sin(h),math.cos(h),0]),np.array([math.cos(h),math.sin(h),0])
LANE=1.95; _p,_f,_r=road(S_B); RP=_p+_r*LANE; RF,RR=_f,_r; RAMP_L=96.
def rampz(r):                                  # the ramp dips off the road's grade, then climbs
    r=np.asarray(r,float); g0,g1,a,b=GR,.215,2.,24.; u=np.clip((r-a)/(b-a),0,1); return g0*r+(g1-g0)*np.where(r<a,0,(b-a)*(u**3-u**4/2)+np.maximum(r-b,0))
def ramp(r): return RP+RF*r+np.array([0,0,1])*float(rampz(r))
def car_at(t):
    """middle of the car on the ground, forward unit vector (3d), right"""
    s=dist(t)
    def P(q):
        if q<S_B: p,f,r=road(q); return p+r*LANE
        return ramp(q-S_B)
    a,b=P(s+1.49),P(s-1.31); f=(a-b)/np.linalg.norm(a-b); m=b+(a-b)*(1.31/2.8); r=np.cross(f,[0,0,1]); return m,f,r/np.linalg.norm(r)
if __name__=='__main__': print('S_G',S_G,'stop',dist(T_STOP),'on ramp to',dist(T_STOP)-S_B,'heading at ramp',math.degrees(float(np.interp(S_B,Sx,_h))),[round(mph(t)) for t in range(0,28,2)])
