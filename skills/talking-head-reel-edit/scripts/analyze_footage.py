#!/usr/bin/env python3
"""Probe raw talking-head footage and draft the jump cuts.

Usage:
    python3 analyze_footage.py <raw.mp4> <work_dir> [--gap 0.35] [--pad 0.08] [--noise -32]

Writes into <work_dir>:
  probe.json        width, height, fps, duration, rotation, audio presence
  contact.jpg       1 frame per second, timestamped (look at it before editing)
  segments.json     draft keep-ranges: speech with every pause longer than
                    --gap seconds removed, each range padded by --pad seconds.
                    This is the plan's "segments" before you add zooms.
"""
import json
import os
import re
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        sys.exit(1)
    src, work = args[0], args[1]
    opts = {"--gap": 0.35, "--pad": 0.08, "--noise": -32.0}
    for k in opts:
        if k in args:
            opts[k] = float(args[args.index(k) + 1])
    os.makedirs(work, exist_ok=True)

    p = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", src])
    info = json.loads(p.stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    num, den = v.get("r_frame_rate", "30/1").split("/")
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    rot = int(v.get("tags", {}).get("rotate", rot))
    dur = float(info["format"]["duration"])
    w, h = int(v["width"]), int(v["height"])
    if abs(rot) in (90, 270):
        w, h = h, w
    probe = {"width": w, "height": h, "fps": round(int(num) / int(den), 3), "duration": dur,
             "rotation": rot, "has_audio": has_audio, "portrait": h > w,
             "keyframe_note": "re-encode with -g <fps> if seeking freezes"}
    json.dump(probe, open(os.path.join(work, "probe.json"), "w"), indent=2)

    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-vf",
         "fps=1,scale=180:-1,tile=8x8", "-frames:v", "1", os.path.join(work, "contact.jpg")])

    segs = []
    if has_audio:
        p = run(["ffmpeg", "-hide_banner", "-i", src, "-af",
                 f"silencedetect=noise={opts['--noise']}dB:d={opts['--gap']}", "-f", "null", "-"])
        starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", p.stderr)]
        ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
        silences = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
        t = 0.0
        for a, b in silences:
            if a > t:
                segs.append([t, a])
            t = b
        if t < dur:
            segs.append([t, dur])
        pad = opts["--pad"]
        segs = [[max(0.0, a - pad), min(dur, b + pad)] for a, b in segs if b - a > 0.15]
        merged = []
        for a, b in segs:
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        segs = merged
    else:
        segs = [[0.0, dur]]
    out = [{"in": round(a, 3), "out": round(b, 3)} for a, b in segs]
    json.dump(out, open(os.path.join(work, "segments.json"), "w"), indent=2)
    kept = sum(s["out"] - s["in"] for s in out)
    print(json.dumps({**probe, "segments": len(out), "kept_seconds": round(kept, 2),
                      "removed_seconds": round(dur - kept, 2)}))


if __name__ == "__main__":
    main()
