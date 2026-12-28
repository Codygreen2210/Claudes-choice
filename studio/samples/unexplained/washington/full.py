import sys; sys.path.insert(0,'/root/vt/doc7/tools'); import film as F,cv2,numpy as np
T=[]
for q in sys.argv[1:]:
    p=q.split(':'); im=F.frame(int(float(p[0])*30)); 
    if len(p)>1: x,y,w=map(int,p[1].split(',')); im=im[y:y+w*9//16,x:x+w]
    T.append(cv2.resize(im,(1600,900),interpolation=3))
cv2.imwrite('/tmp/s.jpg',np.vstack(T),[1,90])
