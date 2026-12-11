import os
H=os.path.dirname(os.path.abspath(__file__)); t=open(H+'/gen_scene.py').read()
a="    print('APPLY',bpy.ops.claude2blender.apply_proposal(),st.status[:400])"
b="""    for attempt in range(3):
        try: print('APPLY',bpy.ops.claude2blender.apply_proposal(),st.status[:400]); break
        except RuntimeError as e:
            print('RETRY',str(e)[:200],st.gen_message[:300]); st.prompt='Apply failed with: '+str(e)[-300:]+' Fix it and stage the full change again.'
            bpy.ops.claude2blender.generate(); cli.pump_until_done(420)"""
assert a in t; open(H+'/gen_scene.py','w').write(t.replace(a,b))
