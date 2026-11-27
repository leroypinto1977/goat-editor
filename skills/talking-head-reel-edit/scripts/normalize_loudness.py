#!/usr/bin/env python3
"""Two-pass loudness normalisation of a finished reel to Instagram level.

Usage:
    python3 normalize_loudness.py <reel.mp4> [--lufs -14] [--tp -1.5]

Measures, then rewrites the audio in place (video stream copied untouched).
Run it on every rendered reel: raw camera audio usually sits around -28 LUFS.
"""
import json
import os
import re
import subprocess
import sys

a = sys.argv[1:]
if not a:
    print(__doc__)
    sys.exit(1)
src = a[0]
I = a[a.index("--lufs") + 1] if "--lufs" in a else "-14"
TP = a[a.index("--tp") + 1] if "--tp" in a else "-1.5"
p = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"loudnorm=I={I}:TP={TP}:LRA=11:print_format=json",
                    "-vn", "-f", "null", "-"], capture_output=True, text=True)
m = json.loads(re.findall(r"\{[^{}]*\}", p.stderr)[-1])
flt = (f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
       f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
tmp = src + ".norm.mp4"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-map", "0:v", "-map", "0:a",
                "-c:v", "copy", "-af", flt, "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", tmp], check=True)
os.replace(tmp, src)
print(json.dumps({"file": src, "before_lufs": m["input_i"], "target": I}))
