# episode 4 (ice, hitch, battery): the shared truck seat, wheel, walk and hand tools of episode 3, plus times read from the narration, so a new read moves the picture with it.   exec after setting ST
import re
exec(open('/home/claude/claudes-choice/studio/samples/blender/ep3/base.py').read().replace("EP='/root/vt/ep3/'","EP='/root/vt/ep4/'"))
TJ=json.load(open(OUT+'times.json')); LJ=[x['text'].split() for x in json.load(open(OUT+'lines.json'))]; VT=TJ['total']
L0=lambda i:TJ['words'][i][0][0]; E0=lambda i:TJ['words'][i][-1][1]
def wd(i,w,n=0):
    """when a word starts: line, word (as written, without marks), which one"""
    q=[j for j,x in enumerate(LJ[i]) if re.sub(r"[^a-z0-9'-]",'',x.lower())==w.lower()]; assert len(q)>n,(i,w,LJ[i]); return TJ['words'][i][q[n]][0]

def cuts_at(*q): return [0]+[round(x*30)/30 for x in q]
def lin(p0,p1): 
    p0,p1=V(*p0,0),V(*p1,0); L_=(p1-p0).length; d=(p1-p0)/L_; h=math.degrees(math.atan2(d.x,-d.y)); return lambda s:(p0.x+d.x*s,p0.y+d.y*s,h)
def stand(x,y,yaw,sp=.11,z=0.,**k):
    d=STAND(x,y,yaw,**k); yw=Matrix.Rotation(b(yaw),3,'Z'); d['p'].z+=z; d['feet']=[V(x,y,z)+yw@V(s*sp,.03*s,AN+.012) for s in(1,-1)]; return d
class Pole:
    """a long handle held in two hands.  butt and head points for every moment; hands sit uL, uR metres from the butt.  Of every way to hold it, keep the one real wrists can hold through the whole stroke"""
    def __init__(s,name,uL,uR,r=.0145): s.n=name; s.u={k:v for k,v in dict(L=uL,R=uR).items() if v is not None}; s.r=r
    def fit(s,ts,stf,ends,po):
        """ts: sample times; stf(t): the pose; ends(t): (butt, head); po[k]: elbow points measured from his hips"""
        pk=EP+'pole_'+s.n+'_'+hashlib.md5(repr(([[round(float(x),3) for e in ends(t)[:2] for x in e] for t in ts],[[round(float(x),3) for x in stf(t)['p']] for t in ts],s.u,s.r,po,'v2')).encode()).hexdigest()[:10]+'.pkl'
        if os.path.exists(pk): GR.update(de(pickle.load(open(pk,'rb')))); s.po=po; return
        s.po=po; tm=ts[len(ts)//2]
        for k in s.u:
            Q=[]; best=None; fr_=[]
            for t in ts: d=stf(t); W=torso(dict(d)); B,H=ends(t)[:2]; fr_.append((dict(d),W.copy(),B,H,(H-B).normalized()))
            for t_ in (len(ts)//2,): pass
            a0=fr_[len(ts)//2][4]; u0=a0.orthogonal().normalized(); v0=a0.cross(u0)
            for i in range(16):
                p=u0*math.cos(i*math.pi/8)+v0*math.sin(i*math.pi/8)
                for sg in(1,-1):
                    for tl_ in(-.45,0,.45):
                        f_=(a0.cross(p)*sg+a0*tl_).normalized()
                        for q_ in po[k]:
                            c=0
                            for d,W,B,H,ax in fr_:
                                torso(dict(d)); I=W.inverted(); R=I.to_3x3(); T_=B+ax*s.u[k]-f_*.085-p*.03; tb,ov=aim(k,I@T_,I@(d['p']+V(*q_)),R@p,R@f_,None); c+=ov+4*((tb[1]/45)**2+.6*(tb[0]/70)**2+.5*(tb[2]/14)**2)
                            Q.append((c/len(fr_),tuple(p),tuple(f_),q_))
            Q.sort(key=lambda x:x[0])
            for c,p,f_,q_ in Q[:4]+Q[4:40:4]:
                d,W,B,H,ax=fr_[len(ts)//2]; 
                try: _fit('w_',k,d,B+ax*s.u[k],ax,s.r,[p],[f_],[tuple(d['p']+V(*q_))],h=.07)
                except Exception as e: continue
                if 'w_' not in GR: continue
                g=GR.pop('w_'); ov=[]
                for d,W,B,H,ax in fr_: torso(dict(d)); T_,tb,o=lock(k,barM(W,B+ax*s.u[k],ax),g[2],W.inverted()@(d['p']+V(*q_)),g[1]); ov.append(o)
                z=g[0]+.10*max(ov)+.03*sum(ov)+sum(max(0,x-12)/40 for x in g[5])
                if best is None or z<best[0]: best=(z,g[:7]+(V(*q_),),[round(x) for x in ov])
            GR[s.n+k]=best[1]; print('POLE',s.n+k,round(best[0],2),'tips',best[1][5],'turn/bend/side',best[1][6],'give',best[2])
        pickle.dump(en({s.n+k:GR[s.n+k] for k in s.u}),open(pk,'wb'))
    def hold(s,W,B,H,d): a=(H-B).normalized(); return {k:held(s.n+k,k,W,B+a*s.u[k],a,d['p']+GR[s.n+k][7]) for k in s.u}
def camera(CK,frame_M,cam,ap,shake,base=.0014):
    for i in range(NF):
        t=i/30; cam[i],ap[i]=camera_path(CK,frame_M,t); d=np.linalg.norm(cam[i,:3]-cam[i,3:6]); a=base+sum(h*math.exp(-(t-q)/w) for q,h,w in shake if t>=q); cam[i,3:6]+=a*min(d,6)*np.array([rnd(t,3,11),rnd(t,5,12),rnd(t,8,10)])
