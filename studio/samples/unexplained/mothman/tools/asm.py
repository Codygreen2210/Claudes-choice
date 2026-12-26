P=eval(open('/root/vt/doc6/tools/_parts.py').read()); b=open('/root/vt/doc6/tools/body.py').read()
al='''def along(P,u):
    P=np.float32(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=u*L[-1]; i=min(len(P)-2,int(np.searchsorted(L,s,'right')-1)); return np.float32([*P[:i+1],P[i]+(P[i+1]-P[i])*((s-L[i])/max(1e-6,L[i+1]-L[i]))])
'''
b=b.replace('#BOARD',P['board_b']).replace('#SMOOTH',P['smooth']).replace('#MSHOT',P['mshot'])
open('/root/vt/doc6/tools/film.py','w').write(P['head']+"RINGP=(592,590); MEMO=''\n"+P['helpers']+'\n'+al+P['glow'].split('\nfm=')[0]+'\n'+b+P['tail'])
