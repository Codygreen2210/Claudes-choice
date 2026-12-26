import cv2,sys,numpy as np
s=sys.argv[1]; n=int(sys.argv[4]) if len(sys.argv)>4 else 2; R=[cv2.imread(f'/root/vt/doc6/art/{s}/{int(i):04d}.jpg') for i in sys.argv[2].split(',')]; w=int(sys.argv[3]) if len(sys.argv)>3 else 960; R=[cv2.resize(r,(w,int(r.shape[0]*w/r.shape[1])),interpolation=3) for r in R]
while len(R)%n: R.append(R[0]*0)
cv2.imwrite('/root/vt/doc6/out/s.jpg',np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,90])
