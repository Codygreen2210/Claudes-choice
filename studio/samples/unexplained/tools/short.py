import os,sys; os.environ['VT_SIZE']='1080x1920'; sys.path.insert(0,'/root/vt/doc/tools')
import eng,film,json,math,subprocess,cv2,numpy as np
from eng import *; from eng import _sk
WJ=json.load(open(B+'voS/words.json')); TOTAL=film.TOTAL=WJ['total']; WD=WJ['words']; SH=film.SH; SH.clear()
def credit(f,s,a=1.):
    if not s: return
    s=s.replace(' / National Archives',''); w=int(mask(s.upper(),'condl',24,1.2)[1][-1]); r=f[196:240,40:64+w]; r[:]=cv2.convertScaleAbs(r,alpha=.34); text(f,s.upper(),52,227,24,'condl',(196,206,210),.85*a,track=1.2)
film.credit=eng.credit=credit
Y,X=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4; _L=cv2.resize(np.clip(1.16-.74*np.sqrt(((X-520)/1000)**2+((Y-820)/1300)**2)**1.7,.2,1.1),(W,H)); eng.lamp=lambda:_L
def lab(f): text(f,'DRAWN FROM HIS STATEMENT',52,227,24,'condl',(40,42,48),.9,'l',1.2,False)
film.sklabel=lab
AFS='U.S. Air Force, Project Blue Book'; film.AF=AFS
def sketch(a,b,s,off,sp=1.,foc=None,z=(1.0,1.0),dy=.5,extra=None):
    """tall crop of a drawn shot. foc: key in the shot's info to keep in the middle, or a fixed x 0..1"""
    def fn(u,t,T):
        q=off+t*sp; im=sk(s,q); h,w=im.shape[:2]; J=_sk.get(s)
        zz=1920/1080*lerp(*z,ss(0,1,u)); 
        if isinstance(foc,str) and J: i=min(J['n']-1,int(q*J['fps'])); I=J['info']; e0=I[str(max(0,i-1))][foc]; e1=I[str(i)][foc]; cx=(e0[0]+e1[0])/2*w; cy=(1-(e0[1]+e1[1])/2)*h+(.5-dy)*h
        else: cx=(foc(t) if callable(foc) else foc if foc is not None else .5)*w; cy=dy*h
        hx,hy=W/2/zz,H/2/zz; cx=np.clip(cx,hx,w-hx); cy=np.clip(cy,hy,h-hy) if zz*h>H else h/2
        f=cv2.warpAffine(im,np.float32([[zz,0,W/2-zz*cx],[0,zz,H/2-zz*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        lab(f); return f
    SH.append((a,b,fn))
full,desk_,doc=film.full,film.desk_,film.doc
def stamp(f,t,T): typed(f,'APRIL 24, 1964',52,330,64,T,.15,30,box=True)
def dusk(f,t,T): return None
# --- run / roar / file
sketch(0,1.45,'rise',.2,1.25,'egg',(1.0,1.06),.62,stamp)
sketch(1.45,2.85,'run',.15,1.0,.62)
sketch(2.85,4.8,'rise',2.6,1.0,'egg',(1.12,1.2),.60)
desk_(4.8,7.3,lambda u,t:[dict(im=printed(photo('zamora',u,(.5,.5,1.02),(.5,.45,1.10),18,764,1078),800),x=-30,y=-330,w=740,r=-2.2,t0=0,frm=(-500,200)),dict(im=card((('OFFICER',44,(70,66,150)),('LONNIE ZAMORA',86),('Socorro, New Mexico',50)),900,440),x=70,y=235,w=800,r=2,t0=.5,frm=(600,200),clip=.86)],((0,0,1.0,-.5),(0,0,1.07,.5)),None,AFS)
sketch(7.3,11.1,'chase',3.7,1.0,lambda t:lerp(.52,.80,ss(1.35,2.1,t)))
doc(11.1,13.7,'map',1150,[(11.1,(1180,240,1.5)),(12.4,(1230,120,2.0)),(13.7,(1230,130,2.15))],[('h',1028,14,1340,30,11.7),('h',1028,43,1290,30,11.95),('o',1318,132,62,44,12.35)],'Investigator’s map, Project Blue Book')
sketch(13.7,16.6,'hill',3.3,1.6,.5)
sketch(16.6,21.1,'far',5.2,1.0,'egg',(1.34,1.05),.42)
full(21.1,22.8,'car',(.86,.55,1.0),(.92,.55,1.12),20,AFS)
full(22.8,24.15,'door2',(.80,.5,1.0),(.80,.5,1.12),20,AFS)
sketch(24.15,28.0,'near',.1,1.0,'egg',(1.0,1.2),.52)
doc(28.0,31.75,'sketch2',1650,[(28.0,(745,560,.95)),(30.,(755,540,1.05)),(31.7,(755,500,1.35))],[('o',560,590,60,70,28.15),('o',930,590,60,70,28.35),('o',755,470,84,58,28.95)],'Zamora’s own sketch, Project Blue Book',-1)
sketch(31.75,32.85,'roar',.0,1.0,'egg',(1.1,1.12),.55)
sketch(32.85,34.75,'run',.0,1.0,.60)
sketch(34.75,36.0,'run',2.6,1.0,.45)
sketch(36.0,38.95,'away',.8,1.55,'egg',(1.0,1.15),.52)
full(38.95,41.95,'notes',(.62,.5,1.0),(.70,.52,1.12),36,AFS)
I2=film.I2 if hasattr(film,'I2') else np.float32([[1,0,0],[0,1,0]])
def doc4(f,M,t,T):
    A=M[0]
    if A is None: return
    k=1298/1298
    for j,(x,y) in enumerate(((173,435),(125,593),(740,363),(973,515))): ring(f,A,x+30,y+24,78,64,(T-42.5-j*.22)/.3,seed=j+2,th=8)
PN=printed(src('site_nums_c'),1298)
desk_(41.95,44.3,[dict(im=PN,x=0,y=-60,w=1030,r=-1.2,t0=.0,frm=(0,500))],((0,-30,1.0,0),(0,-30,1.05,0)),doc4,AFS)
full(44.3,46.05,'bush_c',(.45,.3,1.0),(.5,.42,1.15),20,AFS)
RS=card((('AIR FORCE CHECK',54,(70,66,150)),),980,640,37)
def chk(f,M,t,T):
    A=M[1]
    if A is None: return
    for i,(a,b,ta,tb) in enumerate((('DIRT','nothing strange',46.8,47.4),('RADIATION','normal',47.9,48.5),('MOON LANDER','can’t place it',49.6,50.9))):
        if T>ta: p=at(A,56,220+i*138); text(f,a,p[0],p[1],50,'type',INK,shadow=False)
        if T>tb: p=at(A,440,220+i*138); text(f,b.upper(),p[0],p[1],int(50*(1+.5*(1-out((T-tb)/.18)))),'mark',(40,36,190),shadow=False)
desk_(46.05,51.4,[dict(im=film.pr('surveyor',620),x=150,y=-560,w=560,r=4,t0=3.4,frm=(500,-300)),dict(im=RS,x=0,y=60,w=1010,r=-1.4,t0=.05,frm=(-700,0),clip=.88)],((0,-20,1.0,0),(0,-20,1.03,0)),chk,'U.S. Air Force lab and case files / Surveyor: NASA')
doc(51.4,TOTAL+.1,'card',1700,[(51.4,(1500,900,.66)),(53.6,(2030,300,1.25)),(54.6,(2090,360,1.7)),(55.8,(2090,480,1.75)),(56.8,(2080,600,1.75)),(57.8,(2110,760,1.95)),(60.2,(2110,770,2.3))],[('o',2160,310,250,72,54.45),('o',2170,455,260,76,55.85),('o',2075,790,215,42,57.7)],'Project Blue Book record card',.3)
# --- captions: a few words at a time, typed on tape
CAP=[]; cur=[]
for w in WD:
    if cur and (w[3]!=cur[-1][3] or w[1]-cur[-1][2]>.28 or len(' '.join(x[0] for x in cur+[w]))>21 or cur[-1][0][-1] in '.,?!'): CAP.append(cur); cur=[]
    cur.append(w)
CAP.append(cur)
def cap(f,T):
    for j,c in enumerate(CAP):
        e=CAP[j+1][0][1]-.02 if j+1<len(CAP) else c[-1][2]+.9
        if c[0][1]-.04<=T<min(e,c[-1][2]+.6):
            s=' '.join(x[0] for x in c).upper(); sz=88; k=1+.10*(1-out((T-c[0][1]+.04)/.12)); m,xs=mask(s,'cond',sz,1); w=xs[-1]; y=1440; x0=(W-w)/2
            r=f[y-96:y+30,max(0,int(x0-26)):min(W,int(x0+w+26))]; r[:]=cv2.convertScaleAbs(r,alpha=.16); r+=np.uint8(8)
            i=0; x=x0
            for q in c: txt=q[0].upper(); on=T>=q[1]-.03; text(f,txt,x0+xs[i],y,sz,'cond',(238,246,250) if on else (128,136,140),1,'l',1,False); i+=len(txt)+1
            return
def frame(i):
    T=i/30
    for a,b,fn in SH:
        if a<=T<b: break
    f=fn(min(1,(T-a)/(b-a)),T-a,T); f=grade(f,i); cap(f,T)
    if T>58.95:
        k=1+.4*(1-out((T-58.95)/.16)); w=int(478*k); h=int(74*k); y=1210; cv2.rectangle(f,(W//2-w,y-h),(W//2+w,y+h),(38,34,190),-1); text(f,'STILL UNEXPLAINED',W/2,y+int(41*k),int(112*k),'cond',(240,246,250),1,'c',2,False)
    return f
film.frame=frame
for (a,b,_),(c,d,_) in zip(SH,SH[1:]): assert abs(b-c)<1e-6,(b,c)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        R=[]
        for T in [float(x) for x in sys.argv[3].split(',')]: R.append(cv2.putText(cv2.resize(frame(int(T*30)),(324,576),interpolation=3),f'{T:.1f}',(8,24),0,.7,(0,255,255),2))
        while len(R)%6: R.append(R[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+6]) for i in range(0,len(R),6)]),[1,88])
    elif sys.argv[1]=='one': cv2.imwrite(sys.argv[3],frame(int(float(sys.argv[2])*30)),[1,92])
    else: film.render(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
