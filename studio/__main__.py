"""python -m studio <command> <slug> [options]

  timeline <slug>                      shot table + total length
  stills   <slug> [--shot id,..] [--final] [--fracs 0.15,0.5,0.85]
  draft    <slug> [--from S --to S]    540p/15fps review render (+ dub audio tracks)
  final    <slug> [--from S --to S]    1080p/30fps master + dub audio tracks + SRTs + chapter list
  voice    <slug> [--force]            ElevenLabs narration (per chapter, cached)
  dub      <slug> [--lang en] [--force] translated narration from <lang>.json, fitted to the primary timeline
  meta     <slug>                      SRT + YouTube chapters only
"""
import argparse
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from studio import render  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["timeline", "stills", "draft", "final", "voice", "dub", "meta", "pacing"])
    ap.add_argument("slug")
    ap.add_argument("--shot"); ap.add_argument("--final", action="store_true"); ap.add_argument("--fracs")
    ap.add_argument("--from", dest="t0", type=float, default=0.0); ap.add_argument("--to", dest="t1", type=float)
    ap.add_argument("--force", action="store_true"); ap.add_argument("--workers", type=int)
    ap.add_argument("--chapters", help="voice: only these chapter indexes, e.g. 0 or 0,1")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--synthetic", action="store_true", help="ignore voice timings")
    a = ap.parse_args()
    folder = os.path.join(ROOT, "episodes", a.slug)
    ep = render.load(folder, "synthetic" if a.synthetic else "auto")
    t = time.time()
    if a.cmd == "timeline":
        print(ep.summary())
        missing = sorted({s.id for s in ep.shots} - set(ep.shot_fns))
        print(f"\n{len(ep.shots) - sum(s.id in missing for s in ep.shots)}/{len(ep.shots)} shots built; "
              f"missing: {', '.join(missing) if missing else 'none'}")
    elif a.cmd == "stills":
        fr = tuple(float(x) for x in a.fracs.split(",")) if a.fracs else (0.15, 0.5, 0.85)
        paths, rep = render.stills(ep, "final" if a.final else "draft", fr, a.shot.split(",") if a.shot else None)
        print(f"{len(paths)} stills -> {os.path.join(ep.dir, 'out', 'stills')} (contact.png)")
    elif a.cmd in ("draft", "final"):
        v = render.render_video(ep, a.cmd, workers=a.workers, t0=a.t0, t1=a.t1)
        au = render.build_audio(ep, a.t0, a.t1)
        out = render.mux(ep, v, au, a.cmd)
        for lang in render.dub_langs(ep):
            print(f"-> {render.export_audio(ep, render.build_audio(ep, a.t0, a.t1, lang), a.cmd, lang)}")
        render.export_meta(ep)
        print(f"-> {out}")
    elif a.cmd == "pacing":
        t1 = a.t1 if a.t1 is not None else ep.total
        ev, gaps = render.pacing(ep, a.t0, t1)
        span = t1 - a.t0
        print(f"{len(ev)} visual changes in {span:.0f}s  (avg every {span / max(1, len(ev)):.1f}s)")
        for g0, g1 in gaps:
            s = ep.shots[ep.shot_at(g0)]
            print(f"  STATIC {g1 - g0:4.1f}s  at {g0:7.1f}s  shot {s.id}")
        print("pacing OK" if not gaps else f"{len(gaps)} gaps longer than 3.5 s")
    elif a.cmd == "voice":
        from studio import voice
        voice.generate(ep, a.force, [int(x) for x in a.chapters.split(",")] if a.chapters else None)
    elif a.cmd == "dub":
        from studio import voice
        voice.generate_dub(ep, a.lang, a.force)
    elif a.cmd == "meta":
        render.export_meta(ep)
    print(f"[{time.time() - t:.1f}s]")


if __name__ == "__main__":
    main()
