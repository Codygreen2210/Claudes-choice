# contact sheets from the finished file: shotsheet.py video outprefix secs_step cols rows w
import sys,subprocess,numpy as np,cv2
v,o,st,c,r,w=sys.argv[1],sys.argv[2],float(sys.argv[3]),*map(int,sys.argv[4:7])
cap=cv2.VideoCapture(v); fps=cap.get(5); n=int(cap.get(7)); T=[];k=0;want=[int(i*st*fps) for i in range(int(n/fps/st)+1)]; i=0;s=set(want)
def flush():
    global T,k
    if T:
        while len(T)%c: T.append(np.zeros_like(T[0]))
        cv2.imwrite(f'{o}{k}.jpg',np.vstack([np.hstack(T[a:a+c]) for a in range(0,len(T),c)]),[1,86]); k+=1; T=[]
while True:
    if not cap.grab(): break
    if i in s:
        _,m=cap.retrieve(); m=cv2.resize(m,(w,int(w*m.shape[0]/m.shape[1])),interpolation=3); cv2.putText(m,f'{i/fps:.1f}',(5,16),0,.5,(0,255,255),1); T.append(m)
        if len(T)==c*r: flush()
    i+=1
flush(); print(k)
