# ================================================================ the timeline: one continuous camera (two white-outs carry it into the engineer's drawing and back out)
# Camera keys: (t, position, target, lens[, mode]); between keys it eases (so it rests at each key); 'log' climbs or dives in log height
# with the ground track tied to the height (the climb to the whole coast and the dive back).
PC = BOARD.matrix_world @ V3(0, 0, 0.02)                                     # the paper's centre
PN = (BOARD.matrix_world.to_3x3() @ V3(0, 0, 1)).normalized()               # its face normal (up and toward him)
HJO = HJ - V3(0, 0.95, 0)                                                    # the joint's outside face (bolts)
KM = 1000.0
CAMK = [
    (0.0,  V3(-42.9, -80.0, 1.5), V3(-36.0, -10.0, 17.0), 20.0),             # up Lexington: a cab coming straight at us, the tower's base ahead
    (1.6,  V3(-43.2, -81.5, 2.2),  V3(-28.0, -8.0, 50.0), 19.0),
    (5.9,  V3(-49.5, -70.0, 9.0), V3(-2.0, -2.0, 120.0), 16.0),              # the whole tower on its stilts
    (7.2,  V3(-51.5, -68.0, 6.0), V3(-8.0, -8.0, 70.0), 17.0),
    (9.7,  V3(-52.0, -80.0, 5.0),  V3(-16.0, -16.0, 22.0), 20.0),            # the church under the empty corner, a stilt at mid-side
    (10.6, V3(-56.0, -96.0, 12.0), V3(-8.0, -8.0, 50.0), 20.0),
    (13.6, V3(-190.0, -290.0, 95.0), V3(0.0, 0.0, 140.0), 26.0),            # back and up: the V braces light up tier by tier
    (14.6, V3(-185.0, -280.0, 115.0), V3(0.0, 0.0, 160.0), 26.0),
    (16.9, V3(-8.0, -22.0, 241.0), V3(0.0, 3.0, 235.0), 30.0),              # the crown: the damper block on its oil
    (18.85, V3(-6.0, -18.5, 240.0), V3(0.0, 3.0, 235.0), 30.0),
    (T_WHITE1, V3(-3.0, -12.0, 238.5), V3(0.0, 3.0, 235.5), 32.0),         # into the white
    (T_WHITE1 + 1e-3, PC + PN * 0.22, PC, 30.0),                             # out of the white: the paper on his board
    (21.0, OW(0.75, -1.05, 1.85), PC, 30.0),                                # (clear of his head)
    (23.4, OW(1.15, 0.95, 1.95), OW(0.05, -0.45, 1.3), 26.0),                # the engineer on the phone at his drafting board
    (24.9, OW(1.05, 0.8, 1.98), OW(0.0, -0.5, 1.25), 26.0),
    (26.3, PC + PN * 0.95 + V3(0.15, 0.2, 0.15), PC, 30.0),                  # down onto the drawing: the wind, the corner, his math
    (28.3, PC + PN * 0.62 + V3(0.12, 0.12, 0.1), PC + V3(0.12, 0.0, 0.0), 30.0),
    (T_WHITE2, PC + PN * 0.12 + V3(0.12, 0.0, 0.0), PC + V3(0.12, 0.0, 0.0), 30.0),
    (T_WHITE2 + 1e-3, HJO + V3(1.6, -3.4, 0.9), HJO, 30.0),                  # out at the real joint, seen through the skin: the bolts
    (32.9, HJO + V3(1.0, -2.6, 0.6), HJO, 30.0),
    (34.6, HJO + V3(0.9, -2.9, 0.55), HJO, 30.0),                            # (the bolts snap)
    (36.6, V3(-175.0, -255.0, 60.0), V3(0.0, 0.0, 130.0), 20.0, 'out'),    # out to the whole tower: it could topple
    (37.4, V3(-170.0, -248.0, 62.0), V3(0.0, 0.0, 132.0), 20.0),
    (39.0, V3(-9.0, -23.0, 241.5), V3(0.0, 3.0, 235.0), 30.0),              # the crown in the storm: the power fails
    (42.5, V3(-7.0, -19.5, 240.5), V3(0.0, 3.0, 235.0), 30.0),
    (44.8, V3(-26.0, -118.0, 130.0), V3(-4.0, -24.0, 105.0), 24.0),          # night falls
    (46.6, V3(HJ.x + 9.0, -29.0, FLOOR_Z + 2.6), V3(HJ.x - 0.1, -22.0, FLOOR_Z + 1.6), 24.0),
    (47.7, V3(HJ.x + 2.4, -21.6, FLOOR_Z + 1.95), V3(HJ.x - 0.1, -22.0, FLOOR_Z + 1.6), 24.0),   # inside, behind the plywood: the welder, side on
    (49.8, V3(HJ.x + 2.2, -21.55, FLOOR_Z + 1.9), V3(HJ.x - 0.15, -22.0, FLOOR_Z + 1.6), 24.0),
    (51.0, V3(HJ.x + 9.0, -29.0, FLOOR_Z + 2.6), V3(HJ.x - 0.1, -22.0, FLOOR_Z + 1.6), 24.0),
    (53.0, V3(-170.0, -320.0, 140.0), V3(0.0, 0.0, 140.0), 24.0, 'out'),    # plates going on all over the tower
    (55.4, V3(0.0, -330.0 * KM, 950.0 * KM), V3(0.0, -280.0 * KM, 0.0), 24.0, 'log'),   # up to the whole coast: Ella coming north
    (59.8, V3(10.0 * KM, -320.0 * KM, 930.0 * KM), V3(10.0 * KM, -270.0 * KM, 0.0), 24.0),
    (62.7, V3(-150.0, -270.0, 105.0), V3(0.0, 0.0, 150.0), 22.0, 'log'),     # back down to the tower, standing
    (63.9, V3(-120.0, -230.0, 70.0), V3(-10.0, -10.0, 140.0), 21.0),
    (65.4, V3(-43.3, -31.0, 1.7), V3(-40.4, -26.0, 1.85), 24.0),              # the newsstand: no papers
    (68.2, V3(-43.5, -32.0, 1.75), V3(-40.4, -26.0, 1.95), 24.0),
    (70.4, V3(-45.0, -62.0, 2.2), V3(-6.0, -6.0, 120.0), 18.0),              # up at the tower to close
    (TOTAL + 0.1, V3(-46.0, -66.0, 2.4), V3(-4.0, -4.0, 130.0), 18.0),
]
def _ang(a_, b_):
    return a_.normalized().rotation_difference(b_.normalized())
def camera_at(t):
    for i in range(len(CAMK) - 1):
        a_, b_ = CAMK[i], CAMK[i + 1]
        if t < b_[0] or i == len(CAMK) - 2: break
    t0, pa, ta, la = a_[:4]; t1, pb, tb, lb = b_[:4]; mode = b_[4] if len(b_) > 4 else 'ease'
    k = smooth(t0, t1, t) if t1 > t0 + 0.01 else (1.0 if t >= t1 else 0.0)
    fa = ta - pa; fb = tb - pb
    if mode == 'log':                                                   # height in log, ground track tied to the height
        za, zb = max(pa.z, 1.0), max(pb.z, 1.0); z = math.exp(lerp(math.log(za), math.log(zb), k)); u = (z - za) / (zb - za)
        p = V3(lerp(pa.x, pb.x, u), lerp(pa.y, pb.y, u), z)
        kd = u if zb > za else 1 - (1 - u)
        fw = Quaternion().slerp(_ang(fa, fb), k) @ fa.normalized()
        dist = math.exp(lerp(math.log(fa.length), math.log(fb.length), k))
        return p, p + fw * dist, lerp(la, lb, k)
    if mode == 'out':                                                   # pull straight back from a close subject: distance grows in log
        da, db = fa.length, fb.length; d_ = math.exp(lerp(math.log(da), math.log(db), k))
        tg = ta.lerp(tb, smooth(0.0, 1.0, k)); fw = Quaternion().slerp(_ang(fa, fb), k) @ fa.normalized()
        return tg - fw * d_, tg, lerp(la, lb, k)
    p = pa.lerp(pb, k); fw = Quaternion().slerp(_ang(fa, fb), k) @ fa.normalized()
    return p, p + fw * lerp(fa.length, fb.length, k), lerp(la, lb, k)

# cut the city down wherever the camera looks across it (sampled every 1/10 s, camera to its target)
_sight = []
for _i in range(int(TOTAL * 10) + 1):
    _cp, _ct, _ = camera_at(_i / 10.0)
    if _cp.z < 3000.0 and (_cp - OFF).length > 50.0:
        _q = _cp + (_ct - _cp).normalized() * min((_ct - _cp).length, 600.0)
        _sight.append((_cp, _q))
for _k in range(6): _sight.append((V3(-42.9, -80.0, 1.5), V3(-20.0 + 8 * _k, -20.0, 279.0)))     # frame one: the whole tower over the street
CITY_BL = build_city(_sight)
def white_k(t):
    w = 0.0
    for T_ in (T_WHITE1, T_WHITE2):
        w = max(w, smooth(T_ - 0.34, T_, t) if t < T_ else 1 - smooth(T_, T_ + 0.34, t))
    return w

def frame(f):
    t = story_t(f / FPS)
    cp, ct, ln = camera_at(t)
    alt = cp.z
    in_office = (cp - OFF).length < 50.0
    inside = (abs(cp.x) < TW - 0.15 and abs(cp.y) < TW - 0.15 and FLOOR_Z < cp.z < CEIL_Z)
    # the sky: storm at the power cut, night for the welding, dawn on the climb
    ks = smooth(36.3, 38.4, t) * (1 - smooth(42.4, 44.2, t))
    kn = smooth(42.4, 44.6, t) * (1 - smooth(52.9, 54.8, t))
    sky_set(ks, kn, alt)
    fl = flash_k(t); _wbg.inputs['Strength'].default_value += 6.0 * fl
    S.view_settings.exposure = 7.5 * white_k(t)
    # the city and the map
    far = alt > 6000.0
    for o in REGION_ONLY: o.hide_render = far or in_office
    REGION.hide_render = in_office
    BLD_LIT.outputs[0].default_value = kn
    skin_lit(kn, lerp(0.18, 0.04, smooth(45.0, 46.5, t)))
    cars_frame(t, not far and not in_office, kn)
    # the tower: the x-ray, the steel's glow, the lean, the damper
    xr = smooth(10.1, 11.2, t) * (1 - smooth(19.2, 19.4, t))
    xr = max(xr, smooth(T_WHITE2 - 0.01, T_WHITE2 + 0.01, t) * (1 - smooth(T_TOPPLE - 1.0, T_TOPPLE - 0.2, t)))          # the joint seen through the skin, then the whole tower
    xr = max(xr, smooth(37.6, 38.6, t) * (1 - smooth(43.0, 44.4, t)))                             # the crown in the storm
    xr = max(xr, smooth(45.4, 46.4, t) * (1 - smooth(53.0, 54.5, t)))                             # in to the welder, the plates
    BODY_T['xray'] = xr; SLABS['xray'] = xr
    body_on = not far and not in_office and not inside
    BODY_T.hide_render = not body_on
    for o in STEEL_SET + [JPLATES]: o.hide_render = xr < 0.02 or far or in_office
    bsdf(M_STEEL).inputs['Emission Strength'].default_value = 1.2 * smooth(10.6, 13.4, t) * (1 - smooth(14.5, 16.0, t))
    lean = 7.0 * smooth(T_TOPPLE - 0.3, T_TOPPLE + 1.0, t) ** 1.6 * (1 - smooth(37.3, 38.5, t))
    tower_lean(lean)
    damper_set(t, 1.0 if t < T_DARK else 0.0, xr > 0.02 and not far and not in_office and (t < 20 or 37.0 < t < 45.0))
    hero_frame(t, T_WHITE2 < t < 37.0, smooth(47.9, 50.0, t))
    for o in HJ_PARTS: o.hide_render = not (T_WHITE2 - 0.1 < t < 52.0)
    in_on = 45.2 < t < 51.2 and not far
    for o in INSIDE: o.hide_render = not in_on
    # the pass in and out through the south wall: open the wall near the camera so it never fills the frame
    if 45.0 < t < 52.0 and -27.0 < cp.y < -22.6:
        IN_WIN0.hide_render = True; BODY_T.hide_render = True
    welder_frame(t, 46.0 < t < 51.0)
    PL_PROG.outputs[0].default_value = lerp(-0.1, 1.12, smooth(T_PLATES - 0.3, 52.6, t))
    wind_frame(t, smooth(T_GUST - 0.3, T_GUST + 0.6, t) * (1 - smooth(36.6, 37.6, t)))
    map_frame(t, alt, far)
    # the office
    office_show(in_office)
    if in_office:
        draw_state(0 if t < word_of(5, 'wind') - 0.25 else 1 if t < word_of(5, 'corners') - 0.1 else 2 if t < T_MATH else 3)
        key = ('phone', int(t * 1.4) % 3 if t < VO[4][1] else 1)
        ENG.hide_render = False; ENG.data = MAN_BAKED[key]; ENG.matrix_world = Matrix.Translation(OFF); phone_frame(key, ENG.matrix_world)
    else: ENG.hide_render = True
    for o in NEWS: o.hide_render = far or in_office
    look(cp, ct, ln, 11.0)
