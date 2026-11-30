# Task: write the voiceover script for episode `{slug}` — {en} ({ar})

You write one 25–35 second TikTok script explaining the engineering of an everyday object, in
**white Saudi dialect (Hejazi-leaning, natural spoken — never Fusha / MSA)**. Read `CLAUDE.md` first.
Look at `episodes/zipper/script.json` as the reference for tone, length and format.

## Output
Write `episodes/{slug}/script.json` (UTF-8, valid JSON) with exactly this shape:

```json
{
  "slug": "{slug}",
  "title_ar": "...",
  "title_en": "{en}",
  "beats": [
    {"role": "hook",    "text": "...", "visual": "real-life shot: what happens in the first 3 s"},
    {"role": "explain", "text": "...", "visual": "isometric: what the viewer sees"},
    {"role": "explain", "text": "...", "visual": "..."},
    {"role": "payoff",  "text": "... تابعنا عشان تعرف الهندسة اللي ورا الأشياء اليومية.", "visual": "..."}
  ],
  "caption": "one or two hooky Arabic lines for TikTok (emoji ok)",
  "hashtags": ["#هندسة", "#...", "#engineering", "#howitworks", "..."]
}
```

## Rules
- 4–6 beats: **hook question → 2–4 explanation beats → payoff + CTA**. One idea per beat.
- Hook: a question or surprising line about something the viewer does every day. ≤ 10 words.
- Total **55–70 words** (≈ 25–35 s of speech; ~68 words came out at 34.9 s). Short sentences. Spoken rhythm, use «…» for pauses.
- The very last words of the last beat are exactly: «تابعنا عشان تعرف الهندسة اللي ورا الأشياء اليومية.»
- Facts must be **accurate** — explain the real mechanism (name the real parts in simple words:
  spring, lever, cam, gear, valve, magnet…). No exaggeration, no made-up numbers. Simplify, don't distort.
- Saudi spoken words: «كيف»، «ليش»، «وش»، «عشان»، «يعني»، «اللي»، «فيه»، «مرّة»، «بس»، «حقّ». Avoid MSA
  constructions (لماذا، الذي، هذا هو، إنّ، سوف). Shadda/tashkeel only where it helps pronunciation.
- No English words in the text except unavoidable letter names (e.g. «شكل Y»). Write numbers as words.
- Every beat must be **visualisable** with simple isometric shapes (boxes, cylinders, gears, springs,
  levers, arrows) and the object must stay centred. Describe the shot in `visual` (English is fine there).
  Beat 1's visual is the real-life action (e.g. the wiper sweeping rain off a windscreen, camera pushing in).
- `caption`: 1–2 lines, hooky, Saudi dialect, different from the hook line. `hashtags`: 5–8, mix of Arabic and
  English, relevant (always include #هندسة and #engineering).

When done, run `python pipeline/run.py check-script {slug}` and fix anything it reports. Do not run anything else.
