"""Import an approved script.md into episodes/<slug>/episode.json.

Script format (docs/episodes/<nn>-<slug>/script.md):
  ## N · <Arabic chapter title> (≈m:ss)     chapter header
  <Arabic paragraph>                          narration (one paragraph per line)
  🏷️ <label>                                  on-screen label(s) for the paragraph above
  🎯 <intent>                                 what the viewer must understand from the PICTURE ALONE (mute test)
  🎬 <shot note>                              closes a shot: all paragraphs since the previous 🎬 belong to it
Paragraphs after the last 🎬 of a chapter join that chapter's last shot.

episodes/<slug>/import.json supplies what the script doesn't:
  {"script": "docs/...", "voice_id": "...", "title_ar": "...",
   "chapters": [{"title_en": "...", "shots": ["shot_id", ...]}, ...]}
"""
import json
import os
import re

AR = re.compile(r"[؀-ۿ]")
DIGITS = "٠١٢٣٤٥٦٧٨٩"


def parse(path):
    src = open(path, encoding="utf-8").read().split("## Fact-check table")[0]
    chapters, cur = [], None
    for line in src.splitlines():
        l = line.strip()
        m = re.match(r"^## (\d+) · (.+?) \(", l)
        if m:
            cur = {"n": int(m.group(1)), "title_ar": m.group(2).strip(), "paras": []}
            chapters.append(cur); continue
        if cur is None or not l or l.startswith(("#", "-", "|", "---")):
            continue
        if l.startswith("🏷️"):
            if cur["paras"]:
                cur["paras"][-1].setdefault("labels", []).append(l[2:].strip())
            continue
        if l.startswith("🎯"):
            if cur["paras"]:
                p = cur["paras"][-1]
                p["intent"] = (p.get("intent", "") + " " + l[1:].strip()).strip()
            continue
        if l.startswith("🎬"):
            p = cur["paras"][-1]
            p["note"] = (p.get("note", "") + " " + l[1:].strip()).strip(); p["close"] = True
            continue
        if AR.search(l):
            cur["paras"].append({"text": l})
    for ch in chapters:
        g = 0
        for p in ch["paras"]:
            p["group"] = g
            if p.get("close"):
                g += 1
        last = max([p["group"] for p in ch["paras"] if p.get("close")] or [0])
        for p in ch["paras"]:
            p["group"] = min(p["group"], last)
    return chapters


def build(slug, root):
    epdir = os.path.join(root, "episodes", slug)
    cfg = json.load(open(os.path.join(epdir, "import.json"), encoding="utf-8"))
    chapters = parse(os.path.join(root, cfg["script"]))
    if len(chapters) != len(cfg["chapters"]):
        raise SystemExit(f"script has {len(chapters)} chapters, import.json has {len(cfg['chapters'])}")
    out = {"slug": slug, "title_ar": cfg["title_ar"], "voice_id": cfg.get("voice_id"), "script": cfg["script"], "chapters": []}
    for ci, (ch, meta) in enumerate(zip(chapters, cfg["chapters"])):
        groups = sorted({p["group"] for p in ch["paras"]})
        if len(groups) != len(meta["shots"]):
            notes = [next((p.get("note", "") for p in ch["paras"] if p["group"] == g and p.get("note")), "")[:70] for g in groups]
            raise SystemExit(f"chapter {ci}: {len(groups)} shots in script vs {len(meta['shots'])} names in import.json\n  "
                             + "\n  ".join(notes))
        name = dict(zip(groups, meta["shots"]))
        paras = []
        for pi, p in enumerate(ch["paras"], 1):
            d = {"id": f"c{ci}p{pi:02d}", "text": p["text"], "shot": name[p["group"]]}
            if p.get("note"):
                d["note"] = p["note"]
            if p.get("labels"):
                d["labels"] = p["labels"]
            if p.get("intent"):
                d["intent"] = p["intent"]
            paras.append(d)
        out["chapters"].append({"num": f"الفصل {DIGITS[ci]}" if ci else "", "title_ar": ch["title_ar"] if ci else "المقدمة",
                                "title_en": meta.get("title_en", ""), "card": ci > 0, "paragraphs": paras})
    with open(os.path.join(epdir, "episode.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out
