"""Shared helpers for the headless Blender scripts (Blender 5.3)."""
import bpy, json, sys
from mathutils import Vector


def args():
    """Arguments after `--`."""
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    # The glTF importer adds a bone-shape helper in a hidden collection; drop it.
    helper = bpy.data.collections.get('glTF_not_exported')
    if helper:
        drop = set(helper.objects)
        new = [o for o in new if o not in drop]
        for o in drop:
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(helper)
    return new


def visible_meshes():
    return [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.visible_get()]


def world_bbox(objs):
    """Bounding box of evaluated (deformed) meshes in world space -> (min, max)."""
    dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    found = False
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        for v in me.vertices:
            p = mw @ v.co
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
            found = True
        ev.to_mesh_clear()
    return (lo, hi) if found else (Vector(), Vector())


def emit(tag, obj):
    """Machine-readable line for the batch driver."""
    print(f'@@{tag} ' + json.dumps(obj), flush=True)
