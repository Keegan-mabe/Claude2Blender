"""Camera: 55 mm, framing, depth of field (see camera/)."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

STOPS = (2.8, 4, 5.6, 8, 9, 11, 16, 18, 22, 32)


def forward(cam):
    return -(cam.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()


def look_at(cam, target):
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def focus(cam, point):
    """Focus distance measured along the view axis (the focal plane is flat, so this is not the straight-line distance)."""
    bpy.context.view_layer.update()
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = (Vector(point) - cam.matrix_world.translation).dot(forward(cam))


def new(name, location, target, lens=55.0, fstop=8.0, collection=None):
    """55 mm by default. fstop=None switches depth of field off."""
    data = bpy.data.cameras.new(name)
    data.lens = lens
    cam = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(cam)
    cam.location = location
    look_at(cam, target)
    data.dof.use_dof = fstop is not None
    if fstop is not None:
        data.dof.aperture_fstop = fstop
        focus(cam, target)
    return cam


def to_lens(cam, lens=55.0):
    """Change focal length and keep the framing at the focus distance by moving along the view axis.
    Check afterwards that the camera did not end up below the floor."""
    bpy.context.view_layer.update()
    d = cam.data
    old = d.lens
    if abs(old - lens) < 0.1:
        return cam
    dist = d.dof.focus_distance
    cam.location = cam.location + forward(cam) * dist * (1 - lens / old)
    d.lens = lens
    d.dof.focus_distance = dist * lens / old
    bpy.context.view_layer.update()
    if cam.matrix_world.translation.z < 0:
        print("WARNING camera", cam.name, "is below z=0 after the lens change")
    return cam


def mesh_points(objects, per_object=3000):
    bpy.context.view_layer.update()
    pts = []
    for o in objects:
        if o.type != "MESH" or o.hide_render:
            continue
        verts = o.data.vertices
        step = max(1, len(verts) // per_object)
        pts += [o.matrix_world @ verts[i].co for i in range(0, len(verts), step)]
    return pts


def fit(cam, objects, fill=0.78):
    """Dolly and slide (same angle, same lens) so the objects sit centred, filling `fill` of the frame.
    Uses real vertices: bounding boxes of rotated or open parts frame far too loose.
    Set the render resolution first, because framing depends on the aspect."""
    sc = bpy.context.scene
    pts = mesh_points(objects)
    if not pts:
        raise ValueError("fit: no visible mesh vertices in the objects given")
    centre = sum(pts, Vector()) / len(pts)
    fwd = forward(cam)

    def inside(dist):
        cam.location = centre - fwd * dist
        bpy.context.view_layer.update()
        lo, hi = 0.5 - fill / 2, 0.5 + fill / 2
        for p in pts:
            v = world_to_camera_view(sc, cam, p)
            if v.z <= 0 or not (lo <= v.x <= hi and lo <= v.y <= hi):
                return False
        return True

    for pass_no in range(4):
        near, far = 0.02, 50.0
        for _ in range(40):
            mid = (near + far) / 2
            if inside(mid):
                far = mid
            else:
                near = mid
        inside(far)
        if pass_no == 3:
            break
        uv = [world_to_camera_view(sc, cam, p) for p in pts]
        du = (min(v.x for v in uv) + max(v.x for v in uv)) / 2 - 0.5
        dv = (min(v.y for v in uv) + max(v.y for v in uv)) / 2 - 0.5
        frame = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]
        width = (frame[0] - frame[3]).length
        height = (frame[0] - frame[1]).length
        depth = -(cam.matrix_world.inverted() @ centre).z
        frame_depth = -(cam.matrix_world.inverted() @ frame[0]).z
        centre = centre + cam.matrix_world.to_3x3() @ Vector((du * width * depth / frame_depth, dv * height * depth / frame_depth, 0))
    if cam.data.dof.use_dof:
        focus(cam, centre)
    return cam


def recrop(cam, old_size, new_size, widen=1.0):
    """Same shot in a new aspect: keeps the horizontal field of view (widen>1 shows a bit more).
    old_size/new_size are (width, height) in pixels. Run once per camera."""
    d = cam.data
    if d.get("recrop"):
        return cam
    w, h = old_size
    k = h / w if h > w else 1.0  # old fit dimension / old width
    if d.sensor_fit == "VERTICAL":
        horizontal = d.sensor_height * w / h
        d.shift_x *= h / w
        d.shift_y *= h / w
    elif d.sensor_fit == "AUTO":
        horizontal = d.sensor_width / k
        d.shift_x *= k
        d.shift_y *= k
    else:
        horizontal = d.sensor_width
    d.sensor_fit = "HORIZONTAL"
    d.sensor_width = horizontal * widen
    d.shift_x /= widen
    d.shift_y /= widen
    d["recrop"] = 1
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = new_size
    return cam


def blur_px(cam, points, size):
    """Defocus blur diameter in pixels for each world point, at render size (w, h). Under about 2 px reads as sharp."""
    bpy.context.view_layer.update()
    d = cam.data
    if not d.dof.use_dof:
        return [0.0 for _ in points]
    f = d.lens / 1000.0
    n = d.dof.aperture_fstop
    s = d.dof.focus_distance
    w, h = size
    if d.sensor_fit == "HORIZONTAL" or (d.sensor_fit == "AUTO" and w >= h):
        px_per_m = w / (d.sensor_width / 1000.0)
    elif d.sensor_fit == "AUTO":
        px_per_m = h / (d.sensor_width / 1000.0)
    else:
        px_per_m = h / (d.sensor_height / 1000.0)
    fwd = forward(cam)
    out = []
    for p in points:
        z = max((Vector(p) - cam.matrix_world.translation).dot(fwd), 1e-4)
        c = f * f / (n * max(s - f, 1e-4)) * abs(z - s) / z
        out.append(c * px_per_m)
    return out


def softness(cam, points, size):
    """90th-percentile blur in pixels over the points. The number to compare with the approved stills."""
    b = sorted(blur_px(cam, points, size))
    return b[int(len(b) * 0.9)] if b else 0.0


def stop_for(cam, points, size, max_px=None):
    """Smallest standard f-number that keeps 90% of `points` within max_px of blur at the current focus.
    Pass only the points that must be sharp: the whole product for a hero, just the named feature for a macro.
    Default max_px = long side / 512 (7.5 px at 4K): the approved whole-product stills measured 4 to 7.5."""
    max_px = max_px or max(size) / 512
    keep = cam.data.dof.aperture_fstop
    cam.data.dof.use_dof = True
    chosen = None
    for n in STOPS:
        cam.data.dof.aperture_fstop = n
        if softness(cam, points, size) <= max_px:
            chosen = n
            break
    cam.data.dof.aperture_fstop = chosen or keep
    if chosen is None:
        print("stop_for: even f/32 is too soft here; switch depth of field off or move the focus")
    return chosen
