# Engine benchmark: how the numbers are kept

This folder measures the youtube-to-shorts engine on this PC and keeps every measurement.
If you are a new AI or a person checking the numbers, start here.

## Where the data lives

| What | Where | Notes |
|---|---|---|
| Master database | `S:\yt-shorts\bench\benchmark.db` (SQLite) | Tables: `sessions`, `runs`, `steps`, `samples` (CPU/RAM every second), `targets`. Rows are never edited; a re-test is a new row. |
| CSV copies | `S:\yt-shorts\bench\export\*.csv` | Rewritten after every logged step. Open in Excel or any tool. |
| Shared copy | Google Sheet "Shorts Engine Benchmark Log" (id `<BENCHMARK_SHEET_ID: see CLAUDE.local.md>`), owned by the MM Manila Google account | The Steps tab mirrors the `steps` table. Dashboard, charts and progress bars are formulas over it. |
| Local live dashboard | `S:\yt-shorts\bench\dashboard.html` | Rebuilt after every step and refreshes itself every 20 s when opened in a normal browser. |
| Raw console logs | `night_log.txt` (Dec 11 long session), `..\projects\bench\timings.csv` (Dec 11 first test) | |

## How a measurement is recorded

```
python benchdb.py new-run --session S3 --experiment "What is being tested" --video path\to\episode.mp4
python benchdb.py exec --run R030 --stage render --step "Short 2 - ..." --output path\to\short.mp4 -- bash /s/yt-shorts/yts.sh render.py ...
python benchdb.py mark --run R030 --stage analysis --step "Claude analysis" --actor Claude --start 2026-12-11T02:30:00 --end 2026-12-11T02:33:10
```

- `exec` runs a PC step, times it, samples CPU and free RAM every second, and stores the result.
- `mark` stores a step that a person or Claude did, from its start and end time.
- Use `python` from `S:\yt-shorts\venv\Scripts\python.exe` with `-X utf8`.
- A batch of jobs: put them in a JSON list (see `jobs.json`) and run `python night.py jobs.json`. It logs each job through `exec` and writes progress to `queue.json`.

## Copying new rows to the Google Sheet

1. `python benchdb.py pending-sheet` prints the rows not yet in the Sheet, in the Steps tab's column order (A to V).
2. Append them to `Steps!A1` with the Google Sheets connector (values.append).
3. `python benchdb.py pending-sheet --mark-synced` marks them as copied.
4. If more jobs were planned, update `Dashboard!B11` (Jobs planned).

Never type numbers into the Sheet by hand; everything on the Dashboard is a formula.

## Settings and code version

Each run stores the engine settings it used (`whisper_threads`, `fx_threads`, `encoder`, plus any trial settings) and a code version: the first 8 characters of a hash of the engine scripts and `yts.sh`. If two rows have different code versions, the engine code changed between them.

Benchmark settings, all opt-in (unset = the engine's normal behavior):

| Setting | What it does |
|---|---|
| `YTS_THREADS` | Whisper CPU threads (default 6 in yts.sh; 6 measured fastest) |
| `YTS_FX_THREADS` | Effects cut-out AI threads (default 6 in yts.sh) |
| `YTS_ENCODER=qsv` | Encode Shorts on the Intel Arc graphics card instead of the CPU |
| `YTS_MAX_TPS` | Whisper's max tokens per second (library default 6; when hit, text can be cut off) |
| `YTS_SPLIT30=1` | Split audio chunks longer than 28 s (Whisper ignores audio past 30 s) |

Copies of the scripts before these settings were added: `*.before_*` in this folder.

## Sessions so far

- **S1**, Dec 10-11: first speed test on the 84-min Saw Whut episode. Logged before this database existed; imported from `timings.csv`.
- **S2**, Dec 11 (from 02:10): long session. 5 new Coach Vee episodes (5 to 40 min), a regression check, a 30-render endurance run, graphics-card encoder A/B, Whisper fix trial.
