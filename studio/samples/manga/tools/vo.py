# narration for the manga Short: 4 one-pass reads with silent gaps left for the roar and the strike
src=open('/root/vt/gem/build_vo.py').read(); exec(open('/root/vt/gem/flow.py').read())
import librosa,subprocess,pyloudnorm as pyln
from scipy import signal as sg
exec(src[src.index('def block'):src.index('a=block(A')])
R=[("They say no knight has ever come home with this treasure. He went anyway. And deep inside the mountain, there it was, one chest, on top of a hill of swords. Then the dark opened its eye.",1.06,[0.05,0.05,0.16]),
("It hit first, with fire hot enough to melt steel, so he ran straight through it. He swung with everything he had, and the dragon bit his sword in half. One swipe sent him into the wall.",1.12,[0.1,0.12]),
("Now he had half a sword, and one jump left.",1.0,[]),
("The dragon fell, and the treasure was finally his. He opened the chest, and found... a note.",1.02,[0.15]),
("I O U, one treasure. Signed, the last knight.",.95,[]),
("No wonder the dragon was so mad.",1.0,[]),
("So now, they're both looking for him.",1.02,[])]
GAP=[2.3,0.75,2.7,0.95,0.7,0.55]; TAIL=1.0
B=[]
for t,s,a in R:
    if a: B.append(block(t,s,a))
    else:
        y,_=read(t,s); g=gaps(y,mn=.05); p=int((g[0][1]-.04)*SR) if g[0][0]<.02 else 0; e=int((g[-1][0]+.09)*SR) if g[-1][0]>len(y)/SR*.8 else len(y); B.append(y[p:e].astype(float))
t=.12; S=[]
for i,b in enumerate(B): S.append(t); t+=len(b)/SR+(GAP[i] if i<len(GAP) else TAIL)
TOTAL=round(t*30)/30; y=np.zeros(int(TOTAL*SR)+1)
for s0,b in zip(S,B):
    i=int(s0*SR); y[i:i+len(b)]+=b
print('starts',[(round(s,2),round(s+len(b)/SR,2)) for s,b in zip(S,B)],'total',TOTAL)
tone=src[src.index('ltas=lambda'):src.index('# word timings')].replace('/root/vt/gem/vo3','/root/vt/manga/vo').replace('np.r_[a,b]','np.concatenate(B)'); exec(tone)
from pocketsphinx import Decoder,get_model_path
mp=get_model_path(); dec=Decoder(hmm=os.path.join(mp,'en-us','en-us'),dict=os.path.join(mp,'en-us','cmudict-en-us.dict'),lm=None,loglevel='FATAL')
W=[]
for (t,_,_),s0,b in zip(R,S,B):
    ws=[re.sub(r"[^a-z']",'',w.lower()) for w in t.split()]; lo,hi=max(0,s0-.12),min(TOTAL,s0+len(b)/SR+.12); dec.set_align_text(' '.join(ws)); q=librosa.resample(z[int(lo*s):int(hi*s)],orig_sr=s,target_sr=16000); dec.start_utt(); dec.process_raw((np.clip(q,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); dec.end_utt()
    r=[(x.word,lo+x.start_frame/100,lo+(x.end_frame+1)/100) for x in dec.seg() if not x.word.startswith('<') and x.word!='(NULL)']; assert len(r)==len(ws),(r,ws); W+=[(o,round(u,2),round(v,2)) for o,(_,u,v) in zip(t.split(),r)]
json.dump(dict(words=W,total=TOTAL,starts=S),open('/root/vt/manga/vo/words.json','w')); print(' '.join(f'{o}@{u:.2f}' for o,u,v in W))
