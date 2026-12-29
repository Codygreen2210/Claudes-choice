# HAND SYSTEM for every 3D person (MakeHuman 'default' rig). exec() it after brakes/man.py's rig functions (gm, hd, tl, turn, rx, limb, BAS, MC, REST_).
# A hand is never turned by a free matrix. It is set by the joints a real arm has, each held inside its real range, so an impossible hand can't be made:
#   turn_   forearm twist, degrees: 0 = thumb up with the elbow bent, + = palm down (max 78), - = palm up (max -80)
#   bend    wrist toward the palm + (max 60) / toward the back - (max -50)
#   side    wrist toward the thumb + (max 15) / toward the little finger - (max -25)
#   shape   a named finger shape or a mix of two: every knuckle in degrees
#   set_hand(k,turn_,bend,side,shape)     face(k,palm,fingers)->(turn_,bend,side) nearest legal hand       put(k,centre,...) palm centre on a point
#   grip(k,dist,...) bends each finger until its pad touches a prop       read(k) measures a hand from the bare bones      inspect() rules for one frame
import math,numpy as np
from mathutils import Vector,Matrix,Quaternion
LIM=dict(turn=(-80,78),bend=(-50,60),side=(-25,15),k1=(-15,90),k2=(0,105),k3=(0,75)); EASY=dict(turn=(-65,65),bend=(-32,42),side=(-16,10))
R_D=math.pi/180; clampd=lambda v,l:min(l[1],max(l[0],v))
def _frame0(k,M=None):
    """forearm line and the 'thumb up' side of the elbow, carried by the forearm bone BEFORE any twist"""
    u=(hd('wrist.'+k)-hd('lowerarm01.'+k)).normalized(); a=(gm('lowerarm01.'+k).to_3x3()@A0L[k]); a=(a-u*a.dot(u)).normalized(); return u,a,(u.cross(a) if k=='L' else a.cross(u))
A0L={}; RESTH={}
def _init():
    k0=dict(BAS); BAS.clear(); MC.clear()
    for k in 'LR':
        E=hd('lowerarm01.'+k); u=(hd('wrist.'+k)-E).normalized(); s=hd('upperarm01.'+k)-E; a=(s-u*s.dot(u)).normalized(); A0L[k]=gm('lowerarm01.'+k).to_3x3().inverted()@a
        F=handframe(k); q=dict(F=F.copy()); ha,hdn,hn=(F.col[i].copy() for i in range(3)); q['turn']=_read(k)[0]
        for i in(2,3,4,5):
            v=[_bdir(i,j,k) for j in(1,2,3)]; b=v[0]-hn*v[0].dot(hn); b.normalize(); ax=b.cross(hn); q[i]=[_fr(x,ax) for x in v]
        v=[_bdir(1,j,k) for j in(1,2,3)]; q[1]=[_fr(x,x.cross(_pad(x,ha,hdn,hn))) for x in v]; RESTH[k]=q
    BAS.clear(); BAS.update(k0); MC.clear()
def _bdir(i,j,k): return ((hd(f'finger{i}-{j+1}.{k}') if j<3 else tl(f'finger{i}-3.{k}'))-hd(f'finger{i}-{j}.{k}')).normalized()
def _fr(v,ax): x=v.normalized(); z=(ax-x*ax.dot(x)).normalized(); return Matrix((x,z.cross(x),z)).transposed()
def _pad(v,a,d,n): p=a*-.62+n*.78; return (p-v*p.dot(v)).normalized()          # which way the thumb's pad looks
def _read(k):
    """turn, bend, side measured from the bones alone (geometry, not from what was asked for)"""
    S,E,W=hd('upperarm01.'+k),hd('lowerarm01.'+k),hd('wrist.'+k); u=(W-E).normalized(); s=S-E; a0=s-u*s.dot(u)
    a0=a0.normalized() if a0.length>.05 else _frame0(k)[1]; F=handframe(k); a,d,n=(F.col[i] for i in range(3)); n0=u.cross(a0) if k=='L' else a0.cross(u)
    bend=math.asin(max(-1,min(1,-n.dot(u)))); side=math.asin(max(-1,min(1,-a.dot(u)/max(.2,math.cos(bend)))))
    a1=a*math.cos(side)+d*math.sin(side); t=math.atan2(a1.dot(n0),a1.dot(a0))
    if d.dot(u)<0: bend=math.copysign(math.pi-abs(bend),bend)
    return t/R_D,bend/R_D,side/R_D
SHAPES=dict(     # knuckle, middle, tip for index..little; spread; thumb: bone line (thumb side, along fingers, out of palm), bends
 relaxed=dict(f=[(16,26,13),(22,32,17),(27,36,19),(31,38,20)],sp=1.0,th=(.60,.72,.34),tb=(10,14)),
 loose  =dict(f=[(28,40,20),(34,46,24),(38,50,26),(42,50,26)],sp=.8,th=(.52,.74,.42),tb=(16,20)),
 brace  =dict(f=[(4,12,7),(6,14,8),(8,16,9),(9,18,10)],sp=2.0,th=(.78,.56,.28),tb=(4,6)),
 flat   =dict(f=[(10,14,8),(12,16,9),(14,18,10),(16,20,11)],sp=.9,th=(.62,.74,.26),tb=(6,8)),
 fist   =dict(f=[(74,92,50),(80,96,54),(84,98,54),(86,96,52)],sp=.1,th=(.34,.66,.67),tb=(34,46)),
 cup    =dict(f=[(36,42,22),(40,46,24),(43,48,25),(46,48,25)],sp=.7,th=(.42,.60,.68),tb=(18,24)))
def mix(A,B,w):
    A=SHAPES[A] if isinstance(A,str) else A; B=SHAPES[B] if isinstance(B,str) else B; w=min(1,max(0,w)); l=lambda x,y:x+(y-x)*w
    return dict(f=[tuple(l(p,q) for p,q in zip(a,b)) for a,b in zip(A['f'],B['f'])],sp=l(A['sp'],B['sp']),th=tuple(l(p,q) for p,q in zip(A['th'],B['th'])),tb=tuple(l(p,q) for p,q in zip(A['tb'],B['tb'])))
SPREAD={2:7,3:0,4:-6,5:-13}
def finger(k,i,ang,sp=1.):
    F=handframe(k); a,d,n=(F.col[j].copy() for j in range(3)); t1,t2,t3=clampd(ang[0],LIM['k1']),clampd(ang[1],LIM['k2']),clampd(ang[2],LIM['k3']); s=SPREAD[i]*sp*max(0,1-max(0,t1)/80)*R_D; b=d*math.cos(s)+a*math.sin(s); ax=b.cross(n); c=0
    for j,t in((1,t1),(2,t2),(3,t3)): c+=t*R_D; v=b*math.cos(c)+n*math.sin(c); cur=_cur(k,i,j); turn(f'finger{i}-{j}.{k}',(_fr(v,ax)@cur.transposed()).to_quaternion())
def _cur(k,i,j): # the bone's present frame = its rest frame carried by the bone
    b=f'finger{i}-{j}.{k}'; return (gm(b)@REST_[b].inverted()).to_3x3()@RESTH[k][i][j-1]
def thumb(k,line,tb):
    F=handframe(k); a,d,n=(F.col[j].copy() for j in range(3)); v=(a*line[0]+d*line[1]+n*line[2]).normalized(); p=_pad(v,a,d,n); ax=v.cross(p); c=0
    for j,t in((1,0),(2,clampd(tb[0],(-5,55))),(3,clampd(tb[1],(-8,75)))): c+=t*R_D; w=v*math.cos(c)+p*math.sin(c); turn(f'finger1-{j}.{k}',(_fr(w,ax)@_cur(k,1,j).transposed()).to_quaternion())
def shape_hand(k,sh):
    sh=SHAPES[sh] if isinstance(sh,str) else sh
    for i in(2,3,4,5): finger(k,i,sh['f'][i-2],sh['sp'])
    thumb(k,sh['th'],sh['tb'])
def _axes(k,t,b,s,F0):
    u,a0,n0=F0; t,b,s=t*R_D,b*R_D,s*R_D; a1=a0*math.cos(t)+n0*math.sin(t); n1=n0*math.cos(t)-a0*math.sin(t); d2=u*math.cos(b)+n1*math.sin(b); n2=n1*math.cos(b)-u*math.sin(b); return Matrix((a1*math.cos(s)-d2*math.sin(s),d2*math.cos(s)+a1*math.sin(s),n2)).transposed()
def arm(k,T,pole):
    """always place an arm with this: it starts from a clean arm, so no old twist is left in it"""
    for n in [n for n in BAS if n.endswith('.'+k) and n.startswith(('upperarm','lowerarm','wrist','metacarpal','finger'))]: del BAS[n]
    MC.clear(); limb('upperarm01.'+k,'lowerarm01.'+k,'wrist.'+k,T,pole)
def set_hand(k,turn_=0,bend=0,side=0,shape='relaxed'):
    """call right after arm(): twists the forearm along its length, then the wrist, then the fingers"""
    t,b,s=clampd(turn_,LIM['turn']),clampd(bend,LIM['bend']),clampd(side,LIM['side']); F0=_frame0(k); G=_axes(k,t,b,s,F0); tw=(t-RESTH[k]['turn'])*R_D*(1 if k=='L' else -1)
    # the skin of the forearm shares the twist: a quarter near the elbow, most of it by the wrist
    for bn,w in(('lowerarm01.'+k,.25),('lowerarm02.'+k,.45)): turn(bn,Quaternion(F0[0],tw*w))
    turn('wrist.'+k,(G@handframe(k).transposed()).to_quaternion()); 
    if shape is not None: shape_hand(k,shape)
    return G
def face(k,palm,fingers=None,ease=1.,keep=0.):
    """nearest hand a person could make with the palm looking along `palm` (and the fingers along `fingers`): forearm twist first, then the wrist helps"""
    u,a0,n0=_frame0(k); p=Vector(palm).normalized(); q=p-u*p.dot(u); L=EASY if ease<=1 else LIM
    t=math.atan2(-q.dot(a0),q.dot(n0))/R_D if q.length>.12 else 0.
    tc=clampd(t,L['turn']) if abs(t)<150 else (L['turn'][1] if keep>=0 else L['turn'][0]); a1=a0*math.cos(tc*R_D)+n0*math.sin(tc*R_D); n1=n0*math.cos(tc*R_D)-a0*math.sin(tc*R_D)
    b=math.atan2(-p.dot(u),max(.15,p.dot(n1)))/R_D; s=0.
    if fingers is not None: f=Vector(fingers).normalized(); s=math.atan2(f.dot(a1),max(.2,f.dot(u)))/R_D
    return tc,clampd(b,L['bend']),clampd(s,L['side'])
def match(k,G,clamp=True):
    """the forearm twist, wrist bend and side that give EXACTLY the hand frame G (columns: thumb side, fingers, out of the palm), then held inside real limits. Second value: degrees it had to give up"""
    u,a0,n0=_frame0(k); a,d,n=(G.col[i].normalized() for i in range(3)); b_=-math.asin(max(-1,min(1,n.dot(u)))); n1=(n+u*math.sin(b_))/max(.05,math.cos(b_)); t=math.atan2(-n1.dot(a0),n1.dot(n0)); a1=a0*math.cos(t)+n0*math.sin(t); s_=math.atan2(d.dot(a1),a.dot(a1)); r=(t/R_D,b_/R_D,s_/R_D); c=(clampd(r[0],LIM['turn']),clampd(r[1],LIM['bend']),clampd(r[2],LIM['side'])); return (c if clamp else r),sum(abs(x-y) for x,y in zip(r,c))
def lock(k,F,rel,pole,shape,roll=None):
    """keep a grip exactly as it was fitted: F = the prop's frame now, rel = the hand frame and wrist point in the prop's frame. roll=(axis,[angles]) lets a hand slide round a round bar to stay comfortable"""
    Gr,Wr=rel; best=None
    for q in (roll[1] if roll else (0,)):
        Q=F@Matrix.Rotation(q,4,roll[0]) if roll else F; T=Q@Wr; arm(k,T,pole); G=Q.to_3x3()@Gr; tb,ov=match(k,G); c=ov*10+(tb[1]/45)**2+(tb[0]/70)**2*.5+(tb[2]/14)**2*.3+(roll[2](q) if roll and len(roll)>2 else 0)
        if best is None or c<best[0]: best=(c,T,tb,ov)
    _,T,tb,ov=best; arm(k,T,pole); set_hand(k,*tb,shape); return T,tb,ov
def aim(k,T,pole,palm,fingers,shape):
    """a hand put at wrist point T with the palm and fingers pointing exactly this way if a person could do it"""
    arm(k,T,pole); n=Vector(palm).normalized(); d=Vector(fingers); d=(d-n*d.dot(n)).normalized(); a=(n.cross(d) if k=='L' else d.cross(n)); G=Matrix((a,d,n)).transposed(); tb,ov=match(k,G); set_hand(k,*tb,shape); return tb,ov
def palm_c(k): return hd('wrist.'+k)*.42+hd('finger3-1.'+k)*.58
def put(k,c,palm,fingers,pole,shape='relaxed',off=(0,0,0),ease=1.,it=7,tbs=None):
    """palm centre on c (+off in the hand's own axes: thumb side, fingers, out of palm); the arm and wrist find a legal way there"""
    T=Vector(c)
    for _ in range(it):
        arm(k,T,pole); t=tbs or face(k,palm,fingers,ease); G=set_hand(k,*t,None); T=T+(Vector(c)+G@Vector(off)-palm_c(k))
    arm(k,T,pole); t=tbs or face(k,palm,fingers,ease); G=set_hand(k,*t,shape); return T,t,G
def read(k):
    tw_,bn_,sd_=_read(k); F=handframe(k); a,d,n=(F.col[i] for i in range(3)); out=[]
    for i in(2,3,4,5):
        v=[_bdir(i,j,k) for j in(1,2,3)]; b=(v[0]-n*v[0].dot(n)); b=(b if b.dot(d)>0 or abs(v[0].dot(n))<.6 else -b); b=(b if b.length>.05 else d).normalized(); f=lambda x:math.atan2(x.dot(n),x.dot(b))/R_D; g=[f(x) for x in v]; g=[g[0],(g[1]-g[0])%360,(g[2]-g[1])%360]; out.append([q-360 if q>180 else q for q in g])
    return dict(turn=tw_,bend=bn_,side=sd_,fingers=out,thumb=_bdir(1,1,k).dot(a))
def inspect(k,prev=None,dt=1/30):
    """every rule a real hand obeys; returns the broken ones"""
    r=read(k); bad=[]
    for nm in('turn','bend','side'):
        lo,hi=LIM[nm]
        if not lo-4<=r[nm]<=hi+4: bad.append(f'{nm} {r[nm]:.0f}')
    for i,f in zip((2,3,4,5),r['fingers']):
        if f[0]<-22 or f[1]<-6 or f[2]<-6: bad.append(f'finger{i} bends backward {[round(x) for x in f]}')
        if f[0]>97 or f[1]>112 or f[2]>82: bad.append(f'finger{i} over-bent {[round(x) for x in f]}')
    if r['thumb']<-.05: bad.append('thumb on the wrong side')
    tips=[tl(f'finger{i}-3.{k}') for i in(2,3,4,5)]; kn=[hd(f'finger{i}-1.{k}') for i in(2,3,4,5)]; ac=(kn[0]-kn[3]).normalized(); o=[x.dot(ac) for x in tips]
    if any(o[i]<o[i+1]-.004 for i in range(3)): bad.append('fingers cross')
    if prev:
        for nm,mx in(('turn',900),('bend',700),('side',500)):
            if abs(r[nm]-prev[nm])/dt>mx: bad.append(f'{nm} snaps {abs(r[nm]-prev[nm])/dt:.0f} deg/s')
    return bad,r
def grip(k,dist,start='cup',gap=.0012,pads=(2,3,4,5),want=None,say=True,rounds=3):
    """close the fingers on a prop from an open shape. dist(X)=distance of points to the prop (minus = inside). want[i](X)=distance of the tip pad to where it should land"""
    sh=mix(start,start,0); sh['f']=[list(f) for f in sh['f']]; keep=dict(BAS); al={i:fall(k,i) for i in(1,2,3,4,5)}; tip={i:fsel(k,i,3) for i in(1,2,3,4,5)}; res={}
    nb=None
    def cost_f(i,a):
        nonlocal nb
        BAS.clear(); BAS.update(keep); MC.clear(); finger(k,i,a,sh['sp']); X=hskin(k,al[i]); d=dist(X).min(); Y=hskin(k,tip[i]); w=(want[i] if want and i in want else dist)(Y).min(); q=SHAPES['cup']['f'][i-2]; return 9000*max(0,gap-d)+110*min(.05,max(0,w-gap))+.00022*((a[0]-q[0])**2+(a[1]-q[1])**2)+.0004*(a[2]-.58*a[1])**2+.05*max(0,4-a[0])**2*.1+(0 if nb is None else .0005*((a[0]-nb[0])**2+(a[1]-nb[1])**2)),d,w
    for i in sorted(pads,key=lambda q:(3,4,5,2).index(q)):
        nb=sh['f'][{4:3,5:4,2:3}[i]-2] if i!=3 and {4:3,5:4,2:3}[i] in res else None; best=None
        for a in range(-5,91,8):
            for b in range(5,104,9): c=cost_f(i,(a,b,.58*b)); best=(c[0],(a,b,.58*b),c[1],c[2]) if best is None or c[0]<best[0] else best
        st=6.
        while st>.4:
            imp=False
            for j in range(3):
                for z in(-st,st):
                    u=list(best[1]); u[j]+=z; u=[clampd(u[0],LIM['k1']),clampd(u[1],LIM['k2']),clampd(u[2],LIM['k3'])]; c=cost_f(i,u)
                    if c[0]<best[0]-1e-7: best=(c[0],tuple(u),c[1],c[2]); imp=True
            if not imp: st*=.5
        sh['f'][i-2]=best[1]; res[i]=(round(best[2]*1000,1),round(best[3]*1000,1))
    r=np.random.default_rng(2); b=None; p0=np.array([*SHAPES['cup']['th'],18,24.])
    def cost_t(p):
        BAS.clear(); BAS.update(keep); MC.clear(); thumb(k,p[:3],p[3:]); d=dist(hskin(k,al[1])).min(); w=(want[1] if want and 1 in want else dist)(hskin(k,tip[1])).min(); return 9000*max(0,gap-d)+110*min(.05,max(0,w-gap))+.25*((p[:3]-p0[:3])**2).sum()+.00008*((p[3:]-p0[3:])**2).sum(),d,w
    for it in range(700):
        p=(p0 if b is None else b[1])+r.normal(size=5)*np.array([.25,.25,.25,14,16])*(1 if it<300 else .25); p[0]=min(.95,max(.05,p[0])); p[1]=min(.95,max(.2,p[1])); p[2]=min(.95,max(.0,p[2])); p[3]=clampd(p[3],(-5,55)); p[4]=clampd(p[4],(-8,75)); c=cost_t(p); b=(c[0],p,c[1],c[2]) if b is None or c[0]<b[0] else b
    sh['th']=tuple(b[1][:3]); sh['tb']=tuple(b[1][3:]); res[1]=(round(b[2]*1000,1),round(b[3]*1000,1)); BAS.clear(); BAS.update(keep); MC.clear(); shape_hand(k,sh)
    if say: print('grip',k,'finger: closest skin mm, tip pad mm',res); print('   bends',[[round(float(x)) for x in f] for f in sh['f']],'thumb',[round(float(x),2) for x in sh['th']],[round(float(x)) for x in sh['tb']])
    return sh
_init()
