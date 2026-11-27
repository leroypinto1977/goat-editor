# GOAT Editor: `/goat-editor`

A [Claude Code](https://claude.com/claude-code) skill that turns raw talking-head footage into finished **9:16 Instagram reels**. It handles Tamil, Tanglish or English speech and puts English captions on screen. Type **`/goat-editor`**, drop in your raw video, pick a format, and Claude:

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

All five can come from one clip: answer "all" when asked for the format.

## Install

**Option 1: one-line install (recommended, gives you `/goat-editor`).** Run this in a terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/leroypinto1977/goat-editor/main/install.sh | bash
```

**Option 2: download the ZIP.** Download [`goat-editor.zip`](https://github.com/leroypinto1977/goat-editor/releases/latest/download/goat-editor.zip) and unzip it into `~/.claude/skills/`. You get the same `/goat-editor` command.

**Option 3: Claude Code plugin.** Run these in Claude Code:

```
/plugin marketplace add leroypinto1977/goat-editor
/plugin install goat-editor@goat-editor
```

Plugin skills are namespaced, so with this option the command is **`/goat-editor:goat-editor`**.

**Option 4: manual**

```bash
git clone https://github.com/leroypinto1977/goat-editor && cp -R goat-editor/skills/goat-editor ~/.claude/skills/
```

Restart Claude Code (or open a new session) after installing.

### Requirements

- `ffmpeg` / `ffprobe`
- Node.js 22+ and the **HyperFrames** plugin for Claude Code (`npx skills add heygen-com/hyperframes`)
- Python 3, plus `faster-whisper` if HyperFrames' own transcriber isn't available (the skill explains the fallback)
- Optional: `yt-dlp` to fetch BGM from a YouTube link

## Use

In Claude Code, type:

```
/goat-editor
```

Claude asks for two things:

1. **Your raw video.** Drag the file into the chat or paste its path.
2. **The format.** Claude looks at the footage, recommends one, and shows a picker: `bold-stack`, `cine-serif`, `letterbox`, `hook-bar`, `big-word`, or all five.

It also asks whether you have a music track or BGM sheet, or want no music. Then it cuts, captions, adds the hook and music, shows a preview and renders. The finished reel lands in `~/Downloads/<slug>-reel/`.

To skip the questions, pass the video and format directly:

```
/goat-editor ~/Videos/raw-take.mp4 cine-serif
/goat-editor ~/Videos/raw-take.mp4 all
```

You can also just ask in plain words ("edit this clip into a reel"), and the skill triggers on its own.

## Fonts

Font files are **not included** because they are licensed. Without them, the skill falls back to Inter and Playfair Display italic. To match the original look, add your own copies; [`assets/fonts/README.md`](skills/goat-editor/assets/fonts/README.md) lists the expected file names.

## Background music

Point the skill at a Google Sheet BGM library with columns `BGM Name | link | Emotion 1 | Emotion 2 | Character | Movie name`. Claude reads the transcript, names the mood (love, happy, sad, mass/victory, thriller…), picks a matching instrumental and mixes it in:

```bash
python3 skills/goat-editor/scripts/add_bgm.py reel.mp4 track.m4a reel-bgm.mp4 --offset 5
```

The script sets the bed ~17 dB under the voice with gentle ducking while the speaker talks, loops and fades it, and normalises the mix to −14 LUFS. The video stream is copied untouched. See [`references/bgm.md`](skills/goat-editor/references/bgm.md).

Only use music you have the rights to use.

## Layout

```
skills/goat-editor/
  SKILL.md              workflow Claude follows
  references/           formats, caption rules, plan schema, BGM guide
  scripts/              transcribe, analyse, build_reel.py, cut_edit, add_bgm, normalise
  examples/             a real plan generator (5 formats from one clip)
  assets/fonts/         put your font files here
```

## License

MIT
