#!/usr/bin/env python3
"""The hidden history of roller coasters, ending on why loops are teardrops (Dec 9 2026: 'Historical Roller Coaster' was the
#1 most-viewed US Short of the day on clip-short.com).
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on a sled already plunging down a giant Russian ice slide. Then: seven stories, a drop like falling; a Pennsylvania coal
railroad selling rides for fun; Coney Island 1884, ~6 mph, a nickel; 1895 a Coney Island coaster flips riders in a perfect
circle; the tiny circle slams riders with ~6x their weight, hurt necks; why a circle is bad (fast entry, the curve hits all at
once); engineers make it tight at the top, wide at the bottom; smooth push, 1976 in California; payoff: the upside-down
teardrop, shaped by a ride that hurt people's necks.
Facts: Wikipedia 'Roller coaster' (17th-c. Russian ice slides near St Petersburg, 70-80 ft, 50 degree drop, sleds; Mauch Chunk
Switchback Railway built 1827 for coal, selling thrill rides by the 1850s). History.com (June 16 1884, Coney Island, first
roller coaster in America, LaMarcus Thompson, ~6 mph, a nickel). Wikipedia 'Flip Flap Railway' (opened 1895, Sea Lion Park,
Coney Island; 25 ft loop; 6-8 G by calculation (12 G often cited); neck injuries from whiplash; closed 1902). Wikipedia
'Vertical loop' (clothoid 'inverted tear drop', less intense G-forces; pioneered 1976 at Six Flags Magic Mountain, Werner
Stengel). Gizmodo (circular loop ~6 g at the bottom; tight top, wide bottom keeps the push steady)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

ICE = ramp('#c8f0ff', '#7ac8e8', '#ffffff')
SNOW = ramp('#f4faff', '#c8dcf0', '#ffffff')
WOOD = ramp('#c88a4a', '#8a5a2a', '#e8b070')
RAIL = ramp('#3a3a4a', '#1a1a24', '#5a5a6a')
STEEL = ramp('#ff3a6a', '#b01a4a', '#ff8aa8')
TEAL = ramp('#2ad8c8', '#0a8a8a', '#8afff0')
COAL = ramp('#2a2a30', '#101014', '#4a4a54')
SKIN = ramp('#f0b48a', '#c88a64', '#ffd4b0')
HAIRS = ['#3a2416', '#e8b040', '#8a3a1a', '#1a1a1a']


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


# ---------------------------------------------------------------- paths
class Path:
    """a polyline you can ride: at(d) -> x, y, unit direction"""
    def __init__(self, pts):
        self.p = np.asarray(pts, float)
        seg = np.hypot(*np.diff(self.p, axis=0).T)
        self.c = np.concatenate([[0], np.cumsum(seg)]); self.L = float(self.c[-1])

    def at(self, d):
        d = float(np.clip(d, 0, self.L - 1e-3))
        i = int(np.searchsorted(self.c, d, side='right') - 1); i = min(i, len(self.p) - 2)
        u = (d - self.c[i]) / max(self.c[i + 1] - self.c[i], 1e-6)
        a, b = self.p[i], self.p[i + 1]
        dv = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, dv


def smooth(pts, n=12):
    """round the corners of a polyline (Chaikin)"""
    p = np.asarray(pts, float)
    for _ in range(4):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1]); p = np.array(q)
    return [tuple(x) for x in p]


def loop_pts(cx, cy, R, morph=0.0, n=120):
    """a vertical loop standing on (cx, cy): morph 0 = a perfect circle, 1 = the teardrop (tight top, wide bottom).
    Starts at the bottom moving right, goes up the right side, over the top, down the left."""
    t = np.linspace(0, 2 * np.pi, n)
    sq = 1.0 - morph * 0.55 * (1 - np.cos(t)) / 2                            # pinch the sides near the top
    h = 1.0 + morph * 0.35
    x = cx + R * np.sin(t) * sq * (1 + morph * 0.15)
    y = cy - R * (1 - np.cos(t)) * h
    return list(zip(x, y))


def track(cv, pts, w=16, col=RAIL, ties=True, tcol=WOOD, a=1.0, posts=None, pcol=WOOD):
    if posts is not None:                                                     # wooden posts down to the ground
        for j in range(0, len(pts), 6):
            x, y = pts[j]
            if y < posts - 20:
                line(cv, [(x, y), (x, posts)], 10, pcol, ow=3, a=a)
    if ties:
        P = Path(pts)
        for d in np.arange(10, P.L, 34):
            x, y, dv = P.at(d); nx, ny = dv[1], -dv[0]
            line(cv, [(x - nx * 18, y - ny * 18), (x + nx * 18, y + ny * 18)], 9, tcol, ow=2, a=a)
    line(cv, pts, w, col, ow=3, a=a)


def car(cv, x, y, dv, s=1.0, col=STEEL, riders=2, arms=1.0, seed=0, face_dn=False):
    """a coaster car sitting on the track at (x, y) facing dv; 'up' is the left normal of travel (inside of a loop)"""
    ux, uy = dv[1], -dv[0]

    def P(lx, ly):                                                            # local: x forward, y negative = up off the rail
        return (x + (lx * dv[0] - ly * ux) * s, y + (lx * dv[1] - ly * uy) * s)
    for wx in (-42, 42):
        wx_, wy_ = P(wx, -6); disc(cv, wx_, wy_, 13 * s, RAIL, ow=3)
    rr = np.random.default_rng(seed)
    for k in range(riders):                                                   # riders behind the front wall
        lx = -34 + 40 * k
        hx, hy = P(lx, -78)
        hc = HAIRS[int(rr.integers(0, 4))]
        for sd in (-1, 1):
            if arms > 0:
                sx_, sy_ = P(lx + 8 * sd, -58); ex, ey = P(lx + (14 + 10 * arms) * sd, -58 - 62 * arms)
                line(cv, [(sx_, sy_), (ex, ey)], 9 * s, SKIN, ow=3)
                disc(cv, ex, ey, 7 * s, SKIN, ow=2)
        disc(cv, hx, hy, 20 * s, SKIN, ow=3)
        cx_, cy_ = P(lx, -90); disc(cv, cx_, cy_, 13 * s, ramp(hc), ow=0, shadow=0)
    body = [P(-70, -14), P(-70, -54), P(-52, -60), P(52, -60), P(78, -40), P(70, -14)]
    cv.shape(poly(body), pbox(body, 4), col, ow=4)
    sx_, sy_ = P(0, -38); line(cv, [P(-58, -38), P(60, -38)], 6 * s, ramp('#ffffff'), a=0.7)


def sled(cv, x, y, dv, s=1.0, seed=1):
    ux, uy = dv[1], -dv[0]

    def P(lx, ly):
        return (x + (lx * dv[0] - ly * ux) * s, y + (lx * dv[1] - ly * uy) * s)
    rn = [P(-70, -4), P(60, -4), P(80, -24), P(60, -10), P(-70, -10)]
    cv.shape(poly(rn), pbox(rn, 4), RAIL, ow=3)
    top = [P(-66, -12), P(56, -12), P(56, -30), P(-66, -30)]
    cv.shape(poly(top), pbox(top, 4), WOOD, ow=4)
    for k, lx in enumerate((-36, 14)):                                        # two riders, bundled up, arms in the air
        hx, hy = P(lx, -96)
        bd = [P(lx - 22, -30), P(lx + 22, -30), P(lx + 16, -80), P(lx - 16, -80)]
        cv.shape(poly(bd), pbox(bd, 4), ramp(['#e2483d', '#2a8aff'][k]), ow=3)
        for sd in (-1, 1):
            a_, b_ = P(lx + 12 * sd, -74), P(lx + 30 * sd, -132)
            line(cv, [a_, b_], 11 * s, ramp(['#e2483d', '#2a8aff'][k]), ow=3)
            disc(cv, b_[0], b_[1], 8 * s, SKIN, ow=2)
        disc(cv, hx, hy, 20 * s, SKIN, ow=3)
        ch = P(lx, -110); disc(cv, ch[0], ch[1], 15 * s, ramp('#ffd21a'), ow=0, shadow=0)   # wool hats
    return


def speedlines(cv, x, y, dv, k, n=5, L=180):
    for j in range(n):
        o = (j - n / 2) * 22
        sx, sy = x - dv[0] * 90 + dv[1] * o, y - dv[1] * 90 - dv[0] * o
        line(cv, [(sx, sy), (sx - dv[0] * L * k, sy - dv[1] * L * k)], 6, flat(hexc('#ffffff')), a=0.6)


def rider_on(cv, P, d, s=1.0, col=STEEL, riders=2, arms=1.0, seed=0, lines=0.0):
    x, y, dv = P.at(d)
    if lines > 0:
        speedlines(cv, x, y, dv, lines)
    car(cv, x, y, dv, s, col, riders, arms, seed)


def loop_ride(P, R, tau, base=1.0):
    """distance along a loop path after time tau, slower near the top (energy: v^2 = v0^2 - 2gh)"""
    d, dt = 0.0, 1 / 60
    v0 = base * R * 3.4
    for _ in range(int(tau / dt)):
        _, y, _ = P.at(d)
        h = (P.p[0][1] - y)
        v = np.sqrt(max(v0 ** 2 - 2 * (R * 2.6) * h * 1.6, (v0 * 0.35) ** 2))
        d = (d + v * dt) % P.L
    return d


def snowfall(cv, T, n=40, a=0.8):
    for j in range(n):
        u = (T * (0.12 + 0.05 * (j % 3)) + j / n) % 1
        dot(cv, -560 + (j * 211) % 1120 + 30 * np.sin(T + j), -980 + 1960 * u, 5 + (j % 4) * 2, flat(hexc('#ffffff')), a=a)


def palm(cv, x, y, s):
    line(cv, [(x, y), (x + 20 * s, y - 200 * s), (x + 30 * s, y - 380 * s)], 22 * s, ramp('#a8764a'), ow=4)
    for a in np.linspace(-2.8, -0.3, 6):
        tip = (x + 30 * s + np.cos(a) * 170 * s, y - 380 * s + np.sin(a) * 90 * s + 60 * s)
        line(cv, [(x + 30 * s, y - 380 * s), ((x + 30 * s + tip[0]) / 2, y - 420 * s), tip], 22 * s, ramp('#2ac86a', '#1a8a4a', '#6af0a0'), ow=3)


# ---------------------------------------------------------------- beats
SLIDE = Path(smooth([(-760, -330), (-330, -330), (120, 300), (260, 360), (1100, 380)]))


def slide_d(tau):
    """where a sled is on the ice slide tau seconds after it is pushed off the platform"""
    a = 260.0
    if tau < 0:
        return 200 + 18 * np.sin(tau * 3) * 0                                  # waiting at the edge
    v_top = 0.0
    d = 300 + 0.5 * a * tau * tau
    return d


def b0_ice(lt, dur, T):
    """Frame one: a sled already plunging down a giant ice slide, snow flying. Runs on lt only (the loop beat reuses it)."""
    cv = Canvas(0, -200, 1.0)
    cv.background('#3a5aff', '#c8e8ff', vignette=0.25)
    for j, (x, h) in enumerate(((-320, 160), (60, 220), (380, 140))):          # onion-dome town far away
        box(cv, x, 520 - h / 2, 60, h / 2, ramp('#8aa8e8', '#5a78b8', '#b8d0ff'), r=6, ow=3)
        disc(cv, x, 520 - h - 40, 66, ramp(['#ff5a8a', '#ffd21a', '#2ad8a8'][j]), ow=3)
        line(cv, [(x, 520 - h - 104), (x, 520 - h - 160)], 8, RAIL)
    box(cv, 0, 760, 900, 300, SNOW, r=0, ow=0, shadow=0)
    tw = [(-760, -330), (-330, -330), (-330, 560), (-760, 560)]                # the wooden tower
    for j in range(8):
        y = -300 + j * 110
        line(cv, [(-600, y), (-330, y)], 12, WOOD, ow=3)
        line(cv, [(-600, y), (-330, y + 110)], 8, WOOD, ow=2, a=0.8)
    for x in (-600, -460, -330):
        line(cv, [(x, -330), (x, 560)], 16, WOOD, ow=3)
    for j in range(0, len(SLIDE.p), 3):                                       # scaffold under the ramp
        x, y = SLIDE.p[j]
        if -330 < x < 200 and y < 500:
            line(cv, [(x, y + 20), (x, 560)], 10, WOOD, ow=3, a=0.9)
    line(cv, [tuple(p) for p in SLIDE.p], 50, ICE, ow=4)
    line(cv, [tuple(p + (0, -18)) for p in SLIDE.p], 10, flat(hexc('#ffffff')), a=0.8)
    for off in (-4.2, 0.0, 4.2):                                              # sleds pushed off every 4.2 s
        tau = lt + 2.0 + off
        d = slide_d(tau) if tau >= 0 else 300 + tau * 40
        if tau < -2.5 or d > SLIDE.L:
            continue
        x, y, dv = SLIDE.at(max(d, 120))
        sp = min(max(tau, 0) * 260, 900) / 900
        if sp > 0.2:
            speedlines(cv, x, y - 40, dv, sp)
            rr = np.random.default_rng(int(abs(d)) // 40)
            for j in range(8):                                                # ice spray behind the runners
                dot(cv, x - dv[0] * (60 + 30 * j) + rr.uniform(-20, 20), y - dv[1] * (60 + 30 * j) - rr.uniform(0, 40), 7, flat(hexc('#ffffff')), a=0.8)
        sled(cv, x, y - 26, dv, 1.4, seed=int(off))
    snowfall(cv, lt)
    hook_text(cv, 'ICE SLIDES!', lt, y=-800, size=150, color=(154, 240, 255), pop_t=-10.0)
    return cv


def b1_tall(lt, dur, T):
    """the drop: a seven-storey stack beside the tower, a 50 degree angle marker, the sled tipping over"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#5a3aff', '#ffb0e0', vignette=0.3)
    k = ease(np.clip(lt / (dur * 0.5), 0, 1))
    for j in range(7):                                                        # stacking floors
        kk = float(np.clip(k * 7 - j, 0, 1))
        if kk > 0:
            y = 620 - j * 150 - 20 * (1 - kk)
            box(cv, 330, y, 150, 66, ramp(['#ff7a6a', '#ffd21a', '#2ad8a8', '#6ab0ff', '#ff8ad0', '#9a7aff', '#ffb050'][j]), r=10, ow=4, alpha=kk)
            label(cv, str(j + 1), 330, y, 70, WHT, a=kk)
    line(cv, [(-500, -420), (-130, -420)], 40, ICE, ow=4)
    line(cv, [(-130, -420), (300, 700)], 50, ICE, ow=4)
    for x in (-460, -300, -160):
        line(cv, [(x, -400), (x, 760)], 14, WOOD, ow=3)
    th = np.linspace(0, np.radians(69), 20)                                   # the angle marker
    arc_ = [(-130 + 150 * np.cos(t), -420 + 150 * np.sin(t)) for t in th]
    line(cv, arc_, 10, flat(hexc('#ffd21a')))
    label(cv, '50°', -40, -170, 80, (255, 236, 80))
    tip = float(np.clip((lt - dur * 0.45) / 0.5, 0, 1))                         # the sled tips over the edge
    P = Path([(-420, -420), (-130, -420), (300, 700)])
    d = 160 + 450 * tip * tip
    x, y, dv = P.at(d)
    sled(cv, x, y - 24, dv, 1.0, seed=3)
    hook_text(cv, '7 STORIES', lt, y=-800, size=150, color=(255, 236, 80), pop_t=0.1)
    return cv


MTN = Path(smooth([(-640, -520), (-200, -420), (300, -300), (520, -120), (100, 60), (-420, 200), (-560, 380), (-100, 520), (700, 640)]))


def b2_coal(lt, dur, T):
    """a Pennsylvania mountain railroad: a coal car rolls downhill, then the same track carries cheering riders"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff9a3a', '#ffe0a0', vignette=0.25)
    pts = [(-700, 900), (-700, -500), (-300, -660), (100, -560), (500, -700), (700, -560), (700, 900)]
    cv.shape(poly(pts), pbox(pts, 4), ramp('#3ab86a', '#1a7a4a', '#7af0a0'), ow=5)
    for j in range(9):                                                        # pine trees
        x, y = -520 + (j * 157) % 1000, -420 + (j * 263) % 1100
        tp = [(x, y - 90), (x + 44, y + 20), (x - 44, y + 20)]
        cv.shape(poly(tp), pbox(tp, 4), ramp('#1a8a4a', '#0a5a2a', '#3ac86a'), ow=3)
    track(cv, [tuple(p) for p in MTN.p], 14)
    k = float(np.clip(lt / dur, 0, 1))
    fun = lt > dur * 0.42
    d = MTN.L * (0.05 + 0.9 * ((k * 2.2) % 1 if not fun else (k - 0.42) / 0.58 * 0.95))
    x, y, dv = MTN.at(d)
    if not fun:                                                               # coal car: a heap of black lumps
        car(cv, x, y, dv, 1.1, ramp('#8a6a4a', '#5a3a2a', '#b08a6a'), riders=0)
        rr = np.random.default_rng(4)
        for j in range(7):
            ox, oy = rr.uniform(-48, 48), rr.uniform(-80, -60)
            disc(cv, x + ox * dv[0] - oy * dv[1] * -1, y + ox * dv[1] + oy * 1.0, 16, COAL, ow=2)
        slabel(cv, 'COAL', 0, -800, 130, (60, 60, 70))
    else:
        car(cv, x, y, dv, 1.1, TEAL, riders=2, arms=1.0, seed=2)
        speedlines(cv, x, y - 40, dv, 0.8)
        hook_text(cv, 'FOR FUN!', lt, y=-800, size=150, color=(255, 255, 255), pop_t=dur * 0.42)
    sbadge(cv, 'PENNSYLVANIA', 720, (255, 236, 80))
    return cv


COAST = Path([(x, 260 - 70 * np.cos(x / 90) - (x + 600) * 0.12) for x in np.linspace(-640, 640, 160)])


def b3_coney(lt, dur, T):
    """Coney Island 1884: a gentle wooden switchback by the sea, a slow car, 6 MPH, a nickel"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ab8ff', '#c8f4ff', vignette=0.2)
    box(cv, 0, 760, 900, 320, ramp('#ffd890', '#e8b860', '#fff0c0'), r=0, ow=0, shadow=0)   # sand
    for j in range(3):                                                        # sea and waves
        y = 470 + j * 34
        pts = [(x, y + 10 * np.sin(x / 60 + T * 2 + j)) for x in np.linspace(-700, 700, 60)]
        line(cv, pts, 28, ramp(['#2a8aff', '#4aa8ff', '#8ad0ff'][j]))
    track(cv, [tuple(p) for p in COAST.p], 14, posts=560)
    d = COAST.L * (0.05 + 0.75 * lt / dur)
    rider_on(cv, COAST, d, 1.3, ramp('#e2483d'), 2, arms=0.3, seed=5)
    box(cv, 0, -500, 150, 150, ramp('#1a1a28'), r=150, ow=6)                  # the speedometer, crawling
    ang = np.radians(-200 + 40 + 6 * np.sin(T * 3))
    line(cv, [(0, -500), (110 * np.cos(ang), -500 + 110 * np.sin(ang))], 12, ramp('#ff5a4a'), ow=2)
    label(cv, '6 MPH', 0, -430, 64, WHT, stroke=0)
    ck = float(np.clip((lt - dur * 0.6) / 0.3, 0, 1))
    if ck > 0:                                                                # the nickel pops in
        y = -180 - 40 * np.sin(np.pi * ck)
        disc(cv, 300, y, 100 * ease(ck), ramp('#d8d8e0', '#9a9aa8', '#ffffff'), ow=5)
        label(cv, '5¢', 300, y, 90 * ease(ck), (60, 60, 70), stroke=0)
    sbadge(cv, '1884', -790, (255, 236, 80))
    slabel(cv, 'CONEY ISLAND', 0, -660, 80, WHT)
    return cv


def b4_flip(lt, dur, T):
    """1895: a car rides into a perfect circle and goes upside down"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff3a8a', '#ffd06a', vignette=0.25)
    box(cv, 0, 800, 900, 260, ramp('#ffd890', '#e8b860', '#fff0c0'), r=0, ow=0, shadow=0)
    R = 260
    lp = loop_pts(0, 480, R, 0.0)
    for x, y in lp[::8]:
        if y < 470:
            line(cv, [(x, y), (x, 540)], 10, WOOD, ow=3)
    track(cv, [(-700, 480)] + lp + [(700, 480)], 16, col=RAIL)
    P = Path([(-700, 480)] + lp + [(700, 480)])
    tau = lt * 0.85
    d = min(tau * 650, P.L - 10)
    lead = 700
    if d > lead:                                                              # inside the loop: slower near the top
        sub = Path(lp)
        dd = loop_ride(sub, R, (d - lead) / 650 * 0.9)
        d = lead + dd if (d - lead) / 650 * 0.9 < 2.2 else d
    rider_on(cv, P, d, 1.3, ramp('#2a8aff'), 2, arms=1.0, seed=6, lines=0.6)
    sbadge(cv, '1895', -560, (255, 255, 255))
    hook_text(cv, 'UPSIDE DOWN!', lt, y=-800, size=130, color=(255, 255, 255), pop_t=dur * 0.45)
    return cv


def b5_slam(lt, dur, T):
    """the tiny circle: 6x your weight at the bottom, then a rider walks off holding his neck"""
    k_out = float(np.clip((lt - dur * 0.5) / 0.4, 0, 1))
    sx_, sy_ = shake(lt, 0.2, 26, 0.5, 45)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#ff3a3a', '#5a0a3a', vignette=0.4)
    if k_out < 1:                                                             # the slam: car squashed at the bottom
        a = 1 - k_out
        sq = 1 - 0.18 * np.exp(-max(lt - 0.2, 0) * 3) * (lt > 0.2)
        line(cv, [(-700, 300), (700, 300)], 18, RAIL, ow=3, a=a)
        car(cv, 0, 300, np.array([1.0, 0.0]), 2.2 * sq, ramp('#2a8aff'), 2, arms=0.2, seed=6)
        for j in range(6):                                                    # the force pushing down
            x = -380 + j * 152
            y0 = -320 + 40 * np.sin(T * 8 + j)
            line(cv, [(x, y0), (x, y0 + 200)], 30, ramp('#ffd21a'), ow=4, a=a)
            pts = [(x - 44, y0 + 190), (x, y0 + 260), (x + 44, y0 + 190)]
            cv.shape(poly(pts), pbox(pts, 6), ramp('#ffd21a'), ow=4, alpha=a)
        hook_text(cv, '6X WEIGHT', lt, y=-800, size=150, color=(255, 236, 80), pop_t=0.2, dur=dur * 0.5 - 0.2)
    if k_out > 0:                                                             # walking off, hand on the neck
        x = -500 + 500 * ease(k_out) + 40 * max(lt - dur * 0.9, 0)
        guy(cv, x, 820, 0.85, face='pain', arms=(reach(-1, -30, -700, bend=1), (12, 0)), tilt_head=-8)
        if k_out > 0.6:
            for j in range(3):                                                # little pain stars by the neck
                a_ = T * 4 + j * 2.1
                dot(cv, x - 40 + 90 * np.cos(a_), 820 - 600 + 40 * np.sin(a_), 12, flat(hexc('#ffec50')))
        hook_text(cv, 'HURT NECKS', lt, y=-800, size=150, color=(255, 160, 150), pop_t=dur * 0.5)
    return cv


def b6_problem(lt, dur, T):
    """why a circle hurts: it must be entered super fast, and the curve hits all at once"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a2a6a', '#0a0a2a', vignette=0.35)
    R = 300
    lp = loop_pts(0, 420, R, 0.0)
    P = Path([(-800, 420)] + lp + [(800, 420)])
    track(cv, [(-800, 420)] + lp + [(800, 420)], 16, col=ramp('#8ab0ff'), tcol=ramp('#4a6aaa'))
    k = (lt * 0.5) % 1                                                        # the car rushing in, over and over
    d = 100 + k * 1500
    if d > 900:
        d = 900 + loop_ride(Path(lp), R, (d - 900) / 650)
    rider_on(cv, P, d, 1.3, STEEL, 2, arms=1.0, seed=7, lines=1.0)
    g = 0.5 + 0.5 * np.sin(T * 6)                                             # the sudden hit, marked at the bottom of the loop
    cv.glow(circle(60, 420, 60), (-200, 200, 320, 640), '#ff3a3a', 90, 0.6 + 0.4 * g)
    label(cv, 'BAM', 60, 560, 90, (255, 90, 80))
    box(cv, -260, -520, 120, 120, ramp('#1a1a28'), r=120, ow=6)               # speedometer pinned
    ang = np.radians(-30 + 6 * np.sin(T * 20))
    line(cv, [(-260, -520), (-260 + 90 * np.cos(ang), -520 + 90 * np.sin(ang))], 12, ramp('#ff5a4a'), ow=2)
    label(cv, 'FAST', -260, -450, 56, WHT, stroke=0)
    slabel(cv, 'TOO FAST', 180, -500, 90, (255, 236, 80))
    hook_text(cv, 'THE PROBLEM', lt, y=-800, size=130, color=(255, 255, 255), pop_t=0.1)
    return cv


def b7_shape(lt, dur, T):
    """engineers squeeze the circle: tight at the top, wide at the bottom"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad8a8', '#0a5a6a', vignette=0.3)
    m = ease(np.clip((lt - 0.6) / (dur * 0.45), 0, 1))
    R = 280
    if m < 1:                                                                 # the old circle, ghosted
        line(cv, loop_pts(0, 520, R, 0.0), 10, flat(hexc('#ffffff')), a=0.35 * (1 - m * 0.5))
    lp = loop_pts(0, 520, R, m)
    track(cv, [(-800, 520)] + lp + [(800, 520)], 18, col=STEEL, tcol=ramp('#ffffff'))
    hands = 1 - m                                                             # two big squeeze arrows
    for sd in (-1, 1):
        x = sd * (420 - 120 * m)
        pts = [(x, -120), (x - sd * 70, -60), (x, 0)]
        cv.shape(poly(pts), pbox(pts, 6), ramp('#ffd21a'), ow=4)
        line(cv, [(x + sd * 130, -60), (x - sd * 30, -60)], 26, ramp('#ffd21a'), ow=4)
    if m > 0.6:
        a = float(np.clip((m - 0.6) / 0.3, 0, 1))
        slabel(cv, 'TIGHT', 0, -460, 90, (255, 236, 80), a=a)
        slabel(cv, 'SLOW', 0, -370, 60, WHT, a=a)
        slabel(cv, 'WIDE', 0, 640, 90, (255, 236, 80), a=a)
        slabel(cv, 'FAST', 0, 730, 60, WHT, a=a)
    hook_text(cv, 'NEW SHAPE', lt, y=-800, size=140, color=(255, 255, 255), pop_t=0.1)
    return cv


def b8_smooth(lt, dur, T):
    """a car glides around the teardrop with a steady green force meter; then 1976 in California"""
    cv = Canvas(0, 0, 1.0)
    cal = lt > dur * 0.5
    cv.background('#ff8a3a' if cal else '#3a8aff', '#ffe08a' if cal else '#b8e8ff', vignette=0.25)
    if cal:
        palm(cv, -400, 820, 1.2); palm(cv, 420, 820, 1.0)
    box(cv, 0, 860, 900, 200, ramp('#ffd890') if cal else ramp('#5ac86a'), r=0, ow=0, shadow=0)
    R = 260
    lp = loop_pts(0, 620, R, 1.0)
    P = Path([(-800, 620)] + lp + [(800, 620)])
    for x, y in lp[::10]:
        line(cv, [(x, y), (x, 760)], 10, ramp('#c8ccd8'), ow=3, a=0.8)
    track(cv, [(-800, 620)] + lp + [(800, 620)], 18, col=STEEL, tcol=ramp('#ffffff'))
    k = (lt * 0.42) % 1
    d = 200 + k * 1800
    if d > 800:
        d = 800 + loop_ride(Path(lp), R, (d - 800) / 700)
    rider_on(cv, P, min(d, P.L - 5), 1.3, TEAL, 2, arms=1.0, seed=8, lines=0.5)
    box(cv, 300, -430, 50, 170, ramp('#1a1a28'), r=20, ow=5)                  # the force meter: steady
    lvl = 0.45 + 0.03 * np.sin(T * 3)
    box(cv, 300, -430 + 160 * (1 - lvl), 38, 160 * lvl, ramp('#2aff8a'), r=14, ow=0, shadow=0)
    slabel(cv, 'SMOOTH', -140, -430, 100, (154, 255, 190))
    if cal:
        sbadge(cv, '1976', -200, (255, 255, 255))
        hook_text(cv, 'CALIFORNIA', lt, y=-800, size=140, color=(255, 236, 80), pop_t=dur * 0.5)
    return cv


def b9_tear(lt, dur, T):
    """payoff: a big modern coaster, the teardrop glowing; every loop shaped by a ride that hurt necks"""
    z = 1.0 + 0.06 * ease(np.clip(lt / dur, 0, 1))
    cv = Canvas(0, 60, z)
    cv.background('#7a3aff', '#ff7ad0', vignette=0.25)
    for j in range(10):                                                       # light beams
        a = -2.4 + j * 0.18 + 0.1 * np.sin(T + j)
        line(cv, [(0, 900), (1400 * np.cos(a), 900 + 1400 * np.sin(a))], 30, flat(hexc('#ffffff')), a=0.12)
    box(cv, 0, 900, 900, 200, ramp('#2a1a4a'), r=0, ow=0, shadow=0)
    R = 300
    lp = loop_pts(0, 640, R, 1.0)
    P = Path([(-800, 640)] + lp + [(800, 640)])
    g = 0.7 + 0.3 * np.sin(T * 4)
    cv.glow(polyline(lp, 30), (-600, -500, 600, 800), '#ffd21a', 80, g)
    for x, y in lp[::10]:
        line(cv, [(x, y), (x, 780)], 12, ramp('#c8ccd8'), ow=3)
    track(cv, [(-800, 640)] + lp + [(800, 640)], 20, col=STEEL, tcol=ramp('#ffffff'))
    k = (lt * 0.4) % 1
    d = 150 + k * 1900
    if d > 800:
        d = 800 + loop_ride(Path(lp), R, (d - 800) / 700)
    rider_on(cv, P, min(d, P.L - 5), 1.35, TEAL, 2, arms=1.0, seed=9, lines=0.6)
    hook_text(cv, 'TEARDROP!', lt, y=-800, size=160, color=(255, 236, 80), pop_t=0.3)
    if lt > dur * 0.45:
        slabel(cv, 'THANKS, SORE NECKS', 0, -640, 80, WHT)
    return cv


BEATS = [hype(b0_ice, (0.6,), speed=True), hype(b1_tall, (-0.5,)), hype(b2_coal, (-0.42,)), hype(b3_coney, (-0.6,)),
         hype(b4_flip, (-0.45,), speed=True), hype(b5_slam, (0.2, -0.5)), hype(b6_problem), hype(b7_shape, (-0.55,)),
         hype(b8_smooth, (-0.5,)), hype(b9_tear, (0.3, -0.45))]

if __name__ == '__main__':
    run(BEATS)
