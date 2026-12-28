# bring every comic picture up to 4K once and keep it
import cv2,numpy as np,living as L,photo2comic as P,pop,gear,pickle,sys; from up4 import up; A=P.A
half=lambda i:cv2.resize(i,(i.shape[1]//2,i.shape[0]//2),interpolation=cv2.INTER_AREA)
c=pop.crew()[0]; cv2.imwrite(A+'pop_crew.png',c); L.CREW='pop_crew.png'; k=L.Crew(); b=k.b.copy(); g=pop.crew.gear
u=up(b); cv2.imwrite(A+'k_crew8.png',u); cv2.imwrite(A+'k_crew.png',half(u)); cv2.imwrite(A+'k_crew_m.png',pop.crew.mask); cv2.imwrite(A+'k_crew_s.png',k.m); pickle.dump((g.lamps,g.needles),open(A+'k_crew.pkl','wb')); print('crew',u.shape,flush=True)
s,lab,nm=pop.scope48()[:3]; cv2.imwrite(A+'k_s48.png',half(up(s))); np.save(A+'k_s48_lab.npy',lab); import json; json.dump(nm,open(A+'k_s48_nm.json','w')); cv2.imwrite(A+'k_s48_m.png',pop.scope48.mask); pickle.dump(pop.scope48.gear.lamps,open(A+'k_s48.pkl','wb')); print('s48',flush=True)
C=L.Capitol(); cv2.imwrite(A+'k_cap.png',half(up(C.b))); cv2.imwrite(A+'k_cap_sky.png',cv2.resize(C.sky,(4096,2304),interpolation=1)); cv2.imwrite(A+'k_cap_lit.png',cv2.resize(C.lit,(4096,2304),interpolation=1)); cv2.imwrite(A+'k_cap_wm.png',C.wm); pickle.dump(C.win,open(A+'k_cap.pkl','wb')); print('cap',flush=True)
Q=L.Pilot(); cv2.imwrite(A+'k_pil.png',half(up(Q.b))); cv2.imwrite(A+'k_pil_m.png',cv2.resize(Q.m,(4096,2304),interpolation=1)); cv2.imwrite(A+'k_pil_lit.png',cv2.resize(Q.lit,(4096,2304),interpolation=1)); print('pil',flush=True)
