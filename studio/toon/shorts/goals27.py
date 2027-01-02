#!/usr/bin/env python3
"""New goals for 2027: Quitter's Day, 4,000 years of New Year promises, and the one trick that makes goals stick. ~31 s.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens mid-sprint: a guy pounding a treadmill in a packed January gym, goals list flying, a countdown flipping to 10 DAYS.
Then: Strava's Quitter's Day (Tue Jan 12 2027, Strava x Runna); Babylonians ~4,000 years ago promised their gods to pay debts
and return borrowed farm tools (History.com, NPR); Swedish study of 1,066 people (Oscarsson et al., PLOS ONE 2020): approach
goals 58.9% vs avoidance goals 47.1% after a year; payoff: say "start walking", not "stop eating junk".
All people are generic figures."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect

GOLD = (255, 220, 60)
WHITE = (255, 255, 255)
SEPIA = ramp('#d8bc8a', '#8a6a44', '#f0dcb0')
SHIRTS = ['#e2483d', '#2a8aff', '#ffd21a', '#3af0a0', '#b46aff', '#ff8a2a', '#ff5a9a']


def ell(cv, x, y, rx, ry, rmp, ow=4, alpha=1.0):
    cv.shape(ellipse(x, y, rx, ry), (x - rx - 8, y - ry - 8, x + rx + 8, y + ry + 8), rmp, ow=ow, alpha=alpha)


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def gym_bg(cv, T):
    cv.background('#2a3a6a', '#6a4aa8', vignette=0.3)
    for j in range(4):                                                        # big windows
        box(cv, -420 + j * 280, -520, 110, 170, ramp('#8ac8ff', '#4a8ac8', '#d0f0ff'), r=10, ow=5, alpha=0.8)
    box(cv, 0, 520, 700, 420, ramp('#3a3a48', '#24242e', '#5a5a6a'), r=0, ow=0)   # rubber floor
    for j in range(8):
        line(cv, [(-700 + j * 200, 120), (-700 + j * 200 - 120, 960)], 3, ramp('#4a4a5a'), a=0.7)


def weights(cv, T):
    """a dumbbell rack in the foreground, with a water bottle and a kettlebell"""
    box(cv, 0, 700, 560, 24, ramp('#8a8a98', '#4a4a58', '#c8c8d8'), r=10, ow=5)
    for sx in (-520, 520):
        line(cv, [(sx, 710), (sx, 860)], 18, ramp('#6a6a7a'), ow=3)
    for j in range(8):
        x = -440 + j * 125
        col = ramp(['#e2483d', '#2a8aff', '#ffd21a', '#3af0a0'][j % 4], '#2a2a34', '#ffffff')
        line(cv, [(x - 38, 660), (x + 38, 660)], 14, ramp('#c8c8d8'), ow=3)
        for dx in (-40, 40):
            box(cv, x + dx, 660, 16, 34, col, r=8, ow=4)
    disc(cv, 380, 820, 70, ramp('#2a2a34', '#14141a', '#4a4a58'), ow=5)        # kettlebell
    line(cv, [(340, 760), (350, 720), (410, 720), (420, 760)], 16, ramp('#2a2a34'), ow=3)
    box(cv, -380, 800, 34, 80, ramp('#3ac0ff', '#1a7ab0', '#aaf0ff'), r=14, ow=4, alpha=0.9)   # water bottle
    box(cv, -380, 710, 20, 14, ramp('#ffffff'), r=5, ow=3)


def treadmill(cv, x, y, s, T, speed=1.0):
    """a treadmill seen from the front-side; the belt streaks run with speed"""
    box(cv, x, y, 230 * s, 30 * s, ramp('#2a2a34', '#14141a', '#4a4a58'), r=14 * s, ow=5)      # deck
    for j in range(8):                                                        # belt streaks
        u = (T * 2.5 * speed + j / 8) % 1
        line(cv, [(x - 210 * s + 420 * s * u, y - 8 * s), (x - 180 * s + 420 * s * u, y - 8 * s)], 5 * s, ramp('#6a6a7a'), ow=0)
    for sx in (-1, 1):                                                        # rails and posts up to the console
        line(cv, [(x + sx * 150 * s, y - 20 * s), (x + sx * 130 * s, y - 330 * s)], 16 * s, ramp('#a0a8b8', '#5a6070', '#d0d8e8'), ow=4)
    box(cv, x, y - 350 * s, 190 * s, 80 * s, ramp('#2a2a34', '#14141a', '#4a4a58'), r=20 * s, ow=6)   # console in front of the runner
    box(cv, x, y - 360 * s, 150 * s, 44 * s, ramp('#0a2a1a'), r=8 * s, ow=0, shadow=0)
    label(cv, f'{6 + 4 * speed:.1f} MPH', x, y - 360 * s, 48 * s, (90, 255, 140), stroke=0)


def runner(cv, x, y, s, T, shirt='#e2483d', face='pain', speed=1.0, woman=False):
    """a guy running behind the treadmill console: body bobbing, arms pumping (legs hidden by the console)"""
    ph = T * 7 * speed
    bob = 14 * s * abs(np.sin(ph))
    sw = np.sin(ph)
    jeans = ramp('#3a5a9a', '#1a2a5a', '#6a8ac8')
    for sx, lift in ((-1, max(0.0, sw)), (1, max(0.0, -sw))):                 # running legs: knees lift in turn
        hip = (x + sx * 50 * s, y - bob - 370 * s)
        knee = (x + sx * 62 * s, y - bob - 200 * s - 110 * s * lift)
        foot = (x + sx * 56 * s, y - 40 * s - 150 * s * lift)
        line(cv, [hip, knee, foot], 90 * s, jeans, ow=4)
        ell(cv, foot[0] + sx * 6 * s, foot[1] + 24 * s, 52 * s, 26 * s, ramp('#ffffff', '#c8c8d0', '#ffffff'), ow=4)   # sneaker
    u = 0.5 + 0.5 * sw
    arms = (reach_move(-1, u, (-170, -620), rest=reach(-1, -200, -470)), reach_move(1, 1 - u, (170, -620), rest=reach(1, 200, -470)))
    guy(cv, x, y - bob, s, face=face, arms=arms, shirt=ramp(shirt), legs=False, woman=woman)
    if face == 'pain':                                                        # sweat drops flying off
        for j in range(3):
            u = (T * 1.8 + j / 3) % 1
            disc(cv, x + (60 + 80 * u) * s * (1 if j % 2 else -1), y - bob - 760 * s - 40 * s * u + 160 * s * u * u, 9 * s, ramp('#8ad8ff', '#3a8ac8', '#ffffff'), ow=2, alpha=1 - u)


def goal_list(cv, x, y, s, T, fly=0.0, a=1.0):
    box(cv, x, y, 150 * s, 190 * s, ramp('#fff8e8', '#e0d8c8', '#ffffff'), r=12 * s, ow=5, alpha=a)
    label(cv, '2027 GOALS', x, y - 150 * s, 42 * s, (200, 40, 50), stroke=0, a=a)
    for j, t in enumerate(('GYM', 'SAVE $', 'READ', 'SLEEP')):
        yy = y - 80 * s + j * 60 * s
        box(cv, x - 105 * s, yy, 16 * s, 16 * s, ramp('#ffffff'), r=4 * s, ow=3, alpha=a)
        label(cv, t, x + 20 * s, yy, 38 * s, (40, 40, 60), stroke=0, a=a)


def ziggurat(cv, x, y, s):
    for j in range(5):
        w, h = (320 - j * 56) * s, 52 * s
        box(cv, x, y - j * 2 * h + h, w, h, ramp('#d8b87a', '#9a7a44', '#f0d8a0'), r=4, ow=5)
    box(cv, x, y - 30 * s, 40 * s, 60 * s, ramp('#5a3a1a'), r=6, ow=3)


def robe_man(cv, x, y, s, T, carry='hoe', d=1, face='calm'):
    """a generic Babylonian-style figure: long robe, beard, carrying something"""
    near = reach(d, 240 * d, -520)
    arms = (near, (12, 0)) if d < 0 else ((12, 0), near)
    guy(cv, x, y, s, face=face, arms=arms, shirt=ramp('#4a6ac8', '#2a3a88', '#8aa8ff'),
        pants=ramp('#4a6ac8', '#2a3a88', '#8aa8ff'), coat=True, legs=True, hair=ramp('#2a1a10'))
    ell(cv, x + 10 * s * d, y - 630 * s, 48 * s, 34 * s, ramp('#2a1a10'), ow=3)          # beard
    hx, hy = x + 240 * d * s, y - 520 * s
    if carry == 'hoe':
        line(cv, [(hx - 40 * s * d, hy + 200 * s), (hx + 40 * s * d, hy - 240 * s)], 12 * s, ramp('#8a5a2a', '#5a3a1a', '#b07a4a'), ow=3)
        pts = [(hx + 40 * s * d, hy - 240 * s), (hx + 120 * s * d, hy - 200 * s), (hx + 100 * s * d, hy - 170 * s), (hx + 30 * s * d, hy - 210 * s)]
        cv.shape(poly(pts), pbox(pts, 4), ramp('#8a8a98', '#4a4a58', '#c8c8d8'), ow=4)
    else:
        ell(cv, hx, hy + 40 * s, 52 * s, 46 * s, ramp('#c8a45a', '#8a6a24', '#f0d08a'), ow=4)    # a bag of coins
        line(cv, [(hx - 20 * s, hy), (hx + 20 * s, hy)], 8 * s, ramp('#5a3a1a'))


def person_icon(cv, x, y, s, col, a=1.0):
    ell(cv, x, y + 14 * s, 22 * s, 18 * s, ramp(col, '#2a2a3a', '#ffffff'), ow=3, alpha=a)
    disc(cv, x, y - 20 * s, 14 * s, ramp('#f6c4a0', '#d4966e', '#ffe0c8'), ow=3, alpha=a)


# ---------------------------------------------------------------- beats
def b0_sprint(lt, dur, T):
    """Frame one: a guy sprinting on a treadmill in a packed gym, a countdown flipping to 10 DAYS. Runs on lt only."""
    cv = Canvas(6 * np.sin(lt * 0.8), 0, 1.0 + 0.03 * np.sin(lt * 0.7))
    gym_bg(cv, lt)
    for j, x in enumerate((-400, 400)):                                       # the gym packed in January
        runner(cv, x, 190, 0.45, lt + j * 0.7, shirt=SHIRTS[j + 2], face='calm', woman=j == 1)
        treadmill(cv, x, 190, 0.5, lt + j, speed=0.6)
    runner(cv, 0, 330, 0.72, lt, shirt='#e2483d', face='pain', speed=1.2)
    treadmill(cv, 0, 330, 0.85, lt, speed=1.2)
    weights(cv, lt)
    k = 1 + 0.06 * np.sin(lt * 8)
    rrect(cv, 300, -330, 0.08, 0, 0, 160 * k, 90 * k, ramp('#e2483d', '#a01a2a', '#ff6a70'))
    label(cv, '10 DAYS', 300, -330, 80 * k, WHITE)
    goal_list(cv, -300, -330, 0.75, lt)
    hook_text(cv, '2027 GOALS!', lt, y=-800, size=130, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_quit(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    gym_bg(cv, T)
    weights(cv, T)
    box(cv, 380, 0, 100, 200, ramp('#8a5a3a', '#5a3a1a', '#b07a5a'), r=10, ow=5)          # the exit door
    label(cv, 'EXIT', 380, -240, 50, (120, 255, 140))
    k = np.clip(lt / dur, 0, 1)
    for j in range(5):                                                        # people walking out, one after another
        u = np.clip(k * 1.8 - j * 0.18, 0, 1)
        x = -420 + j * 90 + (760 - j * 90) * ease(u)
        if u < 0.98:
            guy(cv, x, 200 + 6 * np.sin(T * 8 + j), 0.34, face='calm', shirt=ramp(SHIRTS[j]), woman=j % 2 == 1,
                arms=(reach(-1, -180, -380), reach(1, 180, -380)), legs=True)
    rrect(cv, 0, -420, -0.04, 0, 0, 220, 200, ramp('#ffffff', '#e0e0e8', '#ffffff'))    # calendar page
    box(cv, 0, -590, 220, 36, ramp('#e2483d', '#a82a26', '#ff8070'), r=14, ow=0, shadow=0)
    label(cv, 'JAN', 0, -590, 60, WHITE, stroke=0)
    label(cv, '12', 0, -390, 190, (40, 40, 60), stroke=0)
    m = ease(np.clip((lt - 0.6) / 0.3, 0, 1))
    if m > 0:                                                                 # the QUITTER'S DAY stamp
        rrect(cv, 0, -400, -0.2, 0, 0, 260 * m, 60 * m, ramp('#ff3a3a', '#a01a1a', '#ff8a8a'))
        label(cv, "QUITTER'S DAY", 0, -400, 64 * m, WHITE)
    return cv


def b2_back(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.06 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ffcf7a', '#c87a3a', vignette=0.35)
    disc(cv, 300, -560, 110, ramp('#fff4c0', '#ffc040', '#ffffff'), ow=0)     # desert sun
    box(cv, 0, 520, 700, 420, ramp('#e8c888', '#b08a4a', '#f8e0a8'), r=0, ow=0)
    ziggurat(cv, 0, 250, 0.9)
    for j in range(3):                                                        # palms
        x = -480 + j * 480 if j != 1 else 420
        line(cv, [(x, 300), (x + 20, 30)], 18, ramp('#8a6a3a'), ow=3)
        for m in range(5):
            a = -0.3 + m * 0.5
            line(cv, [(x + 20, 30), (x + 20 + 110 * np.cos(a + np.pi * 0.85), 30 - 40 + 60 * np.sin(a))], 14, ramp('#3aa85a'), ow=3)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    label(cv, f'{int(4000 * k):,}', 0, -520, 180, (120, 60, 20), stroke=0)
    label(cv, 'YEARS AGO', 0, -390, 70, (120, 60, 20), stroke=0)
    for j in range(8):                                                        # time-swirl streaks
        u = (T * 1.5 + j / 8) % 1
        line(cv, [(-600 + 1200 * u, -700 + j * 170), (-500 + 1200 * u, -700 + j * 170)], 6, ramp('#ffffff'), a=0.35)
    hook_text(cv, '4,000 YEARS', lt, y=-800, size=130, color=(255, 255, 255), pop_t=0.2)
    return cv


def b3_babylon(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ffcf7a', '#c87a3a', vignette=0.35)
    box(cv, 0, 520, 700, 420, ramp('#e8c888', '#b08a4a', '#f8e0a8'), r=0, ow=0)
    cv.glow(circle(0, -200, 160), (-400, -600, 400, 200), '#fff0a0', 200, 0.5 + 0.15 * np.sin(T * 3))
    ziggurat(cv, 0, -60, 0.6)
    k = ease(np.clip(lt / (dur * 0.7), 0, 1))
    for r in range(4):                                                        # green crop rows (it was planting season)
        y = 470 + r * 110
        for c in range(9):
            x = -480 + c * 120 + 30 * (r % 2)
            ell(cv, x, y, 34, 20, ramp('#4ac06a', '#2a7a44', '#8ae0a0'), ow=3)
            line(cv, [(x, y - 10), (x, y - 50)], 6, ramp('#3aa85a'), ow=0)
    robe_man(cv, -380 + 150 * k, 320, 0.55, T, carry='hoe', d=1)               # returning the borrowed farm tool
    robe_man(cv, 330, 320, 0.55, T, carry='coins', d=-1, face='calm')          # paying the debt
    label(cv, 'RETURN TOOLS', -230, -560, 64, (120, 60, 20), stroke=0)
    label(cv, 'PAY DEBTS', 250, -460, 64, (120, 60, 20), stroke=0)
    return cv


def b4_sweden(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2a6ac8', '#123a7a', vignette=0.3)
    box(cv, 0, -560, 180, 110, ramp('#2a6ac8'), r=6, ow=5)                    # a plain blue-and-yellow cross flag
    box(cv, -40, -560, 26, 110, ramp('#ffd21a'), r=0, ow=0, shadow=0)
    box(cv, 0, -560, 180, 24, ramp('#ffd21a'), r=0, ow=0, shadow=0)
    k = np.clip(lt / (dur * 0.7), 0, 1)
    n = int(60 * k)
    for i in range(n):                                                        # the study group filling in (1 icon = ~18 people)
        r, c = divmod(i, 10)
        person_icon(cv, -405 + c * 90, -250 + r * 100, 1.25, SHIRTS[i % 7])
    rrect(cv, 0, -390, 0.04, 0, 0, 250, 60, ramp('#ffd21a', '#c09a10', '#fff0a0'))
    label(cv, f'{int(1066 * k):,} PEOPLE', 0, -390, 70, (40, 30, 10), stroke=0)
    hook_text(cv, 'ONE TRICK', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.4)
    return cv


def b5_bars(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a2a4a', '#3a1a6a', vignette=0.3)
    line(cv, [(-400, 200), (400, 200)], 10, ramp('#ffffff'), ow=0)
    k = ease(np.clip((lt - 0.2) / (dur * 0.6), 0, 1))
    for x, pct, col, name in ((-180, 59, ('#3af0a0', '#1a9a5a', '#aaffd0'), 'START'), (180, 47, ('#ff5a7a', '#a02a4a', '#ff9ab0'), 'QUIT')):
        h = 7.5 * pct * k
        box(cv, x, 200 - h / 2, 110, max(h / 2, 1), ramp(*col), r=14, ow=5)
        label(cv, f'{int(pct * k)}%', x, 200 - h - 70, 110, WHITE)
        label(cv, name, x, 260, 70, (230, 230, 255))
    if k > 0.95:
        cv.glow(circle(-180, -300, 60), (-400, -500, 40, -100), '#3af0a0', 120, 0.5)
        label(cv, 'WINNER', -180, -650, 70, GOLD)
    return cv


def b6_say(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#3ac07a', '#1a6a8a', vignette=0.3)
    k = ease(np.clip((lt - 0.2) / 0.3, 0, 1))
    rrect(cv, 0, -560, 0.03, 0, 0, 300, 70, ramp('#ff5a7a', '#a02a4a', '#ff9ab0'))
    label(cv, 'STOP EATING JUNK', 0, -560, 66, WHITE)
    if k > 0:
        line(cv, [(-300, -560), (-300 + 600 * k, -560)], 14, ramp('#1a1a1a'), ow=0)   # crossed out
    m = ease(np.clip((lt - dur * 0.45) / 0.35, 0, 1))
    rrect(cv, 0, -420, -0.03, 0, 0, 320 * m, 80 * m, ramp('#ffd21a', '#c09a10', '#fff0a0'))
    label(cv, 'START WALKING!', 0, -420, 76 * m, (40, 30, 10), stroke=0)
    box(cv, 0, 380, 700, 160, ramp('#8ac86a', '#5a9a3a', '#b0e890'), r=0, ow=0)    # a sunny path
    for j in range(6):                                                        # path stripes sliding by
        u = (T * 0.6 + j / 6) % 1
        box(cv, 600 - 1200 * u, 320, 60, 10, ramp('#e8d8a8'), r=4, ow=0, shadow=0)
    sw = np.sin(T * 6)
    guy(cv, 0, 300 - 8 * abs(sw), 0.55, face='calm', shirt=ramp('#3a8aff'),
        arms=(reach_move(-1, 0.5 + 0.5 * sw, (-215, -400), rest=reach(-1, -215, -320)), reach_move(1, 0.5 - 0.5 * sw, (215, -400), rest=reach(1, 215, -320))), legs=True)
    disc(cv, 360, -160, 90, ramp('#fff4a0', '#ffc020', '#ffffff'), ow=0)
    return cv


BEATS = [hype(b0_sprint, (0.4,)), hype(b1_quit, (0.6,)), hype(b2_back, (0.2,)), hype(b3_babylon, (-0.7,)),
         hype(b4_sweden, (0.4,)), hype(b5_bars, (-0.65,)), hype(b6_say, (-0.45,))]

if __name__ == '__main__':
    run(BEATS)
