"""Isometric drawing kit. The reference helpers (box, cylinder, shadow, Iso, cam...) are kept
exactly as approved; everything below the "new primitives" line extends the same look.

Conventions
-----------
* World axes: +x goes down-right on screen, +y goes down-left, +z goes up.
* Visible faces: top (z+), +y face (left-front, shade 0.80), +x face (right-front, shade 0.62).
* All functions draw on a cairo context in *screen* space after the camera transform.
"""
import math
import cairo
import numpy as np

from .palette import W, H, CX, CY, INK, CREAM, TERRA, BG

_KEEP = []   # keep numpy buffers alive while cairo surfaces reference them


# ---------------------------------------------------------------- timing helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t); return t * t * (3 - 2 * t)


def ease_io(t):
    t = clamp(t); return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t):
    t = clamp(t); return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t); return t ** 3


def ease_back(t, k=1.70158):
    """Overshoot then settle (good for 'snap into place')."""
    t = clamp(t); t -= 1
    return 1 + (k + 1) * t ** 3 + k * t ** 2


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def lerp(a, b, k):
    return a + (b - a) * k


def pulse(t, a, b):
    """0 -> 1 -> 0 over [a, b] (sine bump)."""
    return math.sin(math.pi * seg(t, a, b)) if a < t < b else 0.0


def shade(c, k):
    return tuple(clamp(v * k) for v in c)


def mix(c1, c2, k):
    return tuple(lerp(a, b, k) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- 2D helpers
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


def poly(ctx, pts):
    ctx.new_path(); ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


# ---------------------------------------------------------------- camera
def cam(ctx, fx, fy, z):
    """Zoom by z around the frame centre so that screen point (fx, fy) lands at (CX, CY)."""
    ctx.translate(CX, CY); ctx.scale(z, z); ctx.translate(-fx, -fy)


# ---------------------------------------------------------------- isometric projection
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))


class Iso:
    def __init__(self, ox, oy, s=1.0):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, x, y, z):
        return (self.ox + (x - y) * C30 * self.s, self.oy + (x + y) * S30 * self.s - z * self.s)

    @classmethod
    def centred(cls, x, y, z, s=1.0, at=(CX, CY)):
        """Iso whose world point (x, y, z) projects to screen point `at` — use it to keep the
        focal part exactly centred while it moves (camera follow)."""
        return cls(at[0] - (x - y) * C30 * s, at[1] - (x + y) * S30 * s + z * s, s)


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
    """Vertical (z-axis) cylinder."""
    bot = circle_pts(iso, cx, cy, z0, r); top = circle_pts(iso, cx, cy, z0 + h, r)
    xs = [q[0] for q in bot]
    il, ir = xs.index(min(xs)), xs.index(max(xs))
    n = len(bot)
    arc = []
    i = ir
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
    """Soft elliptical contact shadow (screen space)."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, *INK, a); g.add_color_stop_rgba(1, *INK, 0)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()


# ================================================================ new primitives
def _side_k(nx, ny):
    """Face brightness for a vertical face with outward normal (nx, ny): +y -> 0.80, +x -> 0.62."""
    L = abs(nx) + abs(ny) or 1
    return 0.71 + 0.09 * (ny - nx) / L


def prism(ctx, iso, pts, z0, h, col, alpha=1.0, edge=True, top_k=1.08):
    """Extrude any simple polygon footprint `pts` [(x, y), ...] (world units) from z0 up by h.
    Only viewer-facing side faces are drawn, back-to-front, then the top. Works for convex
    shapes perfectly and for mildly concave ones (gears, levers) well enough."""
    n = len(pts)
    # orientation (shoelace) so we know which side is "outside"
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    faces = []
    for i in range(n):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
        ex, ey = xb - xa, yb - ya
        nx, ny = ey * sgn, -ex * sgn          # outward normal
        if nx + ny <= 1e-9:                   # faces away from viewer (viewer looks from +x+y+z)
            continue
        depth = (xa + xb + ya + yb) / 2
        faces.append((depth, (xa, ya), (xb, yb), _side_k(nx, ny)))
    faces.sort(key=lambda f: f[0])
    lw = 1.2 * iso.s
    for _, (xa, ya), (xb, yb), k in faces:
        poly(ctx, [iso.p(xa, ya, z0), iso.p(xb, yb, z0), iso.p(xb, yb, z0 + h), iso.p(xa, ya, z0 + h)])
        ctx.set_source_rgba(*shade(col, k), alpha); ctx.fill_preserve()
        if edge:
            ctx.set_source_rgba(*shade(col, 0.42), 0.55 * alpha); ctx.set_line_width(lw); ctx.stroke()
        else:
            ctx.new_path()
    poly(ctx, [iso.p(x, y, z0 + h) for x, y in pts])
    ctx.set_source_rgba(*shade(col, top_k), alpha); ctx.fill_preserve()
    if edge:
        ctx.set_source_rgba(*shade(col, 0.42), 0.55 * alpha); ctx.set_line_width(lw); ctx.stroke()
    else:
        ctx.new_path()


def rod(ctx, iso, a, b, z0, w, h, col, alpha=1.0, edge=True, round_ends=False):
    """Flat bar/lever from world point a=(x, y) to b=(x, y), width w, thickness h."""
    (xa, ya), (xb, yb) = a, b
    L = math.hypot(xb - xa, yb - ya) or 1
    ux, uy = (xb - xa) / L, (yb - ya) / L
    px, py = -uy * w / 2, ux * w / 2
    if round_ends:
        pts = []
        for (cx, cy, a0) in ((xb, yb, -math.pi / 2), (xa, ya, math.pi / 2)):
            base = math.atan2(uy, ux)
            for i in range(10):
                ang = base + a0 + math.pi * i / 9
                pts.append((cx + w / 2 * math.cos(ang), cy + w / 2 * math.sin(ang)))
    else:
        pts = [(xa + px, ya + py), (xb + px, yb + py), (xb - px, yb - py), (xa - px, ya - py)]
    prism(ctx, iso, pts, z0, h, col, alpha, edge)


def disc(ctx, iso, cx, cy, z, r, col, alpha=1.0, n=48):
    """Flat filled circle lying in a horizontal plane (e.g. holes, pivots, buttons)."""
    poly(ctx, circle_pts(iso, cx, cy, z, r, n)); ctx.set_source_rgba(*col, alpha); ctx.fill()


def gear_pts(cx, cy, r, teeth, angle=0.0, depth=None, n_per=6):
    """Footprint of a spur gear (outer radius r)."""
    depth = depth or max(6.0, r * 0.16)
    ri = r - depth
    pts = []
    for k in range(teeth):
        base = angle + 2 * math.pi * k / teeth
        step = 2 * math.pi / teeth
        prof = [(0.00, ri), (0.18, ri), (0.28, r), (0.62, r), (0.72, ri), (1.00, ri)]
        for f, rad in prof:
            a = base + f * step
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


def gear(ctx, iso, cx, cy, z0, r, teeth, h, col, angle=0.0, alpha=1.0, hub=True):
    """Spur gear lying flat (axis = z). `angle` in radians rotates it (animate this)."""
    prism(ctx, iso, gear_pts(cx, cy, r, teeth, angle), z0, h, col, alpha)
    if hub:
        disc(ctx, iso, cx, cy, z0 + h + 0.2, r * 0.32, shade(col, 0.82), alpha)
        disc(ctx, iso, cx, cy, z0 + h + 0.4, r * 0.12, shade(col, 0.45), alpha)
        # spoke mark so rotation reads
        ctx.set_source_rgba(*shade(col, 0.6), alpha); ctx.set_line_width(3 * iso.s)
        ctx.move_to(*iso.p(cx + r * 0.16 * math.cos(angle), cy + r * 0.16 * math.sin(angle), z0 + h + 0.5))
        ctx.line_to(*iso.p(cx + r * 0.62 * math.cos(angle), cy + r * 0.62 * math.sin(angle), z0 + h + 0.5))
        ctx.stroke()


def _frame(axis):
    ax = np.asarray(axis, float); ax /= np.linalg.norm(ax)
    ref = np.array([0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(ax, ref); u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    return ax, u, v


def spring(ctx, iso, p0, p1, r, coils, col, width=6, phase=0.0, alpha=1.0):
    """Helical coil spring between 3D points p0 and p1 (compress it by moving p1)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax, u, v = _frame(p1 - p0)
    L = np.linalg.norm(p1 - p0)
    n = int(coils * 28) + 2
    pts = []
    for i in range(n):
        f = i / (n - 1)
        a = 2 * math.pi * coils * f + phase
        q = p0 + ax * L * f + (u * math.cos(a) + v * math.sin(a)) * r
        pts.append((iso.p(*q), math.cos(a)))
    # back half first (dimmer), then front half, so the coil reads in 3D
    for front in (False, True):
        for i in range(n - 1):
            (a2, ca), (b2, cb) = pts[i], pts[i + 1]
            is_front = (ca + cb) / 2 > 0 if True else False
            if is_front != front:
                continue
            ctx.move_to(*a2); ctx.line_to(*b2)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*shade(col, 0.45), alpha); ctx.set_line_width((width + 3) * iso.s); ctx.stroke_preserve()
        ctx.set_source_rgba(*shade(col, 1.0 if front else 0.72), alpha); ctx.set_line_width(width * iso.s); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def _hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def tube(ctx, iso, p0, p1, r, col, alpha=1.0, caps=True, n=28):
    """Cylinder along any 3D axis (axles, pins, pipes, pen barrels)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax, u, v = _frame(p1 - p0)
    ring = [u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n) for i in range(n)]
    c0 = [iso.p(*(p0 + r * q)) for q in ring]
    c1 = [iso.p(*(p1 + r * q)) for q in ring]
    hull = _hull([(round(x, 3), round(y, 3)) for x, y in c0 + c1])
    poly(ctx, hull)
    a, b = iso.p(*p0), iso.p(*p1)
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    rr = r * iso.s
    g = cairo.LinearGradient(a[0] - nx * rr, a[1] - ny * rr, a[0] + nx * rr, a[1] + ny * rr)
    g.add_color_stop_rgba(0, *shade(col, 0.62), alpha)
    g.add_color_stop_rgba(0.35, *shade(col, 1.05), alpha)
    g.add_color_stop_rgba(1, *shade(col, 0.70), alpha)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(*shade(col, 0.42), 0.5 * alpha); ctx.set_line_width(1.2 * iso.s); ctx.stroke()
    if caps:
        # the visible cap is the end whose axis points toward the viewer (+x+y+z)
        view = np.array([1.0, 1.0, 1.0])
        cap = c1 if np.dot(ax, view) > 0 else c0
        poly(ctx, cap); ctx.set_source_rgba(*shade(col, 1.1), alpha); ctx.fill_preserve()
        ctx.set_source_rgba(*shade(col, 0.45), 0.5 * alpha); ctx.stroke()


def worm(ctx, iso, p0, p1, r, col, phase=0.0, pitch=None, alpha=1.0):
    """Threaded shaft (worm gear / screw / bolt) between 3D points: a tube with helical threads.
    Animate `phase` (radians) to make it spin — threads appear to travel along the axis."""
    tube(ctx, iso, p0, p1, r, col, alpha)
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax, u, v = _frame(p1 - p0)
    L = np.linalg.norm(p1 - p0)
    pitch = pitch or r * 0.9
    turns = L / pitch
    view = np.array([1.0, 1.0, 1.0]) / math.sqrt(3)
    n = int(turns * 36) + 2
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    prev = None
    for i in range(n):
        f = i / (n - 1)
        a = 2 * math.pi * turns * f + phase
        radial = u * math.cos(a) + v * math.sin(a)
        q = iso.p(*(p0 + ax * L * f + radial * r * 1.02))
        front = np.dot(radial, view) > 0.05
        if prev is not None and front and prev[1]:
            ctx.move_to(*prev[0]); ctx.line_to(*q)
        prev = (q, front)
    ctx.set_source_rgba(*shade(col, 0.5), alpha); ctx.set_line_width(max(2.0, r * 0.22) * iso.s); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def circle_intersect(c0, r0, c1, r1, branch=1):
    """Intersection of two circles in a plane (one of the two solutions, picked by branch=+1/-1)."""
    (x0, y0), (x1, y1) = c0, c1
    dx, dy = x1 - x0, y1 - y0
    d = math.hypot(dx, dy) or 1e-9
    a = (r0 * r0 - r1 * r1 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r0 * r0 - a * a))
    mx, my = x0 + a * dx / d, y0 + a * dy / d
    return (mx - branch * h * dy / d, my + branch * h * dx / d)


def fourbar(crank_c, crank_r, phi, rocker_c, rocker_r, coupler, branch=1):
    """Crank-rocker linkage solver (wipers, pumps, rocking arms). Returns (crank_pin, rocker_tip,
    rocker_angle) for crank angle phi. Turn the crank round and round; the rocker swings."""
    pin = (crank_c[0] + crank_r * math.cos(phi), crank_c[1] + crank_r * math.sin(phi))
    tip = circle_intersect(rocker_c, rocker_r, pin, coupler, branch)
    return pin, tip, math.atan2(tip[1] - rocker_c[1], tip[0] - rocker_c[0])


def iso_ellipse(ctx, iso, cx, cy, z, r):
    """Path (no fill) of a horizontal circle in iso — for rings drawn on the ground."""
    poly(ctx, circle_pts(iso, cx, cy, z, r, 64))


# ---------------------------------------------------------------- annotations (no text!)
def arrow(ctx, p0, p1, col=TERRA, width=6, head=20, alpha=1.0, progress=1.0):
    """Straight screen-space arrow p0 -> p1; `progress` draws it growing."""
    if progress <= 0 or alpha <= 0:
        return
    x0, y0 = p0
    x1, y1 = x0 + (p1[0] - x0) * progress, y0 + (p1[1] - y0) * progress
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1:
        return
    ux, uy = dx / L, dy / L
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0); ctx.line_to(x1 - ux * head * 0.6, y1 - uy * head * 0.6); ctx.stroke()
    ctx.move_to(x1, y1)
    ctx.line_to(x1 - ux * head - uy * head * 0.55, y1 - uy * head + ux * head * 0.55)
    ctx.line_to(x1 - ux * head + uy * head * 0.55, y1 - uy * head - ux * head * 0.55)
    ctx.close_path(); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def double_arrow(ctx, q1, q2, col=TERRA, width=6, alpha=1.0):
    """Dimension-style double-headed arrow (as in the zipper half-step marker)."""
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width)
    ctx.move_to(*q1); ctx.line_to(*q2); ctx.stroke()
    for (q, r) in ((q1, q2), (q2, q1)):
        dx, dy = r[0] - q[0], r[1] - q[1]; L = math.hypot(dx, dy) or 1; dx, dy = dx / L, dy / L
        ctx.move_to(*q); ctx.line_to(q[0] + dx * 18 - dy * 10, q[1] + dy * 18 + dx * 10)
        ctx.line_to(q[0] + dx * 18 + dy * 10, q[1] + dy * 18 - dx * 10); ctx.close_path(); ctx.fill()


def curved_arrow(ctx, c, r, a0, a1, col=TERRA, width=6, head=20, alpha=1.0, squash=0.58, progress=1.0):
    """Arc arrow around screen point c (radians a0 -> a1), squashed vertically to sit in iso."""
    if progress <= 0 or alpha <= 0:
        return
    a1 = a0 + (a1 - a0) * progress
    n = 40
    pts = [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * squash * math.sin(a0 + (a1 - a0) * i / n))
           for i in range(n + 1)]
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*pts[0])
    for q in pts[1:-2]:
        ctx.line_to(*q)
    ctx.stroke()
    (xa, ya), (xb, yb) = pts[-3], pts[-1]
    dx, dy = xb - xa, yb - ya; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    ctx.move_to(xb, yb)
    ctx.line_to(xb - ux * head - uy * head * 0.55, yb - uy * head + ux * head * 0.55)
    ctx.line_to(xb - ux * head + uy * head * 0.55, yb - uy * head - ux * head * 0.55)
    ctx.close_path(); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def ring(ctx, c, r, col=TERRA, alpha=1.0, width=5, dashed=False, squash=1.0):
    """Highlight ring around a screen point (solid terracotta, or dashed ink for 'hidden')."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(*c); ctx.scale(1, squash)
    ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width)
    if dashed:
        ctx.set_dash([10, 7])
    ctx.stroke(); ctx.set_dash([])


def pulse_ring(ctx, c, k, r0=120, grow=160, col=TERRA, width=6, squash=0.58, a=0.8):
    """Expanding 'lock / impact' ring; k goes 0 -> 1."""
    if not (0 <= k < 1):
        return
    ctx.set_source_rgba(*col, a * (1 - k)); ctx.set_line_width(width)
    ctx.save(); ctx.translate(*c); ctx.scale(1, squash); ctx.arc(0, 0, r0 + grow * k, 0, 2 * math.pi); ctx.restore()
    ctx.stroke()


def dashed_line(ctx, p0, p1, col=INK, alpha=1.0, width=3, dash=(6, 5)):
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width); ctx.set_dash(list(dash))
    ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke(); ctx.set_dash([])


def motion_lines(ctx, c, direction, n=3, length=60, spread=26, col=INK, alpha=0.5, width=4):
    """Short speed lines trailing behind a moving part. direction = (dx, dy) of motion."""
    dx, dy = direction; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    px, py = -uy, ux
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        o = (i - (n - 1) / 2) * spread
        sx, sy = c[0] - ux * 40 + px * o, c[1] - uy * 40 + py * o
        ctx.move_to(sx, sy); ctx.line_to(sx - ux * length * (1 - 0.25 * abs(i - (n - 1) / 2)), sy - uy * length)
    ctx.stroke(); ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def focus_mask(ctx, draw, r_in=330, r_out=620, c=(CX, CY)):
    """Draw `draw(ctx)` faded out radially beyond r_in..r_out (the slider-scene vignette)."""
    ctx.push_group()
    draw(ctx)
    pat = ctx.pop_group()
    g = cairo.RadialGradient(c[0], c[1], r_in, c[0], c[1], r_out)
    g.add_color_stop_rgba(0, 0, 0, 0, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(pat); ctx.mask(g)


def flat_shape(ctx, pts, col, alpha=1.0, outline=None, width=3):
    """Flat 2D filled polygon (for the real-life hook illustrations)."""
    poly(ctx, pts); ctx.set_source_rgba(*col, alpha)
    if outline:
        ctx.fill_preserve(); ctx.set_source_rgba(*outline, alpha); ctx.set_line_width(width); ctx.stroke()
    else:
        ctx.fill()


def vgrad(ctx, x, y, w, h, c0, c1, a0=1.0, a1=1.0):
    """Fill rect with a vertical gradient."""
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *c0, a0); g.add_color_stop_rgba(1, *c1, a1)
    ctx.rectangle(x, y, w, h); ctx.set_source(g); ctx.fill()


# ---------------------------------------------------------------- scene timing helper
def retime(ref_d):
    """Decorator: author a scene against a fixed reference duration `ref_d` seconds; at render time
    its timeline is stretched/squeezed to whatever length the voice gave the beat."""
    def wrap(fn):
        def scene(ctx, t, d, b):
            return fn(ctx, t * ref_d / d, ref_d, b)
        scene.__name__ = fn.__name__
        scene.ref_d = ref_d
        return scene
    return wrap
