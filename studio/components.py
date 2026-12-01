"""Reusable long-form components (design space 1920x1080).

Look: engineering documentary. Dark navy studio + grid for diagrams, realistic sky/water for places,
amber/orange highlights, white overlay text. Every animated element takes k (0..1).

Overlays (use where they help understanding or retention, never paragraphs of text):
  headline(...)    big kinetic word(s) centre screen        e.g. «ما تشوف قاعه؟»
  fact_card(...)   big number + caption                     e.g. «٣١٣ طن» / «وزن الأسطوانة الواحدة»
  place_tag(...)   lower-left place/date caption             e.g. «نيويورك · ١٨٧٠»
  label(...)       Arabic term + English term with leader    e.g. «الأساسات / Foundations»
  chip(...)        small amber tag
"""
import json
import math
import os
import random

import cairo
import numpy as np

from engine.iso import clamp, ease, ease_out, ease_back, seg, lerp, shade, mix, rrect, poly, np_to_surface
from .config import W, H, CX, CY
from .palette import (NAVY, NAVY2, PANEL, GRID, WHITE, MUTED, INK, AMBER, ORANGE, CYAN, RED, GREEN,
                      WATER, WATER_D, WATER_L, FOAM, SKY_TOP, SKY_HZ, DUSK_TOP, DUSK_MID, DUSK_HZ, SUN,
                      CONCRETE, CONCRETE_D, STEEL, STEEL_D, RUBBER, SAND, MUD, SILT, ROCK, LAND, LAND_HL, CAR_COLS,
                      TIMBER)
from .text import draw_text, measure

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ================================================================== backgrounds
_bg_cache = {}


def _noise(seed, amp=1.2):
    return np.random.default_rng(seed).normal(0, amp, (H, W, 1))


def _radial(c_out, c_in, seed, cx=CX, cy=CY - 60, rx=1250, ry=850, grid=False):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    k = np.clip(1 - d, 0, 1) ** 1.3
    c = np.array(c_out)[None, None, :] * (1 - k[..., None]) + np.array(c_in)[None, None, :] * k[..., None]
    c = c * 255 + _noise(seed)
    if grid:
        g = np.zeros((H, W))
        g[::60, :] = 1; g[:, ::60] = 1
        g[::300, :] = 2.2; g[:, ::300] = 2.2
        c += (np.array(GRID) * 255 - c) * (g * 0.035 * (0.4 + 0.6 * k))[..., None]
    c = np.clip(c, 0, 255).astype(np.uint8)
    return np_to_surface(np.dstack([c, np.full((H, W), 255, np.uint8)]))


def _vertical(stops, seed):
    ys = np.linspace(0, 1, H)
    cols = np.stack([np.interp(ys, [s[0] for s in stops], [s[1][ch] for s in stops]) for ch in range(3)], -1)
    c = np.repeat(cols[:, None, :], W, axis=1) * 255 + _noise(seed, 1.0)
    c = np.clip(c, 0, 255).astype(np.uint8)
    return np_to_surface(np.dstack([c, np.full((H, W), 255, np.uint8)]))


def background(ctx, kind="studio"):
    """'studio' (navy + grid, default for diagrams), 'dark' (navy, no grid), 'sky' (day),
    'dusk' (golden hour), 'underwater'."""
    if kind not in _bg_cache:
        _bg_cache[kind] = {
            "studio": lambda: _radial(NAVY, NAVY2, 1, grid=True),
            "dark": lambda: _radial(shade(NAVY, 0.8), NAVY, 2),
            "sky": lambda: _vertical([(0, SKY_TOP), (0.75, SKY_HZ), (1, SKY_HZ)], 3),
            "dusk": lambda: _vertical([(0, DUSK_TOP), (0.45, DUSK_MID), (0.62, DUSK_HZ), (1, DUSK_HZ)], 4),
            "underwater": lambda: _vertical([(0, shade(WATER, 1.1)), (0.5, WATER), (1, WATER_D)], 5),
        }[kind]()
    ctx.set_source_surface(_bg_cache[kind], 0, 0); ctx.paint()


def vignette(ctx, a=0.35):
    g = cairo.RadialGradient(CX, CY, 500, CX, CY, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()


# ================================================================== text overlays
def _pill(ctx, x0, y0, w, h, r, a, accent=AMBER, light=False):
    rrect(ctx, x0 + 4, y0 + 6, w, h, r); ctx.set_source_rgba(0, 0, 0, 0.25 * a); ctx.fill()
    rrect(ctx, x0, y0, w, h, r)
    ctx.set_source_rgba(*((0.97, 0.97, 0.97) if light else PANEL), 0.90 * a); ctx.fill()
    if accent:
        ctx.rectangle(x0, y0 + 12, 6, h - 24); ctx.set_source_rgba(*accent, a); ctx.fill()


def label(ctx, ar, en=None, x=CX, y=CY, k=1.0, size=42, anchor="c", target=None, accent=AMBER):
    """Term label: Arabic (bold, white) + optional English term (muted) on a dark pill.
    target=(tx, ty) adds a leader line + dot to the thing named."""
    if k <= 0:
        return
    a = ease(k)
    wa, ha = measure(ar, size)
    es = int(size * 0.6)
    we, he = measure(en, es, 500) if en else (0, 0)
    pw, ph = max(wa, we) + 56, ha + (he + 10 if en else 0) + 32
    x0 = x - pw / 2 if anchor == "c" else (x if anchor == "l" else x - pw)
    y0 = y - ph / 2 + (1 - a) * 14
    if target:
        tx, ty = target
        sx = min(max(tx, x0 + 24), x0 + pw - 24)
        sy = y0 + ph if ty > y0 + ph else y0
        ctx.set_source_rgba(*WHITE, 0.7 * a); ctx.set_line_width(2.5)
        ctx.move_to(sx, sy); ctx.line_to(tx, ty); ctx.stroke()
        ctx.arc(tx, ty, 9 * a, 0, 2 * math.pi); ctx.set_source_rgba(*accent, a); ctx.fill()
        ctx.arc(tx, ty, 18 * a, 0, 2 * math.pi); ctx.set_source_rgba(*accent, 0.25 * a); ctx.fill()
    _pill(ctx, x0, y0, pw, ph, 18, a, accent)
    cy_ar = y0 + 16 + ha / 2
    draw_text(ctx, ar, x0 + pw / 2, cy_ar, size, WHITE, 700, "c", a)
    if en:
        draw_text(ctx, en, x0 + pw / 2, cy_ar + ha / 2 + 10 + he / 2, es, MUTED, 500, "c", a)


def headline(ctx, text, k=1.0, y=CY, size=110, color=WHITE, accent=AMBER, sub=None, out=0.0):
    """Kinetic headline: pops in with a slight overshoot, amber underline sweeps; `out` 0..1 fades it."""
    if k <= 0 or out >= 1:
        return
    a = ease(k) * (1 - ease(out))
    sc = 0.86 + 0.14 * ease_back(clamp(k))
    ctx.save(); ctx.translate(CX, y); ctx.scale(sc, sc)
    w, h = measure(text, size, 800)
    # soft dark backing so it reads on any background
    g = cairo.RadialGradient(0, 0, 0, 0, 0, w * 0.75 + 80)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.22 * a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.arc(0, 0, w * 0.75 + 80, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    draw_text(ctx, text, 4, 5, size, (0, 0, 0), 800, "c", 0.35 * a)        # crisp drop shadow
    draw_text(ctx, text, 0, 0, size, color, 800, "c", a)
    u = ease_out(seg(k, 0.35, 1.0))
    ctx.rectangle(w / 2 - w * u, h / 2 + 18, w * u, 10); ctx.set_source_rgba(*accent, a); ctx.fill()
    if sub:
        draw_text(ctx, sub, 0, h / 2 + 70, int(size * 0.36), MUTED, 600, "c", a)
    ctx.restore()


def fact_card(ctx, big, caption, x=CX, y=CY, k=1.0, size=120, color=AMBER, out=0.0):
    """Big number + one-line caption on a dark card."""
    if k <= 0 or out >= 1:
        return
    a = ease(k) * (1 - ease(out))
    wb, hb = measure(big, size, 800)
    wc, hc = measure(caption, int(size * 0.32), 600)
    pw, ph = max(wb, wc) + 100, hb + hc + 80
    y0 = y - ph / 2 + (1 - ease_out(k)) * 30
    _pill(ctx, x - pw / 2, y0, pw, ph, 26, a, None)
    ctx.rectangle(x - pw / 2 + 40, y0 + ph - 14, (pw - 80) * ease_out(seg(k, 0.3, 1)), 5)
    ctx.set_source_rgba(*color, a); ctx.fill()
    draw_text(ctx, big, x, y0 + 30 + hb / 2, size, color, 800, "c", a)
    draw_text(ctx, caption, x, y0 + 44 + hb + hc / 2, int(size * 0.32), WHITE, 600, "c", a)


def place_tag(ctx, place, when=None, k=1.0, x=96, y=H - 210):
    """Lower-left location/date caption (documentary style)."""
    if k <= 0:
        return
    a = ease(k)
    s = place + (f"  –  {when}" if when else "")
    w, h = measure(s, 44, 700)
    ctx.rectangle(x, y - 40, 8, 80 * a); ctx.set_source_rgba(*AMBER, a); ctx.fill()
    ctx.save(); ctx.rectangle(x + 8, y - 60, (w + 60) * ease_out(k), 120); ctx.clip()
    rrect(ctx, x + 8, y - 36, w + 48, 72, 8); ctx.set_source_rgba(*PANEL, 0.85 * a); ctx.fill()
    draw_text(ctx, s, x + 32, y, 44, WHITE, 700, "l", a)
    ctx.restore()


def chip(ctx, text, x, y, k=1.0, col=AMBER, size=32):
    if k <= 0:
        return
    a = ease(k)
    w, h = measure(text, size, 700)
    rrect(ctx, x - w / 2 - 22, y - h / 2 - 12, w + 44, h + 24, (h + 24) / 2)
    ctx.set_source_rgba(*col, 0.95 * a); ctx.fill()
    draw_text(ctx, text, x, y, size, INK, 700, "c", a)


def big_number(ctx, s, x, y, k=1.0, size=120, color=AMBER, sub=None):
    if k <= 0:
        return
    a = ease(k)
    draw_text(ctx, s, x, y + (1 - a) * 20, size, color, 800, "c", a)
    if sub:
        draw_text(ctx, sub, x, y + size * 0.72 + (1 - a) * 20, int(size * 0.32), WHITE, 600, "c", a)


def chapter_card(ctx, num, title_ar, title_en=None, k=1.0):
    """Top-left chapter title (drawn automatically by the renderer)."""
    if k <= 0:
        return
    a = ease(k)
    x, y = 96, 70
    w = max(measure(title_ar, 60, 800)[0], measure(num, 34, 700)[0]) + 80
    ctx.save(); ctx.rectangle(x, y - 20, (w + 40) * ease_out(k), 200); ctx.clip()
    rrect(ctx, x, y, w + 20, 150 if title_en else 120, 12); ctx.set_source_rgba(*PANEL, 0.82 * a); ctx.fill()
    ctx.rectangle(x, y, 8, 150 if title_en else 120); ctx.set_source_rgba(*AMBER, a); ctx.fill()
    draw_text(ctx, num, x + 36, y + 32, 34, AMBER, 700, "l", a)
    draw_text(ctx, title_ar, x + 36, y + 82, 60, WHITE, 800, "l", a)
    if title_en:
        draw_text(ctx, title_en, x + 38, y + 128, 26, MUTED, 500, "l", a)
    ctx.restore()


def subtitle_line(ctx, words, gt, y=H - 80, size=40):
    """Burned-in review subtitles (drafts only; finals ship an SRT)."""
    if not words:
        return
    s = " ".join(w for w, *_ in words)
    w, h = measure(s, size)
    rrect(ctx, CX - w / 2 - 26, y - h / 2 - 14, w + 52, h + 28, 16)
    ctx.set_source_rgba(0, 0, 0, 0.62); ctx.fill()
    draw_text(ctx, s, CX, y, size, WHITE, 700, "c", 1.0)


# ================================================================== water & seabed (side section)
def _surf_y(x, y_surf, t, amp):
    return y_surf + amp * math.sin(x * 0.012 + t * 1.6) + amp * 0.5 * math.sin(x * 0.031 - t * 2.3)


def water_section(ctx, x0, x1, y_surf, y_bot, t, amp=6, alpha=1.0, rays=True):
    """Side-view water: animated surface, blue depth gradient, light rays, foam line."""
    n = max(16, int((x1 - x0) / 12))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    ctx.save()
    ctx.new_path(); ctx.move_to(x0, y_bot)
    for x in xs:
        ctx.line_to(x, _surf_y(x, y_surf, t, amp))
    ctx.line_to(x1, y_bot); ctx.close_path()
    g = cairo.LinearGradient(0, y_surf, 0, y_bot)
    g.add_color_stop_rgba(0, *shade(WATER, 1.15), 0.93 * alpha)
    g.add_color_stop_rgba(0.45, *WATER, 0.95 * alpha)
    g.add_color_stop_rgba(1, *WATER_D, 0.98 * alpha)
    ctx.set_source(g); ctx.fill_preserve(); ctx.clip()
    if rays:
        for i in range(6):
            cx = x0 + (x1 - x0) * ((i * 0.19 + 0.07 + 0.02 * math.sin(t * 0.4 + i)) % 1)
            ctx.move_to(cx - 28, y_surf); ctx.line_to(cx + 28, y_surf)
            ctx.line_to(cx + 150, y_bot); ctx.line_to(cx + 30, y_bot); ctx.close_path()
            ctx.set_source_rgba(*WATER_L, 0.07 * alpha); ctx.fill()
    ctx.restore()
    ctx.new_path()
    for i, x in enumerate(xs):
        (ctx.move_to if i == 0 else ctx.line_to)(x, _surf_y(x, y_surf, t, amp))
    ctx.set_source_rgba(*FOAM, 0.85 * alpha); ctx.set_line_width(4); ctx.stroke()


def seabed_layers(ctx, x0, x1, layers, seed=4, alpha=1.0):
    """Side-view strata. layers: [(top (number or f(x)), colour, 'sand'|'mud'|'rock'|None)] top->bottom."""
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
                ctx.set_source_rgba(*shade(col, 0.8), 0.55 * alpha); ctx.stroke()
        elif tex == "rock":
            for _ in range(int((x1 - x0) * 0.04)):
                x = rnd.uniform(x0, x1); y = rnd.uniform(f(x) + 10, min(g(x), H + 50))
                r = rnd.uniform(10, 34)
                pts = [(x + r * math.cos(a) * rnd.uniform(0.7, 1.1), y + r * 0.7 * math.sin(a) * rnd.uniform(0.7, 1.1))
                       for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
                poly(ctx, pts); ctx.set_source_rgba(*shade(col, rnd.choice((0.85, 1.15))), 0.7 * alpha); ctx.fill()
        ctx.restore()
        ctx.new_path(); ctx.move_to(xs[0], f(xs[0]))
        for x in xs[1:]:
            ctx.line_to(x, f(x))
        ctx.set_source_rgba(*shade(col, 0.7), 0.8 * alpha); ctx.set_line_width(3); ctx.stroke()


def wavy(y0, amp=14, freq=0.006, phase=0.0):
    return lambda x: y0 + amp * math.sin(x * freq + phase) + amp * 0.4 * math.sin(x * freq * 2.7 + phase * 1.3)


def bubbles(ctx, x, y_bottom, y_top, t, n=8, seed=0, alpha=0.6):
    rnd = random.Random(seed)
    for i in range(n):
        sp = rnd.uniform(60, 140); ph = rnd.uniform(0, 10); r = rnd.uniform(3, 8)
        yy = y_bottom - ((t * sp + ph * 40) % max(1, (y_bottom - y_top)))
        xx = x + 10 * math.sin(t * 2 + ph) + rnd.uniform(-20, 20)
        ctx.arc(xx, yy, r, 0, 2 * math.pi); ctx.set_source_rgba(*FOAM, alpha); ctx.set_line_width(2); ctx.stroke()


# ================================================================== vehicles, people, machines (flat side view)
def car(ctx, x, y, s=1.0, col=None, facing=1, glass=(0.55, 0.72, 0.85)):
    col = col or CAR_COLS[0]
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    ctx.new_path(); rrect(ctx, -60, -34, 120, 22, 8); ctx.set_source_rgb(*col); ctx.fill()
    ctx.new_path(); ctx.move_to(-34, -34); ctx.line_to(-22, -54); ctx.line_to(20, -54); ctx.line_to(38, -34); ctx.close_path()
    ctx.set_source_rgb(*shade(col, 0.88)); ctx.fill()
    ctx.new_path(); ctx.move_to(-26, -36); ctx.line_to(-18, -50); ctx.line_to(16, -50); ctx.line_to(30, -36); ctx.close_path()
    ctx.set_source_rgb(*glass); ctx.fill()
    ctx.rectangle(52, -30, 8, 6); ctx.set_source_rgb(*SUN); ctx.fill()
    for wx in (-36, 36):
        ctx.arc(wx, -10, 12, 0, 2 * math.pi); ctx.set_source_rgb(*RUBBER); ctx.fill()
        ctx.arc(wx, -10, 5, 0, 2 * math.pi); ctx.set_source_rgb(*STEEL); ctx.fill()
    ctx.restore()


def person(ctx, x, y, h=170, col=WHITE, alpha=1.0):
    if h < 1 or alpha <= 0:
        return
    s = h / 170
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*col, alpha)
    ctx.arc(0, -155, 14, 0, 2 * math.pi); ctx.fill()
    rrect(ctx, -16, -138, 32, 70, 12); ctx.fill()
    rrect(ctx, -15, -74, 12, 74, 6); ctx.fill(); rrect(ctx, 3, -74, 12, 74, 6); ctx.fill()
    ctx.restore()


def ship(ctx, x, y, s=1.0, facing=1, kind="container", hull=(0.17, 0.22, 0.30), t=0.0):
    """Side-view ship on waterline y (x = midships)."""
    ctx.save(); ctx.translate(x, y + 2 * math.sin(t * 1.3)); ctx.scale(s * facing, s)
    L = 520
    ctx.new_path(); ctx.move_to(-L / 2, -60); ctx.line_to(L / 2 + 30, -60); ctx.line_to(L / 2 - 10, 30)
    ctx.line_to(-L / 2 + 20, 30); ctx.close_path(); ctx.set_source_rgb(*hull); ctx.fill()
    ctx.rectangle(-L / 2 + 10, -2, L - 10, 8); ctx.set_source_rgb(*RED); ctx.fill()
    if kind == "container":
        cols = ((0.80, 0.25, 0.18), (0.20, 0.40, 0.65), (0.93, 0.70, 0.20), (0.30, 0.55, 0.35), (0.85, 0.85, 0.85))
        rnd = random.Random(7)
        for row in range(3):
            for i in range(9):
                ctx.rectangle(-L / 2 + 40 + i * 44, -60 - 30 * (row + 1), 42, 28)
                ctx.set_source_rgb(*rnd.choice(cols)); ctx.fill()
        ctx.rectangle(L / 2 - 120, -200, 70, 140); ctx.set_source_rgb(*WHITE); ctx.fill()
        for wy in (-190, -160):
            ctx.rectangle(L / 2 - 112, wy, 54, 10); ctx.set_source_rgb(*NAVY); ctx.fill()
    else:
        ctx.rectangle(-40, -110, 120, 50); ctx.set_source_rgb(*WHITE); ctx.fill()
    ctx.restore()


def crane_barge(ctx, x, y, s=1.0, boom=58, hook_drop=260, t=0.0, load=None):
    """Floating crane barge on waterline y. Returns the hook point; load(ctx, hx, hy) draws the load."""
    bob = 2 * math.sin(t * 1.1)
    ctx.save(); ctx.translate(x, y + bob); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-260, -50); ctx.line_to(260, -50); ctx.line_to(240, 26); ctx.line_to(-240, 26); ctx.close_path()
    ctx.set_source_rgb(*STEEL_D); ctx.fill()
    ctx.rectangle(-200, -110, 150, 60); ctx.set_source_rgb(*WHITE); ctx.fill()
    ctx.rectangle(-60, -150, 80, 100); ctx.set_source_rgb(*AMBER); ctx.fill()
    a = math.radians(boom)
    bx, by = -20 + 520 * math.cos(a), -150 - 520 * math.sin(a)
    ctx.set_line_width(10); ctx.set_source_rgb(*AMBER); ctx.move_to(-20, -150); ctx.line_to(bx, by); ctx.stroke()
    ctx.set_line_width(3)
    for i in range(12):
        f0, f1 = i / 12, (i + 1) / 12
        p0 = (-20 + (bx + 20) * f0, -150 + (by + 150) * f0); p1 = (-20 + (bx + 20) * f1, -150 + (by + 150) * f1)
        ctx.move_to(p0[0] - 10, p0[1] - 8); ctx.line_to(p1[0] + 10, p1[1] + 8)
    ctx.stroke()
    ctx.set_source_rgb(*RUBBER); ctx.set_line_width(2.5)
    ctx.move_to(-60, -150); ctx.line_to(bx, by); ctx.stroke()
    hx, hy = bx, by + hook_drop
    ctx.move_to(bx, by); ctx.line_to(hx, hy); ctx.stroke()
    ctx.rectangle(hx - 10, hy - 6, 20, 16); ctx.fill()
    ctx.restore()
    gx, gy = x + hx * s, y + bob + (hy + 10) * s
    if load:
        load(ctx, gx, gy)
    return gx, gy


# ================================================================== charts & comparisons
def bar_compare(ctx, bars, x, y_base, bar_w=160, gap=120, max_h=520, k=1.0, vmax=None):
    """bars: [(value, label_ar, colour)]."""
    vmax = vmax or max(b[0] for b in bars)
    n = len(bars)
    x0 = x - (n * bar_w + (n - 1) * gap) / 2
    for i, (v, lab, col) in enumerate(bars):
        kk = ease_out(clamp(k * 1.3 - i * 0.3))
        h = max_h * v / vmax * kk
        bx = x0 + i * (bar_w + gap)
        rrect(ctx, bx, y_base - h, bar_w, h + 0.01, 10); ctx.set_source_rgb(*col); ctx.fill()
        draw_text(ctx, lab, bx + bar_w / 2, y_base + 40, 36, WHITE, 700, "c", ease(k))


def icon_grid(ctx, n, x, y, cols, cell, draw_one, k=1.0):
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
    """Equirectangular map of a lon/lat box fitted into a screen rect.
    m = GeoMap((lon0, lat0, lon1, lat1), rect); m.draw(ctx, highlight={'SAU': LAND_HL}); m.pin(...); m.line(...)
    Animate zoom by interpolating boxes with lerp_box()."""

    def __init__(self, box, rect=(0, 0, W, H)):
        self.lon0, self.lat0, self.lon1, self.lat1 = box
        self.rx, self.ry, self.rw, self.rh = rect
        self.kx = math.cos(math.radians((self.lat0 + self.lat1) / 2))
        self.s = min(self.rw / ((self.lon1 - self.lon0) * self.kx), self.rh / (self.lat1 - self.lat0))
        self.cx_lon, self.cy_lat = (self.lon0 + self.lon1) / 2, (self.lat0 + self.lat1) / 2

    def p(self, lon, lat):
        return (self.rx + self.rw / 2 + (lon - self.cx_lon) * self.kx * self.s,
                self.ry + self.rh / 2 - (lat - self.cy_lat) * self.s)

    def _visible(self, ring):
        xs = [q[0] for q in ring]; ys = [q[1] for q in ring]
        return not (max(xs) < self.lon0 - 2 or min(xs) > self.lon1 + 2 or max(ys) < self.lat0 - 2 or min(ys) > self.lat1 + 2)

    def draw(self, ctx, land=LAND, sea=WATER, highlight=None, border=True, alpha=1.0, names=None):
        """names: {ISO3: (lon, lat)} draws Arabic country names at those points."""
        highlight = highlight or {}
        ctx.save()
        ctx.rectangle(self.rx, self.ry, self.rw, self.rh); ctx.clip()
        g = cairo.RadialGradient(CX, CY, 200, CX, CY, 1300)
        g.add_color_stop_rgb(0, *shade(sea, 1.08)); g.add_color_stop_rgb(1, *shade(sea, 0.7))
        ctx.rectangle(self.rx, self.ry, self.rw, self.rh); ctx.set_source(g); ctx.paint_with_alpha(alpha)
        for code, c in geo().items():
            col = highlight.get(code, land)
            for ring in c["rings"]:
                if not self._visible(ring):
                    continue
                ctx.new_path()
                for i, (lo, la) in enumerate(ring):
                    (ctx.move_to if i == 0 else ctx.line_to)(*self.p(lo, la))
                ctx.close_path()
                ctx.set_source_rgba(*col, alpha); ctx.fill_preserve()
                if border:
                    ctx.set_source_rgba(*shade(land, 0.7), 0.8 * alpha); ctx.set_line_width(1.6); ctx.stroke()
                else:
                    ctx.new_path()
        ctx.restore()
        for code, (lo, la) in (names or {}).items():
            x, y = self.p(lo, la)
            draw_text(ctx, geo()[code]["name_ar"], x, y, 40, shade(INK, 1.5), 700, "c", 0.75 * alpha)

    def pin(self, ctx, lon, lat, k=1.0, col=ORANGE, r=12):
        if k <= 0:
            return
        x, y = self.p(lon, lat)
        a = ease_out(k)
        ctx.arc(x, y, r * 2.4 * a, 0, 2 * math.pi); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill()
        ctx.arc(x, y, r * a, 0, 2 * math.pi); ctx.set_source_rgba(*col, a); ctx.fill()
        ctx.arc(x, y, r * 0.4 * a, 0, 2 * math.pi); ctx.set_source_rgba(*WHITE, a); ctx.fill()

    def line(self, ctx, pts, k=1.0, col=ORANGE, width=8, dashed=False):
        if k <= 0 or len(pts) < 2:
            return
        xy = [self.p(*q) for q in pts]
        segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(xy, xy[1:])]
        total = sum(segs) * clamp(k)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(*col); ctx.set_line_width(width)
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


# ================================================================== isometric vehicles
def iso_car(ctx, iso, x, y, z, col, along="x", L=64, Wd=30, alpha=1.0):
    """Small isometric car whose long axis follows world x (along='x') or y; (x, y) = centre, z = road."""
    from engine.iso import box
    glass = (0.24, 0.32, 0.40)
    if along == "x":
        box(ctx, iso, x - L / 2, y - Wd / 2, z, L, Wd, 11, col, alpha)
        box(ctx, iso, x - L * 0.22, y - Wd / 2 + 3, z + 11, L * 0.46, Wd - 6, 9, glass, alpha)
        box(ctx, iso, x - L * 0.2, y - Wd / 2 + 4, z + 20, L * 0.42, Wd - 8, 2.5, shade(col, 1.05), alpha)
    else:
        box(ctx, iso, x - Wd / 2, y - L / 2, z, Wd, L, 11, col, alpha)
        box(ctx, iso, x - Wd / 2 + 3, y - L * 0.22, z + 11, Wd - 6, L * 0.46, 9, glass, alpha)
        box(ctx, iso, x - Wd / 2 + 4, y - L * 0.2, z + 20, Wd - 8, L * 0.42, 2.5, shade(col, 1.05), alpha)


def iso_traffic(ctx, iso, t, x0, x1, lanes, z, n=3, speed=70, alpha=1.0):
    """Cars driving along world x between x0..x1. lanes: [(y, direction ±1), ...].
    Drawn back-to-front (smaller y lanes first, then by x) so overlaps stay correct."""
    cars = []
    span = x1 - x0
    for li, (ly, dirn) in enumerate(lanes):
        for k in range(n):
            u = ((k / n) + dirn * t * speed / span + li * 0.37) % 1.0
            cars.append((ly, x0 + span * u, CAR_COLS[(li * n + k) % len(CAR_COLS)]))
    for ly, x, col in sorted(cars, key=lambda c: (c[0] + c[1])):
        edge = min(1.0, (x - x0) / 40, (x1 - x) / 40)              # fade at the deck ends
        iso_car(ctx, iso, x, ly, z, col, alpha=alpha * max(0.0, edge))


# ================================================================== annotation helpers
def dim_line(ctx, p0, p1, text=None, k=1.0, col=None, size=34, offset=0, ticks=True):
    """Engineering dimension line between two screen points, grows with k; text centred above it."""
    if k <= 0:
        return
    col = col or AMBER
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    x0, y0, x1, y1 = x0 + nx * offset, y0 + ny * offset, x1 + nx * offset, y1 + ny * offset
    e = ease_out(k)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    ax, ay = mx + (x0 - mx) * e, my + (y0 - my) * e
    bx, by = mx + (x1 - mx) * e, my + (y1 - my) * e
    ctx.set_source_rgba(*col, ease(k)); ctx.set_line_width(4)
    ctx.move_to(ax, ay); ctx.line_to(bx, by); ctx.stroke()
    if ticks:
        for (px, py) in ((ax, ay), (bx, by)):
            ctx.move_to(px - nx * 16, py - ny * 16); ctx.line_to(px + nx * 16, py + ny * 16); ctx.stroke()
    if text:
        w, h = measure(text, size, 800)
        tx, ty = mx - nx * (h * 0.9 + 10), my - ny * (h * 0.9 + 10)
        rrect(ctx, tx - w / 2 - 14, ty - h / 2 - 8, w + 28, h + 16, 10)
        ctx.set_source_rgba(*PANEL, 0.85 * ease(k)); ctx.fill()
        draw_text(ctx, text, tx, ty, size, col, 800, "c", ease(k))


def gauge(ctx, x, y, r, value, label=None, k=1.0, col=None):
    """Round pressure gauge; value 0..1 sweeps the needle across 240°."""
    if k <= 0:
        return
    a = ease(k)
    col = col or AMBER
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*WHITE, a); ctx.fill()
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*STEEL_D, a); ctx.set_line_width(r * 0.12); ctx.stroke()
    a0, a1 = math.radians(150), math.radians(390)
    ctx.set_line_width(r * 0.08)
    ctx.arc(x, y, r * 0.72, a0, a0 + (a1 - a0) * 0.66); ctx.set_source_rgba(*GREEN, a); ctx.stroke()
    ctx.arc(x, y, r * 0.72, a0 + (a1 - a0) * 0.66, a1); ctx.set_source_rgba(*RED, a); ctx.stroke()
    for i in range(9):
        ang = a0 + (a1 - a0) * i / 8
        ctx.move_to(x + r * 0.84 * math.cos(ang), y + r * 0.84 * math.sin(ang))
        ctx.line_to(x + r * 0.94 * math.cos(ang), y + r * 0.94 * math.sin(ang))
    ctx.set_source_rgba(*INK, a); ctx.set_line_width(3); ctx.stroke()
    ang = a0 + (a1 - a0) * clamp(value)
    ctx.move_to(x, y); ctx.line_to(x + r * 0.78 * math.cos(ang), y + r * 0.78 * math.sin(ang))
    ctx.set_source_rgba(*col, a); ctx.set_line_width(r * 0.08); ctx.stroke()
    ctx.arc(x, y, r * 0.1, 0, 2 * math.pi); ctx.set_source_rgba(*INK, a); ctx.fill()
    if label:
        draw_text(ctx, label, x, y + r + 40, 32, WHITE, 700, "c", a)


def clock_dial(ctx, x, y, r, frac, k=1.0, col=None, text=None):
    """A dial whose filled wedge shows elapsed time (frac 0..1)."""
    if k <= 0:
        return
    a = ease(k)
    col = col or AMBER
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*PANEL, 0.9 * a); ctx.fill()
    ctx.move_to(x, y); ctx.arc(x, y, r * 0.86, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(frac)); ctx.close_path()
    ctx.set_source_rgba(*col, 0.85 * a); ctx.fill()
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(5); ctx.stroke()
    if text:
        draw_text(ctx, text, x, y + r + 44, 38, WHITE, 800, "c", a)


def mark(ctx, x, y, ok=True, k=1.0, r=46):
    """Green tick or red cross in a circle."""
    if k <= 0:
        return
    a = ease(k)
    ctx.arc(x, y, r * ease_back(clamp(k)), 0, 2 * math.pi); ctx.set_source_rgba(*(GREEN if ok else RED), a); ctx.fill()
    ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(r * 0.2); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok:
        ctx.move_to(x - r * 0.45, y); ctx.line_to(x - r * 0.1, y + r * 0.35); ctx.line_to(x + r * 0.5, y - r * 0.35)
    else:
        ctx.move_to(x - r * 0.38, y - r * 0.38); ctx.line_to(x + r * 0.38, y + r * 0.38)
        ctx.move_to(x + r * 0.38, y - r * 0.38); ctx.line_to(x - r * 0.38, y + r * 0.38)
    ctx.stroke(); ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def sepia(ctx, a=1.0):
    """Warm archival tint over everything drawn so far (history scenes)."""
    if a <= 0:
        return
    ctx.save(); ctx.set_operator(cairo.OPERATOR_HSL_COLOR)          # keep luminance, take warm hue
    ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0.62, 0.47, 0.30, a); ctx.fill(); ctx.restore()
    g = cairo.RadialGradient(CX, CY, 400, CX, CY, 1200)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.12, 0.07, 0.02, 0.45 * a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()


def split_line(ctx, x=CX, k=1.0):
    if k <= 0:
        return
    ctx.rectangle(x - 3, H * (1 - ease_out(k)) / 2, 6, H * ease_out(k)); ctx.set_source_rgba(*WHITE, 0.8); ctx.fill()


def inset(ctx, cx, cy, r, draw, k=1.0, ring_col=None):
    """Circular 'zoom bubble': draw(ctx, cx, cy, r) is clipped to the circle; pops in with k."""
    if k <= 0:
        return
    rr = r * ease_back(clamp(k))
    ctx.save()
    ctx.arc(cx + 6, cy + 10, rr, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.3 * ease(k)); ctx.fill()
    ctx.arc(cx, cy, rr, 0, 2 * math.pi); ctx.clip()
    draw(ctx, cx, cy, rr)
    ctx.restore()
    ctx.arc(cx, cy, rr, 0, 2 * math.pi); ctx.set_source_rgba(*(ring_col or WHITE), ease(k)); ctx.set_line_width(8); ctx.stroke()
