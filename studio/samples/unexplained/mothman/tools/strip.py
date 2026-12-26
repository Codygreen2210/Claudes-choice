import sys,cv2,numpy as np,glob,os
# strip.py out.jpg dir a b step cols w
o,d,a,b,st,c,w=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); T=[]
for i in range(a,b,st):
    f=f'{d}/{i:04d}.jpg'
    if os.path.exists(f):
        m=cv2.imread(f); m=cv2.resize(m,(w,int(w*m.shape[0]/m.shape[1])),interpolation=3); cv2.putText(m,str(i),(6,20),0,.6,(0,255,255),2); T.append(m)
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,88])
