import sys; sys.path.insert(0,'/root/vt/doc7/tools'); from script_s import S as SC
exec(open('/root/vt/gem/flow.py').read())
import librosa,subprocess,pyloudnorm as pyln
from scipy import signal as sg
from richv import rich
R='/root/vt/doc7/'; st=k.get_voice_style('am_onyx')*.80+k.get_voice_style('am_fenrir')*.20
say.update(json.load(open(R+'tools/say.json'))); OUT=R+'voS/'; START=.10
if len(sys.argv)>1:
    for w in ('Nugent','Pierman','Holcomb','Ruppelt','Samford','Keyhoe','Cocklin','Barnes','radars','B twenty five','F ninety four','Delaware','newsreel','Casey'): print(w,ph(w))
    sys.exit()
SPD=float(os.environ.get('SPD','.97')); IX=int(os.environ.get('IX','240')); st=np.repeat(st[IX:IX+1],st.shape[0],0)     # one steady style for every take, so pace and tone do not jump between them
say['dc']='dˌiːsˈiː'
def block(t,sp):            # one model pass, its own pauses kept. only pauses longer than .52 s are trimmed, nothing is added
    y,n=read(t,sp); g=gaps(y,mn=.14); head=g[0][0]+g[0][1] if g[0][0]<.05 else 0; tail=g[-1][0] if g[-1][0]+g[-1][1]>len(y)/SR-.05 else len(y)/SR; out=[];p=int(max(0,head-.04)*SR)
    for a,b in g:
        if a>head+.1 and a<tail-.1 and b>.52: c=(b-.52)/2; m=a+b/2; out.append(y[p:int((m-c)*SR)]); p=int((m+c)*SR)
    out.append(y[p:int((tail+.09)*SR)]); z=np.concatenate(out).astype(float); f=int(.012*SR); z[:f]*=np.linspace(0,1,f); z[-f*3:]*=np.linspace(1,0,f*3); return z,n
t=START; ST={}; B={}; F=[]; TK=[]; cur=[]
for s in SC:
    if s[0][0]=='@': d=s[2]-s[1]; F.append((s[0],round(t,3),round(t+d,3),s[1],s[2])); ST[s[0]]=(round(t,3),round(t+d,3)); t+=d+s[4]; continue
    cur.append(s)
    if s[3] is None: continue
    ids='+'.join(x[0] for x in cur); tx=' '.join(x[1] for x in cur); c=OUT+f'k_{ids}.npy'; key=tx+str(SPD)+str(IX); kf=OUT+f'k_{ids}.txt'
    if os.path.exists(c) and open(kf).read()==key: b=np.load(c); n=len(k.tokenizer.tokenize(ph(tx)))
    else: b,n=block(tx,SPD); np.save(c,b); open(kf,'w').write(key)
    B[ids]=(t,b); TK.append((ids,tx,t,t+len(b)/SR,[(x[0],len(x[1].split())) for x in cur])); print(ids,n,'tok',round(len(b)/SR,2),'s',round(n/(len(b)/SR),1),'tok/s',flush=True); t+=len(b)/SR+s[3]; cur=[]
TOTAL=round(t*30)/30; y=np.zeros(int(TOTAL*SR)+1)
for i,(t0,b) in B.items(): a=int(t0*SR); y[a:a+len(b)]+=b
print('TOTAL',TOTAL,int(TOTAL//60),round(TOTAL%60,1))
z=librosa.resample(rich(y),orig_sr=48000,target_sr=44100); s=44100; z*=10**((-18-pyln.Meter(s).integrated_loudness(z))/20); sf.write(OUT+'pre.wav',z,s)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',OUT+'pre.wav','-af','alimiter=limit=0.5:attack=4:release=70:level=false','-c:a','pcm_s24le',OUT+'narration.wav'],check=True); z,s=sf.read(OUT+'narration.wav')
from pocketsphinx import Decoder,get_model_path
mp=get_model_path(); dec=Decoder(hmm=os.path.join(mp,'en-us','en-us'),dict=os.path.join(mp,'en-us','cmudict-en-us.dict'),lm=None,loglevel='FATAL')
for w,p in (('nugent','N UW JH AH N T'),('pierman','P IH R M AH N'),('holcomb','HH OW L K AH M'),('ruppelt','R AH P AH L T'),('samford','S AE M F ER D'),('keyhoe','K IY HH OW'),('cocklin','K AA K L IH N'),("could've",'K UH D AH V'),("aren't",'AA R N T'),('radars','R EY D AA R Z'),('newsreel','N UW Z R IY L'),('overtaking','OW V ER T EY K IH NG'),('outrun','AW T R AH N'),('dc','D IY S IY'),('granddaddy','G R AE N D AE D IY'),('ufo','Y UW EH F OW'),("nothing's",'N AH TH IH NG Z'),("somebody's",'S AH M B AH D IY Z')): dec.add_word(w+('' if dec.lookup_word(w) is None else '(9)'),p,True)
W=[]
for ids,tx,a,b,parts in TK:
    ws=[re.sub(r"[^a-z']",'',w.lower()) for w in tx.split()]; miss=[w for w in ws if dec.lookup_word(w) is None]; assert not miss,miss
    lo,hi=max(0,a-.12),min(TOTAL,b+.12); dec.set_align_text(' '.join(ws)); q=librosa.resample(z[int(lo*s):int(hi*s)],orig_sr=s,target_sr=16000); dec.start_utt(); dec.process_raw((np.clip(q,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); dec.end_utt()
    r=[(x.word,lo+x.start_frame/100,lo+(x.end_frame+1)/100) for x in dec.seg() if not x.word.startswith('<') and x.word!='(NULL)']; assert len(r)==len(ws),(ids,len(r),len(ws)); j=0; tw=tx.split()
    for i,n in parts:
        W+=[(o,round(u,2),round(v,2),i) for o,(_,u,v) in zip(tw[j:j+n],r[j:j+n])]; ST[i]=(round(a if j==0 else r[j][1]-.04,3),round(b if j+n==len(tw) else r[j+n-1][2],3)); j+=n
json.dump(dict(words=W,total=TOTAL,starts=ST,film=F),open(OUT+'words.json','w')); print('ok')
