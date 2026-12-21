import sys,json; sys.path.insert(0,'/root/vt/manga/tools'); from mlib import *; from ink import ink; import cairocffi as cairo
from mlib import _c,_noise,_jp
WJ=json.load(open(M+'vo/words.json')); WD=WJ['words']; TOT=WJ['total']
# ---------- sprites: 3D renders -> ink, cached
LV=dict(run=(.26,.62,6),leap=(.26,.62,6),strike=(.26,.62,6),swing=(.26,.62,6),flung=(.26,.62,6),helm=(.2,.6,8),chest=(.10,.36,6),bsword=(.05,.42,7))
def spr(n,f):
    k=('spr',n,f)
    if k not in _c:
        p=M+f'lay/s_{n}_{f:03d}.png'
        if not os.path.exists(p): cv2.imwrite(p,ink(cv2.imread(M+f'r3/{n}_{f:03d}.png',-1),*LV[n]))
        _c[k]=cv2.imread(p,-1)
        if n=='chest': _c[k][...,:3]=cv2.merge([_c[k][...,0]]*3)
    return _c[k]
run=lambda t:spr('run',int(t*15)%10*2)
# ---------- the bridge at night (own drawing)
def tone(cv,y0,y1,pitch=13,r0=5.4,r1=1.,col=INK):
    for j,y in enumerate(range(int(y0),int(y1),pitch)):
        r=lerp(r0,r1,(y-y0)/(y1-y0))
        for x in range((j%2)*pitch,W+pitch,pitch*2): cv2.circle(cv,(x*16,y*16),int(r*16),col,-1,cv2.LINE_AA,4)
def ridge(seed,hh,shade,n=3400):
    """jagged peaks: lit side paper white, shaded side black or hatched, ridge lines running down from every peak"""
    k=('ridge',seed)
    if k not in _c:
        g=np.random.default_rng(seed); xs=[0]; 
        while xs[-1]<n: xs.append(xs[-1]+g.uniform(110,250))
        hs=[g.uniform(.08,.35)*hh if i%2==0 else g.uniform(.55,.98)*hh for i in range(len(xs))]; im=np.zeros((hh,n,4),np.uint8); X=[];Yy=[]
        for i in range(len(xs)-1):
            m=9; f=np.linspace(0,1,m,endpoint=False); y=np.interp(f,[0,1],[hs[i],hs[i+1]])+np.r_[0,g.normal(0,hh*.022,m-1)]; X+=list(xs[i]+f*(xs[i+1]-xs[i])); Yy+=list(y)
        P=np.float32(np.c_[X,Yy]); poly=np.vstack([P,[[P[-1,0],hh],[0,hh]]]).astype(np.int32); cv2.fillPoly(im,[poly],(*PAP,255),cv2.LINE_AA); al=im[...,3].copy()
        for i in range(0,len(xs)-1,2):   # shaded face to the right of each peak, with a broken edge
            x0,y0=xs[i],hs[i]; q=[(x0,y0)]; x,y=x0,y0
            while y<hh: y+=g.uniform(16,46); x+=g.uniform(-26,34); q.append((x,y))
            nx=xs[min(i+1,len(xs)-1)]; top=[(a,b) for a,b in P if x0<a<=nx]; pl=np.int32(q[::-1]+top+[(nx,hs[min(i+1,len(hs)-1)]),(nx+30,hh)])
            if shade=='black': cv2.fillPoly(im,[pl],(*INK,255),cv2.LINE_AA)
            else:
                z=np.zeros((hh,n),np.uint8); cv2.fillPoly(z,[pl],255); h2=np.zeros((hh,n,3),np.uint8); h2[:]=PAP
                for c in range(int(x0-hh),int(nx+hh),13): cv2.line(h2,(c,0),(c+hh,hh*2),INK,5,cv2.LINE_AA)
                im[z>0,:3]=h2[z>0]
            for _ in range(9):   # rock strokes on the lit side
                f=g.random(); xx=lerp(x0,xs[max(i-1,0)],f); yy=lerp(y0,hs[max(i-1,0)],f)+g.uniform(14,60); L=g.uniform(30,120); cv2.line(im,(int(xx),int(yy)),(int(xx-L*.35),int(yy+L)),(*INK,255),int(g.integers(2,5)),cv2.LINE_AA)
        im[...,3]=al; cv2.polylines(im,[P.astype(np.int32)],False,(*INK,255),7,cv2.LINE_AA); _c[k]=im
    return _c[k]
def stone(i):
    k=('stone',i)
    if k not in _c:
        g=np.random.default_rng(50+i); im=np.zeros((92,132,4),np.uint8); p=np.int32([(8+g.integers(0,7),8+g.integers(0,8)),(124-g.integers(0,7),8+g.integers(0,8)),(124-g.integers(0,6),84-g.integers(0,8)),(8+g.integers(0,6),84-g.integers(0,8))]); cv2.fillPoly(im,[p],(*PAP,255),cv2.LINE_AA)
        for q in range(16): y=int(50+q*2.4); x=g.integers(8,60); cv2.line(im,(int(x+q*2.0),y),(122,y-int(g.integers(0,5))),(*INK,255),2,cv2.LINE_AA)
        for q in range(5): x,y=g.integers(20,110),g.integers(18,46); cv2.line(im,(int(x),int(y)),(int(x+g.integers(8,22)),int(y+g.integers(-3,4))),(*INK,255),2,cv2.LINE_AA)
        cv2.polylines(im,[p],True,(*INK,255),6,cv2.LINE_AA); _c[k]=im
    return _c[k]
def bridge(cv,t,kx=560,feet=1290,end=1e9,v=640,brk=150):
    """stones scroll left; every stone the knight has passed drops away"""
    X=v*t; g0=2300
    for r in range(5):
        for i in range(int((X-900)//118),int((X+W+200)//118)+1):
            wx=i*118+(59 if r%2 else 0); sx=wx-X; h=hash((i,r))%97/97
            if wx>end: continue
            col=(i*118)%708
            if r>=2 and not (r-1)*52<abs(col-354)-0 and abs(col-354)<300-(r-2)*70: continue     # arch gaps
            y=feet+34+r*74; tf=(kx-brk-60*h-sx)/v-.04*r
            if tf>0: sx+=(-40+120*h)*tf; y+=g0*tf*tf/2; a=(h-.5)*620*tf
            else: a=0
            if y<H+90 and -90<sx<W+90: paste(cv,stone((i*5+r*3)%8),sx,y,1,a)
    for i in range(6):   # dust where it breaks
        q=(t*3+i/6)%1; cv2.circle(cv,(int(kx-brk-60-q*300+i*13),int(feet+60+i*34-q*60)),int(12+q*46),PAP,-1,cv2.LINE_AA); cv2.circle(cv,(int(kx-brk-60-q*300+i*13),int(feet+60+i*34-q*60)),int(12+q*46),INK,4,cv2.LINE_AA)
def night(t,mx=590,my=800,mr=430,zoom=1.):
    k='sky'
    if k not in _c:
        s=np.full((H,W,3),INK,np.uint8); g=np.random.default_rng(1)
        for _ in range(240): cv2.circle(s,(int(g.integers(0,W)),int(g.integers(0,1300))),int(g.integers(1,4)),PAP,-1,cv2.LINE_AA)
        _c[k]=s
        m=np.zeros((1000,1000,4),np.uint8); cv2.circle(m,(500,500),480,(*PAP,255),-1,cv2.LINE_AA); g=np.random.default_rng(8)
        for _ in range(13):
            a,r=g.random()*6.28,g.uniform(60,430); x,y,R=int(500+math.cos(a)*r),int(500+math.sin(a)*r),int(g.uniform(14,60))
            if math.hypot(x-500,y-500)+R>455: continue
            cv2.ellipse(m,(x,y),(R,int(R*.9)),0,120,330,(*INK,255),3,cv2.LINE_AA)
            for q in range(3): cv2.ellipse(m,(x,y),(int(R*(.86-.14*q)),int(R*(.76-.14*q))),0,190,280,(*INK,255),2,cv2.LINE_AA)
        _c['moon']=m
    cv=_c['sky'].copy(); paste(cv,_c['moon'],mx,my,mr/480); return cv
def mountains(cv,t,v=1.):
    for sd,hh,sh,sp,y in((21,420,'hatch',26,900),(33,430,'black',70,1080)):
        im=ridge(sd,hh,sh); x=(t*sp*v)%1200; paste(cv,im,1700-x,y+hh/2)
    cv[1470:]=INK; g=np.random.default_rng(12); xo=(t*110*v)%1400
    for i in range(64):
        x=g.random()*1400-xo; x=x+1400 if x<-80 else x; hh=g.uniform(60,190); yb=1480
        for k in range(4): w=hh*(.10+.075*k); y=yb-hh+k*hh*.22; tri(cv,[(x,y),(x-w,y+hh*.34),(x+w,y+hh*.34)],INK)
def grey(im): return im
def shot_run(t,chase=False,t0=0.):
    s=t if not chase else t-41.05+20; cv=night(s,600-6*(s%20),790); mountains(cv,s); kx=540+30*math.sin(s*.9)+(130 if chase else 0)
    if chase:
        u=out((t-41.1)/.45); hb=22*math.sin(t*9.4); paste(cv,_c['headA1'],lerp(-560,150,u)+22*math.sin(t*4.7),965+hb,.84,3*math.sin(t*9.4+1),key='headA1')
    bridge(cv,s,kx,1290); streaks(cv,0,int(t*15),16,PAP,7,(300,900)); paste(cv,run(s),kx-15,1300,1.12,anchor=(.5,.835)); streaks(cv,0,int(t*15)+99,9,INK,16,(500,1300),clear=430)
    return cv
def shot_leap(t):
    u=(t-3.12); cv=night(t,560,760,560+40*u); mountains(cv,t,.4); x=lerp(300,660,out(u/1.25)); y=1040-250*math.sin(min(1,u/1.35)*2.1)
    bridge(cv,1.2+u*.18,300-420*u,1500,end=640*(1.2+u*.18)+330-260*u,v=640); debris(cv,250,1480,u*.55+.02,5,20,700,1200,(12,46)); radial(cv,x,y,560,int(t*15),70,PAP,.012); radial(cv,x,y,700,int(t*15)+5,60,INK,.016)
    paste(cv,spr('leap',min(26,int(u*15)*2)),x,y,1.25+.12*u,-6+9*u); return cv
def helmview(w,h,cx=.42,cy=.38,z=1.5,f=0,bg='streak',t=0.,glint=None):
    im=np.full((h,w,3),PAP if bg!='dark' else INK,np.uint8)
    if bg=='streak': streaks(im,0,int(t*15),60,INK,14,(300,1200))
    elif bg=='rays': radial(im,w/2,h/2,min(w,h)*.55,int(t*8),80,INK,.02)
    paste(im,spr('helm',f),w/2+(.5-cx)*1000*z,h/2+(.5-cy)*1000*z,z)
    if glint is not None and 0<glint<1:
        k=math.sin(glint*math.pi); gx,gy=w/2+(.42-cx)*1000*z,h/2+(.42-cy)*1000*z
        for a,L in((0,300),(90,210),(45,90),(135,90)): c,s=math.cos(math.radians(a+glint*20)),math.sin(math.radians(a+glint*20)); L*=k; tri(im,[(gx-c*L,gy-s*L),(gx-s*11,gy+c*11),(gx+c*L,gy+s*L),(gx+s*11,gy-c*11)],PAP)
    return im
def s_hill(t):
    u=ease((t-4.3)/2.3); z=lerp(1.5,.80,u) if t<6.6 else .80+.02*(t-6.6); cy=lerp(2420,1215,u); d=dep('hill'); sx=math.sin((t-4.3)*.8)
    cv=view(lay('hillfull',False),864+30*sx,cy,z,d=d,dx=70*sx,dy=60*(u-.5),dz=.05*u)
    g=np.random.default_rng(3)
    for i in range(46):   # dust in the light
        x,y=g.random()*W,g.random()*H; p=(t*.12*(1+g.random())+g.random())%1; cv2.circle(cv,(int(x+30*math.sin(t+i)),int((y-p*400)%H)),int(g.integers(2,6)),PAP,-1,cv2.LINE_AA)
    panel(cv,[(70,860),(1010,800),(1010,1370),(70,1430)],lambda w,h:view(lay('chestC',False),720+18*sx,520,.74+.03*(t-6.5),w,h),t,6.5,(700,-60))
    panel(cv,[(70,800),(1010,860),(1010,1430),(70,1370)],lambda w,h:view(lay('swordsC',False),840-60*(t-8.3),540,.66,w,h),t,8.24,(-700,60)); return cv
def eyeimg(t,w,h):
    k='eyec'
    if k not in _c: 
        e=lay('eyeskin',False).copy(); m=lay('eyemask',False)[...,0]; ir=lay('iris',False).copy(); q=np.zeros(ir.shape[:2],np.uint8); cv2.ellipse(q,(438,392),(108,330),0,0,360,255,-1); cv2.circle(q,(185,242),122,255,-1); ir=cv2.inpaint(cv2.resize(ir,(430,420)),cv2.resize(q,(430,420),interpolation=cv2.INTER_NEAREST),7,cv2.INPAINT_TELEA); D=470; ii=cv2.resize(ir,(D,D),interpolation=cv2.INTER_AREA); cx,cy=590,345; b=e.copy(); x0,y0=cx-D//2,cy-D//2; b[y0:y0+D,x0:x0+D]=ii; hs=cv2.cvtColor(b,cv2.COLOR_BGR2HSV)
        gl=cv2.dilate(m,np.ones((3,3),np.uint8)); _c[k]=(e,b,cv2.GaussianBlur(gl,(0,0),1.2),cx,cy)
    e,b,m,cx,cy=_c[k]; b=b.copy(); n=lerp(62,20,out((t-10.75)/.12)) if t>10.75 else 62
    cv2.ellipse(b,(cx,cy),(int(n)+6,150),0,0,360,(6,0,60),-1,cv2.LINE_AA); cv2.ellipse(b,(cx,cy),(int(n),142),0,0,360,(6,4,6),-1,cv2.LINE_AA); cv2.circle(b,(cx-62,cy-46),20,PAP,-1,cv2.LINE_AA)
    im=e.copy(); blend(im,0,0,b,m); o=out((t-9.95)/.30); 
    if o<1:   # eyelids: squash the eye shut and pull the skin over it
        Y,X=np.mgrid[0:im.shape[0],0:im.shape[1]].astype(np.float32); hh=112.; r=np.exp(-((X-cx)/190)**4); half=hh*r; c=half*o+2; dy=Y-cy; inside=np.abs(dy)<c; src=np.where(inside,dy/np.maximum(c,1)*np.maximum(half,1),np.sign(dy)*(half+(np.abs(dy)-c)*np.maximum(.2,(330-half)/np.maximum(330-c,1)))); im=cv2.remap(im,X,cy+src.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if o<.02: cv2.ellipse(im,(cx,cy),(190,5),0,0,360,INK,-1,cv2.LINE_AA)
    return view(im,cx+10,cy+4,lerp(1.18,1.55,ease((t-9.5)/1.6)),w,h)
def s_eye(t):
    cv=np.full((H,W,3),INK,np.uint8)
    if t>9.42: panel(cv,[(0,560),(W,500),(W,1240),(0,1300)],lambda w,h:eyeimg(t,w,h),t,9.42,(0,0),10,bc=PAP)
    g=np.random.default_rng(7)
    for i in range(40): x=g.random()*W; q=max(0,t-10.0-g.random()*.5); y=-20+1500*q*q*g.uniform(.6,1.2); cv2.circle(cv,(int(x),int(y)),int(g.integers(3,10)),PAP,-1,cv2.LINE_AA) if q>0 else None
    gg=sfx('ゴゴゴゴ',[210,230,250,280],step=(.80,.10),edge2=(12,10,12)); pop(cv,gg,520,330,t,10.05,11.2,.95,-4,9); pop(cv,gg,560,1735,t,10.2,11.2,.62,4,9); return cv
def s_reveal(t):
    u=(t-11.05); r=out((u-.25)/.2)*(1-ease((u-1.6)/.4)); z=.66+.022*u+.03*r; d=dep('revealbg'); cv=view(lay('revealbg',False),864+10*math.sin(u*2),1440-40*out(u/.6),z,d=d,dx=46*math.sin(u*1.5),dy=-70*r,dz=.10*r)
    if u<1.7: radial(cv,545,700,840,int(t*15),60,INK,.013)
    K=flutter(lay('knightB'),t,460,190,-1,22+16*r,.02,10,330); paste(cv,K,552-26*math.sin(u*1.5),1500+16*u,1.02+.05*u,key=None,anchor=(.5,.5))
    pop(cv,sfx('ガオオオ',[300,330,370,430],step=(.80,.06)),540,175,t,11.35,12.95,.70,-4,12); pop(cv,sfx('ROAAAR!',[120]*7,step=(.52,0),ow=9),850,800,t,11.42,12.95,.72,-6,8); return cv
def s_fire(t):
    cv=np.full((H,W,3),PAP,np.uint8); u=t-13.05
    k=1-out((t-13.9)/.17); R=lambda a,b:int(lerp(a,b,k))
    def top(w,h):
        im=np.full((h,w,3),INK,np.uint8); streaks(im,.12,int(t*15),60,PAP,5,(300,900)); l=out(u/.3); f=out((u-.18)/.3); S=lerp(.86,1.02,k); hx,hy=lerp(-250,lerp(330,300,k),l)+7*math.sin(t*40)*f,lerp(418,840,k)+5*math.cos(t*37)*f; paste(im,_c['headA2'],hx,hy,S,3-5*l,key='headA2')
        if f>0: firebreath(im,t,hx+302*S/.86,hy+148*S/.86,.10,f*760,.34,46,3)
        return im
    def bot(w,h):
        q=t-13.9; im=np.full((h,w,3),INK,np.uint8); firestream(im,t,.04,40,5,(360,760),(90,190),1900); sh=6*math.sin(t*43); paste(im,flutter(lay('knightS'),t,560,420,1,30,.012,13,420),w*.60+sh+q*16,h*.56,.80,-3+sh*.1)
        firestream(im,t,-.05,16,8,(340,700),(70,150),2300,(.80,1.06),.12); firestream(im,t,.03,9,9,(300,620),(50,120),2300,(-.06,.08),.12); debris(im,w*.33,h*.55,(t*2.3)%1*.4,int(t*2.3),18,900,300,(4,13),PAP); return im
    panel(cv,[(24,40),(1056,40),(1056,R(760,1880)),(24,R(930,1880))],top,t,13.05,(-900,0)); tri(cv,[(0,948),(W,778),(W,H),(0,H)],PAP) if t>13.95 else None; panel(cv,[(24,966),(1056,796),(1056,1880),(24,1880)],bot,t,13.9,(900,0)); pop(cv,sfx('ゴォォォ',[250,190,200,220],step=(.82,-.08)),760,150,t,13.35,15.65,.62,6,8); return cv
def s_through(t):
    u=t-15.65; cv=np.full((H,W,3),INK,np.uint8); firestream(cv,t,.02,54,11,(420,900),(110,250),2100); x=lerp(-150,620,out(u/1.5)) if u<1.35 else 560+900*(u-1.35)**1.4; radial(cv,x,900,560,int(t*15),44,INK,.014); paste(cv,run(t*1.15),x,960,lerp(1.1,1.5,ease(u/1.7)))
    firestream(cv,t,-.03,22,12,(420,900),(120,240),3000,(.74,1.04),.12); firestream(cv,t,.03,12,13,(420,800),(90,190),3000,(-.05,.10),.12); return cv
def blade(L=760,w=44,cut=None):
    k=('blade',L,cut)
    if k not in _c:
        im=np.zeros((w*4+60,L+260,4),np.uint8); y=im.shape[0]//2; x0=210; body=np.float32([(x0,y-w/2),(x0+L*.86,y-w*.40),(x0+L,y),(x0+L*.86,y+w*.40),(x0,y+w/2)]); m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[(body*16).astype(np.int32)],255,cv2.LINE_AA,4); im[...,:3]=PAP; low=np.float32([(x0,y),(x0+L,y),(x0+L*.86,y+w*.4),(x0,y+w/2)]); cv2.fillPoly(im,[(low*16).astype(np.int32)],(60,58,60,255),cv2.LINE_AA,4)
        for i in range(40): x=x0+20+i*L*.86/40; cv2.line(im,(int(x),y-3),(int(x+16),y-int(w*.34)),(*INK,255),2,cv2.LINE_AA) if i%3 else None
        im[...,3]=m; pl=[(body*16).astype(np.int32)]; cv2.polylines(im,pl,True,(*INK,255),6,cv2.LINE_AA,4); cv2.line(im,(x0,y),(x0+int(L*.95),y),(*INK,255),4,cv2.LINE_AA)
        cv2.rectangle(im,(x0-22,y-92),(x0+6,y+92),(*INK,255),-1,cv2.LINE_AA); cv2.rectangle(im,(x0-16,y-82),(x0-6,y+82),(*PAP,255),-1,cv2.LINE_AA); cv2.rectangle(im,(x0-170,y-16),(x0-20,y+16),(*INK,255),-1,cv2.LINE_AA); [cv2.line(im,(x0-160+i*18,y+13),(x0-150+i*18,y-13),(*PAP,255),3,cv2.LINE_AA) for i in range(8)]; cv2.circle(im,(x0-182,y),24,(*INK,255),-1,cv2.LINE_AA); cv2.circle(im,(x0-186,y-5),12,(*PAP,255),-1,cv2.LINE_AA)
        if cut:
            z=np.zeros(im.shape[:2],np.uint8); xc=x0+int(L*.52); jag=[(xc,0),(xc-16,y-20),(xc+22,y-8),(xc-10,y+4),(xc+18,y+16),(xc,im.shape[0])]; side=[(0,0)]+jag+[(0,im.shape[0])] if cut=='hilt' else jag+[(im.shape[1],im.shape[0]),(im.shape[1],0)]; cv2.fillPoly(z,[np.int32(side)],255,cv2.LINE_AA); im[...,3]=cv2.min(im[...,3],z)
        _c[k]=im
    return _c[k]
def s_clash(t):
    cv=np.full((H,W,3),PAP,np.uint8); u=t-17.35; b=t-19.2; sn=t-20.55
    k=1-out((t-19.2)/.17); R=lambda a,b:int(lerp(a,b,k))
    def top(w,h):
        im=np.full((h,w,3),PAP,np.uint8); streaks(im,.35,int(t*15),110,INK,15,(500,1500)); q=min(18,int(max(0,u-.55)/.045)//2*2); S=lerp(1.,1.42,k); y0=lerp(430,880,k); paste(im,spr('swing',q),w*.42+26*u,y0+50*S,1.12*S)
        e=(u-.62)/.40
        if 0<e<1.6:   # sword arc
            a0=-150; a1=a0+185*out(e); c=(w*.46,y0); fade=1-max(0,(e-1)/.6); po=[(c[0]+math.cos(math.radians(a))*470*S,c[1]+math.sin(math.radians(a))*440*S) for a in np.linspace(a0+160*(1-fade),a1,30)]; pi=[(c[0]+math.cos(math.radians(a))*S*(470-150*math.sin((i/29)*math.pi)*fade),c[1]+math.sin(math.radians(a))*S*(440-140*math.sin((i/29)*math.pi)*fade)) for i,a in enumerate(np.linspace(a0+160*(1-fade),a1,30))]; P=po+pi[::-1]; tri(im,P,PAP); cv2.polylines(im,[np.int32(np.float32(P)*16)],True,INK,6,cv2.LINE_AA,4)
        return im
    def bot(w,h):
        im=np.full((h,w,3),INK,np.uint8); radial(im,w*.36,h*.52,250,int(t*15),110,PAP,.016); l=out(b/.22); j=0 if sn<0 else 1; tr=7*math.sin(t*46)*(sn<0)*(b>.25); hx=lerp(w+500,w*.60,l)+tr; paste(im,_c['headB1'],hx,h*.47,1.06,-5+4*l,key='headB1')
        if sn<0: 
            paste(im,blade(),lerp(-380,w*.27,out((b+.1)/.3))+tr,h*.655,1.05,-7,anchor=(.5,.5)); m=lay('jawtop') if False else None
            paste(im,_c['fangs'],hx,h*.47,1.06,-5+4*l,key='fangs')
        else: paste(im,blade(cut='hilt'),w*.27-260*sn,h*.655+240*sn*sn,1.05,-7-60*sn); paste(im,blade(cut='tip'),w*.27+60*sn,h*.655-900*sn+1500*sn*sn,1.05,-7+700*sn); debris(im,w*.38,h*.64,sn,4,26,1300,900,(5,22),PAP)
        return im
    panel(cv,[(24,40),(1056,40),(1056,R(900,1880)),(24,R(740,1880))],top,t,17.35,(-900,0)); tri(cv,[(0,755),(W,918),(W,H),(0,H)],PAP) if t>19.25 else None; panel(cv,[(24,776),(1056,936),(1056,1880),(24,1880)],bot,t,19.2,(900,0)); pop(cv,sfx('ブンッ',[260,220,150],step=(.8,.1)),800,190,t,17.98,19.2,.8,8,5); pop(cv,sfx('バキッ',[340,380,220],step=(.84,0),fill=RED,edge2=PAP),470,1080-60,t,20.55,21.4,1.0,-8,14)
    if 0<=sn<.07: cv=flash(cv)
    return cv
def slashes(cv,u,x0,y0,x1,y1,n=4,gap=95,wd=46):
    for i in range(n):
        o=(i-(n-1)/2)*gap; e=min(1,max(0,u*1.6-.12*i)); f=max(0,1-max(0,u-.8)/.6); dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L; a=(x0+nx*o,y0+ny*o); b=(a[0]+dx*e,a[1]+dy*e); m=((a[0]+b[0])/2+nx*18,(a[1]+b[1])/2+ny*18); w=wd*f
        P=[a,(m[0]-nx*w/2,m[1]-ny*w/2),b,(m[0]+nx*w/2,m[1]+ny*w/2)]; tri(cv,[(a[0]-dx/L*20,a[1]-dy/L*20),(m[0]-nx*(w/2+9),m[1]-ny*(w/2+9)),(b[0]+dx/L*20,b[1]+dy/L*20),(m[0]+nx*(w/2+9),m[1]+ny*(w/2+9))],INK); tri(cv,P,PAP)
def s_swipe(t):
    u=t-21.4; w0=t-22.72; cv=np.full((H,W,3),PAP,np.uint8)
    if w0<0:
        streaks(cv,2.55,int(t*15),110,INK,18,(700,1900)); fl=out((u-.42)/.9); 
        if u>.36: paste(cv,spr('flung',int(t*15)%8*2),lerp(700,440,fl),lerp(900,860,fl),lerp(1.0,1.25,fl),-10-50*fl)
        else: paste(cv,spr('strike',0) if False else _c['knightS_s'],640,1000,.62)
        q=u/.52; cx=lerp(1500,-420,min(1.3,q)); cy=lerp(330,1330,min(1.3,q)); paste(cv,lay('claw'),cx,cy,1.75,18-34*min(1,q),key='claw'); slashes(cv,(u-.22)/.45,1080,360,60,1240) if u>.22 else None
        pop(cv,sfx('ザシュッ',[260,200,170,140],step=(.82,.08)),700,230,t,21.7,22.72,.9,-6,8)
    else:
        cv=view(lay('hillfull',False),1470,760,2.25,rot=.5)
        a=out(w0/.12); cracks(cv,560,800,a,3,17,1000); cracks(cv,560,800,a*.94,3,17,1000,PAP) if False else None; cv2.ellipse(cv,(560,800),(int(250*a),int(230*a)),0,0,360,INK,-1,cv2.LINE_AA); paste(cv,spr('flung',6),585,830+30*max(0,w0-.3),1.12,-38); debris(cv,560,800,w0+.03,9,40,1500,1900,(12,60)); puffs(cv,560,1130,w0+.03,8,20,820,(40,100),.30); pop(cv,sfx('ドゴォン',[380,330,240,330],step=(.80,.05),edge2=PAP),540,330,t,22.74,23.62,.92,-6,16)
        if w0<.07: cv=flash(cv)
    return cv
def s_quiet(t):
    cv=np.full((H,W,3),INK,np.uint8); u=t-23.62
    if t>24.95:   # two eyes in the dark
        e=min(1,(t-24.95)/.5); f=view(lay('reveal_l',False),900,850,1.25+.03*u,W,620); hs=f.astype(int); r=np.clip((hs[...,2]-hs[...,0]-60)/60.,0,1)[...,None]; Y,X=np.mgrid[0:620,0:W]; vg=np.clip(1-np.hypot((X-540)/520,(Y-330)/300),0,1)[...,None]**.8; ln=(255-f.astype(np.float32).mean(2,keepdims=True))/255; g=f*r+PAP*(1-r)*vg*.42*(f.astype(np.float32).mean(2,keepdims=True)>150)*np.clip(1.6-np.hypot((X-540)/330,(Y-380)/300)[...,None]*1.5,0,1); cv[70:690]=cv2.max(cv[70:690],np.clip(g*e,0,255).astype(np.uint8))
    panel(cv,[(60,640),(1020,580),(1020,1280),(60,1340)],lambda w,h:view(_c['bs'],600+14*u,560,.92+.03*u,w,h),t,23.62,(0,0),8,bc=PAP) if t<25.2 else None
    panel(cv,[(0,840),(W,760),(W,1180),(0,1260)],lambda w,h:helmview(w,h,.48,.42,1.75+.1*(t-25.2),0,'dark',t,(t-25.55)/.6),t,25.2,(900,0),8,bc=PAP); return cv
def s_strike(t):
    u=t-26.35; hit=t-27.62
    if hit<0:
        cv=np.full((H,W,3),INK,np.uint8)
        L=np.float32([(400,-50),(760,-50),(1250,H+50),(-150,H+50)]); tri(cv,L,PAP); streaks(cv,math.pi/2,int(t*15) if u<.98 else 7,60,INK,9,(500,1500))
        rise=out(u/.8); y=lerp(1650,650,rise); fr=spr('strike',min(8,int(u*12)//1*2) if u<.98 else 8); s=lerp(.8,1.25,rise); paste(cv,_c['headB1'],700,2050-330*rise,1.25,10,key='headB1') 
        paste(cv,fr,560,y-10*u,s,-8+10*rise)
        if u>.98: radial(cv,560,640,520,3,110,INK,.02); 
        pop(cv,sfx('ダッ',[330,230],step=(.85,.05)),810,1130,t,26.4,27.1,.8,8,6)
        return cv
    z=1.55+.05*hit
    def face(bg,shift=0.):
        cv=np.full((H,W,3),bg,np.uint8); cx,cy=905,600; paste(cv,lay('dragon1'),W/2+(864-cx)*z,900+(1030-cy)*z,z,key=None); a=max(0,hit-.22); paste(cv,lay('horn'),W/2+(864-cx)*z+260*a+20*(hit>.2),900+(1030-cy)*z-560*a+900*a*a,z,0) if a==0 else paste(cv,_c['hornC'],W/2+(1115-cx)*z+320*a,900+(350-cy)*z-620*a+1050*a*a,z,260*a); return cv
    if hit<.20:
        k=int(hit*30); cv=face(PAP if k%4<2 else INK)
        if k%4<2: g=cv.mean(2); cv=np.where(g[...,None]<150,np.uint8(INK),np.uint8(RED)).astype(np.uint8)
        else: cv=flash(cv)
    else: cv=face(PAP); radial(cv,W/2,900,700,int(t*15),90,INK,.016)
    e=out(hit/.10); f=max(0,1-max(0,hit-.35)/.5); a,b=(1180,90),(-120,1250); 
    if f>0: q=(lerp(a[0],b[0],e),lerp(a[1],b[1],e)); nx,ny=.665,.745; m=((a[0]+q[0])/2,(a[1]+q[1])/2); w=64*f; tri(cv,[a,(m[0]-nx*(w+12),m[1]-ny*(w+12)),q,(m[0]+nx*(w+12),m[1]+ny*(w+12))],INK); tri(cv,[a,(m[0]-nx*w,m[1]-ny*w),q,(m[0]+nx*w,m[1]+ny*w)],PAP)
    if hit>.22: debris(cv,820,430,hit-.22,6,20,1100,1500,(8,26))
    pop(cv,sfx('ズバッ',[360,420,240],step=(.84,.04),fill=RED,edge2=PAP),540,1500,t,27.72,28.95,.74,-7,10); return cv
def s_fall(t):
    u=t-29.0; k=t-30.05
    cv=np.full((H,W,3),PAP,np.uint8)
    if k<0:
        streaks(cv,math.pi/2+.15,int(t*15),70,INK,14,(500,1500)); q=min(1,u/.62)**2; paste(cv,lay('dragon1'),540+60*q,lerp(960,1720,q),1.02,lerp(0,14,q),key='dragon1'); p=u-.55
        if p>0: puffs(cv,560,1600,p,11,34,950,(70,190),.42,1.25,.8); debris(cv,560,1560,p,12,30,1200,2100,(10,44),ang=(-2.9,-.2)); pop(cv,sfx('ドォォン',[400,250,270,390],step=(.80,.04),edge2=PAP),540,480,t,29.6,30.05,.92,-5,18)
        return cv
    cv=view(lay('hillfull',False),864,990,.99+.05*k,d=dep('hill'),dx=40*math.sin(k),dy=20*k); kb=_c['knightBB']; b=6*math.sin(k*7); paste(cv,flutter(kb,t,460,190,-1,20,.02,7,330),lerp(420,540,out(k/1.2)),1330+abs(b),1.25+.04*k); return cv
def s_chest(t):
    u=t-31.65; o=ease((u-.12)/1.2); cv=np.full((H,W,3),INK,np.uint8); f=int(min(24,max(0,(u-.12)/1.2*24)))//2*2
    g=np.random.default_rng(2)
    for i in range(26): a=-math.pi/2+(g.random()-.5)*2.6; w=g.uniform(.02,.07)*o; R=1900; c=(540,860); tri(cv,[c,(c[0]+math.cos(a-w)*R,c[1]+math.sin(a-w)*R),(c[0]+math.cos(a+w)*R,c[1]+math.sin(a+w)*R)],PAP) if o>.05 else None
    paste(cv,_c[('ch',f)],540,930,1.28+.06*u); 
    if u>.3: debris(cv,540,760,((u*.9)%1)*.8,21+int(u*.9),14,360,-120,(3,9),PAP)
    pop(cv,sfx('ギィィ',[250,200,220],step=(.82,.08)),300,300,t,31.75,32.85,.85,-8,4)
    panel(cv,[(0,1010),(W,900),(W,1880),(0,1880)],lambda w,h:helmview(w,h,.49,.50,.98,min(12,int(max(0,t-33.0)*14)//3*3),'rays',t),t,32.86,(0,700),10); pop(cv,sfx('?',[330],fill=RED,edge2=PAP),870,1060,t,33.62,34.6,1.,8,3); return cv
def note(u1,u2,u3):
    k=('note',round(u1,2),round(u2,2),round(u3,2))
    if k in _c: return _c[k]
    if 'paper' not in _c:
        w,h=860,1020; g=np.random.default_rng(6); im=np.zeros((h,w,4),np.uint8); P=[]
        for a,b in(((30,30),(w-30,24)),((w-30,24),(w-24,h-34)),((w-24,h-34),(26,h-28)),((26,h-28),(30,30))):
            for q in np.linspace(0,1,26)[:-1]: P.append((lerp(a[0],b[0],q)+g.uniform(-7,7),lerp(a[1],b[1],q)+g.uniform(-7,7)))
        P=np.float32(P); cv2.fillPoly(im,[(P*16).astype(np.int32)],(*PAP,255),cv2.LINE_AA,4); al=im[...,3].copy()
        for i in range(70): x=w-30-i*4.2; cv2.line(im,(int(w-26),int(h-300+i*4)),(int(w-26-i*3.2),int(h-32)),(*INK,255),2,cv2.LINE_AA) if i%2 else None
        for y in(int(h*.345),int(h*.665)):
            cv2.line(im,(34,y),(w-34,y-6),(*INK,255),3,cv2.LINE_AA)
            for i in range(70): x=40+i*11.3; cv2.line(im,(int(x),y+3),(int(x+5),y+int(8+20*g.random()**2)),(*INK,255),1,cv2.LINE_AA)
        for _ in range(34): x,y=g.uniform(60,w-60),g.uniform(60,h-60); cv2.line(im,(int(x),int(y)),(int(x+g.uniform(10,34)),int(y+g.uniform(-3,3))),(150,150,150,255),1,cv2.LINE_AA)
        for i in range(24): cv2.line(im,(34,34+i*5),(34+int((24-i)*5),34),(*INK,255),2,cv2.LINE_AA)
        im[...,3]=al; cv2.polylines(im,[(P*16).astype(np.int32)],True,(*INK,255),7,cv2.LINE_AA,4); _c['paper']=im
    im=_c['paper'].copy(); pil=Image.fromarray(im[...,[2,1,0,3]]); d=ImageDraw.Draw(pil); f1=ImageFont.truetype(M+'fonts/permanent-marker.ttf',250); f2=ImageFont.truetype(M+'fonts/permanent-marker.ttf',92); f3=ImageFont.truetype(M+'fonts/permanent-marker.ttf',67)
    n=int(round(u1*3)); xs=(120,330,590)
    for i,c in enumerate('IOU'[:n]): d.text((xs[i],190),c+'.',font=f1,fill=(222,0,22,255),anchor='lm')
    s='ONE TREASURE'; d.text((430,510),s[:int(round(u2*len(s)))],font=f2,fill=INK+(255,),anchor='mm') if u2>0 else None; s='- THE LAST KNIGHT'; d.text((430,800),s[:int(round(u3*len(s)))],font=f3,fill=INK+(255,),anchor='mm') if u3>0 else None
    a=np.array(pil); _c[k]=np.dstack([a[...,2::-1],np.minimum(a[...,3],255)]); return _c[k]
def s_note(t):
    u=t-34.45; cv=np.full((H,W,3),PAP,np.uint8); radial(cv,540,800,650,int(t*7.5),110,INK,.02); q=lambda a,b:min(1,max(0,(t-a)/(b-a))); n=note(math.ceil(q(35.18,35.72)*3-1e-6)/3 if t>35.18 else 0,q(35.79,36.45),q(36.66,37.6)); uf=out(u/.35); z=1.02+.03*u; sq=lerp(.30,1,uf); rt=-3+1.6*math.sin(u*1.7)
    sh=np.zeros_like(n); sh[...,3]=n[...,3]; paste(cv,sh,566,848,z,rt,stretch=sq); paste(cv,n,540,810,z,rt,stretch=sq); return cv
def s_awk(t):
    cv=np.full((H,W,3),PAP,np.uint8); u=t-38.38
    def top(w,h):
        im=np.full((h,w,3),PAP,np.uint8); tone_bg(im); im2=im; paste(im2,spr('helm',12 if t<39.6 else 12),w*.50,h*.68,.92); q=min(1,max(0,(u-.35)/.9)); 
        if u>.35:   # sweat drop
            x,y=w*.665,h*(.36+.14*ease(q)); s=1.7*out((u-.35)/.15); P=[(x+math.sin(a)*(1-math.cos(a))*26*s,y-math.cos(a)*44*s) for a in np.linspace(0,6.283,40)]; P=[(x+ (26*s*math.sin(a)*math.sin(a/2)**1.3),y+44*s*(-math.cos(a))) for a in np.linspace(0,6.283,40)]; tri(im2,P,PAP); cv2.polylines(im2,[np.int32(np.float32(P)*16)],True,INK,7,cv2.LINE_AA,4); cv2.ellipse(im2,(int(x),int(y+14*s)),(int(11*s),int(18*s)),0,40,130,INK,5,cv2.LINE_AA)
        return im2
    def bot(w,h):
        im=np.full((h,w,3),INK,np.uint8); z=1.12+.02*u; tl=4*math.sin(u*2.2); paste(im,lay('dragon1'),w*.5+(864-905)*z,h*.47+(1030-660)*z,z,tl,anchor=(.5,.5)); return im
    panel(cv,[(24,40),(1056,40),(1056,780),(24,900)],top,t,38.38,(0,-700)); panel(cv,[(24,936),(1056,836),(1056,1880),(24,1880)],bot,t,38.75,(0,700))
    for x,y,a,n in((250,200,38.9,3),(890,1120,39.9,3)):
        if t>a: s=out((t-a)/.12); cv2.ellipse(cv,(x,y),(int(150*s),int(84*s)),0,0,360,INK,-1,cv2.LINE_AA); cv2.ellipse(cv,(x,y),(int(141*s),int(75*s)),0,0,360,PAP,-1,cv2.LINE_AA); [cv2.circle(cv,(x-60+i*60,y),13,INK,-1,cv2.LINE_AA) for i in range(3) if t>a+.15+.16*i]
    pop(cv,sfx('シーン',[150,150,150],step=(.95,0),ow=10),820,130,t,39.0,41.05,.85,3,0); return cv
def tone_bg(im):
    if 'tone' not in _c: z=np.full((H,W,3),PAP,np.uint8); tone(z,0,H,13,5.6,1.); _c['tone']=z
    im[:]=_c['tone'][:im.shape[0],:im.shape[1]]
def cutp(im,*P):
    m=im[...,3].copy()
    for p in P: cv2.fillPoly(m,[np.int32(p)],0)
    im[...,3]=m
def init():
    H2=cv2.imread(M+'art/hill_2x.png'); _c['hillfull']=H2; _c['reveal_l']=cv2.imread(M+'art/reveal_2x.png'); 
    a=lay('headA').copy(); cutp(a,[(640,1120),(820,1000),(1060,860),(1340,860),(1340,1330),(640,1330)]); cutp(a,[(560,940),(800,900),(960,1000),(900,1330),(560,1330)]); _c['headA2']=a
    b=a.copy(); cutp(b,[(690,0),(900,0),(1100,330),(985,372),(930,250)]); _c['headA1']=b
    b=lay('headB').copy(); _c['headB1']=b; f=b.copy(); k=np.zeros(f.shape[:2],np.uint8); cv2.fillPoly(k,[np.int32([(90,560),(420,520),(470,640),(330,700),(250,640),(120,700)])],255); f[...,3]=cv2.min(f[...,3],k); _c['fangs']=f
    ks=lay('knightS'); _c['knightS_s']=ks
    k=lay('knightB').copy(); cutp(k,[(0,690),(225,560),(262,600),(150,800),(0,960)]); a=cv2.dilate(k[...,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))); al=k[...,3:]/255.; k=np.dstack([(k[...,:3]*al+np.array(PAP)*(1-al)).astype(np.uint8),a]); _c['knightBB']=k
    h=lay('horn'); _c['hornC']=h[60:640,1000:1260]
    if os.path.exists(M+'r3/bsword_000.png'): s=spr('bsword',0); c=np.full((*s.shape[:2],3),INK,np.uint8); blend(c,0,0,s[...,:3].copy(),s[...,3].copy()); _c['bs']=c
    Y=None
    for f in range(0,25,2):
        if not os.path.exists(M+f'r3/chest_{f:03d}.png'): continue
        s=spr('chest',f).copy(); hh,w=s.shape[:2]; X=np.arange(w); y=np.arange(hh)[:,None]; r=np.hypot((X-w/2)/(w*.5),(y-hh*.56)/(hh*.46)); fa=np.clip((1-r)*3.2,0,1); s[...,3]=(s[...,3]*fa).astype(np.uint8); _c[('ch',f)]=s
SH=[(0,3.12,shot_run),(3.12,4.3,shot_leap),(4.3,9.15,s_hill),(9.15,11.05,s_eye),(11.05,13.05,s_reveal),(13.05,15.65,s_fire),(15.65,17.35,s_through),(17.35,21.4,s_clash),(21.4,23.62,s_swipe),(23.62,26.35,s_quiet),(26.35,29.0,s_strike),(29.0,31.65,s_fall),(31.65,34.45,s_chest),(34.45,38.38,s_note),(38.38,41.1,s_awk),(41.1,99,lambda t:shot_run(t,True))]
WHIP={4.3:(1,0),13.05:(0,1),17.35:(1,0),23.62:None,26.35:None,31.65:(1,0),41.1:(-1,0)}       # page turns
HITS=[(1.4,7),(3.12,16),(6.5,8),(8.24,8),(10.05,5),(11.05,26),(11.4,20),(13.05,10),(13.9,14),(17.35,8),(19.2,18),(20.55,26),(21.62,20),(22.72,38),(25.2,8),(27.62,34),(27.84,14),(29.6,36),(32.86,8),(34.5,8),(38.38,6),(38.75,8),(41.1,14)]
def groups():
    G=[]; L=["They say|no knight has ever","come home|with this treasure.","He went anyway.","And deep inside|the mountain,","there it was,","one chest,","on top of|a hill of swords.","Then the dark","opened its eye.","It hit first,","with fire hot enough|to melt steel,","so he ran|straight through it.","He swung with|everything he had,","and the dragon|bit his sword","in half.","One swipe","sent him|into the wall.","Now he had|half a sword,","and one jump left.","The dragon fell,","and the treasure|was finally his.","He opened the chest,","and found...","a note.","I O U,|one treasure.","Signed,|the last knight.","No wonder the dragon|was so mad.","So now,","they're both|looking for him."]
    i=0
    for l in L:
        ls=[]
        for r in l.split('|'):
            n=len(r.split()); assert [w[0] for w in WD[i:i+n]]==r.split(),(r,WD[i:i+n]); ls.append(list(range(i,i+n))); i+=n
        G.append(dict(lines=ls,a=WD[ls[0][0]][1],b=WD[ls[-1][-1]][2]+.35,rot=(-1.6,1.2,-.8,1.6)[len(G)%4],y={3:300,10:875,13:850,14:850,22:1660,23:1660,26:880}.get(len(G),1500)))
    assert i==len(WD)
    for a,b in zip(G,G[1:]): a['b']=min(a['b'],b['a']-.05)
    return G
GR=groups()
def page(t):
    for a,b,f in SH:
        if a<=t<b: return f(t),a
def frame(t):
    cv,a=page(t); w=WHIP.get(a); u=(t-a)/.2
    if t<3.12:
        z=1; panel(cv,[(0,150),(W,60),(W,400),(0,490)],lambda w,h:helmview(w,h,.50-.03*(t-1.4),.42,1.15,0,'streak',t,(t-1.7)/.6),t,1.4,(-1000,0)) if t>1.4 else None
        pop(cv,sfx('ダダダ',[170,190,210],step=(.82,.05)),830,1010,t,.15,1.5,.72,-6,9)
    if a==3.12: pop(cv,sfx('バッ',[360,260],step=(.85,.05)),330,330,t,3.16,4.1,.95,-8,7)
    if w and 0<=u<1:   # turn the page: old one whips out, new one in
        old,_=page(a-1/30) if a>.1 else (cv,0); e=ease(u); g=26; o=np.full_like(cv,PAP); dx,dy=int(-w[0]*(W+g)*e),int(-w[1]*(H+g)*e)
        for im,x,y in((old,dx,dy),(cv,dx+w[0]*(W+g),dy+w[1]*(H+g))): 
            X0,Y0,X1,Y1=max(0,x),max(0,y),min(W,x+W),min(H,y+H)
            if X1>X0 and Y1>Y0: o[Y0:Y1,X0:X1]=im[Y0-y:Y1-y,X0-x:X1-x]
        k=int(90*math.sin(math.pi*u))|1; cv=cv2.blur(o,(k,1) if w[0] else (1,k))
    s=0
    for h,A in HITS:
        if t>=h: s+=A*math.exp(-(t-h)*8)
    if 11.4<t<12.8: s+=7
    if 13.3<t<17.3: s+=3.5
    if 10<t<11: s+=4
    if s>.6: g=np.random.default_rng(int(t*30)); d=g.uniform(-1,1,2)*s; z=1+s*.0012; cv=cv2.warpAffine(cv,np.float32([[z,0,W/2*(1-z)+d[0]],[0,z,H/2*(1-z)+d[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    if t-26.35>=0 and t<26.35+.067: cv[:]=PAP
    caption(cv,WD,t,GR); return cv
if __name__=='__main__':
    init(); m=sys.argv[1]
    if m=='s':
        for x in sys.argv[2:]: cv2.imwrite(M+f'st/{float(x):05.2f}.jpg',frame(float(x)),[1,92])
    else:
        import subprocess; f0,f1=int(sys.argv[2]),int(sys.argv[3]); o=sys.argv[4]; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',o],stdin=subprocess.PIPE)
        for i in range(f0,f1):
            p.stdin.write(frame(i/30+1e-4).tobytes())
            if i%60==0: print(i,flush=True)
        p.stdin.close(); p.wait()
