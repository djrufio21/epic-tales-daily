"""Gentle animation for the YouTube Shorts.

The blog pictures are never touched: this module only changes how the kit in
epic.py draws while a Short is being rendered. Call `install()` once before an
episode's scenes.py is loaded, then set `animate.NOW` (seconds) before calling a
scene function, and each person, tree, flame, star and so on is drawn at that
moment of its little loop.

Motion rules (respect for sacred figures): small and calm. People breathe and
blink; joyful people (arms up) bounce lightly; trees sway; flames flicker;
holy light pulses; flowers fall; Ganga's streams flow; demons hover.
"""
import math, re, subprocess

import epic

NOW = 0.0
_ORIG = {}


def _phase(*nums):
    """A steady pseudo random phase from a figure's position, so figures move out of step."""
    h = 0
    for n in nums:
        h = (h * 131 + int(float(n) * 7)) % 100003
    return (h % 1000) / 1000.0


def _wave(period, phase):
    return math.sin(2 * math.pi * (NOW / period + phase))


EYES = '<circle cx="-12" cy="-40" r="4" fill="#2b1b12"/><circle cx="12" cy="-40" r="4" fill="#2b1b12"/>'
SHUT = ('<path d="M-16,-40 Q-12,-37 -8,-40 M8,-40 Q12,-37 16,-40" stroke="#2b1b12" '
        'stroke-width="3" fill="none" stroke-linecap="round"/>')


def person(x, y, s=1, **kw):
    g = _ORIG["person"](x, y, s, **kw)
    p = _phase(x, y, s)
    # Blink for 0.14 s roughly every 3.5 to 5 seconds, each figure on its own beat.
    period = 3.5 + 1.5 * p
    if (NOW + p * period) % period < 0.14:
        g = g.replace(EYES, SHUT)
    feet = y + 120 * s
    breathe = 1 + 0.012 * _wave(3.2, p)
    lift = 0.0
    if kw.get("arms") == "up2":  # joy and celebration: a light bounce
        lift = -6 * s * max(0.0, _wave(0.9, p))
    return (f'<g transform="translate(0,{lift:.2f}) translate({x},{feet}) scale(1,{breathe:.4f}) '
            f'translate({-x},{-feet})">{g}</g>')


def tree(x, y, r=70, c="#6aa84f"):
    g = _ORIG["tree"](x, y, r, c)
    a = 1.2 * _wave(4.5, _phase(x, y))
    return f'<g transform="rotate({a:.2f} {x} {y + r * 1.5})">{g}</g>'


def spark(x, y, r=12, c="#f7dc6f"):
    g = _ORIG["spark"](x, y, r, c)
    k = 0.75 + 0.3 * (0.5 + 0.5 * _wave(1.6, _phase(x, y)))
    return f'<g transform="translate({x},{y}) scale({k:.3f}) translate({-x},{-y})">{g}</g>'


def fire(x, y, s=1):
    g = _ORIG["fire"](x, y, s)
    p = _phase(x, y)
    k = 1 + 0.06 * _wave(0.45, p) + 0.03 * _wave(0.23, p + 0.3)
    base = y + 0 * s
    return f'<g transform="translate({x},{base}) scale(1,{k:.3f}) translate({-x},{-base})">{g}</g>'


def halo(x, y, r=120, c="#fff6c9"):
    g = _ORIG["halo"](x, y, r, c)
    k = 1 + 0.035 * _wave(2.4, _phase(x, y))
    return f'<g transform="translate({x},{y}) scale({k:.3f}) translate({-x},{-y})">{g}</g>'


def demon(x, y, s=1):
    g = _ORIG["demon"](x, y, s)
    d = 5 * s * _wave(2.0, _phase(x, y))
    return f'<g transform="translate(0,{d:.2f})">{g}</g>'


def astra(x, y, s=1, angle=0):
    g = _ORIG["astra"](x, y, s, angle)
    d = 6 * s * _wave(1.8, _phase(x, y))
    return f'<g transform="translate(0,{d:.2f})">{g}</g>'


def soundwaves(x, y, s=1, flip=False):
    g = _ORIG["soundwaves"](x, y, s, flip)
    o = 0.55 + 0.45 * (0.5 + 0.5 * _wave(0.6, _phase(x, y)))
    return f'<g opacity="{o:.2f}">{g}</g>'


def wind(x, y, s=1, flip=False, c="#d6eaf8"):
    g = _ORIG["wind"](x, y, s, flip, c)
    d = 14 * _wave(1.4, _phase(x, y)) * (-1 if flip else 1)
    return f'<g transform="translate({d:.2f},0)">{g}</g>'


def bunting(y, sag, n=13):
    g = _ORIG["bunting"](y, sag, n)
    d = 3 * _wave(2.2, _phase(y, sag))
    return f'<g transform="translate(0,{d:.2f})">{g}</g>'


def flower_rain(n=22, seed=8, top=20, bottom=420):
    g = _ORIG["flower_rain"](n, seed, top, bottom)
    span = bottom - top + 60
    d = (NOW * 45) % span
    cid = f"fr{seed}"
    return (f'<clipPath id="{cid}"><rect x="0" y="0" width="1000" height="{bottom + 40}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><g transform="translate(0,{d:.1f})">{g}</g>'
            f'<g transform="translate(0,{d - span:.1f})">{g}</g></g>')


def ganga_fall(x, top=0, bottom=300, w=90):
    g = _ORIG["ganga_fall"](x, top, bottom, w)
    off = -(NOW * 120) % 60
    return g.replace('stroke="#d6eaf8" stroke-width="4"',
                     f'stroke="#d6eaf8" stroke-width="4" stroke-dasharray="34 26" stroke-dashoffset="{off:.1f}"')


def horse(x, y, s=1, flip=False, **kw):
    g = _ORIG["horse"](x, y, s, flip, **kw)
    d = 3 * s * _wave(0.7, _phase(x, y))
    return f'<g transform="translate(0,{d:.2f})">{g}</g>'


PATCHES = dict(person=person, tree=tree, spark=spark, fire=fire, halo=halo, demon=demon,
               astra=astra, soundwaves=soundwaves, wind=wind, bunting=bunting,
               flower_rain=flower_rain, ganga_fall=ganga_fall, horse=horse)


def install():
    """Swap in the moving versions. Must run before an episode's scenes.py is imported."""
    for name, fn in PATCHES.items():
        if name not in _ORIG and hasattr(epic, name):
            _ORIG[name] = getattr(epic, name)
            setattr(epic, name, fn)


def render_png(scene_svg, width=1080):
    """Render a scene (the blog picture layout) to PNG bytes at the given width."""
    svg = epic.blogcard(scene_svg)
    out = subprocess.run(["rsvg-convert", "-w", str(width), "-f", "png"], input=svg.encode(),
                         capture_output=True, check=True)
    return out.stdout
