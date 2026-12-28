import sys,time; sys.path.insert(0,'.'); import cs as S,cv2,numpy as np,os
PT=S.X0.PT; GRN=S.X0.GRN; WHT=S.X0.WHT; R=[]
def ttl(): o=S.skyline(2.,[(.2+.15*i,.2,40,1.) for i in range(5)]); S.bang(o,'STILL UNEXPLAINED',1920,960,430,1.); S.caption(o,'CASE 6:  THE NIGHTS OVER WASHINGTON',960,690,58,3,2.,22,anchor='c'); return o
D=dict(roof=lambda:S.roof(1.5,0)[0],bino=lambda:S.roof(4,0)[0],map=lambda:S.dcmap(0,2.,c=(-76.925,38.888),z=5600,glow=[(PT['NAT'],12,WHT,.9)],paths=[(PT['AND'],PT['RIV'],.7,GRN)],rings=[(PT['AND'],26,1.),(PT['RIV'],26,1.)])[0],warm=lambda:S.warm(0,3.,1,1,0,1,1,1,1.2),hill=lambda:S.hill(4.,0),hill2=lambda:S.hill(15.5,0),ttl=ttl,pil=lambda:S.pilot(1.),cap=lambda:S.capitol(1.,[(.3+.1*i,.15+.05*math.sin(i*2),40,1.) for i in range(6)]),pov=lambda:S.pov(1.2,(.5,)))
import math
for n in sys.argv[1:] or D:
    f=D[n]; f(); t=time.time(); o=f(); o=o[0] if isinstance(o,tuple) else o; print(n,round(time.time()-t,2),flush=True); R.append(cv2.resize(o,(960,540),interpolation=3))
if len(R)%2: R.append(R[0]*0)
cv2.imwrite('/tmp/s.jpg',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
