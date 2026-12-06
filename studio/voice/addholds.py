# Put silence into a finished narration: a lead-in before line 0 (a cold open with no voice) and holds before chosen lines.
#   python3 addholds.py DIR --lead 4.0 --hold 3:0.35 --hold 9:0.35
# Rewrites DIR/narration.wav and DIR/times.json in place (keeps the originals as narration_raw.wav / times_raw.json the first time).
import sys, os, json, argparse, shutil
import numpy as np, soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--lead', type=float, default=0.0); ap.add_argument('--hold', action='append', default=[])
a = ap.parse_args(); D = a.dir
if not os.path.exists(f'{D}/narration_raw.wav'): shutil.copy(f'{D}/narration.wav', f'{D}/narration_raw.wav'); shutil.copy(f'{D}/times.json', f'{D}/times_raw.json')
x, sr = sf.read(f'{D}/narration_raw.wav'); T = json.load(open(f'{D}/times_raw.json'))
holds = {int(h.split(':')[0]): float(h.split(':')[1]) for h in a.hold}
n = len(T['starts']); out = [np.zeros((int(round(a.lead * sr)),) + x.shape[1:])]; shift = a.lead
st, du, vo = [], [], []
for i in range(n):
    s0, d0 = T['starts'][i], T['durs'][i]
    if i in holds:
        out.append(np.zeros((int(round(holds[i] * sr)),) + x.shape[1:])); shift += holds[i]
        if i > 0: du[-1] += holds[i]                        # the hold belongs to the end of the line before
    i0, i1 = int(round(s0 * sr)), int(round((s0 + d0) * sr)) if i < n - 1 else len(x)
    out.append(x[i0:i1]); st.append(s0 + shift); du.append(d0); vo.append([T['voice'][i][0] + shift, T['voice'][i][1] + shift])
y = np.concatenate(out); sf.write(f'{D}/narration.wav', y, sr)
T2 = dict(T); T2.update(starts=st, durs=du, voice=vo, total=len(y) / sr, lead=a.lead)
if a.lead > 0: T2['starts'][0] = a.lead                    # the lead-in sits before line 0 (nothing is said in it)
json.dump(T2, open(f'{D}/times.json', 'w'), indent=1)
print('lead', a.lead, 'holds', holds, 'total', round(T2['total'], 3))
