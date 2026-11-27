#!/usr/bin/env python3
"""Mix a background-music bed under a finished reel, without re-rendering video.

The music is trimmed from --offset, looped if shorter than the reel, set to sit
--under dB below the voice (measured in LUFS), ducked further whenever the voice
speaks (sidechain compression), faded in/out, then the whole mix is normalised
to -14 LUFS (Instagram). The video stream is copied untouched.

usage: add_bgm.py <reel.mp4> <bgm audio> <out.mp4> [--offset 0] [--under 14]
                  [--duck 2] [--threshold 0.1] [--fade-in 1.0] [--fade-out 2.5] [--lufs -14]
"""
import argparse, json, re, subprocess, sys


def lufs(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-ss", str(start)]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-i", path, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    return float(json.loads(err[err.rindex("{"):err.rindex("}") + 1])["input_i"])


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel"); ap.add_argument("bgm"); ap.add_argument("out")
    ap.add_argument("--offset", type=float, default=0.0, help="seconds into the track to start")
    ap.add_argument("--under", type=float, default=14.0, help="dB the bed sits below the voice before ducking (ducking adds ~4-6 dB)")
    ap.add_argument("--duck", type=float, default=2.0, help="sidechain ratio while the voice speaks (1 = off)")
    ap.add_argument("--threshold", type=float, default=0.1, help="sidechain threshold (0-1); higher = gentler ducking")
    ap.add_argument("--fade-in", type=float, default=1.0)
    ap.add_argument("--fade-out", type=float, default=2.5)
    ap.add_argument("--lufs", type=float, default=-14.0)
    a = ap.parse_args()

    total = duration(a.reel)
    voice = lufs(a.reel)
    bed = lufs(a.bgm, a.offset, min(total, max(duration(a.bgm) - a.offset, 1)))
    gain = (voice - a.under) - bed
    fo = max(total - a.fade_out, 0)
    fc = (
        f"[1:a]atrim=start={a.offset},asetpts=PTS-STARTPTS,aloop=loop=-1:size=2e9,"
        f"atrim=duration={total:.3f},volume={gain:.2f}dB,"
        f"afade=t=in:d={a.fade_in},afade=t=out:st={fo:.3f}:d={a.fade_out}[bed];"
        f"[0:a]asplit=2[v][key];"
        f"[bed][key]sidechaincompress=threshold={a.threshold}:ratio={a.duck}:attack=30:release=500:makeup=1[ducked];"
        f"[v][ducked]amix=inputs=2:duration=first:normalize=0,"
        f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11[mix]"
    )
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", a.reel, "-i", a.bgm,
           "-filter_complex", fc, "-map", "0:v", "-map", "[mix]", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", a.out]
    r = subprocess.run(cmd)
    if r.returncode:
        sys.exit(r.returncode)
    print(json.dumps({"out": a.out, "voice_lufs": voice, "bed_lufs": bed,
                      "bed_gain_db": round(gain, 2), "final_lufs": lufs(a.out)}))


if __name__ == "__main__":
    main()
