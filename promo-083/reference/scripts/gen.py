"""Drives the real extension: select the part, prompt, Generate with Claude, Apply. Saves what came back."""
import bpy,sys,os,json,time,importlib
a=sys.argv[sys.argv.index('--')+1:]; key,obj,prompt=a[0],a[1],a[2]; out=a[3]
bpy.context.preferences.system.use_online_access=True
m=[x.module for x in bpy.context.preferences.addons if 'claude2blender' in x.module][0]
cli=importlib.import_module(m+'.claude_cli')
st=bpy.context.window_manager.claude2blender
for o in bpy.data.objects: o.select_set(False)
o=bpy.data.objects[obj]; o.select_set(True); bpy.context.view_layer.objects.active=o
before=set(bpy.data.materials.keys())
t=time.time()
for i,p in enumerate(prompt.split('||')):
    st.prompt=p
    print('GEN',bpy.ops.claude2blender.generate()); cli.pump_until_done(420)
    print(st.gen_status,st.gen_outcome,st.gen_detail[:300],st.gen_model,st.gen_usage)
    print('APPLY',bpy.ops.claude2blender.apply_proposal(),st.status)
mat=o.material_slots[0].material; print('MAT',mat.name,round(time.time()-t))
mat.name='GEN '+key; mat.use_fake_user=True
json.dump(dict(key=key,prompt=prompt,seconds=time.time()-t,model=st.gen_model,title=st.gen_title,surface=st.mat_surface,line=st.mat_line,matname=st.mat_name,message=st.gen_message),open(out+'.json','w'),indent=1)
bpy.data.libraries.write(out+'.blend',{mat},fake_user=True)
