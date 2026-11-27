#!/usr/bin/env python3
"""Transcribe each speech segment on its own (Tamil text + English
translation). Short clips stop Whisper's repetition loops on long Tamil takes
and show you exactly which takes are retakes.

Usage:
    ~/.cache/reel-whisper/bin/python segment_transcribe.py <audio> <segments.json> <out.tsv> [--model medium]

Writes a TSV: in, out, tamil, english. Read it to choose keep-ranges and to
time caption phrases to the segment that carries them.
"""
import json
import sys

from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio

a = sys.argv[1:]
if len(a) < 3:
    print(__doc__)
    sys.exit(1)
audio = decode_audio(a[0], sampling_rate=16000)
segs = json.load(open(a[1]))
model = WhisperModel(a[a.index("--model") + 1] if "--model" in a else "medium", device="cpu", compute_type="int8")
rows = []
for s in segs:
    clip = audio[int(max(0, s["in"] - 0.1) * 16000): int((s["out"] + 0.1) * 16000)]
    out = []
    for task in ("transcribe", "translate"):
        r, _ = model.transcribe(clip, language="ta", task=task, beam_size=5,
                                condition_on_previous_text=False, vad_filter=False)
        out.append(" ".join(x.text.strip() for x in r).replace("\t", " "))
    rows.append(f"{s['in']:.2f}\t{s['out']:.2f}\t{out[0]}\t{out[1]}")
    print(rows[-1], flush=True)
open(a[2], "w").write("in\tout\ttamil\tenglish\n" + "\n".join(rows) + "\n")
