#!/usr/bin/env python3
"""Lay a new narration take onto an old take's pacing: each line keeps the old silence before it, and lines can be
time-stretched (rubberband, pitch kept) to even out the reading speed. Used when a finished film's picture is warped
to the new read (line starts and ends map old -> new), so the gaps stay 1:1 and only the spoken stretches change.

    python3 relay_lines.py NEWDIR OLD_TIMES.json OUTDIR [--stretch 9:1.18 --stretch 13:0.87]

NEWDIR holds narration.wav + times.json straight from narrate_short.py (no holds). Writes OUTDIR/narration.wav and
OUTDIR/times.json (durs, starts, voice, total, lead) in the same form addholds.py writes.
"""
import argparse, json, os, subprocess, tempfile
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser(); ap.add_argument('new'); ap.add_argument('old'); ap.add_argument('out')
ap.add_argument('--stretch', action='append', default=[], help='LINE:FACTOR, >1 = slower (longer)')
a = ap.parse_args()
st = {int(s.split(':')[0]): float(s.split(':')[1]) for s in a.stretch}
x, sr = sf.read(os.path.join(a.new, 'narration.wav')); N = json.load(open(os.path.join(a.new, 'times.json')))
O = json.load(open(a.old)); ov = O['voice']; n = len(ov)
assert len(N['voice']) == n, 'line counts differ'
PRE, POST = 0.04, 0.07                                     # soft word starts and tails, kept unstretched around each line


def stretch(y, f):
    if abs(f - 1) < 1e-3: return y
    with tempfile.TemporaryDirectory() as d:
        sf.write(f'{d}/i.wav', y, sr)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/i.wav', '-af',
                        f'rubberband=tempo={1 / f:.5f}:pitch=1:transients=smooth:detector=soft:formant=preserved:pitchq=quality:window=standard',
                        f'{d}/o.wav'], check=True)
        z, _ = sf.read(f'{d}/o.wav')
    return z


segs, A, B = [], [], []
t = ov[0][0]
for i in range(n):
    if i: t = B[-1] + (ov[i][0] - ov[i - 1][1])              # the old silence before this line, unchanged
    v0, v1 = N['voice'][i]
    core = stretch(x[int(v0 * sr):int(v1 * sr)], st.get(i, 1.0))
    pre = x[max(0, int((v0 - PRE) * sr)):int(v0 * sr)]; post = x[int(v1 * sr):int((v1 + POST) * sr)]
    segs.append((t - len(pre) / sr, np.concatenate([pre, core, post])))
    A.append(t); B.append(t + len(core) / sr)
total = B[-1] + (O['total'] - ov[-1][1])
y = np.zeros((int(total * sr) + sr,) + x.shape[1:])
for s0, s in segs:
    i0 = int(round(s0 * sr)); y[i0:i0 + len(s)] += s
y = y[:int(total * sr)]
starts = [A[i] + (O['starts'][i] - ov[i][0]) for i in range(n)]
durs = [starts[i + 1] - starts[i] for i in range(n - 1)] + [total - starts[-1]]
os.makedirs(a.out, exist_ok=True)
sf.write(os.path.join(a.out, 'narration.wav'), y, sr)
json.dump(dict(durs=durs, starts=starts, voice=[[A[i], B[i]] for i in range(n)], total=total, lead=O.get('lead', 0.0)),
          open(os.path.join(a.out, 'times.json'), 'w'), indent=1)
print('total', round(total, 2), 'lines', [round(B[i] - A[i], 2) for i in range(n)])
