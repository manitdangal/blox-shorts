"""Build a clean Roblox-style blocky R15 character (headless Blender 5.3).

blender -b --factory-startup --python build_r15.py -- OUT_DIR
-> OUT_DIR/roblox_rig_base.{blend,glb,fbx}

Proportions: classic 5.2-stud blocky figure, scaled so the character is 1.70 m tall (1 unit = 1 m).
Skeleton: Roblox R15 names/hierarchy  Root > HumanoidRootNode > LowerTorso > UpperTorso > Head / arms; legs from LowerTorso.
Skinning: rigid, each part 100 % on its bone (no weights on Root / HumanoidRootNode).
Materials: Skin, Shirt, Pants, Hair, Shoes (+ Face for the eyes/brows/mouth).
Shape keys on the head: happy, sad, shocked, angry, blink.
"""
import bpy, bmesh, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from blender_common import args, reset

K = 1.70 / 5.2           # metres per stud
OUT = args()[0]

MATS = {  # name: sRGB colour
    'Skin': (245, 205, 48), 'Shirt': (13, 105, 172), 'Pants': (52, 66, 96),
    'Hair': (98, 71, 50), 'Shoes': (38, 38, 42), 'Face': (22, 22, 26),
}

# part: (bone, material, (x0,x1, y0,y1, z0,z1) in studs, bevel)  -- character faces -Y, its left is +X
PARTS = {
    'Head':          ('Head', 'Skin', (-0.6, 0.6, -0.6, 0.6, 4.02, 5.2), 0.12),
    'Hair':          ('Head', 'Hair', (-0.64, 0.64, -0.64, 0.64, 4.98, 5.32), 0.08),
    'HairBack':      ('Head', 'Hair', (-0.64, 0.64, 0.25, 0.64, 4.40, 5.0), 0.06),
    'UpperTorso':    ('UpperTorso', 'Shirt', (-1.0, 1.0, -0.5, 0.5, 2.42, 4.0), 0.06),
    'LowerTorso':    ('LowerTorso', 'Pants', (-1.0, 1.0, -0.5, 0.5, 2.0, 2.4), 0.04),
    'LeftUpperArm':  ('LeftUpperArm', 'Shirt', (1.02, 2.0, -0.5, 0.5, 3.0, 4.0), 0.06),
    'LeftLowerArm':  ('LeftLowerArm', 'Skin', (1.04, 1.98, -0.48, 0.48, 2.22, 3.0), 0.05),
    'LeftHand':      ('LeftHand', 'Skin', (1.08, 1.94, -0.44, 0.44, 1.95, 2.22), 0.05),
    'RightUpperArm': ('RightUpperArm', 'Shirt', (-2.0, -1.02, -0.5, 0.5, 3.0, 4.0), 0.06),
    'RightLowerArm': ('RightLowerArm', 'Skin', (-1.98, -1.04, -0.48, 0.48, 2.22, 3.0), 0.05),
    'RightHand':     ('RightHand', 'Skin', (-1.94, -1.08, -0.44, 0.44, 1.95, 2.22), 0.05),
    'LeftUpperLeg':  ('LeftUpperLeg', 'Pants', (0.02, 1.0, -0.5, 0.5, 1.0, 2.0), 0.05),
    'LeftLowerLeg':  ('LeftLowerLeg', 'Pants', (0.04, 0.98, -0.48, 0.48, 0.25, 1.0), 0.05),
    'LeftFoot':      ('LeftFoot', 'Shoes', (0.02, 1.0, -0.62, 0.5, 0.0, 0.25), 0.05),
    'RightUpperLeg': ('RightUpperLeg', 'Pants', (-1.0, -0.02, -0.5, 0.5, 1.0, 2.0), 0.05),
    'RightLowerLeg': ('RightLowerLeg', 'Pants', (-0.98, -0.04, -0.48, 0.48, 0.25, 1.0), 0.05),
    'RightFoot':     ('RightFoot', 'Shoes', (-1.0, -0.02, -0.62, 0.5, 0.0, 0.25), 0.05),
}
# bone: (parent, head, tail) in studs
BONES = {
    'Root':             (None, (0, 0, 0), (0, 0, 0.6)),
    'HumanoidRootNode': ('Root', (0, 0, 2.0), (0, 0, 2.6)),
    'LowerTorso':       ('HumanoidRootNode', (0, 0, 2.0), (0, 0, 2.4)),
    'UpperTorso':       ('LowerTorso', (0, 0, 2.4), (0, 0, 4.0)),
    'Head':             ('UpperTorso', (0, 0, 4.0), (0, 0, 5.2)),
    'LeftUpperArm':     ('UpperTorso', (1.5, 0, 3.85), (1.5, 0, 3.0)),
    'LeftLowerArm':     ('LeftUpperArm', (1.5, 0, 3.0), (1.5, 0, 2.2)),
    'LeftHand':         ('LeftLowerArm', (1.5, 0, 2.2), (1.5, 0, 1.95)),
    'RightUpperArm':    ('UpperTorso', (-1.5, 0, 3.85), (-1.5, 0, 3.0)),
    'RightLowerArm':    ('RightUpperArm', (-1.5, 0, 3.0), (-1.5, 0, 2.2)),
    'RightHand':        ('RightLowerArm', (-1.5, 0, 2.2), (-1.5, 0, 1.95)),
    'LeftUpperLeg':     ('LowerTorso', (0.5, 0, 2.0), (0.5, 0, 1.0)),
    'LeftLowerLeg':     ('LeftUpperLeg', (0.5, 0, 1.0), (0.5, 0, 0.25)),
    'LeftFoot':         ('LeftLowerLeg', (0.5, 0, 0.25), (0.5, -0.5, 0.1)),
    'RightUpperLeg':    ('LowerTorso', (-0.5, 0, 2.0), (-0.5, 0, 1.0)),
    'RightLowerLeg':    ('RightUpperLeg', (-0.5, 0, 1.0), (-0.5, 0, 0.25)),
    'RightFoot':        ('RightLowerLeg', (-0.5, 0, 0.25), (-0.5, -0.5, 0.1)),
}
FACE_Y = -0.6  # head front plane (studs)
FEATURES = {  # name: (xc, zc, w, h, segments_x)
    'EyeL': (0.22, 4.68, 0.13, 0.24, 1), 'EyeR': (-0.22, 4.68, 0.13, 0.24, 1),
    'BrowL': (0.22, 4.92, 0.26, 0.06, 2), 'BrowR': (-0.22, 4.92, 0.26, 0.06, 2),
    'Mouth': (0.0, 4.38, 0.48, 0.07, 8),
}


def srgb(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


def make_material(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = srgb(rgb)
    bsdf.inputs['Roughness'].default_value = 0.55
    m.diffuse_color = srgb(rgb)
    return m


def box_object(name, bounds, bevel, segments_x=1):
    x0, x1, y0, y1, z0, z1 = [v * K for v in bounds]
    bm = bmesh.new()
    res = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    if segments_x > 1:
        edges_x = [e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) > 1e-6]
        bmesh.ops.subdivide_edges(bm, edges=edges_x, cuts=segments_x - 1, use_grid_fill=True)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bevel * K, segments=2,
                        affect='EDGES', profile=0.5, clamp_overlap=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build():
    reset()
    mats = {n: make_material(n, c) for n, c in MATS.items()}
    # Armature
    arm_d = bpy.data.armatures.new('R15'); arm = bpy.data.objects.new('R15_Rig', arm_d)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for name, (parent, h, t) in BONES.items():
        eb = arm_d.edit_bones.new(name)
        eb.head = Vector(h) * K; eb.tail = Vector(t) * K; eb.roll = 0.0
        if parent:
            eb.parent = arm_d.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    # Body parts
    objs = []
    for pname, (bone, mat, bounds, bev) in PARTS.items():
        ob = box_object(pname, bounds, bev)
        ob.data.materials.append(mats[mat])
        vg = ob.vertex_groups.new(name=bone)
        vg.add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
        objs.append(ob)
    # Face features (thin plates slightly in front of the head plane), tagged with temp groups
    for fname, (xc, zc, w, h, seg) in FEATURES.items():
        ob = box_object(fname, (xc - w / 2, xc + w / 2, FACE_Y - 0.03, FACE_Y + 0.02, zc - h / 2, zc + h / 2), 0.0, seg)
        ob.data.materials.append(mats['Face'])
        ob.vertex_groups.new(name='Head').add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
        ob.vertex_groups.new(name='fx_' + fname).add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
        objs.append(ob)
    # Join into one skinned mesh
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    body = objs[0]
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = body.data.name = 'RobloxCharacter'
    # Material slot order: Skin, Shirt, Pants, Hair, Shoes, Face
    order = ['Skin', 'Shirt', 'Pants', 'Hair', 'Shoes', 'Face']
    idx_by_name = {s.material.name: i for i, s in enumerate(body.material_slots)}
    remap = {idx_by_name[n]: i for i, n in enumerate(order)}
    for p in body.data.polygons:
        p.material_index = remap[p.material_index]
    # reorder slots in place (materials.clear() would reset every face to index 0)
    for i, n in enumerate(order):
        body.material_slots[i].material = mats[n]
    add_shape_keys(body)
    for g in [g for g in body.vertex_groups if g.name.startswith('fx_')]:
        body.vertex_groups.remove(g)
    body.parent = arm
    mod = body.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
    return arm, body


def add_shape_keys(body):
    me = body.data
    groups = {g.name[3:]: g.index for g in body.vertex_groups if g.name.startswith('fx_')}
    members = {n: [v.index for v in me.vertices if any(g.group == gi for g in v.groups)] for n, gi in groups.items()}
    body.shape_key_add(name='Basis', from_mix=False)
    base = [v.co.copy() for v in me.vertices]

    def key(name, fn):
        kb = body.shape_key_add(name=name, from_mix=False)
        for feat, idxs in members.items():
            for i in idxs:
                kb.data[i].co = fn(feat, base[i].copy())

    def S(v):  # studs -> metres
        return v * K

    def scale_about(co, feat, sx=1.0, sz=1.0):
        xc, zc = FEATURES[feat][0] * K, FEATURES[feat][1] * K
        co.x = xc + (co.x - xc) * sx; co.z = zc + (co.z - zc) * sz
        return co

    def brow_tilt(co, feat, s):  # s>0 raises the inner end (sad), s<0 lowers it (angry)
        xc = FEATURES[feat][0] * K
        co.z += s * (xc - co.x) if feat.endswith('L') else s * (co.x - xc)
        return co

    def mouth_curve(co, a, lift=0.0):  # a>0 smile, a<0 frown
        half = FEATURES['Mouth'][2] / 2 * K
        co.z += S(lift) + S(a) * (co.x / half) ** 2
        return co

    def happy(f, co):
        if f == 'Mouth': return mouth_curve(co, 0.12, 0.0)
        if f.startswith('Eye'): return scale_about(co, f, sz=0.7)
        co.z += S(0.05); return co

    def sad(f, co):
        if f == 'Mouth': return mouth_curve(co, -0.10, -0.01)
        if f.startswith('Brow'): co.z += S(0.02); return brow_tilt(co, f, 0.35)
        return scale_about(co, f, sz=0.85)

    def shocked(f, co):
        if f == 'Mouth':
            co = scale_about(co, f, sx=0.45)
            if co.z < FEATURES['Mouth'][1] * K: co.z -= S(0.22)
            return co
        if f.startswith('Eye'): return scale_about(co, f, sx=1.25, sz=1.3)
        co.z += S(0.12); return co

    def angry(f, co):
        if f == 'Mouth': return mouth_curve(scale_about(co, f, sx=0.8), -0.05, -0.02)
        if f.startswith('Brow'): co.z -= S(0.04); return brow_tilt(co, f, -0.45)
        return scale_about(co, f, sz=0.7)

    def blink(f, co):
        if f.startswith('Eye'): return scale_about(co, f, sx=1.15, sz=0.15)
        return co

    for name, fn in [('happy', happy), ('sad', sad), ('shocked', shocked), ('angry', angry), ('blink', blink)]:
        key(name, fn)


def export(arm, body):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'roblox_rig_base.blend'))
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True); body.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'roblox_rig_base.glb'), export_format='GLB',
                              export_skins=True, export_morph=True, export_yup=True, export_apply=False)
    for path in [os.path.join(OUT, 'roblox_rig_base.fbx'), os.path.join(OUT, 'roblox_fbx', 'roblox_rig_base.fbx')]:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.export_scene.fbx(filepath=path, apply_scale_options='FBX_SCALE_UNITS', global_scale=1.0,
                                 add_leaf_bones=False, bake_anim=False, use_mesh_modifiers=False,
                                 mesh_smooth_type='FACE', axis_forward='-Z', axis_up='Y')
    print('@@R15 ' + str(dict(tris=sum(len(p.vertices) - 2 for p in body.data.polygons),
                               height=round(body.dimensions.z, 4), bones=[b.name for b in arm.data.bones],
                               keys=[k.name for k in body.data.shape_keys.key_blocks],
                               mats=[s.material.name for s in body.material_slots])))


arm, body = build()
export(arm, body)
