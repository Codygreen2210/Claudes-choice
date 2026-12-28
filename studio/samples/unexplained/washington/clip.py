# do any two people, or a person and the table, pass through each other?
import sys; sys.path.insert(0,'/root/vt/doc7/tools'); import scenes as X,numpy as np; from scipy.spatial import cKDTree; import room,folk
got=[]
def cap(P,cam,k,sw,bl,**q): got.append([(p.mesh().X.copy(),p.mesh().Nr.copy()) for p in P]); return None
X.rsc=cap
def deep(a,b):   # how far a's points sit inside b (metres)
    t=cKDTree(b[0]); d,i=t.query(a[0],distance_upper_bound=.12); m=np.isfinite(d); s=((a[0][m]-b[0][i[m]])*b[1][i[m]]).sum(1); return max(0,-s.min()) if m.any() else 0
def table(a): x=a[0]; m=(np.abs(x[:,0])<.58)&(np.abs(x[:,1])<.58)&(x[:,2]<.93)&(x[:,2]>.05); return m.sum()
W={}
for nm,f in dict(crowd=lambda t:X.room_crowd(t,0,3.),two=lambda t:X.room_two(t,0,X.ss(-.4,2.5,t),joke=3.),one=lambda t:X.room_two(t,0,0.)).items():
    for t in np.arange(0,8,.5):
        got.clear(); f(t); P=got[0]
        for i in range(len(P)):
            n=table(P[i]); 
            if n: W.setdefault((nm,i,'table'),[]).append(int(n))
            for j in range(len(P)):
                if i!=j: d=deep(P[i],P[j]); d>.004 and W.setdefault((nm,i,j),[]).append(round(float(d),3))
print({k:(max(v),len(v)) for k,v in W.items()})
