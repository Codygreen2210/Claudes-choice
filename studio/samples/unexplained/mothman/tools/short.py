import os,sys; os.environ['VT_SIZE']='1080x1920'; sys.path.insert(0,'/root/vt/doc6/tools')
import eng,film,json,math,subprocess,cv2,numpy as np
from eng import *; from eng import _sk
WJ=json.load(open(B+'voS/words.json')); TOTAL=film.TOTAL=WJ['total']; WD=WJ['words']; SH=film.SH; SH.clear()
def credit(f,s,a=1.):
    if not s: return
    s=s.replace(' / National Archives',''); w=int(mask(s.upper(),'condl',24,1.2)[1][-1]); r=f[196:240,40:64+w]; r[:]=cv2.convertScaleAbs(r,alpha=.34); text(f,s.upper(),52,227,24,'condl',(196,206,210),.85*a,track=1.2)
film.credit=eng.credit=credit
Y,X=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4; _L=cv2.resize(np.clip(1.16-.74*np.sqrt(((X-520)/1000)**2+((Y-820)/1300)**2)**1.7,.2,1.1),(W,H)); eng.lamp=lambda:_L
def lab(f,s=''):
    r=f[196:240,40:420]; r[:]=cv2.convertScaleAbs(r,alpha=.34); text(f,'DRAWN FROM THE WITNESS REPORTS' if s not in film.OWN else 'DRAWN FOR THIS VIDEO',52,227,24,'condl',(196,206,210),.9,'l',1.2,False)
film.sklabel=lab
def w(b,word,k=0): c=[x for x in WD if x[3]==b and (x[0].strip('.,?!:')==word or word[0].islower() and x[0].lower().strip('.,?!:')==word)]; return c[k][1]
def sketch(a,b,s,Ts,ts,extra=None):
    """tall drawing, played back through a time map: film second -> drawing second"""
    def fn(u,t,T):
        f=sk('v_'+s,float(np.interp(T,Ts,ts)))
        if extra: r=extra(f,t,T); f=r if isinstance(r,np.ndarray) else f
        lab(f,s); return f
    fn.__qualname__='sketch_'+s; SH.append((a,b,fn))
full,desk_=film.full,film.desk_
S_=[WJ['starts'][f's{k}'][0]-.12 for k in range(1,9)]; A2,A3,A4,A5,A6,A7,A8=S_[1:]
YL,CM,RD=film.YL,film.CM,film.RD; Tst=WJ['starts']['s8'][1]+.12
ty=lambda s_,b,wd,k=0,y=330,sz=72,c=film.CREAM,cps=24,lead=.1: (lambda f,t,T,u=0:typed(f,s_,52,y,sz,T,w(b,wd,k)-lead,cps,'cond',box=True,col=c))
two=lambda *q:(lambda f,t,T,u=0:[g(f,t,T) for g in q] and None)
sketch(0,A2,'chase',(0,A2),(.3,.3+A2),two(lambda f,t,T:typed(f,'WEST VIRGINIA, 1966',52,330,72,T,.35,24,'cond',box=True,col=RD),ty('100 MILES AN HOUR','s1','hundred',y=430,c=YL)))
hl_=w('s2','their')-.1; bg=w('s2','big')-.35; ey=w('s2','And')-.1
sketch(A2,hl_,'cruise',(A2,hl_),(1.,1.+hl_-A2)); sketch(hl_,bg,'stand',(hl_,bg),(.0,(bg-hl_)*1.2)); sketch(bg,ey,'spread',(bg,w('s2','got'),ey),(1.6,3.3,5.4),ty('BIG AS A MAN','s2','man',lead=.4)); sketch(ey,A3,'face',(ey,A3),(3.,3.+A3-ey))
hr=w('s3','They',1)-.1
sketch(A3,hr,'chase',(A3,hr),(4.4,4.4+hr-A3)); sketch(hr,A4,'inside',(hr,A4),(.3,.3+A4-hr))
sn=w('s4','And')-.1; mo=w('s4','They')-.1
def hd(f,M,t,T):
    A=M[-1]
    if A is None: return
    k=math.hypot(A[0,0],A[1,0])
    for i,(s_,y,sz) in enumerate((('COUPLES SEE MAN-SIZED BIRD',270,112),('...CREATURE',400,112),('...SOMETHING',530,112))): p=at(A,75,y); typed(f,s_,p[0],p[1],int(sz*k),T,A4+.12+.42*i,60,'cond',film.INK,shadow=False)
desk_(A4,sn,[dict(im=film.pr('p_stand',1100),x=60,y=-560,w=1100,r=3,t0=-9),dict(im=film.paperim(),x=0,y=-150,w=1010,r=-1.6,t0=-.1,frm=(0,500))],((0,-90,1.0,0),(0,-90,1.06,.4)),hd,'Real headline. Page drawn for this video')
sketch(sn,mo,'crowd',(sn,mo),(1.,1.+mo-sn)); sketch(mo,A5,'spread',(mo,A5),(6.4,6.4+A5-mo),lambda f,t,T:film.stamp(f,'MOTHMAN',W/2,420,215,T,w('s4','Mothman')-.04,-7))
ck=w('s5','crack'); th=w('s5',"there's")-.1; fa=w('s5','And',1)-.1; fd=w('s5','Forty')-.1
sketch(A5,th,'span',(A5,th),(1.,1.+th-A5),two(ty('13 MONTHS LATER','s5','thirteen'),ty('10 DAYS BEFORE CHRISTMAS','s5','ten',y=430,sz=66)))
sketch(th,fa,'bar',(th,fa),(5.6-(ck-th),5.6+fa-ck)); sketch(fa,fd,'fall',(fa,fd),(.55,.55+(fd-fa)*1.5)); sketch(fd,A6,'river',(fd,A6),(1.6,1.6+A6-fd),lambda f,t,T:text(f,'46 PEOPLE',W/2,430,170,'cond',film.CREAM,min(1,t/.3),'c'))
sp=w('s6','So')-.1
sketch(A6,sp,'gone',(A6,sp),(1.,1.+sp-A6)); sketch(sp,A7,'face',(sp,A7),(5.,5.+A7-sp),lambda f,t,T:typed(f,'A WARNING?',W/2,470,150,T,w('s6','trying')-.1,18,'cond',anchor='c',box=True))
on=w('s7','One')-.1
full(A7,on,'bridge',(.70,.42,1.05),(.74,.42,1.22),14,'The Silver Bridge. Old postcard, via DPLA'); sketch(on,A8,'bar',(on,w('s7','crack'),A8),(.5,2.7,5.0),ty('BAR 330','s7','steel',sz=110))
bn=w('s8','But')-.1
sketch(A8,bn,'fall',(A8,bn),(3.2,3.2+(bn-A8)*1.6)); sketch(bn,TOTAL+.1,'chase',(bn,TOTAL),(1.7,1.7+TOTAL-bn))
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
