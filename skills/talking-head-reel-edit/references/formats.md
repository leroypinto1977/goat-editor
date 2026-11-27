# The five formats (decoded from the reference reels)

All five are 9:16 talking-head reels in Tamil / Tanglish with **English on-screen captions**. The captions translate the speech: a Tamil sentence becomes a short English phrase, and English words the speaker already uses stay as spoken. Every reel shares one caption grammar (below), then each format adds its own look.

Reference reels (all by the same creator account):

| # | Format id | Reel | Topic | Length |
|---|---|---|---|---|
| 1 | `bold-stack` | instagram.com/reel/C_Iv4RKSDO3 | "Sweetest revenge" | 46 s |
| 2 | `cine-serif` | instagram.com/reel/DdIpiAHBxJX | "Know your Dunbar number" | 47 s |
| 3 | `letterbox` | instagram.com/reel/Da25IwnhKq8 | "How to choose your purpose" | 21 s |
| 4 | `hook-bar` | instagram.com/reel/DX4EskYhwpq | "Do you get angry?" | 32 s |
| 5 | `big-word` | instagram.com/reel/DP1bj1jga7z | "How we built our team" | 77 s |

## User's standing rules (override the references where they differ)

1. **No repeated sentences and no abrupt cuts**: every earlier take is removed, and cuts land in pauses with 30 ms audio fades.
2. **Caption lines (word counts)**: line 1 = **2–3 words** (small), line 2 = **at most 5 words** (BIG, fitted to the 828 px box), line 3 = **one word only, in the cursive secondary font**, only when it adds feeling. The block is centred or left-aligned (x=126) for the whole video; line 3 follows the same alignment.
3. **Hook title for the first 5–7 s**: read the WHOLE transcript and write a title that makes people keep watching (a curiosity gap, a warning, or a claim that the reel pays off; it must be true to what is said). It uses the same 3-line rule and fonts. End the hold on a cut between 5 and 7 s; captions start after it.
6. **The user's fonts** (in `assets/fonts`, from their Drive): primary = Europa Grotesk SH-Bold, SF Pro, Clausten, Poppins or Inter, for headlines and caption lines 1–2. Secondary = Autography, Palisade, Priestacy or Roundhand, for the single cursive word (keywords, emotional words, personal touch). Any primary × secondary pairing is allowed. Defaults per format: bold-stack Europa+Autography, cine-serif Clausten+Palisade, letterbox SF Pro+Priestacy, hook-bar Inter+Roundhand, big-word Poppins+Autography (override with `plan["fonts"]`).
4. **9:16** 1080×1920 output.
5. **BGM chosen by the reel's mood** from the user's BGM library (`bgm.md`), ~18 dB under the voice and ducked while speaking. Zoom in/out on every shot, plus motion graphics (point badges, progress bar) where the content has structure.

## Shared grammar (every format)

- **One phrase on screen at a time**: 1–4 words, about 0.5–1.6 s each. The next phrase replaces it with a hard cut, with no fade-out and no overlap.
- **Word-by-word build**: inside a phrase, each word pops in on the frame it is spoken (about 0.12 s: opacity 0→1, slight rise, blur 6→0 px, scale 1.08→1, `expo.out`). The phrase stays until the next phrase starts.
- **Two type voices**: a plain workhorse voice for connecting words, and an **emphasis voice** (bigger, serif italic, script or heavy display) for the one word that carries the meaning: *React*, *win*, *power*, *build*, *purpose*. Roughly one emphasis word every 1–2 phrases, never two in one phrase.
- **Placement**: centred horizontally, in the chest zone, between about 52% and 62% of frame height (y ≈ 1000–1200 on 1920). Never over the face, never in the bottom 30% where Instagram's UI sits.
- **Hook in frame 0**: the first phrase is already on screen in the first 0.1–0.3 s, usually the question or claim of the reel, set larger than the normal captions.
- **Jump cuts**: every pause is cut (gaps over ~0.3 s removed). Breaths, "uh"s and retakes are gone.
- **Reframing on cuts**: consecutive segments alternate between a **wide** (scale 1.0) and a **tight** (scale 1.3–1.5, face in the upper third) framing, usually switching at a sentence or clause. There is often a slow push inside a long segment. No zooms happen inside a word.
- **Music bed**: a soft instrumental bed sits about 18–25 dB under the voice for the whole reel (refs 1, 2, 3, 5). The voice is always on top.
- **Ending**: the last phrase is the payoff line (*Don't care*, *That's your purpose*, the quoted line), often in the emphasis voice, held 1–2 s.

## 1. `bold-stack` (ref 1: "Sweetest Revenge")

The loudest format. Large stacked words sit on the speaker's chest like a printed T-shirt.

- **Look**: dark set with warm practical lamps; speaker in a light tee. Captions in **dark brown ink (#2a1810)** directly on the light shirt. On a dark shirt, switch `ink` to cream (#f4ead8).
- **Workhorse voice**: condensed bold uppercase (Oswald 700), 100–120 px for the lead word, 46–56 px for small connectors. Small words tuck beside a big word ("IF **SOMEONE IS**", "DO / YOU**KNOW**").
- **Emphasis voice**: retro heavy script/italic serif (Playfair Display Black Italic), 120–140 px, **orange-to-brown fire gradient** fill (#ffb347 → #e8641e → #7a2a0a). Words: *React, Care, win, lose, power, affected, Yourself*.
- **Layout**: 2–3 lines stacked, lines left/right offset rather than all centred. A big word often sits **behind the speaker** (hands and body pass in front of it). Use the cutout and mark the group `behind`.
- **Cuts**: a jump cut every 1.5–4 s, alternating wide/tight. At a section change: a **white flash plus motion blur whip** (transition `flash` or `whip`).
- **Captions per minute**: ~70 groups. This is the densest format.

## 2. `cine-serif` (ref 2: "Know your Dunbar Number")

Calm and cinematic. Small captions, a big hook.

- **Look**: moody low-key set (dark background, green plant, warm key light), speaker in black. Graded warm and crushed.
- **Hook (first ~2 s)**: two lines. "Love is" in white Inter 800 (~76 px), then a huge condensed line, "NOT FOREVER," in League Gothic (~190 px), white, with the key word(s) in **red #d2141e**. Use styles `hook` + `hookbig` / `hookred`.
- **Normal captions**: one line of white Inter 700 at ~46 px, with the emphasis word in the **same size** set in Playfair Display italic (style `hero`). The contrast comes from the italic, not from size. Soft drop shadow.
- **Final quote**: the closing quoted line in Playfair Display regular, **yellow #f2d24b**, with quote marks (style `quote`), 2 lines.
- **Cuts**: frequent reframes (wide ↔ tight, about every 1–3 s). Once or twice per reel there is a **warm light-leak wash** (orange/amber, ~0.6 s) on a seam (transition `leak`).
- **Captions per minute**: ~60 groups, 3–6 words each (longer than the other formats).

## 3. `letterbox` (ref 3: "How to choose your purpose")

A conversation scene, framed like a film.

- **Look**: the 16:9 picture sits in a band in the middle of a black 9:16 frame (stage 1080×608 at y=656). Two people at a table; cuts between over-the-shoulder angles and singles.
- **Hook**: "PURPOSE" small caps (Inter 900, ~52 px) sitting on top of a huge italic "formula" (Playfair italic ~150 px), overlapping. Use styles `hook` + `hookbig`.
- **Captions**: centred on the picture, **1–2 words at a time**, white Inter 800 ~54 px; emphasis words in big Playfair italic (~100 px): *living, peaceful, difficult, problem, purpose*.
- **B-roll**: short cinematic cutaways (1–1.5 s) on a key word (*living*, *for?*), such as movie-like shots or silhouettes. Ask the user for B-roll; never invent it.
- **Ending**: "That's your" + big italic "*purpose.*"
- **Cuts**: hard cuts between camera angles on each sentence. No zoom pushes.

## 4. `hook-bar` (ref 4: "Do you get angry?")

The simplest, most "explainer" format. The headline stays on screen the whole time.

- **Look**: a white canvas. The footage sits in a box (stage y=300 to 1560). A **fixed two-line headline** sits above it the whole time: line 1 in **red #e3101b**, line 2 in black, Inter 900 uppercase ~60 px ("DO YOU GET ANGRY? / THIS IS THE REASON"). Set it with `title.line1` / `title.line2`.
- **Captions**: one line, white Inter 800 ~46 px with a dark shadow, on the chest. No emphasis voice; at most one word bolder.
- **Cuts**: almost none: pauses removed, framing constant (zoom 1.0–1.1). It is the fastest format to produce.
- **Music**: none or very quiet.

## 5. `big-word` (ref 5: "How we built our team")

A podcast/interview format where key words become posters.

- **Look**: interview seated on a couch, handheld mic, warm wall behind. Cuts away to the second person when they are mentioned ("I got a very strong pillar").
- **Workhorse voice**: cream (#f6efc8) Inter 800, ~44 px, one line ("like this," "And people").
- **Emphasis voice**: the same cream in Archivo Black at **~190 px**, tight tracking (−0.045 em), line-height 0.82, with 1–2 tiny words (34–44 px) stacked above-left and below-right: "How to / **build** / a team", "your / **capital,**", "to / **believe** / in such a team.". These big words often sit **behind the speaker's head or hand**, so use the cutout and mark the group `behind`.
- **Rhythm**: about every 3rd–5th phrase is a big word; the rest are small single lines.
- **Cuts**: reframes on sentence boundaries; cutaway segments to the other person.

## Choosing a format when the user doesn't say

| Footage | Format |
|---|---|
| Solo, dark moody set, emotional or psychology topic | `cine-serif` |
| Solo, light shirt, punchy motivational rant | `bold-stack` |
| Two people at a table, a 16:9 camera | `letterbox` |
| Plain or bright background, an explainer or list, quick turnaround | `hook-bar` |
| Interview or podcast with a mic, business or story | `big-word` |

When the footage fits two formats, ask the user and show the two options in one line each.
