#!/usr/bin/env python3
"""Word-timed transcription with faster-whisper (fallback when `hf transcribe`
reports whisper_unavailable).

Setup once:
    python3 -m venv ~/.cache/reel-whisper && ~/.cache/reel-whisper/bin/pip install faster-whisper

Usage:
    ~/.cache/reel-whisper/bin/python transcribe.py <audio_or_video> <out.json> \
        [--language ta] [--task transcribe|translate] [--model large-v3]

Writes [{"text","start","end"}...] words plus a sibling <out>.segments.txt
with one timed line per segment (easy to read when writing captions).
"""
import json
import sys

from faster_whisper import WhisperModel


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__)
        sys.exit(1)
    src, out = a[0], a[1]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    lang = opt("--language", "ta")
    task = opt("--task", "transcribe")
    model = WhisperModel(opt("--model", "large-v3"), device="cpu", compute_type="int8")
    # condition_on_previous_text=False stops the runaway hallucination loops
    # Whisper falls into on long Tamil / Tanglish takes.
    segs, info = model.transcribe(src, language=lang, task=task, word_timestamps=True,
                                  vad_filter=True, vad_parameters={"min_silence_duration_ms": 400},
                                  beam_size=5, condition_on_previous_text=False,
                                  compression_ratio_threshold=2.2, no_speech_threshold=0.5)
    words, lines = [], []
    for s in segs:
        lines.append(f"[{s.start:7.2f} - {s.end:7.2f}] {s.text.strip()}")
        print(lines[-1], flush=True)
        for w in s.words or []:
            words.append({"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    json.dump(words, open(out, "w"), ensure_ascii=False, indent=1)
    open(out.rsplit(".", 1)[0] + ".segments.txt", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
