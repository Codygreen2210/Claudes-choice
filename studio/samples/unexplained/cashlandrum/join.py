import subprocess,glob,json,cv2,numpy as np,math
for d,wav,o,ev in(('seg','mix','full','events'),('segS','s_mix','short','events_s')):
    fs=sorted(glob.glob(f'/root/vt/doc5/{d}/*.mp4')); open(f'/root/vt/doc5/{d}.txt','w').write(''.join(f"file '{f}'\n" for f in fs)); O='/root/vt/doc5/out/'
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'/root/vt/doc5/{d}.txt','-c','copy',O+f'{o}_v.mp4'])
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',O+f'{o}_v.mp4','-i',O+f'{wav}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',O+f'{o}.mp4'])
    SH=json.load(open(f'/root/vt/doc5/{ev}.json'))['shots']; v=cv2.VideoCapture(O+f'{o}.mp4'); p=None; i=0; dup={}; bad=[]
    while 1:
        ok,m=v.read()
        if not ok: break
        g=cv2.resize(m,(480,270),interpolation=0).astype(int); j=next((k for k,s in enumerate(SH) if s[0]<=i/30+1e-6<s[1]),-1)
        if p is not None:
            d_=np.abs(g-p).mean()
            if d_<.03 and SH[j][2]: dup[j]=dup.get(j,0)+1
        p=g; i+=1
    print(o,i,round(i/30,2),'cuts',len(SH),'repeats',dup)
