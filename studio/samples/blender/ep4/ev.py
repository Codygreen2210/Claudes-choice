# the picture's own event times, and the spoken words, for the sound
import json; from labels import W
def ev(p): J=json.load(open(f'/root/vt/ep4/{p}/dat/anim.json')); return J['E'],J['secs'],W(p),J
