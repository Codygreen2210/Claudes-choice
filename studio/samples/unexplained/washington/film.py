import sys,subprocess; sys.path.insert(0,'/root/vt/doc7/tools'); from eng4 import *; import eng4,csx as X; from cs import caption,bang
from scenes import blip,lerp,WHT,ORA,GRN,WRM,PT
VO=json.load(open(B+'vo/words.json')); TOTAL=VO['total']; NF=int(TOTAL*30); SH=[]
def w(b,word,k=0,end=0):
    c=[x for x in VO['words'] if x[3]==b and x[0].lower().strip('.,?!:')==word.lower()]; assert len(c)>k,(b,word); return c[k][2 if end else 1]
ST=lambda b:VO['starts'][b][0]; EN=lambda b:VO['starts'][b][1]
YL=(120,214,240); RD=(90,86,240); INKR=(40,36,180); GRNT=(130,220,140)
FR=lambda T:int(round(T*30))
def add(a,b,fn,n): fn.nm=n; fn.oi=len(SH)-(len(SH)>28); SH.append((a,b,fn))
def ex_(f,extra,t,T):
    if extra: [e(f,t,T) for e in (extra if isinstance(extra,(list,tuple)) else [extra])]
COMIC=[0]; _ty,_tx0=typed,text
def typed(f,s,x,y,sz,T,T0,cps=26,*a,**k): T0,cps=fit(len(s),T0,cps); return (caption if COMIC[0] else _ty)(f,s,x,y,sz,T,T0,cps,*a,**k)
def text(f,txt,x,y,size,font='type',col=CREAM,a=1.,anchor='l',*r,**k): return caption(f,txt,x,y,size,9,0,99,font,col,anchor=anchor) if COMIC[0] and font=='cond' else _tx0(f,txt,x,y,size,font,col,a,anchor,*r,**k)
def upto(d,q): return lambda f,t,T: q(f,t,T) if t<d else None
def sklabel(f,a=1.):
    s='DRAWN FROM THE WITNESS REPORTS' if a<1.5 else 'DRAWN FOR THIS FILM'; w_=int(mask(s,'condl',48,2.4)[1][-1]); r=f[2040:2104,3736-w_-22:3758]; r[:]=cv2.convertScaleAbs(r,alpha=.30); _tx0(f,s,1868,1044,24,'condl',(226,226,222),.95,'r',1.2,False)
def sk(a,b,n,s,extra=None,lab=1):                 # a drawn scene: s(t,k)
    def fn(u,t,T):
        f=s(t,FR(T)); COMIC[0]=1
        try: ex_(f,extra,t,T)
        finally: COMIC[0]=0
        lab and sklabel(f,float(lab)); return f
    add(a,b,fn,'sketch_'+n)
def full(a,b,n,p,q,cr='',extra=None,par=22,dk=0,):
    def fn(u,t,T): f=photo(n,u,p,q,par); f=dark(f,dk) if dk else f; ex_(f,extra,t,T); credit(f,cr); return f
    add(a,b,fn,'photo_'+n)
def desk_(a,b,items,cam,extra=None,cr=''):
    def fn(u,t,T):
        f,M=table(items,cam,u,t); extra and extra(f,M,t,T); credit(f,cr); return f
    add(a,b,fn,'desk')
BB='Project Blue Book case file. National Archives'
_pg={}
def page(n,crop=None):
    if n not in _pg: im=cv2.imread(f'{B}raw/bb{n}.jpg'); im=cv2.convertScaleAbs(im,alpha=1.0); _pg[n]=cv2.multiply(im,np.full_like(im,(214,232,238)),scale=1/232)
    return _pg[n]
def doc(a,b,n,w_,cams,marks=(),r=-.8,extra=None,others=(),cr=BB):
    st=[]
    def fn(u,t,T):
        im=page(n); k=w_/im.shape[1]; ih,iw=im.shape[:2]; c,s=math.cos(math.radians(r)),math.sin(math.radians(r)); q=cams[0][1]
        for (ta,ca),(tb,cb) in zip(cams,cams[1:]):
            if T>=ta: e=ss(ta,tb,T); q=[lerp(m,n_,e) for m,n_ in zip(ca,cb)]
        px,py=(q[0]-iw/2)*k,(q[1]-ih/2)*k; x,y=px*c-py*s,px*s+py*c; z=q[2]*(1+.05*t/max(1,b-a)); f,M=table([dict(im=im,x=0,y=0,w=w_,r=r),*others],((x,y,z,0),(x,y,z,0)),u,t+(9 if not others else 0) if 0 else t+9 if not others else t); A=M[0]
        for m in marks:
            if m[0]=='h': hl(f,A,m[1],m[2],m[3],m[4],(T-min(m[5],b-1.5))/.6)
            elif m[0]=='o': ring(f,A,m[1],m[2],m[3],m[4],(T-m[5])/.6,seed=int(m[1]))
        ex_(f,extra,t,T); credit(f,cr); return f
    add(a,b,fn,'doc%d'%n)
# ---- real film, thrown on a dark wall: old frame shape kept, soft edges
_vc={}
def vframe(p,T,fps):
    i=max(0,int(round(T*fps))); o=_vc.get(p)
    if o is None or i<o[1] or i>o[1]+400: c=o[0] if o else cv2.VideoCapture(B+'raw/'+p); c.set(cv2.CAP_PROP_POS_FRAMES,i); o=[c,i,None]
    while o[1]<=i: ok,m=o[0].read(); o[1]+=1; o[2]=m if ok else o[2]
    _vc[p]=o; return o[2]
@functools.lru_cache(None)
def gate(w_,h_): 
    m=np.zeros((H//4,W//4),np.uint8); x0,y0=(W-w_)//8,(H-h_)//8; r=14; cv2.rectangle(m,(x0+r,y0),(x0+w_//4-r,y0+h_//4),255,-1); cv2.rectangle(m,(x0,y0+r),(x0+w_//4,y0+h_//4-r),255,-1); [cv2.circle(m,(x,y),r,255,-1,16) for x in(x0+r,x0+w_//4-r) for y in(y0+r,y0+h_//4-r)]; m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(W,H),interpolation=cv2.INTER_LINEAR); return cv2.merge([m]*3)
def screen(m,crop=None,z=1.,gam=1.):
    if crop: x0,y0,x1,y1=crop; m=m[y0:y1,x0:x1]
    g=cv2.cvtColor(m,cv2.COLOR_BGR2GRAY); h_=int(H*.965)//8*8; w_=int(h_*4/3)//8*8; hh,ww=g.shape; k=max(w_/ww,h_/hh)*z; A=np.float32([[k,0,w_/2-ww*k/2],[0,k,h_/2-hh*k/2]]); g=cv2.warpAffine(g,A,(w_,h_),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); b=cv2.GaussianBlur(cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),(0,0),k*.42); g=cv2.addWeighted(g,1.45,cv2.resize(b,(w_,h_)),-.45,0)
    if gam!=1: g=cv2.LUT(g,(np.linspace(0,1,256)**gam*255).astype(np.uint8))
    c=cv2.LUT(cv2.merge([g]*3),TONE); o=np.full((H,W,3),(14,12,12),np.uint8); gl=cv2.resize(cv2.GaussianBlur(cv2.resize(c,(48,36),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); o=cv2.addWeighted(o,1.,gl,.16,0); x0,y0=(W-w_)//2,(H-h_)//2; G=gate(w_,h_)[y0:y0+h_,x0:x0+w_]; o[y0:y0+h_,x0:x0+w_]=cv2.add(cv2.multiply(c,G,scale=1/255),cv2.multiply(o[y0:y0+h_,x0:x0+w_],cv2.bitwise_not(G),scale=1/255)); return o
def reel(a,b,p,t0,fps,cr='',extra=None,crop=None,sp=1.,z=(1.,1.03),gam=1.):
    def fn(u,t,T): f=screen(vframe(p,t0+t*sp,fps),crop,lerp(*z,u),gam); ex_(f,extra,t,T); credit(f,cr); return f
    add(a,b,fn,'reel_'+p[:3]+'%d'%t0)
SAM='samford.mp4'; SF=29.97; SKY='sky.mp4'; KF=60.; SCR='Air Force film, July 31, 1952. National Archives'; KCR='Air Force film "Operation Skywatch", made after 1952. National Archives'
def sub(lines):         # what is said on the old film, typed as he says it
    def e(f,t,T):
        for s,a,b in lines:
            if a<=T<b: text(f,s,960,985,46,'type',(232,240,244),min(1,(T-a)/.15),'c')
    return e
CUR=[0.,1e9]; HOLD=1.15
def fit(n,T0,cps):      # words must be up, whole, for over a second before the picture changes: type faster, then start sooner
    a,b=CUR; e=b-HOLD
    if T0+n/cps<=e or T0>b: return T0,cps
    c=min(42.,max(cps,n/max(.12,e-T0))); return max(a+.08,T0-1.1,min(T0,e-n/c)),c
def ty(s,x,y,sz,T0,cps=20,font='cond',col=CREAM,anchor='l'):
    def q(f,t,T): t0,c=fit(len(s),T0,cps); typed(f,s,x,y,sz,T,t0,c,font,col,anchor=anchor,box=True)
    return q
def big_(s,T0,y=960,sz=84,col=CREAM,cps=24): return ty(s,960,y,sz,T0,cps,'cond',col,'c')
def tl_(s,T0,y=170,sz=96,col=CREAM,cps=20): return ty(s,92,y,sz,T0,cps,'cond',col)
def qt(L,T0,x=960,y=820,sz=58,cps=22,col=CREAM,lead=1.42,anchor='c'):
    o=[]; n=0
    for i,s in enumerate(L): o.append(ty(s,x,y+i*sz*lead,sz,T0+n/cps,cps,'type',col,anchor)); n+=len(s)
    return lambda f,t,T:[q(f,t,T) for q in o] and None
def who(l1,l2,l3,seed,w_=900,h=440): return card(((l1,44,(70,66,150)),(l2,80 if len(l2)<16 else 66),(l3,46)),w_,h,seed)
PP=lambda n,w_:pr(n,w_*K,.028)
CR=dict(jd='National Airport tower, 1941. Photo: Jack Delano, Library of Congress',hs='Washington at night, years later. Photo: Carol M. Highsmith, Library of Congress',c48='Washington radar center, 1948. Photo: FAA',c55='Washington radar center, 1955. Photo: FAA',wh='The White House at night. Photo: Theodor Horydczak, Library of Congress',tr="President Truman's desk, 1950. Photo: Abbie Rowe, National Park Service",nasa='An F-94 used later by NASA. Photo: NASA',cards='Cards made for this film')
# =================== cold open
BL5=[blip(.42,.30),blip(.52,.22),blip(.35,.10),blip(.60,.35),blip(.55,.05)]; BL8=BL5+[blip(.30,.24),blip(.47,.12),blip(.62,.18)]
mv=lambda bl,t,v=.004:[[*blip(b_x(b)+v*t*math.sin(i*2.1+1),b_y(b)-v*t*math.cos(i*1.7))[:4],b[4],0] for i,b in enumerate(bl)]
b_x=lambda b:b[0]*math.sin(b[1]*2*math.pi); b_y=lambda b:b[0]*math.cos(b[1]*2*math.pi)
a1=w('cold1','And')-.15; a2=w('cold1','Because')-.12; a3=ST('cold2')-.2; a4=w('cold2',"Nobody's")-.12; a5=w('cold2','And')-.12; a6=ST('cold3')-.25
sk(0,a1,'city',lambda t,k:X.city(t,k,[(.62,.28,17,WHT,.95*ss(4.6,5.4,t)),(.71,.23,15,WHT,.9*ss(5.4,6.1,t))],T=9.),[tl_('WASHINGTON, D.C.',w('cold1','Washington')-.1,sz=120,cps=16),ty('SATURDAY NIGHT, JULY 19, 1952',96,240,48,.9,24,'type')],2)
sk(a1,a2,'room',lambda t,k:X.room_two(t,k,0.,X.Cam((.42-.05*t,-1.75+.02*t,1.56),(-.16,.6,1.34),40)))
a5=a4
sk(a2,a4,'scope',lambda t,k:X.bigscope(t,k,mv(BL5,t),.5,.5,.44+.006*t,ph=.70))
full(a4,a4,'radios',(.42,.52,1.05),(.36,.50,1.16),CR['jd'],dk=.18)
sk(a5,a6,'map',lambda t,k:X.dcmap(k,t,c=(-76.965,38.872),z=4300+60*t,glow=[(PT['NAT'],13,WHT,1.)]+[((PT['AND'][0]+dx,PT['AND'][1]+dy),9,GRN,(.75+.25*math.sin(t*4+i))*ss(.2+.18*i,.5+.18*i,t)) for i,(dx,dy) in enumerate(((-.012,.010),(.006,.022),(.018,-.004),(-.022,-.012),(.0,-.020)))])[0],[ty('NATIONAL AIRPORT',250,700,40,a5+.2,30,'type'),ty('THE DOTS',1420,560,56,w('cold2','edge')-.2,18,'cond',GRNT)],2)
b1=w('cold3','And')-.15; b2=w('cold3','And',1)-.15; b3=ST('cold4')-.2
sk(a6,a6,'crowd',lambda t,k:X.room_crowd(t,k))
sk(a6,b2,'jets',X.jets,tl_('ONE WEEK LATER',a6+.2,y=985,sz=110)); sk(b2,b3,'round',lambda t,k:X.patt(t+1.2,k,'round'))
fa=ST('@A'); fb=EN('@A')
reel(b3,fa-.12,SAM,20,SF,SCR); reel(fa-.12,fb+.35,SAM,42.83,SF,SCR,sub([('"I am here to discuss the so-called flying saucers."',fa,fb+.3)]))
c1=w('cold5','One')-.12; c2=w('cold5','And')-.12; te=EN('cold5')+.35; tb=ST('a0')-.25
full(fb+.35,c2,'dc',(.33,.27,1.42),(.35,.27,1.52),CR['hs'],[tl_('JULY 19',w('cold5','Two')-.1,sz=110,cps=14),ty('JULY 26',92,290,110,w('cold5','Saturday')+.1,14,'cond')])
full(c1,c1,'capn',(.5,.42,1.02),(.5,.42,1.16),CR['hs'])
sk(c2,te,'crowd',lambda t,k:X.room_crowd(t+4,k,5.2))
def title(u,t,T):
    f=X.city(t+2,FR(T),[(.18+.17*i+.02*math.sin(t*.5+i),.15+.05*math.sin(i*2.2),19,WHT,ss(.25+.22*i,.6+.22*i,t)) for i in range(5)])
    if t>1.5: on=ss(1.5,1.6,t); f=tint(f,1-.30*on); bang(f,'STILL UNEXPLAINED',1920,1000,440,t-1.55)
    caption(f,'CASE 6: THE NIGHTS OVER WASHINGTON',960,732,62,t,2.5,22,anchor='c'); fd=ss(6.6,7.3,t); return tint(f,1-fd) if fd>0 else f
add(te,tb,title,'title')
# =================== act one
RUP=who("RAN THE SAUCER FILES",'CAPT. ED RUPPELT','U.S. Air Force, Project Blue Book',41,1000)
d1=w('a0','And')-.12; d2=w('a0','He')-.12
desk_(tb,d1,[dict(im=page(1234),x=-560,y=120,w=900,r=-6),dict(im=page(1241),x=560,y=260,w=860,r=5),dict(im=RUP,x=30,y=-20,w=1050,r=-2,t0=w('a0','Captain')-.2-tb,clip=.5)],((0,40,.92,1),(0,0,1.08,-.6)),None,'Papers from the case file, National Archives. '+CR['cards'])
sk(d1,d2,'city',lambda t,k:X.city(t,k,[],a=(1180,520,1.9),b=(1240,500,2.05),T=11.),qt(['"Within the next few days,',"they're going to blow up.",'You\'re going to have the granddaddy','of all UFO sightings."'],w('a0','within')-.1,y=250,sz=66,cps=17),2)
full(d2,ST('a1')-.65,'dc',(.36,.27,1.30),(.33,.27,1.62),CR['hs'],[big_('WASHINGTON... OR NEW YORK',w('a0','Washington')-.1,y=880,sz=96,cps=11),big_('PROBABLY WASHINGTON',w('a0','Probably')-.1,y=1000,sz=70,cps=18,col=YL)])
e1=w('a1','And')-.12; e2=w('a1','in')-.12; e3=w('a1','By')-.15; e4=w('a1','And',1)-.12; e5=ST('a2')-1.3
full(ST('a1')-.65,e1,'tower',(.5,.42,1.02),(.5,.36,1.14),CR['jd'],tl_('NATIONAL AIRPORT',ST('a1')+.3,sz=100))
full(e1,e3,'back',(.55,.52,1.04),(.60,.54,1.22),CR['jd'],tl_('1941',w('a1','nineteen')-.1,sz=130,cps=8)); full(e2,e2,'plane',(.45,.50,1.12),(.55,.48,1.04),CR['jd'])
full(e3,e4,'console',(.52,.55,1.05),(.56,.62,1.20),CR['jd'],tl_('SMALL RADAR: IN THE TOWER',w('a1','small')-.2,sz=80))
def far(f,t,T):
    if T>w('a1','hundred')-1.3: typed(f,'100 MILES',1330,1000,110,T,w('a1','hundred')-.1,12,'cond',YL,box=True)
full(e4,e5,'scope48',(.5,.5,1.03),(.52,.50,1.22),CR['c48'],[tl_('BIG RADAR: IN ANOTHER ROOM',w('a1','big')-.2,sz=80),far])
f1=w('a2','when')-.12; f2=ST('a3')-.25; f0=w('a2','A',0)-.12
sk(e5,f0,'tower',lambda t,k:X.tower(t,k,lambda t:[],man=True),tl_('11:40 PM',ST('a2')+.35,sz=150,cps=9),2)
sk(f0,f1,'room',lambda t,k:X.room_two(t,k,0.),ty('ED NUGENT, RADAR MAN',92,985,60,w('a2','Ed')-.1,20,'cond'))
sk(f1,f2,'scope',lambda t,k:X.bigscope(t,k,[[*b[:4],ss(.3+.42*i,.5+.42*i,t),0] for i,b in enumerate(BL8)],.5,.5,.44+.008*t,ph=.62,spin=4.4))
g1=ST('a4')-.25
sk(f2,g1,'room',lambda t,k:X.room_two(t,k,ss(-.4,2.5,t),joke=w('a3','says')-f2+.1),[(lambda q:lambda f,t,T:q(f,t,T) if T<w('a3','says')-.1 else None)(ty('HARRY BARNES, HIS BOSS',92,985,60,w('a3','Harry')-.1,20,'cond')),qt(['"Here\'s a fleet of','flying saucers for you."'],w('a3',"here's")-.1,y=900,sz=66,cps=17)])
BAR=who('RAN THE RADAR ROOM','HARRY BARNES','Washington National Airport',7)
q1=w('a4','He',1)-.2; q2=w('a4','moving')-.2; q3=w('a4','He',2)-.2
doc(g1,ST('a5')-.25,1198,1500,[(g1,(1560,1300,.62)),(w('a4','report'),(1560,1300,.62)),(w('a4','that'),(1500,520,1.22)),(q2,(1500,520,1.22)),(q2+.8,(1900,600,1.35)),(q3,(1900,600,1.35)),(q3+1.,(1500,1200,1.28))],[('h',1455,(472,498),2500,70,w('a4','eight')-.2),('h',2540,(640,650),2860,62,w('a4','hundred')-.4),('h',565,(617,622),800,62,w('a4','hundred')),('h',555,(1176,1222),2650,66,w('a4','working')-.4)],extra=[big_('EIGHT OF THEM',w('a4','eight')-.1,y=930,sz=110,cps=16)])
def twin(t,k):
    L0=None; X.CLU; a=X.bigscope(t,k,mv(BL8,t),.27,.50,.36,ph=.55,ringm=True); b=X.bigscope(t,k,[[*blip(b_x(q)*1.25-.05,b_y(q)*1.25-.02)[:4],q[4],0] for q in mv(BL8[:5]+BL8[5:],t)],.73,.50,.36,ph=.20,spin=3.1,clu=X.CLU2); m=W//2; b[:,:m]=a[:,:m]; return b
h1=ST('a6')-.25
sk(ST('a5')-.25,h1,'twin',twin,[ty('BIG RADAR',384,1010,54,w('a5','tower')-.1,20,'cond',anchor='c'),ty('TOWER RADAR',1536,1010,54,w('a5','different')-.3,20,'cond',GRNT,anchor='c')])
i2=w('a6',"It's",0)-.2; i1=h1; rq=i2-5.1-h1; i3=w('a6','We')-.15; i4=w('a6','But')-.15; i5=ST('a7')-.3
sk(h1,i1,'scope',lambda t,k:X.bigscope(t,k,mv(BL8,t),.5,.5,.46+.03*ss(0,4,t),ph=.3,extra=[(W*.5+blipx(BL8[0])*H*.46,H*.5-blipy(BL8[0])*H*.46,24,GRN,.0,0.)]))
blipx=b_x; blipy=b_y
def run7(f,t,T):
    q=i2-5.1; s=max(0,min(4.,(T-q))); 
    if T>q: typed(f,'7 MILES',92,190,130,T,q,12,'cond',box=True); text(f,f'{s:.1f} SECONDS',92,320,84,'cond',YL if s<4 else RD,1)
sk(i1,i2,'map',lambda t,k:X.dcmap(k,t,c=(-76.925,38.888),z=5600+50*t,glow=[(PT['NAT'],12,WHT,.9)],paths=[(PT['AND'],PT['RIV'],min(1,max(0,(t-rq)/4.)),GRN)],rings=[(PT['AND'],26,1.),(PT['RIV'],26,1.)])[0],[run7,ty('ANDREWS AIR BASE',1240,960,44,i1+.2,26,'type'),ty('RIVERDALE',990,125,44,i1+.5,26,'type')],2)
doc(i2,i3,1266,1500,[(i2,(1500,1500,.75)),(i2+.4,(1500,1500,.75)),(i2+2.0,(1450,2080,1.42)),(w('a6','pencil')-.2,(1450,2080,1.42)),(w('a6','pencil')+1.,(1330,2130,1.85))],[('h',2080,2024,2690,86,i2+1.8),('h',240,2140,1025,86,i2+2.3),('o',1390,2130,330,95,w('a6','pencil')+.6)])
def math_(f,t,T): 
    t0=w('a6','math')-.1; typed(f,'7 MILES IN 4 SECONDS',960,330,96,T,t0,22,'cond',anchor='c'); typed(f,'6,300 MILES AN HOUR',960,560,170,T,w('a6','closer')-.1,18,'cond',YL,anchor='c')
sk(i3,i4,'scope',lambda t,k:tint(X.bigscope(t,k,mv(BL8,t),.5,.5,.44,ph=.2),.45),math_)
def jump(t,k,t1,t2,x0=(.40,-.16),x1=(-.05,.52),**q):  # one dot goes, another comes
    p=BL8[1:]; v0=1-ss(t1,t1+.25,t); v1=ss(t2,t2+.12,t); return X.bigscope(t,k,mv(p,t)+[[*blip(*x0,s=1.35)[:4],1.6*v0,0],[*blip(*x1,s=1.35)[:4],1.6*v1,0]],.5,.5,.44+.004*t,**q)
sk(i4,i5,'scope',lambda t,k:jump(t,k,2.1,3.6,ph=.15,spin=4.0))
j1=w('a7','Over')-.15; j2=w('a7','a')-.2; j3=ST('a8')-.3
sk(i5,j2,'map',lambda t,k:X.dcmap(k,t,c=(-76.95,38.86),z=4700+150*t,glow=[(PT['NAT'],12,WHT,1.),(PT['AND'],13,ORA,ss(1.8,2.4,t))],rings=[(PT['AND'],36+4*math.sin(t*3),ss(1.8,2.4,t)),(PT['CAP'],12,1.)])[0],[ty('ANDREWS AIR FORCE BASE',1020,930,50,w('a7','Andrews')-.1,24,'cond'),ty('NATIONAL AIRPORT',210,590,38,i5+.4,28,'type'),ty('CAPITOL',860,330,34,i5+.7,28,'type')],2)
sk(j2,j3,'roof',lambda t,k:X.roof(t,k)[0])
PIE=who('17 YEARS IN THE AIR','CAPT. CASEY PIERMAN','Capital Airlines pilot',44,1040)
l1=w('a8','The',1)-.4; l2=w('a8','And',1)-.15; l3=w('a8','He',1)-.15; l4=ST('a9')-.35; s1=w('a8','go')-l2; s2=w('a8','another')-l2-.1; s3=w('a8','another',1)-l2-.1
sk(j3,l1,'dc4',lambda t,k:X.airliner(t,k),[ty('CAPT. CASEY PIERMAN',92,170,84,w('a8','Casey')-.1,20,'cond'),ty('17 years as a pilot',96,245,50,w('a8','seventeen')-.1,20,'type')])
doc(l1,l2,1251,1500,[(l1,(1550,1180,1.0)),(l2,(1450,1210,1.18))],[('h',290,1192,900,66,l1+1.7)])
sk(l2,l3,'dc4',lambda t,k:X.airliner(t+3,k,(s1+3,s2+3,s3+3)))
sk(l3,l4,'dc4',lambda t,k:X.airliner(t+1.,k,(1.15,2.35,3.6)),qt(['"Falling stars without tails."'],w('a8','falling')-.1,y=930,sz=72,cps=16))
m1=ST('a10')-.25; v9=w('a9','disappear')-l4-.05
sk(l4,m1,'scope',lambda t,k:X.bigscope(t,k,mv(BL8[1:],t)+[[*blip(.40,-.16,s=1.3)[:4],1.6*(1-ss(v9,v9+.35,t)),0]],.5,.5,.44+.006*t,ph=.25,spin=3.4,ringm=True),lambda f,t,T:ring(f,np.float32([[1,0,0],[0,1,0]]),W*.5+.40*H*.445,H*.5+.16*H*.445,96,90,(T-w('a9','one')+.2)/.5,col=YL,th=5))
n1=w('a10','And',1)-.15; n2=w('a10',"It's")-.2; n3=w('a10','He',1)-.15; n4=ST('a11')-.75
reel(m1,n1,SKY,218.1,KF,KCR); full(n1,n2,'console',(.40,.62,1.45),(.46,.60,1.30),CR['jd'],dk=.25)
doc(n2,n4,1199,1500,[(n2,(1500,1200,.85)),(n3,(1500,1000,.95)),(n3+1.6,(1500,640,1.30)),(w('a10','officer'),(1500,640,1.30)),(w('a10','officer')+1.4,(1800,630,1.72))],[('h',1880,620,2600,64,w('a10','gone')-.2)],extra=[tl_('5:05 AM',w('a10','five')-.1,sz=130,cps=9)])
o1=w('a11','And',1)-.15 if 0 else w('a11','And',0)+2.2; o2=EN('a11')+.45; ACT=lambda n,ti,sd:card(((f'{n}',150,INKR,'cond'),(ti,76 if len(ti)<14 else 66,INK,'cond')),760,420,sd,False,top=190,align='c')
full(n4,w('a11',"you'd")-.3,'plane',(.60,.42,1.04),(.55,.40,1.14),CR['jd'])
full(w('a11',"you'd")-.3,o2,'back',(.42,.40,1.16),(.40,.42,1.02),CR['jd'],dk=.12)
def bump(a,b,n,ti,items,sd,cr):
    it=[dict(im=(lambda q=q:PP(q[0],900)) () if isinstance(q[0],str) else page(q[0]),x=q[1],y=q[2],w=q[3],r=q[4],t0=.12*i-.1,frm=(q[1]*.4,q[2]*.5+260)) for i,q in enumerate(items)]
    desk_(a,b,it+[dict(im=ACT(n,ti,sd),x=0,y=30,w=860,r=-2,t0=.95,frm=(0,420),clip=.5)],((0,0,.94,1.2),(0,0,1.07,-.6)),None,cr)
bump(o2,ST('r1')-.25,'2','THE SECOND NIGHT',[('center55',-620,-190,860,-6),(1375,640,40,760,5),('scope48',-560,330,700,4),('capn',560,-300,620,-4)],61,'Photos: FAA. Carol M. Highsmith, Library of Congress')
# =================== act two
p0=ST('r1')-.25; p1=w('r1','And')-.15; p2=w('r1',"He's")-.15; p3=ST('r2')-.25
full(p0,p1,'plane',(.62,.45,1.5),(.58,.46,1.32),CR['jd'],tl_('MONDAY MORNING',w('r1','Monday')-.1,sz=110))
desk_(p1,p2,[dict(im=page(1165),x=-420,y=60,w=1000,r=-7),dict(im=RUP,x=330,y=-110,w=900,r=3,clip=.5)],((0,40,1.0,.5),(0,0,1.10,-.6)),lambda f,M,t,T:typed(f,'HE READ IT IN THE PAPER',960,960,84,T,w('r1','newspaper')-.1,20,'cond',anchor='c',box=True),'Papers from the case file, National Archives. '+CR['cards'])
desk_(p2,p3,[dict(im=RUP,x=0,y=-20,w=1150,r=-2,clip=.5)],((0,0,1.05,.5),(0,0,1.22,-.6)),lambda f,M,t,T:stamp4(f,'NOBODY CALLED HIM',960,840,130,T,w('r1','nobody')-.05),CR['cards'])
def stamp4(f,s,x,y,sz,T,T0,rot=-7,col=(44,40,196)):
    if T<T0: return
    m,xs=mask(s,'cond',sz*K); p=60; m=cv2.copyMakeBorder(m[int(sz*K*.22):int(sz*K*1.42),:int(xs[-1])+8],p,p,p,p,cv2.BORDER_CONSTANT,value=0); cv2.rectangle(m,(12,12),(m.shape[1]-14,m.shape[0]-14),255,int(sz*K*.06)); n=cv2.resize((np.random.default_rng(5).random((m.shape[0]//6+1,m.shape[1]//6+1))*255).astype(np.uint8),(m.shape[1],m.shape[0]),interpolation=1); m=cv2.min(m,cv2.convertScaleAbs(n,alpha=1.5,beta=60)); k=1+.5*(1-out((T-T0)/.14)); a=math.radians(rot); A=np.float32([[k*math.cos(a),-k*math.sin(a),0],[k*math.sin(a),k*math.cos(a),0]]); A[:,2]=[x*K,y*K]-A[:,:2]@np.float32([m.shape[1]/2,m.shape[0]/2]); blend(f,0,0,col,cv2.convertScaleAbs(cv2.warpAffine(m,A,(W,H)),alpha=.92))
sm=lambda a,b,sd:card(((a,54,(70,66,150)),(b,96,INK,'cond')),760,330,sd)
r0=p3; r1_=w('r2','So',2)-.2; r2_=ST('r3')-.3
desk_(r0,r1_,[dict(im=sm('Air Force car','BIG SHOTS ONLY',71),x=-430,y=-170,w=760,r=-5,t0=w('r2','car')-r0-.1),dict(im=sm('Or take a','CITY BUS',72),x=400,y=-120,w=760,r=4,t0=w('r2','bus')-r0-.3),dict(im=sm('Or a cab, out of his','$9 A DAY',73),x=-20,y=270,w=780,r=-2,t0=w('r2','cab')-r0-.3)],((0,0,.96,.8),(0,20,1.06,-.5)),lambda f,M,t,T:stamp4(f,'NO',560,470,170,T,w('r2','no')-.03 if T<w('r2','big')+.2 else -9,rot=-12),'The rules as Ruppelt told them. '+CR['cards'])
full(r1_,r2_,'plane',(.50,.44,1.10),(.62,.44,1.38),CR['jd'],[tl_('5:01 PM',w('r2','one')-.1,sz=150,cps=9),big_('HE WENT HOME',w('r2','home')-.4,y=970,sz=90)])
u0=ST('b1')-1.4
sk(r2_,u0,'city',lambda t,k:X.city(t,k,[(.16+.085*i+.012*math.sin(t+i),.20+.05*math.sin(i*1.9),19,WHT,ss(.6+.22*i,.95+.22*i,t)) for i in range(7)],a=(1250,560,1.7),b=(1290,540,1.85)),lab=2)
FOU=who('AIR FORCE, PENTAGON','MAJ. DEWEY FOURNET','Worked on the saucer reports',45,1040); HOL=who('RADAR EXPERT','LT. JOHN HOLCOMB','U.S. Navy, sent by the Air Force',46,1040)
u1=w('b1','And',0)-.1; u2=w('b1','There')-.15; u3=w('b1','And',1)-.15; u4=ST('b2')-.25
full(u0,u1,'capn',(.5,.42,1.30),(.5,.42,1.10),CR['hs'],tl_('JULY 26, 1952',ST('b1')-.3,sz=130,cps=14)); full(u1,u3,'center55',(.5,.45,1.04),(.52,.46,1.20),CR['c55'])
desk_(u3,u4,[dict(im=FOU,x=-360,y=-120,w=980,r=-4,t0=w('b1','two')-u3-.1,clip=.5),dict(im=HOL,x=370,y=170,w=980,r=3,t0=w('b1','men')-u3+.2,clip=.5)],((0,0,.96,.7),(0,10,1.08,-.4)),None,CR['cards'])
v1=ST('b3')-.25
doc(u4,v1,1375,1500,[(u4,(1500,1500,.80)),(w('b2','And')-.2,(1500,1200,.92)),(w('b2','first')-.1,(1250,520,1.62))],[('h',395,484,1100,74,w('b2','targets')-.15)],extra=[ty('9:08 PM',92,170,96,w('b2','first')+.2,14,'cond')])
v2=w('b3','And',1)-.15; v3=ST('b4')-.3
sk(v1,v2,'crowd',lambda t,k:X.room_crowd(t+1,k),ty('LT. JOHN HOLCOMB',92,985,70,w('b3','Holcomb')-.1,20,'cond'))
BL7=[blip(.38,.28),blip(.52,.20),blip(.30,.05),blip(.60,.36),blip(.56,-.02),blip(.22,.34),blip(.45,.44)]
def count7(f,t,T):
    q=w('b3','seven')-.1
    for i,b in enumerate(BL7): ring(f,np.float32([[1,0,0],[0,1,0]]),W*.5+b_x(b)*H*.447,H*.5-b_y(b)*H*.447,62,58,(T-q-.17*i)/.25,col=YL,th=4,seed=i+2)
    typed(f,'7 GOOD,',92,470,110,T,q,14,'cond',box=True); typed(f,'SOLID TARGETS',92,610,84,T,q+.6,16,'cond',YL,box=True)
sk(v2,v3,'scope',lambda t,k:X.bigscope(t,k,BL7,.5,.5,.44+.0035*t,ph=.30,spin=3.6),count7)
x1=w('b4','This')-.15; x2=w('b4','But')-.15; x3=w('b5','the')-.15; xm=w('b4','and',1)-.1
reel(v3,x1,SKY,224.75,KF,KCR,z=(1.03,1.03)); full(x1,xm,'f94',(.52,.42,1.02),(.50,.40,1.20),CR['nasa'],tl_('THE F-94',w('b4','ninety')-.4,sz=130,cps=12)); sk(xm,x2,'jets',lambda t,k:X.patt(t+2,k,'chase') if 0 else X.nose(t,k),None,2)
def NCM(t,k):          # one smooth pull back: even zoom, fixed point, nothing on the map pops in or out
    zA,zB=3900.,760.; t1=w('b4','torn')-x2; t2=w('b4','way')-x2; e=ss(t1,t2,t); z=zA*(zB/zA)**e; q=(1/z-1/zA)/(1/zB-1/zA); return X.dcmap(k,t,c=(lerp(-76.9,-76.32,q),lerp(38.85,39.27,q)),z=z,glow=[(PT['NAT'],11,WHT,1.),(PT['AND'],12,X.RDC,ss(.5,.9,t)),(PT['NCS'],15,GRN,ss(t2-.5,t2,t))],paths=[(PT['NCS'],PT['AND'],ss(t2,x3-x2-.3,t),GRN)],rings=[(PT['AND'],24,1.),(PT['NCS'],30,ss(t2-.5,t2,t))])[0]
sk(x2,x3,'map',NCM,[ty('ANDREWS: RUNWAYS CLOSED',92,170,84,w('b4','Andrews')-.1,20,'cond',RD),ty('JETS FROM DELAWARE: ABOUT 90 MILES',92,290,70,w('b4','from')-.3,22,'cond',GRNT)],2)
doc(x3,ST('b6')-1.3,1375,1500,[(x3,(1500,1650,1.08)),(EN('b5')+.5,(1500,1815,1.34))],[('h',575,1772,2660,66,w('b5','reporters')-.2),('h',575,1834,1500,66,w('b5','leave')-.1)],extra=ty('10:14 PM',92,170,96,x3+.3,14,'cond'))
y0=ST('b6')-1.3; y1=w('b6','And',0)-.15; y2=w('b6','They',0)-.15; y3=ST('b7')-.4; 
sk(y0,y1,'jets',lambda t,k:X.jets(t+1.5,k))
JB=[blip(.22,.34),blip(.36,.26),blip(.24,.14),blip(.42,.42),blip(.40,.08),blip(.50,.20),blip(.12,.44)]
def thru(f,t,T): 
    if T<y2: typed(f,'TWO JETS',92,190,80,T,y1+.5,18,'cond',(255,235,215),box=True)
    if T>w('b6','see')-1.3: typed(f,'NOTHING THERE',92,190,110,T,w('b6','see')-.2,18,'cond',YL,box=True)
sk(y1,y3,'scope',lambda t,k:X.bigscope(t,k,mv(JB,t),.5,.5,.44,ph=.8,spin=3.2,extra=[(W*.5+(-.62+.155*t+dx)*H*.44,H*.5-(-.30+.085*t+dy)*H*.44,15,WHT,ss(.3,.8,t)*(1-ss(7.4,8.2,t)),1.) for dx,dy in((0,0),(-.055,.045))]),thru)
z1=w('b7','And')-.2; z2=ST('b8')-.25
PAT=who('F-94 PILOT','LT. WILLIAM PATTERSON','Out of New Castle, Delaware',48,1080)
sk(y3,z1,'chase',lambda t,k:X.patt(t,k,'chase',vis0=2.),[ty('LT. WILLIAM PATTERSON',92,960,84,w('b7','William')-.1,20,'cond')])
doc(z1,z2,1375,1500,[(z1,(1250,2650,1.25)),(z1+1.2,(1150,2720,1.75))],[('h',560,2720,1740,80,w('b7','Sighted')-.1)],extra=ty('10:33 PM',92,170,96,z1+.3,14,'cond'))
A2=ST('b9')-.35
sk(z2,A2,'chase',lambda t,k:X.patt(t+3,k,'chase'),qt(['"I saw no chance','of overtaking them."'],w('b8','I')-.1,x=960,y=890,sz=66,cps=14))
B1=w('b9','asked')-.1; B2=w('b9','And',2)-.15; B3=ST('b10')-.4
CHO=who('AIR FORCE PRESS MAN','AL CHOP','Was in the radar room that night',49,1000)
sk(A2,B1,'crowd',lambda t,k:X.room_crowd(t+2,k),upto(4.58,ty('AL CHOP, AIR FORCE PRESS MAN',92,985,66,w('b9','Chop')-.1,22,'cond')))
sk(B1,B2,'round',lambda t,k:X.patt(t,k,'round'),qt(['"They\'re all around me.','What should I do?"'],w('b9',"They're")-.1,y=925,sz=62,cps=14))
tn=w('b9','looked')-B2-.2
sk(B2,B3,'crowd',lambda t,k:X.room_crowd(t,k,tn))
C1=w('b10','Lights')-.3; C2=EN('b10')+.2; C3=ST('b11')-.3
doc(B3,C2,1376,1500,[(B3,(1300,600,1.2)),(C1+.3,(1150,430,1.85))],[('h',500,420,1360,74,w('b10','Lights')-.05)],extra=ty('10:50 PM',92,170,96,B3+.3,14,'cond'))
sk(C2,C3,'out',lambda t,k:X.patt(t,k,'out'))
D1=w('b11','And')-.2; D2=w('b11','And',1)-.35; D3=w('b11','President')-.15; D4=EN('b11')+.5
HEAD=card((('FIERY OBJECTS OUTRUN JETS',96,INK,'cond'),('OVER CAPITAL',96,INK,'cond'),('Newspaper headline, July 28, 1952',44,(70,66,150))),1240,430,51,False,top=140,align='c')
desk_(C3,D1,[dict(im=PP('capn',900),x=-520,y=-190,w=880,r=-6),dict(im=PP('dc',1500),x=520,y=270,w=1050,r=4),dict(im=HEAD,x=0,y=20,w=1320,r=-1.5,t0=w('b11','Fiery')-C3-.35)],((0,0,.92,.6),(0,0,1.08,-.5)),None,CR['cards']+'. The words are the real headline')
desk_(D1,D2,[dict(im=RUP,x=0,y=-20,w=1100,r=2,clip=.5)],((0,0,1.0,-.5),(0,0,1.14,.5)),lambda f,M,t,T:typed(f,'TUESDAY: THE PHONE RINGS',960,960,84,T,w('b11','Tuesday')-.1,20,'cond',anchor='c',box=True),CR['cards'])
full(D2,D3,'wh',(.42,.55,1.15),(.40,.56,1.55),CR['wh'],big_('THE WHITE HOUSE',w('b11','White')-.1,y=960,sz=100,cps=16)); full(D3,D4,'desk',(.5,.62,1.02),(.55,.66,1.18),CR['tr'])
bump(D4,ST('c1')-.25,'3','THE ANSWER',[('wh',-620,-200,800,-6),(1242,640,60,760,5),('desk',-560,330,470,4),('center55',540,-320,640,-4)],62,'Photos: T. Horydczak, Library of Congress. A. Rowe, National Park Service. FAA')
# =================== act three
E0=ST('c1')-.25; E1=w('c1','The',1)-.15; E2=w('c1','This')-.2; fB=ST('@B'); fBe=EN('@B')
reel(E0,E1,SAM,179,SF,SCR,tl_('JULY 29, 1952',E0+.4,sz=100,cps=16)); reel(E1,E2,SAM,22,SF,SCR,ty('MAJ. GEN. JOHN SAMFORD',92,960,80,w('c1','John')-.1,20,'cond')); reel(E2,fB-.15,SAM,30,SF,SCR,tl_('REAL FILM',w('c1','real')-.1,sz=110,cps=14))
o=fB-114.7
reel(fB-.15,fBe+.35,SAM,114.55,SF,SCR,sub([('"However, there have been a certain percentage',fB,o+118.3),('of this volume of reports, that have been made',o+118.3,o+121.0),('by credible observers of relatively incredible things."',o+121.0,fBe+.35)]))
F1=w('c2','But')-.15; fC=ST('@C'); fCe=EN('@C'); o2_=fC-160.75
reel(fBe+.35,F1,SAM,126.2,SF,SCR,[tl_('PEOPLE YOU CAN TRUST',w('c2','trust')-.4,sz=80),ty("THINGS YOU CAN'T BELIEVE",92,290,80,w('c2','believe')-.5,20,'cond',YL)]); reel(F1,fC-.15,SAM,155.5,SF,SCR)
reel(fC-.15,fCe+.4,SAM,160.6,SF,SCR,sub([('"And that is that it does not contain any pattern of purpose',fC,o2_+165.4),('or of consistency that we can relate to',o2_+165.4,o2_+169.0),('any conceivable threat to the United States."',o2_+169.0,fCe+.4)]))
G0=fCe+.4; G1=w('c3','On')-.2; G2=ST('c4')-.3
full(G0,G1,'capn',(.5,.42,1.06),(.5,.42,1.20),CR['hs'],big_('THE WEATHER',w('c3','weather')-.1,y=960,sz=130,cps=14)); T3=lambda q,k=0:w('c3',q,k)-G1
def wrm(t,k): return X.warm(k,t,ss(T3('ground'),T3('ground')+1,t),ss(T3('blanket')-.3,T3('blanket')+1.3,t),ss(T3('summer'),T3('cools')+1,t)*(1-ss(T3('bend')-.6,T3('bend')-.2,t)),*[max(0,min(1,(t-q)/1.5)) for q in (T3('bend')-.1,T3('roof')-1.0,T3('boat')-1.0)],max(0,min(1.2,(t-T3('screen')+.3)/1.2)))
sk(G1,G2,'warm',wrm,[ty('RADAR',160,1000,40,G1+.4,26,'type'),ty('WARM AIR',820,470,70,w('c3','warm')-.1,18,'cond'),ty('COOL AIR',560,850,46,w('c3','cools')-.1,18,'cond',(236,200,150)),ty('ON THE SCREEN',1610,420,40,w('c3','screen')-.1,22,'type',anchor='c')],2)
H1=w('c4','That',1)-.15; H2=w('c4','The',0)-.15; H3=w('c4','And',2)-.2; H4=ST('c5')-.75
reel(G2,H1,SKY,231.,KF,KCR)
sk(H1,H3,'b25',lambda t,k:X.bomber(t,k),ty('A B-25, SAME NIGHT',92,170,84,w('c4','twenty')-.5,20,'cond'))
doc(H3,H4,1242,1500,[(H3,(1500,1400,1.05)),(H3+1.6,(1500,1490,1.50))],[('h',500,1446,2440,64,H3+.9),('h',500,1503,2070,64,w('c4','over')-.2)])
I1=w('c5','When')-.15; I2=w('c5','And',1)-.2; I3=w('c5','They')-.15; I4=ST('c6')-.3
CAA=card((('U.S. government study, 1953',46,(70,66,150)),('A PRELIMINARY STUDY OF',66,INK,'cond'),('UNIDENTIFIED TARGETS',72,INK,'cond'),('Civil Aeronautics Administration',44)),1000,520,52)
desk_(H4,I1,[dict(im=page(1244),x=-430,y=60,w=950,r=-6),dict(im=CAA,x=330,y=-20,w=1000,r=3,t0=.35,clip=.5)],((0,0,1.0,.6),(0,0,1.08,-.4)),None,CR['cards'])
sk(I1,I2,'warm',lambda t,k:X.warm(k,t+20,1,1,0,1,1,1,1.2),big_('ALMOST EVERY TIME',w('c5','almost')-.1,y=640,sz=90,cps=18,col=YL),2)
TJ=w('c5','fades')-I2; TK=w('c5','lights')-I2
def jl(f,t,T):
    typed(f,'DOT ONE',1230,820,60,T,w('c5','One')-.1,14,'cond',box=True); 
    if T>I2+TK: typed(f,'DOT TWO',980,190,60,T,I2+TK,14,'cond',YL,box=True)
    if T>w('c5','jumped')-.4: arrow(f,(W*.5+.41*H*.46,H*.5+.10*H*.46),(W*.5-.0*H,H*.5-.46*H*.46),(T-w('c5','jumped')+.4)/.5,col=YL,th=6,bend=-.18)
sk(I2,I4,'scope',lambda t,k:jump(t,k,TJ,TK,ph=.35,spin=3.6),jl,2)
J1=w('c6','Two')-.4; J2=ST('c7')-.3; MT=w('c6','falling')-I4-.3
sk(I4,J1,'city',lambda t,k:X.city(t,k,([(.86-.42*(t-MT)/.9,.07+.16*(t-MT)/.9,17,WHT,1.15*min(1,(t-MT)*9,(MT+.9-t)*6))] if MT<t<MT+.9 else [])+[(x,y,11,c,(.85+.2*math.sin(t*5+i*2))*ss(MT+2.,MT+2.6,t)) for i,(x,y,c) in enumerate(((.22,.40,WRM),(.66,.42,WHT),(.86,.41,ORA)))],a=(1500,560,1.6),b=(1480,540,1.7),T=10.),[tl_('FALLING STARS',w('c6','falling')-.1,sz=84),ty('STARS IN THE HAZE',92,290,84,w('c6','plain')-.1,18,'cond')],2)
UC=(240,0,1680,1080); UCR='Universal Newsreel, August 11, 1952. National Archives'; jm=w('c6','saucers')-.1; jn=w('c6','This')+.75
reel(J1,jm,'un586.mp4',213.1,24.,UCR,crop=UC); reel(jm,jn,'un586.mp4',220.1,24.,UCR,crop=UC); reel(jn,J2,'un586.mp4',231.2,24.,UCR,crop=UC,extra=big_('MADE IN A LAB, AUGUST 1952',EN('c6')+.3,y=960,sz=70))
K1=w('c7','Holcomb')-.2; K2=ST('c8')-.25
sk(J2,K1,'crowd',lambda t,k:X.room_crowd(t+6,k,7.))
doc(K1,K2,1242,1500,[(K1,(1500,1640,1.12)),(K1+1.4,(1500,1740,1.45)),(w('c7','He')-.2,(1500,1740,1.45)),(w('c7','He')+1,(1500,1840,1.55))],[('h',500,1740,2560,62,K1+1.4),('h',500,1800,810,62,w('c7','one')-.2),('h',1770,1800,2490,62,w('c7','He')),('h',500,1858,2560,62,w('c7','think')-.1)],extra=big_('ABOUT 1 DEGREE',w('c7','one')-.1,y=960,sz=110,cps=16))
L1=w('c8','Something')-.15; L2=w('c8','And',1)-.2; L3=ST('c9')-.25
sk(K2,L2,'crowd',lambda t,k:X.room_crowd(t+3,k,3.6),[upto(2.28,ty('MAJ. DEWEY FOURNET',92,985,70,K2+.5,20,'cond')),ty('"SOLID"',1330,960,120,w('c8','solid')-.1,12,'cond')])
desk_(L2,L3,[dict(im=FOU,x=-360,y=-140,w=980,r=-4,clip=.5),dict(im=HOL,x=370,y=150,w=980,r=3,clip=.5)],((0,0,1.0,.7),(0,10,1.08,-.4)),lambda f,M,t,T:stamp4(f,'NOT THERE',960,900,130,T,w('c8','was')-.05),CR['cards'])
M1=w('c9','But')-.15; M2=ST('c10')-.25
reel(L3,M1,SAM,63,SF,SCR,big_('"PROBABLY"',w('c9','probably')-.1,y=960,sz=110,cps=14)); reel(M1,M2,SAM,140,SF,SCR,big_('"ABOUT 50-50"',w('c9','fifty')-.3,y=960,sz=130,cps=14,col=YL))
fE=ST('@E'); fEe=EN('@E'); oE=fE-262.45; N9=EN('c11')+.55
reel(M2,fE-.15,SAM,252.6,SF,SCR,ty('DONALD KEYHOE, WRITER',92,150,80,w('c10','Donald')-.1,20,'cond'))
reel(fE-.15,fEe+.4,SAM,262.3,SF,SCR,sub([('"Major Keyhoe, as author of the book Flying Saucers Are Real,',fE,oE+266.6),('what is your opinion of these new sightings?"',oE+266.6,oE+271.2),('"With all due respect to the Air Force, I believe',oE+271.3,oE+274.0),('that some of them will prove to be of interplanetary origin."',oE+274.0,fEe+.4)]))
sk(fEe+.4,N9,'city',lambda t,k:X.city(t,k,[(.70,.24,20,WHT,ss(.1,.5,t))],a=(1300,480,1.9),b=(1320,470,2.0)),big_('FROM ANOTHER PLANET',w('c11','another')-.1,y=960,sz=110,cps=16),2)
bump(N9,ST('d1')-.25,'?',"WHAT'S LEFT",[(1234,-620,40,760,-6),('capn',600,-230,800,5),(1376,560,330,560,-4),('scope48',-500,-330,560,4)],63,'Photos: Carol M. Highsmith, Library of Congress. FAA')
P1=ST('d2')-.3
doc(ST('d1')-.25,P1,1234,1500,[(ST('d1')-.25,(1478,1000,.80)),(w('d1','And')-.2,(1478,1000,.80)),(w('d1','And')+1.4,(1478,3120,1.50))],[('h',400,3108,2590,60,w('d1','weather')-.9),('h',400,3172,1700,60,w('d1','weather')-.3)],extra=lambda f,t,T:stamp4(f,'CLOSED',1450,330,150,T,w('d1','closed')-.05))
P2=w('d2','And',1)-.15; P3=w('d2','In')-.2; P4=ST('d3')-.4; P25=w('d2','But',1)-.15
desk_(P1,P2,[dict(im=RUP,x=0,y=-20,w=1120,r=-2,clip=.5)],((0,0,1.0,.5),(0,0,1.16,-.5)),None,CR['cards'])
CALM=card((('WARM AIR OVER WASHINGTON',62,INK,'cond'),('almost every night that summer',50)),1040,330,54); CALD=card((('THE DOTS',62,INKR,'cond'),('only a few nights',50)),820,330,55)
sk(P2,P3,'warm',lambda t,k:X.warm(k,t+40,1,1,0,1,1,1,0 if t<P25-P2 else 1.2),[ty('WARM AIR: ALMOST EVERY NIGHT',92,170,80,w('d2','every')-.4,20,'cond'),ty('DOTS: ONLY A FEW NIGHTS',92,280,80,w('d2','few')-.4,20,'cond',GRNT)],2)
full(P3,P4,'dc',(.42,.27,1.50),(.36,.27,1.30),CR['hs'],[qt(['"The Washington National sightings'if 0 else 'In his book, the Washington sightings are still'],w('d2','sightings')-1.,y=850,sz=50,cps=24),big_('"UNKNOWNS"',w('d2','unknowns')-.1,y=985,sz=130,cps=12,col=YL)])
Q1=w('d3','His')-.2; Q3=ST('d4')-.4; Q15=w('d3','And')if 0 else w('d3','And',2)-.15
full(P4,Q1,'tower',(.5,.44,1.16),(.5,.36,1.02),CR['jd'],tl_('50 YEARS LATER',w('d3','Fifty')-.1,sz=110))
full(Q1,Q15,'console',(.50,.45,1.2),(.52,.47,1.1),CR['jd'],ty('HOWARD COCKLIN',92,170,90,w('d3','Howard')-.1,18,'cond'))
sk(Q15,Q3,'tower',lambda t,k:X.tower(t,k,lambda s:[(.64+.10*ss(0,11,s),.30-.05*math.sin(s*.45),24+2*math.sin(s*3),WHT,ss(w('d3','screen')-Q15-1.,w('d3','screen')-Q15,s)*(1-ss(Q3-Q15-1.1,Q3-Q15-.5,s)))],T=12.,mid=(w('d3','I')-Q15-.15,w('d3','out')-Q15-.35)),qt(['"I saw it on the screen.','And out the window."'],w('d3','I')-.1,y=880,sz=70,cps=12))
R1=w('d4','Or')-.15; R2=EN('d4')+2.2
sk(Q3,R1,'scope',lambda t,k:X.bigscope(t,k,mv(BL8,t),.5,.5,.44,ph=.4),big_('WARM AIR?',w('d4','warm')-.1,y=960,sz=110,cps=14)); 
def endc(u,t,T):       # the question stays up, then the preview. nothing else said or shown
    f=photo('dc',u,(.40,.27,1.30),(.36,.27,1.46)); typed(f,'OR SOMETHING REAL?',960,960,110,T,w('d4','something')-.1,16,'cond',YL,anchor='c',box=True)
    credit(f,CR['hs']); fd=ss(R2-.45,R2,T); return tint(f,1-fd) if fd>0 else f
add(R1,R2,endc,'end')
def nxt(f,t,T): typed(f,'NEXT TIME',92,190,130,T,ST('next')-.05,12,'cond',YL,box=True); typed(f,'SEVEN WEEKS LATER',96,275,50,T,w('next','seven')-.1,20,'type',box=True)
ROAR=EN('next')+.35
def hill(u,t,T):
    f=X.hill(t,FR(T),T=18.,seen=w('next','already')-R2-.1,roar=ROAR-R2)[0]; COMIC[0]=1; nxt(f,t,T) if T>ST('next')-.1 and T<w('next','seven')+5.5 else None; COMIC[0]=0; sklabel(f); fd=max(1-ss(R2,R2+.9,T),ss(ROAR+2.55,ROAR+2.62,T)); return tint(f,1-fd) if fd>0 else f
add(R2,TOTAL,hill,'sketch_hill')
SH.sort(key=lambda s:s[0]); KEEP=[i for i,(a,b,f) in enumerate(SH) if b>a+.02]; ORIG=[f.oi for a,b,f in (SH[i] for i in KEEP)]; SH=[SH[i] for i in KEEP]; X.ORIG=ORIG; assert all(x<y for x,y in zip(ORIG,ORIG[1:])),ORIG
def at_(T):
    for i in range(len(SH)-1,-1,-1):
        if T>=SH[i][0]-1e-6: return i
    return 0
CUT=[max(0,math.ceil(a*30-1e-6)) for a,_,_ in SH]+[NF]; X.CUT=CUT
def frame(i):
    T=i/30; j=max(q for q in range(len(SH)) if CUT[q]<=i); a,b,fn=SH[j]; CUR[:]=[a,b]; f=fn(min(1,(T-a)/(b-a)),T-a,T); d=fn.nm.startswith('sketch') or fn.nm=='title'; f=grade(f,i,not d,not d)
    fi=min(1,T/.9); return tint(f,fi) if fi<1 else f
def render(a,b,o):
    t=o.replace('.mp4','.t.mp4'); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf',os.environ.get('CRF','29.5'),'-aq-mode','3','-rc-lookahead','16','-g','60','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',t],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(t,o)
