"""Chapter 4 — كيف تعدّي الفراغ؟ (spanning the gap: beams, cantilevers, cable-stayed, suspension)."""
from ep_shots import *

ELEV_SURF = 700                                  # water line for side elevations
GG_RED = (0.78, 0.26, 0.13)                      # Golden Gate "international orange"


def elev_bg(ctx, t, surf=ELEV_SURF, x0=-900, x1=W + 900):
    ctx.rectangle(x0, -900, x1 - x0, surf + 900); ctx.set_source_rgb(*SKY_HZ); ctx.fill()
    water_section(ctx, x0, x1, surf, surf + 600, t, amp=4)


def pier(ctx, x, top, surf=ELEV_SURF, w=56):
    ctx.rectangle(x - w / 2, top, w, surf + 300 - top); ctx.set_source_rgb(*shade(CONCRETE, 0.82)); ctx.fill()
    ctx.rectangle(x - w / 2, top, w * 0.3, surf + 300 - top); ctx.set_source_rgb(*shade(CONCRETE, 0.95)); ctx.fill()


def deck(ctx, x0, x1, y, h=34, col=None, sag=0.0):
    col = col or CONCRETE
    if sag == 0:
        ctx.rectangle(x0, y, x1 - x0, h); ctx.set_source_rgb(*col); ctx.fill()
        ctx.rectangle(x0, y + h - 8, x1 - x0, 8); ctx.set_source_rgb(*shade(col, 0.7)); ctx.fill()
        return
    n = 40
    ctx.move_to(x0, y)
    for k in range(n + 1):
        u = k / n; ctx.line_to(x0 + (x1 - x0) * u, y + sag * 4 * u * (1 - u))
    for k in range(n, -1, -1):
        u = k / n; ctx.line_to(x0 + (x1 - x0) * u, y + h + sag * 4 * u * (1 - u))
    ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill()


# ================================================================ gap_widen
@shot("gap_widen", bg="studio")
def gap_widen(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["الحين:", "كيف", "هنا", "يحدد", "كم"])
    if i == 3:
        background(ctx, "dark")
        headline(ctx, "سؤال واحد…", seg(tl, 0.1, 0.5), size=110)
        return
    if i == 4:                                     # the answer decides the bridge type
        background(ctx, "studio")
        names = [("كمرة", "Beam"), ("كيابل مائلة", "Cable-stayed"), ("معلّق", "Suspension")]
        for k, x in enumerate((360, 960, 1560)):
            a = ease(seg(tl, 0.25 * k, 0.25 * k + 0.4))
            rrect(ctx, x - 270, 280, 540, 420, 20); ctx.set_source_rgba(*PANEL, a); ctx.fill()
            ctx.set_source_rgba(*WATER, a); ctx.rectangle(x - 250, 580, 500, 100); ctx.fill()
            ctx.set_source_rgba(*CONCRETE, a); ctx.rectangle(x - 240, 520, 480, 14); ctx.fill()
            if k == 0:
                for px in (-180, -60, 60, 180):
                    ctx.rectangle(x + px - 8, 534, 16, 120); ctx.fill()
            else:
                for tx in (-120, 120):
                    ctx.rectangle(x + tx - 8, 340, 16, 300); ctx.fill()
                ctx.set_line_width(3)
                if k == 1:
                    for tx in (-120, 120):
                        for j in range(1, 5):
                            for sg in (-1, 1):
                                ctx.move_to(x + tx, 350 + j * 22); ctx.line_to(x + tx + sg * j * 24, 520)
                else:
                    ctx.move_to(x - 240, 520); ctx.line_to(x - 120, 345)
                    ctx.curve_to(x - 40, 500, x + 40, 500, x + 120, 345); ctx.line_to(x + 240, 520)
                ctx.stroke()
            draw_text(ctx, names[k][0], x, 760, 48, WHITE, 800, "c", a)
            draw_text(ctx, names[k][1], x, 815, 28, MUTED, 500, "c", a)
        chip(ctx, "المسافة تحدد النوع", CX, 180, seg(tl, 0.1, 0.4))
        return
    gap = [380, 380, 420, 0, 0, lerp(420, 1300, ease_io(seg(tl, 0, dl)))][i]
    z = [0.9, 1.2, 1.1, 1, 1, 0.85][i]
    ctx.save(); cam(ctx, CX, 560, z)
    elev_bg(ctx, t)
    for sg in (-1, 1):
        pier(ctx, CX + sg * gap / 2, 520)
    ctx.restore()
    if i == 2:
        a = ease(seg(tl, 0.1, 0.4))
        ctx.set_source_rgba(*AMBER, a); ctx.set_line_width(6); ctx.set_dash([22, 16])
        x0, y = cam_pt(CX, 560, z, CX - gap / 2, 500); x1, _ = cam_pt(CX, 560, z, CX + gap / 2, 500)
        ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke(); ctx.set_dash([])
        headline(ctx, "كيف نوصل بينها؟", seg(tl, 0.2, 0.6), y=200, size=84)
    if i == 5:
        x0, y = cam_pt(CX, 560, z, CX - gap / 2, 430); x1, _ = cam_pt(CX, 560, z, CX + gap / 2, 430)
        dim_line(ctx, (x0, y), (x1, y), "كم المسافة؟", 1.0)


# ================================================================ box_girder
@shot("box_girder", bg="sky")
def box_girder(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["تكفيك", "جسر", "مثل", "وأغلب", "كمرات", "عشان"])
    if i in (0, 1, 2):
        C = [(CX, 560, 1.0), (CX, 520, 1.25), (CX, 520, 1.05)][i]
        ctx.save(); cam(ctx, *C)
        elev_bg(ctx, t)
        for sg in (-1, 1):
            pier(ctx, CX + sg * 300, 560)
        if i >= 1:
            y = lerp(-300, 520, ease_out(seg(t, s.at("تكفيك"), s.at("«كمرة»:", end=True))))
            deck(ctx, CX - 360, CX + 360, y, 40)
        if i == 2:
            car(ctx, lerp(CX - 360, CX + 360, (tl * 0.3) % 1.0), 520, 0.8, CAR_COLS[0])
            for sg in (-1, 1):
                arrow(ctx, (CX + sg * 300, 420), (CX + sg * 300, 515), ORANGE, 8, 24, ease(seg(tl, 0.2, 0.6)))
        ctx.restore()
        if i == 0:
            dim_line(ctx, cam_pt(*C, CX - 300, 470), cam_pt(*C, CX + 300, 470), "مسافة قصيرة", seg(tl, 0.1, 0.6))
        if i == 1:
            label(ctx, "كمرة", "Beam", 1500, 220, seg(tl, 0.4, 0.8))
        return
    if i == 3:                                     # plank on two bricks
        background(ctx, "studio")
        ctx.save(); punch(ctx, tl, dl, 0.05)
        for x in (620, 1300):
            ctx.rectangle(x - 80, 600, 160, 120); ctx.set_source_rgb(0.72, 0.30, 0.20); ctx.fill()
        bend = 18 * ease(seg(tl, 0.6, 1.4))
        deck(ctx, 480, 1440, 560, 40, col=TIMBER, sag=bend)
        ctx.restore()
        chip(ctx, "لوح خشب على طوبتين", CX, 200, seg(tl, 0.1, 0.4))
        return
    if i == 4:
        background(ctx, "dusk")
        ctx.save(); punch(ctx, tl, dl, 0.06); causeway_scene(ctx, t, t * 40); ctx.restore()
        chip(ctx, "وأغلب جسر الملك فهد كذا", CX, 860, seg(tl, 0.1, 0.4))
        return
    background(ctx, "studio")
    if i == 5:                                     # hollow box girder section
        iso = Iso.centred(0, 0, 60, 1.0 + 0.05 * tl / dl)
        prism(ctx, iso, [(-500, -260), (500, -260), (500, 260), (-500, 260)], 0, 30, CONCRETE)     # bottom slab
        for y0 in (-260, 200):
            box(ctx, iso, -500, y0, 30, 1000, 60, 160, CONCRETE)                                    # webs
        box(ctx, iso, -500, -320, 190, 1000, 640, 34, shade(CONCRETE, 1.02))                       # top slab
        label(ctx, "كمرة صندوقية مجوّفة", "Hollow box girder", 1460, 200, seg(tl, 0.2, 0.6), target=iso.p(500, 0, 120))
        return
    for k, (x, hollow) in enumerate(((620, False), (1300, True))):
        a = ease(seg(tl, 0.2 * k, 0.2 * k + 0.4))
        ctx.rectangle(x - 220, 380, 440, 260); ctx.set_source_rgba(*CONCRETE, a); ctx.fill()
        if hollow:
            ctx.rectangle(x - 160, 430, 320, 160); ctx.set_source_rgba(*NAVY, a); ctx.fill()
        draw_text(ctx, "مجوّفة: أخف" if hollow else "مصمتة: أثقل", x, 720, 46, WHITE, 800, "c", a)
        mark(ctx, x, 280, hollow, seg(tl, 0.8, 1.2))


# ================================================================ nav_span
NAV_L, NAV_R, NAV_TOP = 660, 1260, 300


def causeway_profile(ctx, t, ship_x=None):
    elev_bg(ctx, t)
    for x in range(-700, W + 800, 220):            # low approach spans
        if NAV_L - 150 < x < NAV_R + 150:
            continue
        pier(ctx, x, 600)
    deck(ctx, -900, NAV_L - 120, 580, 30)
    deck(ctx, NAV_R + 120, W + 900, 580, 30)
    ctx.move_to(NAV_L - 120, 580); ctx.curve_to(NAV_L, NAV_TOP, NAV_R, NAV_TOP, NAV_R + 120, 580)     # raised span
    ctx.line_to(NAV_R + 120, 610); ctx.curve_to(NAV_R, NAV_TOP + 60, NAV_L, NAV_TOP + 60, NAV_L - 120, 610); ctx.close_path()
    ctx.set_source_rgb(*CONCRETE); ctx.fill()
    for x in (NAV_L, NAV_R):
        pier(ctx, x, NAV_TOP + 80, w=80)
    if ship_x is not None:
        ship(ctx, ship_x, ELEV_SURF, 0.55, -1, t=t)


@shot("nav_span", bg="sky")
def nav_span(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["عشان", "جزء", "مية", "ومرفوع", "تعدّي"])
    if i == 0:                                     # a low bridge would block the ships
        ctx.save(); cam(ctx, CX, 560, 1.2)
        elev_bg(ctx, t)
        for x in range(-300, W + 300, 220):
            pier(ctx, x, 620)
        deck(ctx, -400, W + 400, 600, 30)
        ship(ctx, lerp(1700, 1250, ease_out(seg(tl, 0, dl))), ELEV_SURF, 0.55, -1, t=t)
        ctx.restore()
        mark(ctx, 1180, 300, False, seg(tl, 0.6, 1.0))
        chip(ctx, "السفن لازم تمر", CX, 140, seg(tl, 0.1, 0.4))
        return
    sx = lerp(2300, -400, ease_io(seg(tl, 0, dl))) if i == 5 else None
    C = [None, (CX, 520, 0.8), (CX, 460, 1.15), (CX, 420, 1.0),
         (CX, 520, 1.1) if tl < dl * 0.5 else (CX + 80, 520, 1.7), (CX, 520, 0.95)][i]
    ctx.save(); cam(ctx, *C)
    causeway_profile(ctx, t, sx)
    ctx.restore()
    if i == 2:
        label(ctx, "جزء مرتفع", "Raised navigation span", 1500, 160, seg(tl, 0.2, 0.6), target=cam_pt(*C, CX, NAV_TOP + 50))
    if i == 3:
        dim_line(ctx, cam_pt(*C, NAV_L, 220), cam_pt(*C, NAV_R, 220), "١٥٠ م", seg(tl, 0.1, 0.7))
    if i == 4:
        dim_line(ctx, cam_pt(*C, CX + 80, ELEV_SURF), cam_pt(*C, CX + 80, NAV_TOP + 60), "~٢٨ م", seg(tl, 0.1, 0.7))
    if i == 5:
        mark(ctx, 1700, 200, True, seg(tl, dl * 0.5, dl * 0.5 + 0.4))


# ================================================================ balanced_cantilever
P_A, P_B, BC_Y = 560, 1360, 420
SEG_W = 50


@shot("balanced_cantilever", bg="sky")
def balanced_cantilever(ctx, t, d, s):
    cues = ["اسمها", "تبدأ", "وتركّب", "وقطعة#0", "قطعة#2", "وقطعة#1", "مثل", "كل", "لين", "والحلو:", "البحر"]
    i, tl, dl = cut_at(t, s, cues)
    # number of segment pairs placed so far, driven by the narration
    n = 0.0
    n += ease(seg(t, s.at("تبدأ"), s.at("العمود،", end=True))) * 0.5          # pier-head segment
    n += ease(seg(t, s.at("وتركّب"), s.at("يمين…", end=True))) * 0.5
    n += ease(seg(t, s.at("وقطعة", nth=0), s.at("يسار.", end=True))) * 0.5
    n += ease(seg(t, s.at("قطعة", nth=2), s.at("يمين…", nth=1, end=True))) * 0.5
    n += ease(seg(t, s.at("وقطعة", nth=1), s.at("يسار.", nth=1, end=True))) * 0.5
    n += 5.5 * ease(seg(t, s.at("كل"), s.at("النص.", end=True)))
    half_gap = (P_B - P_A) / 2

    meet = i == 9 and t > s.at("ويتقابلون") - 0.15
    C = [(CX, 520, 0.9), (CX, 520, 0.9), (P_A, 450, 1.8), (P_A, 430, 2.5), (CX, 480, 0.95), (P_B, 430, 2.5),
         (CX, 480, 0.95), (P_A, 360, 1.5), (CX, 500, 1.0), (CX, BC_Y + 20, 2.4) if meet else (CX, 460, 1.1),
         (CX, 520, 0.9), (CX, 540, 0.85)][i]
    ctx.save(); cam(ctx, *C)
    elev_bg(ctx, t)
    for px in (P_A, P_B):
        pier(ctx, px, BC_Y + 40, w=70)
        reach = min(half_gap, 30 + SEG_W * n)
        ctx.rectangle(px - reach, BC_Y, 2 * reach, 42); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        k = 0
        x = 30
        while x < reach:                           # segment joints
            for sg in (-1, 1):
                ctx.rectangle(px + sg * x - 1, BC_Y, 3, 42); ctx.set_source_rgb(*shade(CONCRETE, 0.7)); ctx.fill()
            x += SEG_W
    if i >= 10:
        sxp = lerp(2400, -500, ease_io(seg(tl, 0, dl))) if i == 11 else 2400
        ship(ctx, sxp, ELEV_SURF, 0.5, -1, t=t)
    ctx.restore()
    if i == 1:
        label(ctx, "الكابولي المتوازن", "Balanced cantilever", CX, 200, seg(tl, 0.1, 0.5), size=56)
    if 3 <= i <= 7:                                # the balance scale
        bx, by = 1560, 260
        tilt = 0.18 * math.sin(math.pi * seg(tl, 0, min(dl, 1.2))) * (1 if i in (3, 5) else -1)
        ctx.save(); ctx.translate(bx, by)
        ctx.rectangle(-6, 0, 12, 140); ctx.set_source_rgb(*WHITE); ctx.fill()
        ctx.rotate(tilt); ctx.rectangle(-160, -6, 320, 12); ctx.fill()
        for sg in (-1, 1):
            ctx.rectangle(sg * 150 - 40, 10, 80, 20); ctx.set_source_rgb(*AMBER); ctx.fill()
        ctx.restore()
        chip(ctx, "يمين" if i in (3, 5) else "يسار", 1560, 470, seg(tl, 0.1, 0.4), AMBER)
    if i == 8:
        chip(ctx, "توازن الحمل على الجهتين", CX, 120, seg(tl, 0.1, 0.4))
    if i == 9:
        ring(ctx, cam_pt(*C, CX, BC_Y + 20), 70, AMBER, ease(seg(t, s.at("النص."), s.at("النص.") + 0.4)), 7)
    if i == 10:
        chip(ctx, "بدون دعامة من تحت", CX, 860, seg(tl, 0.1, 0.4), GREEN)
        mark(ctx, cam_pt(*C, CX, 640)[0], cam_pt(*C, CX, 640)[1], True, seg(tl, 0.3, 0.7))
    if i == 11:
        chip(ctx, "والبحر يبقى مفتوح", CX, 120, seg(tl, 0.1, 0.4), GREEN)


# ================================================================ cable_stayed
CS_TA, CS_TB, CS_DECK, CS_TOP = 620, 1300, 560, 120


def stayed_bridge(ctx, rise=1.0, stays=1.0, deck_k=1.0, forces=0.0):
    for tx in (CS_TA, CS_TB):
        top = lerp(CS_DECK, CS_TOP, rise)
        ctx.rectangle(tx - 18, top, 36, ELEV_SURF + 300 - top); ctx.set_source_rgb(*shade(CONCRETE, 0.9)); ctx.fill()
    if deck_k > 0:
        deck(ctx, -500, W + 500, CS_DECK, 26)
    nst = int(8 * stays)
    ctx.set_source_rgb(*WHITE); ctx.set_line_width(4)
    for tx in (CS_TA, CS_TB):
        top = lerp(CS_DECK, CS_TOP, rise)
        for k in range(1, nst + 1):
            for sg in (-1, 1):
                ctx.move_to(tx, top + 20 + k * 18); ctx.line_to(tx + sg * k * 38, CS_DECK)
        ctx.stroke()
    if forces > 0:
        for tx in (CS_TA, CS_TB):
            for sg in (-1, 1):
                for k in (3, 6):
                    x = tx + sg * k * 38
                    arrow(ctx, (x, CS_DECK + 40), (x - sg * 30, CS_DECK - 60), CYAN, 6, 18, forces)
            arrow(ctx, (tx + 60, CS_TOP + 40), (tx + 60, CS_TOP + 240), ORANGE, 8, 24, forces)


@shot("cable_stayed", bg="sky")
def cable_stayed(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["كيلو", "هنا", "تحتاج", "النوع", "برج", "تطلع", "تمسك", "واليوم"])
    if i in (0, 1, 2):
        gap = lerp(600, 1500, ease_io(seg(t, 0, s.at("كيلو") + 1.0)))
        z = [0.9, 0.75, 0.75][i]
        ctx.save(); cam(ctx, CX, 560, z)
        elev_bg(ctx, t)
        for sg in (-1, 1):
            pier(ctx, CX + sg * gap / 2, 560)
        if i == 2:                                 # a concrete beam that long sags and cracks
            sag = 90 * ease(seg(tl, 0.2, 1.2))
            deck(ctx, CX - gap / 2 - 40, CX + gap / 2 + 40, 520, 40, sag=sag)
        ctx.restore()
        if i == 1:
            dim_line(ctx, cam_pt(CX, 560, z, CX - gap / 2, 460), cam_pt(CX, 560, z, CX + gap / 2, 460), "~١ كم", seg(tl, 0.1, 0.6))
        if i == 2:
            mark(ctx, CX, 820, False, seg(tl, 0.8, 1.2))
            chip(ctx, "الخرسانة لحالها ما تكفي", CX, 140, seg(tl, 0.1, 0.4), RED)
        return
    rise = ease(seg(t, s.at("برج"), s.at("عالي،", end=True)))
    stays = ease(seg(t, s.at("تطلع"), s.at("مائلة،", end=True)))
    if i < 5:
        rise = 1.0; stays = 1.0
    forces = ease(seg(t, s.at("تمسك"), s.at("تمسك") + 0.6)) if i == 7 else 0
    C = [None, None, None, (CX, 500, 0.9), (CX, 420, 1.0), (CS_TA, 360, 1.5), (CS_TA, 380, 1.6), (CS_TA, 420, 1.4),
         (CX, 520, 0.7) if tl < dl * 0.5 else (CX, 380, 1.25)][i]
    ctx.save(); cam(ctx, *C)
    elev_bg(ctx, t)
    stayed_bridge(ctx, rise, stays, 1.0)
    if forces:
        stayed_bridge(ctx, 1, 1, 1, forces)
    ctx.restore()
    if i == 3:
        chip(ctx, "تحتاج كيابل", CX, 140, seg(tl, 0.1, 0.4))
    if i == 4:
        label(ctx, "الجسر المعلّق بالكيابل المائلة", "Cable-stayed bridge", CX, 200, seg(tl, 0.2, 0.6), size=52)
    if i == 7:
        label(ctx, "الكيابل تشيل السطح… والبرج يشيل الكيابل", "Deck hangs from the towers", 1300, 160, seg(tl, 0.4, 0.8), size=38)
    if i == 8:
        dim_line(ctx, cam_pt(*C, CS_TA, 80), cam_pt(*C, CS_TB, 80), "أكثر من كيلو", seg(tl, 0.2, 0.8))


# ================================================================ suspension_cable
S_AL, S_TA, S_TB, S_AR = 120, 560, 1360, 1800
S_TOP, S_DECK = 150, 560


def cable_point(u):
    """Main-cable polyline parameter u in 0..1: anchor -> tower A -> sag -> tower B -> anchor."""
    pts = [(S_AL, S_DECK + 60), (S_TA, S_TOP)]
    for k in range(1, 20):
        v = k / 20
        pts.append((S_TA + (S_TB - S_TA) * v, S_TOP + (S_DECK - 40 - S_TOP) * 4 * v * (1 - v)))
    pts += [(S_TB, S_TOP), (S_AR, S_DECK + 60)]
    segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    L = sum(segs) * clamp(u)
    out = [pts[0]]; acc = 0
    for (a, b), sl in zip(zip(pts, pts[1:]), segs):
        if acc + sl >= L:
            f = (L - acc) / sl
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); break
        out.append(b); acc += sl
    return out


def suspension(ctx, cable_u, hangers=1.0, deck_k=1.0, col=None, cable_w=9):
    col = col or shade(CONCRETE, 0.9)
    for tx in (S_TA, S_TB):
        ctx.rectangle(tx - 22, S_TOP - 20, 44, ELEV_SURF + 300 - S_TOP); ctx.set_source_rgb(*col); ctx.fill()
    for ax in (S_AL, S_AR):
        ctx.rectangle(ax - 70, S_DECK + 40, 140, 120); ctx.set_source_rgb(*shade(CONCRETE, 0.75)); ctx.fill()
    if deck_k > 0:
        deck(ctx, S_AL, S_AR, S_DECK - 10 + 300 * (1 - deck_k), 24)
    pts = cable_point(cable_u)
    if len(pts) > 1:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_source_rgb(*shade(STEEL, 0.8)); ctx.set_line_width(cable_w); ctx.stroke()
    if hangers > 0:
        nh = int(16 * hangers)
        ctx.set_source_rgb(*WHITE); ctx.set_line_width(3)
        for k in range(1, nh + 1):
            v = k / 17
            x = S_TA + (S_TB - S_TA) * v
            yc = S_TOP + (S_DECK - 40 - S_TOP) * 4 * v * (1 - v)
            ctx.move_to(x, yc); ctx.line_to(x, S_DECK - 10)
        ctx.stroke()


@shot("suspension_cable", bg="sky")
def suspension_cable(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["ملك", "«الجسر", "هنا", "كل", "يركب", "ينحني", "يركب#1", "وينزل", "ومنهم"])
    if i == 0:
        background(ctx, "dark")
        chip(ctx, "النوع الثاني", CX, 520, seg(tl, 0.1, 0.4), AMBER, size=64)
        return
    if i == 1:
        background(ctx, "dark")
        headline(ctx, "ملك المسافات الطويلة", seg(tl, 0.1, 0.5), size=100)
        return
    if i == 2:
        ctx.save(); punch(ctx, tl, dl, 0.05); elev_bg(ctx, t); suspension(ctx, 1.0); ctx.restore()
        label(ctx, "الجسر المعلّق", "Suspension bridge", CX, 160, seg(tl, 0.2, 0.6), size=56)
        return
    if i == 3:                                     # two main cables (end view)
        background(ctx, "studio")
        ctx.save(); punch(ctx, tl, dl, 0.05)
        ctx.rectangle(560, 600, 800, 50); ctx.set_source_rgb(*CONCRETE); ctx.fill()
        for x in (600, 1320):
            ctx.arc(x, 300, 40, 0, 2 * math.pi); ctx.set_source_rgb(*STEEL); ctx.fill()
            ctx.move_to(x, 340); ctx.line_to(x, 600); ctx.set_source_rgb(*WHITE); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()
        label(ctx, "كيبلين رئيسيين", "Two main cables", CX, 160, seg(tl, 0.2, 0.6))
        return
    # the cable is drawn as it is narrated
    u = 0.0
    u = lerp(u, 0.12, ease(seg(t, s.at("كل"), s.at("طرف،", end=True))))
    u = lerp(u, 0.20, ease(seg(t, s.at("يركب"), s.at("الأول،", end=True))))
    u = lerp(u, 0.62, ease(seg(t, s.at("ينحني"), s.at("البحر،", end=True))))
    u = lerp(u, 0.80, ease(seg(t, s.at("يركب", nth=1), s.at("الثاني،", end=True))))
    u = lerp(u, 1.00, ease(seg(t, s.at("وينزل"), s.at("الثاني.", end=True))))
    hang = ease(seg(t, s.at("ومنهم"), s.at("الطريق.", end=True)))
    head = cable_point(u)[-1]
    if i == 9:
        C = (CX, 400, 0.85)
    else:
        C = (lerp(CX, head[0], 0.6), lerp(420, head[1], 0.5), 1.25)
    ctx.save(); cam(ctx, *C)
    elev_bg(ctx, t)
    suspension(ctx, u, hangers=hang, deck_k=hang if i == 9 else 0.0)
    ctx.restore()
    hx, hy = cam_pt(*C, *head)
    if i < 9:
        ctx.arc(hx, hy, 14, 0, 2 * math.pi); ctx.set_source_rgb(*AMBER); ctx.fill()
        pulse_ring(ctx, (hx, hy), (t * 1.2) % 1.0, r0=16, grow=40, squash=1.0)
    if i == 4:
        label(ctx, "يبدأ من الأرض", "Anchored in the ground", 1500, 160, seg(tl, 0.2, 0.6))
    if i == 9:
        label(ctx, "كيابل عمودية تشيل الطريق", "Hangers carry the deck", 1500, 160, seg(tl, 0.3, 0.7))


# ================================================================ anchorage
@shot("anchorage", bg="sky")
def anchorage(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["وهالشد", "عشان", "كتل", "اسمها", "البوابة", "الواحدة"])
    if i in (0, 1, 2):
        C = [(CX, 420, 0.85), (S_AL + 200, 560, 1.6), (CX, 520, 0.8)][i]
        ctx.save(); cam(ctx, *C)
        elev_bg(ctx, t); suspension(ctx, 1.0)
        ctx.restore()
        a = ease(seg(tl, 0.1, 0.5))
        if i == 0:
            for v in (0.08, 0.3, 0.5, 0.7, 0.92):
                p = cable_point(v)
                q = cable_point(min(1.0, v + 0.03))
                x0, y0 = cam_pt(*C, *p[-1]); x1, y1 = cam_pt(*C, *q[-1])
                dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
                arrow(ctx, (x0, y0), (x0 + dx / L * 70, y0 + dy / L * 70), CYAN, 7, 20, a)
                arrow(ctx, (x0, y0), (x0 - dx / L * 70, y0 - dy / L * 70), CYAN, 7, 20, a)
            label(ctx, "الوزن يصير شدّ في الكيابل", "Weight becomes tension", 1460, 120, seg(tl, 0.2, 0.6))
        if i == 1:
            x0, y0 = cam_pt(*C, S_AL + 120, S_DECK - 40)
            arrow(ctx, (x0 + 160, y0 - 120), (x0, y0), ORANGE, 12, 34, a)
            chip(ctx, "لازم ينربط في شي", CX, 860, seg(tl, 0.1, 0.4), ORANGE)
        if i == 2:
            for ax in (S_AL, S_AR):
                ring(ctx, cam_pt(*C, ax, S_DECK + 100), 90, AMBER, a, 7)
        return
    if i in (3, 4):                                # the anchorage block, in 3D
        background(ctx, "studio")
        iso = Iso.centred(0, 0, 150, 0.7 + 0.05 * tl / dl) if i == 3 else Iso.centred(-300, 0, 500, 1.25)
        shadow(ctx, *iso.p(0, 0, 0), 700, 240, 0.45)
        box(ctx, iso, -450, -350, 0, 900, 700, 360, shade(CONCRETE, 0.9))
        tube(ctx, iso, (-700, 0, 900), (-200, 0, 360), 34, STEEL)
        person(ctx, *iso.p(400, 300, 360), 60, AMBER)
        if i == 3:
            label(ctx, "كتلة خرسانية عملاقة", "A massive concrete block", 1460, 200, seg(tl, 0.2, 0.6))
        else:
            label(ctx, "المراسي", "Anchorages", 1460, 200, seg(tl, 0.1, 0.5), size=60)
        return
    if i == 5:                                     # the Golden Gate
        background(ctx, "sky")
        ctx.save(); punch(ctx, tl, dl, 0.06); elev_bg(ctx, t); suspension(ctx, 1.0, col=GG_RED); ctx.restore()
        place_tag(ctx, "جسر البوابة الذهبية", "أمريكا", seg(tl, 0.1, 0.5))
        return
    background(ctx, "dark")
    fact_card(ctx, "+٥٠٬٠٠٠ طن", "وزن المرساة الواحدة", CX, 500, seg(tl, 0, 0.4), size=130)


# ================================================================ cable_spinning
def cable_section(ctx, cx, cy, r, bundles=1.0, compact=0.0, wires=True):
    """61 hexagonal strand bundles (Golden Gate) that compact into one round cable."""
    pts = []
    for q in range(-4, 5):
        for rr in range(-4, 5):
            if abs(q + rr) <= 4:
                pts.append((q + rr / 2, rr * 0.866))
    pts = sorted(pts, key=lambda p: p[0] ** 2 + p[1] ** 2)[:61]
    sp = r / 4.6 * lerp(1.0, 0.88, compact)
    n = int(61 * bundles)
    for k, (x, y) in enumerate(pts[:n]):
        ctx.arc(cx + x * sp * 2, cy + y * sp * 2, sp * lerp(0.95, 1.08, compact), 0, 2 * math.pi)
        ctx.set_source_rgb(*shade(STEEL, 0.9 + 0.1 * (k % 2))); ctx.fill()
    if compact > 0:
        ctx.arc(cx, cy, r * lerp(1.15, 0.98, compact), 0, 2 * math.pi)
        ctx.set_source_rgba(*STEEL_D, 0.8 * compact); ctx.set_line_width(14); ctx.stroke()


@shot("cable_spinning", bg="sky")
def cable_spinning(ctx, t, d, s):
    cues = ["كيف", "ما", "يغزلونه!", "مثل", "عجلة", "كل", "ويتكرر", "في", "الكيبل#1", "سبعة", "تنجمع", "وبعدين", "قطره"]
    i, tl, dl = cut_at(t, s, cues)
    if i == 0:
        background(ctx, "studio")
        cable_section(ctx, CX, 520, 260 + 10 * tl, compact=1.0)
        chip(ctx, "الكيبل الرئيسي", CX, 880, seg(tl, 0.1, 0.4))
        return
    if i == 1:
        ctx.save(); punch(ctx, tl, dl, 0.05); elev_bg(ctx, t); suspension(ctx, 0.0); ctx.restore()
        headline(ctx, "كيف يركّبونه فوق البحر؟", seg(tl, 0.1, 0.5), y=900, size=76)
        return
    if i == 2:                                     # not brought ready-made
        background(ctx, "studio")
        for k in range(6):
            ctx.arc(CX, 560, 120 + k * 40, 0, 2 * math.pi); ctx.set_source_rgb(*shade(STEEL, 0.8 + 0.04 * k)); ctx.set_line_width(30); ctx.stroke()
        mark(ctx, CX + 360, 320, False, seg(tl, 0.2, 0.6), r=70)
        chip(ctx, "ما يجيبونه جاهز", CX, 900, seg(tl, 0.1, 0.4), RED)
        return
    if i == 3:
        background(ctx, "dark")
        headline(ctx, "يغزلونه!", seg(tl, 0.1, 0.5), size=140)
        return
    if i == 4:                                     # like spinning thread
        background(ctx, "studio")
        ang = t * 6
        ctx.save(); ctx.translate(CX - 200, 520); ctx.rotate(ang)
        for k in range(6):
            a0 = k * math.pi / 3
            ctx.move_to(0, 0); ctx.line_to(200 * math.cos(a0), 200 * math.sin(a0))
        ctx.set_source_rgb(*TIMBER); ctx.set_line_width(16); ctx.stroke()
        ctx.arc(0, 0, 200, 0, 2 * math.pi); ctx.set_line_width(14); ctx.stroke()
        ctx.restore()
        ctx.move_to(CX - 200, 320); ctx.curve_to(CX + 100, 200, CX + 300, 520, CX + 500, 420)
        ctx.set_source_rgb(*AMBER); ctx.set_line_width(5); ctx.stroke()
        chip(ctx, "مثل ما تنغزل الخيوط", CX, 880, seg(tl, 0.1, 0.4))
        return
    if i in (5, 6, 7):                             # the spinning wheel shuttles across, wire by wire
        speed = [0.35, 0.35, 2.2][i - 5]
        ph = (t * speed) % 2.0
        u = ph if ph < 1 else 2 - ph
        wires_n = int(4 + 40 * seg(t, s.at("عجلة"), d))
        C = [(CX, 420, 0.85), (CX, 330, 1.3), (CX, 420, 0.85)][i - 5]
        ctx.save(); cam(ctx, *C)
        elev_bg(ctx, t); suspension(ctx, 0.0, hangers=0, deck_k=0)
        for k in range(min(wires_n, 40)):          # wires already laid (catenary lines)
            off = k * 0.9
            pts = cable_point(1.0)
            ctx.move_to(pts[0][0], pts[0][1] + off)
            for p in pts[1:]:
                ctx.line_to(p[0], p[1] + off)
            ctx.set_source_rgba(*STEEL, 0.9); ctx.set_line_width(1.6); ctx.stroke()
        hp = cable_point(u)[-1]
        ctx.arc(hp[0], hp[1] - 30, 34, 0, 2 * math.pi); ctx.set_source_rgb(*AMBER); ctx.set_line_width(9); ctx.stroke()
        ctx.arc(hp[0], hp[1] - 30, 6, 0, 2 * math.pi); ctx.set_source_rgb(*AMBER); ctx.fill()
        ctx.restore()
        if i == 5:
            label(ctx, "عجلة تروح وترجع", "Spinning wheel", 1500, 120, seg(tl, 0.2, 0.6))
        if i == 6:
            chip(ctx, "كل مرة: سلك جديد", CX, 860, seg(tl, 0.1, 0.4))
        if i == 7:
            chip(ctx, "آلاف المرات", CX, 860, seg(tl, 0.1, 0.4), ORANGE)
        return
    if i == 8:
        background(ctx, "sky")
        ctx.save(); punch(ctx, tl, dl, 0.06); elev_bg(ctx, t); suspension(ctx, 1.0, col=GG_RED); ctx.restore()
        place_tag(ctx, "جسر البوابة الذهبية", None, seg(tl, 0.1, 0.5))
        return
    background(ctx, "studio")
    if i == 9:
        cable_section(ctx, CX, 540, 300, bundles=ease(seg(tl, 0, dl)))
        chip(ctx, "الكيبل الواحد", CX, 120, seg(tl, 0.1, 0.4))
    elif i == 10:
        cable_section(ctx, 1300, 540, 280)
        fact_card(ctx, "٢٧٬٥٧٢", "سلك في الكيبل الواحد", 560, 520, seg(tl, 0, 0.4), size=110)
    elif i == 11:
        cable_section(ctx, CX, 540, 320)
        label(ctx, "٦١ حزمة", "61 strands", 1560, 200, seg(tl, 0.2, 0.6))
    elif i == 12:
        cable_section(ctx, CX, 540, 320, compact=ease(seg(tl, 0.2, dl - 0.2)))
        chip(ctx, "تنضغط مع بعض", CX, 120, seg(tl, 0.1, 0.4))
    else:                                          # ~92 cm next to a person (1.75 m)
        pm = 280
        cable_section(ctx, 800, 600, 0.92 * pm / 2, compact=1.0)
        person(ctx, 1200, 600 + 1.75 * pm / 2, 1.75 * pm, AMBER)
        dim_line(ctx, (800 - 0.46 * pm, 360), (800 + 0.46 * pm, 360), "قرابة متر", seg(tl, 0.1, 0.6))


# ================================================================ akashi_quake
@shot("akashi_quake", bg="sky")
def akashi_quake(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["سنة", "وجسر", "تحت", "ضرب", "الجسر", "بس", "وبعّدت", "فالجسر", "ألف#1"])
    if i == 0:                                     # the race for the longest span
        background(ctx, "studio")
        bars = [("الحزام العظيم", 1624, 1998), ("أكاشي كايكيو", 1991, 1998), ("جناق قلعة", 2023, 2022)]
        for k, (nm, L, yr) in enumerate(bars):
            w = 1100 * L / 2023 * ease_out(seg(tl, 0.2 * k, 0.2 * k + 0.8))
            y = 340 + k * 170
            rrect(ctx, 600, y, w, 90, 10); ctx.set_source_rgb(*(ORANGE if k == 2 else STEEL)); ctx.fill()
            draw_text(ctx, nm, 570, y + 45, 40, WHITE, 700, "r")
            draw_text(ctx, f"{L:,} م".replace(",", "٬"), 620 + w, y + 45, 36, WHITE, 800, "l", ease(seg(tl, 0.2 * k + 0.6, 0.2 * k + 0.9)))
        chip(ctx, "السباق على أطول مسافة", CX, 160, seg(tl, 0.1, 0.4))
        return
    if i == 1:
        background(ctx, "dark")
        fact_card(ctx, "١٩٩٥", "سنة", CX, 500, seg(tl, 0, 0.4), size=150)
        return
    shake = 0.0
    if i in (4, 5):
        shake = 10 * math.sin(t * 45) * (1 - seg(tl, 0, dl)) if i == 4 else 0.0
    drift = 30 * ease_io(seg(t, s.at("وبعّدت"), s.at("متر.", end=True)))       # exaggerated ~1 m
    done = ease(seg(t, s.at("فالجسر"), s.at("تصميمه:", end=True)))
    C = {2: (CX, 420, 0.85), 3: (CX, 380, 1.1), 4: (CX, 420, 0.9), 5: (CX, 420, 0.9), 6: (S_TB, 520, 1.6),
         7: (CX + 200, 380, 1.3), 8: (CX, 420, 0.85), 9: (CX, 420, 0.85)}[i]
    ctx.save(); cam(ctx, *C); ctx.translate(shake, 0)
    elev_bg(ctx, t)
    ctx.save(); ctx.translate(drift, 0)
    ctx.rectangle(S_TB - 22, S_TOP - 20, 44, ELEV_SURF + 300 - S_TOP); ctx.set_source_rgb(*shade(CONCRETE, 0.9)); ctx.fill()
    ctx.restore()
    ctx.rectangle(S_TA - 22, S_TOP - 20, 44, ELEV_SURF + 300 - S_TOP); ctx.set_source_rgb(*shade(CONCRETE, 0.9)); ctx.fill()
    pts = cable_point(1.0)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(p[0] + (drift if p[0] >= S_TB - 1 else drift * (p[0] - S_TA) / (S_TB - S_TA) if p[0] > S_TA else 0), p[1])
    ctx.set_source_rgb(*shade(STEEL, 0.8)); ctx.set_line_width(8); ctx.stroke()
    if done > 0:
        deck(ctx, S_AL, S_AR + drift, S_DECK - 10, 24)
    if i == 6:                                     # ground rupture line
        ctx.move_to(S_TB - 200, ELEV_SURF + 280); ctx.line_to(S_TB - 120, ELEV_SURF + 200); ctx.line_to(S_TB - 160, ELEV_SURF + 120)
        ctx.set_source_rgb(*RED); ctx.set_line_width(8); ctx.stroke()
    ctx.restore()
    if i == 2:
        place_tag(ctx, "جسر أكاشي كايكيو", "اليابان", seg(tl, 0.1, 0.5))
    if i == 3:
        chip(ctx, "تحت الإنشاء", CX, 140, seg(tl, 0.1, 0.4))
    if i == 4:
        for k in range(3):
            pulse_ring(ctx, (CX, 1000), ((t * 1.3) + k / 3) % 1.0, r0=60, grow=700, col=ORANGE, squash=0.3, a=0.6)
        headline(ctx, "زلزال كوبي", seg(tl, 0.1, 0.5), y=180, size=84, accent=RED)
    if i == 5:
        mark(ctx, 1640, 220, True, seg(tl, 0.1, 0.5))
        chip(ctx, "ما طاح", CX, 140, seg(tl, 0.1, 0.4), GREEN)
    if i == 7:
        dim_line(ctx, cam_pt(*C, S_TB, 120), cam_pt(*C, S_TB + drift, 120), "~١ م", 1.0)
        chip(ctx, "مبالغ فيه للتوضيح", 1560, 860, seg(tl, 0.3, 0.6), WHITE)
    if i == 8:
        label(ctx, "انتهى أطول من تصميمه", "Longer than designed", CX, 160, seg(tl, 0.3, 0.7))
    if i == 9:
        fact_card(ctx, "١٬٩٩١ م", "بين البرجين", CX, 200, seg(tl, 0, 0.4), size=110)


# ================================================================ record_spans
@shot("record_spans", bg="studio")
def record_spans(ctx, t, d, s):
    i, tl, dl = cut_at(t, s, ["تركيا", "جناق", "ألفين#1", "والرقم", "ألفين#2", "الجمهورية"])
    if i == 0:
        background(ctx, "dark")
        fact_card(ctx, "٢٠٢٢", "سنة", CX, 500, seg(tl, 0, 0.4), size=150)
        return
    if i in (1, 2):                                # both record bridges, to the same scale
        background(ctx, "studio")
        sc = 1500 / 2023
        for k, (nm, L, y, hl) in enumerate((("أكاشي كايكيو", 1991, 330, False), ("جناق قلعة", 2023, 700, i == 2))):
            x0 = CX - 1500 / 2
            ctx.save(); ctx.translate(x0, y)
            span = L * sc
            col = ORANGE if hl else STEEL
            ctx.rectangle(0, 0, span, 10); ctx.set_source_rgb(*col); ctx.fill()
            for tx in (0, span):
                ctx.rectangle(tx - 6, -170, 12, 260); ctx.fill()
            ctx.move_to(0, -170); ctx.curve_to(span * 0.35, 0, span * 0.65, 0, span, -170)
            ctx.set_source_rgb(*col); ctx.set_line_width(5); ctx.stroke()
            ctx.restore()
            draw_text(ctx, f"{nm} — {L:,} م".replace(",", "٬"), CX, y + 70, 40, WHITE, 700, "c", ease(seg(tl, 0.2 * k, 0.2 * k + 0.4)))
        if i == 1:
            chip(ctx, "تركيا كسرت الرقم", CX, 120, seg(tl, 0.1, 0.4), ORANGE)
        return
    if i == 3:
        background(ctx, "dark")
        fact_card(ctx, "٢٬٠٢٣ م", "جسر جناق قلعة", CX, 500, seg(tl, 0, 0.4), size=150)
        return
    if i == 4:
        background(ctx, "dark")
        headline(ctx, "والرقم مو صدفة", seg(tl, 0.1, 0.5), size=110)
        return
    background(ctx, "studio")                      # 1923 -> 2023
    k = ease_io(seg(tl, 0.2, 1.4)) if i == 5 else 1.0
    if i == 6:                                     # the century fills the frame
        ctx.rectangle(360, 380, 1200, 360); ctx.set_source_rgba(*ORANGE, 0.22 * ease(seg(tl, 0, 0.5))); ctx.fill()
    ctx.rectangle(360, 552, 1200 * k, 26); ctx.set_source_rgb(*ORANGE); ctx.fill()
    for x, yr in ((360, "١٩٢٣"), (1560, "٢٠٢٣")):
        ctx.arc(x, 565, 18, 0, 2 * math.pi); ctx.set_source_rgb(*WHITE); ctx.fill()
        draw_text(ctx, yr, x, 650, 56, WHITE, 800, "c", 1.0 if x == 360 else k)
    draw_text(ctx, "١٠٠ سنة", CX, 470, 64 if i == 5 else 96, AMBER, 800, "c", k)
    if i == 6:
        label(ctx, "مية سنة على الجمهورية التركية", "The Republic's centenary", CX, 220, seg(tl, 0.1, 0.5))


# ================================================================ sound
def _sw(tr, s, words, amp=0.05):
    for w in words:
        if "#" in w:
            nd, n = w.rsplit("#", 1); tt = s.at(nd, nth=int(n))
        else:
            tt = s.at(w)
        tr.swish(s.start + tt - 0.25, 0.3, amp)


@shot_sfx("gap_widen")
def _f1(tr, s):
    tr.sea(s.start, s.end, 0.04); _sw(tr, s, ["الحين:", "كيف", "هنا", "يحدد", "كم"])


@shot_sfx("box_girder")
def _f2(tr, s):
    tr.thud(s.start + s.at("«كمرة»:") + 0.3, 0.3, 60); _sw(tr, s, ["جسر", "مثل", "وأغلب", "كمرات", "عشان"])


@shot_sfx("nav_span")
def _f3(tr, s):
    tr.sea(s.start, s.end, 0.05); _sw(tr, s, ["عشان", "جزء", "مية", "ومرفوع", "تعدّي"])


@shot_sfx("balanced_cantilever")
def _f4(tr, s):
    tr.sea(s.start, s.end, 0.04)
    for w, n in (("يمين…", 0), ("يسار.", 0), ("يمين…", 1), ("يسار.", 1)):
        tr.clack(s.start + s.at(w, nth=n, end=True) - 0.1, 0.25)
    tr.clack(s.start + s.at("النص.") + 0.2, 0.35)


@shot_sfx("cable_stayed")
def _f5(tr, s):
    _sw(tr, s, ["كيلو", "هنا", "تحتاج", "النوع", "برج", "تطلع", "تمسك", "واليوم"])
    tr.rumble(s.start + s.at("هنا") + 0.5, s.start + s.at("تحتاج"), 0.08)


@shot_sfx("suspension_cable")
def _f6(tr, s):
    _sw(tr, s, ["ملك", "«الجسر", "هنا"])
    tr.slide(s.start + s.at("كل"), s.start + s.at("الثاني.", end=True), 0.035)


@shot_sfx("anchorage")
def _f7(tr, s):
    _sw(tr, s, ["وهالشد", "عشان", "كتل", "اسمها", "البوابة", "الواحدة"])
    tr.thud(s.start + s.at("الواحدة") + 0.3, 0.3, 45)


@shot_sfx("cable_spinning")
def _f8(tr, s):
    _sw(tr, s, ["كيف", "ما", "يغزلونه!", "مثل", "في", "سبعة", "تنجمع"])
    tr.ratchet(s.start + s.at("عجلة"), s.start + s.at("في"), 9, 0.08)


@shot_sfx("akashi_quake")
def _f9(tr, s):
    _sw(tr, s, ["سنة", "وجسر", "تحت", "فالجسر"])
    tr.rumble(s.start + s.at("ضرب"), s.start + s.at("الجسر") + 0.6, 0.3)


@shot_sfx("record_spans")
def _f10(tr, s):
    _sw(tr, s, ["تركيا", "جناق", "ألفين#1", "والرقم", "ألفين#2", "الجمهورية"])
