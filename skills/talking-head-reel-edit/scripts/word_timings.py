#!/usr/bin/env python3
"""Word-level timings inside chosen ranges, plus micro-pauses, so cuts land
between words and repeats *inside* a segment can be removed.

Usage:
    ~/.cache/reel-whisper/bin/python word_timings.py <audio16k.wav> <ranges.json> <out.txt> [--model medium]

ranges.json: [[in, out], ...] in source seconds.
For each range prints:
  * Tamil words with start-end times (transcribe) and the English translation,
  * micro-pauses (>= 120 ms below -38 dB): safe cut points.
"""
import json
import sys

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio

a = sys.argv[1:]
if len(a) < 3:
    print(__doc__)
    sys.exit(1)
SR = 16000
audio = decode_audio(a[0], sampling_rate=SR)
ranges = json.load(open(a[1]))
model = WhisperModel(a[a.index("--model") + 1] if "--model" in a else "medium", device="cpu", compute_type="int8")


def pauses(x, t0):
    hop = int(0.01 * SR)
    frames = len(x) // hop
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(frames)])
    db = 20 * np.log10(rms + 1e-9)
    quiet = db < -38
    out, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        if (not q or i == frames - 1) and start is not None:
            if (i - start) >= 12:
                out.append((t0 + start * 0.01, t0 + i * 0.01))
            start = None
    return out


lines = []
for r0, r1 in ranges:
    pad = 0.15
    s0 = max(0, r0 - pad)
    clip = audio[int(s0 * SR): int((r1 + pad) * SR)]
    segs, _ = model.transcribe(clip, language="ta", task="transcribe", word_timestamps=True,
                               condition_on_previous_text=False, beam_size=5, vad_filter=False)
    words = [f"{w.word.strip()}[{s0 + w.start:.2f}-{s0 + w.end:.2f}]" for s in segs for w in (s.words or [])]
    tr, _ = model.transcribe(clip, language="ta", task="translate", beam_size=5, condition_on_previous_text=False)
    en = " ".join(x.text.strip() for x in tr)
    ps = ", ".join(f"{p0:.2f}-{p1:.2f}" for p0, p1 in pauses(clip, s0))
    block = f"== {r0:.2f}-{r1:.2f}\n  TA: {' '.join(words)}\n  EN: {en}\n  pauses: {ps}\n"
    print(block, flush=True)
    lines.append(block)
open(a[2], "w").write("\n".join(lines))
