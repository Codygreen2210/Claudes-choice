import sys,gc,numpy as np,soundfile as sf,pyloudnorm as pyln
from scipy import signal as sg; from scipy.ndimage import minimum_filter1d
SR=48000; D='/root/vt/doc7/'; ld=lambda n:np.load(D+f'out/s_{n}.npy').astype(np.float32); f32=np.float32
FXU,MUU,FXD,MUD=map(float,(sys.argv[1:5] or ['0','0','-8','-9']))
v=ld('v'); oa=lambda x,h:sg.oaconvolve(x,np.asarray(h,f32),'same').astype(f32)
e=np.sqrt(oa(v*v,np.ones(int(.03*SR))/(.03*SR)).clip(0)); on=(e>e.max()*.05).astype(f32); on=oa(on,np.ones(int(.30*SR))).clip(0,1); a=np.hanning(int(.22*SR)); on=oa(on,a/a.sum()).clip(0,1); del e
y=np.zeros((len(v),2),f32); sos=sg.butter(2,[900,3800],'bp',fs=SR,output='sos')
for n,U,Dn in(('fx',FXU,FXD),('mu',MUU,MUD)):
    b=ld(n); g=(10**((U*(1-on)+Dn*on)/20)).astype(f32)
    for c in(0,1): y[:,c]+=b[:,c]*g
    print(n,'rms',round(20*np.log10(np.sqrt((b**2).mean())),1)); del b,g; gc.collect()
for c in(0,1): y[:,c]-=on*.38*sg.sosfilt(sos,y[:,c]).astype(f32)
del on; r=[20*np.log10(np.sqrt((y[i:i+SR//2]**2).mean())+1e-9) for i in range(0,len(y)-SR//2,SR//2)]; q=[i/2 for i,x in enumerate(r) if x<-50]; print('quiet bed at',q[:80])
y+=v[:,None]; c=.72; g=np.minimum(1,c/np.maximum(np.abs(y).max(1),1e-9)).astype(f32); k=int(.004*SR); g=minimum_filter1d(g,2*k+1); h=np.hanning(2*k+1); g=oa(np.pad(g,k,'edge'),h/h.sum())[k:-k]; y*=np.minimum(g,1)[:,None]
sf.write(D+'out/s_mix.wav',y,SR,subtype='PCM_24'); sf.write(D+'out/s_voice.wav',v,SR,subtype='PCM_24'); gc.collect(); i=len(y)//2; print('LUFS',round(pyln.Meter(SR).integrated_loudness(y.mean(1)),1),'peak',round(20*np.log10(np.abs(y).max()),1))
