import sys; sys.path.insert(0, '.')
from kit import *
s = reset(); s.render.resolution_x = 300; s.render.resolution_y = 300
sky('#a9d8f5', '#fbd3e0'); sun((math.radians(50), 0, math.radians(30)))
for i, h in enumerate(['#f7b6c8', '#b5e4c7', '#ffe39f']):
    prim('sphere', loc=((i - 1) * 2.3, 0, 1), mat=toon('m%d' % i, h))
prim('cube', loc=(0, 0, -0.05), scale=(8, 4, 0.05), mat=toon('g', '#f3e6d0'), outline=False)
c = camera(40); look(c, (0, -9, 3.5), (0, 0, 0.9))
s.render.filepath = '/tmp/claude-0/-home-claude/8a6b68ab-3967-56db-96ff-0c7fee6a8ad2/scratchpad/calib.png'
bpy.ops.render.render(write_still=True)
