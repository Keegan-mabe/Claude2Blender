"""Ending: the lantern on a working bench beside a pencil, a steel rule and a sketch. Frames 480-600."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import random; random.seed(4)
import bmesh
s=bpy.context.scene; c=s.camera; O=bpy.data.objects
s.view_settings.look='AgX - Medium High Contrast'
O['Body'].data.materials[0]=loadmat('copper2'); lamp=opal()
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.10
def mesh(name,vs,fs,mat,bev=0,seg_=3,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(mat)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg_; m.limit_method='ANGLE'
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def box(name,sx,sy,sz,loc,mat,bev=0,rz=0):
    x,y=sx/2,sy/2; v=[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x,-y,sz),(x,-y,sz),(x,y,sz),(-x,y,sz)]
    o=mesh(name,v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,bev); o.location=loc; o.rotation_euler.z=math.radians(rz); return o
def oak(name,tint=(.36,.205,.10),dark=(.16,.078,.034)):
    """Long-grain oak, planks along X: stretched noise for figure, fine pores, scuffed oil finish."""
    m=simple(name,tint,.45); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); oi=N.new('ShaderNodeObjectInfo'); add=N.new('ShaderNodeVectorMath'); add.operation='ADD'
    mulr=N.new('ShaderNodeVectorMath'); mulr.operation='SCALE'; mulr.inputs[0].default_value=(3.1,1.7,2.3); L.new(oi.outputs['Random'],mulr.inputs['Scale'])
    L.new(tc.outputs['Object'],add.inputs[0]); L.new(mulr.outputs[0],add.inputs[1])
    def noise(sc,scale,det,dist=0):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; L.new(add.outputs[0],mp.inputs[0])
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Distortion'].default_value=dist; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
    fig=noise((.9,13,13),2.2,5,.7); fine=noise((2.5,160,160),3,4); pore=noise((14,420,420),2.2,2); big=noise((1,1,1),3,2)
    wv=N.new('ShaderNodeMath'); wv.operation='MULTIPLY'; wv.inputs[1].default_value=16; L.new(fig,wv.inputs[0]); fr=N.new('ShaderNodeMath'); fr.operation='PINGPONG'; fr.inputs[1].default_value=1; L.new(wv.outputs[0],fr.inputs[0])
    mxa=N.new('ShaderNodeMath'); mxa.operation='MULTIPLY_ADD'; mxa.inputs[1].default_value=.55; L.new(fr.outputs[0],mxa.inputs[0])
    sc=N.new('ShaderNodeMath'); sc.operation='MULTIPLY'; sc.inputs[1].default_value=.5; L.new(fine,sc.inputs[0]); L.new(sc.outputs[0],mxa.inputs[2])
    rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.12; rp.color_ramp.elements[0].color=(*dark,1); rp.color_ramp.elements[1].position=.72; rp.color_ramp.elements[1].color=(*tint,1); L.new(mxa.outputs[0],rp.inputs[0])
    pr=N.new('ShaderNodeValToRGB'); pr.color_ramp.elements[0].position=.36; pr.color_ramp.elements[0].color=(.35,.28,.22,1); pr.color_ramp.elements[1].position=.46; L.new(pore,pr.inputs[0])
    mm=N.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=.8; L.new(rp.outputs[0],mm.inputs[6]); L.new(pr.outputs[0],mm.inputs[7]); L.new(mm.outputs[2],b.inputs['Base Color'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.34; mr.inputs[4].default_value=.62; L.new(big,mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0004; L.new(pr.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
wood=oak('Bench oak')
for i in range(7): box(f'Plank {i}',2.6,.118,.04,(random.uniform(-.2,.2),-.42+i*.120,-.04),wood,.0012)
# plaster wall
wall=simple('Plaster',(.085,.135,.125),.88); nt=wall.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=14; n.inputs['Detail'].default_value=9
g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'],n.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.004; nt.links.new(n.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
mesh('Wall',[(-3,.44,-1),(3,.44,-1),(3,.44,3),(-3,.44,3)],[(0,1,2,3)],wall)
# paper with the lantern's own profile drawn on it
paper=simple('Paper',(.80,.77,.70),.85); box('Sheet',.297,.21,.0003,(.095,-.235,.0002),paper,0,-11)
ink=simple('Graphite',(.035,.035,.04),.45)
def line(pts,r,parent,name='L'):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(q[0],q[1],.0004,1); p.radius=random.uniform(.7,1.2)
    cu.bevel_depth=r; cu.bevel_resolution=1; cu.materials.append(ink); o=bpy.data.objects.new(name,cu); s.collection.objects.link(o); o.parent=parent; return o
sh=O['Sheet']; k=.62
half=[(0,.0),(.048,.0)]+[(.048+.012*math.sin(a*math.pi/16),.012-.012*math.cos(a*math.pi/16)) for a in range(9)]+[(.060,.1235),(.0345,.1235),(.0345,.133)]
dome=[(.0345,.133),(.079,.133),(.079,.199)]+[(.079*math.cos(math.radians(a))**.62,.199+.05*math.sin(math.radians(a))) for a in range(3,84,4)]+[(.0265,.2475),(.0095,.2515),(.0095,.257),(0,.257)]
for sg in (1,-1):
    for pr in (half,dome):
        for rep in range(2):
            j=lambda:random.uniform(-.00035,.00035)
            line([(sg*x*k-.055+j(),z*k-.08+j()) for x,z in pr],.00028 if rep else .0004,sh)
for i in range(-5,6): line([(-.055+i*.0082,.004),(-.055+i*.0082*1.0,.045),(-.055+i*.0058,.066)],.00016,sh)
line([(-.055,-.094),(-.055,.094)],.00016,sh)
for x0,x1,y in ((.01,.12,.06),(.01,.10,.0),(.01,.115,-.05)): line([(x0,y),(x1,y)],.00016,sh)
# steel rule with real graduations
st=simple('Rule steel',(.62,.62,.63),.30,1,Anisotropic=.6); rule=box('Rule',.31,.026,.0009,(-.19,-.255,.0002),st,.0002,24)
import numpy as np
V=[];F=[]
for i in range(0,301):
    h=.0095 if i%10==0 else .007 if i%5==0 else .0045; x=-.150+i*.001; a=len(V); ww=.00011
    V+=[(x-ww,.013,.00093),(x+ww,.013,.00093),(x+ww,.013-h,.00093),(x-ww,.013-h,.00093)]; F.append((a,a+1,a+2,a+3))
tk=mesh('Ticks',V,F,simple('Etch',(.01,.01,.01),.6)); tk.parent=rule
for i in range(1,30):
    t=text3d(str(i),.0052,(-.150+i*.01,-.0018,.00093),bpy.data.materials['Etch'],0,'CENTER',rot=(0,0,0)); t.parent=rule
# pencil: hexagonal, sharpened, in the accent orange
def pencil(loc,rz):
    R=.0036; Ln=.165; lac=simple('Lacquer',(.95,.10,.0),.22,0,Coat_Weight=.6); cedar=simple('Cedar',(.52,.27,.12),.7); lead=simple('Lead',(.03,.03,.033),.35)
    hexa=[(R*math.cos(math.radians(60*i)),R*math.sin(math.radians(60*i))) for i in range(6)]
    e=bpy.data.objects.new('Pencil',None); s.collection.objects.link(e); e.location=loc; e.rotation_euler.z=math.radians(rz)
    v=[(0,y,z) for y,z in hexa]+[(Ln,y,z) for y,z in hexa]; b=mesh('Barrel',v,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(0,1,2,3,4,5)],lac,.0004); b.parent=e
    n=48; 
    def cone(x0,r0,x1,r1,m,hexy=False):
        vv=[]; 
        for i in range(n):
            a=2*math.pi*i/n; q=r0
            if hexy: q=R*math.cos(math.pi/6)/math.cos((a%(math.pi/3))-math.pi/6)
            vv.append((x0+( (R-q)*-3.0 if hexy else 0),q*math.cos(a),q*math.sin(a)))
        vv+=[(x1,r1*math.cos(2*math.pi*i/n),r1*math.sin(2*math.pi*i/n)) for i in range(n)]
        o=mesh('Cone',vv,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,smooth=True); o.parent=e
    cone(Ln,R,Ln+.0165,.0011,cedar,True); cone(Ln+.0165,.0011,Ln+.0215,.00022,lead); return e
pencil((.035,-.318,.0034),18)
tm=simple('Letters',(.90,.86,.78),.6)
text3d('Another tool',.168,(-.305,.434,.386),tm,.004,'LEFT'); text3d('on your bench.',.168,(-.305,.434,.264),tm,.004,'LEFT')
# window light from the left, with a mullion shadow
sun=bpy.data.lights.new('Sun','SUN'); sun.energy=5.2; sun.angle=math.radians(1.1); sun.color=(1,.80,.58); so=bpy.data.objects.new('Sun',sun); s.collection.objects.link(so)
d=Vector((.80,.46,-.52)); so.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
blk=simple('Blk',(0,0,0),1); base=Vector((0,0,.12))-d.normalized()*1.2; q=d.to_track_quat('-Z','Y')
def card(x0,x1,y0,y1):
    o=mesh('Mullion',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[(0,1,2,3)],blk); o.location=base; o.rotation_euler=q.to_euler()
    o.visible_camera=o.visible_glossy=o.visible_transmission=o.visible_diffuse=False
for r in ((-3,-.62,-3,3),(.42,3,-3,3),(-.62,.42,.62,3),(-.62,.42,-3,-.46),(.13,.158,-.46,.62),(-.62,.42,.20,.228)): card(*r)
area('sky',(-.9,-.7,.75),(0,0,.08),3.6,.6,.8,(.80,.90,1)); area('kick',(.62,-.25,.35),(0,0,.1),1.6,.12,.6,(1,.93,.85))
for f in range(476,616):
    u=out(seg(f,478,560),2.6); dr=seg(f,478,612)
    T=vl((-.005,0,.10),(.0,0,.185),u); P=sph(T,lerp(.80,1.30,u)-.03*dr,lerp(13,4,u)-1.5*dr,lerp(17,13,u))
    cam(c,f,P,T,70,(P-T).length-.03,9)
    for n,z,a in (('Dimmer',.031,478),('Diffuser',.061,479),('Post',.061,479),('Shade',.2095,480),('Cap',.2406,484)):
        t=1-io(seg(f,a,a+17),2.6); O[n].location.z=z*t; O[n].keyframe_insert('location',index=2,frame=f)
    lamp.default_value=lerp(.0,2.3,io(seg(f,503,513),2)); lamp.keyframe_insert('default_value',frame=f)
for ac in bpy.data.actions:
    for fc in ac.fcurves:
        for k_ in fc.keyframe_points: k_.interpolation='LINEAR'
go('s6',478,610,96)
