"""ElevenLabs narration for long-form episodes.

One TTS call per chapter (natural prosody, few calls), with the neighbouring chapters passed as
previous_text / next_text for continuity. The character alignment is turned into word timings,
words are mapped back to paragraphs, and the chapters are stitched into one voice.wav with
controlled pauses between paragraphs and chapters. Results are cached per chapter by text hash,
so re-running after editing one paragraph only pays for that chapter.
"""
import base64
import difflib
import hashlib
import json
import os
import re
import time

import numpy as np
import requests

from engine import sfx as sfxmod
from .config import PARA_GAP, CHAPTER_GAP

MODEL = "eleven_multilingual_v2"
SETTINGS = {"stability": 0.5, "similarity_boost": 0.8, "style": 0.1, "use_speaker_boost": True}
SR = sfxmod.SR
LEAD = 0.6


def _norm(s):
    return re.sub(r"[^\w]", "", re.sub(r"[ً-ْـ]", "", s))


def voice_for(ep, ci):
    """Voice of chapter ci: chapter 'voice_id' > episode 'voice_id' > $ELEVENLABS_VOICE_ID."""
    vid = ep.chapters[ci].get("voice_id") or ep.data.get("voice_id") or os.environ.get("ELEVENLABS_VOICE_ID")
    if not vid:
        raise SystemExit("no voice: set 'voice_id' in episode.json or $ELEVENLABS_VOICE_ID")
    return vid


def _tts(text, prev_text, next_text, vid):
    key = os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected"
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128"
    body = {"text": text, "model_id": MODEL, "voice_settings": SETTINGS}
    if prev_text:
        body["previous_text"] = prev_text
    if next_text:
        body["next_text"] = next_text
    for attempt in range(4):
        r = requests.post(url, json=body, headers={"xi-api-key": key}, timeout=300)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503) and attempt < 3:
            time.sleep(8 * (attempt + 1)); continue
        raise SystemExit(f"ElevenLabs HTTP {r.status_code}: {r.text[:300]}")


def _spoken_words(al):
    out, cur, cs, ce = [], "", None, None
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur:
                out.append((cur, cs, ce)); cur = ""
            continue
        if not cur:
            cs = a
        cur += c; ce = b
    if cur:
        out.append((cur, cs, ce))
    return out


def _map_words(script_words, spoken):
    """script_words: [(word, para_id)] -> [(word, para_id, s, e)] using the spoken timings."""
    if len(script_words) == len(spoken):
        return [(w, pid, s, e) for (w, pid), (_, s, e) in zip(script_words, spoken)]
    sm = difflib.SequenceMatcher(a=[_norm(w) for w, _ in script_words], b=[_norm(w) for w, *_ in spoken], autojunk=False)
    m = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k] = blk.b + k
    out, last = [], 0.0
    for i, (w, pid) in enumerate(script_words):
        if i in m:
            _, s, e = spoken[m[i]]; last = e
        else:
            s, e = last, last + 0.15; last = e
        out.append((w, pid, s, e))
    return out


def generate(ep, force=False, only=None):
    """TTS every chapter (or only the chapter indexes in `only`), then stitch every chapter that has
    audio, in order from chapter 0 up to the first missing one. Paragraphs without voice keep
    estimated timing, so partial narration can be previewed in a draft."""
    vdir = os.path.join(ep.dir, "voice"); os.makedirs(vdir, exist_ok=True)
    chapters = []
    for ci, ch in enumerate(ep.chapters):
        vid = voice_for(ep, ci)
        paras = ch["paragraphs"]
        text = " ".join(p["text"] for p in paras)
        prev_t = ep.chapters[ci - 1]["paragraphs"][-1]["text"] if ci else None
        next_t = ep.chapters[ci + 1]["paragraphs"][0]["text"] if ci + 1 < len(ep.chapters) else None
        h = hashlib.sha256(json.dumps([text, prev_t, next_t, vid, MODEL, SETTINGS], ensure_ascii=False).encode()).hexdigest()[:16]
        mp3, js = os.path.join(vdir, f"ch{ci:02d}.mp3"), os.path.join(vdir, f"ch{ci:02d}.json")
        cached = os.path.exists(js) and os.path.exists(mp3) and json.load(open(js, encoding="utf-8")).get("hash") == h
        if only is not None and ci not in only:
            if not cached:
                break                                # stitch only a contiguous voiced prefix
            print(f"  chapter {ci}: cached")
        elif cached and not force:
            print(f"  chapter {ci}: cached")
        else:
            print(f"  chapter {ci}: TTS {len(text)} chars")
            res = _tts(text, prev_t, next_t, vid)
            with open(mp3, "wb") as f:
                f.write(base64.b64decode(res["audio_base64"]))
            sw = [(w, p["id"]) for p in paras for w in p["text"].split()]
            words = _map_words(sw, _spoken_words(res.get("alignment") or res["normalized_alignment"]))
            json.dump({"hash": h, "words": words}, open(js, "w", encoding="utf-8"), ensure_ascii=False)
        chapters.append((mp3, json.load(open(js, encoding="utf-8"))["words"], [p["id"] for p in paras]))
    assemble(ep, chapters)


VOICE_RMS_DB = -24.0     # every paragraph is levelled to this speech loudness (gated RMS, dBFS)


def speech_rms_db(x, win=0.05):
    """Loudness of the spoken parts only: RMS over 50 ms frames louder than 1/10 of the loudest ones."""
    n = int(win * SR)
    if len(x) < n:
        return None
    fr = x[:len(x) // n * n].reshape(-1, n)
    r = np.sqrt((fr.astype(np.float64) ** 2).mean(1))
    top = np.percentile(r, 95)
    if top <= 1e-6:
        return None
    sp = r[r > top * 0.1]
    return 20 * np.log10(np.sqrt((sp ** 2).mean()) + 1e-12)


def level(x, target=VOICE_RMS_DB, max_gain_db=36.0):
    db = speech_rms_db(x)
    if db is None:
        return x
    y = x * 10 ** (min(max_gain_db, target - db) / 20)
    a, k = np.abs(y), 0.8                         # soft knee: tames the odd boosted plosive, no hard clipping
    over = a > k
    y[over] = np.sign(y[over]) * (k + (1 - k) * np.tanh((a[over] - k) / (1 - k)))
    return y


def assemble(ep, chapters):
    """Stitch chapter audio into voice.wav with controlled pauses; write timings.json."""
    pieces, timings, t = [np.zeros(int(LEAD * SR))], {}, LEAD
    for ci, (mp3, words, pids) in enumerate(chapters):
        audio = sfxmod.decode_audio(mp3)
        if ci:
            pieces.append(np.zeros(int(CHAPTER_GAP * SR))); t += CHAPTER_GAP
        by = {pid: [w for w in words if w[1] == pid] for pid in pids}
        # cut points: middle of the natural gap between consecutive paragraphs
        cuts = [0.0]
        for a, b in zip(pids, pids[1:]):
            cuts.append((by[a][-1][3] + by[b][0][2]) / 2 if by[a] and by[b] else cuts[-1])
        cuts.append(len(audio) / SR)
        for k, pid in enumerate(pids):
            c0, c1 = cuts[k], cuts[k + 1]
            seg_ = level(audio[int(c0 * SR):int(c1 * SR)])   # TTS calls come back at very different levels
            ws = [{"w": w, "s": round(t + s - c0, 3), "e": round(t + e - c0, 3)} for (w, _, s, e) in by[pid]]
            timings[pid] = {"start": ws[0]["s"] if ws else t, "end": ws[-1]["e"] if ws else t, "words": ws}
            pieces.append(seg_); t += len(seg_) / SR
            if k + 1 < len(pids):
                pieces.append(np.zeros(int(PARA_GAP * SR))); t += PARA_GAP
    voice = np.concatenate(pieces)
    sfxmod.write_wav(os.path.join(ep.dir, "voice", "voice.wav"), voice)
    with open(os.path.join(ep.dir, "voice", "timings.json"), "w", encoding="utf-8") as f:
        json.dump({"duration": round(len(voice) / SR, 3), "paragraphs": timings}, f, ensure_ascii=False, indent=0)
    print(f"  voice: {len(voice) / SR / 60:.2f} min")


# ------------------------------------------------------------------ dubbed language tracks (e.g. English)
DUB_GAP = 0.25        # keep at least this much silence before the next paragraph's slot
DUB_MAX_TEMPO = 1.12  # never speed a line up more than this


def dub_data(ep, lang):
    p = os.path.join(ep.dir, f"{lang}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def generate_dub(ep, lang="en", force=False):
    """TTS the translated script, then fit it onto the primary timeline.
    First pass: one call per chapter (cached). After that, a paragraph whose text changed is re-voiced
    on its own (with its neighbours as context), so a rewrite costs only that paragraph."""
    d = dub_data(ep, lang)
    if not d:
        raise SystemExit(f"no {lang}.json in {ep.dir}")
    vid, tx = d["voice_id"], d["paragraphs"]
    vdir = os.path.join(ep.dir, "voice", lang); os.makedirs(vdir, exist_ok=True)
    texts = [[(p["id"], tx.get(p["id"])) for p in ch["paragraphs"]] for ch in ep.chapters]
    missing = [pid for ch in texts for pid, t in ch if not t]
    if missing:
        raise SystemExit(f"{lang}.json is missing paragraphs: {missing[:5]}")
    flat = [x for ch in texts for x in ch]
    items, paid = [], 0
    for ci, paras in enumerate(texts):
        text = " ".join(t for _, t in paras)
        prev_t = texts[ci - 1][-1][1] if ci else None
        next_t = texts[ci + 1][0][1] if ci + 1 < len(texts) else None
        mp3, js = os.path.join(vdir, f"ch{ci:02d}.mp3"), os.path.join(vdir, f"ch{ci:02d}.json")
        if force or not (os.path.exists(js) and os.path.exists(mp3)):
            print(f"  {lang} chapter {ci}: TTS {len(text)} chars"); paid += len(text)
            res = _tts(text, prev_t, next_t, vid)
            with open(mp3, "wb") as f:
                f.write(base64.b64decode(res["audio_base64"]))
            sw = [(w, pid) for pid, t in paras for w in t.split()]
            words = _map_words(sw, _spoken_words(res.get("alignment") or res["normalized_alignment"]))
            json.dump({"words": words}, open(js, "w", encoding="utf-8"), ensure_ascii=False)
        words = json.load(open(js, encoding="utf-8"))["words"]
        for pid, t in paras:
            ws = [w for w in words if w[1] == pid]
            if " ".join(w[0] for w in ws) == " ".join(t.split()):
                items.append((pid, mp3, ws)); continue
            k = [q for q, _ in flat].index(pid)          # this paragraph was rewritten: voice it alone
            pv, nx = (flat[k - 1][1] if k else None), (flat[k + 1][1] if k + 1 < len(flat) else None)
            h = hashlib.sha256(json.dumps([t, pv, nx, vid, MODEL, SETTINGS], ensure_ascii=False).encode()).hexdigest()[:16]
            pm, pj = os.path.join(vdir, f"{pid}.mp3"), os.path.join(vdir, f"{pid}.json")
            if not (os.path.exists(pj) and os.path.exists(pm) and json.load(open(pj, encoding="utf-8")).get("hash") == h):
                print(f"  {lang} {pid}: TTS {len(t)} chars"); paid += len(t)
                res = _tts(t, pv, nx, vid)
                with open(pm, "wb") as f:
                    f.write(base64.b64decode(res["audio_base64"]))
                pw = _map_words([(w, pid) for w in t.split()], _spoken_words(res.get("alignment") or res["normalized_alignment"]))
                json.dump({"hash": h, "words": pw}, open(pj, "w", encoding="utf-8"), ensure_ascii=False)
            items.append((pid, pm, json.load(open(pj, encoding="utf-8"))["words"]))
    print(f"  {lang}: {paid} characters sent to ElevenLabs this run")
    return fit_dub(ep, lang, items)


def _tempo(x, r):
    """Speed audio up by r (pitch kept) with ffmpeg's atempo."""
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, "a.wav"), os.path.join(td, "b.wav")
        sfxmod.write_wav(a, x)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a, "-filter:a", f"atempo={r:.4f}", "-ar", str(SR), b], check=True)
        return sfxmod.decode_audio(b)


def _tighten(audio, ws, c0, c1, room, floor=0.3):
    """Cut [c0, c1] out of audio; if it is longer than `room`, shorten the longest pauses between words
    (never below `floor` seconds), cutting from the middle of each pause. Returns (clip, words re-timed to it)."""
    gaps = [(i, ws[i + 1][2] - ws[i][3]) for i in range(len(ws) - 1)]
    excess = (c1 - c0) - room
    cut = {}
    if excess > 0:
        lo, hi = floor, max([g for _, g in gaps] + [floor])
        for _ in range(30):                          # binary search the cap that removes exactly `excess`
            mid = (lo + hi) / 2
            if sum(max(0.0, g - mid) for _, g in gaps) > excess:
                lo = mid
            else:
                hi = mid
        cap = max(floor, hi)
        cut = {i: g - cap for i, g in gaps if g > cap}
    pieces, shift, out_ws, pos = [], 0.0, [], c0
    for i, (w, pid, s, e) in enumerate(ws):
        out_ws.append((w, pid, s - c0 - shift, e - c0 - shift))
        if i in cut:
            g0 = e + (ws[i + 1][2] - e - cut[i]) / 2      # keep the pause's edges, drop its middle
            pieces.append(audio[int(pos * SR):int(g0 * SR)])
            pos = g0 + cut[i]; shift += cut[i]
    pieces.append(audio[int(pos * SR):int(c1 * SR)])
    clip = np.concatenate(pieces)
    n = int(0.02 * SR)                               # drop trailing silence the aligner counted as speech
    if len(clip) > 4 * n:
        fr = np.sqrt((clip[:len(clip) // n * n].reshape(-1, n) ** 2).mean(1))
        loud = np.where(fr > fr.max() * 0.03)[0]
        if len(loud):
            end = min(len(clip), (loud[-1] + 1) * n + int(0.12 * SR))
            clip = clip[:end]
            lim = end / SR
            out_ws = [(w, p, min(s, lim), min(e, lim)) for (w, p, s, e) in out_ws]
    return clip, out_ws


def fit_dub(ep, lang, chapters):
    """Place every translated paragraph where the primary paragraph starts (the picture is cut to the
    primary narration), speeding a line up by at most DUB_MAX_TEMPO when it would run into the next one.
    Writes voice/<lang>/voice.wav (same length as voice/voice.wav) and voice/<lang>/timings.json."""
    prim = json.load(open(os.path.join(ep.dir, "voice", "timings.json"), encoding="utf-8"))
    pp, total = prim["paragraphs"], prim["duration"]
    order = [p["id"] for ch in ep.chapters for p in ch["paragraphs"]]
    starts = {pid: pp[pid]["start"] for pid in order}
    out = np.zeros(int((total + 2.0) * SR))
    timings, report = {}, []
    cache = {}
    for pid, mp3, ws in chapters:
        if mp3 not in cache:
            cache = {mp3: sfxmod.decode_audio(mp3)}
        audio = cache[mp3]
        if True:
            if not ws:
                continue
            c0, c1 = max(0.0, ws[0][2] - 0.06), min(len(audio) / SR, ws[-1][3] + 0.15)
            k = order.index(pid)
            t = starts[pid] - 0.06
            nxt = starts[order[k + 1]] if k + 1 < len(order) else total + 1.5
            room = nxt - DUB_GAP - t
            clip, ws = _tighten(audio, ws, c0, c1, room)
            clip = level(clip); c0 = 0.0
            r = 1.0
            if len(clip) / SR > room:
                r = min(DUB_MAX_TEMPO, (len(clip) / SR) / room)
                clip = _tempo(clip, r)
            over = len(clip) / SR - room
            if r > 1.001 or over > 0:
                report.append((pid, round(r, 3), round(max(0.0, over), 2)))
            a = int(t * SR); b = min(len(out), a + len(clip))
            out[a:b] += clip[:b - a]
            tw = [{"w": w, "s": round(t + (s - c0) / r, 3), "e": round(t + (e - c0) / r, 3)} for (w, _, s, e) in ws]
            timings[pid] = {"start": tw[0]["s"], "end": tw[-1]["e"], "words": tw}
    out = out[:int(total * SR)]
    vdir = os.path.join(ep.dir, "voice", lang)
    sfxmod.write_wav(os.path.join(vdir, "voice.wav"), out)
    json.dump({"duration": round(total, 3), "paragraphs": timings}, open(os.path.join(vdir, "timings.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=0)
    sped = [x for x in report if x[1] > 1.001]
    overs = [x for x in report if x[2] > 0]
    print(f"  {lang}: {len(timings)} paragraphs placed; {len(sped)} sped up (max {max([x[1] for x in sped], default=1.0)}x);"
          f" {len(overs)} still run long: {overs}")
    return report
