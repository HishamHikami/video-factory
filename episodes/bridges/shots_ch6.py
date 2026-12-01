"""Chapter 6 — back to the causeway, what's next, and the final rise."""
from ep_shots import *
from shots_ch1 import section_bed, deck_on_pier, deck_slab, flow_arrows, ROCKLINE, SEA_TOP  # noqa: F401
from shots_ch5 import ship_top


def causeway_section(ctx, t, glow=0.0, cars=True):
    """Underwater cutaway of causeway piers (as in chapter 1): deck, piers, piles into firm ground."""
    ctx.rectangle(-900, -1400, W + 1800, SEA_TOP + 1400); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -900, W + 900, SEA_TOP, 700, t, amp=4)
    section_bed(ctx, x0=-900, x1=W + 900)
    for px in (CX - 1120, CX - 560, CX, CX + 560, CX + 1120):
        deck_on_pier(ctx, px, 210, 570, ROCKLINE(px) + 40)
        if glow > 0:
            for dx in (-33, 33):
                rrect(ctx, px + dx - 24, 560, 48, ROCKLINE(px) - 520, 10)
                ctx.set_source_rgba(*AMBER, 0.85 * glow); ctx.set_line_width(6); ctx.stroke()
    deck_slab(ctx, 170, x0=-900, x1=W + 900)
    if cars:
        for j in range(7):
            x = (j * 420 + t * 120) % (W + 1400) - 700
            car(ctx, x, 170, 0.7, CAR_COLS[j % 6])


# ================================================================ causeway_return
@shot("causeway_return", bg="dusk")
def causeway_return(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["جسر", "قرابة", "واقف", "تحت", "وملايين"])
    if i in (0, 1, 2):
        C = [(CX, 520, 0.95), (CX - 200, 470, 1.5), (CX, 560, 1.1)][i]
        ctx.save(); cam(ctx, *C); punch(ctx, tl, dl, 0.04, (C[0], C[1])); causeway_scene(ctx, t, t * 40); ctx.restore()
        if i == 0:
            chip(ctx, "نرجع لجسرنا", CX, 860, seg(tl, 0.1, 0.4), size=44)
        if i == 1:
            place_tag(ctx, "جسر الملك فهد", "١٩٨٦", seg(tl, 0.1, 0.5))
        if i == 2:
            fact_card(ctx, "~٤٠ سنة", "وهو واقف في البحر", CX, 220, seg(tl, 0, 0.4), size=110)
        return
    if i == 3:                                     # what it stands on
        C = (CX, lerp(380, 600, ease_io(seg(tl, 0, dl))), 1.0)
        ctx.save(); cam(ctx, *C); causeway_section(ctx, t, glow=ease(seg(tl, 0.6, 1.4))); ctx.restore()
        label(ctx, "أسطوانات خرسانية مغروسة في القاع", "Concrete cylinders in the seabed", 1400, 900 - 60,
              seg(tl, 0.4, 0.9))
        return
    if i == 4:                                     # everything it holds out against
        background(ctx, "underwater")
        ctx.save(); cam(ctx, CX, 420, 1.6); causeway_section(ctx, t, cars=False); ctx.restore()
        x = CX
        for k, (nm, col, a0) in enumerate((("ضغط الموية", CYAN, s.at("ضغط")), ("الملح", WHITE, s.at("والملح،")),
                                           ("الحرارة", ORANGE, s.at("والحرارة،")))):
            kk = ease(seg(t, a0, a0 + 0.4))
            y = 360 + k * 170
            arrow(ctx, (x - 420, y), (x - 70, y), col, 14, 40, kk)
            arrow(ctx, (x + 420, y), (x + 70, y), col, 14, 40, kk)
            chip(ctx, nm, x - 560, y, kk, col, size=40)
        return
    ctx.save(); cam(ctx, CX - 100, 440, 2.0); causeway_scene(ctx, t, t * 60); ctx.restore()
    chip(ctx, "وملايين السيارات", CX, 860, seg(tl, 0.1, 0.4), size=44)


# ================================================================ recap
@shot("recap", bg="dusk")
def recap(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["أساسات", "وكمرات", "وجزء"])
    if i == 0:
        ctx.save(); punch(ctx, tl, dl, 0.05); causeway_scene(ctx, t, t * 40); ctx.restore()
        ctx.set_source_rgba(*NAVY, 0.45); ctx.paint()
        headline(ctx, "كل شي تكلّمنا عنه… موجود فيه", seg(tl, 0.1, 0.5), size=76)
        return
    if i == 1:
        ctx.save(); punch(ctx, tl, dl, 0.05); causeway_section(ctx, t, glow=ease(seg(tl, 0.2, 0.8))); ctx.restore()
        caption = "أساسات لين الأرض الصلبة"
    elif i == 2:
        ctx.save(); punch(ctx, tl, dl, 0.05)
        replay(ctx, s, "box_girder", lambda o: o.at("عشان") + 1.6 + tl * 0.3)
        ctx.restore()
        caption = "كمرات خرسانية مجوّفة"
    else:
        ctx.save(); punch(ctx, tl, dl, 0.05)
        replay(ctx, s, "balanced_cantilever", lambda o: o.at("لين") + 0.4 + tl * 0.5)
        ctx.restore()
        caption = "جزء مبني بالميزان فوق ممر السفن"
    rrect(ctx, 80, 60, 1760, 110, 16); ctx.set_source_rgb(*NAVY); ctx.fill()  # cover the replayed shot's overlays
    draw_text(ctx, str("١٢٣"[i - 1]), 150, 115, 70, AMBER, 800)
    draw_text(ctx, caption, CX, 115, 56, WHITE, 800)


# ================================================================ redsea_map
TIRAN = [(34.40, 27.96), (34.48, 27.97), (34.56, 27.94), (34.66, 27.96), (34.80, 27.97)]
RS0, RS1, RS2 = (25.0, 14.0, 50.0, 33.0), (31.0, 25.0, 38.5, 30.5), (34.0, 27.6, 35.1, 28.25)


@shot("redsea_map", bg="dark")
def redsea_map(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["جسر", "عند", "يعني", "أُعلن", "بس", "ممر", "وشعاب", "وسفن"])
    if i == 0:
        background(ctx, "dark"); headline(ctx, "وفيه فكرة أكبر", seg(tl, 0.1, 0.5), size=100); return
    if i in (1, 2, 3, 4):
        box = {1: lerp_box(RS0, RS1, ease_io(seg(tl, 0.2, dl))), 2: lerp_box(RS1, RS2, ease_io(seg(tl, 0.1, dl))),
               3: lerp_box(RS2, RS0, ease_io(seg(tl, 0.0, 0.9))), 4: lerp_box(RS0, RS1, ease_io(seg(tl, 0, dl)))}[i]
        m = GeoMap(box, rect=(0, 0, W, H))
        names = {"SAU": (43.0, 24.0), "EGY": (29.5, 26.0)} if i in (1, 4) else None
        m.draw(ctx, highlight={"SAU": LAND, "EGY": LAND_HL}, names=names)
        vignette(ctx, 0.3)
        m.line(ctx, TIRAN, 1.0 if i > 1 else (seg(tl, 0.8, dl) if i == 1 else 0), WHITE, 10, dashed=True)
        if i == 2:
            m.pin(ctx, 34.55, 27.95, seg(tl, 0.3, 0.8))
            place_tag(ctx, "جزيرة تيران", "البحر الأحمر", seg(tl, 0.2, 0.6))
        if i == 3:
            draw_text(ctx, "آسيا", 1520, 300, 90, WHITE, 800, "c", ease(seg(tl, 0.6, 1.0)))
            draw_text(ctx, "أفريقيا", 420, 700, 90, WHITE, 800, "c", ease(seg(tl, 0.6, 1.0)))
            chip(ctx, "جسر بين قارتين", CX, 160, seg(tl, 0.8, 1.1), AMBER, size=44)
        if i == 4:
            chip(ctx, "أُعلن ٢٠١٦ – وللحين مقترح", CX, 160, seg(tl, 0.1, 0.4), WHITE, size=44)
        return
    if i == 5:
        background(ctx, "dark"); headline(ctx, "تخيّل حجم التحديات", seg(tl, 0.1, 0.5), size=100, accent=ORANGE); return
    if i == 6:                                     # depth, against Akashi's 60 m
        background(ctx, "sky")
        top, px_m = 200, 2.6                       # 250 m -> 650 px
        ctx.rectangle(0, top, W, 900); ctx.set_source_rgb(*WATER); ctx.fill()
        g = cairo.LinearGradient(0, top, 0, top + 700)
        g.add_color_stop_rgba(0, *WATER_D, 0); g.add_color_stop_rgba(1, *WATER_D, 0.9)
        ctx.rectangle(0, top, W, 900); ctx.set_source(g); ctx.fill()
        k = ease(seg(tl, 0.1, 1.2))
        for x0, x1, dep, txt, col in ((300, 760, 60, "أكاشي: ~٦٠ م", MUTED), (1000, 1700, 260, "تيران: أكثر من ٢٥٠ م", ORANGE)):
            yb = top + dep * px_m * (k if col == ORANGE else 1)
            ctx.rectangle(x0, yb, x1 - x0, 1100); ctx.set_source_rgb(*ROCK); ctx.fill()
            dim_line(ctx, (x1 - 40, top), (x1 - 40, yb), None, 1.0, col)
            draw_text(ctx, txt, (x0 + x1) / 2, min(yb, top + 600) - 40 if col == ORANGE else yb + 60, 44, col if col == ORANGE else WHITE, 800)
        chip(ctx, "عمق الممر البحري", CX, 120, seg(tl, 0.1, 0.4), size=40)
        return
    if i == 7:                                     # coral reefs
        background(ctx, "underwater")
        rnd = random.Random(8)
        for j in range(28):
            x = 60 + j * 68 + rnd.uniform(-20, 20)
            h = rnd.uniform(120, 320) * ease_back(seg(tl, j * 0.03, j * 0.03 + 0.6))
            col = [ORANGE, (0.92, 0.45, 0.55), AMBER, (0.55, 0.75, 0.45), (0.70, 0.50, 0.85)][j % 5]
            for b in range(3):
                ang = -math.pi / 2 + (b - 1) * 0.45
                ctx.move_to(x, 900); ctx.line_to(x + h * 0.5 * math.cos(ang), 900 + h * math.sin(ang))
                ctx.set_source_rgb(*col); ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.rectangle(0, 900, W, 200); ctx.set_source_rgb(*SAND); ctx.fill()
        label(ctx, "شعاب مرجانية", "Coral reefs", CX, 200, seg(tl, 0.1, 0.5), size=60)
        return
    m = GeoMap(RS2, rect=(0, 0, W, H))             # ships through the strait
    m.draw(ctx, highlight={"SAU": LAND, "EGY": LAND_HL})
    vignette(ctx, 0.3)
    m.line(ctx, TIRAN, 1.0, WHITE, 10, dashed=True)
    for j, (ph, dirn) in enumerate(((0.0, 1), (0.45, -1), (0.8, 1))):
        u = (ph + tl * 0.06) % 1.0 if dirn > 0 else 1 - (ph + tl * 0.06) % 1.0
        x, y = m.p(lerp(34.42, 34.47, j / 2) + 0.01 * j, lerp(27.62, 28.25, u))
        ship_top(ctx, x, y, -math.pi / 2 if dirn > 0 else math.pi / 2, 0.55)
    chip(ctx, "سفن رايحة جاية", CX, 160, seg(tl, 0.1, 0.4), ORANGE, size=44)


# ================================================================ final_rise
@shot("final_rise", bg="dusk")
def final_rise(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["وتشوف", "تذكّر", "هو", "اشترك", "عشان"])
    if i == 0:                                     # driving across
        ctx.save(); cam(ctx, 760, 440, 2.2); causeway_scene(ctx, t, t * 160, cars=False, hero=(760, CAR_COLS[2])); ctx.restore()
        return
    if i == 1:                                     # sea on both sides
        ctx.save(); cam(ctx, CX, 520, lerp(1.4, 0.85, ease_io(seg(tl, 0, dl)))); causeway_scene(ctx, t, t * 60); ctx.restore()
        return
    if i == 2:                                     # down at the foundations
        ctx.save(); cam(ctx, CX, 800, 1.3); causeway_section(ctx, t, glow=ease(seg(tl, 0.3, 1.0))); ctx.restore()
        label(ctx, "أهم جزء في الجسر", "The most important part", 1440, 220, seg(tl, 0.4, 0.9))
        return
    if i == 3:                                     # the camera rises from the piles to the traffic
        u = ease_io(seg(tl, 0, dl))
        ctx.save(); cam(ctx, CX, lerp(800, 200, u), lerp(1.3, 1.0, u)); causeway_section(ctx, t, glow=1.0 - 0.6 * u); ctx.restore()
        chip(ctx, "الجزء اللي ما تشوفه", CX, 860, seg(tl, 0.1, 0.4), AMBER, size=48)
        return
    ctx.save(); punch(ctx, t - s.at("اشترك"), d, 0.06); causeway_scene(ctx, t, t * 30); ctx.restore()
    ctx.set_source_rgba(*NAVY, 0.55); ctx.paint()
    if i == 4:
        rrect(ctx, CX - 330, 420, 660, 140, 70); ctx.set_source_rgb(*RED); ctx.fill()
        draw_text(ctx, "اشترك في القناة", CX, 490, 64, WHITE, 800, "c", ease(seg(tl, 0.1, 0.4)))
        return
    up = 150 * ease_io(seg(t, s.at("كل") - 0.2, s.at("كل") + 0.4))
    headline(ctx, "الهندسة اللي ورا الأشياء", seg(tl, 0.1, 0.5), y=CY - up, size=84, sub="اللي تشوفها كل يوم")
    k = ease(seg(t, s.at("كل"), s.at("كل") + 0.8))
    if k > 0:                                      # what's behind everyday things: a few glyphs
        for j, x in enumerate((CX - 420, CX, CX + 420)):
            kk = ease_back(seg(k, j * 0.2, j * 0.2 + 0.6))
            if kk <= 0:
                continue
            ctx.save(); ctx.translate(x, 760); ctx.scale(kk, kk)
            ctx.arc(0, 0, 120, 0, 2 * math.pi); ctx.set_source_rgb(*AMBER); ctx.fill()
            ctx.set_source_rgb(*NAVY); ctx.set_line_width(10)
            if j == 0:                             # bridge
                ctx.move_to(-85, -20); ctx.line_to(85, -20); ctx.stroke()
                ctx.move_to(-75, 55); ctx.curve_to(-40, -35, 40, -35, 75, 55); ctx.stroke()
                for xx in (-45, 0, 45):
                    ctx.move_to(xx, -20); ctx.line_to(xx, 2 if xx else -12); ctx.stroke()
            elif j == 1:                           # gear
                for q in range(8):
                    a2 = q * math.pi / 4 + t * 0.6
                    ctx.move_to(50 * math.cos(a2), 50 * math.sin(a2)); ctx.line_to(78 * math.cos(a2), 78 * math.sin(a2))
                ctx.stroke(); ctx.arc(0, 0, 50, 0, 2 * math.pi); ctx.stroke()
            else:                                  # building
                ctx.rectangle(-45, -75, 90, 150); ctx.stroke()
                for r_ in range(3):
                    ctx.rectangle(-25, -55 + r_ * 42, 16, 20); ctx.rectangle(9, -55 + r_ * 42, 16, 20)
                ctx.fill()
            ctx.restore()


# ================================================================ sound
def _sw(tr, s, words, amp=0.05):
    for w in words:
        nd, n = w.rsplit("#", 1) if "#" in w else (w, "0")
        tr.swish(s.start + s.at(nd, nth=int(n)) - 0.25, 0.3, amp)


@shot_sfx("causeway_return")
def _c1(tr, s):
    tr.sea(s.start, s.end, 0.05)
    _sw(tr, s, ["جسر", "قرابة", "واقف", "تحت", "وملايين"])
    tr.underwater(s.start + s.at("واقف"), s.start + s.at("وملايين"), 0.05)


@shot_sfx("recap")
def _c2(tr, s):
    _sw(tr, s, ["أساسات", "وكمرات", "وجزء"], 0.07)


@shot_sfx("redsea_map")
def _c3(tr, s):
    _sw(tr, s, ["جسر", "عند", "يعني", "أُعلن", "بس", "ممر", "وشعاب", "وسفن"])
    tr.underwater(s.start + s.at("وشعاب"), s.start + s.at("وسفن"), 0.05)


@shot_sfx("final_rise")
def _c4(tr, s):
    tr.car_pass(s.start + 0.2, 2.0, 0.06)
    tr.sea(s.start + s.at("وتشوف"), s.start + s.at("تذكّر"), 0.05)
    tr.underwater(s.start + s.at("تذكّر"), s.start + s.at("اشترك"), 0.05)
    tr.rise(s.start + s.at("هو"), s.start + s.at("اشترك"), 0.05)
    tr.sea(s.start + s.at("اشترك"), s.end, 0.04)
