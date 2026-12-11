"""One continuous move, frames 0-143: glass macro > title > dive to the body. Then a second macro angle, 144-203."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
s=bpy.context.scene; c=s.camera; O=bpy.data.objects
KEYS=['steel2','celadon' if False else 'glaze2','hammered2','terrazzo','emerald','copper2']
ST=[88,107,126,150,170]
objs=clip_layers(O['Body'],KEYS); key_sweeps(objs,ST,15,0,204)
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.0035,.0025,.002,1)
sweepwall(simple('Set',(.10,.016,.008),.55),y=.62,r=.30)
s.view_settings.look='AgX - Medium High Contrast'
tm=simple('Type',(.86,.80,.70),.55)
text3d('Claude2',.272,(0,.34,.452),tm,ext=.006); text3d('Blender',.272,(0,.34,.262),tm,ext=.006)
lamp=opal()
key=area('key',(-.62,-.42,.36),(0,0,.09),15,.26,.75,(1,.97,.93),70); rim=area('rim',(.52,.10,.22),(0,0,.1),9,.09,.7,(1,.9,.8),90)
fr=area('front',(.28,-.75,.10),(0,0,.07),1.6,.10,.5,(1,1,1),70); wash=area('wash',(-.55,-.35,1.05),(.02,.36,.42),5,.35,.25,(1,.86,.72),75)
glint=area('glint',(0,0,0),(0,0,0),1.1,.04,.5)
# light card behind the glass body, seen only through refraction, as a photographer would light a bottle
cm=simple('Card',(0,0,0),1); nt=cm.node_tree; B=nt.nodes['Principled BSDF']; g=nt.nodes.new('ShaderNodeTexCoord'); gr=nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'
mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(7,1,9); nt.links.new(g.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],gr.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=1.15; nt.links.new(gr.outputs[0],mu.inputs[0])
B.inputs['Emission Color'].default_value=(1,.97,.86,1); nt.links.new(mu.outputs[0],B.inputs['Emission Strength'])
me=bpy.data.meshes.new('Card'); me.from_pydata([(-.16,0,-.06),(.16,0,-.06),(.16,0,.062),(-.16,0,.062)],[],[(0,1,2,3)]); me.materials.append(cm); card=bpy.data.objects.new('Card',me); s.collection.objects.link(card); card.location=(-.02,.11,.062); card.rotation_euler.z=math.radians(18)
card.visible_camera=card.visible_diffuse=card.visible_glossy=card.visible_shadow=False
for f,h in ((0,True),(150,False),(187,True)): card.hide_render=h; card.keyframe_insert('hide_render',frame=f)
for f in range(0,205):
    # light: an ember that comes up, one flicker of hesitation, then full
    e=lerp(.75,1.9,io(seg(f,6,44),2)); lamp.default_value=e; lamp.keyframe_insert('default_value',frame=f)
    up=io(seg(f,30,60),2)
    for L,v in ((key,2.3),(rim,2.2),(fr,.34),(wash,1.9)):
        L.data.energy=v*lerp(.06 if L is not rim else .5,1,up); L.data.keyframe_insert('energy',frame=f)
    a=lerp(-110,120,io(seg(f,0,52),1.5)); p=sph((0,0,.2),.5,a,14); glint.location=p
    glint.rotation_euler=(Vector((0,0,.2))-p).to_track_quat('-Z','Y').to_euler(); glint.keyframe_insert('location',frame=f); glint.keyframe_insert('rotation_euler',frame=f)
    if f<144:
        m=seg(f,0,44); t1=io(seg(f,32,62),3.2); t2=io(seg(f,78,102),3)
        # macro > wide
        T0=vl((.006,0,.219),(.0,0,.190),m); P0=sph(T0,lerp(.235,.245,m),lerp(-38,-6,m),lerp(9,3,m))
        T1=Vector((0,0,.262)); P1=sph(T1,lerp(1.16,1.10,seg(f,55,90)),0,-2)
        # body macro, slow orbit
        u=seg(f,84,146); T2=vl((.014,0,.092),(.006,0,.086),u); P2=sph(T2,lerp(.47,.415,u),lerp(-20,-4,u),lerp(10,7,u))
        tgt=T0.lerp(T1,t1).lerp(T2,t2); loc=P0.lerp(P1,t1).lerp(P2,t2)
        foc=lerp(lerp((P0-T0).length-lerp(.072,.080,m),(P1-T1).length-.06,t1),(P2-T2).length-.056,t2)
        cam(c,f,loc,tgt,100 if f<0 else lerp(lerp(90,72,t1),100,t2),foc,lerp(lerp(8,9,t1),8,t2))
    else:
        u=out(seg(f,144,206),1.6); T=vl((.030,0,.044),(.012,0,.078),u); Pp=sph(T,lerp(.375,.40,u),lerp(34,12,u),lerp(1,16,u))
        cam(c,f,Pp,T,100,(Pp-T).length-.057,9)
for a in bpy.data.actions:
    for fc in a.fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR' if 'hide' not in fc.data_path else 'CONSTANT'
# turntable: the body turns under the light
for o in objs:
    for f in (0,204): o.rotation_euler.z=math.radians(f*.35); o.keyframe_insert('rotation_euler',index=2,frame=f)
go('s1',0,203,96)
