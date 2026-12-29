# The whole 34.5 s: body poses, chutes, lines, camera -> dat/anim.json + anim.bin.   python3 anim.py
import bpy,numpy as np,json,math,sys,time
from mathutils import Vector,Matrix,Quaternion,Euler
R_='/root/vt/para/'; bpy.ops.wm.open_mainfile(filepath=R_+'man.blend'); D=bpy.data; TT=json.load(open(R_+'times.json')); TOTAL=TT['total']; NF=int(round(TOTAL*30)); FPS=30
exec(open('/home/claude/claudes-choice/studio/samples/blender/brakes/man.py').read().split("# skinning for the fitting")[0])
Z=np.load(R_+'dat/rest.npz'); SKZ=np.load(R_+'dat/skin.npz'); BONES=list(Z['names']); NB=len(BONES); RI=np.array([np.linalg.inv(np.array(REST_[n])) for n in BONES])
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def sm(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
lerp=lambda a,b,w:a+(b-a)*w
from scipy.interpolate import PchipInterpolator
def K(*k): t=[x[0] for x in k]; v=np.array([np.atleast_1d(x[1]) for x in k],float); f=PchipInterpolator(t,v); return lambda x:(lambda r:float(r[0]) if len(r)==1 else r)(f(min(t[-1],max(t[0],x))))
def rnd(t,s,fr=1.): return sum(math.sin(t*fr*w+s*q)*a for w,q,a in((1.7,1.3,.5),(3.1,2.7,.3),(5.3,4.1,.2)))
PIV=Vector((0,0,1.25))
# ---------- when things happen (from the voice)
T_KNOT=1.35; T_GRAB=12.95; T_RIP=13.86; T_CUT=14.72; T_LG=16.6; T_FIRE=24.98; T_SNIP=26.14; T_LAUNCH=26.80; T_SLAM=28.10; T_LAND=30.35
ALT=K((0,3050),(2.4,2900),(7.2,2480),(11.4,2120),(14.7,1800),(16.3,1560),(19.6,1120),(22.2,960),(24.0,812),(24.95,751),(25.5,747),(26.9,738),(27.6,560),(28.3,430),(28.9,400),(29.6,380))
def alt_m(t):                                              # metres from his chest to the ground
    if t<29.62: return ALT(t)*.3048
    return K((29.6,9.5),(29.85,5.6),(30.1,2.75),(T_LAND,1.262),(T_LAND+.16,1.10),(T_LAND+.7,1.232),(40,1.236))(t)
pitch=K((0,38),(.35,8),(.8,-24),(1.4,-6),(2.4,-14),(5,-9),(9,-13),(11.5,-8),(14.72,-9),(15.0,2),(15.7,38),(16.5,62),(19.8,86),(22,90),(26.9,90),(27.35,82),(28.05,20),(28.45,-26),(28.95,8),(29.5,-8),(T_LAND,-3),(T_LAND+.25,9),(T_LAND+.8,2),(31.6,0),(40,0))
def tumble(t): return 2*math.pi*(K((16.1,0),(17.0,.14),(18.2,.50),(19.3,.86),(20.1,1.0))(t))
TAX=Vector((.35,.86,.36)).normalized()
def yaw(t):
    if t<14.8: return math.radians(14*math.sin(t*1.05+.4)+K((0,0),(3,10),(7,-22),(11.3,0),(14.8,0))(t))
    return 0.
def Rbody(t): 
    sw=math.radians(5*rnd(t,2.1,1.3))*(1-ss(11.4,11.9,t)*.6)*(1-ss(29.2,29.9,t)); w=(1-ss(14.7,15.2,t)) if t<20 else ss(27.3,28.2,t)*(1-ss(28.9,29.6,t)); e=Matrix.Rotation(yaw(t),3,'Z')@Matrix.Rotation(sw*w,3,'Y')@Matrix.Rotation(math.radians(pitch(t)+(1.6*rnd(t,5.,2.2) if 15<t<27 else 0)),3,'X')
    th=tumble(t); return Matrix.Rotation(th,3,TAX)@e
def Rcam(t): th=tumble(t); return Matrix.Rotation(th-.42*math.sin(th),3,TAX)
def Cpos(t):                                                # small lurches, so he never sits dead still
    v=Vector((.05*rnd(t,1.),.05*rnd(t,3.),.045*rnd(t,6.,1.4)))*(1-ss(29.0,29.6,t)); 
    if t<1.8: v.z+=.42*math.exp(-((t-.42)/.26)**2)-.25*math.exp(-((t-.95)/.3)**2)
    v.z+=-.55*sm(14.75,15.5,t)*(1-sm(15.6,16.8,t)); v.z+=.75*math.exp(-((t-28.32)/.16)**2) if t>27.5 else 0
    return v
def World(t): return Matrix.Translation(Cpos(t))@Rbody(t).to_4x4()@Matrix.Translation(-PIV)
# ---------- poses
def legs(t):
    hang=lambda s,q:(.165*s+.03*rnd(t,s*3,2.1),-.13+.13*math.sin(t*3.1+q)+.05*rnd(t,s,3),.135+.05*math.sin(t*2.3+q*1.7)); fly=lambda s,q:(.27*s+.02*rnd(t,s*5,2.6),.30+.03*rnd(t,s,2.9),.36+.05*rnd(t,s*2,2.2)); tum=lambda s,q:(.23*s+.09*rnd(t,s*4,2.4),.10+.20*rnd(t,s*2+1,2.0),.36+.14*rnd(t,s+4,1.9)); land=lambda s,q:(.135*s,-.05,.12); stand=lambda s,q:(.150*s,-.013,.072)
    w=[hang,fly,tum,land,stand]; W=np.array([(1-ss(14.8,15.9,t))+ss(27.4,28.4,t)*(1-ss(28.9,29.6,t)),ss(14.8,15.9,t)*(1-ss(16.3,17.0,t))+ss(19.6,20.6,t)*(1-ss(27.4,28.4,t)),ss(16.3,17.0,t)*(1-ss(19.6,20.6,t)),ss(28.9,29.6,t)*(1-ss(T_LAND,T_LAND+.7,t)),ss(T_LAND,T_LAND+.7,t)]); out={}
    for s,k,q in((1,'L',0.),(-1,'R',1.9)): out[k]=Vector(sum((np.array(f(s,q))*x for f,x in zip(w,W)),np.zeros(3)))
    return out
CR=Vector(Z['r_red']); AR=Matrix([tuple(r) for r in Z['A_red']]); CS=Vector(Z['r_silver']); AS=Matrix([tuple(r) for r in Z['A_silver']])   # rows: side, along strap, out
GR_=dict(R=(CR,AR),L=(CS,AS))
def arms(t):
    """wrist targets, elbow poles and hand frames (a: thumb side, n: out of the palm) in body coordinates"""
    o={}
    for s,k in((1,'L'),(-1,'R')):
        j=lambda q,f=2.3:rnd(t,q*s+q,f); hang=(.47*s+.05*j(1),-.20+.06*j(2),1.50+.07*j(3)); fly=(.50*s+.02*j(1,3),-.10+.02*j(2,3),1.50+.03*j(4,3)); tum=(.46*s+.10*j(3),-.10+.14*j(5),1.36+.14*j(6)); up=(.245*s,-.14,1.69); down=(.30*s,-.10,.83)
        w=np.array([(1-ss(14.8,15.8,t))+ss(27.4,28.1,t)*(1-ss(28.5,29.0,t)),ss(14.8,15.8,t)*(1-ss(16.2,16.9,t))+ss(19.7,20.5,t)*(1-ss(27.4,28.1,t)),ss(16.2,16.9,t)*(1-ss(19.7,20.5,t)),ss(28.5,29.0,t)*(1-ss(30.5,31.5,t)),ss(30.5,31.5,t)]); T=Vector(sum(np.array(p)*x for p,x in zip((hang,fly,tum,up,down),w))); pole=Vector(lerp(np.array((.75*s,.35,1.05)),np.array((.55*s,.5,1.1)),w[4])); a=Vector((-s*.2,-.55,.8)).lerp(Vector((0,-1,.1)),w[4]); n=Vector((-.1*s,-.95,-.2)).lerp(Vector((-s,0,0)),w[4]).lerp(Vector((-s*.1,-1,0)),w[3]); o[k]=[T,pole,a.normalized(),n.normalized(),0.]
    return o
CURL=K((0,.35),(3,.5),(11.3,.35),(40,.35))
def curl(s,c,i=(2,3,4,5),th=.3):                            # simple finger bend, from the brakes hands: about the knuckle line toward the palm
    F=handframe(s); a,d_,n=(Vector(F.col[i_]) for i_ in range(3)); sg=1. if (Quaternion(a,.3)@d_).dot(n)>0 else -1.
    for f in i:
        for j,q in((1,.8),(2,1.),(3,.7)): rx(f'finger{f}-{j}.{s}',a*sg,c*q*(1+.08*(f-3)))
    for j,q in((2,.35),(3,.5)): rx(f'finger1-{j}.{s}',a*sg,th*q)
HOLD={}                                                       # finger bends fitted to the pillow (fit_red below)
def body(t,extra=None):
    reset(); b=math.radians
    arch=K((0,0),(14.8,2),(16,-14),(20,-12),(26.9,-12),(28,0),(T_LAND-.2,4),(T_LAND+.2,16),(T_LAND+.9,3),(31.8,0),(40,0))(t); hdx=K((0,-18),(1.2,-24),(2.3,-10),(3.4,22),(6.8,20),(8.5,-6),(11.2,0),(11.9,24),(14.2,20),(14.8,-22),(15.6,-8),(16.6,18),(19.3,12),(20.4,-16),(27,-14),(28.2,-18),(29,20),(30.2,18),(31.3,4),(40,2))(t); hdz=K((0,0),(8,-14),(11.6,-12),(14.3,-14),(15.4,0),(17,16),(19.4,12),(20.4,0),(40,0))(t)
    for n in('spine04','spine03','spine02'): rx(n,(1,0,0),b(arch/3))
    rx('neck01',(1,0,0),b(hdx*.35)); rx('head',(1,0,0),b(hdx*.65+2*rnd(t,9,2.4))); rx('head',(0,0,1),b(hdz+4*rnd(t,4,1.1)*(1-ss(30,31,t))))
    L=legs(t)
    for k in 'LR': s=1 if k=='L' else -1; limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,L[k],Vector((.22*s,-1.2,.55)))
    fr=ss(14.9,15.8,t)*(1-ss(28.2,29.3,t))
    for k in 'LR':                                           # toes point back in freefall, flat on the ground when he stands
        if fr>0: rx('foot.'+k,(1,0,0),b(38*fr))
    if t>28.8:                                               # keep the soles level
        for k in 'LR':
            w=ss(28.9,29.7,t); A=gm('foot.'+k)@REST_['foot.'+k].inverted(); q=A.to_quaternion(); qw=(Rbody(t).to_quaternion()).inverted(); turn('foot.'+k,Quaternion().slerp(qw@q.inverted(),w))
    A=arms(t)
    if extra: extra(A,t)
    for k in 'LR':
        T,po,a,n,c=A[k]; s=1 if k=='L' else -1
        cl=ss(.30,.62,T.z) if False else 0; limb('upperarm01.'+k,'lowerarm01.'+k,'wrist.'+k,T,po); hand_to(k,a,n)
        if k in HOLD and c>0:
            for f,bn in HOLD[k].items():
                pass
        curl(k,A[k][5] if len(A[k])>5 else CURL(t)+.06*rnd(t,ord(k),2.),th=.4)
# ---------- skinning helpers
def skinM(t): 
    W=np.array(World(t)); return np.einsum('ij,bjk,bkl->bil',W,np.array([np.array(gm(n)) for n in BONES]),RI)
def pt(S,p,w): q=np.einsum('b,bij->ij',w,S); return q[:3,:3]@np.asarray(p,float)+q[:3,3],q
def sv(S,name,idx=None): V=SKZ['V_'+name].astype(float);W=SKZ['W_'+name].astype(float); (V,W)=(V,W) if idx is None else (V[idx],W[idx]); return np.einsum('vb,bij,vj->vi',W,S[:,:3],np.c_[V,np.ones(len(V))])
# body-space skin (no World): for fitting
def skinB(): return np.einsum('bjk,bkl->bjl',np.array([np.array(gm(n)) for n in BONES]),RI)
glW=SKZ['W_gloves'].astype(float); glV=SKZ['V_gloves'].astype(float); isL=glV[:,0]>0
def palm(k,S):                                                # centre of the palm and its frame in body space, from the glove skin
    F=handframe(k); m=(hd('finger3-1.'+k)*.6+hd('wrist.'+k)*.4); return m,F
# ================= hands on the handles
src=open('/home/claude/claudes-choice/studio/samples/blender/brakes/man.py').read(); i=src.index('def hskin'); exec(src[i:])          # hskin, fall, fsel, grasp
SKN={}
for k in 'LR':
    nm=[n for n in BONES if n.endswith('.'+k) and n.startswith(('finger','wrist','metacarpal'))]; W=glW[:,[BONES.index(n) for n in nm]]; ok=(isL==(k=='L'))&(W.sum(1)>.6); SKN[k]=(nm,np.c_[glV[ok],np.ones(ok.sum())],W[ok]/W[ok].sum(1,keepdims=True))
npv=lambda v:np.array(v)
def pillow_d(X,c,A,h=(.030,.046,.0155),r=.011):
    q=np.abs((X-npv(c))@npv(A).T)-(np.array(h)-r); return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def place(k,c,a,n,pole,off=(0,0,0),it=5):
    """put the palm centre at c (+off in the hand frame: thumb side, fingers, out of palm)"""
    T=Vector(c)
    for _ in range(it):
        limb('upperarm01.'+k,'lowerarm01.'+k,'wrist.'+k,T,pole); G=hand_to(k,a,n); m=hd('wrist.'+k)*.42+hd('finger3-1.'+k)*.58; T=T+(Vector(c)+G@Vector(off)-m)
    return T,G
def body0(t): 
    """body without arms or curls"""
    global arms,curl; A0,C0=arms,curl; arms=lambda t:{}; 
    try: _body_noarm(t)
    finally: arms=A0
exec(open(TD0+'/anim.py').read()[0:0] if False else '')
_src=open('/home/claude/claudes-choice/studio/samples/blender/para3d/anim.py').read(); _a=_src.index('def body(t,extra=None):'); _b=_src.index('    A=arms(t)\n',_a); exec(_src[_a:_b].replace('def body(t,extra=None):','def _body_noarm(t):'))
FING=lambda k:[n for n in BONES if n.startswith('finger') and n.endswith('.'+k)]
PoleR=Vector((-.75,.42,1.02)); PoleL=Vector((.75,.42,1.02))
def frame_on(k): c,A=GR_[k]; sd,al,out=A[0],A[1],A[2]; d=sd if k=='R' else -sd; return c,d.copy(),-al,-out     # centre, finger direction, thumb side, out-of-palm
def fit_red():
    _body_noarm(T_GRAB+.3); c,d,a,n=frame_on('R'); out=-n
    S=skinB(); cc,Mq=pt(S,CR,Z['w_red']); Ap=Matrix([tuple(Mq[:3,:3]@npv(AR[i])) for i in range(3)]); out=Ap[2]; a=-Ap[1]; n=-Ap[2]
    B,G=place('R',Vector(cc),a,n,PoleR,off=(0,-.022,-.046)); pl=lambda X:(X-npv(cc))@npv(out)+.0165
    dist=lambda X:np.minimum(pillow_d(X,cc,Ap),pl(X)-.0065)
    w=grasp('R',dist,gap=.0012); H={x:BAS[x].copy() for x in FING('R') if x in BAS}
    # thumb: search the three joints for skin on the pillow, none inside
    F=handframe('R'); ax_=[Vector(F.col[i]) for i in range(3)]; al=fall('R',1); keep=dict(BAS); best=(9,None); r=np.random.default_rng(1)
    p0=np.zeros(5)
    for it in range(900):
        p=(best[1] if best[1] is not None else p0)+r.normal(size=5)*(.5 if it<350 else .12); p=np.clip(p,[-.9,-.9,-.5,-.2,-.2],[.9,.9,.5,1.1,1.1]); BAS.clear(); BAS.update(keep); MC.clear()
        for j in range(3): rx('finger1-1.R',ax_[j],p[j])
        f_=(tl('finger1-2.R')-hd('finger1-2.R')).normalized(); h=f_.cross(ax_[2]).normalized(); rx('finger1-2.R',h,-p[3]); rx('finger1-3.R',h,-p[4]); dd=dist(hskin('R',al)); m=dd.min(); tipv=dist(hskin('R',fsel('R',1,3))).min(); c_=6000*max(0,.0012-m)+90*min(.03,max(0,tipv-.0012))+.12*(p@p)
        if c_<best[0]: best=(c_,p,dict(BAS),m,tipv)
    BAS.clear(); BAS.update(best[2]); MC.clear(); print('thumb',best[0],np.round(best[1],2),'closest mm',round(best[3]*1000,1),'tip',round(best[4]*1000,1)); H={x:BAS[x].copy() for x in FING('R') if x in BAS}
    WR=gm('wrist.R').copy(); MP=Matrix.Translation(Vector(cc))@Ap.transposed().to_4x4(); return H,WR.inverted()@MP,(0,-.022,-.046)
H_RED,REL_RED,OFF_RED=fit_red()
def blend_f(k,H,w):
    for n in FING(k):
        q=H[n].to_quaternion() if n in H else Quaternion(); q0=BAS[n].to_quaternion() if n in BAS else Quaternion(); BAS[n]=q0.slerp(q,w).to_matrix().to_4x4()
    MC.clear()
def lvec(a,b,w): return Vector(a).lerp(Vector(b),w)
PATS=K((16.2,(.10,-.16,.20)),(16.80,(.085,-.185,.105)),(17.02,(.085,-.185,.074)),(17.25,(.085,-.17,.105)),(17.6,(.13,.0,.16)),(17.92,(.12,.185,.075)),(18.1,(.12,.185,.046)),(18.32,(.10,.19,.085)),(18.62,(.10,.0,.16)),(18.9,(.05,-.21,.105)),(19.08,(.05,-.21,.076)),(19.3,(.08,-.19,.115)),(19.8,(.14,.0,.20)))     # medial, up the strap, height off the harness: above it, below it, never on it
RED={}                                                       # pillow matrix in body space per time (after the grab it rides in the hand)
def pose(t):
    _body_noarm(t); A=arms(t); S=skinB(); cr,Mr=pt(S,CR,Z['w_red']); Apr=Matrix([tuple(Mr[:3,:3]@npv(AR[i])) for i in range(3)]).to_3x3(); REST_M=Matrix.Translation(Vector(cr))@Apr.transposed().to_4x4()
    for k in 'LR':
        T,po,a,n,_=A[k]; cu=CURL(t)+.06*rnd(t,ord(k),2.)
        if k=='R' and 11.4<t<16.9:
            w=sm(12.05,T_GRAB,t)*(1-sm(15.0,15.9,t)); near_=sm(12.5,T_GRAB+.14,t); c=Vector(cr); ag=-Apr[1]; ng=-Apr[2]
            pul=sm(T_RIP-.05,T_RIP+.34,t); out=Apr[2]
            tug=.006*math.sin(t*23)*ss(T_GRAB+.1,T_GRAB+.3,t)*(1-ss(T_RIP-.1,T_RIP,t))*0
            c=c+out*(.085*(1-near_)+.012*(1-sm(T_GRAB+.05,T_GRAB+.22,t)))+Vector((-.09,-.02,-.05))*(1-sm(12.45,T_GRAB,t))
            path=lambda x:Vector(c)+out*(.16*math.sin(math.pi*min(1,x*1.0))*.8)+Vector((-.30,-.10,-.24))*x
            if pul>0: c=path(pul)
            a2=lvec(ag,(.25,-.75,.6),pul).normalized(); n2=lvec(ng,(.45,.3,.85),pul*.75).normalized(); po2=lvec(PoleR,(-.7,.55,1.0),pul)
            T0,G=place('R',c,a2,n2,po2,off=OFF_RED); Tg,ng_,ag_=T0,n2,a2
            limb('upperarm01.R','lowerarm01.R','wrist.R',lvec(T,Tg,w),lvec(po,po2,w)); hand_to('R',lvec(a,ag_,w).normalized(),lvec(n,ng_,w).normalized()); curl('R',cu*(1-.85*sm(12.1,12.5,t)),th=.2)
            blend_f('R',H_RED,sm(T_GRAB-.08,T_GRAB+.12,t)*(1-sm(15.1,15.45,t)))
            if t>=T_RIP-.05 and t<15.2: RED[round(t,4)]=gm('wrist.R')@REL_RED
        elif k=='L' and 15.9<t<20.6:
            c0,d,a0,n0=frame_on('L'); cs,Ms=pt(S,CS,Z['w_silver']); Aps=[Vector(Ms[:3,:3]@npv(AS[i])) for i in range(3)]; w=sm(16.0,16.75,t)*(1-sm(19.65,20.45,t)); q=PATS(t); med=-Aps[0]; c=Vector(cs)+med*q[0]-Aps[1]*q[1]+Aps[2]*(q[2]); a2=-Aps[1]; n2=-Aps[2]
            T0,G=place('L',c,a2,n2,PoleL,off=(0,-.03,-.02)); limb('upperarm01.L','lowerarm01.L','wrist.L',lvec(T,T0,w),lvec(po,PoleL,w)); hand_to('L',lvec(a,a2,w).normalized(),lvec(n,n2,w).normalized()); curl('L',lerp(cu,.16+.05*math.sin(t*9),w),th=.15)
        else: limb('upperarm01.'+k,'lowerarm01.'+k,'wrist.'+k,T,po); hand_to(k,a,n); curl(k,cu,th=.35)
    return REST_M
# ================= cloth and lines (all in world space)
def grid_T(nu,nv,off=0):
    a=np.arange((nu-1)*(nv-1)).reshape(nu-1,nv-1); i,j=np.mgrid[:nu-1,:nv-1]; a=(i*nv+j).ravel()+off; return np.concatenate([np.c_[a,a+nv,a+nv+1],np.c_[a,a+nv+1,a+1]])
def fl(t,f,ph): return np.sin(2*np.pi*f*t+ph)
MNU,MNV=82,26
def main_canopy(t,o):
    a=np.linspace(-1,1,MNU)[:,None]; b=np.linspace(0,1,MNV)[None]; p=.14+.86*(1-np.exp(-((a-.12)/.27)**2)); cell=np.abs(np.sin(np.pi*4.5*(a+1))); r=(.10+.62*o)*p*np.sqrt(np.maximum(0,np.cos(a*1.32)))*(.92+.12*cell); r=r*(1+.10*fl(t,3.1,a*4)); psi=(b-.5)*(2.0+.9*o)
    x=a*(.22+.86*o)+.05*fl(t,4.7,b*5+a*3); y=r*np.sin(psi); z=2.72+.95*(1-o)*(b-.35)*1.5+r*np.cos(psi)*(1.05)-.62*(1-p)*o+.24*a*o-.30*a*a*o
    amp=.03+.05*np.abs(b-.5)*2+.05*(1-o); z=z+amp*fl(t,7.3,-9*b+5*a); y=y+amp*1.2*fl(t,6.1,-8*b+7*a+1); x=x+amp*.7*fl(t,8.3,-7*b+2)
    return np.dstack(np.broadcast_arrays(x,y,z))
def rotz(P,a): c,s=np.cos(a),np.sin(a); return np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)
def tube_pts(P,r,n=4,ref=(.3,.9,.1)):
    """P: L x m x 3 polylines -> tube verts"""
    tn=np.gradient(P,axis=1); tn/=np.maximum(np.linalg.norm(tn,axis=2,keepdims=True),1e-9); u=np.cross(tn,np.array(ref)); u/=np.maximum(np.linalg.norm(u,axis=2,keepdims=True),1e-9); v=np.cross(tn,u); an=np.arange(n)*2*np.pi/n; return (P[:,:,None]+r*(u[:,:,None]*np.cos(an)[None,None,:,None]+v[:,:,None]*np.sin(an)[None,None,:,None]))
def tube_T(L,m,n,off=0):
    l,i,j=np.mgrid[:L,:m-1,:n]; b=(l*m*n).ravel()+off; a0=b+(i*n+j).ravel(); a1=b+(i*n+(j+1)%n).ravel(); return np.concatenate([np.c_[a0,a1,a1+n],np.c_[a0,a1+n,a0+n]])
def ribbon(P,w,side): s=side/np.maximum(np.linalg.norm(side,axis=-1,keepdims=True),1e-9)*w/2; return np.stack([P-s,P+s],1)
ax_up=lambda t:(lambda v:v/np.linalg.norm(v))(np.array([.07*rnd(t,7,1.5),.05*rnd(t,8,1.4),1.]))
NL=24; LM=16
def main_rig(t,shL,shR,Rb):
    o=K((0,.10),(.55,.05),(.95,.12),(1.20,.95),(1.42,.70),(1.8,.88),(14.8,.85),(15.1,.35),(16.6,.12))(t)*(1+.09*rnd(t,3.3,3.5)); u=ax_up(t); A=(shL+shR)/2; st=K((0,.62),(.5,1.04),(.8,1.0),(14.8,1.),(15.05,1.12),(16.6,1.1))(t)
    C=main_canopy(t,max(.03,o)); ph=yaw(min(t,14.8))+.55*math.sin(t*.9)+.5; e3=u; e1=np.cross([0,1,0],e3); e1/=np.linalg.norm(e1); e2=np.cross(e3,e1); B=np.array([e1,e2,e3])
    W=rotz(C*np.array([1,1,st]),ph)@B+A
    # risers: two a side
    bx=np.array(Rb.col[0]); by=np.array(Rb.col[1]); rs=[];lk=[]
    for s,p in((1,shL),(-1,shR)):
        for q in(-1,1): e=p+u*.46+by*q*.045+bx*s*(.012)+.012*np.array([rnd(t,q+s,4),rnd(t,q*3+s,4),0]); lk.append(e); m=np.linspace(0,1,9)[:,None]; rs.append(ribbon(p+(e-p)*m+by*q*.012*np.sin(m*np.pi)+bx*s*(.060+.12*ss(14.70,14.80,t))*np.sin(np.minimum(1,m*1.2)*np.pi)**.8,.030,np.repeat(bx[None],9,0)+by*.25))
    # lines, twisted round each other half way up
    ui=np.linspace(3,MNU-4,NL//2).astype(int); P=np.zeros((NL,LM,3)); q=np.linspace(0,1,LM); tw=2*np.pi*1.75
    for i in range(NL):
        k=ui[i//2]; c=W[k,3 if i%2 else MNV-4]; l=lk[(0 if k>=MNU/2 else 2)+(i%2)]; a0=l-A; a1=c-A; h0,h1=a0@u,a1@u; r0=np.array([a0@e1,a0@e2]); r1=np.array([a1@e1,a1@e2]); t0,t1=math.atan2(r0[1],r0[0]),math.atan2(r1[1],r1[0]); t1=t0+((t1-t0+math.pi)%(2*math.pi)-math.pi)+tw; rr=(np.linalg.norm(r0)*(1-q)+np.linalg.norm(r1)*q)*(1-.90*np.exp(-((q-.40)/.24)**2))+.006; th=t0+(t1-t0)*sm_(q); h=h0+(h1-h0)*q; P[i]=A+np.outer(rr*np.cos(th),e1)+np.outer(rr*np.sin(th),e2)+np.outer(h,u); P[i,0]=l; P[i,-1]=c
    off=np.zeros(3)
    if t>14.74: d=K((14.74,0),(14.86,.10),(15.0,.75),(15.3,4.2),(15.8,13),(16.6,34))(t); off=u*d+np.array([.10,.18,0])*d+np.array([0,.30,0])*min(1.,d*4)
    # the slider: a rag caught in the twist
    sg=np.linspace(-1,1,7); X,Y=np.meshgrid(sg,sg,indexing='ij'); c=A+u*(1.32*st); sl=c+(X*.13+.03*np.sin(3*Y+t*20))[...,None]*(e1*math.cos(ph)+e2*math.sin(ph))+(Y*.07)[...,None]*(-e1*math.sin(ph)+e2*math.cos(ph))+(.05*np.cos(X*2.4+t*17)+.09*Y*X)[...,None]*u
    return W+off,sl+off,np.array(rs)+off,tube_pts(P,.0021)+off
sm_=lambda x:x*x*(3-2*x)
# spare: a square ram-air wing
RNU,RNB=57,34; CH=2.35; RL=2.75
bb=np.linspace(0,1,RNB); xc=np.where(bb<.5,.02+(1-.02)*(bb/.5)**1.0,.02+(1-.02)*((1-bb)/.5)**1.0); up_=bb>=.5
naca=lambda x:5*.165*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1036*x**4)
def spare(t,p):
    """canopy frame: x span, y back, z up from the risers. p 0 = bundle, 1 = open"""
    a=np.linspace(-1,1,RNU)[:,None]; cell=np.abs(np.sin(np.pi*3.5*(a+1))); an=a*1.0; th=np.where(up_,naca(xc)*1.55,-naca(xc)*.35)[None]*CH; th=th+np.where(up_,.075,-.03)[None]*np.sqrt(cell)*np.sin(np.pi*np.clip(xc,0,1))**.6; R=RL+th; x=R*np.sin(an); z=R*np.cos(an)-.10*np.cos(an)*0; y=(xc[None]-.33)*CH+0*a; z=z-.10*(xc[None]-.3)**2*CH
    w=1-p; k=lerp(.045,1,p); x2=x*k+w*.05*fl(t,5.3,a*9+bb[None]*4); y2=y*lerp(.10,1,min(1,p*1.25))+w*.06*fl(t,6.1,a*7+bb[None]*9); z2=np.where(True,lerp(RL*.93+(np.abs(a)*.9+.5*xc[None]-.45)*.9,z,p**.8),z)
    fr=.012+.05*w; z2=z2+fr*fl(t,6.7,-7*xc[None]+6*a)*(xc[None]*.8+.2); return np.dstack(np.broadcast_arrays(x2,y2,z2))
SPI=[(int(round(q)),v) for q in np.linspace(0,RNU-1,8) for v in(3,10)]; SM=12
def spare_rig(t,shL,shR,Rb):
    p=K((26.8,0),(27.95,0),(28.10,.10),(28.22,.62),(28.34,1.07),(28.50,.95),(28.7,1.),(T_LAND+.1,1.),(T_LAND+.9,.80),(32.0,.42),(33,.36),(40,.36))(t); e=sm(27.05,27.72,t); A=(shL+shR)/2; al=math.radians(K((26.8,0),(27.7,0),(28.3,-10),(28.7,7),(29.4,-3),(T_LAND-.05,0),(T_LAND+.35,14),(T_LAND+.95,58),(31.8,87),(32.4,92),(40,92))(t)); bt=.05*rnd(t,2.2,1.2)*(1-ss(30.2,31,t)); sd_=ss(T_LAND,T_LAND+.1,t); u=np.array([bt-math.sin(al)*sd_,-math.sin(al)*(1-sd_),math.cos(al)]); u/=np.linalg.norm(u); e2=np.array([0,1.,0]); e1=np.cross(e2,u); e1/=np.linalg.norm(e1); e2=np.cross(u,e1); B=np.array([e1,e2,u])
    global CTOP; C=spare(t,p); scl=lerp(.05,1,e); Q=C.copy(); Q[...,2]=.38*e+C[...,2]*scl*1.; Q[...,:2]*=lerp(.5,1,e); W=Q@B+A
    if t<27.8: pk=PACKP; W=pk+(W-A)*1.+ (A-pk)*sm(27.05,27.7,t)+np.array([0,.34,0])*sm(27.05,27.25,t)*(1-sm(27.4,27.8,t))
    CTOP=W[RNU//2,RNB*3//4].copy(); gz=-alt_m(t)
    if t>T_LAND: # settle on the grass
        lim=gz+.05+.10*np.abs(np.sin(np.arange(RNU)*.9))[:,None]*(.5+.5*np.sin(bb*9))[None]+.02*np.arange(RNB)[None]/RNB; z=W[...,2]; z=np.where(z>lim,lim+(z-lim)*K((T_LAND+.5,1.),(32.6,.16),(40,.13))(t),z); W[...,2]=np.where(z<lim+.25,lim+.25*np.exp((np.minimum(z,lim+.25)-lim-.25)/.25)*1.,z); W[...,2]=np.maximum(W[...,2],lim)
    bx=np.array(Rb.col[0]); by=np.array(Rb.col[1]); ru=lerp(np.array(Rb.col[2]),u,sm(27.6,28.2,t)) ; ru/=np.linalg.norm(ru); rs=[];lk=[]; rl=.46
    for s,q0 in((1,shL),(-1,shR)):
        for q in(-1,1): en=q0+ru*rl*e+by*q*.05*e+bx*s*.035*e; en[2]=max(en[2],gz+.04); lk.append(en); m=np.linspace(0,1,9)[:,None]; rs.append(ribbon(q0+(en-q0)*m+bx*s*e*lerp(.085,.034,sm(27.5,28.0,t))*np.sin(np.minimum(1,m*1.2)*np.pi)+(by*.24+np.array([0,0,.06]))*(1. if s>0 else .35)*sm(T_LAND+.02,T_LAND+.45,t)*np.sin(np.minimum(1,m*1.15)*np.pi)**.7,.030,np.repeat(bx[None],9,0)+by*.2))
    P=np.zeros((len(SPI),SM,3)); q=np.linspace(0,1,SM)[:,None]; sag=ss(T_LAND+.2,T_LAND+1.2,t)
    for i,(k,v) in enumerate(SPI): l=lk[(0 if k>=RNU/2 else 2)+(0 if v==3 else 1)]; c=W[k,v]; P[i]=l+(c-l)*q; P[i,:,2]=np.maximum(P[i,:,2]-sag*.55*np.sin(np.pi*q[:,0]),gz+.03); P[i,:,0]+=(1-e)*.03*np.sin(q[:,0]*20+i)
    # slider running down the lines
    sd=K((26.8,.93),(28.15,.93),(28.45,.55),(28.9,.10),(40,.10))(t); cs=[l+(W[k,v]-l)*sd for l,(k,v) in zip([lk[0],lk[1],lk[2],lk[3]],((RNU-6,3),(RNU-6,10),(5,3),(5,10)))]; sg=np.linspace(0,1,7); X,Y=np.meshgrid(sg,sg,indexing='ij'); c4=np.array([cs[2],cs[3],cs[0],cs[1]]); sl=((1-X)*(1-Y))[...,None]*c4[0]+((1-X)*Y)[...,None]*c4[1]+(X*(1-Y))[...,None]*c4[2]+(X*Y)[...,None]*c4[3]; sl=sl+(np.sin(np.pi*X)*np.sin(np.pi*Y)*.06*p)[...,None]*u
    return W,sl,np.array(rs),tube_pts(P,.0021)
def ghost_rig(t,A,B0):
    """what would happen: the spare shoots out of the pack and winds round the bad one"""
    g=sm(9.15,10.75,t); n,m=70,9; q=np.linspace(0,1,n)*g; u=ax_up(t); e1=np.cross([0,1,0],u); e1/=np.linalg.norm(e1); e2=np.cross(u,e1); start=B0; h=q*2.55; ang=1.2+q*2*np.pi*2.7; r=.10+.20*np.minimum(1,q*3)+.10*np.sin(q*9); w=ss(0,.16,1) ; c=A+np.outer(h-.10,u)+np.outer(r*np.cos(ang),e1)+np.outer(r*np.sin(ang),e2); k=np.clip(q/.10,0,1)[:,None]; k=k*k*(3-2*k); c=start*(1-k)+c*k
    tn=np.gradient(c,axis=0); tn/=np.maximum(np.linalg.norm(tn,axis=1,keepdims=True),1e-9); ra=c-(A+np.outer((c-A)@u,u)); ra/=np.maximum(np.linalg.norm(ra,axis=1,keepdims=True),1e-9); sd=np.cross(tn,ra); v=np.linspace(-1,1,m); wd=(.05+.26*np.minimum(1,q*2.4))*(1-.6*np.clip((q-.92*g)/.08/max(g,.01),0,1)); return c[:,None]+sd[:,None]*(v[None,:]*wd[:,None])[...,None]+ra[:,None]*(.05*np.cos(v[None,:]*4+q[:,None]*22+t*14)*np.minimum(1,q*6)[:,None])[...,None]
def pc_rig(t,P0):
    """spring pilot chute + bridle"""
    d=K((T_LAUNCH,.0),(T_LAUNCH+.10,.35),(27.25,2.4),(27.7,4.3),(28.2,4.9),(29.2,5.2))(t); top=sm(27.15,27.6,t); P0=np.array(P0)*(1-top)+np.array(CTOP)*top; d=d*(1-top*.62); c=P0+np.array([.05*rnd(t,3,3),-.12+.10*rnd(t,5,3),1.])*d; o=ss(26.86,27.1,t); n,m=44,13; a=np.linspace(0,2*np.pi,n)[:,None]; b=np.linspace(0,1,m)[None]; R=.36*lerp(.45,1,o); r=R*np.sin(b*1.9)/np.sin(1.57); z=.24*np.cos(b*1.9)*lerp(.5,1,o); w=.02*fl(t,7,a*3); G=np.dstack(np.broadcast_arrays(c[0]+r*np.cos(a)*(1+w),c[1]+r*np.sin(a)*(1+w),c[2]+z)); m2=np.linspace(0,1,24)[:,None]; br=P0+(c-P0)*m2+np.c_[.05*np.sin(m2[:,0]*14+t*22),.05*np.cos(m2[:,0]*11+t*19),0*m2[:,0]]*np.sin(np.pi*m2); return G,ribbon(br,.022,np.repeat(np.array([[1.,.3,0]]),24,0)),c
