# reading the baked crowd in python (for piles, spacing and overlap checks)
import json,numpy as np
class Body:
    def __init__(s,w): R='/root/vt/ep2/crowd/web/'; s.J=J=json.load(open(R+w+'.json')); B=open(R+w+'.bin','rb').read(); s.nv=J['nv']; a=np.frombuffer(B,np.float16,J['pos'][1],J['pos'][0]).reshape(-1,4)[:,:3]; s.nf=max(c[0]+c[1] for c in J['clips'].values()); s.P=a[:s.nv*s.nf].reshape(s.nf,s.nv,3).astype(np.float32); s.T=np.vstack([np.frombuffer(B,np.uint16,p['idx'][1],p['idx'][0]).reshape(-1,3).astype(int)+p['off'] for p in J['parts'] if p['name'] in('skin','cloth','shoes')]); s.clips=J['clips']
    def at(s,fa,fb,m): return s.P[int(fa)]*(1-m)+s.P[int(fb)]*m
BD={w:Body(w) for w in 'ABCDE'}; WHOS='ABCDE'
def mtx(x,y,z,yaw,pitch,sc,roll=0.):
    cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch),np.cos(roll),np.sin(roll); Rz=np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]]); Rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]); Ry=np.array([[cr,0,sr],[0,1,0],[-sr,0,cr]]); return (Rz@Rx@Ry)*sc,np.array([x,y,z])
