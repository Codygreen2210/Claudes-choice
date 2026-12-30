# exec'd: a quick turn of the head from one place to the next. The view swings away, and comes in swinging the same way at the new place, so the camera never flies through a wall or a person
def whip(cam,tb,sg=1,A=1.25,a=.25,c=.30):
    for i in range(max(0,int((tb-a)*30)),min(len(cam),int((tb+c)*30)+2)):
        t=i/30; w=A*max(0,(t-tb+a)/a)**2 if t<tb-1e-6 else -A*max(0,1-(t-tb)/c)**2; w*=sg; e=cam[i,:3].copy(); d=cam[i,3:6]-e; q=Quaternion(Vector(cam[i,8:11]),w); cam[i,3:6]=e+np.array(q@Vector(d))
