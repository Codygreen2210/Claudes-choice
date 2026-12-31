"""one farm job: farm_read.py script.json part,part SEED OUTDIR   (script.json: {part:{L:[lines],notes:"how it should feel"}})"""
import sys,json,os,time,soundfile as sf; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import qwen_read as q
S=json.load(open(sys.argv[1])); seed=int(sys.argv[3]); m=q.load(os.path.expanduser('~/qwen/cv'))
for p in sys.argv[2].split(','): t=time.time(); y,sr=q.read(m,' '.join(S[p]['L']),S[p]['notes'],seed); sf.write(f'{sys.argv[4]}/{p}_take{seed}.wav',y,sr,subtype='PCM_16'); print(p,seed,f'{len(y)/sr:.1f}s in {time.time()-t:.0f}s',flush=True)
