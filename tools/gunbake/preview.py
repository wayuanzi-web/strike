"""Fast Workbench clay preview of the geometry (no lights needed). preview.render(out, view, col)."""
import math, bpy
from mathutils import Vector, Euler

V = {
    'right': (0, 4, (0, 0.17, -0.045), 0.90), 'left': (180, 4, (0, 0.17, -0.045), 0.90),
    'q34f': (38, 16, (0, 0.20, -0.04), 0.86), 'q34r': (-140, 18, (0, 0.13, -0.04), 0.86),
    'top': (0, 90, (0, 0.17, 0.0), 0.90), 'bottom': (0, -90, (0, 0.17, 0.0), 0.90),
    'recv': (22, 10, (0.0, 0.085, -0.020), 0.24), 'recvL': (-158, 10, (0.0, 0.075, -0.022), 0.24),
    'lowerR': (0, 2, (0.0, 0.08, -0.035), 0.24), 'lowerL': (180, 2, (0.0, 0.08, -0.035), 0.24),
    'muzzle': (35, 12, (0.0, 0.50, 0.0), 0.15), 'optic': (28, 18, (0.0, 0.095, 0.055), 0.14),
    'magwell': (25, -6, (0.0, 0.125, -0.075), 0.17), 'stock': (-30, 12, (0.0, -0.13, -0.025), 0.24),
    'grip': (-15, 4, (0.0, 0.03, -0.065), 0.16), 'hg': (30, 20, (0.0, 0.33, 0.0), 0.32),
    'front': (90, 5, (0.0, 0.2, -0.03), 0.30), 'rear': (-90, 5, (0.0, 0.2, -0.03), 0.30),
}


def render(out, view, col, w=1000):
    s = bpy.context.scene
    az, el, tgt, fw = V[view] if isinstance(view, str) else view
    cam = bpy.data.cameras.new('pc'); cam.lens = 85; cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36
    co = bpy.data.objects.new('pc', cam); s.collection.objects.link(co); s.camera = co
    cam.clip_start = 0.005
    dist = fw / 2 / math.tan(math.atan(18.0 / 85))
    tv = Vector(tgt)
    if abs(el) > 85:
        co.location = tv + Vector((0, 0, dist * (1 if el > 0 else -1)))
        co.rotation_euler = Euler((0 if el > 0 else math.pi, 0, math.pi / 2 if el > 0 else -math.pi / 2))
    else:
        d = Vector((math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))))
        co.location = tv + d * dist
        co.rotation_euler = (tv - co.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.engine = 'BLENDER_WORKBENCH'
    sh = s.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.6, 0.6, 0.62); sh.show_cavity = True; sh.cavity_type = 'BOTH'
    sh.show_specular_highlight = True
    s.render.resolution_x = w; s.render.resolution_y = int(w * 0.6); s.render.filepath = out
    s.display.render_aa = '8'
    bpy.ops.render.render(write_still=True)
    print('preview', out)
