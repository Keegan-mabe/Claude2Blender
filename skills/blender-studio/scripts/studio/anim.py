"""Camera and object motion (see animation/)."""
import math

import bpy
from mathutils import Vector


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def smoother(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def pchip(keys):
    """Monotone cubic through [(frame, value), ...]: smooth through every key and never overshoots."""
    xs = [k[0] for k in keys]
    ys = [k[1] for k in keys]
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    slope = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    d = [0.0] * n
    for i in range(1, n - 1):
        if slope[i - 1] * slope[i] > 0:
            w1 = 2 * h[i] + h[i - 1]
            w2 = h[i] + 2 * h[i - 1]
            d[i] = (w1 + w2) / (w1 / slope[i - 1] + w2 / slope[i])

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        t = (x - xs[i]) / h[i]
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * d[i]
                + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h[i] * d[i + 1])

    return f


def orbit_point(target, azimuth, elevation, distance):
    """Degrees. azimuth 270 looks along +Y."""
    a, e = math.radians(azimuth), math.radians(elevation)
    return Vector(target) + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * distance


def bake_orbit(cam, rows):
    """Bake one continuous camera from keys (frame, azimuth, elevation, distance, target_x, target_y, target_z).
    Every channel runs through pchip, so there are no stalls or overshoots. Keep azimuth moving one way."""
    names = ("az", "el", "dist", "tx", "ty", "tz")
    curve = {k: pchip([(r[0], r[i + 1]) for r in rows]) for i, k in enumerate(names)}
    cam.rotation_mode = "QUATERNION"
    previous = None
    for f in range(int(rows[0][0]), int(rows[-1][0]) + 1):
        target = Vector((curve["tx"](f), curve["ty"](f), curve["tz"](f)))
        loc = orbit_point(target, curve["az"](f), curve["el"](f), curve["dist"](f))
        q = (target - loc).to_track_quat("-Z", "Y")
        if previous and previous.dot(q) < 0:
            q.negate()
        previous = q.copy()
        cam.location = loc
        cam.rotation_quaternion = q
        cam.data.dof.focus_distance = (target - loc).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f)


def fcurves(datablock):
    """All f-curves of a datablock's action (Blender 5.x slotted actions)."""
    ad = datablock.animation_data
    if not ad or not ad.action:
        return []
    return [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]


def _pose(cam, f):
    bpy.context.scene.frame_set(f)
    m = cam.matrix_world
    return m.translation.copy(), m.to_quaternion(), cam.data.dof.focus_distance


def _mix(p, q, s):
    return p[0].lerp(q[0], s), p[1].slerp(q[1], s), p[2] + (q[2] - p[2]) * s


def _key(cam, f, pose):
    cam.rotation_mode = "QUATERNION"
    cam.location, cam.rotation_quaternion, cam.data.dof.focus_distance = pose
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f)


def remove_whip(cam, start, hold, end, via, amount=0.4):
    """Replace an abrupt swing between `start` and `end` with a gentle push: ease from the start pose part of the
    way (`amount`) toward the pose at `via`, arriving at `hold`, then ease into the end pose."""
    a, v, c = _pose(cam, start), _pose(cam, via), _pose(cam, end)
    e = _mix(a, v, amount)
    new = {}
    for f in range(start + 1, hold + 1):
        new[f] = _mix(a, e, smooth((f - start) / (hold - start)))
    for f in range(hold + 1, end):
        new[f] = _mix(e, c, smooth((f - hold) / (end - hold)))
    for f, pose in new.items():
        _key(cam, f, pose)


def level(cam, blend_in, full, release, end, height=None):
    """Ease the camera to a level, straight-on view between `full` and `release`, then back by `end`."""
    old = {f: _pose(cam, f) for f in range(blend_in, end + 1)}
    for f, (loc, q, dist) in old.items():
        k = smooth((f - blend_in) / (full - blend_in)) if f < full else 1.0 if f <= release else 1 - smooth((f - release) / (end - release))
        if k == 0:
            continue
        fwd = q @ Vector((0, 0, -1))
        flat = Vector((fwd.x, fwd.y, 0)).normalized().to_track_quat("-Z", "Y")
        z = loc.z + ((height if height is not None else loc.z) - loc.z) * k
        _key(cam, f, (Vector((loc.x, loc.y, z)), q.slerp(flat, k), dist))


def check_motion(cam, first, last, target=(0, 0, 0), fps=24):
    """Numbers that point at likely hitches. Returns dict of lists of frames:
      jumps     speed or turn rate more than doubles/halves from one frame to the next while clearly moving
      reversals the orbit direction around `target` flips
      teleports one frame moves far more than its neighbours (usually a missing key or a hidden cut)
    It finds candidates. Only watching it at full frame rate confirms the motion."""
    sc = bpy.context.scene
    now = sc.frame_current
    pos, rot, az = [], [], []
    for f in range(first, last + 1):
        sc.frame_set(f)
        m = cam.matrix_world
        pos.append(m.translation.copy())
        rot.append(m.to_quaternion())
        d = m.translation - Vector(target)
        az.append(math.degrees(math.atan2(d.y, d.x)))
    sc.frame_set(now)
    dist = (pos[0] - Vector(target)).length or 1.0
    speed = [(pos[i + 1] - pos[i]).length / dist for i in range(len(pos) - 1)]
    turn = [math.degrees(rot[i].rotation_difference(rot[i + 1]).angle) for i in range(len(rot) - 1)]
    turn = [min(t, 360 - t) for t in turn]
    jumps, teleports, reversals = [], [], []
    for series, floor in ((speed, 0.004), (turn, 0.25)):
        for i in range(1, len(series)):
            a, b = series[i - 1], series[i]
            if max(a, b) > floor and (max(a, b) > 2 * min(a, b) + floor / 2):
                jumps.append(first + i)
            if 0 < i < len(series) - 1 and series[i] > floor * 4 and series[i] > 4 * max(series[i - 1], series[i + 1], 1e-9):
                teleports.append(first + i + 1)
    direction = 0
    for i in range(len(az) - 1):
        step = (az[i + 1] - az[i] + 180) % 360 - 180
        if abs(step) < 0.05:
            continue
        sign = 1 if step > 0 else -1
        if direction and sign != direction:
            reversals.append(first + i)
        direction = sign
    report = {"jumps": sorted(set(jumps)), "reversals": reversals, "teleports": sorted(set(teleports)),
              "max_turn_deg_per_second": round(max(turn or [0]) * fps, 1)}
    print("MOTION", report)
    return report
