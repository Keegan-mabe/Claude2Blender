"""Same camera move under four lighting set-ups, frames 200-335. -- env=dark|highkey|gradient|blinds"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

a = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x)
env = a['env']
s = bpy.context.scene
c = s.camera
lamp = opal()
lamp.default_value = dict(night=1.6, leaves=.7, gradient=.5, blinds=1.6)[env]
if env == 'leaves':   # hand balance: the sun stays the key, fill drops, so the leaf shadows read
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and 'Sun' not in o.name:
            o.data.energy *= .22
    for n in s.world.node_tree.nodes:
        if n.type == 'BACKGROUND':
            n.inputs[1].default_value *= .22
    s.view_settings.exposure -= .95
    s.view_settings.look = 'AgX - Medium High Contrast'
rg = dict(night=(200, 236), leaves=(226, 262), gradient=(252, 290), blinds=(280, 336))[env]
for f in range(198, 340):
    u = seg(f, 200, 334)
    u2 = out(seg(f, 200, 216), 3)
    T = Vector((0, 0, .132))
    P = sph(T, lerp(.80, .865, u2) + .05 * u, lerp(-16, 0, io(seg(f, 200, 318), 1.4)), lerp(7.5, 5, u))
    cam(c, f, P, T, 75, (P - T).length - .05, 11)
for ac in bpy.data.actions:
    for fc in ac.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
go('s3_' + env, *rg, 96)
