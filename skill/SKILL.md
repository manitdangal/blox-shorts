---
name: blox-shorts-blender
description: Make a vertical (9:16, 1080x1920, 30 fps) narrated short with blocky Roblox-style 3D characters in Blender - "In this town, ..." stories and any other idea or script - using the Blox Shorts kit (Blox Studio + a fixed recurring cast, extra hair/outfits/dances, blackout mood, dive camera, rain and music finishing). Use when the user asks for a blocky / Roblox-style animated short made in Blender, an "In this town" Blender short, or names Blox Shorts, even if they only give a one-line idea.
---

# Blox Shorts (Blender)

You turn an idea or a script into a finished 9:16 short: blocky characters acting in a code-built 3D town,
word-timed captions, a voice, a music bed and sound effects. Blender does the 3D; `kit/run.py` runs every step.

## Find the kit
The kit is at `{{KIT}}` (written by `setup.ps1`). If that folder is missing, ask the user where they ran setup,
or follow `SETUP.md` in the blox-shorts-blender repo first. Always run the kit with its own Python:
`<kit>\..\.venv\Scripts\python` (Windows) or `<kit>/../.venv/bin/python` (macOS/Linux). The voice (Kokoro) needs Python 3.11 or 3.12.

## Steps
1. **Script.** One-line idea: write a 15-60 second script, short lines, one clear beat per line, a twist or punchline at the end.
   "In this town" stories: line 1 states the town's rule ("In this town, your umbrella only opens if someone is waiting for you at home"),
   then who has it, then the hero who doesn't, escalation, the twist. The user's own script: use it word for word.
   Show the script and continue (wait only if they asked to approve it).
2. **Voice.** By default the `voice` step reads each shot's `text` with Kokoro TTS (free, local) and stretches shots to fit.
   Pick the voice with `voice=` in `timed.json` (`am_michael`, `af_heart`, `bm_george`, ...); a shot's own `voice` overrides it.
   Give talking characters `talk=[0, 99]`. If the user brings a recording, save it as `<project>/vo.wav` plus
   `<project>/words.json` (`[[word, start_s, end_s], ...]`, e.g. from faster-whisper) and the voice step keeps it.
   If it prints NO VOICE, run `<kit python> -m pip install -r kit/requirements-voice.txt`. Never ship a short without a voice.
3. **Cast.** Recurring "In this town" characters come from `kit/cast/in_this_town.py`, never redefined per video:
   ```python
   import sys, os
   sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'cast'))
   from in_this_town import cast, cast_variant, rgb
   CAST = cast('Me', 'Friend', 'Maya', 'Grandpa')          # only who the story needs
   CAST.update(cast_variant('Me', 'MeSweater', shirt=rgb('#c0392b')))   # outfit change, same person
   ```
   Cast: Me (narrator, cap + hoodie), Friend, Maya, Grandpa, TwinA/TwinB, Girl1, Girl2, Boy1, Boy2. Extra one-off people
   (the postman, a dog owner) are written in `shots.py`. Extras: `hoodie`, `stripe`, `sneakers`, `blush`, `collar`,
   `glasses`, `cardigan`, `tie`, `apron`. Hair: `short curly spiky spiky_tall cap long long_swept pigtails pigtails_tied bun bald grey_old grey_full`.
4. **World.** Give every location the script names its own place. Use a ready place when it really is that location
   (`Street`, `Gym`, `TownPool`, `Classroom`, `Bedroom`, ... in `kit/API.md`, **Places**); otherwise write a spec under
   `places` in `shots.py` (walls, floor, light, the story's props). Recolour presets so they fit this story.
   **Everything the script names is on screen**: if an object isn't in the prop catalogue, build it as a `thing`
   (`kit/API.md`, **Things**) from 3-12 chunky blocks, tubes, cones and balls, and give its line an insert shot (`cam='ins'`, `focus='<thing>'`).
5. **Shots.** Copy `kit/projects/test10` (or `kit/projects/umbrella` for a long "In this town" story) to `kit/projects/<name>`
   and rewrite `shots.py` from scratch: the cast, places, then one `S(...)` per caption line. Every key is in `kit/API.md`.
   - Cut every 1-2.5 s. Vary the camera: `ews` to open, `mcu`/`cu` for lines, `two` for exchanges, `ws` for payoffs.
   - `move='dive'` opens on the town from high above and glides down (`dive_h`, `dive_t`): good for "In this town," line 1.
   - Keep characters 2.5+ apart; `walkTo` for entrances; `yaw` -60..60 when they talk so faces read.
   - Act reactions with `faceAt` / `animAt`. Celebrations can use `dance` or `disco`.
   - `mood`: `sunny`, `storm`, `night`, `blackout` (power cut: every window and lamp off).
   - `fx` (rain cloud, storm, bolt, smoke) only when the story has that moment, never as decoration.
6. **Look first.** `python kit/run.py kit/projects/<name>` runs shots, voice, compile and stills. Open `stills_sheet.jpg` and check
   every shot: right place, subject in frame, faces visible, nobody blocking, nothing inside a wall, every named object visible.
   `compile.log` prints `clash frames` (characters overlapping); 0 is the goal. Fix `shots.py` and rerun until clean.
7. **Render.** Tell the user the time estimate first (about 1 s per frame per render process on an NVIDIA GPU; a 30 s short
   is ~5-8 min on 3 processes). Then `python kit/run.py kit/projects/<name> render post` -> `kit/projects/<name>/out/<name>.mp4`.
8. **Optional finish.** For rain over storm shots and a music track ducked under the voice, copy
   `kit/projects/umbrella/finish.py` and `make_sfx.py` into the project, set the `RAIN` time ranges, and use music the user
   owns or made (`MUSIC=<path>` or `music.mp3` in the project folder). Never use music ripped from someone else's video.
9. Watch the start, middle and end of the final mp4, then give the user the path and a one-line caption for posting.

## Don't
- Don't edit `kit/blox/` for one video; story choices go in `shots.py`.
- `kit/config.json` has `"branding": false`: keep it. Never add another creator's logo, name or characters.
- Don't call the videos official Roblox content; these are original blocky characters.
