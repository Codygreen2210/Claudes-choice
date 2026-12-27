#!/usr/bin/env python3
"""Baby bones: babies are born with about 300 bones, grown-ups have 206. ~25 s. Hyped look (owner, Nov 21).
Opens on a baby crawling while an X-ray scanner sweeps over it, lighting up a skeleton made of lots of little pieces.
Then: 300 vs 206; the skull is soft plates that slide and overlap so the head can squeeze out at birth; the gaps are the
soft spots, closed by about age two; kneecaps start as rubbery cartilage; the bones fuse like puzzle pieces; payoff: you never
lost a hundred bones, they grew into each other.
Facts: Cleveland Clinic (275-300 bones at birth vs 206, five major skull bones mold during delivery, fontanelles), Healthline
(around 300, kneecaps are cartilage that turns to bone between 2 and 6), ScienceBlog (plates slide and overlap during birth),
fontanelles close by 18-24 months. Birth is shown only as the head passing through a ring, nothing graphic."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect

SKIN = ramp('#f6c4a0', '#d4966e', '#ffe0c8')
DIAPER = ramp('#ffffff', '#d8d8e8', '#ffffff')
BONE = ramp('#f4fbff', '#a8d8f0', '#ffffff')
CART = ramp('#6ad8ff', '#2a8ac8', '#c0f0ff')
GOLD = (255, 220, 60)
WHITE = (255, 255, 255)
PLATES = ['#ff8a9a', '#ffd25a', '#7ae0a0', '#7ab8ff', '#c89aff']


def ell(cv, x, y, rx, ry, rmp, ow=4, alpha=1.0):
    cv.shape(ellipse(x, y, rx, ry), (x - rx - 8, y - ry - 8, x + rx + 8, y + ry + 8), rmp, ow=ow, alpha=alpha)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def crawl_pose(x, y, s, ph):
    """joints of a baby crawling right, hands and knees on y. ph = crawl phase in radians"""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    bob = 6 * np.sin(2 * ph)
    sh, hp = P(70, -150 + bob), P(-110, -140 + bob)
    J = {'sh': sh, 'hp': hp, 'head': P(170, -200 + bob)}
    for k, o in (('a', 0.0), ('b', np.pi)):                                  # two arms, two legs, opposite phase
        sw = np.sin(ph + o)
        lift = max(0.0, np.cos(ph + o)) * 22
        J['hand' + k] = P(100 + 40 * sw, -lift)
        J['elb' + k] = lerp(sh, J['hand' + k], 0.5)
        J['elb' + k] = (J['elb' + k][0] + 10 * s, J['elb' + k][1])
        J['knee' + k] = P(-60 - 40 * sw, -lift)
        J['foot' + k] = P(-180 - 40 * sw, -40 - lift)
    return J


def crawl_baby(cv, J, s, T, far=False):
    for k in ('b', 'a'):                                                     # far limbs first, darker
        dark = k == 'b'
        sk = ramp('#d8a07a') if dark else SKIN
        line(cv, [J['hp'], J['knee' + k], J['foot' + k]], 40 * s, sk, ow=4)
        line(cv, [J['sh'], J['elb' + k], J['hand' + k]], 34 * s, sk, ow=4)
        if k == 'b':
            mx, my = lerp(J['sh'], J['hp'], 0.5)
            ang = np.arctan2(J['sh'][1] - J['hp'][1], J['sh'][0] - J['hp'][0])
            cv.shape(ellipse(mx, my, 130 * s, 70 * s), (mx - 150 * s, my - 90 * s, mx + 150 * s, my + 90 * s), ramp('#7ac8ff', '#3a8ad8', '#c0e8ff'), ow=5)
            ell(cv, J['hp'][0] - 10 * s, J['hp'][1], 66 * s, 58 * s, DIAPER, ow=4)
    hx, hy = J['head']
    disc(cv, hx - 70 * s, hy + 5 * s, 22 * s, SKIN, ow=4)                    # ear
    disc(cv, hx, hy, 92 * s, SKIN, ow=5)
    disc(cv, hx - 70 * s, hy + 5 * s, 22 * s, SKIN, ow=4)
    line(cv, [(hx - 20 * s, hy - 88 * s), (hx, hy - 118 * s), (hx + 22 * s, hy - 104 * s)], 9 * s, ramp('#8a5a3a'))
    ell(cv, hx + 48 * s, hy + 30 * s, 18 * s, 11 * s, ramp('#ff8aa0'), ow=0, alpha=0.6)
    disc(cv, hx + 40 * s, hy - 12 * s, 13 * s, ramp('#2a1a14'), ow=0, shadow=0)
    disc(cv, hx + 44 * s, hy - 17 * s, 4 * s, ramp('#ffffff'), ow=0, shadow=0)
    line(cv, [(hx + 50 * s, hy + 46 * s), (hx + 66 * s, hy + 50 * s), (hx + 78 * s, hy + 42 * s)], 5 * s, ramp('#8a3a3a'))


def bone(cv, a, b, w, gap=0.0, rmp=BONE, alpha=1.0):
    """a bone from a to b, split into two pieces with a gap (0 = one solid bone)"""
    if gap <= 0:
        line(cv, [a, b], w, rmp, ow=3, a=alpha)
        disc(cv, a[0], a[1], w * 0.62, rmp, ow=3, alpha=alpha)
        disc(cv, b[0], b[1], w * 0.62, rmp, ow=3, alpha=alpha)
        return
    m1, m2 = lerp(a, b, 0.5 - gap / 2), lerp(a, b, 0.5 + gap / 2)
    for p, q in ((a, m1), (m2, b)):
        line(cv, [p, q], w, rmp, ow=3, a=alpha)
        disc(cv, p[0], p[1], w * 0.55, rmp, ow=3, alpha=alpha)
        disc(cv, q[0], q[1], w * 0.55, rmp, ow=3, alpha=alpha)


def skull_plates(cv, x, y, r, gap, T, slide=0.0, glow=0.0):
    """a skull from the side: a bone dome cut into 5 coloured plates by glowing seams; gap opens the seams,
    slide (0..1) pushes plates over each other and squeezes the head narrower"""
    sx = 1 - 0.18 * slide
    ell(cv, x, y, r * sx, r, BONE, ow=5)                                       # the skull
    ell(cv, x, y + r * 0.62, r * 0.55 * sx, r * 0.32, BONE, ow=4)              # jaw
    for j in range(5):                                                         # plates on the dome
        a0 = np.pi + j * np.pi / 5 + 0.05 + gap
        a1 = a0 + np.pi / 5 - 0.10 - 2 * gap
        push = (-1 if j < 2 else (1 if j > 2 else 0)) * slide * 0.12 * r
        pts = [(x + push + r * 0.45 * sx * np.cos(a), y + r * 0.45 * np.sin(a)) for a in np.linspace(a1, a0, 8)]
        pts += [(x + push + r * 0.97 * sx * np.cos(a), y + r * 0.97 * np.sin(a)) for a in np.linspace(a0, a1, 10)]
        cv.shape(poly(pts), pbox(pts, 6), ramp(PLATES[j], '#4a4a6a', '#ffffff'), ow=4, alpha=0.9)
    if glow > 0:
        cv.glow(circle(x, y - r * 0.95, 18), (x - 120, y - r - 100, x + 120, y - r + 100), '#ffd21a', 60, glow)
    for ex in (-0.38, 0.38):                                                   # eye holes, nose, teeth
        ell(cv, x + ex * r * sx, y + r * 0.18, r * 0.2 * sx, r * 0.17, ramp('#0a1a3a'), ow=3)
    tri = [(x - 0.08 * r, y + 0.5 * r), (x + 0.08 * r, y + 0.5 * r), (x, y + 0.36 * r)]
    cv.shape(poly(tri), pbox(tri, 3), ramp('#0a1a3a'), ow=0)
    for j in range(6):
        box(cv, x + (j - 2.5) * 0.12 * r * sx, y + 0.68 * r, 0.05 * r, 0.07 * r, ramp('#ffffff'), r=3, ow=2)


def skeleton(cv, J, s, gap=0.12, alpha=1.0, kneecap=True):
    """the crawl skeleton: skull plates, spine pieces, ribs, pelvis, limbs in two pieces each (gap)"""
    for k in ('b', 'a'):
        bone(cv, J['hp'], J['knee' + k], 20 * s, gap, alpha=alpha)
        bone(cv, J['knee' + k], J['foot' + k], 17 * s, gap, alpha=alpha)
        bone(cv, J['sh'], J['elb' + k], 17 * s, gap, alpha=alpha)
        bone(cv, J['elb' + k], J['hand' + k], 14 * s, gap, alpha=alpha)
        if kneecap:
            kx, ky = J['knee' + k]
            disc(cv, kx + 8 * s, ky - 6 * s, 15 * s, CART, ow=3, alpha=0.9 * alpha)
    for j in range(11):                                                       # spine in little pieces
        px, py = lerp(J['hp'], J['sh'], j / 10)
        py -= 30 * s * np.sin(np.pi * j / 10)
        disc(cv, px, py, 11 * s, BONE, ow=3, alpha=alpha)
    for j in range(5):                                                        # ribs
        px, py = lerp(J['hp'], J['sh'], 0.45 + j * 0.11)
        line(cv, [(px, py - 20 * s), (px - 14 * s, py + 50 * s), (px + 6 * s, py + 90 * s)], 8 * s, BONE, ow=2, a=alpha)
    for j in range(3):                                                        # pelvis in three pieces
        disc(cv, J['hp'][0] - 20 * s + j * 24 * s, J['hp'][1] + (j - 1) * 14 * s, 20 * s, BONE, ow=3, alpha=alpha)
    hx, hy = J['head']
    skull_plates(cv, hx, hy, 82 * s, 0.03, 0)


def xray_bg(cv, T):
    cv.background('#06183a', '#0e3a6a', vignette=0.45)
    for j in range(9):                                                        # grid lines
        line(cv, [(-600, -900 + j * 220), (600, -900 + j * 220)], 2, ramp('#2a6aa8'), a=0.35)
        line(cv, [(-600 + j * 150, -960), (-600 + j * 150, 960)], 2, ramp('#2a6aa8'), a=0.35)


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def scan_view(cv, J, s, T, x0, x1):
    """draw the baby, then an X-ray window from x0 to x1 showing the skeleton inside it"""
    crawl_baby(cv, J, s, T)
    cv.shape(poly([(x0, -760), (x1, -760), (x1, 300), (x0, 300)]), (x0 - 4, -764, x1 + 4, 304), ramp('#0a2a5a', '#061430', '#1a4a8a'), ow=0, alpha=0.7)
    skel = Canvas(cv.cx, cv.cy, cv.zoom)                                      # (drawn on cv; parts outside the band are culled)
    def inb(p):
        return x0 < p[0] < x1
    for k in ('b', 'a'):
        for a, b, w in ((J['hp'], J['knee' + k], 20), (J['knee' + k], J['foot' + k], 17), (J['sh'], J['elb' + k], 17), (J['elb' + k], J['hand' + k], 14)):
            if inb(a) and inb(b):
                bone(cv, a, b, w * s, 0.14)
        if inb(J['knee' + k]):
            disc(cv, J['knee' + k][0] + 8 * s, J['knee' + k][1] - 6 * s, 15 * s, CART, ow=3, alpha=0.9)
    for j in range(11):
        px, py = lerp(J['hp'], J['sh'], j / 10)
        py -= 30 * s * np.sin(np.pi * j / 10)
        if x0 < px < x1:
            disc(cv, px, py, 11 * s, BONE, ow=3)
    if x0 < J['head'][0] - 80 * s and J['head'][0] + 80 * s < x1:
        skull_plates(cv, J['head'][0], J['head'][1], 82 * s, 0.03, T)
    for xe in (x0, x1):
        cv.glow(rbox(xe, -230, 4, 530, 2), (xe - 80, -800, xe + 80, 340), '#3af0ff', 50, 0.8)
        line(cv, [(xe, -760), (xe, 300)], 8, ramp('#3af0ff', '#1aa0c8', '#c0ffff'), ow=0)


# ---------------------------------------------------------------- beats
def b0_scan(lt, dur, T):
    """Frame one: a baby crawling while an X-ray band sweeps across it. Runs on lt only."""
    cv = Canvas(0, 0, 1.0)
    xray_bg(cv, lt)
    J = crawl_pose(-60 + 20 * np.sin(lt * 0.6), 180, 1.55, lt * 6)
    c = -480 + 960 * ((lt * 0.6 + 0.45) % 1)                                  # the scan band sweeps left to right
    scan_view(cv, J, 1.55, lt, c - 170, c + 170)
    k = 1 + 0.05 * np.sin(lt * 8)
    label(cv, '300', 0, -560, 190 * k, GOLD)
    label(cv, 'BONES', 0, -430, 80, WHITE)
    hook_text(cv, '100 MORE BONES!', lt, y=-800, size=110, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_count(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    xray_bg(cv, T)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    J = crawl_pose(-230, 150, 0.8, T * 3)                                      # baby skeleton, lots of pieces
    skeleton(cv, J, 0.8, gap=0.16)
    for j in range(5):                                                         # a grown-up skeleton, standing
        pass
    ax, ay, s = 300, 230, 0.9
    P = lambda dx, dy: (ax + dx * s, ay + dy * s)
    disc(cv, *P(0, -720), 60 * s, BONE, ow=5)
    for a, b, w in ((P(0, -650), P(0, -330), 22), (P(-40, -300), P(-50, 0), 24), (P(40, -300), P(50, 0), 24),
                    (P(-70, -620), P(-110, -330), 18), (P(70, -620), P(110, -330), 18)):
        bone(cv, a, b, w * s)
    for j in range(4):
        y = -600 + j * 55
        line(cv, [P(-60, y), P(0, y + 25), P(60, y)], 8 * s, BONE, ow=2)
    disc(cv, *P(0, -320), 36 * s, BONE, ow=4)
    label(cv, str(int(300 * k)), -230, -420, 150, GOLD)
    label(cv, 'BABY', -230, -300, 70, WHITE)
    label(cv, str(int(206 * k)), 300, -520, 130, (180, 220, 255))
    label(cv, 'YOU', 300, -410, 60, WHITE)
    hook_text(cv, '300 VS 206', lt, y=-800, size=130, color=(255, 236, 80), pop_t=0.5)
    return cv


def b2_plates(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    xray_bg(cv, T)
    k = np.clip(lt / dur, 0, 1)
    pass_k = ease(np.clip((lt - 0.8) / (dur * 0.6), 0, 1))
    y = -640 + 620 * pass_k                                                    # the head moves down through a narrow ring
    sq = np.sin(np.pi * pass_k)
    RY = -330
    ring = lambda a0, a1: [(230 * np.cos(a), RY + 46 * np.sin(a)) for a in np.linspace(a0, a1, 24)]
    line(cv, ring(np.pi, 2 * np.pi), 26, ramp('#c03a5a', '#801a3a', '#ff7a9a'), ow=5)     # back half of the ring
    skull_plates(cv, 0, y, 240, 0.04 * (1 - sq), T, slide=sq)
    line(cv, ring(0, np.pi), 26, ramp('#ff5a7a', '#a02a4a', '#ff9ab0'), ow=5)             # front half, over the head
    if sq > 0.3:
        for side in (-1, 1):                                                   # arrows: plates slide in
            line(cv, [(side * 360, RY), (side * 270, RY)], 14, ramp('#ffd21a'), ow=3)
    label(cv, 'SLIDE!', 330, -560, 100 * min(1, sq * 2), GOLD)
    hook_text(cv, 'SOFT PLATES', lt, y=-800, size=130, color=(255, 255, 255), pop_t=0.8)
    return cv


def b3_soft(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    xray_bg(cv, T)
    c = ease(np.clip((lt - dur * 0.5) / (dur * 0.4), 0, 1))                    # the gaps close
    x, y, R = 0, -230, 300
    disc(cv, x, y, R + 12, ramp('#2a4a7a'), ow=5)                              # top of the head, from above
    g = 34 * (1 - c) + 4
    quads = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for j, (sx, sy) in enumerate(quads):
        cx, cy = x + sx * g, y + sy * g
        a0 = np.arctan2(sy, sx) - np.pi / 4
        pts = [(cx, cy)] + [(cx + (R - g) * np.cos(a), cy + (R - g) * np.sin(a)) for a in np.linspace(a0, a0 + np.pi / 2, 14)]
        cv.shape(poly(pts), pbox(pts, 6), ramp(PLATES[j], '#4a4a6a', '#ffffff'), ow=5)
    sd = 70 * (1 - c) + 6                                                      # the soft spot diamond
    dia = [(x, y - sd), (x + sd * 0.8, y), (x, y + sd), (x - sd * 0.8, y)]
    pul = 0.5 + 0.5 * np.sin(T * 7)
    cv.glow(circle(x, y, sd), (x - 200, y - 200, x + 200, y + 200), '#ff5a7a', 80, 0.6 * (1 - c) * pul + 0.1)
    cv.shape(poly(dia), pbox(dia, 4), ramp('#ff9ab0', '#c04a6a', '#ffd0dc'), ow=4, alpha=0.95)
    label(cv, 'SOFT SPOT', 0, -620, 90, (255, 170, 190))
    if c > 0.2:
        rrect(cv, 0, 200, -0.05, 0, 0, 150 * min(1, c * 2), 70 * min(1, c * 2), ramp('#ffd21a', '#c09a10', '#fff0a0'))
        label(cv, 'AGE 2', 0, 200, 90 * min(1, c * 2), (60, 30, 10), stroke=0)
    return cv


def b4_knee(lt, dur, T):
    cv = Canvas(0, -100, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    xray_bg(cv, T)
    bone(cv, (-380, -560), (0, -200), 70)                                      # thigh
    bone(cv, (20, -140), (330, 220), 60)                                       # shin
    sq = 1 + 0.16 * np.sin(T * 10)                                              # the squishy kneecap
    cv.glow(circle(70, -230, 70), (-120, -420, 260, -40), '#3ac0ff', 90, 0.7)
    ell(cv, 70, -235, 72 * sq, 60 / sq, CART, ow=6)
    ell(cv, 50, -255, 24, 14, ramp('#ffffff'), ow=0, alpha=0.6)
    k = ease(np.clip((lt - 0.4) / 0.3, 0, 1))
    rrect(cv, -160, 130, -0.06, 0, 0, 230 * k, 70 * k, ramp('#3ac0ff', '#1a7ab0', '#aaf0ff'))
    label(cv, 'CARTILAGE', -160, 130, 76 * k, WHITE)
    hook_text(cv, 'RUBBER KNEES', lt, y=-800, size=120, color=(255, 236, 80), pop_t=0.4)
    return cv


def b5_puzzle(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    xray_bg(cv, T)
    k = ease(np.clip((lt - 0.2) / (dur * 0.6), 0, 1))                          # pieces fly in and lock
    pieces = [(-260, -560, 0.0), (240, -420, 0.6), (-200, -120, -0.4), (260, -60, 0.3)]
    targets = [(0, -480), (0, -330), (0, -180), (0, -30)]
    for j, ((sx, sy, r0), (tx, ty)) in enumerate(zip(pieces, targets)):
        kk = ease(np.clip(k * 1.4 - j * 0.12, 0, 1))
        x, y = sx + (tx - sx) * kk, sy + (ty - sy) * kk
        ang = r0 * (1 - kk)
        rrect(cv, x, y, ang, 0, 0, 70, 70, BONE)
        if j < 3:                                                              # a puzzle tab on each piece
            disc(cv, x + 70 * np.sin(ang) * 0, y + 70, 26, BONE, ow=0)
        if kk >= 1 and j > 0:
            cv.glow(circle(tx, ty - 75, 20), (tx - 160, ty - 160, tx + 160, ty + 10), '#ffd21a', 60, 0.6)
    if k >= 1:
        bone(cv, (0, -560), (0, 50), 150)
    label(cv, 'CLICK!', 300, -600, 100 * (1 if k >= 0.9 else 0), GOLD)
    hook_text(cv, 'LOCKED TOGETHER', lt, y=-800, size=96, color=(255, 255, 255), pop_t=dur * 0.6 + 0.2)
    return cv


def b6_grew(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    xray_bg(cv, T)
    m = ease(np.clip(lt / (dur * 0.7), 0, 1))                                  # baby pieces merge as it grows
    J = crawl_pose(-60, 180, 0.9 + 0.25 * m, T * 3)
    skeleton(cv, J, 0.9 + 0.25 * m, gap=0.16 * (1 - m), kneecap=m < 0.8)
    label(cv, str(int(300 - 94 * m)), 0, -560, 180, GOLD)
    label(cv, 'NONE LOST!', 0, -420, 80 * m, WHITE)
    return cv


BEATS = [hype(b0_scan, (0.4,)), hype(b1_count, (0.5,)), hype(b2_plates, (0.8,)), hype(b3_soft, (-0.5,)),
         hype(b4_knee, (0.4,)), hype(b5_puzzle, (-0.6,)), hype(b6_grew, (-0.7,))]

if __name__ == '__main__':
    run(BEATS)
