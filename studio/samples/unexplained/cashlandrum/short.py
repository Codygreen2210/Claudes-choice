import os,sys; os.environ['VT_SIZE']='1080x1920'; sys.path.insert(0,'/root/vt/doc5/tools')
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
CT,YL,CM,RD,MM,WR=film.CT,film.YL,film.CM,film.RD,film.MM,film.WR
sh=w('s1','shooting'); car_=w('s2','And')-.1
def st(f,t,T): typed(f,'TEXAS, 1980',52,330,72,T,.35,20,'cond',box=True,col=RD)
sketch(0,A2,'hang',(0,sh-.05,A2),(1.05,5.1,5.1+A2-sh+.05),st)
def dm(f,t,T): typed(f,'BIG AS A WATER TOWER',52,330,72,T,w('s2','big')-.1,26,'cond',box=True)
sketch(A2,car_,'close',(A2,car_),(5.6,5.6+car_-A2),dm)
sketch(car_,A3,'hang',(car_,A3),(9.2,9.2+A3-car_))
an=w('s3','And')-.1; tc=w('s3','touch')
sketch(A3,an,'betty',(A3,an),(.0,an-A3))
sketch(an,A4,'handle',(an,tc,A4),(max(.1,1.55-(tc-an)),1.55,1.55+A4-tc))
fl=w('s4','And')-.1
def c23(f,t,T):
    T0=w('s4','twenty')-.45
    if T>T0: text(f,str(int(np.clip((T-T0)/.6,0,1)*22)+1),W/2,470,300,'cond',film.CREAM,1,'c'); text(f,'HELICOPTERS',W/2,550,64,'cond',film.CREAM,1,'c',2)
sketch(A4,fl,'swarm',(A4,fl),(1.4,1.4+(fl-A4)*1.75),c23)
sketch(fl,A5,'leave',(fl,A5),(.6,.6+(A5-fl)*1.7))
ey=w('s5',"Betty's")-.1; hr=w('s5','Her')-.1; hs=w('s5','And')-.1
sketch(A5,ey,'empty',(A5,ey),(.3,.3+(ey-A5)*1.2),lambda f,t,T:typed(f,'ALL 3 GET SICK',52,330,84,T,w('s5','all')-.1,22,'cond',box=True))
sketch(ey,hr,'bed',(ey,hr),(1.0,1.0+hr-ey))
sketch(hr,hs,'brush',(hr,hs),(.55,.55+(hs-hr)*2.2))
full(hs,A6,'ward',(.5,.5,1.0),(.5,.5,1.2),14,WR)
su=w('s6','They')-.1
full(A6,su,'court',(.45,.5,1.0),(.52,.5,1.12),14,CT)
def usd(f,M,t,T): typed(f,'$20,000,000',W/2,1270,150,T,w('s6','twenty')-.1,18,'cond',anchor='c',box=True,col=YL)
desk_(su,A7,[dict(im=film.pr('court',1100),x=0,y=-500,w=980,r=-2.5,t0=-9),dict(im=film.SUIT,x=0,y=-110,w=940,r=1.6,t0=.05,frm=(0,600),clip=.86)],((0,-90,1.0,-.5),(0,-90,1.06,.5)),usd,'Card made for this video')
bt=w('s7','But')-.1
ng=w('s7','none')
def memo_(f,M,t,T):
    A=M[0]
    if A is None: return
    k=1; film.hl(f,A,488,1088,842,24,(T-A7-.5)/.45); film.hl(f,A,14,1110,590,24,(T-A7-.9)/.45); film.stamp(f,'NEGATIVE',W/2,560,190,T,ng-.05,-8)
desk_(A7,bt,[dict(im=film.src('memo'),x=0,y=-560,w=1500,r=-.8,t0=-9)],((-70,-70,1.0,0),(-60,-40,1.10,0)),memo_,MM)
def p12(f,t,T): typed(f,'A POLICEMAN: ABOUT 12',52,330,72,T,w('s7','policeman')-.1,26,'cond',box=True)
sketch(bt,A8,'twelve',(bt,A8),(1.5,1.5+A8-bt),p12)
bc=w('s8','And')-.1; ei=w('s8','Eighteen')-.1
full(A8,bc,'court',(.5,.5,1.05),(.55,.5,1.2),14,CT,lambda f,t,T,u:film.stamp(f,'THROWN OUT',W/2,760,172,T,w('s8','threw'),-7))
def yrs(f,M,t,T): typed(f,'1980  AND  1998',W/2,1240,130,T,w('s8','twenty')-.1,30,'cond',anchor='c',box=True,col=YL)
desk_(bc,ei,[dict(im=film.cal(),x=0,y=-250,w=700,r=-1.5,t0=.35,frm=(0,-600),pin=1)],((0,-90,1.0,0),(0,-90,1.07,.4)),yrs,CM)
Tst=WJ['starts']['s8'][1]+.12
af=w('s8','after')-.1
sketch(ei,af,'empty',(ei,af),(8.6,8.6+af-ei))
sketch(af,TOTAL+.1,'hang',(af,TOTAL),(13.35,13.35+TOTAL-af))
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
