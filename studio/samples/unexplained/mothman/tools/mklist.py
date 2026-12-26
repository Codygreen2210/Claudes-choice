import json
L=json.load(open('/root/vt/doc6/rec_l.json')); S=json.load(open('/root/vt/doc6/rec_s.json')); seen={}; out=[]
for s,ms,i in L+S:
    v=s[:2]=='v_'; n=s[2:] if v else s; k=(n,v,ms)
    if k in seen: continue
    seen[k]=1; out.append([n,int(v),ms,i])
o={}; [o.setdefault((a[0],a[1]),[]).append(a) for a in out]; L2=[]
for k in o:
    L2+=sorted(o[k],key=lambda a:a[2])
    while len(L2)%50: L2.append(None)
json.dump(L2,open('/home/claude/claudes-choice/studio/samples/blender/mothsketch/list.json','w')); print(len(out),len(L2)); print({k:(len(v),min(a[2] for a in v),max(a[2] for a in v)) for k,v in o.items()})
