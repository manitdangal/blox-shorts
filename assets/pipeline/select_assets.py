"""Pick humanoid characters + a town starter set from the cloned catalogs -> _pipeline/download_list.json"""
import json, re, glob, os, sys
R = sys.argv[1]  # repos dir
out = []
# --- Polyfork: rigged characters + town kit pieces
pf = json.load(open(f'{R}/polyfork-catalog/catalog.json', encoding='utf-8'))
for a in pf['assets']:
    if a['type'] == 'character':
        out.append(dict(kind='character', source='polyfork', id=a['id'], name=a['title'], url=a['glb'], dest=f"characters/_source/polyfork/{a['id']}.glb", page=a['page'], license='Polyfork free licence (mesh CC BY 4.0)'))
TOWN = {
 'houses':      r'\b(house|cottage|home|bungalow|townhouse|cabin|shop|bakery|store|inn|tavern|cafe|church|chapel)\b',
 'trees':       r'\b(tree|oak|pine|birch|maple|willow|palm|bush|shrub|hedge)\b',
 'streetlamps': r'\b(street ?lamp|street ?light|lamp ?post|lamppost|lantern post|light pole|streetlight)\b',
 'paths':       r'\b(cobble|cobblestone|path|paving|road|sidewalk|pavement|street tile|crosswalk|curb)\b',
 'crates':      r'\b(crate|barrel|box|pallet)\b',
 'benches':     r'\b(bench|park seat)\b',
 'street_props':r'\b(mailbox|fence|well|fountain|signpost|street sign|trash ?can|bin|hydrant|planter|flower ?bed|bus stop|bollard)\b',
}
TOWN_KITS = {'medieval-village','frontier-town','neighborhood-pathways','sky-town','nature-forest','new-york-city','christmas-village','storybook-sandbox','mediterranean-island','cozy-farm','coast-and-boardwalk','little-tokyo','roadside-americana','halloween-night'}
CAP = {'houses':40,'trees':30,'streetlamps':20,'paths':30,'crates':20,'benches':15,'street_props':30}
cnt = {k:0 for k in TOWN}
for a in pf['assets']:
    if a['type'] not in ('building','prop','terrain'): continue
    kit = a.get('kit') or ''
    in_town_kit = any(kit.startswith(k) for k in TOWN_KITS)
    t = a['title'].lower()
    for cat, rx in TOWN.items():
        if re.search(rx, t) and cnt[cat] < CAP[cat] and (in_town_kit or cat in ('benches','streetlamps','crates')):
            cnt[cat] += 1
            out.append(dict(kind='town', category=cat, source='polyfork', id=a['id'], name=a['title'], url=a['glb'], dest=f"town/{cat}/{a['id']}.glb", page=a['page'], kit=kit, license='Polyfork free licence (mesh CC BY 4.0)'))
            break
# --- mint.gg: humanoid characters (static meshes) + stylized/low-poly buildings, trees, street props
mint = json.load(open(f'{R}/free-3d-models/catalog.json', encoding='utf-8'))
NOT_HUMANOID = re.compile(r'dragon|slime|robot-dog|robot-cat|spider|drone|robot-arm|hand|head|bust|mech|sea-monster|rover|sidewalk-delivery|centaur|mermaid|mushroom|tentacle')
for x in mint:
    if x['category'] == 'characters' and not NOT_HUMANOID.search(x['slug']):
        out.append(dict(kind='character', source='mint', id=x['slug'], name=x['name'], url=x['glbUrl'], dest=f"characters/_source/mint/{x['slug']}.glb", page=x['url'], style=x['style'], license='CC0'))
    elif x['style'] in ('stylized','low-poly') and x['category'] in ('buildings','trees','street-props'):
        cat = {'buildings':'houses','trees':'trees','street-props':'street_props'}[x['category']]
        out.append(dict(kind='town', category=cat, source='mint', id=x['slug'], name=x['name'], url=x['glbUrl'], dest=f"town/{cat}/mint-{x['slug']}.glb", page=x['url'], license='CC0'))
# --- ToxSam / Polygonal Mind (CC0): town-relevant park + medieval fair pieces
for f in ['pm-momuspark','pm-medieval-fair']:
    for a in json.load(open(f'{R}/open-source-3D-assets/data/assets/{f}.json', encoding='utf-8')):
        n = a['name'].lower()
        cat = ('benches' if 'bench' in n else 'paths' if ('path' in n or 'step' in n) else 'trees' if ('bush' in n or 'tree' in n) else
               'crates' if ('barrel' in n or 'crate' in n) else 'streetlamps' if 'lamp' in n else 'street_props' if any(k in n for k in ('fence','sign','cart','booth','log','rock','flower','mushroom')) else None)
        if cat:
            out.append(dict(kind='town', category=cat, source='toxsam-polygonal-mind', id=a['id'], name=a['name'], url=a['model_file_url'], dest=f"town/{cat}/pm-{a['id']}.glb", page=a['model_file_url'], license='CC0'))
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'download_list.json'), 'w'), indent=1)
import collections
print(len(out), collections.Counter((o['kind'], o.get('category',''), o['source']) for o in out))
