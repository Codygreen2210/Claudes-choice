# ink upscaler: RealESRGAN anime_6B weights -> onnx (no torch) -> 2x panels
import zipfile,pickle,io,sys,os,numpy as np,cv2,onnx,onnxruntime as ort,time
from onnx import helper as H,numpy_helper as N,TensorProto as T
M=os.path.expanduser('~/vt/manga/m/')
def load(p):
    z=zipfile.ZipFile(p); root=z.namelist()[0].split('/')[0]
    class St: pass
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if (m,n)==('collections','OrderedDict'):
                import collections; return collections.OrderedDict
            if n=='_rebuild_tensor_v2':
                def f(st,off,size,stride,*a):
                    k=int(np.prod(size)); return st[off:off+k].reshape(size).copy()
                return f
            if n.endswith('Storage'): return n
            raise pickle.UnpicklingError(m+n)
        def persistent_load(s,pid):
            dt={'FloatStorage':np.float32,'HalfStorage':np.float16}[pid[1]]
            return np.frombuffer(z.read(f'{root}/data/{pid[2]}'),dt).astype(np.float32)
    d=U(io.BytesIO(z.read(f'{root}/data.pkl'))).load()
    return d.get('params_ema',d.get('params',d))
def build():
    w=load(M+'RealESRGAN_x4plus_anime_6B.pth'); init=[];nodes=[];c=[0]
    def nm(): c[0]+=1; return f't{c[0]}'
    def conv(x,k):
        for s in('weight','bias'): init.append(N.from_array(w[f'{k}.{s}'],f'{k}.{s}'))
        o=nm(); nodes.append(H.make_node('Conv',[x,k+'.weight',k+'.bias'],[o],pads=[1]*4)); return o
    def lr(x): o=nm(); nodes.append(H.make_node('LeakyRelu',[x],[o],alpha=.2)); return o
    def cat(*x): o=nm(); nodes.append(H.make_node('Concat',list(x),[o],axis=1)); return o
    init.append(N.from_array(np.float32(.2),'p2')); init.append(N.from_array(np.float32([1,1,2,2]),'sc'))
    def res(x,y): a=nm(); nodes.append(H.make_node('Mul',[y,'p2'],[a])); o=nm(); nodes.append(H.make_node('Add',[a,x],[o])); return o
    def up(x): o=nm(); nodes.append(H.make_node('Resize',[x,'','sc'],[o],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor')); return o
    f=conv('x','conv_first'); b=f
    for i in range(6):
        r0=b
        for j in(1,2,3):
            p=f'body.{i}.rdb{j}.conv'; x=b
            x1=lr(conv(x,p+'1'));x2=lr(conv(cat(x,x1),p+'2'));x3=lr(conv(cat(x,x1,x2),p+'3'));x4=lr(conv(cat(x,x1,x2,x3),p+'4'))
            b=res(x,conv(cat(x,x1,x2,x3,x4),p+'5'))
        b=res(r0,b)
    o=nm(); nodes.append(H.make_node('Add',[f,conv(b,'conv_body')],[o]))
    o=lr(conv(up(o),'conv_up1')); o=lr(conv(up(o),'conv_up2')); o=conv(lr(conv(o,'conv_hr')),'conv_last')
    g=H.make_graph(nodes,'g',[H.make_tensor_value_info('x',T.FLOAT,[1,3,None,None])],[H.make_tensor_value_info(o,T.FLOAT,None)],init)
    onnx.save(H.make_model(g,opset_imports=[H.make_opsetid('',13)],ir_version=8),M+'up6b.onnx')
if __name__=='__main__':
    if not os.path.exists(M+'up6b.onnx'): build()
    s=ort.InferenceSession(M+'up6b.onnx',providers=['CPUExecutionProvider'])
    for p in sys.argv[1:]:
        t=time.time(); im=cv2.imread(p); h,W=im.shape[:2]; x=(im[:,:,::-1]/255.).astype(np.float32).transpose(2,0,1)[None]
        S=256;P=12; out=np.zeros((h*2,W*2,3),np.uint8); X=np.pad(x,((0,0),(0,0),(P,P),(P,P)),'reflect')
        for y in range(0,h,S):
            for q in range(0,W,S):
                hh=min(S,h-y);ww=min(S,W-q); r=s.run(None,{'x':X[:,:,y:y+hh+2*P,q:q+ww+2*P]})[0][0].transpose(1,2,0)
                r=r[P*4:(P+hh)*4,P*4:(P+ww)*4]; r=(np.clip(r,0,1)*255).astype(np.uint8)[:,:,::-1]
                out[y*2:(y+hh)*2,q*2:(q+ww)*2]=cv2.resize(r,(ww*2,hh*2),interpolation=cv2.INTER_AREA)
        cv2.imwrite(p.replace('.png','_2x.png'),out); print(p,out.shape,round(time.time()-t),'s',flush=True)
