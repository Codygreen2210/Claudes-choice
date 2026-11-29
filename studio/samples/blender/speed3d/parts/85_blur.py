# ================================================================ motion blur. Everything here is placed by frame() in code, not by keyframes, so
# Blender would see nothing moving and draw no blur. For each rendered frame we pose the scene a quarter frame before and after
# (a 180-degree shutter, like a film camera), key every moving thing at those three times, then render: Cycles blurs along the keys.
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
try: S.render.motion_blur_position = 'CENTER'
except Exception: pass
try: bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
except Exception: pass
MOVERS = [CAM, CAR, BALL, BALLS, TRAIN, LINER, JET, BUL, BULS, MET, METS, STREAK, SSTAR] + TIRES + FANS + SPARKS
for o in MOVERS:
    try: o.cycles.motion_steps = 3 if o in (BALLS, BULS, METS) or o in FANS or o in TIRES else 1     # spinning things get a curved blur
    except Exception: pass
def _rot_path(o): return 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler'
def frame_blur(f):
    for o in MOVERS: o.animation_data_clear()
    for sub in (-0.25, 0.25, 0.0):                     # the open and close of the shutter, then the frame itself last
        frame(f + sub)
        for o in MOVERS:
            for path in ('location', _rot_path(o), 'scale'): o.keyframe_insert(path, frame=f + sub)
    for o in MOVERS:
        ad = o.animation_data
        if ad and ad.action:
            try: fcs = ad.action.fcurves
            except Exception: fcs = [fc for ly in ad.action.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
            for fc in fcs:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    S.frame_set(int(f)); frame(f)
