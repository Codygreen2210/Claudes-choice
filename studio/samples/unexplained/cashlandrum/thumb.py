import sys; from eng import *
f=cv2.imread('/tmp/th.png'); z=1.16; cx,cy=1000,520; A=np.float32([[z,0,1290-z*cx],[0,z,610-z*cy]]); f=cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
g=cv2.GaussianBlur(f,(0,0),2.4); f=cv2.addWeighted(f,1.45,g,-.45,0); f=cv2.convertScaleAbs(f,alpha=1.06,beta=-6)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=np.clip(1.15-((xx-1290)/1500)**2*.8-((yy-520)/1000)**2*.35,.30,1.1)[...,None]; f=np.clip(f*v,0,255).astype(np.uint8)
hs=f.astype(np.int16); amb=((hs[...,2]-hs[...,0])>110)&(hs[...,2]>190); gl=cv2.GaussianBlur((amb*255).astype(np.uint8),(0,0),30).astype(np.float32)[...,None]/255; f=np.clip(f+gl*np.float32([6,50,140])*.45,0,255).astype(np.uint8)
text(f,'THEY',60,360,300,'cond',(245,250,252),1,'l',2); text(f,'SUED',60,660,300,'cond',(245,250,252),1,'l',2)
cv2.rectangle(f,(50,745),(860,965),(30,26,190),-1); text(f,'$20 MILLION',455,911,150,'cond',(245,250,252),1,'c',1,False)
cv2.imwrite(B+'out/thumb.jpg',cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
