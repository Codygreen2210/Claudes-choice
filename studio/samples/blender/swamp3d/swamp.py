# farm driver: draws and paints the frames in list.json[F0:F1] of the Honey Island swamp scenes (scene.py + paint.py)
#   python3 swamp.py OUT F0 F1 [--samples N] [--scale S]     list.json: [[shot, vertical, frame] or null, ...]
import sys,os,json,subprocess,tempfile,time,argparse
ap=argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('f0',type=int); ap.add_argument('f1',type=int); ap.add_argument('--samples',default='8'); ap.add_argument('--scale',default='1.0'); a=ap.parse_args()
subprocess.check_call([sys.executable,'-m','pip','install','-q','OpenEXR','opencv-python-headless','numpy'])
H=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(H+'/list.json')); G={}; root=tempfile.mkdtemp(); os.makedirs(root+'/art',exist_ok=True)
print('frame cpu',[l.split(':')[1].strip() for l in open('/proc/cpuinfo') if 'model name' in l][:1],flush=True)
for g in range(a.f0,min(a.f1,len(L))):
    if L[g]: s,v,i=L[g]; G.setdefault((s,v),{})[i]=g
for (s,v),ix in G.items():
    e=dict(os.environ,SWROOT=root,FARMOUT=os.path.abspath(a.out),FARMIDX=json.dumps(ix),SPP=str(int(float(a.samples))),RS=a.scale,TH=str(os.cpu_count()),SODIR=root)
    if v: e['VERT']='1'
    else: e.pop('VERT',None)
    r=subprocess.run([sys.executable,H+'/scene.py',s,','.join(str(i) for i in ix)],env=e).returncode
    if r==7: break
