import sys; from eng import *; import film
i=int(sys.argv[1]) if len(sys.argv)>1 else 172
f=cv2.imread(B+f'art/rise/{i:04d}.jpg'); z=1.62; cx,cy=960,235; A=np.float32([[z,0,1290-z*cx],[0,z,379-z*cy]]); f=cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
b=cv2.GaussianBlur(f,(0,0),2.2); f=cv2.addWeighted(f,1.7,b,-.7,0); f=cv2.convertScaleAbs(f,alpha=1.22,beta=-14)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=np.clip(1.12-((xx-1290)/1500)**2*1.0-((yy-430)/900)**2*.45,.30,1.12)[...,None]; f=np.clip(f*v,0,255).astype(np.uint8)
p=film.castim(1); p=p[...,:3] if p.ndim==3 else p; h,w=p.shape[:2]; print(p.shape)
cv2.rectangle(f,(40,745),(985,1025),(30,26,190),-1); text(f,'IT STOOD UP',512,966,172,'cond',(245,250,252),1,'c',2,False)
cv2.imwrite(B+'out/thumb.jpg',cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
