import sys,cv2,numpy as np
fs=sys.argv[2:]; w=960; I=[cv2.resize(cv2.imread(f),(w,540),interpolation=3) for f in fs]
while len(I)%2: I.append(I[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]),[1,90])
