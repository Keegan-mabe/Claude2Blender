"""Applies the extension's own Studio Styles through its operators (stage, then Apply)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

O = bpy.data.objects
O['Body'].data.materials[0] = loadmat('copper2')
s = bpy.context.scene
st = bpy.context.window_manager.claude2blender
st.modes = {'ENVIRONMENT'}
for o in O:
    o.select_set(o.type == 'MESH')
bpy.context.view_layer.objects.active = O['Body']
for k in ('dark', 'highkey', 'gradient'):
    st.studio_style = k
    print(k, bpy.ops.claude2blender.stage_style(), bpy.ops.claude2blender.apply_proposal(), st.status)
    bpy.ops.wm.save_as_mainfile(filepath=f'{BL}/env_{k}.blend', copy=True)
