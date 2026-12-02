"""Episode timeline: chapters -> paragraphs -> shots, timed by the voice (or estimated).

episodes/<slug>/episode.json
{
  "slug": "...", "title_ar": "...",
  "chapters": [
    {"num": "٠١", "title_ar": "...", "title_en": "...", "card": true,
     "paragraphs": [{"id": "c1p01", "text": "...", "shot": "seabed_layers", "note": "..."}]}
  ]
}
Consecutive paragraphs that name the same shot id form one continuous shot.

episodes/<slug>/voice/timings.json (written by studio.voice):
  {"duration": s, "paragraphs": {"c1p01": {"start": s, "end": s,
                                            "words": [{"w","s","e"}]}}}
"""
import json
import os
import re

from .config import WORDS_PER_SEC, PARA_GAP, CHAPTER_GAP, SHOT_LEAD, TAIL, PRESETS

PUNCT = ("…", "،", ".", "؟", "!", "؛", ":")


class Para:
    def __init__(self, pid, text, shot, chapter, note="", intent=""):
        self.id, self.text, self.shot, self.chapter, self.note, self.intent = pid, text, shot, chapter, note, intent
        self.start = self.end = 0.0
        self.words = []            # [(w, s, e)] global seconds


class Shot:
    def __init__(self, sid, paras):
        self.id = sid
        self.paras = paras
        self.chapter = paras[0].chapter
        self.start = self.end = 0.0

    @property
    def intent(self):
        """What this shot must make the viewer understand without the narration."""
        return " ".join(p.intent for p in self.paras if p.intent)

    @property
    def d(self):
        return self.end - self.start

    @property
    def words(self):
        return [w for p in self.paras for w in p.words]

    def at(self, needle, nth=0, end=False, default=None):
        """Scene-relative time when the nth word containing `needle` is spoken."""
        hits = [w for w in self.words if needle in w[0]]
        if len(hits) <= nth:
            return default if default is not None else 0.0
        return (hits[nth][2] if end else hits[nth][1]) - self.start

    def beats(self, every=3.0):
        """Beat starts (scene-relative), about every `every` seconds, snapped to word starts and
        preferring the first word of a new sentence/clause. Use one composition change per beat."""
        key = round(every, 3)
        if getattr(self, "_beats", {}).get(key) is None:
            ws = self.words
            cand = [(w[1] - self.start, i > 0 and ws[i - 1][0].endswith(PUNCT)) for i, w in enumerate(ws)]
            out = [0.0]
            while True:
                lo, hi, target = out[-1] + every * 0.75, out[-1] + every * 1.3, out[-1] + every
                c = [(t, p) for t, p in cand if lo <= t <= hi and t < self.d - 1.0]
                if c:
                    pun = [x for x in c if x[1]]
                    pick = min(pun or c, key=lambda x: abs(x[0] - target))[0]
                elif target < self.d - 1.2:
                    pick = target
                else:
                    break
                out.append(pick)
            self._beats = getattr(self, "_beats", {}); self._beats[key] = out
        return self._beats[key]

    def beat(self, t, every=3.0):
        """(index, time into this beat, beat length) for scene time t."""
        b = self.beats(every)
        i = max(0, sum(1 for x in b if x <= t) - 1)
        end = b[i + 1] if i + 1 < len(b) else self.d
        return i, t - b[i], end - b[i]

    def p(self, i):
        """(start, end) of the shot's i-th paragraph, scene-relative."""
        q = self.paras[i]
        return q.start - self.start, q.end - self.start

    def __repr__(self):
        return f"Shot({self.id}, {self.start:.1f}-{self.end:.1f}, {len(self.paras)}p)"


class Episode:
    def __init__(self, folder, timing="auto"):
        self.dir = os.path.abspath(folder)
        self.slug = os.path.basename(self.dir)
        with open(os.path.join(self.dir, "episode.json"), encoding="utf-8") as f:
            self.data = json.load(f)
        self.chapters = self.data["chapters"]
        self.paras = []
        for ci, ch in enumerate(self.chapters):
            for p in ch["paragraphs"]:
                self.paras.append(Para(p["id"], p["text"], p["shot"], ci, p.get("note", ""), p.get("intent", "")))
        tpath = os.path.join(self.dir, "voice", "timings.json")
        if timing == "auto":
            timing = "voice" if os.path.exists(tpath) else "synthetic"
        self.timing = timing
        if timing == "voice":
            with open(tpath, encoding="utf-8") as f:
                self._apply_voice(json.load(f))
        else:
            self._apply_synthetic()
        self._build_shots()

    # ------------------------------------------------------------ timing
    def _apply_synthetic(self, paras=None, start=0.6):
        paras = self.paras if paras is None else paras
        t = start
        prev_ch = paras[0].chapter if paras else 0
        for p in paras:
            if p.chapter != prev_ch:
                t += CHAPTER_GAP; prev_ch = p.chapter
            toks = p.text.split()
            wts = [len(w) + 3 + (6 if w.endswith(PUNCT) else 0) for w in toks]
            dur = len(toks) / WORDS_PER_SEC + 0.35 * sum(w.endswith(PUNCT) for w in toks)
            p.start = t
            for w, wt in zip(toks, wts):
                d = dur * wt / sum(wts)
                p.words.append((w, t, t + d * 0.88)); t += d
            p.end = t
            t += PARA_GAP
        self.audio_end = self.paras[-1].end

    def _apply_voice(self, tm):
        """Real timings where narration exists; estimated timing continues after it (partial previews)."""
        voiced = tm["paragraphs"]
        rest = [p for p in self.paras if p.id not in voiced]
        for p in self.paras:
            if p.id in voiced:
                v = voiced[p.id]
                p.start, p.end = v["start"], v["end"]
                p.words = [(w["w"], w["s"], w["e"]) for w in v["words"]]
        if rest:
            self._apply_synthetic(rest, start=tm["duration"] + CHAPTER_GAP)
        self.audio_end = max(tm["duration"], self.paras[-1].end)
        self.partial_voice = bool(rest)

    def _build_shots(self):
        self.shots = []
        cur = []
        for p in self.paras:
            if cur and (p.shot != cur[-1].shot):
                self.shots.append(Shot(cur[0].shot, cur)); cur = []
            cur.append(p)
        if cur:
            self.shots.append(Shot(cur[0].shot, cur))
        for s in self.shots:
            s.ep = self
        for i, s in enumerate(self.shots):
            s.start = 0.0 if i == 0 else max(self.shots[i - 1].paras[-1].end + 0.05, s.paras[0].start - SHOT_LEAD)
        for i, s in enumerate(self.shots):
            s.end = self.shots[i + 1].start if i + 1 < len(self.shots) else self.audio_end + TAIL
        self.total = self.shots[-1].end
        # chapter starts (for cards + YouTube chapters)
        self.chapter_starts = []
        for ci in range(len(self.chapters)):
            first = next(s for s in self.shots if s.chapter == ci)
            self.chapter_starts.append(first.start)

    # ------------------------------------------------------------ helpers
    def shot_at(self, gt):
        for i, s in enumerate(self.shots):
            if s.start <= gt < s.end:
                return i
        return len(self.shots) - 1

    def frames(self, fps):
        return int(round(self.total * fps))

    def words_at(self, gt, max_words=9):
        """Current subtitle chunk (for burned-in draft subtitles)."""
        for p in self.paras:
            if p.start - 0.1 <= gt <= p.end + 0.3:
                chunks, cur = [], []
                for w in p.words:
                    cur.append(w)
                    if w[0].endswith(PUNCT) or len(cur) >= max_words:
                        chunks.append(cur); cur = []
                if cur:
                    chunks.append(cur)
                for c in chunks:
                    if c[0][1] - 0.1 <= gt <= c[-1][2] + 0.25:
                        return c
        return None

    def srt(self, max_chars=42, max_dur=6.0):
        """SubRip captions for YouTube (primary language, punctuation-aware line breaks)."""
        return to_srt(cues([p.words for p in self.paras], max_chars, max_dur))

    def youtube_chapters(self):
        lines = []
        for ch, t in zip(self.chapters, self.chapter_starts):
            m, s = divmod(int(t), 60)
            lines.append(f"{m}:{s:02d} {ch['title_ar']}")
        lines[0] = "0:00 " + lines[0].split(" ", 1)[1]
        return "\n".join(lines)

    def summary(self):
        rows = [f"{self.slug}: {len(self.chapters)} chapters, {len(self.paras)} paragraphs, "
                f"{len(self.shots)} shots, {self.total / 60:.1f} min ({self.timing} timing)"]
        for s in self.shots:
            rows.append(f"  {s.start:7.1f}s  {s.d:5.1f}s  ch{s.chapter}  {s.id}")
        return "\n".join(rows)


CUE_PUNCT = PUNCT + (",", "?", ";", "—")


def cues(word_lists, max_chars=42, max_dur=6.0):
    """[[(word, start, end), ...] per paragraph] -> [(start, end, text)] subtitle cues, split at punctuation,
    length or duration; a cue never runs into the next one."""
    groups = []
    for ws in word_lists:
        cur = []
        for w in ws:
            cur.append(w)
            text = " ".join(x[0] for x in cur)
            if w[0].endswith(CUE_PUNCT) or len(text) > max_chars or (cur[-1][2] - cur[0][1]) > max_dur:
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
    out = []
    for i, c in enumerate(groups):
        end = c[-1][2] + 0.15
        if i + 1 < len(groups):
            end = min(end, groups[i + 1][0][1] - 0.02)
        out.append((round(c[0][1], 3), round(end, 3), " ".join(x[0] for x in c)))
    return out


def to_srt(cs):
    def ts(x):
        h, r = divmod(x, 3600); m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
    return "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(cs, 1))
