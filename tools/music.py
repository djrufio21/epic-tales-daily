"""Soft background music made entirely in code: a bansuri (bamboo flute) playing raga phrases
over the tanpura, with a different mood for each scene. Made here, so there is no licence and
no Content ID claim to worry about.

Moods:
  calm   Raga Bhupali, slow and peaceful (S R G P D)
  joy    Raga Bhupali, brighter and quicker, with small bells
  sad    Raga Shivaranjani, the raga of longing (S R g P D)
  tense  low flute in Raga Marwa with a soft, slow drum like a heartbeat
  divine Raga Yaman, high and floating, with a soft shimmer
"""
import math, random

import numpy as np

SR = 24000
SA = 261.63  # C4, one octave above the tanpura's Sa (C3)

RAGAS = {
    "calm":   [0, 2, 4, 7, 9],
    "joy":    [0, 2, 4, 7, 9],
    "sad":    [0, 2, 3, 7, 9],
    "tense":  [0, 1, 4, 6, 9, 11],
    "divine": [0, 2, 4, 6, 7, 9, 11],
}
# Phrase shapes as steps through the raga (index into the scale, octave wraps), with beats.
PHRASES = {
    "calm":   [[(0, 2), (1, 1), (2, 2), (4, 1), (3, 3)], [(3, 1), (2, 1), (1, 2), (0, 4)],
               [(2, 2), (3, 2), (4, 1), (5, 3)], [(4, 1), (3, 1), (2, 1), (1, 1), (2, 4)]],
    "joy":    [[(0, 1), (1, 1), (2, 1), (3, 1), (4, 2), (3, 1), (2, 1)], [(4, 1), (5, 1), (4, 1), (3, 1), (2, 2), (0, 2)],
               [(2, 1), (3, 1), (4, 1), (2, 1), (3, 4)]],
    "sad":    [[(4, 3), (3, 1), (2, 2), (1, 2)], [(2, 2), (1, 1), (0, 5)],
               [(0, 2), (2, 2), (3, 3), (2, 1), (1, 4)], [(3, 2), (4, 2), (3, 1), (2, 1), (2, 4)]],
    "tense":  [[(0, 3), (1, 3), (0, 6)], [(-1, 2), (0, 2), (2, 4), (1, 4)], [(3, 3), (2, 2), (1, 1), (0, 6)]],
    "divine": [[(4, 2), (5, 2), (6, 2), (7, 4)], [(7, 2), (6, 1), (5, 1), (4, 4)],
               [(2, 2), (3, 2), (4, 2), (5, 1), (4, 1), (4, 4)]],
}
TEMPO = {"calm": 0.55, "joy": 0.32, "sad": 0.65, "tense": 0.6, "divine": 0.6}  # seconds per beat
OCTAVE = {"calm": 1, "joy": 1, "sad": 1, "tense": 0, "divine": 2}


def _note_freq(mood, step):
    scale = RAGAS[mood]
    octv, idx = divmod(step, len(scale))
    return SA * OCTAVE[mood] * 2 ** octv * 2 ** (scale[idx] / 12) if OCTAVE[mood] else SA * 0.5 * 2 ** octv * 2 ** (scale[idx] / 12)


def _flute(freqs, durs, rng):
    """A breathy bamboo flute line with slides between notes (meend) and a gentle vibrato."""
    n = sum(int(SR * d) for d in durs)
    f = np.zeros(n)
    pos = 0
    for k, (fr, d) in enumerate(zip(freqs, durs)):
        m = int(SR * d)
        prev = freqs[k - 1] if k else fr
        glide = min(m, int(SR * 0.12))
        seg = np.full(m, fr)
        seg[:glide] = np.linspace(prev, fr, glide)
        f[pos:pos + m] = seg
        pos += m
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t % 1.5) / 0.6, 0, 1)
    phase = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(phase) + 0.22 * np.sin(2 * phase) + 0.08 * np.sin(3 * phase)
    breath = np.convolve(rng.standard_normal(n), np.ones(40) / 40, mode="same") * 0.05
    sig = tone + breath * (0.6 + 0.4 * np.sin(phase))
    # Breath envelope per note: soft start, swell, soft end.
    env = np.zeros(n)
    pos = 0
    for d in durs:
        m = int(SR * d)
        a, r = min(m // 3, int(SR * 0.09)), min(m // 2, int(SR * 0.25))
        e = np.ones(m)
        e[:a] = np.linspace(0, 1, a)
        e[m - r:] = np.linspace(1, 0.15, r)
        env[pos:pos + m] = e
        pos += m
    return sig * env


def _drum(n, beat):
    """A soft low drum like a slow heartbeat: two beats, then rest."""
    out = np.zeros(n)
    t = np.arange(int(SR * 0.5)) / SR
    hit = np.sin(2 * np.pi * 70 * t * (1 + 0.6 * np.exp(-t * 18))) * np.exp(-t * 9)
    for start in np.arange(0, n / SR, beat * 4):
        for off, vol in ((0, 1.0), (beat * 0.75, 0.6)):
            s = int((start + off) * SR)
            seg = hit[: max(0, n - s)] * vol
            out[s:s + len(seg)] += seg
    return out


def _bells(n, rng, beat):
    out = np.zeros(n)
    t = np.arange(int(SR * 1.2)) / SR
    for start in np.arange(beat * 2, n / SR, beat * 8):
        fr = SA * 4 * 2 ** (rng.choice([0, 4, 7]) / 12)
        bell = (np.sin(2 * np.pi * fr * t) + 0.4 * np.sin(2 * np.pi * fr * 2.76 * t)) * np.exp(-t * 4)
        s = int(start * SR)
        seg = bell[: max(0, n - s)]
        out[s:s + len(seg)] += seg * 0.35
    return out


def _shimmer(n):
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * SA * 4 * r * t) for r in (1, 1.5, 2)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t)) / 3


def scene_music(mood, seconds, seed=0):
    """Music for one scene: a flute phrase or two with rests, plus the mood's extras.
    Returns float32 samples, peak about 1, faded in and out so scenes join smoothly."""
    mood = mood if mood in RAGAS else "calm"
    rng = np.random.default_rng(seed)
    r = random.Random(seed)
    n = int(SR * seconds)
    beat = TEMPO[mood]
    out = np.zeros(n)
    pos = r.uniform(0.3, 0.8)
    while pos < seconds - 1.0:
        ph = r.choice(PHRASES[mood])
        freqs = [_note_freq(mood, s) for s, _ in ph]
        durs = [b * beat for _, b in ph]
        line = _flute(freqs, durs, rng)
        s = int(pos * SR)
        seg = line[: max(0, n - s)]
        out[s:s + len(seg)] += seg
        pos += sum(durs) + beat * r.choice([2, 3, 4])  # rest between phrases so it stays gentle
    if mood == "tense":
        out += 0.9 * _drum(n, beat)
    if mood == "joy":
        out += _bells(n, rng, beat)
    if mood == "divine":
        out += 0.25 * _shimmer(n)
    out /= max(1e-6, np.abs(out).max())
    fade = min(n // 4, int(SR * 0.6))
    out[:fade] *= np.linspace(0, 1, fade)
    out[n - fade:] *= np.linspace(1, 0, fade)
    return out.astype(np.float32)


if __name__ == "__main__":
    # Sample: python tools/music.py sample.wav  (8 seconds of each mood over the tanpura)
    import sys
    import soundfile as sf
    sys.path.insert(0, __import__("os").path.dirname(__file__))
    from short import tanpura
    parts = [scene_music(m, 8, i) for i, m in enumerate(["calm", "joy", "sad", "tense", "divine"])]
    mus = np.concatenate(parts)
    mix = 0.12 * mus + tanpura(len(mus))
    sf.write(sys.argv[1], (mix / np.abs(mix).max() * 0.8).astype(np.float32), SR)
