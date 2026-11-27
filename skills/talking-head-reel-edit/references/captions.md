# Writing the captions

The captions are the edit. In all five references they are **English translations** of Tamil / Tanglish speech, cut into short phrases and timed word by word. A viewer who watches muted should still get the whole argument.

## 1. Get word timings

Run the transcriber twice on the raw file (audio only is fine):

```bash
hf transcribe assets/raw.mp4 --model medium --language ta --json   # Tamil words + timings
cp assets/transcript.json work/transcript_ta.json
hf transcribe assets/raw.mp4 --model medium.en --json              # English translation (rough)
cp assets/transcript.json work/transcript_en.json
```

(`hf` = the HyperFrames CLI launcher; see SKILL.md.) The command overwrites `assets/transcript.json` on each run, so copy the output away after each one. `medium` is far better than `small` for Tamil. If the speaker is speaking English, one run with `--model medium.en` is enough.

Read both. The Tamil transcript gives **when** each word is said. The English one is a rough draft of **what** it means, and Whisper's translation is often wrong or literal. You write the final English yourself.

## 2. Translate like the references do

- Translate **meaning, not words**, into short spoken English: "நீங்க react பண்ணாமே unaffectedா இருக்கமோது" → "When you are / unaffected".
- **Keep the English words the speaker actually says**, such as *react, focus, slot, capital, right fit*. Viewers hear them, and matching builds trust.
- Simple words, present tense, second person ("you"). No formal or written-English phrasing.
- Keep the speaker's rhetorical moves: questions stay questions ("Do you get angry easily?"), and repetition stays repetition ("giving them, giving them").
- Never add claims the speaker didn't make. If a line is unclear in the audio, mark it `[?]` in the review list for the user rather than guessing silently.
- Names, numbers and terms stay exact (Dunbar's number, 150, 5 slots).

## 3. Cut into phrases

- 1–4 words per phrase for `bold-stack`, `letterbox` and `big-word`; 3–6 for `cine-serif` and `hook-bar`.
- Break at a clause end or a pause of 150 ms or more, and never mid-name or mid-number.
- Each phrase must be timed to the Tamil words that carry its meaning. Because word order differs, map the **phrase** to the time span of its Tamil clause, then spread the English words evenly across that span (or land the emphasis word on the stressed Tamil word).
- The phrase opens at its first word and closes when the next phrase opens (or at its last word + 0.3 s before a long gap).

## 4. Pick the emphasis words

One per 1–2 phrases, never two in one phrase. Choose the word that carries the **turn** of the argument: the verb of the advice (*React*, *Care*, *build*), the outcome (*win*, *lose*, *power*), the named idea (*Dunbar's Number*, *purpose*), or the feeling (*hurt*, *precious*). Never use a pronoun, connector or filler.

Map them to styles:

| Style | Use |
|---|---|
| `lead` | the main workhorse word(s) of a line |
| `small` | small connectors tucked beside a big word (`bold-stack`, `big-word`) |
| `hero` | the emphasis word |
| `script` | small italic secondary words (`bold-stack`: "*about*", "*Hurting*") |
| `hook`, `hookbig`, `hookred` | the opening hook lines |
| `quote` | the final quoted line (`cine-serif`) |

## 5. Text behind the speaker

Only `bold-stack` and `big-word` do this, and only for **big hero words**, about 1 in 4 big words. Mark that group `"behind": true`, and make sure the plan has a `cutout`. The word should be 30–55% covered by the person (a hand, a shoulder, the top of the head); check it in the snapshot and move the group's `y` if the face covers it or nothing does.

## 6. Self-check before building

- Read every phrase aloud in order: does it make sense muted?
- No phrase lasts under 0.35 s; none lasts over 2.5 s (split it).
- The first phrase starts by 0.3 s and is the hook.
- The last phrase is the payoff and is held about 1.2 s or more.
