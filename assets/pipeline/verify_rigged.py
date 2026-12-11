"""Round-trip check of exported rigged characters: re-import each GLB and report what really survived.

blender -b --factory-startup --python verify_rigged.py -- file1.glb ...   -> @@CHECK lines
"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from blender_common import args, reset, import_glb, world_bbox, emit

WANT_KEYS = {'happy', 'sad', 'shocked', 'angry', 'blink'}
WANT_MATS = {'Skin', 'Shirt', 'Pants', 'Hair', 'Shoes'}

for f in args():
    cid = os.path.splitext(os.path.basename(f))[0]
    try:
        reset(); import_glb(f)
        arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
        meshes = [o for o in bpy.data.objects if o.type == 'MESH']
        bones = [b.name for b in arms[0].data.bones] if arms else []
        keys = {k.name for o in meshes if o.data.shape_keys for k in o.data.shape_keys.key_blocks[1:]}
        mats = {s.material.name for o in meshes for s in o.material_slots if s.material}
        from mathutils import Matrix
        for arm in arms:  # measure in the rest pose, not the first frame of a clip
            if arm.animation_data: arm.animation_data.action = None
            for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        skinned_meshes = [o for o in meshes if any(m.type == 'ARMATURE' for m in o.modifiers)]
        # meshes without skin are only OK as rigid props hung on an attach-* point (e.g. a seat)
        loose = [o.name for o in meshes if o not in skinned_meshes and not (o.parent and o.parent.name.startswith('attach-'))]
        skinned = not loose
        unweighted = sum(1 for o in skinned_meshes for v in o.data.vertices if not any(g.weight > 0 for g in v.groups))
        lo, hi = world_bbox(meshes)
        fbx = os.path.join(os.path.dirname(os.path.dirname(f)) if 'rigged' in f else os.path.dirname(f), 'roblox_fbx', cid + '.fbx')
        emit('CHECK', dict(id=cid, glb=f, has_head='Head' in bones, has_neck='Neck' in bones, bone_count=len(bones),
                           bones=bones, shape_keys=sorted(keys), missing_keys=sorted(WANT_KEYS - keys),
                           materials=sorted(mats), missing_mats=sorted(WANT_MATS - mats), skinned=skinned, loose_meshes=loose, rigid_attachments=[o.name for o in meshes if o not in skinned_meshes and o.name not in loose],
                           unweighted_verts=unweighted, actions=sorted(a.name for a in bpy.data.actions),
                           bbox_m=[round(v, 4) for v in (hi - lo)], min_z=round(lo.z, 4),
                           fbx=fbx, fbx_exists=os.path.exists(fbx) and os.path.getsize(fbx) > 1000))
    except Exception as e:
        emit('FAIL', dict(id=cid, error=repr(e)))
