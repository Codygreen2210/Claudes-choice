#!/usr/bin/env python3
"""Sydney's biggest-ever New Year's Eve fireworks (midnight Jan 1 2027) - top searched story of New Year's Day. ~25 s.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on the harbour mid-show: the bridge pouring a waterfall of sparks, shells bursting over the water.
Then: about a million people in pouring rain; 270 firing spots (bridge, Opera House, barges); 13,500 aerial shells in about
12 minutes; nearly 19 shells a second (13,500 / 720 s = 18.75); fired by computers timed to the music; payoff: over 15 months
of planning, all gone in 12 minutes.
Facts: City of Sydney via N Globe News / Paris Guardian / TLDR (9+ tonnes, 270 positions incl. bridge, Opera House, eight
barges, 13,500 aerial shells, ~40,000 effects, ~12 minutes, ~1.1 million in pouring rain); Open magazine (15+ months to plan);
City of Sydney media release (computers launch the fireworks). Landmarks are drawn as simple generic shapes."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect
from newyear27 import firework, show, sky_night, sea_line, FW

GOLD = (255, 220, 60)
WHITE = (255, 255, 255)
STEEL = ramp('#8a96a8', '#4a5466', '#c0cad8')
SAIL = ramp('#fff8ee', '#d8ccb8', '#ffffff')


def ell(cv, x, y, rx, ry, rmp, ow=4, alpha=1.0):
    cv.shape(ellipse(x, y, rx, ry), (x - rx - 8, y - ry - 8, x + rx + 8, y + ry + 8), rmp, ow=ow, alpha=alpha)


def bridge(cv, cx, y, w, h, T, fall=0.0):
    """a steel arch bridge: two stone pylons, an arch, a deck; fall (0..1) pours a waterfall of sparks off the deck"""
    for sx in (-1, 1):                                                        # pylons
        box(cv, cx + sx * w * 0.52, y - h * 0.32, w * 0.06, h * 0.34, ramp('#c8b898', '#8a7a5a', '#e8dcc0'), r=6, ow=5)
    arch = [(cx + w * 0.46 * np.cos(a), y - h * 0.85 * np.sin(a)) for a in np.linspace(0, np.pi, 30)]
    line(cv, arch, 26, STEEL, ow=5)
    inner = [(cx + w * 0.40 * np.cos(a), y - h * 0.62 * np.sin(a)) for a in np.linspace(0.08, np.pi - 0.08, 26)]
    line(cv, inner, 14, STEEL, ow=4)
    for j in range(1, 14):                                                    # hangers
        a = j / 14 * np.pi
        line(cv, [(cx + w * 0.46 * np.cos(a), y - h * 0.85 * np.sin(a)), (cx + w * 0.46 * np.cos(a), y)], 5, STEEL, ow=2)
    line(cv, [(cx - w * 0.62, y), (cx + w * 0.62, y)], 22, ramp('#5a6478', '#2a3040', '#8a96a8'), ow=5)   # deck
    for j in range(16):                                                       # deck lights
        on = 0.6 + 0.4 * np.sin(T * 5 + j)
        dot(cv, cx - w * 0.55 + j * w * 1.1 / 15, y - 4, 5, flat(hexc('#ffe08a')), a=on)
    if fall > 0:                                                              # the waterfall of sparks
        for j in range(110):
            x = cx - w * 0.55 + (j * 37 % 110) / 110 * w * 1.1
            u = (T * 1.4 + j * 0.113) % 1
            yy = y + 12 + 300 * u * u
            dot(cv, x + 4 * np.sin(j), yy, 10 * (1 - u) + 3, flat(hexc('#fff0b0' if j % 3 else '#ffd060')), a=fall * (1 - u * 0.7))


def opera(cv, x, y, s):
    """a simple white sail-roofed building on a base"""
    box(cv, x, y - 20 * s, 190 * s, 24 * s, ramp('#c8a878', '#8a6a44', '#e8d0a8'), r=4, ow=4)
    for j, (dx, hh, ww) in enumerate(((-120, 150, 80), (-40, 190, 90), (50, 170, 85), (130, 120, 70))):
        bx = x + dx * s
        pts = [(bx - ww * s, y - 40 * s)] + [(bx - ww * s + 2 * ww * s * t, y - 40 * s - hh * s * np.sin(np.pi * (t ** 0.8)) * (1 - 0.3 * t)) for t in np.linspace(0, 1, 16)]
        cv.shape(poly(pts), pbox(pts, 6), SAIL, ow=4)
        line(cv, [(bx - ww * s * 0.5, y - 40 * s), (bx - ww * s * 0.1, y - 40 * s - hh * s * 0.7)], 3, ramp('#c8bca8'), a=0.6)


def barge(cv, x, y, s, T):
    box(cv, x, y, 80 * s, 16 * s, ramp('#3a3a48', '#1a1a24', '#5a5a6a'), r=6, ow=4)
    for j in range(3):
        box(cv, x - 40 * s + j * 40 * s, y - 24 * s, 10 * s, 12 * s, ramp('#6a6a7a'), r=3, ow=2)


def rain(cv, T, n=70, a=0.45):
    for j in range(n):
        u = (T * 2.2 + j / n * 7.3) % 1
        x = -600 + (j * 97) % 1200 + 60 * u
        y = -960 + 1920 * u
        line(cv, [(x, y), (x + 14, y + 60)], 3, ramp('#c8e0ff'), a=a)


def harbour(cv, T, fall=1.0, nshow=True, period=1.4):
    sky_night(cv, T, stars=10)
    if nshow:
        show(cv, T, xs=(-380, 300, -60, 420, -260, 140), ys=(-620, -700, -520, -480, -420, -560), period=period, r=230)
    sea_line(cv, T, 160, rmp=ramp('#0e2a58', '#06142e', '#1e4a88'))
    for j in range(8):                                                        # firework colours reflected on the water
        x = -480 + j * 130
        line(cv, [(x, 230 + 40 * (j % 3)), (x + 70, 230 + 40 * (j % 3))], 10, flat(hexc(FW[j % 6])), a=0.4 + 0.3 * np.sin(T * 4 + j))
    refl = [(120 + 350 * np.cos(a), 190 + 180 * np.sin(a)) for a in np.linspace(0, np.pi, 24)]   # bridge reflection
    line(cv, refl, 16, ramp('#3a5a88'), ow=0, a=0.35)
    bridge(cv, 120, 60, 760, 420, T, fall=fall)
    opera(cv, -360, 170, 0.75)
    for j, x in enumerate((-100, 160, 420)):
        barge(cv, x, 250 + 30 * (j % 2), 0.7, T)
    for j in range(12):                                                       # the crowd along the shore, phones up
        x = -560 + j * 102 + 20 * np.sin(j * 3)
        y = 700 + 30 * (j % 3) - 10 * abs(np.sin(T * 4 + j))
        disc(cv, x, y, 52, ramp('#141a2a', '#0a0e18', '#2a3448'), ow=0)
        ell(cv, x, y + 120, 80, 80, ramp('#141a2a', '#0a0e18', '#2a3448'), ow=0)
        if j % 3 == 1:
            box(cv, x + 50, y - 90, 18, 30, ramp('#2a2a34'), r=5, ow=2)
            box(cv, x + 50, y - 90, 14, 25, flat(hexc(FW[j % 6])), r=3, ow=0, shadow=0, alpha=0.9)
            line(cv, [(x + 30, y - 20), (x + 48, y - 70)], 18, ramp('#141a2a'), ow=0)


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def umbrella(cv, x, y, s, col, T):
    pts = [(x - 90 * s, y)] + [(x + 90 * s * np.cos(a), y - 60 * s * np.sin(a)) for a in np.linspace(np.pi, 0, 14)]
    cv.shape(poly(pts), pbox(pts, 6), ramp(col, '#2a2a3a', '#ffffff'), ow=4)
    line(cv, [(x, y), (x, y + 175 * s)], 6 * s, ramp('#3a3a48'))


# ---------------------------------------------------------------- beats
def b0_boom(lt, dur, T):
    """Frame one: mid-show, the bridge pouring sparks and shells bursting everywhere. Runs on lt only."""
    cv = Canvas(8 * np.sin(lt * 0.7), -60, 1.0 + 0.03 * np.sin(lt * 0.9))
    harbour(cv, lt + 0.7, fall=1.0, period=1.2)
    k = 1 + 0.06 * np.sin(lt * 8)
    label(cv, '9 TONNES', 0, -330, 130 * k, GOLD)
    hook_text(cv, 'BIGGEST EVER!', lt, y=-800, size=120, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_crowd(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    harbour(cv, T, fall=0.6)
    rain(cv, T)
    cols = ['#e2483d', '#2a8aff', '#ffd21a', '#3af0a0', '#b46aff', '#ff8a2a', '#ff5a9a']
    for j in range(7):                                                        # the crowd under umbrellas, front row
        x = -480 + j * 160
        bob = 8 * abs(np.sin(T * 5 + j))
        guy(cv, x, 380 - bob, 0.3, face='shock' if j % 3 == 0 else 'calm', legs=False,
            arms=(reach(-1, -200, -360), reach(1, 150, -430)), shirt=ramp(cols[j]), woman=j % 2 == 1)
        umbrella(cv, x + 45, 120 - bob, 0.75, cols[(j + 3) % 7], T)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    label(cv, f'{int(1000000 * k):,}', 0, -330, 130, GOLD)
    hook_text(cv, 'IN THE RAIN', lt, y=-800, size=130, color=(255, 255, 255), pop_t=0.4)
    return cv


def b2_spots(lt, dur, T):
    cv = Canvas(0, -60, 1.0)
    harbour(cv, T, fall=0.0, nshow=False)
    spots = [(120 + 380 * np.cos(a), 60 - 357 * np.sin(a)) for a in np.linspace(0.05, np.pi - 0.05, 14)]
    spots += [(-500 + j * 75, 60) for j in range(15)]
    spots += [(-360 + dx, 60) for dx in (-90, -30, 30, 90)] + [(-100, 230), (160, 260), (420, 230)]
    k = np.clip(lt / (dur * 0.75), 0, 1)
    n = int(k * len(spots))
    for i, (x, y) in enumerate(spots[:n]):                                    # each firing spot lights and fires
        on = 0.6 + 0.4 * np.sin(T * 10 + i)
        cv.glow(circle(x, y, 10), (x - 50, y - 50, x + 50, y + 50), FW[i % 6], 30, 0.8)
        disc(cv, x, y, 11, flat(hexc(FW[i % 6])), ow=3, alpha=on)
        u = ((T * 1.5 + i * 0.37) % 1)
        line(cv, [(x, y - 20 - 400 * u), (x + 3, y - 60 - 400 * u)], 5, flat(hexc('#fff4c8')), a=1 - u)
    label(cv, str(int(270 * k)), 0, -560, 180, GOLD)
    label(cv, 'FIRING SPOTS', 0, -420, 76, WHITE)
    return cv


def b3_shells(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    harbour(cv, T, fall=0.5, period=0.9)
    k = ease(np.clip(lt / (dur * 0.8), 0, 1))
    label(cv, f'{int(13500 * k):,}', 0, -560, 170, GOLD)
    label(cv, 'SHELLS', 0, -430, 80, WHITE)
    rrect(cv, 330, -250, 0.05, 0, 0, 130, 70, ramp('#ffffff', '#e0e0e8', '#ffffff'))
    label(cv, f'{int(12 * k)}:00', 330, -250, 80, (30, 30, 50), stroke=0)
    hook_text(cv, '13,500 SHELLS', lt, y=-800, size=120, color=(255, 236, 80), pop_t=0.2)
    return cv


def b4_persec(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    sky_night(cv, T, stars=20)
    sea_line(cv, T, 160, rmp=ramp('#0e2a58', '#06142e', '#1e4a88'))
    cyc = lt % 1.0                                                            # every second: 19 rockets leave in a fan
    for j in range(19):
        x0 = -450 + j * 50
        u = np.clip(cyc * 1.6 - j * 0.03, 0, 1)
        if 0 < u < 1:
            yy = 140 - 700 * ease(u)
            line(cv, [(x0, yy), (x0 + 4, yy + 70)], 6, flat(hexc(FW[j % 6])), ow=0)
            disc(cv, x0, yy, 9, ramp('#fff8e0'), ow=0, shadow=0)
    disc(cv, 0, -420, 150, ramp('#ffffff', '#d8d8e0', '#ffffff'), ow=6)       # stopwatch
    box(cv, 0, -585, 28, 18, ramp('#c8c8d0'), r=6, ow=4)
    a = -np.pi / 2 + 2 * np.pi * cyc
    line(cv, [(0, -420), (120 * np.cos(a), -420 + 120 * np.sin(a))], 10, ramp('#e2283d'), ow=0)
    label(cv, '1 SEC', 0, -360, 56, (40, 40, 60), stroke=0)
    k = ease(np.clip(lt / 0.3, 0, 1))
    label(cv, '19!', 330, -600, 150 * k, GOLD)
    hook_text(cv, 'EVERY SECOND', lt, y=-800, size=120, color=(255, 255, 255), pop_t=0.0)
    return cv


def b5_computer(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#0a1430', '#1a2a5a', vignette=0.35)
    show(cv, T, xs=(-350, 330, 0), ys=(-680, -650, -560), period=1.0, r=170)
    box(cv, 0, -120, 330, 200, ramp('#2a2a34', '#14141a', '#4a4a58'), r=20, ow=6)   # laptop screen
    box(cv, 0, -120, 300, 172, ramp('#0a1a3a'), r=8, ow=0, shadow=0)
    for j in range(40):                                                       # music wave
        x = -270 + j * 14
        h = 30 + 40 * abs(np.sin(j * 0.7 + T * 6))
        line(cv, [(x, -180 - h / 2), (x, -180 + h / 2)], 6, ramp('#3af0ff'), ow=0)
    for j in range(6):                                                        # cue marks fired on the beat
        x = -240 + j * 96
        hit = ((T * 2 + j / 6) % 1) < 0.15
        disc(cv, x, -60, 22, flat(hexc(FW[j] if hit else '#3a4a6a')), ow=3)
    ph = (T * 0.5) % 1
    line(cv, [(-270 + 540 * ph, -270), (-270 + 540 * ph, 30)], 5, ramp('#ff3a5a'), ow=0)   # playhead
    box(cv, 0, 110, 380, 30, ramp('#8a8a98', '#4a4a58', '#b8b8c8'), r=12, ow=5)   # keyboard base
    for j in range(5):                                                        # cables out to the launchers
        line(cv, [(-300 + j * 150, 140), (-300 + j * 150 + 30 * np.sin(j), 280), (-420 + j * 210, 300)], 6, ramp('#e2483d' if j % 2 else '#ffd21a'), ow=2)
    k = ease(np.clip((lt - 0.4) / 0.3, 0, 1))
    rrect(cv, 0, -480, -0.05, 0, 0, 230 * k, 70 * k, ramp('#e2483d', '#a82a26', '#ff8070'))
    label(cv, 'NO HANDS', 0, -480, 80 * k, WHITE)
    hook_text(cv, 'COMPUTER FIRED', lt, y=-800, size=110, color=(255, 236, 80), pop_t=0.4)
    return cv


def b6_gone(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    f = ease(np.clip((lt - dur * 0.45) / (dur * 0.4), 0, 1))                  # the show ends, smoke drifts
    harbour(cv, T, fall=1 - f, nshow=f < 0.8, period=1.0)
    for j in range(8):
        x = -450 + j * 130 + 40 * np.sin(T * 0.5 + j)
        ell(cv, x, -520 + 30 * np.sin(T + j), 110, 50, ramp('#8a8a9a', '#5a5a6a', '#b8b8c8'), ow=0, alpha=0.35 * f)
    n = int(np.clip(lt / (dur * 0.4), 0, 1) * 15)
    rrect(cv, -230, -520, -0.05, 0, 0, 170, 110, ramp('#ffffff', '#e0e0e8', '#ffffff'))   # 15 months of calendar pages
    label(cv, str(n), -230, -545, 110, (200, 40, 50), stroke=0)
    label(cv, 'MONTHS', -230, -455, 44, (60, 60, 80), stroke=0)
    rrect(cv, 250, -520, 0.05, 0, 0, 170, 110, ramp('#ffd21a', '#c09a10', '#fff0a0'))
    label(cv, '12', 250, -545, 110, (60, 30, 10), stroke=0)
    label(cv, 'MINUTES', 250, -455, 44, (60, 30, 10), stroke=0)
    line(cv, [(-40, -520), (40, -520)], 14, ramp('#ffffff'), ow=3)
    return cv


BEATS = [hype(b0_boom, (0.4,)), hype(b1_crowd, (0.4,)), hype(b2_spots, (-0.75,)), hype(b3_shells, (0.2,)),
         hype(b4_persec, (0.0,)), hype(b5_computer, (0.4,)), hype(b6_gone, (-0.85,))]

if __name__ == '__main__':
    run(BEATS)
