import bpy,sys,os,importlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import lamp,setup_gpu
L=lamp.build(); s=bpy.context.scene
s.unit_settings.system='METRIC'; s.unit_settings.length_unit='MILLIMETERS'
m=[a.module for a in bpy.context.preferences.addons if 'claude2blender' in a.module][0]
pr=importlib.import_module(m+'.presets')
A=dict(Foot='rubber_black',Body='aluminum',Dimmer='brass',Shade='glass',Cap='brass',Post='brass',Diffuser='glass_frosted')
for n,k in A.items():
    L[n].data.materials.clear(); L[n].data.materials.append(pr.preset_material(k))
cd=bpy.data.cameras.new('Camera'); c=bpy.data.objects.new('Camera',cd); s.collection.objects.link(c); s.camera=c
cd.lens=85; cd.clip_start=.005; c.location=(0,-1.15,.23)
from mathutils import Vector
c.rotation_euler=(Vector((0,0,.13))-c.location).to_track_quat('-Z','Y').to_euler()
setup_gpu.gpu(s)
bpy.ops.wm.save_as_mainfile(filepath=H+'/../blend/base.blend')
