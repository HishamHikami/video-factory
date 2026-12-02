# Task: build the scenes for episode `{slug}` — {en} ({ar})

Read `CLAUDE.md` (locked style rules + engine API) first. Then read:
- `episodes/{slug}/script.json` — the beats (one scene per beat) and their `visual` notes;
- `episodes/{slug}/voice/timings.json` — real word timings (scene length = beat length);
- `episodes/zipper/scenes.py` — the approved reference episode: copy its structure and look;
- `engine/iso.py` — the drawing primitives available (box, prism, rod, cylinder, tube, gear, spring,
  disc, shadow, arrow, curved_arrow, double_arrow, ring, pulse_ring, motion_lines, focus_mask, cam, Iso.centred…).

## Write `episodes/{slug}/scenes.py`
- `from engine import *`, one function per beat with signature `fn(ctx, t, d, b)`:
  `t` = seconds since scene start, `d` = scene duration, `b` = Beat. Use `b.at("word")` to get the time
  (relative to the scene) when a word is spoken, so motion lands on the right word.
  Write timings relative to `d` or `b.at(...)` — never assume a fixed length.
- `SCENES = [...]` in beat order. Optional `def sfx(track, beats):` adding sound events at global
  times (`beats[i].start + t`), e.g. `track.click(...)`, `track.swish(...)`, `track.squeak(...)`,
  `track.lock(...)`, `track.clack(...)`, `track.spring(...)`, `track.ratchet(a, b)`, `track.hum(a, b)`,
  `track.water(a, b)`, `track.slide(a, b)`, `track.beep(...)`, `track.zip(a, b)`. Scene-cut whooshes are automatic.
- Scene 1 (HOOK, first ~3 s): open **mid-action on the real-life object** in the flat illustration style
  (like the zipper's trousers): the action is already happening at frame 1, the camera (`cam`) pushes into
  the part that matters. Then scene 2 cuts into the isometric explanation. No intro, no logo.
- Explanation scenes: isometric (`Iso`), three-tone faces, soft `shadow` under the object, the focal part
  **centred at (CX, CY)** — when it moves, move the camera with it (`Iso.centred(...)` or `cam(...)`).
  Keep everything above y≈1380 so it never collides with the subtitle pill (y 1410–1530).
  Use arrows / highlight rings / pulses to point — **never text, labels, numbers or logos**.
- Last scene: payoff — show the whole mechanism working / zoom back out to the real object.
- Palette only (sand, cream, terracotta, olive, brass, ink, brown + STEEL/RUBBER/SKIN/SAND_D). **No blue.**
- If you need a new generic primitive (e.g. a hinge, a cam, a valve), add it to `engine/iso.py` with a
  docstring so future episodes can reuse it. Don't change existing primitives' behaviour (zipper must stay identical).

## Self-check loop (mandatory)
1. `python pipeline/run.py stills {slug}` → renders `episodes/{slug}/out/stills/scene{N}_{30,60,90}.png`,
   `contact.png` and prints per-still metrics (content centroid, bbox, off-centre / blue flags).
2. **Look at every still** (Read the PNGs; start with contact.png, then full-size ones). Check:
   object centred, nothing cut off awkwardly, no overlaps/z-order glitches, nothing under the subtitle pill,
   arrows pointing at the right part, shapes read clearly as the real parts, it looks as polished as the zipper.
3. Fix and re-render (`--scene N` renders only scene N). Repeat until every still is clean.
   Budget: at most ~6 rounds. Don't run the full render — the pipeline does it after you.
