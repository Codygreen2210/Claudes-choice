# screen time <-> scene time.  The scene (poses, cloth, chutes) was built on one clock; the voice can stretch it. He nearly freezes while we look inside the box.
import numpy as np
from scipy.interpolate import PchipInterpolator
AN=[(0,0),(1.80,1.79),(2.35,2.36),(6.96,7.05),(9.33,9.35),(10.79,10.90),(11.55,11.42),(23.60,11.86),(24.60,12.12),(25.95,12.97),(27.64,13.86),(28.47,14.72),(30.84,16.95),(32.90,18.85),(33.72,19.70),(35.60,22.50),(37.40,24.96),(38.67,26.14),(39.32,26.80),(40.62,28.08),(41.05,28.50),(43.09,30.31),(45.66,32.70),(46.51,33.46),(47.85,34.75)]
_a=np.array(AN,float); S=PchipInterpolator(_a[:,0],_a[:,1]); _g=np.linspace(0,_a[-1,0],96001); _s=S(_g)
def st(T): return float(S(min(max(T,0),_a[-1,0])))              # screen -> scene
def Ti(s): return float(np.interp(s,_s,_g))                     # scene -> screen
BOX0,BOX1=11.0,24.35                                           # the look inside
