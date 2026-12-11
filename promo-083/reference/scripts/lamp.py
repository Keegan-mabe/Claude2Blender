"""Builds the hero object: a portable lantern, real scale in metres."""
import bpy, math, numpy as np
from mathutils import Vector

def arc(cx, cz, r, a0, a1, n):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

def resample(pts, step):
    """Even spacing so bevels and displacement shade cleanly."""
    out=[pts[0]]
    for a,b in zip(pts,pts[1:]):
        d=math.dist(a,b); n=max(1,int(math.ceil(d/step)))
        out += [(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
    return out

def lathe(name, pts, seg=256, mod=None, coll=None, closed=False):
    P=np.array(pts); m=len(P); th=np.arange(seg)*2*math.pi/seg
    R=np.repeat(P[:,0][:,None],seg,1); Z=np.repeat(P[:,1][:,None],seg,1)
    if mod is not None: R,Z=mod(R,Z,th[None,:],np.arange(m)[:,None])
    V=np.stack([R*np.cos(th),R*np.sin(th),Z],-1).reshape(-1,3)
    F=[]
    for i in range(m if closed else m-1):
        j=(i+1)%m
        a=i*seg+np.arange(seg); b=i*seg+(np.arange(seg)+1)%seg
        c=j*seg+(np.arange(seg)+1)%seg; d=j*seg+np.arange(seg)
        F.append(np.stack([a,b,c,d],-1))
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],np.concatenate(F).tolist())
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o)
    return o

def build():
    col=bpy.data.collections.new("Lantern"); bpy.context.scene.collection.children.link(col)
    E=1e-6
    # foot: thin recessed rubber ring, gives the body a shadow gap
    foot=lathe("Foot",[(E,0),(.047,0)]+arc(.047,.0015,.0015,-90,0,5)+[(.0485,.004),(E,.004)],128,coll=col)
    # body: straight sided, generous lower radius, crisp top edge
    body=lathe("Body",resample([(E,.0035),(.048,.0035)]+arc(.048,.0155,.012,-90,0,16)+[(.060,.122)]
        +arc(.0585,.122,.0015,0,90,8)+[(.034,.1235),(.034,.121),(E,.121)],.0012),384,coll=col)
    # dimmer: fine diamond knurl between two polished lips
    prof=resample([(E,.1225),(.0335,.1225)]+arc(.0345,.1245,.001,-90,0,5)+[(.0355,.1262),(.0345,.1268)]
        +[(.0345,.1372),(.0355,.1378),(.0355,.1395)]+arc(.0345,.1395,.001,0,90,5)+[(E,.1405)],.00016)
    n=96; pitch=2*math.pi*.0345/n
    def knurl(R,Z,th,i):
        inb=(Z>.1269)&(Z<.1371)&(R>.0343)
        u=th*n/(2*math.pi); v=Z/pitch
        tri=lambda x: np.abs((x%1)-.5)*2
        h=np.minimum(tri(u+v),tri(u-v))
        return np.where(inb,R+.00075*np.clip(h*1.5,0,.85),R),Z
    ring=lathe("Dimmer",prof,n*12,knurl,col)
    # light engine: opal diffuser
    core=lathe("Diffuser",resample([(E,.1405),(.0165,.1405),(.0165,.205)]+arc(.0,.205,.0165,0,90,16),.0015),128,coll=col)
    neck=lathe("Post",[(E,.214),(.0035,.214),(.0035,.2515),(E,.2515)],48,coll=col)
    # shade: fluted outside, smooth inside, open at the bottom, overlapping the body
    out=[(.0790,.1330)]+[(.0790,.1330+.066*k/24) for k in range(1,25)]
    out+= [(.0790*math.cos(math.radians(a))**.62 if a<90 else .0, .199+.050*math.sin(math.radians(a))) for a in np.linspace(3,83,44)]
    top=out[-1]
    inn=[(max(r-.0034,.004),z-.0034*min(1,max(0,(z-.199)/.04))) for r,z in out][::-1]
    pts=out+inn
    mo=len(out); N=60
    def flute(R,Z,th,i):
        fade=np.clip((Z-.1335)/.004,0,1)*np.clip((R-.026)/.016,0,1)
        c=np.abs(np.cos(th*N/2))         # convex reeds with sharp valleys
        return np.where(i<mo,R-.0021*fade*(1-c),R),Z
    shade=lathe("Shade",pts,N*16,flute,col,closed=True)
    # cap + finial
    cap=lathe("Cap",resample([(E,.2475),(.0265,.2475)]+arc(.0265,.2488,.0013,-90,90,8)+[(.011,.2505),(.0095,.2515),(.0095,.2560)]
        +arc(.0085,.2560,.001,0,90,5)+[(E,.2570)],.0008),256,coll=col)
    return {o.name:o for o in col.objects}
