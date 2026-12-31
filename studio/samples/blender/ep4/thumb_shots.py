# close stills for the thumbnail, its own cameras and its own place for the ice
import json,subprocess,sys,math,numpy as np
def rot(z,x,y):
    z,x,y=map(math.radians,(z,x,y)); c,s=math.cos,math.sin; return np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])
def go(st,t,e,l,f,out,W=960,H=540,n=6,ice=None):
    i=int(round(t*30)); js="window.CAMO="+json.dumps([*e,*l,f,0,0,0,1])
    if ice: p,a=ice; M=np.c_[rot(*a),p].reshape(-1).tolist(); js+=f";for(let k=-1;k<3;k++) X.trk.ice.a.set({json.dumps(M)},({i}+k)*12)"
    r=subprocess.run(['node','/home/claude/claudes-choice/studio/samples/blender/para3d/stills.mjs',out,str(W),str(H),str(n),str(i),'s='+st,js],capture_output=True,text=True,stdin=subprocess.DEVNULL); print(out,r.stdout[-200:],r.stderr[-200:])
if __name__=='__main__':
    go('ice3d',6.35,(3.0,-8.0,1.15),(-.3,-3.6,1.75),52,'/tmp/ck/tA',ice=((-.35,-4.6,2.15),(28,62,-14))); go('ice3d',6.35,(-2.9,-7.6,1.1),(.5,-3.4,1.8),52,'/tmp/ck/tB',ice=((.95,-4.6,2.3),(-30,60,16))); go('ice3d',6.35,(2.6,-7.0,1.0),(-.2,-3.0,1.8),56,'/tmp/ck/tC',ice=((-.1,-4.2,2.35),(35,48,-20))); go('hitch3d',11.2,(1.5,-4.6,1.7),(.2,-1.2,1.35),50,'/tmp/ck/tD')
