import os,sys; os.environ['VT_SIZE']='1080x1920'; sys.path.insert(0,'/root/vt/doc2/tools')
import eng,film,json,math,subprocess,cv2,numpy as np
from eng import *; from eng import _sk
WJ=json.load(open(B+'voS/words.json')); TOTAL=film.TOTAL=WJ['total']; WD=WJ['words']; SH=film.SH; SH.clear()
def credit(f,s,a=1.):
    if not s: return
    s=s.replace(' / National Archives',''); w=int(mask(s.upper(),'condl',24,1.2)[1][-1]); r=f[196:240,40:64+w]; r[:]=cv2.convertScaleAbs(r,alpha=.34); text(f,s.upper(),52,227,24,'condl',(196,206,210),.85*a,track=1.2)
film.credit=eng.credit=credit
Y,X=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4; _L=cv2.resize(np.clip(1.16-.74*np.sqrt(((X-520)/1000)**2+((Y-820)/1300)**2)**1.7,.2,1.1),(W,H)); eng.lamp=lambda:_L
def lab(f): text(f,'DRAWN FROM THE WITNESS REPORTS',52,227,24,'condl',(176,170,164),.9,'l',1.2,False)
film.sklabel=lab
GT,LT,BL,RC,FC,RD=film.GT,film.LT,film.BL,film.RC,film.FC,film.RD
def w(b,word,k=0): c=[x for x in WD if x[3]==b and (x[0].strip('.,?!:')==word or word[0].islower() and x[0].lower().strip('.,?!:')==word)]; return c[k][1]
def sketch(a,b,s,Ts,ts,extra=None):
    """tall drawing, played back through a time map: film second -> drawing second"""
    def fn(u,t,T):
        f=sk('v_'+s,float(np.interp(T,Ts,ts)))
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        lab(f); return f
    fn.__qualname__='sketch_'+s; SH.append((a,b,fn))
full,desk_=film.full,film.desk_
def stamp(f,t,T): typed(f,'DECEMBER 26, 1980',52,330,60,T,.3,30,box=True)
A2,A3,A4,A5,A6,A7,A8=[film_starts[k]-.12 for k in('a2','a3','a4','a5','a6','a7','a8')] if 0 else [WJ['starts'][k][0]-.12 for k in('a2','a3','a4','a5','a6','a7','a8')]
sketch(0,A2,'run',(0,A2),(0,A2),stamp)
wl=w('a2','light',1); wh=w('a2','hit')
sketch(A2,A3,'drop',(A2,wl,wh,A3),(max(.6,4.0-(wl-A2)*1.05),4.0,7.75,9.1))
sketch(A3,A4,'glow',(A3,w('a3','slipped'),A4),(5.4,13.4,16.9))
r1=w('a4','with')-.1
sketch(A4,r1,'wink',(A4,r1),(0,r1-A4))
HC=card((('DEPUTY BASE COMMANDER',44,(70,66,150)),('LT. COL. HALT',84),('Brought a tape recorder',48)),900,440)
desk_(r1,A5,[dict(im=film.pr('rec',1000),x=-10,y=-380,w=960,r=-2.5,t0=0,frm=(-500,200)),dict(im=HC,x=40,y=130,w=860,r=2,t0=.45,frm=(600,200),clip=.86)],((0,0,1.0,-.5),(0,0,1.07,.5)),None,RC)
sketch(A5,A6,'wink',(A5,A6),(3.0,3.0+A6-A5))
f1=w('a6','flashed')-.1; so=w('a6','So')-.1
full(A6,f1,'light',(.60,.5,1.0),(.60,.45,1.10),16,LT)
sketch(f1,so,'beacon',(f1,so),(.2,.2+(so-f1)*1.0))
t0=w('a6','there',0)-.05; t1=w('a6','there',1)-.05
def cnt(u,t,T):
    f=tint(photo('rec',u,(.42,.5,1.0),(.45,.48,1.12),16),.30)
    if T>so+.5: typed(f,'THE TAPE, TIMED',W/2,520,80,T,so+.5,24,'cond',anchor='c',box=True,col=RD)
    typed(f,'“There it is again.”',W/2,760,84,T,t0,30,anchor='c',box=True)
    for i in range(5):
        x=W//2+(i-2)*160; cv2.circle(f,(x,900),50,(90,86,84),4,16); Tk=t0+.25+i*.24
        if T>Tk: k=1+.35*(1-out((T-Tk)/.2)); cv2.circle(f,(x,900),int(42*k),(48,44,214),-1,16); text(f,str(i+1),x,922,60,'cond',(240,246,250),1,'c',shadow=False)
    typed(f,'“There it is.”',W/2,1080,84,T,t1+.25,30,anchor='c',box=True); credit(f,RC); return f
SH.append((so,A7,cnt))
c7=w('a7','Well')-.1; d7=w('a7','And')-.1
def cc(f,t,T,u): typed(f,'CASE CLOSED?',W/2,860,150,T,w('a7','case')-.1,24,'cond',anchor='c',box=True)
full(A7,c7,'light',(.62,.45,1.3),(.62,.42,1.4),16,LT,cc,dk=.45)
sketch(c7,d7,'beacon',(c7,d7),(1.0,1.0+d7-c7))
CHS=card((('SERGEANT’S STATEMENT',48,(70,66,150)),('January 2, 1981  (retyped)',36,(90,90,96)),('The beacon “was not',58),('the light or lights',58),('he had originally',58),('observed.”',58)),940,740,75)
def chs(f,M,t,T):
    if M[0] is None: return
    T0=w('a7',"that's")-.05
    for i,(x0,x1) in enumerate(((400,668),(60,668),(60,612),(60,368))): hl(f,M[0],x0,266+84*i,x1,60,(T-T0-.36*i)/.34)
desk_(d7,A8,[dict(im=CHS,x=0,y=-80,w=960,r=-1.2,t0=.05,frm=(0,700),clip=.88)],((0,-40,1.0,0),(0,-40,1.08,.6)),chs,FC)
v1=w('a8','In')-.1; v2=w('a8','tore')+.75; Tst=WJ['starts']['a8'][1]+.12
full(A8,v1,'light',(.60,.45,1.10),(.60,.45,1.0),16,LT)
def yr(f,t,T,u): typed(f,'2020',52,400,130,t,.15,14,'cond',box=True,col=RD)
full(v1,v2,'dism',(.38,.5,1.05),(.38,.45,1.2),14,'July 24, 2020. '+BL,yr)
full(v2,TOTAL+.1,'gone',(.45,.5,1.0),(.42,.5,1.16),12,'August 5, 2020. '+BL)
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
