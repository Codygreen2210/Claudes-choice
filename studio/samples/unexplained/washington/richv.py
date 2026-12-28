import numpy as np,librosa
from scipy import signal as sg
SR=24000
def bq(y,kind,f,db,q=.7,sr=48000):
    A=10**(db/40); w=2*np.pi*f/sr; al=np.sin(w)/(2*q); c=np.cos(w)
    if kind=='pk': b=[1+al*A,-2*c,1-al*A]; a=[1+al/A,-2*c,1-al/A]
    else:
        s=2*np.sqrt(A)*al; e=1 if kind=='ls' else -1
        b=[A*((A+1)-e*(A-1)*c+s),e*2*A*((A-1)-e*(A+1)*c),A*((A+1)-e*(A-1)*c-s)]; a=[(A+1)+e*(A-1)*c+s,-e*2*((A-1)+e*(A+1)*c),(A+1)+e*(A-1)*c-s]
    return sg.lfilter(np.array(b)/a[0],np.array(a)/a[0],y)
def rich(y,sr_in=SR):
    y=librosa.resample(y.astype(float),orig_sr=sr_in,target_sr=48000); y=sg.sosfilt(sg.butter(2,55,'hp',fs=48000,output='sos'),y)
    y=bq(y,'ls',170,3.0); y=bq(y,'pk',320,-1.8,1.0); y=bq(y,'pk',3300,1.6,.9); y=bq(y,'hs',8500,1.5)
    e=np.sqrt(sg.sosfiltfilt(sg.butter(1,1.6,fs=48000,output='sos'),y*y).clip(1e-9)); th=np.percentile(e,70)*.8; y=y*np.where(e>th,(e/th)**(-.30),1)
    p=np.abs(y).max(); x=y/p; x=.86*x+.14*np.tanh(2.6*x); 
    return x
