# 4x line-art upscale in tiles (saved once): python3 up4.py in.png x0 y0 x1 y1 out.png
import cv2,numpy as np,onnxruntime as ort,sys,time
def up(im,T=192,P=12):
    o_=ort.SessionOptions(); o_.intra_op_num_threads=2; s=ort.InferenceSession('/root/vt/manga/m/up6b.onnx',o_); h,w=im.shape[:2]; q=cv2.copyMakeBorder(im,P,P+T,P,P+T,cv2.BORDER_REFLECT); out=np.zeros((h*4+4*T,w*4+4*T,3),np.uint8)
    for y in range(0,h,T):
        for x in range(0,w,T):
            t=q[y:y+T+2*P,x:x+T+2*P][:,:,::-1].astype(np.float32)/255; r=s.run(None,{'x':t.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[:,:,::-1]; r=(np.clip(r,0,1)*255+.5).astype(np.uint8)[4*P:4*P+4*T,4*P:4*P+4*T]; out[y*4:y*4+4*T,x*4:x*4+4*T]=r
    return out[:h*4,:w*4]
if __name__=='__main__':
    a=sys.argv; im=cv2.imread(a[1]); x0,y0,x1,y1=map(int,a[2:6]); t=time.time(); cv2.imwrite(a[6],up(im[y0:y1,x0:x1])); print(round(time.time()-t),'s')
