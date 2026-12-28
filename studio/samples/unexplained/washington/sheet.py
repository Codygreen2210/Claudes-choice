import sys; sys.path.insert(0,'/root/vt/doc7/tools'); import film as F,time,cv2,numpy as np
a,b=int(sys.argv[1]),int(sys.argv[2]); T=[]; fr=float(sys.argv[3]) if len(sys.argv)>3 else .8
for j in range(a,min(b,len(F.SH))):
    s,e,f=F.SH[j]; t=s+(e-s)*fr; t0=time.time()
    try: im=F.frame(min(F.NF-1,int(t*30)))
    except Exception as x: print('ERR',j,f.nm,repr(x)[:200]); import traceback; traceback.print_exc(limit=-3); continue
    im=cv2.resize(im,(640,360),interpolation=3); cv2.putText(im,f'{j} {t:.0f}',(6,20),0,.55,(0,255,255),2); T.append(im); print(j,f.nm,round(s,1),round(e-s,1),round(time.time()-t0,2),flush=True)
while len(T)%3: T.append(T[0]*0)
cv2.imwrite('/tmp/s.jpg',np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]),[1,88])
