#!/usr/bin/env python3
"""Render vertical (1080x1920) Shorts with burned-in captions, hook headline and name tag.

usage: render.py WORKDIR clips.json --video video.mp4 --out OUTDIR [--only "Short 1 - ..."]

clips.json:
{
  "tag": "COACH VEE ANTONIO",                       # small label above the hook (optional)
  "clips": [{
     "name": "Short 1 - Love coach pero iniwan",    # output file name (letters, digits, spaces, - _ .)
     "hook": "Love coach siya sa 500 tao...\\Nhabang nawawala ang asawa niya",   # \\N = line break
     "parts": [[2887.55, 2900.62], [2902.38, 2905.2], [2927.2, 2940.75]],          # source seconds, joined in order
     "caps":  [[2887.61, 2891.40, "We're not gonna be together, pero I had a speaking engagement in PICC."],
               [2930.01, 2931.66, "naghintay ako ng *hug.*"]]                       # *word* = highlighted
  }]
}
Each part is split automatically at camera cuts (WORKDIR/centroids.npy + cameras.json) and every run
gets the crop of its camera, so the vertical frame follows the edit. Render one clip per call if your
shell has a time limit (~30 s of 1080p takes 25-60 s).
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import runs_in

# ---------------- house style ----------------
STYLE = dict(
    cap_font="Lato Black", cap_size=82, cap_margin_v=560,          # captions sit in the middle-lower third, clear of Shorts UI
    hook_font="Lato Black", hook_size=64, hook_margin_v=190,        # black box headline at top
    tag_font="Lato Black", tag_size=34, tag_margin_v=128,
    highlight="&H00E1FF&",                                           # ASS BGR -> gold/yellow
    max_words=4, max_chars=15,                                       # caption chunking
)
FALLBACK_FONTS = ["Lato Black", "Montserrat Black", "Arial Black", "DejaVu Sans"]

def venc(q):
    """Video encoder args. YTS_ENCODER=qsv uses the Intel graphics card (benchmark knob); default libx264 on the CPU."""
    if os.environ.get("YTS_ENCODER") == "qsv":
        return ["-c:v", "h264_qsv", "-preset", "veryfast", "-global_quality", str(q)]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(q)]

def font_ok(name):
    try: return name.lower() in subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout.lower()
    except Exception: return True  # macOS without fc-list: libass uses CoreText
def pick_font(pref):
    for f in [pref] + FALLBACK_FONTS:
        if font_ok(f): return f
    return pref

def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def tsec(x): h, m, s = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
CACHE = os.environ.get("YTS_CACHE", os.path.expanduser("~/.cache/yt-shorts"))
spec_accent = "#FFE100"

def build(c, a, cams, tag):
    # 1) split parts at camera cuts
    segs = []
    for p in c["parts"]:
        s, e = p[0], p[1]
        if len(p) > 2: segs.append((s, e, str(p[2]))); continue
        for rs, re_, cl in runs_in(a.video, s, e, a.workdir): segs.append((rs, re_, str(cl)))
    crops = cams["crops"]; off = []; acc = 0
    for s, e, cl in segs: off.append((s, e, acc)); acc += e - s
    total = acc
    def mp(t):
        for s, e, o in off:
            if s - 0.05 <= t <= e + 0.05: return o + min(max(t, s), e) - s
        return None
    # 2) captions: chunk words, time proportional to characters
    ev = []
    for t0, t1, text in c["caps"]:
        words = text.split(); chunks, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= STYLE["max_words"] or len(" ".join(cur)) >= STYLE["max_chars"] or w[-1] in ",.?!": chunks.append(cur); cur = []
        if cur: chunks.append(cur)
        L = [sum(len(w) + 1 for w in ch) for ch in chunks]; T = sum(L); t = t0; emph = False
        for ch, l in zip(chunks, L):
            d = (t1 - t0) * l / T; x0, x1 = mp(t), mp(t + d); out = []
            for w in ch:
                if w.startswith("*"): emph = True
                out.append(("{\\c" + STYLE["highlight"] + "}" if emph else "{\\c&HFFFFFF&}") + w.replace("*", ""))
                if w.rstrip(",.?!").endswith("*") or w.endswith("*"): emph = False
            if x0 is not None and x1 is not None and x1 > x0: ev.append((x0, x1, " ".join(out)))
            t += d
    ev.sort(); ev2 = []
    for i, (x0, x1, x) in enumerate(ev):
        nb = ev[i + 1][0] if i + 1 < len(ev) else total
        ev2.append((x0, min(nb if nb - x1 < 0.6 else x1, total), x))
    S = STYLE; cf, hf, tf = pick_font(S["cap_font"]), pick_font(S["hook_font"]), pick_font(S["tag_font"])
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
           "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           f"Style: Cap,{cf},{S['cap_size']},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,2,90,90,{S['cap_margin_v']},1",
           f"Style: Hook,{hf},{S['hook_size']},&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,-1,0,0,0,100,100,0,0,3,18,0,8,70,70,{S['hook_margin_v']},1",
           f"Style: Tag,{tf},{S['tag_size']},{S['highlight']},&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,3,1,8,70,70,{S['tag_margin_v']},1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    if c.get("hook"): ass.append(f"Dialogue: 1,{ts(0)},{ts(total)},Hook,,0,0,0,,{c['hook']}")
    if tag: ass.append(f"Dialogue: 1,{ts(0)},{ts(total)},Tag,,0,0,0,,{tag}")
    for x0, x1, x in ev2: ass.append(f"Dialogue: 0,{ts(x0)},{ts(x1)},Cap,,0,0,0,,{{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{x}")
    os.makedirs(f"{a.workdir}/render", exist_ok=True)
    assf = f"{a.workdir}/render/{c['name']}.ass"; open(assf, "w", encoding="utf-8").write("\n".join(ass) + "\n")
    # 3) base cut: one input per camera run, crop -> 1080x1920, short audio fades at joins, concat (no captions yet)
    rd = f"{a.workdir}/render"; base = f"{rd}/{c['name']}.base.mp4"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for s, e, cl in segs: cmd += ["-ss", f"{s:.3f}", "-t", f"{e-s:.3f}", "-i", a.video]
    fc = []
    for i, (s, e, cl) in enumerate(segs):
        w, h, x, y = crops.get(cl, crops["default"]); d = e - s
        fc.append(f"[{i}:v]crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,setsar=1,fps=30000/1001,format=yuv420p[v{i}]")
        fc.append(f"[{i}:a]aresample=48000,afade=t=in:d=0.03,afade=t=out:st={max(0, d-0.04):.3f}:d=0.04[a{i}]")
    n = len(segs)
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[cv]", "-map", "[ca]", *venc(16),
            "-c:a", "aac", "-b:a", "256k", base]
    subprocess.run(cmd, check=True)
    # 4) effects (optional)
    src = base; hide = {"hide_hook": [], "hide_caps": []}
    if c.get("effects"):
        from fx import run as fx_run
        fxs = []
        for k, ef in enumerate(c["effects"]):
            ef = dict(ef)
            if "at" in ef: ef["t"] = mp(ef.pop("at"))
            if ef.get("t") is None: print(f"  WARNING: effect {ef.get('type')} starts outside the clip; skipped"); continue
            ef["dur"] = min(float(ef["dur"]), total - ef["t"])
            for key in ("media", "bg_media"):
                m = ef.get(key)
                if isinstance(m, dict) and "src" in m:  # footage from the source video: {"src": [start, end], "crop": [w,h,x,y] (optional)}
                    mp4 = f"{rd}/{c['name']}.{key}{k}.mp4"; s0, s1 = m["src"]; vf = (f"crop={m['crop'][0]}:{m['crop'][1]}:{m['crop'][2]}:{m['crop'][3]}," if m.get("crop") else "") + "scale=-2:1080"
                    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{s1-s0:.3f}", "-i", a.video, "-an", "-vf", vf,
                                    *venc(18), mp4], check=True); ef[key] = mp4
            fxs.append(ef)
        src = f"{rd}/{c['name']}.fx.mp4"
        hide = fx_run(base, src, {"accent": spec_accent, "effects": fxs, "sfx_volume": c.get("sfx_volume", 0.35)})
        json.dump([[ef["t"], ef["t"] + ef["dur"], ef["type"]] for ef in fxs], open(f"{rd}/{c['name']}.fxwin.json", "w"))
    # 5) finish: captions + hook + tag (hidden where effects carry their own text), loudness
    def visible(x0, x1, key):
        segs_ = [(x0, x1)]
        for h0, h1 in hide[key]:
            nxt = []
            for p0, p1 in segs_:
                if h1 <= p0 or h0 >= p1: nxt.append((p0, p1)); continue
                if p0 < h0: nxt.append((p0, h0))
                if h1 < p1: nxt.append((h1, p1))
            segs_ = nxt
        return [(p0, p1) for p0, p1 in segs_ if p1 - p0 > 0.05]
    final = ass[:ass.index("[Events]") + 2]
    for line in ass[ass.index("[Events]") + 2:]:
        parts_ = line.split(",", 9); style = parts_[3]; t0 = tsec(parts_[1]); t1 = tsec(parts_[2])
        key = "hide_caps" if style == "Cap" else "hide_hook"
        for p0, p1 in visible(t0, t1, key):
            parts_[1], parts_[2] = ts(p0), ts(p1); final.append(",".join(parts_))
    open(assf, "w", encoding="utf-8").write("\n".join(final) + "\n")
    esc = assf.replace("\\", "/").replace(":", "\\:").replace("'", "\\'"); fdir = os.path.join(CACHE, "fonts")
    fesc = fdir.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")  # Windows fix: escape the drive-letter colon like the .ass path
    vf = f"ass='{esc}'" + (f":fontsdir='{fesc}'" if os.path.isdir(fdir) else "")
    of = f"{a.out}/{c['name']}.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    *venc(19), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", of], check=True)
    cams_used = sorted(set(cl for _, _, cl in segs))
    print(f"OK {c['name']}: {total:.1f}s, {n} camera runs (clusters {cams_used}), {len(c.get('effects', []))} effects -> {of}")
    if total < 15 or total > 60: print(f"  WARNING: length {total:.1f}s is outside the 15-60 s Shorts range")
    missing = [cl for cl in cams_used if cl not in crops]
    if missing: print(f"  WARNING: clusters {missing} have no crop in cameras.json; default crop used")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("workdir"); ap.add_argument("clips")
    ap.add_argument("--video", required=True); ap.add_argument("--out", required=True); ap.add_argument("--only", nargs="*")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    cams = json.load(open(f"{a.workdir}/cameras.json")); spec = json.load(open(a.clips)); spec_accent = spec.get("accent", spec_accent)
    for c in spec["clips"]:
        if not a.only or c["name"] in a.only: build(c, a, cams, spec.get("tag", ""))
