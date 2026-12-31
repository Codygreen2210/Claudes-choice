# all the takes of the show's narration, one load:  ~/qwen/env/bin/python vq.py ROUNDS [part,part]   -> /root/vt/ep4/vo/PART/takeN.wav
import sys,json,os,time,soundfile as sf; sys.path.insert(0,'/home/claude/claudes-choice/studio/voice'); import qwen_read as q
S=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/script.json')); P=sys.argv[2].split(',') if len(sys.argv)>2 else ['ice','hitch','battery','open','end','tease','link1','link2']; m=q.load(os.path.expanduser('~/qwen/cv'))
A,B=(int(x) for x in sys.argv[1].split('-'))
for i in range(A,B+1):
    for p in P:
        d=f'/root/vt/ep4/vo/{p}'; os.makedirs(d,exist_ok=True); f=f'{d}/take{i}.wav'
        if os.path.exists(f): continue
        t=time.time(); y,sr=q.read(m,' '.join(S[p]['L']),S[p]['notes'],i); sf.write(f,y,sr); print(p,i,f'{len(y)/sr:.1f}s in {time.time()-t:.0f}s',flush=True)
