"""Episode: windshield wiper (مسّاحة السيارة).
motor -> worm gear (slow + strong) -> crank turns full circles -> coupler rod -> rocker levers
(parallelogram link drives both arms together) -> spring in the arm presses the rubber on the glass."""
import random
from engine import *

GLASS = (0.27, 0.23, 0.21)        # warm dark glass (no blue)
DROP = (0.95, 0.92, 0.86)

# ================================================================ real-life windscreen (hook + outro)
PIV = [(250, 1100), (640, 1100)]          # wiper pivots (screen, flat illustration)
ARM_L = [400, 440]
REST = math.pi + 0.10                     # parked: pointing left
SWEEP = 1.70                              # radians of sweep


def hook_theta(t):
    """Wiper angle — already mid-sweep at t=0 (no warm-up: the hook opens mid-action)."""
    return REST + SWEEP * 0.5 * (1 - math.cos(2 * math.pi * t / 1.45 + math.pi / 2))


def _make_drops(n, seed, t0, t1, region):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    return [(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(5, 12), rnd.uniform(t0, t1)) for _ in range(n)]


HOOK_DROPS = _make_drops(260, 3, -3.0, 6.0, (90, 400, 990, 1080))


def _swept_since(px, py, theta_fn, t_from, t, piv, L):
    """True if a blade of the wiper at `piv` passed over point (px, py) between t_from and t."""
    dx, dy = px - piv[0], py - piv[1]
    rho = math.hypot(dx, dy)
    if not (0.30 * L < rho < 1.03 * L):
        return False
    phi = math.atan2(dy, dx) % (2 * math.pi)
    t_from = max(t_from, t - 2.0)
    prev = theta_fn(t_from) % (2 * math.pi)
    k = t_from
    while k < t:
        k = min(t, k + 1 / 50)
        cur = theta_fn(k) % (2 * math.pi)
        if min(prev, cur) <= phi <= max(prev, cur):
            return True
        prev = cur
    return False


def windscreen(ctx, t, theta_fn, drops=True):
    # car body behind everything, then roof + pillars
    ctx.rectangle(-600, -1500, W + 1200, 4200); ctx.set_source_rgb(*shade(TERRA, 0.9)); ctx.fill()
    ctx.rectangle(-600, -1500, W + 1200, 1920); ctx.set_source_rgb(*shade(TERRA, 0.82)); ctx.fill()
    flat_shape(ctx, [(-600, 330), (1680, 330), (1680, 420), (-600, 420)], shade(TERRA, 0.7))
    # bonnet
    flat_shape(ctx, [(-600, 1080), (1680, 1080), (1680, 2600), (-600, 2600)], TERRA)
    g = cairo.LinearGradient(0, 1080, 0, 1920)
    g.add_color_stop_rgba(0, *CREAM, 0.16); g.add_color_stop_rgba(0.5, *CREAM, 0.0); g.add_color_stop_rgba(1, *INK, 0.12)
    ctx.rectangle(0, 1080, W, 840); ctx.set_source(g); ctx.fill()
    for xo in (270, 810):   # bonnet creases
        ctx.move_to(xo, 1150); ctx.curve_to(xo + (40 if xo < 540 else -40), 1450, xo, 1700, xo + (60 if xo < 540 else -60), 1920)
    ctx.set_source_rgba(*shade(TERRA, 0.75), 1); ctx.set_line_width(5); ctx.stroke()
    # glass
    glass = [(150, 400), (930, 400), (1030, 1085), (50, 1085)]
    flat_shape(ctx, glass, GLASS)
    ctx.save(); poly(ctx, glass); ctx.clip()
    g = cairo.LinearGradient(150, 400, 900, 1085)
    g.add_color_stop_rgba(0.0, *CREAM, 0.0); g.add_color_stop_rgba(0.28, *CREAM, 0.0)
    g.add_color_stop_rgba(0.30, *CREAM, 0.09); g.add_color_stop_rgba(0.40, *CREAM, 0.09)
    g.add_color_stop_rgba(0.42, *CREAM, 0.0); g.add_color_stop_rgba(0.50, *CREAM, 0.0)
    g.add_color_stop_rgba(0.52, *CREAM, 0.05); g.add_color_stop_rgba(0.56, *CREAM, 0.05); g.add_color_stop_rgba(0.58, *CREAM, 0.0)
    ctx.rectangle(0, 380, W, 720); ctx.set_source(g); ctx.fill()
    # rain drops
    if drops:
        for (x, y, r, sp) in HOOK_DROPS:
            if sp > t:
                continue
            if any(_swept_since(x, y, theta_fn, sp, t, PIV[i], ARM_L[i]) for i in (0, 1)):
                continue
            a = ease(seg(t, sp, sp + 0.25))
            ctx.save(); ctx.translate(x, y); ctx.scale(1, 1.25)
            ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(*DROP, 0.42 * a); ctx.fill()
            ctx.arc(x - r * 0.3, y - r * 0.45, r * 0.3, 0, 2 * math.pi); ctx.set_source_rgba(*CREAM, 0.8 * a); ctx.fill()
    ctx.restore()
    # cowl (plastic strip) + pivots + arms
    flat_shape(ctx, [(40, 1080), (1040, 1080), (1050, 1130), (30, 1130)], RUBBER)
    th = theta_fn(t)
    for (px, py), L in zip(PIV, ARM_L):
        ux, uy = math.cos(th), math.sin(th)
        nx, ny = -uy, ux
        tip = (px + ux * L, py + uy * L)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgb(*shade(RUBBER, 1.9)); ctx.set_line_width(14)
        ctx.move_to(px, py); ctx.line_to(*tip); ctx.stroke()
        # blade along the arm, slightly offset toward the glass
        b0 = (px + ux * L * 0.30 + nx * 9, py + uy * L * 0.30 + ny * 9)
        b1 = (px + ux * L * 1.03 + nx * 9, py + uy * L * 1.03 + ny * 9)
        ctx.set_source_rgb(*STEEL); ctx.set_line_width(8)
        ctx.move_to(*b0); ctx.line_to(*b1); ctx.stroke()
        ctx.set_source_rgb(*RUBBER); ctx.set_line_width(5)
        ctx.move_to(b0[0] + nx * 6, b0[1] + ny * 6); ctx.line_to(b1[0] + nx * 6, b1[1] + ny * 6); ctx.stroke()
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        ctx.arc(px, py, 20, 0, 2 * math.pi); ctx.set_source_rgb(*RUBBER); ctx.fill()
        ctx.arc(px, py, 8, 0, 2 * math.pi); ctx.set_source_rgb(*STEEL); ctx.fill()


def sc_hook(ctx, t, d, b):
    k = ease_io(seg(t, 0.0, d))
    z = 1.05 + 1.05 * k
    fx, fy = lerp(540, PIV[0][0] + 170, k), lerp(800, PIV[0][1] - 230, k)
    ctx.save(); cam(ctx, fx, fy, z)
    windscreen(ctx, t, hook_theta)
    ctx.restore()


# ================================================================ iso mechanism (shared geometry)
GEAR_C = (0.0, 0.0)          # worm wheel / crank centre (world xy)
GEAR_R, GEAR_H, GEAR_T = 120, 26, 30
CRANK_R = 70
P1 = (-250, -330)            # rocker pivots (wiper shafts)
P2 = (230, -330)
ROCK_R = 100
COUPLER = None               # computed below: = distance gear->P1 (balanced crank-rocker)
WORM_X = GEAR_R + 14         # worm runs along y, on the +x side of the wheel
MOTOR = ((WORM_X, 170), (WORM_X, 330))


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


COUPLER = _dist(GEAR_C, P1)


def linkage(phi):
    pin, tip, ang = fourbar(GEAR_C, CRANK_R, phi, P1, ROCK_R, COUPLER, branch=-1)
    tip2 = (tip[0] + P2[0] - P1[0], tip[1] + P2[1] - P1[1])
    return pin, tip, tip2, ang


# rocker swing range -> arm offset so the arms sweep "up" the screen (world -x-y direction)
_angs = [linkage(2 * math.pi * k / 180)[3] for k in range(180)]
_mid = math.atan2(sum(math.sin(a) for a in _angs), sum(math.cos(a) for a in _angs))
ARM_OFF = math.atan2(-1, -1) - _mid      # arm points up-screen at mid-swing


def motor_and_worm(ctx, iso, phase, alpha=1.0):
    """Motor (steel can) feeding a spinning worm shaft that meshes with the wheel."""
    z = GEAR_H / 2
    tube(ctx, iso, (WORM_X, MOTOR[1][1], z), (WORM_X, MOTOR[0][1], z), 62, STEEL, alpha)
    box(ctx, iso, WORM_X - 40, MOTOR[1][1] + 2, z - 30, 80, 20, 60, shade(STEEL, 0.8), alpha)   # end bell
    worm(ctx, iso, (WORM_X, -110, z), (WORM_X, MOTOR[0][1], z), 20, BRASS, phase, alpha=alpha)


def wheel(ctx, iso, phi, alpha=1.0, crank=True):
    gear(ctx, iso, GEAR_C[0], GEAR_C[1], 0, GEAR_R, GEAR_T, GEAR_H, OLIVE, angle=phi, alpha=alpha)
    if crank:
        pin = (GEAR_C[0] + CRANK_R * math.cos(phi), GEAR_C[1] + CRANK_R * math.sin(phi))
        rod(ctx, iso, GEAR_C, pin, GEAR_H + 4, 34, 12, BRASS, alpha, round_ends=True)
        cylinder(ctx, iso, pin[0], pin[1], GEAR_H + 16, 11, 14, shade(BRASS, 0.8), alpha)


def coupler_rod(ctx, iso, pin, tip, alpha=1.0, col=TERRA):
    rod(ctx, iso, pin, tip, GEAR_H + 30, 22, 10, col, alpha, round_ends=True)


def rocker(ctx, iso, P, tip, alpha=1.0):
    cylinder(ctx, iso, P[0], P[1], -40, 16, 76, STEEL, alpha)       # shaft (goes up to the arm)
    rod(ctx, iso, P, tip, GEAR_H + 18, 26, 12, BRASS, alpha, round_ends=True)
    cylinder(ctx, iso, tip[0], tip[1], GEAR_H + 30, 9, 16, shade(BRASS, 0.8), alpha)


def wiper_arm(ctx, iso, P, ang, alpha=1.0, L=380):
    a = ang + ARM_OFF
    ux, uy = math.cos(a), math.sin(a)
    tip = (P[0] + ux * L, P[1] + uy * L)
    cylinder(ctx, iso, P[0], P[1], 36, 22, 22, RUBBER, alpha)
    rod(ctx, iso, P, tip, 52, 16, 10, RUBBER, alpha, round_ends=True)
    b0 = (P[0] + ux * L * 0.35, P[1] + uy * L * 0.35)
    b1 = (P[0] + ux * L * 1.05, P[1] + uy * L * 1.05)
    rod(ctx, iso, b0, b1, 44, 10, 8, STEEL, alpha)
    return tip


def ground(ctx, iso, cx, cy, rx, ry, a=0.13):
    c = iso.p(cx, cy, -40)
    shadow(ctx, c[0], c[1], rx, ry, a)


SPIN = 2 * math.pi / 2.4      # crank: one full turn every 2.4 s


# ---------------- beat 2: motor + worm gear
def sc_worm(ctx, t, d, b):
    s = 1.55 + 0.12 * ease(seg(t, 0, d))
    iso = Iso.centred(60, 60, 20, s)
    ground(ctx, iso, 60, 60, 520, 230)
    phi = 0.35 * t
    phase = -9.0 * t                                   # worm spins much faster than the wheel
    wheel(ctx, iso, phi, crank=False)
    motor_and_worm(ctx, iso, phase)
    a_fast = ease(seg(t, b.at("بسرعة") - 0.2, b.at("بسرعة") + 0.3)) * (1 - ease(seg(t, b.at("السرعة") - 0.3, b.at("السرعة"))))
    c = iso.p(WORM_X, 40, GEAR_H / 2)
    for k in range(2):                                 # fast: double spinning arrows around the worm
        a0 = 6 * t + k * math.pi
        curved_arrow(ctx, c, 70 * s, a0, a0 + 2.0, TERRA, 6, 18, a_fast, squash=0.9)
    a_slow = ease(seg(t, b.at("يهدّي") - 0.1, b.at("يهدّي") + 0.4))
    gc = iso.p(GEAR_C[0], GEAR_C[1], GEAR_H)
    curved_arrow(ctx, gc, GEAR_R * s * 1.45, -2.4 + phi, -0.9 + phi, TERRA, 7, 22, a_slow, progress=ease_out(seg(t, b.at("يهدّي"), b.at("يهدّي") + 0.6)))
    tq = b.at("القوّة")
    if tq < t < tq + 1.0:
        pulse_ring(ctx, gc, seg(t, tq, tq + 1.0), r0=GEAR_R * s * 1.2, grow=120)


# ---------------- beat 3: the crank turns a full circle, pushing & pulling the rod
def sc_crank(ctx, t, d, b):
    phi = SPIN * t + 0.6
    pin, tip, tip2, ang = linkage(phi)
    s = 1.5 - 0.25 * ease_io(seg(t, b.at("يدزّ") - 0.6, b.at("يدزّ") + 0.4))
    fx = lerp(0, -60, ease_io(seg(t, b.at("يدزّ") - 0.6, b.at("يدزّ") + 0.4)))
    fy = lerp(0, -90, ease_io(seg(t, b.at("يدزّ") - 0.6, b.at("يدزّ") + 0.4)))
    iso = Iso.centred(fx, fy, 20, s)
    ground(ctx, iso, 0, 0, 480, 220)
    focus_mask(ctx, lambda c: _crank_draw(c, iso, t, phi, pin, tip, b), r_in=420, r_out=700)
    # ring on the crank (the "small arm") while it is named, arrow round the full turn
    ta = b.at("ذراع")
    ring(ctx, iso.p(pin[0], pin[1], GEAR_H + 30), 48, TERRA, ease(seg(t, ta - 0.2, ta + 0.2)) * (1 - ease(seg(t, ta + 1.2, ta + 1.6))), 5)
    tk = b.at("كامل")
    gc = iso.p(0, 0, GEAR_H)
    curved_arrow(ctx, gc, GEAR_R * s * 1.5, phi - 5.2, phi - 0.3, TERRA, 7, 22,
                 ease(seg(t, tk - 0.8, tk - 0.4)) * (1 - ease(seg(t, tk + 0.8, tk + 1.2))),
                 progress=ease_out(seg(t, tk - 0.8, tk + 0.2)))
    # push / pull double arrow along the rod
    tp = b.at("يدزّ")
    ap = ease(seg(t, tp - 0.1, tp + 0.3))
    if ap > 0:
        ux, uy = tip[0] - pin[0], tip[1] - pin[1]
        L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
        m = (pin[0] + ux * L * 0.5, pin[1] + uy * L * 0.5)
        q1 = iso.p(m[0] - ux * 70, m[1] - uy * 70, GEAR_H + 95)
        q2 = iso.p(m[0] + ux * 70, m[1] + uy * 70, GEAR_H + 95)
        double_arrow(ctx, q1, q2, TERRA, 6, ap)


def _crank_draw(ctx, iso, t, phi, pin, tip, b):
    motor_and_worm(ctx, iso, -9.0 * t)
    wheel(ctx, iso, phi)
    a_rod = ease(seg(t, b.at("عمود") - 0.4, b.at("عمود")))
    k = 0.25 + 0.75 * a_rod
    rocker(ctx, iso, P1, tip, k)
    coupler_rod(ctx, iso, pin, tip, k)


# ---------------- beat 4: whole linkage — rotation becomes back-and-forth, both arms in sync
def sc_linkage(ctx, t, d, b):
    phi = SPIN * t + 2.0
    pin, tip, tip2, ang = linkage(phi)
    s = 0.76 + 0.04 * ease(seg(t, 0, d))
    iso = Iso.centred(-10, -200, 60, s, at=(CX + 15, CY - 70))
    ground(ctx, iso, -10, -180, 560, 260)
    # draw back-to-front: far pivot P2 side, then P1, then wheel
    a_both = ease(seg(t, b.at("والمسّاحتين") - 0.5, b.at("والمسّاحتين")))
    rocker(ctx, iso, P2, tip2, 0.35 + 0.65 * a_both)
    rocker(ctx, iso, P1, tip)
    rod(ctx, iso, tip, tip2, GEAR_H + 44, 18, 9, shade(TERRA, 0.9), 0.35 + 0.65 * a_both, round_ends=True)
    motor_and_worm(ctx, iso, -9.0 * t)
    wheel(ctx, iso, phi)
    coupler_rod(ctx, iso, pin, tip)
    t1 = wiper_arm(ctx, iso, P1, ang)
    t2 = wiper_arm(ctx, iso, P2, ang, 0.35 + 0.65 * a_both)
    # back-and-forth arrows at the arm tips
    tr = b.at("رايح")
    a = ease(seg(t, tr - 0.3, tr + 0.2)) * (1 - ease(seg(t, b.at("والمسّاحتين") - 0.2, b.at("والمسّاحتين") + 0.2)))
    for P in (P1,):
        c = iso.p(P[0], P[1], 60)
        curved_arrow(ctx, c, 400 * s, -2.75, -1.75, TERRA, 7, 22, a)
        curved_arrow(ctx, c, 400 * s, -0.55, -1.55, TERRA, 7, 22, a)
    tb = b.at("بعض")
    for P in (P1, P2):
        if tb - 0.2 < t < tb + 0.8:
            pulse_ring(ctx, iso.p(P[0], P[1], 58), seg(t, tb - 0.2, tb + 0.8), r0=40, grow=90)


# ---------------- beat 5: spring presses the rubber; then back to the clean windscreen
CU_PIV = (-170, -200)          # close-up: arm pivot
CU_L = 380
CU_DROPS = _make_drops(120, 9, -2.0, -1.0, (-195, -365, 275, 125))


def cu_theta(t, b):
    """Close-up arm angle (world). Sweeps across the glass after the spring presses it down."""
    t0 = b.at("فما") - 1.6
    k = ease_io(seg(t, t0, t0 + 1.4)) - ease_io(seg(t, t0 + 1.6, t0 + 3.0))
    return 0.95 - 1.25 * k


def sc_spring(ctx, t, d, b):
    t_out = b.at("تابعنا") - 0.45
    k_out = ease(seg(t, t_out, t_out + 0.5))
    if k_out < 1:
        ctx.push_group()
        _spring_closeup(ctx, t, d, b)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - k_out)
    if k_out > 0:
        tt = t - t_out
        z = 2.1 - 1.05 * ease_io(seg(tt, 0.0, 2.4))
        k = ease_io(seg(tt, 0.0, 2.4))
        th = lambda x: REST + SWEEP * 0.5 * (1 - math.cos(2 * math.pi * clamp(x / 1.6)))
        ctx.push_group()
        ctx.save(); cam(ctx, lerp(PIV[0][0] + 170, 540, k), lerp(PIV[0][1] - 230, 800, k), z)
        windscreen(ctx, tt, th, drops=False)
        ctx.restore()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k_out)


def _spring_closeup(ctx, t, d, b):
    s = 1.45
    iso = Iso.centred(64, -120, 40, s)
    # glass panel
    ground(ctx, iso, 40, -120, 520, 230, 0.12)
    box(ctx, iso, -215, -385, -12, 505, 525, 12, GLASS)
    # drops (cleared as the blade passes)
    th_now = cu_theta(t, b)
    lo = min(cu_theta(x, b) for x in [t * i / 40 for i in range(41)]) if t > 0 else th_now
    hi = max(cu_theta(x, b) for x in [t * i / 40 for i in range(41)]) if t > 0 else th_now
    for (x, y, r, _) in CU_DROPS:
        dx, dy = x - CU_PIV[0], y - CU_PIV[1]
        rho, a = math.hypot(dx, dy), math.atan2(dy, dx)
        if 0.30 * CU_L < rho < 1.02 * CU_L and lo - 0.03 <= a <= hi + 0.03:
            continue
        disc(ctx, iso, x, y, 0.5, r, DROP, 0.5)
        disc(ctx, iso, x - r * 0.3, y - r * 0.3, 0.8, r * 0.35, CREAM, 0.85)
    # spring pull: arm starts lifted, the spring pulls it down onto the glass
    tp = b.at("يضغط")
    press = ease_back(seg(t, tp - 0.3, tp + 0.4))
    lift = 46 * (1 - press)
    th = th_now
    ux, uy = math.cos(th), math.sin(th)
    P = CU_PIV
    head_z = 70
    cylinder(ctx, iso, P[0], P[1], -12, 26, head_z + 12, RUBBER)                  # shaft + head
    hinge = (P[0] + ux * 40, P[1] + uy * 40)
    tip = (P[0] + ux * CU_L, P[1] + uy * CU_L)
    # arm as a tube sloping from the hinge down to the blade
    z_tip = 30 + lift
    tube(ctx, iso, (hinge[0], hinge[1], head_z), (tip[0], tip[1], z_tip), 11, shade(RUBBER, 1.25))
    # spring from the head back over the hinge to a point along the arm
    sa = (P[0] - ux * 10, P[1] - uy * 10, head_z + 34)
    f = 0.30
    sb = (hinge[0] + (tip[0] - hinge[0]) * f, hinge[1] + (tip[1] - hinge[1]) * f, head_z + (z_tip - head_z) * f + 18)
    spring(ctx, iso, sa, sb, 12, 9, BRASS, width=5)
    # blade: steel holder + rubber lip touching the glass
    b0 = (P[0] + ux * CU_L * 0.32, P[1] + uy * CU_L * 0.32)
    b1 = (P[0] + ux * CU_L * 1.02, P[1] + uy * CU_L * 1.02)
    zb = lift * 0.9
    rod(ctx, iso, b0, b1, zb + 0.5, 12, 8, RUBBER)
    rod(ctx, iso, b0, b1, zb + 8.5, 20, 12, STEEL)
    clip = (P[0] + ux * CU_L * 0.67, P[1] + uy * CU_L * 0.67)       # arm-to-blade clip
    zc = head_z + (z_tip - head_z) * ((CU_L * 0.67 - 40) / (CU_L - 40))
    tube(ctx, iso, (clip[0], clip[1], zb + 20), (clip[0], clip[1], zc), 9, shade(RUBBER, 1.25))
    # pressure arrows (down onto the glass)
    ap = ease(seg(t, tp - 0.2, tp + 0.2)) * (1 - ease(seg(t, tp + 1.3, tp + 1.7)))
    for f in [0.45, 0.70, 0.95]:
        q = (P[0] + ux * CU_L * f, P[1] + uy * CU_L * f)
        arrow(ctx, iso.p(q[0], q[1], 150 + lift), iso.p(q[0], q[1], 40 + lift), TERRA, 7, 22, ap)
    if tp + 0.1 < t < tp + 1.0:
        c = iso.p((b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2, 0)
        pulse_ring(ctx, c, seg(t, tp + 0.1, tp + 1.0), r0=120, grow=140)
    # spring highlight while it's named
    tn = b.at("ونابض")
    ring(ctx, iso.p((sa[0] + sb[0]) / 2, (sa[1] + sb[1]) / 2, (sa[2] + sb[2]) / 2), 62, TERRA,
         ease(seg(t, tn - 0.1, tn + 0.3)) * (1 - ease(seg(t, tn + 1.1, tn + 1.5))), 5)


SCENES = [sc_hook, sc_worm, sc_crank, sc_linkage, sc_spring]


# ================================================================ sound
def sfx(track, beats):
    hook, worm_b, crank, link, spr = beats
    # hook: rubber squeak + swish on every pass of the real wipers
    t = 0.0
    while t < hook.end:
        # passes happen at the extremes of the cosine; place swish mid-pass
        track.swish(max(0, hook.start + t), 0.5, 0.10)
        track.squeak(max(0, hook.start + t + 0.15), 0.25, 0.05)
        t += 0.725
    track.hum(worm_b.start + 0.2, link.end - 0.2, amp=0.05, freq=95)            # motor running
    track.ratchet(worm_b.start + worm_b.at("ترس"), worm_b.start + worm_b.at("ترس") + 0.7, rate=22, amp=0.12)
    track.thud(worm_b.start + worm_b.at("القوّة"), 0.35)
    track.click(crank.start + crank.at("ذراع"), 0.3)
    track.slide(crank.start + crank.at("يدزّ"), crank.start + crank.at("ويسحبه", end=True), 0.06)
    for k in range(3):
        track.swish(link.start + link.at("رايح") + k * 1.2, 0.45, 0.09)
    track.clack(link.start + link.at("بعض"), 0.3)
    track.spring(spr.start + spr.at("ونابض"), 0.18)
    track.clack(spr.start + spr.at("يضغط") + 0.1, 0.35)
    t0 = spr.start + spr.at("فما") - 1.6
    track.squeak(t0 + 0.1, 0.9, 0.06, 800, 1100)
    track.squeak(t0 + 1.7, 0.9, 0.06, 1100, 850)
    track.whoosh(spr.start + spr.at("تابعنا") - 0.45, 0.6, 0.10)
