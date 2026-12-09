# Blox Shorts (Blender)

Make narrated vertical shorts (9:16, 1080x1920) with blocky Roblox-style 3D characters - like the
**"In this town, ..."** stories - by just telling Claude Code your idea. No keyframing, no modelling:
Claude writes the film as code, Blender renders it, and the kit adds voice, word-by-word captions, music and sound.

![stills from "The Umbrella"](docs/img/umbrella_stills.jpg)

> **"In this town, your umbrella only opens if someone at home is waiting for you."**
> Every frame above was made from one Python file: [`kit-extras/projects/umbrella/shots.py`](kit-extras/projects/umbrella/shots.py).

## What's in here

| Folder | What it is |
|---|---|
| `skill/` | The Claude Code skill (`/blox-shorts-blender`): how Claude plans, checks and renders a short |
| `kit-extras/cast/` | A fixed recurring cast (Me, Friend, Maya, Grandpa, the twins, classmates) so every video has the same people |
| `kit-extras/projects/` | Full example films: `umbrella`, `wrapped`, `heather`, and a `cast_preview` |
| `patches/` | Additions to the Blox Studio kit: new hair styles, hoodie/sneakers/blush, `dance` and `disco`, `blackout` mood, `dive` camera, a switch that turns all logos off |
| `prompts/` | A copy-paste prompt for people who don't want to install anything by hand |
| `docs/HOW-I-ANIMATE.md` | How the animation actually works, explained simply |
| `setup.ps1` / `setup.sh` | One-command setup for Windows / macOS-Linux |

![cast](kit-extras/cast/cast_showcase.jpg)

## Setup (new PC, from zero)

**You need:** Windows 10/11 (macOS/Linux works too), about 10 GB free space, and [Claude Code](https://claude.com/claude-code).
An NVIDIA GPU renders fastest; any GPU or even a CPU works, just slower.

### Easiest: let Claude Code do it

Open Claude Code in any folder and paste:

```text
Clone https://github.com/manitdangal/blox-shorts-blender, run its setup.ps1 with -Test, and tell me when the test video is ready.
```

### By hand (Windows)

```powershell
git clone https://github.com/manitdangal/blox-shorts-blender
cd blox-shorts-blender
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -Test
```

The script installs anything missing (Git, ffmpeg, uv, Blender) with `winget`, downloads the Blox Studio kit,
adds this repo's changes, the cast and the examples, sets up Python 3.11 with the free offline voice (about 2 GB),
installs the skill into `%USERPROFILE%\.claude\skills\` and renders a 10-second test video.
Step-by-step details and fixes: [SETUP.md](SETUP.md).

**macOS / Linux:** install `git`, `ffmpeg`, `uv` and Blender 5.2+, then `bash setup.sh --test`.

## Make a video

In Claude Code:

```text
/blox-shorts-blender In this town, your shadow only follows you if you told the truth today.
```

Claude writes the script, builds the places and shots, shows you a **stills sheet** (one picture per shot) to check,
then renders `blox-studio/kit/projects/<name>/out/<name>.mp4`. A 30-second short takes about 5-10 minutes to render.

Your own voice-over instead of the robot voice? Say so and give the file. Claude saves it as `vo.wav`, times every word and cuts to it.

## Credits and licence

- Built on **[Blox Studio](https://github.com/BetaVersionHQ/beta-version-blox-studio)** by Beta Version (MIT). Setup downloads it from
  there; this repo only adds a patch, a cast, examples and a skill. The Beta Version name and logo are their trademarks and are
  switched off here (`"branding": false`).
- Not affiliated with or endorsed by Roblox Corporation; the characters are original code-built blocky figures.
- Voice: [Kokoro TTS](https://github.com/hexgrad/kokoro) (Apache 2.0). Textures: Poly Haven (CC0).
- This repo: MIT, see [LICENSE](LICENSE). Use music you made or have the rights to.
