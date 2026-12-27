# finishing: farm clips -> 1080x1920, a burst of steam that hides the jump back to frame one, speed box, hook, labels, captions.  python3 fin.py CLIPDIR MIX.wav OUT.mp4 [t0,t1,.. = stills only]
import sys,os,json,glob,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); clips,mix,out=sys.argv[1:4]; still=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
from path import mph
cfg=json.load(open('fin.json')); TOT=json.load(open('times.json'))['total']; TL=TOT-.55
cfg['readout']=dict(keys=[[round(t,2),mph(t)] for t in np.arange(0,TOT,.1)],fmt='{:.0f} MPH',red=69.5,x=540,y=362,size=92); json.dump(cfg,open('/tmp/fincfg.json','w'))
sys.path.insert(0,os.path.join(HERE,'../..')); sys.argv=['x','x','times.json','lines.json','--cfg','/tmp/fincfg.json']; import qs_finish as Q
W,H=1080,1920; ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
rng=np.random.default_rng(4); hw,hh=W//4,H//4*2                     # steam: tiling cloud noise at quarter size, two layers rising at different speeds
def cloud(seed):
    r=np.random.default_rng(seed); z=np.zeros((hh,hw),np.float32)
    for k in range(6):
        n=2**(k+2); g=r.random((n*3,n)).astype(np.float32); g=np.pad(g,2,mode='wrap'); u=cv2.resize(g,None,fx=hw/n,fy=hh/(n*3),interpolation=cv2.INTER_CUBIC); a,b=int(2*hh/(n*3)),int(2*hw/n); z+=u[a:a+hh,b:b+hw]/1.75**k
    return (z-z.min())/np.ptp(z)
C1,C2=cloud(1),cloud(2)
def steam(fr,t):
    k=ss(28.95,TL-.04,t)*(1-ss(TL+.05,TOT-.05,t)) 
    if k<=.002: return fr
    a=np.roll(C1,-int(t*150),0)[:H//4]; b=np.roll(C2,-int(t*260),0)[:H//4]; n=.55*a+.45*b; yy=np.linspace(0,1,H//4,dtype=np.float32)[:,None]
    al=np.clip((n-.98+1.75*k-.18*(1-yy)*(1-k))/.42,0,1)*min(1,k*1.6); al=al*al*(3-2*al); al=cv2.GaussianBlur(al.astype(np.float32),(0,0),2); sh=cv2.GaussianBlur((.80+.17*(b-.5)*2+.05*(a-.5)).astype(np.float32),(0,0),1.5)
    al=cv2.resize(al,(W,H),interpolation=cv2.INTER_CUBIC)[...,None].clip(0,1); sh=cv2.resize(sh,(W,H),interpolation=cv2.INTER_CUBIC)[...,None].clip(0,1)*np.array([236,240,244],np.float32); return (fr*(1-al)+sh*al+.5).clip(0,255).astype(np.uint8)
L=sorted(glob.glob(clips+'/clip_*.mp4')); open('/tmp/l.txt','w').write(''.join(f"file '{p}'\n" for p in L)); J='/root/vt/brk/raw.mp4'
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/l.txt','-c','copy',J],check=True)
cap=cv2.VideoCapture(J); n=int(cap.get(7)); print('frames',n,'size',cap.get(3),cap.get(4),flush=True)
def fin(fr,t):
    if fr.shape[1]!=W: fr=cv2.resize(fr,(W,H),interpolation=cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(fr,(0,0),1.3); fr=cv2.addWeighted(fr,1.35,b,-.35,0); return Q.overlay(steam(fr[...,::-1],t),t)
if still:
    for i,t in enumerate(still): cap.set(1,int(round(t*30))//int(os.environ.get('STEP',1))); ok,f=cap.read(); cv2.imwrite(f'/root/vt/brk/w/f{i}.jpg',fin(f,t)[...,::-1])
else:
    enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',mix,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(n):
        ok,f=cap.read(); assert ok,i; enc.stdin.write(np.ascontiguousarray(fin(f,i/30)).tobytes())
    enc.stdin.close(); enc.wait(); print('done',enc.returncode)
