# farm clips + sound -> finished parts.   python3 show.py wide PART | tall STORY [--still t,t,..]      (then: python3 show.py join)
import sys,os,json,glob,math,subprocess,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from edl import cuts,TT,SPLIT; import labels as LB; import soundfile as sf
FD='/root/vt/ep3/'; mode=sys.argv[1]; part=sys.argv[2] if len(sys.argv)>2 else ''; still=[float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')] if '--still' in sys.argv else None
DIR={('tire','wide'):[('tire',0)],('gas','wide'):[('gas',0)],('train','wide'):[('train',0)],('tire','tall'):[('tiret',0)],('gas','tall'):[('gast',655)],('train','tall'):[('traint',546),('traintx',1400)]}
PATCH={('gas','wide'):[('gasp0',0,270),('gasp7',1176,148),('gasp9',1427,163)]}      # shots drawn again after a fix
class Src:
    def __init__(s,story,shape,dirs=None):
        s.pt=[] if dirs else [((o,o+n),Src(story,shape,[(d,o)])) for d,o,n in PATCH.get((story,shape),[])]; q=sorted((int(p[-9:-4])+o,p) for d,o in (dirs or DIR[story,shape]) for p in glob.glob(f'{FD}farm-{d}/clip_*.mp4')); s.st=[x[0] for x in q]; s.L=[x[1] for x in q]; s.c=None; s.j=-1; s.at=-1; c=cv2.VideoCapture(s.L[-1]); s.N=s.st[-1]+int(c.get(7))
    def get(s,k):
        k=min(max(s.st[0],k),s.N-1)
        for (a,b),q in s.pt:
            if a<=k<b: return q.get(k)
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
def subbtn(f,u,cx,cy,k=1.):
    if u<=.02: return f
    H,W=f.shape[:2]; e=round(ez(u/.25)*10)/10; TP=.95; dn=.93 if TP<=u<TP+.12 else 1.; done=u>=TP+.06; pu=round(max(0,min(1,(u-.35)/.6))*12)/12; lv=round(max(0,min(1,(u-TP-.25)/.35))*8)/8; wv=round(math.sin(max(0,u-TP)*22)*math.exp(-max(0,u-TP)*3)*6)/6 if done else 0; key=('sub',W,e,dn,done,pu,lv,wv)
    if key not in C_:
        q=2; im=Image.new('RGBA',(W*q,H*q) if W<1200 else (W*q,H*q),(0,0,0,0)); d=ImageDraw.Draw(im); K=k*e*dn; w,h=300*K,68*K; b=lambda *a:[v*q for v in a]; R=lambda m:b(cx-w-m,cy-h-m,cx+w+m,cy+h+m)
        d.rounded_rectangle(R(10*K),(h+10*K)*q,fill=INK); d.rounded_rectangle(R(0),h*q,fill=(70,74,80,255) if done else (222,22,24,255)); d.text(b(cx-58*K,cy+1),'SUBSCRIBED' if done else 'SUBSCRIBE',font=FT((62 if done else 68)*K*q),fill=WHT,anchor='mm')
        bx_,by=cx+w-62*K,cy; a=wv*.22; rot=lambda x,y:((bx_+(x*math.cos(a)-y*math.sin(a))*K)*q,(by+(x*math.sin(a)+y*math.cos(a))*K)*q)      # a bell
        d.polygon([rot(x,y) for x,y in[(-7,-34),(7,-34),(20,-22),(24,4),(34,18),(-34,18),(-24,4),(-20,-22)]],fill=YEL); x_,y_=rot(0,25); r=8*K*q; d.ellipse([x_-r,y_-r,x_+r,y_+r],fill=YEL)
        if pu>0 and lv<1:                                      # a pointer arrow comes up, taps, goes away
            x0,y0=cx-40*K+(1-pu)*150*k+lv*120*k,cy+16*K+(1-pu)*170*k+lv*160*k; s_=1.35*k*(.9 if dn<1 else 1); P=[(0,0),(0,92),(22,72),(38,106),(56,98),(41,65),(70,62)]; pp=[((x0+x*s_)*q,(y0+y*s_)*q) for x,y in P]; d.line(pp+[pp[0],pp[1]],fill=INK,width=int(16*k*q),joint='curve'); d.polygon(pp,fill=WHT)
        im=im.resize((W,H),Image.LANCZOS); a_=np.asarray(im).astype(np.float32); r=np.where(a_[...,3].max(1)>0)[0]; c=np.where(a_[...,3].max(0)>0)[0]
        if len(C_)>50: C_.clear()
        if not len(r): return f
        y0,y1,x0,x1=r[0],r[-1]+1,c[0],c[-1]+1; b_=a_[y0:y1,x0:x1]; al=b_[...,3:]/255; C_[key]=(y0,y1,x0,x1,b_[...,:3]*al,1-al)
    comp(f,C_[key]); return f
# ---------------------------------------------------------------- wide: the episode
if mode=='wide':
    W,H=1920,1080; TOT=TT(part); NF=int(round(TOT*30)); E=cuts(part); S={k:Src(k,'wide') for k in {e[0] for e in E if e[0]!='split'}}; ST={}
    if any(e[0]=='split' for e in E): ST={k:Src(k,'wide') for k in('tire','gas','train')}
    def text(d,x,y,t,size,fill=WHT,anchor='ls',st=8): d.text((x,y),t,font=FT(size),fill=fill,anchor=anchor,stroke_width=st,stroke_fill=INK)
    def pic(t):
        a=0.
        for s,t0,d in E:
            if t<a+d-1e-6 or (s,t0,d)==E[-1]: break
            a+=d
        u=t0+t-a
        if s!='split': return S[s].get(int(round(u*30)))[...,::-1].copy(),s,u
        o=np.zeros((H,W,3),np.uint8)
        for i,k in enumerate(('tire','gas','train')): t1,cx=SPLIT[k]; g=ST[k].get(int(round((t1+u-t0)*30))); x=int(min(1280,max(0,cx*1920-320))); o[:,i*640:i*640+640]=g[:,x:x+640,::-1]
        o[:,636:644]=o[:,1276:1284]=(255,222,60); return o,s,u
    LABS=LB.L.get(part,[]); alt=None
    def lab(f,t,t0,t1,txt,col=None,x=110,y=950):
        e=ez((t-t0)/.22); sz=104 if len(txt)<=14 else 88; dx=int(round((1-e)*-60)); a=e*(1-ez((t-t1+.12)/.12)) if t>t1-.12 else e; a=round(a*8)/8
        if a<=0: return
        c=RED if col=='red' else WHT
        def dr(d):
            if col=='red': w=d.textlength(txt,font=FT(sz)); d.rounded_rectangle([x+dx-6,y-sz*1.02,x+dx+w+58,y+sz*.24],18,fill=(206,22,18,int(238*a)),outline=(18,12,10,int(255*a)),width=5); d.text((x+dx+26,y),txt,font=FT(sz),fill=(255,255,255,int(255*a)),anchor='ls',stroke_width=4,stroke_fill=INK[:3]+(int(255*a),)); return
            w=d.textlength(txt,font=FT(sz)); d.rounded_rectangle([x+dx,y-sz*.98,x+dx+16,y+sz*.12],5,fill=(RED if col=='red' else YEL)[:3]+(int(255*a),)); d.text((x+dx+44,y),txt,font=FT(sz),fill=c[:3]+(int(255*a),),anchor='ls',stroke_width=9,stroke_fill=INK[:3]+(int(255*a),))
        l=layer(W,H,('lab',txt,dx,a),dr); l and comp(f,l)
    def box(f,v,sub,red):
        def dr(d): w=max(d.textlength(v,font=FT(84)),260); d.rounded_rectangle([1810-w-60,70,1810,250],26,fill=(18,12,10,215)); d.text((1810-30-w/2,150),v,font=FT(84),fill=RED if red else WHT,anchor='mm'); d.text((1810-30-w/2,218),sub,font=FT(34),fill=YEL,anchor='mm')
        comp(f,layer(W,H,('box',v,red),dr))
    CH=dict(tire=('1','THE BLOWOUT'),gas=('2','GAS IN THE KITCHEN'),train=('3','THE TRAIN TRACKS')); SKIP=json.load(open(FD+'skip.json')) if os.path.exists(FD+'skip.json') else '1:12'
    def over(f,t,s,u):
        if part=='title':
            g=cv2.GaussianBlur(f,(0,0),5); f=(g*(.42)).astype(np.uint8); z=1+.05*(t/2.4); q=round(z*100)
            def dr(d): d.text((960,500),'WHAT IF IT BREAKS?',font=FT(150*q/100),fill=WHT,anchor='mm',stroke_width=10,stroke_fill=INK); d.rounded_rectangle([960-330,608,960+330,622],7,fill=YEL); d.text((960,700),'BLOWOUT  •  GAS LEAK  •  TRAIN TRACKS',font=FT(60*q/100),fill=YEL,anchor='mm',stroke_width=8,stroke_fill=INK)
            comp(f,layer(W,H,('title',q),dr)); return f
        for l in LABS:
            if l[0]<=t<l[1]: lab(f,t,*l)
        if part in CH and t<3.4:
            n,nm=CH[part]; a=round(ez(t/.25)*(1-ez((t-3.1)/.3))*8)/8; A=int(255*a)
            def dr(d): d.rounded_rectangle([90,64,214,188],22,fill=(255,222,60,A)); d.text((152,128),n,font=FT(96),fill=(18,12,10,A),anchor='mm'); d.text((244,150),nm,font=FT(76),fill=(255,255,255,A),anchor='ls',stroke_width=8,stroke_fill=(18,12,10,A))
            l=layer(W,H,('ch',n,a),dr); l and comp(f,l)
        if part=='tire' and .5<=t<10.4:       # for people who already watched this story as a Short
            a=round(ez((t-.5)/.25)*(1-ez((t-10.1)/.3))*8)/8; A=int(255*a)
            def dr(d): d.rounded_rectangle([1286,60,1834,236],30,fill=(18,12,10,int(225*a)),outline=(255,222,60,A),width=7); d.text((1560,110),'SAW THE SHORT?',font=FT(44),fill=(255,255,255,A),anchor='mm'); d.text((1560,180),'SKIP TO '+SKIP,font=FT(70),fill=(255,222,60,A),anchor='mm')
            l=layer(W,H,('skip',a),dr); l and comp(f,l)
        if part=='end':
            if s=='split':
                def dr(d):
                    for i,n in enumerate(('BLOWOUT','GAS LEAK','TRAIN TRACKS')): d.text((320+640*i,150),str(i+1),font=FT(150),fill=YEL,anchor='mm',stroke_width=11,stroke_fill=INK); d.text((320+640*i,262),n,font=FT(56),fill=WHT,anchor='mm',stroke_width=8,stroke_fill=INK)
                comp(f,layer(W,H,('split',),dr))
                subbtn(f,t-9.30,960,900,1.25)
        return f
    fr=lambda t:over(*(lambda p:(p[0],t,p[1],p[2]))(pic(t))); out=FD+f'parts/w_{part}.mp4'
# ---------------------------------------------------------------- tall: a Short = its story + the tease
else:
    W,H=1080,1920; st=part; tz='tease'; P=FD+st+'/'; T0,T1=json.load(open(P+'times.json')),json.load(open(FD+tz+'/times.json')); o=T0['total']; sh=lambda q:[[a+o,b+o] for a,b in q]
    TM=dict(total=o+T1['total'],starts=T0['starts']+[a+o for a in T1['starts']],durs=T0['durs']+T1['durs'],voice=[list(v) for v in T0['voice']]+sh(T1['voice']),words=T0['words']+[sh(w) for w in T1['words']]); LN=json.load(open(P+'lines.json'))+json.load(open(FD+tz+'/lines.json')); TOT=TM['total']; NF=int(round(TOT*30)); os.makedirs(FD+'w',exist_ok=True); w=FD+'w/'+st
    cfg=dict(hook=LB.HOOK[st][0],hookEnd=False,subButton=False,labels=[],layout=dict(hookY=300,hookSize=128,labelY=300,labelScale=.86,labelYAt=[[51.8,54.27,1130]]),cap=dict(size=90,y=1330,x=500,maxW=860,stroke=11,case='upper',hot=LB.HOT[st],yAt=[[43.0,54.2,1500],[o+5.0,o+9.,1120]]))
    json.dump(TM,open(w+'_t.json','w')); json.dump(LN,open(w+'_l.json','w')); json.dump(cfg,open(w+'_c.json','w')); sys.path.insert(0,'/home/claude/claudes-choice/studio/samples'); av=sys.argv; sys.argv=['x','x',w+'_t.json',w+'_l.json','--cfg',w+'_c.json']; import qs_finish as Q   # (it reads sys.argv again later, so leave it)
    Q.B=list(Q.B); Q.DUR=list(Q.DUR); Q.B[1]=LB.HOOK[st][1]
    for l in [q for q in LB.L[st] if q[0]>LB.HOOK[st][1]]: Q.B.append(l[0]); Q.DUR.append(l[1]-l[0]); Q.LABELS.append((len(Q.B)-1,0,1,*l[2:]))
    E=[(st,0.,o)]+cuts(tz); S={k:Src(k,'tall') for k in {e[0] for e in E}}
    def pic(t):
        a=0.
        for s,t0,d in E:
            if t<a+d-1e-6 or (s,t0,d)==E[-1]: break
            a+=d
        return S[s].get(int(round((t0+t-a)*30)))[...,::-1]
    # the link to the full video: YouTube puts it at x 58-783, y 1808-1873 of the picture (measured on Cody's phone).  a frame around it, a tag and an arrow
    def link(f,t):
        u=t-o-.12
        if u<0: return f
        e=round(ez(u/.28)*10)/10; q=int(round(u*30))%15; w=.5-.5*math.cos(q/15*2*math.pi); k=2
        key=('link',e,q)
        if key not in C_:
            im=Image.new('RGBA',(W*k,620*k),(0,0,0,0)); d=ImageDraw.Draw(im); S_=lambda *a:[v*k for v in a]; oy=1300; g=4+7*w
            bx=lambda m:S_(32-m,1786-m-oy,812+m,1898+m-oy); gl=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(gl).rounded_rectangle(bx(4),66*k,outline=(255,200,20,int(150+90*w)),width=30*k); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(13*k)))
            d.rounded_rectangle(bx(8),68*k,outline=INK,width=int(30*k)); d.rounded_rectangle(bx(2),62*k,outline=YEL,width=int((14+4*w)*k))
            A_,B_=np.array([898.,1530.]),np.array([800.,1786.]); D=(B_-A_)/np.linalg.norm(B_-A_); N_=np.array([-D[1],D[0]]); B_=B_-D*20*w       # one bold arrow, tag -> link; it pokes at the link in time with the glow
            for g_,c in((11,INK),(0,RED)):
                L_=100; sh,hw=21+g_,60+g_*1.7; tp=B_+D*g_*1.9; nb=B_-D*(L_+g_*.9); pt=[A_+N_*sh,nb+N_*sh,nb+N_*hw,tp,nb-N_*hw,nb-N_*sh,A_-N_*sh]; d.polygon([(float(x)*k,(float(y)-oy)*k) for x,y in pt],fill=c)
            d.rounded_rectangle(S_(30,1428-oy,898,1560-oy),30*k,fill=YEL,outline=INK,width=8*k); d.text(S_(464,1494-oy),'SEE THE FULL VIDEO',font=FT(76*k),fill=INK,anchor='mm')
            a=np.asarray(im.resize((W,620),Image.LANCZOS)).astype(np.float32); al=a[...,3:]/255*e; C_[key]=(oy,1920,0,W,a[...,:3]*al,1-al)
        f=np.ascontiguousarray(f).copy(); comp(f,C_[key]); return f
    fr=lambda t:subbtn(link(Q.overlay(pic(t),t),t),t-o-6.0,470,1300,1.12); out=FD+f'parts/t_{part}.mp4'
os.makedirs(FD+'parts',exist_ok=True)
if still: 
    for i,t in enumerate(still): cv2.imwrite(FD+f'w/{mode}_{part}_{i}.jpg',np.ascontiguousarray(fr(round(t*30)/30))[...,::-1])
else:
    mix=None
    if mode=='tall':
        a,sr=sf.read(P+'mix.wav',always_2d=True); b_,_=sf.read(FD+'tease/mix.wav',always_2d=True); n0=int(round(o*sr)); a=a[:n0]; a=np.pad(a,((0,n0-len(a)),(0,0))); mix=w+'_mix.wav'; sf.write(mix,np.concatenate([a,b_]),sr,subtype='PCM_16')
    e=enc(out[:-4]+'.tmp.mp4',W,H,mix)
    for i in range(NF): e.stdin.write(np.ascontiguousarray(fr(i/30)).tobytes())
    e.stdin.close(); e.wait(); assert e.returncode==0; os.rename(out[:-4]+'.tmp.mp4',out); print('done',out,NF)
