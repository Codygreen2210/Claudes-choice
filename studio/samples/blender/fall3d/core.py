# shared by every story in the falling episode: the man's rig, curves, skinning, real hands, track writer.  set OUT (data folder) and BLEND before exec
import bpy,numpy as np,json,math,sys,os,time
from mathutils import Vector,Matrix,Quaternion
BL='/home/claude/claudes-choice/studio/samples/blender/'; bpy.ops.wm.open_mainfile(filepath=BLEND); D=bpy.data
exec(open(BL+'brakes/man.py').read().split("# skinning for the fitting")[0])
Z=np.load(OUT+'dat/rest.npz'); SKZ=np.load(OUT+'dat/skin.npz'); BONES=list(Z['names']); NB=len(BONES); RI=np.array([np.linalg.inv(np.array(REST_[n])) for n in BONES]); npv=lambda v:np.array(v)
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def sm(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
lerp=lambda a,b,w:a+(b-a)*w
from scipy.interpolate import PchipInterpolator
def K(*k):
    t=[x[0] for x in k]; v=np.array([np.atleast_1d(x[1]) for x in k],float); f=PchipInterpolator(t,v); return lambda x:(lambda r:float(r[0]) if len(r)==1 else r)(f(min(t[-1],max(t[0],x))))
def rnd(t,s,fr=1.): return sum(math.sin(t*fr*w+s*q)*a for w,q,a in((1.7,1.3,.5),(3.1,2.7,.3),(5.3,4.1,.2)))
exec(open(BL+'hands/hands.py').read())
_s=open(BL+'brakes/man.py').read(); exec(_s[_s.index('def hskin'):_s.index('def grasp')])          # hskin, fall, fsel on the skin that is really drawn
SKN={}
def hands_on(mesh):
    V=SKZ['V_'+mesh].astype(float); W0=SKZ['W_'+mesh].astype(float)
    for k in 'LR':
        nm=[n for n in BONES if n.endswith('.'+k) and n.startswith(('finger','wrist','metacarpal'))]; W=W0[:,[BONES.index(n) for n in nm]]; ok=((V[:,0]>0)==(k=='L'))&(W.sum(1)>.6); SKN[k]=(nm,np.c_[V[ok],np.ones(ok.sum())],W[ok]/W[ok].sum(1,keepdims=True))
def palmskin(k): return [v for v in range(len(SKN[k][1])) if SKN[k][2][v,[q for q,nn in enumerate(SKN[k][0]) if nn.startswith('finger')]].sum()<.5]
def skinB(): return np.einsum('bjk,bkl->bjl',np.array([np.array(gm(n)) for n in BONES]),RI)
def skinW(W): return np.einsum('ij,bjl->bil',np.array(W),skinB())
def sv(S,name,idx=None): V=SKZ['V_'+name].astype(float);W=SKZ['W_'+name].astype(float); (V,W)=(V,W) if idx is None else (V[idx],W[idx]); return np.einsum('vb,bij,vj->vi',W,S[:,:3],np.c_[V,np.ones(len(V))])
def bar_d(c,ax,r,h):                                            # distance to a round bar: centre, direction, radius, half length
    c,ax=npv(c),npv(Vector(ax).normalized()); return lambda X:np.maximum(np.linalg.norm((X-c)-np.outer((X-c)@ax,ax),axis=1)-r,np.abs((X-c)@ax)-h)
def hold_bar(k,c,ax,r,palm,fingers,pole,h=.3,ease=2,start='fist',say=True):
    """a real grip on a bar through c along ax. Finds how far the bar sits from the palm, closes the fingers till they touch. returns (offset in the hand's axes, shape, wrist->bar matrix)"""
    ax=Vector(ax).normalized(); best=None; PS=palmskin(k); dist=bar_d(c,ax,r,h)
    for fw in(.012,.022,.032,.042):
        for up in np.arange(r+.008,r+.036,.002):
            off=(0,-fw,-up); T,tb,G=put(k,c,palm,fingers,pole,None,off,ease=ease)
            if dist(hskin(k,PS)).min()>.0012: break
        sh=grip(k,dist,start,say=False); shape_hand(k,sh); q=sum(-min(0,dist(hskin(k,fall(k,i))).min())*400+min(.03,max(0,dist(hskin(k,fsel(k,i,3))).min()))*30 for i in(1,2,3,4,5)); G=handframe(k); q+=(1-abs(G.col[0].dot(ax)))*1.5
        if best is None or q<best[0]: best=(q,off,sh,tb)
    q,off,sh,tb=best; T,tb,G=put(k,c,palm,fingers,pole,sh,off,ease=ease); print('hold',k,'cost',round(q,3),'turn/bend/side',[round(x) for x in tb],'bar across knuckles',round(abs(handframe(k).col[0].dot(ax)),2),[[round(float(x)) for x in f] for f in sh['f']]) if say else 0
    A=Matrix.Identity(4); x=ax; z=(Vector((0,0,1)) if abs(x.z)<.8 else Vector((0,1,0))); y=z.cross(x).normalized(); z=x.cross(y); A=Matrix((x,y,z)).transposed().to_4x4(); A.translation=Vector(c); rel=(A.to_3x3().transposed()@handframe(k),A.inverted()@hd('wrist.'+k)); hold_bar.rel=rel; return off,sh,gm('wrist.'+k).inverted()@A
# ---------- camera helpers and the writer
UPZ=np.array([0,0,1.]); P_=lambda *a:np.array(a,float); F2=lambda M:np.array(M,float)[:3].reshape(-1)
def camera_path(CK,frame_M,t):
    """CK: (t, frame, eye, look at, lens, up, lens opening[, 'cut']). Swings round the subject on arcs; a key marked cut jumps there"""
    i=0
    while i<len(CK)-2 and t>=CK[i+1][0]: i+=1
    a,b=CK[i],CK[i+1]; u=min(1,max(0,(t-a[0])/(b[0]-a[0]))); w=u*u*(3-2*u)
    def ev(k): Rm,T=frame_M(k[1],t); return Rm@k[2]+T,Rm@k[3]+T,Rm@k[5]
    if len(b)>7 and b[7]=='cut': w=0
    if len(b)>7 and b[7]=='lin': w=u
    e0,l0,u0=ev(a); e1,l1,u1=ev(b); L=l0*(1-w)+l1*w; d0,d1=e0-l0,e1-l1; r0,r1=np.linalg.norm(d0),np.linalg.norm(d1); q=Vector(d0/r0).rotation_difference(Vector(d1/r1)); dr=np.array(Quaternion().slerp(q,w)@Vector(d0/r0)); r=math.exp(math.log(r0)*(1-w)+math.log(r1)*w)
    up=u0*(1-w)+u1*w; up/=np.linalg.norm(up); return np.r_[L+dr*r,L,a[4]*(1-w)+b[4]*w,0,up],a[6]*(1-w)+b[6]*w
def write(TR,F0={},TOP={},COL={},extra={}):
    J=dict(nf=NF,fps=30,tracks={},geo={},**extra); buf=bytearray()
    def put_(a):
        while len(buf)%4: buf.append(0)
        q=len(buf); buf.extend(a.tobytes()); return q
    for k,v in TR.items():
        v=np.asarray(v,np.float32); v2=v.reshape(len(v),-1); J['tracks'][k]=[put_(v2),int(v2.size),v2.shape[1],F0.get(k,0),'f']
    for k,T in TOP.items(): J['geo'][k]=dict(idx=[put_(T.astype(np.uint32)),int(T.size)],col=[put_(COL[k].astype(np.float32)),int(COL[k].size)] if k in COL else None)
    json.dump(J,open(OUT+'dat/anim.json','w')); open(OUT+'dat/anim.bin','wb').write(buf); print('wrote',round(len(buf)/1e6,1),'MB')
