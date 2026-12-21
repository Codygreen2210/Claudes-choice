# turn a grey 3D render into an ink drawing: solid blacks, hatching in the mid tones, clean outlines, one red
import cv2,numpy as np
RED=np.array([22,0,222],np.float32)
def ink(im,blk=.16,wht=.46,pitch=7,line=1.0,ang=.9):
    im=im.astype(np.float32)/255; a=im[...,3]; c=im[...,:3]; h,w=a.shape; red=np.clip((c[...,2]-np.maximum(c[...,0],c[...,1])-.22*a)*8,0,1)
    red=np.where((c[...,2]>.02)&(np.maximum(c[...,0],c[...,1])<c[...,2]*.45),1.,red).astype(np.float32); red=cv2.GaussianBlur(red,(0,0),.8)
    L=np.where(red>.5,c[...,2]*.62,c.max(2)); y,x=np.mgrid[0:h,0:w].astype(np.float32)
    def hat(L,ang,b,t): s=np.abs(((x*np.cos(ang)+y*np.sin(ang)+1.5*np.sin(y/23)+1.2*np.sin(x/31))/pitch)%1-.5)*2; k=np.clip((L-b)/(t-b),0,1); return np.clip((s-(1-k)*1.02+.02)*pitch*.55+.5,0,1)
    t=np.where(L<blk,0,np.where(L>wht,1,hat(L,ang,blk,wht)))
    g=cv2.GaussianBlur(L,(0,0),1.1)-.97*cv2.GaussianBlur(L,(0,0),2.4); t=np.minimum(t,np.clip(1+(g-.004)*60*line,0,1))
    al=cv2.erode(a,np.ones((3,3))); edge=np.clip((a-al)*2,0,1); t=t*(1-edge)
    dark=np.clip(t*.62+.38,0,1)[...,None]; out=np.where(red[...,None]>.5,RED*np.where(dark<.6,.42,1.0),t[...,None]*255)
    return np.dstack([out,a*255]).clip(0,255).astype(np.uint8)
