# plan.json

`scripts/build_reel.py plan.json <project>` turns this into a HyperFrames project. **All times are seconds in the RAW footage** (source time). The builder removes the cuts and remaps everything onto the output timeline, so you never do that arithmetic yourself. Media paths are relative to the project (`assets/...`).

```json
{
  "format": "cine-serif",
  "source": "assets/raw.mp4",
  "cutout": "assets/cutout.webm",
  "ink": "#ffffff",
  "title": { "line1": "DO YOU GET ANGRY?", "line2": "THIS IS THE REASON" },
  "music": { "src": "assets/bgm.mp3", "volume": 0.1 },

  "segments": [
    { "in": 0.42, "out": 3.10, "zoom": 1.0 },
    { "in": 3.55, "out": 6.20, "zoom": 1.38, "y": 60, "push": 0.03 },
    { "in": 6.70, "out": 9.90, "zoom": 1.0, "transition": "leak" }
  ],

  "captions": [
    { "start": 0.45, "end": 1.90, "lines": [
        { "words": [ { "t": "Love is", "at": 0.45, "s": "hook" } ] },
        { "words": [ { "t": "NOT", "at": 1.0, "s": "hookred" }, { "t": "FOREVER,", "at": 1.3, "s": "hookbig" } ] }
    ]},
    { "start": 3.6, "end": 5.0, "lines": [
        { "words": [ { "t": "limited", "at": 3.6 }, { "t": "space", "at": 3.9, "s": "hero" }, { "t": "in your brain.", "at": 4.3 } ] }
    ]},
    { "start": 7.0, "end": 8.1, "behind": true, "y": 960, "lines": [
        { "align": "left",  "words": [ { "t": "How to", "at": 7.0, "s": "small" } ] },
        { "words": [ { "t": "build", "at": 7.3, "s": "hero" } ] },
        { "align": "right", "words": [ { "t": "a team", "at": 7.7, "s": "small" } ] }
    ]}
  ],

  "broll": [ { "src": "assets/broll1.mp4", "at": 12.4, "duration": 1.2, "media_start": 0 } ]
}
```

| Field | Meaning |
|---|---|
| `format` | `bold-stack`, `cine-serif`, `letterbox`, `hook-bar` or `big-word` (see formats.md) |
| `source` | the raw footage, copied into `assets/`, with its audio |
| `cutout` | optional: `remove-background` output of the **same raw file** (same length), needed for `behind` groups |
| `capY` | optional default caption top (px) for this footage, overriding the format default
| `ink` | optional caption colour override (e.g. cream on a dark shirt in `bold-stack`) |
| `shadow` | optional CSS text-shadow override |
| `title` | `hook-bar` only: the fixed headline |
| `title_card` | **default on**: the reel's title shown from 0.1 s to `duration` (default 3 s) in output time, with no captions until it ends: `{ "duration": 3, "y": 930, "lines": [ { "words": [ { "t": "Love is", "s": "hook" } ] }, { "words": [ { "t": "NOT FOREVER", "s": "hookbig" } ] } ] }`. Words pop in 0.18 s apart. Caption words spoken before `duration` are dropped |
| `music` | optional bed rendered inside HyperFrames; `volume` 0.06–0.15 keeps it ~20 dB under the voice, `media_start` trims into the track. Prefer `scripts/add_bgm.py` after the render (ducking, no re-render) |
| `stage` | optional `[x, y, w, h]` override of where the footage sits |
| `segments[]` | keep-ranges, in order. `zoom` scale (1 = wide, 1.3–1.5 = tight), `x`/`y` px offset after zoom (positive `y` moves the picture down, which keeps the face in frame when tight), `push` = extra scale reached by the segment's end (0.02–0.05), `transition` into this segment: `cut` (default), `flash`, `whip` or `leak` |
| `captions[]` | phrase groups. `start`/`end` (source time), optional `y` (top px of the block, default per format), `boxW`, `behind` |
| `lines[].words[]` | `t` text (may hold 2–3 words that appear together), `at` source time it pops in, `s` style (default `lead`) |
| `lines[].align` | `left`, `center` (default) or `right` inside the box |
| `broll[]` | muted cutaway clips placed at source time `at` for `duration` s, shown over the footage while the voice continues |

Rules the builder enforces: a word whose `at` lies inside a cut is dropped, and a group whose end lands in a cut closes at the end of its segment. Check its printed summary: `caption_groups` should match what you wrote.

## v2 fields (stack layout, motion, polish)

| Field | Meaning |
|---|---|
| `layout` | `"stack"` (the default to use): captions are `{start, end, small:{t,at}, big:{t,at}, accent?:{t,at}}` instead of `lines` |
| `align` | `"center"` or `"left"` for the whole video |
| `small_px` / `ratio` / `big_max` / `stack_box` / `stack_x` | small-line size (70), big:small ratio (1.73), big-line cap (230), box width (828), left edge (126) |
| `title_card.stack` | `{small:{t}, big:{t}, accent?:{t}}` shown 0.1 s → `duration` (use 5–7 s, ending on a cut) |
| `fonts` | `{primary, secondary}`: primary ∈ Europa Grotesk, SF Pro Display, Clausten, Poppins, Inter; secondary ∈ Autography, Palisade, Priestacy, Roundhand. `accent` is the cursive line (one word); `big` may be omitted |
| `segments[].zoom_to` | the scale the shot eases to over its length (zoom in if larger than `zoom`, out if smaller) |
| `punches` | source times for a quick 7% zoom pop on the whole picture |
| `mg` | `{color, total, points:[source s], progress_y, badge_y, badge_x|null}`: `01/05` badges plus a progress bar |
| `sfx` | `[{src, at, offset, volume, duration}]`, e.g. a soft whoosh on each badge |
| `audio_fade` | seconds of fade at every segment edge (0.03), so jump cuts don't click |
| `hero_gradient` | CSS gradient for gradient-filled accent/hero text (bold-stack) |
