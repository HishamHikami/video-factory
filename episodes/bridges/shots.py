"""Episode 01 — sea bridges. One function per shot id in episode.json.
Signature: fn(ctx, t, d, s) with t = seconds into the shot, d = shot length, s = Shot (s.at("word")).
"""
from studio import *

DECK_Y, SURF_Y = 470, 600            # causeway elevation (flat illustration)


# ================================================================ shared drawing
def causeway_scene(ctx, t, scroll, sunset=1.0, cars=True):
    """Side elevation of the King Fahd Causeway at golden hour, in world coords (y 0..1950).
    scroll: horizontal travel in px (piers move left as we 'drive')."""
    g = cairo.LinearGradient(0, -1200, 0, SURF_Y)
    g.add_color_stop_rgb(0, *SKY); g.add_color_stop_rgb(0.75, *mix(SKY, SKY2, sunset)); g.add_color_stop_rgb(1, *SKY2)
    ctx.rectangle(-200, -1200, W + 400, SURF_Y + 1200); ctx.set_source(g); ctx.fill()
    sx, sy = 1480, 430                                     # low sun + glow
    gg = cairo.RadialGradient(sx, sy, 0, sx, sy, 520)
    gg.add_color_stop_rgba(0, *CREAM, 0.9 * sunset); gg.add_color_stop_rgba(1, *SKY2, 0)
    ctx.arc(sx, sy, 520, 0, 2 * math.pi); ctx.set_source(gg); ctx.fill()
    ctx.arc(sx, sy, 62, 0, 2 * math.pi); ctx.set_source_rgba(*shade(CREAM, 1.0), 0.95); ctx.fill()
    # distant shoreline
    ctx.move_to(-200, SURF_Y)
    for x in range(-200, W + 240, 40):
        ctx.line_to(x, SURF_Y - 14 - 8 * math.sin(x * 0.01) - 6 * math.sin(x * 0.033))
    ctx.line_to(W + 200, SURF_Y); ctx.close_path(); ctx.set_source_rgba(*shade(SAND_D, 0.85), 0.55); ctx.fill()
    # piers (drawn before the water so the water tints their submerged part)
    off = -(scroll % 300)
    for i in range(-1, 9):
        x = off + i * 300 + 80
        ctx.rectangle(x - 22, DECK_Y + 34, 44, 1500); ctx.set_source_rgb(*shade(CONCRETE, 0.82)); ctx.fill()
        ctx.rectangle(x - 22, DECK_Y + 34, 12, 1500); ctx.set_source_rgb(*shade(CONCRETE, 0.95)); ctx.fill()
        ctx.rectangle(x - 46, DECK_Y + 30, 92, 14); ctx.set_source_rgb(*shade(CONCRETE, 0.7)); ctx.fill()   # pier cap
    water_section(ctx, -200, W + 200, SURF_Y, 1980, t, amp=5)
    # deck
    ctx.rectangle(-200, DECK_Y, W + 400, 34); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.rectangle(-200, DECK_Y + 26, W + 400, 8); ctx.set_source_rgb(*shade(CONCRETE, 0.72)); ctx.fill()
    ctx.rectangle(-200, DECK_Y - 14, W + 400, 4); ctx.set_source_rgb(*shade(CONCRETE, 0.6)); ctx.fill()   # railing
    for x in range(int(off) - 300, W + 300, 60):
        ctx.rectangle(x, DECK_Y - 14, 3, 14); ctx.fill()
    if cars:
        for k, (spd, col, ph) in enumerate(((140, TERRA, 0), (110, CREAM, 600), (170, OLIVE, 1100),
                                            (125, BRASS, 1500), (150, SAND_D, 300))):
            x = (ph + t * spd) % (W + 400) - 200
            car(ctx, x, DECK_Y, 0.62, col)


# ================================================================ chapter 0 — cold open
@shot("causeway_drive", bg="sky")
def causeway_drive(ctx, t, d, s):
    """Golden-hour drive along the causeway, then the camera tilts down under the water."""
    t_dive = s.at("واقف", default=d * 0.6) - 1.2
    k = ease_io(seg(t, t_dive, d))
    ctx.save()
    ctx.translate(0, -k * 760)                  # tilt down: the world slides up
    causeway_scene(ctx, t, scroll=t * 70)
    # murk deeper down
    g = cairo.LinearGradient(0, SURF_Y + 200, 0, 1950)
    g.add_color_stop_rgba(0, *SEA_D, 0); g.add_color_stop_rgba(1, *SEA_D, 0.85)
    ctx.rectangle(-200, SURF_Y + 200, W + 400, 1800); ctx.set_source(g); ctx.fill()
    bubbles(ctx, 700, 1500, 900, t, n=10, seed=3, alpha=0.35 * k)
    ctx.restore()


@shot("pier_cutaway", bg="sand")
def pier_cutaway(ctx, t, d, s):
    """Iso x-ray of one pier: deck, column, water, seabed strata, the two piles."""
    zf = lerp(-120, -250, ease_io(seg(t, 0.0, s.at("خرسانية", default=4) + 1.5)))
    iso = Iso.centred(0, 0, zf, 0.62 + 0.06 * ease(seg(t, 0, d)))
    shadow(ctx, *iso.p(0, 0, -780), 620, 230, 0.10)
    # seabed strata (iso blocks, cut-away look)
    X0, Y0, SZ = -330, -330, 660
    box(ctx, iso, X0, Y0, -780, SZ, SZ, 180, ROCK)
    box(ctx, iso, X0, Y0, -600, SZ, SZ, 110, MUD)
    box(ctx, iso, X0, Y0, -490, SZ, SZ, 70, SILT)
    # two piles (x-ray through the seabed)
    a_p = ease(seg(t, s.at("مغروسة", default=3) - 0.3, s.at("مغروسة", default=3) + 0.6))
    for py in (-95, 95):
        cylinder(ctx, iso, 0, py, -720, 44, 300, CONCRETE, 0.35 + 0.65 * a_p)
        if a_p > 0:
            c = iso.p(0, py, -600)
            ring(ctx, c, 70, TERRA, a_p * (1 - ease(seg(t, s.at("طيب", default=8), s.at("طيب", default=8) + 1))), 5)
    # pier column + water
    box(ctx, iso, -45, -150, -420, 90, 300, 480, shade(CONCRETE, 0.95))
    box(ctx, iso, X0, Y0, -420, SZ, SZ, 480, SEA, alpha=0.38, edge=False)
    # waterline + part above the water drawn again on top
    box(ctx, iso, -45, -150, 60, 90, 300, 90, shade(CONCRETE, 0.95))
    box(ctx, iso, -360, -170, 150, 720, 340, 40, CONCRETE)            # deck slab
    for i, x in enumerate((-250, 120)):
        car_pt = iso.p(x + (t * 60) % 200, 0, 190)
        car(ctx, car_pt[0], car_pt[1], 0.45, (TERRA, CREAM)[i])
    # the three hazards, each when it is named
    q = iso.p(-330, 0, -150)
    tm = s.at("تتحرّك", default=99)
    motion_lines(ctx, q, (1, 0.4), n=4, length=90, col=SEA_L, alpha=0.9 * pulse(t, tm - 0.2, tm + 1.6), width=6)
    ts = s.at("الملح", default=99)
    if pulse(t, ts - 0.2, ts + 1.6) > 0:
        a = pulse(t, ts - 0.2, ts + 1.6)
        rnd = random.Random(2)
        for _ in range(26):
            p = iso.p(45, rnd.uniform(-150, 150), rnd.uniform(-400, 40))
            ctx.arc(p[0], p[1], 5, 0, 2 * math.pi); ctx.set_source_rgba(*CREAM, 0.9 * a); ctx.fill()
    tsh = s.at("والسفن", default=99)
    a = pulse(t, tsh - 0.3, tsh + 1.8)
    if a > 0:
        ctx.save(); ctx.translate(*iso.p(-60 + (t - tsh) * 60, -300, 60)); ctx.scale(0.22, 0.22)
        ship(ctx, 0, 0, 1.0, 1, t=t)
        ctx.restore()
    # the question: pulses at the seabed
    tq = s.at("طيب", default=99)
    for j in range(2):
        pulse_ring(ctx, iso.p(0, 0, -420), seg(t, tq + j * 0.6, tq + j * 0.6 + 1.4), r0=140, grow=200, squash=0.5)


def _teaser_caisson(ctx, t):
    background(ctx, "underwater")
    seabed_layers(ctx, -50, W + 50, [(wavy(860, 10), SILT, "sand"), (wavy(990, 12, phase=1), MUD, "mud")], seed=6)
    ctx.new_path(); ctx.move_to(660, 400); ctx.line_to(1260, 400); ctx.line_to(1300, 880); ctx.line_to(620, 880); ctx.close_path()
    ctx.set_source_rgb(*shade(BROWN, 1.25)); ctx.fill()
    ctx.rectangle(700, 640, 520, 240); ctx.set_source_rgb(*shade(SKY2, 0.85)); ctx.fill()    # lit air chamber
    for i, x in enumerate((780, 900, 1030, 1140)):
        dig = 8 * math.sin(t * 7 + i)
        person(ctx, x, 878, 120, INK, 0.9)
        ctx.set_source_rgb(*INK); ctx.set_line_width(5)
        ctx.move_to(x + 10, 810); ctx.line_to(x + 40, 850 + dig); ctx.stroke()
    ctx.rectangle(940, 120, 40, 290); ctx.set_source_rgb(*shade(BROWN, 1.0)); ctx.fill()     # airlock shaft
    bubbles(ctx, 960, 400, 120, t, 10, 5, 0.6)


def _teaser_quake(ctx, t, k):
    background(ctx, "sky")
    water_section(ctx, -50, W + 50, 760, 1100, t)
    shake = 6 * math.sin(t * 40) * (1 - k)
    for side, x in ((-1, 640), (1, 1280 + 60 * ease_out(k))):
        x += shake
        ctx.rectangle(x - 22, 260, 44, 520); ctx.set_source_rgb(*shade(CONCRETE, 0.85)); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(6)
    x2 = 1280 + 60 * ease_out(k)
    ctx.move_to(300, 700); ctx.curve_to(520, 300, 560, 270, 640 + shake, 262)
    ctx.curve_to(900, 560, 1040, 560, x2 + shake, 262); ctx.curve_to(1400, 280, 1500, 400, 1620, 700); ctx.stroke()
    double_arrow(ctx, (640, 860), (x2, 860), TERRA, 7, ease(k))


def _teaser_ship(ctx, t, k):
    background(ctx, "dark")
    ctx.rectangle(0, 640, W, 440); ctx.set_source_rgba(*SEA_D, 1); ctx.fill()
    ctx.rectangle(-50, 330, W + 100, 34); ctx.set_source_rgb(*shade(CONCRETE, 0.5)); ctx.fill()
    for x in (520, 1040, 1560):
        ctx.rectangle(x - 26, 364, 52, 420); ctx.set_source_rgb(*shade(CONCRETE, 0.42)); ctx.fill()
    ctx.save(); ctx.translate(0, 0)
    ship(ctx, lerp(-400, 560, ease_out(k)), 650, 0.95, 1, hull=shade(BROWN, 0.7), t=t)
    ctx.restore()


@shot("teasers", transition="cut", bg="sand")
def teasers(ctx, t, d, s):
    """Three hard-cut teasers on their words, then back to the causeway at sunset."""
    t1, t2, t3 = s.at("عمّال", default=1), s.at("لزلزال", default=4), s.at("لسفينة", default=7)
    t4 = s.p(1)[0] - 0.3 if len(s.paras) > 1 else d - 4
    if t < t1 - 0.25:
        ctx.save(); causeway_scene(ctx, t, t * 70); ctx.restore()
    elif t < t2 - 0.15:
        _teaser_caisson(ctx, t)
    elif t < t3 - 0.15:
        _teaser_quake(ctx, t, seg(t, t2 + 0.3, t3 - 0.4))
    elif t < t4:
        _teaser_ship(ctx, t, seg(t, t3, t4))
    else:
        k = ease_io(seg(t, t4, d))
        ctx.save(); cam(ctx, CX, CY + 40 * (1 - k), 1.25 - 0.25 * k)
        causeway_scene(ctx, t, t * 40)
        ctx.restore()
    # quick flash on every cut
    for tc in (t1 - 0.25, t2 - 0.15, t3 - 0.15, t4):
        if tc <= t < tc + 0.12:
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*CREAM, 0.6 * (1 - (t - tc) / 0.12)); ctx.fill()


# ================================================================ chapter 1
@shot("seabed_layers", bg="underwater")
def seabed_layers_shot(ctx, t, d, s):
    """Cross-section: water, soft mud/sand, denser silt, rock. A heavy block sinks into the mud."""
    layers = [(wavy(560, 12), SAND, "sand"), (wavy(700, 16, phase=2), MUD, "mud"),
              (wavy(860, 14, phase=4), SILT, "sand"), (wavy(990, 20, phase=1), ROCK, "rock")]
    water_section(ctx, -50, W + 50, 120, 620, t, amp=5)
    seabed_layers(ctx, -50, W + 50, layers, seed=11)
    tb = s.at("حطّيت", default=d * 0.5)
    tg = s.at("بيغوص", default=tb + 1.2)
    drop = ease_in(seg(t, tb - 1.6, tb))                     # lowered through the water
    sink = ease_out(seg(t, tg - 0.2, tg + 2.2))              # then sinks and tilts
    by = lerp(-260, 470, drop) + 110 * sink
    ang = math.radians(9 * sink)
    ctx.save(); ctx.translate(980, by + 40); ctx.rotate(ang)
    ctx.rectangle(-110, -80, 220, 160); ctx.set_source_rgb(*shade(CONCRETE, 0.9)); ctx.fill()
    ctx.rectangle(-110, -80, 220, 22); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.restore()
    # mud squeezing up around it
    if sink > 0:
        for sx in (-1, 1):
            ctx.arc(980 + sx * 140, 560, 26 * sink, math.pi, 2 * math.pi); ctx.set_source_rgb(*shade(MUD, 1.1)); ctx.fill()
    tl = s.at("طين", default=d * 0.4)
    label(ctx, "طين ورمل ناعم", "Soft mud & sand", 470, 330, seg(t, tl, tl + 0.5), target=(470, 610))
    label(ctx, "صخر", "Rock", 1520, 330, seg(t, d - 3.5, d - 3.0), target=(1520, 1000))


# ================================================================ chapter 6
CAUSEWAY = [(50.205, 26.170), (50.29, 26.180), (50.33, 26.185), (50.40, 26.180), (50.47, 26.180)]
KING_HAMAD = [(50.205, 26.215), (50.33, 26.222), (50.47, 26.212)]          # planned, schematic (parallel)


@shot("gulf_map", bg="sand")
def gulf_map(ctx, t, d, s):
    """Zoom from the Gulf down to the two causeways; the planned one drawn dashed."""
    k = ease_io(seg(t, 0, d * 0.55))
    box_ = lerp_box((45.0, 22.5, 57.0, 30.8), (49.75, 25.85, 50.85, 26.5), k)
    m = GeoMap(box_, rect=(0, 0, W, H))
    m.draw(ctx, highlight={"SAU": shade(SAND, 1.04), "BHR": shade(BRASS, 1.05)})
    m.line(ctx, CAUSEWAY, seg(t, d * 0.35, d * 0.6), TERRA, 12)
    tk = s.at("حمد", default=d * 0.6)
    m.line(ctx, KING_HAMAD, seg(t, tk, tk + 1.6), OLIVE_D, 9, dashed=True)
    a1 = seg(t, d * 0.55, d * 0.6 + 0.5)
    x, y = m.p(50.33, 26.15)
    label(ctx, "جسر الملك فهد", "King Fahd Causeway · 1986", x, y + 150, a1, target=(x, y + 10))
    x2, y2 = m.p(50.33, 26.26)
    label(ctx, "جسر الملك حمد · مخطط", "King Hamad Causeway · planned", x2, y2 - 150, seg(t, tk + 0.4, tk + 1.0),
          target=(x2, y2 - 10), accent=OLIVE_D)


# ================================================================ sound
@shot_sfx("causeway_drive")
def _sfx_drive(tr, s):
    tr.sea(s.start, s.end + 0.5, 0.07)
    for k in range(int(s.d / 2.3)):
        tr.car_pass(s.start + 0.8 + k * 2.3, amp=0.04)
    td = s.start + s.at("واقف", default=s.d * 0.6) - 1.2
    tr.underwater(td + 1.0, s.end + 0.6, 0.06)
    tr.whoosh(td + 0.6, 1.2, 0.08)


@shot_sfx("pier_cutaway")
def _sfx_cutaway(tr, s):
    tr.underwater(s.start, s.end, 0.05)
    tr.thud(s.start + s.at("مغروسة", default=3), 0.25, 70)
    tr.pop(s.start + s.at("طيب", default=8), 0.12)


@shot_sfx("teasers")
def _sfx_teasers(tr, s):
    t1, t2, t3 = (s.start + s.at(w) for w in ("عمّال", "لزلزال", "لسفينة"))
    tr.sea(s.start, t1, 0.05)
    for k in range(6):
        tr.clack(t1 + 0.1 + k * 0.32, 0.12)
    tr.rumble(t2 - 0.1, t3 - 0.2, 0.22)
    tr.underwater(t3 - 0.1, t3 + 2.6, 0.08)
    tr.thud(t3 + 1.9, 0.3, 55)
    tr.sea(t3 + 2.2, s.end, 0.06)


@shot_sfx("seabed_layers")
def _sfx_seabed(tr, s):
    tr.underwater(s.start, s.end, 0.05)
    tr.thud(s.start + s.at("حطّيت", default=s.d * 0.5), 0.3, 60)
    tr.slide(s.start + s.at("بيغوص", default=s.d * 0.6), s.start + s.at("بيغوص", default=s.d * 0.6) + 2.0, 0.05)
