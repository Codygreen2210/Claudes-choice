# clips + captions, labels, height box + sound -> mp4.   python3 fin.py CLIPDIR MIX.wav OUT.mp4 [t0,t1,.. stills]
import sys,os,json,glob,subprocess,numpy as np,cv2
H0=os.path.dirname(os.path.abspath(__file__)); clips,mix,out=[os.path.abspath(p) for p in sys.argv[1:4]]; still=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None; os.chdir('/root/vt/para')
AJ=json.load(open('dat/anim.json')); B=open('dat/anim.bin','rb').read(); o,n,d,_,_=AJ['tracks']['altft']; alt=np.frombuffer(B,np.float32,n,o); cfg=json.load(open(H0+'/fin.json'))
cfg['readout']=dict(keys=[[round(i/30,3),float(round(alt[i]/10)*10)] for i in range(0,len(alt),3)],fmt='{:,.0f} FT',redbelow=1000,x=540,y=345,size=84,show=[[2.45,11.1],[25.4,35.0],[39.5,42.05]]); json.dump(cfg,open('/tmp/fincfg.json','w'))
sys.path.insert(0,H0+'/../..'); sys.argv=['x','x','times.json','lines.json','--cfg','/tmp/fincfg.json']; import qs_finish as Q
W,H=1080,1920; L=sorted(glob.glob(clips+'/clip_*.mp4')); st=[int(p[-9:-4]) for p in L]; c0=[cv2.VideoCapture(p) for p in L]; NF=st[-1]+int(c0[-1].get(7)); print('frames',NF,'clips',len(L)); assert all(a+int(c.get(7))==b for a,c,b in zip(st,c0,st[1:]+[NF])),'a clip is short'
def fin(f,t): return Q.overlay(f[...,::-1],t)
if still:
    for i,t in enumerate(still): k=int(round(t*30)); j=max(q for q in range(len(st)) if st[q]<=k); c0[j].set(1,k-st[j]); cv2.imwrite(f'w/fin{i}.jpg',fin(c0[j].read()[1],t)[...,::-1])
else:
    enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',mix,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-aac_pns','0','-aac_ms','0','-aac_is','0','-t',str(json.load(open('times.json'))['total']),'-movflags','+faststart',out],stdin=subprocess.PIPE)
    i=0
    for c in c0:
        while True:
            ok,f=c.read()
            if not ok: break
            enc.stdin.write(np.ascontiguousarray(fin(f,i/30)).tobytes()); i+=1
    enc.stdin.close(); enc.wait(); print('done',i,enc.returncode)
