import cv2,glob,os,numpy as np
A='/root/vt/doc3/art/'; S='/root/vt/doc3/src/'
def pick(s,i):
    f=sorted(glob.glob(A+s+'/[0-9]*.jpg')); n=[int(os.path.basename(x)[:4]) for x in f]; return cv2.imread(f[int(np.argmin([abs(k-i) for k in n]))])
for n,s,i,c in(('rise','rise',150,None),('walk','walk',50,None),('boar','boar',50,None),('camp','camp',30,None),('blind','blind',40,None),('shoe','shoe',90,None),('stomp','stomp',19,None),('lone','lone',80,None)): im=pick(s,i); cv2.imwrite(S+f'p_{n}.png',cv2.resize(im,(1600,900),interpolation=3))
import sys; sys.path.insert(0,'/root/vt/doc3/tools'); import film; cv2.imwrite(S+'p_cast.png',film.castim(1)[:, 60:732])
