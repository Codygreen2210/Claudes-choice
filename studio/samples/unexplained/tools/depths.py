import cv2,numpy as np,onnxruntime as ort; S='/root/vt/doc/src/'
d=ort.InferenceSession('/root/vt/manga/m/depth.onnx',providers=['CPUExecutionProvider']); T=[]
for n in 'zamora chavez chavez_site three arms crouch joshua zam_rocks notes car door door2 boys socorro_arrow site_car site_nums hand imprint surveyor colgate tech court nike staff bush'.split():
    im=cv2.imread(S+n+'.png')
    if n in('site_car','site_nums','bush'): im=im[{'site_car':126,'site_nums':300,'bush':84}[n]:{'site_car':1180,'site_nums':1146,'bush':1174}[n],{'site_car':500,'site_nums':510,'bush':512}[n]:1808]; cv2.imwrite(S+n+'_c.png',im); n+='_c'
    x=cv2.resize(im,(518,518),interpolation=3)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]; z=np.squeeze(d.run(None,{d.get_inputs()[0].name:x})[0]); z=(z-z.min())/(z.max()-z.min()); z=cv2.GaussianBlur(cv2.resize(z,(im.shape[1]//4,im.shape[0]//4)),(0,0),4); np.save(S+n+'_d.npy',z.astype(np.float32)); T.append(cv2.resize((z*255).astype(np.uint8),(260,200)))
while len(T)%6: T.append(T[0]*0)
cv2.imwrite('/root/vt/doc/out/dep.jpg',np.vstack([np.hstack(T[i:i+6]) for i in range(0,len(T),6)]))
