import json; S=json.load(open('script.json'))
for p,v in S.items():
    t=.12; W=[]
    for l in v['L']:
        w=[]
        for x in l.split():
            d=.075+.047*len(x.strip('.,')); w.append([round(t,3),round(t+d,3)]); t+=d+(.20 if x[-1]=='.' else .10 if x[-1]==',' else 0)
        t+=.10; W.append(w)
    T=round(t+v['tail'],2); st=[w[0][0] for w in W]; json.dump(dict(total=T,starts=st,voice=[[w[0][0],w[-1][1]] for w in W],durs=[round(b-a,3) for a,b in zip(st,st[1:]+[T])],words=W,fake=1),open(f'/root/vt/ep4/{p}/times.json','w')); json.dump([{'text':x} for x in v['L']],open(f'/root/vt/ep4/{p}/lines.json','w')); print(p,T)
