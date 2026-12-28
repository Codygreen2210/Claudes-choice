# bring every comic picture up to 4K once and keep it
import cv2,numpy as np,living as L,photo2comic as P,pop,gear,pickle,sys; from up4 import up; A=P.A
half=lambda i:cv2.resize(i,(i.shape[1]//2,i.shape[0]//2),interpolation=cv2.INTER_AREA)
C=L.Capitol(); cv2.imwrite(A+'k_cap.png',half(up(C.b))); cv2.imwrite(A+'k_cap_sky.png',cv2.resize(C.sky,(4096,2304),interpolation=1)); cv2.imwrite(A+'k_cap_lit.png',cv2.resize(C.lit,(4096,2304),interpolation=1)); cv2.imwrite(A+'k_cap_wm.png',C.wm); pickle.dump(C.win,open(A+'k_cap.pkl','wb')); print('cap',flush=True)
Q=L.Pilot(); cv2.imwrite(A+'k_pil.png',half(up(Q.b))); cv2.imwrite(A+'k_pil_m.png',cv2.resize(Q.m,(4096,2304),interpolation=1)); cv2.imwrite(A+'k_pil_lit.png',cv2.resize(Q.lit,(4096,2304),interpolation=1)); print('pil',flush=True)
