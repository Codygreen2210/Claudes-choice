# crowd motion clips baked to a picture the graphics card reads.   python3 crowd_bake.py A   -> /root/vt/ep2/crowd/web/A.{json,bin}
import sys; WHO=sys.argv[1]; OUT=f'/root/vt/ep2/crowd/{WHO}/'; BLEND=f'/root/vt/ep2/crowd/{WHO}.blend'; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/core.py').read()); hands_on('skin'); b=math.radians; PARTS=list(SKZ['names'])
HS=hd('head').z/1.60; AN=hd('foot.L').z; HIP=hd('upperleg01.L').z; TAU=2*math.pi; V=lambda x,y,z:Vector((x,y,z)); RAIL=lambda y:.955+y*math.tan(b(30))   # rail height over a step, y minus = ahead (lower)
def base(W,crouch=0.,feet=None,hunch=0.,twist=0.,nod=0.,look=0.,knees=None,tilt=0.):
    reset(); setm('root',Matrix.Translation((0,0,-crouch))@gm('root')); 
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b(hunch*w_)); rx(n,(0,0,1),b(twist*w_)); rx(n,(0,1,0),b(tilt*w_))
    rx('neck01',(1,0,0),b(nod*.4)); rx('head',(1,0,0),b(nod*.6)); rx('neck01',(0,0,1),b(look*.4)); rx('head',(0,0,1),b(look*.6)); I=W.inverted()
    for q,(s,k) in enumerate(((1,'L'),(-1,'R'))):
        f=(feet or [V(.095,.02,AN),V(-.095,-.03,AN)])[q]; kn=(knees or [V(.16,-2,.5),V(-.16,-2,.5)])[q]; limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,I@f,I@kn)
def foot_flat(W,k,pitch=0):    # foot keeps level with the ground
    R=(W.to_3x3().inverted()@Matrix.Rotation(b(pitch),3,'X')); q=(R@(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3().transposed()).to_quaternion(); turn('foot.'+k,q)
def hnd(W,k,T,pole,palm,fing,shape): I=W.inverted(); R=I.to_3x3(); aim(k,I@T,I@pole,R@palm,R@fing,shape)
def hang(W,s,k,u,fw=0.): hnd(W,k,V(s*(.285+.01*math.sin(u)),-.03-fw+.015*math.sin(u+1),HIP-.10),V(s*.6,1.2,1.1),V(-s,.15,0),V(.0,-.25,-1),'relaxed')
def rail(W,s,k,y=-.17,dz=0.): hnd(W,k,V(s*.375,y+.07,RAIL(y+.07)+.055+dz),V(s*.8,1.0,.9),V(-s*.12,-.42,-1),V(-s*.05,-1,-.55),mix('cup','flat',.35))
Id=Matrix.Identity(4)
def ride(s,u):
    sw=math.sin(u); W=Id; base(W,.012,None,2+1.2*sw,-s*5+2*math.sin(u+.7),6+2*math.sin(u+2),s*8*math.sin(u+.5),tilt=1.2*sw)
    for q,k in((1,'L'),(-1,'R')): foot_flat(W,k); rail(W,q,k) if q==s else hang(W,q,k,u)
    return W
def pan(s,u):
    sw=math.sin(u); W=Matrix.Translation((0,.02,0))@Matrix.Rotation(b(-7-3*sw),4,'X'); base(W,.10+.02*sw,[V(.13,.05,AN),V(-.13,-.13,AN)],14+4*sw,-s*12,-14+6*math.sin(u+1),-s*(14+10*math.sin(u+2)),tilt=-s*3)
    for q,k in((1,'L'),(-1,'R')):
        foot_flat(W,k)
        if q==s: rail(W,q,k,-.30)
        else: hnd(W,k,V(q*(.10+.02*math.sin(u+.5)),-.32+.03*math.cos(u),1.03*HS+.05*sw),V(q*.22,.35,.2),V(-q*.25,-1,.15),V(-q*.25,-.2,1),'brace')
    return W
def run_fall(kind,t):          # t seconds from the feet stopping
    f=sm(0,.62,t); g=ss(.55,.95,t); w=math.sin(t*5.2)*g*.5+math.sin(t*3.1+1)*g*.5
    if kind=='F':
        W=Matrix.Translation((0,-.10*f,.02*math.sin(math.pi*f)+.0*g))@Matrix.Rotation(b(4+78*f+3*g),4,'X'); I=W; base(W,0,[W@V(.11,.03+.10*f+.05*w*g,AN+.05*math.sin(math.pi*f)),W@V(-.11,.05+.22*f*(1-g*.4),AN+.10*f)],12*math.sin(math.pi*min(1,t/.7))-6*g,6*w,-20*f+10*g+8*w,18*w,knees=[W@V(.2,-2,.4),W@V(-.35,-1.6,.5)])
        for q,k in((1,'L'),(-1,'R')): A=V(q*.40,-.30,1.15); B_=V(q*(.36 if q>0 else .30),-1.52+.05*w if q>0 else -1.28,.055); T=A.lerp(B_,ss(.10,.62,t)); hnd(W,k,T,V(q*1.3,-.5,.5),V(0,-.35,-1),V(-q*.2,-1,.05),mix('brace','flat',g))
    if kind=='B':
        W=Matrix.Translation((0,.42*f,-(HIP-.13)*f))@Matrix.Translation((0,0,HIP))@Matrix.Rotation(b(-6-30*f+4*w),4,'X')@Matrix.Translation((0,0,-HIP)); base(W,0,[V(.15,-.12-.22*f,AN+.10*math.sin(math.pi*f)),V(-.17,-.05-.40*f,AN+.18*math.sin(math.pi*f)+.03*max(0,w))],16*f,5*w,18*f+8*w,16*w,knees=[V(.35,-1.,1.4),V(-.35,-1.1,1.4)])
        for q,k in((1,'L'),(-1,'R')): foot_flat(W,k,-25*f*(1-g)); A=V(q*.42,-.30,1.25); B_=V(q*.40,.86,.055); T=A.lerp(B_,ss(.15,.62,t))+V(q*.12*math.sin(math.pi*ss(.15,.62,t)),0,0); hnd(W,k,T,V(q*1.4,1.1,.8),V(0,.2,-1),V(q*.9,.45,0),mix('brace','flat',g))
    if kind=='S':
        W=Matrix.Translation((.10*f,-.12*f,0))@Matrix.Rotation(b(83*f),4,'Y')@Matrix.Rotation(b(14*f),4,'X')@Matrix.Rotation(b(18*f),4,'Z'); base(W,.0,[W@V(.10,-.10-.28*f+.04*w,AN+.30*f),W@V(-.10,-.02-.16*f,AN+.16*f)],20*f+4*w,0,14*f+6*w,10*w,knees=[W@V(.2,-2,.7),W@V(-.2,-2,.6)])
        for q,k in((1,'L'),(-1,'R')): A=V(q*.38,-.32,1.2); T=(W@V(q*.17,-.36,1.42 if q<0 else 1.30)); T=A.lerp(T,ss(.1,.6,t)); hnd(W,k,T,W@V(q*1.2,-.6,.7),W.to_3x3()@V(-q*.5,.8,.1),W.to_3x3()@V(-q*.3,-.1,1),'loose')
    return W
CL=[]; F_=[]
def clip(nm,n,fn):
    CL.append((nm,len(F_),n)); [F_.append((nm,j,fn)) for j in range(n)]
for s,k in((1,'L'),(-1,'R')): clip('ride'+k,6,lambda j,s=s:ride(s,TAU*j/6)); clip('pan'+k,8,lambda j,s=s:pan(s,TAU*j/8))
for k in 'FBS': clip('fall'+k,22,lambda j,k=k:run_fall(k,j/12))
def stand_(u):
    W=Matrix.Identity(4); base(W,.010,None,2+1.2*math.sin(u),3*math.sin(u+.7),2+2*math.sin(u+2),5*math.sin(u+.5),tilt=1.*math.sin(u))
    for q,k in((1,'L'),(-1,'R')): foot_flat(W,k); hang(W,q,k,u)
    return W
clip('stand',6,lambda j:stand_(TAU*j/6))
PO=[];NO=[]; TT=[]; o=0
for m in PARTS: TT.append(SKZ['T_'+m]+o); o+=len(SKZ['V_'+m])
nv=o; T_=np.vstack(TT); zone=np.concatenate([np.full(len(SKZ['V_'+m]),i) for i,m in enumerate(PARTS)]); weld={}
bz=[]
for nm,j,fn in F_:
    W=fn(j); S=skinW(W); P=np.concatenate([sv(S,m) for m in PARTS]); lo=np.percentile(P[:,2],.3)
    if nm.startswith('fall'): P[:,2]-=min(0,lo) if j<7 else lo
    else: P[:,2]-=min(0,P[:,2].min())
    key=np.round(P*2e4).astype(np.int64)*7+zone[:,None]; _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); fnv=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]); n=np.zeros((iv.max()+1,3)); [np.add.at(n,iv[T_[:,i]],fnv) for i in range(3)]; n=n[iv]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); PO.append(P); NO.append(n); bz.append(round(float(P[:,2].max()),2))
print(WHO,'verts',nv,'frames',len(F_),'tops',bz[::4])
TW=4096; ntex=nv*len(F_); H_=-(-ntex//TW); p=np.zeros((TW*H_,4),np.float16); p[:ntex,:3]=np.vstack(PO); q=np.zeros((TW*H_,4),np.uint8); q[:ntex,:3]=np.round((np.vstack(NO)*.5+.5)*255)
MJ=json.load(open(OUT+'dat/mesh.json')); MB=open(OUT+'dat/mesh.bin','rb').read(); buf=bytearray(); J=dict(nv=nv,w=TW,h=H_,fps=12,clips={c[0]:[c[1],c[2]] for c in CL},parts=[])
def put_(a):
    while len(buf)%16: buf.append(0)
    q_=len(buf); buf.extend(a.tobytes()); return [q_,int(a.size)]
J['pos']=put_(p); J['nrm']=put_(q); o=0
for m in PARTS:
    mj=next(x for x in MJ['meshes'] if x['name']==m); uv=np.frombuffer(MB,np.float32,mj['uv'][1],mj['uv'][0]).reshape(-1,2); n=len(uv); J['parts'].append(dict(name=m,n=n,off=o,uv=put_(uv.astype(np.float32)),idx=put_(SKZ['T_'+m].astype(np.uint16)),rz=put_((SKZ['V_'+m][:,2]/SKZ['V_cloth'][:,2].max()).astype(np.float32)))); o+=n
json.dump(J,open(f'/root/vt/ep2/crowd/web/{WHO}.json','w')); open(f'/root/vt/ep2/crowd/web/{WHO}.bin','wb').write(buf); print('wrote',round(len(buf)/1e6,1),'MB')
# quick look: a strip of poses drawn with flat shading
if 'look' in sys.argv:
    from PIL import Image,ImageDraw
    sel=[0,8,14,22,28,31,33,35,37,48,50,53,55,57,59,68,72,75,77,79,81,90]; S_=Image.new('RGB',(170*len(sel),420),(200,205,210)); 
    for a_,i in enumerate(sel):
        for row,(ax,sg) in enumerate(((1,-1),(0,1))):
            P=PO[i]; X=P[:,ax]*sg*85+85-(0 if ax==0 else 25); Y=200-P[:,2]*95+row*210; dep=P[:,0] if ax==1 else -P[:,1]; ord_=np.argsort(dep[T_].mean(1)); dr=ImageDraw.Draw(S_); C=np.array([[214,160,130],[60,120,90],[40,40,40],[50,35,25],[240,240,240],[30,20,15]])[zone[T_[:,0]]]; N3=NO[i][T_].mean(1); sh=.45+.55*np.clip(N3@np.array([.5,-.5,.7]),0,1)
            for q_ in ord_[::1]: c=tuple(int(x*sh[q_]) for x in C[q_]); dr.polygon([(a_*170+X[v],Y[v]) for v in T_[q_]],fill=c)
    S_.save(f'/tmp/ck/crowd_{WHO}.jpg',quality=88)
