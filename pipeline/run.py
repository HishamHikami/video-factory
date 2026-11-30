#!/usr/bin/env python3
"""Everyday-engineering video factory — one entry point for every stage.

  python pipeline/run.py all [--topic X] [--no-deliver] [--commit]   # everything, locally (uses `claude` CLI)
  python pipeline/run.py pick [--topic X]          # choose next pending topic -> episodes/<slug>/topic.json
  python pipeline/run.py check-script <slug>       # validate script.json (beats, CTA, length)
  python pipeline/run.py voice <slug>              # ElevenLabs TTS + word timings (cached)
  python pipeline/run.py stills <slug> [--scene N] [--synthetic]   # review stills + metrics
  python pipeline/run.py lint <slug>               # static style checks on scenes.py
  python pipeline/run.py render <slug>             # full render + SFX + mux -> episodes/<slug>/out/<slug>.mp4
  python pipeline/run.py deliver <slug>            # Telegram sendVideo with caption + hashtags
  python pipeline/run.py done <slug>               # mark topic done in topics.yml
  python pipeline/run.py notify "message"          # Telegram text message (errors)
  python pipeline/run.py current                   # print slug of the episode in progress

The creative steps (writing script.json and scenes.py, reviewing stills) are done by Claude:
in CI by anthropics/claude-code-action, locally by the `claude` CLI (see prompts/).
"""
import argparse
import base64
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import yaml  # noqa: E402
import requests  # noqa: E402

TOPICS = os.path.join(ROOT, "topics.yml")
EPISODES = os.path.join(ROOT, "episodes")
CURRENT = os.path.join(EPISODES, ".current")
CTA = "تابعنا عشان تعرف الهندسة اللي ورا الأشياء اليومية"
MODEL = "eleven_multilingual_v2"
MIN_S, MAX_S = 25.0, 35.0
VOICE_SETTINGS = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True}


def log(*a):
    print("[factory]", *a, flush=True)


def fail(msg):
    print(f"[factory] ERROR: {msg}", file=sys.stderr, flush=True)
    sys.exit(1)


def ep_dir(slug):
    return os.path.join(EPISODES, slug)


def gh_output(**kw):
    p = os.environ.get("GITHUB_OUTPUT")
    if p:
        with open(p, "a") as f:
            for k, v in kw.items():
                f.write(f"{k}={v}\n")


# ================================================================== topics
def load_topics():
    with open(TOPICS, encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_topics(data):
    hdr = "".join(l for l in open(TOPICS, encoding="utf-8") if l.startswith("#"))
    with open(TOPICS, "w", encoding="utf-8") as f:
        f.write(hdr)
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False, width=200)


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "topic-" + hashlib.md5(s.encode()).hexdigest()[:6]


def cmd_pick(args):
    data = load_topics()
    topics = data["topics"]
    t = None
    if args.topic:
        q = args.topic.strip().lower()
        for x in topics:
            if q in (x["slug"], x["en"].lower(), x.get("ar", "")):
                t = x; break
        if t is None:
            t = {"slug": slugify(args.topic), "en": args.topic.strip(), "ar": "", "status": "pending"}
            topics.append(t); save_topics(data)
            log(f"topic '{args.topic}' not in topics.yml — added as {t['slug']}")
    else:
        t = next((x for x in topics if x.get("status") != "done"), None)
        if t is None:
            fail("no pending topics left in topics.yml — add more")
    d = ep_dir(t["slug"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "topic.json"), "w", encoding="utf-8") as f:
        json.dump({k: t.get(k, "") for k in ("slug", "en", "ar", "notes")}, f, ensure_ascii=False, indent=1)
    with open(CURRENT, "w") as f:
        f.write(t["slug"])
    gh_output(slug=t["slug"], en=t["en"])
    log(f"picked: {t['slug']} ({t['en']} / {t.get('ar', '')})")
    print(t["slug"])


def cmd_current(args):
    print(open(CURRENT).read().strip())


def cmd_done(args):
    data = load_topics()
    for x in data["topics"]:
        if x["slug"] == args.slug:
            x["status"] = "done"
            x["done"] = dt.date.today().isoformat()
            save_topics(data); log(f"marked {args.slug} done"); return
    fail(f"{args.slug} not in topics.yml")


# ================================================================== script
def load_script(slug):
    p = os.path.join(ep_dir(slug), "script.json")
    if not os.path.exists(p):
        fail(f"{p} missing — the script step did not run")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _norm(s):
    s = re.sub(r"[ً-ْـ]", "", s)              # strip tashkeel + tatweel
    return re.sub(r"[^\w]", "", s)


def cmd_check_script(args):
    s = load_script(args.slug)
    beats = s.get("beats", [])
    errs = []
    if not 4 <= len(beats) <= 6:
        errs.append(f"need 4–6 beats, got {len(beats)}")
    if beats and _norm(CTA) not in _norm(beats[-1]["text"]):
        errs.append(f"last beat must end with the CTA «{CTA}»")
    if beats and not _norm(beats[-1]["text"]).endswith(_norm(CTA)):
        errs.append("the CTA must be the LAST line of the last beat")
    words = sum(len(b["text"].split()) for b in beats)
    if not 45 <= words <= 80:
        errs.append(f"script has {words} words; aim for ~55–70 (25–35 s)")
    for k in ("caption", "hashtags"):
        if not s.get(k):
            errs.append(f"missing '{k}'")
    if not 5 <= len(s.get("hashtags", [])) <= 8:
        errs.append("need 5–8 hashtags")
    if errs:
        fail("script.json invalid:\n  - " + "\n  - ".join(errs))
    log(f"script OK: {len(beats)} beats, {words} words")


# ================================================================== voice
def _tts(text):
    key = os.environ.get("ELEVENLABS_API_KEY")
    vid = os.environ.get("ELEVENLABS_VOICE_ID")
    if not key or not vid:
        fail("ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID not set")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128"
    body = {"text": text, "model_id": MODEL, "voice_settings": VOICE_SETTINGS}
    for attempt in range(3):
        r = requests.post(url, json=body, headers={"xi-api-key": key, "Content-Type": "application/json"}, timeout=180)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503) and attempt < 2:
            import time; time.sleep(5 * (attempt + 1)); continue
        fail(f"ElevenLabs HTTP {r.status_code}: {r.text[:300]}")


def _align_words(text, beats_text, alignment):
    """Turn character alignment into word timings, labelled with beat index and using the
    script's own spelling for each word (what the subtitles show)."""
    chars = alignment["characters"]
    st = alignment["character_start_times_seconds"]
    en = alignment["character_end_times_seconds"]
    spoken = []           # (word, start, end)
    cur, cs, ce = "", None, None
    for c, a, b in zip(chars, st, en):
        if c.isspace():
            if cur:
                spoken.append((cur, cs, ce)); cur = ""
            continue
        if not cur:
            cs = a
        cur += c; ce = b
    if cur:
        spoken.append((cur, cs, ce))
    script = [(w, i) for i, bt in enumerate(beats_text) for w in bt.split()]
    if len(spoken) == len(script):
        pairs = list(zip(script, spoken))
    else:   # robust fallback: sequence-align on normalised words
        log(f"word count differs (script {len(script)} vs alignment {len(spoken)}) — aligning")
        sm = difflib.SequenceMatcher(a=[_norm(w) for w, _ in script], b=[_norm(w) for w, *_ in spoken], autojunk=False)
        mapping = {}
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                mapping[blk.a + k] = blk.b + k
        pairs = []
        for i, sw in enumerate(script):
            if i in mapping:
                pairs.append((sw, spoken[mapping[i]]))
            else:  # interpolate from neighbours
                prev = pairs[-1][1] if pairs else ("", 0.0, 0.0)
                pairs.append((sw, ("", prev[2], prev[2] + 0.2)))
    words = [{"w": w, "s": round(s, 3), "e": round(e, 3), "beat": bi} for (w, bi), (_, s, e) in pairs]
    return words


def _probe_dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def cmd_voice(args):
    s = load_script(args.slug)
    beats_text = [b["text"] for b in s["beats"]]
    text = " ".join(beats_text)
    vdir = os.path.join(ep_dir(args.slug), "voice"); os.makedirs(vdir, exist_ok=True)
    tpath, mp3 = os.path.join(vdir, "timings.json"), os.path.join(vdir, "voice.mp3")
    key = hashlib.sha256(json.dumps([text, os.environ.get("ELEVENLABS_VOICE_ID", ""), MODEL, VOICE_SETTINGS],
                                    ensure_ascii=False).encode()).hexdigest()[:16]
    if os.path.exists(tpath) and os.path.exists(mp3) and not args.force:
        old = json.load(open(tpath, encoding="utf-8"))
        if old.get("hash") == key:
            log(f"voice cached ({old['duration']:.2f}s) — no ElevenLabs call"); return
    log(f"ElevenLabs TTS: {len(text)} characters")
    res = _tts(text)
    raw = os.path.join(vdir, "voice_raw.mp3")
    with open(raw, "wb") as f:
        f.write(base64.b64decode(res["audio_base64"]))
    words = _align_words(text, beats_text, res.get("alignment") or res["normalized_alignment"])
    dur = _probe_dur(raw)
    # free length fix: gentle tempo change instead of a second paid TTS call
    speed = 1.0
    if dur > MAX_S - 0.5:
        speed = min(1.15, dur / (MAX_S - 1.0))
    if speed != 1.0:
        log(f"voice is {dur:.1f}s — speeding up x{speed:.3f} with atempo")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter:a", f"atempo={speed:.4f}",
                        "-c:a", "libmp3lame", "-b:a", "128k", mp3], check=True)
        for w in words:
            w["s"] = round(w["s"] / speed, 3); w["e"] = round(w["e"] / speed, 3)
        os.remove(raw)
    else:
        os.replace(raw, mp3)
    dur = _probe_dur(mp3)
    out = {"hash": key, "model": MODEL, "duration": round(dur, 3), "speed": round(speed, 4), "words": words}
    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    total = words[-1]["e"] + 0.9
    log(f"voice: {dur:.2f}s audio, video ≈ {total:.1f}s, {len(words)} words")
    if total > MAX_S + 0.5:
        fail(f"video would be {total:.1f}s (> {MAX_S}s) even after speed-up — shorten script.json and rerun voice")
    if total < MIN_S - 2:
        fail(f"video would be {total:.1f}s (< {MIN_S}s) — lengthen script.json and rerun voice")
    if total < MIN_S:
        log(f"WARNING: {total:.1f}s is a little under {MIN_S}s")


# ================================================================== render
def _episode(slug, synthetic=False):
    from engine.render import Episode
    return Episode(ep_dir(slug), "synthetic" if synthetic else "auto")


FORBIDDEN = [r"\.show_text\(", r"\.text_path\(", r"\.show_glyphs\(", r"ImageDraw", r"\.text\(", r"PangoCairo",
             r"FONT\b", r"Subtitles\("]


def cmd_lint(args):
    p = os.path.join(ep_dir(args.slug), "scenes.py")
    if not os.path.exists(p):
        fail(f"{p} missing — the scenes step did not run")
    src = open(p, encoding="utf-8").read()
    errs = []
    for pat in FORBIDDEN:
        if re.search(pat, src):
            errs.append(f"on-screen text is forbidden (found /{pat}/) — subtitles are added by the engine")
    for m in re.finditer(r"\(\s*([01]?\.\d+|[01])\s*,\s*([01]?\.\d+|[01])\s*,\s*([01]?\.\d+|[01])\s*\)", src):
        r, g, b = (float(x) for x in m.groups())
        if b > r + 0.02 and b > g + 0.02:
            errs.append(f"blue-ish colour literal {m.group(0)} — use the palette (no blue)")
    if re.search(r"\bset_source_rgba?\(\s*0\s*,\s*0\s*,\s*1", src):
        errs.append("pure blue colour")
    if "SCENES" not in src:
        errs.append("scenes.py must define SCENES = [...] (one function per beat)")
    if errs:
        fail("lint failed:\n  - " + "\n  - ".join(errs))
    ep = _episode(args.slug)
    ep.module  # import + scene count check
    log(f"lint OK ({len(ep.beats)} scenes, total {ep.total:.2f}s, timing={ep.timing})")


def cmd_stills(args):
    from engine.render import stills
    cmd_lint(argparse.Namespace(slug=args.slug))
    ep = _episode(args.slug, args.synthetic)
    fracs = tuple(float(x) for x in args.fracs.split(",")) if args.fracs else (0.3, 0.6, 0.9)
    paths, report = stills(ep, fracs, scenes=[int(x) for x in args.scene.split(",")] if args.scene else None)
    for name, m in report.items():
        flags = []
        if m.get("empty"):
            flags.append("EMPTY")
        else:
            ox, oy = m["offset_from_centre"]
            if abs(ox) > 90 or abs(oy) > 160:
                flags.append(f"off-centre ({ox:+d},{oy:+d})")
            if m["blue_pixels"] > 200:
                flags.append(f"BLUE pixels: {m['blue_pixels']}")
        print(f"  {name:18s} centroid={m.get('centroid')} bbox={m.get('bbox')} {' '.join(flags)}")
    print(f"stills: {os.path.join(ep.out, 'stills')}  (contact sheet: contact.png)")


def cmd_render(args):
    from engine.render import full_render, probe
    cmd_lint(argparse.Namespace(slug=args.slug))
    ep = _episode(args.slug)
    if ep.timing != "voice":
        fail("no voice/timings.json — run the voice step first")
    if not (MIN_S - 0.6 <= ep.total <= MAX_S + 0.6):
        fail(f"duration {ep.total:.1f}s outside {MIN_S}-{MAX_S}s")
    log(f"rendering {ep.slug}: {len(ep.beats)} scenes, {ep.total:.2f}s")
    final = full_render(ep, args.workers)
    info = probe(final)
    log(f"done: {final}  ({float(info['format']['duration']):.2f}s, {int(info['format']['size']) / 1e6:.1f} MB)")
    gh_output(video=final)


# ================================================================== telegram
def _tg(method, data=None, files=None, timeout=120):
    tok = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not tok or not os.environ.get("TELEGRAM_CHAT_ID"):
        fail("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set")
    data = dict(data or {}, chat_id=os.environ["TELEGRAM_CHAT_ID"])
    r = requests.post(f"https://api.telegram.org/bot{tok}/{method}", data=data, files=files, timeout=timeout)
    if r.status_code != 200 or not r.json().get("ok"):
        fail(f"Telegram {method} failed: HTTP {r.status_code} {r.text[:300]}")
    return r.json()


def caption_text(s):
    cap = s["caption"].strip()
    tags = " ".join(h if h.startswith("#") else "#" + h for h in s["hashtags"])
    return f"{cap}\n\n{tags}"[:1024]


def cmd_deliver(args):
    s = load_script(args.slug)
    path = os.path.join(ep_dir(args.slug), "out", f"{args.slug}.mp4")
    if not os.path.exists(path):
        fail(f"{path} missing — render first")
    from engine.render import probe
    info = probe(path)
    with open(path, "rb") as f:
        _tg("sendVideo", {"caption": caption_text(s), "supports_streaming": "true", "width": 1080, "height": 1920,
                          "duration": int(round(float(info["format"]["duration"])))},
            files={"video": (f"{args.slug}.mp4", f, "video/mp4")}, timeout=600)
    log("sent to Telegram")


def cmd_notify(args):
    _tg("sendMessage", {"text": args.message[:4000], "disable_web_page_preview": "true"})


# ================================================================== all (local one-shot)
def _claude(prompt_file, slug, extra_tools):
    if not shutil.which("claude"):
        fail("`claude` CLI not found — install Claude Code or write the files by hand")
    tpl = open(os.path.join(ROOT, "pipeline", "prompts", prompt_file), encoding="utf-8").read()
    topic = json.load(open(os.path.join(ep_dir(slug), "topic.json"), encoding="utf-8"))
    prompt = tpl.replace("{slug}", slug).replace("{en}", topic["en"]).replace("{ar}", topic.get("ar", ""))
    tools = "Read,Write,Edit,Glob,Grep," + extra_tools
    subprocess.run(["claude", "-p", prompt, "--allowedTools", tools, "--max-turns", "80"], cwd=ROOT, check=True)


def cmd_all(args):
    cmd_pick(argparse.Namespace(topic=args.topic))
    slug = open(CURRENT).read().strip()
    d = ep_dir(slug)
    if not os.path.exists(os.path.join(d, "script.json")):
        _claude("script.md", slug, "Bash(python pipeline/run.py check-script:*)")
    cmd_check_script(argparse.Namespace(slug=slug))
    cmd_voice(argparse.Namespace(slug=slug, force=False))
    if not os.path.exists(os.path.join(d, "scenes.py")):
        _claude("scenes.md", slug, "Bash(python pipeline/run.py stills:*),Bash(python pipeline/run.py lint:*)")
    cmd_render(argparse.Namespace(slug=slug, workers=None))
    if not args.no_deliver:
        cmd_deliver(argparse.Namespace(slug=slug))
    cmd_done(argparse.Namespace(slug=slug))
    if args.commit:
        subprocess.run(["git", "add", d, TOPICS], cwd=ROOT, check=True)
        subprocess.run(["git", "commit", "-m", f"Episode: {slug}"], cwd=ROOT, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick"); p.add_argument("--topic"); p.set_defaults(fn=cmd_pick)
    p = sub.add_parser("current"); p.set_defaults(fn=cmd_current)
    p = sub.add_parser("check-script"); p.add_argument("slug"); p.set_defaults(fn=cmd_check_script)
    p = sub.add_parser("voice"); p.add_argument("slug"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_voice)
    p = sub.add_parser("lint"); p.add_argument("slug"); p.set_defaults(fn=cmd_lint)
    p = sub.add_parser("stills"); p.add_argument("slug"); p.add_argument("--scene"); p.add_argument("--fracs")
    p.add_argument("--synthetic", action="store_true"); p.set_defaults(fn=cmd_stills)
    p = sub.add_parser("render"); p.add_argument("slug"); p.add_argument("--workers", type=int); p.set_defaults(fn=cmd_render)
    p = sub.add_parser("deliver"); p.add_argument("slug"); p.set_defaults(fn=cmd_deliver)
    p = sub.add_parser("done"); p.add_argument("slug"); p.set_defaults(fn=cmd_done)
    p = sub.add_parser("notify"); p.add_argument("message"); p.set_defaults(fn=cmd_notify)
    p = sub.add_parser("all"); p.add_argument("--topic"); p.add_argument("--no-deliver", action="store_true")
    p.add_argument("--commit", action="store_true"); p.set_defaults(fn=cmd_all)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
