"""Render Finish: many finished looks from one Cycles render, without touching nodes.

Capture once (a multilayer EXR with light groups, AO, glossy, depth and Cryptomatte),
then LightMix, Enhance, grade, LUT, glow, lens effects and depth of field are all
compositor-only: switching or exporting Looks never path-traces the scene again.
"""
from . import ops, props, ui

bl_info = {  # used only when installed as a legacy add-on
    "name": "Render Finish",
    "blender": (5, 0, 0),
    "category": "Compositing",
    "description": "Many finished looks from one Cycles render, without nodes",
}


def register():
    props.register()
    ops.register()
    ui.register()


def unregister():
    ui.unregister()
    ops.unregister()
    props.unregister()
