import sys,numpy as np,soundfile as sf,pyloudnorm as pyln
from scipy import signal as sg; from scipy.ndimage import minimum_filter1d
SR=48000; D='/root/vt/doc6/'; P='s_' if 'short' in sys.argv else ''; fx,mu,v=(np.load(D+f'out/{P}{n}.npy').astype(float) for n in('fx','mu','v'))
FXU,MUU,FXD,MUD=map(float,(sys.argv[1:5] or ['0','0','-8','-9']))
e=np.sqrt(sg.fftconvolve(v**2,np.ones(int(.03*SR))/(.03*SR),'same').clip(0)); on=(e>e.max()*.05).astype(float); w=int(.30*SR); on=sg.fftconvolve(on,np.ones(w),'same').clip(0,1); a=np.hanning(int(.22*SR)); on=sg.fftconvolve(on,a/a.sum(),'same').clip(0,1)[:,None]
f=lambda x:x-.38*sg.sosfilt(sg.butter(2,[900,3800],'bp',fs=SR,output='sos'),x,axis=0)
bed=fx*10**((FXU*(1-on)+FXD*on)/20)+mu*10**((MUU*(1-on)+MUD*on)/20); bed=bed*(1-on)+f(bed)*on; y=bed+v[:,None]; c=.72
g=np.minimum(1,c/np.maximum(np.abs(y).max(1),1e-9)); k=int(.004*SR); g=minimum_filter1d(g,2*k+1); h=np.hanning(2*k+1); g=np.convolve(np.pad(g,k,'edge'),h/h.sum(),'valid'); y*=g[:,None]
sf.write(D+f'out/{P}mix.wav',y,SR,subtype='PCM_24'); sf.write(D+f'out/{P}voice.wav',v,SR,subtype='PCM_24'); print('LUFS',round(pyln.Meter(SR).integrated_loudness(y),1),'peak',round(20*np.log10(np.abs(y).max()),1),'fx/mu rms',[round(20*np.log10(np.sqrt((b**2).mean())),1) for b in(fx,mu)])
r=[20*np.log10(np.sqrt((bed[i:i+SR//2]**2).mean())+1e-9) for i in range(0,len(bed)-SR//2,SR//2)]; q=[i/2 for i,x in enumerate(r) if x<-50]; print('quiet bed at',q[:60])
