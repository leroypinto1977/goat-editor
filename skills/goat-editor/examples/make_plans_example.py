"""Worked example: the plan generator used for one real 76 s Tamil relationship
reel (5 formats from one clip). Copy it, then replace KEEP, POINTS, C and TITLE
with your own cut ranges, captions and hook.
"""
#!/usr/bin/env python3
"""C0661 v3: user fonts, hook titles held 5-7 s, 2-3 / <=5 / 1-cursive captions.\n(v2 notes:)
- cuts re-audited with word timings (no repeated takes, cuts in pauses)
- captions in the user's stack layout: small line / BIG line / italic accent,
  centred or left-aligned per video
- zoom in / zoom out on every shot, punches, point badges + progress bar
- no BGM (user said no); soft whooshes only on the point badges
"""
import json, os, shutil

ROOT = os.path.expanduser("~/Downloads/my-reel")  # one sub-folder per format is written here
import glob
SFX_SRC = sorted(glob.glob(os.path.expanduser("~/.claude/plugins/cache/hyperframes/hyperframes/*/skills/media-use/audio/assets/sfx/whoosh-short.mp3")))[-1]

# keep-ranges (source s), every edge inside a measured pause
KEEP = [
    (19.82, 22.75),                       # (under title) relationship, 5 or 50 years
    (26.45, 28.95),                       # keep the fire... do these 5 things
    (36.70, 38.30),                       # Number 1, listen first
    (41.20, 43.45),                       # listen to your partner
    (48.75, 52.55),                       # not to reply / to understand
    (55.20, 56.85),                       # deepens the love
    (59.00, 60.95),                       # Number 2, appreciate more
    (62.85, 69.20),                       # relationships break ... correcting
    (74.60, 78.85),                       # so consciously criticise less, appreciate more
    (82.98, 84.62),                       # they'll start liking you more (last take)
    (95.45, 98.15),                       # Number 3, you're a team vs the fight
    (100.05, 102.95),                     # when a fight comes, don't fight each other
    (103.25, 106.25),                     # fight it together
    (110.95, 111.65), (112.10, 115.85),   # then that situation won't separate you...
    (128.80, 130.62),                     # Number 4, drop your ego (last take)
    (133.98, 135.45),                     # say sorry without thinking (2nd take)
    (137.70, 141.50),                     # even if it's not your fault...
    (158.80, 160.45), (160.55, 166.10),   # beyond who's big / right ... relationship
    (166.25, 167.35),                     # that's what matters
    (170.40, 171.20), (171.45, 172.65),   # Number 5, give them space
    (175.10, 178.70), (180.80, 182.85),   # likes, friendships, respect their needs
    (185.40, 188.75),                     # space, time, money
    (198.60, 202.75),                     # let them feel like themselves (2nd take)
    (205.22, 208.55),                     # do all this -> grows effortlessly
]
POINTS = [36.70, 59.00, 95.45, 128.80, 170.40]

# caption groups: (start, small, big, accent) with (text, at) pairs
def G(small=None, big=None, accent=None):
    return {"small": small, "big": big, "accent": accent}

C = [  # line1 2-3 words / line2 <=5 words / line3 one cursive word (optional)
    G(("Number 1,", 36.75), ("Listen first.", 37.55)),
    G(("Listen to", 41.22), ("your partner.", 41.95)),
    G(("Don't listen", 48.78), ("to reply.", 49.45)),
    G(("Listen to", 50.88), ("understand them.", 51.25)),
    G(("That makes", 55.22), ("your love", 55.90), ("deeper", 56.40)),
    G(("Number 2,", 59.02), ("Appreciate more.", 59.95)),
    G(("Most relationships", 62.88), ("break", 63.82)),
    G(("because you", 64.25), ("criticise them", 65.45)),
    G(("in the name", 66.55), ("of correcting them.", 67.70)),
    G(("So consciously", 74.65), ("criticise less", 75.40)),
    G(("and appreciate", 77.45), None, ("more", 78.30)),
    G(("They'll start", 83.00), ("liking you", 83.80), ("more", 84.30)),
    G(("Number 3,", 95.48), ("You're a team", 96.35)),
    G(("against the", 97.20), ("fight.", 97.55)),
    G(("When a fight", 100.40), ("comes, don't fight each other.", 101.60)),
    G(("Together, you", 103.27), ("fight the fight.", 104.70)),
    G(("Then that situation", 111.00), ("won't separate you.", 112.90)),
    G(("You'll handle it", 113.75), None, ("beautifully", 114.85)),
    G(("Number 4,", 128.82), ("Drop your ego.", 129.55)),
    G(("Say sorry", 134.05), ("without thinking.", 135.00)),
    G(("Even if", 137.72), ("it's not your fault,", 138.25)),
    G(("accept it", 139.25), ("without thinking.", 140.10)),
    G(("Beyond who's", 158.82), ("the big one,", 159.85)),
    G(("or who's", 160.57), ("right,", 161.05)),
    G(("your relationship", 162.65), ("matters most.", 163.90)),
    G(("your relationship", 164.52), ("is bigger.", 165.30)),
    G(("That's what", 166.28), None, ("matters", 167.00)),
    G(("Number 5,", 170.42), ("Give them space.", 171.50)),
    G(("Your partner's", 175.12), ("likes,", 176.15)),
    G(("and their", 177.45), ("friendships.", 177.80)),
    G(("respect their", 180.82), ("needs.", 181.45)),
    G(("Give them the", 185.42), ("space, time", 186.00)),
    G(("and the", 187.27), ("money they need.", 187.55)),
    G(("Let them feel", 198.62), ("like themselves", 199.95)),
    G(("in that", 201.36), ("relationship.", 201.80)),
    G(("Do all this", 205.25), ("and your love", 205.75)),
    G(("will grow", 207.47), None, ("effortlessly", 207.90)),
]

# hook titles: written from the whole transcript, held 5-7 s, then captions
HOLD = round((KEEP[0][1] - KEEP[0][0]) + (KEEP[1][1] - KEEP[1][0]), 3)  # ends on a cut: 5.43 s
TITLE = {
    "bold-stack": G(("Most relationships", 0), ("die because of this", 0), ("habit", 0)),
    "cine-serif": G(("Is your love", 0), ("slowly fading away?", 0), ("watch", 0)),
    "letterbox":  G(("Stop doing this", 0), ("if you love them", 0), ("please", 0)),
    "hook-bar":   G(("Your partner won't", 0), ("tell you this, but", 0), ("listen", 0)),
    "big-word":   G(("Love dies when", 0), ("you do this daily", 0), ("unknowingly", 0)),
}
ALIGN = {"bold-stack": "left", "big-word": "left", "cine-serif": "center", "letterbox": "center", "hook-bar": "center"}
CAPY = {"bold-stack": 1110, "cine-serif": 1110, "letterbox": 1300, "hook-bar": 1120, "big-word": 1110}
SRC = {"letterbox": "assets/raw169.mp4"}
MG = {
    "bold-stack": dict(color="#ff9a2e", progress_y=190, badge_y=215, badge_x=126),
    "cine-serif": dict(color="#ffffff", progress_y=190, badge_y=215, badge_x=126),
    "letterbox":  dict(color="#ffffff", progress_y=600, badge_y=400, badge_x=None),
    "hook-bar":   dict(color="#e3101b", progress_y=288, badge_y=330, badge_x=60),
    "big-word":   dict(color="#f6efc8", progress_y=190, badge_y=215, badge_x=126),
}
TRANS = {"bold-stack": "flash", "cine-serif": "leak", "letterbox": "cut", "hook-bar": "cut", "big-word": "whip"}
ZOOM = {  # (wide from, wide to, tight from, tight to, wide y, tight y)
    "default":   (1.20, 1.30, 1.44, 1.32, -250, -340),
    "letterbox": (1.75, 1.85, 2.10, 1.95, -110, -135),
    "hook-bar":  (1.00, 1.07, 1.12, 1.04, 0, -30),
}


def ends():
    out = []
    for i, g in enumerate(C):
        first = min(v[1] for v in (g["small"], g["big"], g["accent"]) if v)
        last = max(v[1] for v in (g["small"], g["big"], g["accent"]) if v)
        nxt = min(v[1] for v in (C[i + 1]["small"], C[i + 1]["big"], C[i + 1]["accent"]) if v) if i + 1 < len(C) else 208.55
        end = nxt - 0.03 if nxt - last < 2.2 else last + 1.4
        if i == len(C) - 1:
            end = 208.54
        out.append((first - 0.03, end))
    return out


def segs(fmt):
    wf, wt, tf, tt, wy, ty = ZOOM.get(fmt, ZOOM["default"])
    out = []
    for i, (a, b) in enumerate(KEEP):
        tight = i % 2 == 1
        z0, z1, y = (tf, tt, ty) if tight else (wf, wt, wy)
        s = {"in": a, "out": b, "zoom": z0, "zoom_to": z1, "x": 0, "y": y}
        if a in POINTS and fmt != "hook-bar":
            s["transition"] = TRANS[fmt]
        out.append(s)
    return out


def part(p):
    return {"t": p[0], "at": p[1]} if p else None


for fmt in ["bold-stack", "cine-serif", "letterbox", "hook-bar", "big-word"]:
    d = os.path.join(ROOT, fmt)
    os.makedirs(os.path.join(d, "assets"), exist_ok=True)
    shutil.copy(SFX_SRC, os.path.join(d, "assets", "whoosh-short.mp3"))
    caps = []
    for g, (s, e) in zip(C, ends()):
        c = {"start": s, "end": e}
        for k in ("small", "big", "accent"):
            if g[k]:
                c[k] = part(g[k])
        caps.append(c)
    t = TITLE[fmt]
    plan = {
        "format": fmt, "layout": "stack", "align": ALIGN[fmt],
        "source": SRC.get(fmt, "assets/raw916.mp4"),
        "capY": CAPY[fmt],
        "segments": segs(fmt),
        "title_card": {"duration": HOLD, "y": CAPY[fmt] + 40,
                       "stack": {k: {"t": t[k][0]} for k in ("small", "big", "accent") if t[k]}},
        "captions": caps,
        "mg": {**MG[fmt], "total": 5, "points": POINTS},
        "punches": POINTS + [63.82, 114.85, 134.40, 167.00, 207.90],
        "sfx": [{"src": "assets/whoosh-short.mp3", "at": p, "offset": -0.12, "volume": 0.22, "duration": 1.0} for p in POINTS],
        "audio_fade": 0.03,
    }
    if fmt == "bold-stack":
        plan["ink"] = "#f4ead8"
        plan["shadow"] = "0 3px 16px rgba(0,0,0,.5)"
    if fmt == "hook-bar":
        plan["title"] = {"line1": "WHY LOVE FADES", "line2": "5 FIXES THAT WORK"}
        plan["small_px"] = 56
        plan["punches"] = []  # a punch scales the boxed stage over the header
    if fmt == "letterbox":
        plan["small_px"] = 52
        plan["big_max"] = 170
        plan["stack_box"] = 760
    json.dump(plan, open(os.path.join(d, "plan.json"), "w"), indent=1)
    print(fmt, len(plan["segments"]), "segs", len(caps), "groups")
print("output length", round(sum(b - a for a, b in KEEP), 2))
