# the Chevy was black: shade its body with charcoal, straight on the inked frames (run once)
import cv2,json,numpy as np,glob,os
D='/root/vt/doc/re/chase/'; J=json.load(open(D+'info.json'))['info']; os.makedirs(D+'raw',exist_ok=True)
for p in sorted(glob.glob(D+'0*.jpg')):
    n=os.path.basename(p); raw=D+'raw/'+n
    if not os.path.exists(raw): os.rename(p,raw)
    f=cv2.imread(raw); I=J[str(int(n[:4]))]['car']; k=1/I[2]; x,y=I[0]*1920,(1-I[1])*1080; m=np.zeros(f.shape[:2],np.uint8); P=lambda q:np.int32([[(x+a*k)*16,(y+b*k)*16] for a,b in q])
    cv2.fillPoly(m,[P([(-1330,-1080),(1330,-1080),(1530,-900),(1530,-130),(-1530,-130),(-1530,-900)])],225,16,4)
    for s in(-1,1): cv2.fillPoly(m,[P([(s*960,-200),(s*1500,-200),(s*1480,330),(s*1000,330)])],225,16,4)
    cv2.fillPoly(m,[P([(-980,-160),(980,-160),(1000,260),(-1000,260)])],150,16,4)
    for a,b,c,d in((-1330,-1700,1330,-1560),): cv2.fillPoly(m,[P([(-1080,-1740),(1080,-1740),(1180,-1600),(-1180,-1600)])],200,16,4)
    g=np.random.default_rng(int(n[:4])).normal(0,1,(540,960)).astype(np.float32); g=cv2.resize(cv2.GaussianBlur(g,(0,0),.8),(1920,1080)); m=(cv2.GaussianBlur(m,(0,0),1.1).astype(np.float32)/255*np.clip(1-.10*(g>.55)*2.2,0,1))[...,None]
    f=f*(1-m)+np.float32([36,33,33])*m
    for s in(-1,1): cv2.ellipse(f,(int((x+s*1230*k)*8),int((y-700*k)*8)),(int(150*k*8),int(110*k*8)),0,0,360,(40,40,190),-1,16,3)
    cv2.imwrite(p,np.uint8(f),[1,95])
