# farmland from the air (3.2 km square, tiles by mirroring) and grass for the landing
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as G,distance_transform_edt as ED
N=4096; m=3200/N; r=np.random.default_rng(11); O='/home/claude/claudes-choice/studio/samples/web/para3d/tex/'
def noise(s,seed): q=G(np.random.default_rng(seed).normal(size=(N//4,N//4)),s/4,mode='reflect'); q/=q.std(); return np.array(Image.fromarray(q.astype(np.float32)).resize((N,N),3))
rect=[]
def split(x0,y0,x1,y1,d):
    w,h=x1-x0,y1-y0
    if d==0 or (max(w,h)*m<330 and r.random()<.55) or min(w,h)*m<110: rect.append((x0,y0,x1,y1)); return
    if w>h*(.8+.5*r.random()): c=x0+w*r.uniform(.35,.65); split(x0,y0,c,y1,d-1); split(c,y0,x1,y1,d-1)
    else: c=y0+h*r.uniform(.35,.65); split(x0,y0,x1,c,d-1); split(x0,c,x1,y1,d-1)
split(0,0,N,N,8); print(len(rect),'fields')
pal=np.array([[98,124,58],[120,142,66],[84,110,52],[146,150,82],[176,160,98],[158,132,86],[132,112,78],[108,136,72],[70,98,46],[190,174,112]])/255.
im=np.zeros((N,N,3),np.float32); yy,xx=np.mgrid[:N,:N].astype(np.float32); wob=noise(30,5)*3.; wob2=noise(30,6)*3.; wd=np.zeros((N,N),bool); hed=np.zeros((N,N),np.float32); n1,n2,n3=noise(60,1),noise(8,2),noise(2.4,3)
for x0,y0,x1,y1 in rect:
    a,b,c,d=int(x0),int(y0),int(x1),int(y1); s=np.s_[b:d,a:c]; p=pal[r.integers(len(pal))]*r.uniform(.9,1.08); an=r.choice([0,np.pi/2,r.uniform(-.2,.2)]); per=r.uniform(3.2,7)/m*2; st=np.sin((xx[s]*np.cos(an)+yy[s]*np.sin(an))*2*np.pi/per); k=1+.045*st+.06*n1[s]+.035*n2[s]
    im[s]=p*k[...,None]
    if r.random()<.13: wd[s]=True
    e=np.minimum(np.minimum(xx[s]-a,c-xx[s]),np.minimum(yy[s]-b,d-yy[s]))+wob[s]*.6; hed[s]=np.maximum(hed[s],(e<(5 if r.random()<.6 else 1.5)/m)*1.)
# woods and tree lines: crowns lit from one side with a shadow on the other
wd=(G((wd*1.).astype(np.float32),10)+.12*n1>.5)|((hed>0)&(n2+.7*n1>-.1))
pts=np.argwhere(wd&(r.random((N,N))<.030)); H=np.zeros((N,N),np.float32); print('trees',len(pts)); R0=r.uniform(3.2,6.2,len(pts))/m
for (y,x),q in zip(pts,R0):
    R=int(q)+1; y0,y1,x0,x1=max(0,y-R),min(N,y+R+1),max(0,x-R),min(N,x+R+1); d2=(yy[y0:y1,x0:x1]-y)**2+(xx[y0:y1,x0:x1]-x)**2; h=np.sqrt(np.maximum(0,1-d2/q**2))*q*1.1+q*.8*(d2<q*q); H[y0:y1,x0:x1]=np.maximum(H[y0:y1,x0:x1],h)
sh=np.zeros_like(H)
for k in range(1,15): sh=np.maximum(sh,np.roll(np.roll(H,k,0),int(k*.6),1)-k*1.15)
gx=np.gradient(G(H,.8),axis=1); gy=np.gradient(G(H,.8),axis=0); lit=np.clip(.62-.55*(gy*.8+gx*.5),.25,1.25); tr=H>.3; green=np.array([62,92,38])/255.*(1+.22*n3[...,None])*(1+.1*n1[...,None]); im=np.where(tr[...,None],green*lit[...,None]*1.15,im*np.where(sh>.4,.50,1.)[...,None])
im=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
def road(p,w,c):
    d.line([tuple(q) for q in p],fill=tuple(int(v*.72) for v in c),width=int(w*1.9/m)+1,joint='curve'); d.line([tuple(q) for q in p],fill=c,width=max(2,int(w/m)),joint='curve')
for k in range(3):
    y=r.uniform(.15,.85)*N; P=[(x,y+90*np.sin(x/700+k*2)) for x in np.linspace(-10,N+10,60)]; road(P,7,(150,146,138))
    x0=r.uniform(.15,.85)*N; P=[(x0+70*np.sin(y_/600+k),y_) for y_ in np.linspace(-10,N+10,60)]; road(P,5,(186,170,138))
for k in range(46):
    x,y=r.uniform(.03,.97,2)*N; w,h=r.uniform(9,17)/m,r.uniform(7,11)/m; d.rectangle((x+4,y+5,x+w+6,y+h+7),fill=(52,60,40)); c=[(176,72,54),(222,222,216),(120,116,112),(158,86,60)][r.integers(4)]; d.rectangle((x,y,x+w,y+h/2),fill=c); d.rectangle((x,y+h/2,x+w,y+h),fill=tuple(int(v*.74) for v in c))
im=im.filter(ImageFilter.GaussianBlur(.6)); im.save(O+'farm.jpg',quality=88); im.resize((900,900)).save('/root/vt/para/w/farm.png')
for a in('diff','nor_gl'): Image.open(f'/root/vt/assets/leafy_grass/leafy_grass_{a}_2k.jpg').convert('RGB').resize((1024,1024),3).save(O+f'grass_{a}.jpg',quality=86)
