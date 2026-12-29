# farm clips + sound -> finished parts.   python3 show.py wide PART | tall STORY [--still t,t,..]      (then: python3 show.py join)
import sys,os,json,glob,subprocess,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from edl import cuts,TT,SPLIT; import labels as LB; import soundfile as sf
FD='/root/vt/fall/'; mode=sys.argv[1]; part=sys.argv[2] if len(sys.argv)>2 else ''; still=[float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')] if '--still' in sys.argv else None
DIR={('ski','wide'):FD+'farm-ski-wide',('ski','tall'):FD+'farm-ski-tall',('coaster','wide'):FD+'farm-coaster-wide',('coaster','tall'):FD+'farm-coaster-tall',('coasterep','wide'):FD+'farm-coasterep-wide',('para','wide'):'/root/vt/para/farm-v8-wide',('para','tall'):'/root/vt/para/farm-v8'}
class Src:
    def __init__(s,story,shape): s.L=sorted(glob.glob(DIR[story,shape]+'/clip_*.mp4')); s.st=[int(p[-9:-4])+(1698 if story=='coasterep' else 0) for p in s.L]; s.c=None; s.j=-1; s.at=-1; c=cv2.VideoCapture(s.L[-1]); s.N=s.st[-1]+int(c.get(7))
    def get(s,k):
        k=min(max(s.st[0],k),s.N-1)
        if s.at==k: return s.f
        j=max(q for q in range(len(s.st)) if s.st[q]<=k)
        if j!=s.j: s.c=cv2.VideoCapture(s.L[j]); s.j=j; s.at=s.st[j]-1
        if k!=s.at+1: s.c.set(1,k-s.st[j])
        ok,s.f=s.c.read(); assert ok,(s.L[j],k); s.at=k; return s.f
def enc(path,W,H,mix): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-']+(['-i',mix,'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k','-aac_pns','0','-aac_ms','0','-aac_is','0','-movflags','+faststart'] if mix else [])+['-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
FT=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',int(s)); YEL=(255,222,60,255); RED=(255,70,60,255); WHT=(255,255,255,255); INK=(18,12,10,255); C_={}
def comp(f,lay):
    y0,y1,x0,x1,pre,inv=lay; f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*inv+pre+.5).astype(np.uint8)
def layer(W,H,key,draw):
    if key not in C_:
        if len(C_)>50: C_.clear()
        im=Image.new('RGBA',(W,H),(0,0,0,0)); draw(ImageDraw.Draw(im)); a=np.asarray(im).astype(np.float32); r=np.where(a[...,3].max(1)>0)[0]; c=np.where(a[...,3].max(0)>0)[0]
        if not len(r): C_[key]=None
        else: y0,y1,x0,x1=r[0],r[-1]+1,c[0],c[-1]+1; b=a[y0:y1,x0:x1]; al=b[...,3:]/255; C_[key]=(y0,y1,x0,x1,b[...,:3]*al,1-al)
    return C_[key]
ez=lambda u:1-(1-min(1,max(0,u)))**3
# ---------------------------------------------------------------- wide: the episode
if mode=='wide':
    W,H=1920,1080; TOT=2.4 if part=='title' else TT(part); NF=int(round(TOT*30)); E=cuts(part); S={k:Src(k,'wide') for k in {e[0] for e in E if e[0]!='split'}}; ST={}
    if any(e[0]=='split' for e in E): ST={k:Src(k,'tall') for k in('ski','coaster','para')}
    def text(d,x,y,t,size,fill=WHT,anchor='ls',st=8): d.text((x,y),t,font=FT(size),fill=fill,anchor=anchor,stroke_width=st,stroke_fill=INK)
    def pic(t):
        a=0.
        for s,t0,d in E:
            if t<a+d-1e-6 or (s,t0,d)==E[-1]: break
            a+=d
        u=t0+t-a
        if s!='split': return S[s].get(int(round(u*30)))[...,::-1].copy(),s,u
        o=np.zeros((H,W,3),np.uint8)
        for i,k in enumerate(('ski','coaster','para')): g=cv2.resize(ST[k].get(int(round((SPLIT[t0][k]+u-t0)*30))),(640,1138),interpolation=cv2.INTER_AREA); o[:,i*640:i*640+640]=g[29:1109,:,::-1]
        o[:,636:644]=o[:,1276:1284]=(255,222,60); return o,s,u
    LABS=LB.L.get(part,[]); alt=None
    if part=='para':
        J=json.load(open('/root/vt/para/dat/anim.json')); o_,n_,_=J['tracks']['altft'][:3]; alt=np.frombuffer(open('/root/vt/para/dat/anim.bin','rb').read(),np.float32,n_,o_)
    if part=='ski':
        J=json.load(open(FD+'ski/dat/anim.json')); o_,n_,_=J['tracks']['gap'][:3]; gap=np.frombuffer(open(FD+'ski/dat/anim.bin','rb').read(),np.float32,n_,o_)
    def lab(f,t,t0,t1,txt,col=None,x=110,y=950):
        e=ez((t-t0)/.22); sz=104 if len(txt)<=14 else 88; dx=int(round((1-e)*-60)); a=e*(1-ez((t-t1+.12)/.12)) if t>t1-.12 else e; a=round(a*8)/8
        if a<=0: return
        c=RED if col=='red' else WHT
        def dr(d): w=d.textlength(txt,font=FT(sz)); d.rounded_rectangle([x+dx,y-sz*.98,x+dx+16,y+sz*.12],5,fill=(RED if col=='red' else YEL)[:3]+(int(255*a),)); d.text((x+dx+44,y),txt,font=FT(sz),fill=c[:3]+(int(255*a),),anchor='ls',stroke_width=9,stroke_fill=INK[:3]+(int(255*a),))
        l=layer(W,H,('lab',txt,dx,a),dr); l and comp(f,l)
    def box(f,v,sub,red):
        def dr(d): w=max(d.textlength(v,font=FT(84)),260); d.rounded_rectangle([1810-w-60,70,1810,250],26,fill=(18,12,10,215)); d.text((1810-30-w/2,150),v,font=FT(84),fill=RED if red else WHT,anchor='mm'); d.text((1810-30-w/2,218),sub,font=FT(34),fill=YEL,anchor='mm')
        comp(f,layer(W,H,('box',v,red),dr))
    CH=dict(ski=('1','THE SKI LIFT'),coaster=('2','THE ROLLER COASTER'),para=('3','THE PARACHUTE'))
    def over(f,t,s,u):
        if part=='title':
            g=cv2.GaussianBlur(f,(0,0),5); f=(g*(.42)).astype(np.uint8); z=1+.05*(t/2.4); q=round(z*100)
            def dr(d): d.text((960,500),'WHAT IF IT BREAKS?',font=FT(150*q/100),fill=WHT,anchor='mm',stroke_width=10,stroke_fill=INK); d.rounded_rectangle([960-330,608,960+330,622],7,fill=YEL); d.text((960,700),'3 WAYS TO FALL',font=FT(88*q/100),fill=YEL,anchor='mm',stroke_width=8,stroke_fill=INK)
            comp(f,layer(W,H,('title',q),dr)); return f
        for l in LABS:
            if l[0]<=t<l[1]: lab(f,t,*l)
        if part in CH and t<3.4:
            n,nm=CH[part]; a=round(ez(t/.25)*(1-ez((t-3.1)/.3))*8)/8; A=int(255*a)
            def dr(d): d.rounded_rectangle([90,64,214,188],22,fill=(255,222,60,A)); d.text((152,128),n,font=FT(96),fill=(18,12,10,A),anchor='mm'); d.text((244,150),nm,font=FT(76),fill=(255,255,255,A),anchor='ls',stroke_width=8,stroke_fill=(18,12,10,A))
            l=layer(W,H,('ch',n,a),dr); l and comp(f,l)
        if part=='para' and any(a<=t<b for a,b in((2.45,11.1),(25.4,35.0),(39.5,42.05))): v=round(alt[min(len(alt)-1,int(t*30))]/10)*10; box(f,f'{v:,.0f}','FEET UP',v<1000)
        if part=='ski' and 34.6<=t<38.5: v=gap[int(t*30)]; box(f,f'{v:.0f}','FEET DOWN',v>6)
        if part=='link1':
            if .5<=t<2.95:
                k=sum(t>=q for q in(1.95,2.15,2.38)); on=sum(t>=q for q in(.55,.75,.95,1.15))
                def dr(d):
                    for i in range(on):
                        x=960-4*210/2+i*210+15; d.rounded_rectangle([x,800,x+180,980],28,fill=(18,12,10,225),outline=RED if i<k else (YEL if k<3 or i<3 else (70,220,110,255)),width=10)
                        if i<k: d.line([x+50,850,x+130,930],fill=RED,width=22); d.line([x+130,850,x+50,930],fill=RED,width=22)
                        elif k==3: d.line([x+42,893,x+80,930,x+140,852],fill=(70,220,110,255),width=22,joint='curve')
                comp(f,layer(W,H,('four',on,k),dr)) if on else 0
            if t>=5.6: lab(f,t,5.6,9,'STUCK FOR HOURS','red')
        if part=='link2':
            if .95<t<2.2: lab(f,t,.95,2.25,'HELP CAN REACH YOU')
            if 2.9<t<4.1: lab(f,t,2.9,4.15,"NOBODY'S COMING",'red')
            if t>=4.2: lab(f,t,4.2,9,'17 SECONDS','red')
        if part=='end':
            def big(a,b_,v,sub):
                if a<=t<b_:
                    e=round(ez((t-a)/.25)*10)/10
                    def dr(d): d.text((960,880),v,font=FT(60+110*e),fill=YEL,anchor='mm',stroke_width=11,stroke_fill=INK); d.text((960,1000),sub,font=FT(56),fill=WHT,anchor='mm',stroke_width=7,stroke_fill=INK)
                    comp(f,layer(W,H,('big',v,e),dr))
            big(4.3,5.9,'1 IN 15 MILLION','BADLY HURT ON A PARK RIDE'); big(7.7,9.75,'1 IN 700 JUMPS','NEEDS THE SPARE')
            if 10.7<=t<11.25: lab(f,t,10.7,11.3,'THEY WALK AWAY')
            if 13.6<=t<14.7: lab(f,t,13.55,14.75,'SOMEBODY BUILT A BACKUP')
            if s=='split':
                def dr(d):
                    for i,n in enumerate(('SKI LIFT','COASTER','PARACHUTE')): d.text((320+640*i,150),str(i+1),font=FT(150),fill=YEL,anchor='mm',stroke_width=11,stroke_fill=INK); d.text((320+640*i,262),n,font=FT(62),fill=WHT,anchor='mm',stroke_width=8,stroke_fill=INK)
                    if t>14: d.rounded_rectangle([210,880,1710,1010],34,fill=(18,12,10,228)); d.text((960,946),'WHICH ONE WOULD YOU NEVER GET ON?',font=FT(68),fill=WHT,anchor='mm')
                comp(f,layer(W,H,('split',t>14),dr))
        return f
    fr=lambda t:over(*(lambda p:(p[0],t,p[1],p[2]))(pic(t))); out=FD+f'parts/w_{part}.mp4'
# ---------------------------------------------------------------- tall: a Short = its story + the tease
else:
    W,H=1080,1920; st=part; tz='tease_'+st; P='/root/vt/para/' if st=='para' else FD+st+'/'; T0,T1=json.load(open(P+'times.json')),json.load(open(FD+tz+'/times.json')); o=T0['total']; sh=lambda q:[[a+o,b+o] for a,b in q]
    TM=dict(total=o+T1['total'],starts=T0['starts']+[a+o for a in T1['starts']],durs=T0['durs']+T1['durs'],voice=[list(v) for v in T0['voice']]+sh(T1['voice']),words=T0['words']+[sh(w) for w in T1['words']]); LN=json.load(open(P+'lines.json'))+json.load(open(FD+tz+'/lines.json')); TOT=TM['total']; NF=int(round(TOT*30)); os.makedirs(FD+'w',exist_ok=True); w=FD+'w/'+st
    cfg=dict(hook=LB.HOOK[st][0],hookEnd=False,subButton=False,labels=[],layout=dict(hookY=330,hookSize=128 if len(LB.HOOK[st][0])<11 else 112,labelY=480 if st=='para' else 330,labelScale=.86,labelYAt=[[13.0,24.0,292]] if st=='para' else []),cap=dict(size=90,y=1290,x=500,maxW=860,stroke=11,case='upper',hot=LB.HOT[st]+['full','episode,','knot.','down.','backward,'],yAt=[[3.3,5.35,1075],[7.3,9.4,1075],[30.4,35.95,1075],[40.8,45.3,1075],[57.2,60.88,1075]] if st=='coaster' else []))
    if st=='para': J=json.load(open(P+'dat/anim.json')); o_,n_,_=J['tracks']['altft'][:3]; alt=np.frombuffer(open(P+'dat/anim.bin','rb').read(),np.float32,n_,o_); cfg['readout']=dict(keys=[[round(i/30,3),float(round(alt[i]/10)*10)] for i in range(0,len(alt),3)],fmt='{:,.0f} FT',redbelow=1000,x=540,y=345,size=84,show=[[2.45,11.1],[25.4,35.0],[39.5,42.05]])
    if st=='ski': J=json.load(open(P+'dat/anim.json')); o_,n_,_=J['tracks']['gap'][:3]; g_=np.frombuffer(open(P+'dat/anim.bin','rb').read(),np.float32,n_,o_); cfg['readouts']=[dict(keys=[[round(i/30,3),float(round(g_[i]))] for i in range(0,len(g_),2)],fmt='{:.0f} FT DOWN',red=6.5,x=x_,y=y_,size=70,show=[w_]) for x_,y_,w_ in((540,475,[35.1,36.3]),(330,1150,[36.3,38.5]))]
    json.dump(TM,open(w+'_t.json','w')); json.dump(LN,open(w+'_l.json','w')); json.dump(cfg,open(w+'_c.json','w')); sys.path.insert(0,'/home/claude/claudes-choice/studio/samples'); av=sys.argv; sys.argv=['x','x',w+'_t.json',w+'_l.json','--cfg',w+'_c.json']; import qs_finish as Q   # (it reads sys.argv again later, so leave it)
    Q.B=list(Q.B); Q.DUR=list(Q.DUR); Q.B[1]=LB.HOOK[st][1]
    for l in LB.L[st]+[(o+.25,TOT,'FULL EPISODE')]: Q.B.append(l[0]); Q.DUR.append(l[1]-l[0]); Q.LABELS.append((len(Q.B)-1,0,1,*l[2:]))
    E=[(st,0.,o)]+cuts(tz); S={k:Src(k,'tall') for k in {e[0] for e in E}}
    def pic(t):
        a=0.
        for s,t0,d in E:
            if t<a+d-1e-6 or (s,t0,d)==E[-1]: break
            a+=d
        return S[s].get(int(round((t0+t-a)*30)))[...,::-1]
    fr=lambda t:Q.overlay(pic(t),t); out=FD+f'parts/t_{part}.mp4'
os.makedirs(FD+'parts',exist_ok=True)
if still: 
    for i,t in enumerate(still): cv2.imwrite(FD+f'w/{mode}_{part}_{i}.jpg',np.ascontiguousarray(fr(round(t*30)/30))[...,::-1])
else:
    mix=None
    if mode=='tall':
        a,sr=sf.read('/root/vt/para/mix2.wav' if part=='para' else P+'mix.wav',always_2d=True); b_,_=sf.read(FD+f'tease_{part}/mix.wav',always_2d=True); n0=int(round(o*sr)); a=a[:n0]; a=np.pad(a,((0,n0-len(a)),(0,0))); mix=w+'_mix.wav'; sf.write(mix,np.concatenate([a,b_]),sr,subtype='PCM_16')
    e=enc(out[:-4]+'.tmp.mp4',W,H,mix)
    for i in range(NF): e.stdin.write(np.ascontiguousarray(fr(i/30)).tobytes())
    e.stdin.close(); e.wait(); assert e.returncode==0; os.rename(out[:-4]+'.tmp.mp4',out); print('done',out,NF)
