"""Chapter 3 — ابنِه على اليابسة… وغطّسه في البحر (prefabricated foundations: Great Belt, Øresund, Çanakkale, Akashi)."""
from ep_shots import *

SURF = 420


# ---------------------------------------------------------------- helpers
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


# ================================================================ denmark_drydock
@shot("denmark_drydock", bg="studio")
def denmark_drydock(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["بدل", "ليش", "وتوديها", "خذ", "الدنمارك،", "افتُتح", "الأساسات", "انبنت", "مثل"])
    if i == 0:                                     # flip from the old way to the new
        flip = ease_io(seg(tl, 0.6, 1.6))
        sx = abs(math.cos(math.pi * flip))
        ctx.save(); ctx.translate(CX, 540); ctx.scale(max(0.02, sx), 1); ctx.translate(-CX, -540)
        rrect(ctx, 460, 220, 1000, 600, 24); ctx.set_source_rgb(*((0.55, 0.42, 0.28) if flip < 0.5 else SKY_HZ)); ctx.fill()
        if flip < 0.5:
            ctx.rectangle(560, 560, 800, 160); ctx.set_source_rgb(*TIMBER); ctx.fill()
            for x in (700, 860, 1020, 1180):
                person(ctx, x, 700, 110, NAVY)
        else:
            ctx.rectangle(460, 620, 1000, 200); ctx.set_source_rgb(*SAND); ctx.fill()
            ctx.rectangle(640, 440, 640, 180); ctx.set_source_rgb(*CONCRETE); ctx.fill()
            ctx.rectangle(1200, 260, 30, 360); ctx.set_source_rgb(*AMBER); ctx.fill()
        ctx.restore()
        headline(ctx, "قلبوا الفكرة", seg(tl, 0.2, 0.6), y=900, size=84)
        return
    if i in (1, 2, 3):
        background(ctx, "studio")
        if i == 1:                                 # no more workers under water
            ctx.save(); cam(ctx, CX, 560, 1.3)
            ctx.rectangle(560, 380, 800, 420); ctx.set_source_rgb(*WATER); ctx.fill()
            person(ctx, CX, 760, 220, NAVY)
            ctx.restore()
            mark(ctx, CX + 300, 300, False, seg(tl, 0.3, 0.7), r=70)
            return
        iso = Iso.centred(0, 0, 0, 0.8 if i == 2 else 0.6)
        box(ctx, iso, -700, -500, -30, 1400, 1000, 30, SAND)
        prog = ease(seg(tl, 0, dl)) if i == 2 else 1.0
        iso_caisson(ctx, iso, -100, 0, 0, 500, 500, 220 * (0.3 + 0.7 * prog), cells=0.6)
        rod(ctx, iso, (300, -400), (300, 400), 0, 30, 380, AMBER)
        if i == 2:
            label(ctx, "نبنيها كاملة على اليابسة", "Build it complete on land", 1450, 160, seg(tl, 0.2, 0.6))
            mark(ctx, 1700, 300, True, seg(tl, 0.5, 0.9))
        else:
            x = lerp(0, 900, ease_io(seg(tl, 0, dl)))
            box(ctx, iso, 500, -500, -30, 900, 1000, 10, WATER)
            arrow(ctx, iso.p(200, 0, 300), iso.p(800, 0, 300), ORANGE, 12, 34, ease(seg(tl, 0.1, 0.5)))
            chip(ctx, "ونوديها للبحر جاهزة", CX, 110, seg(tl, 0.1, 0.4))
        return
    if i == 4:                                     # the Great Belt bridge
        background(ctx, "sky")
        ctx.save(); punch(ctx, tl, dl, 0.06)
        water_section(ctx, -100, W + 100, 640, 1100, t)
        bridge_silhouette(ctx, "suspension", -100, W + 100, 560, 360)
        ctx.restore()
        place_tag(ctx, "جسر الحزام العظيم", "Great Belt", seg(tl, 0.1, 0.5))
        return
    if i == 5:
        map_beat(ctx, (2.0, 50.0, 22.0, 60.0), (9.6, 54.7, 12.4, 56.1), seg(tl, 0, dl), pin=(10.98, 55.34),
                 pin_k=seg(tl, 0.5, 1.0), hl={"DNK": LAND_HL}, names={"DNK": (9.3, 56.2)} if tl < dl * 0.3 else None)
        return
    if i == 6:
        background(ctx, "dark")
        fact_card(ctx, "١٩٩٨", "سنة الافتتاح", CX, 500, seg(tl, 0, 0.4), size=150)
        return
    if i == 7:                                     # not poured at sea
        background(ctx, "sky")
        ctx.save(); cam(ctx, CX, 560, 1.4)
        water_section(ctx, -400, W + 400, 380, 1200, t)
        ctx.restore()
        ctx.rectangle(CX - 30, 0, 60, 300); ctx.set_source_rgb(*CONCRETE_D); ctx.fill()
        mark(ctx, CX + 200, 260, False, seg(tl, 0.3, 0.7), r=70)
        chip(ctx, "ما انصبّت في البحر", CX, 860, seg(tl, 0.2, 0.5), RED)
        return
    # dry dock (iso): an empty basin beside the sea with the caisson inside
    background(ctx, "studio")
    iso = Iso.centred(0, 0, -60, 0.62 if i == 8 else 0.9)
    box(ctx, iso, -900, -700, -240, 1800, 1400, 240, SAND)                       # ground block
    box(ctx, iso, -500, -400, -240, 900, 800, 0.1, CONCRETE_D)                  # basin floor (dry)
    box(ctx, iso, 500, -700, -240, 600, 1400, 200, WATER, alpha=0.9, edge=False)  # sea on the far side
    box(ctx, iso, 400, -400, -240, 60, 800, 250, STEEL_D)                       # gate
    iso_caisson(ctx, iso, -60, 0, -240, 520, 520, 200, cells=0.7)
    for k in range(2):
        rod(ctx, iso, (-480 + k * 840, -350), (-480 + k * 840, 350), 0, 26, 320, AMBER)
    if i == 8:
        label(ctx, "حوض جاف", "Dry dock", 1460, 180, seg(tl, 0.2, 0.6), target=iso.p(-300, 300, -200))
    else:                                          # like an empty swimming pool
        inset(ctx, 1520, 330, 210, lambda c, x, y, r: (
            c.rectangle(x - r, y - r, 2 * r, 2 * r), c.set_source_rgb(*SKY_HZ), c.fill(),
            c.rectangle(x - r * 0.8, y - r * 0.2, r * 1.6, r * 0.8), c.set_source_rgb(*shade(WATER_L, 1.1)), c.fill(),
            c.rectangle(x - r * 0.8, y + r * 0.6, r * 1.6, 12), c.set_source_rgb(*WHITE), c.fill(),
            [c.rectangle(x + r * 0.55, y - r * 0.35 + k2 * 30, 40, 6) for k2 in range(4)], c.set_source_rgb(*STEEL), c.fill()),
              seg(tl, 0.1, 0.5))
        chip(ctx, "مثل مسبح ضخم فاضي", 1520, 600, seg(tl, 0.3, 0.6))


# ================================================================ caisson_float
DOCK_FLOOR, DOCK_GATE_X = 820, 1450


@shot("caisson_float", bg="sky")
def caisson_float(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["فتحوا", "دخلت", "والأساس", "ليش", "لأنه", "من", "نفس", "السفينة"])
    if i <= 3:
        gate = ease(seg(t, s.at("فتحوا"), s.at("فتحوا") + 1.0))
        flood = ease_io(seg(t, s.at("دخلت"), s.at("طفا!", end=True)))
        level = lerp(DOCK_FLOOR, 430, flood)
        rise = max(0.0, (DOCK_FLOOR - level) - 260 * 0.55) if flood > 0 else 0
        C = [(CX, 560, 1.0), (DOCK_GATE_X, 560, 1.6), (CX, 600, 1.1), (CX - 150, 520, 1.35)][i]
        ctx.save(); cam(ctx, *C)
        ctx.rectangle(-800, -800, W + 1600, 1300); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        ctx.rectangle(DOCK_GATE_X + 40, 430, 900, 800); ctx.set_source_rgb(*WATER); ctx.fill()                   # the sea
        ctx.rectangle(-800, DOCK_FLOOR, W + 1600, 400); ctx.set_source_rgb(*SAND); ctx.fill()
        ctx.rectangle(200, 360, 60, DOCK_FLOOR - 360); ctx.set_source_rgb(*CONCRETE_D); ctx.fill()               # dock wall
        if flood > 0:
            ctx.rectangle(260, level, DOCK_GATE_X - 260, DOCK_FLOOR - level); ctx.set_source_rgb(*WATER); ctx.fill()
        cy = DOCK_FLOOR - 260 - rise
        ctx.rectangle(560, cy, 600, 260); ctx.set_source_rgb(*CONCRETE); ctx.fill()                               # caisson
        ctx.rectangle(560, cy, 600, 22); ctx.set_source_rgb(*shade(CONCRETE, 1.1)); ctx.fill()
        ctx.rectangle(DOCK_GATE_X, 360 - 460 * gate, 40, DOCK_FLOOR - 360); ctx.set_source_rgb(*STEEL_D); ctx.fill()  # gate lifts
        if 0 < flood < 1:
            for k in range(4):
                arrow(ctx, (DOCK_GATE_X + 160, 520 + k * 70), (DOCK_GATE_X - 60, 520 + k * 70), WHITE, 6, 18, 0.9)
        ctx.restore()
        if i == 1:
            chip(ctx, "فتحوا البوابة", CX, 110, seg(tl, 0.1, 0.4))
        if i == 3:
            headline(ctx, "طفا!", seg(t, s.at("طفا!"), s.at("طفا!") + 0.4), y=200, size=120)
        return
    if i == 4:
        background(ctx, "dark")
        headline(ctx, "ليش يطفو؟", seg(tl, 0.1, 0.5), size=120)
        return
    if i == 5:                                     # solid sinks, hollow floats
        background(ctx, "studio")
        for x, hollow in ((560, False), (1360, True)):
            ctx.rectangle(x - 300, 420, 600, 440); ctx.set_source_rgb(*WATER); ctx.fill()
            by = lerp(300, 740 if not hollow else 380, ease(seg(tl, 0.2, 1.4)))
            ctx.rectangle(x - 120, by, 240, 120); ctx.set_source_rgb(*CONCRETE); ctx.fill()
            if hollow:
                ctx.rectangle(x - 100, by + 16, 200, 88); ctx.set_source_rgb(*NAVY); ctx.fill()
            mark(ctx, x, 950, hollow, seg(tl, 1.2, 1.6))
            draw_text(ctx, "مجوّف" if hollow else "مصمت", x, 230, 52, WHITE, 800, "c", ease(seg(tl, 0, 0.4)))
        return
    if i == 6:                                     # the cells
        background(ctx, "studio")
        iso = Iso.centred(0, 0, 100, 0.85 + 0.05 * tl / dl)
        iso_caisson(ctx, iso, 0, 0, 0, 640, 640, 220, cells=ease(seg(tl, 0.1, 0.8)))
        label(ctx, "غرف فاضية فيها هوا", "Hollow cells full of air", 1460, 200, seg(tl, 0.4, 0.8), target=iso.p(0, 0, 220))
        return
    background(ctx, "studio")                      # same reason a steel ship floats
    ctx.save()
    if i == 8:
        cam(ctx, 1420, 520, 1.5 + 0.05 * seg(tl, 0, dl))
    ctx.rectangle(-400, 560, W + 800, 900); ctx.set_source_rgb(*WATER); ctx.fill()
    ctx.rectangle(260, 470, 520, 160); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.rectangle(290, 490, 460, 120); ctx.set_source_rgb(*NAVY); ctx.fill()
    ship(ctx, 1420, 560, 0.9 if i == 8 else 0.75, 1, t=t)
    for x in (420, 620, 1300, 1520):
        arrow(ctx, (x, 820), (x, 650), CYAN, 9, 26, ease(seg(tl, 0.2, 0.6)))
    ctx.restore()
    if i == 7:
        chip(ctx, "نفس الفكرة", CX, 140, seg(tl, 0.1, 0.4))
    else:
        label(ctx, "الموية تدفّه لفوق", "Buoyancy", CX, 160, seg(tl, 0.2, 0.6))


# ================================================================ caisson_sink
@shot("caisson_sink", bg="sky")
def caisson_sink(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["وهناك،", "يدخّلون", "فيثقل،", "وينزل", "لين", "فرشة"])
    if i == 0:                                     # towed by tugs
        ctx.save(); punch(ctx, tl, dl, 0.05)
        sea_side(ctx, t)
        x = lerp(400, 1100, ease_io(seg(tl, 0, dl)))
        ctx.rectangle(x - 260, SURF - 60, 520, 180); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        for k, dx in enumerate((520, 760)):
            ship(ctx, x + dx, SURF, 0.4, 1, kind="tug", hull=(0.80, 0.25, 0.18), t=t + k)
            ctx.move_to(x + 260, SURF - 30); ctx.line_to(x + dx - 120, SURF - 40)
        ctx.set_source_rgb(*RUBBER); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()
        label(ctx, "قوارب القطر", "Tugs", 1500, 180, seg(tl, 0.3, 0.7))
        return
    fill = ease(seg(t, s.at("يدخّلون"), s.at("محسوب…", end=True)))
    sink = ease_io(seg(t, s.at("وينزل"), s.at("يقعد", end=True)))
    bed = 900
    top = lerp(SURF - 60, bed - 180 - 40, sink)
    C = [None, (CX, 500, 1.0), (CX, 420, 1.5), (CX, 420, 1.2), (CX, 600, 0.95), (CX, 820, 1.5), (CX, 860, 2.2)][i]
    ctx.save(); cam(ctx, *C)
    sea_side(ctx, t, bed=bed)
    ctx.rectangle(CX - 360, bed - 40, 720, 44); ctx.set_source_rgb(*shade(ROCK, 1.3)); ctx.fill()         # stone bed
    rnd = random.Random(3)
    for k in range(70):
        ctx.arc(CX - 350 + rnd.random() * 700, bed - 36 + rnd.random() * 36, rnd.uniform(5, 10), 0, 2 * math.pi)
        ctx.set_source_rgb(*shade(ROCK, rnd.uniform(1.1, 1.6))); ctx.fill()
    ctx.rectangle(CX - 300, top, 600, 180); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    for c in range(4):                             # cells filling one by one
        cx_ = CX - 270 + c * 140
        ctx.rectangle(cx_, top + 20, 120, 140); ctx.set_source_rgb(*NAVY); ctx.fill()
        lvl = clamp(fill * 4 - c)
        ctx.rectangle(cx_, top + 160 - 140 * lvl, 120, 140 * lvl); ctx.set_source_rgb(*WATER_L); ctx.fill()
    ctx.restore()
    if i == 1:
        chip(ctx, "وصلنا للمكان", CX, 110, seg(tl, 0.1, 0.4))
    if i == 2:
        label(ctx, "موية في الغرف", "Ballast water in the cells", 1480, 180, seg(tl, 0.2, 0.6))
    if i == 3:
        for dx in (-200, 0, 200):
            arrow(ctx, cam_pt(*C, CX + dx, top - 220), cam_pt(*C, CX + dx, top - 40), ORANGE, 10, 30, ease(seg(tl, 0, 0.4)))
        chip(ctx, "يثقل…", CX, 110, seg(tl, 0.1, 0.4), ORANGE)
    if i == 6:
        label(ctx, "فرشة حجارة", "Prepared stone bed", 1480, 180, seg(tl, 0.2, 0.6), target=cam_pt(*C, CX + 330, bed - 20))


# ================================================================ tolerance_target
@shot("tolerance_target", bg="studio")
def tolerance_target(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["عشرين", "قطعة", "تنزل", "خطؤها"])
    if i == 0:
        background(ctx, "dark")
        headline(ctx, "والدقة المطلوبة؟", seg(tl, 0.1, 0.5), size=100)
        return
    if i == 1:
        background(ctx, "dark")
        fact_card(ctx, "± ٢٠ سم", "بس", CX, 520, seg(tl, 0, 0.4), size=160)
        return
    if i == 2:                                     # as big as a building
        ctx.save(); punch(ctx, tl, dl, 0.04)
        ctx.rectangle(360, 380, 560, 480); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        ctx.rectangle(1080, 300, 420, 560); ctx.set_source_rgb(*STEEL_D); ctx.fill()
        for r in range(8):
            for c in range(5):
                ctx.rectangle(1110 + c * 78, 330 + r * 64, 44, 34); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        ctx.rectangle(0, 860, W, 6); ctx.set_source_rgb(*MUTED); ctx.fill()
        ctx.restore()
        chip(ctx, "قطعة بحجم عمارة", CX, 150, seg(tl, 0.1, 0.4))
        return
    # top-down: the caisson outline settles onto its target
    background(ctx, "underwater")
    z = 1.0 if i == 3 else 3.2
    fx, fy = (CX, 540) if i == 3 else (CX + 300, 540 - 300)
    ctx.save(); cam(ctx, fx, fy, z)
    ctx.set_source_rgba(*WHITE, 0.8); ctx.set_line_width(4); ctx.set_dash([20, 14])
    ctx.rectangle(CX - 300, 240, 600, 600); ctx.stroke(); ctx.set_dash([])
    ctx.move_to(CX, 120); ctx.line_to(CX, 960); ctx.move_to(CX - 420, 540); ctx.line_to(CX + 420, 540); ctx.stroke()
    k = ease_out(seg(t, s.at("تنزل"), s.at("البحر،", end=True) + 0.6))
    sc = lerp(1.35, 1.0, k)
    off = lerp(140, 15, k)
    ctx.save(); ctx.translate(CX + off, 540 - off * 0.6); ctx.scale(sc, sc)
    ctx.rectangle(-300, -300, 600, 600); ctx.set_source_rgba(*CONCRETE, 0.85); ctx.fill()
    ctx.restore()
    ctx.restore()
    if i == 4:                                     # the real gap between target line and block edge (exaggerated scale)
        ax, ay = cam_pt(fx, fy, z, CX + 300, 300)
        bx, _ = cam_pt(fx, fy, z, CX + 300 + 15, 300)
        dim_line(ctx, (ax, ay), (bx, ay), None, seg(tl, 0.1, 0.6))
        label(ctx, "الخطأ ≤ ٢٠ سم", "Placement error ≤ 20 cm", 1460, 200, seg(tl, 0.2, 0.6), target=((ax + bx) / 2, ay))


# ================================================================ svanen_crane
@shot("svanen_crane", bg="sky")
def svanen_crane(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["بين", "كل", "عدا", "والقطع", "برافعة", "اسمها", "يعني", "تشيل"])
    if i == 0:
        ctx.save(); punch(ctx, tl, dl, 0.06)
        water_section(ctx, -100, W + 100, 640, 1100, t)
        bridge_silhouette(ctx, "stayed", -100, W + 100, 560, 300)
        ctx.restore()
        place_tag(ctx, "جسر أوريسند", "Øresund", seg(tl, 0.1, 0.5))
        return
    if i == 1:
        map_beat(ctx, (8.0, 54.0, 16.0, 57.5), (12.2, 55.40, 13.2, 55.75), seg(tl, 0, dl), hl={"DNK": LAND, "SWE": LAND_HL},
                 names={"DNK": (12.35, 55.66), "SWE": (13.05, 55.66)},
                 line=[(12.65, 55.62), (12.75, 55.585), (12.88, 55.575), (12.98, 55.565)], line_k=seg(tl, 0.5, dl))
        return
    if i in (2, 3):                                # yard full of prefabricated parts / the towers cast at sea
        background(ctx, "studio")
        iso = Iso.centred(0, 0, 0, 0.6 if i == 2 else 0.9)
        if i == 2:
            box(ctx, iso, -900, -700, -30, 1800, 1400, 30, SAND)
            for a in range(4):
                for b in range(3):
                    box(ctx, iso, -760 + a * 400, -560 + b * 400, 0, 260, 240, 120 + 40 * ((a + b) % 2), CONCRETE)
            chip(ctx, "كل شي تقريباً على اليابسة", CX, 110, seg(tl, 0.1, 0.4))
            mark(ctx, 1700, 300, True, seg(tl, 0.4, 0.8))
        else:
            box(ctx, iso, -700, -700, -200, 1400, 1400, 200, WATER, alpha=0.9, edge=False)
            iso_caisson(ctx, iso, 0, 0, -200, 360, 360, 220)
            box(ctx, iso, -60, -60, 20, 120, 120, 500 * ease(seg(tl, 0, dl)), shade(CONCRETE, 1.05))
            label(ctx, "ما عدا الأبراج", "Pylons cast in place", 1460, 200, seg(tl, 0.2, 0.6))
        return
    # Svanen (twin-hull floating crane) carries a pier section across the strait
    ctx.save()
    C = {4: (CX, 520, 1.0), 5: (CX + 150, 450, 1.5), 6: (CX, 520, 1.0), 7: (CX, 520, 1.0), 8: (CX, 480, 0.85)}[i]
    cam(ctx, *C)
    sea_side(ctx, t, surf=560, bed=1200)
    x = lerp(300, 1100, ease_io(seg(t, s.at("والقطع"), d)))
    ctx.rectangle(x - 320, 520, 640, 70); ctx.set_source_rgb(*STEEL_D); ctx.fill()                    # hulls
    for dx in (-260, 220):
        ctx.rectangle(x + dx - 30, 200, 60, 330); ctx.set_source_rgb(*AMBER); ctx.fill()              # portal legs
    ctx.rectangle(x - 300, 170, 620, 50); ctx.set_source_rgb(*AMBER); ctx.fill()
    for dx in (-150, 150):
        ctx.move_to(x + dx, 220); ctx.line_to(x + dx, 300); ctx.set_source_rgb(*RUBBER); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(x - 220, 300, 440, 90); ctx.set_source_rgb(*CONCRETE); ctx.fill()                   # the load
    ctx.restore()
    if i == 4:
        chip(ctx, "تنحط القطع في مكانها", CX, 110, seg(tl, 0.1, 0.4))
    if i == 5:
        label(ctx, "رافعة عائمة", "Floating crane", 1500, 160, seg(tl, 0.1, 0.5))
    if i == 6:
        label(ctx, "«سفانن»", "Svanen", 1500, 160, seg(tl, 0.1, 0.5), size=56)
    if i == 7:
        def swan(c, x, y, r):
            c.rectangle(x - r, y - r, 2 * r, 2 * r); c.set_source_rgb(*WATER); c.fill()
            c.save(); c.translate(x, y + 30)
            c.move_to(-110, 30); c.curve_to(-90, -40, 60, -40, 110, 20); c.curve_to(60, 60, -60, 60, -110, 30)
            c.set_source_rgb(*WHITE); c.fill()
            c.move_to(60, 0); c.curve_to(70, -80, 20, -130, 0, -110); c.set_source_rgb(*WHITE); c.set_line_width(22); c.stroke()
            c.move_to(0, -110); c.line_to(-30, -100); c.set_source_rgb(*ORANGE); c.set_line_width(10); c.stroke()
            c.restore()
        inset(ctx, 1500, 360, 200, swan, seg(tl, 0.1, 0.5))
        chip(ctx, "يعني «البجعة»", 1500, 610, seg(tl, 0.3, 0.6))
    if i == 8:
        fact_card(ctx, "~٩٬٠٠٠ طن", "في رفعة وحدة", CX, 180, seg(tl, 0, 0.4), size=96)


# ================================================================ canakkale_scale
@shot("canakkale_scale", bg="studio")
def canakkale_scale(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["تركيا:", "جسر", "افتُتح", "أساس", "طوله", "وعرضه", "مساحته", "ووزنه", "يعني"])
    if i == 0:
        background(ctx, "dark")
        headline(ctx, "الرقم الأكبر", seg(tl, 0.1, 0.5), size=110)
        return
    if i == 1:
        map_beat(ctx, (18.0, 34.0, 36.0, 44.0), (25.6, 39.8, 27.4, 40.7), seg(tl, 0, dl), pin=(26.63, 40.34),
                 pin_k=seg(tl, 0.4, 0.9), hl={"TUR": LAND_HL}, names={"TUR": (32.5, 39.0)} if tl < dl * 0.4 else None)
        return
    if i == 2:
        background(ctx, "dusk")
        ctx.save(); punch(ctx, tl, dl, 0.06)
        water_section(ctx, -100, W + 100, 640, 1100, t)
        bridge_silhouette(ctx, "suspension", -100, W + 100, 560, 400, col=shade(NAVY, 1.6))
        ctx.restore()
        place_tag(ctx, "جسر جناق قلعة ١٩١٥", "1915 Çanakkale Bridge", seg(tl, 0.1, 0.5))
        return
    if i == 3:
        background(ctx, "dark")
        fact_card(ctx, "٢٠٢٢", "سنة الافتتاح", CX, 500, seg(tl, 0, 0.4), size=150)
        return
    if i == 4:                                     # the foundation, in 3D
        iso = Iso.centred(0, 0, 150, 0.75 + 0.05 * tl / dl)
        shadow(ctx, *iso.p(0, 0, 0), 700, 260, 0.45)
        iso_caisson(ctx, iso, 0, 0, 0, 740, 833, 160, legs=ease(seg(tl, 0.2, 1.2)))
        label(ctx, "أساس البرج الواحد", "One tower foundation", 1460, 180, seg(tl, 0.2, 0.6))
        return
    # top-down plan: 74 x 83.3 m (scale 9 px/m)
    pm = 9.0
    Lx, Ly = 83.3 * pm, 74 * pm
    x0, y0 = CX - Lx / 2, 520 - Ly / 2
    ctx.save()
    if i == 7:
        ctx.rectangle(CX - 105 * pm / 2, 520 - 68 * pm / 2, 105 * pm, 68 * pm); ctx.set_source_rgb(0.30, 0.62, 0.30); ctx.fill()
        ctx.set_source_rgba(*WHITE, 0.9); ctx.set_line_width(4)
        ctx.rectangle(CX - 105 * pm / 2, 520 - 68 * pm / 2, 105 * pm, 68 * pm); ctx.stroke()
        ctx.move_to(CX, 520 - 68 * pm / 2); ctx.line_to(CX, 520 + 68 * pm / 2); ctx.stroke()
        ctx.arc(CX, 520, 9.15 * pm, 0, 2 * math.pi); ctx.stroke()
    a = 0.55 if i == 7 else 1.0
    ctx.rectangle(x0, y0, Lx, Ly); ctx.set_source_rgba(*CONCRETE, a); ctx.fill()
    for k in range(1, 5):
        ctx.rectangle(x0 + Lx * k / 5, y0, 4, Ly); ctx.rectangle(x0, y0 + Ly * k / 5, Lx, 4)
    ctx.set_source_rgba(*CONCRETE_D, a); ctx.fill()
    ctx.restore()
    if i == 5:
        dim_line(ctx, (x0 - 50, y0), (x0 - 50, y0 + Ly), "٧٤ م", seg(tl, 0.1, 0.7))
    if i == 6:
        dim_line(ctx, (x0, y0 - 50), (x0 + Lx, y0 - 50), "٨٣ م", seg(tl, 0.1, 0.7))
    if i == 7:
        label(ctx, "قريب من ملعب كورة", "About a football pitch", 1560, 140, seg(tl, 0.2, 0.6))
    if i == 8 and tl < dl * 0.5:
        ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*NAVY, 0.7 * ease(seg(tl, 0, 0.3))); ctx.fill()
        fact_card(ctx, "٥٤٬٨٠٠ طن", "وزنه وهو طافي", CX, 520, seg(tl, 0, 0.4), size=130)
    elif i == 8:                                   # ...and it floats
        background(ctx, "studio")
        iso = Iso.centred(0, 0, 60, 0.55)
        box(ctx, iso, -1100, -1100, -260, 2200, 2200, 200, WATER, alpha=0.95, edge=False)
        iso_caisson(ctx, iso, 0, 0, -120 + 6 * math.sin(t * 1.5), 740, 833, 160, legs=1.0)
        fact_card(ctx, "٥٤٬٨٠٠ طن", "وهو طافي على الموية", CX, 160, 1.0, size=84)
    if i == 9:
        ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*NAVY, 0.92); ctx.fill()
        k = ease(seg(tl, 0, dl * 0.7))
        rnd = random.Random(1)
        n = int(3600 * k)                          # 1 dot = 10 cars
        for j in range(n):
            x = 160 + (j % 120) * 13.3; y = 300 + (j // 120) * 20
            ctx.rectangle(x, y, 8, 8); ctx.set_source_rgb(*CAR_COLS[j % 6]); ctx.fill()
        fact_card(ctx, "+٣٦٬٠٠٠ سيارة", "نفس الوزن (كل نقطة = ١٠ سيارات)", CX, 180, seg(tl, 0.2, 0.6), size=84)


# ================================================================ seabed_pipes
@shot("seabed_pipes", bg="underwater")
def seabed_pipes(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["قوّوا", "دقّوا", "مئات", "قطر", "عشان", "وتغطيس", "ستة"])
    background(ctx, "underwater")
    zs = [0.55, 0.62, 0.7, 0.6, 1.6, 0.7, 0.55, 0.55][i]
    fz = [0, 0, 0, 0, 120, -50, 300, 300][i]
    fx = 260 if i == 4 else 0
    iso = Iso.centred(fx, fx, fz, zs)
    box(ctx, iso, -900, -900, -200, 1800, 1800, 200, SAND)
    n_side = 12
    shown = 0
    if i >= 2:
        shown = int(n_side * n_side * (1.0 if i > 3 else ease(seg(tl, 0, dl)) if i == 3 else 0.12 * ease(seg(tl, 0, dl))))
    pipes = [(a, b) for a in range(n_side) for b in range(n_side)][:shown]
    for a, b in sorted(pipes, key=lambda q: q[0] + q[1]):
        x, y = -700 + a * 127, -700 + b * 127
        cylinder(ctx, iso, x, y, -60, 30, 60, STEEL)
    if i >= 6:                                     # the caisson comes down on top
        down = ease_io(seg(t, s.at("وتغطيس"), d))
        iso_caisson(ctx, iso, 0, 0, lerp(900, 10, down), 1500, 1500, 180, alpha=0.95)
    if i == 1:
        chip(ctx, "قوّوا قاع البحر نفسه", CX, 110, seg(tl, 0.1, 0.4))
    if i == 3:
        chip(ctx, "مئات الأنابيب", CX, 110, seg(tl, 0.1, 0.4))
    if i == 4:
        person(ctx, CX + 260, 700, 170 * zs / 1.6 * 1.6, WHITE)
        dim_line(ctx, (CX - 60, 380), (CX + 60, 380), "٢٫٥ م", seg(tl, 0.1, 0.6))
    if i == 5:
        for k in range(5):
            x = 560 + k * 200
            arrow(ctx, (x, 300), (x, 560), ORANGE, 9, 26, ease(seg(tl, 0.1 * k, 0.1 * k + 0.4)))
        chip(ctx, "عشان الأرض تتحمّل", CX, 110, seg(tl, 0.1, 0.4), ORANGE)
    if i == 7:
        clock_dial(ctx, 1600, 300, 120, seg(tl, 0, dl), seg(tl, 0, 0.3), text="~٣٦ ساعة")


# ================================================================ akashi_bedrock
@shot("akashi_bedrock", bg="sky")
def akashi_bedrock(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["اليابان،", "أبراجه", "ستين", "مضيق", "والسفن"])
    if i == 0:
        ctx.save(); punch(ctx, tl, dl, 0.06)
        water_section(ctx, -100, W + 100, 640, 1100, t)
        bridge_silhouette(ctx, "suspension", -100, W + 100, 560, 380)
        ctx.restore()
        place_tag(ctx, "جسر أكاشي كايكيو", "Akashi Kaikyō", seg(tl, 0.1, 0.5))
        return
    if i == 1:
        map_beat(ctx, (125.0, 28.0, 146.0, 44.0), (134.6, 34.4, 135.4, 34.8), seg(tl, 0, dl), pin=(135.02, 34.62),
                 pin_k=seg(tl, 0.4, 0.9), hl={"JPN": LAND_HL}, names={"JPN": (138.5, 36.5)} if tl < dl * 0.4 else None)
        return
    if i == 4:                                     # one of the busiest straits
        m = map_beat(ctx, (134.6, 34.4, 135.4, 34.8), (134.85, 34.52, 135.2, 34.72), seg(tl, 0, dl),
                     line=[(134.99, 34.59), (135.04, 34.64)])
        for k in range(7):
            u = (t * 0.06 + k / 7) % 1.0
            x, y = m.p(134.7 + 0.6 * u, 34.60 + 0.02 * math.sin(k))
            ctx.save(); ctx.translate(x, y); ctx.scale(0.09, 0.09); ship(ctx, 0, 0, 1.0, 1 if k % 2 else -1, t=t); ctx.restore()
        chip(ctx, "من أزحم الممرات البحرية", CX, 110, seg(tl, 0.1, 0.4))
        return
    # section: tower foundation down to bedrock, ships passing over
    pm = 9
    surf, rock = 240, 240 + 60 * pm
    C = {2: (CX, 520, 0.9), 3: (CX - 200, 520, 1.1), 5: (CX, 400, 1.0)}[i]
    ctx.save(); cam(ctx, *C)
    ctx.rectangle(-400, -400, W + 800, surf + 400); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -400, W + 400, surf, rock + 60, t)
    seabed_layers(ctx, -400, W + 400, [(rock - 40, SILT, "sand"), (rock, ROCK, "rock")], seed=81)
    ctx.rectangle(CX - 240, rock - 260, 480, 260); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.rectangle(CX - 60, -300, 120, rock - 260 + 300); ctx.set_source_rgb(*shade(CONCRETE, 0.95)); ctx.fill()
    if i == 5:
        for k in range(3):
            xx = ((t * 120 + k * 700) % (W + 1200)) - 600
            ship(ctx, xx, surf, 0.45, 1, t=t + k)
    ctx.restore()
    if i == 2:
        label(ctx, "واقف على صخر", "Founded on bedrock", 1500, 180, seg(tl, 0.2, 0.6), target=cam_pt(*C, CX + 240, rock))
    if i == 3:
        dim_line(ctx, cam_pt(*C, CX + 400, surf), cam_pt(*C, CX + 400, rock), "~٦٠ م", seg(tl, 0.1, 0.7))
    if i == 5:
        chip(ctx, "والسفن ما وقفت", CX, 110, seg(tl, 0.1, 0.4))


# ================================================================ divers_rov
@shot("divers_rov", bg="underwater")
def divers_rov(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["في", "ما", "الحفر", "من", "واللي", "غوّاصين،", "وروبوتات", "يساعدون", "ويفحصون", "فالقاعدة", "والبحر"])
    if i == 0:
        background(ctx, "dark")
        headline(ctx, "لاحظ شي", seg(tl, 0.1, 0.5), size=110)
        return
    if i == 1:                                     # recap triptych
        background(ctx, "studio")
        for k, (x, txt) in enumerate(((440, "حوض جاف"), (960, "رافعة عائمة"), (1480, "تغطيس محسوب"))):
            a = ease(seg(tl, 0.2 * k, 0.2 * k + 0.4))
            rrect(ctx, x - 220, 300, 440, 360, 20); ctx.set_source_rgba(*PANEL, a); ctx.fill()
            ctx.rectangle(x - 120, 420, 240, 140); ctx.set_source_rgba(*CONCRETE, a); ctx.fill()
            draw_text(ctx, txt, x, 720, 40, WHITE, 700, "c", a)
        return
    if i == 2:
        background(ctx, "underwater")
        person(ctx, CX, 860, 300, NAVY)
        mark(ctx, CX + 260, 420, False, seg(tl, 0.2, 0.6), r=80)
        chip(ctx, "ما أحد يحفر بيده", CX, 110, seg(tl, 0.1, 0.4), RED)
        return
    if i == 3:
        background(ctx, "dark")
        for k, w in enumerate(("الحفر", "التغطيس", "التركيب")):
            chip(ctx, w, 480 + k * 480, 520, seg(tl, 0.4 * k, 0.4 * k + 0.3), [AMBER, CYAN, ORANGE][k], size=56)
        return
    # surface crane + foundation; divers and an ROV below
    C = {4: (CX, 480, 0.9), 5: (CX, 760, 1.3), 6: (CX - 300, 760, 1.8), 7: (CX + 250, 720, 1.6), 8: (CX - 200, 760, 1.6),
         9: (CX + 200, 800, 1.5), 10: (CX, 540, 1.0), 11: (CX, 540, 1.0)}[i]
    if i in (10, 11):
        background(ctx, "dark")
        if i == 10:
            headline(ctx, "القاعدة الحديثة", seg(tl, 0.1, 0.5), size=100)
        else:
            for k, (x, txt, col) in enumerate(((560, "اليابسة: ابنِ", SAND), (1360, "البحر: ركّب بس", WATER))):
                a = ease(seg(tl, 0.3 * k, 0.3 * k + 0.4))
                rrect(ctx, x - 330, 300, 660, 420, 24); ctx.set_source_rgba(*col, a); ctx.fill()
                draw_text(ctx, txt, x, 510, 64, INK if k == 0 else WHITE, 800, "c", a)
        return
    ctx.save(); cam(ctx, *C)
    ctx.rectangle(-600, -600, W + 1200, 420 + 600); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -600, W + 600, 420, 1100, t)
    seabed_layers(ctx, -600, W + 600, [(wavy(1000, 8), SAND, "sand")], seed=91)
    ctx.rectangle(CX - 300, 820, 600, 180); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    crane_barge(ctx, CX - 560, 420, 0.8, boom=50, hook_drop=340, t=t)
    ship(ctx, CX + 520, 420, 0.5, -1, kind="tug", t=t)
    if i >= 6:
        diver(ctx, CX - 330 + 30 * math.sin(t * 0.5), 760, 1.0, t)
    if i >= 7:
        rov(ctx, CX + 350, 760, 0.9, t, beam=1.0 if i >= 9 else 0.0, tether_to=(CX + 520, 420))
    ctx.restore()
    if i == 4:
        label(ctx, "كله يصير من فوق", "Everything is done from the surface", 1450, 170, seg(tl, 0.2, 0.6))
    if i == 5:
        headline(ctx, "واللي ينزلون تحت؟", seg(tl, 0.1, 0.5), y=200, size=84)
    if i == 6:
        label(ctx, "غوّاصين", "Divers", 1450, 170, seg(tl, 0.1, 0.5))
    if i == 7:
        label(ctx, "روبوت غوص", "ROV (remotely operated vehicle)", 1450, 170, seg(tl, 0.1, 0.5))
    if i == 8:
        chip(ctx, "يساعدون في التركيب", CX, 110, seg(tl, 0.1, 0.4))
    if i == 9:
        chip(ctx, "ويفحصون الشغل", CX, 110, seg(tl, 0.1, 0.4))


# ================================================================ sound
def _swishes(tr, s, words, amp=0.05):
    for w in words:
        tr.swish(s.start + s.at(w) - 0.25, 0.3, amp)


@shot_sfx("denmark_drydock")
def _sfx_dd(tr, s):
    _swishes(tr, s, ["بدل", "ليش", "وتوديها", "خذ", "الدنمارك،", "افتُتح", "الأساسات", "انبنت", "مثل"])
    tr.whoosh(s.start + 0.6, 0.8, 0.07)


@shot_sfx("caisson_float")
def _sfx_cf(tr, s):
    tr.hum(s.start + s.at("فتحوا"), s.start + s.at("فتحوا") + 1.0, 0.05, 90, 0.5)
    tr.water(s.start + s.at("دخلت"), s.start + s.at("طفا!", end=True), 0.09)
    _swishes(tr, s, ["ليش", "لأنه", "من", "نفس"])


@shot_sfx("caisson_sink")
def _sfx_cs(tr, s):
    tr.sea(s.start, s.start + s.at("وهناك،"), 0.06)
    tr.hum(s.start, s.start + s.at("وهناك،"), 0.04, 70, 0.6)
    tr.water(s.start + s.at("يدخّلون"), s.start + s.at("محسوب…", end=True), 0.05)
    tr.underwater(s.start + s.at("وينزل"), s.end, 0.05)
    tr.thud(s.start + s.at("يقعد") + 0.3, 0.3, 50)


@shot_sfx("tolerance_target")
def _sfx_tt(tr, s):
    _swishes(tr, s, ["عشرين", "قطعة", "تنزل", "خطؤها"])
    tr.click(s.start + s.at("خطؤها") + 0.6, 0.2)


@shot_sfx("svanen_crane")
def _sfx_sv(tr, s):
    tr.sea(s.start, s.end, 0.05)
    _swishes(tr, s, ["بين", "كل", "عدا", "والقطع", "اسمها", "يعني", "تشيل"])
    tr.hum(s.start + s.at("والقطع"), s.end, 0.035, 60, 0.5)


@shot_sfx("canakkale_scale")
def _sfx_ck(tr, s):
    _swishes(tr, s, ["تركيا:", "جسر", "افتُتح", "أساس", "طوله", "وعرضه", "مساحته", "ووزنه", "يعني"])
    tr.thud(s.start + s.at("ووزنه") + 0.2, 0.3, 45)


@shot_sfx("seabed_pipes")
def _sfx_sp(tr, s):
    tr.underwater(s.start, s.end, 0.05)
    t0 = s.start + s.at("دقّوا")
    for k in range(10):
        tr.clack(t0 + k * 0.3, 0.12)
    tr.thud(s.end - 0.5, 0.3, 45)


@shot_sfx("akashi_bedrock")
def _sfx_ak(tr, s):
    _swishes(tr, s, ["اليابان،", "أبراجه", "ستين", "مضيق", "والسفن"])
    tr.sea(s.start + s.at("مضيق"), s.end, 0.05)


@shot_sfx("divers_rov")
def _sfx_dr(tr, s):
    _swishes(tr, s, ["في", "ما", "الحفر", "من", "واللي", "فالقاعدة", "والبحر"])
    tr.underwater(s.start + s.at("من"), s.start + s.at("فالقاعدة"), 0.05)
    tr.hum(s.start + s.at("وروبوتات"), s.start + s.at("فالقاعدة"), 0.03, 180, 0.3)
