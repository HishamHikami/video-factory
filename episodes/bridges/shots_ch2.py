"""Chapter 2 — الطريقة القديمة اللي شلّت الرجال (Brooklyn Bridge caissons, 1870s).
History scenes are drawn normally and then toned with sepia(); physics diagrams stay in the studio look."""
from ep_shots import *

RIVER_SURF, RIVER_BED = 330, 760
TIMBER_D = shade(TIMBER, 0.8)


def river_section(ctx, t, bed=RIVER_BED, surf=RIVER_SURF):
    ctx.rectangle(-600, -600, W + 1200, surf + 600); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -600, W + 600, surf, bed + 40, t, amp=4)
    seabed_layers(ctx, -600, W + 600, [(wavy(bed, 8), SILT, "sand"), (wavy(bed + 120, 12, phase=2), MUD, "mud"),
                                       (wavy(bed + 260, 16, phase=1), ROCK, "rock")], seed=51)


def caisson(ctx, x, top, w=620, h=260, air=1.0, workers=0, t=0.0, bed=RIVER_BED, tower=0.0):
    """Upside-down timber box: thick roof, sloped walls, open bottom. air 0..1 = how much of the
    chamber is pushed dry. tower 0..1 = masonry built on top."""
    x0, x1 = x - w / 2, x + w / 2
    roof = 90
    ctx.new_path(); ctx.move_to(x0, top); ctx.line_to(x1, top); ctx.line_to(x1 + 30, top + h); ctx.line_to(x1 - 30, top + h)
    ctx.line_to(x1 - 60, top + roof); ctx.line_to(x0 + 60, top + roof); ctx.line_to(x0 + 30, top + h); ctx.line_to(x0 - 30, top + h)
    ctx.close_path(); ctx.set_source_rgb(*TIMBER); ctx.fill()
    for k in range(4):
        ctx.rectangle(x0, top + 18 + k * 18, w, 3); ctx.set_source_rgb(*TIMBER_D); ctx.fill()
    cy0, cy1 = top + roof, top + h
    water_top = lerp(cy0, cy1 + 10, air)                       # air pushes the water line down
    ctx.new_path(); ctx.move_to(x0 + 60, cy0); ctx.line_to(x1 - 60, cy0); ctx.line_to(x1 - 30, cy1); ctx.line_to(x0 + 30, cy1)
    ctx.close_path(); ctx.save(); ctx.clip()
    ctx.rectangle(x0, cy0, w, h); ctx.set_source_rgb(*shade(SUN, 0.55)); ctx.fill()                # lamp-lit air
    ctx.rectangle(x0, water_top, w, h); ctx.set_source_rgb(*WATER); ctx.fill()
    ctx.restore()
    for j in range(workers):
        px = x0 + 130 + j * (w - 260) / max(1, workers - 1)
        person(ctx, px, min(cy1, bed) - 2, 100, NAVY)
        ctx.set_source_rgb(*NAVY); ctx.set_line_width(5)
        ctx.move_to(px + 8, cy1 - 60); ctx.line_to(px + 34, cy1 - 20 + 8 * math.sin(t * 7 + j)); ctx.stroke()
    if tower > 0:                                               # masonry courses on top
        courses = int(10 * tower)
        for c in range(courses):
            y = top - (c + 1) * 46
            for b in range(6):
                bx = x0 + 70 + b * 80 + (40 if c % 2 else 0)
                if bx + 76 > x1 - 40:
                    continue
                ctx.rectangle(bx, y, 76, 42); ctx.set_source_rgb(*shade(SAND, 0.85 + 0.1 * ((b + c) % 2))); ctx.fill()


def history(ctx, a=0.85):
    sepia(ctx, a)


# ================================================================ ny_map
@shot("ny_map", bg="sky")
def ny_map(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["ومعدات", "كيف", "نرجع", "نيويورك.", "جسر", "لبرجين"])
    if i in (0, 1):                                            # today's tools
        ctx.save(); cam(ctx, CX + (0 if i == 0 else 200), 520, 1.0 if i == 0 else 1.5)
        ctx.rectangle(-500, -500, W + 1000, 900); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        water_section(ctx, -500, W + 500, 400, 1300, t)
        crane_barge(ctx, 760, 400, 1.0, boom=58, hook_drop=300, t=t)
        ctx.rectangle(1240, 340, 420, 70); ctx.set_source_rgb(*STEEL_D); ctx.fill()
        ctx.rectangle(1420, 120, 44, 230); ctx.set_source_rgb(*AMBER); ctx.fill()
        ctx.rectangle(1434, 400, 16, 600); ctx.set_source_rgb(*STEEL); ctx.fill()
        ctx.restore()
        chip(ctx, "اليوم: رافعات بحرية" if i == 0 else "ومعدات حفر ضخمة", 1500, 110, seg(tl, 0.1, 0.4))
        return
    if i == 2:                                                 # rewind to the past
        k = ease(seg(tl, 0, 0.8))
        ctx.save(); cam(ctx, CX, 520, 1.5 - 0.4 * k)
        ctx.rectangle(-500, -500, W + 1000, 900); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        water_section(ctx, -500, W + 500, 400, 1300, t)
        crane_barge(ctx, 760, 400, 1.0, boom=58, hook_drop=300, t=t)
        ctx.restore()
        history(ctx, k)
        headline(ctx, "قبلها… كيف كانوا يسوّونها؟", seg(tl, 0.2, 0.6), size=84)
        return
    if i in (3, 4):                                            # world -> New York
        k = ease_io(seg(tl, 0, dl)) if i == 3 else 1.0
        b = lerp_box((-130.0, 5.0, -45.0, 58.0), (-76.5, 39.6, -72.3, 41.9), k)
        if i == 4:
            b = lerp_box((-76.5, 39.6, -72.3, 41.9), (-75.0, 40.25, -73.0, 41.25), ease_io(seg(tl, 0, dl)))
        m = GeoMap(b)
        m.draw(ctx, land=(0.80, 0.72, 0.56), sea=(0.30, 0.42, 0.50), highlight={"USA": (0.86, 0.77, 0.58)})
        history(ctx, 0.75)
        m.pin(ctx, -73.99, 40.71, seg(tl, 0.2, 0.6) if i == 3 else 1.0, ORANGE, 14)
        if i == 3:
            fact_card(ctx, "١٨٧٠", "نرجع لورا", CX, 230, seg(tl, 0.2, 0.6), size=110)
        else:
            place_tag(ctx, "نيويورك", "١٨٧٠", seg(tl, 0.1, 0.5))
        return
    # East River illustration (Manhattan left, Brooklyn right), towers to be built inside the river
    ctx.save()
    if i == 6:
        cam(ctx, CX, 600, 1.6 + 0.05 * seg(tl, 0, dl))
    else:
        punch(ctx, tl, dl, 0.05)
    ctx.rectangle(0, 0, W, 520); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    ctx.rectangle(0, 520, W, 560); ctx.set_source_rgb(*WATER); ctx.fill()
    for k in range(10):
        ctx.rectangle(0, 560 + k * 52, W, 3); ctx.set_source_rgba(*WATER_L, 0.25); ctx.fill()
    for x0, x1 in ((-50, 470), (1450, 1970)):                 # shores with 1870s buildings
        ctx.rectangle(x0, 430, x1 - x0, 120); ctx.set_source_rgb(*SAND); ctx.fill()
        rnd = random.Random(int(x0))
        x = x0 + 20
        while x < x1 - 60:
            bw, bh = rnd.uniform(50, 110), rnd.uniform(90, 260)
            ctx.rectangle(x, 430 - bh, bw, bh); ctx.set_source_rgb(*shade(TIMBER, rnd.uniform(0.8, 1.2))); ctx.fill()
            x += bw + 8
    if i == 5:
        ctx.set_source_rgba(*WHITE, 0.8); ctx.set_line_width(5); ctx.set_dash([18, 12])
        ctx.move_to(200, 470); ctx.line_to(700, 260); ctx.curve_to(900, 470, 1020, 470, 1220, 260); ctx.line_to(1720, 470)
        ctx.stroke(); ctx.set_dash([])
    ctx.restore()
    history(ctx, 0.8)
    if i == 5:
        label(ctx, "جسر بروكلين", "Brooklyn Bridge (planned)", CX, 160, seg(tl, 0.2, 0.6))
    if i == 6:
        for x in (700, 1220):
            q = cam_pt(CX, 600, 1.6, x, 640)
            ring(ctx, q, 110, ORANGE, ease(seg(tl, 0.1, 0.5)), 8, squash=0.5)
            pulse_ring(ctx, q, seg(tl % 1.5, 0, 1.5), r0=110, grow=120, squash=0.5)
        label(ctx, "برجين داخل النهر", "Two towers in the river", CX, 860, seg(tl, 0.3, 0.7))


# ================================================================ glass_demo
@shot("glass_demo", bg="dark")
def glass_demo(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["تخيّل", "مثل", "تلاحظ", "لأن"])
    if i == 0:
        background(ctx, "dark")
        headline(ctx, "فكرة عبقرية… ومرعبة", seg(tl, 0.2, 0.7), size=96)
        return
    if i == 1:                                                 # a giant box flips upside down
        background(ctx, "studio")
        ang = math.pi * ease_io(seg(tl, 0.3, dl - 0.3))
        ctx.save(); ctx.translate(CX, 540); ctx.rotate(ang)
        ctx.rectangle(-300, -170, 600, 340); ctx.set_source_rgb(*TIMBER); ctx.fill()
        ctx.rectangle(-250, -170, 500, 260); ctx.set_source_rgb(*shade(TIMBER, 0.55)); ctx.fill()    # open side
        for k in range(5):
            ctx.rectangle(-300, -170 + k * 68, 600, 4); ctx.set_source_rgb(*TIMBER_D); ctx.fill()
        ctx.restore()
        person(ctx, CX + 420, 710, 120, WHITE)
        label(ctx, "صندوق خشبي عملاق… مقلوب", "A giant upside-down box", CX, 150, seg(tl, 0.3, 0.7))
        return
    # the glass in the basin
    background(ctx, "studio")
    z = [1.0, 1.0, 1.55, 1.3][i - 1] if i - 1 < 4 else 1.0
    ctx.save(); cam(ctx, CX, 560, z + 0.04 * seg(tl, 0, dl))
    ctx.rectangle(560, 520, 800, 360); ctx.set_source_rgb(*WATER); ctx.fill()
    ctx.rectangle(540, 520, 20, 380); ctx.rectangle(1360, 520, 20, 380); ctx.rectangle(540, 880, 840, 20)
    ctx.set_source_rgb(*STEEL); ctx.fill()
    push = ease_io(seg(t, s.at("وتدفّها"), s.at("الحوض…", end=True))) if i >= 2 else 0
    gy = lerp(200, 560, push)                                  # glass rim (open end, facing down)
    inner_water = gy + 0.18 * 260 * push                       # water rises only a little inside
    ctx.rectangle(840, gy - 260, 240, 260 + 0); ctx.set_source_rgba(*WHITE, 0.18); ctx.fill()
    if push > 0:
        ctx.rectangle(846, max(520, gy - 260), 228, max(0, min(gy, 880) - max(520, gy - 260)))
        ctx.set_source_rgb(*WATER); ctx.fill()
        ctx.rectangle(846, max(520, gy - 260), 228, max(0, min(inner_water, 880) - max(520, gy - 260)))
        ctx.set_source_rgb(*shade(SUN, 0.95)); ctx.fill()                      # trapped air
    ctx.rectangle(834, gy - 266, 8, 266); ctx.rectangle(1078, gy - 266, 8, 266); ctx.rectangle(834, gy - 266, 252, 8)
    ctx.set_source_rgba(*WHITE, 0.9); ctx.fill()
    ctx.restore()
    if i == 3:
        label(ctx, "هوا محبوس", "Trapped air", 1450, 300, seg(tl, 0.3, 0.7), target=cam_pt(CX, 560, z, 960, 430))
    if i == 4:
        for x in (880, 960, 1040):
            arrow(ctx, cam_pt(CX, 560, z, x, 360), cam_pt(CX, 560, z, x, 540), AMBER, 7, 22, ease(seg(tl, 0, 0.4)))
        label(ctx, "الهوا يدفّ الموية لتحت", "Air pushes the water out", 1450, 300, seg(tl, 0.3, 0.7))


# ================================================================ caisson_cutaway
@shot("caisson_cutaway", bg="sky")
def caisson_cutaway(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["نزّلوا", "وضخّوا", "وتحت،", "يشتغل", "وكل", "وفوقه", "ووزنه"])
    if i == 0:                                                 # same idea: glass -> caisson
        background(ctx, "studio")
        ctx.rectangle(420, 300, 200, 230); ctx.set_source_rgba(*WHITE, 0.25); ctx.fill()
        ctx.rectangle(420, 430, 200, 100); ctx.set_source_rgb(*WATER); ctx.fill()
        caisson(ctx, 1300, 330, w=520, h=220, air=1.0, bed=600)
        arrow(ctx, (700, 420), (960, 420), AMBER, 8, 26, ease(seg(tl, 0.3, 0.8)))
        headline(ctx, "نفس الفكرة", seg(tl, 0.1, 0.5), y=150, size=80)
        return
    lower = ease_io(seg(t, s.at("نزّلوا"), s.at("النهر،", end=True)))
    dig = ease(seg(t, s.at("وكل"), s.at("أكثر…", end=True)))
    tower = ease(seg(t, s.at("وفوقه"), s.at("بالحجر،", end=True))) if i >= 6 else 0
    sink2 = ease(seg(t, s.at("ووزنه"), d)) if i >= 7 else 0
    top = lerp(-80, RIVER_BED - 260 + 20, lower) + 60 * dig + 40 * sink2
    air = ease(seg(t, s.at("وضخّوا"), s.at("الموية.", end=True))) if i >= 2 else 0
    C = [None, (CX, 520, 0.9), (CX, 560, 1.15), (CX, 640, 1.6), (CX - 170, 770, 3.0), (CX, 560, 1.15),
         (CX, 380, 0.85), (CX, 420, 0.85)][i]
    ctx.save(); cam(ctx, *C)
    river_section(ctx, t)
    if 2 <= i:                                                 # mud removed from under the box
        ctx.rectangle(CX - 260, RIVER_BED, 520, 60 * dig + 40 * sink2 + 20); ctx.set_source_rgb(*shade(SILT, 0.7)); ctx.fill()
    caisson(ctx, CX, top, air=air, workers=4 if i >= 3 else 0, t=t, tower=tower + 0.0)
    if i >= 2:                                                 # air hose from the surface
        ctx.set_source_rgb(*RUBBER); ctx.set_line_width(10)
        ctx.move_to(CX + 200, top); ctx.curve_to(CX + 220, top - 200, CX + 400, RIVER_SURF - 40, CX + 520, RIVER_SURF - 60); ctx.stroke()
    ctx.restore()
    history(ctx, 0.85)
    if i == 2:
        label(ctx, "هوا مضغوط يطرد الموية", "Compressed air", 1460, 220, seg(tl, 0.3, 0.7), target=cam_pt(*C, CX, top + 150))
    if i == 4:
        label(ctx, "يحفرون الطين بأيديهم", "Digging by hand", 1460, 220, seg(tl, 0.2, 0.6))
    if i == 5:
        arrow(ctx, cam_pt(*C, CX + 380, top - 40), cam_pt(*C, CX + 380, top + 120), ORANGE, 9, 28, ease(seg(tl, 0, 0.4)))
        chip(ctx, "كل ما حفروا… نزل أكثر", CX, 110, seg(tl, 0.1, 0.4))
    if i == 6:
        label(ctx, "البرج ينبني فوقه بالحجر", "Masonry tower on top", 1460, 220, seg(tl, 0.3, 0.7))
    if i == 7:
        for dx in (-160, 0, 160):
            arrow(ctx, cam_pt(*C, CX + dx, top - 520), cam_pt(*C, CX + dx, top - 380), ORANGE, 9, 28, ease(seg(tl, 0, 0.4)))
        chip(ctx, "وزنه يدفّه لتحت", CX, 110, seg(tl, 0.1, 0.4), ORANGE)


# ================================================================ airlock
SHAFT_X, LOCK_TOP, LOCK_BOT = CX - 40, 330, 560


def airlock_scene(ctx, t, top_open, bot_open, worker_y, p_lock, p_box=0.85, out_flow=0.0, in_flow=0.0):
    ctx.rectangle(-600, -600, W + 1200, 220 + 600); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, -600, W + 600, 220, 900, t, amp=3)
    caisson(ctx, CX, 760, w=900, h=300, air=1.0, workers=3, t=t, bed=1100)
    ctx.rectangle(SHAFT_X - 70, 80, 140, 700); ctx.set_source_rgb(*STEEL_D); ctx.fill()        # shaft
    ctx.rectangle(SHAFT_X - 56, 80, 112, 700); ctx.set_source_rgb(*shade(SUN, 0.6)); ctx.fill()
    ctx.rectangle(SHAFT_X - 90, LOCK_TOP, 180, LOCK_BOT - LOCK_TOP); ctx.set_source_rgb(*STEEL); ctx.fill()  # lock walls
    ctx.rectangle(SHAFT_X - 74, LOCK_TOP + 14, 148, LOCK_BOT - LOCK_TOP - 28); ctx.set_source_rgb(*shade(SUN, 0.8)); ctx.fill()
    for y, op in ((LOCK_TOP, top_open), (LOCK_BOT - 14, bot_open)):                    # doors (slide aside)
        ctx.rectangle(SHAFT_X - 74 + 148 * op, y, 148 * (1 - op), 14); ctx.set_source_rgb(*ORANGE); ctx.fill()
    person(ctx, SHAFT_X, worker_y, 120, NAVY)
    for k in range(4):
        if in_flow > 0:
            arrow(ctx, (SHAFT_X + 230, LOCK_TOP + 60 + k * 45), (SHAFT_X + 90, LOCK_TOP + 60 + k * 45), WHITE, 5, 16, in_flow)
        if out_flow > 0:
            arrow(ctx, (SHAFT_X + 90, LOCK_TOP + 60 + k * 45), (SHAFT_X + 230, LOCK_TOP + 60 + k * 45), ORANGE, 5, 16, out_flow)
    ctx.set_source_rgb(*RUBBER); ctx.set_line_width(10)
    ctx.move_to(SHAFT_X + 90, LOCK_TOP + 40); ctx.curve_to(SHAFT_X + 400, LOCK_TOP + 40, SHAFT_X + 420, 180, SHAFT_X + 520, 160); ctx.stroke()


@shot("airlock", bg="sky")
def airlock(ctx, t, d, s):
    cues = ["فيه", "وفيه", "اسمها", "يدخل", "ويتسكّر", "وبعدين", "لين", "ساعتها", "وينزل", "والطلوع؟", "الغرفة،", "ويطلع", "وهنا"]
    i, tl, dl = cut_at(t, s, cues)
    T = lambda w, end=False: s.at(w, end=end)
    top_open = 1 - ease(seg(t, T("ويتسكّر"), T("ويتسكّر") + 0.6))
    bot_open = ease(seg(t, T("ينفتح"), T("ينفتح") + 0.6)) * (1 - ease(seg(t, T("الغرفة،"), T("الغرفة،") + 0.6)))
    # worker: above lock -> in lock -> down to chamber -> back up into the lock
    wy = 300
    wy = lerp(wy, LOCK_BOT - 16, ease(seg(t, T("يدخل"), T("العامل،", end=True))))
    wy = lerp(wy, 1000, ease(seg(t, T("وينزل"), T("للشغل.", end=True))))
    wy = lerp(wy, LOCK_BOT - 16, ease(seg(t, T("والطلوع؟"), T("الغرفة،"))))
    p_lock = 0.15
    p_lock = lerp(p_lock, 0.85, ease(seg(t, T("ينضخ"), T("تحت.", end=True))))
    p_lock = lerp(p_lock, 0.15, ease(seg(t, T("ويطلع"), T("طبيعي…", end=True))))
    in_flow = ease(seg(t, T("ينضخ"), T("ينضخ") + 0.3)) * (1 - ease(seg(t, T("تحت.", end=True), T("تحت.", end=True) + 0.3)))
    out_flow = ease(seg(t, T("ويطلع"), T("ويطلع") + 0.3)) * (1 - ease(seg(t, T("طبيعي…", end=True), T("طبيعي…", end=True) + 0.3)))
    C = [(CX, 560, 0.75), (SHAFT_X, lerp(150, 700, ease_io(seg(tl, 0, dl))), 1.3), (SHAFT_X, 450, 1.9), (CX, 520, 0.85),
         (SHAFT_X, 330, 2.6), (SHAFT_X, 470, 1.5), (SHAFT_X + 150, 450, 1.35), (SHAFT_X + 150, 450, 1.35),
         (SHAFT_X, 560, 2.2), (SHAFT_X, 760, 1.0), (SHAFT_X, 450, 1.5), (SHAFT_X, 540, 2.3), (SHAFT_X + 150, 450, 1.35),
         (SHAFT_X, 450, 1.9)][i]
    ctx.save(); cam(ctx, *C)
    airlock_scene(ctx, t, top_open, bot_open, wy, p_lock, out_flow=out_flow, in_flow=in_flow)
    ctx.restore()
    history(ctx, 0.75)
    gx, gy = 1560, 320
    if i in (5, 6, 7, 12):
        gauge(ctx, gx, gy, 110, p_lock, "ضغط الغرفة", 1.0, ORANGE if i == 12 else AMBER)
    if i == 7:                                     # diagram cut-in: the two pressures become equal
        ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*NAVY, 0.92); ctx.fill()
        gauge(ctx, 640, 470, 200, p_lock, "ضغط الغرفة", 1.0)
        gauge(ctx, 1280, 470, 200, 0.85, "ضغط الصندوق", 1.0)
        draw_text(ctx, "=", CX, 470, 120, WHITE if p_lock > 0.83 else MUTED, 800)
        mark(ctx, CX, 790, True, seg(t, T("تحت.", end=True), T("تحت.", end=True) + 0.4))
    if i == 0:
        headline(ctx, "كيف ينزل العامل لتحت؟", seg(tl, 0.2, 0.6), y=170, size=84)
    if i == 1:
        label(ctx, "أنبوب من فوق للصندوق", "Access shaft", 1460, 200, seg(tl, 0.2, 0.6))
    if i in (2, 3):
        label(ctx, "غرفة معادلة الضغط" if i == 3 else "غرفة لها بابين", "Airlock" if i == 3 else "Two doors", 1460, 200,
              seg(tl, 0.1, 0.5), target=cam_pt(*C, SHAFT_X + 90, (LOCK_TOP + LOCK_BOT) / 2))
    if i == 10:
        headline(ctx, "والطلوع؟", seg(tl, 0.1, 0.5), y=170, size=96)
    if i == 13:
        ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0.5, 0.05, 0.02, 0.25 * ease(seg(tl, 0, 0.4))); ctx.fill()
        ring(ctx, cam_pt(*C, SHAFT_X, LOCK_BOT - 80), 150, RED, ease(seg(tl, 0, 0.4)), 8)
        headline(ctx, "هنا الخطر", seg(tl, 0.3, 0.7), y=170, size=96, accent=RED)


# ================================================================ depth_pressure
@shot("depth_pressure", bg="studio")
def depth_pressure(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["عشرة", "زاد", "والصندوق", "وصل", "يعني", "أكثر"])
    PXM = 26                                                   # px per metre
    top = 170
    depth = 0.0
    depth = lerp(depth, 10, ease_io(seg(t, s.at("عشرة"), s.at("أمتار،", end=True))))
    depth = lerp(depth, 24, ease_io(seg(t, s.at("والصندوق"), s.at("متر…", end=True))))
    if i < 5:
        C = [(CX, 540, 1.0), (1000, top + 10 * PXM, 2.2), (1240, top + 10 * PXM - 110, 2.6), (CX, 600, 0.9),
             (1000, top + 24 * PXM - 120, 1.6)][i]
        ctx.save(); cam(ctx, *C)
        g = cairo.LinearGradient(0, top, 0, top + 26 * PXM)
        g.add_color_stop_rgb(0, *shade(WATER, 1.15)); g.add_color_stop_rgb(1, *WATER_D)
        ctx.rectangle(560, top, 800, 26 * PXM + 60); ctx.set_source(g); ctx.fill()
        for m in range(0, 27, 2):
            y = top + m * PXM
            ctx.rectangle(560, y, 26 if m % 10 else 46, 3); ctx.set_source_rgb(*WHITE); ctx.fill()
            if m % 10 == 0:
                draw_text(ctx, f"{m} م", 520, y, 30, WHITE, 700, "r")
        fy = top + depth * PXM
        person(ctx, 1000, fy + 60, 90, AMBER)
        n_atm = depth / 10.0
        for k in range(int(n_atm + 0.999)):
            frac = min(1.0, n_atm - k)
            ctx.rectangle(1150, fy - 40 - (k + 1) * 70, 180 * frac, 60); ctx.set_source_rgb(*ORANGE); ctx.fill()
            draw_text(ctx, "+١ ضغط جو", 1240, fy - 10 - (k + 1) * 70, 26, WHITE, 700, "c", frac)
        if i >= 3:
            caisson(ctx, 1000, top + 24 * PXM - 240, w=300, h=150, air=1.0, bed=top + 24 * PXM + 10)
        ctx.restore()
        if i == 1:
            chip(ctx, "كل ١٠ أمتار", CX, 90, seg(tl, 0.1, 0.4))
        if i == 2:
            label(ctx, "+ ضغط الجو كامل", "+1 atmosphere", 1560, 300, seg(tl, 0.2, 0.6))
        if i == 3:
            place_tag(ctx, "صندوق مانهاتن", None, seg(tl, 0.1, 0.5))
        if i == 4:
            dim_line(ctx, cam_pt(*C, 1420, top), cam_pt(*C, 1420, top + 24 * PXM), "~٢٤ م", seg(tl, 0.1, 0.7))
        return
    background(ctx, "studio")
    if i == 5:
        bar_compare(ctx, [(1.0, "على الشاطئ", STEEL), (3.4, "داخل الصندوق", ORANGE)], CX, 860, bar_w=240, gap=220,
                    max_h=520, k=ease(seg(tl, 0, 1.2)))
    else:
        background(ctx, "dark")
        for k in range(4):                         # 3.4 "atmospheres" pressing on one worker
            frac = min(1.0, 3.4 - k)
            ctx.rectangle(560, 640 - (k + 1) * 120, 800 * frac, 104); ctx.set_source_rgb(*ORANGE); ctx.fill()
            draw_text(ctx, "ضغط جو", 960, 640 - (k + 1) * 120 + 52, 40, WHITE, 800, "c", min(1.0, frac * 2))
        person(ctx, CX, 860, 200, WHITE)
        fact_card(ctx, "أكثر من ٣ أضعاف", "ضغط الهوا اللي يتنفسونه", 1500, 300, seg(tl, 0, 0.5), size=84)


# ================================================================ bubbles_bends
@shot("bubbles_bends", bg="studio")
def bubbles_bends(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["جسمك", "بالذات", "وإذا", "هالغاز", "دمّك", "مثل", "تفتح"])
    if i >= 6:                                                 # soda bottle analogy
        ctx.save(); punch(ctx, tl, dl, 0.05)
        bx, by = CX, 600
        rrect(ctx, bx - 110, by - 300, 220, 560, 40); ctx.set_source_rgba(*WHITE, 0.2); ctx.fill()
        rrect(ctx, bx - 100, by - 240, 200, 490, 34); ctx.set_source_rgb(*shade(AMBER, 0.75)); ctx.fill()
        opened = ease(seg(t, s.at("تفتح"), s.at("تفتح") + 0.4))
        ctx.rectangle(bx - 40, by - 340 - 160 * opened, 80, 50); ctx.set_source_rgb(*RED); ctx.fill()
        rnd = random.Random(4)
        n = int(14 + 120 * opened)
        for k in range(n):
            age = (t * (0.6 + 1.6 * opened) + rnd.random()) % 1.0
            x = bx + rnd.uniform(-85, 85) + (opened * rnd.uniform(-80, 80) * age)
            y = by + 240 - age * (480 + 200 * opened)
            r = 4 + 10 * age * (0.4 + opened)
            ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*WHITE, 0.8); ctx.set_line_width(3); ctx.stroke()
        ctx.restore()
        chip(ctx, "مثل علبة غازية تنفتح فجأة", CX, 110, seg(tl, 0.1, 0.4))
        return
    # a blood vessel cross-section: gas dissolves under pressure, then fizzes out on fast ascent
    z = [1.0, 1.15, 1.35, 1.0, 1.25, 1.0][min(i, 5)]
    ctx.save(); cam(ctx, CX, 560, z + 0.04 * seg(tl, 0, dl))
    ctx.rectangle(260, 400, 1400, 300); ctx.set_source_rgb(0.62, 0.12, 0.12); ctx.fill()
    ctx.rectangle(260, 390, 1400, 14); ctx.rectangle(260, 696, 1400, 14); ctx.set_source_rgb(0.85, 0.55, 0.50); ctx.fill()
    for k in range(9):                                         # red cells drifting
        x = 260 + ((k * 170 + t * 120) % 1400)
        ctx.save(); ctx.translate(x, 470 + (k % 3) * 80); ctx.scale(1, 0.45)
        ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgb(0.85, 0.20, 0.18); ctx.fill()
    fizz = ease(seg(t, s.at("هالغاز"), s.at("فقاعات", end=True)))
    rnd = random.Random(8)
    for k in range(60):
        x = 300 + rnd.random() * 1320; y = 420 + rnd.random() * 260
        if fizz <= 0:
            dissolve = ease(seg(t, s.at("جسمك") + rnd.random() * 2.5, s.at("جسمك") + rnd.random() * 2.5 + 0.8))
            ctx.arc(x, y - 320 * (1 - dissolve), 6, 0, 2 * math.pi)
            ctx.set_source_rgba(*CYAN, 0.9 * (1 - 0.6 * dissolve)); ctx.fill()
        else:
            ctx.arc(x, y, 6 + 18 * fizz * (0.5 + rnd.random()), 0, 2 * math.pi)
            ctx.set_source_rgba(*WHITE, 0.85); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()
    if i == 0:
        gauge(ctx, 1640, 230, 100, 0.85, "تحت الضغط", seg(tl, 0, 0.4))
    if i == 2:
        label(ctx, "نيتروجين", "Nitrogen (N2)", 1500, 220, seg(tl, 0.1, 0.5))
    if i == 3:
        gauge(ctx, 1640, 230, 100, lerp(0.85, 0.1, ease(seg(tl, 0, 0.7))), "طلوع سريع", 1.0, ORANGE)
        arrow(ctx, (260, 900), (260, 760), ORANGE, 10, 30, ease(seg(tl, 0, 0.3)))
    if i == 4:
        label(ctx, "فقاعات في الدم", "Gas bubbles", 1500, 220, seg(tl, 0.1, 0.5))
    if i == 5:
        label(ctx, "في الدم والمفاصل", "Blood and joints", 1500, 220, seg(tl, 0.1, 0.5))


# ================================================================ roebling_window
def worker_figure(ctx, x, y, h, col, joints=0.0, t=0.0):
    person(ctx, x, y, h, col)
    if joints > 0:
        s = h / 170
        for jx, jy in ((0, -70), (-14, -110), (14, -110)):
            pulse_ring(ctx, (x + jx * s, y + jy * s), (t * 0.9) % 1.0, r0=10 * s, grow=24 * s, col=ORANGE, squash=1.0, a=0.9 * joints)


@shot("roebling_window", bg="dusk")
def roebling_window(ctx, t, d, s):
    cues = ["يتلوّون", "بعضهم", "سمّوه", "واليوم", "أكثر", "وحتى", "واشنطن", "وعاش", "وصار", "وزوجته", "والدرس", "إن", "ونفس", "يحمي"]
    i, tl, dl = cut_at(t, s, cues)
    if i <= 2:                                                 # workers come up, in pain
        ctx.save(); cam(ctx, *[(CX, 560, 1.0), (CX - 250, 470, 2.4), (CX, 560, 1.2)][i])
        ctx.rectangle(-300, -300, W + 600, 820); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
        ctx.rectangle(-300, 620, W + 600, 600); ctx.set_source_rgb(*WATER); ctx.fill()
        ctx.rectangle(500, 560, 920, 70); ctx.set_source_rgb(*TIMBER); ctx.fill()       # work platform
        ctx.rectangle(900, 460, 120, 100); ctx.set_source_rgb(*STEEL_D); ctx.fill()     # shaft hatch
        for k, x in enumerate((640, 780, 1140, 1280)):
            rise = ease(seg(tl + (0 if i else 0), 0.2 * k, 0.2 * k + 0.6)) if i == 0 else 1.0
            worker_figure(ctx, x, 560, 130 * rise, NAVY, joints=1.0 if i >= 1 else 0, t=t + k * 0.2)
        if i == 2:
            ctx.rectangle(-300, -300, W + 600, 1600); ctx.set_source_rgba(0, 0, 0, 0.35 * ease(seg(tl, 0, 0.6))); ctx.fill()
        ctx.restore()
        history(ctx, 0.85)
        if i == 1:
            label(ctx, "ألم المفاصل", "Joint pain", 1500, 220, seg(tl, 0.2, 0.6))
        return
    if i in (3, 4):                                            # naming the disease
        background(ctx, "dark")
        if i == 3:
            headline(ctx, "«مرض القيسون»", seg(tl, 0.1, 0.5), size=120, sub="Caisson disease")
        else:
            ctx.rectangle(0, 330, W, 420); ctx.set_source_rgba(*PANEL, 1.0); ctx.fill()
            ctx.rectangle(0, 330, W * ease_out(seg(tl, 0, 0.5)), 10); ctx.set_source_rgb(*CYAN); ctx.fill()
            headline(ctx, "مرض تخفيف الضغط", seg(tl, 0.1, 0.5), size=110, sub="Decompression sickness — \"the bends\"", accent=CYAN)
        return
    if i == 5:                                                 # more than 100 workers
        background(ctx, "dark")
        def one(c, x, y):
            person(c, x, y, 88, ORANGE if int(x + y) % 3 == 0 else MUTED)
        icon_grid(ctx, 120, 170, 470, 24, 66, one, ease(seg(tl, 0, dl * 0.6)))
        fact_card(ctx, "+١٠٠ عامل", "أصابهم المرض", CX, 220, seg(tl, 0.3, 0.7), size=90)
        return
    if i in (6, 7, 8, 9, 10):                                  # Roebling at his window
        ctx.save(); cam(ctx, *[(CX, 540, 1.0), (CX - 300, 560, 1.4), (640, 660, 2.6), (1220, 420, 1.7),
                                (CX, 540, 0.8) if tl < dl * 0.5 else (lerp(820, 1380, ease_io(seg(tl, 0, dl))), 540, 1.9)][i - 6])
        ctx.rectangle(-300, -300, W + 600, 1600); ctx.set_source_rgb(*shade(TIMBER, 0.55)); ctx.fill()   # room
        ctx.rectangle(760, 160, 900, 620); ctx.set_source_rgb(*SKY_HZ); ctx.fill()                    # window view
        ctx.rectangle(760, 600, 900, 180); ctx.set_source_rgb(*WATER); ctx.fill()
        tw = ease(seg(t, s.at("وصار"), d))
        for x in (980, 1440):                                                                          # towers rising
            ctx.rectangle(x - 34, 600 - 300 * (0.5 + 0.5 * tw), 68, 300 * (0.5 + 0.5 * tw)); ctx.set_source_rgb(*SAND); ctx.fill()
        for k in range(1, 4):
            ctx.rectangle(760 + k * 225, 160, 10, 620); ctx.set_source_rgb(*shade(TIMBER, 0.4)); ctx.fill()
        ctx.rectangle(760, 460, 900, 10); ctx.fill()
        ctx.rectangle(560, 640, 160, 150); ctx.set_source_rgb(*shade(TIMBER, 0.75)); ctx.fill()       # chair
        person(ctx, 640, 700, 150, NAVY)
        if i == 9:                                                                                     # telescope
            ctx.set_source_rgb(*AMBER); ctx.set_line_width(14)
            ctx.move_to(660, 560); ctx.line_to(800, 520); ctx.stroke()
        if i == 10:                                                                                    # Emily carries notes
            ex = lerp(820, 1380, ease_io(seg(tl, 0, dl)))          # walks along the bank toward the towers
            person(ctx, ex, 600, 110, (0.55, 0.20, 0.25))
            ctx.rectangle(ex + 8, 510, 26, 20); ctx.set_source_rgb(*WHITE); ctx.fill()
            ctx.set_dash([12, 10]); ctx.set_source_rgba(*WHITE, 0.7); ctx.set_line_width(4)
            ctx.move_to(820, 610); ctx.line_to(1440, 610); ctx.stroke(); ctx.set_dash([])
        ctx.restore()
        history(ctx, 0.85)
        if i == 6:
            chip(ctx, "حتى كبير المهندسين", CX, 110, seg(tl, 0.1, 0.4))
        if i == 7:
            place_tag(ctx, "واشنطن روبلنغ", "كبير المهندسين", seg(tl, 0.1, 0.5))
        if i == 8:
            label(ctx, "عاش شبه مشلول", "Left partly paralysed", 1500, 140, seg(tl, 0.2, 0.6))
        if i == 9:
            label(ctx, "يتابع البناء من الشبّاك", "Watching from his window", 1500, 140, seg(tl, 0.2, 0.6))
        if i == 10:
            label(ctx, "إميلي روبلنغ", "Emily Roebling relays his instructions", 1500, 140, seg(tl, 0.2, 0.6))
        return
    if i == 12:                                                # the lesson: come up slowly
        background(ctx, "studio")
        x0, y0, w, h = 340, 240, 1240, 560
        ctx.rectangle(x0, y0, 4, h); ctx.rectangle(x0, y0 + h, w, 4); ctx.set_source_rgb(*MUTED); ctx.fill()
        draw_text(ctx, "العمق", x0 - 20, y0 + 30, 30, MUTED, 600, "r")
        draw_text(ctx, "الوقت", x0 + w, y0 + h + 40, 30, MUTED, 600, "r")
        k = ease(seg(tl, 0.0, 0.8))
        ctx.move_to(x0 + 40, y0 + h - 40); ctx.line_to(x0 + 40 + 220 * k, y0 + h - 40 - (h - 100) * k)
        ctx.line_to(x0 + 40 + 420 * k, y0 + h - 40 - (h - 100) * k); ctx.line_to(x0 + 40 + 420 * k, y0 + h - 40)
        ctx.close_path(); ctx.set_source_rgba(*RED, 0.6); ctx.fill()
        if tl > dl * 0.5:                          # second half: the safe, staged way fills the frame
            kk = ease(seg(tl, dl * 0.5, dl * 0.9))
            ctx.rectangle(x0 + 260, y0 + 60, (w - 300) * kk, h - 100); ctx.set_source_rgba(*GREEN, 0.28); ctx.fill()
        ctx.set_line_width(16); ctx.set_source_rgb(*RED)
        ctx.move_to(x0 + 40, y0 + h - 40); ctx.line_to(x0 + 40 + 220 * k, y0 + h - 40 - (h - 100) * k); ctx.stroke()
        k2 = ease(seg(tl, dl * 0.45, dl))
        if k2 > 0:
            k = k2
            ctx.set_source_rgb(*GREEN); ctx.move_to(x0 + 40, y0 + h - 40)
            steps = 5
            for st in range(steps):
                f0 = st / steps
                if k <= f0:
                    break
                yy = y0 + h - 40 - (h - 100) * (st + 1) / steps
                xx = x0 + 40 + (w - 120) * (st + 1) / steps
                ctx.line_to(x0 + 40 + (w - 120) * (st + 0.4) / steps, yy); ctx.line_to(xx, yy)
            ctx.stroke()
        label(ctx, "طلوع سريع", "Too fast", 900, 200, seg(tl, 0.3, 0.7), accent=RED)
        label(ctx, "طلوع بالتدريج", "Slowly, in stages", 1400, 420, seg(tl, dl * 0.5, dl * 0.5 + 0.4), accent=GREEN)
        return
    if i == 11:
        background(ctx, "dark")
        headline(ctx, "الدرس", seg(tl, 0.1, 0.5), y=260, size=110)
        a = ease(seg(tl, 0.4, 0.9))
        arrow(ctx, (560, 900), (700, 480), RED, 24, 60, a)                  # too fast
        mark(ctx, 630, 960, False, seg(tl, 0.7, 1.0), r=40)
        ctx.set_source_rgba(*GREEN, a); ctx.set_line_width(24)              # in stages
        ctx.move_to(1100, 900)
        for k in range(4):
            ctx.line_to(1100 + (k + 1) * 90, 900 - k * 105); ctx.line_to(1100 + (k + 1) * 90, 900 - (k + 1) * 105)
        ctx.stroke()
        mark(ctx, 1300, 960, True, seg(tl, 0.9, 1.2), r=40)
        return
    # today: divers make safety stops on the way up
    background(ctx, "underwater")
    ctx.save()
    dy0 = lerp(900, 300, ease_io(seg(t, s.at("ونفس"), d)))
    if i == 14:
        cam(ctx, CX - 70, dy0, 2.0)
    else:
        punch(ctx, tl, dl, 0.05)
    ctx.rectangle(-400, -400, W + 800, 520); ctx.set_source_rgba(*WATER_L, 0.55); ctx.fill()   # surface glow
    seabed_layers(ctx, -400, W + 400, [(wavy(1000, 10), SAND, "sand")], seed=60)
    ctx.rectangle(CX - 3, -400, 6, H + 800); ctx.set_source_rgb(*WHITE); ctx.fill()        # ascent line
    for k, y in enumerate((300, 520, 740)):
        ctx.rectangle(CX - 40, y, 80, 8); ctx.set_source_rgb(*AMBER); ctx.fill()
        draw_text(ctx, "وقفة", CX + 110, y + 4, 30, WHITE, 700, "l")
    dy = lerp(900, 300, ease_io(seg(t, s.at("ونفس"), d)))
    stop = min((300, 520, 740), key=lambda y: abs(y - dy))
    person(ctx, CX - 70, stop + 80 if abs(stop - dy) < 60 else dy + 80, 150, (0.10, 0.12, 0.14))
    bubbles(ctx, CX - 70, dy - 60, 0, t, 8, 3, 0.7)
    ctx.restore()
    if i == 13:
        place_tag(ctx, "اليوم", None, seg(tl, 0.1, 0.5))
    if i == 14:
        label(ctx, "الغوّاصين يطلعون على مراحل", "Divers make safety stops", 1460, 140, seg(tl, 0.1, 0.5))


# ================================================================ sound
@shot_sfx("ny_map")
def _sfx_ny(tr, s):
    tr.sea(s.start, s.start + s.at("كيف"), 0.05)
    tr.rise(s.start + s.at("كيف") - 0.6, s.start + s.at("نرجع"), 0.06)
    for w in ("ومعدات", "نرجع", "نيويورك.", "جسر", "لبرجين"):
        tr.swish(s.start + s.at(w) - 0.25, 0.3, 0.05)


@shot_sfx("glass_demo")
def _sfx_glass(tr, s):
    tr.swish(s.start + s.at("تخيّل"), 0.6, 0.06)
    tr.water(s.start + s.at("وتدفّها"), s.start + s.at("الحوض…", end=True) + 0.3, 0.05)


@shot_sfx("caisson_cutaway")
def _sfx_caisson(tr, s):
    tr.underwater(s.start, s.end, 0.05)
    tr.hum(s.start + s.at("وضخّوا"), s.start + s.at("وتحت،"), 0.05, 80, 0.6)
    for k in range(10):
        tr.clack(s.start + s.at("يشتغل") + k * 0.35, 0.1)
    for k in range(6):
        tr.thud(s.start + s.at("وفوقه") + k * 0.3, 0.12, 80)


@shot_sfx("airlock")
def _sfx_airlock(tr, s):
    tr.clack(s.start + s.at("ويتسكّر") + 0.2, 0.3)
    tr.hum(s.start + s.at("ينضخ"), s.start + s.at("تحت.", end=True), 0.05, 140, 0.8)
    tr.clack(s.start + s.at("ينفتح") + 0.2, 0.25)
    tr.clack(s.start + s.at("الغرفة،") + 0.2, 0.3)
    tr.hum(s.start + s.at("ويطلع"), s.start + s.at("طبيعي…", end=True), 0.05, 200, 0.8)
    tr.thud(s.start + s.at("وهنا") + 0.2, 0.25, 50)


@shot_sfx("depth_pressure")
def _sfx_depth(tr, s):
    tr.underwater(s.start, s.start + s.at("يعني"), 0.05)
    tr.thud(s.start + s.at("زاد") + 0.3, 0.2, 60)
    tr.thud(s.start + s.at("وصل") + 0.3, 0.2, 55)


@shot_sfx("bubbles_bends")
def _sfx_bubbles(tr, s):
    tr.whoosh(s.start + s.at("وإذا"), 0.6, 0.06)
    tr.water(s.start + s.at("هالغاز"), s.start + s.at("مثل"), 0.04)
    tr.pop(s.start + s.at("تفتح") + 0.1, 0.3)
    tr.water(s.start + s.at("تفتح") + 0.15, s.end, 0.06)


@shot_sfx("roebling_window")
def _sfx_roebling(tr, s):
    for w in ("سمّوه", "أكثر", "وحتى", "وصار", "والدرس", "ونفس"):
        tr.swish(s.start + s.at(w) - 0.25, 0.3, 0.04)
    tr.underwater(s.start + s.at("ونفس"), s.end, 0.05)
