#!/usr/bin/env python3
"""Christmas baby pygmy hippo (Metro Richmond Zoo, born Dec 21 2026) - top searched baby story of Dec 24-25 2026. ~26 s.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on the baby hippo already bouncing and splashing into his pool under Christmas lights.
Then: pygmy hippo, born Dec 21 at a zoo in Virginia; big sister Poppy went viral like Moo Deng; fewer than 2,500 left in the
wild; pink skin goo that works like sunscreen; payoff: most pygmy hippos in American zoos come from one hippo, Billy, a gift to
President Calvin Coolidge in 1927, who had 23 babies.
Facts: ABC News Dec 24 2026 (born Dec 21 at Metro Richmond Zoo, Moseley, Virginia; 13 pounds at a neonatal exam; Poppy drew
comparisons to Moo Deng; fewer than 2,500 left in the wild). San Diego Zoo (pink fluid helps protect skin from sunburn).
Smithsonian via Axios, Pittsburgh Zoo, Wikipedia (Billy, gifted to Coolidge by Harvey Firestone in 1927, common ancestor of most
pygmy hippos in American zoos, sired 23 calves). Coolidge is shown only as a generic man in a suit; no real likeness."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect

HIP = ramp('#8a7890', '#54465c', '#b8a6bc')
HIP_B = ramp('#a896a8', '#76627a', '#d0c0d0')
SNOUT = ramp('#d89aa8', '#a86a7a', '#f4c4cc')
POOL = ramp('#3ab0d8', '#1a7aa8', '#8ae0ff')
TILE = ramp('#e8e0d0', '#b8ac98', '#fff8ea')
SEPIA = ramp('#c8a878', '#8a6a44', '#ecd4a8')
GOLD = (255, 220, 60)
WHITE = (255, 255, 255)
XMAS = ['#ff3a3a', '#3aff6a', '#ffd21a', '#3ac0ff', '#ff8ae0']


def ell(cv, x, y, rx, ry, rmp, ow=4, alpha=1.0):
    cv.shape(ellipse(x, y, rx, ry), (x - rx - 8, y - ry - 8, x + rx + 8, y + ry + 8), rmp, ow=ow, alpha=alpha)


def hippo(cv, x, y, s=1.0, d=1, T=0.0, mouth=0.0, blink=False, goo=0.0, legs=1.0, col=HIP, belly=HIP_B, hat=False):
    """a pygmy hippo seen from the side, facing d (1 = right), feet on y"""
    X = lambda px: x + d * px * s
    Y = lambda py: y + py * s
    for lx in (-120, 110):                                                   # far legs (darker)
        box(cv, X(lx + 18), Y(-40 * legs), 26 * s, 44 * s * legs + 4, ramp('#54465c'), r=12 * s, ow=4)
    ell(cv, X(0), Y(-150), 200 * s, 120 * s, col, ow=5)                      # body
    ell(cv, X(-10), Y(-100), 150 * s, 60 * s, belly, ow=0, alpha=0.55)        # belly light
    for lx in (-140, 90):                                                    # near legs
        box(cv, X(lx), Y(-36 * legs), 32 * s, 48 * s * legs + 4, col, r=14 * s, ow=4)
        ell(cv, X(lx), Y(-4), 34 * s, 10 * s, ramp('#3a3040'), ow=0)
    tail = [(X(-200), Y(-170)), (X(-228), Y(-150))]
    line(cv, tail, 10 * s, col, ow=3)
    ell(cv, X(170), Y(-200), 100 * s, 82 * s, col, ow=5)                      # head
    ell(cv, X(250), Y(-170 + 12 * mouth), 82 * s, 62 * s + 16 * s * mouth, SNOUT, ow=5)   # muzzle
    if mouth > 0.05:
        ell(cv, X(262), Y(-140 + 10 * mouth), 54 * s, 24 * s * mouth, ramp('#7a2a3a'), ow=3)
    for nx in (240, 285):                                                     # nostrils
        ell(cv, X(nx), Y(-212), 8 * s, 5 * s, ramp('#3a2030'), ow=0)
    for ex in (140, 215):                                                     # ears + eyes
        pass
    ell(cv, X(120), Y(-276), 20 * s, 14 * s, col, ow=4)                       # ear
    ell(cv, X(120), Y(-276), 10 * s, 7 * s, SNOUT, ow=0)
    if blink:
        line(cv, [(X(176), Y(-240)), (X(206), Y(-240))], 5 * s, ramp('#2a2030'))
    else:
        disc(cv, X(192), Y(-242), 17 * s, ramp('#ffffff'), ow=3)
        disc(cv, X(196), Y(-240), 9 * s, ramp('#1a1420'), ow=0, shadow=0)
        disc(cv, X(199), Y(-245), 3 * s, ramp('#ffffff'), ow=0, shadow=0)
    ell(cv, X(-40), Y(-230), 90 * s, 22 * s, ramp('#ffffff'), ow=0, alpha=0.18)  # shine on the back
    if hat:                                                                   # a little Santa hat
        flop = 10 * np.sin(T * 5)
        cone = [(X(105), Y(-268)), (X(235), Y(-268)), (X(70), Y(-400 + flop))]
        cv.shape(poly(cone), pbox(cone, 6), ramp('#e2283d', '#a01a2a', '#ff6a70'), ow=5)
        ell(cv, X(170), Y(-268), 72 * s, 20 * s, ramp('#ffffff', '#d8d8e0', '#ffffff'), ow=4)
        disc(cv, X(70), Y(-400 + flop), 22 * s, ramp('#ffffff', '#d8d8e0', '#ffffff'), ow=4)
    if goo > 0:                                                               # pink "blood sweat" beads
        for j in range(16):
            a = j * 2.4
            bx = X(-150 + (j * 37) % 330)
            by = Y(-230 + (j * 53) % 150)
            disc(cv, bx, by + 6 * s * np.sin(T * 3 + j), 9 * s * goo, ramp('#ff6a9a', '#d03a6a', '#ffc0d8'), ow=2, alpha=0.85)
            disc(cv, bx - 3 * s, by - 3 * s, 3 * s * goo, ramp('#ffffff'), ow=0, shadow=0, alpha=0.8)


def lights(cv, T, y0=-640, sag=60):
    xs = np.linspace(-600, 600, 13)
    pts = [(x, y0 + sag * np.sin((x + 600) / 1200 * np.pi * 3) ** 2) for x in xs]
    line(cv, pts, 5, ramp('#1e4a2a'), ow=0)
    for j, (x, y) in enumerate(pts):
        on = 0.55 + 0.45 * np.sin(T * 6 + j * 1.7)
        c = XMAS[j % 5]
        cv.glow(circle(x, y + 22, 12), (x - 60, y - 40, x + 60, y + 80), c, 40, 0.5 * on)
        ell(cv, x, y + 22, 11, 16, flat(hexc(c)), ow=3, alpha=0.6 + 0.4 * on)


def snow(cv, T, n=26):
    for j in range(n):
        u = (T * (0.12 + 0.03 * (j % 3)) + j / n) % 1
        dot(cv, -540 + (j * 149) % 1080 + 20 * np.sin(T + j), -960 + 1900 * u, 6, flat(hexc('#ffffff')), a=0.7)


def pool(cv, T, y0=120):
    box(cv, 0, y0 + 420, 700, 420, TILE, r=0, ow=0)                           # tiled floor
    for j in range(8):
        line(cv, [(-700 + j * 200, y0 + 10), (-700 + j * 200, 960)], 3, ramp('#c8bca8'), a=0.6)
    w = [(-700, y0 + 40)] + [(x, y0 + 40 + 10 * np.sin(x / 50 + T * 4)) for x in np.linspace(-700, 700, 30)] + [(700, 960), (-700, 960)]
    cv.shape(poly(w), pbox(w, 6), POOL, ow=4, alpha=0.92)
    for j in range(6):                                                        # light ripples
        x = -500 + j * 190 + 30 * np.sin(T * 2 + j)
        line(cv, [(x, y0 + 120 + 40 * (j % 3)), (x + 70, y0 + 120 + 40 * (j % 3))], 6, ramp('#d8f8ff'), a=0.6)


def splash(cv, x, y, k, n=12, r=180):
    if k <= 0 or k >= 1:
        return
    for j in range(n):
        a = -np.pi * (0.1 + 0.8 * j / (n - 1))
        px = x + r * k * np.cos(a) * 1.3
        py = y + r * k * np.sin(a) * 1.4 + 300 * k * k
        disc(cv, px, py, 18 * (1 - k) + 4, ramp('#e8fbff', '#9ad8f0', '#ffffff'), ow=2, alpha=1 - k)


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


# ---------------------------------------------------------------- beats
def b0_splash(lt, dur, T):
    """Frame one: the baby hippo mid-bounce, splashing into his pool under Christmas lights. Runs on lt only."""
    cv = Canvas(6 * np.sin(lt * 0.8), 0, 1.0)
    cv.background('#1a3a5a', '#3a6a8a', vignette=0.3)
    snow(cv, lt)
    for j in range(3):                                                        # wreaths on the back wall
        x = -300 + j * 300
        disc(cv, x, -380, 64, ramp('#2a8a4a', '#1a5a2a', '#4ac06a'), ow=5)
        disc(cv, x, -380, 30, ramp('#1a3a5a'), ow=3)
        disc(cv, x, -318, 14, ramp('#ff3a3a'), ow=3)
    lights(cv, lt)
    pool(cv, lt, 120)
    ph = (lt + 0.25) % 1.1                                                    # a bounce cycle: hop, land in a splash
    hop = 4 * ph / 1.1 * (1 - ph / 1.1)
    hy = 310 - 300 * hop
    hippo(cv, 40 + 30 * np.sin(lt * 1.4), hy, 0.85, 1, lt, mouth=0.5 + 0.5 * hop, blink=(lt % 2.3) < 0.1, legs=1.0, hat=True)
    w = [(-700, 260)] + [(x, 260 + 8 * np.sin(x / 40 + lt * 5)) for x in np.linspace(-700, 700, 30)] + [(700, 960), (-700, 960)]
    cv.shape(poly(w), pbox(w, 6), POOL, ow=3, alpha=0.75)                    # water over his legs
    splash(cv, 60, 260, ph / 0.55 if ph < 0.55 else 2.0)
    k = 1.0 + 0.08 * np.sin(lt * 7)
    rrect(cv, -300, -180, -0.08, 0, 0, 140 * k, 70 * k, ramp('#ffffff', '#e0e0e8', '#ffffff'))   # weight tag
    label(cv, '13 LB', -300, -180, 96 * k, (220, 40, 50), stroke=0)
    hook_text(cv, 'CHRISTMAS HIPPO!', lt, y=-800, size=96, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_virginia(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#2a7a4a', '#123a24', vignette=0.3)
    snow(cv, T, 14)
    k = ease(np.clip(lt / 0.4, 0, 1))
    box(cv, 0, -330, 240 * k, 250 * k, ramp('#ffffff', '#e8e8f0', '#ffffff'), r=26, ow=6)     # calendar
    box(cv, 0, -530 * k - 330 * (1 - k), 240 * k, 60 * k, ramp('#e2483d', '#a82a26', '#ff8070'), r=22, ow=0, shadow=0)
    label(cv, 'DEC', 0, -530, 70 * k, WHITE, stroke=0)
    label(cv, '21', 0, -290, 210 * k, (40, 40, 60), stroke=0)
    hippo(cv, -230, 250, 0.5, 1, T, blink=(T % 1.7) < 0.1, mouth=0.2, hat=True)
    m = ease(np.clip((lt - 0.8) / 0.4, 0, 1))
    disc(cv, 250, 40 - 20 * np.sin(T * 6) * m, 46 * m, ramp('#ff3a5a', '#c01a3a', '#ff8a9a'), ow=5)   # map pin
    tri = [(210, 60), (290, 60), (250, 150)]
    if m > 0.3:
        cv.shape(poly(tri), pbox(tri, 4), ramp('#ff3a5a', '#c01a3a', '#ff8a9a'), ow=5)
    sbadge(cv, 'VIRGINIA', 620, (255, 236, 80))
    return cv


def b2_sister(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff6aa8', '#6a3ac8', vignette=0.3)
    hippo(cv, -170, 250, 0.85, 1, T, blink=(T % 2.1) < 0.1)                   # big sister
    hippo(cv, 260, 250, 0.45, -1, T, mouth=0.3, blink=(T % 1.6) < 0.1, hat=True)  # the new baby
    for j in range(14):                                                       # hearts and likes floating up
        u = (T * 0.5 + j / 14) % 1
        x = -460 + (j * 71) % 920
        y = 100 - 900 * u
        c = ['#ff3a5a', '#ffd21a', '#ffffff'][j % 3]
        disc(cv, x - 12, y, 16, flat(hexc(c)), ow=3, alpha=1 - u)
        disc(cv, x + 12, y, 16, flat(hexc(c)), ow=3, alpha=1 - u)
        tri = [(x - 27, y + 6), (x + 27, y + 6), (x, y + 36)]
        cv.shape(poly(tri), pbox(tri, 4), flat(hexc(c)), ow=0, alpha=1 - u)
    label(cv, 'POPPY', -170, -170, 90, WHITE)
    k = ease(np.clip((lt - 0.6) / 0.3, 0, 1))
    rrect(cv, 0, -470, -0.06, 0, 0, 260 * k, 80 * k, ramp('#e2483d', '#a82a26', '#ff8070'))
    label(cv, 'VIRAL!', 0, -470, 110 * k, WHITE)
    hook_text(cv, 'BIG SISTER', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.6)
    return cv


def b3_wild(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a4a2a', '#0a2414', vignette=0.45)
    for j in range(9):                                                        # rainforest trunks and leaves
        x = -620 + j * 155
        box(cv, x, 0, 26, 960, ramp('#3a2a1a', '#24180c', '#5a442a'), r=0, ow=0)
        for m in range(3):
            ell(cv, x + 50 * np.sin(j + m), -700 + 200 * m + 60 * (j % 2), 120, 50, ramp('#2a7a3a', '#1a4a24', '#4ab05a'), ow=3)
    w = [(-700, 300)] + [(x, 300 + 8 * np.sin(x / 50 + T * 2)) for x in np.linspace(-700, 700, 30)] + [(700, 960), (-700, 960)]
    cv.shape(poly(w), pbox(w, 6), ramp('#2a5a4a', '#163a2e', '#4a8a6a'), ow=4)   # a swamp
    k = np.clip(lt / dur, 0, 1)
    for j in range(5):                                                        # hippos fading out one by one
        a = float(np.clip(1.6 - k * 5 + j * 0.0 - (4 - j) * 0.25, 0.08, 1))
        hippo(cv, -420 + j * 210, 300, 0.32, 1 if j % 2 else -1, T, blink=True if a < 0.5 else False)
        if a < 0.6:
            ell(cv, -420 + j * 210 + 10, 230, 90, 60, ramp('#1a4a2a'), ow=0, alpha=1 - a)
    kk = ease(np.clip(lt / 0.35, 0, 1))
    label(cv, 'UNDER', 0, -430, 80 * kk, WHITE)
    label(cv, '2,500', 0, -270, 220 * kk, GOLD)
    sbadge(cv, 'LEFT IN THE WILD', 620, (255, 190, 180))
    return cv


def b4_goo(lt, dur, T):
    cv = Canvas(0, -60, 1.0 + 0.1 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ffb040', '#ff5a7a', vignette=0.3)
    cv.glow(circle(320, -560, 120), (-100, -960, 700, -160), '#fff4a0', 220, 0.7)
    disc(cv, 320, -560, 110, ramp('#fff4a0', '#ffc020', '#ffffff'), ow=5)     # sun
    for j in range(10):
        a = j / 10 * 2 * np.pi + T * 0.5
        line(cv, [(320 + 140 * np.cos(a), -560 + 140 * np.sin(a)), (320 + 200 * np.cos(a), -560 + 200 * np.sin(a))], 12, ramp('#ffe060'), ow=3)
    hippo(cv, -60, 260, 0.95, 1, T, goo=ease(np.clip(lt / 0.6, 0, 1)), blink=(T % 1.9) < 0.1, mouth=0.15)
    for j in range(4):                                                        # sun rays bouncing off his skin
        u = (T * 1.2 + j / 4) % 1
        if u < 0.5:
            v = u / 0.5
            x0, y0 = 300 - 380 * v, -480 + 520 * v
        else:
            v = (u - 0.5) / 0.5
            x0, y0 = -80 - 360 * v, 40 - 420 * v
        line(cv, [(x0, y0), (x0 + 30, y0 - 30)], 10, ramp('#fff4a0'), ow=2, a=0.9)
    hook_text(cv, 'PINK SUNSCREEN', lt, y=-800, size=110, color=(255, 255, 255), pop_t=0.6)
    return cv


def b5_billy(lt, dur, T):
    """1927: a man in a suit gets a crate with a hippo, then the family tree spreads from that one hippo to zoos across the map"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#e8d0a0', '#a07a4a', vignette=0.45)
    t1 = dur * 0.42
    if lt < t1:
        k = ease(np.clip(lt / 0.5, 0, 1))
        guy(cv, -250, 300, 0.6, face='shock', arms=(reach(-1, -200, -560), reach(1, 220, -560)), coat=True,
            shirt=ramp('#3a3a44'), pants=ramp('#2a2a34'), legs=True)
        box(cv, 170, 160, 190, 130, ramp('#b08a5a', '#7a5a34', '#d0aa7a'), r=10, ow=6)   # the crate
        for j in range(4):
            line(cv, [(30 + j * 95, 40), (30 + j * 95, 280)], 8, ramp('#6a4a24'))
        hippo(cv, 120, 200 - 120 * k, 0.42, -1, T, mouth=0.4, blink=(T % 1.5) < 0.1)  # popping out of the crate
        box(cv, 170, 230, 190, 60, ramp('#b08a5a', '#7a5a34', '#d0aa7a'), r=6, ow=6)
        label(cv, '1927', 0, -520, 170 * k, (90, 60, 30), stroke=0)
        label(cv, 'GIFT FOR THE PRESIDENT', 0, -360, 62 * k, (90, 60, 30), stroke=0)
    else:
        u = ease(np.clip((lt - t1) / (dur * 0.45), 0, 1))
        hippo(cv, 0, -300, 0.45, 1, T, blink=(T % 1.5) < 0.1)                  # Billy at the root
        label(cv, 'BILLY', 0, -560, 100, (90, 60, 30), stroke=0)
        kids = []
        for g, (n, y) in enumerate(((3, -20), (6, 220))):
            for j in range(n):
                kids.append((g, -480 + 960 * (j + 0.5) / n, y))
        for i, (g, x, y) in enumerate(kids):
            show = np.clip(u * 2.2 - g * 1.0 - (i % 6) * 0.06, 0, 1)
            if show <= 0:
                continue
            px, py = (0, -300) if g == 0 else kids[(i - 3) // 2][1:]
            line(cv, [(px, py + 20), (px + (x - px) * show, py + 20 + (y - py) * show)], 8, ramp('#6a4a24'), a=0.8)
            if show > 0.9:
                hippo(cv, x, y + 40, 0.18 if g else 0.24, 1 if i % 2 else -1, T, blink=(T + i) % 1.8 < 0.1)
        if u > 0.6:
            label(cv, 'US ZOOS', 0, 600, 100, (90, 60, 30), stroke=0)
    hook_text(cv, 'ONE HIPPO', lt, y=-800, size=140, color=(255, 236, 80), pop_t=t1)
    return cv


def b6_babies(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#3a1a6a', '#ff5a8a', vignette=0.3)
    hippo(cv, 0, 120, 0.7, 1, T, mouth=0.4, blink=(T % 1.4) < 0.1)
    n = int(np.clip(lt / (dur * 0.75), 0, 1) * 23)
    for j in range(n):                                                        # 23 babies popping in around him
        a = j / 23 * 2 * np.pi - np.pi / 2
        r = 380 + 60 * (j % 2)
        x, y = r * np.cos(a) * 0.95 - 50, -80 + r * np.sin(a) * 0.95
        if 300 < y < 520:
            y = 560 + 40 * (j % 2)
        hippo(cv, x + 50, y + 40, 0.16, 1 if x < 0 else -1, T, blink=(T + j) % 1.9 < 0.1)
    label(cv, str(n), 0, -620, 200, GOLD)
    label(cv, 'BABIES', 0, -470, 90, WHITE)
    return cv


BEATS = [hype(b0_splash, (0.4,)), hype(b1_virginia, (0.8,)), hype(b2_sister, (0.6,)), hype(b3_wild, (0.1,)),
         hype(b4_goo, (0.6,)), hype(b5_billy, (-0.42,)), hype(b6_babies, (-0.75,))]

if __name__ == '__main__':
    run(BEATS)
