import json
J=json.load(open('/root/vt/doc7/events.json')); E=J['ev'];S=J['shots']
for e in E:
    a,b,n=S[e['shot']]; end=e['t']+e['d']
    if e['k'] in('type','hl','ring','stamp','drop') and b-end<(1.0 if e['k']=='type' else .8): print(e['shot'],n,e['k'],'t%.1f'%(e['t']-a),'d',e['d'],'left %.2f'%(b-end),e.get('n',''),e.get('w',''))
