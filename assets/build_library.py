"""Build the 3D asset library for the mixed engine (and for Blender or Roblox Studio): about 2 GB, 30-60 minutes.

    python build_library.py <library folder> [--blender path\\to\\blender.exe] [--limit N]

Downloads free character and town models from public catalogs, then Blender (headless) cleans every one:
  characters/rigged/*.glb    ~200 rigged humanoids (Polyfork): Idle/Walk/Run + face shape keys happy sad shocked angry blink
  characters/static/*.glb    ~200 unrigged characters (mint.gg, CC0), 1.70 m tall
  characters/roblox_rig_base blocky R15 rig built here, with the same 5 face shape keys
  town/<category>/*.glb      ~270 houses, trees, street lamps, paths, crates, benches, street props
  */roblox_fbx/              FBX copies for the Roblox Studio importer
  manifest.json              every model: file, size, bones, animations, shape keys, source page, licence
--limit N takes only N models per group (a quick test). Running it again skips what is already done.
Licences: mint.gg and Polygonal Mind models are CC0. Polyfork models are free to use in videos; if you share the model
files themselves, credit Polyfork (CC BY 4.0). Don't commit the library to a public repo.
"""
import argparse, concurrent.futures as cf, glob, json, os, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPOS = {'polyfork-catalog': 'https://github.com/lucas-martinic/polyfork-catalog',
         'free-3d-models': 'https://github.com/mintdotgg/free-3d-models',
         'open-source-3D-assets': 'https://github.com/ToxSam/open-source-3D-assets'}


def say(m): print(f'\n== {m}', flush=True)


def find_blender(arg):
    if arg: return arg
    if os.environ.get('BLENDER'): return os.environ['BLENDER']
    hits = sorted(glob.glob(r'C:\Program Files\Blender Foundation\*\blender.exe'), reverse=True)
    if hits: return hits[0]
    for p in (shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender'):
        if p and os.path.exists(p): return p
    sys.exit('Blender not found: pass --blender <path> or set BLENDER')


def blender(B, script, args, log, batch=None):
    """run a pipeline script in headless Blender; files go in batches so one bad model can't stop everything"""
    files = batch or [None]
    step = 15 if batch else 1
    with open(log, 'a', encoding='utf8') as out:
        for i in range(0, len(files), step):
            part = [f for f in files[i:i + step] if f]
            r = subprocess.run([B, '-b', '--factory-startup', '--python', os.path.join(LIB_P, script), '--', *args, *part],
                               capture_output=True, text=True, encoding='utf8', errors='replace')
            out.writelines(l + '\n' for l in r.stdout.splitlines() if l.startswith('@@'))
            done = sum(l.startswith('@@DONE') or l.startswith('@@CHECK') for l in r.stdout.splitlines())
            print(f'   {script}: {min(i + step, len(files))}/{len(files)} ({done} ok in this batch)', flush=True)


def get(item):
    dest = os.path.join(LIB, item['dest'])
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        req = urllib.request.Request(item['url'], headers={'User-Agent': 'blox-shorts-asset-builder'})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest + '.part', 'wb') as f: shutil.copyfileobj(r, f)
        os.replace(dest + '.part', dest); return True
    except Exception as e:
        print('   download failed:', item['id'], e); return False


def main():
    global LIB, LIB_P
    ap = argparse.ArgumentParser(); ap.add_argument('library'); ap.add_argument('--blender'); ap.add_argument('--limit', type=int)
    a = ap.parse_args()
    LIB = os.path.abspath(a.library); LIB_P = os.path.join(LIB, '_pipeline'); B = find_blender(a.blender)
    os.makedirs(LIB_P, exist_ok=True)
    for f in glob.glob(os.path.join(HERE, 'pipeline', '*.py')): shutil.copy(f, LIB_P)
    print('library:', LIB, '| blender:', B)

    say('1/6 Catalogs')
    for name, url in REPOS.items():
        d = os.path.join(LIB, 'repos', name)
        if not os.path.isdir(d): subprocess.run(['git', 'clone', '--depth', '1', url, d], check=True)
        else: print('   have', name)

    say('2/6 Choose models')
    subprocess.run([sys.executable, os.path.join(LIB_P, 'select_assets.py'), os.path.join(LIB, 'repos')], check=True)
    items = json.load(open(os.path.join(LIB_P, 'download_list.json'), encoding='utf8'))
    if a.limit:   # quick test: N per (kind, category, source)
        seen, keep = {}, []
        for x in items:
            k = (x['kind'], x.get('category'), x['source']); seen[k] = seen.get(k, 0) + 1
            if seen[k] <= a.limit: keep.append(x)
        items = keep; json.dump(items, open(os.path.join(LIB_P, 'download_list.json'), 'w'), indent=1)
    print(f'   {len(items)} models')

    say('3/6 Download')
    with cf.ThreadPoolExecutor(8) as ex: ok = list(ex.map(get, items))
    items = [x for x, o in zip(items, ok) if o]
    print(f'   {len(items)} downloaded')
    rel = lambda x: os.path.join(LIB, x['dest'])
    pf = [rel(x) for x in items if x['kind'] == 'character' and x['source'] == 'polyfork']
    mint = [rel(x) for x in items if x['kind'] == 'character' and x['source'] == 'mint']
    town = [x for x in items if x['kind'] == 'town']

    for n in ('polyfork_results.txt', 'mint_results.txt', 'town_results.txt', 'verify_results.txt'):
        open(os.path.join(LIB_P, n), 'w').close()   # results are rebuilt every run
    C = os.path.join(LIB, 'characters')
    for d in ('rigged', 'roblox_fbx', 'static', os.path.join('roblox_fbx', 'static')): os.makedirs(os.path.join(C, d), exist_ok=True)

    say('4/6 Rigged characters (Blender: scale, material slots, face shape keys) + the R15 base rig')
    blender(B, 'build_r15.py', [C], os.path.join(LIB_P, 'r15.txt'))
    blender(B, 'normalize_polyfork.py', ['process', C, '1.0'], os.path.join(LIB_P, 'polyfork_results.txt'), pf)

    say('5/6 Static characters and town models')
    blender(B, 'process_static.py', ['character', os.path.join(C, 'static'), os.path.join(C, 'roblox_fbx', 'static')],
            os.path.join(LIB_P, 'mint_results.txt'), mint)
    for cat in sorted({x['category'] for x in town}):
        blender(B, 'process_static.py', ['town', '-', os.path.join(LIB, 'town', 'roblox_fbx', cat)],
                os.path.join(LIB_P, 'town_results.txt'), [rel(x) for x in town if x['category'] == cat])

    say('6/6 Check every rigged model, write manifest.json')
    rig = [os.path.join(C, 'roblox_rig_base.glb')] + sorted(glob.glob(os.path.join(C, 'rigged', '*.glb')))
    blender(B, 'verify_rigged.py', [], os.path.join(LIB_P, 'verify_results.txt'), rig)
    subprocess.run([sys.executable, os.path.join(LIB_P, 'build_manifest.py'), LIB], check=True)
    print(f'\nDone: {LIB}\\manifest.json')


if __name__ == '__main__':
    main()
