"""Voice-over -> src/timing.js + audio/mix.wav for a three.js film.

    python make_timing.py <film folder> <voice.mp3|wav> [--script script.txt] [--music music.mp3] [--speed 1.0] [--words 3]

- Transcribes the voice with faster-whisper (word times). With --script, the script's words are used as the caption text
  (spelling you chose, ALL-CAPS words become the big highlighted caption words) and timed with the transcription.
- ENV: how open the mouth is, one value per 1/30 s, from the voice's loudness (feeds talk(t) in film.js).
- audio/mix.wav: the voice (optionally sped up) with the music under it, ducked while someone speaks.
Needs ffmpeg on PATH and `pip install faster-whisper numpy`.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

SR, FPS = 48000, 30


def load(path, speed=1.0):
    af = ['-af', f'atempo={speed}'] if abs(speed - 1) > 1e-3 else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def write_wav(path, stereo):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', path],
                   input=stereo.astype(np.float32).tobytes(), check=True)


def transcribe(path):
    from faster_whisper import WhisperModel
    try:
        m = WhisperModel('small', device='cuda', compute_type='float16')
        segs, _ = m.transcribe(path, word_timestamps=True)
        segs = list(segs)
    except Exception:
        m = WhisperModel('small', device='cpu', compute_type='int8')
        segs, _ = m.transcribe(path, word_timestamps=True)
        segs = list(segs)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words if w.word.strip()]


def norm(w):
    return re.sub(r'[^\w]', '', w.lower())


def align(script_words, heard):
    """Give every script word a time: walk both lists, match equal words, spread the rest evenly."""
    out, j = [], 0
    for i, w in enumerate(script_words):
        k = next((k for k in range(j, min(j + 6, len(heard))) if norm(heard[k][0]) == norm(w)), None)
        if k is not None:
            out.append([w, heard[k][1], heard[k][2]]); j = k + 1
        else:
            out.append([w, None, None])
    # fill unmatched words between their timed neighbours
    for i, r in enumerate(out):
        if r[1] is None:
            a = next((out[k][2] for k in range(i - 1, -1, -1) if out[k][2] is not None), 0.0)
            b = next((out[k][1] for k in range(i + 1, len(out)) if out[k][1] is not None), a + 0.4)
            n = next((k for k in range(i, len(out)) if out[k][1] is not None), len(out)) - i
            step = max(0.05, (b - a) / max(1, n))
            r[1], r[2] = a, a + step
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('film'); ap.add_argument('voice')
    ap.add_argument('--script'); ap.add_argument('--music'); ap.add_argument('--music-db', type=float, default=-14)
    ap.add_argument('--speed', type=float, default=1.0); ap.add_argument('--words', type=int, default=3)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.film, 'audio'), exist_ok=True)
    tmp = os.path.join(a.film, 'audio', 'voice.wav')
    v = load(a.voice, a.speed); write_wav(tmp, np.stack([v, v], 1))
    heard = transcribe(tmp)
    words = align(open(a.script, encoding='utf8').read().split(), heard) if a.script else [[w, s, e] for w, s, e in heard]
    dur = round(len(v) / SR + 0.6, 2)

    # captions: groups of up to N words, a new group at punctuation; an ALL-CAPS word stands alone, big
    caps, cur = [], []
    def flush():
        if cur: caps.append([' '.join(x[0] for x in cur), round(cur[0][1], 3), round(cur[-1][2], 3), 0]); cur.clear()
    for w in words:
        big = len(norm(w[0])) > 1 and w[0].strip('.,!?:;"\'') .isupper()
        if big:
            flush(); caps.append([w[0], round(w[1], 3), round(w[2], 3), 1]); continue
        cur.append(w)
        if len(cur) >= a.words or re.search(r'[.,!?:;]$', w[0]): flush()
    flush()
    for i in range(len(caps) - 1):   # hold each caption until the next one starts
        caps[i][2] = max(caps[i][2], min(caps[i + 1][1], caps[i][2] + 0.4))

    # mouth envelope from loudness
    hop = SR // FPS; n = int(dur * FPS) + 1
    rms = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(v) else 0 for i in range(n)])
    env = np.clip(rms / (np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1), 0, 1)
    env = np.round(np.where(env < 0.12, 0, env), 2)

    # mix: voice + ducked music
    mix = np.zeros(int(dur * SR)); mix[:len(v)] += v
    if a.music:
        m = load(a.music)[:len(mix)]; m = np.pad(m, (0, len(mix) - len(m)))
        gain = 10 ** (a.music_db / 20)
        talk = np.repeat(env > 0, hop)[:len(mix)]; talk = np.pad(talk, (0, len(mix) - len(talk)))
        k = int(0.25 * SR); duck = np.convolve(talk.astype(float), np.ones(k) / k, 'same')
        mix += m * gain * (1 - 0.6 * np.clip(duck * 3, 0, 1))
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    write_wav(os.path.join(a.film, 'audio', 'mix.wav'), np.stack([mix, mix], 1))
    os.remove(tmp)

    with open(os.path.join(a.film, 'src', 'timing.js'), 'w', encoding='utf8') as f:
        f.write('// Written by tools/make_timing.py. CAPS: [text, start, end, big]. ENV: mouth openness per 1/30 s.\n')
        f.write(f'export const DUR = {dur};\n')
        f.write('export const WORDS = ' + json.dumps([[w, round(s, 3), round(e, 3)] for w, s, e in words], ensure_ascii=False) + ';\n')
        f.write('export const CAPS = ' + json.dumps(caps, ensure_ascii=False) + ';\n')
        f.write('export const ENV = ' + json.dumps(env.tolist()) + ';\n')
    print(f'timing.js: {len(words)} words, {len(caps)} captions, {dur} s  |  audio/mix.wav written')


if __name__ == '__main__':
    main()
