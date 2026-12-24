import cv2,numpy as np,sys
R=[]
for a in sys.argv[2:]:
    s,f=a.split(':')
    for i in f.split(','): r=cv2.imread(f'/root/vt/doc4/art/{s}/{int(i):04d}.jpg'); r=cv2.resize(r,(960,540) if r.shape[1]>r.shape[0] else (480,853),interpolation=3); R.append(cv2.putText(r,f'{s} {i}',(10,30),0,.9,(0,255,255),2))
n=2 if R[0].shape[1]==960 else 4
while len(R)%n: R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,90])
