import cv2,numpy as np
c=cv2.imread('crew.webp'); o=c.copy(); H,W=c.shape[:2]
z=lambda P:np.int32([[x/3+940,y/3+740] for x,y in P])
def poly(P,soft=.7):
    m=np.zeros((H*4,W),np.uint8) if 0 else np.zeros((H,W),np.uint8); cv2.fillPoly(m,[P],255,16); return cv2.GaussianBlur(m,(0,0),soft).astype(np.float32)[...,None]/255
fist=np.vstack([z([(626,405),(640,383),(735,296),(790,258),(832,261),(960,320),(1075,374)]),np.int32([[1385,794],[1402,800],[1440,850],[1425,872],[1360,905],[1340,915]]),z([(1110,564),(1080,582),(990,576),(900,556),(888,592),(842,626),(790,616),(720,612),(688,604),(655,578),(634,520),(622,470)])])
m=poly(fist)
# rebuild what the fist covered: black trousers, table rim, glass
x0,x1=1138,1290
xs=np.arange(x0,x1); f=(xs-1000)/(1290-1000)
def crv(a,b,c_): # through x=1000, 1160ish(sag), 1290
    p=np.polyfit([1000,1090,1262],[a,b,c_],2); return np.polyval(p,xs)
g0=crv(894,905,933); g1=crv(905,914,941); g2=crv(915,925,955)
bg=o.copy(); blk=np.median(c[760:840,1180:1270].reshape(-1,3),0); pr=np.median(c[770:830,1295:1335].reshape(-1,3),0)
for i,x in enumerate(xs):
    col=bg[:,x]; col[790:int(g0[i])]=blk
    if x>=1283: col[790:int(g0[i])]=pr
    if x<1262: col[int(g0[i]):960]=(92,186,62); continue
    continue
    col[int(g0[i]):int(g0[i])+2]=(20,16,18); col[int(g0[i])+2:int(g1[i])]=(186,160,158); col[int(g1[i]):int(g1[i])+1]=(40,50,30); col[int(g1[i])+1:int(g2[i])]=(150,226,140); col[int(g2[i]):int(g2[i])+2]=(28,40,20); col[int(g2[i])+2:960]=(92,186,62)
for a,b,cc_ in((g0,g1,(186,160,158)),(g1,g2,(150,226,140))): cv2.fillPoly(bg,[np.int32(np.r_[np.c_[xs,a],np.c_[xs,b][::-1]]*16)],cc_,16,4)
for a,t_,cc_ in((g0,2,(20,16,18)),(g1,1,(40,50,30)),(g2,2,(28,40,20))): cv2.polylines(bg,[np.int32(np.c_[xs,a]*16)],False,cc_,t_,16,4)
arm=np.int32([[1296,868],[1385,794],[1404,800],[1404,850],[1330,880]]); cv2.fillPoly(bg,[arm],pr)
bg[770:870,1290:1400:3]=(bg[770:870,1290:1400:3]*.86).astype(np.uint8)
mb=poly(cv2.convexHull(z([(600,395),(735,296),(832,261),(1075,374),(1110,570),(888,626),(600,640)]))) 
mb=np.maximum(mb,poly(arm)); o=(bg*mb+o*(1-mb))
# the older man's little finger, whole again, tucked behind his ring finger
fg=z([(548,400),(560,372),(590,368),(615,398),(618,470),(612,560),(600,612),(570,622),(540,612),(538,560),(546,480)]); mf=poly(fg)
A=np.float32([[.86,0,0],[0,.86,0]]); p=np.float32([1132,868]); A[:,2]=p+np.float32([20,8])-A[:,:2]@p
pk=cv2.warpAffine(c.astype(np.float32),A,(W,H),flags=2); pm=cv2.warpAffine(mf,A,(W,H))[...,None]
o=pk*pm+o*(1-pm)
hand=poly(z([(540,330),(600,360),(618,400),(618,470),(614,560),(602,616),(570,624),(300,640),(300,330)])); o=c*hand+o*(1-hand)
# his neighbour's hand, moved clear
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); S=38.
g=np.arange(W,dtype=np.float32); s=S*(1-np.clip((g-1285)/115,0,1)); s=np.where(g<1285,S,S*(.5+.5*np.cos(np.pi*np.clip((g-1285)/125,0,1)))); d=g+s; inv=np.interp(g,d,g).astype(np.float32); mx=np.tile(inv,(H,1))
k=cv2.remap(c,mx,yy,2).astype(np.float32); km=cv2.remap(m,mx,yy,1)[...,None]; o=k*km+o*(1-km)
o=np.clip(o,0,255).astype(np.uint8)
# digital screen -> a round 1950s dial
q=lambda x,y:(int(1270+x/4),int(530+y/4)); PUR=tuple(int(v) for v in c[530+270//4,1270+200//4]); cv2.fillPoly(o,[np.int32([q(112,80),q(400,80),q(362,258),q(108,254)])],PUR,16)
cc=q(250,168); cv2.circle(o,cc,20,(22,14,18),-1,16); cv2.circle(o,cc,16,(196,226,232),-1,16)
for a in np.linspace(150,390,9): r=np.radians(a); v=np.array([np.cos(r),np.sin(r)]); cv2.line(o,tuple(np.int32(cc+v*11)),tuple(np.int32(cc+v*14)),(22,14,18),1,16)
cv2.line(o,cc,(cc[0]+8,cc[1]-9),(40,40,210),2,16); cv2.circle(o,cc,2,(22,14,18),-1,16)
cv2.imwrite('crew.png',o)
cv2.imwrite('/tmp/z.jpg',cv2.resize(o[540:1010,900:1500],None,fx=2,fy=2,interpolation=3))
p=cv2.imread('pilot.webp'); M=np.zeros(p.shape[:2],np.uint8); cv2.fillPoly(M,[np.int32([[478,664],[620,700],[615,775],[560,768],[510,752]])],255); hsv=p.max(2); 
sk=np.median(p[690:760,640:700].reshape(-1,3),0); a=cv2.GaussianBlur(M,(0,0),2).astype(np.float32)[...,None]/255; p=(p*(1-a)+sk*a).astype(np.uint8); cv2.imwrite('pilot.png',p); cv2.imwrite('/tmp/z2.jpg',p[560:960,380:1100])
