# How the animation works

Nothing here is keyframed by hand. Every video is one Python file, `shots.py`, that **describes** the film:
who is in it, where they stand, what they do and where the camera is. The kit turns that description into a
Blender scene, renders it and adds the voice, captions, music and sound effects.

```
idea / script
   │  Claude writes shots.py (one S(...) per caption line)
   ▼
shots.py ──► timed.json ──► voice (Kokoro TTS or your recording) ──► word times
                                    │
                                    ▼
             compile (Blender builds town + characters + camera) ──► stills_sheet.jpg  ← check this first!
                                    │
                                    ▼
             render (several Blender processes) ──► post (captions, music, SFX) ──► out/<name>.mp4
```

## 1. The cast: same people in every video

`kit/cast/in_this_town.py` defines the recurring characters, so viewers recognise them from video to video.
Each one is just colours plus a few choices:

```python
'Me': dict(skin=rgb('#d9a37a'), shirt=rgb('#d9a035'), pants=rgb('#6f8299'), shoes=rgb('#f2f2f2'),
           hair='cap', cap_color=rgb('#25305a'), height=0.86, sleeves='long',
           extras=['hoodie', 'blush', 'sneakers']),
```

![cast](../kit-extras/cast/cast_showcase.jpg)

A story that needs a new outfit keeps the person and changes the clothes:
`cast_variant('Me', 'MeSweater', shirt=rgb('#c0392b'))`.

## 2. Places

A place is either a ready preset (`Street`, `Classroom`, `Bedroom`, `Gym`, `TownPool`, ...) or a small spec:
floor, walls, light and props. Anything the story names but the kit doesn't have (an umbrella, a parrot cage)
is built as a **thing** out of 3-12 blocks, tubes, cones and balls. Keep it chunky and bright: that's the look.

## 3. Shots: one line of the script = one shot

From `kit/projects/umbrella/shots.py` (`A` = an actor, `S` = a shot: start, end, caption, camera, subject, actors, place):

```python
S(15.98, 16.78, 'Mine?', 'cu', 'Me',
  [A('Me', [-1.3, -0.4], anim='idle', face='worried', yaw=10, look=[0, 0.8], fx=['raincloud@-1'])],
  'RainWalk', aimUp=True, move='creep'),
```

| What | How |
|---|---|
| **Camera size** | `ews` (whole town) → `ws` → `ms` → `mcu` → `cu` (face). Open wide, go close for feelings, wide again for the payoff. |
| **Camera move** | `creep` slow push, `push`, `crash_in`, `drift`, `lock`, `dive` (starts high over the town and glides down: perfect for "In this town,"). |
| **Acting** | `anim` (walk, run, point, shrug, shock, cheer, sad, facepalm, dance, disco, ...), `face` (smile, shock, worried, smug, ...). Change them mid-shot with `animAt` / `faceAt` for reactions. |
| **Blocking** | `at=[x, y]` positions, `walkTo` for entrances, `yaw` so faces point at the camera. Keep people 2.5+ apart. |
| **Mood** | `sunny`, `storm`, `night`, `blackout` (power cut: every window, lamp and neon off). |
| **Effects** | rain cloud, storm, lightning bolt, smoke: only when the story has that moment. |

Rules that keep it watchable: cut every 1-2.5 seconds, vary the camera, faces visible, nothing inside a wall,
and **everything the narrator mentions is on screen**.

## 4. Voice and timing

The voice is the clock. Kokoro TTS reads each shot's `text` (free, offline), or you drop in your own
`vo.wav` + `words.json`. Shots stretch to fit the words, captions appear word by word, and mouths move on `talk`.

## 5. Check before you render

`python kit/run.py kit/projects/<name>` stops after a **stills sheet**: one frame per shot.

![stills](img/umbrella_stills.jpg)

Fix everything you see there (wrong framing, a face turned away, someone in a wall), then render.
Rendering takes minutes; a stills sheet takes seconds.

## 6. Finishing touches (optional)

`kit/projects/umbrella/finish.py` lays animated rain over the storm shots and mixes a music track under the voice
(ducked when someone speaks). `make_sfx.py` builds a sound effects track from the kit's synthesized sounds.
Use music you made or have the rights to.
