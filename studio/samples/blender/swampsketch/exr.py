import OpenEXR,numpy as np
def rd(f):
    e=OpenEXR.File(f); d={}
    for p in e.parts:
        for k,v in p.channels.items(): d[k]=np.asarray(v.pixels)
    return d
