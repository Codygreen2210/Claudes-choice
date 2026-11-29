# ================================================================ moving bits: event times (each pinned to its word; see events.py / events.json)
EV = json.load(open(os.path.join(HERE, 'events.json')))
globals().update({'T_' + k: v for k, v in EV.items()})
bpy.context.view_layer.update()
def wpos(o, off=(0, 0, 0)): return o.matrix_world @ Vector(off)
TONGUE_REST = BR0['tongue'].location.copy(); TONGUE_SC = BR0['tongue'].scale.copy()
PLATE_REST = BR0['plate'].location.copy()
LADY3_RZ = math.atan2(SX3 - LADY3_A.x, -(Y3 + 0.24 - LADY3_A.y))
CROWD4_REST = [p for _, p in CROWD4]
