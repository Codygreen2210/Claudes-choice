# case file -> clean pieces: stitch tiles, crop, name
import cv2,numpy as np,glob
D='/tmp/claude-tool-results/dbdc1576-8a27-54c8-8574-293320f3a5c4/'; O='/root/vt/doc/src/'
I=lambda k:cv2.imread(glob.glob(D+f'*{k}.jpg')[0])
def tiles(L,s):   # L: [(key,(x0,y0,x1,y1))]
    X=min(r[0] for _,r in L);Y=min(r[1] for _,r in L);X1=max(r[2] for _,r in L);Y1=max(r[3] for _,r in L); c=np.zeros((round((Y1-Y)*s),round((X1-X)*s),3),np.uint8)
    for k,(a,b,p,q) in L:
        im=I(k); w,h=round((p-a)*s),round((q-b)*s); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_CUBIC); y,x=round((b-Y)*s),round((a-X)*s); c[y:y+h,x:x+w]=im[:c.shape[0]-y,:c.shape[1]-x]
    return c
S={}
S['card']=tiles([('y6g83q' if 0 else 'ce3e6c94',(0,0,1,1))],1) if 0 else tiles([('2501ba8d',(320,100,960,520)),('9dc962c2',(960,100,1600,520)),('cc679705',(320,520,960,940)),('f705c85e',(960,520,1600,940))],2.11)
S['map']=tiles([('c3d8c0f3',(580,60,1330,530)),('2eb8ae46',(580,516,1330,986))],1.85)
S['legs']=tiles([('1d8ba190',(360,60,960,520)),('c4aa98ae',(960,60,1560,520)),('ce288f2e',(360,520,960,980)),('2fbe4410',(960,520,1560,980))],2.09)
S['sketch2']=tiles([('472b2448',(388,62,1518,520)),('8079b290',(388,520,1518,978))],1.385)
S['sketch1']=tiles([('1131c0da',(382,62,1524,520)),('04c62343',(382,520,1524,978))],1.37)
for n,a,b in(('site_car','279aa5be','46e62db2'),('site_nums','49545df5','544c6db1'),('bush','943c39bf','46b5d144')): S[n]=tiles([(a,(260,55,960,985)),(b,(950,55,1650,985))],1.36)
S['imprint']=tiles([('9ca76a65',(620,130,1120,935)),('08857bba',(1110,130,1610,935))],1.73)
for n,k in dict(zamora='ffb1e730',chavez='d468c1a5',chavez_site='1829a61a',three='87c21fad',socorro_arrow='8e6d0012',arms='00ad4bfe',crouch='1c3c5969',hand='dab34adc',joshua='dafad8ab',zam_rocks='638306b1',notes='1f386eaa',car='40cd54ef',door='18bba984',door2='6f640311',boys='ba3f9f9e',stmt1='0635539f',stmt2='becf1b2c',stmt3='5ef55a21',stmt4='a3dcf0f8',stmt5='c0eab43a',stmt6='4e0c0267',hynek_devil='a61b40a1',hynek_honest='02eb1e25',hynek1='eb83c9c7',fbi1='4ca4af97',fbi2='98afcc61',filecover='10b91bd1',fbi_env='0beec6e4',surveyor='d2d81f97',colgate='7ba9bd7a',tech='f711ce2a',court='b58c3e6d',postcard='a4778929',nike='70be7d5a',staff='0a85da7d',bluebook='2bce8d34',soilA='54846de8',soilB='734a60a7',hynek5='1e9caaba',hynek2='9f361b27',burns='96ac9c31').items(): S[n]=I(k)
def cr(n,x0,y0,x1,y1): S[n]=S[n][y0:y1,x0:x1]
cr('zamora',104,190,868,1268); cr('chavez',112,140,876,1212); cr('chavez_site',72,176,926,1216); cr('three',48,20,938,1218); cr('arms',30,18,1236,940); cr('crouch',94,170,1130,950); cr('hand',82,136,916,1206); cr('joshua',24,22,1236,930); cr('zam_rocks',26,20,1250,930); cr('notes',16,20,1252,948); cr('car',34,18,1259,948); cr('door',58,100,1174,944); cr('door2',66,90,1186,934); cr('boys',44,60,1250,930); cr('socorro_arrow',16,24,1250,936)
cr('surveyor',454,51,1074,739); cr('colgate',503,312,999,704); cr('tech',174,8,1353,781); cr('court',238,0,1289,788); cr('postcard',168,20,1359,770); cr('nike',427,0,1101,788); cr('staff',651,310,876,480); b=S['bluebook']; S['bbcover']=b[10:782,82:680].copy(); S['bbconc']=b[343:757,708:1462].copy(); del S['bluebook']
A=S.pop('soilA')[479:777,544:1199]; B=S.pop('soilB')[114:767,544:1199]; 
# soil: find overlap
t=B[30:110]; r=cv2.matchTemplate(A,t,cv2.TM_CCOEFF_NORMED); _,v,_,(x,y)=cv2.minMaxLoc(r); print('soil',v,x,y); S['soil']=np.vstack([A[:y],B[30:]])
cr('fbi_env',220,48,1297,782); cr('fbi1',26,18,968,1210)
h5=S.pop('hynek5'); S['hynek5']=h5
for n in S: cv2.imwrite(O+n+'.png',S[n])
print({n:S[n].shape[:2] for n in S})
# contact sheet
T=[]
for n in S:
    im=S[n]; k=min(300/im.shape[1],210/im.shape[0]); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); c=np.full((240,310,3),40,np.uint8); c[:im.shape[0],:im.shape[1]]=im; cv2.putText(c,n,(5,232),0,.6,(0,255,255),1,16); T.append(c)
while len(T)%7: T.append(T[0]*0)
cv2.imwrite('/root/vt/doc/out/sheet.jpg',np.vstack([np.hstack(T[i:i+7]) for i in range(0,len(T),7)]))
