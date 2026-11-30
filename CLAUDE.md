# Everyday-engineering video factory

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
