"""How far the narration sits above everything else while it speaks.
   python3 voice_gap.py mix.wav narration.wav
Fits the narration into the mix (least squares gain), subtracts it, and compares levels in speech windows.
Aim for a gap of 12 dB or more on narrated Shorts (Cody, Dec 17: background was overpowering the voice)."""
import sys, numpy as np, soundfile as sf
mix, sr = sf.read(sys.argv[1]); vo, sr2 = sf.read(sys.argv[2])
if mix.ndim > 1: mix = mix.mean(1)
if vo.ndim > 1: vo = vo.mean(1)
if sr2 != sr:
    from scipy.signal import resample_poly; vo = resample_poly(vo, sr, sr2)
n = min(len(mix), len(vo)); mix = mix[:n]; vo = vo[:n]
g = float(np.dot(mix, vo) / max(1e-9, np.dot(vo, vo)))
bg = mix - g * vo
w = int(0.4 * sr); gaps = []
for i in range(0, n - w, w):
    v = g * vo[i:i + w]; b = bg[i:i + w]
    rv = np.sqrt(np.mean(v * v)) + 1e-9; rb = np.sqrt(np.mean(b * b)) + 1e-9
    gaps.append((i / sr, 20 * np.log10(rv / rb), 20 * np.log10(rv)))
vmed = np.median([x[2] for x in gaps if x[2] > -45])
gaps = [x[:2] for x in gaps if x[2] > vmed - 8]          # only windows where the voice is really talking (not line tails)
a = np.array([x[1] for x in gaps])
print('voice gain %.2f  speech windows %d  median gap %.1f dB  worst 10%% %.1f dB' % (g, len(a), np.median(a), np.percentile(a, 10)))
print('worst spots:', ', '.join('%.1fs %.1fdB' % x for x in sorted(gaps, key=lambda x: x[1])[:6]))
