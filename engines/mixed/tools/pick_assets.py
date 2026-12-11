"""Copy models from the asset library (or any .glb) into a film's assets/ folder, for the mixed engine.

    python pick_assets.py <film folder> --library <library folder> id1 id2 ...      copy these library ids
    python pick_assets.py <film folder> --library <library folder> --find bakery    list matching ids (copies nothing)
    python pick_assets.py <film folder> --file my_model.glb [--name shop]           add your own .glb (e.g. exported from Blender)

Writes <film>/assets/<id>.glb and <film>/assets/index.json (type, size in metres, animations, face shape keys, licence),
which src/assets.js reads. Library = the folder made by assets/build_library.py (it has manifest.json).
"""
import argparse, json, os, shutil, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('film'); ap.add_argument('ids', nargs='*')
    ap.add_argument('--library'); ap.add_argument('--find'); ap.add_argument('--category')
    ap.add_argument('--file'); ap.add_argument('--name')
    a = ap.parse_intermixed_args()
    out = os.path.join(a.film, 'assets'); os.makedirs(out, exist_ok=True)
    idx_path = os.path.join(out, 'index.json')
    idx = json.load(open(idx_path, encoding='utf8')) if os.path.exists(idx_path) else {}

    if a.file:
        name = a.name or os.path.splitext(os.path.basename(a.file))[0]
        shutil.copyfile(a.file, os.path.join(out, name + '.glb'))
        idx[name] = dict(type='own', file=name + '.glb', license='yours')
        json.dump(idx, open(idx_path, 'w', encoding='utf8'), indent=1)
        print('added', name); return

    if not a.library: sys.exit('--library <folder with manifest.json> is needed')
    man = json.load(open(os.path.join(a.library, 'manifest.json'), encoding='utf8'))
    items = {x['id']: dict(x, group='character') for x in man['characters']}
    items.update({x['id']: dict(x, group='town') for x in man['town']})

    if a.find or (a.category and not a.ids):
        q = (a.find or '').lower()
        for x in items.values():
            if q in (x['id'] + ' ' + x.get('name', '')).lower() and (not a.category or a.category in (x.get('category'), x.get('type'))):
                size = x.get('bbox_m') or x.get('bbox') or ''
                print(f"{x['id']:<48} {x.get('category') or x.get('type'):<12} {size}")
        return

    for i in a.ids:
        x = items.get(i)
        if not x: print('not in the library:', i); continue
        shutil.copyfile(os.path.join(a.library, x['glb']), os.path.join(out, i + '.glb'))
        idx[i] = dict(type=x.get('type') or 'static', category=x.get('category') or x['group'], file=i + '.glb',
                      size_m=x.get('bbox_m'), animations=x.get('actions', []), face_keys=x.get('shape_keys', []),
                      source=x.get('source'), page=x.get('page'), license=x.get('license'))
        print('added', i)
    json.dump(idx, open(idx_path, 'w', encoding='utf8'), indent=1)


if __name__ == '__main__':
    main()
