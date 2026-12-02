"""Long-form renderer: shots -> frames -> parallel chunk encodes -> concat -> mux.

Frame = current shot layer (its own background + content); during the first XFADE seconds of a
shot (unless it was registered with transition='cut') the previous shot is drawn underneath and
the new one fades in on top. Chapter cards and (draft) subtitles are overlaid afterwards.
"""
import importlib.util
import json
import math
import multiprocessing as mp
import os
import subprocess
import sys

import cairo
import numpy as np

import studio
from .config import W, H, PRESETS
from .timeline import Episode
from .components import background, chapter_card, subtitle_line
from .text import draw_text
from .palette import WHITE, MUTED, AMBER, PANEL
from engine.iso import ease, seg, shade
from engine import sfx as sfxmod

XFADE = 0.5
CARD_IN, CARD_HOLD = 0.6, 3.2

_EP = None          # set in the parent before forking workers


# ------------------------------------------------------------------ loading
def load(folder, timing="auto"):
    """Load an episode and its shots.py (registry is reset first)."""
    studio.SHOTS.clear(); studio.SFX.clear()
    ep = Episode(folder, timing)
    path = os.path.join(ep.dir, "shots.py")
    if os.path.exists(path):
        root = os.path.dirname(os.path.dirname(ep.dir))
        if root not in sys.path:
            sys.path.insert(0, root)
        spec = importlib.util.spec_from_file_location(f"shots_{ep.slug}", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["ep_shots"] = mod                 # chapter files can `from ep_shots import *`
        spec.loader.exec_module(mod)
        for extra in sorted(f for f in os.listdir(ep.dir) if f.startswith("shots_") and f.endswith(".py")):
            sp = importlib.util.spec_from_file_location(f"{ep.slug}_{extra[:-3]}", os.path.join(ep.dir, extra))
            m2 = importlib.util.module_from_spec(sp)
            sys.modules[extra[:-3]] = m2              # later chapters can `from shots_ch4 import …`
            sp.loader.exec_module(m2)
    ep.shot_fns = dict(studio.SHOTS)
    ep.sfx_fns = dict(studio.SFX)
    return ep


def placeholder(ctx, t, d, s):
    """Stand-in for shots not built yet: shows the id and the shot brief (dev only)."""
    background(ctx, "dark")
    ctx.set_source_rgba(*PANEL, 0.8); ctx.rectangle(160, 160, W - 320, H - 320); ctx.fill()
    draw_text(ctx, s.id, W / 2, 330, 64, AMBER, 800)
    note = s.paras[-1].note or ""
    for i in range(0, min(len(note), 360), 90):
        draw_text(ctx, note[i:i + 90], W / 2, 450 + (i // 90) * 50, 30, MUTED, 500)


# ------------------------------------------------------------------ frames
def _shot_layer(ctx, ep, i, gt):
    s = ep.shots[i]
    fn = ep.shot_fns.get(s.id, placeholder)
    ctx.save()
    if fn is not placeholder:
        background(ctx, getattr(fn, "bg", "studio"))
    fn(ctx, gt - s.start, s.d, s)
    ctx.restore()


def render_frame(ep, gt, surf, scale=1.0, subs=False):
    ctx = cairo.Context(surf)
    ctx.scale(scale, scale)
    i = ep.shot_at(gt)
    s = ep.shots[i]
    fn = ep.shot_fns.get(s.id, placeholder)
    t = gt - s.start
    xf = i > 0 and getattr(fn, "transition", "fade") != "cut" and t < XFADE
    if xf:
        _shot_layer(ctx, ep, i - 1, gt)
        ctx.push_group()
        _shot_layer(ctx, ep, i, gt)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(t / XFADE))
    else:
        _shot_layer(ctx, ep, i, gt)
    # chapter cards
    for ci, (ch, cs) in enumerate(zip(ep.chapters, ep.chapter_starts)):
        if not ch.get("card", True):
            continue
        tc = gt - cs - 0.4
        if 0 <= tc <= CARD_IN * 2 + CARD_HOLD:
            k = ease(seg(tc, 0, CARD_IN)) * (1 - ease(seg(tc, CARD_IN + CARD_HOLD, CARD_IN * 2 + CARD_HOLD)))
            chapter_card(ctx, ch.get("num", ""), ch["title_ar"], ch.get("title_en"), k)
    if subs:
        c = ep.words_at(gt)
        if c:
            subtitle_line(ctx, c, gt)
    surf.flush()
    return surf


def pacing(ep, t0=0.0, t1=None, fps=4, max_gap=3.5, pix=0.12, level=45):
    """Measure how often the picture changes: a 'change' is when >pix of the pixels differ by more than
    `level` from the last key frame (cuts, new overlays, big camera moves). Returns (events, gaps)."""
    t1 = ep.total if t1 is None else t1
    sc = 1 / 8
    sw, sh = _size(sc)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    key, events = None, []
    n = int((t1 - t0) * fps)
    for i in range(n):
        gt = t0 + i / fps
        render_frame(ep, gt, surf, sc, False)
        a = np.ndarray((sh, sw, 4), np.uint8, surf.get_data())[..., :3].astype(np.int16).copy()
        if key is not None:
            diff = np.abs(a - key).max(-1)
        # a change = a broad shift (cut / camera move) OR a strong local one (a new headline, card or object)
        if key is None or (diff > level).mean() > pix or (diff > 100).mean() > 0.04:
            events.append(gt); key = a
    gaps = [(a, b) for a, b in zip(events, events[1:] + [t1]) if b - a > max_gap]
    return events, gaps


def _size(scale):
    return int(round(W * scale)) // 2 * 2, int(round(H * scale)) // 2 * 2


# ------------------------------------------------------------------ stills
def stills(ep, preset="draft", fracs=(0.15, 0.5, 0.85), only=None, subs=True):
    from PIL import Image
    P = PRESETS[preset]
    sw, sh = _size(P["scale"])
    d = os.path.join(ep.dir, "out", "stills"); os.makedirs(d, exist_ok=True)
    paths, report = [], {}
    for i, s in enumerate(ep.shots):
        if only and s.id not in only and str(i) not in only:
            continue
        for fr in fracs:
            gt = s.start + s.d * fr
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
            render_frame(ep, gt, surf, P["scale"], subs)
            p = os.path.join(d, f"{i:02d}_{s.id}_{int(fr * 100):02d}.png")
            surf.write_to_png(p); paths.append(p)
            report[os.path.basename(p)] = {"t": round(gt, 2), "shot": s.id}
    if paths:
        cols = 3
        tw, th = 480, 270
        rows = math.ceil(len(paths) / cols)
        sheet = Image.new("RGB", (cols * (tw + 6), rows * (th + 6)), (50, 42, 38))
        for k, p in enumerate(paths):
            sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), ((k % cols) * (tw + 6), (k // cols) * (th + 6)))
        sheet.save(os.path.join(d, "contact.png"))
    with open(os.path.join(d, "metrics.json"), "w") as f:
        json.dump(report, f, indent=1)
    return paths, report


# ------------------------------------------------------------------ video
def _encode_chunk(args):
    f0, f1, preset, subs, path = args
    ep = _EP
    P = PRESETS[preset]
    sw, sh = _size(P["scale"])
    fps = P["fps"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{sw}x{sh}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-preset", P["preset"], "-crf", str(P["crf"]),
                          "-pix_fmt", "yuv420p", "-g", str(fps * 2), "-r", str(fps), path],
                         stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    for f in range(f0, f1):
        render_frame(ep, f / fps, surf, P["scale"], subs)
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for frames {f0}-{f1}")
    return f0


def render_video(ep, preset="draft", subs=None, workers=None, chunk_s=10.0, t0=0.0, t1=None):
    """Render [t0, t1) of the episode. Returns the silent video path."""
    global _EP
    _EP = ep
    P = PRESETS[preset]
    subs = False if subs is None else subs           # subtitles ship as separate files (SRT / review player)
    fps = P["fps"]
    out = os.path.join(ep.dir, "out", preset); os.makedirs(out, exist_ok=True)
    F0, F1 = int(t0 * fps), int(round((t1 if t1 is not None else ep.total) * fps))
    step = int(chunk_s * fps)
    jobs = [(f, min(f + step, F1), preset, subs, os.path.join(out, f"chunk_{f:07d}.mp4")) for f in range(F0, F1, step)]
    workers = workers or os.cpu_count() or 2
    with mp.get_context("fork").Pool(workers) as pool:
        for k, _ in enumerate(pool.imap_unordered(_encode_chunk, jobs), 1):
            print(f"  chunk {k}/{len(jobs)}", flush=True)
    lst = os.path.join(out, "concat.txt")
    with open(lst, "w") as f:
        for j in jobs:
            f.write(f"file '{os.path.basename(j[4])}'\n")
    video = os.path.join(out, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video], check=True)
    for j in jobs:
        os.remove(j[4])
    return video


# ------------------------------------------------------------------ audio
def build_audio(ep, t0=0.0, t1=None, lang=None):
    t1 = ep.total if t1 is None else t1
    tr = sfxmod.Track(ep.total)
    for i, s in enumerate(ep.shots):
        fn = ep.sfx_fns.get(s.id)
        if fn:
            fn(tr, s)
    for cs in ep.chapter_starts[1:]:
        tr.whoosh(cs + 0.1, 0.7, 0.06)
    fx = tr.finish(fade=1.5)
    vpath = os.path.join(ep.dir, "voice", *([lang] if lang else []), "voice.wav")
    if not lang and not os.path.exists(vpath) and ep.timing == "voice":
        from . import voice as _voice                 # all chapters cached -> stitch only, no TTS calls
        _voice.generate(ep, only=[])
    voice = sfxmod.decode_audio(vpath) if os.path.exists(vpath) else np.zeros(1)
    m = mix_longform(voice, fx, ep.total)
    a, b = int(t0 * sfxmod.SR), int(t1 * sfxmod.SR)
    out = os.path.join(ep.dir, "out", f"mix{'_' + lang if lang else ''}.wav")
    sfxmod.write_wav(out, m[a:b])
    return out


VOICE_RMS_DB = -20.0      # narration level during speech
SFX_BELOW_DB = 22.0       # effects sit this far under the voice (before ducking)
SFX_PEAK_DB = -16.0       # hard ceiling for any effect transient
DUCK_DB = 8.0             # extra reduction of effects while someone speaks


def _db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def mix_longform(voice, fx, duration):
    """Voice-first mix: normalise the narration, place effects SFX_BELOW_DB under it, cap their peaks,
    and duck them while the voice is speaking."""
    sr = sfxmod.SR
    n = int(sr * duration)
    v = np.zeros(n); v[:min(n, len(voice))] = voice[:n]
    s = np.zeros(n); s[:min(n, len(fx))] = fx[:n]
    speech = np.abs(v) > 0.01
    if speech.any():
        v *= 10 ** ((VOICE_RMS_DB - _db(v[speech])) / 20)
    active = np.abs(s) > 1e-4
    if active.any():
        s *= 10 ** ((VOICE_RMS_DB - SFX_BELOW_DB - _db(s[active])) / 20)
    ceil = 10 ** (SFX_PEAK_DB / 20)
    s = np.tanh(s / ceil) * ceil                                    # soft-limit transients
    env = sfxmod._movavg_same(np.abs(v), int(0.05 * sr))
    gate = np.clip(env / (10 ** ((VOICE_RMS_DB - 12) / 20)), 0, 1)
    gate = np.clip(sfxmod._movavg_trailing(gate, int(0.3 * sr)) * 1.6, 0, 1)   # smooth release
    s *= 1 - (1 - 10 ** (-DUCK_DB / 20)) * gate
    out = v + s
    peak = np.abs(out).max()
    return out * (0.95 / peak) if peak > 0.95 else out


def _loudnorm_filter(audio, I=-12.6):   # aims high: the limiter takes ~1.5 dB back -> ~-14 LUFS
    """Measured gain to the target integrated loudness, then a soft peak limiter (≈ -1.5 dBTP)."""
    import re as _re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", audio, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    measured = float(_re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    return f"volume={I - measured:.2f}dB,alimiter=limit=0.84:attack=5:release=60:level=false"


def mux(ep, video, audio, preset):
    final = os.path.join(ep.dir, "out", f"{ep.slug}_{preset}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", _loudnorm_filter(audio), "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    return final


def dub_langs(ep):
    """Languages with a fitted dub track (voice/<lang>/timings.json)."""
    vd = os.path.join(ep.dir, "voice")
    return sorted(d for d in os.listdir(vd) if os.path.exists(os.path.join(vd, d, "timings.json"))) if os.path.isdir(vd) else []


def subtitle_cues(ep):
    """{lang: [(start, end, text)]} for the primary language ('ar') and every dub."""
    from .timeline import cues
    out = {"ar": cues([p.words for p in ep.paras])}
    for lang in dub_langs(ep):
        tm = json.load(open(os.path.join(ep.dir, "voice", lang, "timings.json"), encoding="utf-8"))["paragraphs"]
        out[lang] = cues([[(w["w"], w["s"], w["e"]) for w in tm[p.id]["words"]] for p in ep.paras if p.id in tm])
    return out


def export_audio(ep, audio, preset, lang):
    """A dub track for YouTube's multi-language audio: same length as the video, loudness-matched."""
    path = os.path.join(ep.dir, "out", f"{ep.slug}_{preset}.{lang}.m4a")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", audio, "-af", _loudnorm_filter(audio), "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", path], check=True)
    return path


def export_meta(ep):
    """Per-language SRT captions, subs.json for the review player, and the YouTube chapter list."""
    from .timeline import to_srt
    out = os.path.join(ep.dir, "out"); os.makedirs(out, exist_ok=True)
    cs = subtitle_cues(ep)
    for lang, c in cs.items():
        with open(os.path.join(out, f"{ep.slug}.{lang}.srt"), "w", encoding="utf-8") as f:
            f.write(to_srt(c))
    with open(os.path.join(out, "subs.json"), "w", encoding="utf-8") as f:
        json.dump(cs, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out, "chapters.txt"), "w", encoding="utf-8") as f:
        f.write(ep.youtube_chapters() + "\n")