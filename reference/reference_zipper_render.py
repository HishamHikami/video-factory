"""Everyday Engineering — isometric style. #1 Zipper (v3). Subtitles only (Alexandria)."""
import cairo, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
CX, CY = 540, 900

BG = (0.925, 0.871, 0.784)
BG2 = (0.965, 0.929, 0.867)
INK = (0.17, 0.13, 0.11)
CREAM = (0.98, 0.955, 0.90)
TERRA = (0.78, 0.36, 0.22)
OLIVE = (0.45, 0.47, 0.29)
OLIVE_D = (0.33, 0.35, 0.20)
BRASS = (0.86, 0.66, 0.33)
BROWN = (0.35, 0.22, 0.15)

FONT = os.path.expanduser("~/fonts/Alexandria[wght].ttf")
_KEEP = []


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t); return t * t * (3 - 2 * t)


def ease_io(t):
    t = clamp(t); return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t):
    t = clamp(t); return 1 - (1 - t) ** 3


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def shade(c, k):
    return tuple(clamp(v * k) for v in c)


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def np_to_surface(arr):
    a = arr[..., 3:4].astype(np.uint16)
    rgb = (arr[..., :3].astype(np.uint16) * a // 255).astype(np.uint8)
    bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], arr[..., 3]]).copy()
    _KEEP.append(bgra)
    h, w = bgra.shape[:2]
    return cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, w, h, w * 4)


# ---------------- subtitles ----------------
SCRIPT = [
    (0.0, 3.4, "كل يوم تسكّره… بس عمرك فكّرت كيف يشتغل السحّاب؟"),
    (3.4, 8.2, "فيه صفّين أسنان، وكل صف متقدّم على الثاني بنصّ خطوة."),
    (8.2, 14.4, "وكل سنّ فوقه بروز، وتحته تجويف… البروز يدخل في تجويف السنّ اللي جنبه، وينقفل."),
    (14.4, 21.0, "وراس السحّاب قناة على شكل Y، يضغط الصفّين على بعض… فكل سنّ يركب في مكانه."),
    (21.0, 26.5, "قطع بسيطة… وهندسة ذكية. تابعنا عشان تعرف الهندسة اللي ورا الأشياء اليومية."),
]
PUNCT = ("…", "،", ".", "؟")


def build_words():
    words, chunk = [], 0
    for (a, b, s) in SCRIPT:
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


WORDS = build_words()
CHUNKS = {}
for w in WORDS:
    CHUNKS.setdefault(w[3], []).append(w)

_fc = {}


def sfont(size):
    if size not in _fc:
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        vals = []
        for a in f.get_variation_axes():
            nm = a["name"] if isinstance(a["name"], str) else a["name"].decode()
            vals.append(700 if nm.lower().startswith("weight") else a.get("default", a["minimum"]))
        f.set_variation_by_axes(vals)
        _fc[size] = f
    return _fc[size]


_tc = {}


def word_surf(w, size, color):
    k = (w, size, color)
    if k not in _tc:
        f = sfont(size)
        l, t, r, b = f.getbbox(w, direction="rtl", language="ar")
        pad = 20
        img = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((pad - l, pad - t), w, font=f, fill=tuple(int(c * 255) for c in color) + (255,),
                                 direction="rtl", language="ar")
        adv = f.getlength(w, direction="rtl", language="ar")
        _tc[k] = (np_to_surface(np.array(img)), (l, t), pad, t, adv)
    return _tc[k]


def subtitles(ctx, gt):
    cur = None
    for cid, ws in CHUNKS.items():
        if ws[0][1] - 0.05 <= gt < ws[-1][2] + 0.22:
            cur = ws
    if cur is None:
        return
    size, sp = 68, 20
    f = sfont(size)
    asc = -f.getbbox("ا", direction="rtl", language="ar")[1]
    items = []
    for (w, a, b, _) in cur:
        active = a <= gt < b + 0.05
        items.append((w, a, active))
    widths = [word_surf(w, size, INK)[4] for (w, a, act) in items]
    total = sum(widths) + sp * (len(items) - 1)
    # pill
    py = 1420
    a0 = ease(seg(gt, cur[0][1] - 0.05, cur[0][1] + 0.12))
    ctx.save()
    rrect(ctx, CX - total / 2 - 38, py - 10, total + 76, 120, 34)
    ctx.set_source_rgba(*CREAM, 0.92 * a0); ctx.fill()
    ctx.restore()
    x = CX + total / 2
    asc_y = py + 6
    for (w, a, act), ww in zip(items, widths):
        x -= ww
        p = ease_out(seg(gt, a - 0.05, a + 0.15))
        col = TERRA if act else INK
        surf, (l, tt), pad, top, adv = word_surf(w, size, col)
        ctx.save()
        ctx.set_source_surface(surf, x - (pad - l), asc_y - (pad - tt) - (1 - p) * 10)
        ctx.paint_with_alpha((0.25 + 0.75 * p) * a0)
        ctx.restore()
        x -= sp


# ---------------- background ----------------

def make_bg():
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - CX) / 900) ** 2 + ((yy - 860) / 1100) ** 2)
    k = np.clip(1 - d, 0, 1) ** 1.4
    c = np.array(BG)[None, None, :] * (1 - k[..., None]) + np.array(BG2)[None, None, :] * k[..., None]
    c = c * 255 + np.random.default_rng(1).normal(0, 1.2, (H, W, 1))
    c = np.clip(c, 0, 255).astype(np.uint8)
    return np_to_surface(np.dstack([c, np.full((H, W), 255, np.uint8)]))


BGS = None


def background(ctx):
    ctx.set_source_surface(BGS, 0, 0); ctx.paint()


# ---------------- isometric helpers ----------------
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))


class Iso:
    def __init__(self, ox, oy, s=1.0):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, x, y, z):
        return (self.ox + (x - y) * C30 * self.s, self.oy + (x + y) * S30 * self.s - z * self.s)


def poly(ctx, pts):
    ctx.new_path(); ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def box(ctx, iso, x0, y0, z0, dx, dy, dz, col, alpha=1.0, edge=True):
    x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
    P = iso.p
    faces = [
        ([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], shade(col, 0.80)),  # +y (left-front)
        ([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], shade(col, 0.62)),  # +x (right-front)
        ([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], shade(col, 1.08)),  # top
    ]
    for pts, c in faces:
        poly(ctx, pts)
        ctx.set_source_rgba(*c, alpha); ctx.fill_preserve()
        if edge:
            ctx.set_source_rgba(*shade(col, 0.42), 0.55 * alpha); ctx.set_line_width(1.2 * iso.s); ctx.stroke()
        else:
            ctx.new_path()


def circle_pts(iso, cx, cy, z, r, n=36):
    return [iso.p(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def cylinder(ctx, iso, cx, cy, z0, r, h, col, alpha=1.0):
    bot = circle_pts(iso, cx, cy, z0, r); top = circle_pts(iso, cx, cy, z0 + h, r)
    # side silhouette: use leftmost/rightmost points
    xs = [q[0] for q in bot]
    il, ir = xs.index(min(xs)), xs.index(max(xs))
    n = len(bot)
    # front arc of bottom from ir to il going through larger screen y
    arc = []
    i = ir
    # pick direction with larger y
    mid1 = bot[(ir + n // 4) % n][1]; mid2 = bot[(ir - n // 4) % n][1]
    step = 1 if mid1 > mid2 else -1
    while True:
        arc.append(bot[i])
        if i == il:
            break
        i = (i + step) % n
    side = arc + [top[il], top[ir]]
    poly(ctx, side)
    g = cairo.LinearGradient(top[il][0], 0, top[ir][0], 0)
    g.add_color_stop_rgba(0, *shade(col, 0.85), alpha); g.add_color_stop_rgba(1, *shade(col, 0.6), alpha)
    ctx.set_source(g); ctx.fill()
    poly(ctx, top); ctx.set_source_rgba(*shade(col, 1.1), alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(col, 0.45), 0.5 * alpha); ctx.set_line_width(1.2 * iso.s); ctx.stroke()


def shadow(ctx, cx, cy, rx, ry, a=0.16):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, *INK, a); g.add_color_stop_rgba(1, *INK, 0)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------- iso zipper ----------------
P_ = 40
TDX, TDY, TDZ = 19, 64, 11
TAPE_W = 120


def iso_zipper(ctx, iso, xmin, xmax, sep_fn, slider_x=None, ghost=0.0, hl=None, tilt=0):
    # tapes (strips sampled along x)
    for side in (-1, 1):
        step = 10
        x = xmin - 30
        while x < xmax + 30:
            s = sep_fn(x + step / 2) / 2
            y0 = (-TDY / 2 - s - TAPE_W + 16) if side < 0 else (TDY / 2 + s - 16)
            box(ctx, iso, x, y0, -4, step + 0.5, TAPE_W, 4, OLIVE, edge=False)
            x += step
        # tape edge stitch line
    teeth = []
    k0 = int(math.floor(xmin / P_)) - 1
    for k in range(k0, int(xmax / P_) + 2):
        for side, off, col in ((-1, 0, BRASS), (1, P_ / 2, TERRA)):
            x = k * P_ + off
            if xmin <= x <= xmax:
                s = sep_fn(x) / 2
                y0 = -TDY / 2 - side * 0 + (-s if side < 0 else s)
                y0 = -TDY / 2 + (-s if side < 0 else s)
                c = col
                if hl and (side, k) in hl:
                    c = shade(col, 1.18)
                teeth.append((x + y0, x, y0, c, side))
    teeth.sort(key=lambda q: q[0])
    for (_, x, y0, c, side) in teeth:
        box(ctx, iso, x - TDX / 2, y0, 0, TDX, TDY, TDZ, c)
        # bump dot on top near tip
        ty = y0 + (TDY - 12 if side < 0 else 12)
        poly(ctx, circle_pts(iso, x, ty, TDZ, 4.5, 16)); ctx.set_source_rgba(*shade(c, 0.7), 1); ctx.fill()
    if slider_x is not None:
        iso_slider(ctx, iso, slider_x, ghost)


def iso_slider(ctx, iso, sx, ghost=0.0):
    a = 1 - 0.62 * ghost
    # footprint trapezoid: wide end toward -x (open side)
    L = 150
    wide, narrow = 190, 112
    z0, z1 = -8, 26
    xo, xc = sx - L / 2, sx + L / 2

    def pts(z):
        return [iso.p(xo, -wide / 2, z), iso.p(xc, -narrow / 2, z), iso.p(xc, narrow / 2, z), iso.p(xo, wide / 2, z)]
    b, t = pts(z0), pts(z1)
    # visible side faces: +y side (b[3]-b[2]) and +x end (b[1]-b[2])
    for (i, j, k) in ((2, 3, 0.8), (1, 2, 0.62)):
        poly(ctx, [b[i], b[j], t[j], t[i]])
        ctx.set_source_rgba(*shade(BRASS, k * 0.92), a); ctx.fill_preserve()
        ctx.set_source_rgba(*shade(BRASS, 0.4), 0.6); ctx.set_line_width(1.5); ctx.stroke()
    poly(ctx, t)
    ctx.set_source_rgba(*shade(BRASS, 1.12), a); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(BRASS, 0.4), 0.7); ctx.set_line_width(1.5); ctx.stroke()
    if ghost > 0:
        ctx.set_source_rgba(*TERRA, ghost); ctx.set_line_width(5); ctx.set_dash([12, 8])
        ctx.move_to(*iso.p(xo + 4, -wide / 2 + 30, z1)); ctx.line_to(*iso.p(sx + 10, 0, z1))
        ctx.move_to(*iso.p(xo + 4, wide / 2 - 30, z1)); ctx.line_to(*iso.p(sx + 10, 0, z1))
        ctx.line_to(*iso.p(xc - 4, 0, z1)); ctx.stroke(); ctx.set_dash([])
    # pull tab (slab lying along +x, hinged at top centre)
    box(ctx, iso, sx - 8, -24, z1, 150, 48, 7, shade(BRASS, 0.95), alpha=a)
    poly(ctx, [iso.p(sx + 108, -9, z1 + 7.2), iso.p(sx + 132, -9, z1 + 7.2), iso.p(sx + 132, 9, z1 + 7.2), iso.p(sx + 108, 9, z1 + 7.2)])
    ctx.set_source_rgba(*BG, a); ctx.fill()


def sep_open(slider_x, rate=0.55, maxsep=220):
    def f(x):
        dd = (slider_x - 75) - x
        if dd <= 0:
            return 0
        return min(maxsep, dd * rate + 50 * clamp(dd / 60))
    return f


# ---------------- hook: trousers front ----------------

def trousers(ctx, zip_p):
    """Flat modern illustration, front of a person from chest to thighs. zip_p 0=open..1=closed."""
    # shirt
    ctx.new_path()
    ctx.move_to(220, -600); ctx.line_to(860, -600); ctx.line_to(880, 560); ctx.line_to(200, 560); ctx.close_path()
    ctx.set_source_rgb(*CREAM); ctx.fill()
    ctx.set_source_rgba(*INK, 0.08)
    ctx.move_to(540, -600); ctx.line_to(540, 560); ctx.set_line_width(3); ctx.stroke()
    for y in (200, 330, 460):
        ctx.arc(556, y, 7, 0, 2 * math.pi); ctx.set_source_rgb(*shade(CREAM, 0.85)); ctx.fill()
    # arms hint
    for sgn in (-1, 1):
        x = 540 + sgn * 370
        ctx.new_path(); rrect(ctx, x - 70, -600, 140, 1510, 70)
        ctx.set_source_rgb(*shade(CREAM, 0.9)); ctx.fill()
        ctx.new_path(); rrect(ctx, x - 60, 860, 120, 170, 60)
        ctx.set_source_rgb(0.80, 0.62, 0.48); ctx.fill()
    # trousers body
    ctx.new_path()
    ctx.move_to(205, 560); ctx.line_to(875, 560)
    ctx.curve_to(905, 900, 900, 1300, 880, 1900)
    ctx.line_to(590, 1900); ctx.line_to(555, 1180)
    ctx.curve_to(550, 1150, 530, 1150, 525, 1180)
    ctx.line_to(490, 1900); ctx.line_to(200, 1900)
    ctx.curve_to(180, 1300, 175, 900, 205, 560)
    ctx.close_path()
    ctx.set_source_rgb(*OLIVE); ctx.fill()
    # shading
    g = cairo.LinearGradient(200, 0, 880, 0)
    g.add_color_stop_rgba(0, *INK, 0.18); g.add_color_stop_rgba(0.35, *INK, 0)
    g.add_color_stop_rgba(0.7, *INK, 0); g.add_color_stop_rgba(1, *INK, 0.22)
    ctx.new_path(); ctx.rectangle(170, 560, 740, 1400); ctx.set_source(g)
    ctx.save()
    ctx.move_to(205, 560); ctx.line_to(875, 560); ctx.line_to(900, 1900); ctx.line_to(180, 1900); ctx.close_path(); ctx.clip()
    ctx.rectangle(170, 560, 740, 1400); ctx.set_source(g); ctx.fill()
    ctx.restore()
    # pockets
    ctx.set_source_rgb(*OLIVE_D); ctx.set_line_width(5)
    ctx.move_to(260, 640); ctx.curve_to(330, 660, 370, 760, 380, 860)
    ctx.move_to(820, 640); ctx.curve_to(750, 660, 710, 760, 700, 860)
    ctx.stroke()
    # belt
    ctx.new_path(); ctx.rectangle(200, 560, 680, 72); ctx.set_source_rgb(*BROWN); ctx.fill()
    for x in (300, 780):
        ctx.rectangle(x, 548, 26, 96); ctx.set_source_rgb(*OLIVE_D); ctx.fill()
    ctx.new_path(); rrect(ctx, 488, 552, 104, 88, 14); ctx.set_source_rgb(*BRASS); ctx.fill()
    ctx.new_path(); rrect(ctx, 504, 568, 72, 56, 9); ctx.set_source_rgb(*BROWN); ctx.fill()
    ctx.rectangle(500, 592, 44, 8); ctx.set_source_rgb(*BRASS); ctx.fill()
    # fly: zipper line from 640 to 940 at x=548
    ztop, zbot = 640, 950
    sy = zbot - (zbot - ztop - 22) * zip_p  # slider y
    # open V below?  zipper closes upward: closed below slider, open above
    open_h = sy - ztop
    if open_h > 4:
        ctx.new_path()
        w = min(54, open_h * 0.28)
        ctx.move_to(548 - w, ztop); ctx.line_to(548 + w, ztop); ctx.line_to(548, sy); ctx.close_path()
        ctx.set_source_rgb(*shade(CREAM, 0.88)); ctx.fill()
    # teeth
    for i in range(0, int((zbot - ztop) / 7)):
        y = ztop + i * 7
        if y < sy:
            fr = (sy - y) / max(1, open_h)
            off = min(54, open_h * 0.28) * fr
        else:
            off = 0
        for sgn, col in ((-1, BRASS), (1, TERRA)):
            yy = y + (3.5 if sgn > 0 else 0)
            ctx.rectangle(548 + sgn * off - 6, yy, 12, 3.6); ctx.set_source_rgb(*col); ctx.fill()
    # placket stitch (J curve)
    ctx.set_source_rgba(*OLIVE_D, 1); ctx.set_line_width(4); ctx.set_dash([10, 7])
    ctx.move_to(600, 640); ctx.line_to(600, 930); ctx.curve_to(600, 990, 560, 1010, 540, 1015); ctx.stroke(); ctx.set_dash([])
    # slider
    ctx.new_path(); rrect(ctx, 538, sy - 12, 20, 26, 5); ctx.set_source_rgb(*BRASS); ctx.fill()
    ctx.new_path(); rrect(ctx, 541, sy + 8, 14, 40, 7); ctx.set_source_rgb(*shade(BRASS, 0.85)); ctx.fill()
    ctx.arc(548, sy + 38, 3, 0, 2 * math.pi); ctx.set_source_rgb(*OLIVE_D); ctx.fill()


# ---------------- scenes ----------------

def cam(ctx, fx, fy, z):
    ctx.translate(CX, CY); ctx.scale(z, z); ctx.translate(-fx, -fy)


def sc_hook(ctx, t, d, gt):
    zp = ease_io(seg(t, 0.15, 1.1))
    z = 1.0 + 3.0 * ease_io(seg(t, 0.0, 2.2)) + 1.2 * ease(seg(t, 2.6, d))
    fy = 820 + 0 * z
    ctx.save()
    cam(ctx, 548, 760 + 40 * ease(seg(t, 0, 2.2)), z)
    trousers(ctx, zp)
    ctx.restore()


def sc_rows(ctx, t, d, gt):
    sep = 240 - 120 * ease_io(seg(t, 0.2, 1.6))
    iso = Iso(CX, CY - 20, 1.25 - 0.08 * ease(seg(t, 0, d)))
    shadow(ctx, CX, CY + 60, 520, 230, 0.12)
    hl = {(-1, 0), (1, 0)} if t > 2.0 else None
    iso_zipper(ctx, iso, -280, 280, lambda x: sep, hl=hl)
    a = ease(seg(t, 2.0, 2.6))
    if a > 0:
        # half-step marker: arrow along x between highlighted teeth
        s = sep / 2
        za = TDZ + 30
        p1 = iso.p(0, -s - TDY / 2 - 10, za); p2 = iso.p(P_ / 2, s + TDY / 2 + 10, za)
        q1 = iso.p(0, 0, za); q2 = iso.p(P_ / 2, 0, za)
        ctx.set_source_rgba(*INK, a); ctx.set_line_width(3)
        for (xa, ya, xb, yb) in ((0, -s - 4, 0, 0), (P_ / 2, s + 4, P_ / 2, 0)):
            ctx.set_dash([6, 5]); ctx.move_to(*iso.p(xa, ya, TDZ + 2)); ctx.line_to(*iso.p(xb, yb, za)); ctx.stroke(); ctx.set_dash([])
        ctx.set_source_rgba(*TERRA, a); ctx.set_line_width(6)
        ctx.move_to(*q1); ctx.line_to(*q2); ctx.stroke()
        for (q, r) in ((q1, q2), (q2, q1)):
            dx, dy = r[0] - q[0], r[1] - q[1]; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
            ctx.move_to(*q); ctx.line_to(q[0] + dx * 18 - dy * 10, q[1] + dy * 18 + dx * 10)
            ctx.line_to(q[0] + dx * 18 + dy * 10, q[1] + dy * 18 - dx * 10); ctx.close_path(); ctx.fill()


def big_tooth(ctx, iso, x0, y0, z0, col, alpha=1.0, pocket=False, side=-1):
    dx, dy, dz = 120, 300, 54
    if pocket:
        # pocket underneath (visible through ghost)
        cx, cy = x0 + dx / 2, y0 + (dy - 70 if side < 0 else 70)
        poly(ctx, circle_pts(iso, cx, cy, z0 + 2, 40)); ctx.set_source_rgba(*INK, 0.55 * alpha); ctx.fill()
    box(ctx, iso, x0, y0, z0, dx, dy, dz, col, alpha)
    cx, cy = x0 + dx / 2, y0 + (dy - 70 if side < 0 else 70)
    cylinder(ctx, iso, cx, cy, z0 + dz, 34, 26, col, alpha)


def sc_tooth(ctx, t, d, gt):
    iso = Iso(CX + 10, CY + 40, 1.35)
    shadow(ctx, CX, CY + 120, 420, 180, 0.14)
    # lower tooth (row A, brass) tip toward +y; upper tooth (row B) from +y side, sits on top overlapping head
    p = ease_io(seg(t, 1.8, 3.6))
    big_tooth(ctx, iso, -60, -230, 0, BRASS, 1.0, side=-1)
    gz = 54 + (1 - p) * 230
    gx = -60 + (1 - p) * 0
    ghost = 0.45 + 0.55 * ease(seg(t, 3.6, 4.2))
    big_tooth(ctx, iso, gx, -10, gz, TERRA, ghost, pocket=True, side=1)
    # pointer arcs: highlight bump then pocket
    a1 = ease(seg(t, 0.4, 0.9)) * (1 - ease(seg(t, 1.8, 2.2)))
    if a1 > 0:
        c = iso.p(0, 0, 54 + 40)
        ctx.set_source_rgba(*TERRA, a1); ctx.set_line_width(5)
        ctx.arc(c[0], c[1] + 6, 70, 0, 2 * math.pi); ctx.stroke()
    a2 = ease(seg(t, 1.0, 1.5)) * (1 - ease(seg(t, 2.4, 2.8)))
    if a2 > 0:
        c = iso.p(0, 60, gz)
        ctx.set_source_rgba(*INK, a2); ctx.set_line_width(4); ctx.set_dash([10, 7])
        ctx.arc(c[0], c[1], 70, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
    # lock pulse
    if 3.6 < t < 4.6:
        k = seg(t, 3.6, 4.6)
        c = iso.p(0, 0, 60)
        ctx.set_source_rgba(*TERRA, 0.8 * (1 - k)); ctx.set_line_width(6)
        ctx.save(); ctx.translate(*c); ctx.scale(1, 0.58); ctx.arc(0, 0, 120 + 160 * k, 0, 2 * math.pi); ctx.restore(); ctx.stroke()


def sc_slider(ctx, t, d, gt):
    sx = 260 - 520 * ease_io(seg(t, 0.4, d - 0.3))
    # camera follows slider so it stays centred
    s = 1.18
    ox = CX - (sx - 0) * C30 * s
    oy = CY - (sx + 0) * S30 * s + 10
    iso = Iso(ox, oy, s)
    shadow(ctx, CX, CY + 70, 520, 220, 0.12)
    ctx.push_group()
    iso_zipper(ctx, iso, sx - 520, sx + 520, sep_open(sx), slider_x=sx, ghost=ease(seg(t, 0.2, 0.8)))
    pat = ctx.pop_group()
    g = cairo.RadialGradient(CX, CY, 330, CX, CY, 620)
    g.add_color_stop_rgba(0, 0, 0, 0, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(pat); ctx.mask(g)


def sc_outro(ctx, t, d, gt):
    z = 4.2 - 3.2 * ease_io(seg(t, 0.0, 2.2))
    ctx.save(); cam(ctx, 548, 800 - 0 * z, z)
    trousers(ctx, 1.0)
    ctx.restore()
    # fade lower area so subtitles sit cleanly
    g = cairo.LinearGradient(0, 1150, 0, 1700)
    g.add_color_stop_rgba(0, *BG, 0); g.add_color_stop_rgba(1, *BG, 0.0)
    ctx.rectangle(0, 1150, W, 770); ctx.set_source(g); ctx.fill()


SCENES = [(sc_hook, 3.4), (sc_rows, 4.8), (sc_tooth, 6.2), (sc_slider, 6.6), (sc_outro, 5.5)]
FADE = 0.25
TOTAL = sum(d for _, d in SCENES)


def progress(ctx, gt):
    p = gt / TOTAL
    ctx.set_source_rgba(*INK, 0.12); ctx.rectangle(0, H - 8, W, 8); ctx.fill()
    ctx.set_source_rgba(*TERRA, 0.95); ctx.rectangle(0, H - 8, W * p, 8); ctx.fill()


def render_frame(i, fn, t, d, gt, surf):
    ctx = cairo.Context(surf)
    background(ctx)
    ctx.push_group()
    fn(ctx, t, d, gt)
    content = ctx.pop_group()
    fin = 1.0 if i == 0 else seg(t, 0, FADE)
    fout = 1.0 if i == len(SCENES) - 1 else 1 - seg(t, d - FADE, d)
    ctx.set_source(content); ctx.paint_with_alpha(ease(min(fin, fout)))
    subtitles(ctx, gt)
    progress(ctx, gt)
    surf.flush()
    return surf


def main():
    global BGS
    BGS = make_bg()
    out = "out"
    os.makedirs(out, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    gt0 = 0
    for i, (fn, d) in enumerate(SCENES):
        n = round(d * FPS)
        if mode == "stills":
            for frac in (0.3, 0.6, 0.92):
                surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
                render_frame(i, fn, d * frac, d, gt0 + d * frac, surf)
                surf.write_to_png(f"{out}/still_{i+1}_{int(frac*100)}.png")
            gt0 += d; continue
        tmp = f"{out}/scene{i+1}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for k in range(n):
            t = k / FPS
            render_frame(i, fn, t, d, gt0 + t, surf)
            p.stdin.write(bytes(surf.get_data()))
        p.stdin.close()
        if p.wait() != 0:
            sys.exit("ffmpeg failed")
        os.replace(tmp, f"{out}/scene{i+1}.mp4")
        gt0 += d
        print("scene", i + 1, "done", flush=True)


if __name__ == "__main__":
    main()
