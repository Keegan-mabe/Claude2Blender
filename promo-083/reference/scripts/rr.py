import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import setup_gpu
setup_gpu.gpu(bpy.context.scene,64,pct=52); bpy.context.scene.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
