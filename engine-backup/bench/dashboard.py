"""Builds dashboard.html from benchmark.db. Called by benchdb.py after every logged step."""
import json, os, statistics as st, html

GOLD, CLAUDE, PEOPLE, INK, INK2, INK3, CARD, LINE = "#BE8A22", "#8A7BF0", "#18A98A", "#F3EDE6", "#C2B8CC", "#948AA0", "#2A2133", "#3E3249"
FAIL = "#E0605A"

def q(c, sql, *a): return c.execute(sql, a).fetchall()

def metrics(c):
    """Current value of each tracked metric (same definitions as the Google Sheet)."""
    m = {}
    # analysis minutes (PC transcript + camera map) per hour of video, per run with both steps
    rows = q(c, """SELECT r.run_id, r.session, r.video, r.video_min, r.settings, SUM(s.seconds) secs, COUNT(*) n
        FROM steps s JOIN runs r USING(run_id) WHERE s.stage='analysis' AND s.actor='PC' AND s.exit_code=0
        GROUP BY r.run_id HAVING n>=2""")
    m["analysis"] = [dict(r) for r in rows]
    rend = q(c, """SELECT s.step_id, s.step, s.seconds, s.started, r.session, r.experiment FROM steps s JOIN runs r USING(run_id)
        WHERE s.stage='render' AND s.actor='PC' AND s.exit_code=0 AND r.experiment NOT LIKE 'Trial: 3 renders%'""")
    m["renders"] = [dict(r) for r in rend]
    m["human"] = [dict(r) for r in q(c, "SELECT run_id, step, seconds FROM steps WHERE actor='Human'")]
    tot = q(c, "SELECT COUNT(*), SUM(exit_code=0) FROM steps WHERE actor='PC'")[0]
    m["success"] = (tot[1] or 0, tot[0] or 0)
    return m

def bar(label, value_txt, frac, sub, color=GOLD):
    frac = max(0, min(1, frac if frac is not None else 0))
    return f"""<div class=kpi><div class=kl>{label}</div><div class=kv>{value_txt}</div>
      <div class=track><div class=fill style="width:{frac*100:.0f}%;background:{color}"></div></div><div class=ks>{sub}</div></div>"""

def scatter(points, w=560, h=230, xlab="", ylab="", fit=True):
    if not points: return "<div class=empty>No data yet</div>"
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    X = max(xs) * 1.1 or 1; Y = max(ys) * 1.15 or 1; L, B = 44, 28
    sx = lambda x: L + x / X * (w - L - 10); sy = lambda y: h - B - y / Y * (h - B - 10)
    g = "".join(f'<line x1={L} x2={w-10} y1={sy(Y*t/4):.0f} y2={sy(Y*t/4):.0f} class=grid /><text x={L-6} y={sy(Y*t/4)+4:.0f} class=ax text-anchor=end>{Y*t/4:.0f}</text>' for t in range(5))
    g += "".join(f'<text x={sx(X*t/4):.0f} y={h-8} class=ax text-anchor=middle>{X*t/4:.0f}</text>' for t in range(5))
    if fit and len(points) >= 2 and len(set(xs)) > 1:
        mx, my = st.mean(xs), st.mean(ys); b = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs); a = my - b*mx
        g += f'<line x1={sx(0):.0f} y1={sy(max(a,0)):.0f} x2={sx(X):.0f} y2={sy(a+b*X):.0f} stroke="{INK3}" stroke-dasharray="4 4"/>'
        g += f'<text x={w-12} y=16 class=ax text-anchor=end>trend: {b:.2f} min per video-min</text>'
    for p in points:
        col = p[2] if len(p) > 2 else GOLD
        g += f'<circle cx={sx(p[0]):.1f} cy={sy(p[1]):.1f} r=6 fill="{col}" stroke="{CARD}" stroke-width=2><title>{html.escape(p[3] if len(p)>3 else "")}: {p[1]:.1f}</title></circle>'
    return f'<svg viewBox="0 0 {w} {h}" width=100%>{g}<text x={w-10} y={h-B-6} class=ax text-anchor=end>{xlab}</text></svg>'

def line(series, w=560, h=200, ylab=""):
    """series: list of (name, color, [values in order])"""
    vals = [v for _, _, vs in series for v in vs]
    if not vals: return "<div class=empty>No data yet</div>"
    n = max(len(vs) for _, _, vs in series); Y = max(vals) * 1.15 or 1; L, B = 44, 22
    sx = lambda i: L + (i / max(n - 1, 1)) * (w - L - 10); sy = lambda y: h - B - y / Y * (h - B - 10)
    g = "".join(f'<line x1={L} x2={w-10} y1={sy(Y*t/4):.0f} y2={sy(Y*t/4):.0f} class=grid /><text x={L-6} y={sy(Y*t/4)+4:.0f} class=ax text-anchor=end>{Y*t/4:.0f}</text>' for t in range(5))
    for name, col, vs in series:
        if len(vs) > 1:
            g += f'<polyline fill=none stroke="{col}" stroke-width=2 points="' + " ".join(f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(vs)) + '"/>'
        if vs: g += f'<text x={sx(len(vs)-1)-4:.0f} y={sy(vs[-1])-8:.0f} class=ax text-anchor=end fill="{INK2}">{html.escape(name)}</text>'
    return f'<svg viewBox="0 0 {w} {h}" width=100%>{g}</svg>'

def build(c, home):
    m = metrics(c)
    queue = {}
    qp = os.path.join(home, "queue.json")
    if os.path.exists(qp):
        try: queue = json.load(open(qp, encoding="utf-8"))
        except Exception: pass
    tgt = {r["metric"]: dict(r) for r in q(c, "SELECT * FROM targets")}
    # KPIs: same definitions as the Google Sheet's Dashboard tab
    sess = q(c, "SELECT DISTINCT session FROM runs ORDER BY session DESC LIMIT 1")
    cur_s = sess[0][0] if sess else "S1"
    kp = []
    an = m["analysis"]
    def per_hr(r): return r["secs"] / 60 / r["video_min"] * 60
    base = tgt.get("analysis_min_per_video_hour", {}); b0, t0 = base.get("baseline", 41.1), base.get("target", 10)
    cur_an = [per_hr(r) for r in an if r["session"] == cur_s]
    if cur_an:
        v = st.median(cur_an)
        kp.append(bar("Analysis time per hour of video", f"{v:.1f} min", (b0 - v) / (b0 - t0),
                      f"start {b0:.1f} min &rarr; goal {t0:.0f} min &middot; median of {len(cur_an)} episodes this session"))
    else:
        kp.append(bar("Analysis time per hour of video", "running&hellip;", 0, f"start {b0:.1f} min &rarr; goal {t0:.0f} min"))
    import re as _re
    for key, lab, is_fx in (("plain_render_s", "Plain Short render (median)", False), ("fx_render_s", "Effects Short render (median)", True)):
        t = tgt.get(key)
        rows_ = [r["seconds"] for r in m["renders"] if r["session"] == cur_s and (" - FX" in r["step"]) == is_fx
                 and _re.match(r"(Repeat renders|Endurance)", r["experiment"])]
        if rows_:
            v = st.median(rows_)
            kp.append(bar(lab, f"{v:.1f} s", (t["baseline"] - v) / (t["baseline"] - t["target"]),
                          f"start {t['baseline']:.1f} s &rarr; goal {t['target']:.0f} s &middot; {len(rows_)} renders this session"))
        else:
            kp.append(bar(lab, "not yet", 0, f"start {t['baseline']:.1f} s &rarr; goal {t['target']:.0f} s"))
    t = tgt.get("human_min_per_reel")
    hm = [r for r in m["human"]]
    if hm:
        v = sum(r["seconds"] for r in hm) / 60 / len({r["run_id"] for r in hm})
        kp.append(bar("People time per reel", f"{v:.1f} min", (t["old_way"] - v) / (t["old_way"] - t["target"]),
                      f"old way {t['old_way']:.1f} min &rarr; goal {t['target']:.0f} min", PEOPLE))
    else:
        kp.append(bar("People time per reel", "not timed yet", 0, f"old way {t['old_way']:.1f} min &rarr; goal {t['target']:.0f} min", PEOPLE))
    ok, n = m["success"]
    kp.append(bar("Runs that finished without error", f"{ok} / {n}", ok / n if n else 0, "goal: every run", GOLD if ok == n else FAIL))

    # charts
    pts = [(r["video_min"], r["secs"] / 60, GOLD if "whisper_threads=6" in r["settings"] else INK3,
            f'{r["run_id"]} {r["video"]}') for r in an]
    ch1 = scatter(pts, xlab="episode length (min) &rarr;")
    rr = [r for r in m["renders"] if r["session"] == cur_s and r["experiment"].startswith("Endurance")]
    by = {}
    for r in rr:
        by.setdefault(r["step"].split("|")[-1].strip(), []).append(r["seconds"])
    top = sorted(by.items(), key=lambda kv: -len(kv[1]))[:3]
    cols = [GOLD, CLAUDE, PEOPLE]
    ch2 = line([(k[:28], cols[i], v) for i, (k, v) in enumerate(top)])
    smp = q(c, """SELECT p.cpu, p.ram_free_gb FROM samples p JOIN steps s ON p.step_id=s.step_id JOIN runs r USING(run_id)
        WHERE r.session=? ORDER BY p.ts""", cur_s)
    step = max(1, len(smp) // 300)
    cpu = [x[0] for x in smp[::step]]; ram = [x[1] for x in smp[::step]]
    ch3 = line([("CPU %", GOLD, cpu)]); ch4 = line([("free RAM (GB)", PEOPLE, ram)])
    last = q(c, """SELECT s.step_id, s.run_id, r.experiment, s.step, s.actor, s.started, s.seconds, s.exit_code
        FROM steps s JOIN runs r USING(run_id) ORDER BY s.step_id DESC LIMIT 14""")
    rows = "".join(f"<tr><td>{r['step_id']}</td><td>{r['run_id']}</td><td>{html.escape(r['experiment'])}</td><td>{html.escape(r['step'])}</td>"
                   f"<td>{r['actor']}</td><td>{r['started'][11:]}</td><td class=n>{r['seconds']:.1f}</td>"
                   f"<td style='color:{GOLD if r['exit_code']==0 else FAIL}'>{'OK' if r['exit_code']==0 else 'FAILED'}</td></tr>" for r in last)
    qb = ""
    if queue:
        d, t_ = queue.get("done", 0), max(queue.get("total", 1), 1)
        qb = f"""<div class=card><div class=ct>Tonight's test batch: {d} of {t_} jobs done</div>
          <div class="track big"><div class=fill style="width:{d/t_*100:.0f}%;background:{GOLD}"></div></div>
          <div class=ks>Now: {html.escape(queue.get('current',''))} &middot; started {queue.get('started','')}</div></div>"""
    page = f"""<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=20><title>Engine benchmark dashboard</title>
<style>body{{background:#1B1422;color:{INK};font-family:'DM Sans',Segoe UI,sans-serif;margin:0;padding:28px 40px}}
h1{{font-family:Georgia,serif;font-weight:500;font-size:30px;margin:0}} .sub{{color:{INK3};font-size:14px;margin:4px 0 18px}}
.card{{background:{CARD};border:1px solid {LINE};border-radius:12px;padding:16px 20px;margin-bottom:16px}}
.ct{{font-weight:700;font-size:16px;margin-bottom:8px}} .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin-bottom:16px}}
.kpi{{background:{CARD};border:1px solid {LINE};border-radius:12px;padding:14px 18px}} .kl{{font-size:14px;color:{INK2}}}
.kv{{font-family:Georgia,serif;font-size:32px;color:#D9B26A;margin:4px 0 8px}} .ks{{font-size:12.5px;color:{INK3};margin-top:6px}}
.track{{height:10px;background:{LINE};border-radius:5px;overflow:hidden}} .track.big{{height:16px}} .fill{{height:100%;border-radius:5px}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} .grid{{stroke:{LINE}}} .ax{{fill:{INK3};font-size:11px}}
table{{width:100%;border-collapse:collapse;font-size:13px}} td,th{{padding:5px 8px;border-top:1px solid {LINE};text-align:left;color:{INK2}}} th{{color:{INK3};font-weight:600}} .n{{text-align:right}}
.empty{{color:{INK3};padding:30px;text-align:center}}</style>
<h1>Engine benchmark dashboard</h1><div class=sub>Rebuilt after every logged step from benchmark.db &middot; refreshes every 20 s &middot; session {cur_s}</div>
{qb}<div class=kpis>{''.join(kp)}</div>
<div class=grid2><div class=card><div class=ct>Analysis time vs. episode length</div><div class=ks>PC minutes (transcript + camera map) per run. Gold = tuned settings, gray = defaults.</div>{ch1}</div>
<div class=card><div class=ct>Repeated renders over the session (seconds)</div><div class=ks>Endurance run: the same two Shorts rendered back to back. A rising line means the PC is slowing down.</div>{ch2}</div>
<div class=card><div class=ct>CPU use during this session (%)</div>{ch3}</div>
<div class=card><div class=ct>Free memory during this session (GB)</div>{ch4}</div></div>
<div class=card><div class=ct>Latest logged steps</div><table><tr><th>#</th><th>Run</th><th>Test</th><th>Step</th><th>By</th><th>Start</th><th class=n>Sec</th><th>Result</th></tr>{rows}</table></div>"""
    open(os.path.join(home, "dashboard.html"), "w", encoding="utf-8").write(page)
