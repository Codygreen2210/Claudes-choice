import cv2,glob,numpy as np
R='/tmp/claude-tool-results/dbdc1576-8a27-54c8-8574-293320f3a5c4/'; O='/root/vt/doc4/src/'
def L(s):
    g=glob.glob(R+'*'+s+'*'); assert g,s; return cv2.imread(g[0])
J=lambda a,b:np.hstack([L(a),L(b)])
P={'hog':J('vil1hs','u7um7d'),'boat':J('29l2b2','p5op5w'),'path':J('e77scc','8f24u8'),'camp':J('a1g57p','os8o5s'),
 'tower':J('ajjugk','v2o8mm'),'cypress':J('zjzhx8','9d45us'),'reel':L('15u4zv'),
 'sign':L('et2awb')[:,242:1286],'museum':L('bey2d0')[:,240:1287],'m9':L('jjtxpx')[2:,393:1134],
 'gator':L('2yd707')[:,174:1353],'knees':L('sfkaid')[82:,242:1265],'sunk':L('amv37i')[:,174:1353],'bear':L('vliz7c')[120:669,348:1180]}
P['path']=P['path'][:1235,8:1740]; P['tower']=P['tower'][:,20:]
for k,v in P.items():
    if v.shape[1]<1600:
        f=1600/v.shape[1]; v=cv2.resize(v,None,fx=f,fy=f,interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(v,(0,0),1.6); v=cv2.addWeighted(v,1.5,b,-.5,0)
    cv2.imwrite(O+k+'.png',v); print(k,v.shape)
th=[cv2.resize(cv2.imread(O+k+'.png'),(400,280)) for k in P]; th+=[th[0]*0]*(-len(th)%5)
cv2.imwrite('/root/vt/doc4/src/_sheet.jpg',np.vstack([np.hstack(th[i:i+5]) for i in range(0,len(th),5)]))
