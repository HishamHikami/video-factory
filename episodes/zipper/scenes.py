"""Episode: the zipper (السحّاب). Port of the approved reference prototype.
Each scene is authored against the reference duration via @retime, so the look and pacing are
identical while the real voice decides the actual length."""
from engine import *

# ---------------- iso zipper (episode-specific parts)
P_ = 40
TDX, TDY, TDZ = 19, 64, 11
TAPE_W = 120


def iso_zipper(ctx, iso, xmin, xmax, sep_fn, slider_x=None, ghost=0.0, hl=None, tilt=0):
    for side in (-1, 1):
        step = 10
        x = xmin - 30
        while x < xmax + 30:
            s = sep_fn(x + step / 2) / 2
            y0 = (-TDY / 2 - s - TAPE_W + 16) if side < 0 else (TDY / 2 + s - 16)
            box(ctx, iso, x, y0, -4, step + 0.5, TAPE_W, 4, OLIVE, edge=False)
            x += step
    teeth = []
    k0 = int(math.floor(xmin / P_)) - 1
    for k in range(k0, int(xmax / P_) + 2):
        for side, off, col in ((-1, 0, BRASS), (1, P_ / 2, TERRA)):
            x = k * P_ + off
            if xmin <= x <= xmax:
                s = sep_fn(x) / 2
                y0 = -TDY / 2 + (-s if side < 0 else s)
                c = col
                if hl and (side, k) in hl:
                    c = shade(col, 1.18)
                teeth.append((x + y0, x, y0, c, side))
    teeth.sort(key=lambda q: q[0])
    for (_, x, y0, c, side) in teeth:
        box(ctx, iso, x - TDX / 2, y0, 0, TDX, TDY, TDZ, c)
        ty = y0 + (TDY - 12 if side < 0 else 12)
        poly(ctx, circle_pts(iso, x, ty, TDZ, 4.5, 16)); ctx.set_source_rgba(*shade(c, 0.7), 1); ctx.fill()
    if slider_x is not None:
        iso_slider(ctx, iso, slider_x, ghost)


def iso_slider(ctx, iso, sx, ghost=0.0):
    a = 1 - 0.62 * ghost
    L = 150
    wide, narrow = 190, 112
    z0, z1 = -8, 26
    xo, xc = sx - L / 2, sx + L / 2

    def pts(z):
        return [iso.p(xo, -wide / 2, z), iso.p(xc, -narrow / 2, z), iso.p(xc, narrow / 2, z), iso.p(xo, wide / 2, z)]
    b, t = pts(z0), pts(z1)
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


# ---------------- hook: real-life trousers front
def trousers(ctx, zip_p):
    """Flat modern illustration, front of a person from chest to thighs. zip_p 0=open..1=closed."""
    ctx.new_path()
    ctx.move_to(220, -600); ctx.line_to(860, -600); ctx.line_to(880, 560); ctx.line_to(200, 560); ctx.close_path()
    ctx.set_source_rgb(*CREAM); ctx.fill()
    ctx.set_source_rgba(*INK, 0.08)
    ctx.move_to(540, -600); ctx.line_to(540, 560); ctx.set_line_width(3); ctx.stroke()
    for y in (200, 330, 460):
        ctx.arc(556, y, 7, 0, 2 * math.pi); ctx.set_source_rgb(*shade(CREAM, 0.85)); ctx.fill()
    for sgn in (-1, 1):
        x = 540 + sgn * 370
        ctx.new_path(); rrect(ctx, x - 70, -600, 140, 1510, 70)
        ctx.set_source_rgb(*shade(CREAM, 0.9)); ctx.fill()
        ctx.new_path(); rrect(ctx, x - 60, 860, 120, 170, 60)
        ctx.set_source_rgb(*SKIN); ctx.fill()
    ctx.new_path()
    ctx.move_to(205, 560); ctx.line_to(875, 560)
    ctx.curve_to(905, 900, 900, 1300, 880, 1900)
    ctx.line_to(590, 1900); ctx.line_to(555, 1180)
    ctx.curve_to(550, 1150, 530, 1150, 525, 1180)
    ctx.line_to(490, 1900); ctx.line_to(200, 1900)
    ctx.curve_to(180, 1300, 175, 900, 205, 560)
    ctx.close_path()
    ctx.set_source_rgb(*OLIVE); ctx.fill()
    g = cairo.LinearGradient(200, 0, 880, 0)
    g.add_color_stop_rgba(0, *INK, 0.18); g.add_color_stop_rgba(0.35, *INK, 0)
    g.add_color_stop_rgba(0.7, *INK, 0); g.add_color_stop_rgba(1, *INK, 0.22)
    ctx.new_path(); ctx.rectangle(170, 560, 740, 1400); ctx.set_source(g)
    ctx.save()
    ctx.move_to(205, 560); ctx.line_to(875, 560); ctx.line_to(900, 1900); ctx.line_to(180, 1900); ctx.close_path(); ctx.clip()
    ctx.rectangle(170, 560, 740, 1400); ctx.set_source(g); ctx.fill()
    ctx.restore()
    ctx.set_source_rgb(*OLIVE_D); ctx.set_line_width(5)
    ctx.move_to(260, 640); ctx.curve_to(330, 660, 370, 760, 380, 860)
    ctx.move_to(820, 640); ctx.curve_to(750, 660, 710, 760, 700, 860)
    ctx.stroke()
    ctx.new_path(); ctx.rectangle(200, 560, 680, 72); ctx.set_source_rgb(*BROWN); ctx.fill()
    for x in (300, 780):
        ctx.rectangle(x, 548, 26, 96); ctx.set_source_rgb(*OLIVE_D); ctx.fill()
    ctx.new_path(); rrect(ctx, 488, 552, 104, 88, 14); ctx.set_source_rgb(*BRASS); ctx.fill()
    ctx.new_path(); rrect(ctx, 504, 568, 72, 56, 9); ctx.set_source_rgb(*BROWN); ctx.fill()
    ctx.rectangle(500, 592, 44, 8); ctx.set_source_rgb(*BRASS); ctx.fill()
    ztop, zbot = 640, 950
    sy = zbot - (zbot - ztop - 22) * zip_p
    open_h = sy - ztop
    if open_h > 4:
        ctx.new_path()
        w = min(54, open_h * 0.28)
        ctx.move_to(548 - w, ztop); ctx.line_to(548 + w, ztop); ctx.line_to(548, sy); ctx.close_path()
        ctx.set_source_rgb(*shade(CREAM, 0.88)); ctx.fill()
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
    ctx.set_source_rgba(*OLIVE_D, 1); ctx.set_line_width(4); ctx.set_dash([10, 7])
    ctx.move_to(600, 640); ctx.line_to(600, 930); ctx.curve_to(600, 990, 560, 1010, 540, 1015); ctx.stroke(); ctx.set_dash([])
    ctx.new_path(); rrect(ctx, 538, sy - 12, 20, 26, 5); ctx.set_source_rgb(*BRASS); ctx.fill()
    ctx.new_path(); rrect(ctx, 541, sy + 8, 14, 40, 7); ctx.set_source_rgb(*shade(BRASS, 0.85)); ctx.fill()
    ctx.arc(548, sy + 38, 3, 0, 2 * math.pi); ctx.set_source_rgb(*OLIVE_D); ctx.fill()


# ---------------- scenes (one per beat)
@retime(3.4)
def sc_hook(ctx, t, d, b):
    zp = ease_io(seg(t, 0.15, 1.1))
    z = 1.0 + 3.0 * ease_io(seg(t, 0.0, 2.2)) + 1.2 * ease(seg(t, 2.6, d))
    ctx.save()
    cam(ctx, 548, 760 + 40 * ease(seg(t, 0, 2.2)), z)
    trousers(ctx, zp)
    ctx.restore()


@retime(4.8)
def sc_rows(ctx, t, d, b):
    sep = 240 - 120 * ease_io(seg(t, 0.2, 1.6))
    iso = Iso(CX, CY - 20, 1.25 - 0.08 * ease(seg(t, 0, d)))
    shadow(ctx, CX, CY + 60, 520, 230, 0.12)
    hl = {(-1, 0), (1, 0)} if t > 2.0 else None
    iso_zipper(ctx, iso, -280, 280, lambda x: sep, hl=hl)
    a = ease(seg(t, 2.0, 2.6))
    if a > 0:
        # half-step marker between the two highlighted teeth
        s = sep / 2
        za = TDZ + 30
        q1 = iso.p(0, 0, za); q2 = iso.p(P_ / 2, 0, za)
        ctx.set_source_rgba(*INK, a); ctx.set_line_width(3)
        for (xa, ya, xb, yb) in ((0, -s - 4, 0, 0), (P_ / 2, s + 4, P_ / 2, 0)):
            ctx.set_dash([6, 5]); ctx.move_to(*iso.p(xa, ya, TDZ + 2)); ctx.line_to(*iso.p(xb, yb, za)); ctx.stroke(); ctx.set_dash([])
        double_arrow(ctx, q1, q2, TERRA, 6, a)


def big_tooth(ctx, iso, x0, y0, z0, col, alpha=1.0, pocket=False, side=-1):
    dx, dy, dz = 120, 300, 54
    if pocket:
        cx, cy = x0 + dx / 2, y0 + (dy - 70 if side < 0 else 70)
        poly(ctx, circle_pts(iso, cx, cy, z0 + 2, 40)); ctx.set_source_rgba(*INK, 0.55 * alpha); ctx.fill()
    box(ctx, iso, x0, y0, z0, dx, dy, dz, col, alpha)
    cx, cy = x0 + dx / 2, y0 + (dy - 70 if side < 0 else 70)
    cylinder(ctx, iso, cx, cy, z0 + dz, 34, 26, col, alpha)


@retime(6.2)
def sc_tooth(ctx, t, d, b):
    iso = Iso(CX + 10, CY + 40, 1.35)
    shadow(ctx, CX, CY + 120, 420, 180, 0.14)
    p = ease_io(seg(t, 1.8, 3.6))
    big_tooth(ctx, iso, -60, -230, 0, BRASS, 1.0, side=-1)
    gz = 54 + (1 - p) * 230
    gx = -60
    ghost = 0.45 + 0.55 * ease(seg(t, 3.6, 4.2))
    big_tooth(ctx, iso, gx, -10, gz, TERRA, ghost, pocket=True, side=1)
    a1 = ease(seg(t, 0.4, 0.9)) * (1 - ease(seg(t, 1.8, 2.2)))
    if a1 > 0:                                   # the bump
        c = iso.p(0, 0, 54 + 40)
        ring(ctx, (c[0], c[1] + 6), 70, TERRA, a1, 5)
    a2 = ease(seg(t, 1.0, 1.5)) * (1 - ease(seg(t, 2.4, 2.8)))
    if a2 > 0:                                   # the (hidden) pocket
        c = iso.p(0, 60, gz)
        ring(ctx, c, 70, INK, a2, 4, dashed=True)
    if 3.6 < t < 4.6:                            # lock pulse
        pulse_ring(ctx, iso.p(0, 0, 60), seg(t, 3.6, 4.6))


@retime(6.6)
def sc_slider(ctx, t, d, b):
    sx = 260 - 520 * ease_io(seg(t, 0.4, d - 0.3))
    s = 1.18
    ox = CX - (sx - 0) * C30 * s          # camera follows the slider so it stays centred
    oy = CY - (sx + 0) * S30 * s + 10
    iso = Iso(ox, oy, s)
    shadow(ctx, CX, CY + 70, 520, 220, 0.12)
    focus_mask(ctx, lambda c: iso_zipper(c, iso, sx - 520, sx + 520, sep_open(sx), slider_x=sx,
                                          ghost=ease(seg(t, 0.2, 0.8))))


@retime(5.5)
def sc_outro(ctx, t, d, b):
    z = 4.2 - 3.2 * ease_io(seg(t, 0.0, 2.2))
    ctx.save(); cam(ctx, 548, 800, z)
    trousers(ctx, 1.0)
    ctx.restore()


SCENES = [sc_hook, sc_rows, sc_tooth, sc_slider, sc_outro]


# ---------------- sound effects (times in seconds; b.start = scene start on the global timeline)
def sfx(track, beats):
    h, rows, tooth, slider, outro = beats
    k = h.d / 3.4
    track.zip(h.start + 0.15 * k, h.start + 1.1 * k)                      # trousers zipping up
    ks = slider.d / 6.6
    track.zip(slider.start + 0.4 * ks, slider.end - 0.3 * ks, amp=0.12)    # slider travelling
    track.lock(tooth.start + 3.6 * tooth.d / 6.2)                          # teeth lock
