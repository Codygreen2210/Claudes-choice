import sys; sys.path.insert(0,'/root/vt/doc4/tools'); from eng import *
S='/root/vt/doc4/src/'; g=lambda n,f:sk(n,int(f/12*1000)/1000)
for n,f in(('rise',150),('walk',50),('boar',50),('camp',30),('blind',40),('shoe',90),('stomp',19),('lone',80)): cv2.imwrite(S+f'p_{n}.png',cv2.resize(g(n,f),(1600,900),interpolation=3))
m=g('film',62); cv2.imwrite(S+'p_film.png',cv2.resize(m[325:955,230:1350],(1600,900),interpolation=2)); cv2.imwrite(S+'p_film2.png',cv2.resize(m[325:955,560:1680],(1600,900),interpolation=2))
cv2.imwrite(S+'p_vshoe.png',sk('v_shoe',6.667)[420:1500])
import film; cv2.imwrite(S+'p_cast.png',film.castim(1)[:, 60:732])
