#!/usr/bin/env python3
"""New Year 2027: who hits midnight first and last, and how to celebrate it twice. 25-30 s, motion first.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on fireworks already bursting over a tiny Pacific island at midnight, the crowd cheering.
Then: it's Kiritimati (Christmas Island), Kiribati; in 1995 Kiribati bent the date line so the whole country shares one day;
the last people to hit midnight are in American Samoa, 25 hours later; payoff: Samoa, about 100 miles away, is one of the
first, so you can ring in 2027 there, take a 35-minute flight east, land back in 2026 and count down again.
Facts: National Geographic (Kiritimati first; 1995 date-line move so all islands share the same day; Niue and American Samoa
the last inhabited places). Mappr (Kiritimati 10:00 UTC Dec 31, American Samoa 11:00 UTC Jan 1 = 25 hours). One Mile at a
Time / Aviation A2Z (airports 93 miles apart, flight about 35 minutes, back 24 hours). CNN (101 miles apart).
No real people or brands are shown."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect
from loophist import palm
from gimli import plane

SEA = ramp('#1a4a8a', '#0a2a5a', '#3a7ac0')
SEA_N = ramp('#0e2450', '#06122e', '#1e3a78')
SAND = ramp('#f4dca0', '#c8a868', '#fff0c8')
SAND_N = ramp('#8a7a5a', '#5a4a34', '#b0a07a')
LAND = ramp('#3aa86a', '#1e7a44', '#6ad89a')
GOLD = (255, 220, 60)
WHITE = (255, 255, 255)
FW = ['#ff3a5a', '#ffd21a', '#3af0ff', '#b46aff', '#6aff7a', '#ff8a2a']


def sky_night(cv, T, stars=30):
    cv.background('#06102e', '#2a1a5a', vignette=0.35)
    for j in range(stars):
        dot(cv, -540 + (j * 157) % 1080, -960 + (j * 89) % 700, 4, flat(hexc('#ffffff')), a=0.3 + 0.3 * np.sin(T * 2 + j))


def firework(cv, x, y, u, col, r=260, n=18, seed=0):
    """one burst, u = 0..1 through its life (rises for u<0.25, then bursts and falls)"""
    if u < 0 or u >= 1:
        return
    if u < 0.25:                                                              # the rocket going up, with a trail
        k = u / 0.25
        yy = 900 - (900 - y) * ease(k)
        line(cv, [(x, yy), (x + 6, yy + 120)], 6, flat(hexc('#fff4c8')), a=0.8)
        disc(cv, x, yy, 10, ramp('#fff8e0'), ow=0, shadow=0)
        return
    k = (u - 0.25) / 0.75
    rr = r * (1 - (1 - k) ** 3)
    fall = 160 * k * k
    a = (1 - k) ** 0.7
    if k < 0.25:
        cv.glow(circle(x, y, 40), (x - r * 1.4, y - r * 1.4, x + r * 1.4, y + r * 1.4), col, r * 0.9, 0.6 * (1 - k / 0.25))
    for m in range(n):
        ang = m / n * 2 * np.pi + seed
        px, py = x + rr * np.cos(ang), y + rr * np.sin(ang) + fall
        tx, ty = x + rr * 0.72 * np.cos(ang), y + rr * 0.72 * np.sin(ang) + fall * 0.8
        line(cv, [(tx, ty), (px, py)], 7, flat(hexc(col)), a=a)
        disc(cv, px, py, 9 * (1 - 0.5 * k), ramp('#ffffff'), ow=0, shadow=0, alpha=a)


def show(cv, T, xs=(-300, 260, -40, 380, -420), ys=(-560, -660, -420, -480, -360), period=1.6, r=260):
    for j, (x, y) in enumerate(zip(xs, ys)):
        u = ((T + j * period / len(xs) * 1.7) % period) / period
        firework(cv, x, y, u, FW[j % len(FW)], r=r * (0.8 + 0.2 * (j % 3)), seed=j)


def sea_line(cv, T, y0, rmp=SEA_N, amp=10):
    pts = [(-700, y0)] + [(x, y0 + amp * np.sin(x / 60 + T * 3)) for x in np.linspace(-700, 700, 30)] + [(700, 960), (-700, 960)]
    cv.shape(poly(pts), pbox(pts, 6), rmp, ow=4)


def atoll(cv, x, y, w, T, rmp=SAND_N, palms=2, s=0.8):
    cv.shape(ellipse(x, y, w, 60), (x - w - 10, y - 70, x + w + 10, y + 70), rmp, ow=5)
    for j in range(palms):
        palm(cv, x - w * 0.5 + j * w / max(palms - 1, 1) * 1.0, y - 20, s * (0.9 + 0.15 * (j % 2)))


RL, RR = reach(-1, -210, -620), reach(1, 210, -620)


def crowd(cv, T, y=560, n=7, x0=-480, dx=160, s=0.32, cheer=1.0):
    shirts = ['#e2483d', '#2a8aff', '#ffd21a', '#6ad89a', '#b46aff', '#ff8a2a', '#3af0ff']
    for j in range(n):
        bob = 18 * abs(np.sin(T * 6 + j * 1.3)) * cheer
        up = 0.5 + 0.5 * np.sin(T * 6 + j)
        arms = (reach_move(-1, up, (-160, -830), rest=RL), reach_move(1, 1 - up, (160, -830), rest=RR))
        guy(cv, x0 + j * dx, y - bob, s, face='shock' if j % 3 == 0 else 'calm', arms=arms,
            shirt=ramp(shirts[j % 7]), woman=(j % 2 == 1), legs=False)


def year_text(cv, txt, x, y, size, col=GOLD, a=1.0):
    label(cv, txt, x, y, size, col, a=a)


def map_sea(cv, T):
    cv.background('#1a5aa0', '#0a2a5a', vignette=0.3)
    for j in range(10):                                                       # waves on the map sea
        x = -560 + (j * 131) % 1120
        y = -700 + (j * 197) % 1300
        line(cv, [(x, y), (x + 30, y - 10 + 6 * np.sin(T * 3 + j)), (x + 60, y)], 5, flat(hexc('#6aa8e8')), a=0.5)


def isle(cv, x, y, r, rmp=LAND):
    disc(cv, x, y, r, SAND, ow=4)
    disc(cv, x, y, r * 0.7, rmp, ow=0, shadow=0)


def date_line(cv, pts, k=1.0, col='#ff3a5a'):
    """dashed red line along pts, drawn up to fraction k"""
    seg = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = np.hypot(x1 - x0, y1 - y0)
        for t in np.arange(0, L, 46):
            seg.append(((x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L), (x0 + (x1 - x0) * min(t + 26, L) / L, y0 + (y1 - y0) * min(t + 26, L) / L)))
    for a, b in seg[:int(len(seg) * k)]:
        line(cv, [a, b], 12, flat(hexc(col)), ow=2)


# ---------------------------------------------------------------- beats
def b0_first(lt, dur, T):
    """Frame one: fireworks already bursting over a tiny Pacific island at midnight, the crowd cheering. Runs on lt only."""
    z = 1.0 + 0.04 * np.sin(lt * 0.9)
    cv = Canvas(8 * np.sin(lt * 0.7), 0, z)
    sky_night(cv, lt)
    show(cv, lt + 0.9)
    k = 1.0 + 0.06 * np.sin(lt * 8)
    year_text(cv, '2027', 0, -330, 230 * k)
    sea_line(cv, lt, 130)
    for j in range(5):                                                        # firework colours reflected on the sea
        x = -400 + j * 200
        line(cv, [(x, 520 + 60 * (j % 2)), (x + 90, 520 + 60 * (j % 2))], 10, flat(hexc(FW[j])), a=0.5 + 0.3 * np.sin(lt * 4 + j))
    atoll(cv, 0, 230, 560, lt, palms=3, s=0.8)
    crowd(cv, lt, y=300)
    hook_text(cv, 'FIRST TO 2027!', lt, y=-800, size=120, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_where(lt, dur, T):
    z = 1.0 + 0.6 * (1 - ease(np.clip(lt / 0.8, 0, 1)))                       # pull back from the island to the map
    cv = Canvas(260, -120, z)
    map_sea(cv, T)
    isle(cv, -380, 80, 34)                                                    # Kiribati's three island groups
    isle(cv, -300, 150, 28)
    isle(cv, -60, 230, 26)
    isle(cv, 20, 290, 24)
    isle(cv, 260, -120, 80)                                                   # Kiritimati, the big one
    p = 0.5 + 0.5 * np.sin(T * 6)
    cv.glow(circle(260, -120, 90), (60, -320, 460, 80), '#ffd21a', 120, 0.35 + 0.2 * p)
    disc(cv, 260, -300 - 10 * p, 50, ramp('#ff3a5a', '#c01a3a', '#ff8a9a'), ow=5)     # map pin
    tri = [(220, -280 - 10 * p), (300, -280 - 10 * p), (260, -200 - 10 * p)]
    cv.shape(poly(tri), pbox(tri, 4), ramp('#ff3a5a', '#c01a3a', '#ff8a9a'), ow=5)
    disc(cv, 260, -300 - 10 * p, 18, ramp('#ffffff'), ow=0, shadow=0)
    show(cv, T, xs=(180, 360), ys=(-460, -520), period=1.2, r=110)
    slabel(cv, 'CHRISTMAS ISLAND', 0, -300, 82, WHITE)
    sbadge(cv, 'KIRIBATI', 600, (255, 236, 80))
    return cv


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def b2_bend(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    map_sea(cv, T)
    groups = ((-320, -200, 30), (-360, -120, 26), (-280, -60, 24),          # west group
              (60, 60, 26), (110, 120, 22),                                   # middle group
              (330, -260, 30), (380, -160, 24), (350, -60, 22))               # east group (Kiritimati)
    for x, y, r in groups:
        isle(cv, x, y, r)
    k = ease(np.clip((lt - 1.0) / 1.6, 0, 1))                                 # the line bends east around the islands
    straight = [(-60, -760), (-60, -400), (-60, 0), (-60, 400), (-60, 760)]
    bent = [(-60, -760), (-60, -400), (520, -330), (520, 220), (-60, 300), (-60, 760)]
    if k <= 0:
        date_line(cv, straight, min(1.0, lt / 0.6))
    else:
        mid = [straight[0], straight[1],
               (-60 + 580 * k, -400 + 70 * k), (-60 + 580 * k, 0 + 220 * k), (-60, 300 + 100 * (1 - k)), straight[4]]
        date_line(cv, mid)
    flip = k > 0.6
    for x, y, r in groups[5:]:                                                # east islands switch to the same day
        if flip:
            cv.glow(circle(x, y, r), (x - 120, y - 120, x + 120, y + 120), '#ffd21a', 70, 0.5)
    lab = 'SAME DAY!' if flip else 'TWO DAYS'
    label(cv, lab, 0, 620, 100, (255, 236, 80) if flip else (255, 190, 180))
    label(cv, 'DATE LINE', -250, -470, 70, (255, 120, 140))
    year_text(cv, '1995', 0, -630, 130, WHITE, a=1.0)
    hook_text(cv, 'BENT THE LINE', lt, y=-800, size=120, color=(255, 236, 80), pop_t=1.0)
    return cv


def b3_last(lt, dur, T):
    """midnight sweeps west across time-zone strips: each lights with fireworks, the last one is American Samoa"""
    cv = Canvas(0, 0, 1.0)
    sky_night(cv, T, stars=16)
    n = 8
    k = np.clip(lt / (dur * 0.72), 0, 1)
    lit = k * n
    for j in range(n):                                                        # strips from right (first) to left (last)
        x = 420 - j * 120
        on = lit > j
        col = ramp('#3a2a8a', '#1a1050', '#5a4ab0') if not on else ramp('#ffb020', '#c06010', '#ffe08a')
        box(cv, x, 0, 54, 420, col, r=14, ow=4, alpha=0.95)
        if on:
            firework(cv, x, -260, 0.25 + 0.75 * (((lit - j) * 0.7) % 1), FW[j % 6], r=90, n=12, seed=j)
            label(cv, '12', x, 0, 60, (60, 30, 10), stroke=0)
    last = n - 1
    x_last = 420 - last * 120
    if lit > last:
        cv.glow(circle(x_last, 0, 80), (x_last - 260, -300, x_last + 260, 300), '#ffd21a', 160, 0.6)
    arrow_k = 0.5 + 0.5 * np.sin(T * 8)
    line(cv, [(380 - 760 * k, -470), (340 - 760 * k - 30 * arrow_k, -470)], 16, flat(hexc('#ffffff')), ow=3)
    label(cv, '25 HOURS', 0, -620, 130, (255, 236, 80))
    if k > 0.9:
        label(cv, 'AMERICAN SAMOA', 0, 560, 82, WHITE)
    hook_text(cv, 'LAST ONES', lt, y=-800, size=140, color=(255, 255, 255), pop_t=dur * 0.72)
    return cv


def two_islands(cv, T, left_year, right_year, fw_left=True, fw_right=False, line_k=1.0):
    map_sea(cv, T)
    isle(cv, -300, 0, 170)                                                    # Samoa (west)
    isle(cv, -120, 120, 70)
    isle(cv, 320, 40, 110)                                                    # American Samoa (east)
    date_line(cv, [(60, -760), (60, 760)], line_k)
    if fw_left:
        show(cv, T, xs=(-380, -200), ys=(-340, -420), period=1.3, r=130)
    if fw_right:
        show(cv, T + 0.3, xs=(260, 420), ys=(-340, -420), period=1.3, r=130)
    label(cv, 'SAMOA', -260, 230, 76, WHITE)
    label(cv, 'AM. SAMOA', 320, 220, 66, WHITE)
    year_text(cv, left_year, -260, -150, 110, GOLD)
    year_text(cv, right_year, 320, -150, 110, (190, 200, 255))


def b4_neighbor(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.04 * ease(np.clip(lt / dur, 0, 1)))
    k = ease(np.clip(lt / 0.5, 0, 1))
    two_islands(cv, T, '2027', '2026', line_k=k)
    m = ease(np.clip((lt - 1.4) / 0.6, 0, 1))
    if m > 0:                                                                 # the 100 mile arrow
        line(cv, [(-120, 520), (-120 + 400 * m, 520)], 14, flat(hexc('#ffffff')), ow=3)
        label(cv, '100 MILES', 80, 620, 90 * m, (255, 236, 80))
    hook_text(cv, 'A DAY APART', lt, y=-800, size=130, color=(255, 236, 80), pop_t=1.4)
    return cv


def b5_flight(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    two_islands(cv, T, '2027', '2026', fw_left=lt < dur * 0.4, line_k=1.0)
    f = ease(np.clip((lt - 0.3) / (dur * 0.6), 0, 1))                        # the hop east across the line
    px = -300 + 620 * f
    py = -560 + 80 * np.sin(np.pi * f) * -1 + 30 * np.sin(T * 4) * 0.2
    plane(cv, px, py, 0.32, deg=-4 * np.cos(np.pi * f), eng=(1, 1), t=T)
    for j in range(6):                                                        # speed streaks behind it
        u = (T * 2 + j / 6) % 1
        line(cv, [(px - 160 - 220 * u, py - 20 + 12 * j - 30), (px - 100 - 220 * u, py - 20 + 12 * j - 30)], 5,
             flat(hexc('#ffffff')), a=0.6 * (1 - u))
    badge(cv, '35 MIN', y=-680, col=(255, 236, 80))
    c = ease(np.clip((f - 0.45) / 0.3, 0, 1))                                 # calendar flips back a year
    yr = '2027' if c < 0.5 else '2026'
    sq = abs(1 - 2 * c)
    box(cv, 0, 560, 230, 120 * max(sq, 0.08), ramp('#ffffff', '#e0e0e8', '#ffffff'), r=20, ow=5)
    if sq > 0.3:
        label(cv, yr, 0, 560, 150 * sq, (200, 40, 50) if yr == '2026' else (40, 40, 60), stroke=0)
    hook_text(cv, 'BACK IN TIME', lt, y=-820, size=120, color=(255, 255, 255), pop_t=dur * 0.6)
    return cv


def b6_again(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.06 * ease(np.clip(lt / dur, 0, 1)))
    sky_night(cv, T)
    show(cv, T * 1.3, r=300)
    sea_line(cv, T, 130)
    atoll(cv, 0, 230, 560, T, palms=3, s=0.8)
    crowd(cv, T, y=300, cheer=1.3)
    n = 3 - int(np.clip(lt / (dur * 0.3), 0, 3))
    txt = str(n) if n > 0 else '2027 x2!'
    pk = (lt % (dur * 0.3)) / (dur * 0.3)
    label(cv, txt, 0, -380, (220 if n > 0 else 160) * (1.3 - 0.3 * ease(pk)), GOLD)
    hook_text(cv, 'DO IT AGAIN', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.0)
    return cv


BEATS = [hype(b0_first, (0.4,)), hype(b1_where, (0.6,)), hype(b2_bend, (-0.5,)), hype(b3_last, (-0.72,)),
         hype(b4_neighbor, (1.4,)), hype(b5_flight, (-0.6,)), hype(b6_again, (0.0, -0.9))]

if __name__ == '__main__':
    run(BEATS)
