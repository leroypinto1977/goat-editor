# talking-head-reel-edit

A [Claude Code](https://claude.com/claude-code) skill that turns raw talking-head footage into finished **9:16 Instagram reels**. It handles Tamil, Tanglish or English speech and puts English captions on screen. Hand Claude a raw clip and it:

- **transcribes and translates** the speech, then removes repeated takes, breaths and pauses (jump cuts land inside pauses, with 30 ms audio fades);
- writes a **hook title** for the first 5–7 s, based on the whole transcript, to make people keep watching;
- adds **word-timed captions** in a stacked layout: 2–3 small words, then up to 5 BIG words, then an optional single word in a cursive font;
- **reframes** every shot (wide ↔ tight zoom in and out), adds punch-ins on payoff words, and adds **motion graphics** (`01/05` badges and a progress bar for list content);
- picks **background music by mood** from your BGM library and mixes it with ducking under the voice;
- renders with [HyperFrames](https://github.com/heygen-com/hyperframes) and normalises the audio to −14 LUFS.

## Five formats

| Format | Look |
|---|---|
| `bold-stack` | Big stacked words on the speaker's chest, plus a cursive accent |
| `cine-serif` | Calm, cinematic white captions and a big hook |
| `letterbox` | A 16:9 film band in a black 9:16 frame |
| `hook-bar` | A white frame with a fixed red/black headline above the footage |
| `big-word` | Huge poster words, podcast style |

All five can come from one clip. Ask for "all 5 formats".

## Install

**Option 1: plugin (recommended).** Run these in Claude Code:

```
/plugin marketplace add leroypinto1977/talking-head-reel-edit
/plugin install talking-head-reel-edit@talking-head-reel-edit
```

**Option 2: one-line script** (copies the skill into `~/.claude/skills`):

```bash
curl -fsSL https://raw.githubusercontent.com/leroypinto1977/talking-head-reel-edit/main/install.sh | bash
```

**Option 3: download the ZIP** (works in the Claude apps too)

Download [`talking-head-reel-edit.zip`](https://github.com/leroypinto1977/talking-head-reel-edit/releases/latest/download/talking-head-reel-edit.zip) from the latest release. Then either:
- unzip it into `~/.claude/skills/` for Claude Code, or
- upload the ZIP in Claude (Settings → Capabilities → Skills → Upload skill). Rendering still needs a machine with ffmpeg and HyperFrames, so Claude Code is the best fit.

**Option 4: manual**

```bash
git clone https://github.com/leroypinto1977/talking-head-reel-edit && cp -R talking-head-reel-edit/skills/talking-head-reel-edit ~/.claude/skills/
```

### Requirements

- `ffmpeg` / `ffprobe`
- Node.js 22+ and the **HyperFrames** plugin for Claude Code (`npx skills add heygen-com/hyperframes`)
- Python 3, plus `faster-whisper` if HyperFrames' own transcriber isn't available (the skill explains the fallback)
- Optional: `yt-dlp` to fetch BGM from a YouTube link

## Use

In Claude Code, type something like:

> Edit `~/Videos/raw-take.mp4` into a reel, cine-serif format.

> Make all 5 formats from this clip, with BGM from my sheet.

Claude follows `SKILL.md`. It probes the footage, transcribes, writes a plan (cuts, captions, hook, zooms), builds a HyperFrames project, shows a preview and renders. The reel lands next to the project in `~/Downloads/<slug>-reel/`.

## Fonts

Font files are **not included** because they are licensed. Without them, the skill falls back to Inter and Playfair Display italic. To match the original look, add your own copies; [`assets/fonts/README.md`](skills/talking-head-reel-edit/assets/fonts/README.md) lists the expected file names.

## Background music

Point the skill at a Google Sheet BGM library with columns `BGM Name | link | Emotion 1 | Emotion 2 | Character | Movie name`. Claude reads the transcript, names the mood (love, happy, sad, mass/victory, thriller…), picks a matching instrumental and mixes it in:

```bash
python3 skills/talking-head-reel-edit/scripts/add_bgm.py reel.mp4 track.m4a reel-bgm.mp4 --offset 5
```

The script sets the bed ~17 dB under the voice with gentle ducking while the speaker talks, loops and fades it, and normalises the mix to −14 LUFS. The video stream is copied untouched. See [`references/bgm.md`](skills/talking-head-reel-edit/references/bgm.md).

Only use music you have the rights to use.

## Layout

```
skills/talking-head-reel-edit/
  SKILL.md              workflow Claude follows
  references/           formats, caption rules, plan schema, BGM guide
  scripts/              transcribe, analyse, build_reel.py, cut_edit, add_bgm, normalise
  examples/             a real plan generator (5 formats from one clip)
  assets/fonts/         put your font files here
```

## License

MIT
