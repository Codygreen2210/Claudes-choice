#!/usr/bin/env python3
"""Peru mudslide sweeps buses into a river (San Gaban, Puno, Dec 21 2026) - incidents/disasters lane, 25-30 s, craziest moment
first. Top disaster story of Dec 22 2026 (Reuters, AP/AFP, UPI).
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits. Graphics to the rockslide-v2 standard
(layered backdrop, shading, shadows, detail on vehicles).
Opens on the mud already slamming into two lit passenger buses on a night mountain highway, pushing them toward the river.
Then: 11 p.m., high in the Andes; 600+ ft of highway swept away; people smashed bus windows to escape, others carried off by the
current; at least 23 dead, about five of them children; rain from Peru's strongest El Nino in modern records; payoff: a week
earlier the mayor had asked the government for help with landslides.
Facts: Reuters (Dec 22: at least 23 killed in Puno on Monday night; second major landslide in two weeks; El Nino, strongest since
records began in 1950). Al Jazeera/AFP (San Gaban; more than 200 m / 656 ft of a highway linking Peru and Brazil swept away;
vehicles pushed into a riverbed; mayor: some survivors smashed bus windows, others swept away by the current; about five of the
dead were children). UPI (two passenger buses among the vehicles; about 11 p.m. Monday on the Southern Interoceanic Highway; on
Dec 15 the mayor asked the central government for help with landslides). No real people or company liveries are shown."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect
from rockslide import boulder, shade, ROCK, ROCK2

MUD = ramp('#7a4a22', '#4a2a10', '#b07a44')
MUD2 = ramp('#5a3418', '#36200c', '#8a5a30')
RIVER = ramp('#4a6a8a', '#2a4060', '#7a9ab8')
NIGHT = ramp('#1a2a5a', '#0a1430', '#3a4a8a')
HILL1 = ramp('#1e3a3a', '#102424', '#2e5454')
HILL2 = ramp('#2a4a3a', '#16301e', '#3e6a54')
ROADC = ramp('#4a4a52', '#2a2a30', '#6a6a74')
BUSC = ramp('#f4f4f8', '#b8bcc8', '#ffffff')
STRIPE = ramp('#2a8aff', '#1a4ac0', '#8ac0ff')
WIN = ramp('#ffe08a', '#e0b040', '#fff4c8')
TIRE = ramp('#2a2a32', '#101014', '#4a4a54')
SKIN = ramp('#f0b48a', '#c8885a', '#ffd4b0')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def rain(cv, T, n=50, a=0.55, slant=-14):
    for j in range(n):
        u = (T * (1.6 + 0.3 * (j % 3)) + j / n) % 1
        x = -560 + (j * 151) % 1120
        y = -980 + 1960 * u
        line(cv, [(x, y), (x + slant, y + 70)], 4, flat(hexc('#b8d0ff')), a=a)


def lightning(cv, T, period=3.1, a_max=0.55):
    ph = (T % period) / period
    if ph < 0.05:
        k = 1 - ph / 0.05
        box(cv, 0, 0, 700, 1100, ramp('#e8f0ff'), r=0, ow=0, shadow=0, alpha=a_max * k)
        pts = [(-200, -960), (-160, -800), (-230, -700), (-170, -560)]
        line(cv, pts, 8, ramp('#ffffff'), ow=0, a=k)


def night_andes(cv, T):
    """stars, two layers of jagged Andes peaks with snow caps, clouds"""
    for j in range(24):
        dot(cv, -520 + (j * 157) % 1040, -940 + (j * 83) % 360, 4, flat(hexc('#ffffff')), a=0.35 + 0.3 * np.sin(T * 2 + j))
    for j, (col, base, h, snow) in enumerate(((ramp('#3a4a7a'), -260, 520, True), (HILL1, -80, 380, False))):
        xs = np.linspace(-700, 700, 15)
        ys = [base - h * (0.55 + 0.45 * abs(np.sin(x / (150 + 70 * j) + 1.3 * j))) for x in xs]
        pts = [(-700, 200)] + list(zip(xs, ys)) + [(700, 200)]
        cv.shape(poly(pts), pbox(pts, 6), col, ow=0)
        if snow:
            for x, y in zip(xs[1:-1:2], ys[1:-1:2]):
                tri = [(x, y), (x + 50, y + 60), (x - 50, y + 60)]
                cv.shape(poly(tri), pbox(tri, 4), ramp('#e8eeff'), ow=0, alpha=0.8)
    for j in range(3):                                                        # storm clouds
        cx = -400 + ((j * 420 + T * 15) % 1300) - 100
        for ox, oy, r in ((0, 0, 110), (100, -20, 90), (-110, 10, 90), (40, 30, 100)):
            disc(cv, cx + ox, -760 + 60 * j + oy, r, ramp('#4a5478', '#2a304a', '#6a7498'), ow=0, shadow=0, alpha=0.9)


def bus(cv, px, py, ang, s=1.0, dim=False):
    """an intercity bus seen from the side (front to the right), on its bottom-right corner (px, py), tilted by ang"""
    rrect(cv, px, py, ang, -280 * s, -110 * s, 280 * s, 100 * s, BUSC)
    rrect(cv, px, py, ang, -280 * s, -60 * s, 280 * s, 10 * s, STRIPE, ow=2)
    for k in range(8):                                                        # lit windows with passengers
        wx = -520 + k * 64
        rrect(cv, px, py, ang, wx * s, -140 * s, 26 * s, 26 * s, ramp('#5a6a8a') if dim else WIN, ow=3)
        h = rot(px, py, ang, [(wx * s, -134 * s)])[0]
        disc(cv, h[0], h[1], 10 * s, ramp('#4a3a2a'), ow=0, shadow=0, alpha=0.6)
    rrect(cv, px, py, ang, -30 * s, -140 * s, 26 * s, 50 * s, ramp('#8ab0d8'), ow=3)        # windshield edge
    l_ = rot(px, py, ang, [(-8 * s, -40 * s)])[0]
    cv.glow(circle(l_[0], l_[1], 14 * s), (l_[0] - 200 * s, l_[1] - 80 * s, l_[0] + 260 * s, l_[1] + 80 * s), '#fff4a0', 90 * s, 0.6)
    disc(cv, l_[0], l_[1], 14 * s, ramp('#fff8c8'), ow=2)
    for wx in (-470, -110):
        w = rot(px, py, ang, [(wx * s, 0)])[0]
        disc(cv, w[0], w[1], 36 * s, TIRE, ow=4)
        disc(cv, w[0], w[1], 14 * s, ramp('#9aa0ac'), ow=2)


def mountain_road(cv, T, road_y=200, broken=0.0):
    """a ledge highway cut into the slope, the river far below on the left"""
    slope = [(-700, road_y - 40), (700, road_y - 760), (700, road_y - 40)]
    cv.shape(poly(slope), pbox(slope, 6), HILL2, ow=4)                        # the slope above the road (right)
    for k in range(5):
        x = 200 + k * 110
        tp = [(x, road_y - 260 - k * 90), (x + 40, road_y - 170 - k * 90), (x - 40, road_y - 170 - k * 90)]
        cv.shape(poly(tp), pbox(tp, 4), ramp('#1a5a3a', '#0e3a24', '#2a8a5a'), ow=3)
    drop = [(-700, road_y + 30), (700, road_y + 30), (700, 960), (-700, 960)]
    cv.shape(poly(drop), pbox(drop, 6), ramp('#3a3020', '#241c12', '#544a34'), ow=0)  # the drop below the road
    river = [(-700, 700)] + [(x, 690 + 14 * np.sin(x / 50 + T * 5)) for x in np.linspace(-700, 700, 30)] + [(700, 960), (-700, 960)]
    cv.shape(poly(river), pbox(river, 6), RIVER, ow=3)
    for j in range(6):                                                        # rushing white water
        u = (T * 0.8 + j / 6) % 1
        line(cv, [(-700 + 1400 * u, 730 + 30 * (j % 3)), (-620 + 1400 * u, 730 + 30 * (j % 3))], 6, ramp('#e8f0ff'), a=0.7)
    x0 = -700 + 1400 * broken                                                 # the road deck (gone left of x0 once broken)
    box(cv, (x0 + 700) / 2, road_y, (700 - x0) / 2, 26, ROADC, r=0, ow=4)
    for x in np.arange(x0 + 20, 700, 120):
        box(cv, x, road_y - 4, 30, 5, ramp('#ffd21a'), r=3, ow=0, shadow=0)


def mudflow(cv, front, road_y, T, depth=190):
    """the hillside above the road turned into a wide sheet of mud pouring down-left onto the road and over the edge.
    front = x of its leading edge on the road"""
    w = 14 * np.sin(T * 6)
    pts = [(front - 50, road_y + 20), (front - 10, road_y - depth * 0.55 + w), (front + 60, road_y - depth + w),
           (front + 260, road_y - depth - 200), (front + 520, road_y - 620), (900, road_y - 900), (900, road_y + 40)]
    spill = [(900, road_y + 60), (front + 200, road_y + 60), (front + 40, road_y + 260 + 20 * np.sin(T * 5)),
             (front - 120, road_y + 470), (front - 220, road_y + 500), (front - 140, road_y + 120)]
    cv.shape(poly(pts), pbox(pts, 8), ramp('#6a3e1c', '#3e220c', '#9a6a3a'), ow=6)
    cv.shape(poly(spill), pbox(spill, 8), ramp('#5a3418', '#36200c', '#8a5a30'), ow=5)
    for k in range(9):                                                        # flow streaks running down-left
        u = (T * 0.9 + k / 9) % 1
        x0 = front + 120 + k * 70
        y0 = road_y - 120 - k * 70
        line(cv, [(x0 + 120 - 160 * u, y0 - 90 + 120 * u), (x0 + 20 - 160 * u, y0 + 120 * u)], 9, ramp('#b08458'), a=0.55 * (1 - u))
    for j in range(16):                                                       # rocks and logs tumbling down it
        u = (T * 0.8 + j / 16) % 1
        x = front + 40 + (520 - 40) * (1 - u) + 30 * np.sin(j * 2.1)
        y = road_y - depth * 0.6 - (620 - depth * 0.6) * (1 - u) + 30 * np.sin(j * 1.3)
        if j % 4 == 0:
            line(cv, [(x - 50, y - 14), (x + 50, y + 14)], 18, ramp('#5a3a1e'), ow=3)
        else:
            boulder(cv, x, y, 18 + (j % 3) * 10, T * 3 + j, ROCK2, cracks=False)


def mudspray(cv, front, road_y, T):
    for j in range(10):                                                       # spray thrown off the front, over everything
        u = (T * 1.5 + j / 10) % 1
        disc(cv, front - 30 - 220 * u, road_y - 160 + 26 * j - 160 * np.sin(np.pi * u), 18 * (1 - u) + 5, MUD2, ow=2, alpha=1 - u)


# ---------------------------------------------------------------- beats
def b0_swept(lt, dur, T):
    """Frame one: the mud already slamming two lit buses on a night mountain highway and shoving them toward the river.
    Runs on lt only."""
    sx_, sy_ = 5 * np.sin(lt * 29), 5 * np.sin(lt * 21)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#0a1430', '#2a3a6a', vignette=0.35)
    night_andes(cv, lt)
    tau = lt + 1.62
    mountain_road(cv, lt, 200)
    front = 560 - 380 * ease(float(np.clip(tau / 2.4, 0, 1))) - 50 * max(tau - 2.4, 0)
    mudflow(cv, front, 200, lt)
    push = ease(float(np.clip((tau - 0.2) / 3.0, 0, 1)))                      # buses shoved left and over the edge
    for k, (bx, sc) in enumerate(((-40, 0.62), (430, 0.62))):
        p = push * (1.0 if k == 1 else 0.8)
        px = bx - 430 * p
        py = 174 + 520 * max(p - 0.4, 0) ** 1.3
        ang = -1.0 * max(p - 0.25, 0)
        shade(cv, px - 170, 214, 190 * (1 - p * 0.6), 14, 0.35)
        bus(cv, px, py, ang, sc)
    mudspray(cv, front, 200, lt)
    rain(cv, lt)
    lightning(cv, lt + 1.5)
    hook_text(cv, 'SWEPT AWAY', lt, y=-800, size=150, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_night(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#0a1430', '#2a3a6a', vignette=0.35)
    night_andes(cv, T)
    mountain_road(cv, T, 300)
    bus(cv, 200 + 60 * lt, 274, 0.0, 0.62)
    k = ease(np.clip(lt / 0.35, 0, 1))
    disc(cv, 0, -430, 170 * k, ramp('#f4f4f8', '#c8ccd8', '#ffffff'), ow=7)    # clock at 11:00
    for j in range(12):
        a = j / 12 * 2 * np.pi
        line(cv, [(130 * k * np.cos(a), -430 + 130 * k * np.sin(a)), (150 * k * np.cos(a), -430 + 150 * k * np.sin(a))], 6, ramp('#2a2a3a'))
    line(cv, [(0, -430), (0, -430 - 120 * k)], 12, ramp('#e2483d'), ow=2)
    a2 = -np.pi / 2 - 2 * np.pi / 12
    line(cv, [(0, -430), (80 * k * np.cos(a2), -430 + 80 * k * np.sin(a2))], 16, ramp('#2a2a3a'), ow=2)
    label(cv, '11 PM', 0, -200, 110, (255, 236, 80))
    rain(cv, T)
    sbadge(cv, 'THE ANDES', 620, (255, 255, 255))
    return cv


def b2_road(lt, dur, T):
    sx_, sy_ = shake(lt, 0.2, 16, dur, 30)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#0a1430', '#2a3a6a', vignette=0.35)
    night_andes(cv, T)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    mountain_road(cv, T, 200, broken=0.0)
    gap0, gap1 = -420, 300                                                    # the missing stretch: mud where road was
    hole = [(gap0, 170)] + [(x, 230 + 260 * k + 40 * np.sin(x / 45)) for x in np.linspace(gap0, gap1, 14)] + [(gap1, 170)]
    cv.shape(poly(hole), pbox(hole, 6), ramp('#6a3e1c', '#3e220c', '#9a6a3a'), ow=5, alpha=max(k, 0.05))
    for j in range(8):
        u = (T * 0.8 + j / 8) % 1
        box(cv, gap0 + 90 * j, 200 + 500 * u * k, 40, 14, ROADC, r=4, ow=3, alpha=(1 - u) * k)
    line(cv, [(gap0, -60), (gap1, -60)], 12, ramp('#ffd21a'), ow=3)
    for x in (gap0, gap1):
        line(cv, [(x, -90), (x, -30)], 12, ramp('#ffd21a'), ow=3)
    label(cv, '600+ FT', (gap0 + gap1) / 2, -150, 120, (255, 236, 80))
    rain(cv, T)
    hook_text(cv, 'ROAD GONE', lt, y=-800, size=160, color=(255, 255, 255), pop_t=0.1)
    return cv


def b3_windows(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a2a4a', '#0a1020', vignette=0.4)
    rrect(cv, 0, 100, 0.12, 0, 0, 470, 360, BUSC)                             # a close-up of the bus side, tilted
    rrect(cv, 0, 100, 0.12, 0, 230, 470, 30, STRIPE, ow=3)
    k = float(np.clip((lt - 0.4) / 0.3, 0, 1))
    for j, wx in enumerate((-260, 40, 340)):
        c = rot(0, 100, 0.12, [(wx, -90)])[0]
        if j == 1 and k > 0:                                                  # the smashed window
            rrect(cv, 0, 100, 0.12, wx, -90, 120, 120, ramp('#1a1a24'), ow=5)
            for m in range(10):
                u = (T * 1.2 + m / 10) % 1
                a = m * 0.63
                tri_c = (c[0] + 260 * u * np.cos(a), c[1] + 260 * u * np.sin(a) + 300 * u * u)
                tri = [tri_c, (tri_c[0] + 22, tri_c[1] + 6), (tri_c[0] + 6, tri_c[1] + 24)]
                cv.shape(poly(tri), pbox(tri, 4), ramp('#c8ecff', '#8ab0d8', '#ffffff'), ow=1, alpha=(1 - u) * k)
            climb = ease(np.clip((lt - 0.9) / (dur * 0.5), 0, 1))           # a rider climbing out
            hx, hy = c[0] + 10, c[1] - 30 - 190 * climb
            box(cv, hx, hy + 110, 50, 70, ramp('#e2483d'), r=24, ow=4)
            disc(cv, hx, hy, 46, SKIN, ow=4)
            disc(cv, hx, hy - 26, 34, ramp('#2a1a10'), ow=0, shadow=0)
            for sd in (-1, 1):
                line(cv, [(hx + sd * 40, hy + 80), (hx + sd * 120, hy + 10 + 40 * climb)], 22, SKIN, ow=4)
        else:
            rrect(cv, 0, 100, 0.12, wx, -90, 120, 120, WIN, ow=5)
            if j == 1:
                for m in range(5):                                            # cracks spreading before it breaks
                    a = m * 1.25
                    line(cv, [c, (c[0] + 110 * np.cos(a), c[1] + 110 * np.sin(a))], 4, ramp('#2a2a3a'), a=lt / 0.4)
    wl = 560 - 140 * ease(np.clip(lt / dur, 0, 1))                            # muddy water rising
    pts = [(-700, wl)] + [(x, wl + 16 * np.sin(x / 40 + T * 6)) for x in np.linspace(-700, 700, 30)] + [(700, 960), (-700, 960)]
    cv.shape(poly(pts), pbox(pts, 6), MUD, ow=4, alpha=0.95)
    rain(cv, T, a=0.4)
    hook_text(cv, 'SMASH OUT', lt, y=-800, size=160, color=(255, 236, 80), pop_t=0.45)
    return cv


def b4_toll(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a1a2a', '#3a1a1a', vignette=0.45)
    for j in range(7):                                                        # candles
        x = -420 + j * 140
        box(cv, x, 560, 24, 70, ramp('#f4ecdc'), r=8, ow=3)
        fl = 0.8 + 0.2 * np.sin(T * 9 + j)
        cv.shape(ellipse(x, 460, 16 * fl, 30 * fl), (x - 30, 410, x + 30, 500), ramp('#ffd040', '#ff8a1a', '#fff4a0'), ow=0)
        cv.glow(circle(x, 460, 18), (x - 120, 340, x + 120, 580), '#ffb020', 50, 0.5 * fl)
    k = ease(np.clip(lt / 0.4, 0, 1))
    label(cv, '23', 0, -300, 300 * k, (255, 255, 255))
    label(cv, 'LIVES LOST', 0, -70, 90 * k, (255, 190, 180))
    return cv


def b5_elnino(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff6a3a', '#3a1a6a', vignette=0.3)
    sea = [(-700, 300)] + [(x, 300 + 12 * np.sin(x / 60 + T * 3)) for x in np.linspace(-700, 700, 30)] + [(700, 960), (-700, 960)]
    cv.shape(poly(sea), pbox(sea, 6), ramp('#ff5a3a', '#c02a1a', '#ff9a7a'), ow=4)   # a hot Pacific
    cv.glow(circle(0, 500, 200), (-700, 200, 700, 960), '#ffb020', 160, 0.6)
    for j in range(6):                                                        # steam rising into clouds
        u = (T * 0.6 + j / 6) % 1
        disc(cv, -400 + j * 160, 280 - 500 * u, 40 + 60 * u, ramp('#ffffff'), ow=0, shadow=0, alpha=0.5 * (1 - u))
    for j in range(4):
        cx = -380 + j * 250
        for ox, oy, r in ((0, 0, 120), (90, -20, 100), (-100, 10, 100)):
            disc(cv, cx + ox, -380 + oy, r, ramp('#4a5478', '#2a304a', '#6a7498'), ow=0, shadow=0, alpha=0.95)
    for j in range(30):                                                       # sheets of rain toward the land
        u = (T * 1.6 + j / 30) % 1
        x = -520 + (j * 37) % 1040
        line(cv, [(x, -260 + 560 * u), (x - 20, -200 + 560 * u)], 5, flat(hexc('#b8d0ff')), a=0.7)
    box(cv, 380, 0, 40, 200, ramp('#e8f4ff'), r=40, ow=5)                     # thermometer pegged
    box(cv, 380, 30, 24, 170, ramp('#ff3a3a'), r=24, ow=0, shadow=0)
    disc(cv, 380, 210, 60, ramp('#ff3a3a'), ow=5)
    hook_text(cv, 'STRONGEST EL NINO', lt, y=-800, size=90, color=(255, 255, 255), pop_t=dur * 0.5)
    return cv


def b6_warned(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#3a1a6a', '#ff3a5a', vignette=0.3)
    k = ease(np.clip(lt / 0.4, 0, 1))
    rrect(cv, 0, -160, -0.06 * k, 0, 0, 320 * k, 400 * k, ramp('#fff8ec', '#e8dcc4', '#ffffff'))   # the letter
    for j in range(6):
        a, b = rot(0, -160, -0.06 * k, [(-240 * k, (-260 + j * 70) * k), (240 * k, (-260 + j * 70) * k)])
        line(cv, [a, b], 6, ramp('#b8a888'), a=0.7)
    label(cv, 'HELP!', 0, -420, 120 * k, (180, 40, 40))
    label(cv, 'LANDSLIDES', 0, -300, 80 * k, (60, 50, 40), stroke=0)
    s = ease(np.clip((lt - dur * 0.35) / 0.3, 0, 1))                          # the date stamp
    if s > 0:
        rrect(cv, 150, 60, 0.25, 0, 0, 170 * s, 70 * s, ramp('#e2483d'), ow=5)
        label(cv, 'DEC 15', 150, 60, 90 * s, (255, 255, 255))
    hook_text(cv, 'THEY WARNED', lt, y=-800, size=128, color=(255, 236, 80), pop_t=dur * 0.35)
    return cv


BEATS = [hype(b0_swept, (0.5,), speed=True), hype(b1_night, (0.1,)), hype(b2_road, (0.1,)), hype(b3_windows, (0.45,)),
         hype(b4_toll), hype(b5_elnino, (-0.5,)), hype(b6_warned, (-0.35,))]

if __name__ == '__main__':
    run(BEATS)
