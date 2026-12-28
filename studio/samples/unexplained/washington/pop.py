# the pop pass: round every shape with a light from one side, hard shadow steps, ink hatching at the turn, big blacks, colored edge light
import cv2,numpy as np,math,sys; import photo2comic as P,gear; A=P.A; hx=P.hx
S=lambda a:cv2.GaussianBlur(a.astype(np.float32),(0,0),1.)
def inflate(m,R,s=9):
    """puff a flat shape up like a pillow; returns slope x,y"""
    d=cv2.distanceTransform((m>0).astype(np.uint8),cv2.DIST_L2,5); h=np.sqrt(np.clip(1-(1-np.clip(d/R,0,1))**2,0,1))*R; h=cv2.GaussianBlur(h.astype(np.float32),(0,0),s); return cv2.Sobel(h,5,1,0,ksize=3)/8,cv2.Sobel(h,5,0,1,ksize=3)/8
def lamb(m,R,L,s=9,up=.55):
    gx,gy=inflate(m,R,s); n=1/np.sqrt(gx*gx+gy*gy+1); lx,ly=L; q=math.hypot(lx,ly); return (-gx*lx/q-gy*ly/q)*n*1.0+n*up*.0
def detail(g,k=2.4,s=26):
    f=cv2.bilateralFilter(g,11,30,9).astype(np.float32); return np.clip((f-cv2.GaussianBlur(f,(0,0),s))/255*k,-.5,.5)
def hatch(shape,ang,gap,phase=0,wob=1.6):
    h,w=shape; Y,X=np.mgrid[0:h,0:w].astype(np.float32); a=math.radians(ang); u=X*math.cos(a)+Y*math.sin(a); v=-X*math.sin(a)+Y*math.cos(a); r=np.random.default_rng(1); n=cv2.resize(r.normal(0,1,(max(2,h//160),max(2,w//160))).astype(np.float32),(w,h),interpolation=2); t=(u+wob*n+phase)/gap; return np.abs(t-np.round(t))*2     # 0 on the stroke centre
def strokes(tone,lo,hi,pat,wmax=.62):
    """ink lines that are fat at lo and taper away to nothing at hi"""
    w=wmax*np.clip((hi-tone)/(hi-lo),0,1); return np.clip((w-pat)*9+.5,0,1)*(w>.02)
def steps(o,m,tone,T,cols):
    q=np.digitize(cv2.GaussianBlur(tone.astype(np.float32),(0,0),2.2),T); k=m>0
    for i,c in enumerate(cols): o[k&(q==i)]=hx(c)
def put(o,m,c,a=1.): k=(np.clip(m,0,1)*a)[...,None]; return o*(1-k)+np.array(hx(c),np.float32)*k
def grade(o,sat=1.16,con=1.16,piv=92):
    f=o.astype(np.float32); g=f.mean(2,keepdims=True); f=g+(f-g)*sat; f=piv+(f-piv)*con; return np.clip(f,0,255)
def scope48():
    _,lab,nm=P.scope48(); im=cv2.imread(A+'ph_scope48.png'); g=im[...,0]; h,w=g.shape; I=lambda *n:np.isin(lab,[i+1 for i,k in enumerate(nm) if k in n]); Y,X=np.mgrid[0:h,0:w].astype(np.float32); dist=np.hypot(X-1188,Y-694)
    PAL=dict(box=[(40,'080a14'),(74,'0f2347'),(112,'1c5287'),(170,'3f9ad0'),(255,'c9f0ff')],strips=[(60,'160c2c'),(100,'2e1a63'),(150,'4a2f93'),(255,'d9b98a')],shelf=[(60,'150e2a'),(105,'30276a'),(150,'5a4fa8'),(255,'e8cfa0')],paper=[(90,'7a5a2a'),(170,'d9b25e'),(255,'ffe9a0')],side=[(45,'0f0a20'),(95,'2c2160'),(150,'5347a0'),(255,'c5b8ee')],right=[(50,'100c22'),(100,'2c2160'),(150,'5446a4'),(255,'b9aeea')],
      skin=[(255,'e08e58')],hair=[(255,'2a1712')],band=[(70,'10141f'),(130,'4a5b78'),(255,'e8f4ff')],hand=[(255,'e08e58')],shirt=[(255,'dfe2f6')],glass=[(255,'35b45c')],brass=[(80,'5a2c08'),(140,'d0801a'),(255,'ffd84e')],lamp=[(90,'5a0a0e'),(180,'e2261f'),(255,'ff7a4a')])
    o=P.paint(im,lab,nm,PAL).astype(np.float32); D=detail(g)
    # the room falls away into the dark, the scope is the lamp
    bg=I('box','strips','shelf','side','right','paper','brass','band'); fall=np.clip((dist-430)/900,0,1); lit=np.clip(1-(dist-250)/430,0,1); q=np.digitize(fall+.10*D,[.34,.62,.86]); mul=np.array([1.,.74,.50,.32])[q]; mul=S(mul); o=np.where(bg[...,None],o*mul[...,None]*np.stack([1.06*np.ones_like(mul),np.ones_like(mul),.96*np.ones_like(mul)],-1),o)
    ql=S(np.digitize(lit+.25*D,[.30,.62])*.5); bb=np.clip((g.astype(np.float32)-38)/60,0,1)*I('box','side'); o=put(o,ql*bb,'3df08a',.42)
    man=I('skin','hair','band','shirt','hand')
    GR=gear.scope_gear(); a=GR.arr(); ga=S(a[...,3]/255.*~(man|I('glass'))); mg=np.maximum(mul,.62)[...,None]; o=o*(1-ga[...,None])+np.minimum(255,a[...,:3].astype(np.float32)*mg)*(~(man|I('glass')))[...,None]; scope48.gear=GR; scope48.mask=(~man*255).astype(np.uint8)
    # face
    sk=I('skin','band','hair')&~I('shirt'); fa=I('skin'); L=(1.,.42); nl=lamb(sk,210,L,16)+1.5*D+.0012*(X-470)-.05; o_=o.copy(); steps(o_,fa,nl,[-.36,-.02,.34,.74],['35101f','84302a','cc6a3c','f0a06a','ffd2a0']); o=o_
    hatf=strokes(nl,-.62,-.02,hatch(g.shape,58,15))*fa; 
    rim=S(fa&(lamb(sk,44,(1.,.55),4)>.64)); o=put(o,rim,'86f59a',.9)
    # hair: black with brown shine
    hr=I('hair'); hd=detail(g,5.5,14); sh=hatch(g.shape,-34,16,wob=6); hl=np.clip((nl+.9*hd-.02)*3,0,1)*(sh>.45)*hr; o=put(o,S(hr),'0d090e'); o=put(o,S(hl>.35),'6b3a20'); o=put(o,S(hl>.8),'b56a36'); o=put(o,S(hr&(lamb(sk,60,(1.,.3),5)>.66)),'4fc978',.7)
    # shirt
    st=I('shirt'); ns=lamb(st,250,(1.,-.55),22)+3.4*D+.0010*(X-560)-.00042*(Y-900); steps(o,st,ns,[-.62,-.26,.06],['25244f','575aa6','aab2e6','ffffff']); hats=strokes(ns,-.98,-.34,hatch(g.shape,40,19))*st; o=put(o,S(st&(dist<640)&(ns>.02)),'b4f7c6',.8)
    # hand
    hn=I('hand'); nh=lamb(hn,70,(-.1,-1.),9)+2.6*D; steps(o,hn,nh,[-.45,-.12,.30],['5a1c22','b3512f','f0a062','ffe0a8']); hath=strokes(nh,-.80,-.20,hatch(g.shape,70,11))*hn; o=put(o,S(hn&(lamb(hn,34,(-.1,-1.),4)>.62)),'9dffa6',.8)
    # drop shadow of the arm and head on the desk
    M=np.float32([[1,0,-26],[0,1,46]]); ds=cv2.warpAffine((I('hand','shirt')*255).astype(np.uint8),M,(w,h))/255.*(I('box'))*(X>520); o=put(o,S(ds>.5),'06070f',.80)
    c=P.ink(g,black=36)*(1-ga); hk=P.ink(g,black=12); c=np.where(hr|I('band'),hk*.9,c); c=np.maximum.reduce([c,S(hatf),S(hats),S(hath)]); 
    bh=strokes(-fall-.8*D*0,-1.25,-.42,hatch(g.shape,52,13))*bg*(g>40); c=np.maximum(c,S(bh)*.92*(1-.8*ga))
    k=cv2.dilate(man.astype(np.uint8),np.ones((9,9)))-man.astype(np.uint8); c=np.maximum(c,S(k)*.95)
    o=grade(o,1.12,1.10); return P.finish(o,c),lab,nm,c
def seams(h,w):
    "the sleeve drawn as cloth: armhole, rolled cuff, folds"
    from draw2d import Pad,brush,curve
    p=Pad(w,h); c=p.c; B=lambda P_,a,b,z=0.:brush(c,curve(P_,False),a,b,z)
    B([(2588,1718),(2563,1800),(2554,1900),(2560,2010),(2574,2130)],5,16,10)                      # side of the back, in front of the sleeve
    B([(2494,1880),(2518,1902),(2542,1900)],8,5); B([(2492,1968),(2520,1978),(2546,1966)],10,6); B([(2504,2050),(2532,2056),(2556,2042)],8,5)
    B([(2590,2180),(2640,2110),(2716,2060)],13,8); B([(2592,2230),(2662,2196),(2760,2190)],10,8); B([(2560,2360),(2620,2322),(2720,2312)],11,8)
    B([(2868,1650),(2860,1745),(2846,1850)],3,6); B([(2632,1790),(2652,1860),(2700,1916)],7,6)
    return (p.arr()[...,3]>110).astype(np.uint8)
def tower():
    _,lab,nm,Dl=P.tower(); im=cv2.imread(A+'ph_back2.png'); g=im[...,0]; h,w=g.shape; I=lambda *n:np.isin(lab,[i+1 for i,k in enumerate(nm) if k in n]); Y,X=np.mgrid[0:h,0:w].astype(np.float32); D=detail(g,3.2,40)
    st=[(60,'060a1c'),(110,'14305f'),(165,'2f66ad'),(255,'86bcf0')]
    PAL=dict(sky=[(255,'0d2f6e')],ground=[(140,'050918'),(160,'0a1434'),(182,'10224f'),(255,'1c3a78')],wing=[(120,'0e1a3c'),(190,'3f639f'),(255,'b9d6ff')],dc3=[(110,'14244c'),(170,'6f92cc'),(255,'f4faff')],frame=st,sill=[(90,'120d2c'),(150,'3a2f78'),(255,'8478cc')],desk=[(42,'07060f'),(62,'0c2f3a'),(80,'16545f'),(120,'2a9298'),(255,'ffe9b8')],sign=[(70,'0c0918'),(255,'221a48')],machine=[(34,'07060f'),(56,'1a1036'),(95,'35255f'),(255,'8d7ecb')],screen=[(110,'5748a0'),(255,'d7caff')],
      box=[(70,'0e0b1c'),(255,'ffe6a8')],rdesk=[(45,'07060f'),(90,'0c2f3a'),(150,'1d6a74'),(255,'ffe9b8')],paper=[(60,'20183a'),(150,'c08a3e'),(255,'ffe39a')],binoc=[(60,'07060f'),(255,'2c2850')],hand=[(255,'e08e58')],skin=[(255,'e08e58')],hair=[(255,'2a1712')],shirt=[(255,'c9cdee')],arm=[(255,'c9cdee')],elbow=[(255,'e08e58')],chair=[(40,'0e0408'),(75,'4a0a18'),(120,'98182a'),(255,'ff5a55')],dial=[(58,'060a14'),(255,'122a48')],gauge=[(40,'07060f'),(90,'8a4e0a'),(255,'ffc93e')],note=[(255,'ffe28a')],rdial=[(255,'d8fff0')])
    o=P.paint(im,lab,nm,PAL).astype(np.float32)
    ins=I('desk','machine','rdesk','sill','chair','paper','box','screen','gauge','note','dial','rdial','binoc','sign'); f=np.clip((Y-1700)/950,0,1)+.30*np.clip(np.abs(X-1800)/2000-.45,0,1)+.35*D; q=np.digitize(f,[.36,.62,.86]); mul=S(np.array([1.12,.80,.52,.30])[q]); o=np.where(ins[...,None],o*mul[...,None],o)
    man=I('shirt','hair','skin','hand','arm','elbow','chair','binoc'); gm=I('desk','dial','gauge','note','machine','screen','rdesk','rdial','box')|((Y>1760)&I('sill')&(X>1000)&(Y>1905-.0*X)); GR=gear.tower_gear(); a=GR.arr(); ok=(gm&~man); ga=cv2.GaussianBlur(a[...,3]/255.*ok,(0,0),1.); mg=np.maximum(mul,.50)[...,None]; o=o*(1-ga[...,None])+np.minimum(255,a[...,:3].astype(np.float32)*mg)*ok[...,None]; tower.gear=GR; tower.mask=(ok*255).astype(np.uint8)
    L=(-.45,-1.); sh=I('shirt'); ns=lamb(sh|I('arm'),430,L,42)+1.9*D+.00016*(1900-Y); cs=cv2.warpAffine(I('arm').astype(np.uint8),np.float32([[1,0,62],[0,1,46]]),(w,h))>0; sp=2868-.075*(Y-1600); ns=ns-.20*cv2.GaussianBlur((cs&sh).astype(np.float32),(0,0),7)+np.where(X<sp,.10,-.06)*np.clip((2300-Y)/500,0,1); ns=ns+.30*np.clip(1-(Y-(1564+.70*np.abs(X-2790)))/170,0,1); steps(o,sh,ns,[-.40,-.12,.20,.46],['23234f','4c4f93','8f96d2','d6dcf8','ffffff'])
    am=I('arm'); un=sh|am; nu=lamb(un,430,L,42); na=.55*nu+.5*lamb(am,80,(-.55,-.85),12)-.0022*(Y-1890); steps(o,am,na,[-.62,-.26,.10,.40],['23234f','4c4f93','8f96d2','d6dcf8','ffffff']); el=I('elbow'); ne=lamb(el,70,(-.8,-.5),9)-.0012*(Y-2210); steps(o,el,ne,[-.40,-.02,.40],['5a1c24','a84c32','e8935a','ffc487']); bd=np.zeros((h,w),np.uint8); cv2.fillPoly(bd,[np.int32([[2325,2182],[2420,2212],[2520,2192],[2520,2222],[2420,2240],[2325,2212]])],1); o=put(o,S((bd>0)&el),'5a1c24')
    hd=I('skin','hair'); nd=lamb(hd,170,(-.55,-.8),18)+1.3*D; nd=nd+.16*I('skin'); steps(o,I('skin'),nd,[-.42,-.05,.30],['5a1c24','a84c32','e8935a','ffc487']); hn=I('hand'); nh=lamb(hn,60,L,9)+1.5*D; steps(o,hn,nh,[-.35,.1],['5a1c22','c0663c','ffc487'])
    hr=I('hair'); hdt=detail(g,6,22); pat=hatch(g.shape,-62,22,wob=9); hl=np.clip((nd+.8*hdt+.05)*2.4,0,1)*(pat>.42)*hr; o=put(o,S(hr),'0d090e'); o=put(o,S(hl>.35),'5b2f1c'); o=put(o,S(hl>.85),'a05e30')
    # orange edge light from the sky, on everything that faces the window
    for nme,R,th in((('hair','skin'),60,.60),(('shirt',),70,.62),(('arm',),70,.62),(('elbow',),24,.62),(('chair',),46,.60),(('hand',),26,.6),(('binoc',),20,.5)): m=I(*nme)&((X<2790-1.1*(Y-1560))|(Y>1900)|(nme[0]!='shirt')); mm=I('hair','skin') if nme[0]=='hair' else I('shirt','arm') if nme[0] in('shirt','arm') else m; o=put(o,cv2.GaussianBlur((m&(lamb(mm,R,(-.7,-1.),6)>th)).astype(np.float32),(0,0),1.6),'ffa23a',.95)
    ed=I('desk','rdesk','sill','machine','dial','gauge','note','chair','screen'); top=ed&~(cv2.warpAffine(ed.astype(np.uint8),np.float32([[1,0,0],[0,1,15]]),(w,h),borderMode=1)>0)&(Y>1600); o=put(o,cv2.GaussianBlur(top.astype(np.float32),(0,0),1.6),'ff9a3a',.9)
    c=P.ink(g,sig=2.6,black=30); c[I('sky')]=0; c*=(1-ga); c[(I('desk','dial','gauge','note'))&(Y>1770)]=0; c[am|el]=0; k=P.ink(g,sig=3.2,black=5); gr=I('ground'); c[gr]=k[gr]*.85; 
    H=lambda t,a,b,ang,gap,m:cv2.GaussianBlur((strokes(t,a,b,hatch(g.shape,ang,gap,wob=3))*m).astype(np.float32),(0,0),1.3)
    c=np.maximum.reduce([c,H(ns,-.75,-.16,52,30,sh),H(nd,-.7,-.02,48,20,I('skin')),H(-f,-1.2,-.40,58,24,ins&(g>44)&(ga<.5)),H(na,-.95,-.30,52,28,am),H(ne,-.7,-.05,48,18,el)]); man=(sh|hd|hn|am|el).astype(np.uint8); k=cv2.dilate(man,np.ones((15,15)))-man; k=np.maximum(k,seams(h,w)); c=np.maximum(c,cv2.GaussianBlur(k.astype(np.float32),(0,0),1.6))
    o=grade(o,1.10,1.08); return P.finish(o,c),lab,nm,c
def crew():
    "the drawn radar crew: the scope becomes the only lamp, so the room and the tops of the men fall into shadow"
    im=cv2.imread(A+'crew.png'); h,w=im.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); hv=cv2.cvtColor(cv2.bilateralFilter(im,7,30,5),cv2.COLOR_BGR2HSV); H_,Sa,V=[hv[...,i].astype(int) for i in range(3)]; o=im.astype(np.float32); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    glass=np.zeros((h,w),np.uint8); cv2.fillPoly(glass,[np.int32([[40,1152],[60,1010],[240,950],[480,915],[738,903],[1050,915],[1300,955],[1460,1000],[1600,1152]])],1); green=(H_>45)&(H_<82)&(Sa>70)&(glass>0); green=cv2.morphologyEx(green.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0
    wall=(H_>118)&(H_<150)&(Sa>70)&(V>38)&(V<150); wall=cv2.morphologyEx(wall.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0; wb=np.zeros((h,w),np.uint8); cv2.fillPoly(wb,[np.int32([[1560,330],[1640,352],[1740,392],[1850,470],[1930,590],[1985,740],[2003,830],[1960,905],[1800,962],[1700,960],[1560,700]])],1); wall&=wb==0
    d=np.hypot((X-760)/1.25,Y-1000); f=(d-430)/800; q=np.digitize(f,[.22,.50,.80]); mul=S(np.array([1.10,.72,.46,.28])[q]); W_=S(wall)[...,None]; o=o*(1-W_)+W_*o*mul[...,None]*np.array([1.05,.95,1.0])
    GR=gear.rack_gear(); a=GR.arr(); lm=np.zeros((h,w),np.uint8); lm[120:475,0:176]=1; wa=cv2.morphologyEx(((wall)|(cv2.dilate(wall.astype(np.uint8),np.ones((5,5)))>0)&(g<60)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); wa=wa&(cv2.erode(1-((V>140)|(H_<20)&(Sa>70)&(V>70)).astype(np.uint8),np.ones((5,5)))); top=78+.00006*(X-1024)**2; box_=np.zeros((h,w),np.uint8); cv2.fillPoly(box_,[np.int32([[1260,560],[1270,535],[1400,530],[1420,640],[1440,650],[1440,720],[1240,720]])],1); wa=(wa>0)&(X>192)&(Y>top)&(Y<640)&(box_==0); ex=np.zeros((h,w),np.uint8); cv2.fillPoly(ex,[np.int32([[1957,515],[2048,515],[2048,640],[1998,640],[1978,580]])],1); cv2.fillPoly(ex,[np.int32([[1915,95],[2048,95],[2048,520],[1960,515],[1935,440]])],1); wa=wa|((ex>0)&(Y<640)&(Y>top)); ok=wa|((lm>0)&(a[...,3]>0)); crew.gear=GR; crew.mask=(ok*255).astype(np.uint8)
    ga=cv2.GaussianBlur(a[...,3]/255.*ok,(0,0),.7); q2=np.digitize(f,[.22,.50,.80]); mg=S(np.array([.92,.70,.50,.36])[q2]); mg=np.where(lm>0,.9,mg)[...,None]; o=o*(1-ga[...,None])+a[...,:3].astype(np.float32)*mg*ok[...,None]
    sh=((V>140)&(Sa<62)&~green&(Y>225)&(Y<1000)); bk=np.zeros((h,w),np.uint8); cv2.fillPoly(bk,[np.int32([[1560,330],[1640,352],[1740,392],[1850,470],[1930,590],[1985,740],[2003,830],[1960,905],[1800,962],[1700,960],[1560,700]])],1); bk=(bk>0)&(V>88)&~((H_<20)&(Sa>70)); sh=sh|bk; n,lab,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(sh.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))); keep=np.isin(lab,[i for i in range(1,n) if st[i,4]>1500]); sh=(keep&(V>90))|bk; sh=cv2.medianBlur(sh.astype(np.uint8),7)>0
    md=cv2.GaussianBlur(g,(0,0),3).astype(np.float32)/255; tone=.95-(860-Y)/760-.28*np.clip(np.abs(X-740)/900,0,1)+np.where(bk,.9*(md-.68),1.5*(md-.86)); tone=cv2.GaussianBlur(tone.astype(np.float32),(0,0),3); qs=np.digitize(tone,[.05,.36,.66]); M=np.array([[.62,.36,.36],[.86,.62,.60],[1.0,.86,.84],[1.02,1.03,1.0]]); mm=np.stack([S(M[qs][...,i]) for i in range(3)],-1); K=S(sh)[...,None]; o=o*(1-K)+K*o*mm
    sk=((H_<20)&(Sa>70)&(V>110)&~green); ts=.95-(700-Y)/900+1.3*(md-.62); ts=cv2.GaussianBlur(ts.astype(np.float32),(0,0),3); qk=np.digitize(ts,[.30,.62]); Mk=np.array([[.62,.52,.62],[.88,.84,.90],[1.02,1.05,1.05]]); mk=np.stack([S(Mk[qk][...,i]) for i in range(3)],-1); K=S(sk)[...,None]; o=o*(1-K)+K*o*mk
    o=put(o,S(sh&(Y>640)&(np.hypot((X-740)/1.5,Y-1010)<330)),'b8ffcf',.42)
    c=np.maximum.reduce([strokes(-f,-1.0,-.36,hatch((h,w),52,11),.55)*wall*(1-ga),strokes(tone,-.45,.22,hatch((h,w),46,10),.55)*sh,strokes(ts,-.1,.40,hatch((h,w),60,9),.45)*sk]); c=cv2.GaussianBlur(c.astype(np.float32),(0,0),.7); c[green]=0
    o2=grade(o,1.16,1.20,84); o=np.where(green[...,None],im,o2); return P.finish(o,c),c
if __name__=='__main__':
    for n in sys.argv[1:]: o=globals()[n]()[0]; cv2.imwrite(A+'pop_'+n+'.png',o); s=1500/o.shape[1]; cv2.imwrite('/tmp/'+n+'.jpg',cv2.resize(o,None,fx=s,fy=s,interpolation=3))
