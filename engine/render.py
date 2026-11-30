"""Episode renderer.

An episode folder (episodes/<slug>/) contains:
    script.json       beats (text), caption, hashtags          <- written by Claude
    voice/voice.mp3   ElevenLabs voiceover                      <- pipeline (voice step)
    voice/timings.json  word + beat timings                     <- pipeline (voice step)
    scenes.py         SCENES = [fn, ...] one per beat, optional sfx(track, beats)  <- Claude
    out/              renders (git-ignored)

Scene functions have the signature  fn(ctx, t, d, b)
    t  seconds since the scene started, d  scene duration, b  the Beat (timings, words).
They draw in screen space on top of the sand background; subtitles + progress bar are added here.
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

from .palette import W, H, FPS, CX, CY, BG, BG2, INK, TERRA
from .iso import ease, seg, np_to_surface
from .subtitles import Subtitles, chunk_words, synthetic_words
from . import sfx as sfxmod

FADE = 0.25            # cross-fade of scene content (in/out) — reference value
LEAD = 0.15            # the picture changes this long before the beat's first word
TAIL = 0.9             # silence kept after the last word
FFMPEG_V = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-level", "4.2"]


# ---------------------------------------------------------------- background / progress
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - CX) / 900) ** 2 + ((yy - 860) / 1100) ** 2)
    k = np.clip(1 - d, 0, 1) ** 1.4
    c = np.array(BG)[None, None, :] * (1 - k[..., None]) + np.array(BG2)[None, None, :] * k[..., None]
    c = c * 255 + np.random.default_rng(1).normal(0, 1.2, (H, W, 1))
    c = np.clip(c, 0, 255).astype(np.uint8)
    return np_to_surface(np.dstack([c, np.full((H, W), 255, np.uint8)]))


def progress(ctx, gt, total):
    """8 px terracotta bar at the very bottom, filling left -> right."""
    p = gt / total
    ctx.set_source_rgba(*INK, 0.12); ctx.rectangle(0, H - 8, W, 8); ctx.fill()
    ctx.set_source_rgba(*TERRA, 0.95); ctx.rectangle(0, H - 8, W * p, 8); ctx.fill()


# ---------------------------------------------------------------- beats
class Beat:
    def __init__(self, index, start, end, text, words, voice_start=None, voice_end=None):
        self.index, self.start, self.end, self.text = index, start, end, text
        self.d = end - start
        self.words = words                      # [(word, global_start, global_end)]
        self.voice_start = start if voice_start is None else voice_start
        self.voice_end = end if voice_end is None else voice_end

    def at(self, needle, default=None, rel=True, end=False, nth=0):
        """Time when the first word containing `needle` is spoken (relative to scene start by
        default). Use it to sync visuals to speech:  p = ease(seg(t, b.at("ينقفل"), b.at("ينقفل")+0.4))"""
        hits = [w for w in self.words if needle in w[0]]
        if len(hits) <= nth:
            if default is None:
                return (self.voice_start - self.start) if rel else self.voice_start
            return default
        w = hits[nth]
        g = w[2] if end else w[1]
        return g - self.start if rel else g

    def __repr__(self):
        return f"Beat({self.index}, {self.start:.2f}-{self.end:.2f}, {self.text[:30]!r})"


def _snap(t):
    return round(t * FPS) / FPS


class Episode:
    def __init__(self, folder, timing="auto"):
        self.dir = os.path.abspath(folder)
        self.slug = os.path.basename(self.dir.rstrip("/"))
        with open(os.path.join(self.dir, "script.json"), encoding="utf-8") as f:
            self.script = json.load(f)
        self.texts = [b["text"] for b in self.script["beats"]]
        tpath = os.path.join(self.dir, "voice", "timings.json")
        if timing == "auto":
            timing = "voice" if os.path.exists(tpath) else "synthetic"
        self.timing = timing
        if timing == "voice":
            with open(tpath, encoding="utf-8") as f:
                self.timings = json.load(f)
            self._beats_from_voice()
        else:
            self.timings = None
            self._beats_synthetic()
        self.subs = Subtitles(self.chunked)
        self._mod = None

    # -- timing
    def _beats_from_voice(self):
        tm = self.timings
        words = tm["words"]
        vb = []
        for i in range(len(self.texts)):
            ws = [w for w in words if w["beat"] == i]
            if not ws:
                raise ValueError(f"beat {i} has no words in timings.json")
            vb.append((ws[0]["s"], ws[-1]["e"], ws))
        bounds = [0.0]
        for i in range(1, len(vb)):
            prev_end, vs = vb[i - 1][1], vb[i][0]
            bounds.append(_snap(max(prev_end + 0.02, vs - LEAD)))
        total = _snap(max(vb[-1][1] + TAIL, tm.get("duration", 0) + 0.3))
        bounds.append(total)
        self.total = total
        self.beats = []
        for i, (vs, ve, ws) in enumerate(vb):
            self.beats.append(Beat(i, bounds[i], bounds[i + 1], self.texts[i],
                                   [(w["w"], w["s"], w["e"]) for w in ws], vs, ve))
        self.chunked = chunk_words([(w["w"], w["s"], w["e"]) for w in words])

    def _beats_synthetic(self):
        """No voice yet: estimate durations (or use `preview_dur` from script.json)."""
        t = 0.0
        spans = []
        for b in self.script["beats"]:
            d = b.get("preview_dur") or round(0.6 + 0.075 * len(b["text"]), 1)
            spans.append((t, t + d, b["text"])); t += d
        self.total = t
        self.chunked = synthetic_words(spans)
        self.beats = []
        for i, (a, e, s) in enumerate(spans):
            ws = [(w[0], w[1], w[2]) for w in self.chunked if a <= w[1] < e]
            self.beats.append(Beat(i, a, e, s, ws, ws[0][1] if ws else a, ws[-1][2] if ws else e))

    # -- scenes module
    @property
    def module(self):
        if self._mod is None:
            path = os.path.join(self.dir, "scenes.py")
            root = os.path.dirname(os.path.dirname(self.dir))
            if root not in sys.path:
                sys.path.insert(0, root)
            spec = importlib.util.spec_from_file_location(f"episode_{self.slug}", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if len(mod.SCENES) != len(self.beats):
                raise ValueError(f"scenes.py has {len(mod.SCENES)} scenes but script has {len(self.beats)} beats")
            self._mod = mod
        return self._mod

    @property
    def out(self):
        p = os.path.join(self.dir, "out"); os.makedirs(p, exist_ok=True); return p


# ---------------------------------------------------------------- frame
_BGS = None


def _bg():
    global _BGS
    if _BGS is None:
        _BGS = make_bg()
    return _BGS


def render_content(ep, i, t, surf):
    fn = ep.module.SCENES[i]
    b = ep.beats[i]
    ctx = cairo.Context(surf)
    fn(ctx, t, b.d, b)
    return ctx


def render_frame(ep, i, t, surf):
    b = ep.beats[i]
    n = len(ep.beats)
    gt = b.start + t
    ctx = cairo.Context(surf)
    ctx.set_source_surface(_bg(), 0, 0); ctx.paint()
    ctx.push_group()
    ep.module.SCENES[i](ctx, t, b.d, b)
    content = ctx.pop_group()
    fin = 1.0 if i == 0 else seg(t, 0, FADE)
    fout = 1.0 if i == n - 1 else 1 - seg(t, b.d - FADE, b.d)
    ctx.set_source(content); ctx.paint_with_alpha(ease(min(fin, fout)))
    ep.subs.draw(ctx, gt)
    progress(ctx, gt, ep.total)
    surf.flush()
    return surf


# ---------------------------------------------------------------- self-check metrics
def analyze_content(ep, i, t):
    """Render only the scene content (transparent bg) and measure it, so the reviewer can spot
    off-centre objects, collisions with the subtitle pill and any blue-ish colour."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    render_content(ep, i, t, surf)
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    alpha = a[..., 3].astype(np.float64) / 255
    res = {}
    if alpha.sum() < 50:
        return {"empty": True}
    ys, xs = np.nonzero(alpha > 0.1)
    res["bbox"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    yy, xx = np.mgrid[0:H, 0:W]
    m = alpha * (alpha > 0.1)
    # centroid of the "solid" content only (ignore full-frame illustrations: weight inner area)
    res["centroid"] = [round(float((xx * m).sum() / m.sum())), round(float((yy * m).sum() / m.sum()))]
    res["offset_from_centre"] = [res["centroid"][0] - CX, res["centroid"][1] - CY]
    res["coverage"] = round(float((alpha > 0.1).mean()), 3)
    # blue check (un-premultiply)
    rgb = a[..., [2, 1, 0]].astype(np.float64)
    sel = alpha > 0.5
    r, g, bl = (rgb[..., k][sel] / alpha[sel] for k in range(3))
    blue = (bl > r + 12) & (bl > g + 12)
    res["blue_pixels"] = int(blue.sum())
    return res


def stills(ep, fracs=(0.3, 0.6, 0.9), scenes=None, contact=True, analyze=True):
    """Render review stills: out/stills/scene{N}_{pct}.png + contact.png + metrics.json."""
    from PIL import Image
    d = os.path.join(ep.out, "stills"); os.makedirs(d, exist_ok=True)
    report, paths = {}, []
    for i, b in enumerate(ep.beats):
        if scenes and (i + 1) not in scenes:
            continue
        for fr in fracs:
            t = b.d * fr
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            render_frame(ep, i, t, surf)
            p = os.path.join(d, f"scene{i + 1}_{int(round(fr * 100))}.png")
            surf.write_to_png(p); paths.append(p)
            if analyze:
                report[os.path.basename(p)] = analyze_content(ep, i, t)
    if contact and paths:
        ims = [Image.open(p).convert("RGB").resize((270, 480)) for p in paths]
        cols = len(fracs)
        rows = math.ceil(len(ims) / cols)
        sheet = Image.new("RGB", (270 * cols + 8 * (cols - 1), 480 * rows + 8 * (rows - 1)), (60, 50, 44))
        for k, im in enumerate(ims):
            sheet.paste(im, ((k % cols) * 278, (k // cols) * 488))
        sheet.save(os.path.join(d, "contact.png"))
    with open(os.path.join(d, "metrics.json"), "w") as f:
        json.dump(report, f, indent=1)
    return paths, report


# ---------------------------------------------------------------- video
def _frame_range(ep, i):
    b = ep.beats[i]
    return round(b.start * FPS), round(b.end * FPS)


def _render_scene_worker(args):
    folder, timing, i = args
    ep = Episode(folder, timing)
    f0, f1 = _frame_range(ep, i)
    tmp = os.path.join(ep.out, f"scene{i + 1}.tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *FFMPEG_V, "-r", str(FPS), tmp],
                         stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    b = ep.beats[i]
    for k in range(f1 - f0):
        t = (f0 + k) / FPS - b.start
        render_frame(ep, i, t, surf)
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on scene {i + 1}")
    os.replace(tmp, os.path.join(ep.out, f"scene{i + 1}.mp4"))
    return i


def render_video(ep, workers=None):
    """One encoded file per scene (parallel processes, cairo -> ffmpeg pipe), then concat -c copy."""
    n = len(ep.beats)
    workers = workers or min(n, os.cpu_count() or 2)
    jobs = [(ep.dir, ep.timing, i) for i in range(n)]
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        for i in pool.imap_unordered(_render_scene_worker, jobs):
            print(f"  scene {i + 1}/{n} encoded", flush=True)
    lst = os.path.join(ep.out, "concat.txt")
    with open(lst, "w") as f:
        for i in range(n):
            f.write(f"file 'scene{i + 1}.mp4'\n")
    video = os.path.join(ep.out, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", video], check=True)
    return video


def build_audio(ep):
    """SFX track (engine defaults + episode sfx()) mixed under the voice -> out/mix.wav."""
    tr = sfxmod.Track(ep.total)
    # default: soft whoosh on every scene cut
    for b in ep.beats[1:]:
        tr.whoosh(b.start - 0.2)
    fn = getattr(ep.module, "sfx", None)
    if fn:
        fn(tr, ep.beats)
    s = tr.finish()
    sfxmod.write_wav(os.path.join(ep.out, "sfx.wav"), s)
    vpath = os.path.join(ep.dir, "voice", "voice.mp3")
    voice = sfxmod.decode_audio(vpath) if os.path.exists(vpath) else np.zeros(1)
    m = sfxmod.mix(voice, s, ep.total)
    path = os.path.join(ep.out, "mix.wav")
    sfxmod.write_wav(path, m)
    return path


def mux(ep, video, audio):
    final = os.path.join(ep.out, f"{ep.slug}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k", "-t", f"{ep.total:.3f}",
                    "-movflags", "+faststart", final], check=True)
    return final


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_name,width,height,r_frame_rate:format=duration,size",
                          "-of", "json", path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def full_render(ep, workers=None):
    video = render_video(ep, workers)
    audio = build_audio(ep)
    final = mux(ep, video, audio)
    return final
