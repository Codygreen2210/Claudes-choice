import os,sys; os.environ['VT_SIZE']='1080x1920'; sys.path.insert(0,'/root/vt/doc4/tools')
import eng,film,json,math,subprocess,cv2,numpy as np
from eng import *; from eng import _sk
WJ=json.load(open(B+'voS/words.json')); TOTAL=film.TOTAL=WJ['total']; WD=WJ['words']; SH=film.SH; SH.clear()
def credit(f,s,a=1.):
    if not s: return
    s=s.replace(' / National Archives',''); w=int(mask(s.upper(),'condl',24,1.2)[1][-1]); r=f[196:240,40:64+w]; r[:]=cv2.convertScaleAbs(r,alpha=.34); text(f,s.upper(),52,227,24,'condl',(196,206,210),.85*a,track=1.2)
film.credit=eng.credit=credit
Y,X=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4; _L=cv2.resize(np.clip(1.16-.74*np.sqrt(((X-520)/1000)**2+((Y-820)/1300)**2)**1.7,.2,1.1),(W,H)); eng.lamp=lambda:_L
def lab(f):
    r=f[196:240,40:420]; r[:]=cv2.convertScaleAbs(r,alpha=.34); text(f,'DRAWN FROM THE WITNESS REPORTS',52,227,24,'condl',(196,206,210),.9,'l',1.2,False)
film.sklabel=lab
PM,JP,RL,TW,RD,YL,CM,DR=film.PM,film.JP,film.RL,film.TW,film.RD,film.YL,film.CM,film.DR
def w(b,word,k=0): c=[x for x in WD if x[3]==b and (x[0].strip('.,?!:')==word or word[0].islower() and x[0].lower().strip('.,?!:')==word)]; return c[k][1]
def sketch(a,b,s,Ts,ts,extra=None):
    """tall drawing, played back through a time map: film second -> drawing second"""
    def fn(u,t,T):
        f=sk('v_'+s,float(np.interp(T,Ts,ts)))
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        lab(f); return f
    fn.__qualname__='sketch_'+s; SH.append((a,b,fn))
full,desk_=film.full,film.desk_
S_=[WJ['starts'][f's{k}'][0]-.12 for k in range(1,9)]; A2,A3,A4,A5,A6,A7,A8=S_[1:]
def st(f,t,T): typed(f,'LOUISIANA, 1963',52,330,66,T,.25,24,'cond',box=True)
ts=w('s1','something')-.12; wu=w('s1','stands')
sketch(0,ts,'walk',(0,ts),(.1,.1+ts),st)
ey=w('s2','eyes'); rn=w('s2','And')-.1
def tall(f,t,T):
    if T>w('s2','seven')-.1: typed(f,'7 FEET TALL',52,330,84,T,w('s2','seven')-.05,20,'cond',box=True)
sketch(ts,rn,'rise',(ts,wu-.1,A2,w('s2','gray'),ey-.1,rn),(1.6,3.5,6.4,8.3,10.6,14.5),tall)
sketch(rn,A3,'flee',(rn,A3),(1.6,1.6+(A3-rn)*1.8))
hu=w('s3','spent')-.15
FC_=film.who('THE HUNTER','HARLAN FORD','Air traffic controller',41,860,450)
desk_(A3,hu,[dict(im=film.pr('tower',1100),x=-30,y=-360,w=980,r=-2.5,t0=-9),dict(im=FC_,x=30,y=120,w=880,r=2,t0=max(.2,w('s3','Harlan')-A3-.4),frm=(600,200),clip=.86)],((0,-40,1.0,-.5),(0,-40,1.07,.5)),None,'Memphis tower, 1962. Photo: Zeamays, CC BY-SA 3.0')
sketch(hu,A4,'blind',(hu,A4),(.6,.6+(A4-hu)*1.1))
sc=w('s4','and')-.1; nb=w('s4','nobody')
sketch(A4,sc,'pour',(A4,w('s4','poured')-.3,sc),(.3,2.0,8.4))
def unk(f,M,t,T): film.stamp(f,'UNKNOWN',W/2,860,190,T,nb-.05,-9)
desk_(sc,A5,[dict(im=film.castim(1),x=-200,y=-240,w=560,r=-6,t0=-9),dict(im=film.castim(2,True),x=210,y=-60,w=540,r=6,t0=.15,frm=(500,200))],((0,-120,1.0,0),(0,-120,1.08,.5)),unk,'Drawn for this film, not the real casts')
fr=w('s5','Seven')-.12
full(A5,fr,'reel',(.5,.5,1.0),(.5,.5,1.22),10,RL)
fm=lambda T:float(np.interp(T,(fr,w('s5','something')-.1,A6),(2.0,2.85,8.3)))
CXF=[24,30,36,54,60,66,72,84,90,96,102,108,114]; CXV=[430,505,560,745,765,805,865,1000,1065,1190,1225,1285,1410]; W_=1920
def flm(u,t,T):
    q=fm(T); im=sk('film',q); cx=float(np.interp(q*12-6,CXF,CXV)); x0=int(np.clip(cx-270,0,W_-540)); f=film.super8(im[205:1007,x0:x0+540],T,vt=True); T0=w('s5','Seven'); n=min(7,int((T-fr)/((A6-fr)/7.2))+1); text(f,str(n),880,500,230,'cond',RD,1,'c'); text(f,'SECOND' if n==1 else 'SECONDS',880,570,50,'cond',CREAM,1,'c',2); text(f,'RE-CREATED. NOT THE REAL FILM.',52,190,26,'condl',(196,190,184),.95,'l',1.2,False); return f
flm.__qualname__='sketch_film'; SH.append((fr,A6,flm))
wy=w('s6','Well')-.1; sh=w('s6','an')-.15
def rq(f,t,T): typed(f,'WAS IT REAL?',W/2,560,130,T,w('s6','was')-.1,18,'cond',anchor='c',box=True)
sketch(A6,wy,'rise',(A6,wy),(12.9,14.4))
def tb(f,t,T,u): typed(f,'2 BIGFOOT HUNTERS',W/2,560,100,T,w('s6','two')-.1,24,'cond',anchor='c',box=True)
full(wy,sh,'path',(.42,.5,1.0),(.60,.5,1.12),26,PM)
bt=w('s7','bottom'); sp=w('s7','Step')-.15
sketch(sh,sp,'shoe',(sh,A7+.1,bt+1.2,sp),(0,1.85,4.7,6.6))
sketch(sp,A8,'stomp',(sp,w('s7','mud')+.05,w('s7','leave'),A8),(.1,1.16,3.3,6.2))
fq=w('s8','Was')-.12; oq=w('s8','Or')-.12
def who_(f,M,t,T): typed(f,'WHO MADE IT?',W/2,1150,120,T,w('s8','proved')-.1,20,'cond',anchor='c',box=True,col=YL)
desk_(A8,fq,[dict(im=film.PP('p_vshoe',900),x=0,y=-150,w=900,r=-3,t0=-9)],((0,-90,1.0,0),(0,-90,1.07,.4)),who_,CM)
Tst=WJ['starts']['s8'][1]+.12
sketch(fq,TOTAL+.1,'lone',(fq,oq,oq+.9,TOTAL),(2.1,2.1+oq-fq,4.55,8.6))
# --- captions: a few words at a time, typed on tape
CAP=[]; cur=[]
for w_ in WD:
    if cur and (w_[3]!=cur[-1][3] or w_[1]-cur[-1][2]>.28 or len(' '.join(x[0] for x in cur+[w_]))>21 or cur[-1][0][-1] in '.,?!'): CAP.append(cur); cur=[]
    cur.append(w_)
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
    f=fn(min(1,(T-a)/(b-a)),T-a,T); f=grade(f,i,not fn.__qualname__.startswith('sketch')); cap(f,T)
    if T>Tst:
        k=1+.4*(1-out((T-Tst)/.16)); w=int(478*k); h=int(74*k); y=1210; cv2.rectangle(f,(W//2-w,y-h),(W//2+w,y+h),(38,34,190),-1); text(f,'STILL UNEXPLAINED',W/2,y+int(41*k),int(112*k),'cond',(240,246,250),1,'c',2,False)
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
