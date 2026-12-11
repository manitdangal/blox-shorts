"""Static (unrigged) models: measure, optionally normalize, export GLB + Roblox FBX (headless Blender 5.3).

blender -b --factory-startup --python process_static.py -- MODE GLB_OUT_DIR FBX_OUT_DIR file1.glb ...
  MODE character -> uniform scale to 1.70 m tall, feet at Z=0, centred on X/Y, transforms applied
  MODE town      -> keep source scale (metres); only measured and converted
Use GLB_OUT_DIR = '-' to leave the GLB where it is (town assets).
"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from blender_common import args, reset, import_glb, world_bbox, emit

TARGET_H = 1.70


def main():
    a = args()
    mode, glb_dir, fbx_dir, files = a[0], a[1], a[2], a[3:]
    for f in files:
        aid = os.path.splitext(os.path.basename(f))[0]
        try:
            reset()
            import_glb(f)
            meshes = [o for o in bpy.data.objects if o.type == 'MESH']
            roots = [o for o in bpy.data.objects if o.parent is None]
            lo, hi = world_bbox(meshes)
            if mode == 'character':
                s = TARGET_H / max(hi.z - lo.z, 1e-6)
                c = (lo + hi) / 2
                for r in roots:
                    r.location = (r.location - c) * s
                    r.location.z += (hi.z - lo.z) * s / 2
                    r.scale = r.scale * s
                bpy.context.view_layer.update()
                bpy.ops.object.select_all(action='SELECT')
                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
                lo, hi = world_bbox(meshes)
            out_glb = f
            if glb_dir != '-':
                out_glb = os.path.join(glb_dir, aid + '.glb')
                bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', export_yup=True)
            os.makedirs(fbx_dir, exist_ok=True)
            out_fbx = os.path.join(fbx_dir, aid + '.fbx')
            bpy.ops.export_scene.fbx(filepath=out_fbx, apply_scale_options='FBX_SCALE_UNITS', global_scale=1.0,
                                     add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE',
                                     path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y')
            arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
            emit('DONE', dict(id=aid, glb=out_glb, fbx=out_fbx, bbox_m=[round(v, 4) for v in (hi - lo)],
                              min_z=round(lo.z, 4), tris=sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons),
                              materials=sorted({s.material.name for o in meshes for s in o.material_slots if s.material}),
                              bones=[b.name for b in arms[0].data.bones] if arms else [],
                              shape_keys=sorted({k.name for o in meshes if o.data.shape_keys for k in o.data.shape_keys.key_blocks[1:]})))
        except Exception as e:
            import traceback; traceback.print_exc()
            emit('FAIL', dict(id=aid, file=f, error=repr(e)))


main()
