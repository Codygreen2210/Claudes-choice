# my own flat ink-and-color drawing kit, matched to the comic art: solid blacks, hard shadow shapes, brush lines that swell and taper
import cairocffi as C,cv2,numpy as np,math
W,H=3840,2160; INK=(.05,.035,.055)
class Pad:
    def __init__(s,w=W,h=H): s.w,s.h=w,h; s.s=C.ImageSurface(C.FORMAT_ARGB32,w,h); s.c=C.Context(s.s); s.c.set_line_join(C.LINE_JOIN_ROUND); s.c.set_line_cap(C.LINE_CAP_ROUND)
    def arr(s): s.s.flush(); a=np.frombuffer(s.s.get_data(),np.uint8).reshape(s.h,s.w,4); return a.copy()
    def on(s,im,x=0,y=0):
        """lay this pad (premultiplied) over a BGR picture"""
        a=s.arr(); al=cv2.merge([255-a[...,3]]*3); return cv2.add(a[...,:3],cv2.multiply(im,al,scale=1/255))
def curve(P,closed=True,n=14,ten=.5):
    """smooth line through points; a point given as (x,y,1) stays a hard corner"""
    Q=[(p[0],p[1]) for p in P]; hard=[len(p)>2 for p in P]; N=len(Q); out=[]
    for i in range(N if closed else N-1):
        p0,p1,p2,p3=[np.array(Q[(i+k)%N] if closed else Q[min(N-1,max(0,i+k))],float) for k in(-1,0,1,2)]; m1=(p2-p0)*ten if not hard[i%N] else (p2-p1)*.6; m2=(p3-p1)*ten if not hard[(i+1)%N] else (p2-p1)*.6
        for u in np.linspace(0,1,n,endpoint=False): a,b=u*u,u*u*u; out.append((2*b-3*a+1)*p1+(b-2*a+u)*m1+(-2*b+3*a)*p2+(b-a)*m2)
    if not closed: out.append(np.array(Q[-1],float))
    return np.array(out)
def path(c,P,closed=True):
    c.new_path(); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; closed and c.close_path()
def fill(c,P,col): path(c,P); c.set_source_rgba(*col); c.fill()
def brush(c,P,w0,w1=None,w2=0.,col=INK,wob=.0,seed=0):
    """a brush stroke along points: width w0 at the start, w1 in the middle, w2 at the end"""
    P=np.asarray(P,float); d=np.gradient(P,axis=0); L=np.hypot(*d.T)+1e-6; nrm=np.c_[-d[:,1],d[:,0]]/L[:,None]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=s/s[-1]; w1=w0 if w1 is None else w1; w=np.where(u<.5,w0+(w1-w0)*np.sin(np.pi*u),w2+(w1-w2)*np.sin(np.pi*u)); r=np.random.default_rng(seed); w=w*(1+wob*np.interp(u,np.linspace(0,1,30),r.uniform(-1,1,30))); q=np.r_[P+nrm*w[:,None]/2,(P-nrm*w[:,None]/2)[::-1]]; fill(c,q,col if len(col)==4 else (*col,1))
def outline(c,P,w,heavy=(0.,1.),k=.9,col=INK):
    """closed ink contour, thicker on the side that faces away from the light"""
    P=np.asarray([tuple(q)[:2] for q in P],float)
    if len(P)<40: q=np.vstack([P,P[:1]]); P=np.vstack([a+(b-a)*np.linspace(0,1,14,endpoint=False)[:,None] for a,b in zip(q,q[1:])])
    d=np.roll(P,-1,0)-np.roll(P,1,0); L=np.hypot(*d.T)+1e-6; n=np.c_[d[:,1],-d[:,0]]/L[:,None]; ar=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); n=n if ar>0 else -n; t=w*(.55+k*np.clip(n@np.array(heavy),0,1)); t=np.convolve(np.r_[t[-6:],t,t[:6]],np.ones(9)/9,'same')[6:-6]; A=P+n*t[:,None]*.75; B=P-n*t[:,None]*.4; c.new_path(); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); c.move_to(*A[0]); [c.line_to(*p) for p in A[1:]]; c.close_path(); c.move_to(*B[0]); [c.line_to(*p) for p in B[1:]]; c.close_path(); c.set_source_rgba(*col,1); c.fill(); c.set_fill_rule(C.FILL_RULE_WINDING)
def clip(c,P): c.save(); path(c,P); c.clip()
def feather(c,A,B,n,ln,w,ang,seed=0,col=INK,jit=.35):
    """a row of tapered hatch strokes growing from line A->B, the old inker's way to turn a form"""
    r=np.random.default_rng(seed)
    for i in range(n): u=(i+r.uniform(-.3,.3))/n; p=np.array(A)+(np.array(B)-np.array(A))*u; l=ln*(1+r.uniform(-jit,jit)); a=ang+r.uniform(-.05,.05); q=p+l*np.array([math.cos(a),math.sin(a)]); m=(p+q)/2+r.uniform(-4,4,2); brush(c,curve([p,m,q],False,8),w,w*.7,0,col)
