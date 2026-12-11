---
name: blox-shorts
description: Make a narrated vertical (9:16, 1080x1920) short with blocky Roblox-style 3D characters - "In this town, ..." stories, funny or emotional shorts, any idea, script or voice-over - with one of three engines from the Blox Shorts repo - Blender (Blox Studio kit, best light), three.js (fast, live browser preview, expressive cartoon faces) or mixed (three.js plus real 3D models from the asset library or Blender). Use whenever the user asks for a blocky / Roblox-style animated short, an "In this town" video, or names Blox Shorts, even with only a one-line idea.
---

# Blox Shorts

Repo: `{{ROOT}}` (written by setup). Every engine makes the same kind of film: blocky characters acting a story in a
code-built town, word-by-word captions, a voice, music and sound. They differ in how it is built and how it looks.

## 1. Ask which engine - always, before building anything

Unless the user already named one in this conversation, ask one question with these options (recommend one for this story):

| Engine | Pick it when | Looks / speed |
|---|---|---|
| **Blender** | the user wants the most realistic light, rain and storms, or reuses the fixed In-this-town cast | Blox Studio kit, Cycles-quality light; a 30 s short renders in ~5-10 min; check = stills sheet |
| **three.js** | fast turnaround, lots of comedy acting (big eyes, tears, blush, emoji, speech bubbles, stamps), many iterations | browser engine, drawn faces, bloom; live preview while editing; 30 s renders in ~2-4 min |
| **Mixed** | the story needs real places and props (shops, churches, a lighthouse, a bakery...) or a model built in Blender | three.js speed + library models (270 town pieces, 200 rigged people with Walk/Run and face keys) + your own GLBs |

Recommend: **mixed** when the script names specific buildings or objects the kits don't have; **three.js** for quick comedy and
dialogue; **Blender** for mood (storm, night, rain, sunset) and the recurring cast. Say the reason in one line.

Then read only that engine's page and follow it:
- Blender: `engines/blender.md` (in this skill folder)
- three.js: `engines/threejs.md`
- Mixed: `engines/mixed.md` (it builds on three.js: read `engines/threejs.md` first)

## 2. The same in every engine
1. **Script.** One-line idea: write it (15-60 s, short lines, one beat per line, a twist at the end). "In this town" stories:
   line 1 states the town's rule, then who has it, the hero who doesn't, escalation, twist. The user's script: word for word.
2. **Voice is the clock.** Every shot, action and caption follows the words. The user's recording, a free local voice
   (Kokoro, in the Blender kit's Python), or a voice service the user uses. Never ship a short without a voice.
3. **Everything the narrator names is on screen**, and each line gets its own beat: a reaction, a cut, a prop.
4. **Look before you render**: a stills sheet (one frame per shot). Check faces visible, nobody cut off or inside a wall,
   the right place, the named objects visible. Fix, then render.
5. **One place first** for long stories: build and show the first 5-10 s, get the user's yes, then the rest.
6. Music only from the user (made or licensed by them), never ripped from someone's video. No other creator's
   characters, logos or names. These are original blocky characters, not official Roblox content.
7. Finish: give the path of the mp4 and a one-line caption for posting.
