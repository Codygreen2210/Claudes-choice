#!/usr/bin/env python3
"""The #1 YouTube Short of 2026 in crazy numbers (owner asked Dec 13 2026 for a video on the number one Short of 2026).
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on a phone already playing a Short while its view counter races toward 1.7 billion. Then: a family channel, title
means 'brought a car'; more views than people in any country; 54 years counting one a second; all top ten over a billion; half
with Hindi/Urdu titles; MrBeast at #10; Shorts get 200 billion views a day; payoff: the year's biggest Short equals about twelve
minutes of all Shorts views.
Facts: aifreeforever 'Most Viewed YouTube Shorts of 2026' (checked Dec 13 2026: #1 'Gadi laya' by BG Ki Masti, 1,703,850,247
views, posted Mar 29 2026; all top 10 over 1.0B; #10 MrBeast 'Guess The Animal' 1.04B). eMarketer (Jun 2025: Shorts average
200 billion daily views, announced at Cannes Lions 2025). Math: 1.7e9 s = 53.9 years; 1.7e9 / (200e9 / 1440 min) = 12.2 min.
Most populous country (India) ~1.45 billion. We never show the real video; the phone plays a generic toy-car clip."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

PHONE = ramp('#2a2a3a', '#101018', '#4a4a5a')
SCREEN = ramp('#ffe08a', '#ffb03a', '#fff4c8')
REDY = ramp('#ff2a3a', '#c0101a', '#ff8a90')
CARC = ramp('#2a8aff', '#1a5ad0', '#8ac0ff')
WHITE = ramp('#ffffff', '#e0e0e8', '#ffffff')
GREEN = ramp('#2ad88a', '#0a9a5a', '#8affc0')
GOLD = ramp('#ffd21a', '#e0a010', '#fff080')
GREY = ramp('#8a8aa0', '#5a5a70', '#c0c0d0')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def fmt(n):
    return '{:,}'.format(int(n))


def toycar(cv, x, y, s, col=REDY):
    box(cv, x, y - 40 * s, 110 * s, 34 * s, col, r=24 * s, ow=5)
    box(cv, x - 10 * s, y - 90 * s, 60 * s, 30 * s, col, r=20 * s, ow=5)
    box(cv, x - 10 * s, y - 90 * s, 48 * s, 18 * s, ramp('#c8ecff'), r=12 * s, ow=0, shadow=0)
    for wx in (-64, 64):
        disc(cv, x + wx * s, y - 6 * s, 26 * s, ramp('#2a2a3a'), ow=4); disc(cv, x + wx * s, y - 6 * s, 10 * s, WHITE, ow=2)


def phone(cv, x, y, s, T, content=True):
    box(cv, x, y, 250 * s, 470 * s, PHONE, r=60 * s, ow=7)
    box(cv, x, y, 222 * s, 438 * s, SCREEN, r=44 * s, ow=0, shadow=0)
    if content:
        box(cv, x, y + 260 * s, 222 * s, 120 * s, ramp('#6ad86a'), r=0, ow=0, shadow=0)
        toycar(cv, x + 90 * s * np.sin(T * 1.6), y + 160 * s, 1.0 * s)
        for k, (ix, ic) in enumerate(((180, '♥'), (180, '💬'))):
            pass
        for k in range(3):                                                    # side buttons of a Shorts screen
            disc(cv, x + 180 * s, y - 40 * s + k * 110 * s, 34 * s, ramp('#ffffff'), ow=3, alpha=0.85)
        box(cv, x - 60 * s, y + 380 * s, 120 * s, 14 * s, ramp('#ffffff'), r=8 * s, ow=0, shadow=0, alpha=0.8)


def bar(cv, x, ybase, w, h, col, a=1.0):
    if h > 1:
        box(cv, x, ybase - h / 2, w / 2, h / 2, col, r=min(16, w / 2), ow=4, alpha=a)


def person(cv, x, y, s, col):
    disc(cv, x, y - 70 * s, 22 * s, ramp('#f0b48a'), ow=2)
    box(cv, x, y - 20 * s, 22 * s, 30 * s, col, r=16 * s, ow=2)


def clock(cv, x, y, r, frac):
    disc(cv, x, y, r, WHITE, ow=7)
    for j in range(12):
        a = j / 12 * 2 * np.pi
        line(cv, [(x + 0.78 * r * np.cos(a), y + 0.78 * r * np.sin(a)), (x + 0.9 * r * np.cos(a), y + 0.9 * r * np.sin(a))], 6, PHONE)
    a = frac * 2 * np.pi - np.pi / 2
    line(cv, [(x, y), (x + 0.75 * r * np.cos(a), y + 0.75 * r * np.sin(a))], 14, REDY, ow=2)
    a2 = frac / 12 * 2 * np.pi - np.pi / 2
    line(cv, [(x, y), (x + 0.48 * r * np.cos(a2), y + 0.48 * r * np.sin(a2))], 18, PHONE, ow=2)
    disc(cv, x, y, 16, PHONE, ow=0, shadow=0)


TOP10 = [1.70, 1.60, 1.48, 1.26, 1.17, 1.17, 1.12, 1.12, 1.06, 1.04]
HINDI = {0, 1, 3, 6, 8}                                                       # titles written in Hindi/Urdu


def chart(cv, T, k, hi=None, line1=0.0, mr=0.0):
    """top-10 bars; k grows them; hi = set of highlighted indexes; line1 = alpha of the 1-billion line"""
    base, scale = 640, 620
    for i, v in enumerate(TOP10):
        x = -450 + i * 100
        col = GOLD if (hi is not None and i in hi) else (REDY if i == 9 and mr > 0 else ramp('#6ab0ff', '#3a78d0', '#b0d8ff'))
        a = 1.0 if hi is None or i in hi or (i == 9 and mr > 0) else 0.35
        bar(cv, x, base, 70, v * scale * k, col, a)
        label(cv, str(i + 1), x, base + 50, 46, (255, 255, 255))
    if line1 > 0:
        y = base - scale
        for xx in np.arange(-520, 520, 60):
            line(cv, [(xx, y), (xx + 34, y)], 10, ramp('#ffffff'), a=line1)
        label(cv, '1 BILLION', 330, y - 50, 60, (255, 255, 255), a=line1)


# ---------------------------------------------------------------- beats
def b0_counter(lt, dur, T):
    """Frame one: a phone playing a Short, the view counter racing up. Runs on lt only (the loop beat reuses it)."""
    cv = Canvas(0, 60, 1.0)
    cv.background('#ff2a5a', '#ffb03a', vignette=0.3)
    for j in range(16):                                                       # little view eyes flying out of the phone
        u = (lt * 0.7 + j / 16) % 1
        a = j / 16 * 2 * np.pi
        x, y = 360 * u * np.cos(a) * 1.6, -40 + 520 * u * np.sin(a)
        disc(cv, x, y, 26 * (1 - u) + 6, WHITE, ow=3, alpha=1 - u)
        disc(cv, x, y, 10 * (1 - u) + 2, PHONE, ow=0, shadow=0, alpha=1 - u)
    phone(cv, 0, 40, 1.0, lt)
    u = float(np.clip((lt + 2.9) / 8.4, 0, 1))
    n = 1.70385e9 * (1 - (1 - u) ** 2.2)
    box(cv, 0, -560, 470, 90, PHONE, r=40, ow=6)
    label(cv, fmt(n), 0, -560, 100, (255, 236, 80), stroke=0)
    label(cv, 'VIEWS', 0, -440, 70, (255, 255, 255))
    hook_text(cv, '#1 OF 2026', lt, y=-800, size=160, color=(255, 255, 255), pop_t=-10.0)
    return cv


def b1_family(lt, dur, T):
    cv = Canvas(0, 200, 1.0)
    cv.background('#3aa8ff', '#c8ecff', vignette=0.25)
    box(cv, 0, 760, 900, 400, ramp('#c8b090', '#a08a6a', '#e8d4b0'), r=0, ow=0, shadow=0)
    k = ease(np.clip(lt / (dur * 0.4), 0, 1))
    toycar(cv, 700 - 560 * k, 700, 3.0, CARC)                                 # a real car rolling in
    guy(cv, -380, 760, 0.62, face='happy', arms=(reach(-1, -160, -620, bend=1), reach(1, 160, -620, bend=-1)))
    guy(cv, -160, 760, 0.55, face='happy', woman=True, arms=(reach(-1, -150, -600, bend=1), (12, 0)))
    guy(cv, -270, 760, 0.36, face='happy', arms=(reach(-1, -150, -620, bend=1), reach(1, 150, -620, bend=-1)))
    slabel(cv, 'BG KI MASTI', 0, -560, 100, (255, 255, 255))
    if lt > dur * 0.5:
        hook_text(cv, '"BROUGHT A CAR"', lt, y=-800, size=100, color=(255, 236, 80), pop_t=dur * 0.5)
    return cv


def b2_country(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#7a3aff', '#ff7ad0', vignette=0.25)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    bar(cv, -220, 640, 260, 1.45 / 1.7 * 980 * k, GREEN)
    bar(cv, 220, 640, 260, 980 * k, GOLD)
    for j in range(int(10 * k)):                                              # people on the country bar
        person(cv, -310 + (j % 5) * 45, 620 - (j // 5) * 110, 1.0, ramp(['#ff5a8a', '#2a8aff', '#ffd21a'][j % 3]))
    label(cv, 'BIGGEST', -220, 720, 70, (255, 255, 255))
    label(cv, 'COUNTRY', -220, 790, 70, (255, 255, 255))
    label(cv, 'VIEWS', 220, 740, 80, (255, 255, 255))
    if k > 0.9:
        label(cv, '1.7B', 220, -400, 120, (255, 236, 80))
        label(cv, '1.45B', -220, -250, 100, (200, 255, 220))
    hook_text(cv, 'MORE THAN', lt, y=-800, size=160, color=(255, 255, 255), pop_t=0.1)
    return cv


def b3_years(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad8a8', '#0a5a6a', vignette=0.3)
    clock(cv, 0, -280, 250, lt * 2.4)
    yrs = int(np.clip(lt / (dur * 0.75), 0, 1) * 54)
    box(cv, 0, 150, 300, 110, PHONE, r=40, ow=6)
    label(cv, '%d YEARS' % yrs, 0, 150, 150, (255, 236, 80), stroke=0)
    hook_text(cv, '1 VIEW A SECOND', lt, y=-800, size=96, color=(255, 255, 255), pop_t=0.1)
    return cv


def b4_top10(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2a1a6a', '#7a3aff', vignette=0.3)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    chart(cv, T, k, line1=float(np.clip((lt - dur * 0.5) / 0.3, 0, 1)))
    hook_text(cv, 'TOP 10', lt, y=-800, size=170, color=(255, 236, 80), pop_t=0.1)
    if lt > dur * 0.6:
        slabel(cv, 'ALL OVER', 0, -560, 110, (255, 255, 255))
    return cv


def b5_hindi(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff8a3a', '#ffe08a', vignette=0.25)
    chart(cv, T, 1.0, hi=HINDI)
    hook_text(cv, 'HALF', lt, y=-800, size=200, color=(255, 255, 255), pop_t=0.1)
    slabel(cv, 'HINDI / URDU', 0, -560, 100, (60, 30, 10))
    return cv


def b6_beast(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a1a3a', '#5a2a8a', vignette=0.35)
    chart(cv, T, 1.0, hi=set(), mr=1.0)
    k = ease(np.clip((lt - 0.3) / 0.4, 0, 1))
    x = -450 + 9 * 100
    line(cv, [(x, -260), (x, 40)], 14, ramp('#ffffff'), ow=3, a=k)
    pts = [(x - 40, 0), (x + 40, 0), (x, 60)]
    cv.shape(poly(pts), pbox(pts, 4), WHITE, ow=3, alpha=k)
    label(cv, 'MRBEAST', 200, -320, 100, (255, 120, 120), a=k)
    label(cv, '#10', 200, -200, 120, (255, 255, 255), a=k)
    hook_text(cv, 'BIGGEST STAR', lt, y=-800, size=112, color=(255, 255, 255), pop_t=0.1)
    return cv


def b7_daily(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff2a5a', '#7a1aff', vignette=0.3)
    for j in range(14):                                                       # phones raining down
        u = (T * 0.45 + j / 14) % 1
        x = -480 + (j * 151) % 960
        box(cv, x, -1000 + 2000 * u, 50, 90, PHONE, r=16, ow=4)
        box(cv, x, -1000 + 2000 * u, 40, 76, SCREEN, r=10, ow=0, shadow=0)
    k = ease(np.clip((lt - 0.3) / (dur * 0.5), 0, 1))
    box(cv, 0, -120, 500, 110, PHONE, r=40, ow=6)
    label(cv, fmt(200e9 * k), 0, -120, 96, (255, 236, 80), stroke=0)
    label(cv, 'VIEWS EVERY DAY', 0, 60, 90, (255, 255, 255))
    hook_text(cv, 'THE CRAZY PART', lt, y=-800, size=108, color=(255, 255, 255), pop_t=0.1)
    return cv


def b8_twelve(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ffd21a', '#ff5a3a', vignette=0.25)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    disc(cv, 0, -150, 330, WHITE, ow=8)
    wedge = [(0, -150)] + [(300 * np.cos(a), -150 + 300 * np.sin(a)) for a in np.linspace(-np.pi / 2, -np.pi / 2 + 2 * np.pi * 12 / 60 * k, 30)]
    if k > 0.02:
        cv.shape(poly(wedge), pbox(wedge, 4), REDY, ow=3)
    for j in range(12):
        a = j / 12 * 2 * np.pi
        line(cv, [(260 * np.cos(a), -150 + 260 * np.sin(a)), (300 * np.cos(a), -150 + 300 * np.sin(a))], 8, PHONE)
    label(cv, '%d MIN' % int(12 * k), 0, 620, 150, (255, 255, 255))
    if k > 0.95:
        hook_text(cv, 'JUST 12 MINUTES', lt, y=-800, size=115, color=(255, 255, 255), pop_t=dur * 0.6)
    return cv


BEATS = [hype(b0_counter, (0.5,), speed=True), hype(b1_family, (-0.5,)), hype(b2_country, (-0.6,)), hype(b3_years, (-0.75,)),
         hype(b4_top10, (-0.6,)), hype(b5_hindi, (0.1,)), hype(b6_beast, (0.4,)), hype(b7_daily, (-0.6,), speed=True),
         hype(b8_twelve, (-0.6,))]

if __name__ == '__main__':
    run(BEATS)
