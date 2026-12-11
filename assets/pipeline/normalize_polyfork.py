"""Normalize Polyfork rigged characters (headless Blender 5.3).

blender -b --factory-startup --python normalize_polyfork.py -- MODE OUT_ROOT SCALE file1.glb [file2.glb ...]
  MODE  scan     -> only measure rest-pose height, emit @@SCAN
        process  -> scale (1 unit = 1 m, given factor), named material slots,
                    expression shape keys baked from the Face_* joints, export GLB + FBX
        preview  -> process + render a face sheet of every expression to OUT_ROOT/_previews
"""
import bpy, os, sys, math
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(__file__))
from blender_common import args, reset, import_glb, world_bbox, emit

SLOT_BY_MESH = {  # Polyfork mesh object name -> clean material slot
    'Mesh_0': 'Skin', 'attach-hair-mesh': 'Hair', 'attach-top-mesh': 'Shirt',
    'attach-coat-mesh': 'Shirt', 'attach-bottom-mesh': 'Pants', 'attach-feet-mesh': 'Shoes',
}
EXPRESSIONS = ['happy', 'sad', 'shocked', 'angry', 'blink']


def bone_deltas(arm, expr):
    """Armature-space delta matrix per Face_* bone. Offsets scale with eye spacing (u)."""
    B = arm.data.bones
    u = abs(B['Face_EyeL'].head_local.x) or 0.05
    def d(name, off=(0, 0, 0), rot_y=0.0, rot_x=0.0, sx=1.0, sz=1.0, center_x=False):
        p = B[name].head_local.copy()
        if center_x:  # pivot on the face's centre line (mouth halves bend as one mouth)
            p.x = 0.0
        return (Matrix.Translation(Vector(off) * u) @ Matrix.Translation(p)
                @ Matrix.Rotation(math.radians(rot_y), 4, 'Y') @ Matrix.Rotation(math.radians(rot_x), 4, 'X')
                @ Matrix.Diagonal((sx, 1.0, sz, 1.0)) @ Matrix.Translation(-p))
    lid_drop = (B['Face_LidL'].head_local.z - B['Face_EyeL'].head_local.z) / u
    if expr == 'happy':
        return {'Face_MouthL': d('Face_MouthL', (0, 0, 0.04), rot_y=-16, center_x=True), 'Face_MouthR': d('Face_MouthR', (0, 0, 0.04), rot_y=16, center_x=True),
                'Face_BrowL': d('Face_BrowL', (0, 0, 0.10)), 'Face_BrowR': d('Face_BrowR', (0, 0, 0.10)),
                'Face_EyeL': d('Face_EyeL', sz=0.75), 'Face_EyeR': d('Face_EyeR', sz=0.75)}
    if expr == 'sad':
        return {'Face_MouthL': d('Face_MouthL', (0, 0, -0.04), rot_y=14, center_x=True), 'Face_MouthR': d('Face_MouthR', (0, 0, -0.04), rot_y=-14, center_x=True),
                'Face_BrowL': d('Face_BrowL', (0, 0, 0.06), rot_y=20), 'Face_BrowR': d('Face_BrowR', (0, 0, 0.06), rot_y=-20),
                'Face_LidL': d('Face_LidL', (0, 0, -0.35 * lid_drop)), 'Face_LidR': d('Face_LidR', (0, 0, -0.35 * lid_drop))}
    if expr == 'shocked':
        return {'Face_Jaw': d('Face_Jaw', rot_x=6),
                'Face_MouthL': d('Face_MouthL', (0, 0, -0.06), sx=0.6, sz=3.2, center_x=True), 'Face_MouthR': d('Face_MouthR', (0, 0, -0.06), sx=0.6, sz=3.2, center_x=True),
                'Face_EyeL': d('Face_EyeL', sx=1.25, sz=1.3), 'Face_EyeR': d('Face_EyeR', sx=1.25, sz=1.3),
                'Face_BrowL': d('Face_BrowL', (0, 0, 0.25)), 'Face_BrowR': d('Face_BrowR', (0, 0, 0.25)),
                'Face_LidL': d('Face_LidL', (0, 0, 0.20)), 'Face_LidR': d('Face_LidR', (0, 0, 0.20))}
    if expr == 'angry':
        return {'Face_BrowL': d('Face_BrowL', (0, 0, -0.10), rot_y=-24), 'Face_BrowR': d('Face_BrowR', (0, 0, -0.10), rot_y=24),
                'Face_LidL': d('Face_LidL', (0, 0, -0.35 * lid_drop)), 'Face_LidR': d('Face_LidR', (0, 0, -0.35 * lid_drop)),
                'Face_EyeL': d('Face_EyeL', sz=0.7), 'Face_EyeR': d('Face_EyeR', sz=0.7),
                'Face_MouthL': d('Face_MouthL', (0, 0, -0.06), rot_y=8, sx=0.85, center_x=True), 'Face_MouthR': d('Face_MouthR', (0, 0, -0.06), rot_y=-8, sx=0.85, center_x=True)}
    if expr == 'blink':
        return {'Face_EyeL': d('Face_EyeL', sx=1.1, sz=0.22), 'Face_EyeR': d('Face_EyeR', sx=1.1, sz=0.22),
                'Face_LidL': d('Face_LidL', (0, 0, -lid_drop)), 'Face_LidR': d('Face_LidR', (0, 0, -lid_drop))}
    raise ValueError(expr)


def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)


def apply_expression(arm, expr):
    clear_pose(arm)
    deltas = bone_deltas(arm, expr)
    # Parents first (Face_Jaw before the mouth corners that hang from it).
    order = sorted(deltas, key=lambda n: len(arm.data.bones[n].parent_recursive))
    for n in order:
        b = arm.data.bones[n]
        parent_delta = Matrix.Identity(4)
        for anc in b.parent_recursive:
            if anc.name in deltas:
                parent_delta = deltas[anc.name] @ parent_delta
        # pose matrix in armature space = (accumulated deltas) @ rest
        target = deltas[n] @ b.matrix_local
        pb = arm.pose.bones[n]
        pb.matrix = target
        bpy.context.view_layer.update()


def bake_shape_keys(arm, meshes):
    """Bake each expression as a shape key on every mesh weighted to Face_* joints."""
    face_meshes = []
    for o in meshes:
        names = {g.name for g in o.vertex_groups if g.name.startswith('Face_')}
        if names and any(m.type == 'ARMATURE' for m in o.modifiers):
            face_meshes.append(o)
    ad = arm.animation_data
    saved = ad.action if ad else None
    if ad:
        ad.action = None
    for o in face_meshes:
        if not o.data.shape_keys:
            o.shape_key_add(name='Basis', from_mix=False)
    for expr in EXPRESSIONS:
        apply_expression(arm, expr)
        for o in face_meshes:
            mod = next(m for m in o.modifiers if m.type == 'ARMATURE')
            with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
                bpy.ops.object.modifier_apply_as_shapekey(modifier=mod.name, keep_modifier=True)
            o.data.shape_keys.key_blocks[-1].name = expr
    clear_pose(arm)
    if ad:
        ad.action = saved
    return face_meshes


def scale_hierarchy(root, arm, factor):
    """Bake a uniform scale into armature + meshes (scale 1 everywhere), and scale location keys."""
    if abs(factor - 1.0) < 1e-6:
        return
    root.scale = root.scale * factor
    bpy.context.view_layer.update()
    objs = [root] + list(root.children_recursive)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True, properties=False)
    for act in bpy.data.actions:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path.endswith('.location'):
                            for kp in fc.keyframe_points:
                                kp.co.y *= factor; kp.handle_left.y *= factor; kp.handle_right.y *= factor


def clean_materials(meshes):
    mats = {}
    for o in meshes:
        slot_name = SLOT_BY_MESH.get(o.name)
        if slot_name is None:
            slot_name = 'Accessory'
        for s in o.material_slots:
            m = s.material
            if m is None or not m.name.startswith('Material_0'):
                continue  # keep special materials (glass etc.) as they are
            if slot_name not in mats:
                mats[slot_name] = m.copy(); mats[slot_name].name = slot_name
            s.material = mats[slot_name]
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    return sorted({s.material.name for o in meshes for s in o.material_slots if s.material})


def render_face_sheet(arm, meshes, out_png_prefix):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'FLAT'
    sc.display.shading.color_type = 'VERTEX'
    sc.render.resolution_x = sc.render.resolution_y = 320
    head = arm.matrix_world @ arm.data.bones['Head'].head_local
    eye = arm.matrix_world @ arm.data.bones['Face_EyeL'].head_local
    cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = abs(eye.x) * 9
    cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = Vector((0, -2.0, eye.z - abs(eye.x) * 0.6)); cam.rotation_euler = (math.radians(90), 0, 0)
    ad = arm.animation_data
    if ad: ad.action = None
    clear_pose(arm)
    for key in ['neutral'] + EXPRESSIONS:
        for o in meshes:
            if o.data.shape_keys:
                for kb in o.data.shape_keys.key_blocks[1:]:
                    kb.value = 1.0 if kb.name == key else 0.0
        sc.render.filepath = f'{out_png_prefix}_{key}.png'
        bpy.ops.render.render(write_still=True)


def main():
    a = args()
    mode, out_root, factor, files = a[0], a[1], float(a[2]), a[3:]
    for f in files:
        cid = os.path.splitext(os.path.basename(f))[0]
        try:
            reset()
            import_glb(f)
            arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
            root = arm
            while root.parent:
                root = root.parent
            meshes = [o for o in bpy.data.objects if o.type == 'MESH']
            ad = arm.animation_data
            saved = ad.action if ad else None
            if ad: ad.action = None
            clear_pose(arm); bpy.context.view_layer.update()
            lo, hi = world_bbox(meshes)
            if mode == 'scan':
                emit('SCAN', dict(id=cid, height=round(hi.z - lo.z, 4), min_z=round(lo.z, 4)))
                continue
            scale_hierarchy(root, arm, factor)
            bpy.context.view_layer.update()
            lo, hi = world_bbox(meshes)
            if abs(lo.z) > 1e-3:  # feet on the ground
                root.location.z -= lo.z
                bpy.context.view_layer.update()
                lo, hi = world_bbox(meshes)
            mat_names = clean_materials(meshes)
            face_meshes = bake_shape_keys(arm, meshes)
            if ad: ad.action = saved
            # Export
            glb = os.path.join(out_root, 'rigged', cid + '.glb')
            fbx = os.path.join(out_root, 'roblox_fbx', cid + '.fbx')
            bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_skins=True, export_morph=True,
                                      export_animations=True, export_yup=True, export_apply=False)
            bpy.ops.export_scene.fbx(filepath=fbx, apply_scale_options='FBX_SCALE_UNITS', global_scale=1.0,
                                     add_leaf_bones=False, bake_anim=False, use_mesh_modifiers=False,
                                     mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True,
                                     axis_forward='-Z', axis_up='Y')
            keys = sorted({kb.name for o in face_meshes for kb in o.data.shape_keys.key_blocks[1:]})
            emit('DONE', dict(id=cid, glb=glb, fbx=fbx, bones=[b.name for b in arm.data.bones],
                              shape_keys=keys, materials=mat_names, actions=sorted(x.name for x in bpy.data.actions),
                              bbox_m=[round(v, 4) for v in (hi - lo)], height_m=round(hi.z - lo.z, 4)))
            if mode == 'preview':
                os.makedirs(os.path.join(out_root, '_previews'), exist_ok=True)
                render_face_sheet(arm, face_meshes, os.path.join(out_root, '_previews', cid))
        except Exception as e:
            import traceback; traceback.print_exc()
            emit('FAIL', dict(id=cid, error=repr(e)))


main()
