"""Export a Blender model to .glb for the mixed engine (props, buildings, characters you built or sculpted in Blender).

    blender -b my_model.blend --python blender_to_glb.py -- out.glb [collection name]

- Exports the whole scene, or only one collection. Armatures, shape keys and actions are kept, so a rigged character's
  actions play in three.js with actor(...).set({anim: '<action name>'}).
- Apply your modifiers' look first if you use Geometry Nodes: export uses the evaluated mesh (export_apply=True).
- Then add it to a film:  python pick_assets.py <film> --file out.glb --name shop
"""
import bpy, sys, os

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv:
    sys.exit('usage: blender -b file.blend --python blender_to_glb.py -- out.glb [collection]')
out = os.path.abspath(argv[0])
coll = argv[1] if len(argv) > 1 else None

bpy.ops.object.select_all(action='DESELECT')
if coll:
    c = bpy.data.collections.get(coll)
    if not c:
        sys.exit(f'no collection named "{coll}"; collections: {[x.name for x in bpy.data.collections]}')
    for o in c.all_objects:
        o.select_set(True)

os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=bool(coll), export_apply=True,
                          export_skins=True, export_morph=True, export_animations=True, export_yup=True)
print('wrote', out, f'({os.path.getsize(out) // 1024} KB)')
