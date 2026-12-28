import cv2,numpy as np,onnxruntime as ort; R='/root/vt/doc7/raw/'; S='/root/vt/doc7/src/'
rd=lambda n:cv2.imread(R+n)
def inner(im,thr=40,frac=.6):       # tight box of the picture inside a dark page
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); m=np.abs(g.astype(int)-13)>4; c=np.where(m.mean(0)>.18)[0]; r=np.where(m[:,c[0]:c[-1]].mean(1)>frac)[0]; return im[r[0]:r[-1]+1,c[0]:c[-1]+1]
O={}
for n,b in dict(back=(66,82,1036,726),console=(56,50,1036,692),plane=(58,54,1034,690),radios=(60,50,1032,690),wide=(60,52,1032,690)).items(): O[n]=rd(f's_{n}.png')[b[1]:b[3],b[0]:b[2]]
O['tower']=rd('s_tower.png')[24:960,60:842]
for n in('center43','center55','scope48','f94'): O[n]=inner(rd(f's_{n}.png'))[3:-3,3:-3]
O['wh']=rd('s_wh.png')[60:880,50:1050]; O['cap']=rd('s_cap.png')[252:636,390:700]
O['capn']=rd('s_capn.png')[3:927,2:1282]; O['desk']=rd('truman_desk.jpg')
t=[[rd(f's_h{r}{c}.png')[3:927,2:1282].astype(np.float32) for c in range(3)] for r in(0,1)]
O['dc']=np.vstack([np.hstack(r) for r in t]).astype(np.uint8)
for n,i in O.items(): print(n,i.shape); cv2.imwrite(S+n+'.png',i)

d=ort.InferenceSession('/root/vt/manga/m/depth.onnx',providers=['CPUExecutionProvider']); T=[]
for n in 'back console plane radios wide tower center43 center55 scope48 f94 wh desk capn'.split():
    im=O[n]; x=cv2.resize(im,(518,518),interpolation=3)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]; z=np.squeeze(d.run(None,{d.get_inputs()[0].name:x})[0]); z=(z-z.min())/(z.max()-z.min()); z=cv2.GaussianBlur(cv2.resize(z,(im.shape[1]//4,im.shape[0]//4)),(0,0),3); np.save(S+n+'_d.npy',z.astype(np.float32)); a=cv2.resize(im,(320,240),interpolation=3); T.append(np.vstack([a,cv2.applyColorMap(cv2.resize((z*255).astype(np.uint8),(320,240)),2)]))
while len(T)%5: T.append(T[0]*0)
cv2.imwrite('/tmp/s.jpg',np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)])); cv2.imwrite('/tmp/dc.jpg',cv2.resize(O['dc'],(1920,924),interpolation=3))
