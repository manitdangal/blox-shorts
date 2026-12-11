# Engine: three.js

A film is a folder made from `{{ROOT}}/engines/threejs/template`. The page draws second `t` with `window.renderOut(t)`,
a **pure function of t** (no state carried between frames: the renderer draws chunks in parallel).

## Start a film
1. Copy the template (not `node_modules`) to a new folder, e.g. `{{ROOT}}/films/<name>`, then `npm install` there.
2. Voice: `{{ROOT}}/.venv-tools/Scripts/python {{ROOT}}/engines/threejs/tools/make_timing.py <film> <voice file> [--script script.txt] [--music music.mp3] [--speed 1.1]`
   -> `src/timing.js` (DUR, WORDS, CAPS word captions, ENV mouth openness per 1/30 s) and `audio/mix.wav` (voice + ducked music).
   In `--script`, write a word in CAPITALS to make it a big highlighted caption word.
   No voice yet? Make one with the Blender kit's Kokoro, or ask the user for their recording.
3. Rewrite the **STORY** part of `src/film.js` (everything below the `STORY` line, above `frame (keep)`). Keep the engine part on top.

## What you write in the STORY part
- **Cast**: `mk({ skin, shirt, sleeve ('skin' = bare arms), jacket, trim, kurta, band, cuff, sash, pants, shoes, hair: 'short'|'bun', hairCol, topi, mustache, shawl, lash: 1, iris })`.
  A character is 5 units tall, faces +z. Keep the same looks for recurring people across films.
- **Pose + face each frame**: `c.set({ x, z, ry, by, tp (lean), hp/hy/hr (head), aL/aR: [raise, out], lL/lR (legs), ...walk(t) }, { m: 'smile'|'grin'|'o'|'sad'|'cry'|'flat'|'smirk'|'soft', mo: talk(t), eo: blinkT(t), b (brows), wide, tear, tt: t, blush, pale, lx/ly (look) })`.
  `mo: talk(t)` moves the mouth with the voice. Hold props with `held(prop, char, 'R', offset, rot)` patterns from the kit.
- **Sets**: `addSet('name')`, then `K.ground`, `K.hills`, `K.house(set, x, z, ry, { c: wall, roof })`, `K.tree`, `K.lamp`, `K.bench`,
  textured boxes `tb(w, h, d, tm('cobble'|'plaster'|'brick'|'tile'|'wood'|'stone'|'grass'|'cloth'|'leaf', colour), x, y, z, set)`,
  `box`, `cyl`, `ball`, `plane`. Anything the script names: build it from boxes, cylinders and balls (3-12 chunky parts).
- **Shots**: `[t0, t1, 'set', (l, u, t) => { light(look, target, extent, { exp, bloom }); ...set poses...; lk(cameraPos, lookAt, fov); }, 'name']`.
  Looks: `morn day warm gray cold dusk room hosp`. Camera moves: interpolate `lk(v3(a, b, eo(u)), ...)`; `shake = .2` for hits.
  Easing: `ss(a, b, x)` smooth step, `eo` ease-out, `eio` ease-in-out, `cl` clamp, `mix`.
- **2D on top** (drawn on the canvas, part of the frame): `emo('😳', x, y, size, alpha)`, `bubble(text, x, y, u)`, `flash(u)`,
  `vig(a)`, `tint(c)`, `ring(...)`, `drift(...)` petals; captions are drawn automatically from `CAPS`.
- Story times: use `WORDS` / `CAPS` from `timing.js` so cuts land on words.

## Check, preview, render
- Stills sheet: `node render.js sheet` -> `sheet.jpg` (one frame from the middle of every shot). Look at it, fix, repeat.
- One frame: `node render.js snap 3.5` -> `snaps/3.5.jpg`. Live: `npm run preview`, open `http://localhost:5173/?play`.
- If the user has VideoHub: `hub_live({project: <film>})` for live review with notes instead of the preview server.
- Render: `node render.js 2` (2 browser workers) -> `render/<folder>.mp4` with `audio/mix.wav`. Re-render one 2-second chunk:
  delete `render/chunks/c_NNN.mp4` (or set `ONLY=3,4`) and run again.
- Rules: cut every 1-2.5 s, faces visible, a reaction for every line, nothing hidden behind another person.
