import cv2,numpy as np,onnxruntime as ort,os,sys
M=os.path.expanduser('~/vt/manga/'); s=None
def isnet(im):
    global s
    if s is None: s=ort.InferenceSession(M+'m/isnet.onnx',providers=['CPUExecutionProvider'])
    h,w=im.shape[:2]; S=max(h,w); c=np.full((S,S,3),255,np.uint8); oy,ox=(S-h)//2,(S-w)//2; c[oy:oy+h,ox:ox+w]=im
    x=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255-.5
    m=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0]; m=(m-m.min())/(m.max()-m.min())
    return cv2.resize(m,(S,S),interpolation=cv2.INTER_CUBIC)[oy:oy+h,ox:ox+w]
if __name__=='__main__':
    J={'knightB':('reveal_2x',(400,2050,1060,2990)),'knightS':('fire_2x',(1680,600,3072,2048)),'headA':('fire_2x',(60,0,1330,1330)),'headB':('fire_2x',(1430,0,2560,1060)),'claw':('fire_2x',(840,1540,1520,1880)),'dragon':('reveal_2x',(0,0,1728,2060)),'chestS':('hill_2x',(700,480,1040,740))}
    tiles=[]
    for k,(f,(a,b,c,d)) in J.items():
        im=cv2.imread(M+f'art/{f}.png')[b:d,a:c]; m=isnet(im); np.save(M+f'art/{k}_m.npy',m.astype(np.float16)); cv2.imwrite(M+f'art/{k}.png',im)
        v=(im*m[...,None]+np.array([200,120,40])*(1-m[...,None])).clip(0,255).astype(np.uint8); r=560/max(v.shape[:2]); v=cv2.resize(v,None,fx=r,fy=r,interpolation=cv2.INTER_AREA); t=np.zeros((560,560,3),np.uint8); t[:v.shape[0],:v.shape[1]]=v; tiles.append(t)
    tiles.append(np.zeros_like(tiles[0])); cv2.imwrite(M+'chk.png',cv2.vconcat([cv2.hconcat(tiles[:4]),cv2.hconcat(tiles[4:])]))
