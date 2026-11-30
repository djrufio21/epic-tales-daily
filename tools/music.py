"""Background music for Shorts and full-story videos, chosen by mood for each scene.

The five tracks are from the YouTube Audio Library ("Attribution not required"), picked by Raj on
1 December 2026. The repo is public, so they are kept encrypted in music/*.mp3.enc; the workflows
decrypt them with the MUSIC_KEY secret into music/*.mp3 (git ignored). If the files are missing,
videos fall back to the quiet tanpura drone, so nothing ever breaks.

Moods (set per scene in episode.json "moods", 7 entries; default calm):
  calm           peaceful palace, forest and family scenes
  happy          celebrations, weddings, joyful meetings
  sad            partings, grief, longing
  dramatic       danger, anger, demons, battles, shocking news
  inspirational  gods, blessings, brave choices, the closing value card

Encrypt a new track (keep the key private):
  openssl enc -aes-256-cbc -pbkdf2 -salt -in calm.mp3 -out music/calm.mp3.enc -pass env:MUSIC_KEY
"""
import pathlib, subprocess

import numpy as np

SR = 24000
MOODS = ("calm", "happy", "sad", "dramatic", "inspirational")
DIR = pathlib.Path(__file__).resolve().parent.parent / "music"
XFADE = 1.2      # seconds of crossfade when the mood changes
UNDER = 0.30     # music level, as a share of the voice level, between sentences
DUCK = 0.45      # music is cut to this share of UNDER while the narrator speaks
_TRACKS, _POS = {}, {}


def available():
    return all((DIR / f"{m}.mp3").exists() for m in MOODS)


def _load(mood):
    if mood not in _TRACKS:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(DIR / f"{mood}.mp3"), "-ac", "1", "-ar", str(SR),
                              "-f", "f32le", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).copy()
        # Skip a quiet intro: start where the track first reaches half its typical loudness.
        win = SR // 2
        rms = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="valid")[::win] + 1e-12)
        loud = np.nonzero(rms > 0.5 * np.median(rms))[0]
        start = int(loud[0] * win) if len(loud) else 0
        a = a[start:]
        _TRACKS[mood] = a / (np.sqrt(np.mean(a ** 2)) + 1e-9)  # loudness 1.0
        _POS[mood] = 0
    return _TRACKS[mood]


def _take(mood, n):
    """The next n samples of this mood's track, carrying on where it last stopped and looping."""
    tr = _load(mood)
    idx = (_POS[mood] + np.arange(n)) % len(tr)
    _POS[mood] = (_POS[mood] + n) % len(tr)
    return tr[idx]


def bed(segments, voice):
    """Music under the whole video. segments: [(mood, samples)] in order, adding up to len(voice).
    Moods crossfade into each other, and the music dips while the narrator speaks."""
    n = len(voice)
    out = np.zeros(n + int(SR * XFADE), np.float32)
    xf = int(SR * XFADE)
    runs = []  # join neighbouring scenes that share a mood, so the music just keeps playing
    for mood, length in segments:
        mood = mood if mood in MOODS else "calm"
        if runs and runs[-1][0] == mood:
            runs[-1][1] += length
        else:
            runs.append([mood, length])
    pos = 0
    for k, (mood, length) in enumerate(runs):
        seg = _take(mood, length + xf)
        ramp = np.ones(length + xf, np.float32)
        if k:
            ramp[:xf] = np.sin(np.linspace(0, np.pi / 2, xf))  # equal power crossfade in
        ramp[length:] = np.cos(np.linspace(0, np.pi / 2, xf))  # and out, under the next mood
        start = max(0, pos - (xf if k else 0))
        out[start:start + length + xf] += (seg * ramp)[: len(out) - start]
        pos += length
    music = out[:n]
    # Ducking: follow the voice's loudness, smoothed over about a third of a second.
    win = SR // 3
    env = np.sqrt(np.convolve(voice.astype(np.float64) ** 2, np.ones(win) / win, mode="same"))
    speaking = np.clip(env / (np.percentile(env, 75) * 0.5 + 1e-9), 0, 1)
    gain = 1 - (1 - DUCK) * speaking
    vlevel = np.sqrt(np.mean(voice[np.abs(voice) > 1e-3] ** 2)) if np.any(np.abs(voice) > 1e-3) else 0.1
    music = music * gain * UNDER * vlevel
    fade = min(n, int(SR * 2.0))
    music[n - fade:] *= np.linspace(1, 0, fade)
    music[: int(SR * 0.4)] *= np.linspace(0, 1, int(SR * 0.4))
    return music.astype(np.float32)
