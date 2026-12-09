"""Final pass for The Umbrella: rain over the rainy shots + the real soundtrack
(Voice Studio narration with the huss sound = vo.wav, background music from the reference video, ducked under the voice).
In: out/umbrella.mp4 (kit render). Out: out/umbrella_final.mp4"""
import os, subprocess, json
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
# Your own music file (one you made or have the rights to). Set MUSIC=path, or put music.mp3 in this folder.
MUSIC_SRC = os.environ.get("MUSIC", os.path.join(os.path.dirname(os.path.abspath(__file__)), "music.mp3"))
MUSIC_START = 0.0       # where in the music video the track starts
MUSIC_DB = -10          # music level under the voice (before ducking)
W, H, FPS = 1080, 1920, 30
DUR = json.load(open(os.path.join(HERE, "timed.json")))["dur"]
# (start, end, strength): light rain in the town, heavy in the storm
RAIN = [(0.0, 2.36, 0.7), (4.21, 6.82, 0.7), (11.02, 29.48, 0.7), (29.48, 55.94, 1.0)]

src = os.path.join(HERE, "out", "umbrella.mp4")
out = os.path.join(HERE, "out", "umbrella_final.mp4")
rain_dir = os.path.join(HERE, "rain")
os.makedirs(rain_dir, exist_ok=True)

# ---- a 2-second looping rain layer (transparent PNGs)
N = 60
rng = np.random.default_rng(7)
drops = [(rng.uniform(-200, W + 200), rng.uniform(0, H), rng.uniform(55, 110), rng.uniform(1.5, 3.2), rng.uniform(60, 150))
         for _ in range(520)]
for f in range(N):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, y, ln, wd, a in drops:
        speed = H / N  # every drop falls one screen height per loop, so the loop is seamless
        yy = (y + f * speed * (ln / 80)) % (H + 200) - 100
        xx = x - (yy - y) * 0.12
        d.line([(xx, yy), (xx - ln * 0.12, yy + ln)], fill=(210, 225, 255, int(a)), width=int(wd))
    im.save(os.path.join(rain_dir, f"r_{f:03d}.png"))

# ---- video: overlay the rain only inside the rainy ranges
enable_light = "+".join(f"between(t,{a},{b})" for a, b, s in RAIN if s < 1)
enable_heavy = "+".join(f"between(t,{a},{b})" for a, b, s in RAIN if s >= 1)
vf = (
    f"[1:v]format=rgba,colorchannelmixer=aa=0.55[rl];[1:v]format=rgba,colorchannelmixer=aa=0.9[rh];"
    f"[0:v][rl]overlay=0:0:enable='{enable_light}':shortest=1[v1];[v1][rh]overlay=0:0:enable='{enable_heavy}':shortest=1[v]"
)
# ---- audio: voice + ducked music, music fades out at the end
af = (
    f"[2:a]aresample=48000,pan=stereo|c0=c0|c1=c1,volume=1.0,asplit=2[vo][key];"
    f"[3:a]aresample=48000,atrim=start={MUSIC_START},asetpts=PTS-STARTPTS,atrim=0:{DUR},volume={MUSIC_DB}dB,"
    f"afade=t=in:st=0:d=0.8,afade=t=out:st={DUR - 2.0}:d=2.0[mus];"
    f"[mus][key]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=350[duck];"
    f"[4:a]aresample=48000,pan=stereo|c0=c0|c1=c1[fx];"
    f"[vo][duck][fx]amix=inputs=3:normalize=0,alimiter=limit=0.89[a]"
)
cmd = ["ffmpeg", "-v", "error", "-y", "-i", src,
       "-framerate", str(FPS), "-stream_loop", "-1", "-i", os.path.join(rain_dir, "r_%03d.png"),
       "-i", os.path.join(HERE, "vo.wav"), "-i", MUSIC_SRC, "-i", os.path.join(HERE, "sfx.wav"),
       "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print("->", out)
