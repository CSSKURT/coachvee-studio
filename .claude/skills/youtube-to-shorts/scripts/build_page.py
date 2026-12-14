#!/usr/bin/env python3
"""Build (or refresh) the step-by-step project page for one video.

usage: build_page.py W --video /path/video.mp4 --out "<video folder>/Shorts project - <name>.html"
                     [--shorts-dir "<video folder>/Shorts - <name>"] [--title "..."] [--focus "Coach Vee"]

Run it after EVERY step. It fills in whichever tabs have data in W:
  1 Script        W/transcript.json   (+ shots.json + cameras.json for the on-camera share)
  2 Viral Picks  W/claims.json       (see VIRAL.md; viral score computed here)
  3 Pick clips    W/candidates.json   (cards; picks, edits and effects are saved in the browser)
  4 Shorts        W/shorts.json and/or the .mp4 files in --shorts-dir
W/shorts.json (written at hand-off): [{"file": "Short 1 - ....mp4", "title": "...", "hashtags": ["#..."],
                                       "effects": ["snap_zoom"], "claim": "s21"}]
Title and focus are remembered in W/project.json, so later runs only need W, --video and --out.
The page must sit in the video's folder (it plays the video and Shorts straight from disk).
"""
import argparse, datetime, glob, hashlib, json, os, subprocess

ap = argparse.ArgumentParser(); ap.add_argument("workdir"); ap.add_argument("--video", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--shorts-dir"); ap.add_argument("--title"); ap.add_argument("--focus")
a = ap.parse_args(); W = a.workdir
def load(name, default=None):
    p = os.path.join(W, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default

proj = load("project.json", {})
if a.title: proj["title"] = a.title
if a.focus: proj["focus"] = a.focus
if a.shorts_dir: proj["shorts_dir"] = os.path.relpath(os.path.abspath(a.shorts_dir), os.path.abspath(W))  # relative to W, so it survives new sessions
sdir = os.path.normpath(os.path.join(W, proj["shorts_dir"])) if proj.get("shorts_dir") else None
out_dir = os.path.dirname(os.path.abspath(a.out)); rel = lambda p: os.path.relpath(os.path.abspath(p), out_dir).replace(os.sep, "/")
stem = os.path.splitext(os.path.basename(a.out))[0]
assets = os.path.join(out_dir, "review_assets", "".join(ch if ch.isalnum() or ch in " -_" else "_" for ch in stem)); os.makedirs(assets, exist_ok=True)

# camera map -> on-camera share per transcript line, focus-aware thumbnails
shots, cams = load("shots.json"), load("cameras.json")
lab = shots["labels"] if shots else None; foc = set(cams["focus"]) if cams else set()
def share(s, e):
    if not lab or not foc: return None
    seg = lab[int(s * 2):int(e * 2)] or [None]; return int(round(100 * sum(x in foc for x in seg) / len(seg)))

# 1 script
tr = [{"s": r["s"], "e": r["e"], "t": r["t"], "f": share(r["s"], r["e"])} for r in load("transcript.json", [])]

# 2 claims
WTS = {"hook": .25, "emotion": .25, "controversy": .20, "relatability": .15, "shareability": .15}
def viral(sc): return int(round(10 * sum(WTS[k] * float(sc.get(k, 0)) for k in WTS)))
cj = load("claims.json", {}); claims = cj.get("claims", []) if isinstance(cj, dict) else cj
for k in claims: k["viral"] = viral(k.get("scores", {}))
byid = {k["id"]: k for k in claims}

# 3 candidates
cand = load("candidates.json", {}); cands = cand.get("candidates", []) if isinstance(cand, dict) else cand
for key in ("title", "focus"):
    if not proj.get(key): proj[key] = (cand.get(key) if isinstance(cand, dict) else None) or (cj.get(key) if isinstance(cj, dict) else None)
def thumb_time(s, e):
    t0 = s + min(1.5, (e - s) / 3)
    ok = [i / 2 for i in range(int((s + 1) * 2), int((e - 1) * 2)) if lab and i < len(lab) and lab[i] in foc]
    if not ok: return t0
    runs, cur = [], [ok[0]]
    for x in ok[1:]:
        if x - cur[-1] <= .5: cur.append(x)
        else: runs.append(cur); cur = [x]
    runs.append(cur); best = max(runs, key=len); return best[len(best) // 2]
for c in cands:
    k = byid.get(c.get("claim"))
    if k:
        for f, src in (("type", "type"), ("scores", "scores"), ("risk", "risk"), ("quote", "quote"), ("headline", "hook_text"), ("title", "title"), ("why", "why")):
            c.setdefault(f, k.get(src))
        c.setdefault("viral", k["viral"])
    elif c.get("scores"): c["viral"] = viral(c["scores"])
    jp = os.path.join(assets, f"{c['id']}.jpg")
    if not os.path.exists(jp) or os.path.getmtime(jp) < os.path.getmtime(os.path.join(W, "candidates.json")):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{thumb_time(c['start'], c['end']):.2f}", "-i", a.video,
                        "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", jp], check=True)
    c["thumb"] = rel(jp)

# 4 shorts
meta = {os.path.basename(m["file"]): m for m in load("shorts.json", [])}
files = sorted(glob.glob(os.path.join(sdir, "*.mp4"))) if sdir and os.path.isdir(sdir) else []
for m in meta.values():
    p = m["file"] if os.path.isabs(m["file"]) else os.path.join(sdir or out_dir, m["file"])
    if os.path.exists(p) and p not in files: files.append(p)
shorts = []
for f in files:
    m = dict(meta.get(os.path.basename(f), {})); k = byid.get(m.get("claim"))
    try: length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip())
    except ValueError: length = None
    shorts.append({"file": rel(f), "name": os.path.splitext(os.path.basename(f))[0], "title": m.get("title"), "hashtags": m.get("hashtags", []),
                   "effects": m.get("effects", []), "length": length, "viral": k["viral"] if k else m.get("viral"), "risk": m.get("risk", k.get("risk", []) if k else [])})

json.dump(proj, open(os.path.join(W, "project.json"), "w"), ensure_ascii=False, indent=1)
data = {"title": proj.get("title") or "Shorts project", "focus": proj.get("focus") or "", "video": rel(a.video),
        "version": hashlib.md5(json.dumps([[c["id"], c["start"], c["end"]] for c in cands]).encode()).hexdigest()[:10],
        "updated": datetime.datetime.now().strftime("%b %d, %H:%M"),
        "transcript": tr, "claims": sorted(claims, key=lambda k: -k["viral"]), "candidates": cands, "shorts": shorts}
data["build"] = hashlib.md5(json.dumps([len(tr), len(claims), data["version"], [s["file"] for s in shorts]]).encode()).hexdigest()[:10]
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "project-template.html"), encoding="utf-8").read()
open(a.out, "w", encoding="utf-8").write(tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")).replace("<title>Shorts project</title>", f"<title>{data['title']}</title>"))
done = [n for n, ok in (("1 Script", tr), ("2 Viral Picks", claims), ("3 Pick clips", cands), ("4 Shorts", shorts)) if ok]
print(f"OK page -> {a.out}\n   steps with data: {', '.join(done) or 'none yet'}")
