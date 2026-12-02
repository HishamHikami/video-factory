"""Text for labels, chapter cards and subtitles (Alexandria; Arabic via raqm RTL, Latin LTR)."""
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.palette import FONT
from engine.iso import np_to_surface

_AR = re.compile(r"[؀-ۿ]")
_fonts, _surfs = {}, {}


def font(size, weight=700):
    k = (size, weight)
    if k not in _fonts:
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        vals = []
        for a in f.get_variation_axes():
            nm = a["name"] if isinstance(a["name"], str) else a["name"].decode()
            vals.append(weight if nm.lower().startswith("weight") else a.get("default", a["minimum"]))
        f.set_variation_by_axes(vals)
        _fonts[k] = f
    return _fonts[k]


def is_arabic(s):
    return bool(_AR.search(s))


def text_surface(s, size, color, weight=700):
    """-> (cairo surface, width, height, pad). Cached."""
    k = (s, size, tuple(round(c, 3) for c in color), weight)
    if k not in _surfs:
        f = font(size, weight)
        kw = dict(direction="rtl", language="ar") if is_arabic(s) else {}
        l, t, r, b = f.getbbox(s, **kw)
        pad = 12
        img = Image.new("RGBA", (max(1, r - l) + 2 * pad, max(1, b - t) + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((pad - l, pad - t), s, font=f,
                                 fill=tuple(int(c * 255) for c in color[:3]) + (255,), **kw)
        _surfs[k] = (np_to_surface(np.array(img)), r - l, b - t, pad)
    return _surfs[k]


def measure(s, size, weight=700):
    _, w, h, _ = text_surface(s, size, (0, 0, 0), weight)
    return w, h


def draw_text(ctx, s, x, y, size, color, weight=700, anchor="c", alpha=1.0):
    """anchor: 'c' centre, 'l' left edge, 'r' right edge (vertical is always centred on y)."""
    if alpha <= 0 or not s:
        return 0, 0
    surf, w, h, pad = text_surface(s, size, color, weight)
    x0 = x - w / 2 if anchor == "c" else (x if anchor == "l" else x - w)
    ctx.save()
    ctx.set_source_surface(surf, x0 - pad, y - h / 2 - pad)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    return w, h
