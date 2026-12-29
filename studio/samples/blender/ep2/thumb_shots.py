# close stills for the thumbnail, its own cameras
import json,subprocess,numpy as np
def go(st,t,e,l,f,out,hero=False):
    i=int(round(t*30)); o=np.load(f'/root/vt/ep2/{st[:-2]}/dat/raw.npz')['hero'][i] if hero else np.zeros(3); C=[*(np.array(e)+o).tolist(),*(np.array(l)+o).tolist(),f,0,0,0,1]; js="window.CAMO="+json.dumps(C)
    r=subprocess.run(['node','/home/claude/claudes-choice/studio/samples/blender/para3d/stills.mjs',out,'760','1080','14',str(i),'s='+st,js],capture_output=True,text=True,stdin=subprocess.DEVNULL); print(out,r.stderr[-200:])

go('heater3d',4.75,(2.35,-.45,1.40),(.42,2.0,1.02),54,'/tmp/ck/th_h')

