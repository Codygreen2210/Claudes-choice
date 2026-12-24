import sys; from eng import *
f=cv2.imread(sys.argv[1]) if len(sys.argv)>1 else sk('rise',int(178/12*1000)/1000)
b=cv2.GaussianBlur(f,(0,0),14); d=cv2.absdiff(f,b)
z=1.55; cx,cy=float(sys.argv[2]) if len(sys.argv)>2 else 925,400; A=np.float32([[z,0,1330-z*cx],[0,z,440-z*cy]]); f=cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
g=cv2.GaussianBlur(f,(0,0),2.4); f=cv2.addWeighted(f,1.5,g,-.5,0); f=cv2.convertScaleAbs(f,alpha=1.16,beta=-12)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=np.clip(1.15-((xx-1330)/1500)**2*.75-((yy-470)/1000)**2*.4,.35,1.1)[...,None]; f=np.clip(f*v,0,255).astype(np.uint8)
hs=f.astype(np.int16); amb=((hs[...,2]-hs[...,0])>95)&(hs[...,2]>150); gl=cv2.GaussianBlur((amb*255).astype(np.uint8),(0,0),16).astype(np.float32)[...,None]/255; f=np.clip(f+gl*np.float32([20,120,255])*1.6,0,255).astype(np.uint8)
cv2.rectangle(f,(40,745),(985,1025),(30,26,190),-1); text(f,'IT STOOD UP',512,966,172,'cond',(245,250,252),1,'c',2,False)
cv2.imwrite(B+'out/thumb.jpg',cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
