# the three-clawed webbed foot, drawn from the written descriptions (about 25 cm, 3 toes, stubby fourth)
import numpy as np,math
S=[((0,-.088),(0,-.030),.046,.050),((0,-.02),(.002,.098),.026,.019),((-.014,-.022),(-.070,.078),.025,.018),((.014,-.022),(.072,.072),.025,.018),((.030,-.062),(.090,-.022),.018,.013)]
CL=[((.002,.112),(.003,.150),.011,.002),((-.076,.090),(-.094,.123),.011,.002),((.078,.084),(.098,.115),.011,.002)]
def _sd(p,a,b,r0,r1):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; t=np.clip(((p[0]-ax)*dx+(p[1]-ay)*dy)/(dx*dx+dy*dy),0,1); return np.hypot(p[0]-ax-dx*t,p[1]-ay-dy*t)-(r0+(r1-r0)*t)
def sdf(u,v):
    d=[_sd((u,v),*s) for s in S]; c=[_sd((u,v),*s) for s in CL]; k=.012; m=d[0]
    for q in d[1:]: h=np.clip(.5+.5*(m-q)/k,0,1); m=m*(1-h)+q*h-k*h*(1-h)
    cl=np.minimum(np.minimum(c[0],c[1]),c[2])
    # web: fan between the toes with a scooped front edge
    a=np.arctan2(u,v+.045); r=np.hypot(u,v+.045); fr=.112-.030*np.abs(np.cos(a*4.6)); w=np.where(np.abs(a)<.66,r-fr,.1); return m,cl,w
def prof(u,v):
    m,cl,w=sdf(np.asarray(u,float),np.asarray(v,float)); s=lambda d,k:1/(1+np.exp(np.clip(d/k,-40,40))); return np.maximum(np.maximum(s(m,.0035),.85*s(cl,.002)),.42*s(w,.003)),np.minimum(np.minimum(m,cl),w)
def foot_h(u,v):
    p,d=prof(u,v); return float(p-.17*math.exp(-((d-.016)/.010)**2)*(d>0))
_c=None
def foot_mesh(n=120,th=.036):
    """solid foot: rounded top, sole at z=0"""
    global _c
    if _c: return _c
    U=np.linspace(-.125,.125,n); Vv=np.linspace(-.145,.165,int(n*1.24)); uu,vv=np.meshgrid(U,Vv); m,cl,w=sdf(uu,vv); d=np.minimum(np.minimum(m,cl),w); h=np.maximum(np.maximum(th*np.sqrt(np.clip(-m/.022,0,1)),.020*np.sqrt(np.clip(-cl/.007,0,1))),.013*np.sqrt(np.clip(-w/.006,0,1)))
    V=[];F=[]; I={}; J={}; H,W=d.shape; cs=U[1]-U[0]; ins=d<cs*.75; gy,gx=np.gradient(d,Vv,U); gn=np.maximum(np.hypot(gx,gy),1e-6); mv=np.where(d>-cs*.55,d,0); uu=uu-gx/gn*mv*(gn>.4); vv=vv-gy/gn*mv*(gn>.4)
    for j in range(H):
        for i in range(W):
            if ins[j,i]: I[(j,i)]=len(V); V.append((uu[j,i],vv[j,i],float(h[j,i])+.001)); J[(j,i)]=len(V); V.append((uu[j,i],vv[j,i],-.001))
    E={}
    for j in range(H-1):
        for i in range(W-1):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if all(k in I for k in q):
                F.append(tuple(I[k] for k in q)); F.append(tuple(J[k] for k in q[::-1]))
                for a,b in zip(q,q[1:]+q[:1]): E[(a,b)]=1
    for a,b in E:
        if (b,a) not in E: F.append((I[b],I[a],J[a],J[b]))
    _c=(V,F); return _c
if __name__=='__main__':
    import cv2; U,Vv=np.meshgrid(np.linspace(-.16,.16,480),np.linspace(.19,-.17,540)); p,d=prof(U,Vv); g=p-.34*np.exp(-((d-.016)/.010)**2)*(d>0); cv2.imwrite('/root/vt/doc4/out/foot.png',np.uint8(np.clip(170-120*g,0,255)))
