import cs as S,cv2,numpy as np,math
from cs import *
# the pilot, scared, lights all round him; the Capitol burning orange small behind? no: one face, one line, one date
o=pilot(1.0,2.,(0,0,0,0),(1.0,1.0)); g=cv2.convertScaleAbs(o,alpha=1.06,beta=-4); lt=cv2.warpAffine(S._pil()[2],view(S._pil()[0],2010,1130,4000),(W,H)); lay(g,0,0,lt,(40,140,255),.55)
for i,(x,y,r) in enumerate(((2700,470,250),(3420,640,140),(3480,1130,120),(2420,960,105))): ball(g,x,y,r,1.3+i,60+i,ORG,(r*1.5*.8,-r*1.5*.6),rag=.05)

def line(txt,x,y,size,col,rot=-3):
    m,xs=S._cap(txt,size,'bang'); m=m[:,:int(xs[-1])+60]; p=90; m=cv2.copyMakeBorder(m,p,p,p,p,cv2.BORDER_CONSTANT,value=0); h,w=m.shape; M=cv2.getRotationMatrix2D((w/2,h/2),-rot,1); m=cv2.warpAffine(m,M,(w,h)); k=cv2.dilate(m,cv2.getStructuringElement(2,(61,61))); x0,y0=int(x-w/2),int(y-h/2)
    def L(q,dx,dy,c): X,Y=max(0,x0+dx),max(0,y0+dy); q=q[Y-(y0+dy):Y-(y0+dy)+H-Y,X-(x0+dx):X-(x0+dx)+W-X]; lay(g,X,Y,q,c)
    for j in range(34,0,-4): L(k,j,j,(20,16,150) if j>8 else (14,9,13))
    L(k,0,0,(14,9,13)); L(m,0,0,col); hi=m.copy(); hi[int(h*.5):]=0; L(hi,0,0,tuple(min(255,int(c*.45+145)) for c in col))
line("THEY'RE ALL",2800,1500,470,(30,205,255)); line("AROUND ME!",2760,1830,470,(30,205,255))
caption(g,'WASHINGTON, 1952',74,112,96,9,0,99,'cond'); cv2.imwrite('/root/vt/doc7/out/thumb4k_new.png',g); cv2.imwrite('/tmp/z.jpg',cv2.resize(g,(1280,720),interpolation=3)); cv2.imwrite('/tmp/z2.jpg',cv2.resize(g,(320,180),interpolation=3))
