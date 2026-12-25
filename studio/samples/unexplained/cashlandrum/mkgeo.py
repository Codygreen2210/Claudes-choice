import json,math; G='/root/vt/doc5/geo/'; X0,X1,Y0,Y1=-95.95,-94.35,29.30,30.60
def lines(f,poly):
    o=[]
    for ft in json.load(open(G+f))['features']:
        g=ft['geometry']
        if not g: continue
        L=g['coordinates']; T=g['type']; R=[L] if T=='LineString' else L if T in('MultiLineString',) else [r for r in L] if T=='Polygon' else [r for p in L for r in p]
        for r in R:
            if any(X0<p[0]<X1 and Y0<p[1]<Y1 for p in r): o.append(((ft['properties'] or {}).get('name'),r))
    return o
def clip(r,m=.4):
    o=[];c=[]
    for p in r:
        if X0-m<p[0]<X1+m and Y0-m<p[1]<Y1+m: c.append(p[:2])
        elif c: o.append(c); c=[]
    if c: o.append(c)
    return o
# land ring clipped to the window with Sutherland-Hodgman
def sh(r):
    B=(X0-.1,X1+.1,Y0-.1,Y1+.1)
    for ax,lim,sg in((0,B[0],1),(0,B[1],-1),(1,B[2],1),(1,B[3],-1)):
        o=[]
        for a,b in zip(r,r[1:]+r[:1]):
            ia,ib=sg*(a[ax]-lim)>=0,sg*(b[ax]-lim)>=0
            if ia!=ib: t=(lim-a[ax])/(b[ax]-a[ax]); q=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
            if ia: o.append(a[:2])
            if ia!=ib: o.append(q)
        r=o
        if not r: return r
    return r
land=[q for f in('ne_10m_land.json',) for ft in json.load(open(G+f))['features'] for p in(ft['geometry']['coordinates'] if ft['geometry']['type']=='MultiPolygon' else [ft['geometry']['coordinates']]) for q in[sh(p[0])] if len(q)>2]
lk=[(n,r) for f in('ne_10m_lakes.json','ne_10m_lakes_north_america.json') for n,r in lines(f,1)]; rv=[(n,c) for f in('ne_10m_rivers_lake_centerlines.json','ne_10m_rivers_north_america.json') for n,r in lines(f,0) for c in clip(r)]
print('land',len(land),'lakes',[(n,len(r)) for n,r in lk],'rivers',[(n,len(r)) for n,r in rv]); json.dump(dict(land=land,lakes=[r for _,r in lk],riv=[r for _,r in rv]),open(G+'map.json','w'))
