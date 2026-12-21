import cv2,sys,glob,numpy as np
f=sorted(glob.glob('/root/vt/manga/st/*.jpg')) if len(sys.argv)<4 else [f'/root/vt/manga/st/{float(x):05.2f}.jpg' for x in sys.argv[3:]]
c=int(sys.argv[2]); o=[]
for p in f: i=cv2.resize(cv2.imread(p),(378,672),interpolation=cv2.INTER_AREA); cv2.putText(i,p[-9:-4],(8,664),0,.7,(0,160,0),2); o.append(i)
while len(o)%c: o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[1],cv2.vconcat([cv2.hconcat(o[k:k+c]) for k in range(0,len(o),c)]))
