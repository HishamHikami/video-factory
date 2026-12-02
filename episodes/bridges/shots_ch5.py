"""Chapter 5 — الأعداء الثلاثة: الريح، الملح، والسفن. Disasters are shown abstractly: no vehicles or people falling."""
from ep_shots import *
from shots_ch4 import elev_bg, stayed_bridge, suspension, CS_TA, CS_TB, S_AL, S_TA, S_TB, S_AR, S_TOP, S_DECK, ELEV_SURF  # noqa: F401


# ---------------------------------------------------------------- twisting deck (elevation)
def deck_twist(v, t, amp):
    """Twist angle at main-span position v (0..1): antisymmetric mode, node at midspan (as filmed in 1940)."""
    return amp * math.sin(2 * math.pi * v) * math.sin(t * 3.0) if 0 <= v <= 1 else 0.0


def tacoma_elev(ctx, t, amp, waves=0.0, broken=0.0):
    """Side elevation of a slender suspension bridge whose deck is drawn as a ribbon: when it twists,
    one edge rises while the other drops, so the top (light) or underside (dark) shows."""
    elev_bg(ctx, t)
    suspension(ctx, 1.0, hangers=0, deck_k=0, cable_w=6)
    n = 120
    pts = []
    for j in range(n + 1):
        x = S_AL + (S_AR - S_AL) * j / n
        v = (x - S_TA) / (S_TB - S_TA)
        th = deck_twist(v, t, amp)
        dz = waves * 26 * math.sin(3 * math.pi * v - t * 2.5) * (math.sin(math.pi * v) if 0 <= v <= 1 else 0)
        drop = 0.0
        if broken > 0 and 0.22 < v < 0.78:
            drop = 520 * ease_in(broken)
        yc = S_DECK + dz + drop
        pts.append((x, yc + 7 + 60 * math.sin(th), yc - 7 - 60 * math.sin(th), th, drop))
    ctx.set_source_rgb(*WHITE); ctx.set_line_width(2.5)     # hangers follow the deck
    for k in range(1, 17):
        v = k / 17
        x = S_TA + (S_TB - S_TA) * v
        j = int(round((x - S_AL) / (S_AR - S_AL) * n))
        if pts[j][4] > 0:
            continue
        yc = S_TOP + (S_DECK - 40 - S_TOP) * 4 * v * (1 - v)
        ctx.move_to(x, yc); ctx.line_to(x, (pts[j][1] + pts[j][2]) / 2)
    ctx.stroke()
    for j in range(n):
        x0, n0, f0, th, dr = pts[j]
        x1, n1, f1, _, _ = pts[j + 1]
        top = math.sin(th) >= 0
        ctx.move_to(x0, n0); ctx.line_to(x1, n1); ctx.line_to(x1, f1); ctx.line_to(x0, f0); ctx.close_path()
        col = shade(CONCRETE, 1.05) if top else shade(CONCRETE, 0.55)
        ctx.set_source_rgba(*col, 1 - 0.85 * (dr > 0) * broken); ctx.fill()
    for edge, col in ((1, AMBER), (2, CYAN)):              # the two deck edges, coloured so the twist reads
        ctx.move_to(pts[0][0], pts[0][edge])
        for q in pts[1:]:
            if q[4] > 0:
                ctx.move_to(q[0], q[edge]); continue
            ctx.line_to(q[0], q[edge])
        ctx.set_source_rgb(*col); ctx.set_line_width(4); ctx.stroke()
    if broken > 0:
        pulse_ring(ctx, (CX, ELEV_SURF + 10), seg(broken, 0.6, 1.0), r0=80, grow=300, col=FOAM, squash=0.25)


def twist_inset(ctx, cx, cy, r, t, amp):
    def draw(c, x, y, rr):
        c.set_source_rgb(*NAVY); c.paint()
        th = amp * math.sin(t * 3.0)
        c.save(); c.translate(x, y); c.rotate(-th)
        c.rectangle(-rr * 0.7, -10, rr * 1.4, 20); c.set_source_rgb(*CONCRETE); c.fill()
        c.arc(-rr * 0.7, 0, 9, 0, 2 * math.pi); c.set_source_rgb(*AMBER); c.fill()
        c.arc(rr * 0.7, 0, 9, 0, 2 * math.pi); c.set_source_rgb(*CYAN); c.fill()
        c.restore()
        curved_arrow(c, (x, y), rr * 0.55, -2.4, -0.8, ORANGE, 6, 20, 1.0, squash=1.0)
    inset(ctx, cx, cy, r, draw)
    chip(ctx, "مقطع الجسر", cx, cy + r + 34, 1.0, WHITE, size=28)


# ================================================================ tacoma_twist
@shot("tacoma_twist", bg="sky")
def tacoma_twist(ctx, t, d, s):
    cues = ["بس", "لأن", "الريح،", "والملح،", "والسفن.", "سنة", "في", "افتتحوا", "«تاكوما", "من", "لاحظوا", "لدرجة",
            "وبعد", "يوم", "حوالي#1", "بدأ", "جنب", "والالتواء", "لين"]
    i, tl, dl = cut_at(t, s, cues)
    if i in (0, 1):
        ctx.save(); cam(ctx, CX, 420, [0.85, 1.3][i]); elev_bg(ctx, t); suspension(ctx, 1.0); ctx.restore()
        if i == 1:
            chip(ctx, "بس الشغل ما خلص", CX, 140, seg(tl, 0.1, 0.4))
        return
    if 2 <= i <= 5:                                # three enemies
        background(ctx, "dark")
        headline(ctx, "٣ أعداء ما يناموا", 1.0 if i > 2 else seg(tl, 0.1, 0.5), y=270, size=80)
        for k, (nm, col) in enumerate((("الريح", CYAN), ("الملح", WHITE), ("السفن", ORANGE))):
            if i - 3 >= k:
                a = ease(seg(tl, 0, 0.4)) if i - 3 == k else 1.0
                x = 440 + k * 520
                rrect(ctx, x - 210, 380, 420, 420, 24); ctx.set_source_rgba(*mix(PANEL, col, 0.3), a); ctx.fill()
                if k == 0:
                    for j in range(4):
                        ctx.move_to(x - 140, 470 + j * 50); ctx.curve_to(x - 40, 440 + j * 50, x + 40, 500 + j * 50, x + 140, 470 + j * 50)
                    ctx.set_source_rgba(*col, a); ctx.set_line_width(8); ctx.stroke()
                elif k == 1:
                    rnd = random.Random(2)
                    for j in range(18):
                        ctx.rectangle(x - 120 + rnd.random() * 220, 450 + rnd.random() * 180, 26, 26)
                    ctx.set_source_rgba(*col, a); ctx.fill()
                else:
                    ctx.save(); ctx.translate(x, 600); ctx.scale(0.55, 0.55); ship(ctx, 0, 0, t=t); ctx.restore()
                draw_text(ctx, nm, x, 740, 56, col, 800, "c", a)
        return
    if i == 6:
        background(ctx, "dark"); fact_card(ctx, "١٩٤٠", "سنة", CX, 500, seg(tl, 0, 0.4), size=150); return
    if i == 7:
        map_beat(ctx, (-130.0, 24.0, -65.0, 50.0), (-124.0, 46.0, -121.0, 48.6), seg(tl, 0, dl), pin=(-122.55, 47.27),
                 pin_k=seg(tl, 0.4, 0.9), hl={"USA": LAND})
        place_tag(ctx, "ولاية واشنطن", "أمريكا", seg(tl, 0.2, 0.6))
        return
    if i in (8, 9):
        ctx.save(); cam(ctx, CX, 420, 0.85 if i == 8 else 1.1); elev_bg(ctx, t); suspension(ctx, 1.0, cable_w=6); ctx.restore()
        if i == 9:
            label(ctx, "«تاكوما ناروز»", "Tacoma Narrows Bridge", CX, 160, seg(tl, 0.1, 0.5), size=56)
        return
    waves = 1.0 if 10 <= i <= 15 else 0.0
    amp = 0.55 * ease(seg(t, s.at("بدأ"), s.at("يلتوي.", end=True)))
    amp = lerp(amp, 1.0, ease(seg(t, s.at("والالتواء"), s.at("ويكبر…", end=True))))
    broken = ease(seg(t, s.at("انقطع"), s.at("الموية.", end=True) + 0.4))
    C = {10: (CX, 480, 0.9), 11: (CX, 500, 1.15), 12: (CX - 150, 520, 1.4), 13: (CX, 480, 0.9),
         14: (CX + 200, 560, 1.35), 15: (CX + 100, 500, 1.1), 16: (CX, 540, 1.0), 17: (CX - 220, 560, 1.45),
         18: (CX, 520, 1.05), 19: (CX, 560, 0.95)}[i]
    ctx.save(); cam(ctx, *C); tacoma_elev(ctx, t, amp, waves, broken); ctx.restore()
    if i in (17, 18):
        twist_inset(ctx, 1640, 250, 150, t, amp)
    if i == 12:
        label(ctx, "«جيرتي الراقصة»", "\"Galloping Gertie\"", CX, 160, seg(tl, 0.1, 0.5), size=56)
    if i == 13:
        chip(ctx, "بعد ٤ شهور تقريباً", CX, 140, seg(tl, 0.1, 0.4))
    if i in (14, 15):
        for j in range(6):
            y = 300 + j * 70
            x = (t * 500 + j * 230) % (W + 400) - 200
            ctx.move_to(x, y); ctx.line_to(x + 160, y); ctx.set_source_rgba(*CYAN, 0.8); ctx.set_line_width(5); ctx.stroke()
        if i == 14:
            chip(ctx, "ريح مو قوية", CX, 140, seg(tl, 0.1, 0.4), CYAN)
        else:
            fact_card(ctx, "~٦٤ كم/ساعة", "سرعة الريح", CX, 200, seg(tl, 0, 0.4), size=96)
    if i == 17:
        chip(ctx, "جنب يطلع… وجنب ينزل", CX, 140, seg(tl, 0.1, 0.4), ORANGE)
    if i == 18:
        chip(ctx, "والالتواء يكبر", CX, 140, seg(tl, 0.1, 0.4), ORANGE)


# ================================================================ flutter_loop
def plate_section(ctx, x, y, w, ang, col=CONCRETE, h=18):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -w / 2, -h / 2, w, h, 4); ctx.set_source_rgb(*col); ctx.fill()
    ctx.restore()


def airflow(ctx, cx, cy, ang, t, n=7, sep=0.0, lw=6):
    for j in range(n):
        y0 = cy - 210 + j * 70
        ctx.move_to(cx - 760, y0)
        for k in range(1, 61):
            x = cx - 760 + k * 25
            dy = (y0 - cy)
            near = math.exp(-((x - cx) / 260) ** 2)
            bend = -math.copysign(1, dy or 1) * 50 * near * (1 - abs(dy) / 260 if abs(dy) < 260 else 0) + ang * 140 * near
            wob = sep * 30 * math.sin(x * 0.03 - t * 8) * (x > cx)
            ctx.line_to(x, y0 + bend + wob)
        ctx.set_source_rgba(*CYAN, 0.85); ctx.set_line_width(lw); ctx.stroke()


@shot("flutter_loop", bg="studio")
def flutter_loop(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["إن", "مثل", "بس", "اللي", "الجسر", "والريح", "والالتواء", "فتدفّه", "يعني", "مثل#1"])
    if i == 0:                                     # what the textbooks say
        background(ctx, "dark")
        rrect(ctx, CX - 330, 250, 660, 520, 18); ctx.set_source_rgb(*shade(CREAM, 0.95)); ctx.fill()
        ctx.rectangle(CX - 8, 250, 16, 520); ctx.set_source_rgb(*shade(CREAM, 0.75)); ctx.fill()
        for k in range(7):
            for sx in (-1, 1):
                ctx.rectangle(CX + sx * 170 - 120, 320 + k * 56, 240 - (k % 3) * 40, 14)
                ctx.set_source_rgb(*MUTED); ctx.fill()
        label(ctx, "«الرنين»؟", "Resonance?", CX, 160, seg(tl, 0.1, 0.5), size=56)
        return
    if i in (1, 3):                                # resonance: same push rhythm -> growing wave
        background(ctx, "studio")
        rrect(ctx, 200, 280, 1520, 520, 30); ctx.set_source_rgb(*PANEL); ctx.fill()
        ctx.move_to(260, 540)
        for k in range(1, 141):
            x = 260 + k * 10
            ctx.line_to(x, 540 - 220 * math.sin(k * 0.21 - t * 4) * min(1.0, k / 140))
        ctx.set_source_rgb(*AMBER); ctx.set_line_width(14); ctx.stroke()
        label(ctx, "«الرنين»", "Resonance", CX, 160, 1.0, size=56)
        if i == 3:
            ctx.set_source_rgba(*NAVY, 0.6); ctx.rectangle(0, 0, W, H); ctx.fill()
            mark(ctx, CX, 540, False, seg(tl, 0.1, 0.5), r=150)
            chip(ctx, "تفسير مو دقيق", CX, 820, seg(tl, 0.2, 0.5), RED, size=48)
        return
    if i == 2:                                     # pushing a swing at the right moment
        background(ctx, "sky")
        ctx.rectangle(0, 900, W, 180); ctx.set_source_rgb(*SAND); ctx.fill()
        ctx.move_to(CX - 420, 900); ctx.line_to(CX, 120); ctx.line_to(CX + 420, 900)
        ctx.set_source_rgb(*STEEL_D); ctx.set_line_width(26); ctx.stroke()
        ang = 0.6 * math.sin(t * 2.6)
        px, py = CX, 130
        sx, sy = px + 560 * math.sin(ang), py + 560 * math.cos(ang)
        ctx.move_to(px, py); ctx.line_to(sx, sy); ctx.set_source_rgb(*INK); ctx.set_line_width(10); ctx.stroke()
        rrect(ctx, sx - 110, sy, 220, 34, 8); ctx.set_source_rgb(*ORANGE); ctx.fill()
        if math.cos(t * 2.6) > 0.7:
            arrow(ctx, (sx - 330, sy), (sx - 140, sy), RED, 18, 46, 1.0)
        chip(ctx, "دفّة بنفس الإيقاع = مرجحة أكبر", CX, 980, seg(tl, 0.1, 0.4), size=40)
        return
    if i == 4:                                     # what really happened: flutter
        ctx.save(); cam(ctx, CX, 520, 1.0); tacoma_elev(ctx, t, 0.8); ctx.restore()
        headline(ctx, "«الرفرفة»", seg(tl, 0.1, 0.5), y=200, size=120, sub="Aeroelastic flutter", accent=CYAN)
        return
    if i == 5:                                     # slender & flat vs deep & stiff
        background(ctx, "studio")
        plate_section(ctx, 560, 500, 640, 0.0, h=34)
        rrect(ctx, 1040, 380, 660, 240, 10); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        rrect(ctx, 1090, 420, 560, 160, 8); ctx.set_source_rgb(*NAVY); ctx.fill()
        draw_text(ctx, "تاكوما: نحيف ومسطّح", 560, 700, 52, ORANGE, 800, "c", ease(seg(tl, 0, 0.4)))
        draw_text(ctx, "جسر حديث: أعمق وأقسى", 1370, 700, 44, MUTED, 700, "c", ease(seg(tl, 0.4, 0.8)))
        chip(ctx, "مقطع الجسر", CX, 160, 1.0, WHITE)
        return
    if i in (6, 7, 8):                             # airflow twists the deck; the twist changes the flow
        a0 = {6: 0.10, 7: 0.22, 8: 0.38}[i] * math.sin(t * 3.0)
        background(ctx, "dark" if i == 7 else "studio")
        C = {6: (CX, 540, 1.0), 7: (CX + 200, 540, 1.7), 8: (CX, 560, 1.15)}[i]
        ctx.save(); cam(ctx, *C)
        airflow(ctx, CX, 540, a0, t, sep=0.0 if i == 6 else 1.0, lw=6 if i != 7 else 4)
        plate_section(ctx, CX, 540, 560, a0, h=34)
        if i == 8:
            curved_arrow(ctx, (CX, 540), 330, -2.6, -0.6, ORANGE, 14, 40, 1.0, squash=1.0)
        ctx.restore()
        if i == 6:
            label(ctx, "الريح تدفّه يلتوي", "Wind twists the deck", 1460, 160, seg(tl, 0.1, 0.5))
        if i == 7:
            label(ctx, "الالتواء يغيّر مرور الريح", "…which changes the airflow", 1400, 160, seg(tl, 0.1, 0.5))
        if i == 8:
            chip(ctx, "فتدفّه أكثر", CX, 880, seg(tl, 0.1, 0.4), ORANGE, size=48)
        return
    if i == 9:                                     # the feedback loop
        background(ctx, "dark")
        cx_, cy_, r = CX, 500, 300
        curved_arrow(ctx, (cx_, cy_), r, math.pi * 1.2, math.pi * 1.8, AMBER, 16, 46, 1.0, squash=0.8,
                     progress=ease(seg(tl, 0.1, 0.8)))
        curved_arrow(ctx, (cx_, cy_), r, math.pi * 0.2, math.pi * 0.8, AMBER, 16, 46, 1.0, squash=0.8,
                     progress=ease(seg(tl, 0.5, 1.2)))
        for k, (nm, col) in enumerate((("ريح", CYAN), ("التواء", ORANGE))):
            x = cx_ + r * (1 if k == 0 else -1)
            rrect(ctx, x - 190, cy_ - 80, 380, 160, 24); ctx.set_source_rgb(*col); ctx.fill()
            draw_text(ctx, nm, x, cy_, 68, NAVY, 800)
        headline(ctx, "يغذّي اهتزازه بنفسه", seg(tl, 0.8, 1.2), y=860, size=64)
        return
    background(ctx, "sky")                         # a flag fluttering in the wind
    ctx.move_to(520, 330)
    for k in range(1, 46):
        x = 520 + k * 22
        ctx.line_to(x, 330 + 80 * math.sin(k * 0.3 - t * 9) * (k / 45))
    for k in range(45, -1, -1):
        x = 520 + k * 22
        ctx.line_to(x, 560 + 80 * math.sin(k * 0.3 - t * 9) * (k / 45))
    ctx.close_path(); ctx.set_source_rgb(*ORANGE); ctx.fill()
    ctx.rectangle(500, 300, 24, 640); ctx.set_source_rgb(*STEEL_D); ctx.fill()
    chip(ctx, "مثل ورقة ترفرف في الريح", CX, 860, seg(tl, 0.1, 0.4), size=44)


# ================================================================ wind_tunnel
@shot("wind_tunnel", bg="studio")
def wind_tunnel(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["الجسور", "نفق"])
    background(ctx, "studio")
    ctx.save(); cam(ctx, CX, 540, [0.9, 1.0, 1.35][i])
    rrect(ctx, 200, 260, 1520, 560, 40); ctx.set_source_rgba(*PANEL, 1.0); ctx.fill()
    rrect(ctx, 200, 260, 1520, 560, 40); ctx.set_source_rgb(*STEEL); ctx.set_line_width(10); ctx.stroke()
    for k in range(5):                             # fan
        a = t * 12 + k * 2 * math.pi / 5
        ctx.move_to(300, 540); ctx.line_to(300 + 90 * math.cos(a), 540 + 90 * math.sin(a))
    ctx.set_source_rgb(*MUTED); ctx.set_line_width(18); ctx.stroke()
    if i >= 1:
        airflow(ctx, CX, 540, 0.05 * math.sin(t * 2), t, n=6)
    plate_section(ctx, CX, 540, 420, 0.05 * math.sin(t * 2))
    ctx.restore()
    if i == 0:
        chip(ctx, "ومن يومها…", CX, 140, seg(tl, 0.1, 0.4))
    if i >= 1:
        label(ctx, "نفق رياح", "Wind-tunnel test of a model", 1460, 140, seg(tl, 0.1, 0.5))


# ================================================================ chloride_rebar
def concrete_block(ctx, x0, y0, w, h, t, cl=0.0, rust=0.0, sea=True, dense=False, seed=3, block_at=None):
    """Side section of concrete with two rebars; sea on the left. cl 0..1 = how far chloride has crept in."""
    if sea:
        ctx.rectangle(x0 - 260, y0, 260, h); ctx.set_source_rgb(*WATER); ctx.fill()
    ctx.rectangle(x0, y0, w, h); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    rnd = random.Random(seed)
    for _ in range(160 if dense else 70):          # aggregate speckle
        ctx.arc(x0 + rnd.random() * w, y0 + rnd.random() * h, rnd.uniform(3, 9 if not dense else 6), 0, 2 * math.pi)
        ctx.set_source_rgb(*shade(CONCRETE, rnd.uniform(0.82, 0.95))); ctx.fill()
    rebar_x = x0 + w * 0.42
    col = mix(STEEL, (0.62, 0.30, 0.13), clamp(rust))
    for ry in (y0 + h * 0.3, y0 + h * 0.7):
        rr = 26 * (1 + 0.6 * clamp(rust - 0.5) * 2) if rust > 0.5 else 26
        ctx.arc(rebar_x, ry, rr, 0, 2 * math.pi); ctx.set_source_rgb(*col); ctx.fill()
    rnd = random.Random(seed + 1)
    reach = (block_at if block_at is not None else 1.0)
    for _ in range(90):
        depth = clamp(cl * 1.25 - rnd.random() * 0.45) * reach
        px = x0 - 200 + rnd.random() * 180 if depth <= 0 else x0 + depth * (rebar_x - x0 + 10)
        py = y0 + rnd.random() * h
        ctx.rectangle(px - 5, py - 5, 10, 10); ctx.set_source_rgb(*WHITE); ctx.fill()
    return rebar_x


@shot("chloride_rebar", bg="studio")
def chloride_rebar(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["وهذا", "الخرسانة", "وهو", "بس", "والكلوريد", "لين", "ويبدأ"])
    if i == 0:
        background(ctx, "dark")
        headline(ctx, "العدو الثاني: الملح", seg(tl, 0.1, 0.5), size=100, accent=WHITE)
        return
    if i == 1:
        background(ctx, "dusk")
        ctx.save(); punch(ctx, tl, dl, 0.05); causeway_scene(ctx, t, t * 40); ctx.restore()
        chip(ctx, "عدو جسورنا بالذات", CX, 860, seg(tl, 0.1, 0.4))
        return
    if i in (2, 3):                                # rebar inside concrete (iso cutaway)
        background(ctx, "studio")
        iso = Iso.centred(0 if i == 2 else 250, 0, 150, (0.8 if i == 2 else 1.25) + 0.05 * tl / dl)
        if i == 3:
            background(ctx, "dark")
        box(ctx, iso, -500, -300, 0, 1000, 600, 300, CONCRETE, alpha=0.35)
        for y in (-180, 0, 180):
            tube(ctx, iso, (-520, y, 80), (520, y, 80), 16, STEEL)
            tube(ctx, iso, (-520, y, 220), (520, y, 220), 16, STEEL)
        if i == 2:
            label(ctx, "حديد داخل الخرسانة", "Steel inside the concrete", 1460, 180, seg(tl, 0.2, 0.6))
        else:
            for k in range(3):
                double_arrow(ctx, iso.p(-480, -180 + 180 * k, 380), iso.p(480, -180 + 180 * k, 380), ORANGE, 6, ease(seg(tl, 0.1, 0.5)))
            label(ctx, "حديد التسليح يعطيها قوتها", "Rebar gives it strength", 1460, 180, seg(tl, 0.2, 0.6))
        return
    background(ctx, "studio")
    cl = ease(seg(t, s.at("والكلوريد"), s.at("للحديد…", end=True)))
    rust = ease(seg(t, s.at("الصدأ."), s.at("الصدأ.") + 1.0))
    C = {4: (CX, 540, 1.0), 5: (CX - 120, 540, 1.3), 6: (CX + 60, 540, 1.6), 7: (CX + 120, 540, 1.9)}[i]
    ctx.save(); cam(ctx, *C)
    rx = concrete_block(ctx, 600, 260, 900, 560, t, cl=cl, rust=rust)
    ctx.restore()
    if i == 4:
        label(ctx, "موية البحر فيها ملح", "Seawater carries salt", 1460, 160, seg(tl, 0.1, 0.5))
    if i == 5:
        label(ctx, "الكلوريد يتسلّل", "Chloride seeps in", 1460, 160, seg(tl, 0.1, 0.5))
    if i == 6:
        for ry in (260 + 560 * 0.3, 260 + 560 * 0.7):
            ring(ctx, cam_pt(*C, rx, ry), 60, AMBER, ease(seg(tl, 0.1, 0.5)), 6)
    if i == 7:
        label(ctx, "ويبدأ الصدأ", "Corrosion starts", 1460, 160, seg(tl, 0.1, 0.5), accent=RUST)


# ================================================================ rust_spall
@shot("rust_spall", bg="studio")
def rust_spall(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["ياخذ", "فيكسر"])
    background(ctx, "studio")
    if i == 1:                                     # rust occupies more volume than the steel
        ctx.arc(640, 540, 120, 0, 2 * math.pi); ctx.set_source_rgb(*STEEL); ctx.fill()
        r2 = lerp(120, 230, ease(seg(tl, 0.2, 1.2)))
        ctx.arc(1280, 540, r2, 0, 2 * math.pi); ctx.set_source_rgb(0.62, 0.30, 0.13); ctx.fill()
        draw_text(ctx, "حديد", 640, 760, 48, WHITE, 800)
        draw_text(ctx, "صدأ: ياخذ مكان أكبر", 1280, 830, 44, WHITE, 800)
        return
    swell = ease(seg(t, 0.2, s.at("ينتفخ.", end=True) + 0.4))
    crack = ease(seg(t, s.at("فيكسر"), s.at("داخلها.", end=True)))
    ctx.save(); cam(ctx, CX, 540, 1.6 if i == 0 else 1.2)
    ctx.rectangle(560, 280, 800, 520); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.arc(960, 540, 70 + 40 * swell, 0, 2 * math.pi); ctx.set_source_rgb(0.62, 0.30, 0.13); ctx.fill()
    ctx.arc(960, 540, 60, 0, 2 * math.pi); ctx.set_source_rgb(*mix(STEEL, (0.55, 0.28, 0.12), 0.7)); ctx.fill()
    if crack > 0:
        ctx.set_source_rgb(*INK); ctx.set_line_width(6)
        for a0 in (-1.9, -0.4, 1.1, 2.6):
            ctx.move_to(960 + 110 * math.cos(a0), 540 + 110 * math.sin(a0))
            L = 120 + 260 * crack
            ctx.line_to(960 + L * math.cos(a0 + 0.12), 540 + L * math.sin(a0 + 0.12))
        ctx.stroke()
        off = 140 * ease_in(seg(crack, 0.6, 1.0))  # a chunk spalls off the surface
        ctx.move_to(560, 280 + off); ctx.line_to(760, 280 + off); ctx.line_to(700, 380 + off); ctx.line_to(560, 400 + off); ctx.close_path()
        ctx.set_source_rgb(*shade(CONCRETE, 0.9)); ctx.fill()
    ctx.restore()
    if i == 0:
        label(ctx, "الصدأ ينتفخ", "Rust expands", 1500, 160, seg(tl, 0.3, 0.7), accent=RUST)
    if i == 2:
        label(ctx, "ويكسر الخرسانة من داخل", "…cracking the concrete", 1500, 160, seg(tl, 0.1, 0.5), accent=RED)


# ================================================================ dense_concrete
@shot("dense_concrete", bg="studio")
def dense_concrete(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["موية", "لدرجة", "«مختبر", "عشان", "بخرسانة", "مواد", "وأحياناً", "وتنراقب"])
    if i in (0, 1):
        map_beat(ctx, (44.0, 22.0, 58.0, 31.0), (47.5, 24.0, 53.5, 28.5), seg(tl, 0, dl) if i == 0 else 1.0,
                 hl={"SAU": LAND, "BHR": LAND_HL})
        if i == 1:
            for k, (nm, col) in enumerate((("موية مالحة", WHITE), ("حرارة", ORANGE), ("رطوبة", CYAN))):
                chip(ctx, nm, 560 + k * 400, 860, seg(tl, 0.35 * k, 0.35 * k + 0.3), col, size=44)
        else:
            chip(ctx, "في الخليج الوضع أصعب", CX, 140, seg(tl, 0.1, 0.4))
        return
    if i == 2:
        map_beat(ctx, (47.5, 24.0, 53.5, 28.5), (49.0, 25.4, 51.4, 27.2), seg(tl, 0, dl), hl={"SAU": LAND, "BHR": LAND_HL})
        label(ctx, "باحثين سعوديين", "Saudi researchers", CX, 160, seg(tl, 0.1, 0.5), size=56)
        return
    if i == 3:
        background(ctx, "dark")
        headline(ctx, "«مختبر طبيعي لتسريع التآكل»", seg(tl, 0.1, 0.5), size=80, sub="A natural accelerated corrosion lab")
        return
    if i == 4:
        background(ctx, "dusk")
        ctx.save(); punch(ctx, tl, dl, 0.06); causeway_scene(ctx, t, t * 40); ctx.restore()
        chip(ctx, "عشان كذا…", CX, 860, seg(tl, 0.1, 0.4))
        return
    if i in (5, 6):                                # ordinary vs dense concrete
        background(ctx, "studio")
        k = ease(seg(tl, 0.2, dl))
        concrete_block(ctx, 380, 330, 520, 420, t, cl=k, seed=5)
        concrete_block(ctx, 1180, 330, 520, 420, t, cl=k, dense=True, seed=7, block_at=0.35)
        draw_text(ctx, "خرسانة عادية", 640, 820, 44, WHITE, 800)
        draw_text(ctx, "خرسانة أكثف", 1440, 820, 44, GREEN, 800)
        if i == 6:
            label(ctx, "مواد تقلّل دخول الملح", "Less salt gets in", CX, 180, seg(tl, 0.1, 0.5), accent=GREEN)
        return
    if i == 7:                                     # stainless reinforcement
        background(ctx, "studio")
        iso = Iso.centred(0, 0, 100, 0.9)
        tube(ctx, iso, (-600, 0, 100), (600, 0, 100), 40, (0.86, 0.88, 0.90))
        label(ctx, "حديد مقاوم للصدأ", "Stainless reinforcement", 1460, 180, seg(tl, 0.1, 0.5))
        return
    background(ctx, "dusk")                        # monitored and maintained for life
    ctx.save(); cam(ctx, CX, 640, 1.6); causeway_scene(ctx, t, 0); ctx.restore()
    person(ctx, 880, 470, 120, AMBER)
    pulse_ring(ctx, (960, 560), (t * 0.8) % 1.0, r0=40, grow=160, col=CYAN, squash=0.6)
    chip(ctx, "مراقبة وصيانة طول عمرها", CX, 160, seg(tl, 0.1, 0.4))


# ================================================================ ship_drift_map
def key_bridge_plan(ctx, t, k_drift, hit=0.0, fallen=0.0):
    """Schematic top view (simplified): channel, bridge across it, ship drifting off the channel toward a pier."""
    background(ctx, "underwater")
    ctx.rectangle(0, 0, W, 300); ctx.set_source_rgb(*LAND); ctx.fill()
    ctx.rectangle(0, 800, W, 280); ctx.set_source_rgb(*LAND); ctx.fill()
    ctx.set_source_rgba(*WHITE, 0.35); ctx.set_line_width(4); ctx.set_dash([20, 16])
    ctx.move_to(780, 300); ctx.line_to(780, 800); ctx.move_to(1140, 300); ctx.line_to(1140, 800); ctx.stroke(); ctx.set_dash([])
    col = mix(CONCRETE, RED, fallen)
    ctx.rectangle(0, 520, W, 26); ctx.set_source_rgba(*col, 1 - 0.6 * fallen); ctx.fill()
    if fallen > 0:
        ctx.set_source_rgb(*RED); ctx.set_line_width(5); ctx.set_dash([18, 12])
        ctx.rectangle(560, 512, 800, 42); ctx.stroke(); ctx.set_dash([])
    for x in (740, 1180):
        ctx.rectangle(x - 22, 510, 44, 46); ctx.set_source_rgb(*shade(CONCRETE, 0.7)); ctx.fill()
    sx = lerp(960, 1170, ease_in(k_drift)); sy = lerp(1000, 560, k_drift)
    ang = lerp(-math.pi / 2, -math.pi / 2 + 0.5, k_drift)
    ctx.save(); ctx.translate(sx, sy); ctx.rotate(ang)
    ctx.move_to(-150, -36); ctx.line_to(120, -36); ctx.line_to(170, 0); ctx.line_to(120, 36); ctx.line_to(-150, 36); ctx.close_path()
    ctx.set_source_rgb(0.17, 0.22, 0.30); ctx.fill()
    for j in range(6):
        ctx.rectangle(-130 + j * 40, -28, 34, 56); ctx.set_source_rgb(*CAR_COLS[j % 6]); ctx.fill()
    ctx.restore()
    if hit > 0:
        pulse_ring(ctx, (1180, 535), hit, r0=40, grow=200, col=ORANGE, squash=1.0)
    chip(ctx, "رسم مبسّط", 1700, 1000, 1.0, WHITE, size=26)


@shot("ship_drift_map", bg="underwater")
def ship_drift_map(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["سفينة", "ولو", "ما", "سنة", "بالتيمور", "سفينة#1", "طفت", "فقدت#1", "وصدمت", "وانهار", "وراح"])
    if i == 0:
        background(ctx, "dark"); headline(ctx, "العدو الثالث: السفن", seg(tl, 0.1, 0.5), size=100, accent=ORANGE); return
    if i in (1, 2, 3):
        background(ctx, "sky")
        zz = [0.7 if tl < 2.1 else 1.0, 1.0, 1.25][i - 1]
        ctx.save(); cam(ctx, CX, 560 if zz >= 1 else 400, zz)
        water_section(ctx, -200, W + 200, 620, 1200, t)
        drift = ease(seg(tl, 0, dl)) if i == 2 else (1.0 if i == 3 else 0)
        ctx.save(); ctx.translate(CX - 200 + 300 * drift, 620); ctx.rotate(0.08 * drift); ship(ctx, 0, 0, 1.5, 1, t=t); ctx.restore()
        if i == 3:
            ctx.rectangle(CX + 520, 300, 60, 700); ctx.set_source_rgb(*shade(CONCRETE, 0.85)); ctx.fill()
        ctx.restore()
        if i == 1 and tl >= 2.1:
            fact_card(ctx, "~١٠٠٬٠٠٠ طن", "سفينة حاويات حديثة", CX, 200, seg(tl, 2.2, 2.6), size=84)
        if i == 2:
            chip(ctx, "لو فقدت السيطرة…", CX, 140, seg(tl, 0.1, 0.4), ORANGE)
        if i == 3:
            chip(ctx, "ما فيه عمود يوقفها", CX, 140, seg(tl, 0.1, 0.4), RED)
        return
    if i == 4:
        background(ctx, "dark"); fact_card(ctx, "٢٠٢٤", "سنة", CX, 500, seg(tl, 0, 0.4), size=150); return
    if i == 5:
        map_beat(ctx, (-90.0, 30.0, -66.0, 46.0), (-77.6, 38.6, -75.6, 39.8), seg(tl, 0, dl), pin=(-76.53, 39.22),
                 pin_k=seg(tl, 0.4, 0.9))
        place_tag(ctx, "بالتيمور", "أمريكا", seg(tl, 0.2, 0.6))
        return
    if i in (6, 7):                                # the Dali; then the blackout
        background(ctx, "dark" if i == 7 else "sky")
        ctx.save(); cam(ctx, CX, 560, 1.1)
        if i == 6:
            water_section(ctx, -200, W + 200, 640, 1200, t)
        else:
            ctx.rectangle(-200, 640, W + 400, 600); ctx.set_source_rgb(*WATER_D); ctx.fill()
        ship(ctx, CX, 640, 1.6, -1, t=t)
        if i == 7 and seg(tl, 0, 0.5) < 1:
            ctx.rectangle(CX - 330, 300, 120, 40); ctx.set_source_rgba(*SUN, 1 - seg(tl, 0, 0.5)); ctx.fill()
        ctx.restore()
        if i == 6:
            label(ctx, "«دالي»", "Container ship Dali", CX, 160, seg(tl, 0.1, 0.5), size=60)
        else:
            chip(ctx, "طفت الكهرباء", CX, 160, seg(tl, 0.1, 0.4), RED)
        return
    k = ease(seg(t, s.at("فقدت", nth=1), s.at("وصدمت") + 0.3))
    hit = seg(t, s.at("وصدمت") + 0.2, s.at("وصدمت") + 1.4)
    fallen = ease(seg(t, s.at("وانهار"), s.at("الجسر.", nth=0, end=True) + 0.3)) if i >= 10 else 0
    if i == 11:
        background(ctx, "dark")
        up = 140 * ease_io(seg(tl, 1.4, 2.0))
        draw_text(ctx, "٦", CX, 440 - up, 200, MUTED, 800)
        draw_text(ctx, "عمّال صيانة فقدوا حياتهم", CX, 640 - up, 52, WHITE, 700)
        for k in range(6):                         # six hard hats, quietly
            a = ease(seg(tl, 1.6 + k * 0.15, 2.1 + k * 0.15))
            x = CX - 575 + k * 230
            ctx.arc(x, 780, 90, math.pi, 2 * math.pi); ctx.set_source_rgba(*AMBER, a); ctx.fill()
            ctx.rectangle(x - 112, 772, 224, 20); ctx.set_source_rgba(*AMBER, a); ctx.fill()
        return
    zc = (1180, 560, 1.8) if i == 9 else (CX, 540, 1.0)
    ctx.save(); cam(ctx, *zc)
    key_bridge_plan(ctx, t, k if i < 10 else 1.0, hit if i == 9 else 0, fallen)
    ctx.restore()
    if i == 8:
        label(ctx, "فقدت التحكم", "Lost control", 1500, 200, seg(tl, 0.1, 0.5), accent=ORANGE)
    if i == 10:
        label(ctx, "انهار الجسر", "The bridge collapsed", 1500, 200, seg(tl, 0.1, 0.5), accent=RED)


# ================================================================ risk_bars
@shot("risk_bars", bg="studio")
def risk_bars(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["السبب", "سلك", "بس", "كانت", "واحتمال", "ثلاثين", "وما"])
    if i == 0:
        background(ctx, "dark")
        rrect(ctx, CX - 220, 260, 440, 520, 16); ctx.set_source_rgb(*WHITE); ctx.fill()
        for k in range(8):
            ctx.rectangle(CX - 170, 340 + k * 48, 340 - (k % 3) * 60, 14); ctx.set_source_rgb(*MUTED); ctx.fill()
        chip(ctx, "التحقيق الرسمي", CX, 860, seg(tl, 0.1, 0.4))
        return
    if i in (1, 2):                                # a loose wire
        background(ctx, "studio")
        ctx.save()
        if i == 2:
            cam(ctx, 760, 560, 1.8)
        ctx.rectangle(560, 420, 300, 240); ctx.set_source_rgb(*STEEL_D); ctx.fill()
        for k in range(4):
            ctx.rectangle(600 + k * 60, 460, 36, 60); ctx.set_source_rgb(*STEEL); ctx.fill()
        loose = 40 * ease(seg(tl, 0.2, 0.8)) if i == 2 else 0
        for k in range(4):
            off = loose if k == 2 else 0
            ctx.move_to(618 + k * 60, 520 + off); ctx.curve_to(700 + k * 60, 760, 1100, 640 - k * 30, 1400, 600 - k * 30)
            ctx.set_source_rgb(*[RED, CYAN, AMBER, WHITE][k]); ctx.set_line_width(10); ctx.stroke()
        if i == 2 and math.sin(t * 25) > 0.3:
            pulse_ring(ctx, (738, 560), (t * 3) % 1.0, r0=10, grow=50, col=AMBER, squash=1.0)
        ctx.restore()
        chip(ctx, "السبب المباشر" if i == 1 else "سلك كهربائي مرخي", CX, 200, seg(tl, 0.1, 0.4), ORANGE)
        return
    if i in (3, 4):                                # the bridge's own weakness: piers barely protected
        if i == 3:
            ctx.save(); punch(ctx, tl, dl, 0.06); elev_bg(ctx, t)
            for x in (560, 1360):
                ctx.rectangle(x - 30, 380, 60, 640); ctx.set_source_rgb(*shade(CONCRETE, 0.85)); ctx.fill()
            ctx.rectangle(-100, 350, W + 200, 40); ctx.set_source_rgb(*CONCRETE); ctx.fill()
            ctx.restore()
            label(ctx, "الجسر نفسه", "The bridge itself", 1460, 160, seg(tl, 0.1, 0.5))
            return
        ctx.save(); cam(ctx, CX, 560, 1.35); protected_plan(ctx, t); ctx.restore()
        if True:
            ring(ctx, cam_pt(CX, 560, 1.35, CX, 540), 170, RED, ease(seg(tl, 0.1, 0.5)), 8)
            chip(ctx, "حماية الأعمدة كانت ضعيفة", CX, 160, seg(tl, 0.1, 0.4), RED)
        chip(ctx, "منظر من فوق – مبسّط", 1680, 860, 1.0, WHITE, size=26)
        return
    if i in (5, 6):
        background(ctx, "studio")
        bar_compare(ctx, [(1, "الحد المقبول", GREEN), (30, "جسر فرانسيس سكوت كي", RED)], CX, 820, bar_w=260, gap=300,
                    max_h=560, k=ease(seg(tl, 0, 1.0)) if i == 6 else 0.04)
        if i == 6:
            fact_card(ctx, "~٣٠ ضعف", "احتمال الانهيار من صدمة سفينة", 1450, 300, seg(tl, 0.6, 1.0), size=84, color=RED)
        else:
            chip(ctx, "احتمال انهياره…", CX, 160, seg(tl, 0.1, 0.4))
        return
    background(ctx, "dark")                        # nobody assessed it
    rrect(ctx, CX - 360, 300, 720, 240, 20); ctx.set_source_rgb(*WHITE); ctx.fill()
    ctx.rectangle(CX - 280, 380, 80, 80); ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
    draw_text(ctx, "تقييم الخطر", CX + 60, 420, 56, INK, 800)
    mark(ctx, CX - 240, 420, False, seg(tl, 0.3, 0.7), r=36)
    chip(ctx, "ما أحد قيّمه قبلها", CX, 660, seg(tl, 0.4, 0.7), RED)


# ================================================================ pier_dolphins
def ship_top(ctx, x, y, ang, sc=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc)
    ctx.move_to(-150, -36); ctx.line_to(120, -36); ctx.line_to(170, 0); ctx.line_to(120, 36); ctx.line_to(-150, 36)
    ctx.close_path(); ctx.set_source_rgb(0.17, 0.22, 0.30); ctx.fill()
    for j in range(6):
        ctx.rectangle(-130 + j * 40, -28, 34, 56); ctx.set_source_rgb(*CAR_COLS[j % 6]); ctx.fill()
    ctx.rectangle(-150, -30, 18, 60); ctx.set_source_rgb(*WHITE); ctx.fill()
    ctx.restore()


DOLPHINS = [(-230, -150), (-230, 150), (230, -150), (230, 150), (0, -230), (0, 230)]


def protected_plan(ctx, t, island=0.0, dolphins=0.0, ship=None, hit=None):
    """Top view (simplified): deck across the frame, one pier, protection around it; ship = (x, y, ang)."""
    background(ctx, "underwater")
    if island > 0:
        ctx.arc(CX, 540, 250 * ease_back(island), 0, 2 * math.pi); ctx.set_source_rgb(*SAND); ctx.fill()
    ctx.rectangle(0, 520, W, 40); ctx.set_source_rgba(*CONCRETE, 0.55); ctx.fill()   # deck above (faded)
    ctx.rectangle(CX - 60, 500, 120, 80); ctx.set_source_rgb(*shade(CONCRETE, 0.75)); ctx.fill()
    for k, (dx, dy) in enumerate(DOLPHINS):
        kk = ease_back(seg(dolphins, k * 0.1, k * 0.1 + 0.5))
        if kk > 0:
            ctx.arc(CX + dx, 540 + dy, 52 * kk, 0, 2 * math.pi); ctx.set_source_rgb(*STEEL); ctx.fill()
            ctx.arc(CX + dx, 540 + dy, 52 * kk, 0, 2 * math.pi); ctx.set_source_rgb(*STEEL_D); ctx.set_line_width(5); ctx.stroke()
    if ship is not None:
        ship_top(ctx, *ship, sc=1.15)
    if hit is not None and hit > 0:
        pulse_ring(ctx, (CX + 278, 540 + 170), hit, r0=40, grow=200, col=ORANGE, squash=1.0)
    draw_text(ctx, "العمود", CX, 470, 30, WHITE, 700)


@shot("pier_dolphins", bg="studio")
def pier_dolphins(ctx, t, d, s):
    cues = ["سنة", "في", "سفينة", "وانهار", "ومات", "والجسر", "انحمت", "وش", "أشياء", "أو", "وظيفتها", "توصل",
            "وهذا", "حوالين#1", "تحميه"]
    i, tl, dl = cut_at(t, s, cues)
    if i == 0:
        background(ctx, "studio")
        ctx.rectangle(260, 520, 1400, 16); ctx.set_source_rgb(*MUTED); ctx.fill()
        for yr, x in (("١٩٨٠", 360), ("٢٠٢٤", 1560)):
            ctx.arc(x, 528, 22, 0, 2 * math.pi); ctx.set_source_rgb(*WHITE); ctx.fill()
            draw_text(ctx, yr, x, 620, 56, WHITE, 800)
        mx = lerp(1560, 360, ease_io(seg(tl, 0.2, dl)))
        ctx.rectangle(mx, 506, 1560 - mx, 44); ctx.set_source_rgb(*AMBER); ctx.fill()
        chip(ctx, "والدرس كان معروف من قبل", CX, 360, seg(tl, 0.1, 0.4), size=52)
        return
    if i == 1:
        background(ctx, "dark"); fact_card(ctx, "١٩٨٠", "سنة", CX, 500, seg(tl, 0, 0.4), size=150); return
    if i == 2:
        map_beat(ctx, (-90.0, 22.0, -76.0, 32.0), (-83.6, 27.1, -82.0, 28.2), seg(tl, 0, dl), pin=(-82.65, 27.62),
                 pin_k=seg(tl, 0.4, 0.9))
        place_tag(ctx, "فلوريدا", "١٩٨٠", seg(tl, 0.2, 0.6))
        return
    if i in (3, 4):                                # schematic side view, abstract collapse
        background(ctx, "sky")
        ctx.save(); cam(ctx, CX, 520, 1.0)
        water_section(ctx, -200, W + 200, 700, 1200, t)
        gone = ease(seg(tl, 0.2, 0.8)) if i == 4 else 0
        for x0, x1 in ((-200, 760), (760, 1160), (1160, W + 200)):
            mid = x0 == 760
            ctx.rectangle(x0, 420, x1 - x0, 30)
            ctx.set_source_rgba(*(mix(CONCRETE, RED, gone) if mid else CONCRETE), 1 - 0.7 * gone if mid else 1); ctx.fill()
        for x in (760, 1160):
            ctx.rectangle(x - 20, 450, 40, 400); ctx.set_source_rgb(*shade(CONCRETE, 0.85)); ctx.fill()
        ship(ctx, lerp(1700, 1260, ease_out(seg(tl, 0, dl))) if i == 3 else 1260, 700, 0.7, -1, t=t)
        if gone > 0:
            ctx.set_source_rgb(*RED); ctx.set_line_width(5); ctx.set_dash([18, 12])
            ctx.rectangle(760, 412, 400, 46); ctx.stroke(); ctx.set_dash([])
        ctx.restore()
        label(ctx, "صنشاين سكاي واي", "Sunshine Skyway (schematic)", CX, 160, seg(tl, 0.1, 0.5)) if i == 3 else \
            chip(ctx, "انهار جزء منه", CX, 160, seg(tl, 0.1, 0.4), RED)
        return
    if i == 5:
        background(ctx, "dark")
        draw_text(ctx, "٣٥", CX, 440, 200, MUTED, 800)
        draw_text(ctx, "شخص فقدوا حياتهم", CX, 640, 52, WHITE, 700)
        return
    if i in (6, 7):                                # the replacement bridge, piers protected
        background(ctx, "sky")
        ctx.save()
        if i == 7:
            cam(ctx, CS_TA, 640, 1.9)
        else:
            punch(ctx, tl, dl, 0.05)
        elev_bg(ctx, t); stayed_bridge(ctx)
        if i == 7:
            ring(ctx, (CS_TA, 720), 110, GREEN, ease(seg(tl, 0.1, 0.5)), 8, squash=0.4)
        ctx.restore()
        if i == 6:
            label(ctx, "الجسر الجديد", "The replacement bridge", CX, 160, seg(tl, 0.1, 0.5))
        else:
            chip(ctx, "أعمدة محمية", CX, 160, seg(tl, 0.1, 0.4), GREEN)
        return
    if i == 8:
        background(ctx, "dark"); headline(ctx, "وش هي الحماية؟", seg(tl, 0.1, 0.5), size=110); return
    if i in (9, 10, 11, 12):
        island = ease(seg(tl, 0.1, 0.8)) if i == 9 else 0.0
        dol = 1.0 if i >= 11 else (seg(tl, 0.1, 1.2) if i == 10 else 0.0)
        shp, hit = None, None
        if i >= 11:                                # ship drifts toward the pier; a dolphin takes the hit
            u = ease_out(seg(t, s.at("وظيفتها"), s.at("توصل")))
            shp = (lerp(1800, 1418, u), lerp(1000, 784, u), lerp(-2.55, -2.75, u))
            hit = seg(t, s.at("توصل") - 0.3, s.at("توصل") + 1.0) if i == 12 else None
        ctx.save(); cam(ctx, CX + (60 if i >= 11 else 0), 560, {9: 1.0, 10: 1.0, 11: 0.9, 12: 1.2}[i])
        protected_plan(ctx, t, island, dol, shp, hit)
        ctx.restore()
        chip(ctx, "منظر من فوق – مبسّط", 1680, 860, 1.0, WHITE, size=26)
        if i == 9:
            label(ctx, "جزيرة صناعية صغيرة", "Protective island", 1460, 160, seg(tl, 0.2, 0.6))
        if i == 10:
            label(ctx, "«الدلافين»", "Dolphins: big protective cylinders", 1460, 160, seg(tl, 0.2, 0.6))
        if i == 11:
            label(ctx, "السفينة تصدم فيها هي", "The ship hits them first", 1460, 160, seg(tl, 0.2, 0.6), accent=ORANGE)
        if i == 12:
            mark(ctx, 1600, 220, True, seg(tl, 0.4, 0.8))
            chip(ctx, "العمود سليم", CX, 860, seg(tl, 0.3, 0.6), GREEN)
        return
    if i == 13:
        background(ctx, "sky")
        ctx.save(); punch(ctx, tl, dl, 0.05); elev_bg(ctx, t); stayed_bridge(ctx); ctx.restore()
        place_tag(ctx, "جسر أوريسند", None, seg(tl, 0.1, 0.5))
        return
    background(ctx, "underwater")                  # Øresund: islands around the main piers (top view)
    ctx.save()
    if i == 15:
        cam(ctx, 1260, 640, 1.5)
    for x in (700, 1220):
        ctx.arc(x, 540, 170, 0, 2 * math.pi); ctx.set_source_rgb(*SAND); ctx.fill()
        ctx.rectangle(x - 40, 500, 80, 80); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    ctx.rectangle(0, 525, W, 30); ctx.set_source_rgb(*CONCRETE); ctx.fill()
    if i == 15:
        u = ease_io(seg(tl, 0, dl))
        sx, sy = lerp(1800, 1320, u), lerp(900, 760, u) - 120 * ease(seg(u, 0.6, 1.0))
        ship_top(ctx, sx, sy, -2.6 + 0.6 * ease(seg(u, 0.6, 1.0)), 0.9)
    ctx.restore()
    if i == 15:
        mark(ctx, 1600, 220, True, seg(tl, 0.8, 1.2))
        chip(ctx, "تحميه من أي سفينة تضيع طريقها", CX, 860, seg(tl, 0.2, 0.5), GREEN)
    label(ctx, "جزر حوالين الأعمدة", "Islands around the main piers", CX, 160, seg(tl, 0.1, 0.5))


# ================================================================ sound
def _sw(tr, s, words, amp=0.05):
    for w in words:
        nd, n = (w.rsplit("#", 1) + ["0"])[:2] if "#" in w else (w, "0")
        tr.swish(s.start + s.at(nd, nth=int(n)) - 0.25, 0.3, amp)


@shot_sfx("tacoma_twist")
def _t1(tr, s):
    _sw(tr, s, ["لأن", "الريح،", "والملح،", "والسفن.", "سنة", "افتتحوا", "لدرجة", "وبعد"])
    tr.whoosh(s.start + s.at("يوم"), 2.0, 0.07)
    tr.rumble(s.start + s.at("بدأ"), s.start + s.at("انقطع"), 0.12)
    tr.thud(s.start + s.at("انقطع") + 0.3, 0.35, 45); tr.water(s.start + s.at("وطاح") + 0.3, s.end, 0.08)


@shot_sfx("flutter_loop")
def _t2(tr, s):
    _sw(tr, s, ["إن", "مثل", "بس", "اللي", "الجسر", "يعني"])
    tr.whoosh(s.start + s.at("والريح"), 3.0, 0.06)


@shot_sfx("wind_tunnel")
def _t3(tr, s):
    tr.hum(s.start, s.end, 0.05, 120, 0.8); tr.whoosh(s.start + 0.5, s.d - 0.5, 0.05)


@shot_sfx("chloride_rebar")
def _t4(tr, s):
    _sw(tr, s, ["وهذا", "الخرسانة", "وهو", "بس", "والكلوريد", "لين"])
    tr.slide(s.start + s.at("ويبدأ"), s.end, 0.04)


@shot_sfx("rust_spall")
def _t5(tr, s):
    for k in range(4):
        tr.clack(s.start + s.at("فيكسر") + 0.3 + k * 0.25, 0.18)


@shot_sfx("dense_concrete")
def _t6(tr, s):
    _sw(tr, s, ["موية", "لدرجة", "«مختبر", "عشان", "بخرسانة", "مواد", "وأحياناً", "وتنراقب"])


@shot_sfx("ship_drift_map")
def _t7(tr, s):
    _sw(tr, s, ["سفينة", "ولو", "سنة", "بالتيمور", "سفينة#1"])
    tr.hum(s.start + s.at("سفينة", nth=1), s.start + s.at("طفت") + 0.4, 0.05, 60, 0.4)
    tr.thud(s.start + s.at("وصدمت") + 0.3, 0.35, 40)


@shot_sfx("risk_bars")
def _t8(tr, s):
    _sw(tr, s, ["السبب", "سلك", "بس", "كانت", "واحتمال", "ثلاثين", "وما"])
    tr.click(s.start + s.at("سلك") + 0.6, 0.2)


@shot_sfx("pier_dolphins")
def _t9(tr, s):
    _sw(tr, s, ["سنة", "في", "والجسر", "وش", "أشياء", "أو", "وهذا"])
    tr.sea(s.start + s.at("أشياء"), s.end, 0.05)
    tr.thud(s.start + s.at("توصل"), 0.3, 50)
