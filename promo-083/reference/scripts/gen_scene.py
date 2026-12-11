"""Real Environment / Composition request through the panel; saves the applied scene."""
import bpy,sys,os,json,time,importlib
a=sys.argv[sys.argv.index('--')+1:]; mode,prompt,out=a
H=os.path.dirname(os.path.abspath(__file__))
with bpy.data.libraries.load(f'{H}/../blend/mats/copper2.blend') as (x,y): y.materials=['GEN copper2']
bpy.data.objects['Body'].data.materials[0]=y.materials[0]
bpy.context.preferences.system.use_online_access=True
m=[x.module for x in bpy.context.preferences.addons if 'claude2blender' in x.module][0]
cli=importlib.import_module(m+'.claude_cli'); st=bpy.context.window_manager.claude2blender
st.modes={mode}
for o in bpy.data.objects: o.select_set(o.type=='MESH')
bpy.context.view_layer.objects.active=bpy.data.objects['Body']
before={o.name:tuple(o.location) for o in bpy.data.objects}
for p in prompt.split('||'):
    st.prompt=p; bpy.ops.claude2blender.generate(); cli.pump_until_done(420)
    print(st.gen_status,st.gen_outcome,st.gen_detail[:300])
    for attempt in range(3):
        try: print('APPLY',bpy.ops.claude2blender.apply_proposal(),st.status[:400]); break
        except RuntimeError as e:
            print('RETRY',str(e)[:200],st.gen_message[:300]); st.prompt='Apply failed with: '+str(e)[-300:]+' Fix it and stage the full change again.'
            bpy.ops.claude2blender.generate(); cli.pump_until_done(420)
print('TITLE',st.gen_title); print(st.gen_message[:1500])
for o in bpy.data.objects: print('OBJ',o.name,o.type,[round(v,4) for v in o.location], before.get(o.name)!=tuple(o.location))
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',copy=True)
