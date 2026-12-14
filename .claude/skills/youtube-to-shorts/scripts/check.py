#!/usr/bin/env python3
"""Contact sheet of finished Shorts (5 frames each, one row per file) to eyeball crop, captions and hook.

usage: check.py OUTDIR [--workdir W] [--sheet OUTDIR/../check_sheet.jpg]
With --workdir, clips that have effects get a second row sampled inside each effect window
(start+25%, middle, end-25%), so every effect is actually looked at.
Also prints resolution and duration of every .mp4 so you can confirm 1080x1920 and 15-60 s.
"""
import argparse, glob, os, subprocess, tempfile

ap = argparse.ArgumentParser(); ap.add_argument("outdir"); ap.add_argument("--sheet"); ap.add_argument("--workdir"); ap.add_argument("--only", nargs="*")
a = ap.parse_args(); files = sorted(glob.glob(os.path.join(a.outdir, "*.mp4")))
if a.only: files = [f for f in files if any(o in os.path.basename(f) for o in a.only)]
sheet = a.sheet or os.path.join(os.path.dirname(os.path.abspath(a.outdir)), "check_sheet.jpg")
tmp = tempfile.mkdtemp(); rows = []
for i, f in enumerate(files):
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                           "-of", "default=nw=1", f], capture_output=True, text=True).stdout.split()
    d = dict(x.split("=") for x in info if "=" in x)
    if "duration" not in d or d["duration"] == "N/A": print(f"{os.path.basename(f)}: UNREADABLE (incomplete render?) - re-render it"); continue
    dur = float(d["duration"])
    print(f"{os.path.basename(f)}: {d['width']}x{d['height']}, {dur:.1f}s")
    shots = []
    for j, q in enumerate((0.05, 0.3, 0.55, 0.8, 0.97)):
        o = os.path.join(tmp, f"{i}_{j}.jpg")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{dur*q:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=270:480", o], check=True)
        shots.append(o)
    rows.append(shots)
    fw = os.path.join(a.workdir, "render", os.path.basename(f)[:-4] + ".fxwin.json") if a.workdir else None
    if fw and os.path.exists(fw):
        import json; ts = []
        for t0, t1, kind in json.load(open(fw)): ts += [t0 + (t1 - t0) * q for q in (.25, .5, .8)]; print(f"   effect {kind}: {t0:.1f}-{t1:.1f}s")
        for r0 in range(0, len(ts), 5):
            row = []
            for j, t in enumerate((ts[r0:r0 + 5] + [ts[-1]] * 5)[:5]):
                o = os.path.join(tmp, f"{i}_fx{r0}_{j}.jpg")
                subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=270:480", o], check=True); row.append(o)
            rows.append(row)
if rows:
    ins = sum([["-i", p] for r in rows for p in r], [])
    fc = "".join(f"[{k*5}][{k*5+1}][{k*5+2}][{k*5+3}][{k*5+4}]hstack=5[r{k}];" for k in range(len(rows)))
    fc += ("".join(f"[r{k}]" for k in range(len(rows))) + f"vstack={len(rows)}") if len(rows) > 1 else "[r0]null"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *ins, "-filter_complex", fc, sheet], check=True)
    print("sheet ->", sheet)
