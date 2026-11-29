"""Builds the display head (a plain mannequin head and neck) from a smooth signed-distance sculpt, then marching cubes -> head.npz.
Run once, locally:  python3 head_sdf.py   (numpy, scikit-image; the farm only reads head.npz)
Frame: the bust's 'up' frame before its scale. Face toward -y, head centre near (0, 0, 0.52), neck cut flat at z = 0.3."""
import os, numpy as np
from skimage import measure
HERE = os.path.dirname(os.path.abspath(__file__))
H = 0.0018
xs = np.arange(-0.11, 0.11 + H, H); ys = np.arange(-0.145, 0.135 + H, H); zs = np.arange(0.29, 0.665, H)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(c, r):
    px, py, pz = (X - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]
    return (np.sqrt(px * px + py * py + pz * pz) - 1.0) * min(r)
def rcone(a, b, ra, rb):
    a = np.array(a, float); b = np.array(b, float); ba = b - a; L2 = ba @ ba
    px, py, pz = X - a[0], Y - a[1], Z - a[2]
    h = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / L2, 0, 1)
    dx, dy, dz = px - ba[0] * h, py - ba[1] * h, pz - ba[2] * h
    return np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * h)
d = ell((0, 0.012, 0.548), (0.082, 0.1, 0.098))                                  # skull
d = smin(d, ell((0, -0.03, 0.488), (0.068, 0.078, 0.082)), 0.035)               # face
d = smin(d, rcone((0, -0.025, 0.47), (0, -0.068, 0.428), 0.05, 0.026), 0.03)    # jaw to chin
for sx in (-1, 1):
    d = smin(d, ell((0.046 * sx, -0.058, 0.502), (0.03, 0.03, 0.028)), 0.025)  # cheekbones
    d = smin(d, ell((0.084 * sx, 0.008, 0.515), (0.011, 0.023, 0.032)), 0.008) # ears
    d = smax(d, -ell((0.031 * sx, -0.1, 0.536), (0.019, 0.012, 0.011)), 0.012)  # eye hollows
d = smin(d, ell((0, -0.082, 0.566), (0.062, 0.022, 0.018)), 0.022)              # brow
d = smin(d, rcone((0, -0.097, 0.552), (0, -0.118, 0.507), 0.008, 0.013), 0.012) # nose
d = smin(d, ell((0, -0.108, 0.505), (0.017, 0.012, 0.009)), 0.008)              # nose base
d = smin(d, ell((0, -0.094, 0.469), (0.026, 0.011, 0.009)), 0.01)               # lips
d = smax(d, -ell((0, -0.105, 0.468), (0.022, 0.008, 0.0014)), 0.002)            # the line of the mouth
d = smin(d, rcone((0, 0.006, 0.29), (0, 0.0, 0.45), 0.056, 0.052), 0.035)      # neck
d = smax(d, -(Z - 0.3), 0.004)                                                   # flat cut under the neck
v, f, n, _ = measure.marching_cubes(d, 0.0, spacing=(H, H, H))
v = v + np.array([xs[0], ys[0], zs[0]]); f = f
np.savez_compressed(os.path.join(HERE, 'head.npz'), v=v.astype(np.float32), f=f.astype(np.int32))
print('head', v.shape, f.shape, v.min(0).round(4), v.max(0).round(4))
