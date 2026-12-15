#!/bin/bash
# Kokoro one-take, then even each line to ~5.6 syllables/s and set the pauses between lines (relay_lines.py). Writes /root/vt/at/vo2 + times.json here.
set -e; here=$(cd "$(dirname "$0")" && pwd); root=$(git -C $here rev-parse --show-toplevel)
python3 $root/studio/voice/narrate_short.py /root/vt/v /root/vt/v/beer_ref.wav /root/vt/at/vo --lines $here/lines.json --one-take --speed 1.15 --gap 0.1 --max-pause 0.03 | tail -1
python3 - $here $root <<'P'
import json,re,subprocess,sys
here,root=sys.argv[1:3]
def syl(w):
    w=w.lower().strip('.,?!\''); v=re.findall(r'[aeiouy]+',w); n=len(v)
    if w.endswith('e') and n>1 and not w.endswith('le'): n-=1
    return max(1,n)
t=json.load(open('/root/vt/at/vo/times.json'));L=json.load(open(here+'/lines.json'))
gap={0:0.6,1:0.4,2:0.3,3:0.4,4:0.0,5:0.6,6:0.3,7:0.5,8:0.3,9:0.6,10:0.8,11:0.4,12:0.4,13:0.6,14:0.3,15:0.6}
v=[];s=0.5
for i,(a,b) in enumerate(t['voice']):
    d=b-a; v.append([s,s+d]); s=s+d+gap.get(i,0.22)
json.dump(dict(voice=v,starts=[x[0] for x in v],total=v[-1][1]+1.6,lead=0.5),open('/root/vt/at/old_gaps.json','w'))
args=[]
for i,(x,(a,b)) in enumerate(zip(L,t['voice'])):
    r=sum(syl(w) for w in x.split())/(b-a); f=min(1.22,max(0.88,r/5.6))
    if abs(f-1)>0.02: args+=['--stretch',f'{i}:{f:.3f}']
subprocess.run(['python3',root+'/studio/voice/relay_lines.py','/root/vt/at/vo','/root/vt/at/old_gaps.json','/root/vt/at/vo2']+args,check=True)
t2=json.load(open('/root/vt/at/vo2/times.json'))
print('syl/s',[round(sum(syl(w) for w in x.split())/(b-a),1) for x,(a,b) in zip(L,t2['voice'])], round(t2['total'],2))
P
cp /root/vt/at/vo2/times.json $here/times.json; cp /root/vt/at/vo2/times.json $here/vo/; ffmpeg -loglevel error -y -i /root/vt/at/vo2/narration.wav -c:a flac $here/vo/narration.flac
