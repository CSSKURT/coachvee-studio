#!/usr/bin/env bash
# Times one benchmark step and appends it to S:\yt-shorts\projects\bench\timings.csv
# usage: bash /s/yt-shorts/bench.sh "<stage>" "<step label>" <script.py> [args...]
#        stage = analysis | clip | other ; runs the script through yts.sh
OUT=/s/yt-shorts/projects/bench; mkdir -p "$OUT"
[ -f "$OUT/timings.csv" ] || echo "stage,step,start,end,seconds,exit" > "$OUT/timings.csv"
stage="$1"; step="$2"; shift 2
start_iso=$(date +%FT%T); s=$(date +%s%N)
bash /s/yt-shorts/yts.sh "$@"; rc=$?
e=$(date +%s%N); end_iso=$(date +%FT%T)
secs=$(awk "BEGIN{printf \"%.1f\", ($e-$s)/1e9}")
echo "$stage,\"$step\",$start_iso,$end_iso,$secs,$rc" >> "$OUT/timings.csv"
echo "BENCH [$stage] $step: ${secs}s (exit $rc)"
exit $rc
