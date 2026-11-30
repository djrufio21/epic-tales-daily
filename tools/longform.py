"""Join several episodes into one widescreen full-story video (1920x1080) for YouTube.

Usage: python tools/longform.py 001 007 "Rama's Childhood" 1 [out_dir]
       (first episode, last episode, part name, part number)

Writes out_dir/long-001-007.mp4 and .json (title, description with chapter
times, tags). Same animation, voice, pronunciation and music as the Shorts
(tools/short.py, tools/animate.py), laid out for TVs and laptops: the moving
picture on the left, the story text lighting up word by word on the right.
Set LONGFORM_PREVIEW=1 to render only a few frames of each part, as PNGs.
"""
import importlib.util, io, json, os, pathlib, subprocess, sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import short
import animate
import music
from short import (BG, GOLD, CREAM, SR, FPS, BLOG, font, wrap, narrate, tanpura,
                   word_times, camera, motes, models, SAID, NOW_C, LATER)

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1920, 1080
PW, PH = 1256, 1080          # picture area on the left
PX = PW + 40                 # text panel left edge
PANEL_W = W - PX - 40
SOFT = (214, 196, 230)
PREVIEW = os.environ.get("LONGFORM_PREVIEW") == "1"


def center_text(d, text, f, y, width, fill, x0=0, total=W, gap=1.25):
    lh = int(f.size * gap)
    for i, line in enumerate(wrap(d, text, f, width)):
        d.text((x0 + total // 2, y + i * lh), line, font=f, fill=fill, anchor="ma")
    return y + len(wrap(d, text, f, width)) * lh


def panel_base(ep):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((PX, 70), "EPIC TALES DAILY", font=font(34), fill=GOLD)
    d.text((PX, 120), f"{ep['book']}  •  Episode {ep['number']}", font=font(30, False), fill=SOFT)
    y = 175
    for line in wrap(d, ep["title"], font(48), PANEL_W):
        d.text((PX, y), line, font=font(48), fill=CREAM)
        y += 60
    d.line((PX, y + 20, PX + 120, y + 20), fill=GOLD, width=4)
    d.text((PX, H - 70), BLOG, font=font(24, False), fill=SOFT)
    return img, y + 70


def panel_words(d, caption, top):
    size = 46
    while size > 32 and top + len(wrap(d, caption, font(size), PANEL_W)) * size * 1.4 > H - 110:
        size -= 2
    f = font(size)
    lh = int(size * 1.4)
    space = d.textlength(" ", font=f)
    out = []
    for i, line in enumerate(wrap(d, caption, f, PANEL_W)):
        x = PX
        for word in line.split():
            out.append((word, x, top + i * lh, f))
            x += d.textlength(word, font=f) + space
    return out


def scene_frames(ep, scene_fn, caption, n, t0, speak_start, speak_len, idx):
    base, top = panel_base(ep)
    words = panel_words(ImageDraw.Draw(base), caption, top)
    times = word_times(words, speak_start, speak_len)
    for i in range(n):
        t = i / FPS
        animate.NOW, animate.SCENE_T = t0 + t, t
        pic = animate.render_scene(scene_fn, 1500, i / max(1, n - 1))
        shot = motes(camera(pic, idx, i / max(1, n - 1), (PW, PH)), t0 + t, idx)
        f = base.copy()
        f.paste(shot, (0, 0))
        d = ImageDraw.Draw(f)
        current = max([k for k, s in enumerate(times) if s <= t] or [-1])
        for k, (word, x, y, fo) in enumerate(words):
            d.text((x, y), word, font=fo, fill=LATER if k > current else (NOW_C if k == current else SAID))
        yield f


def card(lines, n):
    """A plain title card: list of (text, size, colour)."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y = H // 2 - sum(int(s * 1.5) for _, s, _ in lines) // 2
    for text, size, col in lines:
        y = center_text(d, text, font(size), y, 1500, col) + int(size * 0.3)
    for _ in range(n):
        yield img


def value_frames(ep, n):
    img = Image.new("RGB", (W, H), BG)
    c = Image.open(ROOT / "episodes" / ep["number_str"] / "social" / "08.png").convert("RGB")
    c = c.resize((800, 1000), Image.LANCZOS)
    img.paste(c, ((PW - 800) // 2, 40))
    d = ImageDraw.Draw(img)
    d.text((PX, 380), "Next", font=font(32), fill=GOLD)
    y = 430
    for line in wrap(d, ep["next"], font(46), PANEL_W):
        d.text((PX, y), line, font=font(46), fill=CREAM)
        y += 58
    d.text((PX, H - 70), BLOG, font=font(24, False), fill=SOFT)
    for _ in range(n):
        yield img


def build(first, last, name, part, out_dir):
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    k = models()
    animate.install()
    nums = [f"{i:03d}" for i in range(int(first), int(last) + 1)]
    eps = []
    for num in nums:
        ep = json.loads((ROOT / "episodes" / num / "episode.json").read_text())
        ep["number_str"] = num
        spec = importlib.util.spec_from_file_location(f"long_scenes_{num}", ROOT / "episodes" / num / "scenes.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        eps.append((ep, mod))
    book = eps[0][0]["book"]
    pause = np.zeros(int(SR * 0.35), np.float32)

    # Segments: (kind, args, audio). Kinds: intro, title, scene, value, outro.
    segs = []
    intro = (f"Welcome to Epic Tales Daily. This is the {book} for kids, part {part}: {name}. "
             f"Episodes {int(first)} to {int(last)}, the full story.")
    segs.append(("card", [(f"{book.upper()} FOR KIDS", 44, GOLD), (f"Part {part}: {name}", 72, CREAM),
                          (f"Episodes {int(first)} to {int(last)}  •  Full story", 36, SOFT)], narrate(k, intro)))
    for ep, mod in eps:
        segs.append(("card", [(f"Episode {ep['number']}", 44, GOLD), (ep["title"], 72, CREAM)],
                     narrate(k, f"Episode {ep['number']}. {ep['title']}."), ep))
        for i, cap in enumerate(ep["captions"]):
            segs.append(("scene", (ep, mod.SCENES[i], cap, i), narrate(k, cap)))
        closing = (f"Today's value is {ep['value_name']}, {ep['value_meaning']}. "
                   f"{ep['card_lesson']} Talk about it: {ep['question']}")
        segs.append(("value", ep, narrate(k, closing)))
    segs.append(("card", [("Thank you for watching", 64, CREAM), ("Subscribe for a new story every day", 40, GOLD),
                          (BLOG, 30, SOFT)], narrate(k, "Thank you for watching. Subscribe for a new story every day.")))

    clips = [np.concatenate([s[2], pause]) for s in segs]
    clips[-1] = np.concatenate([clips[-1], np.zeros(int(SR * 1.5), np.float32)])
    voice = np.concatenate(clips)
    if music.available():  # each scene's mood from its episode; cards are calm, value cards inspirational
        segs_m = []
        for sg, c in zip(segs, clips):
            if sg[0] == "scene":
                e, i = sg[1][0], sg[1][3]
                mood = (e.get("moods") or [])[i] if i < len(e.get("moods") or []) else "calm"
            else:
                mood = "inspirational" if sg[0] == "value" else "calm"
            segs_m.append((mood, len(c)))
        mix = voice + music.bed(segs_m, voice)
    else:
        mix = voice + tanpura(len(voice))
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    tag = f"long-{first}-{last}"
    wav = out_dir / f"{tag}.wav"
    sf.write(wav, mix, SR)

    ff = None
    if not PREVIEW:
        ff = subprocess.Popen([
            "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out_dir / f"{tag}.mp4"),
        ], stdin=subprocess.PIPE)

    XF, prev, t0, chapters = 10, None, 0.0, []
    for si, (seg, clip) in enumerate(zip(segs, clips)):
        n = max(XF + 1, round(len(clip) / SR * FPS))
        kind = seg[0]
        if kind == "card":
            if len(seg) > 3:
                ep = seg[3]
                chapters.append((t0, f"Episode {ep['number']}: {ep['title']}"))
            gen = card(seg[1], n)
        elif kind == "scene":
            ep, fn, cap, i = seg[1]
            gen = scene_frames(ep, fn, cap, n, t0, 0.0, len(seg[2]) / SR, i)
        else:
            gen = value_frames(seg[1], n)
        if si == 0:
            chapters.append((0.0, "Introduction"))
        for j, f in enumerate(gen):
            if PREVIEW:
                if j in (0, n // 2):
                    f.save(out_dir / f"preview_{si:03d}_{j}.png")
                if j > n // 2:
                    break
                continue
            if prev is not None and j < XF:
                f = Image.blend(prev, f, (j + 1) / (XF + 1))
            ff.stdin.write(f.tobytes())
            last_f = f
        if not PREVIEW:
            prev = last_f
        t0 += n / FPS
    if ff:
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg failed")
    wav.unlink()

    def stamp(s):
        s = int(s)
        return f"{s // 60}:{s % 60:02d}"
    titles = ", ".join(ep["title"] for ep, _ in eps)
    desc = "\n\n".join([
        f"The full story of the {book} for kids, part {part}: {name}. Episodes {int(first)} to {int(last)} "
        f"of our animated retelling of the Valmiki {book}, with a moral value at the end of every episode.",
        "Chapters\n" + "\n".join(f"{stamp(t)} {label}" for t, label in chapters),
        f"Values in this part: " + ", ".join(f"{ep['value_name']} ({ep['value_meaning']})" for ep, _ in eps),
        f"Read every illustrated episode, with Words to know and questions for parents: https://{BLOG}/",
        "Subscribe for a new story every day.",
        f"#{book} #RamayanaForKids #Ramayan #MoralStoriesForKids #HinduStories #KidsStories",
    ])
    title = f"{book} for Kids Part {part}: {name} | Full Story (Episodes {int(first)} to {int(last)})"
    meta = {"title": title[:100], "description": desc,
            "tags": [f"{book} for kids", f"{book} full story for kids", "Ramayan story", f"{book} animated story",
                     "moral stories for kids", "Hindu stories for kids", "Lord Rama story", "Ramayan",
                     "bedtime stories", "Epic Tales Daily"],
            "seconds": round(t0, 1), "categoryId": "27", "madeForKids": False, "episodes": titles}
    (out_dir / f"{tag}.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print(f"Built {tag} ({t0 / 60:.1f} min)")


if __name__ == "__main__":
    a = sys.argv[1:]
    build(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else ROOT / "longform")
