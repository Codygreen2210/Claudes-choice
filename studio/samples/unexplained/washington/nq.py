import json,subprocess,urllib.parse as U,sys
seen=set()
def q(s,pages=2):
    for pg in range(1,pages+1):
        p=dict(q=s,availableOnline='true',typeOfMaterials='Moving Images')
        if pg>1: p['page']=pg
        r=subprocess.run(['curl','-sS','-m','40','-H','Accept: application/json','https://catalog.archives.gov/proxy/records/search?'+U.urlencode(p,quote_via=U.quote)],capture_output=True,text=True).stdout
        try: d=json.loads(r)
        except Exception: break
        if pg==1: print('##',s,d['body']['hits']['total']['value'])
        for h in d['body']['hits']['hits']:
            R=h['_source']['record']; ob=[o for o in (R.get('digitalObjects') or []) if o.get('objectUrl','').endswith('mp4')]
            if not ob or R['naId'] in seen: continue
            seen.add(R['naId']); D=[str(v.get('logicalDate','')) for k in('productionDates','releaseDates','coverageDates') for v in ([R[k]] if isinstance(R.get(k),dict) else R.get(k) or []) if isinstance(v,dict)]
            t=(R.get('scopeAndContentNote') or R.get('shotList') or ''); i=max(0,min([t.lower().find(w) for w in s.lower().split() if t.lower().find(w)>=0] or [0])-80)
            print(R['naId'],'|',R.get('title','')[:80],'|',D[:1],'|',(R.get('useRestriction') or {}).get('status',''),'|',ob[0]['objectUrl'].split('medialz/')[-1],int(ob[0].get('objectFileSize') or 0)//1000000,'MB |',t[i:i+230].replace('\n',' '))
for s in sys.argv[1:]: q(s)
