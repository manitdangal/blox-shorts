"""Merge download list + Blender results into TARGET_DIR/manifest.json and print a summary table.

python -I build_manifest.py TARGET_DIR
"""
import json, os, sys, collections, datetime

T = sys.argv[1]
P = os.path.join(T, '_pipeline')


def rows(name, tag):
    out = {}
    for line in open(os.path.join(P, name), encoding='utf-8'):
        if line.startswith('@@' + tag + ' '):
            r = json.loads(line.split(' ', 1)[1]); out[r['id']] = r
    return out


def rel(p):
    return os.path.relpath(os.path.join(T, p) if not os.path.isabs(p) else p, T).replace('\\', '/')


def ok(p):
    p = os.path.join(T, p)
    return os.path.isfile(p) and os.path.getsize(p) > 0


dl = {(x['source'], x['id']): x for x in json.load(open(os.path.join(P, 'download_list.json')))}
pf_done, verify = rows('polyfork_results.txt', 'DONE'), rows('verify_results.txt', 'CHECK')
mint, town = rows('mint_results.txt', 'DONE'), rows('town_results.txt', 'DONE')

characters, town_assets, problems = [], [], []

# R15 base rig
v = verify['roblox_rig_base']
characters.append(dict(
    id='roblox_rig_base', name='Roblox-style blocky R15 base', type='rigged', source='built here (_pipeline/build_r15.py)', license='yours',
    glb='characters/roblox_rig_base.glb', fbx='characters/roblox_rig_base.fbx', roblox_fbx='characters/roblox_fbx/roblox_rig_base.fbx',
    blend='characters/roblox_rig_base.blend', bones=v['bones'], head_bone='Head',
    neck_bone=None, neck_note='R15 has no Neck bone: the neck pivot is the Head bone root (Roblox Neck Motor6D). Adding one would break the R15 hierarchy.',
    shape_keys=v['shape_keys'], materials=['Skin', 'Shirt', 'Pants', 'Hair', 'Shoes', 'Face'], animations=[],
    bbox_m=v['bbox_m'], height_m=v['bbox_m'][2]))

# Polyfork rigged characters
for cid, d in sorted(pf_done.items()):
    v = verify.get(cid, {}); src = dl[('polyfork', cid)]
    rec = dict(id=cid, name=src['name'], type='rigged', source='polyfork', page=src['page'], license=src['license'],
               glb=rel(d['glb']), roblox_fbx=rel(d['fbx']), source_glb=rel(src['dest']),
               bones=v.get('bones', d['bones']), head_bone='Head' if v.get('has_head') else None,
               neck_bone='Neck' if v.get('has_neck') else None, shape_keys=v.get('shape_keys', []),
               materials=v.get('materials', []), missing_material_slots=v.get('missing_mats', []),
               animations=v.get('actions', []), rigid_attachments=v.get('rigid_attachments', []),
               bbox_m=v.get('bbox_m', d['bbox_m']), height_m=(v.get('bbox_m') or d['bbox_m'])[2])
    if not v or v.get('missing_keys') or not v.get('has_head') or not v.get('has_neck') or v.get('loose_meshes') or v.get('unweighted_verts'):
        problems.append(('broken rig', cid))
    characters.append(rec)

# mint static characters
for cid, d in sorted(mint.items()):
    src = dl[('mint', cid)]
    characters.append(dict(id=cid, name=src['name'], type='static_unrigged', source='mint.gg free-3d-models', page=src['page'],
                           license='CC0', style=src.get('style'), glb=rel(d['glb']), roblox_fbx=rel(d['fbx']), source_glb=rel(src['dest']),
                           bones=[], head_bone=None, neck_bone=None, shape_keys=[], materials=d['materials'], animations=[],
                           bbox_m=d['bbox_m'], height_m=d['bbox_m'][2],
                           note='Static mesh (no skeleton/face) - needs auto-rigging before animation. Source scaled every model to the same height, so children/babies are 1.70 m too.'))

# Town
for aid, d in sorted(town.items()):
    glb = rel(d['glb'])
    src = next(x for x in dl.values() if x['kind'] == 'town' and rel(x['dest']) == glb)
    town_assets.append(dict(id=aid, name=src['name'], category=src['category'], source=src['source'], kit=src.get('kit'),
                            page=src['page'], license=src['license'], glb=glb, roblox_fbx=rel(d['fbx']),
                            bbox_m=d['bbox_m'], min_z=d['min_z'], triangles=d['tris'], materials=d['materials'],
                            bones=d['bones'], shape_keys=d['shape_keys']))

# file existence check on every path
for rec in characters + town_assets:
    for k in ('glb', 'fbx', 'roblox_fbx', 'blend'):
        if rec.get(k) and not ok(rec[k]):
            problems.append(('missing file', rec[k]))

repos = {}
for base in ('repos', 'skills'):
    if not os.path.isdir(os.path.join(T, base)): continue
    for r in sorted(os.listdir(os.path.join(T, base))):
        head = open(os.path.join(T, base, r, '.git', 'HEAD')).read().strip()
        repos[f'{base}/{r}'] = head
manifest = dict(
    generated=datetime.datetime.now().isoformat(timespec='seconds'), engine_mode='Both', units='1 unit = 1 metre, Z-up in Blender / Y-up in glTF',
    counts=dict(characters_rigged=sum(c['type'] == 'rigged' for c in characters),
                characters_static=sum(c['type'] == 'static_unrigged' for c in characters),
                town=len(town_assets), town_by_category=dict(collections.Counter(t['category'] for t in town_assets))),
    expression_shape_keys=['happy', 'sad', 'shocked', 'angry', 'blink'], repos=repos,
    problems=[list(p) for p in problems], characters=characters, town=town_assets)
json.dump(manifest, open(os.path.join(T, 'manifest.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

print(json.dumps(manifest['counts'], indent=1)); print('problems:', problems)
rig = [c for c in characters if c['type'] == 'rigged']
print('rigged with Head+Neck:', sum(bool(c['head_bone'] and c['neck_bone']) for c in rig), '/', len(rig))
print('rigged with all 5 shape keys:', sum(set(manifest['expression_shape_keys']) <= set(c['shape_keys']) for c in rig), '/', len(rig))
print('missing slots:', collections.Counter(s for c in rig for s in c.get('missing_material_slots', [])))
print('animations:', collections.Counter(tuple(c['animations']) for c in rig).most_common(4))
