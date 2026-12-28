import sys,time; sys.path.insert(0,'.'); import film as F,cv2,numpy as np
S=[(int(a.split(':')[0]),float(a.split(':')[1])) for a in sys.argv[1:]]; R=[]
for j,u in S:
    a,b=F.CUT[j],F.CUT[j+1]; t=time.time(); f=F.frame(min(b-1,int(a+u*(b-a)))); d=time.time()-t; r=cv2.resize(f,(960,540),interpolation=3); cv2.putText(r,f'{j}:{u} {F.SH[j][2].nm[7:]} {d:.2f}s',(8,532),0,.5,(255,255,255),3); cv2.putText(r,f'{j}:{u} {F.SH[j][2].nm[7:]} {d:.2f}s',(8,532),0,.5,(0,0,255),1); R.append(r)
if len(R)%2: R.append(R[0]*0)
cv2.imwrite('/tmp/s.jpg',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,88])
