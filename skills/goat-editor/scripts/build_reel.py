#!/usr/bin/env python3
"""Build a HyperFrames project from an edit plan (plan.json).

Usage:
    python3 build_reel.py plan.json <project_dir>

The plan describes a talking-head reel in SOURCE time (seconds in the raw
footage). This script:
  * turns `segments` (keep-ranges) into jump cuts on the output timeline,
  * remaps every caption word from source time to output time and drops words
    that fall inside a cut,
  * writes index.html (stage, punch-ins, transitions, header/letterbox, music)
    and compositions/captions*.html (word-by-word caption groups),
  * styles everything according to one of the five formats in
    references/formats.md.

Media paths in the plan are relative to the project dir (assets/...).
See references/plan-schema.md for every field.
"""
import json
import shutil
import html
import os
import sys

W, H = 1080, 1920

# --------------------------------------------------------------------------
# Format presets. Numbers decoded from the reference reels (see formats.md).
# stage = where the footage sits (x, y, w, h) on the 1080x1920 canvas.
# capY  = top of the caption block, in px from the top of the canvas.
# --------------------------------------------------------------------------
FORMATS = {
    "bold-stack": {
        "bg": "#000000",
        "stage": (0, 0, W, H),
        "capY": 1010,
        "boxW": 860,
        "css": """
  .w-lead  { font-family: 'Oswald'; font-weight: 700; text-transform: uppercase; font-size: 112px; line-height: .92; letter-spacing: -.01em; color: var(--ink); }
  .w-small { font-family: 'Oswald'; font-weight: 600; text-transform: uppercase; font-size: 50px;  line-height: 1;   color: var(--ink); }
  .w-hero  { font-family: 'Playfair Display'; font-weight: 900; font-style: italic; font-size: 132px; line-height: .9; letter-spacing: -.02em; }
  .w-hero > span { background: linear-gradient(180deg, #ffb347 0%, #e8641e 45%, #7a2a0a 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .w-script{ font-family: 'Playfair Display'; font-weight: 700; font-style: italic; font-size: 56px; line-height: 1; color: var(--ink); text-transform: none; }
  .w-hook  { font-family: 'Oswald'; font-weight: 700; text-transform: uppercase; font-size: 128px; line-height: .9; color: var(--ink); }
""",
        "ink": "#2a1810",
        "shadow": "none",
    },
    "cine-serif": {
        "bg": "#000000",
        "stage": (0, 0, W, H),
        "capY": 1130,
        "boxW": 900,
        "css": """
  .w-lead, .w-small { font-family: 'Inter'; font-weight: 700; font-size: 46px; line-height: 1.15; color: var(--ink); letter-spacing: -.01em; }
  .w-hero  { font-family: 'Playfair Display'; font-weight: 500; font-style: italic; font-size: 50px; line-height: 1.15; color: var(--ink); }
  .w-script{ font-family: 'Playfair Display'; font-weight: 500; font-style: italic; font-size: 50px; color: var(--ink); }
  .w-quote { font-family: 'Playfair Display'; font-weight: 500; font-size: 54px; line-height: 1.2; color: #f2d24b; }
  .w-hook  { font-family: 'Inter'; font-weight: 800; font-size: 76px; line-height: 1; color: var(--ink); }
  .w-hookbig { font-family: 'League Gothic'; font-size: 196px; line-height: .86; text-transform: uppercase; color: var(--ink); }
  .w-hookred { font-family: 'League Gothic'; font-size: 196px; line-height: .86; text-transform: uppercase; color: #d2141e; }
""",
        "ink": "#ffffff",
        "shadow": "0 2px 14px rgba(0,0,0,.55)",
    },
    "letterbox": {
        "bg": "#000000",
        "stage": (0, 656, W, 608),
        "capY": 900,
        "boxW": 900,
        "css": """
  .w-lead, .w-small { font-family: 'Inter'; font-weight: 800; font-size: 54px; line-height: 1.05; color: var(--ink); letter-spacing: -.02em; }
  .w-hero  { font-family: 'Playfair Display'; font-weight: 400; font-style: italic; font-size: 104px; line-height: .95; color: var(--ink); letter-spacing: -.01em; }
  .w-script{ font-family: 'Playfair Display'; font-weight: 400; font-style: italic; font-size: 72px; color: var(--ink); }
  .w-hook  { font-family: 'Inter'; font-weight: 900; font-size: 52px; text-transform: uppercase; line-height: 1; color: var(--ink); }
  .w-hookbig { font-family: 'Playfair Display'; font-weight: 400; font-style: italic; font-size: 150px; line-height: .85; color: var(--ink); }
""",
        "ink": "#ffffff",
        "shadow": "0 2px 12px rgba(0,0,0,.45)",
    },
    "hook-bar": {
        "bg": "#ffffff",
        "stage": (0, 300, W, 1260),
        "capY": 1120,
        "boxW": 940,
        "css": """
  .w-lead, .w-small { font-family: 'Inter'; font-weight: 800; font-size: 46px; line-height: 1.1; color: var(--ink); letter-spacing: -.02em; }
  .w-hero  { font-family: 'Inter'; font-weight: 900; font-size: 46px; color: var(--ink); }
  .w-script{ font-family: 'Inter'; font-weight: 800; font-size: 46px; color: var(--ink); }
  .w-hook  { font-family: 'Inter'; font-weight: 900; font-size: 46px; color: var(--ink); }
  .w-hookbig { font-family: 'Inter'; font-weight: 900; font-size: 104px; line-height: 1; letter-spacing: -.03em; color: var(--ink); }
  .hb-title { position: absolute; left: 0; right: 0; text-align: center; font-family: 'Inter'; font-weight: 900; text-transform: uppercase; letter-spacing: -.02em; line-height: 1.05; font-size: 60px; }
""",
        "ink": "#ffffff",
        "shadow": "0 2px 10px rgba(0,0,0,.6)",
    },
    "big-word": {
        "bg": "#000000",
        "stage": (0, 0, W, H),
        "capY": 1020,
        "boxW": 820,
        "css": """
  .w-lead, .w-small { font-family: 'Inter'; font-weight: 800; font-size: 44px; line-height: 1.05; color: var(--ink); letter-spacing: -.02em; }
  .w-hero  { font-family: 'Archivo Black'; font-size: 190px; line-height: .82; letter-spacing: -.045em; color: var(--ink); }
  .w-script{ font-family: 'Inter'; font-weight: 800; font-size: 34px; color: var(--ink); }
  .w-hook  { font-family: 'Inter'; font-weight: 800; font-size: 56px; color: var(--ink); }
""",
        "ink": "#f6efc8",
        "shadow": "0 3px 18px rgba(0,0,0,.35)",
    },
}


def esc(s):
    return html.escape(str(s), quote=True)


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


class Timeline:
    """Maps source seconds -> output seconds through the keep-ranges."""

    def __init__(self, segments):
        self.segs = []
        t = 0.0
        for s in segments:
            a, b = float(s["in"]), float(s["out"])
            if b <= a:
                raise SystemExit(f"segment out <= in: {s}")
            self.segs.append({**s, "in": a, "out": b, "start": t, "dur": b - a})
            t += b - a
        self.total = t

    def map(self, src_t, snap="next"):
        for s in self.segs:
            if s["in"] <= src_t < s["out"]:
                return s["start"] + (src_t - s["in"])
        if snap is None:
            return None
        for s in self.segs:  # inside a cut: snap to the next kept frame
            if src_t < s["in"]:
                return s["start"]
        return self.total

    def inside(self, src_t):
        return any(s["in"] <= src_t < s["out"] for s in self.segs)


def build_captions(plan, tl, fmt_name, behind):
    """Return (html, end_time) for the caption composition holding groups with
    behind == `behind`."""
    F = FORMATS[fmt_name]
    groups_html, js = [], []
    gi = 0
    tc = plan.get("title_card")
    hold = float(tc.get("duration", 3.0)) if tc else 0.0  # no captions before this (output s)

    # The title card: its own group in OUTPUT time, 0.1 s -> hold.
    if tc and not behind and tc.get("lines"):
        gid = "gt"
        lines_html = []
        n = 0
        for li, line in enumerate(tc["lines"]):
            spans = []
            for wi, w in enumerate(line["words"]):
                wid = f"gtw{li}_{wi}"
                at = 0.1 + 0.18 * n
                n += 1
                inner = esc(w["t"])
                if w.get("s") == "hero" and fmt_name == "bold-stack":
                    inner = f"<span>{inner}</span>"
                spans.append(f'<span id="{wid}" class="w w-{w.get("s","hook")}">{inner}</span>')
                js.append(
                    f'tl.fromTo("#{wid}",{{opacity:0,y:24,scale:1.12,filter:"blur(8px)"}},'
                    f'{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:0.22,ease:"expo.out"}},{at:.3f});'
                )
            lines_html.append(f'<div class="ln" style="text-align:{line.get("align","center")}">' + "".join(spans) + "</div>")
        groups_html.append(
            f'<div id="{gid}" class="grp" style="top:{tc.get("y", plan.get("capY", F["capY"]) - 80)}px">'
            f'<div class="box" style="width:{tc.get("boxW", F["boxW"])}px">' + "".join(lines_html) + "</div></div>"
        )
        js.append(f'tl.set("#{gid}",{{opacity:1,visibility:"visible"}},0.05);')
        js.append(f'tl.set("#{gid}",{{opacity:0,visibility:"hidden"}},{hold:.3f});')
        gi += 1

    for g in plan.get("captions", []):
        if bool(g.get("behind", False)) != behind:
            continue
        words = []
        for li, line in enumerate(g["lines"]):
            for w in line["words"]:
                if not tl.inside(float(w["at"])):
                    continue  # word was cut out
                if tl.map(float(w["at"])) < hold:
                    continue  # title card owns the opening
                words.append((li, w))
        if not words:
            continue
        g_start = max(tl.map(float(g.get("start", words[0][1]["at"]))), hold)
        g_end_src = float(g["end"])
        g_end = tl.map(g_end_src) if tl.inside(g_end_src) else None
        if g_end is None or g_end <= g_start:
            # end fell in a cut: close at the end of the segment holding the start
            for s in tl.segs:
                if s["start"] <= g_start < s["start"] + s["dur"]:
                    g_end = s["start"] + s["dur"]
                    break
        gid = f"g{gi}"
        gi += 1
        y = g.get("y", plan.get("capY", F["capY"]))
        lines_html = []
        for li, line in enumerate(g["lines"]):
            spans = []
            for wi, w in enumerate(line["words"]):
                if not tl.inside(float(w["at"])) or tl.map(float(w["at"])) < hold:
                    continue
                wid = f"{gid}w{li}_{wi}"
                style = w.get("s", "lead")
                inner = esc(w["t"])
                if style == "hero" and fmt_name == "bold-stack":
                    inner = f"<span>{inner}</span>"
                spans.append(f'<span id="{wid}" class="w w-{style}">{inner}</span>')
                at = tl.map(float(w["at"]))
                js.append(
                    f'tl.fromTo("#{wid}",{{opacity:0,y:18,scale:1.08,filter:"blur(6px)"}},'
                    f'{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:0.14,ease:"expo.out"}},{at:.3f});'
                )
            if spans:
                align = line.get("align", "center")
                lines_html.append(
                    f'<div class="ln" style="text-align:{align}">' + " ".join(spans) + "</div>"
                )
        groups_html.append(
            f'<div id="{gid}" class="grp" style="top:{y}px">'
            f'<div class="box" style="width:{g.get("boxW", F["boxW"])}px">'
            + "".join(lines_html)
            + "</div></div>"
        )
        js.append(f'tl.set("#{gid}",{{opacity:1,visibility:"visible"}},{g_start:.3f});')
        js.append(f'tl.set("#{gid}",{{opacity:0,visibility:"hidden"}},{g_end:.3f});')

    comp_id = "captions-behind" if behind else "captions"
    doc = f"""<template>
  <style>
  #root {{ position: absolute; inset: 0; --ink: {plan.get('ink', F['ink'])}; }}
  .grp {{ position: absolute; left: 0; width: 100%; opacity: 0; visibility: hidden; overflow: visible; }}
  .box {{ margin: 0 auto; overflow: visible; }}
  .ln  {{ white-space: nowrap; font-size: 0; }}
  .w   {{ display: inline-block; margin: 0 .13em; text-shadow: {plan.get('shadow', F['shadow'])}; transform-origin: 50% 70%; }}
  {F['css']}
  {('.w-hero > span { background-image: ' + plan['hero_gradient'] + ' !important; }') if plan.get('hero_gradient') else ''}
  </style>
  <div id="root" data-composition-id="{comp_id}" data-width="{W}" data-height="{H}">
    {''.join(groups_html)}
  </div>
  <script>
    // shrink any line wider than its box (deterministic, runs once)
    document.querySelectorAll('#root .box').forEach(function(box){{
      box.querySelectorAll('.ln').forEach(function(ln){{
        var max = box.clientWidth, w = ln.scrollWidth;
        if (w > max) {{ ln.style.fontSize = '0px'; ln.querySelectorAll('.w').forEach(function(s){{
          var fs = parseFloat(getComputedStyle(s).fontSize) || 48; s.style.fontSize = (fs * max / w) + 'px'; }}); }}
      }});
    }});
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + j for j in js).strip()}
    window.__timelines["{comp_id}"] = tl;
  </script>
</template>
"""
    return doc, gi


# --------------------------------------------------------------------------
# "stack" caption layout (user's alignment reference, Nov 2026):
#   small line  (~70 px)
#   BIG LINE    (auto-fit to the 828 px box, ~1.73x the small line)
#   accent      (serif italic, right-aligned under the big line; optional)
# The whole block is either centred or left-aligned (x = 126) for the whole
# video. Each line pops in at its own time; the group hard-cuts at its end.
# --------------------------------------------------------------------------
# The user's font system: one PRIMARY face (headline/caption lines 1-2) and one
# SECONDARY script face (line 3: a single cursive word). Files live in the
# skill's assets/fonts and are copied into each project's assets/fonts.
FONT_FILES = {
    "Europa Grotesk": "EuropaGrotesk-SHBold.otf", "SF Pro Display": "SF-Pro-Display-Bold.otf",
    "Clausten": "Clausten.otf", "Poppins": "Poppins-SemiBold.ttf",
    "Autography": "Autography.otf", "Palisade": "Palisade.otf",
    "Priestacy": "Priestacy.otf", "Roundhand": "Roundhand-Regular.ttf",
}
# primary/secondary pairing per format (any of the user's 20 pairings can be set
# per plan with plan["fonts"] = {"primary": ..., "secondary": ...})
FONT_PAIRS = {
    "bold-stack": ("Europa Grotesk", "Autography"),
    "cine-serif": ("Clausten", "Palisade"),
    "letterbox":  ("SF Pro Display", "Priestacy"),
    "hook-bar":   ("Inter", "Roundhand"),
    "big-word":   ("Poppins", "Autography"),
}
PRIMARY_CSS = {
    "Europa Grotesk": "font-family:'Europa Grotesk';letter-spacing:-.02em",
    "SF Pro Display": "font-family:'SF Pro Display';letter-spacing:-.025em",
    "Clausten": "font-family:'Clausten';letter-spacing:-.01em",
    "Poppins": "font-family:'Poppins';font-weight:600;letter-spacing:-.04em",
    "Inter": "font-family:'Inter';font-weight:800;letter-spacing:-.035em",
}
# script faces differ a lot in x-height: size multiplier vs the small line
SECONDARY_SCALE = {"Playfair Display": 1.9, "Autography": 3.3, "Palisade": 3.5, "Priestacy": 2.8, "Roundhand": 3.0}


def font_faces(names):
    return "".join(f"@font-face{{font-family:'{n}';src:url('assets/fonts/{FONT_FILES[n]}');}}"
                   for n in names if n in FONT_FILES)


def build_stack_captions(plan, tl, fmt_name):
    F = FORMATS[fmt_name]
    prim, sec = FONT_PAIRS[fmt_name]
    if plan.get("fonts"):
        prim, sec = plan["fonts"].get("primary", prim), plan["fonts"].get("secondary", sec)
    # fonts are not shipped with the public skill: fall back to bundled faces
    # when a file is missing from assets/fonts (Inter + Playfair Display italic)
    fdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
    have = lambda n: n not in FONT_FILES or os.path.exists(os.path.join(fdir, FONT_FILES[n]))
    if not have(prim):
        print(f"[fonts] {prim} not in assets/fonts, using Inter", file=sys.stderr); prim = "Inter"
    if not have(sec):
        print(f"[fonts] {sec} not in assets/fonts, using Playfair Display italic", file=sys.stderr); sec = "Playfair Display"
    SF = {"sm": PRIMARY_CSS[prim], "bg": PRIMARY_CSS[prim],
          "ac": "font-family:'Playfair Display';font-style:italic;font-weight:700" if sec == "Playfair Display" else f"font-family:'{sec}'"}
    sec_scale = SECONDARY_SCALE.get(sec, 2.0)
    align = plan.get("align", "center")
    boxw = int(plan.get("stack_box", 828))
    boxx = int(plan.get("stack_x", (W - boxw) // 2))
    small_px = float(plan.get("small_px", 70))
    big_max = float(plan.get("big_max", 230))
    ratio = float(plan.get("ratio", 1.73))
    ink = plan.get("ink", F["ink"])
    shadow = plan.get("shadow", F["shadow"])
    grad = plan.get("hero_gradient", "linear-gradient(180deg,#ffe08a 0%,#ff9a2e 50%,#e2451c 100%)")
    tc = plan.get("title_card")
    hold = float(tc.get("duration", 3.0)) if tc else 0.0
    groups, js = [], []

    def block(gid, parts, y):
        rows = []
        for key, cls in (("small", "sm"), ("big", "bg"), ("accent", "ac")):
            part = parts.get(key)
            if not part:
                continue
            inner = esc(part["t"])
            rows.append(f'<div id="{gid}{cls}" class="{cls}">{inner}</div>')
        return (f'<div id="{gid}" class="grp" style="top:{y}px">'
                f'<div class="blk">{"".join(rows)}</div></div>')

    def reveal(gid, cls, at):
        js.append(f'tl.fromTo("#{gid}{cls}",{{opacity:0,y:22,filter:"blur(8px)"}},'
                  f'{{opacity:1,y:0,filter:"blur(0px)",duration:0.2,ease:"expo.out"}},{at:.3f});')

    y0 = int(plan.get("capY", F["capY"]))
    # title card (output time)
    if tc:
        parts = tc["stack"]
        groups.append(block("gt", parts, tc.get("y", y0 - 60)))
        t = 0.12
        for cls, key in (("sm", "small"), ("bg", "big"), ("ac", "accent")):
            if parts.get(key):
                reveal("gt", cls, t)
                t += 0.22
        js.append('tl.set("#gt",{opacity:1,visibility:"visible"},0.05);')
        js.append(f'tl.set("#gt",{{opacity:0,visibility:"hidden"}},{hold:.3f});')

    n = 0
    for g in plan.get("captions", []):
        parts = {k: g[k] for k in ("small", "big", "accent") if g.get(k)}
        live = {k: v for k, v in parts.items() if tl.inside(float(v["at"])) and tl.map(float(v["at"])) >= hold}
        if not live:
            continue
        gid = f"g{n}"
        n += 1
        g_start = max(tl.map(float(g["start"])) if tl.inside(float(g["start"])) else
                      min(tl.map(float(v["at"])) for v in live.values()), hold)
        g_end_src = float(g["end"])
        g_end = tl.map(g_end_src) if tl.inside(g_end_src) else None
        if g_end is None or g_end <= g_start:
            for s in tl.segs:
                if s["start"] <= g_start < s["start"] + s["dur"]:
                    g_end = s["start"] + s["dur"]
                    break
        groups.append(block(gid, live, g.get("y", y0)))
        for cls, key in (("sm", "small"), ("bg", "big"), ("ac", "accent")):
            if key in live:
                reveal(gid, cls, max(tl.map(float(live[key]["at"])), g_start))
        if g.get("pop"):
            js.append(f'tl.fromTo("#{gid}bg",{{scale:1.18}},{{scale:1,duration:0.35,ease:"back.out(2)"}},{tl.map(float(live["big"]["at"])) if "big" in live else g_start:.3f});')
        js.append(f'tl.set("#{gid}",{{opacity:1,visibility:"visible"}},{g_start:.3f});')
        js.append(f'tl.set("#{gid}",{{opacity:0,visibility:"hidden"}},{g_end:.3f});')

    pad_left = f"padding-left:{boxx}px;" if align == "left" else ""
    doc = f"""<template>
  <style>
  {font_faces([prim, sec])}
  #root {{ position: absolute; inset: 0; }}
  .grp {{ position: absolute; left: 0; width: 100%; opacity: 0; visibility: hidden; overflow: visible;
         text-align: {"left" if align == "left" else "center"}; {pad_left} box-sizing: border-box; }}
  .blk {{ display: inline-block; text-align: {"left" if align == "left" else "center"}; color: {ink}; }}
  .blk > div {{ white-space: nowrap; text-shadow: {shadow}; transform-origin: {"0% 60%" if align == "left" else "50% 60%"}; }}
  .sm {{ {SF['sm']}; font-size: {small_px}px; line-height: 1.02; }}
  .bg {{ {SF['bg']}; font-size: {small_px * ratio:.0f}px; line-height: .98; }}
  .ac {{ {SF['ac']}; font-size: {small_px * sec_scale:.0f}px; line-height: 1.15; text-align: {"left" if align == "left" else "center"}; margin-top: -.02em; text-transform: none; letter-spacing: 0; }}
  .grad {{ background-image: {grad}; -webkit-background-clip: text; background-clip: text; color: transparent; text-shadow: none; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
    {''.join(groups)}
  </div>
  <script>
    // Fit: big line fills the {boxw}px box (capped at {big_max}px); if that makes it
    // smaller than {ratio}x the small line, shrink the small line to keep the ratio;
    // a small line wider than the box is shrunk to fit. Deterministic, runs once.
    document.querySelectorAll('#root .blk').forEach(function(b){{
      var bg = b.querySelector('.bg'), sm = b.querySelector('.sm'), ac = b.querySelector('.ac');
      var BOX = {boxw}, SMALL = {small_px}, R = {ratio}, MAX = {big_max};
      var big = SMALL * R;
      if (bg) {{
        bg.style.fontSize = '100px';
        var w100 = bg.scrollWidth || 1;
        big = Math.min(MAX, BOX / w100 * 100);
        bg.style.fontSize = big + 'px';
      }}
      var smallPx = Math.min(SMALL, big / R * 1.12);
      if (sm) {{
        sm.style.fontSize = smallPx + 'px';
        if (sm.scrollWidth > BOX) sm.style.fontSize = (smallPx * BOX / sm.scrollWidth) + 'px';
      }}
      if (ac) {{ ac.style.fontSize = (smallPx * {sec_scale}) + 'px'; }}
    }});
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + j for j in js).strip()}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
    return doc, n + (1 if tc else 0)


def build(plan_path, out_dir):
    plan = json.load(open(plan_path))
    fmt_name = plan.get("format", "cine-serif")
    if fmt_name not in FORMATS:
        raise SystemExit(f"unknown format {fmt_name}; use one of {list(FORMATS)}")
    F = FORMATS[fmt_name]
    tl = Timeline(plan["segments"])
    total = round(tl.total, 3)
    src = plan["source"]
    sx, sy, sw, sh = plan.get("stage", F["stage"])
    cutout = plan.get("cutout")

    os.makedirs(os.path.join(out_dir, "compositions"), exist_ok=True)
    fsrc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
    if os.path.isdir(fsrc):
        os.makedirs(os.path.join(out_dir, "assets", "fonts"), exist_ok=True)
        for fn in os.listdir(fsrc):
            shutil.copy(os.path.join(fsrc, fn), os.path.join(out_dir, "assets", "fonts", fn))

    seg_html, cut_html, root_js = [], [], []
    for i, s in enumerate(tl.segs):
        z = float(s.get("zoom", 1.0))
        ox, oy = float(s.get("x", 0)), float(s.get("y", 0))
        push = float(s.get("push", 0.0))  # extra scale reached by the end of the segment
        for kind, prefix, media, extra in (
            ("seg", "seg", src, 'data-has-audio="true"' + (f' data-fade-in="{plan["audio_fade"]}" data-fade-out="{plan["audio_fade"]}"' if plan.get("audio_fade") else "")),
            ("cut", "cseg", cutout, 'muted data-layout-allow-occlusion'),
        ):
            if kind == "cut" and not cutout:
                continue
            # cutout_timeline "output": the cutout was made from the already
            # jump-cut edit, so its clock is the output clock.
            mstart = s["start"] if (kind == "cut" and plan.get("cutout_timeline") == "output") else s["in"]
            tag = (
                f'<div id="{prefix}{i}" class="seg"><video id="{prefix}v{i}" class="clip" '
                f'src="{esc(media)}" data-start="{s["start"]:.3f}" data-duration="{s["dur"]:.3f}" '
                f'data-media-start="{mstart:.3f}" data-track-index="{1 if kind=="seg" else 6}" {extra} playsinline></video></div>'
            )
            (seg_html if kind == "seg" else cut_html).append(tag)
            root_js.append(f'tl.set("#{prefix}{i}",{{scale:{z},x:{ox},y:{oy}}},0);')
            zto = s.get("zoom_to")
            if zto is not None:
                root_js.append(
                    f'tl.fromTo("#{prefix}{i}",{{scale:{z}}},{{scale:{float(zto)},duration:{s["dur"]:.3f},ease:"sine.inOut"}},{s["start"]:.3f});'
                )
            elif push:
                root_js.append(
                    f'tl.fromTo("#{prefix}{i}",{{scale:{z}}},{{scale:{z+push},duration:{s["dur"]:.3f},ease:"none"}},{s["start"]:.3f});'
                )
        # transition INTO this segment
        tr = s.get("transition", "cut")
        t0 = s["start"]
        if i > 0 and tr in ("flash", "leak", "whip"):
            el = {"flash": "#fx-flash", "leak": "#fx-leak", "whip": "#fx-flash"}[tr]
            root_js.append(
                f'tl.fromTo("{el}",{{opacity:0}},{{opacity:{0.85 if tr!="leak" else 0.9},duration:0.08,ease:"power2.in",immediateRender:false}},{max(t0-0.08,0):.3f});'
            )
            root_js.append(
                f'tl.to("{el}",{{opacity:0,duration:{0.35 if tr!="leak" else 0.55},ease:"power2.out"}},{t0:.3f});'
            )
            if tr == "whip":
                root_js.append(
                    f'tl.fromTo("#seg{i}",{{x:{ox-90},filter:"blur(10px)"}},{{x:{ox},filter:"blur(0px)",duration:0.22,ease:"expo.out"}},{t0:.3f});'
                )

    # B-roll cutaways (source time `at` = where it lands, plays its own media)
    broll_html = []
    for j, b in enumerate(plan.get("broll", [])):
        st = tl.map(float(b["at"]))
        dur = float(b["duration"])
        broll_html.append(
            f'<video id="broll{j}" class="clip broll" src="{esc(b["src"])}" data-start="{st:.3f}" '
            f'data-duration="{dur:.3f}" data-media-start="{float(b.get("media_start",0)):.3f}" '
            f'data-track-index="2" muted playsinline></video>'
        )

    if plan.get("layout") == "stack":
        caps_front, n_front = build_stack_captions(plan, tl, fmt_name)
    else:
        caps_front, n_front = build_captions(plan, tl, fmt_name, behind=False)
    open(os.path.join(out_dir, "compositions", "captions.html"), "w").write(caps_front)
    caps_behind, n_behind = build_captions(plan, tl, fmt_name, behind=True)
    if n_behind:
        if not cutout:
            print("warning: captions marked behind but no cutout given; they will sit on the footage")
        open(os.path.join(out_dir, "compositions", "captions-behind.html"), "w").write(caps_behind)

    # header for hook-bar
    header = ""
    title = plan.get("title") or {}
    if fmt_name == "hook-bar":
        l1, l2 = esc(title.get("line1", "")), esc(title.get("line2", ""))
        header = (
            f'<div id="hb1" class="hb-title" style="top:150px;color:#e3101b">{l1}</div>'
            f'<div id="hb2" class="hb-title" style="top:218px;color:#111">{l2}</div>'
        )
        root_js.append('tl.fromTo("#hb1",{opacity:0,y:-20},{opacity:1,y:0,duration:0.3,ease:"expo.out"},0.05);')
        root_js.append('tl.fromTo("#hb2",{opacity:0,y:-20},{opacity:1,y:0,duration:0.3,ease:"expo.out"},0.2);')

    # ---- motion graphics: point badges + progress bar ------------------
    mg_html, mg_css = "", ""
    mg = plan.get("mg")
    if mg:
        col = mg.get("color", "#ffffff")
        mg_total = int(mg.get("total", len(mg.get("points", []))))
        py, by = int(mg.get("progress_y", 200)), int(mg.get("badge_y", 240))
        bx = mg.get("badge_x")  # None = centred
        hold_mg = float((plan.get("title_card") or {}).get("duration", 0))
        mg_css = f"""
  #mg-prog {{ position: absolute; left: 150px; right: 150px; top: {py}px; height: 7px; display: flex; gap: 12px; z-index: 7; opacity: 0; }}
  .pg {{ flex: 1; background: rgba(255,255,255,.22); border-radius: 4px; overflow: hidden; }}
  .pgf {{ width: 100%; height: 100%; background: {col}; }}
  .bdg {{ position: absolute; top: {by}px; {"left:%dpx;" % bx if bx is not None else "left:0;width:100%;text-align:center;"} z-index: 7; opacity: 0; white-space: nowrap; }}
  .bdg .num {{ font-family: 'Poppins'; font-weight: 800; font-size: 150px; line-height: 1; letter-spacing: -.05em; color: transparent; -webkit-text-stroke: 3px {col}; }}
  .bdg .of {{ font-family: 'Poppins'; font-weight: 600; font-size: 46px; color: {col}; margin-left: 10px; letter-spacing: -.03em; }}
"""
        mg_html = '<div id="mg-prog">' + "".join(f'<div class="pg"><div id="pgf{k}" class="pgf"></div></div>' for k in range(mg_total)) + "</div>"
        root_js.append(f'tl.set(".pgf",{{scaleX:0,transformOrigin:"0% 50%"}},0);')
        root_js.append(f'tl.fromTo("#mg-prog",{{opacity:0,y:-10}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},{hold_mg + 0.05:.3f});')
        for k, at in enumerate(mg.get("points", [])):
            t = tl.map(float(at))
            mg_html += f'<div id="bdg{k}" class="bdg"><span class="num">{k+1:02d}</span><span class="of">/{mg_total:02d}</span></div>'
            root_js.append(f'tl.fromTo("#bdg{k}",{{opacity:0,x:-70,scale:0.9}},{{opacity:1,x:0,scale:1,duration:0.45,ease:"expo.out"}},{t:.3f});')
            root_js.append(f'tl.to("#bdg{k}",{{opacity:0,x:40,duration:0.3,ease:"power2.in"}},{t + 1.9:.3f});')
            root_js.append(f'tl.to("#pgf{k}",{{scaleX:1,duration:0.7,ease:"power3.out"}},{t + 0.1:.3f});')

    root_js.insert(0, 'tl.set("#stage",{scale:1},0); tl.set("#fx-flash",{opacity:0},0); tl.set("#fx-leak",{opacity:0},0);')
    # quick zoom punches on the whole stage (source times)
    for at in plan.get("punches", []):
        t = tl.map(float(at))
        root_js.append(f'tl.fromTo("#stage",{{scale:1.07}},{{scale:1,duration:0.45,ease:"power3.out",immediateRender:false}},{t:.3f});')

    sfx_html = ""
    for j, fx in enumerate(plan.get("sfx", [])):
        t = tl.map(float(fx["at"])) + float(fx.get("offset", 0))
        sfx_html += (f'<audio id="sfx{j}" class="clip" src="{esc(fx["src"])}" data-start="{max(t,0):.3f}" '
                     f'data-duration="{float(fx.get("duration", 1.2)):.3f}" data-volume="{fx.get("volume", 0.25)}" data-track-index="{10 + j % 3}"></audio>')

    music = plan.get("music")
    music_html = ""
    if music:
        music_html = (
            f'<audio id="music" class="clip" src="{esc(music["src"])}" data-start="0" data-duration="{total}" '
            + (f'data-media-start="{music["media_start"]}" ' if music.get("media_start") else "") + f'data-volume="{music.get("volume", 0.12)}" data-fade-in="0.5" data-fade-out="1.2" data-track-index="9"></audio>'
        )

    cap_hosts = (
        f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
        f'data-start="0" data-duration="{total}" data-track-index="7" data-track-kind="captions" '
        f'data-width="{W}" data-height="{H}" style="position:absolute;inset:0;z-index:5"></div>'
    )
    if n_behind:
        cap_hosts += (
            f'<div id="captions-behind" data-composition-id="captions-behind" data-composition-src="compositions/captions-behind.html" '
            f'data-start="0" data-duration="{total}" data-track-index="5" data-track-kind="captions" '
            f'data-width="{W}" data-height="{H}" style="position:absolute;inset:0;z-index:3"></div>'
        )

    hb_css = FORMATS["hook-bar"]["css"] if fmt_name == "hook-bar" else ""
    index = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width={W}, height={H}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {F['bg']}; }}
  #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {F['bg']}; }}
  #bg {{ position: absolute; inset: 0; background: {F['bg']}; }}
  .stage {{ position: absolute; left: {sx}px; top: {sy}px; width: {sw}px; height: {sh}px; overflow: hidden; }}
  .seg {{ position: absolute; inset: 0; transform-origin: 50% 38%; }}
  .seg video, .broll {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
  #stage {{ z-index: 1; }}
  #cutstage {{ z-index: 4; pointer-events: none; }}
  #fx-flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 8; }}
  #fx-leak {{ position: absolute; inset: 0; opacity: 0; z-index: 8; mix-blend-mode: screen;
    background: radial-gradient(120% 80% at 30% 40%, rgba(255,190,90,.95), rgba(240,110,40,.75) 45%, rgba(170,40,30,.0) 80%); }}
  {hb_css}
  .hb-title {{ z-index: 6; }}
  #stage {{ transform-origin: 50% 40%; }}
  {mg_css}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
  <div id="bg"></div>
  <div id="stage" class="stage">
    {''.join(seg_html)}
    {''.join(broll_html)}
  </div>
  {cap_hosts}
  <div id="cutstage" class="stage">{''.join(cut_html)}</div>
  {header}
  {mg_html}
  {sfx_html}
  <div id="fx-flash"></div>
  <div id="fx-leak"></div>
  {music_html}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join('  ' + j for j in root_js).strip()}
  window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(out_dir, "index.html"), "w").write(index)
    print(json.dumps({
        "format": fmt_name,
        "output_duration": total,
        "segments": len(tl.segs),
        "caption_groups": n_front + n_behind,
        "behind_groups": n_behind,
        "broll": len(broll_html),
    }))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    build(sys.argv[1], sys.argv[2])
