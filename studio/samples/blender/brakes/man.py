# exec'd: the driver. own forward kinematics on the MakeHuman rig (fast, no scene updates), two-bone limbs, and hands that close on a prop until the skin touches
RIG=D.objects['Human.rig']; BN={b.name:b for b in RIG.data.bones}; REST_={n:b.matrix_local.copy() for n,b in BN.items()}; PAR={n:(b.parent.name if b.parent else None) for n,b in BN.items()}; BAS={}; MC={}
for pb in RIG.pose.bones: pb.rotation_mode='QUATERNION'; [pb.constraints.remove(c) for c in list(pb.constraints)]
def gm(n):
    if n in MC: return MC[n]
    p=PAR[n]; L=REST_[n] if p is None else gm(p)@REST_[p].inverted()@REST_[n]; MC[n]=L@BAS[n] if n in BAS else L; return MC[n]
def setm(n,M): p=PAR[n]; L=REST_[n] if p is None else gm(p)@REST_[p].inverted()@REST_[n]; BAS[n]=L.inverted()@M; MC.clear()
hd=lambda n:gm(n).translation.copy(); tl=lambda n:gm(n)@Vector((0,BN[n].length,0))
def turn(n,q): h=hd(n); setm(n,Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@gm(n))
def rx(n,ax,a): turn(n,Quaternion(Vector(ax),a))              # about an armature-space axis, radians
def reset(): BAS.clear(); MC.clear()
def apply():
    for pb in RIG.pose.bones: pb.matrix_basis=BAS.get(pb.name,Matrix.Identity(4))
def limb(up,lo,en,T,pole):                                    # up/lo = first bones of the two halves, en = bone at the end; T and pole in armature space
    S=hd(up); E0=hd(lo)-S; W0=hd(en)-hd(lo); d=T-S; l1,l2=E0.length,W0.length; L=min(d.length,(l1+l2)*.997); u=d.normalized(); c=(l1*l1+L*L-l2*l2)/(2*l1*L); q=pole-S; q=(q-u*q.dot(u)).normalized(); e=u*(l1*c)+q*(l1*math.sqrt(max(0,1-c*c)))
    # turn each half with its bend plane, so knees and elbows hinge the right way
    def fr(a,b): z=a.cross(b).normalized(); x=a.normalized(); return Matrix((x,z.cross(x),z)).transposed()
    b0=E0.cross(W0); W1=u*L-e
    turn(up,E0.rotation_difference(e) if b0.length<1e-3*l1*l2 else (fr(e,W1)@fr(E0,W0).transposed()).to_quaternion())
    turn(lo,(hd(en)-hd(lo)).rotation_difference(T-hd(lo)))
def handframe(s):                                              # rest: a across the knuckles toward the thumb, d to the fingers, n out of the palm
    d=(hd('finger3-1.'+s)-hd('wrist.'+s)).normalized(); a=hd('finger2-1.'+s)-hd('finger5-1.'+s); a=(a-d*a.dot(d)).normalized(); n=d.cross(a) if s=='L' else a.cross(d); return Matrix((a,d,n)).transposed()
def hand_to(s,a,n):                                            # turn the wrist so the hand frame is (a thumb side, d, n palm)
    a=Vector(a).normalized(); n=Vector(n); n=(n-a*n.dot(a)).normalized(); F=handframe(s); dd=n.cross(a); dd=dd if F.determinant()*Matrix((a,dd,n)).determinant()>0 else -dd; G=Matrix((a,dd,n)).transposed(); turn('wrist.'+s,(G@F.transposed()).to_quaternion()); return G
# skinning for the fitting: hand vertices of the body only
def _skin():
    o=D.objects['Human']; sk=o.data.shape_keys; co=lambda kb:(lambda a:(kb.data.foreach_get('co',a),a.reshape(-1,3))[1])(np.empty(len(o.data.vertices)*3,np.float32)); CO=np.array([v.co for v in o.data.vertices]) if not sk else co(sk.key_blocks[0]).astype(float)       # the body's real shape is in its shape keys
    if sk:
        for kb in sk.key_blocks[1:]:
            if not kb.mute and kb.value: CO+=kb.value*(co(kb)-co(kb.relative_key))
    g={v.index:v.name for v in o.vertex_groups}; out={}
    for s in 'LR':
        nm=[n for n in BN if n.endswith('.'+s) and n.startswith(('finger','wrist','metacarpal'))]; V=[];W=[]
        for v in o.data.vertices[:13380]:
            w={g[x.group]:x.weight for x in v.groups if g[x.group] in BN}; t=sum(w.values())
            if t and sum(w.get(n,0) for n in nm)>.6*t: V.append((*CO[v.index],1.)); W.append([w.get(n,0)/t for n in nm])
        W=np.array(W); W/=W.sum(1,keepdims=True); out[s]=(nm,np.array(V),W)
    return out
SKN=_skin()
def hskin(s,sel=None):
    nm,V,W=SKN[s]; V,W=(V,W) if sel is None else (V[sel],W[sel]); M=np.array([np.array(gm(n)@REST_[n].inverted()) for n in nm]); return np.einsum('vb,bij,vj->vi',W,M[:,:3],V)
def fall(s,i,w=.04): nm,V,W=SKN[s]; return np.nonzero(sum(W[:,nm.index(f'finger{i}-{j}.{s}')] for j in(1,2,3))>w)[0]
def fsel(s,i,j): nm,V,W=SKN[s]; return np.nonzero(W[:,nm.index(f'finger{i}-{j}.{s}')]>.5)[0]
def cyl_d(X,c,ax,r,h=None): d=X-np.array(c); ax=np.array(ax); t=d@ax; q=np.linalg.norm(d-np.outer(t,ax),axis=1)-r; return q if h is None else np.maximum(q,np.abs(t)-h)
def grasp(s,dist,gap=.0015,say=True):
    """each finger: the bend that lays the most skin on the prop with NO skin inside it; bends that look like a hand, neighbours alike"""
    F=handframe(s); a,d_,n=(Vector(F.col[i]) for i in range(3)); sg=1. if (Quaternion(a,.3)@d_).dot(n)>0 else -1.; rep={}; worst=9
    for i in(3,4,5,2):
        S=[fsel(s,i,j) for j in(1,2,3)]; al=fall(s,i); pos={v:k for k,v in enumerate(al)}; S=[np.array([pos[v] for v in q]) for q in S]; keep=dict(BAS); ref=rep.get({4:3,5:4,2:3}.get(i)); best=None
        def tryit(k0,k1,k2,k3):
            BAS.clear(); BAS.update(keep); MC.clear(); rx(f'finger{i}-1.{s}',n,k0); rx(f'finger{i}-1.{s}',a*sg,k1); rx(f'finger{i}-2.{s}',a*sg,k2); rx(f'finger{i}-3.{s}',a*sg,k3); d=dist(hskin(s,al)); g=[d[q].min() for q in S]; m=min(g); u_=9*(max(0,-.02-k1)+max(0,k1-1.45)+max(0,k2-1.55))
            return u_+9000*max(0,gap-m)+(4 if m<gap else 0)+sum(w*min(max(0,q-gap),.03) for w,q in zip((60,80,90),g))+.35*(k2-1.0)**2+.2*(k1-.75)**2+.5*(k3-.62*k2)**2+1.5*k0*k0+(0 if ref is None else .9*((k1-ref[1])**2+(k2-ref[2])**2)),dict(BAS),(k0,k1,k2,k3),[round(q*1000,1) for q in g],m
        for k1 in np.arange(0,1.45,.16):
            for k2 in np.arange(.15,1.55,.2): c=tryit(0,k1,k2,k2*.62); best=c if best is None or c[0]<best[0] else best
        st=.12
        while st>.012:                                    # then small steps downhill
            p=best[2]; imp=False
            for q in range(4):
                for z in(-st,st): u=list(p); u[q]+=z; u[2]=max(.05,u[2]); u[3]=max(0,u[3]); c=tryit(*u); (best,imp)=((c,True) if c[0]<best[0]-1e-6 else (best,imp))
            if not imp: st*=.5
        BAS.clear(); BAS.update(best[1]); MC.clear(); rep[i]=best[2]; worst=min(worst,best[4])
        if say: print('  finger',i,'bends',[round(float(v),2) for v in best[2]],'skin off prop mm',best[3],'closest',round(best[4]*1000,1),flush=True)
    return worst
