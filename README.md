# Blox Shorts

Make narrated vertical shorts (9:16, 1080x1920) with blocky Roblox-style 3D characters - like the
**"In this town, ..."** stories - by telling Claude Code your idea. No keyframing, no modelling:
Claude writes the film as code, renders it, and adds voice, word-by-word captions, music and sound.

**Three engines, one skill.** Before each video Claude asks which one to use and recommends one for your story:

| Engine | Best for | Speed |
|---|---|---|
| **Blender** (Blox Studio kit) | the best light, rain, storms, night; a fixed recurring cast | 30 s short ≈ 5-10 min render |
| **three.js** | fast comedy and dialogue: drawn faces, tears, blush, emoji, speech bubbles; live preview | 30 s ≈ 2-4 min |
| **Mixed** | real places and props: three.js + a free library of 270 town models and 200 rigged people, plus anything you export from Blender | like three.js |

![Blender engine: stills from "The Umbrella"](docs/img/umbrella_stills.jpg)

## Setup (new PC, from zero)

**You need:** Windows 10/11 (macOS/Linux works too), 5-10 GB free space, and [Claude Code](https://claude.com/claude-code).
An NVIDIA GPU renders Blender fastest; any GPU works.

### Easiest: let Claude Code do it

Open Claude Code in any folder and paste:

```text
Clone https://github.com/manitdangal/blox-shorts-blender, run its setup.ps1 with -Engine all -Test, and tell me when the test videos are ready.
```

### By hand (Windows)

```powershell
git clone https://github.com/manitdangal/blox-shorts-blender
cd blox-shorts-blender
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -Test
```

It asks which engines you want (all, blender, threejs, mixed), installs what's missing with `winget`
(Git, ffmpeg, uv, Node.js, Blender), sets everything up, installs the `/blox-shorts` skill and renders a test video per engine.
Mixed builds the 3D asset library (about 2 GB, 30-60 minutes); add `-SkipLibrary` to try mixed with its demo models first.
Details and fixes: [SETUP.md](SETUP.md). **macOS / Linux:** `bash setup.sh all --test`.

## Make a video

In Claude Code:

```text
/blox-shorts In this town, your shadow only follows you if you told the truth today.
```

Claude asks which engine, writes the script, builds the places and shots, shows you a **stills sheet** (one picture per shot)
to check, then renders the mp4. Got your own voice-over? Give Claude the file: every cut and caption follows your words.

## What's in here

| Folder | What it is |
|---|---|
| `skill/` | The Claude Code skill: picks the engine, then `engines/blender.md`, `threejs.md` or `mixed.md` |
| `engines/threejs/` | Film template (engine + demo), `render.js` (parallel renderer, stills sheet), `tools/make_timing.py` (voice → captions + mouth movement + mix) |
| `engines/mixed/` | Template that loads `.glb` models, `tools/pick_assets.py` (library → film), `tools/blender_to_glb.py` (Blender → film) |
| `assets/` | `build_library.py`: downloads and cleans the free 3D asset library with headless Blender |
| `patches/`, `kit-extras/` | Additions to the Blox Studio kit: cast, hair, outfits, dances, `blackout`, `dive` camera, logo switch, example films |
| `docs/HOW-I-ANIMATE.md` | How the animation works, explained simply |
| `prompts/` | Copy-paste prompts |

![cast](kit-extras/cast/cast_showcase.jpg)

## Credits and licence

- Blender engine built on **[Blox Studio](https://github.com/BetaVersionHQ/beta-version-blox-studio)** by Beta Version (MIT). Setup downloads it
  from there; this repo only adds a patch, a cast, examples and a skill. The Beta Version name and logo are their trademarks and are switched off here.
- three.js engine: [three.js](https://threejs.org) (MIT). Voice timing: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT). Voice: [Kokoro](https://github.com/hexgrad/kokoro) (Apache 2.0).
- Asset library, downloaded by `assets/build_library.py` from the creators: [mint.gg](https://github.com/mintdotgg/free-3d-models) and
  [Polygonal Mind](https://github.com/ToxSam/open-source-3D-assets) (CC0), [Polyfork](https://polyfork.dev) (free to use; credit Polyfork, CC BY 4.0, when sharing the files).
  The mixed demo includes five of these models, see `engines/mixed/template/assets/CREDITS.md`.
- Not affiliated with or endorsed by Roblox Corporation; the characters are original blocky figures.
- This repo: MIT, see [LICENSE](LICENSE). Use music you made or have the rights to.
