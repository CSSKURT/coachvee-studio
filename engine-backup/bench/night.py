"""Runs tonight's job list one job at a time, logging each through benchdb.py exec.

jobs.json is re-read before every job, so jobs can be appended while the batch is running.
Progress for the dashboard goes to queue.json.   usage: python night.py jobs.json
"""
import json, os, subprocess, sys, time, datetime as dt

HOME = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
BASH = r"D:\Git\usr\bin\bash.exe"
jobs_path = os.path.abspath(sys.argv[1])
done_ids, started = [], dt.datetime.now().strftime("%H:%M")

def write_queue(current, total):
    json.dump({"done": len(done_ids), "total": total, "current": current, "started": started},
              open(os.path.join(HOME, "queue.json"), "w", encoding="utf-8"))

while True:
    jobs = json.load(open(jobs_path, encoding="utf-8"))
    todo = [j for j in jobs if j["id"] not in done_ids]
    if not todo: break
    j = todo[0]
    write_queue(j["step"], len(jobs))
    cmd = j["cmd"]
    if cmd[0] == "yts": cmd = [BASH, "/s/yt-shorts/yts.sh"] + cmd[1:]
    elif cmd[0] == "bash": cmd = [BASH] + cmd[1:]
    env = dict(os.environ, **j.get("env", {}))
    full = [PY, "-X", "utf8", os.path.join(HOME, "benchdb.py"), "exec", "--run", j["run"], "--stage", j["stage"],
            "--step", j["step"]] + (["--output", j["output"]] if j.get("output") else []) + \
           (["--notes", j["notes"]] if j.get("notes") else []) + ["--"] + cmd
    print(f"\n=== [{len(done_ids)+1}/{len(jobs)}] {j['id']}: {j['step']}", flush=True)
    rc = subprocess.run(full, env=env).returncode
    done_ids.append(j["id"])
    if rc != 0: print(f"!!! job {j['id']} failed (exit {rc}); continuing", flush=True)
    if j.get("cooldown"): time.sleep(j["cooldown"])
write_queue("all jobs finished", len(done_ids))
print("NIGHT BATCH DONE", flush=True)
