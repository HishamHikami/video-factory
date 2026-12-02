"""Arabic karaoke subtitles: Alexandria 700, ink on a cream pill at y≈1420, chunks of <=4 words,
RTL, the word being spoken in terracotta. Rendering is identical to the approved reference;
only the source of the word timings changed (real ElevenLabs alignment instead of estimates)."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

from .palette import CX, INK, CREAM, TERRA, FONT
from .iso import clamp, ease, ease_out, seg, rrect, np_to_surface

PUNCT = ("…", "،", ".", "؟", "!", "؛", ":")
SIZE, SPACING, PILL_Y = 68, 20, 1420
MAX_W = 940          # if a chunk is wider than this, the font shrinks (never happens with short chunks)


def chunk_words(words, max_words=4):
    """words: [(text, start, end), ...] -> [[text, start, end, chunk_id], ...].
    A chunk ends after punctuation or after `max_words` words."""
    out, chunk, n = [], 0, 0
    for (w, a, b, *rest) in words:
        out.append([w, a, b, chunk]); n += 1
        if w.endswith(PUNCT) or n >= max_words:
            chunk += 1; n = 0
    return out


def synthetic_words(beats):
    """Reference timing estimator: beats = [(start, end, text), ...]. Used for previews and for the
    pixel-identical acceptance test against the reference prototype."""
    words, chunk = [], 0
    for (a, b, s) in beats:
        toks = s.split()
        s0, s1 = a + 0.12, b - 0.3
        wts = [len(w) + 2 + (3 if w.endswith(PUNCT) else 0) for w in toks]
        tot = sum(wts); t = s0; n = 0
        for w, wt in zip(toks, wts):
            d = (s1 - s0) * wt / tot
            words.append([w, t, t + d * 0.85, chunk]); t += d; n += 1
            if w.endswith(PUNCT) or n >= 4:
                chunk += 1; n = 0
        if n:
            chunk += 1
    return words


class Subtitles:
    def __init__(self, chunked_words, font=FONT):
        """chunked_words: output of chunk_words() or synthetic_words()."""
        self.font_path = font
        self.chunks = {}
        for w in chunked_words:
            self.chunks.setdefault(w[3], []).append(w)
        self._fc, self._tc = {}, {}

    # -- font / glyph cache (same as reference)
    def sfont(self, size):
        if size not in self._fc:
            f = ImageFont.truetype(self.font_path, size, layout_engine=ImageFont.Layout.RAQM)
            vals = []
            for a in f.get_variation_axes():
                nm = a["name"] if isinstance(a["name"], str) else a["name"].decode()
                vals.append(700 if nm.lower().startswith("weight") else a.get("default", a["minimum"]))
            f.set_variation_by_axes(vals)
            self._fc[size] = f
        return self._fc[size]

    def word_surf(self, w, size, color):
        k = (w, size, color)
        if k not in self._tc:
            f = self.sfont(size)
            l, t, r, b = f.getbbox(w, direction="rtl", language="ar")
            pad = 20
            img = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
            ImageDraw.Draw(img).text((pad - l, pad - t), w, font=f,
                                     fill=tuple(int(c * 255) for c in color) + (255,),
                                     direction="rtl", language="ar")
            adv = f.getlength(w, direction="rtl", language="ar")
            self._tc[k] = (np_to_surface(np.array(img)), (l, t), pad, t, adv)
        return self._tc[k]

    def current(self, gt):
        cur = None
        for cid, ws in self.chunks.items():
            if ws[0][1] - 0.05 <= gt < ws[-1][2] + 0.22:
                cur = ws
        return cur

    def draw(self, ctx, gt):
        cur = self.current(gt)
        if cur is None:
            return
        size, sp = SIZE, SPACING
        items = [(w, a, a <= gt < b + 0.05) for (w, a, b, _) in cur]
        widths = [self.word_surf(w, size, INK)[4] for (w, a, act) in items]
        total = sum(widths) + sp * (len(items) - 1)
        while total > MAX_W and size > 44:                 # safety net for very long words
            size -= 4
            widths = [self.word_surf(w, size, INK)[4] for (w, a, act) in items]
            total = sum(widths) + sp * (len(items) - 1)
        py = PILL_Y
        a0 = ease(seg(gt, cur[0][1] - 0.05, cur[0][1] + 0.12))
        ctx.save()
        rrect(ctx, CX - total / 2 - 38, py - 10, total + 76, 120, 34)
        ctx.set_source_rgba(*CREAM, 0.92 * a0); ctx.fill()
        ctx.restore()
        x = CX + total / 2
        asc_y = py + 6 + (SIZE - size) * 0.5
        for (w, a, act), ww in zip(items, widths):
            x -= ww
            p = ease_out(seg(gt, a - 0.05, a + 0.15))
            col = TERRA if act else INK
            surf, (l, tt), pad, top, adv = self.word_surf(w, size, col)
            ctx.save()
            ctx.set_source_surface(surf, x - (pad - l), asc_y - (pad - tt) - (1 - p) * 10)
            ctx.paint_with_alpha((0.25 + 0.75 * p) * a0)
            ctx.restore()
            x -= sp
