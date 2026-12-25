# farm driver: the motion-sketch scenes of the Cash-Landrum case. list.json: [[shot, vertical, scene ms, drawing pass] or null, ...]
#   python3 road.py OUT F0 F1 [--samples N] [--scale S]
import sys,os,json,subprocess,tempfile,argparse
ap=argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('f0',type=int); ap.add_argument('f1',type=int); ap.add_argument('--samples',default='5'); ap.add_argument('--scale',default='1.35'); a=ap.parse_args()
subprocess.check_call([sys.executable,'-m','pip','install','-q','OpenEXR','opencv-python-headless','numpy','scipy'])
H=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(H+'/'+os.environ.get('LIST','list.json'))); G=[]; root=tempfile.mkdtemp(); os.makedirs(root+'/art',exist_ok=True)
print('frame cpu',[l.split(':')[1].strip() for l in open('/proc/cpuinfo') if 'model name' in l][:1],flush=True); M={}
for g in range(a.f0,min(a.f1,len(L))):
    if L[g]: s,v,ms,k=L[g]; M.setdefault((s,v),{})[g]=[ms,k]
for (s,v),ix in M.items():
    e=dict(os.environ,SWROOT=root,FARMOUT=os.path.abspath(a.out),FARMIDX=json.dumps(ix),SPP=str(int(float(a.samples))),RS=a.scale,TH=str(os.cpu_count()))
    if v: e['VERT']='1'
    else: e.pop('VERT',None)
    if subprocess.run([sys.executable,H+'/scene.py',s],env=e).returncode==7: break
