import bpy,sys,os,math,glob
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import setup_gpu; from mathutils import Vector
s=bpy.context.scene; setup_gpu.gpu(s,64,pct=50)
def area(n,loc,tgt,e,sx,sy,col=(1,1,1)):
    d=bpy.data.lights.new(n,'AREA'); d.shape='RECTANGLE'; d.size=sx; d.size_y=sy; d.energy=e; d.color=col
    o=bpy.data.objects.new(n,d); s.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.012,.014,1)
area('key',(-.6,-.35,.5),(0,0,.1),9,.25,.7); area('rim',(.55,.35,.3),(0,0,.14),8,.12,.8); area('top',(0,.1,.8),(0,0,.1),4,.5,.5)
bpy.ops.mesh.primitive_plane_add(size=6); fl=bpy.context.object
m=bpy.data.materials.new('floor'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.03,.028,.027,1); b.inputs['Roughness'].default_value=.35; fl.data.materials.append(m)
d=bpy.data.objects['Diffuser']; e=bpy.data.materials.new('Opal lit'); e.use_nodes=True; b=e.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.9,.85,.8,1); b.inputs['Emission Color'].default_value=(1,.56,.24,1); b.inputs['Emission Strength'].default_value=9; d.data.materials[0]=e
body=bpy.data.objects['Body']
keys=sys.argv[sys.argv.index('--')+1:]
for k in keys:
    f=f'{H}/../blend/mats/{k}.blend'
    if not os.path.exists(f): print('missing',k); continue
    with bpy.data.libraries.load(f) as (a,bb): bb.materials=[f'GEN {k}']
    body.data.materials[0]=bb.materials[0]
    s.render.filepath=f'{H}/../look/m_{k}.png'; bpy.ops.render.render(write_still=True)
