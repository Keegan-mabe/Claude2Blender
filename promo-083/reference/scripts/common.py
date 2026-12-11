import bpy,math,os,sys
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); BL=H+'/../blend'
FONT='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'
def clamp(x,a=0,b=1): return max(a,min(b,x))
def seg(f,a,b): return clamp((f-a)/(b-a))
def io(x,p=3): return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def out(x,p=3): return 1-(1-x)**p
def lerp(a,b,t): return a+(b-a)*t
def vl(a,b,t): return Vector(a).lerp(Vector(b),t)
def sph(tgt,r,az,el):
    """camera position around tgt; az=0 is the front (-Y), degrees"""
    a,e=math.radians(az),math.radians(el); t=Vector(tgt)
    return t+Vector((r*math.sin(a)*math.cos(e),-r*math.cos(a)*math.cos(e),r*math.sin(e)))
def loadmat(k):
    n='GEN '+k
    if n in bpy.data.materials: return bpy.data.materials[n]
    with bpy.data.libraries.load(f'{BL}/mats/{k}.blend') as (a,b): b.materials=[n]
    return b.materials[0]
def area(n,loc,tgt,e,sx,sy,col=(1,1,1),spread=180):
    d=bpy.data.lights.new(n,'AREA'); d.shape='RECTANGLE'; d.size=sx; d.size_y=sy; d.energy=e; d.color=col; d.spread=math.radians(spread)
    o=bpy.data.objects.new(n,d); bpy.context.scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def simple(name,col,rough,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for kk,v in k.items(): b.inputs[kk.replace('_',' ')].default_value=v
    return m
def opal():
    """Lit diffuser: brighter in the middle of the tube, warmer towards its ends."""
    e=simple('Opal lit',(.9,.85,.8),.4); nt=e.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value=(1,.37,.085,1); b.inputs['Emission Strength'].default_value=3
    bpy.data.objects['Diffuser'].data.materials[0]=e; return b.inputs['Emission Strength']
def cam(c,f,loc,tgt,lens=None,focus=None,fstop=None,roll=0):
    c.location=loc; q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y')
    from mathutils import Quaternion
    c.rotation_mode='QUATERNION'; c.rotation_quaternion=q@Quaternion((0,0,1),math.radians(roll))
    c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f)
    if lens: c.data.lens=lens; c.data.keyframe_insert('lens',frame=f)
    if focus is not None:
        c.data.dof.use_dof=True; c.data.dof.focus_distance=focus; c.data.dof.keyframe_insert('focus_distance',frame=f)
    if fstop: c.data.dof.aperture_fstop=fstop; c.data.dof.keyframe_insert('aperture_fstop',frame=f)
def clip_layers(body,keys):
    """One body per finish. Each is visible only between two helical fronts that climb the form like a lathe cut."""
    objs=[]
    for i,k in enumerate(keys):
        o=body if i==0 else body.copy()
        if i: o.data=body.data.copy(); body.users_collection[0].objects.link(o)
        o.name=f'Body {k}'; q=1+i*.00035; o.scale=(q,q,1+i*.00008)
        m=loadmat(k).copy(); o.data.materials[0]=m; nt=m.node_tree; N=nt.nodes; L=nt.links
        outn=[n for n in N if n.type=='OUTPUT_MATERIAL' and n.is_active_output][0]; src=outn.inputs['Surface'].links[0].from_socket
        geo=N.new('ShaderNodeNewGeometry'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sep.inputs[0])
        at=N.new('ShaderNodeMath'); at.operation='ARCTAN2'; L.new(sep.outputs['X'],at.inputs[0])
        neg=N.new('ShaderNodeMath'); neg.operation='MULTIPLY'; neg.inputs[1].default_value=-1; L.new(sep.outputs['Y'],neg.inputs[0]); L.new(neg.outputs[0],at.inputs[1])
        mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=.021; L.new(at.outputs[0],mu.inputs[0]); L.new(sep.outputs['Z'],mu.inputs[2])
        lo=N.new('ShaderNodeMath'); lo.operation='GREATER_THAN'; lo.name='LO'; hi=N.new('ShaderNodeMath'); hi.operation='LESS_THAN'; hi.name='HI'
        L.new(mu.outputs[0],lo.inputs[0]); L.new(mu.outputs[0],hi.inputs[0])
        an=N.new('ShaderNodeMath'); an.operation='MULTIPLY'; L.new(lo.outputs[0],an.inputs[0]); L.new(hi.outputs[0],an.inputs[1])
        tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(an.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(src,mx.inputs[2])
        L.new(mx.outputs[0],outn.inputs['Surface'])
        objs.append(o)
    return objs
def key_sweeps(objs,starts,dur,f0,f1):
    """starts[i] = frame where finish i+1 begins to replace finish i (bottom up)."""
    A,Z=-.09,.21
    for f in range(f0,f1+1):
        fr=[lerp(A,Z,io(seg(f,s,s+dur),2)) for s in starts]   # front i: below it is finish i+1
        for i,o in enumerate(objs):
            N=o.data.materials[0].node_tree.nodes
            lo=fr[i] if i<len(fr) else -9; hi=fr[i-1] if i>0 else 9
            for n,v in (('LO',lo),('HI',hi)):
                s=N[n].inputs[1]; s.default_value=v; s.keyframe_insert('default_value',frame=f)
            hid=(lo>=Z-1e-6) or (hi<=A+1e-6)
            o.hide_render=hid; o.keyframe_insert('hide_render',frame=f)
def text3d(body,size,loc,mat,ext=.0008,align='CENTER',font=FONT,rot=(math.pi/2,0,0),track=1.0):
    cu=bpy.data.curves.new(body,'FONT'); cu.body=body; cu.font=bpy.data.fonts.load(font,check_existing=True); cu.size=size
    cu.extrude=ext; cu.align_x=align; cu.space_character=track; o=bpy.data.objects.new('T '+body,cu); o.location=loc; o.rotation_euler=rot
    cu.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o
def sweepwall(mat,y=.9,r=.35,w=8,h=4):
    vs=[];n=24
    prof=[(-3,0)]+[(y-r+r*math.sin(a*math.pi/2/n),r-r*math.cos(a*math.pi/2/n)) for a in range(n+1)]+[(y,h)]
    for py,pz in prof: vs+=[(-w/2,py,pz),(w/2,py,pz)]
    fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]
    me=bpy.data.meshes.new('Sweep'); me.from_pydata(vs,[],fs); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.materials.append(mat)
    o=bpy.data.objects.new('Sweep',me); bpy.context.scene.collection.objects.link(o); return o
def go(tag,f0,f1,samples):
    """-- frames=10,20 pct=50   or a full range"""
    import setup_gpu
    a=dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:] if '=' in x); s=bpy.context.scene
    setup_gpu.gpu(s,int(a.get('spp',samples)),pct=int(a.get('pct',100)))
    s.render.use_motion_blur='frames' not in a or 'mb' in a; s.render.motion_blur_shutter=.45
    d=f"{H}/../{'look' if 'frames' in a else 'renders/'+tag}"; os.makedirs(d,exist_ok=True)
    fr=[int(x) for x in a['frames'].split(',')] if 'frames' in a else range(int(a.get('f0',f0)),int(a.get('f1',f1))+1)
    for f in fr:
        p=f"{d}/{tag+'_' if 'frames' in a else ''}{f:04d}.png"
        if 'frames' not in a and os.path.exists(p): continue
        s.frame_set(f); s.render.filepath=p; bpy.ops.render.render(write_still=True)
