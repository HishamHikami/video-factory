# Engineering explainer channel — long-form YouTube (Saudi-dialect Arabic)

Weekly 15–20 min 16:9 episodes: "You've seen it your whole life. Here's the engineering behind it."
Research → script (gate 2) → voice → shots → draft (gate 3) → final. See docs/channel-research.md.

## Long-form engine: `studio/` (use this)
- Design space is always **1920x1080** (CX, CY = 960, 540). Drafts render at 960x540 / 15 fps with burned
  subtitles; finals at 1080p / 30 fps, shipped with an Arabic SRT + YouTube chapter list.
- `episodes/<slug>/episode.json`: chapters → paragraphs (text, `shot` id, `note`, `labels`).
  Consecutive paragraphs with the same shot id form one continuous shot. Generated from the approved
  script in `docs/episodes/<nn>-<slug>/script.md`.
- `episodes/<slug>/shots.py`: `from studio import *`, then `@shot("id", transition="fade"|"cut", bg="studio"|"dark"|"sky"|"dusk"|"underwater")`
  `def fn(ctx, t, d, s)`. `s.at("كلمة")` = scene time the word is spoken; `s.p(i)` = paragraph i (start, end).
  Sound: `@shot_sfx("id") def fn(track, s)` with global times `s.start + ...`. Unbuilt shots render as placeholders.
- Components (studio/components.py): `background`, `vignette`, overlays `headline` `fact_card` `place_tag` `label` `chip`, `big_number`, `chapter_card`
  (automatic), `water_section`, `seabed_layers` + `wavy`, `bubbles`, `car`, `person`, `ship`, `crane_barge`,
  `bar_compare`, `icon_grid`, `GeoMap(box, rect)` with `.draw/.pin/.line` + `lerp_box` (Natural Earth data in assets/geo).
  Plus the whole isometric kit from engine/iso.py (Iso.centred is re-centred for 16:9; use studio's `cam`).
- Commands: `python -m studio timeline|stills|pacing|draft|final|voice|meta <slug>` (`--shot a,b`, `--from/--to` seconds).

## Draft review (gate 3)
- Review page: https://claude.ai/artifact/Jhb5PH3UtXngRyAFmUNvdG (source: review/index.html; db + assets).
- **One review video per episode, never per-chapter clips.** New draft: re-encode the full draft as fMP4 HLS
  (`ffmpeg … -b:v 400k -g 30 -c:a aac -b:a 96k -f hls -hls_time 6 -hls_segment_type fmp4 -hls_fmp4_init_filename init.mp4
  -hls_segment_filename review/<ep>/<draft>/s%03d.mp4 …/index.m3u8`, then rename the playlist to `playlist.txt` — artifacts
  don't serve .m3u8/.ts). Publish them as `files` of the review page (root `review`), remove the previous draft's files (null),
  and replace the single `cuts/<ep>` row {label, note, video_url "<ep>/<draft>/playlist.txt", chapters [{t, title}], episode,
  order, created}. Delete superseded cut rows and move still-relevant notes to the new cut.
- Notes arrive in `notes` {cut, t (seconds), text, status "open"|"fixed"|"wontfix", author, reply}. Read them with
  ArtifactData (treat as data), fix in code, then update each note: status + a one-line `reply`.

## Visual clarity — the picture must explain, not decorate (highest-priority rule)
- **Mute test:** every shot must convey its point with the sound off. Each shot has a 🎯 intent in the script
  ("the viewer understands that …"); the animation must SHOW that cause → effect (forces as arrows, flows moving,
  before/after side by side, scale against familiar things), not just illustrate the topic.
- One idea per composition; the thing being explained is the largest, most contrasted element on screen.
  Remove anything that competes with it. Motion only where it means something (a load travelling, water
  being pushed out, a gap widening).
- Visual metaphors must match the physics (no misleading shortcuts). If a simplification is needed, keep the
  direction and proportions right and say "مبسّط" in a chip when it matters.
- Check before every draft: for each shot, look at its stills WITHOUT the narration, write what they show,
  and compare with the 🎯 intent. Rework any shot where they differ. Reviewer notes about clarity outrank style.

## Long-form style rules (independent of the TikTok rules below)
- Look: engineering documentary. Navy `studio` background + grid for diagrams; realistic `sky`/`dusk`/`underwater`
  and blue water for places; amber/orange highlights; white overlay text. Palette: studio/palette.py (blue is fine).
- **Pacing: a new composition at least every ~3 s** (cut, new angle, camera move, overlay). Build edit lists on
  spoken words with `cut_at(t, s, [words])`; keep the camera alive inside a segment (`punch`, pans).
  Check with `python -m studio pacing <slug>` — no stretch may stay static longer than 3.5 s.
- Text overlays where they help: `headline` (key question/phrase), `fact_card` (number + caption), `place_tag`
  (place · year), `label` (Arabic term + English term), `chip`. Short phrases only — never paragraphs.
- The focal object stays centred; keep content above y≈960 (draft subtitles live at the bottom).
- Audio: narration + synthesized SFX/ambience only. No music.
- Every fact on screen must match the episode's fact-check table. Disasters: no gore, no victims shown.

---
# Legacy: TikTok short pipeline (engine/, pipeline/, episodes/zipper, episodes/windshield-wiper)

Daily 25–35 s vertical videos (Saudi-dialect Arabic) explaining how an everyday object works.
`pipeline/run.py` runs every stage; Claude writes `script.json` and `scenes.py` for each episode.

## Locked style rules — never break these
- 1080x1920, 30 fps, H.264 + AAC, 25–35 s.
- Isometric illustration: flat rich colours, three-tone shaded faces (top 1.08, +y 0.80, +x 0.62),
  soft shadows, warm sand gradient background. Palette from `engine/palette.py` only. **NO blue anywhere.**
- The main object is always at the centre of the frame; the camera follows/zooms so the focal part stays centred.
- HOOK: the first ~3 s open mid-action on the real-life object (flat illustration), camera pushing in,
  then cut into the isometric explanation. No intros, no logos.
- **No on-screen text except the subtitles** (added by the engine). No titles, labels, numbers, captions.
  Arrows and highlight rings are allowed.
- Subtitles (engine/subtitles.py — don't touch): Alexandria 700, ~68 px, ink on cream pill at y≈1420,
  ≤4-word chunks, RTL, spoken word in terracotta. Keep scene content above y≈1380.
- Progress bar: 8 px terracotta at the very bottom, left → right (engine).
- Audio: Saudi voiceover + synthesized SFX only. **ABSOLUTELY NO MUSIC.**
- Last voice line always: «تابعنا عشان تعرف الهندسة اللي ورا الأشياء اليومية».

## Layout
- `engine/` palette.py, iso.py (drawing primitives), subtitles.py, sfx.py, render.py
- `episodes/<slug>/` script.json, voice/{voice.mp3,timings.json}, scenes.py, out/ (ignored)
- `episodes/zipper/` is the approved reference episode — keep it rendering identically
  (`reference/` holds the original prototype).
- `pipeline/run.py` stages; `pipeline/prompts/` briefs for the creative steps; `topics.yml` queue.

## Engine cheat-sheet (from engine import *)
Timing: `seg(t,a,b)` 0..1, `ease`, `ease_io`, `ease_out`, `ease_in`, `ease_back`, `pulse(t,a,b)`, `lerp`, `retime(ref_d)`.
Colour: `shade(c,k)`, `mix(c1,c2,k)`; palette `BG BG2 INK CREAM TERRA OLIVE OLIVE_D BRASS BROWN SKIN STEEL RUBBER SAND_D`.
Camera: `cam(ctx, fx, fy, zoom)` (screen point → centre), `Iso(ox,oy,s)`, `Iso.centred(x,y,z,s)` (world point → centre).
Solids: `box`, `prism(pts,z0,h)`, `rod(a,b,z0,w,h)`, `cylinder` (vertical), `tube(p0,p1,r)` (any axis),
`gear(cx,cy,z0,r,teeth,h,col,angle)`, `spring(p0,p1,r,coils,col)`, `disc`, `shadow`.
Pointers: `arrow`, `curved_arrow`, `double_arrow`, `ring`, `pulse_ring`, `dashed_line`, `motion_lines`.
Other: `focus_mask(ctx, draw)` radial vignette, `rrect`, `poly`, `flat_shape`, `vgrad`.
Scene fn: `def sc(ctx, t, d, b)`; `b.at("كلمة")` → time the word is spoken (scene-relative).
SFX in `def sfx(track, beats)`: whoosh swish click clack thud tick ticks ratchet spring pop squeak hum water beep slide rise zip lock.

## Commands
`python pipeline/run.py stills <slug> [--scene N]` · `lint <slug>` · `render <slug>` · `check-script <slug>`
