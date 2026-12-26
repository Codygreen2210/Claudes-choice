import cv2,numpy as np; S='/root/vt/doc6/src/'
def trim(im,th=22):
    m=np.abs(im.astype(int)-im[3,3].astype(int)).max(2)>th; ys=np.where(m.mean(1)>.25)[0]; xs=np.where(m.mean(0)>.25)[0]; return im[ys[0]+1:ys[-1],xs[0]+1:xs[-1]]
R={n:cv2.imread(S+f'raw_{n}.png') for n in 'bridge fell wreck tnt lab town aer crane owl sign'.split()}
P={n:trim(v) for n,v in R.items()}; [print(n,v.shape) for n,v in P.items()]
P['bridge']=R['bridge'][10:778,152:1370]; P['fell']=R['fell'][140:780,152:1362]; P['wreck']=R['wreck'][8:-8,8:-8]; P['tnt']=P['tnt'][8:-8,8:-8]; P['lab']=P['lab'][8:-6,82:-6]
for k,v in P.items():
    if v.shape[1]<1600: f=1600/v.shape[1]; v=cv2.resize(v,None,fx=f,fy=f,interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(v,(0,0),1.6); v=cv2.addWeighted(v,1.45,b,-.45,0)
    cv2.imwrite(S+k+'.png',v)
th=[cv2.resize(cv2.imread(S+k+'.png'),(400,280)) for k in P]; th+=[th[0]*0]*(-len(th)%4); cv2.imwrite(S+'_sheet.jpg',np.vstack([np.hstack(th[i:i+4]) for i in range(0,len(th),4)]))
