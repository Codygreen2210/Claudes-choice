import sys; sys.path.insert(0,'/root/vt/doc7/tools'); from scenes import *; import eng4
L0,E0,A=sky_plate(860-1130/3.6,590-700/3.6,3.6); L0=L0*1.5; L0[:900]*=0; L0[900:1200]*=np.linspace(0,1,300,dtype=np.float32)[:,None,None]; E0[:1100]=0
cam=Cam((15,-23,1.6),(1.5,3,1.2),40); R=rotm(.05,.10,.30); p=np.array([0,0,4.0]); ms=join([(F94,R,p)]); L,E,ID=draw(ms,cam,PM,[light((3e3,-2e3,4e3),(1.6e7,1.65e7,1.8e7),1,wrap=.15),light((0,-300,-1500),(6e5,4.6e5,2.8e5),1,wrap=.35)],amb=(.06,.06,.07),bg=L0,ebg=E0)
f=lambda q:R@np.float64(q)+p; g=[(W*x,H*y,r,c,1.25,1.) for x,y,r,c in((.07,.15,66,BLU),(.49,.43,54,BLU),(.33,.09,46,BLU),(.93,.12,70,BLU),(.945,.46,56,BLU),(.055,.50,48,BLU))]
im=chalk(L,E,3,expo=5.4,sat=.75,glow=g+lamps(cam,[(f((.3,-6.15,-.05)),20,(.25,1.,.40),1.),(f((-6.35,0,.19)),44,ORA,1.3)],ID)); print(vis(cam,p))
Y=np.linspace(0,1,H)[:,None,None]; X_=np.linspace(0,1,W)[None,:,None]; im=np.uint8(im*(1-.8*np.clip((Y-.5)/.2,0,1)*np.clip((.62-X_)/.12,0,1)))
eng4.text(im,"“THEY'RE ALL",70,850,205,'cond',(245,248,250)); eng4.text(im,"AROUND ME”",70,1035,205,'cond',(70,220,250))
eng4.text(im,'WASHINGTON, 1952',1860,1040,70,'cond',(235,240,245),1,'r')
cv2.imwrite('/root/vt/doc7/out/thumb4k.png',im); s=cv2.resize(im,(1280,720),interpolation=3); cv2.imwrite('/tmp/s.jpg',np.vstack([s,cv2.copyMakeBorder(cv2.resize(im,(320,180),interpolation=3),0,0,0,960,0)]))
