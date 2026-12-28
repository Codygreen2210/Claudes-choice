# every drawn scene of episode 6. each one: f(t seconds into the scene, k video frame) -> finished 4K drawing
from room import *; from planes import *
import functools
S7='/root/vt/doc7/src/'; WHT=(.86,.93,1.); BLU=(.62,.80,1.); ORA=(1.,.52,.14); WRM=(1.,.80,.50); GRN=(.55,1.,.55); RDC=(1.,.25,.20)
rng=np.random.default_rng
def lint(a): return np.float32((a/255.)**1.8)
@functools.lru_cache(None)
def dcL():         # the Washington skyline, traced from Carol Highsmith's night photo: light and lines (the modern bridge and road are cut away)
    im=cv2.imread(S7+'dc.png'); im=im[:1010]; g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); sky=cv2.GaussianBlur(g,(0,0),40); v=np.clip(g-46-.35*(sky-46),0,255); red=np.clip(im[...,2].astype(np.float32)-np.maximum(im[...,0],im[...,1])-14,0,255); red=cv2.dilate(red,np.ones((9,9))); v*=1-np.clip(red/20,0,1)
    v[:300]*=.0; v[300:470]*=np.linspace(0,1,170,dtype=np.float32)[:,None]; v[270:800,1560:1680]=np.maximum(v[270:800,1560:1680],np.clip(g[270:800,1560:1680]-60,0,255)); L=(v/255.)**1.15*1.9; e=cv2.Canny(cv2.GaussianBlur(im,(0,0),2.0),26,64); e[:255]=0; e[:470,:640]=0; e[:470,1100:1560]=0; e[:470,1690:]=0; e=cv2.GaussianBlur(e,(0,0),.9)*1.7
    c=np.dstack([L*1.0,L*.93,L*.78]); return f4(c),np.clip(e*.75,0,255).astype(np.uint8)
def sky_plate(cx,cy,z,w=W,h=H):   # centre in plate pixels, zoom = screen pixels per plate pixel
    L,E=dcL(); A=np.float32([[z,0,w/2-cx*z],[0,z,h/2-cy*z]]); a=cv2.warpAffine(L,A,(w,h),flags=1,borderValue=0); e=cv2.warpAffine(E,A,(w,h),flags=1,borderValue=0); return np.ascontiguousarray(a),np.ascontiguousarray(e),A
def stars(cam_yaw,seed,n,t,y1=.55): q=rng(seed); return [((q.random()*1.3-.15-cam_yaw)*W,q.random()*y1*H,q.uniform(2.2,4.2),(.8,.87,1.),q.uniform(.25,.7)*(1+.25*math.sin(t*3+i)),0.) for i in range(n)]
def city(t,k,lights,a=(1500,520,1.72),b=(1480,470,1.9),T=8.,st=60):
    """lights: list of (x,y on screen 0..1, r, col, bright)"""
    u=min(1.2,t/T); cx,cy,z=[lerp(p,q,u) for p,q in zip(a,b)]; L,E,A=sky_plate(cx,cy,z); g=stars(u*.03,5,st,t,.42); return chalk(L,E,k,expo=4.2,sat=.55,glow=g+[(x*W,y*H,r,c,v,1.) for x,y,r,c,v in lights if v>0])
# ---------- the city from the air: street lights on a flat plane, metres
@functools.lru_cache(None)
def streets():
    q=rng(8); P=[]; w_=lambda n,s:q.normal(0,s,n)
    for i in range(-46,47):
        for ax in(0,1):
            d=np.arange(-6200,6200,q.uniform(85,120)); keep=q.random(len(d))<.80*np.exp(-(np.abs(d)/5200)**3)*math.exp(-(abs(i)/40)**3); a=np.full(len(d),i*132.)+w_(len(d),7); b=d+w_(len(d),16); p=np.column_stack([a,b] if ax else [b,a]); P.append(p[keep])
    for an in(.42,-.42,1.1,-1.1,.0): d=np.arange(-6500,6500,62.); P.append(np.column_stack([d*math.cos(an),d*math.sin(an)])+w_((len(d),2) if 0 else len(d),1)[:,None]*0)
    P=np.vstack(P); rv=lambda x:-1500+620*np.sin(x/2100)+.18*x; dist=np.abs(P[:,1]-rv(P[:,0])); P=P[(dist>430)]; c=np.where(rng(3).random(len(P))[:,None]<.75,[WRM],[WHT]); return P,c.astype(np.float32),rng(4).uniform(.35,1.,len(P))
def ground(cam,off,rot=0.,ID=None,dim=1.,road=None,t=0.):
    P,c,v=streets(); per=11000.; X=P-np.asarray(off); X=(X+per/2)%per-per/2 if 0 else X; cr,sr=math.cos(rot),math.sin(rot); X=X@np.array([[cr,sr],[-sr,cr]]); q=cam.pts(np.column_stack([X,np.zeros(len(X))])); ok=(q[:,3]>40)&(q[:,0]>0)&(q[:,0]<W-1)&(q[:,1]>0)&(q[:,1]<H-1); q,c,v=q[ok],c[ok],v[ok]
    if ID is not None: m=ID[q[:,1].astype(int),q[:,0].astype(int)]<0; q,c,v=q[m],c[m],v[m]
    r=np.clip(9000*cam.f/3300/q[:,3],2.6,9.); f=np.clip(1.5-q[:,3]/14000,.25,1.15); return [(a[0],a[1],b,d,e*g*dim,0.) for a,b,d,e,g in zip(q,r,c,v,f)]
def vis(cam,P,ID=None):
    q=cam.pts(np.atleast_2d(P))[0]; 
    if q[3]<.2: return None
    x,y=q[0],q[1]
    if ID is not None and 0<=x<W and 0<=y<H and ID[int(y),int(x)]>=0 : return None
    return x,y,q[3]
def lamps(cam,items,ID):        # small lights fixed to a plane: (world pos, radius px at 20 m, colour, bright)
    o=[]
    for p,r,c,v in items:
        q=cam.pts(np.atleast_2d(p))[0]
        if q[3]<.3: continue
        x,y=int(q[0]),int(q[1])
        if 0<=x<W and 0<=y<H: o.append((q[0],q[1],r*20/q[3],c,v,1.))
    return o
F94=f94(); DC4=dc4(); I=np.eye(3)
AIRL=[light((3e3,1e3,4e3),(9e6,9.4e6,1.1e7),1,wrap=.15),light((0,-300,-1500),(4.6e5,3.8e5,2.6e5),1,wrap=.35)]
def plane_draw(ms,cam,k,amb=(.05,.05,.06),ll=AIRL,g=(),off=(0,0),rot=0.,alt=1500.,t=0.,exp=4.4,dim=1.,back=()):
    L,E,ID=draw(ms,cam,PM,ll,amb=amb,r=3,kd=.02,kn=.75,near=.3); idc=ID; gr=Cam(cam.eye+np.array([0,0,alt]),cam.eye+cam.R[2]+np.array([0,0,alt]),1); gr.R,gr.f=cam.R,cam.f; G=ground(gr,off,rot,idc,dim); B=[(x,y,r,c,v,co) for x,y,r,c,v,co in back if not(0<=x<W and 0<=y<H and idc[int(y),int(x)]>=0)]; return chalk(L,E,k,expo=exp,glow=G+B+[q for h in g for q in lamps(cam,h,idc)]),cam,ID
def jetlamps(R,p,s=1.): f=lambda q:R@np.float64(q)+p; return [(f((.3,6.15,-.05)),15*s,(1.,.18,.14),1.),(f((.3,-6.15,-.05)),15*s,(.25,1.,.40),1.),(f((-6.35,0,.19)),30*s,ORA,1.15)]
def jets(t,k):          # two F-94s come in over the city
    x=60*t; cam=Cam((-19+2.2*t,-25+1.0*t,5.5-.35*t),(-4.5+.5*t,3.,-1.6),52,roll=.02*math.sin(t*.7)); A,B=[],[]
    pa=np.array([0,0,.4*math.sin(t*.9)]); pb=np.array([-10,13,1.9+.4*math.sin(t*.8+1)]); Ra=rotm(.02,.02,.05*math.sin(t*.8)); Rb=rotm(.02,.02,.06*math.sin(t*.7+1)); ms=join([(F94,Ra,pa),(F94,Rb,pb)]); return plane_draw(ms,cam,k,off=(-3200+170*t,-300),rot=.35,t=t,g=(jetlamps(Ra,pa),jetlamps(Rb,pb)))[0]
def patt(t,k,mode='chase',T=8.,vis0=-9.):   # one jet from behind; four lights ahead. mode chase | round | out
    far=dict(chase=1.,round=0.,out=1.)[mode]
    if mode=='round':
        a=-2.35+.13*t; cam=Cam((25*math.cos(a),25*math.sin(a),7.5-.3*t),(0,0,1.6),56); R=rotm(0,.02,.22*math.sin(t*1.1)); p=np.array([0,0,0.])
    else: cam=Cam((-27+.35*t,4.6-.15*t,6.3),(30,-.6,-1.4),45,roll=.02*math.sin(t*.8)); R=rotm(.015*math.sin(t*.9),.03,.10*math.sin(t*.7)); p=np.array([0,0,.25*math.sin(t*1.3)])
    ms=join([(F94,R,p)]); back=[]
    for i in range(4 if mode!='round' else 9):
        if mode=='round': an=i*2*math.pi/9+.20*t+.2*math.sin(t*.6+i*2); rr=17+3*math.sin(i*2.1); q=np.array([rr*math.cos(an),rr*math.sin(an),4.*math.sin(t*.55+i*1.7)+2.5]); r=54*20/max(8,np.linalg.norm(q-cam.eye)); v=ss(0,.9,t-.13*i)
        else: q=np.array([330.,[-62,-24,14,50][i]+4*math.sin(t*.7+i),[10,21,16,6][i]+3*math.sin(t*.9+i*1.7)]); r=[25,29,27,24][i]; v=ss(vis0+.35*i,vis0+.35*i+.4,t) if mode=='chase' else 1-ss(.8+.42*i,1.0+.42*i,t)
        s=vis(cam,q)
        if s and v>0: back.append((s[0],s[1],r*(1+.10*math.sin(t*5+i*2)),BLU,v*1.1,1.))
    return plane_draw(ms,cam,k,off=(-3600+(230 if mode!='round' else 40)*t,500),rot=.2,t=t,g=(jetlamps(R,p),),back=back,dim=.8)[0]
CLU2=clutter(7,1400,.27)
def nose(t,k):            # close on the nose of the F-94, where its own radar sits
    a=.62-.06*t; cam=Cam((6.5+9.5*math.cos(a),9.5*math.sin(a),1.9),(3.4,0,.15),44); R=rotm(0,.02,.03*math.sin(t*.8)); p=np.zeros(3); ms=join([(F94,R,p)]); return plane_draw(ms,cam,k,off=(-2400+110*t,-900),rot=.35,t=t,g=(jetlamps(R,p),))[0]
def airliner(t,k,streaks=()):     # Pierman's plane; blue white lights go by. streaks: start times
    cam=Cam((31-.5*t,37-.7*t,5.0),(2.5,0,1.6),50); R=rotm(0,.015,.02*math.sin(t*.6)); p=np.array([0,0,.25*math.sin(t*.8)]); ms=join([(DC4,R,p)]); back=[]
    for i,s0 in enumerate(streaks):
        u=(t-s0)/1.5
        if 0<u<1: 
            x0,y0,x1,y1=[(.02,.10,1.02,.30),(1.05,.20,.0,.07),(.18,-.02,1.05,.21)][i%3]; x,y=lerp(x0,x1,u),lerp(y0,y1,u); back.append((x*W,y*H,34,BLU,min(1,u*8,(1-u)*8)*1.25,1.))
    f=lambda q:R@np.float64(q)+p
    return plane_draw(ms,cam,k,off=(-1500+70*t,900),rot=-.3,alt=1300,t=t,g=([(f((1,17.7,.35)),30,(1.,.18,.14),1.),(f((-14.3,0,.8)),24,WHT,.9)],),back=back+stars(-.02*t/8,9,46,t,.40))[0]
# ---------- the B-25 over the road
def b25():
    m=Mesh(); m.add(*loft([(8.1,0,-.2,.05,.05),(7.9,0,-.2,.34,.36),(7.2,0,-.15,.55,.62),(5.8,0,-.05,.66,.86),(4.,0,0,.70,1.02),(0,0,0,.70,1.02),(-3.5,0,.1,.60,.85),(-6.4,0,.25,.42,.55),(-8.0,0,.3,.25,.34),(-8.3,0,.3,.05,.06)],44,k=4),0); m.add(*loft([(8.0,0,-.2,.30,.32),(7.6,0,-.14,.47,.50),(7.1,0,-.1,.56,.62)],40),1); m.add(*loft([(5.9,0,.70,.10,.06),(5.4,0,.86,.52,.34),(4.4,0,.95,.55,.34),(3.6,0,.98,.30,.12)],32,k=3),1)
    for s in(1,-1):
        V,F=wing((2.7,-1.0,s*.4,.15),(2.3,-.75,s*3.6,.55),.16); m.add(V,F,0); V,F=wing((2.3,-.75,s*3.6,.55),(1.25,-.15,s*10.3,.50),.14); m.add(V,F,0)
        m.add(*loft([(4.0,s*2.95,.15,.10,.10),(3.85,s*2.95,.15,.50,.50),(3.4,s*2.95,.15,.74,.74),(2.2,s*2.95,.15,.76,.80),(-.6,s*2.95,.10,.60,.62),(-3.4,s*2.95,.15,.10,.12)],36,k=4),0); m.add(*loft([(3.90,s*2.95,.15,.52,.52),(3.88,s*2.95,.15,.52,.52)],28),2)
        for r in(1.90,1.35): t=np.linspace(0,2*np.pi,49); P=np.column_stack([np.full(49,4.05),s*2.95+r*np.cos(t),.15+r*np.sin(t)]); [m.add(*tube(a,b,.016,4),0,obj=700) for a,b in zip(P,P[1:])]
        V,F=wing((-6.6,-8.5,s*.1,.45),(-6.7,-8.4,s*3.3,.45),.10); m.add(V,F,0)
        for sg in(1,-1): V,F=wing((-6.7,-8.75,.0,0),(-7.3,-8.6,sg*1.35,0),.10); V=np.column_stack([V[:,0],V[:,2]+s*3.3,V[:,1]+.55]); m.add(V,F,0)
    return m.done()
B25=b25()
def bomber(t,k):         # above and behind, looking down at a road full of cars
    cam=Cam((-27+.6*t,15-.7*t,37.),(4,-1.,-6),50); R=rotm(0,0,.05*math.sin(t*.7)); p=np.zeros(3); ms=join([(B25,R,p)]); alt=420.; cg=Cam(cam.eye+np.array([0,0,alt]),cam.eye+cam.R[2]+np.array([0,0,alt]),1); cg.R,cg.f=cam.R,cam.f; q=rng(12); back=[]
    for ln,sp,c in((-9,24,WRM),(-3,20,WRM),(4,-22,RDC),(10,-19,RDC)):
        for i in range(34):
            x=(i*46+q.uniform(-14,14)+(sp-46)*t)%1560-620; w=np.array([x,ln*1.5+36*math.sin((x+46*t)/260.)-174,0.]); s=vis(cg,w)
            if s: back.append((s[0],s[1],13. if c==WRM else 10.,c,1.15,.8))
    for i in range(70):
        x=(i*24-46*t)%1680-700
        for e in(-26,26): w=np.array([x,e+36*math.sin((x+46*t)/260.)-174,0.]); s=vis(cg,w); s and back.append((s[0],s[1],5.5,WHT,.7,0.))
    q=rng(5)
    for i in range(420):
        x=(q.uniform(0,1900)-46*t)%1900-800; y=q.uniform(-820,520)
        if abs(y-36*math.sin((x+46*t)/260.)+174)<60: continue
        s=vis(cg,np.array([x,y,0.])); s and back.append((s[0],s[1],5.,WRM,.6,0.))
    L,E,ID=draw(ms,cam,PM,AIRL,amb=(.05,.05,.06),near=.3); f=lambda z:R@np.float64(z)+p; back=[b for b in back if not(0<=b[0]<W and 0<=b[1]<H and ID[int(b[1]),int(b[0])]>=0)]; return chalk(L,E,k,expo=4.4,glow=back+lamps(cam,[(f((.6,10.4,.5)),16,(1.,.18,.14),1.),(f((.6,-10.4,.5)),16,(.25,1.,.4),1.)],ID))
# ---------- the big scope, full screen
def bigscope(t,k,blips,cx=.5,cy=.5,R=.44,spin=5.2,ph=0.,extra=(),gain=1.,ringm=True,clu=None,h0=0):
    pol=polar(cx*W,cy*H,R*H); sw=ph+t/spin; L=scope(pol,sw,blips,CLU if clu is None else clu,gain=gain); E=buf('Es',(H,W),np.uint8); E[:]=0; c=(int(cx*W*8),int(cy*H*8)); q=int(R*H*8)
    for r,w_ in((1.0,9),(1.055,7),(1.075,5)): cv2.circle(E,c,int(q*r),255 if r>1.01 else 190,w_,16,3)
    if ringm: [cv2.circle(E,c,int(q*r),92,3,16,3) for r in(.25,.5,.75)]
    for i in range(72):
        a=i*math.pi/36; r0=1.055 if i%6 else 1.02; p=lambda r:(int(cx*W+R*H*r*math.sin(a)),int(cy*H-R*H*r*math.cos(a))); cv2.line(E,p(r0),p(1.005),190,5 if i%6==0 else 3,16)
    for i in range(4): a=math.pi/4+i*math.pi/2; cv2.circle(E,(int(cx*W+R*H*1.20*math.sin(a)),int(cy*H-R*H*1.20*math.cos(a))),26,170,5,16); 
    return chalk(L,E,k,expo=5.2,sat=.85,glow=extra)
def blip(x,y,v=1.,s=1.): r=math.hypot(x,y); return [r,(math.atan2(x,y)/(2*math.pi))%1,.0125*s,max(.0032,.0036/max(r,.15))*s,v,0]
# ---------- the radar room
@functools.lru_cache(None)
def folk_(n,x,y,yaw,m0,tie): return Folk(n,x,y,yaw,m0,tie=tie)
def room_two(t,k,came=1.,cam=None,bl=None,joke=9.):
    """Nugent at the scope; came: 0..1 how far Barnes has walked in"""
    A=folk_('s1',-.50,.78,math.pi+.40,0,True); B=folk_('s2',.46,.88,math.pi-.30,7,True); lk=ss(joke,joke+.6,t); A.pose(lean=.20-.10*lk,nod=.30-.30*lk,look=-.05-.62*lk*0+.55*lk,bend=.12-.06*lk,t=t)
    u=ss(0,1,came); w=1-u; B.x,B.y=.46+1.6*w,.88+.55*w; B.yaw=math.pi-.30-.85*w; B.pose(ph=came*7.5,amp=.62*min(1,w*3),lean=.20*u,nod=.32*u,bend=.10*u,look=.25*w,t=t); ppl=[A,B] if came>0 else [A]
    c=cam or Cam((.20-.05*t,-2.35+.03*t,1.62),(.02,.6,1.30),41); return rsc(ppl,c,k,t/5.2+.1,bl or [blip(.42,.3),blip(.52,.22),blip(.35,.10),blip(.60,.35),blip(.55,.05)])
def room_crowd(t,k,turn=99.):  # five men round the scope; at `turn` they look up at each other
    sp=[('s1',-.98,.44,math.pi+1.06,1,0,.95),('s3',-.40,.98,math.pi+.36,1,1,-.75),('s2',.22,1.02,math.pi-.16,1,2,.70),('s1',.80,.60,math.pi-.84,0,3,-.85),('s3',-1.0,-.30,math.pi/2*3+.18,0,4,-.5)]
    P=[]
    for i,(n,x,y,yw,tie,j,lk) in enumerate(sp[:4]): p=folk_(n,x,y,yw,7*i,bool(tie)); u=ss(turn+.22*j,turn+.75+.22*j,t); p.pose(lean=.20-.12*u,nod=.32-.32*u,look=lk*u+.03*math.sin(t*.9+i),bend=.11-.07*u,t=t); P.append(p)
    return rsc(P,Cam((.32-.045*t,-2.75+.05*t,1.80),(0,.55,1.30),44),k,t/5.2,[blip(.42,.3),blip(.52,.22),blip(.35,.10),blip(.60,.35),blip(.55,.05),blip(.30,.24),blip(.47,.12)])
# ---------- tower window at night
def tower(t,k,ls,T=9.,man=True):
    """ls(t) -> lights outside, screen units"""
    u=t/T; L0,E0,A=sky_plate(lerp(1540,1520,u),lerp(560,556,u),1.62); m=Mesh()
    for x,y,rz in((-1.55,1.7,0),(.62,1.9,0),(2.6,1.55,0)): m.add(*box((x,y,2.0),(.075,.10,3.2)),0,False)
    m.add(*box((0,1.86,2.72),(9,.12,.10)),0,False); m.add(*box((0,1.45,.52),(9,.95,1.04)),0,False); m.add(*box((0,1.72,1.09),(9,.40,.10)),0,False)
    q=rng(6)
    for i in range(11): x=-2.6+.52*i; m.add(*lathe([(.105,0),(.105,.05),(.085,.055),(.0001,.045)],30,(x,1.36,1.045)),1); 
    for i in range(24): m.add(*box((-2.7+.235*i,1.10,1.055),(.03,.05,.05)),2 if q.random()<.75 else 3+int(q.random()<.4),False)
    m=m.done(); mt=[[.22,.22,.24,0,0,0,.25,.2],[.30,.30,.32,0,0,0,.6,.2],[.5,.5,.5,0,0,0,.3,.1],LMP,LMG]; parts=[(m,I,(0,0,0))]
    if man: p=folk_('s3',-.55,.52,0.,5,False); p.pose(look=.30-.55*ss(2.,5.,t)*0+.10*math.sin(t*.5),nod=-.10,lean=.02,t=t); parts.append((p.mesh(),I,(0,0,0))); mt=mt+PEO()
    cam=Cam((.55-.05*t,-1.55+.04*t,1.72),(.12-.02*t,1.7,1.80),52); ms=join(parts); L,E,ID=draw(ms,cam,mt,[light((1.6,-.9,2.5),(.50,.40,.26),.3,wrap=0.),light((-2.,.9,1.25),(.10,.16,.12),.3,wrap=.1),light((0,9,6),(9.,10.5,14.),1.,wrap=.15)],amb=(.008,.008,.011),bg=L0,ebg=E0)
    G=[(x*W,y*H,r,c,v,1.) for x,y,r,c,v in ls(t) if v>0]; G=[g for g in G+stars(.0,5,40,t,.36) if not(0<=g[0]<W and 0<=g[1]<H and ID[int(g[1]),int(g[0])]>=0)]; return chalk(L,E,k,expo=4.4,sat=.6,glow=G)
# ---------- the man on the roof
def roof(t,k,T=9.):
    m=Mesh(); m.add(*box((0,2.,-.1),(14,9,.2)),0,False); m.add(*box((0,6.4,.34),(14,.30,.68)),0,False); m.add(*box((0,6.4,.72),(14.1,.42,.08)),0,False); m.add(*lathe([(.16,0),(.16,1.25),(.27,1.3),(.27,1.55),(.02,1.62)],20,(2.5,4.6,0)),0); m.add(*box((-3.3,4.9,.55),(1.5,1.2,1.1)),0,False)
    q=rng(3)
    for i,(x,w_,h_) in enumerate(((-150,70,17),(-62,58,15),(18,66,16),(112,84,19))):   # hangars out on the field
        V,F=loft([(0,x,0,w_/2,h_,2.),(40,x,0,w_/2,h_,2.)],40); V=np.column_stack([V[:,1],V[:,0]+330,V[:,2]-9]); m.add(V,F,1)
    m.add(np.array([[-46,70,-9.],[90,70,-9.],[700,900,-9.],[-600,900,-9.]]),np.array([[0,1,2,3]]),0); m=m.done(); mt=[[.20,.20,.22,0,0,0,.05,.2],[.16,.16,.18,0,0,0,.05,.3]]; p=folk_('s1',.10,3.3,-.12,2,False); mt=mt+PEO(top=(.40,.42,.36),leg=(.32,.33,.28)); a=.16
    p.pose(nod=-.30,lean=-.05,look=-.17,t=t); p.mats(); hd=p.mats()[2]; E_=(hd@np.r_[0,p.J['neck02'][1]*0+.17,p.J['neck02'][2]*0+.135,1])[:3]; fw=hd[:3,:3]@np.array([0,1.,0]); rt=hd[:3,:3]@np.array([1.,0,0]); [p.reach(i,E_+fw*.045+rt*(.088 if i else -.088)-np.array([0,0,.075]),(.9 if i else -.9,.10,-.6)) for i in(0,1)]; pm=p.mesh(); b=Mesh(); [b.add(*tube(E_+fw*.0+rt*s*.032,E_+fw*.15+rt*s*.046,.022,16,.034),9) for s in(1,-1)]; b=b.done(); mt.append([.07,.07,.07,0,0,0,.5,.3])
    ms=join([(m,I,(0,0,0)),(pm,I,(0,0,0)),(b,I,(0,0,0))]); cam=Cam((1.42-.03*t,.95+.03*t,1.50),(.80,3.95,2.06),58); g=np.array([26+.4*math.sin(t*.4),90,30+.5*math.sin(t*.7)]); L,E,ID=draw(ms,cam,mt,[light((8,18,20),(620,315,105),2,wrap=.1),light((-30,-20,30),(420,450,560),3,wrap=.1),light((0,330,60),(900,900,1000),9,wrap=.3)],amb=(.010,.010,.013))
    s=vis(cam,g); G=stars(0,7,70,t,.6); q=rng(9); 
    for i in range(60): r_=vis(cam,np.array([-240+8*i,q.uniform(120,320),-8.])); r_ and G.append((r_[0],r_[1],4.5,[WRM,BLU,WHT][i%3],.7,.5))
    G=[z for z in G if not(0<=z[0]<W and 0<=z[1]<H and ID[int(z[1]),int(z[0])]>=0)]; pu=1+.07*math.sin(t*2.3); return chalk(L,E,k,expo=4.6,glow=G+[(s[0],s[1],78*pu,ORA,1.15,1.)]),(cam,ID,p,E_)
# ---------- the hill at Flatwoods
@functools.lru_cache(None)
def hillm():
    m=Mesh(); xs=np.linspace(-34,34,70); ys=np.linspace(-4,46,60); X,Y=np.meshgrid(xs,ys,indexing='ij'); Z=hz_(X,Y); V=np.column_stack([X.ravel(),Y.ravel(),Z.ravel()]); m.add(V,grid_f(70,60,False,True),0); q=rng(2)
    for i in range(26):
        x=q.uniform(-30,30); y=q.uniform(15,44)
        if abs(x-3)<7: x+=11*(1 if x>3 else -1)
        z=float(hz_(np.float64(x),np.float64(y))); h=q.uniform(6,11); m.add(*tube((x,y,z-.3),(x+.2,y,z+h*.55),.22,10,.10),1)
        for j in range(6): a=q.uniform(0,6.28); r=q.uniform(.6,1.5); m.add(*ball((x+r*math.cos(a),y+r*math.sin(a),z+h*(.50+.09*j)),q.uniform(1.0,1.9),26,(1,1,.85)),2,obj=1000+i)
    return m.done()
hz_=lambda x,y:np.clip(y,-9,30)*.235+.5*np.sin(x*.16+1)+.25*np.sin(y*.3+x*.1)-.00*x
def hill(t,k,T=9.,seen=5.):
    mt=[[.20,.20,.19,0,0,0,0,.1],[.14,.13,.12,0,0,0,0,.2],[.10,.12,.10,0,0,0,0,.25]]; parts=[(hillm(),I,(0,0,0))]; v=.42
    who=[('gal2',-.10,5.6,1.,0),('guy',.95,6.5,.97,1),('tot',1.75,5.4,1.12,2),('guy',-1.15,5.0,.86,3),('tot',-.75,6.9,1.18,4)]
    for n,x,y,s,j in who: p=folk7(n,j); p.sz=s; yy=y+v*t; p.x,p.y=x+.08*j,yy; p.yaw=-.05*j+.04; p.pose(ph=t*3.6/s**.5+j*1.3,amp=.50,lean=.16,t=t,z0=float(hz_(np.float64(p.x),np.float64(yy)))+.03,nod=-.10); (p.reach(1,np.array([p.x+.24,p.y+.40,p.z0+1.02]),(.8,-.5,-.6)) if j==1 else 0); parts.append((p.mesh(),I,(0,0,0))); mt=mt+PEO(hair=(.08,.06,.05),top=[(.5,.42,.40),(.44,.46,.55),(.55,.5,.4),(.36,.4,.36),(.52,.5,.5)][j],leg=(.16,.16,.18))
    ms=join(parts); cam=Cam((-1.7+.05*t,.0+.30*t,2.30+.07*t),(2.1,17+.25*t,6.0),46); y=6.5+v*t; fl=np.array([1.25,y+.55,float(hz_(np.float64(1.),np.float64(y)))+1.05]); aim=np.array([3.4,24,float(hz_(np.float64(3.4),np.float64(24.)))+2.4]); d=aim-fl; vs=np.array([3.4,28.5,float(hz_(np.float64(3.4),np.float64(28.5)))+3.4])
    L,E,ID=draw(ms,cam,mt,[light(fl,(300,275,215),1.2,d=d,ci=math.cos(.13),co=math.cos(.30),wrap=.35),light((-16,-22,26),(230,250,330),2,wrap=.1),light(vs+[0,2,-2.6],(3.5,1.5,.7),1.5,wrap=.3)],amb=(.010,.010,.014))
    fp_=cam.pts(np.array([fl,aim+[.9,0,.3],aim-[.9,0,.3]]))[:,:2]; bm=np.zeros((H//8,W//8),np.float32); cv2.fillConvexPoly(bm,np.round(fp_/8*16).astype(np.int32),1.,16,4); yy,xx=np.mgrid[0:H//8,0:W//8].astype(np.float32)*8; dd=np.hypot(xx-fp_[0,0],yy-fp_[0,1])/np.linalg.norm(fp_[1]-fp_[0]); bm=cv2.resize(cv2.GaussianBlur(bm*np.clip(1-dd*.8,0,1)*.075,(0,0),2),(W,H)); bm[(ID>=0)&(buf('iz',(H,W))>1/float(cam.pts(fl[None])[0,3]))]=0; L+=bm[...,None]*np.float32(WRM)
    G=[z for z in stars(0,11,60,t,.35) if not(0<=z[0]<W and 0<=z[1]<H and ID[int(z[1]),int(z[0])]>=0)]; e=ss(seen,seen+.9,t)*(1-.9*(abs(((t-seen)%2.7)-2.2)<.07)); q=vis(cam,vs); fz=vis(cam,fl+d/np.linalg.norm(d)*.12,ID)
    if q: o=.34*cam.f/q[2]; G+=[(q[0]+s*o,q[1],20,(1.,.42,.12),1.15*e,1.) for s in(-1,1)] if e>0 else []
    if fz: G.append((fz[0],fz[1],20,WRM,.9,1.))
    return chalk(L,E,k,expo=4.8,glow=G),(cam,ID)
@functools.lru_cache(None)
def folk7(n,j): return Folk(n,0,0,0,3+7*j)
# ---------- flat drawings: lines into E, light into L (1920x1080 units)
class Pad:
    def __init__(s): s.L=np.zeros((H//2,W//2,3),np.float32); s.E=buf('Ep',(H,W),np.uint8); s.E[:]=0
    def line(s,P,w=2.,v=230,closed=False): cv2.polylines(s.E,[np.round(np.float32(P)*2*16).astype(np.int32)],closed,v,max(1,int(w*2)),16,4)
    def fill(s,P,c): cv2.fillPoly(s.L,[np.round(np.float32(P)*16).astype(np.int32)],tuple(map(float,c)),16,4)
    def go(s,k,glow=(),expo=4.6,sat=.8): return chalk(f4(cv2.resize(s.L,(W,H),interpolation=1)),s.E,k,expo=expo,sat=sat,glow=[(a*2,b*2,r*2,c,v,o) for a,b,r,c,v,o in glow])
grow=lambda P,u:along_(P,min(1,max(0,u)))
def along_(P,u):
    P=np.float32(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s_=u*L[-1]; i=min(len(P)-2,int(np.searchsorted(L,s_,'right')-1)); return np.float32([*P[:i+1],P[i]+(P[i+1]-P[i])*((s_-L[i])/max(1e-6,L[i+1]-L[i]))])
def warm(k,t,ground=0.,layer=0.,bend=0.,truck=0.,roof=0.,boat=0.,dot=0.):
    """radar on the left, warm air on top, the beam comes back down. each part 0..1"""
    p=Pad(); g=890.; up=lambda x:g
    x=np.linspace(60,1860,120); p.line(np.column_stack([x,np.full(120,g)+2*np.sin(x/60)]),2.4); p.fill([(60,g),(1860,g),(1860,1010),(60,1010)],[.012,.018,.022*(1+0*ground)])
    if ground>0: # cool air near the ground
        for i in range(26): xx=90+i*70; yy=g-24-14*math.sin(i*2.3+t*1.1); p.line([(xx+12*math.sin(a+t*1.4+i),yy-a*6) for a in np.linspace(0,5,14)],1.5,int(150*ground))
    # the radar: building, mast, dish
    p.line([(130,g),(130,800),(300,800),(300,g)],2.6); [p.line([(q,820),(q+26,820),(q+26,850),(q,850)],1.8,190,True) for q in(150,200,250)]; p.line([(200,800),(215,700),(230,800)],2.4); a=np.linspace(-1.15,1.15,20); dx,dy=215,690; p.line(np.column_stack([dx-18+52*np.cos(a)-34,dy+58*np.sin(a)]),3.4); p.line([(dx-26,dy),(dx+30,dy-4)],2.); p.fill([(130,800),(300,800),(300,g),(130,g)],(.05,.05,.055))
    if layer>0:
        n=60; xs=np.linspace(60,1860,n); top=np.column_stack([xs,388+12*np.sin(xs/150+t*.35)]); bot=np.column_stack([xs,520+12*np.sin(xs/170+1+t*.3)]); m=max(2,int(n*layer)); p.fill(np.vstack([top[:m],bot[:m][::-1]]),(.17,.062,.022)); p.line(top[:m],2.,210); p.line(bot[:m],2.,210)
    G=[]; txs=(1010,1290,1600)
    for j,(xe,on) in enumerate(zip(txs,(truck,roof,boat))):
        if on<=0: continue
        xs=np.linspace(0,1,50); xm=(250+xe)/2; P=np.column_stack([250+(xe-250)*xs,686-(686-458+8*j)*4*xs*(1-xs)+(g-20-686)*xs**2*1.0]); q=grow(P,on*1.6); 
        for o in(-7,7): p.line(q+np.float32([0,o]),2.,235)
        if on*1.6<1: G.append((q[-1][0],q[-1][1],11,GRN,1.,1.))
        else: u=((t*.55+j*.33)%1); z=grow(P,u)[-1]; G.append((z[0],z[1],8,GRN,.9,1.)); G.append((xe,g-22,22,GRN,.55,0.))
    # the things on the ground
    if truck>0: c=1010; p.line([(c-60,g-12),(c-60,g-62),(c+22,g-62),(c+22,g-12)],2.6,240,True); p.line([(c+22,g-48),(c+48,g-48),(c+62,g-30),(c+62,g-12),(c+22,g-12)],2.6,240); [p.line([(c+q+10*math.cos(b),g-10+10*math.sin(b)) for b in np.linspace(0,6.3,16)],2.6,240) for q in(-38,42)]
    if roof>0: c=1290; p.line([(c-55,g),(c-55,g-62),(c,g-108),(c+55,g-62),(c+55,g)],2.6,240); p.line([(c-14,g),(c-14,g-36),(c+14,g-36),(c+14,g)],2.,200)
    if boat>0: c=1600; p.line([(c-70,g-26),(c+74,g-26),(c+50,g-2),(c-52,g-2)],2.6,240,True); p.line([(c-20,g-26),(c-20,g-52),(c+24,g-52),(c+24,g-26)],2.2,220); [p.line([(q,g+16+4*math.sin(q/18+t*2)) for q in range(c-150+20*i,c+160,12)],1.6,160) for i in(0,1)]; 
    if bend>0 and truck<=0:   # the plain beam goes straight up and away first
        q=grow([(250,686),(1500,60)],bend); [p.line(q+np.float32([0,o]),2.,235) for o in(-7,7)]
        if bend<1: G.append((q[-1][0],q[-1][1],11,GRN,1.,1.))
    if dot>0: # what the man at the screen sees
        cx,cy,R=1610,214,140; b=np.linspace(0,6.29,60); p.fill(np.column_stack([cx+R*np.cos(b),cy+R*np.sin(b)]),(.008,.022,.009)); [p.line(np.column_stack([cx+q*np.cos(b),cy+q*np.sin(b)]),w_,v) for q,w_,v in((R,3,255),(R*.66,1.4,110),(R*.33,1.4,110))]; s=t*1.2; p.line([(cx,cy),(cx+R*math.sin(s),cy-R*math.cos(s))],1.8,220); G+=[(cx+q[0],cy+q[1],7,GRN,min(1,max(0,dot*3-i))*(.65+.35*math.sin(s-i)),1.) for i,q in enumerate(((58,-30),(-22,-70),(-68,38)))]
    return p.go(k,G)
RIV=[(-77.115,38.930),(-77.095,38.912),(-77.073,38.903),(-77.060,38.896),(-77.053,38.886),(-77.046,38.876),(-77.036,38.866),(-77.030,38.855),(-77.030,38.840),(-77.036,38.822),(-77.036,38.800),(-77.030,38.780),(-77.040,38.755)]
ANA=[(-77.024,38.853),(-77.010,38.866),(-76.995,38.873),(-76.975,38.879),(-76.963,38.894),(-76.950,38.910),(-76.940,38.925)]
BOR=[(-77.1198,38.9343),(-77.0410,38.9955),(-76.9094,38.8928),(-77.0390,38.7916)]
PT=dict(NAT=(-77.0375,38.852),AND=(-76.867,38.811),WH=(-77.0365,38.8977),CAP=(-77.009,38.8899),RIV=(-76.930,38.963),BOL=(-77.012,38.842),NCS=(-75.607,39.678),WAS=(-77.0365,38.895),FLA=(-80.65,38.72))
def merc(c,z): 
    x0,y0=c; k=math.cos(math.radians(y0)); return lambda q:np.float32([(q[0]-x0)*k*z+960,540-(q[1]-y0)*z])
def dcmap(k,t,c=(-76.985,38.878),z=4300.,dots=(),paths=(),glow=(),rings=(),labels=()):
    p=Pad(); m=merc(c,z); 
    sm=lambda Q:cv2.GaussianBlur(np.float32([along_(Q,u)[-1] for u in np.linspace(0,1,90)])[None],(9,1),2,borderType=cv2.BORDER_REPLICATE)[0]
    for Q,w0,w1 in((RIV,.0052,.0100),(ANA,.0050,.0026)):
        C_=sm(np.float32(Q)); d=np.gradient(C_,axis=0); n=np.column_stack([-d[:,1],d[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True); w=np.linspace(w0,w1,90)[:,None]; a=[m(x) for x in C_+n*w]; b=[m(x) for x in C_-n*w]; p.fill(np.vstack([a,b[::-1]]),(.030,.055,.095)); p.line(a,2.,190); p.line(b,2.,190)
    B=[m(b) for b in BOR]; B.append(B[0]); [p.line([lerp(a,b,i/14),lerp(a,b,(i+.55)/14)],1.8,150) for a,b in zip(B,B[1:3+1]) for i in range(14)]
    q=rng(4); 
    G=[]
    for i in range(420):
        a=q.normal(0,.034),q.normal(0,.030); r=m((-77.02+a[0],38.905+a[1])); G.append((r[0],r[1],1.7,WRM,.38*q.random()+.1,0.))
    for a,b,u,col in paths: 
        P=grow([m(a),m(b)],u); p.line(P,3.4,255); 
        if u>0: G.append((P[-1][0],P[-1][1],9,col,1.,1.))
    for q_,r,v in rings:
        if v>0: C=m(q_); b=np.linspace(0,6.29,70); p.line(np.column_stack([C[0]+r*np.cos(b),C[1]+r*np.sin(b)]),2.2,int(235*v))
    for q_,r,col,v in glow: C=m(q_); G.append((C[0],C[1],r,col,v,1.))
    return p.go(k,G),m
if __name__=='__main__':
    import sys,time; T=[]
    bl=[blip(.42,.3),blip(.52,.22),blip(.35,.10),blip(.60,.35),blip(.55,.05)]
    J=dict(city=lambda:city(3,3,[(.30+.13*i,.22+.03*(i%2),20,WHT,1.) for i in range(4)]),jets=lambda:jets(3,3),chase=lambda:patt(3,3),round=lambda:patt(4,3,'round'),dc4=lambda:airliner(3,3,(2.3,)),b25=lambda:bomber(3,3),scope=lambda:bigscope(3,3,bl),crowd=lambda:room_crowd(4,3,2.),two=lambda:room_two(3,3,.5),tower=lambda:tower(3,3,lambda t:[(.66,.30,22,WHT,1.),(.80,.24,20,ORA,1.)]),roof=lambda:roof(4,3)[0],hill=lambda:hill(6.5,3)[0],warm=lambda:warm(3,3,1,1,0,1,1,1,1),map=lambda:dcmap(3,3,paths=[(PT['AND'],PT['RIV'],.7,GRN)],glow=[(PT['NAT'],12,WHT,1.),(PT['AND'],10,WHT,1.)],rings=[(PT['NAT'],40,1.)])[0])
    for n in sys.argv[1:] or J: t0=time.time(); f=J[n](); print(n,round(time.time()-t0,2),flush=True); cv2.imwrite(f'/tmp/sc_{n}.jpg',cv2.resize(f,(1920,1080),interpolation=3),[1,90]); T.append(cv2.resize(f,(960,540),interpolation=3))
    if len(T)%2: T.append(T[0]*0)
    cv2.imwrite('/tmp/s.jpg',np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]),[1,90])
