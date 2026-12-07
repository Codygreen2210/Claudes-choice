
# ================================================================ the eleven shots, frame by frame (hard cuts between shots; first person except the reconstruction)
LEAN = 25.0                                                         # degrees of forward bend when he reaches for the latch
BOAT_QUAY = Vector((XE + 5.35, 0.6))
def eyes(t, amt=1.0):
    """a person's head: slow sway and breathing (metres)"""
    return Vector((wob(t, 0.35, 1.0) * 0.012, wob(t, 0.3, 2.0) * 0.012, 0.006 * math.sin(t * 1.6) + wob(t, 0.4, 3.0) * 0.006)) * amt
def aim(t, amt=1.0):
    """small natural head turns (radians-ish offsets on the look target, scaled by distance)"""
    return Vector((wob(t, 0.45, 4.0), wob(t, 0.4, 5.0), wob(t, 0.5, 6.0) * 0.6)) * 0.012 * amt
def look_h(cp, tgt, lens, fstop, t, amt=1.0, focus=None, up=None, roll=0.0):
    d = (Vector(tgt) - Vector(cp)); L_ = d.length
    look(Vector(cp) + eyes(t, amt), Vector(tgt) + aim(t, amt) * L_, lens, fstop, focus=focus, up=up, roll=roll)
def walk_bob(u, spd=1.0):
    return Vector((0, 0, 0.018 * abs(math.sin(u * 5.2 * spd)) - 0.009)) + Vector((0.006 * math.sin(u * 2.6 * spd), 0, 0))
def slerp_t(a_, b_, k): return a_.lerp(b_, k)
def toward(cp, a_, b_, k):
    """turn the head from looking at a_ to looking at b_ the way a person does: yaw and pitch each turn smoothly (shortest way round).
    (Blending points whipped the view; a straight slerp between a steep look down and a far look across swung through straight down and spun.)"""
    da = (Vector(a_) - cp); db = (Vector(b_) - cp)
    ya, yb = math.atan2(da.y, da.x), math.atan2(db.y, db.x); dy = (yb - ya + math.pi) % (2 * math.pi) - math.pi
    pa, pb = math.atan2(da.z, da.xy.length), math.atan2(db.z, db.xy.length)
    yw, pt = ya + dy * k, lerp(pa, pb, k); L_ = lerp(da.length, db.length, k)
    return cp + Vector((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt))) * L_
def interior(on):
    show(INSIDE, on); show(WINLT + [DOORLT, INFILL], on)
    for p_ in PANES: p_.data.materials[0] = M_WCLEAR if on else M_WGLASS
def weather(storm):
    if storm:
        set_fog((0.26, 0.3, 0.34), 140.0); SKYB.inputs['Strength'].default_value = 0.5; bg_.inputs['Strength'].default_value = 0.42
        oc.wave_scale = 1.9; oc.choppiness = 1.35
    else:
        set_fog(FOG_COL, 230.0); SKYB.inputs['Strength'].default_value = 0.8; bg_.inputs['Strength'].default_value = 0.72   # horror: thicker murk, a duller sky
        oc.wave_scale = 1.6; oc.choppiness = 1.25

# ---- horror look: lightning. A cold sun from high in the west that flashes (a double strike that dies away), and the sky with it;
# inside, the same flash comes through the windows. Strikes are spread through the outside shots and a few land on reveals inside.
LTN = bpy.data.lights.new('lightning', 'SUN'); LTN.energy = 0.0; LTN.color = (0.75, 0.82, 1.0); LTN.angle = R(8)
LTN_O = bpy.data.objects.new('lightning', LTN); S.collection.objects.link(LTN_O); LTN_O.rotation_euler = (R(35), R(-25), R(80))
WINLT_E = [w_.data.energy for w_ in WINLT]
def strikes():
    """(time, strength) of each flash: a few in the sky outside, and on the reveals inside (all three men are gone; then... nothing)"""
    st = [(SH[0] + 3.2, 1.0), (SH[1] + 6.5, 0.8), (word_t(5, 29), 0.9), (word_t(7, 29), 0.8), (SH[6] + 2.0, 0.8), (word_t(8, 25), 0.7)]
    st += [(SH[7] + 1.2, 1.0), (SH[7] + 4.0, 0.7), (SH[8] + 0.8, 1.0), (SH[8] + 4.6, 0.9), (SH[8] + 8.0, 1.0), (SH[9] + 2.5, 0.6)]
    return st
STRIKES = None
def flash(t):
    global STRIKES
    if STRIKES is None: STRIKES = strikes()
    v = 0.0
    for t0, s_ in STRIKES:
        d = t - t0
        if 0 <= d < 1.2: v += s_ * (math.exp(-d / 0.06) + 0.7 * math.exp(-max(0.0, d - 0.16) / 0.09) * (d > 0.16) + 0.25 * math.exp(-max(0.0, d - 0.42) / 0.2) * (d > 0.42))
    return v
def horror_light(t, inside):
    fl = flash(t)
    LTN.energy = 0.0 if inside else 9.0 * fl
    SKYB.inputs['Strength'].default_value *= (1.0 + 2.2 * fl); bg_.inputs['Strength'].default_value *= (1.0 + 1.5 * fl)
    for w_, e0 in zip(WINLT, WINLT_E): w_.data.energy = e0 * (0.55 + 5.0 * fl) if inside else e0
    return fl

def frame(f):
    t = f / FPS; k = shot_of(t); u = t - SH[k]; CAM.data.clip_start = 0.03; dur = SH[k + 1] - SH[k]
    sea_time(t); surf_frame(t); sky_drift(t)
    S.view_settings.exposure = -0.3; weather(k in RECON)
    inside = k in (3, 4, 5, 10); horror_light(t, inside)
    show(BOAT_PARTS, k in (0, 1)); show(WEST, k in (6, 7, 8, 9)); figs_frame(t, k == 7); WAVE.hide_render = k != 7
    interior(k in (2,) + (3, 4, 5, 10)); door_open(R(78) if inside else 0.0); coat_draft(t, 1.0)
    fpv(hide=True); SPRAY.hide_render = k not in (0, 1, 6, 7, 8, 9)
    if k == 0:                                                         # ---- 1: rowing in towards the east landing, the dark tower up the gully
        p = Vector((XE + 46.0, 6.0)).lerp(Vector((XE + 33.0, 2.6)), u / dur); hd = math.atan2(-0.27, -1.0)
        boat_set(p, hd, t); bpy.context.view_layer.update()
        cp = BOAT.matrix_world @ BOAT_EYE; up = (BOAT.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 0.55).normalized()
        tg = Vector((XE - 18.0, 0.0, 17.0)).lerp(Vector((TW.x, TW.y, G0 + 8.0)), smooth(2.0, dur - 2.0, u) * 0.45)
        sea_at(cp.x - 45, cp.y); look_h(cp, tg, lerp(24, 30, smooth(4.0, dur, u)), 11, t, 1.4, up=up)       # a slow creep in on the dark tower
        spray_frame(t, [(Vector((RE_E - 1.0, -9.0, 0.3)), 4.1, 0.0, 1.0), (Vector((RE_E + 1.0, 8.0, 0.3)), 5.3, 1.7, 0.9), (Vector((RE_E - 2.0, 15.0, 0.3)), 6.2, 3.1, 1.1),
                        (Vector((RE_E + 2.0, -16.0, 0.3)), 4.7, 2.2, 0.8)])
    elif k == 1:                                                       # ---- 2: step up onto the quay; look up the empty steps to the dark tower; hold
        boat_set(BOAT_QUAY, math.pi / 2, t, 0.45); bpy.context.view_layer.update(); fl_ = BOAT.location.z + 0.38
        rise = smooth(0.35, 1.55, u)
        cp = Vector((XE + 5.25, 0.45, fl_ + 1.6)).lerp(Vector((XE + 3.75, 0.35, QUAY_Z + 1.63)), rise) + Vector((-0.35 * smooth(2.4, 4.6, u), 0, 0))
        down = cp + Vector((-1.5, -0.1, -1.7))                          # always a step ahead of you, never straight down (straight down made the view spin)
        upv = Vector((XE - 20.0, 0.6, 16.0)); tow = Vector((TW.x, TW.y, G0 + 9.0)); lan = Vector((TW.x, TW.y, G0 + 16.0))
        tl_ = word_t(3, 5) - SH[1]                                      # "...saw the light was dark": eyes up to the lantern
        tg = toward(cp, toward(cp, toward(cp, down, upv, smooth(1.1, 3.0, u)), tow, smooth(2.7, 4.2, u) * 0.55), lan, smooth(tl_ - 1.2, tl_ + 1.0, u) * 0.6)
        sea_at(cp.x + 20, cp.y); look_h(cp, tg, lerp(22, 27, smooth(4.5, dur, u)), 9, t, 1.0)
        cp += Vector((0, 0, -0.05 * math.sin(math.pi * smooth(0.35, 0.9, u)) - 0.04 * math.sin(math.pi * smooth(0.95, 1.55, u))))   # the two steps up
        spray_frame(t, [(Vector((XE + 4.8, -4.6, 0.2)), 3.3, 0.4, 0.55), (Vector((XE + 4.6, 5.0, 0.2)), 4.4, 2.1, 0.6), (Vector((RE_E - 1.0, -12.0, 0.3)), 5.1, 1.0, 1.0)])
    elif k == 2:                                                       # ---- 3: across the yard; the hand on the latch; the door swings in; step into the lobby
        k_walk = smooth(0.0, 1.35, u); k_in = smooth(2.35, 3.55, u)
        cp = Vector((BX1 + 2.4, DOOR_Y - 0.35, G0 + 1.64)).lerp(Vector((BX1 + 0.36, DOOR_Y + 0.1, G0 + 1.64)), k_walk).lerp(Vector((BX1 - 1.15, DOOR_Y, FL + 1.64)), k_in)
        # (the stop point is close and in line with the latch so the arm reaches it; at BX1 + 0.62 it fell 0.3-0.8 m short)
        cp += walk_bob(u) * (1 - smooth(1.2, 1.5, u)) + walk_bob(u) * smooth(2.3, 2.5, u) * (1 - smooth(3.4, 3.6, u))
        ang = R(78) * smooth(1.65, 2.85, u); door_open(ang); bpy.context.view_layer.update()
        latch_w = DOOR.matrix_world @ LATCH_P
        tg = Vector((BX1, DOOR_Y + 0.2, G0 + 1.47)).lerp(Vector((LOB_X0, KDOOR_Y + 0.1, FL + 1.3)), smooth(1.9, 3.3, u))
        look_h(cp, tg, 22, 6, t, 0.8)
        kh = smooth(0.75, 1.4, u) * (1 - smooth(1.8, 2.2, u))
        fpv(spine=LEAN * kh, eye_back=lerp(0.04, -0.07, kh)); arm_down('L')   # reach for the latch: lean in and slide the body under the camera
        CAM.data.clip_start = lerp(0.03, 0.26, smooth(0.0, 0.3, kh))   # the game trick: clip the collar and neck right under the eyes, keep the hand
        if kh > 0.01:
            dr = (DOOR.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()           # out of the door face
            rt_ = (CAM.matrix_world.to_3x3() @ Vector((1, 0, 0))); rt_ = (rt_ - dr * rt_.dot(dr)).normalized()   # your right, along the door face
            # a real grip on an upright pull: fingers reach in round the bar, palm turned to it, THUMB ON TOP (it was palm-flat with the pinky up)
            place_hand('R', latch_w + dr * 0.035 + rt_ * 0.028, (-dr * 0.8 - rt_ * 0.35 + Vector((0, 0, -0.12))).normalized(), -rt_, w_rot=kh)
            fingers('R', lerp(0.25, 0.85, kh), thumb=lerp(0.2, 0.5, kh))
            if kh < 0.99:
                O_, e_, c_ = HAND['R']; hold_ = TGT['handR'].location.copy(); arm_down('R'); dn_ = TGT['handR'].location.copy()
                TGT['handR'].location = dn_.lerp(hold_, kh); c_.influence = kh
        else: arm_down('R')
        sea_at(BX1 + 60, DOOR_Y)
    elif k == 3:                                                       # ---- 4: the kitchen: quiet; the lamps ready; the stopped clock; the empty chair
        S.view_settings.exposure = 0.25
        cp = Vector((LOB_X0 - 0.1, KDOOR_Y - 0.05, FL + 1.62)).lerp(Vector((LOB_X0 - 0.95, KDOOR_Y - 0.25, FL + 1.6)), smooth(0.0, dur, u))
        a0 = Vector((KIT_X0 + 0.6, RANGE_Y - 0.4, FL + 0.95)); a1 = DR + Vector((0.55, -0.12, 1.02)); a3 = CLK + Vector((0, -0.08, 0)); a2 = CHAIRS[3].location + Vector((-0.3, -0.1, 0.65))
        tl = word_t(5, 9) - SH[3]; tc = word_t(5, 18) - SH[3]; tb = word_t(5, 29) - SH[3]
        tg = toward(cp, toward(cp, toward(cp, a0, a1, smooth(tl - 0.9, tl + 0.5, u)), a3, smooth(tc - 0.9, tc + 0.6, u)), a2, smooth(tb - 0.7, tb + 0.9, u))
        look_h(cp, tg, lerp(21, 26, smooth(tc - 0.9, tc + 0.6, u) * (1 - smooth(tb - 0.7, tb + 0.9, u))), 4.5, t, 0.7); sea_at(TB.x, TB.y)
    elif k == 4:                                                       # ---- 5: the peg rail: two empty pegs, one coat; push in and hold
        S.view_settings.exposure = 0.25
        kk = smooth(0.4, dur - 0.8, u)
        cp = Vector((-0.3, IY1 - 2.5, FL + 1.6)).lerp(Vector((PEGS[2].x + 0.03, IY1 - 1.2, FL + 1.56)), kk)
        tg = Vector((-0.45, IY1, FL + 1.45)).lerp(Vector((PEGS[2].x, IY1 - 0.12, FL + 1.32)), kk)
        look_h(cp, tg, lerp(24, 30, kk), lerp(5.6, 3.5, kk), t, 0.5); sea_at(0, 0)
    elif k == 5:                                                       # ---- 6: the log open on the table (13th December, then blank); up to the slate on the wall
        S.view_settings.exposure = 0.3
        bpy.context.view_layer.update()
        bk = LOGB.matrix_world @ Vector((0.06, 0.03, 0.0)); sl = SLATE.matrix_world @ Vector((0.0, 0.02, 0.0))
        ts = word_t(7, 8) - SH[5]                                       # "...the last notes on the slate"
        c0 = bk + Vector((0.05, -0.62, 0.68)); c1 = bk + Vector((0.12, -0.5, 0.62)); c2 = sl + Vector((-0.35, -1.05, 0.08))
        cp = c0.lerp(c1, smooth(0.0, ts - 0.8, u)).lerp(c2, smooth(ts - 0.8, ts + 1.6, u))
        tg = toward(cp, bk, sl, smooth(ts - 0.9, ts + 0.9, u))
        look_h(cp, tg, lerp(30, 34, smooth(ts + 1.0, dur, u)), 3.2, t, 0.45); sea_at(0, 0)
    elif k == 6:                                                       # ---- 7: down onto the west landing; the twisted railing; the block; the torn rope; the sea
        ys = 6.2 - 4.8 * smooth(0.0, 2.3, u); p0 = Vector((wstair_x(ys) + 0.15, ys, wstair_z(ys) + 1.63))
        p1 = Vector((XW - 0.2, 0.6, WL_Z + 1.63)).lerp(Vector((XW - 1.1, -0.2, WL_Z + 1.63)), smooth(2.6, 4.2, u))
        cp = p0.lerp(p1, smooth(1.7, 2.6, u)) + walk_bob(u) * (1 - smooth(3.9, 4.3, u))
        r_t = Vector((X_EDGE + 0.4, -1.1, WL_Z + 0.75)); b_t = BLOCK.location + Vector((0, 0, 0.1)); s_t = Vector((X_EDGE - 45.0, -9.0, 1.5)); o_t = BUOY_ROPE + Vector((0, 0, -0.1))
        tw = word_t(8, 15) - SH[6]; tbu = word_t(8, 25) - SH[6]; tto = word_t(8, 38) - SH[6]   # "weighing", "life buoy", "torn away"
        tg = toward(cp, toward(cp, toward(cp, r_t, b_t, smooth(tw - 1.0, tw + 0.8, u)), o_t, smooth(tbu - 1.0, tbu + 0.6, u)), s_t, smooth(tto - 0.6, tto + 1.6, u))
        look_h(cp, tg, 21, 9, t, 1.0); sea_at(X_EDGE - 40, -2)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 3.6, 0.6, 1.15), (Vector((X_EDGE - 3.0, 3.5, 0.4)), 4.3, 2.5, 1.0), (Vector((X_EDGE - 2.0, -9.0, 0.4)), 5.0, 1.2, 1.2),
                        (Vector((X_EDGE - 1.5, 9.0, 0.4)), 4.6, 3.6, 0.9)])
    elif k == 7:                                                       # ---- 8: the reconstruction: outside, far, three small figures; a huge wave builds; cut
        S.view_settings.exposure = -0.5
        kk = smooth(0.0, dur, u)
        cp = Vector((XW - 9.0, 30.0, 27.0)).lerp(Vector((XW - 7.0, 21.0, 22.0)), kk)
        tg = Vector((XW - 14.0, -16.0, 2.0)).lerp(Vector((XW - 7.0, -6.0, 5.0)), kk)
        look(cp + shake(t, 0.01, 7.0, 0.4), tg, lerp(30, 38, kk), 11)
        sea_at(XW - 45, -6)
        fx = lerp(150.0, 34.0, smooth(0.0, dur, u) ** 0.9); amp = lerp(3.0, 15.5, smooth(0.5, dur - 0.3, u)); lean = smooth(dur - 2.8, dur, u) * 0.7
        wave_frame(fx, amp, lean)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 3.1, 0.6, 1.3), (Vector((X_EDGE - 3.0, 3.5, 0.4)), 3.8, 2.5, 1.2), (Vector((X_EDGE - 2.0, -9.0, 0.4)), 4.4, 1.2, 1.3),
                        (Vector((X_EDGE - 1.5, 9.0, 0.4)), 4.1, 3.6, 1.1)])
    elif k == 8:                                                       # ---- 9: the island from the sea in the storm, slowly circling, the tower dark (the theories)
        S.view_settings.exposure = -0.55
        kk = smooth(0.0, dur, u); a_ = lerp(R(196), R(164), kk); rr = lerp(95.0, 80.0, kk)      # close enough that the sea tile reaches the island
        cp = Vector((TW.x + rr * math.cos(a_), TW.y + rr * math.sin(a_), lerp(9.0, 15.0, kk)))
        tg = Vector((TW.x, TW.y, G0 + lerp(4.0, 10.0, kk)))
        look(cp + shake(t, 0.06, 9.0, 0.5), tg, lerp(26, 34, kk), 16)
        sea_at((cp.x + TW.x) / 2, (cp.y + TW.y) / 2)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 3.1, 0.6, 1.6), (Vector((X_EDGE - 3.0, 3.5, 0.4)), 3.8, 2.5, 1.5), (Vector((X_EDGE - 2.0, -9.0, 0.4)), 4.4, 1.2, 1.6),
                        (Vector((X_EDGE - 1.5, 9.0, 0.4)), 4.1, 3.6, 1.4)])
    elif k == 9:                                                       # ---- 10: from the top of the west steps: the empty sea, then turn back to the tower
        cp = WTOP + Vector((0.7, -0.6, 1.64))
        a_s = math.atan2(-25.0, -60.0); a_t = math.atan2(TW.y - cp.y, TW.x - cp.x)
        if a_t < a_s: a_t += 2 * math.pi
        kk = smooth(0.6, dur - 0.4, u); a_ = lerp(a_s, a_t, kk)
        dist = lerp(60.0, (Vector((TW.x, TW.y)) - cp.xy).length, kk)
        tz = lerp(cp.z - 14.0, G0 + 10.0, smooth(1.5, dur - 0.4, u))
        tg = Vector((cp.x + dist * math.cos(a_), cp.y + dist * math.sin(a_), tz))
        look_h(cp, tg, lerp(22, 26, kk), 11, t, 0.8); sea_at(cp.x - 40, cp.y - 20)
        spray_frame(t, [(Vector((X_EDGE - 2.5, -3.0, 0.4)), 5.0, 0.6, 0.8), (Vector((X_EDGE - 2.0, 14.0, 0.4)), 6.3, 2.5, 0.8)])
    else:                                                              # ---- 11: the coat, close; a very slow push; hold; black
        S.view_settings.exposure = 0.2
        kk = smooth(0.0, dur, u)
        cp = Vector((PEGS[2].x + 0.05, IY1 - 1.12, FL + 1.5)).lerp(Vector((PEGS[2].x + 0.02, IY1 - 0.86, FL + 1.47)), kk)
        look_h(cp, Vector((PEGS[2].x, IY1 - 0.1, FL + 1.36)), 35, 2.8, t, 0.25); sea_at(0, 0)
        coat_draft(t, 0.6)
ALL_OBJS = [o for o in S.objects]
