import bpy,sys,os
src=open(os.path.dirname(os.path.abspath(__file__))+'/look1.py').read().replace("pct=50","pct=70")
src=src.split("keys=sys.argv")[0]; exec(src)
from mathutils import Vector
c=s.camera; c.data.lens=100; c.location=(-.10,-.46,.17); c.rotation_euler=(Vector((.012,0,.098))-c.location).to_track_quat('-Z','Y').to_euler()
c.data.dof.use_dof=True; c.data.dof.focus_distance=(Vector((-.015,-.058,.09))-c.location).length; c.data.dof.aperture_fstop=7
for k in sys.argv[sys.argv.index('--')+1:]:
    with bpy.data.libraries.load(f'{H}/../blend/mats/{k}.blend') as (a,bb): bb.materials=[f'GEN {k}']
    bpy.data.objects['Body'].data.materials[0]=bb.materials[0]
    s.render.filepath=f'{H}/../look/x_{k}.png'; bpy.ops.render.render(write_still=True)
