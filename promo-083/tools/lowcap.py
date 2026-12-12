import bpy,sys
sys.path.insert(0,'/root/rf083')
bpy.ops.wm.open_mainfile(filepath='/root/promo/lowcap/low.blend')
import render_finish; render_finish.register()
sc=bpy.context.scene; sc.render.resolution_percentage=25; sc.cycles.samples=48
bpy.ops.render_finish.capture(); print("CAP", sc.render_finish.capture_path, sc.render_finish.lightgroups)
bpy.ops.wm.save_mainfile()
