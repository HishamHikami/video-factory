"""Long-form studio engine. Shot files do:  from studio import *

Design space is always 1920x1080 (CX, CY = 960, 540). Reuses the isometric kit from engine.iso
(box, prism, cylinder, tube, gear, spring, arrows, rings...) re-centred for 16:9.
"""
import math, random                      # noqa: F401,E401
import cairo                             # noqa: F401
import engine.iso as _iso
from engine.iso import *                 # noqa: F401,F403
from .config import W, H, CX, CY         # noqa: F401  (overrides the TikTok constants)
from .palette import *                   # noqa: F401,F403
from .text import draw_text, measure     # noqa: F401
from .components import *                # noqa: F401,F403


class Iso(_iso.Iso):
    @classmethod
    def centred(cls, x, y, z, s=1.0, at=(CX, CY)):
        """World point (x, y, z) projected exactly to `at` (default: frame centre)."""
        return cls(at[0] - (x - y) * _iso.C30 * s, at[1] - (x + y) * _iso.S30 * s + z * s, s)


def cam(ctx, fx, fy, z):
    """Zoom by z about the frame centre so design point (fx, fy) lands at the centre."""
    ctx.translate(CX, CY); ctx.scale(z, z); ctx.translate(-fx, -fy)


def focus_mask(ctx, draw, r_in=500, r_out=900, c=(CX, CY)):
    _iso.focus_mask(ctx, draw, r_in, r_out, c)


SHOTS = {}
SFX = {}


def shot(name, transition="fade", bg="studio"):
    """Register a shot function  fn(ctx, t, d, s)  under an id used in episode.json."""
    def deco(fn):
        fn.shot_id, fn.transition, fn.bg = name, transition, bg
        SHOTS[name] = fn
        return fn
    return deco


def shot_sfx(name):
    """Register sound events for a shot:  fn(track, s)  with s.start = global start time."""
    def deco(fn):
        SFX[name] = fn
        return fn
    return deco


def cut_at(t, s, words, lead=0.15):
    """Edit list by spoken words: segment 0 starts at 0, segment i at the word words[i-1] (minus `lead`).
    Returns (index, time into segment, segment length). One composition per segment = pacing."""
    def _t(w):                                   # "word#n" = nth occurrence (0-based) of a repeated word
        if "#" in w:
            needle, n = w.rsplit("#", 1)
            return s.at(needle, nth=int(n))
        return s.at(w)
    times = [0.0] + [max(0.0, _t(w) - lead) for w in words]
    i = max(j for j, x in enumerate(times) if x <= t)
    end = next((x for x in times[i + 1:] if x > times[i]), s.d)
    return i, t - times[i], end - times[i]


def punch(ctx, tl, dur, amount=0.05, c=(CX, CY)):
    """Constant slow push-in across a segment (keeps every frame alive between cuts)."""
    z = 1 + amount * min(1.0, tl / max(dur, 0.01))
    ctx.translate(*c); ctx.scale(z, z); ctx.translate(-c[0], -c[1])


def replay(ctx, s, shot_id, t):
    """Draw another shot of the same episode at its scene time t (recaps, callbacks)."""
    for o in s.ep.shots:
        if o.id == shot_id:
            fn = SHOTS[shot_id]
            t = t(o) if callable(t) else t
            ctx.save(); background(ctx, getattr(fn, "bg", "studio")); fn(ctx, t, o.d, o); ctx.restore()
            return o
    raise KeyError(shot_id)


def cam_pt(fx, fy, z, x, y):
    """Where scene point (x, y) lands on screen under cam(ctx, fx, fy, z) — for labels/targets
    drawn after ctx.restore()."""
    return CX + (x - fx) * z, CY + (y - fy) * z
