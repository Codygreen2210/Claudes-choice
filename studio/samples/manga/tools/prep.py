import cv2,numpy as np,os,sys,onnxruntime as ort
sys.path.insert(0,'/root/vt/manga/tools'); M='/root/vt/manga/'; from cut import isnet
os.makedirs(M+'lay',exist_ok=True); up=None
def x4(im):
    global up
    if up is None: up=ort.InferenceSession(M+'m/up6b.onnx',providers=['CPUExecutionProvider'])
    r=up.run(None,{'x':(np.pad(im,((12,12),(12,12),(0,0)),'reflect')[:,:,::-1]/255.).astype(np.float32).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[48:-48,48:-48]
    return (np.clip(r,0,1)*255).astype(np.uint8)[:,:,::-1].copy()
F=cv2.imread(M+'art/fire_2x.png'); R=cv2.imread(M+'art/reveal_2x.png'); H=cv2.imread(M+'art/hill_2x.png'); E=cv2.imread(M+'art/eyeB_2x.png')
def solid(m,thr=.45,keep=1,close=9):
    b=(m>thr).astype(np.uint8); b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((close,close),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(b); o=np.argsort(-s[1:,4])[:keep]+1; b=np.isin(l,o).astype(np.uint8)
    c,h=cv2.findContours(b,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); z=np.zeros_like(b)
    for i,k in enumerate(c):
        if h[0][i][3]<0: cv2.drawContours(z,c,i,1,-1)
    return z
def save(n,im,m,holes=None):
    a=cv2.GaussianBlur(cv2.erode(m*255,np.ones((3,3),np.uint8)),(0,0),.9); cv2.imwrite(M+f'lay/{n}.png',np.dstack([im,a])); print(n,im.shape)
def grab(n,src,box,excl=(),thr=.45,keep=1,close=9):
    a,b,c,d=box; im=src[b:d,a:c].copy(); m=isnet(im).astype(np.float32)
    for p in excl: cv2.fillPoly(m,[np.int32(p)],0)
    s=solid(m,thr,keep,close); save(n,im,s); return im,s
grab('knightB',R,(400,2050,1130,3010),[[(0,560),(150,560),(150,960),(0,960)]],.42)
grab('knightS',F,(1680,600,3072,2048),thr=.40)
grab('headA',F,(60,0,1400,1330),[[(300,1330),(1400,800),(1400,1330)],[(1315,0),(1400,0),(1400,1330),(1315,1330)]],.45)
grab('headB',F,(1420,0,2560,1060),[[(0,0),(170,0),(170,250),(120,420),(0,420)],[(600,760),(760,740),(1140,700),(1140,1060),(500,1060),(500,860)]],.45)
grab('claw',F,(840,1540,1440,1880),[[(330,340),(330,250),(440,200),(600,240),(600,340)]],.45)
im,s=grab('dragon',R,(0,0,1728,2060),[[(0,1300),(120,1300),(180,2060),(0,2060)],[(1560,1500),(1728,1500),(1728,2060),(1500,2060)]],.40,1,13)
# horn that gets cut off (viewer's right) = its own layer
hm=np.zeros(s.shape,np.uint8); cv2.fillPoly(hm,[np.int32([(1040,560),(1180,640),(1250,120),(1060,120)])],1); print('horn px',(hm&s).sum())
save('horn',im,s&hm); save('dragon1',im,s&(1-hm))
# clean backdrop behind the big dragon panel: knight painted out
k=np.zeros(R.shape[:2],np.uint8); kb=cv2.imread(M+'lay/knightB.png',-1)[...,3]; k[2050:3010,400:1130]=(kb>20)*255; k=cv2.dilate(k,np.ones((17,17),np.uint8)); cv2.imwrite(M+'lay/revealbg.png',cv2.inpaint(R,k,9,cv2.INPAINT_TELEA))
# eye: second pass of sharpening on the dragon's own eye, then a slit pupil iris
c=F[557:727,886:1186]; e=x4(c); e=cv2.resize(e,(1200,680)); hsv=cv2.cvtColor(e,cv2.COLOR_BGR2HSV); red=((hsv[...,1]>120)&(hsv[...,2]>70)&((hsv[...,0]<12)|(hsv[...,0]>168))).astype(np.uint8); red=cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8)); n,l,st,ct=cv2.connectedComponentsWithStats(red); i=1+np.argmax(st[1:,4]); eye=(l==i).astype(np.uint8); eye=solid(eye.astype(float),.5,1,31); print('eye',st[i],ct[i]); cv2.imwrite(M+'lay/eyeskin.png',e); cv2.imwrite(M+'lay/eyemask.png',eye*255)
ir=E[410:1250,1230:2090]; cv2.imwrite(M+'lay/iris.png',ir)
# close crops, sharpened again
for n,(a,b,w,h) in dict(chestC=(690,490,360,250),swordsC=(440,1150,420,270)).items(): cv2.imwrite(M+f'lay/{n}.png',x4(H[b:b+h,a:a+w])); print(n)
# depth maps for the 2.5D warp
d=ort.InferenceSession(M+'m/depth.onnx',providers=['CPUExecutionProvider']); print([ (i.name,i.shape) for i in d.get_inputs()])
def depth(im):
    x=cv2.resize(im,(518,518),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]; z=np.squeeze(d.run(None,{d.get_inputs()[0].name:x})[0]); z=(z-z.min())/(z.max()-z.min()); return cv2.GaussianBlur(cv2.resize(z,(im.shape[1]//4,im.shape[0]//4)),(0,0),6)
t=[]
for n,i in dict(hill=H,revealbg=cv2.imread(M+'lay/revealbg.png'),headA=F[0:1330,60:1400],headB=F[0:1060,1420:2560]).items(): z=depth(i); np.save(M+f'lay/{n}_d.npy',z.astype(np.float32)); t.append(cv2.resize((z*255).astype(np.uint8),(300,520)))
cv2.imwrite(M+'chkd.png',cv2.hconcat(t))
o=[]
for n in 'knightB knightS headA headB claw dragon1 horn'.split():
    i=cv2.imread(M+f'lay/{n}.png',-1); r=480/max(i.shape[:2]); i=cv2.resize(i,None,fx=r,fy=r,interpolation=cv2.INTER_AREA); a=i[...,3:]/255.; z=np.full((480,480,3),(200,120,40),np.uint8); z[:i.shape[0],:i.shape[1]]=i[...,:3]*a+z[:i.shape[0],:i.shape[1]]*(1-a); o.append(z)
o.append(cv2.resize(cv2.imread(M+'lay/eyeskin.png'),(480,480))); cv2.imwrite(M+'chk.png',cv2.vconcat([cv2.hconcat(o[:4]),cv2.hconcat(o[4:])]))
