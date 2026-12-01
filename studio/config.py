"""Long-form (YouTube 16:9) constants. Scene code always draws in 1920x1080 coordinates;
draft renders simply scale the cairo context down."""
W, H = 1920, 1080
CX, CY = 960, 540

PRESETS = {
    # scale: output pixels per design pixel
    "final": dict(scale=1.0, fps=30, crf=18, preset="veryfast"),
    "draft": dict(scale=0.5, fps=15, crf=27, preset="ultrafast"),
}

# narration timing (synthetic estimate until the real voice exists)
WORDS_PER_SEC = 2.18           # measured on the channel voice (cold open: 96 words in 44 s)
PARA_GAP = 0.35                 # silence between paragraphs of one chapter
CHAPTER_GAP = 1.4               # breath + chapter card between chapters
SHOT_LEAD = 0.20                # picture changes slightly before the words
TAIL = 2.0                      # end-card time after the last word
