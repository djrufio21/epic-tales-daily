"""Turn an episode into a vertical YouTube Short.

Usage: python tools/short.py 001 [out_dir]

Writes out_dir/NNN.mp4 (1080x1920, 30 fps) and out_dir/NNN.json (title,
description, tags) built from episodes/NNN. Narration is made on the machine
with the free Kokoro voice model (no paid service, no account). Indian and
Sanskrit words are spoken from the sound list in tools/pronounce.py. The soft
tanpura drone underneath is generated in code, so there is no music licence
to worry about.

Needs: pip install kokoro-onnx soundfile pillow numpy, plus ffmpeg, plus the
two model files (see MODEL_URLS) in the folder named by KOKORO_DIR
(default: ./.kokoro). The workflow downloads and caches them.
"""
import importlib.util, io, json, math, os, pathlib, re, subprocess, sys, urllib.request

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pronounce import to_phonemes
import animate
import music

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOG = "epictalesdaily.blogspot.com"
W, H, FPS, SR = 1080, 1920, 30, 24000
VOICE, SPEED = "af_heart", 1.0
MODEL_URLS = {
    "kokoro.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
    "voices.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}

BG = (28, 18, 40)          # deep plum, matches the warm palette of the drawings
GOLD = (246, 196, 83)
CREAM = (255, 246, 228)
PIC_BOX = (0, 360, W, 360 + 940)  # where the 1080x940 picture sits


def font(size, bold=True):
    names = (["Inter-Bold.otf", "Inter-SemiBold.otf", "DejaVuSans-Bold.ttf"] if bold
             else ["Inter-Medium.otf", "Inter-Regular.otf", "DejaVuSans.ttf"])
    for base in ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/inter",
                 "/usr/share/fonts/truetype/dejavu"]:
        for n in names:
            p = pathlib.Path(base) / n
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


def wrap(draw, text, f, width):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if draw.textlength(test, font=f) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    return lines + [line] if line else lines


def text_block(draw, text, f, top, width=960, fill=CREAM, gap=1.32):
    lh = int(f.size * gap)
    for i, ln in enumerate(wrap(draw, text, f, width)):
        draw.text((W // 2, top + i * lh), ln, font=f, fill=fill, anchor="ma")
    return top + len(wrap(draw, text, f, width)) * lh


def narrate(kokoro, text):
    """Indian and Sanskrit words use the sounds in pronounce.py, the rest is English."""
    text = re.sub("[“”\"]", "", text)
    english = lambda t: kokoro.tokenizer.phonemize(t, "en-us")
    samples, sr = kokoro.create(to_phonemes(text, english), voice=VOICE, speed=SPEED,
                                is_phonemes=True)
    assert sr == SR
    return samples.astype(np.float32)


def tanpura(n):
    """A quiet four string drone (Pa Sa Sa Sa), plucked every 2.4 seconds."""
    seconds = n / SR
    out = np.zeros(n, np.float32)
    sa = 130.81  # C3
    strings = [sa * 1.5 / 2, sa, sa, sa / 2]
    t = np.arange(int(SR * 4.5)) / SR
    env = np.exp(-t / 1.6) * (1 - np.exp(-t / 0.02))
    for start in np.arange(0, seconds, 2.4):
        for j, f0 in enumerate(strings):
            tone = sum(np.sin(2 * np.pi * f0 * h * t) / h ** 1.3 for h in range(1, 9))
            s = int((start + j * 0.6) * SR)
            seg = (tone * env).astype(np.float32)[: max(0, n - s)]
            out[s:s + len(seg)] += seg
    out /= max(1e-6, np.abs(out).max())
    return out * 0.07


def frame_base(ep, title=True):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 92), "EPIC TALES DAILY", font=font(40), fill=GOLD, anchor="ma")
    d.text((W // 2, 150), f"{ep['book']}  \u2022  Episode {ep['number']}", font=font(34, False),
           fill=(214, 196, 230), anchor="ma")
    if title:
        text_block(d, ep["title"], font(56), 214, width=980, fill=CREAM, gap=1.18)
    d.text((W // 2, H - 110), f"Full story with pictures: {BLOG}", font=font(30, False),
           fill=(214, 196, 230), anchor="ma")
    return img


def title_layer(ep):
    """The episode title on its own transparent strip, for the pop in at the start."""
    lay = Image.new("RGBA", (W, 140), (0, 0, 0, 0))
    text_block(ImageDraw.Draw(lay), ep["title"], font(56), 0, width=980, fill=CREAM, gap=1.18)
    return lay


def pop_title(frame, lay, t):
    """Title grows in with a small overshoot over the first 0.6 seconds."""
    if t >= 0.6:
        frame.paste(lay, (0, 214), lay)
        return
    k = t / 0.6
    scale = max(0.05, 1.0 + 0.12 * math.sin(math.pi * k) - (1 - k) ** 3)
    w, h = int(W * scale), int(140 * scale)
    small = lay.resize((max(1, w), max(1, h)), Image.LANCZOS)
    a = small.getchannel("A").point(lambda v: int(v * min(1.0, k * 2)))
    small.putalpha(a)
    frame.paste(small, ((W - w) // 2, 214 + (140 - h) // 2), small)


def caption_words(draw, caption, width=950, top=1345):
    """Lay the caption out word by word, centred, and return (word, x, y, font)."""
    size = 54  # shrink long captions so they never run into the footer
    while size > 40 and len(wrap(draw, caption, font(size), width)) > 5:
        size -= 4
    f = font(size)
    lh = int(size * 1.32)
    space = draw.textlength(" ", font=f)
    out = []
    for i, line in enumerate(wrap(draw, caption, f, width)):
        x = (W - draw.textlength(line, font=f)) / 2
        for word in line.split():
            out.append((word, x, top + i * lh, f))
            x += draw.textlength(word, font=f) + space
    return out


def word_times(words, start, length):
    """When each word is spoken, spread over the clip by its length (pauses at punctuation)."""
    weights = [len(w) + 2 + (4 if w[-1] in ",.;:!?\u201d" else 0) for w, *_ in words]
    total = sum(weights)
    t, out = start, []
    for wgt in weights:
        out.append(t)
        t += length * wgt / total
    return out


SAID, NOW_C, LATER = CREAM, GOLD, (150, 132, 170)

# One camera move per scene: (zoom from, zoom to, focus x from, to, focus y from, to).
# Focus is where the frame centres, 0 to 1 across the picture. Moves alternate so
# no two scenes in a row feel the same.
CAMERA = [
    (1.00, 1.28, 0.50, 0.38, 0.50, 0.45),  # slow push in
    (1.30, 1.05, 0.50, 0.50, 0.42, 0.50),  # pull back to reveal
    (1.22, 1.22, 0.30, 0.70, 0.50, 0.50),  # pan left to right
    (1.05, 1.32, 0.50, 0.50, 0.55, 0.40),  # push in and tilt up
    (1.22, 1.22, 0.70, 0.30, 0.48, 0.48),  # pan right to left
    (1.32, 1.02, 0.45, 0.50, 0.40, 0.50),  # pull back
    (1.02, 1.30, 0.50, 0.50, 0.50, 0.42),  # final push in
]
RENDER_W = 1400  # render larger than the frame so zooms stay sharp


def _ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def camera(pic, idx, k, out=(1080, 940)):
    """Crop the rendered picture for camera move idx at progress k (0 to 1), sized to out."""
    z0, z1, x0, x1, y0, y1 = CAMERA[idx % len(CAMERA)]
    e = _ease(k)
    z = z0 + (z1 - z0) * e
    fx, fy = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    # Work inside the drawing itself (the blog layout has a 40 px cream border and a
    # frame line), keeping the 1080x940 shape of the slot it fills.
    sc = pic.size[0] / 1080
    ix0, iy0, iw, ih = 46 * sc, 46 * sc, 988 * sc, 848 * sc
    ow, oh = out
    ch = min(ih, iw * oh / ow) / z
    cw = ch * ow / oh
    left = ix0 + min(max(fx * iw - cw / 2, 0), iw - cw)
    top = iy0 + min(max(fy * ih - ch / 2, 0), ih - ch)
    return pic.resize(out, Image.BILINEAR, box=(left, top, left + cw, top + ch))


def motes(img, t, seed):
    """Soft golden specks of light drifting up through the picture."""
    import random
    r = random.Random(seed)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    iw, ih = img.size
    for _ in range(22):
        x0, y0, sp, rad = r.uniform(40, iw - 40), r.uniform(0, ih), r.uniform(25, 60), r.uniform(3, 7)
        ph = r.uniform(0, 6.28)
        y = (y0 - sp * t) % ih
        x = x0 + 18 * math.sin(t * 1.3 + ph)
        a = int(110 + 80 * math.sin(t * 2.1 + ph))
        d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(255, 236, 170, max(0, a)))
    img.paste(lay, (0, 0), lay)
    return img


def scene_frames(ep, scene_fn, caption, n, t0, speak_start, speak_len, lay, idx=0):
    """Yield n frames: the scene moves (animate.py), the camera makes a move, light
    drifts through, and each caption word lights up as the narrator says it."""
    base = frame_base(ep, title=False)
    words = caption_words(ImageDraw.Draw(base), caption)
    times = word_times(words, speak_start, speak_len)
    top = PIC_BOX[1]
    for i in range(n):
        t = i / FPS
        animate.NOW = t0 + t
        animate.SCENE_T = t
        pic = animate.render_scene(scene_fn, RENDER_W, i / max(1, n - 1))
        shot = motes(camera(pic, idx, i / max(1, n - 1)), t0 + t, idx)
        f = base.copy()
        f.paste(shot, (0, top))
        pop_title(f, lay, t0 + t)
        d = ImageDraw.Draw(f)
        current = max([k for k, s in enumerate(times) if s <= t] or [-1])
        for k, (word, x, y, fo) in enumerate(words):
            col = LATER if k > current else (NOW_C if k == current else SAID)
            d.text((x, y), word, font=fo, fill=col)
        yield f


def card_frames(ep, card, nxt, n):
    """The closing value card drifting in slowly, then a follow prompt for the next episode."""
    base = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(base)
    d.text((W // 2, 80), "EPIC TALES DAILY", font=font(40), fill=GOLD, anchor="ma")
    text_block(d, f"Next: {nxt}", font(46), 1580, width=960, fill=GOLD)
    d.text((W // 2, 1720), "Follow for a new episode every day", font=font(36, False),
           fill=CREAM, anchor="ma")
    c = card.resize((1080, 1350), Image.LANCZOS)
    for i in range(n):
        z = 1.0 + 0.035 * i / max(1, n - 1)
        cw, ch = 1080 / z, 1350 / z
        x0, y0 = (1080 - cw) / 2, (1350 - ch) / 2
        f = base.copy()
        f.paste(c.resize((1080, 1350), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)), (0, 170))
        yield f


def fade(a, b, k, total, picture_only):
    """Between scenes the old picture slides out left as the new one pushes in from the
    right (captions switch at once). Into the closing card it is a plain crossfade."""
    if not picture_only:
        return Image.blend(a, b, k / total)
    e = _ease(k / total)
    off = int(1080 * e)
    out = b.copy()
    box = PIC_BOX
    strip = Image.new("RGB", (1080, box[3] - box[1]))
    strip.paste(a.crop(box), (-off, 0))
    strip.paste(b.crop(box), (1080 - off, 0))
    out.paste(strip, box[:2])
    return out


def models():
    d = pathlib.Path(os.environ.get("KOKORO_DIR", ROOT / ".kokoro"))
    d.mkdir(parents=True, exist_ok=True)
    for name, url in MODEL_URLS.items():
        if not (d / name).exists():
            print("Downloading", name)
            urllib.request.urlretrieve(url, d / name)
    from kokoro_onnx import Kokoro
    return Kokoro(str(d / "kokoro.onnx"), str(d / "voices.bin"))


def metadata(ep, seconds):
    book = ep["book"]
    # Search terms checked with vidIQ (Nov 2026): "Ramayana for kids" has steady demand
    # and low competition; "Ramayan story" and "moral stories for kids" are much bigger.
    # Lead with what people search (character or event names, checked in vidIQ), kept in
    # tools/short_titles.json; fall back to the episode title.
    titles = json.loads((ROOT / "tools" / "short_titles.json").read_text())
    lead = titles.get(f"{ep['number']:03d}", ep["title"])
    title = f"{lead} | {book} for Kids Ep {ep['number']} #shorts"
    if len(title) > 100:
        title = f"{ep['title']} | {book} for Kids Ep {ep['number']} #shorts"
    hooks = json.loads((ROOT / "tools" / "short_hooks.json").read_text())
    hook = hooks.get(f"{ep['number']:03d}", f"Episode {ep['number']} of the {book} for kids: {ep['title']}.")
    desc = "\n\n".join([
        hook,
        f"{book} story for kids, Episode {ep['number']}: {ep['title']}. An animated moral story from the Valmiki {book}.",
        f"Value of the day: {ep['value_name']} ({ep['value_meaning']})",
        ep["lesson"],
        f"Talk about it: {ep['question']}",
        f"Read the full illustrated episode: https://{BLOG}/",
        f"Next episode: {ep['next']}\nSubscribe for a new episode every day.",
        f"#{book} #Ramayan #RamayanaForKids #MoralStoriesForKids #HinduStories #KidsStories #shorts",
    ])
    tags = [f"{book} for kids", "Ramayan story", f"{book} story for kids", "moral stories for kids",
            "Hindu stories for kids", f"{book} animated story", "Lord Rama story", "Ramayan", book,
            lead.split(":")[0],
            "Indian mythology for kids", "bedtime stories", ep["value_name"], "Epic Tales Daily"]
    return {"title": title, "description": desc, "tags": tags, "seconds": round(seconds, 1),
            "categoryId": "27", "madeForKids": False}


def build(num, out_dir):
    ep_dir = ROOT / "episodes" / num
    ep = json.loads((ep_dir / "episode.json").read_text())
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    k = models()

    # Narration: a one line hook, the seven captions, then the value and question.
    # Open on the hook question, not "Episode N": viewers decide in about 2 seconds.
    hooks = json.loads((ROOT / "tools" / "short_hooks.json").read_text())
    hook = hooks.get(f"{ep['number']:03d}", f"Episode {ep['number']}. {ep['title']}.")
    parts = [hook] + ep["captions"]
    closing = (f"Today's value is {ep['value_name']}, {ep['value_meaning']}. "
               f"{ep['card_lesson']} Talk about it: {ep['question']} "
               f"Next, episode {ep['number'] + 1}: {ep['next']}. Follow, so you don't miss it!")
    pause = np.zeros(int(SR * 0.3), np.float32)
    clips = [narrate(k, t) for t in parts] + [narrate(k, closing)]
    # When each caption's words are spoken inside its clip: (start, length) in seconds.
    speak = [((len(clips[0]) + len(pause)) / SR, len(clips[1]) / SR)] + [(0.0, len(c) / SR) for c in clips[2:8]]
    # The hook plays over the first picture, so join it to caption one.
    clips = [np.concatenate([clips[0], pause, clips[1]])] + clips[2:]
    clips = [np.concatenate([c, pause]) for c in clips]
    clips[-1] = np.concatenate([clips[-1], np.zeros(int(SR * 1.2), np.float32)])

    voice = np.concatenate(clips)
    seconds = len(voice) / SR
    if music.available():  # real flute music by mood (tools/music.py), else the tanpura
        moods = ep.get("moods") or []
        segs = [(moods[i] if i < len(moods) else "calm", len(c)) for i, c in enumerate(clips[:7])]
        segs += [("inspirational", len(c)) for c in clips[7:]]
        mix = voice + music.bed(segs, voice)
    else:
        mix = voice + tanpura(len(voice))
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    wav = out_dir / f"{num}.wav"
    sf.write(wav, mix, SR)

    animate.install()  # must come before the scenes are loaded
    spec = importlib.util.spec_from_file_location(f"short_scenes_{num}", ep_dir / "scenes.py")
    scenes = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scenes)
    lay = title_layer(ep)
    card = Image.open(ep_dir / "social" / "08.png").convert("RGB")
    mp4 = out_dir / f"{num}.mp4"
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(mp4),
    ], stdin=subprocess.PIPE)

    XF = 10  # transition frames
    prev, t0 = None, 0.0
    for idx, clip in enumerate(clips):
        n = max(XF + 1, round(len(clip) / SR * FPS))
        gen = (scene_frames(ep, scenes.SCENES[idx], ep["captions"][idx], n, t0, *speak[idx], lay, idx)
               if idx < 7 else card_frames(ep, card, ep["next"], n))
        t0 += n / FPS
        for j, f in enumerate(gen):
            if prev is not None and j < XF:
                f = fade(prev, f, j + 1, XF + 1, idx < 7)
            ff.stdin.write(f.tobytes())
            last = f
        prev = last
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    wav.unlink()
    (out_dir / f"{num}.json").write_text(json.dumps(metadata(ep, seconds), indent=2, ensure_ascii=False))
    print(f"Built {mp4} ({seconds:.0f}s)")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ROOT / "shorts")
