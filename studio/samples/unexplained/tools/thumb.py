# 1280x720 thumbnail: the real portrait against the drawn egg
from eng import *
f=cv2.imread(B+'re/roar/0068.jpg'); z=1.72; import json; I=json.load(open(B+'re/roar/info.json'))['info']['68']['egg']; cx,cy=I[0]*W,(1-I[1])*H
f=cv2.warpAffine(f,np.float32([[z,0,640-z*cx],[0,z,430-z*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
p=printed(photo('zamora',.5,(.5,.44,1.05),(.5,.44,1.05),0,764,960),900); h,w=p.shape[:2]; a=math.radians(3); k=.98; A=np.float32([[k*math.cos(a),-k*math.sin(a),0],[k*math.sin(a),k*math.cos(a),0]]); A[:,2]=[1430,520]-A[:,:2]@np.float32([w/2,h/2]); cor=np.float32([[0,0],[w,0],[w,h],[0,h]])@A[:,:2].T+A[:,2]
s=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(s,np.int32(cor+[-26,30]),220,16); s=cv2.GaussianBlur(s,(0,0),26); blend(f,0,0,(8,8,10),s)
o=cv2.warpAffine(p,A,(W,H),flags=cv2.INTER_CUBIC); m=cv2.warpAffine(np.full((h,w),255,np.uint8),A,(W,H)); blend(f,0,0,o,m)
cv2.rectangle(f,(50,795),(1010,1025),(30,26,190),-1); text(f,'HE RAN',530,990,205,'cond',(245,250,252),1,'c',4,False)
cv2.imwrite(B+'out/thumb.jpg',cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA),[1,93])
