import bpy,sys,time
sys.path.insert(0,'/root/rf083')
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
import render_finish; render_finish.register()
sc=bpy.context.scene; sc.cycles.adaptive_threshold=0.008; sc.cycles.use_denoising=True
t=time.time(); r=bpy.ops.render_finish.capture(); print("CAPTURE",r,time.time()-t, sc.render_finish.capture_path, sc.render_finish.lightgroups, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=argv[1])
print("SAVED",argv[1])
