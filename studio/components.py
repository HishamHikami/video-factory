"""Reusable long-form visual components (16:9, design space 1920x1080).

Everything takes an appear/progress factor `k` (0..1) where it makes sense, so shots can
animate elements in and out without bookkeeping. All colours come from studio.palette.
"""
import json
import math
import os
import random

import cairo
import numpy as np

from engine.iso import (clamp, ease, ease_out, seg, lerp, shade, mix, rrect, poly, np_to_surface)
from .config import W, H, CX, CY
from .palette import (BG, BG2, INK, CREAM, TERRA, OLIVE, OLIVE_D, BRASS, BROWN, STEEL, RUBBER, SAND_D,
                      SEA, SEA_D, SEA_L, MUD, SILT, ROCK, SAND, CONCRETE, ASPHALT, SKY, SKY2)
from .text import draw_text, measure

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ================================================================== backgrounds
_bg_cache = {}


def _radial_bg(c_out, c_in, cx=CX, cy=CY - 40, rx=1300, ry=900, seed=1):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    k = np.clip(1 - d, 0, 1) ** 1.4
    c = np.array(c_out)[None, None, :] * (1 - k[..., None]) + np.array(c_in)[None, None, :] * k[..., None]
    c = c * 255 + np.random.default_rng(seed).normal(0, 1.2, (H, W, 1))
    c = np.clip(c, 0, 255).astype(np.uint8)
    return np_to_surface(np.dstack([c, np.full((H, W), 255, np.uint8)]))


def _vertical_bg(stops, seed=2):
    """stops: [(y_frac, colour), ...] top -> bottom."""
    ys = np.linspace(0, 1, H)
    cols = np.zeros((H, 3))
    for ch in range(3):
        cols[:, ch] = np.interp(ys, [s[0] for s in stops], [s[1][ch] for s in stops])
    c = np.repeat(cols[:, None, :], W, axis=1) * 255 + np.random.default_rng(seed).normal(0, 1.0, (H, W, 1))
    c = np.clip(c, 0, 255).astype(np.uint8)
    return np_to_surface(np.dstack([c, np.full((H, W), 255, np.uint8)]))


def background(ctx, kind="sand"):
    """'sand' (default studio look), 'underwater', 'sky', 'dark'."""
    if kind not in _bg_cache:
        if kind == "sand":
            _bg_cache[kind] = _radial_bg(BG, BG2)
        elif kind == "underwater":
            _bg_cache[kind] = _vertical_bg([(0, shade(SEA, 1.08)), (0.55, SEA), (1, SEA_D)])
        elif kind == "sky":
            _bg_cache[kind] = _vertical_bg([(0, SKY), (0.7, SKY2), (1, shade(SKY2, 0.92))])
        elif kind == "dark":
            _bg_cache[kind] = _radial_bg(shade(INK, 0.9), shade(INK, 1.5))
        else:
            raise ValueError(kind)
    ctx.set_source_surface(_bg_cache[kind], 0, 0); ctx.paint()


# ================================================================== text components
def label(ctx, ar, en=None, x=CX, y=CY, k=1.0, size=44, anchor="c", target=None, accent=TERRA):
    """Cream pill with an Arabic term (bold) and optional small English term underneath.
    target=(tx, ty) draws a thin leader line + dot to the thing being named."""
    if k <= 0:
        return
    a = ease(k)
    wa, ha = measure(ar, size)
    we, he = measure(en, int(size * 0.6), 500) if en else (0, 0)
    pw = max(wa, we) + 56
    ph = ha + (he + 10 if en else 0) + 34
    x0 = x - pw / 2 if anchor == "c" else (x if anchor == "l" else x - pw)
    y0 = y - ph / 2 + (1 - a) * 14
    if target:
        tx, ty = target
        sx = min(max(tx, x0 + 20), x0 + pw - 20)
        sy = y0 + ph if ty > y0 + ph else y0
        ctx.set_source_rgba(*INK, 0.55 * a); ctx.set_line_width(2.5)
        ctx.move_to(sx, sy); ctx.line_to(tx, ty); ctx.stroke()
        ctx.arc(tx, ty, 7, 0, 2 * math.pi); ctx.set_source_rgba(*accent, a); ctx.fill()
    ctx.save()
    rrect(ctx, x0 + 3, y0 + 5, pw, ph, 22); ctx.set_source_rgba(*INK, 0.10 * a); ctx.fill()
    rrect(ctx, x0, y0, pw, ph, 22); ctx.set_source_rgba(*CREAM, 0.95 * a); ctx.fill()
    ctx.rectangle(x0, y0 + 14, 6, ph - 28); ctx.set_source_rgba(*accent, a); ctx.fill()
    ctx.restore()
    cy_ar = y0 + 17 + ha / 2
    draw_text(ctx, ar, x0 + pw / 2, cy_ar, size, INK, 700, "c", a)
    if en:
        draw_text(ctx, en, x0 + pw / 2, cy_ar + ha / 2 + 10 + he / 2, int(size * 0.6), shade(INK, 1.9), 500, "c", a)


def big_number(ctx, s, x, y, k=1.0, size=120, color=TERRA, sub=None):
    """Large headline number (e.g. '٣١٣ طن') with optional small caption under it."""
    if k <= 0:
        return
    a = ease(k)
    draw_text(ctx, s, x, y + (1 - a) * 20, size, color, 800, "c", a)
    if sub:
        draw_text(ctx, sub, x, y + size * 0.72 + (1 - a) * 20, int(size * 0.32), INK, 600, "c", a)


def chapter_card(ctx, num, title_ar, title_en=None, k=1.0):
    """Lower-left chapter title. k: 0..1 in, then call with 1-k to animate out."""
    if k <= 0:
        return
    a = ease(k)
    x, y = 110, 70
    ctx.set_source_rgba(*TERRA, a); ctx.rectangle(x, y, 10, 150 * a); ctx.fill()
    draw_text(ctx, num, x + 40, y + 34, 40, TERRA, 800, "l", a)
    draw_text(ctx, title_ar, x + 40, y + 92, 64, INK, 800, "l", a)
    if title_en:
        draw_text(ctx, title_en, x + 42, y + 142, 28, shade(INK, 1.9), 500, "l", a)


def subtitle_line(ctx, words, gt, y=H - 92, size=42):
    """Burned-in review subtitles (drafts only; finals ship an SRT). words: [(w, s, e)]."""
    if not words:
        return
    s = " ".join(w for w, *_ in words)
    w, h = measure(s, size)
    rrect(ctx, CX - w / 2 - 28, y - h / 2 - 16, w + 56, h + 32, 20)
    ctx.set_source_rgba(*INK, 0.72); ctx.fill()
    draw_text(ctx, s, CX, y, size, CREAM, 700, "c", 1.0)


# ================================================================== water & seabed (side section)
def water_section(ctx, x0, x1, y_surf, y_bot, t, amp=6, depth_fade=True, alpha=1.0):
    """Side-view water body: animated surface line, depth gradient, faint light shafts."""
    ctx.save()
    ctx.new_path(); ctx.move_to(x0, y_bot)
    n = max(16, int((x1 - x0) / 12))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        yy = y_surf + amp * math.sin(x * 0.012 + t * 1.6) + amp * 0.5 * math.sin(x * 0.031 - t * 2.3)
        ctx.line_to(x, yy)
    ctx.line_to(x1, y_bot); ctx.close_path()
    g = cairo.LinearGradient(0, y_surf, 0, y_bot)
    g.add_color_stop_rgba(0, *shade(SEA, 1.12), 0.92 * alpha)
    g.add_color_stop_rgba(1, *(SEA_D if depth_fade else SEA), 0.96 * alpha)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.clip()
    # light shafts
    for i in range(5):
        cx = x0 + (x1 - x0) * ((i * 0.23 + 0.1 + 0.02 * math.sin(t * 0.4 + i)) % 1)
        ctx.move_to(cx - 30, y_surf); ctx.line_to(cx + 30, y_surf)
        ctx.line_to(cx + 140, y_bot); ctx.line_to(cx + 20, y_bot); ctx.close_path()
        ctx.set_source_rgba(*SEA_L, 0.06 * alpha); ctx.fill()
    ctx.restore()
    # surface highlight line
    ctx.new_path()
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        yy = y_surf + amp * math.sin(x * 0.012 + t * 1.6) + amp * 0.5 * math.sin(x * 0.031 - t * 2.3)
        (ctx.move_to if i == 0 else ctx.line_to)(x, yy)
    ctx.set_source_rgba(*SEA_L, 0.9 * alpha); ctx.set_line_width(4); ctx.stroke()


def seabed_layers(ctx, x0, x1, layers, seed=4, alpha=1.0):
    """Side-view strata. layers: [(top_fn_or_y, colour, texture)] from top to bottom, the last one
    extends to the frame bottom. top may be a number or f(x)->y. texture: 'sand' | 'mud' | 'rock' | None."""
    rnd = random.Random(seed)
    for i, (top, col, tex) in enumerate(layers):
        f = top if callable(top) else (lambda x, v=top: v)
        nxt = layers[i + 1][0] if i + 1 < len(layers) else None
        g = (nxt if callable(nxt) else (lambda x, v=nxt: v)) if nxt is not None else (lambda x: H + 400)
        n = max(12, int((x1 - x0) / 20))
        xs = [x0 + (x1 - x0) * j / n for j in range(n + 1)]
        ctx.new_path(); ctx.move_to(xs[0], f(xs[0]))
        for x in xs[1:]:
            ctx.line_to(x, f(x))
        for x in reversed(xs):
            ctx.line_to(x, g(x))
        ctx.close_path()
        ctx.set_source_rgba(*col, alpha); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        if tex == "sand":
            for _ in range(int((x1 - x0) * 0.35)):
                x = rnd.uniform(x0, x1); y = rnd.uniform(f(x), min(g(x), H + 50))
                ctx.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi)
                ctx.set_source_rgba(*shade(col, rnd.choice((0.8, 1.15))), 0.6 * alpha); ctx.fill()
        elif tex == "mud":
            ctx.set_line_width(3)
            for _ in range(int((x1 - x0) * 0.12)):
                x = rnd.uniform(x0, x1); y = rnd.uniform(f(x) + 6, min(g(x), H + 50))
                ctx.move_to(x, y); ctx.line_to(x + rnd.uniform(14, 40), y + rnd.uniform(-2, 2))
                ctx.set_source_rgba(*shade(col, 0.82), 0.55 * alpha); ctx.stroke()
        elif tex == "rock":
            for _ in range(int((x1 - x0) * 0.04)):
                x = rnd.uniform(x0, x1); y = rnd.uniform(f(x) + 10, min(g(x), H + 50))
                r = rnd.uniform(10, 34)
                pts = [(x + r * math.cos(a) * rnd.uniform(0.7, 1.1), y + r * 0.7 * math.sin(a) * rnd.uniform(0.7, 1.1))
                       for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
                poly(ctx, pts); ctx.set_source_rgba(*shade(col, rnd.choice((0.85, 1.12))), 0.7 * alpha); ctx.fill()
        ctx.restore()
        # boundary line
        ctx.new_path(); ctx.move_to(xs[0], f(xs[0]))
        for x in xs[1:]:
            ctx.line_to(x, f(x))
        ctx.set_source_rgba(*shade(col, 0.7), 0.8 * alpha); ctx.set_line_width(3); ctx.stroke()


def wavy(y0, amp=14, freq=0.006, phase=0.0):
    """Helper for natural-looking layer boundaries: returns f(x)->y."""
    return lambda x: y0 + amp * math.sin(x * freq + phase) + amp * 0.4 * math.sin(x * freq * 2.7 + phase * 1.3)


def bubbles(ctx, x, y_bottom, y_top, t, n=8, seed=0, alpha=0.6):
    rnd = random.Random(seed)
    for i in range(n):
        sp = rnd.uniform(60, 140); ph = rnd.uniform(0, 10); r = rnd.uniform(3, 8)
        yy = y_bottom - ((t * sp + ph * 40) % max(1, (y_bottom - y_top)))
        xx = x + 10 * math.sin(t * 2 + ph) + rnd.uniform(-20, 20)
        ctx.arc(xx, yy, r, 0, 2 * math.pi); ctx.set_source_rgba(*SEA_L, alpha); ctx.set_line_width(2); ctx.stroke()


# ================================================================== vehicles, people, machines (flat side view)
def car(ctx, x, y, s=1.0, col=TERRA, facing=1):
    """Flat side-view car, (x, y) = centre of the wheels' ground line."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    ctx.new_path(); rrect(ctx, -60, -34, 120, 22, 8); ctx.set_source_rgb(*col); ctx.fill()
    ctx.new_path(); ctx.move_to(-34, -34); ctx.line_to(-22, -54); ctx.line_to(20, -54); ctx.line_to(38, -34); ctx.close_path()
    ctx.set_source_rgb(*shade(col, 0.9)); ctx.fill()
    ctx.new_path(); ctx.move_to(-26, -36); ctx.line_to(-18, -50); ctx.line_to(16, -50); ctx.line_to(30, -36); ctx.close_path()
    ctx.set_source_rgb(*shade(SKY, 0.9)); ctx.fill()
    for wx in (-36, 36):
        ctx.arc(wx, -10, 12, 0, 2 * math.pi); ctx.set_source_rgb(*RUBBER); ctx.fill()
        ctx.arc(wx, -10, 5, 0, 2 * math.pi); ctx.set_source_rgb(*STEEL); ctx.fill()
    ctx.restore()


def person(ctx, x, y, h=170, col=INK, alpha=1.0):
    """Simple standing figure for scale; (x, y) = feet."""
    s = h / 170
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*col, alpha)
    ctx.arc(0, -155, 14, 0, 2 * math.pi); ctx.fill()
    rrect(ctx, -16, -138, 32, 70, 12); ctx.fill()
    rrect(ctx, -15, -74, 12, 74, 6); ctx.fill(); rrect(ctx, 3, -74, 12, 74, 6); ctx.fill()
    ctx.restore()


def ship(ctx, x, y, s=1.0, facing=1, kind="container", hull=BROWN, t=0.0):
    """Side-view ship sitting on the waterline y (x = midships)."""
    ctx.save(); ctx.translate(x, y + 2 * math.sin(t * 1.3)); ctx.scale(s * facing, s)
    L = 520
    ctx.new_path(); ctx.move_to(-L / 2, -60); ctx.line_to(L / 2 + 30, -60); ctx.line_to(L / 2 - 10, 30)
    ctx.line_to(-L / 2 + 20, 30); ctx.close_path(); ctx.set_source_rgb(*hull); ctx.fill()
    ctx.rectangle(-L / 2 + 10, -2, L - 10, 8); ctx.set_source_rgb(*TERRA); ctx.fill()     # boot stripe
    if kind == "container":
        cols = (TERRA, BRASS, OLIVE, CREAM, SAND_D, OLIVE_D)
        rnd = random.Random(7)
        for row in range(3):
            for i in range(9):
                cx = -L / 2 + 40 + i * 44
                ctx.rectangle(cx, -60 - 30 * (row + 1), 42, 28); ctx.set_source_rgb(*rnd.choice(cols)); ctx.fill()
        ctx.rectangle(L / 2 - 120, -200, 70, 140); ctx.set_source_rgb(*CREAM); ctx.fill()   # bridge house
        for wy in (-190, -160):
            ctx.rectangle(L / 2 - 112, wy, 54, 10); ctx.set_source_rgb(*INK); ctx.fill()
    else:  # tug / workboat
        ctx.rectangle(-40, -110, 120, 50); ctx.set_source_rgb(*CREAM); ctx.fill()
    ctx.restore()


def crane_barge(ctx, x, y, s=1.0, boom=58, hook_drop=260, t=0.0, load=None):
    """Floating crane barge on waterline y. boom: boom angle (deg). load(ctx, hx, hy) draws the hung object.
    Returns the hook point (screen)."""
    ctx.save(); ctx.translate(x, y + 2 * math.sin(t * 1.1)); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-260, -50); ctx.line_to(260, -50); ctx.line_to(240, 26); ctx.line_to(-240, 26); ctx.close_path()
    ctx.set_source_rgb(*shade(OLIVE_D, 1.05)); ctx.fill()
    ctx.rectangle(-200, -110, 150, 60); ctx.set_source_rgb(*CREAM); ctx.fill()
    ctx.rectangle(-60, -150, 80, 100); ctx.set_source_rgb(*BRASS); ctx.fill()      # crane house
    a = math.radians(boom)
    bx, by = -20 + 520 * math.cos(a), -150 - 520 * math.sin(a)
    # lattice boom
    ctx.set_line_width(10); ctx.set_source_rgb(*BRASS)
    ctx.move_to(-20, -150); ctx.line_to(bx, by); ctx.stroke()
    ctx.set_line_width(3)
    for i in range(12):
        f0, f1 = i / 12, (i + 1) / 12
        p0 = (-20 + (bx + 20) * f0, -150 + (by + 150) * f0); p1 = (-20 + (bx + 20) * f1, -150 + (by + 150) * f1)
        ctx.move_to(p0[0] - 10, p0[1] - 8); ctx.line_to(p1[0] + 10, p1[1] + 8)
    ctx.stroke()
    ctx.set_source_rgb(*INK); ctx.set_line_width(2.5)
    ctx.move_to(-60, -150); ctx.line_to(bx, by); ctx.stroke()          # luffing line
    hx, hy = bx, by + hook_drop
    ctx.move_to(bx, by); ctx.line_to(hx, hy); ctx.stroke()             # hoist line
    ctx.rectangle(hx - 10, hy - 6, 20, 16); ctx.fill()
    ctx.restore()
    gx, gy = x + hx * s, y + 2 * math.sin(t * 1.1) + (hy + 10) * s
    if load:
        load(ctx, gx, gy)
    return gx, gy


# ================================================================== charts & comparisons
def bar_compare(ctx, bars, x, y_base, bar_w=160, gap=120, max_h=520, k=1.0, vmax=None):
    """bars: [(value, label_ar, colour)]. Grows with k. Labels sit under each bar."""
    vmax = vmax or max(b[0] for b in bars)
    n = len(bars)
    x0 = x - (n * bar_w + (n - 1) * gap) / 2
    for i, (v, lab, col) in enumerate(bars):
        kk = ease_out(clamp(k * 1.3 - i * 0.3))
        h = max_h * v / vmax * kk
        bx = x0 + i * (bar_w + gap)
        rrect(ctx, bx, y_base - h, bar_w, h + 0.01, 10); ctx.set_source_rgb(*col); ctx.fill()
        draw_text(ctx, lab, bx + bar_w / 2, y_base + 40, 36, INK, 700, "c", ease(k))


def icon_grid(ctx, n, x, y, cols, cell, draw_one, k=1.0, order="row"):
    """Fill a grid with n icons (scale comparisons: 'that's 200 cars'). draw_one(ctx, cx, cy)."""
    shown = int(n * clamp(k))
    for i in range(shown):
        r, c = divmod(i, cols)
        draw_one(ctx, x + c * cell, y + r * cell)


# ================================================================== maps
_GEO = None


def geo():
    global _GEO
    if _GEO is None:
        with open(os.path.join(ROOT, "assets", "geo", "countries.json"), encoding="utf-8") as f:
            _GEO = json.load(f)
    return _GEO


class GeoMap:
    """Equirectangular map of a lon/lat box fitted into a screen rectangle.

    m = GeoMap((lon0, lat0, lon1, lat1), rect=(x, y, w, h))
    m.draw(ctx, highlight={'SAU': TERRA}); m.pin(ctx, lon, lat); m.line(ctx, [(lon, lat), ...], dashed=True)
    Zoom/pan by changing the box over time (lerp the four numbers)."""

    def __init__(self, box, rect=(0, 0, W, H)):
        self.lon0, self.lat0, self.lon1, self.lat1 = box
        self.rx, self.ry, self.rw, self.rh = rect
        latc = math.radians((self.lat0 + self.lat1) / 2)
        self.kx = math.cos(latc)
        # fit (keep aspect): degrees -> pixels
        sx = self.rw / ((self.lon1 - self.lon0) * self.kx)
        sy = self.rh / (self.lat1 - self.lat0)
        self.s = min(sx, sy)
        self.cx_lon = (self.lon0 + self.lon1) / 2
        self.cy_lat = (self.lat0 + self.lat1) / 2

    def p(self, lon, lat):
        return (self.rx + self.rw / 2 + (lon - self.cx_lon) * self.kx * self.s,
                self.ry + self.rh / 2 - (lat - self.cy_lat) * self.s)

    def _visible(self, ring):
        xs = [q[0] for q in ring]; ys = [q[1] for q in ring]
        pad = 2
        return not (max(xs) < self.lon0 - pad or min(xs) > self.lon1 + pad or
                    max(ys) < self.lat0 - pad or min(ys) > self.lat1 + pad)

    def draw(self, ctx, land=SAND, sea=SEA, highlight=None, border=True, alpha=1.0):
        highlight = highlight or {}
        ctx.save()
        ctx.rectangle(self.rx, self.ry, self.rw, self.rh); ctx.clip()
        ctx.rectangle(self.rx, self.ry, self.rw, self.rh); ctx.set_source_rgba(*sea, alpha); ctx.fill()
        for code, c in geo().items():
            col = highlight.get(code, land)
            for ring in c["rings"]:
                if not self._visible(ring):
                    continue
                ctx.new_path()
                for i, (lo, la) in enumerate(ring):
                    x, y = self.p(lo, la)
                    (ctx.move_to if i == 0 else ctx.line_to)(x, y)
                ctx.close_path()
                ctx.set_source_rgba(*col, alpha); ctx.fill_preserve()
                if border:
                    ctx.set_source_rgba(*shade(land, 0.72), 0.8 * alpha); ctx.set_line_width(1.6); ctx.stroke()
                else:
                    ctx.new_path()
        ctx.restore()

    def pin(self, ctx, lon, lat, k=1.0, col=TERRA, r=12):
        if k <= 0:
            return
        x, y = self.p(lon, lat)
        a = ease_out(k)
        ctx.arc(x, y, r * 2.2 * a, 0, 2 * math.pi); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill()
        ctx.arc(x, y, r * a, 0, 2 * math.pi); ctx.set_source_rgba(*col, a); ctx.fill()
        ctx.arc(x, y, r * 0.4 * a, 0, 2 * math.pi); ctx.set_source_rgba(*CREAM, a); ctx.fill()

    def line(self, ctx, pts, k=1.0, col=TERRA, width=8, dashed=False):
        """Polyline through (lon, lat) points, drawn progressively with k."""
        if k <= 0 or len(pts) < 2:
            return
        xy = [self.p(*q) for q in pts]
        segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(xy, xy[1:])]
        total = sum(segs) * clamp(k)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgb(*col); ctx.set_line_width(width)
        if dashed:
            ctx.set_dash([width * 2.2, width * 1.6])
        ctx.move_to(*xy[0]); acc = 0
        for (a, b), L in zip(zip(xy, xy[1:]), segs):
            if acc + L >= total:
                f = (total - acc) / L if L else 0
                ctx.line_to(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); break
            ctx.line_to(*b); acc += L
        ctx.stroke(); ctx.set_dash([]); ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def lerp_box(b0, b1, k):
    return tuple(lerp(a, b, k) for a, b in zip(b0, b1))
