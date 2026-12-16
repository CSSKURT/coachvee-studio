"""Benchmark database for the youtube-to-shorts engine.

Every measured step lands in one SQLite file (benchmark.db, the master record).
Nothing is ever edited or deleted: a re-test is a new row, so old numbers stay checkable.

  python benchdb.py init
  python benchdb.py import-legacy                     # loads the Dec 11 first test (timings.csv)
  python benchdb.py new-run --session S2 --experiment "Baseline analysis" --video X.mp4 [--notes ..]  -> prints run id
  python benchdb.py exec --run R012 --stage analysis --step "Transcript" -- <command...>   # PC step, timed + CPU/RAM sampled
  python benchdb.py mark --run R012 --stage analysis --step "Claude analysis" --actor Claude --start ISO --end ISO
  python benchdb.py pending-sheet [--mark-synced]     # rows not yet in the Google Sheet, as JSON
  python benchdb.py export                            # CSV copies of every table
  python benchdb.py dashboard                         # rebuild dashboard.html
"""
import argparse, csv, datetime as dt, glob, hashlib, json, os, platform, re, sqlite3, subprocess, sys, threading, time

HOME = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HOME, "benchmark.db")
ROOT = os.path.dirname(HOME)                      # S:\yt-shorts
FFPROBE = "D:/ytdl/ffprobe.exe"
LEGACY = os.path.join(ROOT, "projects", "bench")

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions(session TEXT PRIMARY KEY, title TEXT, started TEXT, notes TEXT);
CREATE TABLE IF NOT EXISTS runs(run_id TEXT PRIMARY KEY, session TEXT, experiment TEXT, video TEXT,
  video_min REAL, resolution TEXT, settings TEXT, code_version TEXT, machine TEXT, created TEXT, notes TEXT);
CREATE TABLE IF NOT EXISTS steps(step_id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, stage TEXT, step TEXT,
  actor TEXT, started TEXT, ended TEXT, seconds REAL, exit_code INTEGER, cpu_avg REAL, cpu_peak REAL,
  ram_free_min_gb REAL, rss_peak_gb REAL, output_sec REAL, quality TEXT, notes TEXT, synced INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS samples(step_id INTEGER, ts TEXT, cpu REAL, ram_free_gb REAL, rss_gb REAL);
CREATE TABLE IF NOT EXISTS targets(metric TEXT PRIMARY KEY, unit TEXT, old_way REAL, baseline REAL,
  target REAL, source TEXT);
"""

def con():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; c.executescript(SCHEMA); return c

def now(): return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def code_version():
    h = hashlib.sha1()
    for p in sorted(glob.glob(os.path.join(ROOT, "skill", "scripts", "*.py"))) + [os.path.join(ROOT, "yts.sh")]:
        h.update(open(p, "rb").read())
    return h.hexdigest()[:8]

def settings_now():
    """Effective engine settings: env overrides, else the defaults written in yts.sh."""
    txt = open(os.path.join(ROOT, "yts.sh"), encoding="utf-8").read()
    out = []
    for k, label in (("YTS_THREADS", "whisper_threads"), ("YTS_FX_THREADS", "fx_threads"), ("YTS_ENCODER", "encoder")):
        m = re.search(rf"{k}=\$\{{{k}:-([^}}]+)\}}", txt) or re.search(rf"export {k}=(\S+)", txt)
        out.append(f"{label}={os.environ.get(k) or (m.group(1) if m else ('libx264' if k == 'YTS_ENCODER' else 'default'))}")
    return "; ".join(out)

def machine():
    return "i5-14400F, 32GB, NVMe S:, Win11"

def probe(path):
    try:
        r = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "format=duration:stream=width,height", "-of", "json", path], capture_output=True, text=True)
        j = json.loads(r.stdout); s = j["streams"][0]
        return round(float(j["format"]["duration"]) / 60, 2), f'{s["width"]}x{s["height"]}'
    except Exception:
        return None, None

def next_run_id(c):
    n = c.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
    return f"R{n + 1:03d}"

def new_run(c, session, experiment, video=None, notes="", settings=None, code=None, video_min=None, res=None, created=None):
    rid = next_run_id(c)
    if video and video_min is None:
        video_min, res = probe(video)
    c.execute("INSERT INTO runs VALUES(?,?,?,?,?,?,?,?,?,?,?)",
              (rid, session, experiment, os.path.basename(video) if video else "", video_min, res,
               settings or settings_now(), code or code_version(), machine(), created or now(), notes))
    c.commit(); return rid

def add_step(c, run, stage, step, actor, started, ended, seconds, exit_code=0, res=None, output_sec=None,
             quality="", notes=""):
    res = res or {}
    cur = c.execute("""INSERT INTO steps(run_id,stage,step,actor,started,ended,seconds,exit_code,cpu_avg,cpu_peak,
        ram_free_min_gb,rss_peak_gb,output_sec,quality,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (run, stage, step, actor, started, ended, round(seconds, 1), exit_code, res.get("cpu_avg"),
         res.get("cpu_peak"), res.get("ram_free_min_gb"), res.get("rss_peak_gb"), output_sec, quality, notes))
    c.commit(); return cur.lastrowid

def exec_step(args):
    import psutil
    c = con(); samples = []; stop = threading.Event()
    started = now(); t0 = time.perf_counter()
    proc = subprocess.Popen(args.cmd)
    ps = psutil.Process(proc.pid); psutil.cpu_percent(None)
    def sampler():
        while not stop.wait(1.0):
            try:
                rss = ps.memory_info().rss + sum(ch.memory_info().rss for ch in ps.children(recursive=True))
            except Exception:
                rss = 0
            vm = psutil.virtual_memory()
            samples.append((now(), psutil.cpu_percent(None), vm.available / 2**30, rss / 2**30))
    th = threading.Thread(target=sampler, daemon=True); th.start()
    rc = proc.wait(); stop.set(); th.join()
    secs = time.perf_counter() - t0
    res = {}
    if samples:
        cpus = [s[1] for s in samples]
        res = dict(cpu_avg=round(sum(cpus) / len(cpus), 1), cpu_peak=round(max(cpus), 1),
                   ram_free_min_gb=round(min(s[2] for s in samples), 2), rss_peak_gb=round(max(s[3] for s in samples), 2))
    out_sec = None
    if args.output and os.path.exists(args.output):
        out_sec = round(probe_seconds(args.output), 1)
    sid = add_step(c, args.run, args.stage, args.step, "PC", started, now(), secs, rc, res, out_sec, notes=args.notes or "")
    c.executemany("INSERT INTO samples VALUES(?,?,?,?,?)", [(sid, *s) for s in samples]); c.commit()
    print(f"BENCH {args.run} [{args.stage}] {args.step}: {secs:.1f}s exit={rc} cpu_avg={res.get('cpu_avg')}"
          f" ram_free_min={res.get('ram_free_min_gb')}GB step_id={sid}", flush=True)
    rebuild_outputs(c)
    sys.exit(rc)

def probe_seconds(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

# ---------------------------------------------------------------- legacy import (Dec 11, first test)
def import_legacy(args):
    c = con()
    if c.execute("SELECT COUNT(*) FROM runs WHERE session='S1'").fetchone()[0]:
        print("S1 already imported"); return
    c.execute("INSERT OR IGNORE INTO sessions VALUES('S1','First speed test (Saw Whut, 84 min)','2026-12-10 23:22:25',"
              "'Logged by bench.sh before the database existed. CPU/RAM sampled only from 01:18 to 01:34.')")
    video = os.path.join(ROOT, "projects", "Saw Whut Episode.mp4")
    vmin, res = probe(video)
    rows = list(csv.DictReader(open(os.path.join(LEGACY, "timings.csv"), encoding="utf-8")))
    # resource samples from typeperf
    samp = []
    with open(os.path.join(LEGACY, "resources.csv"), encoding="utf-8") as f:
        r = csv.reader(f); next(r)
        for ts, cpu, ram in r:
            try:
                samp.append((dt.datetime.strptime(ts, "%m/%d/%Y %H:%M:%S.%f"), float(cpu), float(ram) / 1024))
            except ValueError:
                pass
    pre = "S1 (before logging; scripts = Dec 11 01:00 versions)"
    w16, w6 = "whisper_threads=16; fx_threads=16; encoder=libx264", "whisper_threads=6; fx_threads=16; encoder=libx264"
    def grp(r):
        s = r["step"]
        if s.startswith("A1 ") or s.startswith("A2") or s.startswith("A3"): return ("Baseline analysis, default settings", w16)
        if s.startswith("A1b"): return ("Trial: transcript at 6 threads", w6)
        if s.startswith("B"): return ("Clip prep, 3 clips", w6)
        m = re.match(r"E1 (rep\d)", s)
        if m: return (f"Repeat renders, 6 Shorts ({m.group(1)})", w6)
        if s.startswith("E2"): return ("Remembered episode: new ideas", w6)
        if s.startswith("E3"): return ("One idea, 3 versions", w6)
        if s.startswith("E4a"): return ("Trial: effects AI at 6 threads", "whisper_threads=6; fx_threads=6; encoder=libx264")
        if s.startswith("E4b"): return ("Trial: 3 renders in parallel", w6)
        return ("Quality fix re-render", w6)
    runs = {}
    for r in sorted(rows, key=lambda r: r["start"]):
        exp, st = grp(r)
        if exp not in runs:
            runs[exp] = new_run(c, "S1", exp, notes="", settings=st, code=pre, video_min=vmin, res=res,
                                created=r["start"].replace("T", " "))
            c.execute("UPDATE runs SET video=? WHERE run_id=?", (os.path.basename(video), runs[exp]))
        s = r["step"]
        actor = "Claude" if (s.startswith("A3") or s.startswith("B2") or "15 new reel ideas" in s or "Claude plan" in s) else "PC"
        stage = {"analysis": "analysis", "clip": "clip prep"}.get(r["stage"], "render")
        if s.startswith("E2") or "Claude plan" in s: stage = "ideas"
        a = dt.datetime.fromisoformat(r["start"]); b = dt.datetime.fromisoformat(r["end"])
        inside = [x for x in samp if a <= x[0] <= b]
        res_ = {}
        if inside and actor == "PC":
            cp = [x[1] for x in inside]
            res_ = dict(cpu_avg=round(sum(cp) / len(cp), 1), cpu_peak=round(max(cp), 1),
                        ram_free_min_gb=round(min(x[2] for x in inside), 2))
        out = None
        m = re.search(r"\| (Short .+)$", s)
        if m:
            for d in ("Shorts - Saw Whut", "Shorts - Saw Whut - Variants"):
                p = os.path.join(ROOT, "projects", d, m.group(1) + ".mp4")
                if os.path.exists(p): out = round(probe_seconds(p), 1)
        label = re.sub(r"^(A1b|A1|A2|A3|B1|B2|E1 rep\d \| |E2 |E3 render variant \| |E3 |E4a fx6threads rep\d \| |E4b parallel rep\d \| )", "", s).strip()
        if s.startswith("E4a") or s.startswith("E4b"): label = s.split("|")[0].split(" ", 1)[1].strip() + " | " + s.split("|")[1].strip()
        add_step(c, runs[exp], stage, label or s, actor, r["start"].replace("T", " "), r["end"].replace("T", " "),
                 float(r["seconds"]), int(r["exit"]), res_, out, notes="imported from timings.csv")
    print(f"imported {len(rows)} steps into {len(runs)} runs")
    rebuild_outputs(c)

def mark(args):
    c = con()
    a = dt.datetime.fromisoformat(args.start); b = dt.datetime.fromisoformat(args.end)
    sid = add_step(c, args.run, args.stage, args.step, args.actor, a.strftime("%Y-%m-%d %H:%M:%S"),
                   b.strftime("%Y-%m-%d %H:%M:%S"), (b - a).total_seconds(), 0, quality=args.quality or "",
                   notes=args.notes or "")
    print(f"MARK {args.run} [{args.actor}] {args.step}: {(b - a).total_seconds():.0f}s step_id={sid}")
    rebuild_outputs(c)

# ---------------------------------------------------------------- sheet sync + exports
SHEET_COLS = ["step_id", "session", "run_id", "experiment", "video", "video_min", "resolution", "stage", "step",
              "actor", "started", "ended", "seconds", "exit_code", "cpu_avg", "cpu_peak", "ram_free_min_gb",
              "output_sec", "settings", "code_version", "quality", "notes"]

def joined(c, where=""):
    return c.execute(f"""SELECT s.step_id, r.session, s.run_id, r.experiment, r.video, r.video_min, r.resolution,
        s.stage, s.step, s.actor, s.started, s.ended, s.seconds, s.exit_code, s.cpu_avg, s.cpu_peak,
        s.ram_free_min_gb, s.output_sec, r.settings, r.code_version, s.quality, s.notes
        FROM steps s JOIN runs r USING(run_id) {where} ORDER BY s.step_id""").fetchall()

def pending_sheet(args):
    c = con(); rows = joined(c, "WHERE s.synced=0")
    vals = []
    for r in rows:
        v = ["" if x is None else x for x in r]
        v[19] = "'" + str(v[19])          # code version: keep as text (hex like 12e45 would become a number)
        vals.append(v)
    print(json.dumps(vals, ensure_ascii=False))
    if args.mark_synced and rows:
        c.executemany("UPDATE steps SET synced=1 WHERE step_id=?", [(r[0],) for r in rows]); c.commit()

def export(c):
    d = os.path.join(HOME, "export"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "steps.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(SHEET_COLS); w.writerows(joined(c))
    for t in ("runs", "sessions", "targets"):
        rows = c.execute(f"SELECT * FROM {t}").fetchall()
        with open(os.path.join(d, f"{t}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if rows: w.writerow(rows[0].keys())
            w.writerows(rows)

def rebuild_outputs(c):
    export(c)
    try:
        import dashboard; dashboard.build(c, HOME)
    except Exception as e:
        print("dashboard not rebuilt:", e)

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init"); sp.add_parser("import-legacy"); sp.add_parser("export"); sp.add_parser("dashboard")
    p = sp.add_parser("new-session"); p.add_argument("--session", required=True); p.add_argument("--title", required=True); p.add_argument("--notes", default="")
    p = sp.add_parser("new-run"); p.add_argument("--session", required=True); p.add_argument("--experiment", required=True)
    p.add_argument("--video"); p.add_argument("--notes", default="")
    p = sp.add_parser("exec"); p.add_argument("--run", required=True); p.add_argument("--stage", required=True)
    p.add_argument("--step", required=True); p.add_argument("--output"); p.add_argument("--notes"); p.add_argument("command", nargs=argparse.REMAINDER)
    p = sp.add_parser("mark"); p.add_argument("--run", required=True); p.add_argument("--stage", required=True)
    p.add_argument("--step", required=True); p.add_argument("--actor", required=True); p.add_argument("--start", required=True)
    p.add_argument("--end", required=True); p.add_argument("--quality"); p.add_argument("--notes")
    p = sp.add_parser("pending-sheet"); p.add_argument("--mark-synced", action="store_true")
    a = ap.parse_args()
    if a.cmd == "init": con(); print("db ready:", DB)
    elif a.cmd == "import-legacy": import_legacy(a)
    elif a.cmd == "new-session":
        c = con(); c.execute("INSERT OR IGNORE INTO sessions VALUES(?,?,?,?)", (a.session, a.title, now(), a.notes)); c.commit(); print(a.session)
    elif a.cmd == "new-run": print(new_run(con(), a.session, a.experiment, a.video, a.notes))
    elif a.cmd == "exec":
        a.cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
        exec_step(a)
    elif a.cmd == "mark": mark(a)
    elif a.cmd == "pending-sheet": pending_sheet(a)
    elif a.cmd == "export": export(con()); print("exported")
    elif a.cmd == "dashboard": rebuild_outputs(con()); print("dashboard rebuilt")

if __name__ == "__main__":
    main()
