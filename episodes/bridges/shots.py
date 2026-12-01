"""Episode 01 — sea bridges. One function per shot id in episode.json.

fn(ctx, t, d, s): t = seconds into the shot, d = shot length, s = Shot (s.at("word"), s.beat(t)).
Pacing rule: a new composition (cut, angle, overlay) at least every ~3 s, placed on spoken words
with cut_at(t, s, [...]); between cuts the camera keeps moving (punch / pans).
"""
from studio import *

DECK_Y, SURF_Y = 470, 600            # causeway elevation (flat illustration, world px)


# ================================================================ shared: the causeway at golden hour
def causeway_scene(ctx, t, scroll, cars=True, hero=None, pier_fx=None):
    """Side elevation of the King Fahd Causeway. scroll moves the piers (driving feel).
    hero=(x, colour) draws one car fixed at x (for tracking shots)."""
    g = cairo.LinearGradient(0, -900, 0, SURF_Y)
    g.add_color_stop_rgb(0, *DUSK_TOP); g.add_color_stop_rgb(0.62, *DUSK_MID); g.add_color_stop_rgb(1, *DUSK_HZ)
    ctx.rectangle(-900, -900, W + 1800, SURF_Y + 900); ctx.set_source(g); ctx.fill()
    sx, sy = 1480, 470
    gg = cairo.RadialGradient(sx, sy, 0, sx, sy, 560)
    gg.add_color_stop_rgba(0, *SUN, 0.95); gg.add_color_stop_rgba(0.25, *DUSK_HZ, 0.5); gg.add_color_stop_rgba(1, *DUSK_HZ, 0)
    ctx.arc(sx, sy, 560, 0, 2 * math.pi); ctx.set_source(gg); ctx.fill()
    ctx.arc(sx, sy, 58, 0, 2 * math.pi); ctx.set_source_rgb(*SUN); ctx.fill()
    ctx.move_to(-900, SURF_Y)                               # far shore (Bahrain skyline haze)
    for x in range(-900, W + 900, 40):
        ctx.line_to(x, SURF_Y - 12 - 7 * math.sin(x * 0.01) - 5 * math.sin(x * 0.033) - (22 if 1100 < x % 1700 < 1180 else 0))
    ctx.line_to(W + 900, SURF_Y); ctx.close_path(); ctx.set_source_rgba(*shade(DUSK_TOP, 1.2), 0.45); ctx.fill()
    off = -(scroll % 300)
    for i in range(-4, 12):                                 # piers (before the water: it tints them)
        x = off + i * 300 + 80
        ctx.rectangle(x - 22, DECK_Y + 34, 44, 1500); ctx.set_source_rgb(*shade(CONCRETE, 0.62)); ctx.fill()
        ctx.rectangle(x - 22, DECK_Y + 34, 14, 1500); ctx.set_source_rgb(*shade(CONCRETE, 0.8)); ctx.fill()
        ctx.rectangle(x - 48, DECK_Y + 30, 96, 16); ctx.set_source_rgb(*shade(CONCRETE, 0.55)); ctx.fill()
    water_section(ctx, -900, W + 900, SURF_Y, 1990, t, amp=5)
    g = cairo.LinearGradient(0, SURF_Y, 0, SURF_Y + 140)      # sunset glint on the water
    g.add_color_stop_rgba(0, *DUSK_HZ, 0.35); g.add_color_stop_rgba(1, *DUSK_HZ, 0)
    ctx.rectangle(1300, SURF_Y + 4, 360, 140); ctx.set_source(g); ctx.fill()
    ctx.rectangle(-900, DECK_Y, W + 1800, 34); ctx.set_source_rgb(*shade(CONCRETE, 0.85)); ctx.fill()
    ctx.rectangle(-900, DECK_Y + 26, W + 1800, 8); ctx.set_source_rgb(*shade(CONCRETE, 0.55)); ctx.fill()
    ctx.rectangle(-900, DECK_Y - 14, W + 1800, 4); ctx.set_source_rgb(*shade(CONCRETE, 0.5)); ctx.fill()
    for x in range(int(off) - 900, W + 900, 60):
        ctx.rectangle(x, DECK_Y - 14, 3, 14); ctx.fill()
    for k in range(6):                                      # lamp posts
        x = off * 1.0 + k * 600 - 300
        ctx.rectangle(x, DECK_Y - 120, 5, 106); ctx.set_source_rgb(*shade(CONCRETE, 0.45)); ctx.fill()
        ctx.arc(x + 14, DECK_Y - 120, 7, 0, 2 * math.pi); ctx.set_source_rgb(*SUN); ctx.fill()
    if cars:
        for k, (spd, ph) in enumerate(((140, 0), (110, 600), (170, 1100), (125, 1500), (150, 300))):
            x = (ph + t * spd) % (W + 400) - 200
            car(ctx, x, DECK_Y, 0.62, CAR_COLS[k])
    if hero:
        car(ctx, hero[0], DECK_Y, 0.62, hero[1])


def pier_x_near(scroll, x=CX):
    off = -(scroll % 300)
    return min((off + i * 300 + 80 for i in range(-4, 12)), key=lambda p: abs(p - x))


# ================================================================ chapter 0 — cold open
@shot("causeway_drive", bg="dusk")
def causeway_drive(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["أكيد", "خمسة", "والبحر", "بس", "واقف"])
    if i == 0:                                     # wide establishing shot
        ctx.save(); punch(ctx, tl, dl, 0.06); causeway_scene(ctx, t, t * 40); ctx.restore()
        place_tag(ctx, "جسر الملك فهد", "السعودية – البحرين", seg(tl, 0.4, 1.0))
    elif i == 1:                                   # tracking a car, piers rushing past
        ctx.save(); cam(ctx, CX, DECK_Y - 30, 2.3 + 0.1 * tl / dl)
        causeway_scene(ctx, t, t * 420, cars=False, hero=(CX, CAR_COLS[0])); ctx.restore()
        motion_lines(ctx, (CX - 150, DECK_Y - 60), (1, 0), n=3, length=120, col=WHITE, alpha=0.5)
    elif i == 2:                                   # high wide + 25 km
        ctx.save(); cam(ctx, CX, 520, 0.85 + 0.05 * tl / dl); causeway_scene(ctx, t, t * 40); ctx.restore()
        headline(ctx, "٢٥ كيلو", seg(tl, 0.0, 0.5), y=250, sub="فوق البحر")
        k = ease_out(seg(tl, 0.3, 1.4))
        double_arrow(ctx, (200, 690), (200 + 1520 * k, 690), AMBER, 6, ease(seg(tl, 0.2, 0.5)))
    elif i == 3:                                   # water-level low angle
        ctx.save(); cam(ctx, CX + 120 * tl / dl, SURF_Y - 40, 1.6); causeway_scene(ctx, t, t * 60); ctx.restore()
    elif i == 4:                                   # push in on a pier: the question
        sc = s.at("بس")
        px = pier_x_near(sc * 40)
        z = 1.0 + 0.9 * ease_io(seg(tl, 0, dl))
        ctx.save(); cam(ctx, lerp(CX, px, ease_io(seg(tl, 0, dl))), lerp(560, 640, ease_io(seg(tl, 0, dl))), z)
        causeway_scene(ctx, t, sc * 40); ctx.restore()
    else:                                          # dive under the surface
        k = ease_io(seg(tl, 0, dl))
        sc = s.at("بس")
        px = pier_x_near(sc * 40)
        ctx.save(); cam(ctx, px, 640 + 900 * k, 1.9 - 0.6 * k)
        causeway_scene(ctx, t, sc * 40)
        g = cairo.LinearGradient(0, SURF_Y + 200, 0, 1990)
        g.add_color_stop_rgba(0, *WATER_D, 0); g.add_color_stop_rgba(1, *WATER_D, 0.9)
        ctx.rectangle(-900, SURF_Y + 200, W + 1800, 1800); ctx.set_source(g); ctx.fill()
        bubbles(ctx, px + 60, 1500, 800, t, n=10, seed=3, alpha=0.5 * k)
        ctx.restore()
        headline(ctx, "واقف على إيش؟", seg(tl, 0.5, 1.0), y=CY, size=96)


# ---------------------------------------------------------------- pier x-ray
def pier_model(ctx, iso, t, a_piles=1.0, water_a=0.42, ship_x=None):
    shadow(ctx, *iso.p(0, 0, -780), 620, 230, 0.35)
    X0, Y0, SZ = -330, -330, 660
    box(ctx, iso, X0, Y0, -780, SZ, SZ, 180, ROCK)
    box(ctx, iso, X0, Y0, -600, SZ, SZ, 110, MUD)
    box(ctx, iso, X0, Y0, -490, SZ, SZ, 70, SILT)
    for py in (-95, 95):
        cylinder(ctx, iso, 0, py, -720, 44, 300, CONCRETE, 0.30 + 0.70 * a_piles)
    box(ctx, iso, -45, -150, -420, 90, 300, 480, shade(CONCRETE, 0.92))
    box(ctx, iso, X0, Y0, -420, SZ, SZ, 480, WATER, alpha=water_a, edge=False)
    if ship_x is not None:                         # on the water, behind the deck
        ctx.save(); ctx.translate(*iso.p(ship_x, -300, 60)); ctx.scale(0.22, 0.22); ship(ctx, 0, 0, t=t); ctx.restore()
    box(ctx, iso, -45, -150, 60, 90, 300, 90, shade(CONCRETE, 0.92))
    box(ctx, iso, -360, -170, 150, 720, 340, 40, CONCRETE)
    iso_traffic(ctx, iso, t, -340, 340, [(-80, -1), (80, 1)], 190, n=3, speed=90)


@shot("pier_cutaway")
def pier_cutaway(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["خرسانية", "بعضها", "طيب", "ولا", "والموية", "والملح", "والسفن"])
    view = [  # (world focus z, scale) per segment: wide, piles, piles+card, dark question, water, flow, salt, ships
        (-200, 0.62), (-560, 1.05), (-560, 0.9), (-250, 0.62), (-40, 0.72), (-300, 0.95), (-120, 1.15), (40, 0.74)]
    fz, sc = view[min(i, len(view) - 1)]
    if i == 3 and tl >= dl * 0.55:
        fz, sc = -420, 0.95
    iso = Iso.centred(0, 0, fz, sc * (1 + 0.05 * tl / max(dl, 0.1)))
    ship_x = (-150 + tl * 70) if i == 7 else None
    pier_model(ctx, iso, t, a_piles=1.0 if i in (1, 2) else 0.45, ship_x=ship_x)
    if i == 1:
        for py in (-95, 95):
            ring(ctx, iso.p(0, py, -600), 80 * sc, AMBER, ease(seg(tl, 0, 0.4)), 5)
        label(ctx, "أعمدة خرسانية مغروسة", "Concrete piles", 1450, 300, seg(tl, 0.2, 0.6),
              target=iso.p(0, 95, -560))
    elif i == 2:
        fact_card(ctx, "٣١٣ طن", "وزن أثقل أسطوانة فيها", 1450, 420, seg(tl, 0.1, 0.5))
    elif i == 3 and tl < dl * 0.55:
        ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0, 0, 0, 0.45 * ease(seg(tl, 0, 0.4))); ctx.fill()
        headline(ctx, "كيف تحط عمود… في مكان ما تشوف قاعه؟", seg(tl, 0.1, 0.6), size=78)
    elif i == 3:
        for j in range(3):
            pulse_ring(ctx, iso.p(0, 0, -420), seg((tl - dl * 0.55 + j * 0.45) % 1.35, 0, 1.35),
                       r0=120, grow=220, col=AMBER, squash=0.5)
        headline(ctx, "؟", 1.0, y=300, size=140)
    elif i == 4:
        chip(ctx, "ما تقدر تصبّ خرسانة في الموية", CX, 90, seg(tl, 0.1, 0.4), WATER_L)

        def pour(c, x, y, r):                      # concrete poured into water scatters and drifts away
            c.rectangle(x - r, y - r, 2 * r, 2 * r); c.set_source_rgb(*shade(WATER, 1.05)); c.fill()
            c.rectangle(x - r, y - r, 2 * r, r * 0.45); c.set_source_rgb(*SKY_HZ); c.fill()
            c.rectangle(x - 30, y - r, 60, r * 0.45); c.set_source_rgb(*CONCRETE_D); c.fill()
            rnd = random.Random(5)
            for n in range(90):
                age = (tl * 0.9 + rnd.random()) % 1.0
                px = x + rnd.uniform(-20, 20) + age * rnd.uniform(40, 260)
                py = y - r * 0.55 + age * rnd.uniform(60, r * 1.4)
                c.arc(px, py, 4 + 10 * age, 0, 2 * math.pi); c.set_source_rgba(*CONCRETE, 0.85 * (1 - age)); c.fill()
            c.rectangle(x - r, y + r * 0.75, 2 * r, r); c.set_source_rgb(*SAND); c.fill()
        inset(ctx, 1500, 520, 240, pour, seg(tl, 0.1, 0.5))
        mark(ctx, 1680, 330, False, seg(tl, 1.0, 1.4))
    elif i == 5:
        q = iso.p(-330, 0, -150)
        for j in range(3):
            motion_lines(ctx, (q[0] + 100 * j, q[1] + 40 * j), (1, 0.45), n=3, length=120, col=CYAN, alpha=0.9, width=6)
        chip(ctx, "تيارات", 1500, 830, seg(tl, 0.1, 0.4), CYAN)
    elif i == 6:
        chip(ctx, "ملح يتسلّل للحديد", 1500, 830, seg(tl, 0.1, 0.4), WHITE)

        def salt(c, x, y, r):                      # salt creeps into the concrete; the steel inside rusts
            c.rectangle(x - r, y - r, 2 * r, 2 * r); c.set_source_rgb(*CONCRETE); c.fill()
            c.rectangle(x - r, y - r, r * 0.35, 2 * r); c.set_source_rgb(*WATER); c.fill()
            k = clamp(tl / max(dl, 0.5))
            rust = mix(STEEL, (0.72, 0.32, 0.12), ease(seg(k, 0.45, 1.0)))
            c.rectangle(x + r * 0.15, y - r, 34, 2 * r); c.set_source_rgb(*rust); c.fill()
            rnd = random.Random(9)
            for n in range(70):
                depth = clamp(k * 1.3 - rnd.random() * 0.5)
                px = x - r * 0.65 + depth * r * 0.85 + rnd.uniform(-8, 8)
                py = y - r + rnd.random() * 2 * r
                c.rectangle(px - 4, py - 4, 8, 8); c.set_source_rgba(*WHITE, 0.95); c.fill()
        inset(ctx, 1500, 520, 240, salt, seg(tl, 0.1, 0.5))
    elif i == 7:
        chip(ctx, "سفن", CX, 90, seg(tl, 0.1, 0.4), ORANGE)


# ---------------------------------------------------------------- teasers
def _teaser_caisson(ctx, t):
    background(ctx, "underwater")
    seabed_layers(ctx, -50, W + 50, [(wavy(860, 10), SILT, "sand"), (wavy(990, 12, phase=1), MUD, "mud")], seed=6)
    ctx.new_path(); ctx.move_to(660, 400); ctx.line_to(1260, 400); ctx.line_to(1300, 880); ctx.line_to(620, 880); ctx.close_path()
    ctx.set_source_rgb(*TIMBER); ctx.fill()
    ctx.rectangle(700, 640, 520, 240); ctx.set_source_rgb(*shade(SUN, 0.85)); ctx.fill()
    for j, x in enumerate((780, 900, 1030, 1140)):
        person(ctx, x, 878, 120, NAVY, 0.95)
        ctx.set_source_rgb(*NAVY); ctx.set_line_width(5)
        ctx.move_to(x + 10, 810); ctx.line_to(x + 40, 850 + 8 * math.sin(t * 7 + j)); ctx.stroke()
    ctx.rectangle(940, 120, 40, 290); ctx.set_source_rgb(*shade(TIMBER, 0.85)); ctx.fill()
    bubbles(ctx, 960, 400, 120, t, 10, 5, 0.6)


def _teaser_quake(ctx, t, k):
    background(ctx, "sky")
    water_section(ctx, -50, W + 50, 760, 1100, t)
    shake = 7 * math.sin(t * 40) * (1 - k)
    x2 = 1280 + 60 * ease_out(k)
    for x in (640 + shake, x2 + shake):
        ctx.rectangle(x - 22, 260, 44, 520); ctx.set_source_rgb(*shade(CONCRETE, 0.8)); ctx.fill()
    ctx.set_source_rgb(*STEEL_D); ctx.set_line_width(6)
    ctx.move_to(300, 700); ctx.curve_to(520, 300, 560, 270, 640 + shake, 262)
    ctx.curve_to(900, 560, 1040, 560, x2 + shake, 262); ctx.curve_to(1400, 280, 1500, 400, 1620, 700); ctx.stroke()
    double_arrow(ctx, (640, 860), (x2, 860), ORANGE, 7, ease(k))


def _teaser_ship(ctx, t, k):
    background(ctx, "dark")
    ctx.rectangle(0, 640, W, 440); ctx.set_source_rgb(*WATER_D); ctx.fill()
    ctx.rectangle(-50, 330, W + 100, 34); ctx.set_source_rgb(*shade(CONCRETE, 0.45)); ctx.fill()
    for x in (520, 1040, 1560):
        ctx.rectangle(x - 26, 364, 52, 420); ctx.set_source_rgb(*shade(CONCRETE, 0.38)); ctx.fill()
    ship(ctx, lerp(-400, 560, ease_out(k)), 650, 0.95, 1, t=t)


@shot("teasers", transition="cut", bg="dusk")
def teasers(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["عمّال", "لزلزال", "لسفينة", "وبنرجع", "ونعرف", "أربعين"], lead=0.2)
    if i == 0 and tl < dl * 0.5:
        ctx.save(); cam(ctx, CX, 560, 1.15 - 0.1 * tl / dl); causeway_scene(ctx, t, t * 40); ctx.restore()
    elif i == 0:                                   # quick drop below the surface
        ctx.save(); cam(ctx, CX, 900 + 200 * tl / dl, 1.2); causeway_scene(ctx, t, t * 40); ctx.restore()
        headline(ctx, "تحت الجسور البحرية", seg(tl, dl * 0.5, dl * 0.5 + 0.4), y=300, size=80)
    elif i == 1:
        ctx.save(); punch(ctx, tl, dl, 0.08); _teaser_caisson(ctx, t); ctx.restore()
        place_tag(ctx, "نيويورك", "١٨٧٠", seg(tl, 0.1, 0.5))
    elif i == 2:
        ctx.save(); punch(ctx, tl, dl, 0.08); _teaser_quake(ctx, t, seg(tl, 0.3, dl - 0.3)); ctx.restore()
        place_tag(ctx, "اليابان", "١٩٩٥", seg(tl, 0.1, 0.5))
    elif i == 3:
        ctx.save(); punch(ctx, tl, dl, 0.08); _teaser_ship(ctx, t, seg(tl, 0, dl)); ctx.restore()
        place_tag(ctx, "بالتيمور", "٢٠٢٤", seg(tl, 0.1, 0.5))
    else:
        k = ease_io(seg(t, s.at("وبنرجع") - 0.2, d))
        if i == 5:                                 # close on a pier at the waterline
            px = pier_x_near(t * 40)
            ctx.save(); cam(ctx, px, 600, 2.2 + 0.15 * tl / dl); causeway_scene(ctx, t, t * 40); ctx.restore()
        else:
            ctx.save(); cam(ctx, CX, 560 + 40 * (1 - k), 1.3 - 0.3 * k); causeway_scene(ctx, t, t * 40); ctx.restore()
        if i == 4:
            place_tag(ctx, "جسر الملك فهد", None, seg(tl, 0.1, 0.5))
        elif i == 6:
            fact_card(ctx, "منذ ١٩٨٦", "وهو واقف فوق البحر", CX, 250, seg(tl, 0.0, 0.5), size=96)
    for tc in (s.at(w) - 0.2 for w in ("عمّال", "لزلزال", "لسفينة", "وبنرجع")):
        if tc <= t < tc + 0.12:                    # white flash on each hard cut
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*WHITE, 0.55 * (1 - (t - tc) / 0.12)); ctx.fill()


# ================================================================ chapter 1
LAYERS = [(wavy(560, 12), SAND, "sand"), (wavy(700, 16, phase=2), MUD, "mud"),
          (wavy(860, 14, phase=4), SILT, "sand"), (wavy(990, 20, phase=1), ROCK, "rock")]


@shot("seabed_layers", bg="underwater")
def seabed_layers_shot(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["ليش", "لأن", "أول", "لو", "بيغوص", "مثل"])
    tb = s.at("لو", default=d * 0.5)
    tg = s.at("بيغوص", default=tb + 1.2)
    if i == 0:                                     # looking down at the surface from above
        background(ctx, "sky")
        ctx.save(); punch(ctx, tl, dl, 0.06)
        water_section(ctx, -50, W + 50, 700, 1200, t, amp=8)
        ctx.restore()
        headline(ctx, "نبدأ من الأساس", seg(tl, 0.2, 0.7), y=360, size=90)
        return
    ctx.save()
    if i == 1:
        cam(ctx, CX, 420 + 140 * ease_io(seg(tl, 0, dl)), 1.25)
    elif i == 2 and tl < dl * 0.5:
        punch(ctx, tl, dl, 0.04)
    elif i == 2:
        cam(ctx, 700 + 500 * (tl - dl * 0.5) / dl, 760, 1.5)
    elif i == 3:
        cam(ctx, 760, 640, 1.6 + 0.08 * tl / dl)
    elif i == 4:
        cam(ctx, 980, 420, 1.1 + 0.1 * tl / dl)
    elif i == 5:
        cam(ctx, 980, 600, 1.7 + 0.1 * tl / dl)
    elif tl < dl * 0.5:
        punch(ctx, tl, dl, 0.03)
    else:
        cam(ctx, 980, 600, 1.35)
    water_section(ctx, -400, W + 400, 120, 620, t, amp=5)
    reveal = 1.0 if i >= 2 else ease(seg(tl, 0.2, dl))
    seabed_layers(ctx, -400, W + 400, LAYERS, seed=11, alpha=reveal)
    drop = ease_in(seg(t, tb - 0.2, tb + 1.2))
    sink = ease_out(seg(t, tg - 0.2, tg + 2.2))
    by = lerp(-300, 470, drop) + 110 * sink
    ctx.save(); ctx.translate(980, by + 40); ctx.rotate(math.radians(9 * sink))
    ctx.rectangle(-110, -80, 220, 160); ctx.set_source_rgb(*shade(CONCRETE, 0.85)); ctx.fill()
    ctx.rectangle(-110, -80, 220, 22); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.restore()
    if sink > 0:
        for sx in (-1, 1):
            ctx.arc(980 + sx * 140, 560, 26 * sink, math.pi, 2 * math.pi); ctx.set_source_rgb(*shade(MUD, 1.15)); ctx.fill()
    ctx.restore()
    if i == 1:
        headline(ctx, "ليش ما نحطه على القاع وخلاص؟", seg(tl, dl * 0.4, dl * 0.4 + 0.5), y=250, size=76)
    if i == 2 and tl < dl * 0.5:
        headline(ctx, "قاع البحر مو أرض صلبة", seg(tl, 0.2, 0.7), y=250, size=80)
    if i == 3:
        label(ctx, "طين ورمل ناعم", "Soft mud & sand", 560, 300, seg(tl, 0.1, 0.5), target=(760, 640))
    if i == 4:
        chip(ctx, "ثقيل", 980, 200, seg(tl, 0.1, 0.4), ORANGE)
    if i == 5:
        arrow(ctx, (1180, 380), (1180, 560), ORANGE, 8, 24, ease(seg(tl, 0, 0.3)))
    if i == 6 and tl >= dl * 0.5:
        ring(ctx, (980, 600), 190, ORANGE, ease(seg(tl, dl * 0.5, dl * 0.5 + 0.3)), 6)
    if i == 6 and tl < dl * 0.5:                   # analogy inset: a footprint sinking into wet sand
        a = ease(seg(tl, 0, 0.4))
        cx_, cy_, r = 1500, 330, 210
        ctx.arc(cx_, cy_, r, 0, 2 * math.pi); ctx.set_source_rgba(*SAND, a); ctx.fill_preserve()
        ctx.set_source_rgba(*WHITE, a); ctx.set_line_width(6); ctx.stroke()
        sinkf = ease_out(seg(tl, 0.3, 1.6))
        ctx.save(); ctx.translate(cx_, cy_ + 20 * sinkf); ctx.scale(1, 1.6)
        ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.set_source_rgba(*shade(SAND, 0.72), a); ctx.fill(); ctx.restore()
        for j in range(5):
            ctx.arc(cx_ - 50 + j * 25, cy_ - 105 + 20 * sinkf + abs(j - 2) * 6, 13, 0, 2 * math.pi)
            ctx.set_source_rgba(*shade(SAND, 0.72), a); ctx.fill()
        label(ctx, "زي رمل الشاطئ المبلول", None, cx_, cy_ + r + 50, seg(tl, 0.3, 0.7), size=34)


# ================================================================ chapter 6
CAUSEWAY = [(50.205, 26.170), (50.29, 26.180), (50.33, 26.185), (50.40, 26.180), (50.47, 26.180)]
KING_HAMAD = [(50.205, 26.215), (50.33, 26.222), (50.47, 26.212)]          # planned; drawn schematically


@shot("gulf_map", bg="dark")
def gulf_map(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["لجسر", "اسمه", "طريق", "وللحين"])
    boxes = [(44.0, 21.5, 58.0, 31.0), (48.6, 25.2, 51.6, 27.0), (49.75, 25.85, 50.85, 26.5),
             (49.95, 25.95, 50.70, 26.40), (49.6, 25.7, 51.0, 26.6)]
    b0 = boxes[i]
    b1 = boxes[min(i + 1, len(boxes) - 1)] if i in (0, 1) else boxes[i]
    m = GeoMap(lerp_box(b0, b1, ease_io(seg(tl, 0.2, dl))), rect=(0, 0, W, H))
    names = {"SAU": (46.5, 24.2), "BHR": (50.55, 26.03)} if i == 0 else {"BHR": (50.58, 26.0)}
    m.draw(ctx, highlight={"BHR": LAND_HL}, names=names)
    vignette(ctx, 0.3)
    m.line(ctx, CAUSEWAY, 1.0 if i >= 2 else seg(tl, 0.6, dl), ORANGE, 12)
    if i >= 1:
        x, y = m.p(50.33, 26.15)
        label(ctx, "جسر الملك فهد", "King Fahd Causeway – 1986", x, y + 150, 1.0 if i > 1 else seg(tl, 1.0, 1.5),
              target=(x, y + 10))
    if i >= 2:
        m.line(ctx, KING_HAMAD, 1.0 if i > 2 else seg(tl, 0.2, 1.6), WHITE, 9, dashed=True)
        x2, y2 = m.p(50.33, 26.26)
        label(ctx, "جسر الملك حمد", "King Hamad Causeway", x2, y2 - 150, 1.0 if i > 2 else seg(tl, 0.6, 1.1),
              target=(x2, y2 - 10), accent=WHITE)
    if i == 3:
        chip(ctx, "طريق", CX - 110, 880, seg(tl, 0.0, 0.3)); chip(ctx, "قطار", CX + 110, 880, seg(tl, 0.4, 0.7))
    if i == 4:
        chip(ctx, "مخطط – لم يُبنَ بعد", CX, 880, seg(tl, 0.0, 0.4), WHITE)


# ================================================================ shared helpers (chapters 3+)
SURF = 420


def sea_side(ctx, t, surf=SURF, bed=900, sky=True):
    if sky:
        ctx.rectangle(-800, -800, W + 1600, surf + 800); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -800, W + 800, surf, bed + 40, t, amp=4)
    seabed_layers(ctx, -800, W + 800, [(wavy(bed, 8), SAND, "sand"), (wavy(bed + 110, 12, phase=2), MUD, "mud")], seed=71)


def bridge_silhouette(ctx, kind, x0, x1, y_deck, tower_h, col=None, alpha=1.0, piers=6):
    """Side elevation: 'suspension' or 'stayed'. Deck from x0 to x1 at y_deck."""
    col = col or shade(CONCRETE, 0.8)
    ctx.set_source_rgba(*col, alpha)
    ctx.rectangle(x0, y_deck, x1 - x0, 16); ctx.fill()
    for k in range(piers + 1):
        x = x0 + (x1 - x0) * k / piers
        ctx.rectangle(x - 6, y_deck + 16, 12, 140); ctx.fill()
    ta, tb = x0 + (x1 - x0) * 0.28, x0 + (x1 - x0) * 0.72
    for tx in (ta, tb):
        ctx.rectangle(tx - 12, y_deck - tower_h, 24, tower_h + 150); ctx.fill()
    ctx.set_line_width(4)
    if kind == "suspension":
        ctx.move_to(x0, y_deck); ctx.line_to(ta, y_deck - tower_h)
        ctx.curve_to(ta + (tb - ta) * 0.35, y_deck - 10, ta + (tb - ta) * 0.65, y_deck - 10, tb, y_deck - tower_h)
        ctx.line_to(x1, y_deck); ctx.stroke()
        for k in range(1, 14):
            x = ta + (tb - ta) * k / 14
            u = (x - ta) / (tb - ta)
            yc = y_deck - tower_h + tower_h * 4 * u * (1 - u) * 0.95
            ctx.move_to(x, yc); ctx.line_to(x, y_deck); ctx.stroke()
    else:
        for tx in (ta, tb):
            for k in range(1, 7):
                for sg in (-1, 1):
                    ctx.move_to(tx, y_deck - tower_h + k * tower_h * 0.08)
                    ctx.line_to(tx + sg * k * (tb - ta) * 0.07, y_deck)
        ctx.stroke()


def map_beat(ctx, box0, box1, k, pin=None, pin_k=1.0, hl=None, names=None, line=None, line_k=1.0):
    m = GeoMap(lerp_box(box0, box1, ease_io(k)))
    m.draw(ctx, highlight=hl or {}, names=names)
    vignette(ctx, 0.3)
    if line:
        m.line(ctx, line, line_k, ORANGE, 10)
    if pin:
        m.pin(ctx, pin[0], pin[1], pin_k, ORANGE, 14)
    return m


def diver(ctx, x, y, s=1.0, t=0.0, ang=-0.15):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -70, -18, 120, 36, 18); ctx.set_source_rgb(*RUBBER); ctx.fill()            # body
    ctx.arc(64, 0, 20, 0, 2 * math.pi); ctx.fill()                                           # head
    ctx.arc(70, -2, 10, 0, 2 * math.pi); ctx.set_source_rgb(*AMBER); ctx.fill()             # mask
    rrect(ctx, -50, -38, 80, 20, 10); ctx.set_source_rgb(*STEEL); ctx.fill()                # tank
    kick = 12 * math.sin(t * 5)
    ctx.move_to(-70, -10); ctx.line_to(-130, -20 + kick); ctx.line_to(-130, 6 + kick); ctx.close_path()
    ctx.set_source_rgb(*ORANGE); ctx.fill()
    ctx.restore()


def rov(ctx, x, y, s=1.0, t=0.0, beam=0.0, tether_to=None):
    if tether_to:
        ctx.set_source_rgb(*AMBER); ctx.set_line_width(4)
        ctx.move_to(x, y - 40 * s); ctx.curve_to(x + 80, y - 300, tether_to[0] - 80, tether_to[1] + 200, *tether_to); ctx.stroke()
    if beam > 0:
        ctx.move_to(x + 60 * s, y); ctx.line_to(x + 420 * s, y - 120 * s); ctx.line_to(x + 420 * s, y + 160 * s); ctx.close_path()
        ctx.set_source_rgba(*SUN, 0.25 * beam); ctx.fill()
    ctx.save(); ctx.translate(x, y + 4 * math.sin(t * 2)); ctx.scale(s, s)
    rrect(ctx, -70, -40, 140, 80, 10); ctx.set_source_rgb(*AMBER); ctx.fill()
    ctx.rectangle(-70, -40, 140, 18); ctx.set_source_rgb(*shade(AMBER, 0.75)); ctx.fill()
    for dx in (-60, 60):
        ctx.arc(dx, 30, 14, 0, 2 * math.pi); ctx.set_source_rgb(*RUBBER); ctx.fill()
    ctx.arc(60, 0, 12, 0, 2 * math.pi); ctx.set_source_rgb(*SUN); ctx.fill()
    ctx.restore()


def iso_caisson(ctx, iso, x, y, z, L, Wd, H, col=CONCRETE, alpha=1.0, cells=0.0, legs=0.0):
    """Box foundation; cells>0 shows the hollow cell grid on top; legs>0 adds two tower legs."""
    box(ctx, iso, x - L / 2, y - Wd / 2, z, L, Wd, H, col, alpha)
    if cells > 0:
        n = 5
        for a in range(n):
            for b in range(n):
                cx, cy = x - L / 2 + (a + 0.5) * L / n, y - Wd / 2 + (b + 0.5) * Wd / n
                pts = [iso.p(cx - L / n * 0.38, cy - Wd / n * 0.38, z + H), iso.p(cx + L / n * 0.38, cy - Wd / n * 0.38, z + H),
                       iso.p(cx + L / n * 0.38, cy + Wd / n * 0.38, z + H), iso.p(cx - L / n * 0.38, cy + Wd / n * 0.38, z + H)]
                poly(ctx, pts); ctx.set_source_rgba(*shade(col, 0.45), cells * alpha); ctx.fill()
    if legs > 0:
        for dy in (-Wd * 0.22, Wd * 0.22):
            cylinder(ctx, iso, x, y + dy, z + H, Wd * 0.12, 260 * legs, STEEL, alpha)



# ================================================================ sound
@shot_sfx("causeway_drive")
def _sfx_drive(tr, s):
    tr.sea(s.start, s.end + 0.5, 0.07)
    t1 = s.start + s.at("أكيد") - 0.15
    tr.whoosh(t1 - 0.2, 0.5, 0.06)
    for k in range(4):
        tr.car_pass(t1 + 0.2 + k * 0.7, 0.8, 0.06)
    for w in ("خمسة", "والبحر", "بس"):
        tr.swish(s.start + s.at(w) - 0.25, 0.35, 0.05)
    td = s.start + s.at("واقف") - 0.15
    tr.whoosh(td, 1.2, 0.09)
    tr.underwater(td + 0.6, s.end + 0.6, 0.07)


@shot_sfx("pier_cutaway")
def _sfx_cutaway(tr, s):
    tr.underwater(s.start, s.end, 0.05)
    for w in ("خرسانية", "بعضها", "طيب", "ولا", "والموية", "والملح", "والسفن"):
        tr.swish(s.start + s.at(w) - 0.25, 0.3, 0.05)
    tr.thud(s.start + s.at("بعضها") + 0.2, 0.3, 60)
    tr.pop(s.start + s.at("طيب") + 0.1, 0.12)


@shot_sfx("teasers")
def _sfx_teasers(tr, s):
    t1, t2, t3, t4 = (s.start + s.at(w) - 0.2 for w in ("عمّال", "لزلزال", "لسفينة", "وبنرجع"))
    tr.sea(s.start, t1, 0.05)
    for k in range(6):
        tr.clack(t1 + 0.1 + k * 0.32, 0.12)
    tr.rumble(t2, t3, 0.24)
    tr.underwater(t3, t4, 0.08)
    tr.thud(t4 - 0.4, 0.3, 55)
    tr.sea(t4, s.end, 0.06)
    for tc in (t1, t2, t3, t4):
        tr.click(tc, 0.18, 1800, 0.01)


@shot_sfx("seabed_layers")
def _sfx_seabed(tr, s):
    tr.sea(s.start, s.start + s.at("ليش"), 0.05)
    tr.whoosh(s.start + s.at("ليش") - 0.3, 0.8, 0.07)
    tr.underwater(s.start + s.at("ليش"), s.end, 0.05)
    tr.thud(s.start + s.at("لو") + 1.2, 0.3, 60)
    tr.slide(s.start + s.at("بيغوص"), s.start + s.at("بيغوص") + 2.0, 0.05)


@shot_sfx("gulf_map")
def _sfx_map(tr, s):
    for w in ("لجسر", "اسمه", "طريق", "وللحين"):
        tr.swish(s.start + s.at(w) - 0.25, 0.35, 0.05)
