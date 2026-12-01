"""Chapter 1 — المشكلة الحقيقية تحت الموية (the real problem is under the water)."""
from ep_shots import *

# ---------------------------------------------------------------- side-section kit
SEA_TOP = 300                                    # water surface (section shots)
ROCKLINE = lambda x: 880 + 70 * math.sin(x * 0.004 + 1.2) + 40 * math.sin(x * 0.011)


def section_bed(ctx, x0=-500, x1=W + 500, sand=560, mud=650, silt=780, rock=None, seed=21):
    rock = rock or ROCKLINE
    seabed_layers(ctx, x0, x1, [(wavy(sand, 8), SAND, "sand"), (wavy(mud, 12, phase=2), MUD, "mud"),
                                (wavy(silt, 12, phase=4), SILT, "sand"), (rock, ROCK, "rock")], seed=seed)


def deck_on_pier(ctx, x, deck_y, bed_y, pile_bottom, w=60, piles=True, alpha=1.0, pile_col=CONCRETE):
    """Side view of one pier: column from deck to seabed + two piles down to pile_bottom."""
    if piles:
        for dx in (-w * 0.55, w * 0.55):
            ctx.rectangle(x + dx - 16, bed_y - 6, 32, pile_bottom - bed_y + 6)
            ctx.set_source_rgba(*shade(pile_col, 0.9), alpha); ctx.fill()
    ctx.rectangle(x - w / 2, deck_y, w, bed_y - deck_y); ctx.set_source_rgba(*shade(CONCRETE, 0.78), alpha); ctx.fill()
    ctx.rectangle(x - w / 2, deck_y, w * 0.3, bed_y - deck_y); ctx.set_source_rgba(*shade(CONCRETE, 0.9), alpha); ctx.fill()
    ctx.rectangle(x - w * 1.1, bed_y - 22, w * 2.2, 26); ctx.set_source_rgba(*shade(CONCRETE, 0.7), alpha); ctx.fill()


def deck_slab(ctx, y, x0=-500, x1=W + 500, h=40):
    ctx.rectangle(x0, y, x1 - x0, h); ctx.set_source_rgb(*shade(CONCRETE, 0.9)); ctx.fill()
    ctx.rectangle(x0, y + h - 8, x1 - x0, 8); ctx.set_source_rgb(*shade(CONCRETE, 0.6)); ctx.fill()


def flow_arrows(ctx, pts, t, col=AMBER, n=5, speed=0.35, size=26, alpha=1.0):
    """Chevrons travelling along a polyline (load paths, flows)."""
    segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    L = sum(segs)
    for i in range(n):
        d = ((i / n) + t * speed) % 1.0 * L
        acc = 0
        for (a, b), sl in zip(zip(pts, pts[1:]), segs):
            if acc + sl >= d:
                f = (d - acc) / sl
                x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                ux, uy = (b[0] - a[0]) / sl, (b[1] - a[1]) / sl
                ctx.move_to(x + ux * size * 0.6, y + uy * size * 0.6)
                ctx.line_to(x - ux * size * 0.5 - uy * size * 0.6, y - uy * size * 0.5 + ux * size * 0.6)
                ctx.line_to(x - ux * size * 0.5 + uy * size * 0.6, y - uy * size * 0.5 - ux * size * 0.6)
                ctx.close_path(); ctx.set_source_rgba(*col, alpha); ctx.fill()
                break
            acc += sl


def truck(ctx, x, y, s=1.0, col=(0.85, 0.85, 0.82)):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -90, -62, 120, 52, 4); ctx.set_source_rgb(*col); ctx.fill()
    rrect(ctx, 34, -50, 44, 40, 6); ctx.set_source_rgb(*ORANGE); ctx.fill()
    ctx.rectangle(50, -44, 22, 14); ctx.set_source_rgb(0.55, 0.72, 0.85); ctx.fill()
    for wx in (-66, -30, 54):
        ctx.arc(wx, -8, 11, 0, 2 * math.pi); ctx.set_source_rgb(*RUBBER); ctx.fill()
    ctx.restore()


# ================================================================ load_path
@shot("load_path", bg="underwater")
def load_path(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["أحياناً", "فالمهندس", "الخرسانة،", "والسيارات،", "والشاحنات", "فوق", "«الأساسات»."])
    u = ease_io(seg(tl, 0, dl))
    C = [(CX, lerp(640, 880, u), 1.6),                 # 0 rock layer
         (CX - 200, 640, 1.15),                       # 1 depth
         (CX, 560, 0.92),                             # 2 the engineer's task (wide)
         (CX - 320, 230, 1.7),                        # 3 concrete on the deck
         (CX + 180, 230, 1.6),                        # 4 cars
         (CX, 280, 1.25),                             # 5 trucks
         (CX, lerp(260, 820, u), 1.45),               # 6 follow the load down
         (CX, 640, 1.0 + 0.25 * ease_io(seg(tl, 0, 1.5)))][i]   # 7 foundations
    P = lambda x, y: cam_pt(*C, x, y)
    ctx.save(); cam(ctx, *C)
    ctx.rectangle(-500, -400, W + 1000, SEA_TOP + 400); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -500, W + 500, SEA_TOP, 700, t, amp=4)
    section_bed(ctx)
    for px in (CX - 560, CX, CX + 560):
        deck_on_pier(ctx, px, 210, 570, ROCKLINE(px) + 40)
    deck_slab(ctx, 170)
    k_v = 1.0 if i > 3 else (ease(seg(tl, 0, 0.5)) if i == 3 else 0)
    k_t = 1.0 if i > 4 else (ease(seg(tl, 0, 0.5)) if i == 4 else 0)
    if i >= 3:
        for j in range(4):
            car(ctx, CX - 760 + j * 330 + (t * 40) % 60, 170, 0.7, CAR_COLS[j % 6]) if k_v else None
        if k_t:
            truck(ctx, CX + 520 + (t * 30) % 60, 170, 0.85); truck(ctx, CX + 780, 170, 0.85, WHITE)
        # weight arrows on the deck (world space, so the camera frames them)
        for j in range(9):
            x = CX - 900 + j * 225
            arrow(ctx, (x, 40), (x, 160), ORANGE, 8, 24, ease(seg(tl, 0, 0.4)) if i == 3 else 1.0)
    ctx.restore()
    if i == 0:
        label(ctx, "طبقة صلبة", "Firm layer (rock)", 520, 260, seg(tl, 0.3, 0.8), target=P(CX - 200, ROCKLINE(CX - 200) + 60))
    elif i == 1:
        dim_line(ctx, P(300, 570), P(300, ROCKLINE(300)), "عشرات الأمتار", seg(tl, 0, 0.8))
    elif i == 2:
        headline(ctx, "مهمة المهندس", seg(tl, 0, 0.5), y=420, size=84, sub="وصّل الحمل لتحت")
    elif i in (3, 4, 5):
        names = ["الخرسانة", "السيارات", "الشاحنات"]
        for j in range(i - 2):
            chip(ctx, names[j], 560 + j * 400, 860, 1.0 if j < i - 3 else seg(tl, 0, 0.3), ORANGE)
    elif i == 6:
        x = CX
        flow_arrows(ctx, [P(x, 150), P(x, 560), P(x - 33, 600), P(x - 33, ROCKLINE(x) + 30)], t, ORANGE, n=7, speed=0.45, size=34)
        flow_arrows(ctx, [P(x, 560), P(x + 33, 600), P(x + 33, ROCKLINE(x) + 30)], t + 0.3, ORANGE, n=4, speed=0.45, size=34)
        label(ctx, "الحمل ينزل لين الصخر", "Load path", 1450, 760, seg(tl, 0.6, 1.1), target=P(CX + 40, ROCKLINE(CX)))
    elif i == 7:
        a = ease(seg(tl, 0, 0.6))
        bx0, by0 = P(CX - 90, 540)
        bx1, by1 = P(CX + 90, ROCKLINE(CX) + 50)
        rrect(ctx, bx0, by0, bx1 - bx0, by1 - by0, 16)
        ctx.set_source_rgba(*AMBER, 0.9 * a); ctx.set_line_width(7); ctx.stroke()
        label(ctx, "الأساسات", "Foundations", CX + 420, CY - 160, seg(tl, 0.2, 0.7), target=(bx1, (by0 + by1) / 2))


# ================================================================ cofferdam
CD_L, CD_R, CD_SURF, CD_BED = 720, 1200, 360, 600


@shot("cofferdam", bg="sky")
def cofferdam(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["أبسطها", "سد", "ألواح", "وتسكّر", "تشفط", "فجأة", "كأنك"])
    drop = ease_out(seg(t, s.at("سد") - 0.1, s.at("سد") + 1.4))
    inner = ease_io(seg(t, s.at("تشفط"), s.at("تشفط") + 2.2))
    u = seg(tl, 0, dl)
    C = [(CX, 540, 1.0 + 0.04 * u),                   # 0 wide sea
         (380, 480, 1.7),                             # 1 shallow: close on the depth
         (CX, 520, 1.15),                             # 2 piles drop in
         (CD_L, 420, 2.0),                            # 3 vibro-hammer close-up
         (CX, 540, 0.9),                              # 4 ring closes (with top-view inset)
         (CX + 120, 470, 1.4),                        # 5 pumping
         (CX, 520, 1.6) if tl < dl * 0.5 else (900, 560, 2.2),   # 6 dry pit, then close on the workers
         (CX, 540, 1.0)][i]
    P = lambda x, y: cam_pt(*C, x, y)
    ctx.save(); cam(ctx, *C)
    ctx.rectangle(-500, -400, W + 1000, CD_SURF + 400); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -500, W + 500, CD_SURF, 640, t, amp=4)
    seabed_layers(ctx, -500, W + 500, [(wavy(CD_BED, 6), SAND, "sand"), (wavy(700, 10, phase=2), MUD, "mud"),
                                       (wavy(860, 14, phase=1), ROCK, "rock")], seed=31)
    if inner > 0:
        lvl = lerp(CD_SURF, CD_BED, inner)
        ctx.rectangle(CD_L + 14, CD_SURF - 40, CD_R - CD_L - 28, lvl - CD_SURF + 40); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        ctx.rectangle(CD_L + 14, lvl, CD_R - CD_L - 28, CD_BED - lvl + 4)
        g = cairo.LinearGradient(0, lvl, 0, CD_BED)
        g.add_color_stop_rgb(0, *shade(WATER, 1.1)); g.add_color_stop_rgb(1, *WATER)
        ctx.set_source(g); ctx.fill()
        ctx.rectangle(CD_L + 14, CD_BED - 6, CD_R - CD_L - 28, 14); ctx.set_source_rgb(*SAND); ctx.fill()
    for x in (CD_L, CD_R):
        top = lerp(-900, CD_SURF - 80, drop)
        ctx.rectangle(x - 10, top, 20, 380); ctx.set_source_rgb(*STEEL_D); ctx.fill()
        for k in range(8):
            ctx.rectangle(x - 10, top + k * 48, 20, 3); ctx.set_source_rgb(*shade(STEEL_D, 0.7)); ctx.fill()
    if i == 3:
        hy = CD_SURF - 80 - 70 + 4 * math.sin(t * 60)
        ctx.rectangle(CD_L - 40, hy, 80, 70); ctx.set_source_rgb(*AMBER); ctx.fill()
        ctx.move_to(CD_L, hy); ctx.line_to(CD_L, -400); ctx.set_source_rgb(*RUBBER); ctx.set_line_width(4); ctx.stroke()
        motion_lines(ctx, (CD_L + 70, hy + 35), (0, 1), n=3, length=30, col=WHITE, alpha=0.7, width=3)
    if i >= 5 and inner < 1:
        ctx.set_source_rgb(*RUBBER); ctx.set_line_width(10)
        ctx.move_to(CX, lerp(CD_SURF + 30, CD_BED - 10, inner)); ctx.curve_to(CX, 200, CD_R + 80, 200, CD_R + 160, CD_SURF + 10)
        ctx.stroke()
        flow_arrows(ctx, [(CX, CD_SURF + 20), (CX, 220), (CD_R + 160, CD_SURF)], t, WHITE, n=4, speed=0.8, size=20)
    if i >= 6:
        for j, x in enumerate((830, 960, 1090)):
            person(ctx, x + 10 * math.sin(t + j), CD_BED, 120, (0.95, 0.55, 0.15))
    ctx.restore()
    if i == 0:
        chip(ctx, "فيه أكثر من طريقة", CX, 110, seg(tl, 0.1, 0.4))
    elif i == 1:
        dim_line(ctx, P(300, CD_SURF), P(300, CD_BED), "موية مو عميقة", seg(tl, 0.1, 0.7), col=WATER_L)
    elif i == 4:
        ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*NAVY, 0.55 * ease(seg(tl, 0, 0.3))); ctx.fill()
        cx_, cy_, r = CX, 480, 250
        ctx.arc(cx_, cy_, r + 50, 0, 2 * math.pi); ctx.set_source_rgba(*WATER, 0.97); ctx.fill()
        n = 32
        shown = int(n * ease(seg(tl, 0, dl * 0.8)))
        for k in range(shown):
            a0 = 2 * math.pi * k / n
            ctx.save(); ctx.translate(cx_ + r * math.cos(a0), cy_ + r * math.sin(a0)); ctx.rotate(a0)
            ctx.rectangle(-9, -25, 18, 50); ctx.set_source_rgb(*STEEL); ctx.fill(); ctx.restore()
        draw_text(ctx, "منظر من فوق: الألواح تسكّر دايرة", cx_, cy_ + r + 110, 38, WHITE, 700)
    elif i == 5:
        chip(ctx, "نشفط الموية", CX, 110, seg(tl, 0.1, 0.4), WATER_L)
    elif i == 6:
        headline(ctx, "مكان ناشف… في وسط البحر", seg(tl, 0, 0.4), y=150, size=72)
    elif i == 7:
        label(ctx, "سد مؤقت", "Cofferdam", 1520, 200, seg(tl, 0, 0.4), target=P(CD_R, 420))


# ================================================================ piles_driven_drilled
@shot("piles_driven_drilled", bg="underwater")
def piles_driven_drilled(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["ضغط", "وصارت", "الثانية:", "أعمدة", "تخترق", "أو", "بالاحتكاك", "تندق", "تنحفر", "وبعدين"])
    if i in (0, 1, 2, 3):
        Cw = [(CX, 540, 1.0 + 0.04 * seg(tl, 0, dl)), (720, 470, 1.7), (CX, 540, 1.0), (CX, 540, 1.0)][i]
        ctx.save(); cam(ctx, *Cw)
        background(ctx, "sky")
        surf = 160
        ctx.rectangle(-300, -300, W + 600, surf + 300); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        water_section(ctx, -300, W + 300, surf, 760, t, amp=4)
        seabed_layers(ctx, -300, W + 300, [(wavy(760, 8), SAND, "sand"), (wavy(880, 10), MUD, "mud")], seed=33)
        bow = 26 * ease(seg(t, s.at("ضغط"), s.at("ضغط") + 2))
        for x, sg in ((720, 1), (1200, -1)):
            ctx.move_to(x - 10, 80); ctx.curve_to(x - 10 + sg * bow, 420, x - 10 + sg * bow, 520, x - 10, 860)
            ctx.line_to(x + 10, 860); ctx.curve_to(x + 10 + sg * bow, 520, x + 10 + sg * bow, 420, x + 10, 80)
            ctx.close_path(); ctx.set_source_rgb(*STEEL_D); ctx.fill()
        ctx.rectangle(735, 80, 450, 680); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        a = ease(seg(t, s.at("ضغط"), s.at("ضغط") + 0.8))
        for j in range(6):
            y = 260 + j * 90
            L = 60 + 20 * j
            arrow(ctx, (720 - 30 - L, y), (720 - 22, y), CYAN, 6, 18, a)
            arrow(ctx, (1200 + 30 + L, y), (1200 + 22, y), CYAN, 6, 18, a)
        ctx.restore()
        if i == 1:
            label(ctx, "ضغط الموية يزيد مع العمق", "Water pressure grows with depth", CX, 860, seg(tl, 0.3, 0.8))
        if s.at("وصارت") <= t < s.at("الثانية:") - 0.15:
            chip(ctx, "أصعب… وأغلى", CX, 860, seg(t, s.at("وصارت"), s.at("وصارت") + 0.3), RED)
        if i == 3:
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*NAVY, 0.75 * ease(seg(tl, 0, 0.4))); ctx.fill()
            headline(ctx, "الطريقة الثانية: الخوازيق", seg(tl, 0.1, 0.6), size=92, sub="Piles")
        return
    rock = lambda x: 880 + (0 if x < CX else 140)
    u = seg(tl, 0, dl)
    C = {4: (CX, 540, 1.0 + 0.04 * u), 5: (600, 760, 1.6), 6: (1320, 560, 1.15), 7: (1320, 700, 1.7),
         8: (CX, 330, 1.5), 9: (CX, 680, 1.35), 10: (CX, 600, 1.1)}[i]
    P = lambda x, y: cam_pt(*C, x, y)
    ctx.save(); cam(ctx, *C)
    water_section(ctx, -400, W + 400, 80, 520, t, amp=4, rays=True)
    seabed_layers(ctx, -400, W + 400, [(wavy(520, 8), SAND, "sand"), (wavy(620, 12, phase=2), MUD, "mud"),
                                       (wavy(760, 10, phase=3), SILT, "sand"), (rock, ROCK, "rock")], seed=34)
    if i in (4, 5, 6, 7):
        ya = lerp(-200, rock(600) - 560 + 40, ease_io(seg(t, s.at("أعمدة"), s.at("الصلبة،", end=True))))
        ctx.rectangle(600 - 34, ya, 68, 600); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        ctx.rectangle(600 - 34, ya, 20, 600); ctx.set_source_rgb(*shade(CONCRETE, 1.08)); ctx.fill()
        if i >= 6:
            yb = lerp(-300, 300, ease_io(seg(t, s.at("أو"), s.at("أو") + 1.4)))
            ctx.rectangle(1320 - 34, yb, 68, 640); ctx.set_source_rgb(*CONCRETE); ctx.fill()
            ctx.rectangle(1320 - 34, yb, 20, 640); ctx.set_source_rgb(*shade(CONCRETE, 1.08)); ctx.fill()
        if i == 7:
            a = ease(seg(tl, 0, 0.4))
            for j in range(5):
                y = 560 + j * 70
                arrow(ctx, (1320 - 90, y + 30), (1320 - 44, y - 10), AMBER, 5, 16, a)
                arrow(ctx, (1320 + 90, y + 30), (1320 + 44, y - 10), AMBER, 5, 16, a)
    elif i == 8:
        hits = tl * 2.2
        ph = hits % 1.0
        sink = min(260, int(hits) * 30 + 30 * ease_out(seg(ph, 0, 0.25)))
        top = 240 + sink
        ctx.rectangle(CX - 34, top, 68, 640); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        lift = (1 - ease_in(seg(ph, 0, 0.25))) if ph < 0.25 else ease_out(seg(ph, 0.25, 1))
        hy = top - 120 - 120 * lift
        ctx.rectangle(CX - 70, hy, 140, 110); ctx.set_source_rgb(*AMBER); ctx.fill()
        ctx.move_to(CX, hy); ctx.line_to(CX, -300); ctx.set_source_rgb(*RUBBER); ctx.set_line_width(5); ctx.stroke()
        if ph < 0.2:
            pulse_ring(ctx, (CX, top), ph / 0.2, r0=60, grow=120, col=WHITE, squash=0.35)
    else:
        hole = ease(seg(t, s.at("تنحفر"), s.at("أول،", end=True)))
        hb = 520 + 380 * hole
        ctx.rectangle(CX - 40, 520, 80, hb - 520); ctx.set_source_rgb(*shade(WATER_D, 0.9)); ctx.fill()
        if i == 9:
            ctx.rectangle(CX - 8, -300, 16, hb + 300 - 40); ctx.set_source_rgb(*STEEL); ctx.fill()
            for k in range(8):
                y = hb - 40 - k * 26
                off = 30 * math.sin(t * 12 + k)
                ctx.move_to(CX - off, y); ctx.line_to(CX + off, y - 14)
                ctx.set_source_rgb(*STEEL_D); ctx.set_line_width(6); ctx.stroke()
            for k in range(12):
                rnd = random.Random(k)
                ctx.arc(CX + rnd.uniform(-60, 60), 520 - ((t * 60 + k * 30) % 200), 6, 0, 2 * math.pi)
                ctx.set_source_rgba(*MUD, 0.7); ctx.fill()
        else:
            yp = lerp(-200, hb - 600, ease_io(seg(tl, 0, dl * 0.8)))
            ctx.rectangle(CX - 34, yp, 68, 600); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.restore()
    if i == 5:
        pulse_ring(ctx, P(600, rock(600) + 40), seg(tl % 1.4, 0, 1.4), r0=50, grow=60, squash=0.4)
        label(ctx, "يرتكز على الصخر", "End-bearing pile", 1350, 260, seg(tl, 0.4, 0.9), target=P(600, rock(600) + 20))
    if i == 7:
        label(ctx, "يتمسّك بالاحتكاك", "Friction pile", 560, 260, seg(tl, 0.2, 0.6), target=P(1300, 700))
    if i == 8:
        label(ctx, "يندق بمطرقة", "Driven pile", 1450, 200, seg(tl, 0.2, 0.6))
    if i == 9:
        label(ctx, "نحفر حفرة أول", "Bored hole", 1450, 200, seg(tl, 0.2, 0.6))
    if i == 10:
        label(ctx, "ونزّل الخازوق فيها", "Pile set in the hole", 1450, 200, seg(tl, 0.2, 0.6))


# ================================================================ cylinder_scale
PX_PER_M = 97                                    # person 1.75 m = 170 px


@shot("cylinder_scale", bg="dusk")
def cylinder_scale(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["أغلب", "مصبوبة", "قطرها", "وطول", "ووزنها", "تقريباً"])
    if i == 0:
        ctx.save(); punch(ctx, tl, dl, 0.06); causeway_scene(ctx, t, t * 40); ctx.restore()
        place_tag(ctx, "جسر الملك فهد", "وش سوّوا فيه؟", seg(tl, 0.3, 0.8))
        return
    if i == 1:                                     # x-ray: the cylinders under a pier
        background(ctx, "underwater")
        ctx.save(); cam(ctx, CX, 560, 1.1 + 0.05 * tl / dl)
        water_section(ctx, -400, W + 400, 120, 520, t)
        section_bed(ctx, sand=520, mud=600, silt=720)
        deck_on_pier(ctx, CX, 40, 530, 980, w=90)
        ctx.restore()
        a = ease(seg(tl, 0.2, 0.7))
        for dx in (-50, 50):
            ring(ctx, (CX + dx * 1.1, 800), 70, AMBER, a, 5, squash=2.2)
        label(ctx, "أسطوانات خرسانية", "Concrete cylinder piles", 1450, 760, seg(tl, 0.3, 0.8), target=(CX + 60, 820))
        return
    background(ctx, "studio")
    if i == 2:                                     # precast yard on land
        iso = Iso.centred(0, 0, 0, 0.75 + 0.03 * tl / dl)
        box(ctx, iso, -700, -500, -20, 1400, 1000, 20, SAND)
        for k in range(4):
            tube(ctx, iso, (-500, -300 + k * 200, 60), (500, -300 + k * 200, 60), 60, CONCRETE)
        rod(ctx, iso, (-600, -450), (-600, 450), 0, 30, 260, AMBER)          # gantry legs/beam (simplified)
        rod(ctx, iso, (600, -450), (600, 450), 0, 30, 260, AMBER)
        chip(ctx, "مصبوبة على اليابسة", CX, 110, seg(tl, 0.1, 0.4))
        mark(ctx, 1640, 160, True, seg(tl, 0.4, 0.8))
        return
    if i == 3:                                     # end-on: 3.5 m diameter next to a person
        r = 3.5 * PX_PER_M / 2
        cx_, cy_ = CX - 120, 640
        ctx.arc(cx_, cy_, r, 0, 2 * math.pi); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        ctx.arc(cx_, cy_, r * 0.72, 0, 2 * math.pi); ctx.set_source_rgb(*shade(CONCRETE, 0.8)); ctx.fill()
        ctx.rectangle(0, cy_ + r, W, 6); ctx.set_source_rgba(*WHITE, 0.25); ctx.fill()
        person(ctx, cx_ + r + 120, cy_ + r, 170, AMBER)
        dim_line(ctx, (cx_ - r, cy_ - r - 40), (cx_ + r, cy_ - r - 40), "٣٫٥ م", seg(tl, 0.2, 0.8))
        dim_line(ctx, (cx_ + r + 200, cy_ + r), (cx_ + r + 200, cy_ + r - 170), "١٫٧٥ م", seg(tl, 0.6, 1.1), col=WHITE, size=26)
        return
    if i == 4:                                     # side view: 38 m long
        pm = 40
        L = 38 * pm
        x0 = CX - L / 2
        grow = ease_out(seg(tl, 0, 1.2))
        rrect(ctx, x0, 560, L * grow, 3.5 * pm, 12); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        ctx.rectangle(x0, 560, L * grow, 22); ctx.set_source_rgb(*shade(CONCRETE, 1.1)); ctx.fill()
        person(ctx, x0 + L + 40, 560 + 3.5 * pm, 1.75 * pm, AMBER)
        dim_line(ctx, (x0, 500), (x0 + L, 500), "٣٨ م", seg(tl, 0.8, 1.4))
        chip(ctx, "تقريباً طول عمارة ١٢ دور", CX, 820, seg(tl, 1.4, 1.8), WHITE)
        return
    if i == 5:
        iso = Iso.centred(0, 0, 0, 0.55 + 0.05 * tl / dl)
        shadow(ctx, *iso.p(0, 0, -60), 760, 160, 0.5)
        tube(ctx, iso, (-760, 120, 0), (760, -120, 0), 170, CONCRETE)
        for j in range(5):
            x = 560 + j * 200
            arrow(ctx, (x, 560), (x, 700), ORANGE, 8, 24, ease(seg(tl, 0.2 + 0.08 * j, 0.5 + 0.08 * j)))
        fact_card(ctx, "٣١٣ طن", "وزن الأسطوانة الواحدة (حدّها الأعلى)", CX, 250, seg(tl, 0, 0.5))
        return
    # ~200 cars
    def one(c, x, y):
        car(c, x, y, 0.42, CAR_COLS[int(x * 7 + y) % len(CAR_COLS)])
    icon_grid(ctx, 200, 230, 330, 20, 74, lambda c, x, y: one(c, x, y), ease(seg(tl, 0, dl * 0.7)))
    ctx.save(); ctx.translate(0, 0)
    ctx.restore()
    fact_card(ctx, "≈ ٢٠٠ سيارة", "نفس وزن أسطوانة وحدة", CX, 150, seg(tl, 0.3, 0.7), size=90)


# ================================================================ barge_lowering
@shot("barge_lowering", bg="sky")
def barge_lowering(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["ونزّلوا", "وأغلب", "والمسافة"])
    surf, bed = 360, 640
    BX, BS, BOOM = CX - 330, 0.9, 55
    tip_x = BX + (-20 + 520 * math.cos(math.radians(BOOM))) * BS        # where the hook hangs
    tip_y = surf + (-150 - 520 * math.sin(math.radians(BOOM))) * BS
    if i in (0, 1):
        ctx.save(); punch(ctx, tl, dl, 0.05)
        ctx.rectangle(-100, -100, W + 200, surf + 100); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        water_section(ctx, -100, W + 100, surf, 760, t, amp=4)
        section_bed(ctx, -100, W + 100, sand=bed, mud=720, silt=820, rock=lambda x: 930)
        hole = ease(seg(t, 0.3, s.at("ونزّلوا")))
        ctx.rectangle(tip_x - 40, bed, 80, 300 * hole); ctx.set_source_rgb(*WATER_D); ctx.fill()
        if i == 0:                                 # drilling from a work barge
            ctx.rectangle(tip_x - 260, surf - 60, 520, 70); ctx.set_source_rgb(*STEEL_D); ctx.fill()
            ctx.rectangle(tip_x - 20, surf - 300, 40, 240); ctx.set_source_rgb(*AMBER); ctx.fill()
            ctx.rectangle(tip_x - 8, surf - 60, 16, bed - surf + 60 + 300 * hole); ctx.set_source_rgb(*STEEL); ctx.fill()
            ctx.restore()
            chip(ctx, "حفر في قاع البحر", CX, 110, seg(tl, 0.1, 0.4))
            return
        ctx.restore(); ctx.save(); cam(ctx, tip_x - 60, 520, 1.3)
        ctx.rectangle(-100, -300, W + 200, surf + 300); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        water_section(ctx, -100, W + 100, surf, 760, t, amp=4)
        section_bed(ctx, -100, W + 100, sand=bed, mud=720, silt=820, rock=lambda x: 930)
        ctx.rectangle(tip_x - 40, bed, 80, 300); ctx.set_source_rgb(*WATER_D); ctx.fill()
        yb = lerp(tip_y + 60, bed - 20, ease_io(seg(tl, 0, dl * 0.85)))       # cylinder top
        drop = (yb - tip_y) / BS - 10
        crane_barge(ctx, BX, surf, BS, boom=BOOM, hook_drop=max(10, drop), t=t)
        rrect(ctx, tip_x - 34, yb, 68, 320, 6); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        ctx.rectangle(tip_x - 34, yb, 18, 320); ctx.set_source_rgb(*shade(CONCRETE, 1.08)); ctx.fill()
        ctx.restore()
        chip(ctx, "ونزّلوا الأسطوانة في الحفرة", CX, 110, seg(tl, 0.1, 0.4))
        return
    background(ctx, "underwater")
    if i == 2:
        ctx.save(); cam(ctx, CX, 560, 1.4)
        water_section(ctx, -400, W + 400, 160, 600, t)
        section_bed(ctx, -400, W + 400, sand=600, mud=680, silt=800)
        deck_on_pier(ctx, CX, 60, 610, 980, w=90)
        ctx.restore()
        chip(ctx, "عمود واحد… على أسطوانتين", CX, 110, seg(tl, 0.1, 0.4))
        for dx in (-70, 70):
            ring(ctx, (CX + dx, 900), 50, AMBER, ease(seg(tl, 0.2, 0.6)), 5, squash=1.8)
    else:
        ctx.save(); punch(ctx, tl, dl, 0.04)
        water_section(ctx, -400, W + 400, 300, 640, t)
        section_bed(ctx, -400, W + 400, sand=640, mud=720, silt=820)
        for px in (CX - 420, CX + 420):
            deck_on_pier(ctx, px, 230, 650, 1000, w=60)
        deck_slab(ctx, 190)
        ctx.restore()
        dim_line(ctx, (CX - 420, 140), (CX + 420, 140), "~٥٠ م", seg(tl, 0.1, 0.7))


# ================================================================ piers_profile
PIERS = [-860, -560, -260, 60, 380, 700, 1000]


@shot("piers_profile", bg="underwater")
def piers_profile(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["طول", "تربة", "فطولها", "على", "يعني", "تحته،", "كل"])
    rock = lambda x: 870 + 120 * math.sin(x * 0.0042 + 0.6) + 50 * math.sin(x * 0.013)
    u = ease_io(seg(tl, 0, dl))
    C = [(CX + 70, 560, 0.8),                          # 0 wide
         (CX + 200, 740, 1.3),                        # 1 pile lengths (close)
         (CX - 350, 780, 1.6),                        # 2 the layers differ
         (CX + 70 - 300 * u, 600, 0.95),              # 3 pan along the piers
         (CX + 70, 620, 0.85),                        # 4 rock line
         (CX + 70 - 200 * u, 250, 1.05) if tl < dl * 0.5 else (CX - 300, 200, 1.6),   # 5 above water only
         (CX + 70, 560, 0.8),                         # 6 reveal below
         (CX - 600 + 1200 * u, 820, 1.3)][i]          # 7 track along the pile tips
    P = lambda x, y: cam_pt(*C, x, y)
    ctx.save(); cam(ctx, *C)
    ctx.rectangle(-900, -600, W + 1800, 260 + 600); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -900, W + 900, 260, 620, t)
    seabed_layers(ctx, -900, W + 900, [(wavy(600, 8), SAND, "sand"), (wavy(690, 20, phase=2), MUD, "mud"),
                                       (wavy(800, 30, freq=0.004, phase=5), SILT, "sand"), (rock, ROCK, "rock")], seed=41)
    for px in PIERS:
        deck_on_pier(ctx, CX + px, 160, 610, rock(CX + px) + 30, w=56)
    deck_slab(ctx, 120, -900, W + 900)
    for j in range(5):
        car(ctx, -400 + j * 520 + (t * 70) % 520, 120, 0.7, CAR_COLS[j % 6])
    if i == 4:
        n = 60
        ctx.move_to(-900, rock(-900))
        for k in range(1, n + 1):
            x = -900 + (W + 1800) * k / n
            ctx.line_to(x, rock(x))
        ctx.set_source_rgba(*AMBER, ease(seg(tl, 0, 0.5))); ctx.set_line_width(9); ctx.stroke()
    if i == 5:
        g = cairo.LinearGradient(0, 300, 0, 620)
        g.add_color_stop_rgba(0, *WATER_D, 0.0); g.add_color_stop_rgba(0.35, *WATER_D, 0.97); g.add_color_stop_rgba(1, *WATER_D, 1)
        ctx.rectangle(-900, 300, W + 1800, 1600); ctx.set_source(g); ctx.fill()
    ctx.restore()
    if i in (1, 3):
        for k, px in enumerate(PIERS):
            x = CX + px
            dim_line(ctx, P(x + 50, 610), P(x + 50, rock(x) + 30), None, seg(tl, 0.1 + 0.12 * k, 0.5 + 0.12 * k))
        chip(ctx, "كل خازوق له طول مختلف", CX, 90, seg(tl, 0.1, 0.4))
    if i == 2:
        label(ctx, "تربة القاع تختلف", "Ground changes from place to place", CX, 140, seg(tl, 0.1, 0.5))
    if i == 4:
        label(ctx, "حسب الأرض اللي تحته", "Pile length follows the rock", CX, 120, seg(tl, 0.2, 0.6))
    if i == 5:
        chip(ctx, "فوق الموية: كلها نفس الشي", CX, 920, seg(tl, 0.1, 0.4), WHITE)
    if i == 6:
        headline(ctx, "تحته… كل عمود له قصة", seg(tl, 0.1, 0.5), y=180, size=80)
    if i == 7:
        for k, px in enumerate(PIERS):
            x = CX + px
            ring(ctx, P(x, rock(x) + 30), 56, AMBER, ease(seg(tl, 0.12 * k, 0.12 * k + 0.3)), 5)


# ================================================================ sound
@shot_sfx("load_path")
def _sfx_load(tr, s):
    tr.underwater(s.start, s.end, 0.04)
    for w in ("أحياناً", "فالمهندس", "الخرسانة،", "والسيارات،", "والشاحنات", "فوق", "«الأساسات»."):
        tr.swish(s.start + s.at(w) - 0.25, 0.3, 0.05)
    tr.thud(s.start + s.at("الخرسانة،") + 0.1, 0.18, 70)
    tr.rise(s.start + s.at("فوق") - 0.2, s.start + s.at("الصلبة") + 0.4, 0.05)


@shot_sfx("cofferdam")
def _sfx_coffer(tr, s):
    tr.sea(s.start, s.end, 0.05)
    for k in range(7):
        tr.clack(s.start + s.at("ألواح") + k * 0.18, 0.14)
    tr.water(s.start + s.at("تشفط"), s.start + s.at("تشفط") + 2.2, 0.08)
    tr.hum(s.start + s.at("تشفط"), s.start + s.at("فجأة"), 0.04, 70)


@shot_sfx("piles_driven_drilled")
def _sfx_piles(tr, s):
    tr.underwater(s.start, s.end, 0.04)
    t0 = s.start + s.at("تندق")
    k = 0.0
    while t0 + k < s.start + s.at("تنحفر"):
        tr.clack(t0 + k, 0.3); tr.thud(t0 + k, 0.2, 60); k += 1 / 2.2
    tr.hum(s.start + s.at("تنحفر"), s.start + s.at("وبعدين"), 0.06, 55, 0.5)
    for w in ("ضغط", "الثانية:", "أعمدة", "أو"):
        tr.swish(s.start + s.at(w) - 0.25, 0.3, 0.05)


@shot_sfx("cylinder_scale")
def _sfx_cyl(tr, s):
    for w in ("أغلب", "مصبوبة", "قطرها", "وطول", "ووزنها", "تقريباً"):
        tr.swish(s.start + s.at(w) - 0.25, 0.3, 0.05)
    tr.thud(s.start + s.at("ووزنها") + 0.2, 0.3, 50)
    for k in range(10):
        tr.pop(s.start + s.at("تقريباً") + k * 0.12, 0.05)


@shot_sfx("barge_lowering")
def _sfx_barge(tr, s):
    tr.sea(s.start, s.end, 0.05)
    tr.hum(s.start, s.start + s.at("ونزّلوا"), 0.05, 60, 0.5)
    tr.slide(s.start + s.at("ونزّلوا"), s.start + s.at("وأغلب"), 0.04)


@shot_sfx("piers_profile")
def _sfx_profile(tr, s):
    tr.underwater(s.start, s.end, 0.04)
    for w in ("طول", "تربة", "على", "يعني", "تحته،", "كل"):
        tr.swish(s.start + s.at(w) - 0.25, 0.3, 0.05)
