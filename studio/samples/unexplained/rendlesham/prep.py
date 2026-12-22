import cv2,numpy as np
R='/tmp/claude-tool-results/dbdc1576-8a27-54c8-8574-293320f3a5c4/mcp-remote-browser-blob-'; O='/root/vt/doc2/src/'
def L(s): 
    import glob; g=glob.glob(R+s+'*'); assert g,s; return cv2.imread(g[0])
def trim(im,t=22):
    g=im.max(2); c=np.where((g>t).mean(0)>.25)[0]; r=np.where((g>t).mean(1)>.25)[0]; return im[r[0]+2:r[-1]-1,c[0]+2:c[-1]-1]
def two(a,b): a,b=L(a),L(b); h=min(a.shape[0],b.shape[0]); return trim(np.hstack([a[:h],b[:h]]))
S=dict(gate=two('1797948451049-iypoxn','1797948451050-2bw2vn'),light=two('1797948451050-d69jxl','1797948451050-1pl65a'),a10=two('1797948451050-7s74fi','1797948451050-aw0awg'),rec=two('1797948454863-3abxq1','1797948454864-pkn4jj'),track=two('1797948454864-vycu2d','1797948454864-dfrilx'),heli=two('1797948454864-7c14le','1797948454864-g63ck0'),sculpt=two('1797948460062-36dfkf','1797948460062-wwybem'),land=L('1797948460063-s4xoog'),gone=trim(L('1797948460063-wlntg6')),aerial=trim(L('1797948429022-9g6elk')),dism=trim(L('1797948429022-7gyt1m')),scope=trim(L('1797948429023-8t49ev')),winter=trim(L('1797948421647-7apwa5')),path=trim(L('1797948421648-8xf2ka')))
# the memo: two full-size captures, 440 css px apart at 1.83x
a,b=L('1797948399850-7xi6s3'),L('1797948421647-j5lr5t'); dy=round(440*1320/720); t=a[-60:,150:1150]; r=cv2.matchTemplate(b[:300,150:1150],t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r); print('memo join',v,p); m=np.vstack([a[:-60],b[p[1]:]]); m=m[8:,28:1296]; pad=np.full((90,m.shape[1],3),252,np.uint8); S['memo']=np.vstack([m,pad])
for k,v in S.items(): cv2.imwrite(O+k+'.png',v); print(k,v.shape[:2],end='; ')
