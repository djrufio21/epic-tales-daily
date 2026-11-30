"""Free motion for AI illustrated scenes (see tools/aiart.py), used by Shorts and full-story videos.

Each picture is split once into a background and its people (a free cut out model, rembg).
The gap behind the people is filled in, then every frame the people gently breathe and sway,
thought bubbles and other floating shapes bob, and the people drift a little against the
background as the camera moves, which gives the flat picture depth. Nothing is sent to any
paid service, and the blog pictures never change.
"""
import math, pathlib

import numpy as np
from PIL import Image

SCENE_W, SCENE_H = 1000, 860
ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "aimotion"
_SCENES = {}
_SESSION = []


def _crop(im):
    """Cut the picture to the 1000x860 shape of the scene space, keeping the middle."""
    w, h = im.size
    ar = SCENE_W / SCENE_H
    if w / h > ar:
        nw = round(h * ar)
        return im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    nh = round(w / ar)
    return im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))


def _mask(im, path):
    CACHE.mkdir(parents=True, exist_ok=True)
    key = CACHE / f"{path.parent.parent.name}_{path.stem}_mask.png"
    if key.exists():
        return Image.open(key).convert("L")
    from rembg import remove, new_session
    if not _SESSION:
        _SESSION.append(new_session("isnet-general-use"))
    m = remove(im, session=_SESSION[0], only_mask=True).convert("L")
    m.save(key)
    return m


class Scene:
    def __init__(self, path):
        import cv2
        path = pathlib.Path(path)
        img = _crop(Image.open(path).convert("RGB"))
        soft = np.array(_mask(img, path))
        self.size = img.size
        W, H = self.size
        hard = (soft > 110).astype(np.uint8)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(hard, 8)
        rgb = np.array(img)
        # Fill in behind the people so nothing shows through when they move.
        hole = cv2.dilate(hard, np.ones((15, 15), np.uint8))
        small = 0.5
        bg_s = cv2.inpaint(cv2.resize(rgb, None, fx=small, fy=small), cv2.resize(hole, None, fx=small, fy=small,
                           interpolation=cv2.INTER_NEAREST), 9, cv2.INPAINT_TELEA)
        bg = rgb.copy()
        filled = cv2.resize(bg_s, (W, H))
        bg[hole > 0] = filled[hole > 0]
        self.bg = Image.fromarray(bg)
        self.parts = []
        grow = np.ones((7, 7), np.uint8)
        for k in range(1, n):
            x, y, w, h, area = stats[k]
            if area < 0.004 * W * H:
                continue
            region = cv2.dilate((lab == k).astype(np.uint8), grow)
            alpha = np.where(region > 0, soft, 0).astype(np.uint8)
            pad = 24
            x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad)
            piece = Image.fromarray(np.dstack([rgb[y0:y1, x0:x1], alpha[y0:y1, x0:x1]]), "RGBA")
            standing = (y + h) > 0.78 * H  # touches the floor: a person. Otherwise it floats.
            self.parts.append((piece, x0, y0, standing, len(self.parts) * 1.9))

    def frame(self, t, k):
        """The scene at t seconds into it, with the camera move k (0 to 1) of the way through."""
        out = self.bg.copy()
        drift = (k - 0.5) * 16  # people move a little more than the background: depth
        for piece, x0, y0, standing, ph in self.parts:
            pw, h = piece.size
            if standing:
                breath = 1 + 0.009 * math.sin(2 * math.pi * t / 3.2 + ph)
                sway = 3.0 * math.sin(2 * math.pi * t / 4.4 + ph)
                # Feet stay put: the body grows a hair taller as it breathes in and leans with the sway.
                moved = piece.transform(piece.size, Image.AFFINE,
                                        (1, sway / h, -sway, 0, 1 / breath, h * (1 - 1 / breath)),
                                        resample=Image.BICUBIC)
                out.paste(moved, (round(x0 + drift), y0), moved)
            else:
                bob = 6 * math.sin(2 * math.pi * t / 3.6 + ph)
                out.paste(piece, (round(x0 + drift * 1.5), round(y0 + bob)), piece)
        return out


def card(path, t, k, width):
    """The moving scene laid out like the blog picture (1080x940 with a 40 px border), at the given width."""
    path = str(path)
    if path not in _SCENES:
        _SCENES[path] = Scene(path)
    sc = width / 1080
    pic = _SCENES[path].frame(t, k).resize((round(1000 * sc), round(860 * sc)), Image.BILINEAR)
    out = Image.new("RGB", (width, round(940 * sc)), (253, 246, 227))
    out.paste(pic, (round(40 * sc), round(40 * sc)))
    return out
