from eng import *; import json
i=0; f=cv2.imread(B+f'art/wink/{i:04d}.jpg'); L=[l for l in json.load(open(B+'art/wink/info.json'))['info'][str(i)]['L'] if l[5]=='red'][0]; cx,cy=L[0]*W,(1-L[1])*H
z=1.8; A=np.float32([[z,0,1010-z*cx],[0,z,370-z*cy]]); f=cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
f=cv2.convertScaleAbs(f,alpha=1.25,beta=-6)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d2=(xx-1010)**2+(yy-370)**2; g=(np.exp(-d2/(2*210**2))*.42+np.exp(-d2/(2*80**2))*.9)[...,None]*np.float32([50,42,255]); f=np.clip(f+g,0,255); c=np.clip(1.6-np.sqrt(d2)/62,0,1)[...,None]; f=(f*(1-c)+np.float32([190,205,255])*c).astype(np.uint8)
rec=src('rec'); p=printed(rec,900); h,w=p.shape[:2]; a=math.radians(5); k=.70; M=np.float32([[k*math.cos(a),-k*math.sin(a),0],[k*math.sin(a),k*math.cos(a),0]]); M[:,2]=[1560,790]-M[:,:2]@np.float32([w/2,h/2]); cor=np.float32([[0,0],[w,0],[w,h],[0,h]])@M[:,:2].T+M[:,2]
s=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(s,np.int32(cor+[-22,26]),230,16); blend(f,0,0,(4,4,6),cv2.GaussianBlur(s,(0,0),24)); blend(f,0,0,cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_CUBIC),cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H)))
cv2.rectangle(f,(46,770),(1130,1030),(30,26,190),-1); text(f,'IT’S ON TAPE',588,985,200,'cond',(245,250,252),1,'c',2,False)
cv2.imwrite(B+'out/thumb.jpg',cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
