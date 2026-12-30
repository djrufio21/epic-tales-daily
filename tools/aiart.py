"""AI illustrations with Google's Gemini image models (Nano Banana). TEST ONLY: blog pictures still come from tools/epic.py.

Usage: GEMINI_API_KEY=... python tools/aiart.py aiart/request.json out_dir

Makes a reference sheet for each character (Nano Banana Pro), then the 7 scenes of an episode
(Nano Banana 2.1, fast and cheap), passing the sheets of the characters in each scene so faces stay the same.
Writes out_dir/log.txt with the models used and any errors, and contact sheets for review.
"""
import base64, json, os, pathlib, re, sys, time, urllib.request, urllib.error

API = "https://generativelanguage.googleapis.com/v1beta"
KEY = os.environ["GEMINI_API_KEY"]
root = pathlib.Path(__file__).resolve().parent.parent
log_lines = []


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log_lines.append(s)


def call(method, path, body=None):
    req = urllib.request.Request(f"{API}/{path}", method=method, headers={"Content-Type": "application/json", "x-goog-api-key": KEY},
                                 data=json.dumps(body).encode() if body else None)
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


DRY_RUN = False


def image_models():
    if DRY_RUN:
        return ["gemini-3-pro-image", "gemini-3.1-flash-image"]
    names, tok = [], ""
    while True:
        d = call("GET", "models?pageSize=200" + (f"&pageToken={tok}" if tok else ""))
        names += [m["name"].split("/")[-1] for m in d.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
        tok = d.get("nextPageToken")
        if not tok: break
    return sorted(n for n in names if "image" in n)


def pick(models, kind):
    """kind 'pro' or 'fast'. Prefers the newest stable-looking name."""
    def ver(n): return [int(x) for x in re.findall(r"\d+", n)]
    if kind == "pro":
        c = [m for m in models if "pro" in m]
    else:
        c = [m for m in models if "flash" in m and "lite" not in m] or [m for m in models if "nano-banana" in m and "pro" not in m]
    c.sort(key=lambda n: (ver(n), "preview" not in n))
    return c[-1] if c else None


def generate(model, prompt, refs=(), aspect="5:4"):
    if DRY_RUN:  # free test: a plain placeholder picture, nothing sent to Google
        import io
        from PIL import Image
        w, h = (900, 1200) if aspect == "3:4" else (1152, 928)
        buf = io.BytesIO(); Image.new("RGB", (w, h), "#d5c4a1").save(buf, "JPEG")
        return buf.getvalue(), "image/jpeg"
    parts = [{"inline_data": {"mime_type": "image/png" if r.suffix == ".png" else "image/jpeg", "data": base64.b64encode(r.read_bytes()).decode()}} for r in refs]
    parts.append({"text": prompt})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE", "TEXT"], "imageConfig": {"aspectRatio": aspect}}}
    for attempt in range(3):
        try:
            d = call("POST", f"models/{model}:generateContent", body)
            for p in d.get("candidates", [{}])[0].get("content", {}).get("parts", []):
                inl = p.get("inlineData") or p.get("inline_data")
                if inl: return base64.b64decode(inl["data"]), inl.get("mimeType", "image/png")
            log("  no image returned:", json.dumps(d)[:400])
        except urllib.error.HTTPError as e:
            log(f"  HTTP {e.code}:", e.read().decode()[:400])
        time.sleep(5 * (attempt + 1))
    return None, None


def save(data, mime, stem):
    p = stem.with_suffix(".jpg" if "jpeg" in mime else ".png"); p.write_bytes(data); return p


def contact(paths, out, cols, labels):
    from PIL import Image, ImageDraw
    ims = [Image.open(p).convert("RGB") for p in paths]
    w = 520; ims = [im.resize((w, int(im.height * w / im.width))) for im in ims]
    h = max(im.height for im in ims) + 40; rows = (len(ims) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (w + 10) + 10, rows * (h + 10) + 10), "#fdf6e3"); d = ImageDraw.Draw(sh)
    for k, (im, lab) in enumerate(zip(ims, labels)):
        x, y = 10 + (k % cols) * (w + 10), 10 + (k // cols) * (h + 10)
        sh.paste(im, (x, y + 40)); d.text((x + 4, y + 10), lab, fill="#3b2414")
    sh.save(out)


def main():
    global DRY_RUN
    req = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((root / "aiart/characters.json").read_text())
    DRY_RUN = bool(req.get("dry_run"))
    if DRY_RUN: log("DRY RUN: placeholder pictures only, nothing sent to Google, no cost")
    models = image_models(); log("Image models available:", ", ".join(models))
    pro, fast = req.get("pro_model") or pick(models, "pro"), req.get("fast_model") or pick(models, "fast")
    log("Sheets model:", pro, "| Scenes model:", fast)
    counts = {"sheets": 0, "scenes": 0}
    sheets_dir = out / "sheets"; sheets_dir.mkdir(exist_ok=True)
    want = list(cfg["characters"]) if req.get("sheets") == "all" else req.get("sheets", [])
    sheets = {}
    for name in want:
        # "sheet_refs": {"VALI": ["SUGRIVA"]} sends those repo sheets with the prompt, for a look alike character.
        srefs = [r for r in (next(iter(sorted((root / "aiart/sheets").glob(f"{n}.*"))), None) for n in req.get("sheet_refs", {}).get(name, [])) if r]
        log("Sheet", name, "| reference sheets:", ", ".join(r.name for r in srefs) or "none")
        sprompt = f'{cfg["sheet"]} {cfg["characters"][name]} {cfg["style"]}'
        if DRY_RUN: log("  prompt:", sprompt)
        data, mime = generate(pro, sprompt, srefs, aspect="3:4")
        if data: sheets[name] = save(data, mime, sheets_dir / name); counts["sheets"] += 1
    # Sheets already in the repo are reused when a character was not redrawn.
    for p in (root / "aiart/sheets").glob("*.*"):
        sheets.setdefault(p.stem, p)
    if sheets: contact([sheets[n] for n in sheets], out / "sheets_contact.png", 5, list(sheets))
    def run_episode(ep, only, dest):
        scenes = json.loads((root / f"aiart/episodes/{ep}.json").read_text())["scenes"]
        made = []
        for i, sc in enumerate(scenes, 1):
            if only and i not in only:
                continue
            refs = [sheets[c] for c in sc["chars"] if c in sheets]
            who = " ".join(f"The character in reference image {k + 1} is {c.title()}: keep exactly the same face, skin colour, hair, crown and clothes." for k, c in enumerate(c for c in sc["chars"] if c in sheets))
            log(f"Episode {ep} scene {i}", sc["chars"])
            data, mime = generate(fast, f'{who} Scene: {sc["prompt"]} Landscape picture for a storybook, characters fully inside the frame with faces clearly visible. {cfg["style"]}', refs)
            if data: made.append(save(data, mime, dest / f"{i:02d}"))
        if made: contact(made, dest / "scenes_contact.png", 4, [p.stem for p in made])
        return len(made)

    if req.get("batch"):  # several episodes in one run, each to out/eps/NNN with its own log
        for job in req["batch"]:
            ep = job["episode"]; dest = out / "eps" / ep; dest.mkdir(parents=True, exist_ok=True)
            mark = len(log_lines)
            n = run_episode(ep, job.get("scenes"), dest); counts["scenes"] += n
            (dest / "log.txt").write_text("\n".join(log_lines[mark:] + [f"BILLED sheets=0 scenes={0 if DRY_RUN else n}"]) + "\n")
        counts["batch_scenes"] = counts.pop("scenes"); counts["scenes"] = 0  # billed in each episode's own log
    elif req.get("episode"):
        counts["scenes"] += run_episode(req["episode"], req.get("scenes"), out)
    if DRY_RUN: counts = {"sheets": 0, "scenes": 0}
    log(f"BILLED sheets={counts['sheets']} scenes={counts['scenes']}")  # read by tools/spend.py
    (out / "log.txt").write_text("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
