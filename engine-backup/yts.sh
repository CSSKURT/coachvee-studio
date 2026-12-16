#!/usr/bin/env bash
# Runs a youtube-to-shorts script with this PC's setup.
# usage: bash /s/yt-shorts/yts.sh <script.py> [args...]     e.g.  yts.sh transcribe.py W --media video.mp4
export YTS_CACHE="S:/yt-shorts/cache"   # models + fonts
export PYTHONUTF8=1                     # Windows: read/write Taglish text as UTF-8
export YTS_FX_THREADS=${YTS_FX_THREADS:-6}                # effects cut-out AI: 6 threads = 14% faster than 16, bit-identical frames (measured 2026-12-11)
export YTS_THREADS=${YTS_THREADS:-6}                  # Whisper threads: 6 (= P-cores) is 33% faster than all 16 on the i5-14400F, same output
S="/s/yt-shorts/skill/scripts"
script="$1"; shift
exec /s/yt-shorts/venv/Scripts/python.exe "$S/$script" "$@"
