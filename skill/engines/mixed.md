# Engine: Mixed (three.js + real 3D models)

The three.js engine (read `threejs.md` first) plus models loaded from `.glb` files: the **asset library** (built by
`{{ROOT}}/assets/build_library.py` into `{{LIBRARY}}`) and models you make in **Blender**. Start from
`{{ROOT}}/engines/mixed/template`: same as three.js, plus `src/assets.js` and a demo that uses library houses, trees and a rigged student.

## Get the models into the film
- Find: `{{ROOT}}/.venv-tools/Scripts/python {{ROOT}}/engines/mixed/tools/pick_assets.py <film> --library {{LIBRARY}} --find bakery`
  (or `--category houses|trees|streetlamps|paths|crates|benches|street_props|rigged`).
- Copy: `... pick_assets.py <film> --library {{LIBRARY}} <id> <id> ...` -> `<film>/assets/<id>.glb` + `assets/index.json`.
- From Blender (a prop, building or character built with the blender-* skills or the Blox kit):
  `blender -b model.blend --python {{ROOT}}/engines/mixed/tools/blender_to_glb.py -- out.glb [collection]`, then
  `pick_assets.py <film> --file out.glb --name shop`. Rigged models keep their actions and shape keys.
- No library on this PC? `setup.ps1 -Engine mixed` builds it (~2 GB, 30-60 min). The template's demo models work without it.

## Use them in film.js
```js
import { loadAssets, place, actor } from './assets.js';
await loadAssets(['mint-cartoon-shop-building', 'mint-cartoon-oak-tree', 'student-in-a-hoodie-7c8223']);   // before READY
place(set, 'mint-cartoon-shop-building', { x: 3, z: -18, ry: 0, h: 4.5 });   // h = height in metres (1 m = 2.94 kit units)
const student = actor(scene, 'student-in-a-hoodie-7c8223', 1.6 / 1.7); PROPS.push(student.root);   // hidden unless set
// in a shot: anim 'Idle' | 'Walk' | 'Run' (or a Blender action name); face keys happy sad shocked angry blink (0..1)
student.set({ x, z, ry, anim: 'Walk', t, speed: 1, face: { shocked: 1 } });
```
- Library sizes vary a lot (a mint house is 1.9 m in the file): always pass `h` for buildings and trees.
- Mix them well: kit characters (`mk`) for the main cast (drawn faces act best), library people for crowds and extras,
  library buildings and props for real places, kit `tb`/`box` for floors, walls and story objects.
- Don't commit library models to a public repo except CC0 ones; credit Polyfork models (CC BY 4.0) when sharing files.
- Check with `node render.js sheet` like any three.js film; a missing model throws `asset "x" was not loaded`.
