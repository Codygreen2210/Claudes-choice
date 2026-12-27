# farm clips -> the finished loop: a soft bloom on the lights, fine grain so the dark never bands, 1080x1920 at 60 frames a second.
# python3 fin.py CLIPDIR LOOP.wav OUT.mp4 OUT_looped.mp4 TIMES   (PATCH=dir:first,... replaces frames)
import sys,os,glob,subprocess,numpy as np,cv2,soundfile as sf
d,wav,out,outl,times=sys.argv[1:6]; times=int(times); W,H=1080,1920; NF=600
def read(d):
    F=[]
    for p in sorted(glob.glob(d+'/clip_*.mp4')):
        c=cv2.VideoCapture(p)
        while 1:
            ok,f=c.read()
            if not ok: break
            yield f
P={}
for x in filter(None,os.environ.get('PATCH','').split(',')):
    q,a=x.split(':'); P.update({int(a)+i:f for i,f in enumerate(read(q))})
g=np.random.default_rng(6); G=[np.clip(cv2.GaussianBlur(g.normal(0,1,(H,W)).astype(np.float32),(0,0),.55)*3.4,-9,9) for _ in range(12)]; G=[(np.repeat(np.clip(x,0,9)[...,None],3,2).round().astype(np.uint8),np.repeat(np.clip(-x,0,9)[...,None],3,2).round().astype(np.uint8)) for x in G]
def grade(f,i):
    s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=cv2.subtract(s,(150,150,150,0)); b=cv2.addWeighted(cv2.GaussianBlur(hi,(0,0),4),.55,cv2.GaussianBlur(hi,(0,0),16),.60,0); f=cv2.add(f,cv2.resize(cv2.multiply(b,(.75,.75,.75,0)),(W,H),interpolation=cv2.INTER_CUBIC))
    u=cv2.GaussianBlur(f,(0,0),1.1); f=cv2.addWeighted(f,1.22,u,-.22,0); p,m=G[(i*5)%12]; r=(i*131)%H; return cv2.subtract(cv2.add(f,np.roll(p,r,0)),np.roll(m,r,0))
enc=lambda path:['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','14','-preset','slow','-tune','film','-pix_fmt','yuv420p','-bf','2',path]
if len(sys.argv)>6:
    for i,f in enumerate(read(d)):
        if str(i) in sys.argv[6].split(','): cv2.imwrite(f'/root/vt/cube/w/f{i}.png',grade(P.get(i,f),i))
    sys.exit()
v='/root/vt/cube/w/v.mp4'; p=subprocess.Popen(enc(v),stdin=subprocess.PIPE); n=0
for i,f in enumerate(read(d)): p.stdin.write(cv2.cvtColor(grade(P.get(i,f),i),cv2.COLOR_BGR2RGB).tobytes()); n+=1
p.stdin.close(); p.wait(); print('frames',n)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart','-t','10',out],check=True)
y,s=sf.read(wav); sf.write('/root/vt/cube/w/long.wav',np.vstack([y]*times),s); open('/root/vt/cube/w/ll.txt','w').write(f"file '{v}'\n"*times)
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/root/vt/cube/w/ll.txt','-i','/root/vt/cube/w/long.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',outl],check=True); print('done')
