# Background music by mood

The user keeps a **BGM library** as a Google Sheet (its link is in Claude's memory or ask the user). Read it with the Drive connector, or export it as CSV (`/export?format=csv&gid=<tab>`) when it is shared by link.

## Sheet layout

| Tab | Columns | Use |
|---|---|---|
| `BGM` (main, ~550 rows) | BGM Name, BGM Drive link (mostly YouTube URLs), Emotion 1, Emotion 2, Character, Movie name | the library |
| `Trending BGm` | BGM Name, link, Emotion 1, Movie name | current trending tracks, prefer for punchy reels |
| `English bgm` | BGM Name, link | English-language beds |
| `Movie` | movie clips by emotion | not music; ignore for BGM |

Emotion tags in use: `Mass`, `victory`, `happy`, `Love`, `Sad`, `loss`, `Thiller` (thriller), `Crime`, `comedy`, `Refreshness`, `Feel good`. Character tags: `Hero`, `Villain`, `Heroine`, `Love`, `Family`, `Friend`, `General`, `Storytelling`, `pain`, `Comedian`, `God`, `alll in one`.

## Choosing a track

1. Read the whole transcript and name the reel's emotion and its subject.
2. Map it to tags:

| Reel is about | Emotion 1/2 | Character |
|---|---|---|
| love, relationships, partners | Love + happy (tender), Love + Sad (longing) | Love, General |
| motivation, success, comeback | Mass + victory, victory + happy | Hero |
| warning, mistakes, dark truth | Thiller, Sad + loss | General, Villain |
| family, parents | Sad + happy, happy | Family |
| light tips, humour | happy, comedy, Refreshness | Comedian, General |
| a story or parable | any + Storytelling | Storytelling |

3. Prefer instrumental BGM over songs with vocals: vocals fight the speaker. Prefer tracks whose name says BGM or theme.
4. When making several formats of one reel, give each a different track with the same mood, matched to its look (moody format = tender or nostalgic, explainer format = light).
5. Tell the user which track each video got and why, in one line each.

## Getting the audio

- Ask before downloading (name the tracks and the source). Download audio only: `yt-dlp -x --audio-format m4a --no-playlist -o "<format>.%(ext)s" <url>`. Use the standalone `yt-dlp_macos` binary from the yt-dlp GitHub releases when the system Python is older than 3.10.
- Keep the tracks in the project's `bgm/` folder, never in the skill.
- Pick an `--offset` that skips a long silent or vocal intro: listen to or check loudness of the first 20 s.

## Mixing

`python3 scripts/add_bgm.py reel.mp4 bgm/<format>.m4a reel-bgm.mp4 --offset <s>`

- `--under 14` (default) sets the bed 14 dB below the voice before ducking; gentle ducking (`--duck 2 --threshold 0.1`) takes it to ~17 dB under while they speak (measured ~−31 LUFS against a −14 LUFS voice). 11 is louder, 18 is subtler. Strong ducking (ratio 6, threshold 0.02) buried the bed ~26 dB under, which is inaudible on a phone.
- The bed also ducks (sidechain) whenever the voice is present, loops if the track is shorter than the reel, fades in for 1 s and out for 2.5 s.
- The output is normalised to −14 LUFS and the video stream is copied.
