# Copy-paste prompts

## 1. First time: set everything up

Paste into Claude Code:

```text
Clone https://github.com/manitdangal/blox-shorts-blender into my Documents folder and run its setup.ps1 with -Engine all -Test
(on macOS/Linux: bash setup.sh all --test). Install anything missing. When the test video is ready, tell me its path.
```

## 2. Make a video from an idea

```text
/blox-shorts In this town, <your rule>. Make it about 40 seconds, with a twist at the end.
```

Example ideas:
- In this town, your umbrella only opens if someone at home is waiting for you.
- In this town, the lights in your house only turn on if somebody misses you.
- In this town, everyone gets a hoodie on their birthday. Except me.

## 3. Make a video from your own script and voice

```text
/blox-shorts Use my script word for word and my voice-over.
- Script: <paste your script>
- Voice-over: <path to your mp3/wav>
- Characters: use the In this town cast (Me is the narrator).
- Background music: <path to music you own, or "none">, quiet under the voice.
Show me the stills sheet first; render after my OK.
```

## 4. Pick the engine yourself

```text
/blox-shorts Use the mixed engine: a bakery, a church and a lighthouse from the asset library. Story: <your story>
```

## 5. No skill installed (any Claude Code)

```text
Make a vertical 9:16 Blender short with blocky Roblox-style characters using the kit in <path>\blox-studio\kit.
Read kit/API.md, copy kit/projects/test10 to a new project, write shots.py for this story: <story>.
Run kit/run.py with the kit's .venv python, show me stills_sheet.jpg, fix any problems, then render and post.
Keep "branding": false.
```
