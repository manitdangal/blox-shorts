# Setup, step by step

`setup.ps1` does all of this for you. This page explains each step so you can fix it if something goes wrong.
Steps 2-5 are the **Blender** engine; the **three.js** and **mixed** engines are at the end.

## 1. Tools

| Tool | Why | Check | Install (Windows) |
|---|---|---|---|
| Git | downloads the kit | `git --version` | `winget install Git.Git` |
| ffmpeg | audio and video | `ffmpeg -version` | `winget install Gyan.FFmpeg` |
| uv | gets Python 3.11 for the voice | `uv --version` | `winget install astral-sh.uv` |
| Blender 5.2+ | the 3D and rendering | `C:\Program Files\Blender Foundation\` | `winget install BlenderFoundation.Blender` |
| Node.js 18+ | three.js and mixed engines | `node --version` | `winget install OpenJS.NodeJS.LTS` |
| Claude Code | writes and directs the films | `claude --version` | [claude.com/claude-code](https://claude.com/claude-code) |

After installing with winget, close and reopen the terminal so the new tools are found.

## 2. The kit

`setup.ps1` clones [Blox Studio](https://github.com/BetaVersionHQ/beta-version-blox-studio) into `blox-studio\`,
checks out the exact version this repo was made for, and applies `patches\blox-shorts.patch`
(cast hair styles and outfits, `dance`/`disco`, `blackout`, `dive`, logo switch).

If the patch fails, the kit folder was changed by hand. Delete `blox-studio\` and run setup again.

## 3. Cast and examples

`kit-extras\cast` → `blox-studio\kit\cast` and `kit-extras\projects\*` → `blox-studio\kit\projects\`.

The examples `umbrella`, `wrapped` and `heather` were made with the author's own voice recordings, which are not in this repo.
Run them with the free voice instead (`python kit\run.py kit\projects\umbrella`), or record your own `vo.wav`.
They're mainly there to show how a full 60-second story is written.

## 4. Python and the voice

The voice (Kokoro TTS) needs **Python 3.11 or 3.12**, not 3.13+. Setup makes `blox-studio\.venv` with Python 3.11 through uv
and installs `kit\requirements.txt` and `kit\requirements-voice.txt` (about 2 GB with PyTorch; works on CPU).
Optional: `winget install espeak-ng.espeak-ng` for better pronunciation of names.

Always run the kit with `blox-studio\.venv\Scripts\python`.

## 5. Settings

`blox-studio\kit\config.json`:

```json
{ "blender": "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe", "branding": false }
```

## 6. The skill

Setup copies `skill\` to `%USERPROFILE%\.claude\skills\blox-shorts\` and writes your folder paths into it.
Restart Claude Code, then type `/blox-shorts` and your idea.

## 7. Test

```powershell
cd blox-studio
.venv\Scripts\python kit\run.py kit\projects\test10 all
```

You get `kit\projects\test10\out\test10.mp4` (10 s). It should have sound: if the log says `NO VOICE`, run
`.venv\Scripts\python -m pip install -r kit\requirements-voice.txt` and try again.

## three.js engine

- `npm install` in `engines\threejs\template` (three.js + the browser driver; uses your installed Edge or Chrome to render).
- `.venv-tools\` (Python 3.11) with `faster-whisper` for `tools\make_timing.py` (voice -> captions and mouth movement).
- Test: `cd engines\threejs\template`, `node render.js sheet` (stills) and `node render.js 2` (video, `render\template.mp4`).

## Mixed engine

- Everything from three.js, plus `npm install` in `engines\mixed\template`.
- The asset library: `.venv-tools\Scripts\python assets\build_library.py asset-library` (about 2 GB, 30-60 minutes, needs Blender).
  Interrupted? Run it again: finished downloads are kept. `--limit 2` makes a tiny test library in a few minutes.
- The mixed template's demo models are in the repo, so the demo renders without the library.

## Common problems

| Problem | Fix |
|---|---|
| `running scripts is disabled` | run with `powershell -ExecutionPolicy Bypass -File .\setup.ps1` |
| `NO VOICE` | the voice packages aren't installed in the kit's Python, see step 4 |
| Kokoro won't install | your Python is 3.13+; delete `blox-studio\.venv` and rerun setup (it uses 3.11) |
| Blender not found | set `$env:BLENDER = "C:\path\to\blender.exe"` and rerun setup |
| Render is very slow | no NVIDIA GPU: it works, just takes longer. Make shorter videos while testing |
| `No native Edge, Chrome or Chromium found` | install Chrome or Edge, or set `$env:CHROME` to its .exe |
| three.js frame is black or `asset "x" was not loaded` | run `node render.js sheet` and read the PAGE ERROR line; add the model with `pick_assets.py` |
| Out of memory | each render process needs about 4 GB RAM; close other apps |
