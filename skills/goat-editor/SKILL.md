---
name: goat-editor
argument-hint: "[raw-video-path] [format: bold-stack|cine-serif|letterbox|hook-bar|big-word|all]"
description: Edit raw talking-head footage (Tamil, Tanglish or English speech) into a finished 9:16 Instagram reel with HyperFrames. Removes retakes and pauses with clean jump cuts, writes a scroll-stopping hook title for the first 5-7 s, adds word-timed English captions (2-3 small words, up to 5 big words, one cursive word), wide/tight zoom reframes and punch-ins, list badges and a progress bar, and background music picked by the reel's mood and ducked under the voice. Five formats: bold-stack (big stacked words on the chest), cine-serif (calm cinematic captions), letterbox (16:9 film band), hook-bar (white frame with a fixed headline) and big-word (huge poster words). Use whenever the user hands over raw footage, a talking-head, podcast or interview clip and asks to edit it, make a reel, add captions, cuts or BGM, or names one of these formats, even if they don't name the skill.
---

# GOAT editor: talking-head reel edit

You edit the user's raw footage into a reel that looks like it came from the same editor as their five reference reels. The formats, with every number, are in `references/formats.md`; read it first, every time. The caption craft (translation, phrasing, emphasis) is in `references/captions.md`, and it matters most: in the references the captions are the edit.

## Starting: `/goat-editor`

When the user types `/goat-editor` (with or without arguments), open with this short intake before any work:

1. **Raw video.** If `$ARGUMENTS` or the message already names a video path, or a video is attached, use it. Otherwise ask: "Send me the raw video: drag the file in, or paste its path." Check that the file exists and that ffprobe can read it. If they send several clips, ask the order.
2. **Format.** If `$ARGUMENTS` names a format (`bold-stack`, `cine-serif`, `letterbox`, `hook-bar`, `big-word` or `all`), use it. Otherwise probe the footage (`ffprobe` plus one frame), then ask with a question card (AskUserQuestion, multi-select allowed), recommending the best fit first from the table in `references/formats.md`:
   - **bold-stack**: big stacked words on the chest, punchy and motivational
   - **cine-serif**: calm, cinematic white captions with a big hook (emotional or psychology topics)
   - **letterbox**: a 16:9 film band in a black frame (two people, or a cinematic look)
   - **hook-bar**: a white frame with a fixed red/black headline (explainers, lists)
   - **big-word**: huge poster words (podcast or interview)
   "All five" is a valid answer: make every format from one shared cut and caption script.
3. **Music** (one line, no extra card): "I'll pick background music to match the mood. Send a track or your BGM sheet if you have one, or say 'no music'."

Then run the workflow below without further questions until the preview, unless something is blocking.

The work is the same each time: **probe → choose format → transcribe → write the plan → build → check → preview → render**. `scripts/analyze_footage.py` drafts the jump cuts, and `scripts/build_reel.py` turns your `plan.json` into a HyperFrames project, so the look stays consistent from reel to reel. Your judgment goes into the plan: what to cut, where to punch in, how to translate, which word to emphasise.

## Inputs

| Input | Default |
|---|---|
| Raw footage | required: one file (mp4 or mov). For several clips, ask the order, then concat with ffmpeg first |
| Format | ask if not given, recommending one using the table in formats.md |
| Hook / headline | taken from the speaker's opening line; required for `hook-bar` (2 lines) |
| Music | picked by mood from the user's BGM library sheet (see `references/bgm.md`); else the user's track, else a bed via `/media-use` (`resolve --type bgm`) |
| B-roll | only what the user gives (`letterbox` uses it most); never invent footage |
| Output | `~/Downloads/<topic-slug>-reel/` (project) and `<topic-slug>-reel.mp4` inside it |

## Tooling

Every HyperFrames command goes through the plugin launcher. Its npm cache must be writable (on some Macs `~/.npm` isn't), so define this once per shell:

```bash
export npm_config_cache="${TMPDIR:-/tmp}/hf-npm-cache"
hf() { node "$(ls -d ~/.claude/plugins/cache/hyperframes/hyperframes/*/ | sort -V | tail -1)skills/hyperframes/scripts/plugin-cli.mjs" "$@"; }
```

Run `hf` inside the project folder. The first call downloads the CLI and can take a few minutes, so run it in the background if needed. The HyperFrames contract and work loop (`/hyperframes`) still apply. This skill doesn't replace them; it fixes the creative choices.

## Steps

### 1. Set up and probe

```bash
P=~/Downloads/<slug>-reel
hf init $P          # scaffold (hyperframes.json, package.json); build_reel.py overwrites index.html later
mkdir -p $P/assets $P/work
python3 <skill>/scripts/analyze_footage.py <raw> $P/work
```

Look at `work/contact.jpg` and `probe.json`. Then normalise the footage into `assets/raw.mp4` at 1080×1920, 30 fps, with a keyframe every second so seeking never freezes:

- portrait source: `ffmpeg -i <raw> -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" -g 30 -c:v libx264 -crf 17 -c:a aac -b:a 192k assets/raw.mp4`
- landscape source for `letterbox`: keep it 16:9 (`scale=1920:1080`, same flags). The stage shows it in the band.
- landscape source for any other format: crop around the speaker (find their x position on the contact sheet), then `crop=ih*9/16:ih:<x>:0,scale=1080:1920`.

Re-run `analyze_footage.py` on `assets/raw.mp4` so `segments.json` matches the normalised file.

### 2. Choose the format

Use the user's choice; otherwise recommend one with a one-line reason and ask. If the footage fights the format (e.g. `bold-stack` on a dark shirt), say so and adapt within the format (cream `ink`) rather than switching silently.

### 3. Transcribe and write the captions

If `hf transcribe` reports `whisper_unavailable` (it does on some machines), use the bundled fallback: `~/.cache/reel-whisper/bin/python <skill>/scripts/transcribe.py assets/raw.mp4 work/ta.json --language ta` and again with `--task translate` into `work/en.json` (setup in the script's header; large-v3 takes several minutes, so run it in the background).

Follow `references/captions.md`: Tamil timing pass, English draft pass, then **you** write the English phrases, timed to the Tamil clauses. Save them as you go in `work/captions_draft.md` (phrase | source start–end | emphasis word), so the user can review the translation.

### 4. Write `work/plan.json`

The schema is in `references/plan-schema.md`. Build it like an editor would:

- **Segments: no repeats, no abrupt cuts (the user's #1 rule).** Start from `work/segments.json`, then run `scripts/word_timings.py` over every speech range: it gives word times, an English line and the measured micro-pauses for each range. Then:
  - read the English lines in order and **delete every earlier attempt** of a line that is said again, keeping the last clean take. Look for repeats *between* segments and *inside* one segment (a sentence restarted after a pause);
  - drop filler segments ("okay", "shall we", "is the frame ok", a lone "number…");
  - put **every cut edge inside a measured pause**, never mid-word, and keep `audio_fade: 0.03` in the plan so cuts don't click;
  - make consecutive segments alternate framing, so every jump cut reads as an intentional reframe.
  If the user points at a bad cut by output time, convert it back to source time through the keep-ranges, and fix the whole class of problem, not just that one.
- **Zoom in / zoom out on every shot**: wide segments ease in (`zoom` 1.2 → `zoom_to` 1.3) and tight ones ease out (1.44 → 1.32), alternating; add `punches` (a quick 7% zoom pop) on each section start and on 4–6 payoff words.
- **Motion graphics** (`mg`): for list content ("5 things"), show an animated `01/05` badge at each point and a 5-step progress bar that fills as points arrive (`mg.points` = source time of each "Number N"). Badge top-left in full-frame formats, above the band in `letterbox`, inside the box in `hook-bar`.
- **Background music by mood**: read the whole transcript, name the reel's emotion (love, happy, sad/loss, mass/victory, thriller, comedy, feel-good), and pick a track from the user's BGM library whose Emotion 1/2 and Character columns match; give each format its own track when making several. Follow `references/bgm.md` (download, offset, level). The bed sits ~17 dB under the voice (gently ducked while they speak); mix it after the render with `scripts/add_bgm.py`, so no re-render is needed. Soft whooshes (volume ~0.2) stay on the point badges.
- **Captions: use the stack layout** (`"layout": "stack"`). Each group has a **small line of 2–3 words**, a **BIG line of at most 5 words** auto-fitted to the 828 px box (capped at 230 px), and an optional **third line of ONE word in the cursive secondary font**. It may also be small + cursive with no big line ("You'll handle it / *beautifully*"). Count the words; split a group rather than break the rule. The whole video is either all **centred** (`cine-serif`, `letterbox`, `hook-bar`) or all **left-aligned** at x=126 (`bold-stack`, `big-word`), never mixed. Lines pop in as they are spoken, and the group hard-cuts at its end. Fonts are the user's primary/secondary pair (`FONT_PAIRS` in build_reel.py, override with `plan["fonts"]`); the builder copies `assets/fonts` into the project. Mark `behind` only for big words in a loose shot (see Lessons).
- **Hook title (5–7 s)**: before captioning, read the whole transcript and write a triggering hook in the same 3-line form (small / big ≤5 words / one cursive word). Examples from C0661 (a relationship talk): "Most relationships / die because of this / *habit*", "Love dies when / you do this daily / *unknowingly*". Set `title_card.duration` to a cut point between 5 and 7 s of output time; captions spoken before it are dropped.

### 5. Cutout (only if any group is `behind`)

```bash
cd $P && hf remove-background assets/raw.mp4 -o assets/cutout.webm
```

It runs at about 2 fps at 1080p, so a 45 s reel takes roughly 10+ minutes; run it in the background and keep working. Add `"cutout": "assets/cutout.webm"` to the plan. If the user wants it faster, drop the `behind` flags instead.

### 6. Build, check, look

```bash
python3 <skill>/scripts/build_reel.py $P/work/plan.json $P
cd $P && hf check --json
hf snapshot --describe false --at <hook>,<a hero word>,<a behind word>,<a cut seam>,<last phrase>   # --describe false: keep frames local (otherwise sent to Gemini when GEMINI_API_KEY is set); 4-5 times per call or it can time out
```

Fix every `check` error. Then **look at the snapshots** against the format's description: caption on the chest and never on the face, the hero word visibly different, behind words 30–55% covered, the tight framing not cutting off the head, the hook readable in frame 0. Adjust the plan, rebuild, and look again. To edit, change `plan.json` and rebuild; don't hand-edit the generated HTML (a rebuild overwrites it).

### 7. Preview, then render

`hf preview --background`, give the user the URL plus `work/captions_draft.md` for a translation check, and wait for their OK. They can also tweak it in the HyperFrames desktop app. On approval:

```bash
hf render --quality delivery --output <slug>-reel.mp4
```

Then normalise the audio to Instagram loudness (raw camera audio is about −26 LUFS): `python3 <skill>/scripts/normalize_loudness.py <slug>-reel.mp4` (−14 LUFS, video stream copied). With BGM, run `python3 <skill>/scripts/add_bgm.py <slug>-reel.mp4 <bgm.m4a> <slug>-reel-bgm.mp4 --offset <s>` instead: it ducks the bed under the voice and normalises the mix to −14 LUFS in one pass.

Confirm the file isn't empty, that its ffprobe duration matches the plan's output duration (the build summary prints it), and look at 3–4 decoded frames. Report the file path, the length (raw → final, seconds cut), the format, and anything you chose on the user's behalf.

## Lessons from real footage (C0661, Nov 2026)

- **Long Tamil takes break Whisper** (repetition loops, mixed scripts). The reliable path: `analyze_footage.py` for speech segments, then `scripts/segment_transcribe.py` (each segment transcribed and translated on its own, with your cached `medium` model, `HF_HUB_OFFLINE=1`). Its TSV shows the retakes plainly. Keep the **last clean take** of each repeated line.
- **4K landscape source**: crop 9:16 around the speaker from the 4K (`crop=1216:2160:<x>:0`) so punch-ins stay sharp; keep a 16:9 1080p copy for `letterbox`.
- **Face low in frame** (seated at a table): lift it. wide = zoom 1.2 / y −230, tight = 1.4 / y −300, and captions just under the beard (`capY` ≈ 1150–1180). Check that the chest isn't pushed into the bottom 30%.
- **letterbox with a wide shot**: zoom 1.35 wide / 1.6 tight inside the band so the speaker fills it.
- **One-line formats** (`cine-serif`, `hook-bar`): split a phrase over ~24 characters into two consecutive groups rather than wrapping it, because hidden words still take space and push the visible ones off-centre.
- **When behind-the-speaker works**: only in a looser shot with visible background either side of the head (the head under ~45% of frame width). In a tight crop where the head and body fill the width (C0661), the words were 70–90% hidden at any height, so skip `behind` and keep the rest of the format.
- **Behind-the-speaker cutout**: make it from the jump-cut edit (`scripts/cut_edit.py plan.json raw.mp4 edit720.mp4 --scale 720:1280`, then `remove-background`) and set `"cutout_timeline": "output"`. That's half the frames of the raw take.
- **Disk on renders**: with the default 4 workers, HyperFrames stores every frame as an image (~5 GB for an 85 s reel) and refuses when space is short. On a Mac with little free disk (under ~5 GB) render with `--workers 1`, which streams frames into the encoder: about 0.5 s per frame, so ~20 min for 85 s. Run formats one after another in the background.
- **Never render formats in parallel on a small Mac**: three parallel single-worker renders pushed it into swap, filled the disk (FFmpeg exit 228 = no space left) and crashed Chrome. Render one format at a time.
- **Disk in general**: short renders need little scratch space, but Whisper models are 1.5–3 GB, so check `df -h ~` before downloading one, and prefer models already cached in `~/.cache/huggingface`.
- **Five formats from one clip**: keep one script (`work/make_plans.py`) with the shared cuts and captions plus per-format mapping, so a translation fix lands in every format.

## Pitfalls

- Whisper's English for Tamil is a draft, not captions. Never ship it unedited.
- Captions over a bright or busy background need the format's shadow; `hook-bar` and `cine-serif` already have one. Over bright footage in other formats, set a stronger `shadow`.
- Tight framing on a 1080p source upscales it: keep zoom at 1.4 or below unless the source is 4K.
- A transcript word after the last segment is dropped by the builder; that's correct.
- If the user's raw footage already has burned-in subtitles somewhere (check the contact sheet), raise the caption `y` or ask.
