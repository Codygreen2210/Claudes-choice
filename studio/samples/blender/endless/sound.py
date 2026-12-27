# the loop's sound.  Everything sits on the picture's own timing and the end runs into the start: the film is laid twice on a ring of tape, so every tail wraps round.  python3 sound.py OUT.wav
import sys,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../senses')); from sfxlib import Lib,SR
import chor as C
N=int(10*SR); L=Lib(); BY={}
for e in L.items: BY.setdefault(e['file'],e)
print(len(BY))
for q in sys.argv[2:]:
    r=L.find(q,n=40); print('##',q,len(r)); [print('  ',e['file'],round(e['len'],1),e['src'][-90:]) for e in r[:7]]
