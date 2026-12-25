import cv2,glob,numpy as np
R='/tmp/claude-tool-results/dbdc1576-8a27-54c8-8574-293320f3a5c4/'; O='/root/vt/doc5/src/'
def L(s):
    g=glob.glob(R+'*'+s+'*'); assert g,s; return cv2.imread(g[0])
def J(a,b): a,b=L(a),L(b); return np.hstack([a,b])
def trim(im,th=22):          # the browser's near-black page round the picture
    m=np.abs(im.astype(int)-im[3,3].astype(int)).max(2)>th; ys=np.where(m.mean(1)>.25)[0]; xs=np.where(m.mean(0)>.25)[0]; return im[ys[0]+1:ys[-1],xs[0]+1:xs[-1]]
P={'fm':J('ytkbcq','rzytqu'),'form':J('q0nj2k','j5xd3p'),'car':J('hv6bp9','vmzryh'),'hover':J('xzktw8','9pumn8'),'court':L('h6huge'),'memo':L('xyyjfr'),'towr':trim(L('pkgt3b')),'bent':trim(L('nvm7xn')),'ward':trim(L('1xyqoa')),'meter':trim(L('0ayu28')),'hwy':trim(L('xga1jz'))}
for k,v in P.items(): print(k,v.shape)
P['ward']=P['ward'][30:-34,34:-26]
for k,v in P.items():
    if v.shape[1]<1600 and k!='memo':
        f=1600/v.shape[1]; v=cv2.resize(v,None,fx=f,fy=f,interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(v,(0,0),1.6); v=cv2.addWeighted(v,1.5,b,-.5,0)
    cv2.imwrite(O+k+'.png',v)
th=[cv2.resize(cv2.imread(O+k+'.png'),(400,280)) for k in P]; th+=[th[0]*0]*(-len(th)%4)
cv2.imwrite('/root/vt/doc5/src/_sheet.jpg',np.vstack([np.hstack(th[i:i+4]) for i in range(0,len(th),4)]))
