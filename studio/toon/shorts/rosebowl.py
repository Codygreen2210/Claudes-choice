#!/usr/bin/env python3
"""Rose Bowl postponed by weather for the first time ever (Jan 1 2027) - top non-war story of Jan 1-2 2027. ~28 s.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on the stadium bowl already in a lightning-lit downpour, water rising on the field, a tarp tearing loose.
Then: wind gusts to 70 mph and hail; the Rose Parade pushed back for the first time since 1890; Texas vs Wake Forest moved to
Saturday; payoff: in 1942, after Pearl Harbor, the game was moved to Durham, North Carolina, and Duke borrowed bleachers from
rival schools (UNC and NC State) to fit the crowd (35,000 -> 55,000).
Facts: NPR, ABC7, KTLA, AOL, weather.com, Hollywood Reporter (Jan 1 2027). Duke Today, NC DNCR, UNC library, ESPN Classic
(1942 game in Durham, borrowed bleachers from UNC and NC State, 35,000 to 55,000). Teams are shown only by plain colours."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect
from loophist import palm

GOLD = (255, 220, 60)
WHITE = (255, 255, 255)
TURF = ramp('#3aa85a', '#1e6a34', '#6ad88a')
STANDS = ramp('#c8b89a', '#7a6a50', '#e8dcc0')
SEPIA = ramp('#d8bc8a', '#8a6a44', '#f0dcb0')
TEX = '#bf5700'
WAKE = '#1a1a1a'
WAKE_G = '#c8a44a'


def ell(cv, x, y, rx, ry, rmp, ow=4, alpha=1.0):
    cv.shape(ellipse(x, y, rx, ry), (x - rx - 8, y - ry - 8, x + rx + 8, y + ry + 8), rmp, ow=ow, alpha=alpha)


def storm_sky(cv, T, flash=0.0):
    cv.background('#1a2438', '#3a4a64', vignette=0.4)
    for j in range(7):                                                        # rolling storm clouds
        x = -650 + ((j * 230 + T * 40) % 1400)
        y = -780 + 90 * (j % 3)
        for m in range(3):
            ell(cv, x + m * 90, y + 20 * np.sin(m + j), 150, 75, ramp('#4a5468', '#2a3244', '#5a6478'), ow=0, alpha=0.7)
    if flash > 0:
        cv.shape(rbox(0, 0, 700, 1000, 0), (-700, -1000, 700, 1000), flat(hexc('#e8f0ff')), ow=0, alpha=0.45 * flash)


def bolt(cv, x0, y0, T, seed=0, a=1.0):
    g = np.random.default_rng(seed)
    pts = [(x0, y0)]
    for j in range(8):
        pts.append((pts[-1][0] + g.uniform(-50, 50), pts[-1][1] + 70))
    cv.glow(poly(pts + pts[::-1]), (x0 - 300, y0 - 60, x0 + 300, y0 + 640), '#cfe0ff', 60, 0.8 * a)
    line(cv, pts, 9, ramp('#ffffff', '#cfe0ff', '#ffffff'), ow=0, a=a)


def rain(cv, T, n=90, slant=14, a=0.55, speed=2.4):
    for j in range(n):
        u = (T * speed + j / n * 7.3) % 1
        x = -620 + (j * 97) % 1240 + slant * 4 * u
        y = -960 + 1920 * u
        line(cv, [(x, y), (x + slant, y + 64)], 3, ramp('#c8e0ff'), a=a)


def stadium(cv, x, y, s, T, flood=0.0, tarp=0.0, goal_sway=0.0):
    """the stadium bowl seen from above and to the side: an oval of stands around a field; flood raises water on the field"""
    ell(cv, x, y, 520 * s, 250 * s, ramp('#a8987a', '#5a4a34', '#d8c8a8'), ow=6)      # outer rim
    for j in range(6):                                                        # seating rows
        r = 1 - j * 0.07
        ell(cv, x, y + 8 * s * j, 500 * s * r, 236 * s * r, STANDS if j % 2 else ramp('#b8a888', '#6a5a40', '#d8ccb0'), ow=2)
    for j in range(40):                                                       # fans as colour dots (thinned out by rain)
        a = j / 40 * 2 * np.pi
        dot(cv, x + 440 * s * np.cos(a), y + 200 * s * np.sin(a) + 10 * s, 6 * s, flat(hexc(['#e2483d', '#ffd21a', '#3a8aff', '#ffffff'][j % 4])), a=0.6)
    ell(cv, x, y + 40 * s, 300 * s, 120 * s, TURF, ow=5)                      # the field
    for j in range(-5, 6):                                                    # yard lines
        line(cv, [(x + j * 50 * s, y + 40 * s - 100 * s * np.sqrt(max(0.0, 1 - (j / 6.1) ** 2))),
                  (x + j * 50 * s, y + 40 * s + 100 * s * np.sqrt(max(0.0, 1 - (j / 6.1) ** 2)))], 3 * s, ramp('#e8ffe8'), a=0.7)
    for sx in (-1, 1):                                                        # goal posts, swaying in the wind
        gx = x + sx * 270 * s
        sw = goal_sway * 10 * np.sin(T * 6 + sx)
        line(cv, [(gx, y + 40 * s), (gx, y - 20 * s)], 6 * s, ramp('#ffd21a'), ow=2)
        line(cv, [(gx - 30 * s + sw, y - 20 * s), (gx + 30 * s + sw, y - 20 * s)], 6 * s, ramp('#ffd21a'), ow=2)
        line(cv, [(gx - 30 * s + sw, y - 20 * s), (gx - 30 * s + sw * 1.5, y - 90 * s)], 5 * s, ramp('#ffd21a'), ow=2)
        line(cv, [(gx + 30 * s + sw, y - 20 * s), (gx + 30 * s + sw * 1.5, y - 90 * s)], 5 * s, ramp('#ffd21a'), ow=2)
    if flood > 0:                                                             # water spreading over the field
        ell(cv, x, y + 40 * s, 300 * s * (0.4 + 0.6 * flood), 120 * s * (0.4 + 0.6 * flood), ramp('#4a8ac8', '#2a5a8a', '#8ac0f0'), ow=0, alpha=0.75)
        for j in range(8):                                                    # ripples from the rain
            u = (T * 1.5 + j / 8) % 1
            px = x + (-220 + (j * 67) % 440) * s * flood
            py = y + 40 * s + (-60 + (j * 41) % 120) * s * flood
            ell(cv, px, py, 30 * s * u + 4, 10 * s * u + 2, ramp('#c8e8ff'), ow=0, alpha=0.6 * (1 - u))
    if tarp > 0:                                                              # a blue tarp ripping loose and flying
        tx = x - 180 * s + 520 * s * tarp
        ty = y + 20 * s - 380 * s * tarp + 30 * np.sin(T * 9)
        flap = 0.5 + 0.5 * np.sin(T * 14)
        pts = [(tx - 70 * s, ty), (tx + 70 * s, ty - 20 * s * flap), (tx + 60 * s, ty + 50 * s), (tx - 60 * s, ty + 40 * s + 20 * s * flap)]
        cv.shape(poly(pts), pbox(pts, 6), ramp('#3a8aff', '#1a4aa8', '#8ac0ff'), ow=4)


def flood_river(cv, T):
    """runoff rushing past the stadium across the lower frame: a brown-blue band with fast streaks and a tumbling cone"""
    top = [(x, 420 + 14 * np.sin(x / 70 + T * 5)) for x in np.linspace(-700, 700, 30)]
    pts = top + [(700, 960), (-700, 960)]
    cv.shape(poly(pts), pbox(pts, 6), ramp('#5a7a8a', '#2a4a5a', '#8aa8b8'), ow=4, alpha=0.95)
    for j in range(26):                                                       # current streaks racing right
        u = (T * 0.9 + j / 26) % 1
        x = -700 + 1500 * u
        y = 480 + (j * 71) % 420
        line(cv, [(x, y), (x + 90 + 40 * (j % 3), y + 6 * np.sin(j))], 6, ramp('#d8eef8'), a=0.55 * np.sin(np.pi * u))
    u = (T * 0.35 + 0.2) % 1                                                  # a traffic cone tumbling past
    cx, cy = -650 + 1300 * u, 560 + 30 * np.sin(T * 3)
    a = T * 4
    tri = rot(cx, cy, a, [(0, -50), (32, 40), (-32, 40)])
    cv.shape(poly(tri), pbox(tri, 4), ramp('#ff7a1a', '#c04a0a', '#ffb070'), ow=4)


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def helmet(cv, x, y, s, col, stripe, d=1):
    ell(cv, x, y, 90 * s, 80 * s, ramp(col, '#1a1a1a', '#ffffff'), ow=5)
    line(cv, [(x - 10 * s * d, y - 78 * s), (x - 10 * s * d, y + 60 * s)], 12 * s, flat(hexc(stripe)), ow=0)
    for j in range(3):                                                        # face mask
        line(cv, [(x + d * 60 * s, y + (j * 22 - 10) * s), (x + d * 110 * s, y + (j * 22 - 10) * s)], 6 * s, ramp('#d8d8e0'), ow=2)
    line(cv, [(x + d * 110 * s, y - 14 * s), (x + d * 110 * s, y + 40 * s)], 6 * s, ramp('#d8d8e0'), ow=2)
    ell(cv, x - d * 30 * s, y - 30 * s, 24 * s, 12 * s, ramp('#ffffff'), ow=0, alpha=0.4)


def usmap(cv, T, k, a=1.0):
    """a plain outline of the lower 48 with a dotted path from California to North Carolina drawn up to k"""
    pts = [(-470, -160), (-420, -260), (-200, -290), (80, -280), (230, -250), (300, -300), (380, -270), (420, -180),
           (460, -90), (390, 0), (380, 80), (300, 120), (200, 110), (120, 170), (40, 120), (-100, 170), (-200, 80),
           (-330, 60), (-440, -30)]
    cv.shape(poly(pts), pbox(pts, 6), SEPIA, ow=6, alpha=a)
    disc(cv, -430, -60, 16, ramp('#c03a3a'), ow=3)                             # Pasadena
    disc(cv, 360, -90, 16, ramp('#3a5ac0'), ow=3)                              # Durham
    path = [(-430 + 790 * t, -60 - 30 * t - 160 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 40)]
    n = int(k * len(path))
    for i in range(0, max(0, n - 1), 2):
        line(cv, [path[i], path[i + 1]], 9, ramp('#5a3a1a'), ow=0)
    if n > 1:                                                                 # the train leading the path
        px, py = path[min(n - 1, len(path) - 1)]
        box(cv, px, py - 18, 34, 20, ramp('#3a3a44'), r=6, ow=4)
        disc(cv, px - 18, py - 2, 8, ramp('#1a1a1a'), ow=2)
        disc(cv, px + 18, py - 2, 8, ramp('#1a1a1a'), ow=2)
        for j in range(3):
            u = (T * 1.5 + j / 3) % 1
            disc(cv, px - 20 - 40 * u, py - 50 - 50 * u, 12 + 14 * u, ramp('#e8e0d0'), ow=0, alpha=0.6 * (1 - u))


# ---------------------------------------------------------------- beats
def b0_storm(lt, dur, T):
    """Frame one: lightning over the stadium in a downpour, water rising on the field, a tarp tearing off. Runs on lt only."""
    fl = max(0.0, 1 - abs((lt % 1.7) - 0.12) / 0.13)                          # lightning flash cycle (strikes right after frame one)
    cv = Canvas(6 * np.sin(lt * 0.9), -40, 1.0 + 0.03 * np.sin(lt * 0.7))
    storm_sky(cv, lt, flash=fl)
    if fl > 0:
        bolt(cv, 240, -900, lt, seed=int(lt // 1.7) % 7, a=fl)
    for j, px in enumerate((-470, 470)):                                      # palms bending in the wind
        palm(cv, px, 260, 1.0 + 0.1 * j)
    flood_river(cv, lt)
    stadium(cv, 0, 80, 1.0, lt, flood=0.75 + 0.15 * np.sin(lt * 0.5), tarp=((lt * 0.35 + 0.3) % 1), goal_sway=1.0)
    rain(cv, lt, n=110, slant=18)
    k = 1 + 0.05 * np.sin(lt * 8)
    rrect(cv, 0, -400, -0.06, 0, 0, 300 * k, 80 * k, ramp('#e2283d', '#a01a2a', '#ff6a70'))
    label(cv, 'POSTPONED', 0, -400, 100 * k, WHITE)
    hook_text(cv, 'FIRST TIME EVER!', lt, y=-800, size=110, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_wind(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    storm_sky(cv, T, flash=max(0.0, 1 - (lt % 2.0) / 0.15) * 0.6)
    box(cv, 0, 500, 700, 460, ramp('#5a6a5a', '#2a3a2a', '#7a8a7a'), r=0, ow=0)   # wet ground
    for j, x in enumerate((-380, -60, 280)):                                  # palms bent flat by the wind
        bend = 0.3 + 0.15 * np.sin(T * 5 + j)
        trunk = [(x + 260 * bend * (t ** 2), 300 - 520 * t) for t in np.linspace(0, 1, 12)]
        line(cv, trunk, 26, ramp('#8a6a3a', '#5a4020', '#b08a5a'), ow=4)
        tx, ty = trunk[-1]
        for m in range(6):
            a = -0.2 + m * 0.35 + 0.2 * np.sin(T * 9 + m)
            line(cv, [(tx, ty), (tx + 180 * np.cos(a), ty - 40 + 90 * np.sin(a))], 18, ramp('#3aa85a', '#1e6a34', '#6ad88a'), ow=3)
    for j in range(22):                                                       # hail bouncing
        u = (T * 1.2 + j / 22) % 1
        x = -520 + (j * 53) % 1040
        y = -600 + 1000 * min(u * 1.4, 1) - 120 * max(0, u * 1.4 - 1) * 4
        disc(cv, x, min(y, 330), 11, ramp('#ffffff', '#c8d8e8', '#ffffff'), ow=3)
    rain(cv, T, n=90, slant=60, speed=2.8)
    disc(cv, 0, -420, 150, ramp('#ffffff', '#d8d8e0', '#ffffff'), ow=6)       # wind gauge
    k = ease(np.clip(lt / 0.8, 0, 1))
    a = np.pi * (1.1 - 0.95 * k) + 0.05 * np.sin(T * 20)
    line(cv, [(0, -400), (120 * np.cos(a), -400 - 120 * np.sin(a))], 12, ramp('#e2283d'), ow=0)
    label(cv, f'{int(70 * k)}', 0, -340, 90, (30, 30, 50), stroke=0)
    label(cv, 'MPH', 0, -290, 40, (60, 60, 80), stroke=0)
    hook_text(cv, 'WIND + HAIL', lt, y=-800, size=130, color=(255, 255, 255), pop_t=0.6)
    return cv


def b2_parade(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    storm_sky(cv, T)
    box(cv, 0, 500, 700, 460, ramp('#4a5058', '#24282e', '#6a7078'), r=0, ow=0)   # the street
    for j in range(5):
        box(cv, -500 + j * 250, 330, 60, 8, ramp('#ffffff'), r=2, ow=0, alpha=0.7)
    box(cv, 0, 180, 330, 70, ramp('#e2486a', '#a0284a', '#ff8aaa'), r=30, ow=6)   # the flower float, stuck
    for j in range(36):                                                       # flowers on the float
        x = -300 + (j * 73) % 600
        y = 140 + (j * 29) % 70
        disc(cv, x, y, 18, ramp(['#ff5a7a', '#ffd21a', '#ffffff', '#ff8a2a'][j % 4]), ow=2)
    ell(cv, 0, 20, 160, 160, ramp('#ff5a7a', '#c02a4a', '#ff9ab0'), ow=6)      # a giant rose on top
    for j in range(5):
        a = j / 5 * 2 * np.pi + T * 0.3
        ell(cv, 60 * np.cos(a), 20 + 60 * np.sin(a), 70, 50, ramp('#ff3a5a', '#a01a3a', '#ff8a9a'), ow=4)
    disc(cv, 0, 20, 50, ramp('#c01a3a'), ow=4)
    for sx in (-220, 220):
        disc(cv, sx, 260, 44, ramp('#2a2a34'), ow=4)
    rain(cv, T, n=100, slant=20)
    k = ease(np.clip((lt - 0.4) / 0.4, 0, 1))
    rrect(cv, 0, -430, -0.05, 0, 0, 200 * k, 90 * k, ramp('#fff4dc', '#d8c8a0', '#ffffff'))
    label(cv, '1890', 0, -430, 110 * k, (120, 60, 30), stroke=0)
    sbadge(cv, 'ROSE PARADE', -600, (255, 170, 190))
    hook_text(cv, 'PARADE TOO', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.4)
    return cv


def b3_teams(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    storm_sky(cv, T)
    rain(cv, T, n=70, slant=20, a=0.4)
    box(cv, 0, -300, 440, 260, ramp('#1a1a24', '#0a0a10', '#3a3a48'), r=24, ow=8)   # the scoreboard
    label(cv, 'TEXAS', -230, -470, 70, (255, 150, 60))
    label(cv, 'WAKE FOREST', 230, -470, 60, (230, 200, 110))
    helmet(cv, -230, -300, 0.9, TEX, '#ffffff', d=1)
    helmet(cv, 230, -300, 0.9, WAKE, WAKE_G, d=-1)
    label(cv, 'VS', 0, -300, 80, WHITE)
    k = ease(np.clip((lt - 0.5) / 0.4, 0, 1))
    label(cv, 'FRI', -130, -100, 90, (255, 90, 90))
    if k > 0:
        line(cv, [(-200, -100), (-60, -100)], 14 * k, ramp('#ff3a3a'), ow=0)
        line(cv, [(20, -100), (40 + 50 * k, -100)], 10, ramp('#ffffff'), ow=0)
        label(cv, 'SAT', 160, -100, 90 * k, (120, 255, 140))
    stadium(cv, 0, 300, 0.55, T, flood=0.8, goal_sway=0.6)
    return cv


def b4_rewind(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#2a2a3a', '#8a6a44', vignette=0.4)
    k = np.clip(lt / dur, 0, 1)
    disc(cv, 0, -200, 280, ramp('#fff4dc', '#d8c8a0', '#ffffff'), ow=8)       # a clock spinning backwards
    for j in range(12):
        a = j / 12 * 2 * np.pi
        line(cv, [(240 * np.cos(a), -200 + 240 * np.sin(a)), (260 * np.cos(a), -200 + 260 * np.sin(a))], 8, ramp('#5a3a1a'), ow=0)
    a1 = -np.pi / 2 - T * 9
    a2 = -np.pi / 2 - T * 0.9
    line(cv, [(0, -200), (210 * np.cos(a1), -200 + 210 * np.sin(a1))], 12, ramp('#3a2a1a'), ow=0)
    line(cv, [(0, -200), (140 * np.cos(a2), -200 + 140 * np.sin(a2))], 18, ramp('#3a2a1a'), ow=0)
    disc(cv, 0, -200, 20, ramp('#3a2a1a'), ow=0)
    yr = int(2027 - 85 * ease(k))
    label(cv, str(yr), 0, 220, 170, GOLD)
    for j in range(8):                                                        # rewind streaks
        u = (T * 2 + j / 8) % 1
        line(cv, [(500 - 1000 * u, -600 + j * 150), (400 - 1000 * u, -600 + j * 150)], 6, ramp('#ffffff'), a=0.4)
    hook_text(cv, 'EVEN WILDER', lt, y=-800, size=140, color=(255, 255, 255), pop_t=0.0)
    return cv


def b5_1942(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#e8d0a0', '#a07a4a', vignette=0.45)
    for j in range(30):                                                       # old film grain specks
        x = -540 + (j * 137 + int(T * 24) * 53) % 1080
        y = -960 + (j * 211 + int(T * 24) * 97) % 1920
        dot(cv, x, y, 3, flat(hexc('#5a3a1a')), a=0.4)
    k = ease(np.clip((lt - 0.8) / (dur * 0.7), 0, 1))
    usmap(cv, T, k)
    label(cv, 'PASADENA', -360, 40, 48, (120, 40, 30), stroke=0)
    label(cv, 'DURHAM, NC', 330, 20, 48, (30, 50, 120), stroke=0)
    rrect(cv, 0, -500, -0.04, 0, 0, 190, 80, ramp('#fff4dc', '#d8c8a0', '#ffffff'))
    label(cv, '1942', 0, -500, 110, (120, 60, 30), stroke=0)
    hook_text(cv, 'MOVED EAST', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.8)
    return cv


def b6_bleachers(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#e8d0a0', '#a07a4a', vignette=0.45)
    box(cv, 0, 360, 700, 300, ramp('#8a9a5a', '#5a6a34', '#aabb7a'), r=0, ow=0)   # ground
    for j in range(5):                                                        # the small home stadium's stands
        box(cv, 0, 100 - j * 46, 190 - j * 18, 20, ramp('#b89a6a', '#7a5a34', '#d8ba8a'), r=4, ow=3)
        for m in range(9 - j):
            dot(cv, -150 + j * 18 + m * 36, 80 - j * 46, 9, flat(hexc(['#3a5ac0', '#ffffff'][m % 2])), a=0.9)
    k = ease(np.clip(lt / (dur * 0.75), 0, 1))
    for side, name in ((-1, 'UNC'), (1, 'NC STATE')):                         # borrowed bleachers rolling in on flatbeds
        bx = side * (760 - 430 * k)
        box(cv, bx, 170, 130, 20, ramp('#5a3a2a', '#3a2418', '#8a5a3a'), r=6, ow=4)     # flatbed
        cab = bx - side * 160
        box(cv, cab, 130, 44, 56, ramp('#c8a44a', '#8a6a24', '#e8c87a'), r=10, ow=4)     # truck cab
        box(cv, cab - side * 6, 105, 26, 18, ramp('#cfe0f0'), r=4, ow=2)
        for wx in (-90, 60):
            disc(cv, bx + wx, 200, 26, ramp('#1a1a1a'), ow=3)
        disc(cv, cab, 200, 26, ramp('#1a1a1a'), ow=3)
        for j in range(4):                                                    # stepped steel bleacher
            w = 120 - j * 26
            box(cv, bx + side * (j * 26), 130 - j * 40, w, 14, ramp('#c8d0e0', '#6a7488', '#ffffff'), r=3, ow=3)
            line(cv, [(bx + side * (j * 26) - w + 10, 144 - j * 40), (bx + side * (j * 26) - w + 10, 150)], 6, ramp('#6a7488'), ow=0)
        label(cv, name, bx, 250, 46, (255, 255, 255))
    label(cv, f'{int(35000 + 20000 * k):,}', 0, -480, 160, (90, 50, 20), stroke=0)
    label(cv, 'SEATS', 0, -350, 70, (90, 50, 20), stroke=0)
    sbadge(cv, 'BORROWED', -650, (255, 236, 80))
    return cv


BEATS = [hype(b0_storm, (0.4,)), hype(b1_wind, (0.6,)), hype(b2_parade, (0.4,)), hype(b3_teams, (0.5,)),
         hype(b4_rewind, (0.0,)), hype(b5_1942, (0.8,)), hype(b6_bleachers, (-0.75,))]

if __name__ == '__main__':
    run(BEATS)
