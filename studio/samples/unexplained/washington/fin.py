import sys,os,math; sys.path.insert(0,'/root/vt/doc7/tools'); import film as F,time
only=list(map(int,sys.argv[1:])); O='/root/vt/doc7/seg/'; n=len(F.SH)
for j in only or sorted(range(n),key=lambda j:-(F.CUT[j+1]-F.CUT[j])*(5 if any(q in F.SH[j][2].nm for q in('room','crowd')) else 1)):
    o=f'{O}{j:03d}.mp4'; a,b=F.CUT[j],F.CUT[j+1]
    if b<=a or os.path.exists(o): continue
    try: os.close(os.open(o+'.lock',os.O_CREAT|os.O_EXCL))
    except FileExistsError: continue
    F._pg.clear(); F.eng4._pr.clear(); F.eng4.big.cache_clear(); F.eng4.src.cache_clear(); t=time.time(); F.render(a,b,o); os.remove(o+'.lock'); print(j,F.SH[j][2].nm,b-a,round((time.time()-t)/(b-a),2),round(os.path.getsize(o)*8/((b-a)/30)/1e6,1),flush=True)
print('BUILT',flush=True)
