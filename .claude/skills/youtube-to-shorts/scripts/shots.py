#!/usr/bin/env python3
"""Map camera angles across the video so clips can be cut where the focus person is on screen
and the vertical crop can follow camera cuts.

1) Sample + cluster (resumable):   shots.py WORKDIR --video video.mp4 [--k 6] [--budget 150]
   -> WORKDIR/shots.json (label per 0.5 s), WORKDIR/cameras_sheet.jpg (3 sample frames per cluster,
      white grid lines every 10% of width/height to read crop positions from)
2) Claude looks at cameras_sheet.jpg and writes WORKDIR/cameras.json, e.g.
   {"focus": [2], "crops": {"2": [608,1080,676,0], "4": [486,864,950,216], "default": [608,1080,656,0]}}
   focus = clusters where the focus person fills the frame; crops = [w, h, x, y] in source pixels,
   always 9:16 (w = h*9/16). Every cluster that might appear in a clip needs a crop (or falls back to default).
3) Readable transcript with on-camera share:  shots.py WORKDIR --view  -> WORKDIR/transcript.txt
"""
import argparse, json, os, subprocess, sys, time
import numpy as np

TW, TH = 48, 27
def frames(video, start, dur, fps):
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-threads", "4", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", video,
           "-an", "-vf", f"fps={fps},scale={TW}:{TH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, TH, TW, 3).astype(np.float32)

def duration(video):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                capture_output=True, text=True).stdout.strip())

def classify(F, C):
    d = ((F.reshape(len(F), -1)[:, None, :] - C[None]) ** 2).mean(-1)
    return d.argmin(1)

def runs_in(video, a, b, workdir, min_run=0.4):
    """Camera runs inside [a,b] at 10 fps: [(start, end, cluster), ...]. Used by render.py."""
    C = np.load(f"{workdir}/centroids.npy"); F = frames(video, a, b - a, 10); lab = classify(F, C).tolist()
    runs, cur, st = [], lab[0] if lab else 0, 0
    for i, l in enumerate(lab + [-1]):
        if l != cur: runs.append([a + st / 10, a + i / 10, int(cur)]); cur, st = l, i
    if runs: runs[-1][1] = b
    # absorb flicker shorter than min_run into the previous run
    out = []
    for r in runs:
        if out and (r[1] - r[0] < min_run or r[2] == out[-1][2]): out[-1][1] = r[1]
        else: out.append(r)
    return [tuple(r) for r in out]

def kmeans(X, k, it=20, seed=0):
    rng = np.random.default_rng(seed); C = [X[rng.integers(len(X))]]
    for _ in range(k - 1):
        d = np.min([((X - c) ** 2).sum(1) for c in C], 0); C.append(X[rng.choice(len(X), p=d / d.sum())])
    C = np.array(C)
    for _ in range(it):
        lab = np.concatenate([(((X[i:i+2000, None] - C[None]) ** 2).sum(-1)).argmin(1) for i in range(0, len(X), 2000)])
        C = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
    return C, lab

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("workdir"); ap.add_argument("--video")
    ap.add_argument("--k", type=int, default=6); ap.add_argument("--budget", type=float, default=1e9)
    ap.add_argument("--view", action="store_true"); a = ap.parse_args(); W = a.workdir; T0 = time.time()

    if a.view:
        S = json.load(open(f"{W}/shots.json")); lab = S["labels"]
        cam = json.load(open(f"{W}/cameras.json")) if os.path.exists(f"{W}/cameras.json") else {"focus": []}
        foc = set(cam["focus"]); rows = json.load(open(f"{W}/transcript.json")); out = []
        for r in rows:
            seg = lab[int(r["s"] * 2):int(r["e"] * 2)] or [None]
            v = sum(x in foc for x in seg) / len(seg)
            out.append(f"[{int(r['s']//60)}:{int(r['s']%60):02d}-{int(r['e']//60)}:{int(r['e']%60):02d} | {r['s']:.1f}-{r['e']:.1f}s] FOCUS {int(v*100):3d}%  {r['t']}")
        open(f"{W}/transcript.txt", "w").write("\n".join(out) + "\n"); print(f"wrote {W}/transcript.txt ({len(out)} lines)"); sys.exit()

    V = a.video; D = duration(V); CH = 600; os.makedirs(f"{W}/thumbs", exist_ok=True)
    for i, s in enumerate(range(0, int(D) + 1, CH)):
        p = f"{W}/thumbs/{i:03d}.npy"
        if os.path.exists(p): continue
        if time.time() - T0 > a.budget: print(f"PARTIAL: sampled up to {s//60} min of {D/60:.0f}. Re-run to continue."); sys.exit(0)
        np.save(p, frames(V, s, min(CH, D - s), 2).astype(np.uint8)); print(f"sampled {s//60}-{min(D, s+CH)/60:.0f} min", flush=True)
    F = np.concatenate([np.load(f"{W}/thumbs/{f}") for f in sorted(os.listdir(f"{W}/thumbs"))]).astype(np.float32)
    X = F.reshape(len(F), -1); C, lab = kmeans(X, a.k); np.save(f"{W}/centroids.npy", C)
    json.dump({"fps": 2, "labels": lab.tolist()}, open(f"{W}/shots.json", "w"))
    # contact sheet: one row per cluster, 3 frames each, with a 10% grid
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", V],
                                   capture_output=True, text=True).stdout.strip().split(",")[:2])
    rows = []; print(f"source {w}x{h}. clusters (share of runtime):")
    for j in range(a.k):
        idx = np.where(lab == j)[0]; share = len(idx) / len(lab)
        print(f"  cluster {j}: {share*100:5.1f}%");
        if share < 0.01: continue
        picks = [idx[int(len(idx) * q)] / 2 for q in (0.2, 0.5, 0.8)]; imgs = []
        for n, t in enumerate(picks):
            o = f"{W}/thumbs/c{j}_{n}.jpg"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", V, "-frames:v", "1",
                            "-vf", "scale=640:-2,drawgrid=w=iw/10:h=ih/10:t=1:c=white@0.45", o], check=True); imgs.append(o)
        rows.append((j, imgs))
    ins = sum([["-i", p] for _, ims in rows for p in ims], [])
    fc = "".join(f"[{r*3}][{r*3+1}][{r*3+2}]hstack=3[r{r}];" for r in range(len(rows))) + "".join(f"[r{r}]" for r in range(len(rows))) + f"vstack={len(rows)}"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *ins, "-filter_complex", fc if len(rows) > 1 else "[0][1][2]hstack=3",
                    f"{W}/cameras_sheet.jpg"], check=True)
    print("rows in cameras_sheet.jpg, top to bottom = clusters", [j for j, _ in rows])
    print(f"ALL DONE -> {W}/shots.json, {W}/cameras_sheet.jpg. Grid lines are every {w//10}px x {h//10}px of the source.")
