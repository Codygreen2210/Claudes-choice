import sys; sys.path.insert(0,'/root/vt/doc6/tools'); from script import S as SC
src=open('/root/vt/gem/build_vo.py').read(); exec(open('/root/vt/gem/flow.py').read())
st=k.get_voice_style('am_onyx')*.80+k.get_voice_style('am_fenrir')*.20
import librosa,subprocess,pyloudnorm as pyln
from scipy import signal as sg
say.update(json.load(open('/root/vt/doc6/tools/say.json')))
OUT='/root/vt/doc6/vo/'; START=.75
if len(sys.argv)>1 and sys.argv[1]=='ph':
    for w in ('Scarberry','Mallette','Halstead','Millard','Keel','Mothman','Marcella','Newell','T.N.T.','T.V.','Prophecies','Partridge','sandhill','Chevy','heron'): print(w,ph(w))
    sys.exit()
def block(t,sp):
    y,n=read(t,sp); g=gaps(y,mn=.14); head=g[0][0]+g[0][1] if g[0][0]<.05 else 0; tail=g[-1][0] if g[-1][0]+g[-1][1]>len(y)/SR-.05 else len(y)/SR
    out=[];p=int(max(0,head-.04)*SR)
    for a,b in g:                      # a touch more air at the sentence ends
        if a>head+.1 and a<tail-.1 and b>.26: m=int((a+b/2)*SR); out+=[y[p:m],np.zeros(int(.13*SR))]; p=m
    out.append(y[p:int((tail+.09)*SR)]); z=np.concatenate(out).astype(float); f=int(.012*SR); z[:f]*=np.linspace(0,1,f); z[-f*3:]*=np.linspace(1,0,f*3); return z,n
B=[]
for i,t,s,g in SC: b,n=block(t,s*0.94); B.append(b); print(i,n,round(len(b)/SR,2),flush=True)
t=START; ST=[]
for (i,_,_,g),b in zip(SC,B): ST.append(t); t+=len(b)/SR+g
TOTAL=round(t*30)/30; y=np.zeros(int(TOTAL*SR)+1)
for s0,b in zip(ST,B): i=int(s0*SR); y[i:i+len(b)]+=b
print('TOTAL',TOTAL)
from richv import rich
z=librosa.resample(rich(y),orig_sr=48000,target_sr=44100); s=44100; z*=10**((-18-pyln.Meter(s).integrated_loudness(z))/20); sf.write(OUT+'pre.wav',z,s); print('crest in',round(20*np.log10(np.abs(z).max())+18,1))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',OUT+'pre.wav','-af','alimiter=limit=0.5:attack=4:release=70:level=false','-c:a','pcm_s24le',OUT+'narration.wav'],check=True); z,s=sf.read(OUT+'narration.wav')
from pocketsphinx import Decoder,get_model_path
mp=get_model_path(); dec=Decoder(hmm=os.path.join(mp,'en-us','en-us'),dict=os.path.join(mp,'en-us','cmudict-en-us.dict'),lm=None,loglevel='FATAL')
for w,p in (('scarberry','S K AA R B EH R IY'),('mallette','M AH L EH T'),('halstead','HH AE L S T EH D'),('millard','M IH L ER D'),('keel','K IY L'),('mothman','M AO TH M AE N'),('marcella','M AA R S EH L AH'),('newell','N UW AH L'),('tnt','T IY EH N T IY'),('tv','T IY V IY'),('prophecies','P R AA F AH S IY Z'),('partridge','P AA R T R IH JH'),('sandhill','S AE N D HH IH L'),('chevy','SH EH V IY'),("roger's",'R AA JH ER Z'),("animal's",'AE N AH M AH L Z'),("everybody's",'EH V R IY B AA D IY Z'),('howling','HH AW L IH NG'),('would\'ve','W UH D AH V'),('barred','B AA R D'),('headlights','HH EH D L AY T S'),("town's",'T AW N Z')):
    dec.add_word(w+('' if dec.lookup_word(w) is None else '(9)'),p,True)
W=[]
for (id_,t,_,_),s0,b in zip(SC,ST,B):
    ws=[re.sub(r"[^a-z']",'',w.lower()) for w in t.split()]; miss=[w for w in ws if dec.lookup_word(w) is None]; assert not miss,miss
    lo,hi=max(0,s0-.12),min(TOTAL,s0+len(b)/SR+.12); dec.set_align_text(' '.join(ws)); q=librosa.resample(z[int(lo*s):int(hi*s)],orig_sr=s,target_sr=16000); dec.start_utt(); dec.process_raw((np.clip(q,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); dec.end_utt()
    r=[(x.word,lo+x.start_frame/100,lo+(x.end_frame+1)/100) for x in dec.seg() if not x.word.startswith('<') and x.word!='(NULL)']; assert len(r)==len(ws),(id_,len(r),len(ws)); W+=[(o,round(u,2),round(v,2),id_) for o,(_,u,v) in zip(t.split(),r)]
json.dump(dict(words=W,total=TOTAL,starts={i[0]:(round(s,3),round(s+len(b)/SR,3)) for i,s,b in zip(SC,ST,B)}),open(OUT+'words.json','w')); print('ok')
