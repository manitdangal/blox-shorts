"""Sound effects stem for The Umbrella (kit's built-in synthesized SFX), kept low under the voice. Writes sfx.wav.
Run with the kit's venv python (needs the kit's post.py: numpy, scipy, pillow)."""
import json, os, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "blox"))
import post as P  # the kit's SFX synth (sfx_asset / _make / loop_to)

SR = P.SR
DUR = json.load(open(os.path.join(HERE, "timed.json")))["dur"]
N = int(DUR * SR)
bus = np.zeros((N, 2))
rng = np.random.default_rng(3)

def place(a, t, db):
    a = P.as2(a)
    a = a / (np.abs(a).max() + 1e-9) * 10 ** (db / 20)
    s = int(t * SR); e = min(N, s + len(a))
    if s < N:
        bus[s:e] += a[: e - s]

def bed(nm, t0, t1, db):  # looped rain, with short fades
    a = P.as2(P._make(nm, rng))
    a = a / (np.abs(a).max() + 1e-9) * 10 ** (db / 20)
    n = int((t1 - t0) * SR)
    reps = int(np.ceil(n / len(a))) + 1
    b = np.concatenate([a] * reps)[:n]
    f = min(int(0.4 * SR), n // 2)
    b[:f] *= np.linspace(0, 1, f)[:, None]; b[-f:] *= np.linspace(1, 0, f)[:, None]
    s = int(t0 * SR); bus[s:s + n] += b

# rain beds (quiet; heavier in the storm)
for t0, t1, db in [(0.0, 2.36, -30), (4.21, 6.82, -30), (11.02, 29.48, -30), (29.48, 55.94, -24)]:
    bed("rain", t0, t1, db)

S = lambda nm: P.sfx_asset(nm, rng)
cues = [
    ("pop", 1.80, -20),                         # "opens"
    ("pop", 12.50, -20), ("pop", 12.75, -19),   # "It opens twice"
    ("pop", 14.06, -20),                        # postman's opens
    ("squeak", 15.00, -24), ("squeak", 15.35, -25),  # cats
    ("whoosh_down", 15.95, -24),                # "Mine?"
    ("squeak", 26.40, -24),                     # "He just wags"
    ("thunder", 29.48, -16), ("lightning", 30.38, -16),  # biggest storm of the year
    ("whoosh_up", 38.40, -22),                  # lift the umbrella
    ("click", 40.54, -14), ("pop", 40.94, -18), ("ding", 41.05, -24),  # "Click. It opens."
    ("heartbeat", 44.58, -16),                  # "My heart is going crazy"
    ("whoosh", 49.00, -24),                     # doorstep reveal
    ("ding", 55.94, -24),                       # sunny ending
    ("pop", 59.32, -21),                        # tiny umbrella opens
]
for nm, t, db in cues:
    place(S(nm), t, db)
# footsteps: stepping out of school, then running home
for t in np.arange(31.9, 33.0, 0.42):
    place(S("step"), t, -24)
for t in np.arange(42.1, 44.5, 0.27):
    place(S("step"), t, -22)

sf.write(os.path.join(HERE, "sfx.wav"), np.clip(bus, -1, 1).astype(np.float32), SR)
print("sfx.wav", round(DUR, 2), "s, peak", round(float(np.abs(bus).max()), 3))
