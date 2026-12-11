"""Frames 366-434. From the original layout to exactly what the live request in ui_capture.py produced, camera included."""
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils import Euler
PARTS=('Foot','Body','Dimmer','Diffuser','Post','Shade','Cap')
s=bpy.context.scene; c=s.camera; O=bpy.data.objects     # ui_exploded.blend: the applied result
end={n:O[n].location.copy() for n in PARTS}; print('END',{n:round(v.z,4) for n,v in end.items()})
P1=c.location.copy(); R1=c.rotation_euler.to_quaternion() if c.rotation_mode=='XYZ' else c.rotation_quaternion.copy(); L1=c.data.lens
T0=Vector((0,0,.132)); P0=sph(T0,.915,0,5); R0=(T0-P0).to_track_quat('-Z','Y'); L0=75
fwd=R1@Vector((0,0,-1)); d1=-(P1.x*fwd.x+P1.y*fwd.y)/(fwd.x**2+fwd.y**2); T1=P1+fwd*d1
az=math.degrees(math.atan2(P1.x,-P1.y)); r1=(P1-T1).length; el1=math.degrees(math.asin((P1.z-T1.z)/r1))
ORDER=dict(Cap=0,Post=3,Shade=5,Diffuser=9,Dimmer=12,Body=14,Foot=14); c.rotation_mode='QUATERNION'
for f in range(362,438):
    for n in PARTS:
        a=371+ORDER[n]; O[n].location=end[n]*out(seg(f,a,a+30),4); O[n].keyframe_insert('location',frame=f)
        spin={'Cap':-150,'Shade':24,'Dimmer':-120}.get(n)
        if spin: O[n].rotation_euler.z=math.radians(spin)*(1-out(seg(f,a,a+44),3)) if f>=a else math.radians(spin)*1; O[n].keyframe_insert('rotation_euler',index=2,frame=f)
    u=io(seg(f,364,403),2); T=T0.lerp(T1,u); P=sph(T,lerp(.915,r1,u),lerp(0,az,u),lerp(5,el1,u))
    cam(c,f,P,T,lerp(L0,L1,u),(P-T).length-.04,11)
for ac in bpy.data.actions:
    for fc in ac.fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
go('s4',366,434,96)
