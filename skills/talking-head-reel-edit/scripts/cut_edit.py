#!/usr/bin/env python3
"""Render the jump-cut edit (plan segments joined, no zooms) to one file.

Usage:
    python3 cut_edit.py plan.json <raw.mp4> <out.mp4> [--scale 720:1280]

Use it to make the cutout faster: run `remove-background` on this file
(output-timeline length instead of the whole raw take), then set
"cutout_timeline": "output" in the plan.
"""
import json
import subprocess
import sys

a = sys.argv[1:]
if len(a) < 3:
    print(__doc__)
    sys.exit(1)
plan, raw, out = json.load(open(a[0])), a[1], a[2]
scale = a[a.index("--scale") + 1] if "--scale" in a else None
parts = []
for i, s in enumerate(plan["segments"]):
    parts.append(f"[0:v]trim=start={s['in']}:end={s['out']},setpts=PTS-STARTPTS[v{i}];")
n = len(plan["segments"])
fc = "".join(parts) + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[c]"
fc += f";[c]scale={scale}[o]" if scale else ";[c]null[o]"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-filter_complex", fc,
                "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "16", "-g", "30", out], check=True)
print(out)
