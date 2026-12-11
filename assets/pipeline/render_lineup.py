"""Verification render: a lineup of exported characters + the R15 base's expressions (headless Blender 5.3).

blender -b --factory-startup --python render_lineup.py -- OUT_PNG R15_GLB char1.glb char2.glb ...
Writes OUT_PNG (lineup, rest pose with 'happy' faces) and OUT_PNG with _faces suffix (R15 expressions).
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
from blender_common import args, reset, import_glb

a = args()
out_png, r15, chars = a[0], a[1], a[2:]
EXPR = ['happy', 'sad', 'shocked', 'angry', 'blink']


def place(path, x, key=None):
    new = import_glb(path)
    roots = [o for o in new if o.parent is None]
    for o in new:
        if o.type == 'ARMATURE':
            if o.animation_data: o.animation_data.action = None
            for pb in o.pose.bones: pb.matrix_basis = Matrix.Identity(4)
        if o.type == 'MESH' and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]:
                kb.value = 1.0 if kb.name == key else 0.0
    for r in roots:
        r.location.x += x
    return new


def setup(res_x, res_y):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.82, 0.86, 0.92, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.0; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=200)
    g = bpy.data.materials.new('ground'); g.use_nodes = True
    g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.35, 0.42, 0.33, 1)
    bpy.context.object.data.materials.append(g)


def camera(center, ortho):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = ortho
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = Vector(center) + Vector((0, -20, 0)); cam.rotation_euler = (math.radians(90), 0, 0)


# 1) Lineup
reset(); setup(1920, 640)
spacing = 1.0
xs = [i * spacing for i in range(len(chars) + 1)]
mid = (xs[0] + xs[-1]) / 2
place(r15, xs[0] - mid, 'happy')
for x, c in zip(xs[1:], chars):
    place(c, x - mid, 'happy')
camera((0, 0, 1.0), max(len(xs) * spacing + 0.4, 3.0))
bpy.context.scene.render.filepath = out_png
bpy.ops.render.render(write_still=True)

# 2) R15 expressions, head close-ups side by side
reset(); setup(1920, 360)
for i, k in enumerate(['neutral'] + EXPR):
    place(r15, (i - 2.5) * 1.0, k)
camera((0, 0, 1.52), 6.4)
bpy.context.scene.render.filepath = out_png.replace('.png', '_faces.png')
bpy.ops.render.render(write_still=True)
